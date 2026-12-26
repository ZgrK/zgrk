"""Draw the contribution year as a city on the Black Sea: one building per day.

Usage: python3 scripts/city.py <login> <output-dir>
Every animation is decoration on top of a complete still picture.
"""
import datetime
import math
import pathlib
import random
import sys

from images import FONT, fetch, streak

W, H = 1200, 700
A, B, X0, Y0, TALL = 16.4, 5, 48, 545, 150
HORIZON = 236
THEMES = {
    "dark": dict(
        sky=["#050d1a", "#0b2a3c", "#c65a3a"], sea=["#12495a", "#041019"], ink="#f3fbfc", soft="#a9cbd2",
        low=(18, 66, 82), high=(74, 205, 218), peak="#ff8a4c", disc="#ffe9cf", window="#ffd27a",
        slab=["#0d2f3b", "#071e28"], glint="#ffd9b0", tower="#f4f1ea", beam="#fff3cf", star=1, ship="#02090e"),
    "light": dict(
        sky=["#a8d8e4", "#d9eef0", "#ffd7b8"], sea=["#7cc3cf", "#2c8799"], ink="#07222c", soft="#23505d",
        low=(196, 226, 229), high=(13, 104, 122), peak="#e8590c", disc="#fff6e6", window="#fff3c4",
        slab=["#f1e4cf", "#cdb893"], glint="#ffffff", tower="#ffffff", beam="#fffbe8", star=0, ship="#0b3a47"),
}


def mix(low, high, t, shade=1.0):
    return "#" + "".join(f"{min(255, round((a + (b - a) * t) * shade)):02x}" for a, b in zip(low, high))


def spot(w, d, z=0):
    return X0 + (w + d) * A, Y0 + (d - w) * B - z


def poly(points, fill, extra=""):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in points)}z" fill="{fill}"{extra}/>'


def tower(w, d, n, top, c, rnd):
    gap = 0.12
    w0, w1, d0, d1 = w + gap, w + 1 - gap, d + gap, d + 1 - gap
    t = math.sqrt(n / top)
    z = 2 + TALL * t
    left, back, right, front = (spot(*p) for p in ((w0, d0), (w1, d0), (w1, d1), (w0, d1)))
    up = lambda p: (p[0], p[1] - z)
    base = tuple(int(c["peak"][i:i + 2], 16) for i in (1, 3, 5)) if n == top else None
    paint = (lambda s: mix(base, base, 0, s)) if base else (lambda s: mix(c["low"], c["high"], t, s))
    out = [
        poly([left, front, up(front), up(left)], paint(0.62)),
        poly([front, right, up(right), up(front)], paint(0.84)),
        poly([up(left), up(back), up(right), up(front)], paint(1.18)),
    ]
    # Windows follow the slope of the wall they sit on.
    for a, b in ((left, front), (front, right)):
        for floor in range(12, int(z) - 6, 10):
            for u in (0.24, 0.6):
                if rnd.random() > 0.5:
                    continue
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - floor
                blink = f' class="w" style="animation-delay:-{rnd.random() * 9:.1f}s"' if rnd.random() < 0.3 else ""
                out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="2.6" height="4.2" fill="{c["window"]}"{blink}/>')
    return "".join(out)


