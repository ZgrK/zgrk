"""Draw the contribution year as a city on the Black Sea: one building per day.

Usage: python3 scripts/city_v2.py <login> <output-dir>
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
        slab=["#0d2f3b", "#071e28"], glint="#ffd9b0", tower="#f4f1ea", beam="#fff3cf", star=1, ship="#02090e",
        low_ink="#0b2a3c", dolphin="#7fb4c2", crane="#ffd27a"),
    "light": dict(
        sky=["#a8d8e4", "#d9eef0", "#ffd7b8"], sea=["#7cc3cf", "#2c8799"], ink="#07222c", soft="#23505d",
        low=(196, 226, 229), high=(13, 104, 122), peak="#e8590c", disc="#fff6e6", window="#fff3c4",
        slab=["#f1e4cf", "#cdb893"], glint="#ffffff", tower="#ffffff", beam="#fffbe8", star=0, ship="#0b3a47",
        low_ink="#0b3a47", dolphin="#134e5e", crane="#7a4a12"),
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


def fireworks(c):
    out = []
    for x, y, size, delay, color in ((712, 92, 1, 0, "#ff8a4c"), (1010, 88, 1.15, 3.1, "#7fe7f2"),
                                     (905, 62, .8, 3.9, "#ffd27a"), (760, 58, .75, 6.6, "#ff9fb0")):
        rays = ""
        for i in range(16):
            a = i * math.tau / 16
            px, py = math.cos(a), math.sin(a)
            rays += f'<path d="M{px * 20:.1f} {py * 20:.1f}L{px * 44:.1f} {py * 44:.1f}"/><circle cx="{px * 52:.1f}" cy="{py * 52:.1f}" r="1.2"/>'
        out.append(
            f'<g transform="translate({x} {y}) scale({size})"><g class="x" style="animation-delay:{delay}s" '
            f'stroke="{color}" fill="{color}" stroke-width="2" stroke-linecap="round">{rays}</g></g>')
    return "".join(out)


def daytime(c):
    """Clouds, hot air balloons and gulls for the light theme."""
    out = []
    for x, y, k, t in ((690, 52, 1, 60), (1010, 40, .8, 85)):
        out.append(f'<g class="k" style="animation-duration:{t}s"><path transform="translate({x} {y}) scale({k})" fill="#fff" opacity=".8" '
                   'd="M0 26a15 15 0 0 1 14-22a24 24 0 0 1 45-5a18 18 0 0 1 27 27z"/></g>')
    for x, y, k, a, b, t in ((708, 92, 1, c["peak"], "#fff6e6", 0), (1018, 96, .72, "#0d687a", "#ffd27a", -4)):
        out.append(
            f'<g transform="translate({x} {y}) scale({k})"><g class="u" style="animation-delay:{t}s">'
            f'<path d="M0 -36C25 -36 32 -8 7 18H-7C-32 -8 -25 -36 0 -36z" fill="{a}"/>'
            f'<path d="M0 -36C12 -36 14 -8 3.5 18H-3.500C-14 -8 -12 -36 0 -36z" fill="{b}"/>'
            f'<path d="M-6 18L-4 28M6 18L4 28" stroke="#23505d"/><rect x="-5" y="28" width="10" height="8" rx="1.5" fill="#8a5a33"/></g></g>')
    for x, y, t in ((215, 268, 0), (262, 252, -1.3), (300, 276, -2.2)):
        out.append(f'<g class="k" style="animation-duration:34s"><path class="q" style="animation-delay:{t}s" transform-origin="{x} {y}" '
                   f'd="M{x - 13} {y - 6}Q{x - 5} {y - 9} {x} {y}Q{x + 5} {y - 9} {x + 13} {y - 6}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></g>')
    return "".join(out)


def plane(c):
    """A small plane towing what he does across the horizon."""
    return (
        '<g class="p"><g transform="translate(0 206)">'
        f'<path d="M0 0C6 -7 18 -8 28 -7L56 -5L64 -16H70L68 2C50 7 12 8 0 0z" fill="{c["tower"]}"/>'
        f'<path d="M22 -1H42L50 9H32z" fill="{c["peak"]}"/><path d="M10 -6L17 -12H27L30 -7z" fill="{c["low_ink"]}"/>'
        f'<path class="r" d="M-1 -11V11" stroke="{c["ink"]}" stroke-width="2"/>'
        f'<path d="M68 0H100" stroke="{c["tower"]}"/><path d="M100 -16H510L498 0L510 16H100z" fill="{c["tower"]}"/>'
        '<text x="118" y="7" font-size="21" font-weight="600" textLength="352" lengthAdjust="spacingAndGlyphs" fill="#0b2530">AI agents, automation, e-commerce</text></g></g>')


def dolphins(c):
    out = []
    for x, y, delay, k in ((92, 372, 0, 1), (60, 392, 0.55, .8)):
        timing = f'dur="9s" begin="{delay}s" repeatCount="indefinite"'
        out.append(
            f'<g opacity="0" fill="{c["dolphin"]}"><animateMotion {timing} path="M{x} {y}Q{x + 95} {y - 135} {x + 190} {y}" rotate="auto" '
            'calcMode="linear" keyPoints="0;1;1" keyTimes="0;.17;1"/>'
            f'<animate attributeName="opacity" {timing} values="1;1;0;0" keyTimes="0;.165;.17;1"/>'
            f'<path transform="scale({k})" d="M-26 1C-14 -11 8 -12 20 -3C26 -2 31 1 32 4C25 6 18 6 12 6L6 14L2 7C-8 8 -18 6 -25 4L-37 10L-32 1L-38 -7z'
            'M-6 -8L-12 -18L7 -9z"/></g>')
        for sx, at in ((x, 0), (x + 190, .165)):
            out.append(
                f'<ellipse cx="{sx}" cy="{y}" rx="0" ry="0" fill="none" stroke="{c["glint"]}" stroke-width="2" opacity="0">'
                + "".join(f'<animate attributeName="{n}" {timing} values="0;0;{v};{v}" keyTimes="0;{at};{at + .12};1"/>' for n, v in (("rx", 34), ("ry", 9)))
                + f'<animate attributeName="opacity" {timing} values="0;.8;0;0" keyTimes="0;{at + .001};{at + .12};1"/></ellipse>')
    return "".join(out)


def traffic(cols, c, rnd):
    """Cars on the promenade in front of the buildings."""
    out = []
    for i in range(16):
        lane = i % 2
        a, b = spot(-.3, 7.16 + lane * .2), spot(cols + .3, 7.16 + lane * .2)
        if lane:
            a, b = b, a
        t = rnd.uniform(16, 26)
        out.append(
            f'<circle r="1.9" fill="{("#fff4d0", "#ff5a3c")[lane]}"><animateMotion dur="{t:.1f}s" begin="-{rnd.random() * t:.1f}s" '
            f'repeatCount="indefinite" path="M{a[0]:.0f} {a[1]:.1f}L{b[0]:.0f} {b[1]:.1f}"/></circle>')
    return "".join(out)


def crane(w, d, n, top, c):
    """Today is still being built."""
    x, y = spot(w + .5, d + .5, 2 + TALL * math.sqrt(n / top))
    return (
        f'<g class="c" style="animation-delay:{w * .11 - 8:.2f}s"><g transform="translate({x:.1f} {y:.1f})" stroke="{c["crane"]}" fill="none" stroke-width="2">'
        '<path d="M0 0V-58M-3 -48L0 -58L3 -48"/><g class="j"><path d="M-14 -48H44M0 -58L40 -48M0 -58L-14 -48"/>'
        '<path d="M32 -48V-26" stroke-width="1"/><rect x="28" y="-26" width="8" height="6" stroke="none" fill="'
        f'{c["peak"]}"/></g><circle class="w" style="animation-duration:1.600s" cy="-61" r="3" fill="#ff3b30" stroke="none"/></g></g>')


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

    reflections = []
    for w in range(cols):
        x, y = spot(w + .1, 7.5, -depth)
        tall = max((n for _, n in weeks.get(w, [(0, 0)])))
        reflections.append(
            f'<rect x="{x:.0f}" y="{y + 3:.0f}" width="11" height="{18 + 95 * math.sqrt(tall / top):.0f}" fill="url(#mirror)" '
            f'class="v" style="animation-delay:-{w * .37 % 5:.1f}s"/>')
    last_week = max(weeks)
    today, today_count = max(weeks[last_week])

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
<linearGradient id="mirror" x2="0" y2="1"><stop stop-color="{c['window'] if c['star'] else '#0d687a'}" stop-opacity=".34"/><stop offset="1" stop-color="{c['window'] if c['star'] else '#0d687a'}" stop-opacity="0"/></linearGradient>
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
.x{{opacity:0;animation:x 9s cubic-bezier(.1,.7,.3,1) infinite}}@keyframes x{{0%{{opacity:0;transform:scale(.05)}}2%{{opacity:1}}14%{{opacity:.9;transform:scale(1)}}22%,100%{{opacity:0;transform:scale(1.08) translateY(9px)}}}}
.p{{transform:translateX(1300px);animation:p 48s linear -16s infinite}}@keyframes p{{from{{transform:translateX(1260px)}}to{{transform:translateX(-560px)}}}}
.r{{animation:r .16s linear infinite alternate}}@keyframes r{{to{{transform:scaleY(.2)}}}}
.k{{animation:k 60s ease-in-out infinite alternate}}@keyframes k{{to{{transform:translateX(110px)}}}}
.u{{animation:u 8s ease-in-out infinite}}@keyframes u{{50%{{transform:translateY(-14px)}}}}
.q{{animation:q 1.1s ease-in-out infinite}}@keyframes q{{50%{{transform:scaleY(.25)}}}}
.v{{animation:v 5s ease-in-out infinite}}@keyframes v{{50%{{opacity:.35}}}}
.j{{animation:j 12s ease-in-out infinite alternate}}@keyframes j{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#clip)">
<rect width="{W}" height="{HORIZON}" fill="url(#sky)"/>{stars}{shooting}
<circle cx="800" cy="{HORIZON - 58}" r="50" fill="{c['disc']}"/>{fireworks(c) if c['star'] else daytime(c)}{plane(c)}
<rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#sea)"/>{''.join(glints)}{''.join(reflections)}{dolphins(c)}
{beam}{foam}{slab}{light}{''.join(city)}{crane(last_week, today, today_count, top, c)}{traffic(cols, c, rnd)}{ship}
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
        (out / f"city2-{name}.svg").write_text(draw(days, run, colors), encoding="utf-8")
