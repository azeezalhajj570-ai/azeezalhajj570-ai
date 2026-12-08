#!/usr/bin/env python3
"""Generate GitHub profile SVGs from public GitHub API data only."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
import time
import math
import urllib.error
import urllib.request
from collections import Counter
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "azeezalhajj570-ai")
OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

PALETTES = {
    "dark": {
        "bg": "#0b1220", "panel": "#111c2f", "panel2": "#142238",
        "text": "#e5edf8", "muted": "#94a3b8", "line": "#24344d",
        "accent": "#38bdf8", "accent2": "#a78bfa",
    },
    "light": {
        "bg": "#f8fafc", "panel": "#ffffff", "panel2": "#f1f5f9",
        "text": "#0f172a", "muted": "#64748b", "line": "#dbe4ef",
        "accent": "#0284c7", "accent2": "#7c3aed",
    },
}
LANG_COLORS = ["#38bdf8", "#a78bfa", "#34d399", "#f59e0b", "#fb7185", "#60a5fa", "#2dd4bf"]


def api_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "azeez-profile-dashboard",
    }
    request = urllib.request.Request(url, headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429) and attempt < 3:
                retry_after = int(exc.headers.get("Retry-After", "0") or 0)
                time.sleep(max(retry_after, 2 ** attempt))
                continue
            detail = exc.read().decode("utf-8", "replace")
            raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == 3:
                raise RuntimeError(f"Could not reach GitHub API: {exc}") from exc
            time.sleep(2 ** attempt)
    raise RuntimeError("GitHub API request failed after retries")


def get_public_data() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    # Deliberately unauthenticated: only public profile and repository data is read.
    profile = api_get(f"https://api.github.com/users/{USERNAME}")
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = api_get(
            f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}&sort=updated"
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    # Exclude the profile README repository and forks from project metrics.
    repos = [
        r for r in repos
        if r.get("name", "").lower() != USERNAME.lower() and not r.get("fork", False)
    ]
    return profile, repos


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def write_svg(filename: str, svg: str) -> None:
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as handle:
        handle.write(svg)


def base_svg(width: int, height: int, theme: str, body: str) -> str:
    p = PALETTES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
  <defs><linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['accent']}"/><stop offset="1" stop-color="{p['accent2']}"/></linearGradient></defs>
  <rect width="100%" height="100%" rx="22" fill="{p['bg']}"/>
  {body}
</svg>'''


def banner(theme: str) -> str:
    p = PALETTES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Azeez, Software Engineer">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['bg']}"/><stop offset="1" stop-color="{p['panel2']}"/></linearGradient>
    <linearGradient id="glow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['accent']}"/><stop offset="1" stop-color="{p['accent2']}"/></linearGradient>
  </defs>
  <rect width="1200" height="300" rx="28" fill="url(#bg)"/>
  <circle cx="1050" cy="30" r="210" fill="url(#glow)" opacity=".13"/>
  <circle cx="1080" cy="270" r="160" fill="url(#glow)" opacity=".10"/>
  <path d="M0 245 C220 190 350 330 570 245 S900 150 1200 220" fill="none" stroke="url(#glow)" stroke-width="2" opacity=".55"/>
  <path d="M0 270 C240 215 370 345 610 260 S930 175 1200 245" fill="none" stroke="{p['line']}" stroke-width="1"/>
  <rect x="58" y="58" width="5" height="180" rx="3" fill="url(#glow)"/>
  <text x="88" y="132" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="64" font-weight="750" fill="{p['text']}" letter-spacing="-2">Azeez</text>
  <text x="91" y="178" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="23" font-weight="600" fill="{p['accent']}">SOFTWARE ENGINEER  /  AI AUTOMATION  /  DEVOPS</text>
  <text x="91" y="218" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="18" fill="{p['muted']}">Building practical software, intelligent workflows, and reliable systems.</text>
  <g transform="translate(930 105)" fill="none" stroke="url(#glow)" stroke-width="2" opacity=".85">
    <rect x="0" y="0" width="150" height="92" rx="14"/><path d="M18 28h114M18 48h78M18 68h94"/>
    <circle cx="123" cy="48" r="5" fill="{p['accent']}" stroke="none"/><circle cx="112" cy="68" r="4" fill="{p['accent2']}" stroke="none"/>
  </g>
</svg>'''


def stats_svg(profile: dict[str, Any], repos: list[dict[str, Any]], theme: str) -> str:
    p = PALETTES[theme]
    values = [
        ("FOLLOWERS", int(profile.get("followers", 0))),
        ("PUBLIC PROJECTS", len(repos)),
        ("TOTAL STARS", sum(int(r.get("stargazers_count", 0)) for r in repos)),
        ("TOTAL FORKS", sum(int(r.get("forks_count", 0)) for r in repos)),
    ]
    cards = []
    for i, (label, value) in enumerate(values):
        x = 28 + i * 244
        color = p["accent"] if i % 2 == 0 else p["accent2"]
        cards.append(f'''<rect x="{x}" y="78" width="224" height="112" rx="16" fill="{p['panel']}" stroke="{p['line']}"/>
          <rect x="{x}" y="78" width="224" height="4" rx="2" fill="{color}"/>
          <text x="{x+18}" y="116" font-family="Arial,sans-serif" font-size="12" font-weight="700" letter-spacing="1.2" fill="{p['muted']}">{esc(label)}</text>
          <text x="{x+18}" y="164" font-family="Arial,sans-serif" font-size="38" font-weight="700" fill="{p['text']}">{value:,}</text>''')
    body = f'''<text x="30" y="42" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="{p['text']}">PUBLIC PROFILE SNAPSHOT</text>
      <text x="30" y="62" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">LIVE DATA FROM GITHUB · PUBLIC REPOSITORIES ONLY</text>
      {''.join(cards)}
      <text x="30" y="220" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">Updated {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} · Private repositories are excluded</text>'''
    return base_svg(1000, 245, theme, body)


def languages_svg(repos: list[dict[str, Any]], theme: str) -> str:
    p = PALETTES[theme]
    counts = Counter(r.get("language") for r in repos if r.get("language"))
    top = counts.most_common(7)
    rows = []
    if not top:
        rows.append(f'''<text x="500" y="165" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" fill="{p['muted']}">No public language data yet</text>
          <text x="500" y="194" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="{p['muted']}">This chart will populate when public project repositories are available.</text>''')
    else:
        maximum = max(n for _, n in top) or 1
        for i, (language, count) in enumerate(top):
            y = 104 + i * 28
            width = 560 * count / maximum
            color = LANG_COLORS[i % len(LANG_COLORS)]
            rows.append(f'''<text x="32" y="{y+4}" font-family="Arial,sans-serif" font-size="13" font-weight="600" fill="{p['text']}">{esc(language)}</text>
              <rect x="210" y="{y-10}" width="560" height="11" rx="6" fill="{p['panel2']}"/>
              <rect x="210" y="{y-10}" width="{width:.1f}" height="11" rx="6" fill="{color}"/>
              <text x="795" y="{y+1}" font-family="Arial,sans-serif" font-size="12" fill="{p['muted']}">{count} repo{'s' if count != 1 else ''}</text>''')
    body = f'''<text x="30" y="42" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="{p['text']}">LANGUAGE MIX</text>
      <text x="30" y="64" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">PRIMARY LANGUAGE BY PUBLIC REPOSITORY COUNT</text>
      {''.join(rows)}'''
    return base_svg(1000, 330, theme, body)


def projects_svg(repos: list[dict[str, Any]], theme: str) -> str:
    p = PALETTES[theme]
    ranked = sorted(
        repos,
        key=lambda r: (int(r.get("stargazers_count", 0)), r.get("updated_at", "")),
        reverse=True,
    )[:6]
    rows = []
    if not ranked:
        rows.append(f'''<text x="500" y="170" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" fill="{p['muted']}">No public projects to feature yet</text>
          <text x="500" y="199" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="{p['muted']}">Publish public projects to have them featured here.</text>''')
    else:
        for repo in ranked:
            y = 105 + len(rows) * 39
            name = esc(repo.get("name", "repository"))
            desc = esc((repo.get("description") or "No description provided")[:95])
            language = esc(repo.get("language") or "Mixed")
            stars = int(repo.get("stargazers_count", 0))
            rows.append(f'''<a href="{esc(repo.get('html_url', '#'))}"><text x="34" y="{y}" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="{p['accent']}">{name}</text></a>
              <text x="34" y="{y+17}" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">{desc}</text>
              <text x="825" y="{y+3}" font-family="Arial,sans-serif" font-size="11" fill="{p['text']}">★ {stars} · {language}</text>''')
    body = f'''<text x="30" y="42" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="{p['text']}">FEATURED PUBLIC PROJECTS</text>
      <text x="30" y="64" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">TOP REPOSITORIES RANKED BY STARS</text>
      {''.join(rows)}'''
    return base_svg(1000, 350, theme, body)


def fetch_contributions() -> list[dict[str, Any]]:
    """Fetch GitHub's public contribution-calendar HTML and parse its day cells."""
    url = f"https://github.com/users/{USERNAME}/contributions"
    request = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; AzeezProfileDashboard/1.0)",
        "Accept": "text/html,application/xhtml+xml",
        "Cache-Control": "no-cache",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        page = response.read().decode("utf-8", "replace")

    counts_by_id: dict[str, int] = {}
    for match in re.finditer(
        r"""<tool-tip\b[^>]*\bfor=["']([^"']+)["'][^>]*>(.*?)</tool-tip>""",
        page, re.IGNORECASE | re.DOTALL
    ):
        tip_id, tip_html = match.groups()
        tip_text = html.unescape(re.sub(r"<[^>]+>", " ", tip_html))
        number = re.search(r"\b(\d[\d,]*)\s+contributions?\b", tip_text, re.IGNORECASE)
        counts_by_id[tip_id] = int(number.group(1).replace(",", "")) if number else 0

    days: list[dict[str, Any]] = []
    for match in re.finditer(r"<td\b([^>]*\bdata-date=[^>]+)>", page, re.IGNORECASE | re.DOTALL):
        attrs = match.group(1)
        date_match = re.search(r"""\bdata-date=["'](\d{4}-\d{2}-\d{2})["']""", attrs)
        level_match = re.search(r"""\bdata-level=["']([0-4])["']""", attrs)
        id_match = re.search(r"""\bid=["']([^"']+)["']""", attrs)
        if not date_match or not level_match:
            continue
        day_id = id_match.group(1) if id_match else ""
        days.append({
            "date": date_match.group(1),
            "level": int(level_match.group(1)),
            "count": counts_by_id.get(day_id, 0 if int(level_match.group(1)) == 0 else None),
        })

    days.sort(key=lambda x: x["date"])
    if not days:
        raise RuntimeError("GitHub contribution calendar HTML contained no parseable day cells")
    return days


