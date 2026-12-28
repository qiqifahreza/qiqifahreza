"""Use the supplied monochrome artwork as an SVG luminance mask."""
from base64 import b64encode
from pathlib import Path


FONT = "'Profile Inter', system-ui, sans-serif"
FONT_DATA = b64encode(Path(".github/fonts/InterVariable.woff2").read_bytes()).decode()
LICENSE = Path(".github/fonts/OFL.txt").read_text()


def background(height, kind):
    image = b64encode(Path(".github/batik.png").read_bytes()).decode()
    # Every card crops the same 960-wide textile at its own height.
    size = 480
    canvas = max(height, 332)
    veil = {"header": .68, "tools": .74, "achievements": .74, "chart": .82}[kind]
    return f'''<metadata><![CDATA[{LICENSE}]]></metadata>
<style>
@font-face{{font-family:'Profile Inter';src:url("data:font/woff2;base64,{FONT_DATA}") format("woff2");font-weight:100 900;font-style:normal}}
text{{font-variant-numeric:tabular-nums;paint-order:stroke;stroke:#051b30;stroke-width:3px;stroke-linejoin:round}}</style><g xmlns:xlink="http://www.w3.org/1999/xlink">
<style>@media(prefers-reduced-motion:no-preference){{
.sweep{{animation:shine 3s linear infinite}}
@keyframes shine{{from{{transform:translateX(-220px)}}33.333333%,100%{{transform:translateX({960+height}px)}}}}
}}</style>
<defs>
<clipPath id="panel"><rect width="960" height="{height}" rx="16"/></clipPath>
<pattern id="cloth" patternUnits="userSpaceOnUse" width="{size*2}" height="{size*2}" viewBox="0 0 1148 1148">
<clipPath id="crop"><rect width="574" height="574"/></clipPath><g id="leaf" clip-path="url(#crop)"><image x="-8" y="0" width="597" height="577" xlink:href="data:image/png;base64,{image}"/></g>
<use xlink:href="#leaf" transform="translate(1148 0) scale(-1 1)"/>
<use xlink:href="#leaf" transform="translate(0 1148) scale(1 -1)"/>
<use xlink:href="#leaf" transform="translate(1148 1148) scale(-1 -1)"/>
</pattern>
<mask id="weave"><rect width="960" height="{canvas}" fill="url(#cloth)"/></mask>
<linearGradient id="metal" gradientUnits="userSpaceOnUse" x2="62" y2="157" spreadMethod="reflect">
<stop stop-color="#99500b"/><stop offset=".26" stop-color="#e39720"/><stop offset=".48" stop-color="#ffe68e"/><stop offset=".62" stop-color="#ffcc49"/><stop offset="1" stop-color="#ab5a08"/></linearGradient>
<linearGradient id="blue" gradientUnits="userSpaceOnUse" x2="38" y2="358"><stop stop-color="#055084"/><stop offset=".49" stop-color="#1793d1"/><stop offset="1" stop-color="#003462"/></linearGradient>
<filter id="bevel" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="rim"/>
<feFlood flood-color="#fff2a2" result="gold"/>
<feComposite in="gold" in2="rim" operator="in" result="outline"/>
<feGaussianBlur in="rim" stdDeviation="2" result="soft"/>
<feOffset in="soft" dy="3" result="shadow"/>
<feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<linearGradient id="light">
<stop stop-color="#1793d1" stop-opacity="0"/>
<stop offset=".34" stop-color="#1793d1" stop-opacity=".20"/>
<stop offset=".5" stop-color="#73dcff" stop-opacity=".39"/>
<stop offset=".66" stop-color="#1793d1" stop-opacity=".20"/>
<stop offset="1" stop-color="#1793d1" stop-opacity="0"/>
</linearGradient>
</defs>
<g clip-path="url(#panel)">
<rect width="960" height="{canvas}" fill="url(#metal)"/>
<g filter="url(#bevel)"><rect width="960" height="{canvas}" fill="url(#blue)" mask="url(#weave)"/></g>
<rect width="960" height="{canvas}" fill="#03192d" opacity="{veil}"/>
<g mask="url(#weave)">
<g class="sweep" transform="translate(-220 0)"><rect width="220" height="{height}" transform="skewX(-45)" fill="url(#light)"/></g>
</g>
</g></g>'''
