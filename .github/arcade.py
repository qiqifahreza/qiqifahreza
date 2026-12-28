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
.run{animation:run 9s linear infinite}
@keyframes run{0%,10%{transform:translateX(0)}90%,100%{transform:translateX(910px)}}
.flee{animation:flee 9s linear infinite}
@keyframes flee{0%,10%{transform:translateX(0)}90%,100%{transform:translateX(410px)}}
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


def robot():
    return '''<path fill="#52dfff" d="M-32 -9H-6V-5H-32ZM-42 2H-9V6H-42ZM-30 12H-5V16H-30Z"/>
<path fill="#ffd474" stroke="#03192d" stroke-width="3" d="M-17 -18H9L23 -8H6V9H-17L-24 0Z"/>
<path fill="#08233b" d="M-13 -12H6V-3H-13Z"/><path fill="#83faff" d="M-3 -11H3V-4H-3Z"/>
<path class="jaw" fill="#ffae3f" stroke="#03192d" stroke-width="2" d="M-16 8H12L23 4V13L10 18H-16Z"/>'''


def header():
    css = ""
    monsters = []
    for i, (letter, color) in enumerate(zip("SUDO", ["#ff8998", BLUE, "#bca4ff", "#94f7bb"])):
        x = 250 + i * 86
        hit = 10 + (x-80-20)*80/500
        css += f".m{i}{{animation:catch{i} 9s linear infinite}}@keyframes catch{i}{{0%,{hit}%{{opacity:1}}{hit+1}%,100%{{opacity:0}}}}"
        monsters.append(f'''<g transform="translate({x} 0)"><g class="m{i}">
<g class="hop" style="animation-delay:-{i*.15}s">
<path fill="{color}" stroke="#051a32" stroke-width="2" d="M-23 -26L-9 -17H9L23 -26L20 -8L26 5L20 18H12V23H4V18H-4V23H-12V18H-20L-26 5L-20 -8Z"/>
<path fill="#071d32" d="M-13 -12H-6V-7H-13ZM6 -12H13V-7H6Z"/>
<text y="14" text-anchor="middle" font-weight="bold" font-size="23" style="stroke:none;fill:#03192d">{letter}</text>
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
<g class="run"><g transform="translate(80 0)">{robot()}</g></g></g>''', css, "header")
    write("footer", 94, f'''<text x="36" y="56" font-size="25" fill="{GOLD}">[qiqi@arch ~]$ exit</text>
<rect class="pulse" x="336" y="36" width="12" height="23" fill="{BLUE}"/>
<text x="920" y="56" font-size="24" text-anchor="end">Thanks for visiting!</text>
<rect class="load" x="36" y="73" width="884" height="3" fill="{BLUE}"/>''')


def projects(active):
    links = []
    for i, repo in enumerate(active[:5]):
        name = repo["name"]
        label = name if len(name) <= 34 else name[:31]+"..."
        lang = escape(repo["language"] or "Other")
        date = repo["pushed_at"][:10]
        color = [BLUE, GOLD, "#a0f7bc", "#d6adff", "#ffabab"][i]
        write(f"project-{i}", 132, f'''<rect x="14" y="11" width="932" height="110" rx="12" fill="#061c31" fill-opacity=".75" stroke="#49718c"/>
<rect x="30" y="28" width="5" height="76" rx="2" fill="{color}"/>
<text x="56" y="57" font-size="30" font-weight="bold">{escape(label)}</text>
<text x="907" y="55" text-anchor="end" font-size="25" fill="{GOLD}">★ {repo['stargazers_count']}</text>
<circle class="pulse" cx="65" cy="91" r="7" fill="{color}"/>
<text x="85" y="99" font-size="24" fill="{color}">{lang}</text>
<text x="910" y="99" text-anchor="end" font-size="24">Pushed {date} UTC</text>''')
        links.append(f'<a href="{repo["html_url"]}"><img width="100%" src=".github/assets/project-{i}.svg" alt="{escape(name)} · {lang} · {date}"></a>')
    return "\n\n".join(links)


def explorer(days):
    # Follow the highest activity cell of each week with a pixel scout.
    weeks = {}
    for day, level in sorted(days.items()):
        col, row = divmod((day-min(days)).days + (min(days).weekday()+1)%7, 7)
        if level and (col not in weeks or level > weeks[col][0]):
            weeks[col] = level, row
    points = [(37+i*17, 84+17*weeks.get(i,(0,3))[1]) for i in range(col+1)]
    frames = "".join(f"{100*i/col:.2f}%{{transform:translate({x}px,{y}px)}}" for i,(x,y) in enumerate(points))
    return f'''<style>@media(prefers-reduced-motion:no-preference){{.scout{{animation:route 18s linear infinite;opacity:1}}@keyframes route{{{frames}}}}}</style>
<g class="scout" opacity="0"><g transform="scale(.53)">{robot()}</g></g>'''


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
