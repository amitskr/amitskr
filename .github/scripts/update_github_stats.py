import json
import os
import re
import urllib.request
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "amitskr")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path("github-stats.svg")
CONTRIB_SVG = Path("contribution-graph.svg")


def gh_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-readme-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def count_contributions() -> int:
    # Count non-zero contribution days from the already-generated SVG if present
    if CONTRIB_SVG.exists():
        text = CONTRIB_SVG.read_text(encoding="utf-8")
        scores = re.findall(r'data-score="(\d+)"', text)
        if scores:
            return sum(int(s) for s in scores)
    return 0


def active_days_count() -> int:
    if CONTRIB_SVG.exists():
        text = CONTRIB_SVG.read_text(encoding="utf-8")
        scores = re.findall(r'data-score="(\d+)"', text)
        return sum(1 for s in scores if int(s) > 0)
    return 0


def render_stats_svg(user: dict, repos: list[dict], contrib_score: int, active_days: int) -> str:
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)

    # Top language by repo count (excluding forks so it reflects own code)
    lang_counts: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    top_langs_str = " · ".join(lang for lang, _ in top_langs) if top_langs else "Rust"

    # Compute a clean visual ring fill based on activity & stars
    score = min(100, 35 + public_repos * 2 + total_stars * 3 + active_days)
    radius = 36
    circumference = 2 * 3.14159265 * radius
    dash_offset = circumference * (1 - score / 100)

    name = escape(f"{USERNAME}'s GitHub Stats")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" role="img" aria-label="{name}">
  <style>
    .title {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 15px; font-weight: 700; fill: #89b4fa; }}
    .label {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 12.5px; font-weight: 500; fill: #cdd6f4; }}
    .value {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 12.5px; font-weight: 700; fill: #cdd6f4; }}
    .sub {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 10.5px; fill: #a6adc8; }}
    .icon {{ fill: #cba6f7; }}
    .ring-bg {{ fill: none; stroke: #313244; stroke-width: 6; }}
    .ring-fg {{ fill: none; stroke: #89dceb; stroke-width: 6; stroke-linecap: round; }}
    .ring-txt {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 17px; font-weight: 700; fill: #89b4fa; }}
  </style>

  <rect x="1" y="1" width="493" height="193" rx="8" ry="8" fill="#1e1e2e" stroke="#313244" stroke-width="1"/>

  <!-- Header -->
  <text x="24" y="34" class="title">{name}</text>

  <!-- Stats Rows -->
  <g transform="translate(24, 56)">
    <!-- Stars -->
    <svg x="0" y="0" width="15" height="15" viewBox="0 0 16 16" class="icon">
      <path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>
    </svg>
    <text x="24" y="12" class="label">Total Stars</text>
    <text x="215" y="12" class="value">{total_stars}</text>

    <!-- Public Repos -->
    <g transform="translate(0, 26)">
      <svg x="0" y="0" width="15" height="15" viewBox="0 0 16 16" class="icon">
        <path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z"/>
      </svg>
      <text x="24" y="12" class="label">Public Repos</text>
      <text x="215" y="12" class="value">{public_repos}</text>
    </g>

    <!-- Total Forks -->
    <g transform="translate(0, 52)">
      <svg x="0" y="0" width="15" height="15" viewBox="0 0 16 16" class="icon">
        <path d="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0Z"/>
      </svg>
      <text x="24" y="12" class="label">Total Forks</text>
      <text x="215" y="12" class="value">{total_forks}</text>
    </g>

    <!-- Followers -->
    <g transform="translate(0, 78)">
      <svg x="0" y="0" width="15" height="15" viewBox="0 0 16 16" class="icon">
        <path d="M2 5.5a3.5 3.5 0 1 1 5.898 2.549 5.508 5.508 0 0 1 3.034 4.084.75.75 0 1 1-1.482.235 4 4 0 0 0-7.9 0 .75.75 0 0 1-1.482-.236A5.507 5.507 0 0 1 3.102 8.05 3.493 3.493 0 0 1 2 5.5ZM11 4a3.001 3.001 0 0 1 2.22 5.018 5.01 5.01 0 0 1 2.56 3.012.749.749 0 0 1-.885.954.752.752 0 0 1-.549-.514 3.507 3.507 0 0 0-2.522-2.372.75.75 0 0 1-.574-.73v-.352a.75.75 0 0 1 .416-.672A1.5 1.5 0 0 0 11 5.5.75.75 0 0 1 11 4Z"/>
      </svg>
      <text x="24" y="12" class="label">Followers</text>
      <text x="215" y="12" class="value">{followers}</text>
    </g>

    <!-- Active Days -->
    <g transform="translate(0, 104)">
      <svg x="0" y="0" width="15" height="15" viewBox="0 0 16 16" class="icon">
        <path d="M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm7-3.25v2.992l2.028.812a.75.75 0 0 1-.557 1.392l-2.5-1A.751.751 0 0 1 7 8.25v-3.5a.75.75 0 0 1 1.5 0Z"/>
      </svg>
      <text x="24" y="12" class="label">Active Days (1y)</text>
      <text x="215" y="12" class="value">{active_days}</text>
    </g>
  </g>

  <!-- Right Activity Ring -->
  <g transform="translate(402, 100)">
    <circle cx="0" cy="0" r="{radius}" class="ring-bg"/>
    <circle cx="0" cy="0" r="{radius}" class="ring-fg"
            stroke-dasharray="{circumference:.2f}"
            stroke-dashoffset="{dash_offset:.2f}"
            transform="rotate(-90)"/>
    <text x="0" y="6" text-anchor="middle" class="ring-txt">{active_days}d</text>
    <text x="0" y="56" text-anchor="middle" class="sub">{escape(top_langs_str)}</text>
  </g>
</svg>
"""


def main() -> None:
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    contrib_score = count_contributions()
    active_days = active_days_count()

    svg = render_stats_svg(user, repos, contrib_score, active_days)
    if OUT_PATH.exists() and OUT_PATH.read_text(encoding="utf-8") == svg:
        print("github-stats.svg is already up to date.")
        return
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Updated {OUT_PATH} ({len(svg)} bytes).")


if __name__ == "__main__":
    main()