def activity_svg(days: list[dict[str, Any]] | None, theme: str, error: str | None = None) -> str:
    p = PALETTES[theme]
    if not days:
        msg = esc(error or "Contribution data is temporarily unavailable")
        body = f'''<text x="30" y="42" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="{p['text']}">CONTRIBUTION ACTIVITY</text>
          <text x="500" y="130" text-anchor="middle" font-family="Arial,sans-serif" font-size="16" fill="{p['muted']}">{msg}</text>
          <text x="500" y="158" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="{p['muted']}">The chart will refresh on the next successful workflow run.</text>'''
        return base_svg(1000, 190, theme, body)

    from datetime import date, timedelta
    parsed = [(date.fromisoformat(d["date"]), d) for d in days]
    first = parsed[0][0]
    last = parsed[-1][0]
    start = first - timedelta(days=(first.weekday() + 1) % 7)  # Sunday
    colors = [p["panel2"], "#0e4429" if theme == "dark" else "#d1fae5",
              "#006d32" if theme == "dark" else "#6ee7b7",
              "#26a641" if theme == "dark" else "#10b981",
              "#39d353" if theme == "dark" else "#047857"]
    color_map = colors
    cells = []
    month_labels: dict[int, str] = {}
    seen_months: set[tuple[int, int]] = set()
    lookup = {d["date"]: d for d in days}
    total = 0
    for current in (start + timedelta(days=i) for i in range((last - start).days + 1)):
        col = (current - start).days // 7
        row = (current.weekday() + 1) % 7
        month_key = (current.year, current.month)
        if current.day <= 7 and month_key not in seen_months:
            month_labels[col] = current.strftime("%b")
            seen_months.add(month_key)
        d = lookup.get(current.isoformat())
        if not d:
            continue
        count = d["count"]
        if count is not None:
            total += int(count)
        level = max(0, min(4, int(d["level"])))
        x, y = 82 + col * 15, 76 + row * 15
        label = f"{current.isoformat()}: {count if count is not None else 'activity'} contributions"
        cells.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color_map[level]}"><title>{esc(label)}</title></rect>')

    months = []
    for col, label in month_labels.items():
        months.append(f'<text x="{82+col*15}" y="61" font-family="Arial,sans-serif" font-size="10" fill="{p["muted"]}">{label}</text>')
    day_labels = []
    for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        day_labels.append(f'<text x="30" y="{85+row*15}" font-family="Arial,sans-serif" font-size="10" fill="{p["muted"]}">{label}</text>')

    legend = []
    for i, color in enumerate(color_map):
        legend.append(f'<rect x="{790+i*17}" y="172" width="11" height="11" rx="2" fill="{color}"/>')
    body = f'''<text x="30" y="30" font-family="Arial,sans-serif" font-size="20" font-weight="700" fill="{p['text']}">CONTRIBUTION ACTIVITY</text>
      <text x="30" y="49" font-family="Arial,sans-serif" font-size="11" fill="{p['muted']}">LAST 12 MONTHS · {total:,} CONTRIBUTIONS</text>
      {''.join(months)}{''.join(day_labels)}{''.join(cells)}
      <text x="700" y="183" font-family="Arial,sans-serif" font-size="10" fill="{p['muted']}">Less</text>
      {''.join(legend)}
      <text x="888" y="183" font-family="Arial,sans-serif" font-size="10" fill="{p['muted']}">More</text>'''
    return base_svg(1000, 205, theme, body)


