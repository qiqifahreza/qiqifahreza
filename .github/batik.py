"""Use the supplied monochrome artwork as an SVG luminance mask."""
from base64 import b64encode
from pathlib import Path


def background(height, kind):
    image = b64encode(Path(".github/batik.png").read_bytes()).decode()
    size = 480 if kind == "header" else 240
    opacity = {"tools": .74, "achievements": .68, "chart": .84}[kind] if kind != "header" else 1
    shade = "url(#shade)" if kind == "header" else "#031a30"
    sparks = []
    for i in range(14):
        x = 24 + (i*137+67) % 908
        y = 14 + (i*79+13) % (height-28)
        sparks.append(f'<g transform="translate({x} {y})"><path class="spark" opacity=".18" style="animation-delay:-{i*.37:.2f}s" fill="#fff9c5" d="M0 -9L1.6 -2L7 0L1.6 2L0 9L-1.6 2L-7 0L-1.6 -2Z"/></g>')
    return f'''<style>text{{paint-order:stroke;stroke:#051b30;stroke-width:3px;stroke-linejoin:round}}</style><g xmlns:xlink="http://www.w3.org/1999/xlink">
<style>@media(prefers-reduced-motion:no-preference){{
.spark{{opacity:0;animation:twinkle 3.1s ease-in-out infinite}}
@keyframes twinkle{{0%,68%,100%{{opacity:0;transform:scale(.1)}}84%{{opacity:.88;transform:scale(1) rotate(45deg)}}}}
.gilt{{animation:shine 3.2s linear infinite}}
.halo{{animation:halo 2.5s ease-in-out infinite alternate}}
@keyframes halo{{from{{opacity:.18}}to{{opacity:.52}}}}
@keyframes shine{{from{{transform:translateX(-680px)}}to{{transform:translateX(920px)}}}}
}}</style>
<defs>
<clipPath id="panel"><rect width="960" height="{height}" rx="16"/></clipPath>
<pattern id="cloth" patternUnits="userSpaceOnUse" width="{size*2}" height="{size*2}" viewBox="0 0 1148 1148">
<clipPath id="crop"><rect width="574" height="574"/></clipPath><g id="leaf" clip-path="url(#crop)"><image x="-8" y="0" width="597" height="577" xlink:href="data:image/png;base64,{image}"/></g>
<use xlink:href="#leaf" transform="translate(1148 0) scale(-1 1)"/>
<use xlink:href="#leaf" transform="translate(0 1148) scale(1 -1)"/>
<use xlink:href="#leaf" transform="translate(1148 1148) scale(-1 -1)"/>
</pattern>
<mask id="weave"><rect width="960" height="{height}" fill="url(#cloth)"/></mask>
<linearGradient id="metal" x1="0" y1="0" x2=".3" y2=".45" spreadMethod="reflect">
<stop stop-color="#99500b"/><stop offset=".26" stop-color="#e39720"/><stop offset=".48" stop-color="#ffe68e"/><stop offset=".62" stop-color="#ffcc49"/><stop offset="1" stop-color="#ab5a08"/></linearGradient>
<linearGradient id="arch" x2=".3" y2="1"><stop stop-color="#055084"/><stop offset=".49" stop-color="#1793d1"/><stop offset="1" stop-color="#003462"/></linearGradient>
<linearGradient id="glint"><stop stop-color="#ffce35" stop-opacity="0"/><stop offset=".35" stop-color="#ffda42" stop-opacity=".58"/><stop offset=".5" stop-color="#ffffe5"/><stop offset=".65" stop-color="#ffda42" stop-opacity=".58"/><stop offset="1" stop-color="#ffce35" stop-opacity="0"/></linearGradient>
<filter id="bevel" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="rim"/>
<feFlood flood-color="#fff2a2" result="gold"/>
<feComposite in="gold" in2="rim" operator="in" result="outline"/>
<feGaussianBlur in="rim" stdDeviation="2" result="soft"/>
<feOffset in="soft" dy="3" result="shadow"/>
<feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<radialGradient id="aura"><stop stop-color="#fff7ad" stop-opacity=".7"/><stop offset="1" stop-color="#ffc130" stop-opacity="0"/></radialGradient>
<radialGradient id="stage"><stop stop-color="#001328" stop-opacity=".98"/><stop offset=".65" stop-color="#021b38" stop-opacity=".82"/><stop offset="1" stop-color="#021b38" stop-opacity="0"/></radialGradient>
<linearGradient id="shade"><stop stop-color="#03192d" stop-opacity=".98"/><stop offset=".42" stop-color="#03192d" stop-opacity=".92"/><stop offset=".78" stop-color="#03192d" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#panel)">
<rect width="960" height="{height}" fill="url(#metal)"/>
<g class="gilt"><rect x="300" width="300" height="{height}" transform="skewX(-20)" fill="url(#glint)"/></g>
<g filter="url(#bevel)"><rect width="960" height="{height}" fill="url(#arch)" mask="url(#weave)"/></g>
<rect width="960" height="{height}" fill="{shade}" opacity="{opacity}"/>
<g class="gilt"><ellipse class="halo" opacity=".24" cx="440" cy="{height/2}" rx="128" ry="{height*.72}" fill="url(#aura)"/></g>
{''.join(sparks)}
</g></g>'''
