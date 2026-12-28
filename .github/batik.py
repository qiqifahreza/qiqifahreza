"""Use the supplied monochrome artwork as an SVG luminance mask."""
from base64 import b64encode
from pathlib import Path


def background(height, kind):
    image = b64encode(Path(".github/batik.png").read_bytes()).decode()
    size = 480 if kind == "header" else 240
    opacity = {"tools": .74, "achievements": .68, "chart": .84}[kind] if kind != "header" else 1
    shade = "url(#shade)" if kind == "header" else "#031a30"
    return f'''<style>text{{paint-order:stroke;stroke:#051b30;stroke-width:3px;stroke-linejoin:round}}</style><g xmlns:xlink="http://www.w3.org/1999/xlink">
<style>@media(prefers-reduced-motion:no-preference){{
.gilt{{animation:shine 8s linear infinite}}
@keyframes shine{{from{{transform:translateX(-800px)}}to{{transform:translateX(900px)}}}}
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
<linearGradient id="metal" x2="0" y2="1"><stop stop-color="#ffda78"/><stop offset=".55" stop-color="#bd791b"/><stop offset="1" stop-color="#ffe693"/></linearGradient>
<linearGradient id="glint"><stop stop-color="#fff099" stop-opacity="0"/><stop offset=".5" stop-color="#fffbd0"/><stop offset="1" stop-color="#fff099" stop-opacity="0"/></linearGradient>
<linearGradient id="shade"><stop stop-color="#03192d" stop-opacity=".98"/><stop offset=".42" stop-color="#03192d" stop-opacity=".92"/><stop offset=".78" stop-color="#03192d" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#panel)">
<rect width="960" height="{height}" fill="url(#metal)"/>
<g class="gilt"><rect x="300" width="300" height="{height}" transform="skewX(-20)" fill="url(#glint)"/></g>
<rect width="960" height="{height}" fill="#1793d1" mask="url(#weave)"/>
<rect width="960" height="{height}" fill="{shade}" opacity="{opacity}"/>
</g></g>'''


def header():
    template = Path(".github/header.template").read_text()
    Path(".github/assets/terminal.svg").write_text(template.replace("{{background}}", background(272, "header")))
