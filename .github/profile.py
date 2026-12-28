from arcade import projects
from visuals import refresh
"""Render the profile from public GitHub repositories."""
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


REPOSITORY = os.getenv("GITHUB_REPOSITORY", "qiqifahreza/qiqifahreza")
OWNER, REPO = REPOSITORY.split("/")


def repositories():
    for page in range(1, 1001):
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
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
              and r["name"].lower() != REPO.lower() and r["language"]]
    if not public:
        raise ValueError("No public language data")
    counts = Counter(r["language"] for r in public)
    active = sorted((r for r in public if not r["archived"]),
                    key=lambda r: r["pushed_at"], reverse=True)
    name, badges = refresh(counts, OWNER)
    return (Path("readme.source.md").read_text()
            .replace("{{username}}", OWNER)
            .replace("{{repository}}", REPOSITORY)
            .replace("{{badges}}", badges)
            .replace("{{projects}}", projects(active))
            .replace("{{display_name}}", escape(name)))


if __name__ == "__main__":
    Path("README.md").write_text(render(repositories()))
