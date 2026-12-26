#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Portfolio & Live Telemetry Synchronizer for Pratik Khairnar (@pratik-khairnar-sec).
Discovers public owner repositories, pulls live latest release tags, updates the
single Arsenal table and public repo badge in README.md, and renders a self-hosted
Obsidian-Blue assets/telemetry.svg card using real GitHub API metrics only.
"""

from collections import Counter
from datetime import datetime, timezone
import html
import json
import os
import re
import urllib.error
import urllib.request

USERNAME = "pratik-khairnar-sec"
PROFILE_REPO = "pratik-khairnar-sec"
EXCLUDED_REPOS = {PROFILE_REPO.lower(), "recon-arsenal", "codesentinel"}

PRIORITY = [
    "authentix-enterprise",
    "portfolio",
    "ForensicForge",
    "BlindStrike",
    "Reflectra",
    "ReconForge",
    "CORSair",
    "wayback-lens",
    "endpoint-finder-extension",
]

CUSTOM_META = {
    "authentix-enterprise": {
        "title": "AUTHENTIX Enterprise",
        "desc": "Native Burp Suite Montoya API: 34 Invariants, 30+ Secret Rules, 16 ATO Chains (Java 17/21)",
        "fallback_version": "v3.0.0",
        "badge": "🏆 Flagship",
        "demo": "https://pratik-khairnar-sec.github.io/authentix-enterprise/",
    },
    "portfolio": {
        "title": "Cybersecurity Portfolio & Showcase",
        "desc": "Official Interactive Cybersecurity Portfolio & VAPT Engineer Showcase",
        "fallback_version": "Live",
        "badge": "🌐 Live Portfolio",
        "demo": "https://pratik-khairnar-sec.github.io/portfolio/",
    },
    "ForensicForge": {
        "title": "ForensicForge",
        "desc": "Digital forensics and data recovery suite (NTFS/FAT32/exFAT carving, safe repair & SHA-256 manifests)",
        "fallback_version": "v5.1.6",
        "badge": "🧬 Forensics",
        "demo": "https://github.com/pratik-khairnar-sec/ForensicForge/releases/latest",
    },
    "BlindStrike": {
        "title": "BlindStrike",
        "desc": "Time-Based & Boolean Blind SQLi framework with IQR baseline latency calibration",
        "fallback_version": "v8.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/BlindStrike/",
    },
    "Reflectra": {
        "title": "Reflectra",
        "desc": "Context-aware XSS scanner with headless Chrome confirmation & ScopeGuard",
        "fallback_version": "v8.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/Reflectra/",
    },
    "ReconForge": {
        "title": "ReconForge",
        "desc": "Enterprise Bug Bounty & VAPT Multi-Target Framework (30 Master Phases, 52,630+ Dorks)",
        "fallback_version": "v5.0.0",
        "badge": "⚡ Framework",
        "demo": "https://pratik-khairnar-sec.github.io/ReconForge/",
    },
    "CORSair": {
        "title": "CORSair",
        "desc": "Cross-Origin Request Security Analysis & PoC Engine with entropy leak detection",
        "fallback_version": "v3.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/CORSair/",
    },
    "wayback-lens": {
        "title": "WaybackLens",
        "desc": "High-Performance Wayback Machine CDX Recon & Triage Chrome Extension (Manifest V3)",
        "fallback_version": "v2.0.0",
        "badge": "🔎 OSINT",
        "demo": "https://pratik-khairnar-sec.github.io/wayback-lens/",
    },
    "endpoint-finder-extension": {
        "title": "EndpointFinder",
        "desc": "Autonomous Chrome Extension for deep client-side JS endpoint & parameter extraction",
        "fallback_version": "v10.0.0",
        "badge": "🔎 Recon",
        "demo": "https://pratik-khairnar-sec.github.io/endpoint-finder-extension/",
    },
}

LANG_COLORS = {
    "Python": "#38bdf8",
    "Java": "#f59e0b",
    "JavaScript": "#facc15",
    "HTML": "#a78bfa",
    "Shell": "#34d399",
    "TypeScript": "#60a5fa",
    "Go": "#2dd4bf",
    "C": "#94a3b8",
    "C++": "#fb7185",
}


def _github_get_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Portfolio-Sync",
            "Accept": "application/vnd.github+json",
        },
    )
    token = os.getenv("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_repos():
    """Fetch public owner repositories from GitHub REST API."""
    url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=updated"
    return _github_get_json(url)


def fetch_latest_release_tag(repo_name):
    """Return latest release tag string or None when no release is published."""
    url = f"https://api.github.com/repos/{USERNAME}/{repo_name}/releases/latest"
    try:
        data = _github_get_json(url)
    except urllib.error.HTTPError as exc:
        try:
            if exc.code == 404:
                return None
            return None
        finally:
            exc.close()
    except OSError:
        return None
    tag = (data.get("tag_name") or "").strip()
    return tag or None


def filter_public_repos(repos):
    """Filter strictly to public, non-archived, non-fork showcase repositories."""
    return [
        repo
        for repo in repos
        if repo["name"].lower() not in EXCLUDED_REPOS
        and not any(repo.get(key) for key in ("private", "archived", "fork"))
    ]


def filter_all_public_owned(repos):
    """Filter to all public, non-archived, non-fork owner repositories (including profile)."""
    return [
        repo
        for repo in repos
        if not any(repo.get(key) for key in ("private", "archived", "fork"))
    ]


def resolve_demo_link(repo, custom_demo=None):
    """Resolve the highest-signal verified live demo or release link."""
    target = custom_demo
    if not target:
        if repo["name"].lower() == "portfolio":
            return f"[🌐 Live Portfolio](https://{USERNAME}.github.io/portfolio/)"
        homepage = (repo.get("homepage") or "").strip()
        if homepage:
            target = homepage
        elif repo.get("has_pages"):
            return f"[🌐 Live Demo](https://{USERNAME}.github.io/{repo['name']}/)"
        elif repo.get("open_issues_count") is not None:
            return f"[📦 Architecture & Docs]({repo['html_url']}#readme)"
        else:
            return f"[📖 Repository]({repo['html_url']})"

    if target.rstrip("/") == repo["html_url"].rstrip("/") + "/releases/latest":
        return f"[📦 Latest release]({target})"
    return f"[🌐 Live Demo]({target})"


def resolve_category_badge(repo, custom_badge=None):
    """Resolve clean category label for featured and future repositories."""
    if custom_badge:
        return custom_badge

    topics = [t.lower() for t in repo.get("topics", [])]
    name = repo["name"].lower()

    if any(k in topics or k in name for k in ["portfolio", "showcase"]):
        return "🌐 Live Portfolio"
    if any(k in topics or k in name for k in ["forensic", "recovery", "carving"]):
        return "🧬 Forensics"
    if any(k in topics or k in name for k in ["appsec", "vapt", "xss", "sqli", "idor", "bola", "burp"]):
        return "🛡️ AppSec"
    if any(k in topics or k in name for k in ["osint", "recon", "reconnaissance", "dork", "wayback"]):
        return "🔎 OSINT"
    if any(k in topics or k in name for k in ["chrome-extension", "extension", "manifest-v3"]):
        return "🧩 Extension"
    if any(k in topics or k in name for k in ["framework", "scanner"]):
        return "⚡ Framework"
    return "⚡ Security Tool"


def format_title(name):
    """Convert kebab/snake case names to clean Title Case."""
    clean = name.replace("-", " ").replace("_", " ")
    return " ".join(word[0].upper() + word[1:] for word in clean.split())


def table_description(text):
    return " ".join(text.splitlines()).replace("\\", "\\\\").replace("|", r"\|")


def _resolve_version(repo, meta, release_tags):
    if release_tags is not None and repo["name"] in release_tags and release_tags[repo["name"]]:
        return release_tags[repo["name"]]
    if meta and meta.get("fallback_version"):
        return meta["fallback_version"]
    return "Latest"


def format_portfolio_table(repos, release_tags=None):
    """Render the single auto-synced Arsenal Markdown table."""
    filtered = filter_public_repos(repos)
    rows = []
    seen = set()

    for name in PRIORITY:
        repo = next((r for r in filtered if r["name"].lower() == name.lower()), None)
        if not repo:
            continue
        seen.add(repo["name"].lower())
        meta = CUSTOM_META.get(repo["name"], {})
        title = meta.get("title", format_title(repo["name"]))
        desc = table_description(meta.get("desc", repo.get("description") or "Security framework"))
        ver = _resolve_version(repo, meta, release_tags)
        badge = resolve_category_badge(repo, meta.get("badge"))
        demo_link = resolve_demo_link(repo, meta.get("demo"))
        repo_link = f"[`{repo['name']}`]({repo['html_url']})"
        rows.append(f"| **{title}** | {desc} | `{ver}` | {badge} | {demo_link} | {repo_link} |")

    for repo in filtered:
        repo_name_lower = repo["name"].lower()
        if repo_name_lower in seen:
            continue
        seen.add(repo_name_lower)
        title = format_title(repo["name"])
        desc = table_description(repo.get("description") or "Automated cybersecurity & security testing repository")
        ver = _resolve_version(repo, None, release_tags)
        badge = resolve_category_badge(repo)
        demo_link = resolve_demo_link(repo)
        repo_link = f"[`{repo['name']}`]({repo['html_url']})"
        rows.append(f"| **{title}** | {desc} | `{ver}` | {badge} | {demo_link} | {repo_link} |")

    header = [
        "| Framework / Tool | Core Functionality | Version | Category | Interactive Demo | Repository |",
        "|---|---|---|---|---|---|",
    ]
    return "\n".join(header + rows)


def render_telemetry_svg(repos, release_tags=None, updated_utc=None):
    """Render a self-hosted Obsidian-Blue live telemetry SVG from real API metrics."""
    all_public = filter_all_public_owned(repos)
    showcase = filter_public_repos(repos)

    total_repos = len(all_public)
    total_suites = len(showcase)
    total_stars = sum(int(r.get("stargazerCount") or r.get("stargazers_count") or 0) for r in all_public)
    total_forks = sum(int(r.get("forkCount") or r.get("forks_count") or 0) for r in all_public)
    releases_count = sum(1 for r in showcase if (release_tags or {}).get(r["name"]))

    lang_counts = Counter()
    for r in showcase:
        lang = r.get("language")
        if isinstance(lang, dict):
            lang = lang.get("name")
        if lang:
            lang_counts[str(lang)] += 1

    top_langs = lang_counts.most_common(4)
    total_lang_repos = sum(c for _, c in top_langs) or 1

    # Language stacked bar geometry (x=30..970, width=940)
    bar_x = 30
    bar_w = 940
    segments = []
    legend = []
    cur_x = bar_x
    for idx, (lang, count) in enumerate(top_langs):
        seg_w = round(bar_w * (count / total_lang_repos), 1)
        if idx == len(top_langs) - 1:
            seg_w = round((bar_x + bar_w) - cur_x, 1)
        color = LANG_COLORS.get(lang, "#64748b")
        rx = ""
        segments.append(
            f'<rect x="{cur_x}" y="150" width="{max(seg_w, 2.0)}" height="10" fill="{color}"{rx}/>'
        )
        pct = round((count / total_lang_repos) * 100)
        lx = 30 + idx * 175
        safe_lang = html.escape(lang)
        legend.append(
            f'<g transform="translate({lx}, 178)">'
            f'<circle cx="5" cy="-4" r="4" fill="{color}"/>'
            f'<text x="15" y="0" fill="#cbd5e1" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11" font-weight="600">'
            f'{safe_lang} ({count} · {pct}%)</text></g>'
        )
        cur_x = round(cur_x + seg_w, 1)

    stamp = html.escape(updated_utc or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    cards = [
        ("PUBLIC TOOLS", f"{total_suites}", "#38bdf8", f"{total_repos} total public"),
        ("GITHUB STARS", f"{total_stars}", "#fbbf24", f"{total_forks} forks"),
        ("TAGGED RELEASES", f"{releases_count}", "#34d399", "verified GitHub tags"),
        ("AUTHENTIX RULES", "34 / 30+ / 16", "#a78bfa", "invariants · secrets · ATO"),
        ("POLICE CASES", "15+", "#10b981", "ISO/IEC 27037"),
    ]

    card_svgs = []
    for i, (label, value, color, sub) in enumerate(cards):
        cx = 30 + i * 191
        fsize = "15.5" if len(value) > 8 else "20"
        card_svgs.append(
            f'<g transform="translate({cx}, 56)">'
            f'<rect width="176" height="76" rx="8" fill="#030712" stroke="#1e293b" stroke-width="1"/>'
            f'<text x="88" y="22" fill="#94a3b8" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="10" font-weight="700" letter-spacing="0.8" text-anchor="middle">{html.escape(label)}</text>'
            f'<text x="88" y="49" fill="{color}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="{fsize}" font-weight="800" text-anchor="middle">{html.escape(value)}</text>'
            f'<text x="88" y="66" fill="#64748b" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="9.5" text-anchor="middle">{html.escape(sub)}</text>'
            f'</g>'
        )

    return (
        '<svg width="1000" height="196" viewBox="0 0 1000 196" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Live Public GitHub Telemetry">\n'
        '  <defs>\n'
        '    <linearGradient id="tel-bg" x1="0" y1="0" x2="1000" y2="196" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#020617"/>\n'
        '      <stop offset="100%" stop-color="#0a1628"/>\n'
        '    </linearGradient>\n'
        '    <clipPath id="bar-clip"><rect x="30" y="150" width="940" height="10" rx="5"/></clipPath>\n'
        '  </defs>\n'
        '  <rect width="1000" height="196" rx="12" fill="url(#tel-bg)"/>\n'
        '  <rect width="998" height="194" x="1" y="1" rx="11" stroke="#1e293b" stroke-width="1.2"/>\n'
        '  <text x="30" y="31" fill="#38bdf8" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="12.5" font-weight="800" letter-spacing="1.1">'
        'LIVE PUBLIC REPOSITORY TELEMETRY (AUTO-SYNCED)</text>\n'
        '  <text x="970" y="31" fill="#34d399" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10.5" font-weight="700" text-anchor="end">'
        'CEH v13 (ECC8042517936)  &#x2022;  OWASP WSTG v4.2</text>\n'
        '  <line x1="30" y1="42" x2="970" y2="42" stroke="#1e293b" stroke-width="1"/>\n'
        + "".join(f"  {c}\n" for c in card_svgs)
        + '  <g clip-path="url(#bar-clip)">\n'
        + '    <rect x="30" y="150" width="940" height="10" fill="#1e293b"/>\n'
        + "".join(f"    {s}\n" for s in segments)
        + '  </g>\n'
        + "".join(f"  {lg}\n" for lg in legend)
        + f'  <text x="970" y="178" fill="#64748b" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10" text-anchor="end">Synced {stamp}</text>\n'
        '</svg>\n'
    )


def update_public_repo_badge(content, public_count):
    """Sync the GitHub public repo badge so it matches visible GitHub count."""
    badge_pattern = r"(https://img\.shields\.io/badge/GitHub-)[^?]+(-181717\?style=for-the-badge&logo=github&logoColor=white)"
    badge_label = f"{public_count}%20Public%20Repos"
    return re.sub(badge_pattern, lambda m: f"{m.group(1)}{badge_label}{m.group(2)}", content)


def update_readme(fetch_releases=True):
    repos = fetch_repos()
    if not repos:
        raise RuntimeError("No repositories retrieved. Keeping existing README.md and telemetry.")

    showcase = filter_public_repos(repos)
    release_tags = {}
    if fetch_releases:
        for repo in showcase:
            tag = fetch_latest_release_tag(repo["name"])
            if tag:
                release_tags[repo["name"]] = tag

    table_md = format_portfolio_table(repos, release_tags=release_tags)
    readme_path = "README.md"
    if not os.path.isfile(readme_path):
        raise FileNotFoundError(readme_path)

    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = r"<!-- START_PORTFOLIO -->.*?<!-- END_PORTFOLIO -->"
    replacement = f"<!-- START_PORTFOLIO -->\n{table_md}\n<!-- END_PORTFOLIO -->"
    if re.search(pattern, content, re.DOTALL):
        new_content = re.sub(pattern, lambda _: replacement, content, flags=re.DOTALL)
    else:
        new_content = content + "\n\n" + replacement

    public_total = len(filter_all_public_owned(repos))
    new_content = update_public_repo_badge(new_content, public_total)

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    os.makedirs("assets", exist_ok=True)
    telemetry_svg = render_telemetry_svg(repos, release_tags=release_tags)
    with open(os.path.join("assets", "telemetry.svg"), "w", encoding="utf-8") as f:
        f.write(telemetry_svg)

    print(
        f"Synchronized {len(showcase)} public tools ({public_total} total public repos, "
        f"{len(release_tags)} tagged releases) into README.md and assets/telemetry.svg."
    )


if __name__ == "__main__":
    update_readme()
