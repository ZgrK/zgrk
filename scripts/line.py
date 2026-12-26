"""Draw the automation line: manual work goes in, finished work comes out.

Usage: python3 scripts/line.py <output-dir>
"""
import math
import pathlib
import sys

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W, H, BELT, CYCLE = 1000, 350, 282, 15
JOBS = [("Invoices", "Invoiced", "doc"), ("Orders", "Synced", "bag"), ("Shipping", "Shipped", "box"),
        ("Reports", "Reported", "bars"), ("Emails", "Answered", "mail")]
ICONS = {
    "doc": "M6 2H20L28 10V34H6zM12 16H22M12 22H22M12 28H18",
    "bag": "M5 12H29L27 34H7zM11 15V9a6 6 0 0 1 12 0V15",
    "box": "M3 11L17 4L31 11V28L17 35L3 28zM3 11L17 18L31 11M17 18V35",
    "bars": "M4 34H31M8 34V22M17 34V8M26 34V15",
    "mail": "M3 8H31V30H3zM3 9L17 21L31 9",
}
THEMES = {
    "dark": dict(bg="#071a26", ink="#f3fbfc", soft="#a9cbd2", paper="#efe4cf", pen="#5a4a38", body="#155468", edge="#0d3a4a",
                 panel="#061722", gear="#4acdda", gear2="#ff8a4c", done="#4acdda", done_ink="#04222b", belt="#1d3f4d", tick="#4f7a88", hole="#030d14"),
    "light": dict(bg="#dff0f2", ink="#07222c", soft="#23505d", paper="#fff8ea", pen="#6b5539", body="#1b7488", edge="#0f5566",
                  panel="#eaf7f8", gear="#13798a", gear2="#e8590c", done="#0f6b7d", done_ink="#ffffff", belt="#87b2bb", tick="#dff0f2", hole="#083642"),
}


def gear(cx, cy, r, teeth, color, hub, name):
    pts = []
    for i in range(teeth):
        for off, rad in ((-.27, r), (-.16, r * 1.24), (.16, r * 1.24), (.27, r)):
            a = (i + off) * math.tau / teeth
            pts.append(f"{math.cos(a) * rad:.1f} {math.sin(a) * rad:.1f}")
    return (f'<g transform="translate({cx} {cy})"><g class="{name}"><path d="M{"L".join(pts)}z" fill="{color}"/>'
            f'<circle r="{r * .42:.1f}" fill="{hub}"/><path d="M0 {-r * .42:.1f}V{-r * .8:.1f}" stroke="{hub}" stroke-width="3"/></g></g>')


def draw(c):
    raw, done = [], []
    for i, (before, after, icon) in enumerate(JOBS):
        delay = f"animation-delay:-{i * CYCLE / len(JOBS) + 1.2:.1f}s"
        # The transform attribute is the still picture when motion is reduced.
        raw.append(
            f'<g class="in" style="{delay}" transform="translate({(-15, 175, -300, -300, -300)[i]} 0)"><g class="wob" style="animation-delay:-{i * .37:.2f}s">'
            f'<path d="M0 196L178 190L182 278L3 280z" fill="{c["paper"]}"/><path d="M18 262q8 -7 16 0t16 0t16 0t16 0t16 0t16 0t16 0" fill="none" stroke="{c["pen"]}" stroke-width="2" opacity=".5"/>'
            f'<g transform="translate(14 206)" fill="none" stroke="{c["pen"]}" stroke-width="2.600" stroke-linejoin="round"><path d="{ICONS[icon]}"/></g>'
            f'<text x="56" y="234" font-size="28" fill="{c["pen"]}" transform="rotate(-2 56 234)">{before}</text></g></g>')
        done.append(
            f'<g class="out" style="{delay}" transform="translate({(650, 1100, 1100, 1100, 1100)[i]} 0)">'
            f'<rect y="204" width="236" height="76" rx="14" fill="{c["done"]}"/><circle cx="36" cy="242" r="17" fill="{c["done_ink"]}"/>'
            f'<path d="M28 242L34 248L45 236" fill="none" stroke="{c["done"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<text x="64" y="252" font-size="28" font-weight="650" fill="{c["done_ink"]}">{after}</text></g>')
    rollers = "".join(f'<circle cx="{x}" cy="{BELT + 12}" r="6" fill="{c["bg"]}"/>' for x in range(20, W, 48))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">Invoices, orders, shipping, reports and emails go into a machine as paperwork and come out finished. Twice by hand, the third time by software.</title>
