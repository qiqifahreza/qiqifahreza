from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import urlopen


class Profile(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.badges = {}
        self.slug = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-date" in a and "data-level" in a:
            self.days[date.fromisoformat(a["data-date"])] = int(a["data-level"])
        if "data-achievement-slug" in a:
            self.slug = a["data-achievement-slug"]
        if tag == "img" and "achievement-badge-card" in a.get("class", "").split():
            src = a["src"]
            if not re.fullmatch(r"https://github\.githubassets\.com/assets/[\w.-]+", src):
                raise ValueError("Unexpected badge URL")
            if not re.fullmatch("[a-z0-9-]+", self.slug):
                raise ValueError("Unexpected badge name")
            self.badges[self.slug] = (src, escape(a["alt"]))

    def render(self):
        if len(self.days) < 350 or not self.badges:
            raise ValueError("Incomplete GitHub profile data")
        calendar(self.days)
        return "\n".join(
            f'<a href="https://github.com/qiqifahreza?achievement={slug}&amp;tab=achievements">'
            f'<img src="{src}" width="96" alt="{name}" title="{name}"></a>'
            for slug, (src, name) in self.badges.items())


def refresh():
    profile = Profile()
    for path in ["qiqifahreza?tab=achievements", "users/qiqifahreza/contributions"]:
        with urlopen("https://github.com/" + path, timeout=30) as page:
            profile.feed(page.read().decode())
    return profile.render()


def calendar(days):
    palette = ["#19354a", "#125783", "#1793d1", "#75dbff", "#ffd582"]
    start = min(days)
    offset = (start.weekday() + 1) % 7
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="248" viewBox="0 0 960 248" font-family="monospace" fill="#f9dfa6">
<style>
.scan{opacity:0}
@media (prefers-reduced-motion:no-preference){
.scan{animation:sweep 10s linear infinite}
@keyframes sweep{0%{transform:translateX(0);opacity:0}5%,90%{opacity:1}100%{transform:translateX(916px);opacity:0}}
}
</style>
<defs><linearGradient id="trail"><stop stop-color="#32caff" stop-opacity="0"/><stop offset="1" stop-color="#32caff" stop-opacity=".4"/></linearGradient></defs>
<rect width="960" height="248" rx="15" fill="#091b2b"/>
<text x="30" y="34" font-size="19">qiqi@arch ~ $ git log --graph</text>''']
    for day, level in sorted(days.items()):
        week, row = divmod((day-start).days + offset, 7)
        x = 30 + week * 17
        if day.day == 1 and x < 916:
            month = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()[day.month-1]
            parts.append(f'<text x="{x}" y="65" font-size="14" fill="#94bdd2">{month}</text>')
        parts.append(f'<rect x="{x}" y="{77+17*row}" width="14" height="14" rx="3" fill="{palette[level]}"/>')
    parts.append('''<g class="scan"><rect x="-55" y="75" width="80" height="120" fill="url(#trail)"/>
<path d="M25 74V196" stroke="#ffda86" stroke-width="3"/><path d="M20 199h10l-5 6Z"/></g>
<text x="30" y="226" font-size="15" fill="#94bdd2">Ahad → Sabtu</text>
<text x="685" y="226" font-size="15">Sedikit</text><text x="873" y="226" font-size="15">Banyak</text>''')
    for i, color in enumerate(palette):
        parts.append(f'<rect x="{762+20*i}" y="213" width="14" height="14" rx="3" fill="{color}"/>')
    Path(".github/assets/calendar.svg").write_text("\n".join(parts + ["</svg>"]))
