import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "amitskr")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = Path("README.md")

START_MARKER = "<!-- RECENT_REPOS:START -->"
END_MARKER = "<!-- RECENT_REPOS:END -->"

CARD_PARAMS = (
    "hide_border=true"
    "&bg_color=1e1e2e"
    "&title_color=89b4fa"
    "&icon_color=cba6f7"
    "&text_color=cdd6f4"
)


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


def render_cell(repo: dict) -> str:
    name = repo["name"]
    encoded = urllib.parse.quote(name, safe="")
    repo_url = repo["html_url"]
    img_url = (
        f"https://github-readme-stats.vercel.app/api/pin/"
        f"?username={USERNAME}&repo={encoded}&{CARD_PARAMS}"
    )
    return (
        f'    <td align="center" width="50%">\n'
        f'      <a href="{repo_url}">\n'
        f'        <img width="100%" src="{img_url}" alt="{name}" />\n'
        f'      </a>\n'
        f'    </td>'
    )


def build_table(repos: list[dict]) -> str:
    rows = []
    for i in range(0, len(repos), 2):
        pair = repos[i : i + 2]
        cells = "\n".join(render_cell(r) for r in pair)
        rows.append(f"  <tr>\n{cells}\n  </tr>")
    inner = "\n".join(rows)
    return f'<table align="center" width="100%">\n{inner}\n</table>'


def main() -> None:
    repos = fetch_recent_repos(4)
    if not repos:
        print("No repositories found; leaving README untouched.")
        return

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
