#!/usr/bin/env python3
"""Refresh the public project lists in the profile README, leaving authored text alone."""

from datetime import datetime, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.request

USERNAME = "pratik-khairnar-sec"
PROFILE_REPO = USERNAME
EXCLUDED = {PROFILE_REPO, "recon-arsenal", "codesentinel", "portfolio"}
FEATURED = {
    "forensicforge": (
        "ForensicForge", "Python", "forensicforge-red.jpg",
        "Recovers files from disk images and records their locations and checksums. "
        "Repairs are saved separately so the original stays intact.",
    ),
    "authentix-enterprise": (
        "AUTHENTIX Enterprise", "Java", "authentix-red.jpg",
        "A Burp Suite extension that groups related findings for review. "
        "The public repository presents the interface and design.",
    ),
    "blindstrike": (
        "BlindStrike", "Python", "blindstrike-red.jpg",
        "Puts baseline and observed response times side by side in an HTML report "
        "so reviewers can check the measurements behind a finding.",
    ),
}
OTHER = {
    "reflectra": ("Reflectra", "Web security findings and reports"),
    "wayback-lens": ("Wayback Lens", "Web archive browser for Chrome"),
    "endpoint-finder-extension": ("Endpoint Hunter", "API route inventory for Chrome"),
    "corsair": ("CORSair", "Cross-origin policy reports"),
    "reconforge": ("ReconForge", "Security research workspace"),
}


def github(path):
    req = urllib.request.Request("https://api.github.com/" + path,
                                 headers={"User-Agent": "Portfolio-Sync"})
    token = os.getenv("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.load(resp)


def fetch_repos():
    repos = []
    page = 1
    while True:
        batch = github(f"users/{USERNAME}/repos?type=owner&per_page=100&sort=full_name&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def public_projects(repos):
    projects = {}
    for repo in repos:
        key = repo["name"].lower()
        if key in EXCLUDED or any(repo.get(flag) for flag in ("private", "fork", "archived")):
            continue
        if repo.get("visibility", "public") != "public":
            continue
        projects.setdefault(key, repo)
    return projects


def latest_release(name):
    """Use the latest published GitHub release, not a README or a development tag."""
    try:
        release = github(f"repos/{USERNAME}/{name}/releases/latest")
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return None
    if release.get("draft") or release.get("prerelease"):
        return None
    return release["tag_name"]


def clean_cell(value):
    # Keep future repo descriptions on one line, without HTML, links or extra cells.
    plain = " ".join(value.split())
    return re.sub(r"([\\|\[\]*_`~])", r"\\\1", escape(plain, quote=False))


def featured_rows(projects, releases):
    rows = ["<table>"]
    for key, (name, language, icon, description) in FEATURED.items():
        if key not in projects:
            continue
        url = escape(projects[key]["html_url"], quote=True)
        version = releases.get(key)
        version_link = (f' · <a href="{url}/releases/latest">Release {escape(version)}</a>'
                        if version else "")
        rows += [
            "  <tr>",
            f'    <td width="94" align="center"><a href="{url}">'
            f'<img src="assets/{icon}" width="78" alt="{name}"></a></td>',
            f'    <td><strong><a href="{url}">{name}</a></strong> · '
            f'<code>{language}</code>{version_link}<br>{description}</td>',
            "  </tr>",
        ]
    return "\n".join(rows + ["</table>"]) if len(rows) > 1 else ""


def format_portfolio_table(repos, releases=None):
    projects = public_projects(repos)
    releases = releases or {}
    rows = ["| Project | Published release |", "| --- | --- |"]
    keys = [key for key in OTHER if key in projects]
    keys.extend(sorted(projects.keys() - FEATURED.keys() - OTHER.keys()))
    for key in keys:
        repo = projects[key]
        name, summary = OTHER.get(key, (repo["name"], repo.get("description") or
                                      repo.get("language") or "Project"))
        if len(summary) > 85:
            summary = summary[:82].rsplit(" ", 1)[0] + "…"
        url = repo["html_url"]
        tag = releases.get(key)
        link = f"[{clean_cell(tag)}]({url}/releases/latest)" if tag else "—"
        rows.append(f"| [{clean_cell(name)}]({url}) · {clean_cell(summary)} | {link} |")
    return "\n".join(rows) if len(rows) > 2 else ""


def recent_commits(repo, since):
    """Count the owner's commits on the default branch of each listed project."""
    pushed = repo.get("pushed_at")
    if not pushed or datetime.fromisoformat(pushed.replace("Z", "+00:00")) < since:
        return 0
    start = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    page, total = 1, 0
    while True:
        try:
            items = github(f"repos/{USERNAME}/{repo['name']}/commits?author={USERNAME}"
                           f"&since={start}&per_page=100&page={page}")
        except urllib.error.HTTPError as error:
            if error.code == 409:  # A new repository with no commits.
                return 0
            raise
        total += len(items)
        if len(items) < 100:
            return total
        page += 1


def activity(projects, counts):
    commits = sum(counts.get(key, 0) for key in projects)
    active = sum(counts.get(key, 0) > 0 for key in projects)
    stars = sum(repo.get("stargazers_count", 0) for repo in projects.values())
    def metric(number, word):
        return f"**{number}** {word}{'' if number == 1 else 's'}"
    return ("### GitHub activity\n\n"
            f"{metric(commits, 'commit')} across {metric(active, 'project')} in the last 30 days "
            f"· {metric(stars, 'star')} across all {metric(len(projects), 'listed project')}")


def replace_block(text, name, value):
    start, end = f"<!-- START_{name} -->", f"<!-- END_{name} -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        raise ValueError(f"Missing, duplicate or reversed {name} markers. README left unchanged.")
    return text[:text.index(start) + len(start)] + "\n" + value + "\n" + text[text.index(end):]


def render(content, repos, releases, counts):
    projects = public_projects(repos)
    if not projects:
        raise RuntimeError("No public projects retrieved. Keeping the existing portfolio.")
    featured = featured_rows(projects, releases)
    table = format_portfolio_table(projects.values(), releases)
    content = replace_block(content, "FEATURED", featured)
    return replace_block(content, "PORTFOLIO", table + "\n\n" + activity(projects, counts))


def update_readme():
    path = Path("README.md")
    before = path.read_text(encoding="utf-8")
    projects = public_projects(fetch_repos())
    releases = {key: latest_release(repo["name"]) for key, repo in projects.items()}
    since = datetime.now(timezone.utc) - timedelta(days=30)
    counts = {key: recent_commits(repo, since) for key, repo in projects.items()}
    after = render(before, projects.values(), releases, counts)
    if after != before:
        path.write_text(after, encoding="utf-8")


if __name__ == "__main__":
    update_readme()