def get_rank_metrics(repos: list[dict[str, Any]]) -> dict[str, int]:
    """Fetch public-visible contribution counters using the workflow token."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN is not available to calculate the community rank")
    query = """
    query($login: String!) {
      user(login: $login) {
        commits: contributionsCollection { totalCommitContributions }
        reviews: contributionsCollection { totalPullRequestReviewContributions }
        pullRequests(first: 1) { totalCount }
        openIssues: issues(states: OPEN, first: 1) { totalCount }
        closedIssues: issues(states: CLOSED, first: 1) { totalCount }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "azeez-profile-dashboard",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub GraphQL rank query failed: {result.get('errors', 'user not found')}")
    user = result["data"]["user"]
    return {
        "commits": int(user["commits"]["totalCommitContributions"]),
        "reviews": int(user["reviews"]["totalPullRequestReviewContributions"]),
        "prs": int(user["pullRequests"]["totalCount"]),
        "issues": int(user["openIssues"]["totalCount"]) + int(user["closedIssues"]["totalCount"]),
        "stars": sum(int(r.get("stargazers_count", 0)) for r in repos),
        "followers": int(api_get(f"https://api.github.com/users/{USERNAME}")["followers"]),
    }


def calculate_community_rank(metrics: dict[str, int]) -> tuple[str, float]:
    """Same published weighted CDF model used by GitHub Readme Stats; not an official GitHub rank."""
    def exponential_cdf(x: float) -> float:
        return 1 - 2 ** (-x)

    def log_normal_cdf(x: float) -> float:
        return x / (1 + x) if x > 0 else 0.0

    weights = [
        (2, exponential_cdf(metrics["commits"] / 250)),
        (3, exponential_cdf(metrics["prs"] / 50)),
        (1, exponential_cdf(metrics["issues"] / 25)),
        (1, exponential_cdf(metrics["reviews"] / 2)),
        (4, log_normal_cdf(metrics["stars"] / 50)),
        (1, log_normal_cdf(metrics["followers"] / 10)),
    ]
    percentile = max(0.0, min(100.0, (1 - sum(w * v for w, v in weights) / 12) * 100))
    levels = ["S", "A+", "A", "A-", "B+", "B", "B-", "C+", "C"]
    thresholds = [1, 12.5, 25, 37.5, 50, 62.5, 75, 87.5, 100]
    level = next((levels[i] for i, threshold in enumerate(thresholds) if percentile <= threshold), "C")
    return level, percentile


def rank_svg(rank: tuple[str, float] | None, theme: str, error: str | None = None) -> str:
    p = PALETTES[theme]
    if rank is None:
        title = "RANK ESTIMATE UNAVAILABLE"
        detail = esc(error or "Rank metrics could not be loaded")
        level = "—"
        percentile_text = "Refresh the workflow to retry"
    else:
        level, percentile = rank
        title = "COMMUNITY PROFILE RANK"
        detail = "Public contribution metrics · GitHub Readme Stats scoring model"
        percentile_text = "Community grade based on public profile metrics"
    body = f'''<text x="30" y="38" font-family="Arial,sans-serif" font-size="19" font-weight="700" fill="{p['text']}">{title}</text>
      <rect x="30" y="58" width="170" height="108" rx="16" fill="{p['panel']}" stroke="{p['line']}"/>
      <text x="115" y="135" text-anchor="middle" font-family="Arial,sans-serif" font-size="58" font-weight="800" fill="url(#accent)">{esc(level)}</text>
      <text x="230" y="100" font-family="Arial,sans-serif" font-size="21" font-weight="700" fill="{p['text']}">{esc(percentile_text)}</text>
      <text x="230" y="127" font-family="Arial,sans-serif" font-size="12" fill="{p['muted']}">{esc(detail)}</text>
      <text x="30" y="192" font-family="Arial,sans-serif" font-size="10" fill="{p['muted']}">Not an official GitHub global ranking or leaderboard position.</text>'''
    return base_svg(1000, 215, theme, body)


def main() -> None:
    profile, repos = get_public_data()
    os.makedirs(OUT, exist_ok=True)

    try:
        contribution_days = fetch_contributions()
        contribution_error = None
        print(f"Fetched {len(contribution_days)} public contribution days")
    except Exception as exc:
        contribution_days = None
        contribution_error = f"Contribution graph unavailable: {type(exc).__name__}"
        print(contribution_error, file=sys.stderr)

    try:
        rank_metrics = get_rank_metrics(repos)
        rank = calculate_community_rank(rank_metrics)
        rank_error = None
        print(f"Community rank model: {rank[0]} (top {rank[1]:.1f}% band)")
    except Exception as exc:
        rank = None
        rank_error = f"Rank estimate unavailable: {type(exc).__name__}"
        print(rank_error, file=sys.stderr)

    for theme in ("dark", "light"):
        write_svg(f"profile-banner-{theme}.svg", banner(theme))
        write_svg(f"stats-{theme}.svg", stats_svg(profile, repos, theme))
        write_svg(f"languages-{theme}.svg", languages_svg(repos, theme))
        write_svg(f"projects-{theme}.svg", projects_svg(repos, theme))
        write_svg(f"activity-{theme}.svg", activity_svg(contribution_days, theme, contribution_error))
        write_svg(f"rank-{theme}.svg", rank_svg(rank, theme, rank_error))
    print(f"Updated profile assets for {USERNAME}: {len(repos)} public project repositories")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Profile generation failed: {exc}", file=sys.stderr)
        raise