def draw(days, run, c):
    rnd = random.Random(7)
    top = max(n for _, n, _ in days)
    first = days[0][0] - datetime.timedelta((days[0][0].weekday() + 1) % 7)
    weeks = {}
    for date, n, _ in days:
        w, d = divmod((date - first).days, 7)
        weeks.setdefault(w, []).append((d, n))
    cols = max(weeks) + 1

    stars = "".join(
        f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 190):.0f}" r="{rnd.uniform(.6, 1.7):.1f}" '
        f'fill="#fff" opacity="{rnd.uniform(.35, .95):.2f}" class="s" style="animation-delay:-{rnd.random() * 6:.1f}s"/>'
        for _ in range(90)) if c["star"] else ""
    shooting = '<path class="m" d="M0 0L-90 -34" stroke="#fff" stroke-width="2" stroke-linecap="round"/>' if c["star"] else ""

    glints = []
    for _ in range(150):
        y = HORIZON + 6 + (H - HORIZON) * rnd.random() ** 1.5
        near = (y - HORIZON) / (H - HORIZON)
        lit = rnd.random() < 0.42
        x = rnd.gauss(800, 24 + near * 90) if lit else rnd.uniform(-20, W)
        # Keep the water calm behind the text.
        if (x > 840 and 460 < y < 620) or (x > 570 and y > 635):
            continue
        glints.append(
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{14 + near * 60 * rnd.random():.0f}" height="{1.2 + near * 1.8:.1f}" rx="1" '
            f'fill="{c["glint"]}" opacity="{(.6 if lit else .17):.2f}" class="g" style="animation-delay:-{rnd.random() * 7:.1f}s"/>')

    depth = 16
    p = [spot(-.5, -.5), spot(cols + .5, -.5), spot(cols + .5, 7.5), spot(-.5, 7.5)]
    sink = lambda q: (q[0], q[1] + depth)
    slab = (poly([p[0], p[3], sink(p[3]), sink(p[0])], c["slab"][1])
            + poly([p[3], p[2], sink(p[2]), sink(p[3])], c["slab"][1]) + poly(p, c["slab"][0]))
    foam = poly([sink(q) for q in (p[0], p[3], p[2])], "none",
                f' class="f" stroke="{c["glint"]}" stroke-width="5" stroke-linejoin="round" opacity=".35"')

    city = []
    for w in sorted(weeks, reverse=True):  # far weeks first, so near ones cover them
        body = "".join(tower(w, d, n, top, c, rnd) for d, n in sorted(weeks[w]))
        city.append(f'<g class="c" style="animation-delay:{w * .11 - 8:.2f}s">{body}</g>')

    lx, ly = 1118, 300
    light = (
        f'<ellipse cx="{lx}" cy="{ly + 6}" rx="46" ry="13" fill="{c["slab"][1]}"/>'
        f'<ellipse cx="{lx}" cy="{ly}" rx="42" ry="11" fill="{c["slab"][0]}"/>'
        f'<path d="M{lx - 13} {ly}L{lx - 8} {ly - 104}H{lx + 8}L{lx + 13} {ly}z" fill="{c["tower"]}"/>'
        f'<path d="M{lx - 11.6} {ly - 28}L{lx - 10.3} {ly - 54}H{lx + 10.3}L{lx + 11.6} {ly - 28}z'
        f'M{lx - 9.2} {ly - 78}L{lx - 8} {ly - 104}H{lx + 8}L{lx + 9.2} {ly - 78}z" fill="{c["peak"]}"/>'
        f'<rect x="{lx - 12}" y="{ly - 108}" width="24" height="4" fill="{c["ink"]}"/>'
        f'<rect x="{lx - 6}" y="{ly - 122}" width="12" height="14" fill="{c["window"]}"/>'
        f'<path d="M{lx - 9} {ly - 122}L{lx} {ly - 133}L{lx + 9} {ly - 122}z" fill="{c["peak"]}"/>')
    beam = (
        f'<g transform="translate({lx} {ly - 115})"><path class="b" d="M0 -3L-760 -78V52L0 3z" fill="url(#beam)"/>'
        f'<circle r="34" fill="url(#halo)"/></g>')
    ship = (
        f'<g class="h"><g transform="translate(0 642)" fill="{c["ship"]}"><path d="M0 0H118L104 20H14z"/>'
        f'<path d="M16 0V-18H40V0z"/><path d="M46 0V-9H98V0z"/><path d="M23 -18V-29H30V-18z" fill="{c["peak"]}"/>'
        f'<rect x="21" y="-13" width="4" height="4" fill="{c["window"]}"/><rect x="30" y="-13" width="4" height="4" fill="{c["window"]}"/>'
        f'<path d="M-6 23H-64M-2 28H-38" stroke="{c["glint"]}" stroke-width="2" opacity=".45"/></g></g>')

    total = f"{sum(n for _, n, _ in days):,}"
    sky = c["sky"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Özgür Karalar, co-founder and CTO at Unbelievable.Digital. A city by the sea with one building per day: {total} GitHub contributions in the last year, {run[0]} days in a row.</title>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky[0]}"/><stop offset=".62" stop-color="{sky[1]}"/><stop offset="1" stop-color="{sky[2]}"/></linearGradient>
