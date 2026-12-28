from batik import background
"""Self-contained SVG panels for GitHub's image renderer."""
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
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


def panel(items, awards=False):
    cols, step, size = (3, 215, 112) if awards else (5, 150, 58)
    rows = (len(items) + cols - 1) // cols
    height = rows * step + 90
    name = "achievements" if awards else "tools"
    accent = "#ffd582" if awards else "#65d6ff"
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="960" height="{height}" viewBox="0 0 960 {height}" font-family="monospace">
{STYLE}
{background(height, name)}
<circle class="led" cx="36" cy="35" r="6" fill="{accent}"/>
<text x="56" y="42" font-size="21" fill="#fff1d4">~/{name}</text>''']
    if awards:
        out.append(f'<text x="930" y="42" text-anchor="end" fill="{accent}" font-size="19">{len(items):02} unlocked</text>')
    else:
        logo = png("https://archlinux.org/static/logos/archlinux-logo-light-90dpi.png")
        out.append(f'<image x="790" y="11" width="140" height="46" xlink:href="{logo}"/>')
    with ThreadPoolExecutor(max_workers=4) as pool:
        images = list(pool.map(png, [url for url, label in items]))
    for i, ((url, label), image) in enumerate(zip(items, images)):
        row, col = divmod(i, cols)
        width = 912 // cols
        count = min(cols, len(items) - row * cols)
        x = 480 + (col - (count - 1) / 2) * width
        y = 66 + row * step
        frame = f'x="{-width//2+6}" y="0" width="{width-12}" height="{step-12}" rx="13"'
        shape = "rect" if awards else "circle"
        if not awards:
            frame = 'cx="0" cy="50" r="47"'
        delay = f'style="animation-delay:-{i*.47:.2f}s"'
        font = min(21, int((width-34) / (.62 * len(label))))
        out.append(f'''<g transform="translate({x} {y})">
<{shape} {frame} fill="#102c42" stroke="#e6b953" stroke-width="2"/>
<{shape} {frame} class="edge" {delay} fill="none" stroke="{accent}" stroke-width="3" stroke-dasharray="36 259.31"/>
<g class="float" {delay}><image x="{-size//2}" y="{18 if awards else 23}" width="{size}" height="{size}" xlink:href="{image}"/></g>
<text text-anchor="middle" y="{step-60 if awards else 126}" font-size="{font}" fill="#fff4dd">{label}</text></g>''')
        if awards:
            tier = next((t.title() for t in ("bronze", "silver", "gold") if f"-{t}-" in url), "Unlocked")
            out.append(f'<text x="{x}" y="{y+184}" text-anchor="middle" font-size="18" fill="{accent}">{tier}</text>')
    (ASSETS / f"{name}.svg").write_text("\n".join(out + ["</svg>"]))


def tools():
    names = "Linux Debian Android Bash PowerShell Kotlin Java Python TypeScript Git".split()
    panel([(f"https://raw.githubusercontent.com/github/explore/main/topics/{n.lower()}/{n.lower()}.png", n)
           for n in names])
