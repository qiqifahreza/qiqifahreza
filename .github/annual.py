"""Public profile metrics for the rolling year, including today (UTC)."""
from base64 import b64encode
from datetime import datetime, timedelta, timezone
import json
from math import cos, sin, tau
import subprocess
from urllib.request import urlopen

QUERY = """query($login: String!, $start: DateTime!, $end: DateTime!) {
  user(login: $login) {
    name
    avatarUrl(size: 240)
    contributionsCollection(from: $start, to: $end) {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar { totalContributions }
    }
  }
}"""


def fetch(owner):
    now = datetime.now(timezone.utc)
    start = now.date() - timedelta(days=364)
    raw = subprocess.check_output([
        "gh", "api", "graphql", "-f", "query=" + QUERY, "-f", "login=" + owner,
        "-f", f"start={start}T00:00:00Z", "-f", now.strftime("end=%Y-%m-%dT%H:%M:%SZ")
    ])
    user = json.loads(raw)["data"]["user"]
    with urlopen(user["avatarUrl"], timeout=30) as response:
        mime = response.headers.get_content_type()
        if mime not in ("image/png", "image/jpeg", "image/webp"):
            raise ValueError("Unsupported avatar format")
        avatar = f"data:{mime};base64," + b64encode(response.read()).decode()
    data = user["contributionsCollection"]
    total = data["contributionCalendar"]["totalContributions"]
    commits = data["totalCommitContributions"]
    prs = data["totalPullRequestContributions"]
    name = " ".join((user["name"] or "").split()) or owner
    return avatar, (commits, prs, total - commits - prs), name


def portrait(src):
    return f'''<g xmlns:xlink="http://www.w3.org/1999/xlink">
<clipPath id="portrait"><circle r="46"/></clipPath>
<image x="-46" y="-46" width="92" height="92" clip-path="url(#portrait)" xlink:href="{src}"/>
<circle r="47" fill="none" stroke="#ffda81" stroke-width="2.5"/></g>'''


# Rotate in the circular plane before projecting into an ellipse. Each depth
# layer uses the same clock so the coloured sides stay aligned with the top.
STYLE = """<style>
@media (prefers-reduced-motion:no-preference) {
  .pie-turn {animation:pie-turn 30s linear infinite; transform-origin:0 0}
  @keyframes pie-turn {to{transform:rotate(360deg)}}
  .year-count {animation:year-count 2.4s steps(72,end) both}
  @keyframes year-count {from{transform:translateY(1584px)}to{transform:translateY(0)}}
}
</style>"""


def counter(y, readings):
    # Final row at y=0 also works in static renderers and reduced-motion mode.
    rows = ''.join(f'<text x="66" y="{17+22*(i-72)}">{v}</text>'
                   for i, v in enumerate(readings))
    return (f'<svg x="300" y="{y-17}" width="70" height="22" overflow="hidden">'
            f'<g class="year-count" text-anchor="end" fill="#fff2bf">{rows}</g></svg>')


def chart(values):
    total = sum(values)
    colors = ["#62d5ff", "#ffcf61", "#be9aff"]
    sides = ["#106aa9", "#ba7115", "#654aaf"]
    body = [STYLE, '<g xmlns:xlink="http://www.w3.org/1999/xlink" transform="translate(77 61)">']
    for layer, palette in [('wall', sides), ('top', colors)]:
        angle = 1.28
        body.append(f'<defs><g id="pie-{layer}">')
        for n, color in zip(values, palette):
            if not n:
                continue
            end = angle + tau*n/total
            if n == total:
                body.append(f'<circle r="70" fill="{color}"/>')
            else:
                path = (f'M0 0L{70*cos(angle):.3f} {70*sin(angle):.3f}'
                        f'A70 70 0 {int(n*2>total)} 1 {70*cos(end):.3f} {70*sin(end):.3f}Z')
                stroke = "#092439" if layer == "top" else color
                body.append(f'<path fill="{color}" stroke="{stroke}" stroke-width="1" d="{path}"/>')
            angle = end
        body.append('</g></defs>')
        for depth in (range(12, 0, -1) if layer == "wall" else [0]):
            body.append(f'<g transform="translate(0 {depth}) scale(1 {41/70})">'
                        f'<g class="pie-turn"><use xlink:href="#pie-{layer}"/></g></g>')
    if not total:
        body.append('<ellipse rx="70" ry="41" fill="#244b64"/>')
    body.append('</g><g font-size="16" font-weight="bold">')
    frames = []
    for step in range(73):
        parts = [round(v*step/72) for v in values]
        frames.append([*parts, sum(parts), f"{sum(parts)/365:.2f}"])
    labels = ["Commits", "Pull requests", "Other", "Total / 365d", "Avg / day"]
    for i, (label, readings) in enumerate(zip(labels, zip(*frames))):
        y = 24+22*i
        if i < 3:
            body.append(f'<circle cx="161" cy="{y-5}" r="5" fill="{colors[i]}"/>')
        body.append(f'<text x="174" y="{y}">{label}</text>')
        body.append(counter(y, readings))
    return "".join(body) + "</g>"
