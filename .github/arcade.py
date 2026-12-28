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


def header(days):
    css = """
.chomp{animation:chomp .32s steps(1) infinite}
@keyframes chomp{50%{opacity:1}}
"""
    monsters = "".join(
        f'<g transform="translate({665+i*73} 272)"><g class="hop" style="animation-delay:-{i*.15}s">{ghost(i)}</g></g>'
        for i in range(4)
    )
    recent = [int(bool(days[d])) for d in sorted(days)[-28:]]
    bars = "".join(
        f'<rect x="{599+i*12}" y="{88-27*v}" width="8" height="{8+27*v}" rx="2" fill="{BLUE if v else "#48708d"}"/>'
        for i, v in enumerate(recent))
    write("mobile-sudo-header", 420, f'''<text x="36" y="99" font-size="91" font-weight="bold" letter-spacing="-4">RifkyAlFareza</text>
<text x="40" y="166" font-size="46" fill="{BLUE}">Operating Systems &amp; Software</text>
<text x="40" y="249" font-size="40" fill="{GOLD}">{sum(recent)} active days / 28</text>
<g transform="translate(-187 132) scale(1.17)"><g class="load">{bars}</g></g>
<path stroke="#56829a" stroke-width="3" d="M36 285H924"/>
<text x="40" y="367" font-size="44" fill="{GOLD}">$ ./sudo-run</text>
<rect class="pulse" x="375" y="330" width="22" height="40" fill="{GOLD}"/>
<g transform="translate(487 350) scale(1.15) translate(-538 -270)">
<g transform="translate(570 270) scale(1.12)">{pacman()}</g>{monsters}</g>''', css, "header")
    write("mobile-footer", 126, f'''<text x="38" y="76" font-size="41" fill="{GOLD}">$ exit</text>
<rect class="pulse" x="206" y="43" width="20" height="37" fill="{BLUE}"/>
<text x="922" y="76" font-size="43" text-anchor="end">Thanks for visiting!</text>
<rect class="load" x="36" y="102" width="884" height="5" fill="{BLUE}"/>''')
    write("sudo-header", 184, f'''<text x="25" y="68" font-weight="bold" font-size="59" letter-spacing="-3">RifkyAlFareza</text>
<text x="28" y="107" font-size="23" fill="{BLUE}">Operating Systems &amp; Software</text>
<path stroke="#56829a" d="M28 124H934"/>
<text x="28" y="161" font-size="21" fill="{GOLD}">[qiqi@home ~]$ ./sudo-run</text>
<rect class="pulse" x="354" y="143" width="12" height="21" fill="{GOLD}"/>
<text x="599" y="42" fill="{GOLD}" font-size="18">{sum(recent)} active days / last 28</text>
<g class="load">{bars}</g>
<g transform="translate(722 155) scale(.58) translate(-538 -270)">
<g transform="translate(570 270) scale(1.12)">{pacman()}</g>
<path class="pulse" d="M611 270h17" stroke="{GOLD}" stroke-width="5" stroke-dasharray="5 7"/>
{monsters}</g>''', css, "header")
    write("footer", 62, f'''<text x="36" y="37" font-size="25" fill="{GOLD}">[qiqi@home ~]$ exit</text>
<rect class="pulse" x="336" y="17" width="12" height="23" fill="{BLUE}"/>
<text x="920" y="37" font-size="24" text-anchor="end">Thanks for visiting!</text>
<rect class="load" x="36" y="49" width="884" height="3" fill="{BLUE}"/>''')


def projects(active):
    rows = ["| Repository | Primary language | Last push (UTC) |", "| :--- | :--- | ---: |"]
    for repo in active[:5]:
        rows.append(f"| **[{repo['name']}]({repo['html_url']})** | `{repo['language']}` | {repo['pushed_at'][:10]} |")
    return "\n".join(rows)


def chase(cells, mobile=False):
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
    if mobile:
        score = ['<g transform="translate(-1460 184) scale(2)">', *score, "</g>"]
    sprites = [f'<g class="cast"><g class="face"><g transform="scale(.48)">{pacman()}</g></g></g>']
    for i in range(4):
        sprites.append(f'<g class="cast" style="animation-delay:{(i+1)*.33}s"><g transform="scale(.54)">{ghost(i)}</g></g>')
    return '<style>'+css+'}</style>'+''.join(score)+''.join(reversed(sprites))


def stats(days, counts, calendar, mobile_calendar):
    total = sum(counts.values())
    active = sum(bool(level) for level in days.values())
    colors = [BLUE, GOLD, "#cbb0ff", "#fe9db6", "#92f2bc", "#ffac79", "#9feaff", "#f6a4ff", "#bbde70"]
    height = max(440, 304 + ((len(counts)+1)//2)*32)
    body = calendar + f'''<path d="M26 243H935" stroke="#567c98"/>
<circle cx="112" cy="351" r="74" stroke="#254562" stroke-width="12" fill="#061d33"/>
<circle cx="112" cy="351" r="74" transform="rotate(-90 112 351)" stroke="{BLUE}" stroke-width="12" stroke-linecap="round" fill="none" stroke-dasharray="{465*active/len(days):.2f} 465" class="ring"/>
<text x="112" y="354" text-anchor="middle" font-size="42">{active}</text>
<text x="112" y="378" text-anchor="middle" font-size="17">active days</text>
<text x="224" y="278" font-size="21" fill="{GOLD}">~/languages</text>
<text x="930" y="278" text-anchor="end" font-size="18">{total} repositories</text>'''
    for i,(lang,n) in enumerate(counts.most_common()):
        x, y = 224+369*(i%2), 314+32*(i//2)
        color = colors[i%len(colors)]
        body += f'''<g transform="translate({x} {y})">
<text font-size="{min(20,213//len(lang))}">{escape(lang)}</text>
<rect x="138" y="-12" width="123" height="11" rx="5" fill="#254562"/>
<rect class="load" style="animation-delay:-{i*.12}s" x="138" y="-12" width="{123*n/total:.2f}" height="11" rx="5" fill="{color}"/>
<text x="337" text-anchor="end" font-size="19" fill="{color}">{n/total:.1%}</text></g>'''
    write("sudo-calendar",height,body,".ring{animation:draw 8s ease-out infinite}@keyframes draw{0%{stroke-dashoffset:465}28%,100%{stroke-dashoffset:0}}")
    mobile = f'''<text x="32" y="57" font-size="41" fill="{GOLD}">{active} active days</text>
<text x="928" y="57" text-anchor="end" font-size="37">{len(days)} days tracked</text>
<g transform="translate(0 27)">{mobile_calendar}</g>
<path d="M30 297H930" stroke="#527991" stroke-width="3"/>
<text x="32" y="370" font-size="44" fill="{GOLD}">~/languages</text>
<text x="928" y="370" font-size="37" text-anchor="end">{total} repos</text>'''
    for i,(lang,n) in enumerate(counts.most_common()):
        color = colors[i%len(colors)]
        mobile += f'''<g transform="translate(32 {447+65*i})">
<text font-size="{min(41,580//len(lang))}">{escape(lang)}</text>
<rect x="380" y="-25" width="335" height="22" rx="11" fill="#254562"/>
<rect class="load" x="380" y="-25" width="{335*n/total:.2f}" height="22" rx="11" fill="{color}"/>
<text x="896" text-anchor="end" font-size="40" fill="{color}">{n/total:.1%}</text></g>'''
    write("mobile-sudo-calendar", 425+65*len(counts), mobile)
