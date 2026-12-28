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


def render(repos):
    public = [r for r in repos if not r["private"] and not r["fork"]
              and r["name"] != "qiqifahreza" and r["language"]]
    if not public:
        raise ValueError("No public language data")
    counts = Counter(r["language"] for r in public)
    languages = ["| Bahasa | Repositori | Persentase |", "| --- | ---: | ---: |"]
    for lang, n in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        languages.append(f"| {lang} | {n} | {n / len(public):.1%} |")

    active = sorted((r for r in public if not r["archived"]),
                    key=lambda r: r["pushed_at"], reverse=True)
    projects = ["| Repositori | Bahasa utama | Push terakhir (UTC) |", "| --- | --- | --- |"]
    for r in active[:5]:
        projects.append(f"| [{r['name']}]({r['html_url']}) | {r['language']} | {r['pushed_at'][:10]} |")

    return (Path("readme.source.md").read_text()
            .replace("{{projects}}", "\n".join(projects))
            .replace("{{languages}}", "\n".join(languages))
            .replace("{{count}}", str(len(public))))


if __name__ == "__main__":
    Path("README.md").write_text(render(repositories()))
