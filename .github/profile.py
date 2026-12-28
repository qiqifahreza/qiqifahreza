from batik import background, header
from visuals import refresh
"""Render the profile from public GitHub repositories."""
from collections import Counter
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def repositories():
    for page in range(1, 1001):
        url = f"https://api.github.com/users/qiqifahreza/repos?type=owner&per_page=100&page={page}"
        headers = {}
        if token := os.getenv("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {token}"
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            batch = json.load(response)
        yield from batch
        if len(batch) < 100:
            return
    raise RuntimeError("Incomplete repository list")


def chart(counts):
    from html import escape
    total = sum(counts.values())
    colors = ['#58c7ff', '#ffd582', '#b59aff', '#ff80ae', '#86bcff', '#f9de85',
              '#93de83', '#eb91ff', '#65cde9']
    height = 115 + 46 * ((len(counts) + 2) // 3)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" '
           f'viewBox="0 0 960 {height}" font-family="monospace" font-size="19" fill="#fff4dd">',
           '<style>@media(prefers-reduced-motion:no-preference){circle{animation:glow 3s ease-in-out infinite}@keyframes glow{50%{opacity:.45;r:6px}}}</style>',
           background(height, "chart"),
           f'<text x="32" y="40">~/languages   •   {total} repositories</text>']
    x = 32
    for i, (lang, n) in enumerate(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))):
        color = colors[i % len(colors)]
        width = 896 * n / total
        left, y = 32 + i % 3 * 302, 131 + i // 3 * 46
        svg.extend([f'<rect x="{x:.2f}" y="62" width="{width:.2f}" height="20" fill="{color}"/>',
                    f'<circle style="animation-delay:-{i*.4:.1f}s" cx="{left+8}" cy="{y-6}" r="8" fill="{color}"/>',
                    f'<text x="{left+28}" y="{y}">{escape(lang)}</text>',
                    f'<text x="{left+268}" y="{y}" text-anchor="end" fill="{color}">{n/total:.1%}</text>'])
        x += width
    Path(".github/assets/languages.svg").write_text("\n".join(svg + ["</svg>"]))


def render(repos):
    public = [r for r in repos if not r["private"] and not r["fork"]
              and r["name"] != "qiqifahreza" and r["language"]]
    if not public:
        raise ValueError("No public language data")
    counts = Counter(r["language"] for r in public)
    header()
    chart(counts)
    active = sorted((r for r in public if not r["archived"]),
                    key=lambda r: r["pushed_at"], reverse=True)
    projects = ["| Repository | Primary language | Last push (UTC) |", "| --- | --- | --- |"]
    for r in active[:5]:
        projects.append(f"| [{r['name']}]({r['html_url']}) | {r['language']} | {r['pushed_at'][:10]} |")

    return (Path("readme.source.md").read_text()
            .replace("{{badges}}", refresh())
            .replace("{{projects}}", "\n".join(projects)))


if __name__ == "__main__":
    Path("README.md").write_text(render(repositories()))