<linearGradient id="sea" x2="0" y2="1"><stop stop-color="{c['sea'][0]}"/><stop offset="1" stop-color="{c['sea'][1]}"/></linearGradient>
<linearGradient id="beam" x1="1" x2="0"><stop stop-color="{c['beam']}" stop-opacity=".6"/><stop offset="1" stop-color="{c['beam']}" stop-opacity="0"/></linearGradient>
<radialGradient id="halo"><stop stop-color="{c['beam']}" stop-opacity=".9"/><stop offset="1" stop-color="{c['beam']}" stop-opacity="0"/></radialGradient>
<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
text{{font-family:{FONT}}}
.c{{animation:c 6s ease-in-out infinite}}@keyframes c{{0%,60%,100%{{transform:none}}30%{{transform:translateY(-9px)}}}}
.w{{animation:w 9s steps(1) infinite}}@keyframes w{{0%{{opacity:1}}55%{{opacity:.12}}80%{{opacity:1}}}}
.s{{animation:s 6s ease-in-out infinite}}@keyframes s{{50%{{opacity:.1}}}}
.g{{animation:g 7s ease-in-out infinite}}@keyframes g{{50%{{transform:translateX(22px)}}}}
.f{{animation:f 5s ease-in-out infinite}}@keyframes f{{50%{{opacity:.12}}}}
.b{{animation:b 5s ease-in-out infinite alternate}}@keyframes b{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}
.h{{transform:translateX(150px);animation:h 70s linear -14s infinite}}@keyframes h{{from{{transform:translateX(-180px)}}to{{transform:translateX(1300px)}}}}
.m{{opacity:0;animation:m 11s linear infinite}}@keyframes m{{0%,86%{{opacity:0;transform:translate(560px,20px)}}88%{{opacity:.9}}94%,100%{{opacity:0;transform:translate(1010px,190px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#clip)">
<rect width="{W}" height="{HORIZON}" fill="url(#sky)"/>{stars}{shooting}
<circle cx="800" cy="{HORIZON - 58}" r="50" fill="{c['disc']}"/>
<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#sea)"/>{''.join(glints)}
{beam}{foam}{slab}{light}{''.join(city)}{ship}
<text x="50" y="112" font-size="88" font-weight="750" letter-spacing="-3" fill="{c['ink']}">Özgür Karalar</text>
<text x="54" y="164" font-size="35" fill="{c['soft']}">Co-founder &amp; CTO, Unbelievable.Digital</text>
<text x="1150" y="560" font-size="112" font-weight="750" letter-spacing="-4" text-anchor="end" fill="{'#ffb184' if c['star'] else '#fff'}">{run[0]:,}</text>
<text x="1150" y="604" font-size="35" text-anchor="end" fill="#fff">days in a row</text>
<text x="1150" y="668" font-size="22" text-anchor="end" fill="#fff">One building per day. {total} contributions in a year.</text>
</g></svg>
"""


if __name__ == "__main__":
    login, out = sys.argv[1], pathlib.Path(sys.argv[2])
    days = fetch(login)
    run = streak(login, days)
    out.mkdir(parents=True, exist_ok=True)
    for name, colors in THEMES.items():
        (out / f"city-{name}.svg").write_text(draw(days, run, colors), encoding="utf-8")
