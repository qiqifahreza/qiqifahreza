from batik import FONT, background
"""Self-contained SVG panels for GitHub's image renderer."""
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from textwrap import wrap
from html import escape, unescape
from urllib.request import urlopen

ASSETS = Path(".github/assets")
STYLE = """<style>
@media (prefers-reduced-motion:no-preference){
 .float{animation:float 2.6s ease-in-out infinite}
 .edge{animation:trace 5.5s linear infinite}
 .led{animation:pulse 1.8s ease-in-out infinite}
 @keyframes float{50%{transform:translateY(-5px)}}
 @keyframes trace{to{stroke-dashoffset:-1181.24}}
 @keyframes pulse{50%{opacity:.32}}
}
</style>"""


def png(url):
    with urlopen(url, timeout=25) as response:
        data = response.read(2000001)
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) > 2000000:
        raise ValueError(f"Expected a PNG from {url}")
    return "data:image/png;base64," + b64encode(data).decode()


COLUMNS = 3


def rows(count):
    return (count + COLUMNS - 1) // COLUMNS


def grid(index, count):
    row, col = divmod(index, COLUMNS)
    occupied = min(COLUMNS, count - row*COLUMNS)
    return 20 + 310*col + 155*(COLUMNS-occupied), row


def panel(badges):
    names = "Linux Debian Android Bash PowerShell Kotlin Java Python TypeScript Git".split()
    urls = [f"https://raw.githubusercontent.com/github/explore/main/topics/{n.lower()}/{n.lower()}.png" for n in names]
    with ThreadPoolExecutor(max_workers=4) as pool:
        icons = list(pool.map(png, urls + [url for url, _ in badges]))
    mobile_panel(names, badges, icons)
    height = 179 + 98*rows(len(badges))
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="960" height="{height}" viewBox="0 0 960 {height}" font-family="{FONT}" fill="#fff4dd">
{STYLE}
{background(height, "tools")}
<text x="20" y="28" font-size="19" fill="#65d6ff">~/tools</text>
<text x="940" y="28" text-anchor="end" font-size="17">Systems · Automation · Development</text>''']
    for i, name in enumerate(names):
        out.append(f'''<g transform="translate({57+94*i} 70)">
<circle r="30" fill="#102c42" stroke="#e6b953" stroke-width="2"/>
<circle r="30" class="edge" style="animation-delay:-{i*.47}s" fill="none" stroke="#65d6ff" stroke-width="3" stroke-dasharray="27 161.5"/>
<g class="float" style="animation-delay:-{i*.31}s"><image x="-19" y="-17" width="38" height="38" xlink:href="{icons[i]}"/></g>
<text text-anchor="middle" y="54" font-size="{min(16,145//len(name))}">{name}</text></g>''')
    out.append(f'''<path d="M20 137H940" stroke="#527991"/>
<text x="20" y="162" font-size="19" fill="#ffda81">~/achievements</text>
<text x="940" y="162" text-anchor="end" font-size="17">{len(badges)} unlocked</text>''')
    for i,(url,label) in enumerate(badges):
        x,row = grid(i,len(badges))
        tier = next((t.title() for t in ("bronze","silver","gold") if f"-{t}-" in url), "Unlocked")
        out.append(f'''<g transform="translate({x} {174+98*row})">
<rect width="300" height="87" rx="12" fill="#102c42" stroke="#c79540"/>
<rect width="300" height="87" rx="12" fill="none" class="edge" stroke="#ffda81" stroke-width="2" stroke-dasharray="46 249.31"/>
<g class="float" style="animation-delay:-{i*.6}s"><image x="8" y="9" width="74" height="74" xlink:href="{icons[len(names)+i]}"/></g>
<text x="94" y="39" font-size="{min(22,300//len(label))}" font-weight="bold">{label}</text>
<text x="94" y="64" font-size="17" fill="#ffda81">{tier}</text></g>''')
    (ASSETS / "tools.svg").write_text("\n".join(out+["</svg>"]))


def mobile_panel(names, badges, icons):
    labels = [wrap(unescape(label), width=12) for _, label in badges]
    lines = max(map(len, labels), default=1)
    pitch = 258 + 46*lines
    height = 1070 + rows(len(badges))*pitch
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="960" height="{height}" viewBox="0 0 960 {height}" font-family="{FONT}" fill="#fff4dd">
{STYLE}
{background(height, "tools")}
<text x="40" y="75" font-size="48" fill="#65d6ff">~/tools</text>''']
    for row, group in enumerate([names[:4], names[4:7], names[7:]]):
        for col, name in enumerate(group):
            i = names.index(name)
            x = (col+.5)*936/len(group)+12
            out.append(f'''<g transform="translate({x} {205+270*row})">
<circle r="89" fill="#102c42" stroke="#e6b953" stroke-width="4"/>
<circle r="89" class="edge" style="animation-delay:-{i*.47}s" fill="none" stroke="#65d6ff" stroke-width="7" stroke-dasharray="80 479.2"/>
<g class="float" style="animation-delay:-{i*.31}s"><image x="-58" y="-56" width="116" height="116" xlink:href="{icons[i]}"/></g>
<text text-anchor="middle" y="147" font-size="42">{name}</text></g>''')
    out.append(f'''<path d="M36 940H924" stroke="#527991" stroke-width="3"/>
<text x="40" y="1020" font-size="48" fill="#ffda81">~/achievements</text>
<text x="920" y="1020" font-size="36" text-anchor="end">{len(badges)} unlocked</text>''')
    for i,(url,label) in enumerate(badges):
        tier = next((t.title() for t in ("bronze","silver","gold") if f"-{t}-" in url), "Unlocked")
        x,row = grid(i,len(badges))
        title = "".join(
            f'<text x="150" y="{200+23*(lines-len(labels[i]))+46*j}" font-size="{min(42,390//len(line))}" font-weight="bold">{escape(line)}</text>'
            for j,line in enumerate(labels[i])
        )
        out.append(f'''<g transform="translate({x} {1056+row*pitch})" text-anchor="middle">
<rect width="300" height="{pitch-16}" rx="24" fill="#102c42" stroke="#c79540" stroke-width="3"/>
<rect width="300" height="{pitch-16}" rx="24" fill="none" class="edge" stroke="#ffda81" stroke-width="5" stroke-dasharray="95 200"/>
<g class="float" style="animation-delay:-{i*.6}s"><image x="78" y="12" width="144" height="144" xlink:href="{icons[len(names)+i]}"/></g>
{title}
<text x="150" y="{pitch-46}" font-size="37" fill="#ffda81">{tier}</text></g>''')
    (ASSETS / "mobile-tools.svg").write_text("\n".join(out+["</svg>"]))
