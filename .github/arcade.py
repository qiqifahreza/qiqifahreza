"""Animated, self-contained SVGs for the profile dashboard."""
from html import escape
from pathlib import Path
from batik import background

ROOT = Path(".github/assets")
GOLD = "#ffda81"
BLUE = "#65d7ff"
MOTION = """
.pulse{animation:pulse 1.6s steps(2) infinite}
@keyframes pulse{50%{opacity:.22}}
.type{animation:type 8s steps(20) infinite}
@keyframes type{0%{width:0}30%,95%{width:360px}}
.jaw{animation:bite .35s ease-in-out infinite alternate}
@keyframes bite{to{transform:translateY(-12px)}}
.hop{animation:hop .48s ease-in-out infinite alternate}
@keyframes hop{to{transform:translateY(-6px)}}
.load{transform-box:fill-box;transform-origin:left;animation:load 5s ease-out infinite}
@keyframes load{0%{transform:scaleX(.02)}24%,100%{transform:scaleX(1)}}
"""


def write(name, height, body, css="", kind="chart"):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}"
 viewBox="0 0 960 {height}" font-family="monospace" fill="#fff4da">
{background(height, kind)}
<style>@media(prefers-reduced-motion:no-preference){{{MOTION}{css}}}</style>
{body}</svg>'''
    (ROOT / (name + ".svg")).write_text(svg)


def ghost(i):
    letter = "SUDO"[i]
    color = ["#ef0010", "#0aade1", "#ff8900", "#f69eb8"][i]
    return f'''<path fill="{color}" stroke="#000" stroke-width="4" paint-order="stroke" d="M-24 26V-4H-20V-16H-16V-20H-8V-24H8V-20H16V-16H20V-4H24V26H20V22H16V18H12V22H8V26H4V20H-4V26H-8V22H-12V18H-16V22H-20V26Z"/>
<path fill="white" d="M-17 -12H-13V-15H-5V-12H-2V-2H-5V1H-13V-2H-17Z M3 -12H7V-15H15V-12H18V-2H15V1H7V-2H3Z"/>
<path fill="#075bb8" d="M-17 -9H-9V-2H-17ZM3 -9H11V-2H3Z"/>
<text y="18" text-anchor="middle" font-weight="bold" font-size="21" style="stroke:#03192d;stroke-width:3;fill:white">{letter}</text>'''


def pacman():
    # Adapt the supplied pixel row, facing right along the terminal track.
    return '''<g fill="#fff600" stroke="#000" stroke-width="4" paint-order="stroke" shape-rendering="crispEdges">
<path d="M-10 -26H10V-22H18V-18H22V-10H14V-6H4V-2H-6V2H4V6H14V10H22V18H18V22H10V26H-10V22H-18V18H-22V10H-26V-10H-22V-18H-18V-22H-10Z"/>
<path class="chomp" opacity="0" d="M-10 -26H10V-22H18V-18H22V-10H26V10H22V18H18V22H10V26H-10V22H-18V18H-22V10H-26V-10H-22V-18H-18V-22H-10Z"/>
</g>'''


def header():
    css = """
.chomp{animation:chomp .32s steps(1) infinite}
@keyframes chomp{50%{opacity:1}}
"""
    monsters = "".join(
        f'<g transform="translate({665+i*73} 272)"><g class="hop" style="animation-delay:-{i*.15}s">{ghost(i)}</g></g>'
        for i in range(4)
    )
    write("sudo-header", 332, f'''<defs><clipPath id="typing"><rect class="type" x="40" y="16" width="360" height="40"/></clipPath></defs>
<text clip-path="url(#typing)" x="40" y="44" font-size="21" fill="{GOLD}">[ OK ] Arch Linux ready</text>
<text x="36" y="121" font-weight="bold" font-size="64" letter-spacing="-3">RifkyAlFareza</text>
<text x="40" y="164" font-size="23" fill="{BLUE}">Arch Linux / Systems &amp; Software</text>
<text x="40" y="210" font-size="21" fill="{GOLD}">[qiqi@arch ~]$ ./sudo-run</text>
<rect class="pulse" x="366" y="192" width="12" height="21" fill="{GOLD}"/>
<g transform="translate(570 270) scale(1.12)">{pacman()}</g>
<path class="pulse" d="M611 270h17" stroke="{GOLD}" stroke-width="5" stroke-dasharray="5 7"/>
{monsters}''', css, "header")
    write("footer", 94, f'''<text x="36" y="56" font-size="25" fill="{GOLD}">[qiqi@arch ~]$ exit</text>
