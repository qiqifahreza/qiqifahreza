from maze import draw
from arcade import chase, header, stats
from panels import panel
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from html import escape
from html.parser import HTMLParser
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

    def render(self, counts, owner):
        if len(self.days) < 350 or not self.badges:
            raise ValueError("Incomplete GitHub profile data")
        today = datetime.now(ZoneInfo("Asia/Jakarta")).date()
        days = calendar_window(self.days, today)
        name = header(owner)
        stats(days, counts, calendar(days), calendar(days, mobile=True))
        badges = [(src, name.removeprefix("Achievement: ")) for src, name in self.badges.values()]
        panel(badges)
        return name, ", ".join(label for _, label in badges)


def refresh(counts, owner):
    profile = Profile()
    for path in [f"{owner}?tab=achievements", f"users/{owner}/contributions"]:
        with urlopen("https://github.com/" + path, timeout=30) as page:
            profile.feed(page.read().decode())
    return profile.render(counts, owner)


def calendar_window(raw, today):
    """Keep eleven previous calendar months and this month through today."""
    start = date(today.year - (today.month != 12), today.month % 12 + 1, 1)
    days = {d: level for d, level in raw.items() if start <= d <= today}
    if not days or min(days) != start or len(days) != (max(days)-start).days+1:
        raise ValueError("Incomplete GitHub calendar")
    # GitHub can still be on the preceding UTC date after midnight WIB.
    if max(days) == today - timedelta(days=1):
        days[today] = 0
    if max(days) != today:
        raise ValueError("Stale GitHub calendar")
    return days


def calendar(days, mobile=False):
    palette = ["#0c223b", "#127dc2", "#16b4eb", "#88edff", "#ffd582"]
    start = min(days)
    offset = (start.weekday() + 1) % 7
    parts = ['''<text x="30" y="34" font-size="19">qiqi@home ~ $ git log --graph</text>''']
    period = f"{start:%b %Y} – {max(days):%b %Y}"
    if mobile:
        parts = []
    else:
        parts.append(f'<text x="380" y="34" font-size="19" fill="#ffda81">{period}</text>')
    cells = []
    for day, level in sorted(days.items()):
        week, row = divmod((day-start).days + offset, 7)
        x = 30 + week * 17
        if day.day == 1:
            month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[day.month-1]
            parts.append(f'<text x="{x}" y="65" font-size="{28 if mobile else 17}" fill="#c8e6ff">{month}</text>')
        y = 77 + 17*row
        tile = f'x="{x}" y="{y}" width="14" height="14" rx="3"'
        parts.append(f'<rect {tile} fill="{palette[0]}" stroke="#306080" stroke-width=".65"/>')
        if level:
            parts.append(f'<rect class="dot{len(cells)}" {tile} fill="{palette[level]}"/>')
            cells.append((x+7, y+7))
    parts.append('''<text x="30" y="226" font-size="15" fill="#c8e6ff">Sun → Sat</text>
<text x="685" y="226" font-size="15">Less</text><text x="873" y="226" font-size="15">More</text>''')
    for i, color in enumerate(palette):
        parts.append(f'<rect x="{762+20*i}" y="213" width="14" height="14" rx="3" fill="{color}"/>')
    if mobile:
        parts[-6] = '<text x="532" y="246" font-size="34">Less</text><text x="840" y="246" font-size="34">More</text>'
        parts[-5:] = [f'<rect x="{640+36*i}" y="220" width="28" height="28" rx="5" fill="{color}"/>' for i, color in enumerate(palette)]
    # Reserve the full last month, without counting future days as activity.
    end = max(days)
    next_month = date(end.year + (end.month == 12), end.month % 12 + 1, 1)
    columns = ((next_month-start).days + offset + 6) // 7
    parts.append(draw(columns, max(days).year))
    parts.append(chase(cells, columns, max(days).year, mobile))
    return "\n".join(parts)
