"""Use the supplied monochrome artwork as an SVG luminance mask."""
from base64 import b64encode
from pathlib import Path


def background(height, kind):
    image = b64encode(Path(".github/batik.png").read_bytes()).decode()
    # Every card crops the same 960-wide textile at its own height.
    size = 480
    canvas = max(height, 332)
    veil = {"header": 0, "tools": .38, "achievements": .24, "chart": .68}[kind]
    return f'''<style>text{{paint-order:stroke;stroke:#051b30;stroke-width:3px;stroke-linejoin:round}}</style><g xmlns:xlink="http://www.w3.org/1999/xlink">
<style>@media(prefers-reduced-motion:no-preference){{
.gilt{{animation:polish 4.8s ease-in-out infinite alternate}}
@keyframes polish{{from{{opacity:.02}}to{{opacity:.22}}}}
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
<linearGradient id="arch" gradientUnits="userSpaceOnUse" x2="38" y2="358"><stop stop-color="#055084"/><stop offset=".49" stop-color="#1793d1"/><stop offset="1" stop-color="#003462"/></linearGradient>
<filter id="bevel" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="rim"/>
<feFlood flood-color="#fff2a2" result="gold"/>
<feComposite in="gold" in2="rim" operator="in" result="outline"/>
<feGaussianBlur in="rim" stdDeviation="2" result="soft"/>
<feOffset in="soft" dy="3" result="shadow"/>
<feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<linearGradient id="shade"><stop stop-color="#03192d" stop-opacity=".74"/><stop offset=".28" stop-color="#03192d" stop-opacity=".62"/><stop offset=".62" stop-color="#03192d" stop-opacity=".30"/><stop offset="1" stop-color="#03192d" stop-opacity=".04"/></linearGradient>
</defs>
<g clip-path="url(#panel)">
<rect width="960" height="{canvas}" fill="url(#metal)"/>
<rect class="gilt" width="960" height="{canvas}" fill="#fff4ac" opacity=".1"/>
<g filter="url(#bevel)"><rect width="960" height="{canvas}" fill="url(#arch)" mask="url(#weave)"/></g>
<rect width="960" height="{canvas}" fill="url(#shade)"/>
<rect width="960" height="{canvas}" fill="#03192d" opacity="{veil}"/>
</g></g>'''
