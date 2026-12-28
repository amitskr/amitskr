import json
import os
import re
import textwrap
import urllib.request
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "amitskr")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = Path("README.md")
CARDS_DIR = Path("repos")

START_MARKER = "<!-- RECENT_REPOS:START -->"
END_MARKER = "<!-- RECENT_REPOS:END -->"

LANG_COLORS = {
    "Rust": "#fab387",
    "Swift": "#f38ba8",
    "TypeScript": "#89b4fa",
    "JavaScript": "#f9e2af",
    "Python": "#a6e3a1",
    "Java": "#eba0ac",
    "Kotlin": "#cba6f7",
    "Dart": "#89dceb",
    "C++": "#f2cdcd",
    "C": "#94e2d5",
    "HTML": "#f38ba8",
    "CSS": "#b4befe",
    "Shell": "#a6e3a1",
    "Go": "#74c7ec",
}


def fetch_recent_repos(limit: int = 4) -> list[dict]:
    url = f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&direction=desc&per_page=30"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-readme-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        repos = json.loads(resp.read().decode("utf-8"))

    filtered = [
        r for r in repos
        if not r.get("private")
        and not r.get("archived")
        and r.get("name", "").lower() != USERNAME.lower()
    ]
    filtered.sort(key=lambda r: r.get("pushed_at", ""), reverse=True)
    return filtered[:limit]


def render_repo_card(repo: dict) -> str:
    name = escape(repo["name"])
    raw_desc = (repo.get("description") or "No description provided.").strip()
    lines = textwrap.wrap(raw_desc, width=48)[:2]
    if len(textwrap.wrap(raw_desc, width=48)) > 2:
        lines[1] = lines[1].rstrip(" .") + "..."
    desc_tspans = "".join(
        f'<tspan x="20" dy="{"0" if i == 0 else "17"}">{escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )

    lang = repo.get("language") or "Code"
    lang_color = LANG_COLORS.get(lang, "#89b4fa")
    stars = repo.get("stargazers_count", 0)
    forks = repo.get("forks_count", 0)
    is_fork = repo.get("fork", False)

    fork_badge = ""
    if is_fork:
        fork_badge = (
            '<rect x="332" y="16" width="48" height="18" rx="9" fill="#313244"/>'
            '<text x="356" y="29" text-anchor="middle" '
            'font-family="JetBrains Mono,ui-monospace,SFMono-Regular,Consolas,monospace" '
            'font-size="10" fill="#a6adc8">fork</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="122" viewBox="0 0 400 122" role="img" aria-label="{name}">
  <style>
    .title {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 15px; font-weight: 700; fill: #89b4fa; }}
    .desc {{ font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif; font-size: 12.5px; fill: #cdd6f4; }}
    .meta {{ font-family: 'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace; font-size: 11px; fill: #a6adc8; }}
  </style>
  <rect x="1" y="1" width="398" height="120" rx="8" ry="8" fill="#1e1e2e" stroke="#313244" stroke-width="1"/>

  <!-- Repo Icon -->
  <svg x="20" y="18" width="16" height="16" viewBox="0 0 16 16" fill="#cba6f7">
    <path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z"/>
  </svg>
  <text x="44" y="31" class="title">{name}</text>
  {fork_badge}

  <!-- Description -->
  <text x="20" y="57" class="desc">{desc_tspans}</text>

  <!-- Footer Meta -->
  <g transform="translate(20, 100)">
    <circle cx="5" cy="-4" r="5" fill="{lang_color}"/>
    <text x="16" y="0" class="meta">{escape(lang)}</text>

    <g transform="translate(130, -11)">
      <svg width="13" height="13" viewBox="0 0 16 16" fill="#f9e2af">
        <path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>
      </svg>
      <text x="18" y="11" class="meta">{stars}</text>
    </g>

    <g transform="translate(190, -11)">
      <svg width="13" height="13" viewBox="0 0 16 16" fill="#89dceb">
        <path d="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0Z"/>
      </svg>
      <text x="18" y="11" class="meta">{forks}</text>
    </g>
  </g>
</svg>
"""


def render_cell(repo: dict, index: int) -> str:
    name = escape(repo["name"])
    repo_url = repo["html_url"]
    img_path = f"./repos/repo-{index}.svg"
    return (
        f'    <td align="center" width="50%">\n'
        f'      <a href="{repo_url}">\n'
        f'        <img width="100%" src="{img_path}" alt="{name}" />\n'
        f'      </a>\n'
        f'    </td>'
    )


def build_table(repos: list[dict]) -> str:
    rows = []
    idx = 1
    for i in range(0, len(repos), 2):
        pair = repos[i : i + 2]
        cells = []
        for r in pair:
            cells.append(render_cell(r, idx))
            idx += 1
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")
    return '<table align="center" width="100%">\n' + "\n".join(rows) + "\n</table>"


def main() -> None:
    repos = fetch_recent_repos(4)
    if not repos:
        print("No repositories found; leaving README untouched.")
        return

    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    for idx, repo in enumerate(repos, start=1):
        card_path = CARDS_DIR / f"repo-{idx}.svg"
        svg = render_repo_card(repo)
        if not card_path.exists() or card_path.read_text(encoding="utf-8") != svg:
            card_path.write_text(svg, encoding="utf-8")
            print(f"Updated {card_path} ({repo['name']})")

    new_block = f"{START_MARKER}\n{build_table(repos)}\n{END_MARKER}"
    content = README_PATH.read_text(encoding="utf-8")

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    if not pattern.search(content):
        raise SystemExit(f"Markers {START_MARKER} / {END_MARKER} not found in {README_PATH}")

    updated = pattern.sub(new_block, content, count=1)
    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")
        print("Updated README.md with:", ", ".join(r["name"] for r in repos))
    else:
        print("README.md is already up to date.")


if __name__ == "__main__":
    main()