<style>
text{{font-family:{FONT}}}
.in{{animation:in {CYCLE}s linear infinite}}@keyframes in{{0%{{transform:translateX(-215px)}}45%,100%{{transform:translateX(408px)}}}}
.out{{animation:out {CYCLE}s linear infinite}}@keyframes out{{0%,49%{{transform:translateX(396px)}}94%,100%{{transform:translateX(1020px)}}}}
.wob{{transform-box:fill-box;transform-origin:50% 100%;animation:wob 1.5s ease-in-out infinite}}@keyframes wob{{0%,100%{{transform:rotate(-2.500deg)}}50%{{transform:rotate(3deg) translateY(-3px)}}}}
.g1{{animation:t 6s linear infinite}}.g2{{animation:t 4.500s linear infinite reverse}}@keyframes t{{to{{transform:rotate(360deg)}}}}
.belt{{animation:belt 1s linear infinite}}@keyframes belt{{to{{stroke-dashoffset:-92}}}}
.press{{animation:press 1.500s cubic-bezier(.5,0,.3,1) infinite}}@keyframes press{{0%,40%,100%{{transform:none}}60%{{transform:translateY(16px)}}}}
.l1,.l2,.l3{{animation:l 1.500s steps(1) infinite}}.l2{{animation-delay:.5s}}.l3{{animation-delay:1s}}@keyframes l{{0%{{opacity:1}}34%,100%{{opacity:.25}}}}
.puff{{opacity:0;animation:puff 3s ease-out infinite}}@keyframes puff{{0%{{opacity:0;transform:none}}15%{{opacity:.7}}100%{{opacity:0;transform:translate(16px,-54px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<clipPath id="k"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="{c['bg']}"/>
<text x="30" y="62" font-size="36" font-weight="700" letter-spacing="-.6" fill="{c['ink']}">Twice by hand.</text>
<text x="970" y="62" font-size="36" font-weight="700" letter-spacing="-.6" text-anchor="end" fill="{c['ink']}">Then never again.</text>
<rect x="-10" y="{BELT}" width="{W + 20}" height="24" fill="{c['belt']}"/>
<path class="belt" d="M-100 {BELT + 2}H{W + 100}" stroke="{c['tick']}" stroke-width="4" stroke-dasharray="46"/>{rollers}
<path d="M90 {BELT + 24}V{H}M300 {BELT + 24}V{H}M700 {BELT + 24}V{H}M910 {BELT + 24}V{H}" stroke="{c['belt']}" stroke-width="12"/>
<rect x="366" y="180" width="268" height="102" fill="{c['hole']}"/>
{''.join(raw)}{''.join(done)}
<circle class="puff" cx="583" cy="72" r="9" fill="{c['soft']}"/><circle class="puff" style="animation-delay:-1.500s" cx="583" cy="72" r="6" fill="{c['soft']}"/>
<rect x="572" y="78" width="22" height="34" fill="{c['edge']}"/>
<g class="press"><rect x="424" y="62" width="70" height="14" rx="4" fill="{c['gear2']}"/><rect x="451" y="74" width="16" height="46" fill="{c['soft']}"/></g>
<rect x="378" y="104" width="244" height="{H - 104 - 14}" rx="18" fill="{c['body']}"/>
<path d="M378 180h-16v104h16zM622 180h16v104h-16z" fill="{c['edge']}"/>
<rect x="400" y="126" width="200" height="126" rx="12" fill="{c['panel']}"/>
{gear(464, 194, 36, 12, c['gear'], c['panel'], 'g1')}{gear(538, 184, 27, 9, c['gear2'], c['panel'], 'g2')}
<g fill="{c['gear2']}"><circle class="l1" cx="470" cy="292" r="8"/><circle class="l2" cx="500" cy="292" r="8"/><circle class="l3" cx="530" cy="292" r="8"/></g>
</g></svg>
""".replace("00s", "s").replace("500deg", "5deg").replace('600"', '6"')


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, colors in THEMES.items():
        (out / f"line-{name}.svg").write_text(draw(colors), encoding="utf-8")
