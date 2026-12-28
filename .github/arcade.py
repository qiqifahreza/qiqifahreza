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
.load{transform-box:fill-box;transform-origin:left;animation:load 8s ease-out infinite}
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
    return f'''<path fill="{color}" d="M-24 26V-4H-20V-16H-16V-20H-8V-24H8V-20H16V-16H20V-4H24V26H20V22H16V18H12V22H8V26H4V20H-4V26H-8V22H-12V18H-16V22H-20V26Z"/>
<path fill="white" d="M-17 -12H-13V-15H-5V-12H-2V-2H-5V1H-13V-2H-17Z M3 -12H7V-15H15V-12H18V-2H15V1H7V-2H3Z"/>
<path fill="#075bb8" d="M-17 -9H-9V-2H-17ZM3 -9H11V-2H3Z"/>
<text y="18" text-anchor="middle" font-weight="bold" font-size="21" style="stroke:#03192d;stroke-width:3;fill:white">{letter}</text>'''


def pacman():
    # Adapt the supplied pixel row, facing right along the terminal track.
    return '''<g fill="#fff600" shape-rendering="crispEdges">
<path d="M-10 -26H10V-22H18V-18H22V-10H14V-6H4V-2H-6V2H4V6H14V10H22V18H18V22H10V26H-10V22H-18V18H-22V10H-26V-10H-22V-18H-18V-22H-10Z"/>
<path class="chomp" opacity="0" d="M-8 -3H2V-7H12V-11H22V-10H26V10H22V11H12V7H2V3H-8Z"/>
</g>'''


def header():
    css = """
.chomp{animation:chomp .32s steps(1) infinite}
@keyframes chomp{50%{opacity:1}}
.run{animation:chase 9s linear infinite}
@keyframes chase{0%,10%{transform:translateX(0)}90%,100%{transform:translateX(820px)}}
.flee{animation:escape 9s linear infinite}
@keyframes escape{0%,10%{transform:translateX(0)}90%,100%{transform:translateX(340px)}}
"""
    monsters = []
    for i in range(4):
        x = 250 + i * 86
        hit = 10 + (x-80-22)*80/480
        css += f".m{i}{{animation:catch{i} 9s linear infinite}}@keyframes catch{i}{{0%,{hit}%{{opacity:1;transform:scale(1)}}{hit+3}%,100%{{opacity:0;transform:scale(.05)}}}}"
        monsters.append(f'''<g transform="translate({x} 0)"><g class="m{i}">
<g class="hop" style="animation-delay:-{i*.15}s">
{ghost(i)}
</g></g></g>''')
    write("terminal", 332, f'''<defs><clipPath id="typing"><rect class="type" x="40" y="16" width="360" height="40"/></clipPath></defs>
<text clip-path="url(#typing)" x="40" y="44" font-size="21" fill="{GOLD}">[ OK ] Arch Linux ready</text>
<text x="36" y="121" font-weight="bold" font-size="64" letter-spacing="-3">RifkyAlFareza</text>
<text x="40" y="164" font-size="23" fill="{BLUE}">Arch Linux / Systems &amp; Software</text>
<text x="40" y="210" font-size="21" fill="{GOLD}">[qiqi@arch ~]$ ./sudo-run</text>
<rect class="pulse" x="366" y="192" width="12" height="21" fill="{GOLD}"/>
<rect x="22" y="232" width="916" height="80" rx="12" fill="#04192e" stroke="{GOLD}"/>
<path d="M46 274H915" stroke="#487593" stroke-dasharray="4 14" stroke-width="4"/>
<g transform="translate(0 274)"><g class="flee">{''.join(monsters)}</g>
<g class="run"><g transform="translate(80 0)">{pacman()}</g></g></g>''', css, "header")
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

    for x, y in sorted(cells):
        move(x, route[-1][1])
        move(x, y)
        arrivals[x, y] = route[-1][2]
    move(921, route[-1][1])
    distance = route[-1][2]
    duration = distance / 112 + 4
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
@keyframes travel{{0%{{transform:translate(37px,135px);opacity:0}}5%{{opacity:1}}
{''.join(frames)}
94%{{opacity:1}}100%{{opacity:0;transform:translate({route[-1][0]}px,{route[-1][1]}px)}}}}
.face{{animation:turn {duration}s steps(1) infinite}}
@keyframes turn{{{''.join(turns)}}}
.chomp{{animation:chew .24s steps(1) infinite}}
@keyframes chew{{50%{{opacity:1}}}}
"""
    for i, point in enumerate(cells):
        hit = (1+arrivals[point]/112)*100/duration
        css += f".dot{i}{{animation:eat{i} {duration}s linear infinite}}@keyframes eat{i}{{0%,{hit:.3f}%{{opacity:1}}{hit+.4:.3f}%,94%{{opacity:0}}100%{{opacity:1}}}}\n"
    sprites = [f'<g class="cast"><g class="face"><g transform="scale(.48)">{pacman()}</g></g></g>']
    for i in range(4):
        sprites.append(f'<g class="cast" style="animation-delay:{(i+1)*.33}s"><g transform="scale(.54)">{ghost(i)}</g></g>')
    return '<style>'+css+'}</style>'+''.join(reversed(sprites))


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
<rect class="load" x="573" y="{y-14}" width="{246*n/total:.2f}" height="13" rx="6" fill="{color}"/>
<text x="924" y="{y}" text-anchor="end" font-size="22" fill="{color}">{n/total:.1%}</text>'''
    write("languages",height,body,".ring{animation:draw 8s ease-out infinite}@keyframes draw{0%{stroke-dashoffset:635}28%,100%{stroke-dashoffset:0}}")
