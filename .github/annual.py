"""Public profile metrics for the rolling year, including today (UTC)."""
from base64 import b64encode
from datetime import datetime, timedelta, timezone
import json
from math import cos, sin, tau
import subprocess
from urllib.request import urlopen

QUERY = """query($start: DateTime!, $end: DateTime!) {
  user(login: "qiqifahreza") {
    avatarUrl(size: 240)
    contributionsCollection(from: $start, to: $end) {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar { totalContributions }
    }
  }
}"""


def fetch():
    now = datetime.now(timezone.utc)
    start = now.date() - timedelta(days=364)
    raw = subprocess.check_output([
        "gh", "api", "graphql", "-f", "query=" + QUERY,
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
    return avatar, (commits, prs, total - commits - prs)


def portrait(src):
    return f'''<g xmlns:xlink="http://www.w3.org/1999/xlink">
<clipPath id="portrait"><circle r="46"/></clipPath>
<image x="-46" y="-46" width="92" height="92" clip-path="url(#portrait)" xlink:href="{src}"/>
<circle r="47" fill="none" stroke="#ffda81" stroke-width="2.5"/></g>'''


def chart(values):
    total = sum(values)
    colors = ["#62d5ff", "#ffcf61", "#be9aff"]
    sides = ["#106aa9", "#ba7115", "#654aaf"]
    body = ['<g transform="translate(77 61)">']
    angle = 1.28
    for depth, palette in [(12, sides), (0, colors)]:
        for n, color in zip(values, palette):
            if not n:
                continue
            end = angle + tau*n/total
            if n == total:
                body.append(f'<ellipse cy="{depth}" rx="70" ry="41" fill="{color}"/>')
            else:
                path = (f'M0 0L{70*cos(angle):.3f} {41*sin(angle):.3f}'
                        f'A70 41 0 {int(n*2>total)} 1 {70*cos(end):.3f} {41*sin(end):.3f}Z')
                if depth:
                    body.append(f'<path fill="{color}" d="M{70*cos(angle):.3f} {41*sin(angle):.3f}A70 41 0 {int(n*2>total)} 1 {70*cos(end):.3f} {41*sin(end):.3f}v12A70 41 0 {int(n*2>total)} 0 {70*cos(angle):.3f} {41*sin(angle)+12:.3f}Z"/>')
                else:
                    body.append(f'<path fill="{color}" stroke="#092439" stroke-width="1" d="{path}"/>')
            angle = end
    if not total:
        body.append('<ellipse rx="70" ry="41" fill="#244b64"/>')
    body.append('</g><g font-size="16" font-weight="bold">')
    for i,(label, value) in enumerate(zip(["Commits", "Pull requests", "Other", "Total / 365d", "Avg / day"], [*values,total,f"{total/365:.2f}"])):
        y = 24+22*i
        if i < 3:
            body.append(f'<circle cx="161" cy="{y-5}" r="5" fill="{colors[i]}"/>')
        body.append(f'<text x="174" y="{y}">{label}</text><text x="366" y="{y}" text-anchor="end" fill="#fff2bf">{value}</text>')
    return "".join(body) + "</g>"
