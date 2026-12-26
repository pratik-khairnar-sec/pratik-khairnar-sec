#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Portfolio & Live SVG Telemetry Suite for Pratik Khairnar (@pratik-khairnar-sec).
Discovers public owner repositories, pulls live latest release tags and GraphQL
contribution history, updates README.md, and renders 3 self-hosted Obsidian-Blue SVGs:
  - assets/telemetry.svg     (live repos, stars, forks, releases, language distribution)
  - assets/activity.svg      (12-week contribution velocity chart, streak, peak day)
  - assets/arsenal-cards.svg (2x3 visual spotlight grid of top 6 public security tools)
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
    "AuthentixBurp",
    "portfolio",
    "ForensicForge",
    "BlindStrike",
    "Reflectra",
    "ReconForge",
    "CORSair",
    "wayback-lens",
    "endpoint-finder-extension",
]

SPOTLIGHT_ORDER = [
    "AuthentixBurp",
    "ForensicForge",
    "BlindStrike",
    "Reflectra",
    "ReconForge",
    "wayback-lens",
]

CUSTOM_META = {
    "AuthentixBurp": {
        "title": "AUTHENTIX",
        "short": "Burp Montoya API · 34 invariants · 16 ATO chains",
        "desc": "Pure Burp Suite Montoya API extension: 34 Invariants, 30+ Secret Rules, 16 ATO Chains (Java 17/21)",
        "fallback_version": "v3.3.0",
        "badge": "🛡️ Burp Extension",
        "demo": "https://pratik-khairnar-sec.github.io/AuthentixBurp/",
    },
    "portfolio": {
        "title": "Cybersecurity Portfolio & Showcase",
        "short": "Interactive cybersecurity showcase & resume portal",
        "desc": "Official Interactive Cybersecurity Portfolio & VAPT Engineer Showcase",
        "fallback_version": "Live",
        "badge": "🌐 Live Portfolio",
        "demo": "https://pratik-khairnar-sec.github.io/portfolio/",
    },
    "ForensicForge": {
        "title": "ForensicForge",
        "short": "NTFS / FAT32 / exFAT carving & SHA-256 manifests",
        "desc": "Digital forensics and data recovery suite (NTFS/FAT32/exFAT carving, safe repair & SHA-256 manifests)",
        "fallback_version": "v5.1.6",
        "badge": "🧬 Forensics",
        "demo": "https://github.com/pratik-khairnar-sec/ForensicForge/releases/latest",
    },
    "BlindStrike": {
        "title": "BlindStrike",
        "short": "Time & Boolean Blind SQLi · IQR noise filtering",
        "desc": "Time-Based & Boolean Blind SQLi framework with IQR baseline latency calibration",
        "fallback_version": "v8.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/BlindStrike/",
    },
    "Reflectra": {
        "title": "Reflectra",
        "short": "Context-aware XSS · headless Chrome + ScopeGuard",
        "desc": "Context-aware XSS scanner with headless Chrome confirmation & ScopeGuard",
        "fallback_version": "v8.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/Reflectra/",
    },
    "ReconForge": {
        "title": "ReconForge",
        "short": "30 master recon phases · 52,630+ curated dorks",
        "desc": "Enterprise Bug Bounty & VAPT Multi-Target Framework (30 Master Phases, 52,630+ Dorks)",
        "fallback_version": "v5.0.0",
        "badge": "⚡ Framework",
        "demo": "https://pratik-khairnar-sec.github.io/ReconForge/",
    },
    "CORSair": {
        "title": "CORSair",
        "short": "CORS misconfig PoC engine · entropy leak checks",
        "desc": "Cross-Origin Request Security Analysis & PoC Engine with entropy leak detection",
        "fallback_version": "v3.0.0",
        "badge": "🛡️ AppSec",
        "demo": "https://pratik-khairnar-sec.github.io/CORSair/",
    },
    "wayback-lens": {
        "title": "WaybackLens",
        "short": "Wayback CDX recon & triage · Chrome MV3",
        "desc": "High-Performance Wayback Machine CDX Recon & Triage Chrome Extension (Manifest V3)",
        "fallback_version": "v2.0.0",
        "badge": "🔎 OSINT",
        "demo": "https://pratik-khairnar-sec.github.io/wayback-lens/",
    },
    "endpoint-finder-extension": {
        "title": "EndpointFinder",
        "short": "JS endpoint & parameter harvester · Chrome MV3",
        "desc": "Autonomous Chrome Extension for deep client-side JS endpoint & parameter extraction",
        "fallback_version": "v10.0.0",
        "badge": "🔎 Recon",
        "demo": "https://pratik-khairnar-sec.github.io/endpoint-finder-extension/",
    },
}

