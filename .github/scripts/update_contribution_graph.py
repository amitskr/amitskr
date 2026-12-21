import os
import re
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "amitskr")
OUT_PATH = Path("contribution-graph.svg")

# Catppuccin Mocha re-theme map for ghchart.rshah.org/89b4fa/<user>
COLOR_MAP = {
    "#EEEEEE": "#313244",  # empty (surface0)
    "#eeeeee": "#313244",
    "#d6ffff": "#3b4b75",  # level 1
    "#bce7ff": "#5c7cfa",  # level 2
    "#89b4fa": "#89b4fa",  # level 3 (blue)
    "#6e90c8": "#cba6f7",  # level 4 (mauve)
    "#767676": "#a6adc8",  # labels (subtext0)
}


def fetch_ghchart() -> str:
    url = f"https://ghchart.rshah.org/89b4fa/{USERNAME}"
    req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-readme-updater"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def retheme_svg(raw_svg: str) -> str:
    match = re.search(r"<svg[^>]*>(.*)</svg>", raw_svg, re.DOTALL)
    if not match:
        raise SystemExit("Failed to extract SVG body from ghchart response.")
    inner = match.group(1)

    for old, new in COLOR_MAP.items():
        inner = inner.replace(old, new)

    # Give squares soft rounded corners and drop crispEdges aliasing
    inner = inner.replace("shape-rendering:crispedges;", "")
    inner = re.sub(r"<rect\s+", '<rect rx="2" ry="2" ', inner)

    # Clean monospace labels matching Catppuccin style
    inner = re.sub(
        r"font-family:[^;]+;",
        "font-family:'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace;",
        inner,
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="178" viewBox="0 0 720 178" role="img" aria-label="Contribution Graph for {USERNAME}">
  <rect x="1" y="1" width="718" height="176" rx="10" ry="10" fill="#1e1e2e" stroke="#313244" stroke-width="1"/>
  <text x="28" y="28" font-family="'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace" font-size="14" font-weight="700" fill="#89b4fa">Contribution Graph</text>
  <text x="692" y="28" text-anchor="end" font-family="'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Consolas,monospace" font-size="11" fill="#6c7086">@{USERNAME}</text>
  <g transform="translate(28, 42)">
    {inner}
  </g>
  <g transform="translate(566, 154)" font-family="'JetBrains Mono',ui-monospace,SFMono-Regular,Consolas,monospace" font-size="10" fill="#a6adc8">
    <text x="0" y="9">Less</text>
    <rect x="30" y="0" width="10" height="10" rx="2" ry="2" fill="#313244"/>
    <rect x="44" y="0" width="10" height="10" rx="2" ry="2" fill="#3b4b75"/>
    <rect x="58" y="0" width="10" height="10" rx="2" ry="2" fill="#5c7cfa"/>
    <rect x="72" y="0" width="10" height="10" rx="2" ry="2" fill="#89b4fa"/>
    <rect x="86" y="0" width="10" height="10" rx="2" ry="2" fill="#cba6f7"/>
    <text x="102" y="9">More</text>
  </g>
</svg>
"""


def main() -> None:
    raw = fetch_ghchart()
    themed = retheme_svg(raw)
    if OUT_PATH.exists() and OUT_PATH.read_text(encoding="utf-8") == themed:
        print("contribution-graph.svg is already up to date.")
        return
    OUT_PATH.write_text(themed, encoding="utf-8")
    print(f"Updated {OUT_PATH} ({len(themed)} bytes).")


if __name__ == "__main__":
    main()