<rect class="pulse" x="336" y="36" width="12" height="23" fill="{BLUE}"/>
<text x="920" y="56" font-size="24" text-anchor="end">Thanks for visiting!</text>
<rect class="load" x="36" y="73" width="884" height="3" fill="{BLUE}"/>''')


def projects(active):
    rows = ["| Repository | Primary language | Last push (UTC) |", "| :--- | :--- | ---: |"]
    for repo in active[:5]:
        rows.append(f"| **[{repo['name']}]({repo['html_url']})** | `{repo['language']}` | {repo['pushed_at'][:10]} |")
    return "\n".join(rows)


def chase(cells):
    # Move along grid lines. Use the same clock for the sprites and the cells.
    route = [(37, 135, 0)]
    arrivals = {}

    def move(x, y):
        a, b, distance = route[-1]
        if (a, b) != (x, y):
            route.append((x, y, distance + abs(a-x) + abs(b-y)))

    # Sweep each active week from the nearer end. Register every square
    # on first contact, including those crossed while turning into a week.
    columns = {}
    for x, y in cells:
        columns.setdefault(x, []).append(y)
    for x, rows in sorted(columns.items()):
        entry = route[-1][1]
        move(x, entry)
        for y in sorted(rows, reverse=entry > (min(rows)+max(rows))/2):
            move(x, y)
    move(max(921, route[-1][0]), route[-1][1])
    targets = set(cells)
    for (x, y, d), (u, v, end) in zip(route, route[1:]):
        for k in range(0, end-d+1, 17):
            point = (x+k if u>x else x, y+k if v>y else y-k if v<y else y)
            if point in targets:
                arrivals.setdefault(point, d+k)
    assert arrivals.keys() == targets
    distance = route[-1][2]
    duration = distance / 112 + 4
    reset = 100 - 1.5*100/duration
    frames = []
    turns = []
    for j, (x, y, d) in enumerate(route):
        pct = (1+d/112)*100/duration
        frames.append(f"{pct:.3f}%{{transform:translate({x}px,{y}px)}}")
        if j+1 < len(route):
            next_y = route[j+1][1]
            angle = 90 if next_y > y else -90 if next_y < y else 0
            turns.append(f"{pct:.3f}%{{transform:rotate({angle}deg)}}")
    css = f"""
.cast{{opacity:0}}
@media(prefers-reduced-motion:no-preference){{
.cast{{animation:travel {duration}s linear infinite}}
@keyframes travel{{0%{{transform:translate(37px,135px);opacity:0}}{50/duration:.3f}%{{opacity:1}}
{''.join(frames)}
{reset:.3f}%{{opacity:1}}100%{{opacity:0;transform:translate({route[-1][0]}px,{route[-1][1]}px)}}}}
.face{{animation:turn {duration}s steps(1) infinite}}
@keyframes turn{{{''.join(turns)}}}
.chomp{{animation:chew .24s steps(1) infinite}}
@keyframes chew{{50%{{opacity:1}}}}
"""
    for i, point in enumerate(cells):
        hit = (1+arrivals[point]/112)*100/duration
        css += f".dot{i}{{animation:eat{i} {duration}s linear infinite}}@keyframes eat{i}{{0%,{hit:.3f}%{{opacity:1}}{hit+5/duration:.3f}%,{reset:.3f}%{{opacity:0}}100%{{opacity:1}}}}\n"
    # One scrolling score strip, synchronized with the cell animations.
    score = ['<svg x="700" y="10" width="230" height="32" overflow="hidden"><g class="score">']
    steps = ["0%{transform:translateY(0)}"]
    for n, d in enumerate([0]+sorted(arrivals.values())):
        score.append(f'<text x="228" y="{23+n*32}" font-size="18" text-anchor="end">Eaten  {n} / {len(cells)}</text>')
        if n:
            steps.append(f"{(1+d/112)*100/duration:.3f}%{{transform:translateY(-{32*n}px)}}")
    css += f".score{{animation:count {duration}s steps(1) infinite}}@keyframes count{{{''.join(steps)}100%{{transform:translateY(0)}}}}"
    score.append('</g></svg>')
    sprites = [f'<g class="cast"><g class="face"><g transform="scale(.48)">{pacman()}</g></g></g>']
    for i in range(4):
        sprites.append(f'<g class="cast" style="animation-delay:{(i+1)*.33}s"><g transform="scale(.54)">{ghost(i)}</g></g>')
    return '<style>'+css+'}</style>'+''.join(score)+''.join(reversed(sprites))


def stats(days, counts):
    total = sum(counts.values())
    active = sum(bool(level) for level in days.values())
    colors = [BLUE, GOLD, "#cbb0ff", "#fe9db6", "#92f2bc", "#ffac79", "#9feaff", "#f6a4ff", "#bbde70"]
    height = max(380, 106 + len(counts)*40)
    mid = height//2
    body = f'''<rect x="20" y="20" width="334" height="{height-40}" rx="15" fill="#061d33" stroke="#427e9c"/>
<text x="187" y="65" text-anchor="middle" font-size="23" fill="{GOLD}">~/activity</text>
<circle cx="187" cy="{mid}" r="101" stroke="#163955" stroke-width="18" fill="none"/>
<circle cx="187" cy="{mid}" r="101" transform="rotate(-90 187 {mid})" stroke="{BLUE}" stroke-width="18" stroke-linecap="round" fill="none" stroke-dasharray="{634.6*active/len(days):.2f} 635" class="ring"/>
<text x="187" y="{mid+5}" text-anchor="middle" font-size="56">{active}</text>
<text x="187" y="{mid+38}" text-anchor="middle" font-size="20">active days</text>
<text x="187" y="{height-48}" text-anchor="middle" font-size="19" fill="{GOLD}">Last {len(days)} days</text>
<text x="389" y="58" font-size="23" fill="{GOLD}">~/languages</text>
<text x="924" y="58" text-anchor="end" font-size="21">{total} repos</text>'''
    for i,(lang,n) in enumerate(counts.most_common()):
        y = 99+i*40
        color = colors[i%len(colors)]
        body += f'''<text x="389" y="{y}" font-size="{min(22,265//len(lang))}">{escape(lang)}</text>
<rect x="573" y="{y-14}" width="246" height="13" rx="6" fill="#254562"/>
<rect class="load" style="animation-delay:-{i*.12}s" x="573" y="{y-14}" width="{246*n/total:.2f}" height="13" rx="6" fill="{color}"/>
<text x="924" y="{y}" text-anchor="end" font-size="22" fill="{color}">{n/total:.1%}</text>'''
    write("languages",height,body,".ring{animation:draw 8s ease-out infinite}@keyframes draw{0%{stroke-dashoffset:635}28%,100%{stroke-dashoffset:0}}")
