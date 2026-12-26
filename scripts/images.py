"""Draw the profile images from public GitHub contributions: a banner with the
current streak, and a snake that eats the contribution grid.

Usage: python3 scripts/images.py <login> <output-dir>
Needs no token and no dependencies. Fails loudly if GitHub changes its markup,
so a broken run never replaces good images.
"""
import datetime
import math
import pathlib
import re
import sys
import urllib.request

W, H, BASE, MAX_BAR = 1200, 440, 392, 150
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": dict(bg="#eaf3f4", ink="#0b2530", soft="#3f606b", bar="#13798a", peak="#d9480f",
                  levels=["#e3ecee", "#a9d5dc", "#5fb0bd", "#13798a", "#0b4f5c"]),
    "dark": dict(bg="#071a22", ink="#eef8f9", soft="#9dbcc4", bar="#3fb6c6", peak="#ff8a4c",
                 levels=["#12303b", "#135563", "#1c7c8c", "#3fb6c6", "#9be3ec"]),
}


def fetch(login, query=""):
    """Return [(date, count, level)] sorted by date."""
    req = urllib.request.Request(
        f"https://github.com/users/{login}/contributions{query}", headers={"User-Agent": "profile-images"}
    )
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    cells = {}
    for cell in re.findall(r"<td[^>]*data-date[^>]*>", page):
        date = datetime.date.fromisoformat(re.search(r'data-date="([^"]+)"', cell)[1])
        cells[re.search(r' id="([^"]+)"', cell)[1]] = (date, int(re.search(r'data-level="(\d)"', cell)[1]))
    days = []
    for target, text in re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>([^<]+)<', page):
        if target in cells:
            n = re.match(r"([\d,]+) contribution", text)
            date, level = cells[target]
            days.append((date, int(n[1].replace(",", "")) if n else 0, level))
    if len(days) < 360 or len(days) != len(cells):
        raise SystemExit(f"Unexpected contribution data: {len(days)} of {len(cells)} days")
    return sorted(days)


def streak(login, days):
    """Return (length, first day) of the unbroken run up to today.

    A day still in progress does not break the run. Older years are fetched
    only while the run keeps going.
    """
    counts = {d: n for d, n, _ in days}
    day = days[-1][0]
    if not counts[day]:
        day -= datetime.timedelta(1)
    length = 0
    while True:
        if day not in counts:
            query = f"?from={day.year}-01-01&to={day.year}-12-31"
            counts.update({d: n for d, n, _ in fetch(login, query)})
        if not counts[day]:
            return length, day + datetime.timedelta(1)
        length += 1
        day -= datetime.timedelta(1)


def banner(days, run, c):
    top = max(n for _, n, _ in days)
    step = (W - 120) / len(days)
    bars = []
    for i, (_, n, _) in enumerate(days):
        # Square root keeps quiet days visible next to very busy ones.
        h = 3 + MAX_BAR * math.sqrt(n / top)
        color = c["peak"] if n == top else c["bar"]
        bars.append(
            f'<rect x="{60 + i * step:.1f}" y="{BASE - h:.1f}" width="{step * 0.58:.2f}" '
            f'height="{h:.1f}" rx="0.8" fill="{color}"/>'
        )
    total = f"{sum(n for _, n, _ in days):,}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Özgür Karalar, co-founder and CTO at Unbelievable.Digital. {total} GitHub contributions in the last year, {run[0]} days in a row.</title>
<style>
text{{font-family:{FONT}}}
</style>
<rect width="{W}" height="{H}" rx="18" fill="{c['bg']}"/>
<text x="58" y="128" font-size="92" font-weight="750" letter-spacing="-3" fill="{c['ink']}">Özgür Karalar</text>
<text x="62" y="186" font-size="37" fill="{c['soft']}">Co-founder &amp; CTO, Unbelievable.Digital</text>
<text x="{W - 60}" y="128" font-size="92" font-weight="750" letter-spacing="-3" text-anchor="end" fill="{c['peak']}">{run[0]:,}</text>
<text x="{W - 60}" y="186" font-size="37" text-anchor="end" fill="{c['soft']}">days in a row</text>
<g>{''.join(bars)}</g>
<text x="60" y="424" font-size="21" fill="{c['soft']}">One line per day</text>
<text x="{W - 60}" y="424" font-size="21" text-anchor="end" fill="{c['soft']}">{total} contributions in the last year</text>
</svg>
"""


def snake(days, c):
    pitch, size, step, body, pause = 22, 17, 0.09, 7, 24
    first = days[0][0] - datetime.timedelta((days[0][0].weekday() + 1) % 7)
    level = {((d - first).days // 7, (d - first).days % 7): lv for d, _, lv in days}
    cols = max(x for x, _ in level) + 1
    # Down one week, up the next. The snake enters and leaves outside the picture.
    route = [(x, y if x % 2 == 0 else 6 - y) for x in range(cols) for y in range(7)]
    lead = body + 1
    end = route[-1]
    path = [(-lead + i, 0) for i in range(lead)] + route
    path += [(end[0] + i, end[1]) for i in range(1, pause + 1)]
    total = (len(path) - 1) * step
    at = lambda v: 24 + v * pitch
    cells = []
    for i, (x, y) in enumerate(route):
        if (x, y) not in level:
            continue
        lv = level[x, y]
        eaten = (lead + i) * step / total
        anim = "" if lv == 0 else (
            f'<animate attributeName="fill" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
            f'values="{c["levels"][lv]};{c["levels"][0]}" keyTimes="0;{eaten:.4f}"/>'
        )
        cells.append(
            f'<rect x="{at(x)}" y="{at(y)}" width="{size}" height="{size}" rx="4" fill="{c["levels"][lv]}">{anim}</rect>'
        )
    line = "M" + "L".join(f"{at(x)} {at(y)}" for x, y in path)
    parts = []
    for k in reversed(range(body)):
        inset = k * 0.7
        side = size - 2 * inset
        # A negative begin means every part is already moving on the first frame.
        parts.append(
            f'<rect x="{inset:.1f}" y="{inset:.1f}" width="{side:.1f}" height="{side:.1f}" rx="5" fill="{c["peak"]}">'
            f'<animateMotion dur="{total:.2f}s" begin="{k * step - total:.2f}s" repeatCount="indefinite" path="{line}"/></rect>'
        )
    w, h = 48 + cols * pitch - (pitch - size), 48 + 7 * pitch - (pitch - size)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">'
        f'<title id="t">A snake eating the GitHub contribution graph</title>'
        f'{"".join(cells)}{"".join(parts)}</svg>\n'
    )


if __name__ == "__main__":
    login, out = sys.argv[1], pathlib.Path(sys.argv[2])
    days = fetch(login)
    run = streak(login, days)
    out.mkdir(parents=True, exist_ok=True)
    for name, colors in THEMES.items():
        (out / f"hero-{name}.svg").write_text(banner(days, run, colors), encoding="utf-8")
        (out / f"snake-{name}.svg").write_text(snake(days, colors), encoding="utf-8")
    print(f"{len(days)} days, {sum(n for _, n, _ in days)} contributions, {run[0]} in a row since {run[1]}")