LANG_COLORS = {
    "Python": "#d94854",
    "Java": "#c99a5c",
    "JavaScript": "#b87a7e",
    "HTML": "#7d555a",
    "Shell": "#94a3b8",
    "TypeScript": "#c46d75",
    "Go": "#a38d8f",
    "C": "#8c7d80",
    "C++": "#e06672",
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


def _github_graphql(query):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return None
    body = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        method="POST",
        headers={
            "User-Agent": "Portfolio-Sync",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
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
            return None
        finally:
            exc.close()
    except OSError:
        return None
    tag = (data.get("tag_name") or "").strip()
    return tag or None


def fetch_contributions():
    """Fetch GitHub GraphQL contribution calendar; return None cleanly on missing token/failure."""
    query = (
        f'query {{ user(login: "{USERNAME}") {{ '
        'contributionsCollection { contributionCalendar { '
        'totalContributions weeks { contributionDays { contributionCount date } } } } } }'
    )
    try:
        res = _github_graphql(query)
        if not res or res.get("errors"):
            return None
        cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        return {"total": int(cal["totalContributions"]), "days": days}
    except (OSError, KeyError, TypeError, ValueError):
        return None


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


def _repo_stars(repo):
    return int(repo.get("stargazerCount") or repo.get("stargazers_count") or 0)


def _repo_forks(repo):
    return int(repo.get("forkCount") or repo.get("forks_count") or 0)


def _repo_lang(repo):
    lang = repo.get("language")
    if isinstance(lang, dict):
        lang = lang.get("name")
    return str(lang) if lang else ""


def format_portfolio_table(repos, release_tags=None):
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
    all_public = filter_all_public_owned(repos)
    showcase = filter_public_repos(repos)

    total_repos = len(all_public)
    total_suites = len(showcase)
    total_stars = sum(_repo_stars(r) for r in all_public)
    total_forks = sum(_repo_forks(r) for r in all_public)
    releases_count = sum(1 for r in showcase if (release_tags or {}).get(r["name"]))

    lang_counts = Counter()
    for r in showcase:
        lang = _repo_lang(r)
        if lang:
            lang_counts[lang] += 1

    top_langs = lang_counts.most_common(4)
    total_lang_repos = sum(c for _, c in top_langs) or 1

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
        segments.append(
            f'<rect x="{cur_x}" y="150" width="{max(seg_w, 2.0)}" height="10" fill="{color}"/>'
        )
        pct = round((count / total_lang_repos) * 100)
        lx = 30 + idx * 175
        legend.append(
            f'<g transform="translate({lx}, 178)">'
            f'<circle cx="5" cy="-4" r="4" fill="{color}"/>'
            f'<text x="15" y="0" fill="#cbd5e1" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11" font-weight="600">'
            f'{html.escape(lang)} ({count} · {pct}%)</text></g>'
        )
        cur_x = round(cur_x + seg_w, 1)

    stamp = html.escape(updated_utc or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    cards = [
        ("PUBLIC TOOLS", f"{total_suites}", "#e06672", f"{total_repos} total public"),
        ("GITHUB STARS", f"{total_stars}", "#dfc09b", f"{total_forks} forks"),
        ("TAGGED RELEASES", f"{releases_count}", "#eba0a7", "verified GitHub tags"),
        ("AUTHENTIX RULES", "34 / 30+ / 16", "#f0b6bc", "invariants · secrets · ATO"),
        ("POLICE CASES", "15+", "#d8cdd0", "ISO/IEC 27037"),
    ]

    card_svgs = []
    for i, (label, value, color, sub) in enumerate(cards):
        cx = 30 + i * 191
        fsize = "15.5" if len(value) > 8 else "20"
        card_svgs.append(
            f'<g transform="translate({cx}, 56)">'
            f'<rect width="176" height="76" rx="8" fill="#0d0708" stroke="#2e181c" stroke-width="1"/>'
            f'<text x="88" y="22" fill="#9c898c" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="10" font-weight="700" letter-spacing="0.8" text-anchor="middle">{html.escape(label)}</text>'
            f'<text x="88" y="49" fill="{color}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="{fsize}" font-weight="800" text-anchor="middle">{html.escape(value)}</text>'
            f'<text x="88" y="66" fill="#736064" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="9.5" text-anchor="middle">{html.escape(sub)}</text>'
            f'</g>'
        )

    return (
        '<svg width="1000" height="196" viewBox="0 0 1000 196" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Live Public GitHub Telemetry">\n'
        '  <defs>\n'
        '    <linearGradient id="tel-bg" x1="0" y1="0" x2="1000" y2="196" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#080506"/>\n'
        '      <stop offset="100%" stop-color="#140b0d"/>\n'
        '    </linearGradient>\n'
        '    <clipPath id="bar-clip"><rect x="30" y="150" width="940" height="10" rx="5"/></clipPath>\n'
        '  </defs>\n'
        '  <rect width="1000" height="196" rx="12" fill="url(#tel-bg)"/>\n'
        '  <rect width="998" height="194" x="1" y="1" rx="11" stroke="#2e181c" stroke-width="1.2"/>\n'
        '  <text x="30" y="31" fill="#e06672" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="12.5" font-weight="800" letter-spacing="1.1">'
        'LIVE PUBLIC REPOSITORY TELEMETRY (AUTO-SYNCED)</text>\n'
        '  <text x="970" y="31" fill="#dfc09b" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10.5" font-weight="700" text-anchor="end">'
        'CEH v13 (ECC8042517936)  &#x2022;  OWASP WSTG v4.2</text>\n'
        '  <line x1="30" y1="42" x2="970" y2="42" stroke="#2e181c" stroke-width="1"/>\n'
        + "".join(f"  {c}\n" for c in card_svgs)
        + '  <g clip-path="url(#bar-clip)">\n'
        + '    <rect x="30" y="150" width="940" height="10" fill="#241417"/>\n'
        + "".join(f"    {s}\n" for s in segments)
        + '  </g>\n'
        + "".join(f"  {lg}\n" for lg in legend)
        + f'  <text x="970" y="178" fill="#736064" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10" text-anchor="end">Synced {stamp}</text>\n'
        '</svg>\n'
    )


def compute_contrib_metrics(days):
    """Compute last-30-day total, active days, current streak, and peak day from calendar list."""
    last_30 = sum(int(d.get("contributionCount", 0)) for d in days[-30:])
    active_days = sum(1 for d in days if int(d.get("contributionCount", 0)) > 0)
    peak_day = max(days, key=lambda d: int(d.get("contributionCount", 0))) if days else {"contributionCount": 0, "date": "—"}

    streak = 0
    for d in reversed(days):
        if int(d.get("contributionCount", 0)) > 0:
            streak += 1
        else:
            break
    return {
        "last_30": last_30,
        "active_days": active_days,
        "streak": streak,
        "peak_count": int(peak_day.get("contributionCount", 0)),
        "peak_date": str(peak_day.get("date", "—")),
    }


def render_activity_svg(contrib, updated_utc=None):
    """Render a self-hosted 12-week GitHub contribution velocity chart SVG."""
    days = contrib.get("days", [])
    total = int(contrib.get("total", 0))
    metrics = compute_contrib_metrics(days)
    recent = days[-84:] if len(days) >= 84 else days
    if not recent:
        recent = [{"contributionCount": 0, "date": "—"}]

    chart_x = 34
    chart_y = 68
    chart_w = 640
    chart_h = 104
    max_val = max(max(int(d.get("contributionCount", 0)) for d in recent), 1)
    step = chart_w / max(len(recent) - 1, 1)

    pts = []
    bars = []
    bar_w = max(round((chart_w / max(len(recent), 1)) - 2.2, 1), 2.0)
    for i, d in enumerate(recent):
        val = int(d.get("contributionCount", 0))
        x = round(chart_x + i * step, 1)
        y = round(chart_y + chart_h - (val / max_val) * (chart_h - 10), 1)
        pts.append((x, y))
        bh = max(round((val / max_val) * (chart_h - 10), 1), 1.5 if val > 0 else 0.0)
        if bh > 0:
            bx = round(x - bar_w / 2, 1)
            by = round(chart_y + chart_h - bh, 1)
            bars.append(
                f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="1.5" fill="#d94854" fill-opacity="0.24"/>'
            )

    line_d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    area_d = f"M {pts[0][0]},{chart_y + chart_h} L " + " L ".join(f"{x},{y}" for x, y in pts) + f" L {pts[-1][0]},{chart_y + chart_h} Z"
    grid_lines = "\n".join(
        f'  <line x1="{chart_x}" y1="{chart_y + i * 26}" x2="{chart_x + chart_w}" y2="{chart_y + i * 26}" stroke="#2a161a" stroke-dasharray="3 4"/>'
        for i in range(5)
    )

    first_date = html.escape(str(recent[0].get("date", "")))
    last_date = html.escape(str(recent[-1].get("date", "")))
    stamp = html.escape(updated_utc or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))

    stat_rows = [
        ("ANNUAL COMMITS", f"{total}", "#f0b6bc"),
        ("LAST 30 DAYS", f"{metrics['last_30']}", "#e06672"),
        ("CURRENT STREAK", f"{metrics['streak']}d", "#d8cdd0"),
        ("PEAK DAY", f"{metrics['peak_count']} ({metrics['peak_date'][5:]})", "#dfc09b"),
    ]
    stat_svg = []
    for i, (lbl, val, col) in enumerate(stat_rows):
        sy = 64 + i * 32
        stat_svg.append(
            f'  <g transform="translate(706, {sy})">'
            f'<rect width="264" height="25" rx="6" fill="#0d0708" stroke="#2e181c"/>'
            f'<text x="12" y="16" fill="#9c898c" font-family="-apple-system, \'Segoe UI\', sans-serif" font-size="9.5" font-weight="700" letter-spacing="0.6">{html.escape(lbl)}</text>'
            f'<text x="252" y="16.5" fill="{col}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5" font-weight="800" text-anchor="end">{html.escape(val)}</text>'
            f'</g>'
        )

    return (
        '<svg width="1000" height="216" viewBox="0 0 1000 216" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="12-Week GitHub Contribution Activity">\n'
        '  <defs>\n'
        '    <linearGradient id="act-bg" x1="0" y1="0" x2="1000" y2="216" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#080506"/>\n'
        '      <stop offset="100%" stop-color="#140b0d"/>\n'
        '    </linearGradient>\n'
        '    <linearGradient id="act-area" x1="0" y1="68" x2="0" y2="172" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#d94854" stop-opacity="0.30"/>\n'
        '      <stop offset="100%" stop-color="#d94854" stop-opacity="0.02"/>\n'
        '    </linearGradient>\n'
        '    <linearGradient id="act-line" x1="34" y1="0" x2="674" y2="0" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#9e323e"/>\n'
        '      <stop offset="100%" stop-color="#eb7882"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
        '  <rect width="1000" height="216" rx="12" fill="url(#act-bg)"/>\n'
        '  <rect width="998" height="214" x="1" y="1" rx="11" stroke="#2e181c" stroke-width="1.2"/>\n'
        '  <text x="30" y="31" fill="#e06672" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="12.5" font-weight="800" letter-spacing="1.1">'
        '12-WEEK CONTRIBUTION VELOCITY (GRAPHQL LIVE)</text>\n'
        f'  <text x="970" y="31" fill="#a08f92" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10.5" text-anchor="end">{metrics["active_days"]} active days / year</text>\n'
        '  <line x1="30" y1="42" x2="970" y2="42" stroke="#2e181c" stroke-width="1"/>\n'
        f'{grid_lines}\n'
        + "".join(f"  {b}\n" for b in bars)
        + f'  <path d="{area_d}" fill="url(#act-area)"/>\n'
        + f'  <path d="{line_d}" fill="none" stroke="url(#act-line)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>\n'
        + f'  <circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="4" fill="#e05260" stroke="#080506" stroke-width="1.5"/>\n'
        + f'  <text x="{chart_x}" y="201" fill="#736064" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="9.5">{first_date}</text>\n'
        + f'  <text x="{chart_x + chart_w}" y="201" fill="#736064" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="9.5" text-anchor="end">{last_date} · peak {max_val}/day</text>\n'
        + "\n".join(stat_svg) + "\n"
        + f'  <text x="970" y="201" fill="#736064" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="9.5" text-anchor="end">Synced {stamp}</text>\n'
        '</svg>\n'
    )


def render_arsenal_cards_svg(repos, release_tags=None):
    """Render a sleek 3x2 Obsidian-Blue repository spotlight card grid."""
    showcase = filter_public_repos(repos)
    by_name = {r["name"].lower(): r for r in showcase}
    selected = [by_name[n.lower()] for n in SPOTLIGHT_ORDER if n.lower() in by_name]
    if len(selected) < 6:
        used = {r["name"].lower() for r in selected}
        for r in showcase:
            if r["name"].lower() not in used:
                selected.append(r)
                used.add(r["name"].lower())
            if len(selected) == 6:
                break

    cards = []
    card_w = 304
    card_h = 98
    gap_x = 14
    gap_y = 14
    for idx, repo in enumerate(selected[:6]):
        col = idx % 3
        row = idx // 3
        x = 30 + col * (card_w + gap_x)
        y = 54 + row * (card_h + gap_y)
        meta = CUSTOM_META.get(repo["name"], {})
        title = html.escape(meta.get("title", format_title(repo["name"])))
        short = html.escape(meta.get("short") or (repo.get("description") or "Security tool")[:46])
        ver = html.escape(_resolve_version(repo, meta, release_tags))
        lang = _repo_lang(repo) or "Code"
        lcol = LANG_COLORS.get(lang, "#64748b")
        stars = _repo_stars(repo)
        forks = _repo_forks(repo)
        s_lbl = "star" if stars == 1 else "stars"
        f_lbl = "fork" if forks == 1 else "forks"
        cards.append(
            f'  <g transform="translate({x}, {y})">\n'
            f'    <rect width="{card_w}" height="{card_h}" rx="9" fill="#0d0708" stroke="#2e181c" stroke-width="1"/>\n'
            f'    <rect x="0" y="0" width="3" height="{card_h}" rx="1.5" fill="{lcol}"/>\n'
            f'    <text x="16" y="27" fill="#f4eeee" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="14" font-weight="800">{title}</text>\n'
            f'    <rect x="224" y="13" width="66" height="19" rx="9.5" fill="#180b0e" stroke="{lcol}" stroke-opacity="0.5"/>\n'
            f'    <text x="257" y="26" fill="{lcol}" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="9.5" font-weight="700" text-anchor="middle">{ver}</text>\n'
            f'    <text x="16" y="51" fill="#a08f92" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="10.8">{short}</text>\n'
            f'    <circle cx="20" cy="79" r="3.8" fill="{lcol}"/>\n'
            f'    <text x="30" y="83" fill="#d8cdd0" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10.2">{html.escape(lang)}</text>\n'
            f'    <text x="290" y="83" fill="#9c898c" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10" text-anchor="end">{stars} {s_lbl} · {forks} {f_lbl}</text>\n'
            f'  </g>'
        )

    return (
        '<svg width="1000" height="280" viewBox="0 0 1000 280" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Public Security Tools Spotlight">\n'
        '  <defs>\n'
        '    <linearGradient id="sp-bg" x1="0" y1="0" x2="1000" y2="280" gradientUnits="userSpaceOnUse">\n'
        '      <stop offset="0%" stop-color="#080506"/>\n'
        '      <stop offset="100%" stop-color="#140b0d"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
        '  <rect width="1000" height="280" rx="12" fill="url(#sp-bg)"/>\n'
        '  <rect width="998" height="278" x="1" y="1" rx="11" stroke="#2e181c" stroke-width="1.2"/>\n'
        '  <text x="30" y="31" fill="#e06672" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', sans-serif" font-size="12.5" font-weight="800" letter-spacing="1.1">'
        'PUBLIC SECURITY TOOLING SPOTLIGHT</text>\n'
        '  <text x="970" y="31" fill="#736064" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="10.5" text-anchor="end">Live GitHub metadata · zero external card servers</text>\n'
        '  <line x1="30" y1="42" x2="970" y2="42" stroke="#2e181c" stroke-width="1"/>\n'
        + "\n".join(cards)
        + '\n</svg>\n'
    )


def update_public_repo_badge(content, public_count):
    badge_pattern = r"(https://img\.shields\.io/badge/GitHub-)[^?]+(-181717\?style=for-the-badge&logo=github&logoColor=white)"
    badge_label = f"{public_count}%20Public%20Repos"
    return re.sub(badge_pattern, lambda m: f"{m.group(1)}{badge_label}{m.group(2)}", content)


def update_readme(fetch_releases=True, fetch_activity=True):
    repos = fetch_repos()
    if not repos:
        raise RuntimeError("No repositories retrieved. Keeping existing README.md and SVGs.")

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
    with open(os.path.join("assets", "telemetry.svg"), "w", encoding="utf-8") as f:
        f.write(render_telemetry_svg(repos, release_tags=release_tags))
    with open(os.path.join("assets", "arsenal-cards.svg"), "w", encoding="utf-8") as f:
        f.write(render_arsenal_cards_svg(repos, release_tags=release_tags))

    activity_updated = False
    if fetch_activity:
        contrib = fetch_contributions()
        if contrib:
            with open(os.path.join("assets", "activity.svg"), "w", encoding="utf-8") as f:
                f.write(render_activity_svg(contrib))
            activity_updated = True

    print(
        f"Synchronized {len(showcase)} public tools ({public_total} total public repos, "
        f"{len(release_tags)} tagged releases, activity_svg={activity_updated})."
    )


if __name__ == "__main__":
    update_readme()
