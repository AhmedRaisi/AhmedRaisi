"""Draws the pictures of this profile. No packages needed.

    python build.py            asks GitHub for the last year (needs GITHUB_TOKEN)
    python build.py file.json  uses a saved answer
"""
import base64, json, math, os, random, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "assets"
USER = os.environ.get("PROFILE_USER", "AhmedRaisi")
FONT = base64.b64encode((OUT / "font.woff2").read_bytes()).decode()
FACE = f"@font-face{{font-family:D;font-weight:100 1000;src:url(data:font/woff2;base64,{FONT}) format('woff2')}}text{{font-family:D,system-ui,sans-serif;text-rendering:geometricPrecision}}"
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
W, H = 1280, 760


def year():
    if len(sys.argv) > 1:
        answer = json.loads(Path(sys.argv[1]).read_text())
    else:
        ask = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            json.dumps({"query": ask, "variables": {"u": USER}}).encode(),
            {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile"},
        )
        answer = json.load(urllib.request.urlopen(req, timeout=60))
    return answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]


NIGHT = dict(
    sky=["#020b12", "#04202a", "#0a4a48", "#1f7f68", "#f0a85a"], stops=[0, 38, 66, 84, 100],
    far="#0b3a40", mid="#072a31", near="#051d24", sea=["#0b3f42", "#03161d"], ink="#ffffff", soft="#bfe3d6",
    ground="#0a2b30", line="#13444a", front=["#0d4a4a", "#0c5c50", "#0a7056", "#0b8a62"], lit="#ffd22e",
    top=["#17696a", "#178a72", "#1fb083", "#5fe0a8"], shade=0.58, windows=["#ffd97a", "#ffc233", "#fff0c2"], night=True)
DAY = dict(
    sky=["#6fc3d8", "#a5dce0", "#d7efe4", "#fbeecb", "#ffd9a0"], stops=[0, 35, 62, 84, 100],
    far="#b9cfc4", mid="#93b5a8", near="#6f9a8b", sea=["#4fb6b4", "#17808a"], ink="#04382c", soft="#1c5b4b",
    ground="#dfe9dc", line="#c5d8ca", front=["#ffffff", "#f6faf4", "#eaf6ee", "#d3efe0"], lit="#ffd22e",
    top=["#ffffff", "#e9fbf2", "#9be3c2", "#12a56f"], shade=0.86, windows=["#2b7f8c", "#3b98a0", "#1b6472"], night=False)


def dim(colour, by):
    n = int(colour[1:], 16)
    return "#%02x%02x%02x" % tuple(int(c * by) for c in (n >> 16, n >> 8 & 255, n & 255))


def pts(*p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)


def ridge(rnd, base, rise, step, sharp):
    p, x = [(-20, H)], -20
    while x < W + 40:
        t = x / W
        y = base - rise * (0.45 + 0.55 * math.sin(t * 5.1 + sharp) ** 2) * (0.55 + 0.45 * rnd.random())
        p.append((x, y))
        x += step * (0.6 + rnd.random() * 0.8)
    return pts(*p, (W + 40, base), (W + 40, H))


def city(c, cal):
    rnd = random.Random(7)
    days = [(w, d["weekday"], d["contributionCount"], d["date"]) for w, week in enumerate(cal["weeks"]) for d in week["contributionDays"]]
    best = max(1, max(d[2] for d in days))
    ox, oy, wx, wy, dx, dy = 92, 478, 21.2, 1.5, -7.2, 8.4
    at = lambda w, d: (ox + w * wx + d * dx, oy + w * wy + d * dy)
    out, flip, tall = [], [], []
    a, b, e, f = at(0, 0), at(len(cal["weeks"]), 0), at(len(cal["weeks"]), 7), at(0, 7)
    out.append(f'<polygon points="{pts(a, b, e, (e[0], e[1] + 9), (f[0], f[1] + 9), f)}" fill="{dim(c["ground"], .7)}"/><polygon points="{pts(a, b, e, f)}" fill="{c["ground"]}"/>')
    for d in range(1, 7):
        p, q = at(0, d), at(len(cal["weeks"]), d)
        out.append(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="{c["line"]}" stroke-width=".8"/>')
    for w, d, n, date in sorted(days):
        if not n:
            # A quiet day is a palm, now and then.
            if rnd.random() < 0.085:
                x, y = at(w + 0.5, d + 0.5)
                h = 9 + rnd.random() * 6
                leaf = "#1b8f66" if c["night"] else "#2f9e6c"
                out.append(f'<g stroke="{leaf}" fill="none" stroke-width="1.5" stroke-linecap="round"><path d="M{x:.1f} {y:.1f}v{-h:.1f}" stroke="{"#5b4a34" if c["night"] else "#9a7a52"}"/><path d="M{x:.1f} {y - h:.1f}q-5-4-7 1m7-1q-3-6-6-4m6 4q5-4 7 1m-7-1q3-6 6-4m-6 4v-4"/></g>')
            continue
        s = (n / best) ** 0.5
        h = 7 + 268 * s ** 1.25
        k = min(3, int(s * 4.6))
        i = 0.1
        p = [at(w + i, d + i), at(w + 1 - i, d + i), at(w + 1 - i, d + 1 - i), at(w + i, d + 1 - i)]
        up = [(x, y - h) for x, y in p]
        front, side = c["front"][k], dim(c["front"][k], c["shade"])
        g = [f'<polygon points="{pts(p[3], p[2], up[2], up[3])}" fill="{front}"/><polygon points="{pts(p[2], p[1], up[1], up[2])}" fill="{side}"/><polygon points="{pts(*up)}" fill="{c["top"][k]}"/>']
        # Windows: one storey is 7, three to a storey.
        rows = int((h - 5) // 7)
        lit, off = [], []
        for r in range(rows):
            for col in range(3):
                if rnd.random() < (0.55 if c["night"] else 0.8):
                    u = 0.16 + col * 0.27
                    x = p[3][0] + (p[2][0] - p[3][0]) * u
                    y = p[3][1] + (p[2][1] - p[3][1]) * u - 7.4 - r * 7
                    (lit if rnd.random() < 0.72 else off).append(f"M{x:.1f} {y:.1f}h2.7v3.4h-2.7z")
        if lit:
            g.append(f'<path d="{"".join(lit)}" fill="{rnd.choice(c["windows"])}"/>')
        if off:
            g.append(f'<path class="tw" style="animation-delay:{-rnd.random() * 9:.1f}s" d="{"".join(off)}" fill="{c["windows"][0]}"/>')
        mx, my = (up[0][0] + up[2][0]) / 2, (up[0][1] + up[2][1]) / 2
        if 12 < h < 62 and rnd.random() < 0.3:
            r = 4.6
            g.append(f'<path d="M{mx - r:.1f} {my:.1f}q0-{r * 1.5:.1f} {r:.1f}-{r * 1.9:.1f}q{r:.1f} {r * .4:.1f} {r:.1f} {r * 1.9:.1f}z" fill="{c["lit"] if c["night"] else "#12a56f"}" opacity=".92"/>')
        if h > 150:
            g.append(f'<path d="M{mx:.1f} {my:.1f}v-20" stroke="{c["top"][3]}" stroke-width="1.6"/><circle class="bl" style="animation-delay:{-rnd.random() * 2:.1f}s" cx="{mx:.1f}" cy="{my - 21:.1f}" r="2.7" fill="#ff5a4a"/>')
            tall.append((n, mx, my, date))
        out.append(f'<g class="b" style="animation-delay:{0.25 + w * 0.032 + d * 0.012:.2f}s;transform-origin:{p[2][0]:.0f}px {p[2][1]:.0f}px">{"".join(g)}</g>')
        # Its light on the water.
        if h > 26:
            fx, fy = at(w + 0.5, 7)
            flip.append(f'<rect x="{fx - 6:.1f}" y="{fy + 12:.1f}" width="12" height="{h * .62:.0f}" fill="{c["windows"][0] if c["night"] else "#ffffff"}" opacity="{.05 + .2 * s:.2f}"/>')
    return "".join(out), "".join(flip), max(tall, default=None)


def solid(name, night, x, y, r):
    """The real mark, laid exactly over the drones."""
    marks = json.loads((HERE / "parts/logos.json").read_text())
    if name == "sajel":
        return f'<clipPath id="tick"><path clip-rule="evenodd" d="{marks["sajel"]["edge"]}"/></clipPath><g transform="translate({x - r} {y - r}) scale({r / 150:.4f})"><g clip-path="url(#tick)"><image width="300" height="300" href="{marks["sajel"]["night" if night else "day"]}"/></g></g>'
    if name == "orbit":
        k = r * 2 / 59
        return f'<g transform="translate({x} {y}) scale({k:.4f}) translate(-31 -34)"><circle cx="31" cy="34" r="23" fill="none" stroke="url(#orb)" stroke-width="13"/><circle cx="50.5" cy="14.5" r="6.5" fill="url(#orb)"/></g>'
    if name == "almni":
        k = r * 2 / 99.24
        return f'<path transform="translate({x} {y}) scale({k:.4f}) translate(-50 -50)" fill-rule="evenodd" d="{marks["almni"]}" fill="{"#dfff3f" if night else "#2b36ff"}"/>'
    k = r * 2 / 121.29
    return f'<g transform="translate({x} {y}) scale({k:.4f}) translate(-60.64 -60.64)"><path fill-rule="evenodd" d="M60.64 0a60.64 60.64 0 1 0 .01 0zM39.18 39.18h42.93v42.93h-42.93z" fill="{"#ffffff" if night else "#002b57"}"/><path d="M82.11 82.11l-37.14 37.12c-20.9-5.56-37.37-22.02-42.93-42.94l37.14-37.11v42.93z" fill="#cb5b2b"/></g>'


def drones(c, x, y, r, turn):
    """Drones over the town: they fly in, lock into a mark, the mark lights up, they leave."""
    shapes = json.loads((HERE / "parts/drones.json").read_text())
    order, rnd, css, out = list(shapes), random.Random(3), [], []
    night, step = c["night"], 100 / len(shapes)
    air = "#ffffff" if night else "#0b6b50"

    def tint(name, k):
        n = int(k[1:], 16)
        rgb = [n >> 16, n >> 8 & 255, n & 255]
        if name == "almni":
            return "#dfff3f" if night else "#2b36ff"
        if name == "dil":
            return "#cb5b2b" if rgb[0] > 120 else ("#ffffff" if night else "#002b57")
        if name == "sajel" and night:
            return "#16966a" if sum(rgb) < 190 else "#5ccd7a" if sum(rgb) < 330 else "#baf08c"
        return k

    def put(px, py):
        return f"transform:translate({x + px * r:.0f}px,{y + py * r:.0f}px)"

    # In the air between two marks they circle the place where the next one forms.
    routes = []
    for name in order:
        spots = sorted(shapes[name], key=lambda s: math.atan2(s[1], s[0]))
        routes.append(spots)
    count = len(routes[0])
    for i in range(count):
        frames = []
        for n, name in enumerate(order):
            px, py, k = routes[n][i]
            s, turnby = n * step, 1.5
            a = math.atan2(py, px) - turnby
            far = 1.02 + rnd.random() ** 2 * .42
            come, go = 2.6 + rnd.random() * 2.6, 20.6 + rnd.random() * 1.2
            out_there = put(math.cos(a) * far, math.sin(a) * far * .94)
            if not n:
                first = f"{out_there};fill:{air}"
            frames.append(f"{s:.1f}%{{{out_there};fill:{air}}}{s + come:.1f}%{{{put(px, py)}}}{s + 5.4:.1f}%{{fill:{air}}}{s + 6.3:.1f}%{{fill:{tint(name, k)}}}{s + go:.1f}%{{{put(px, py)};fill:{tint(name, k)}}}")
        frames.append(f"100%{{{first}}}")
        px, py, k = routes[0][i]
        css.append(f"@keyframes d{i}{{{''.join(frames)}}}")
        out.append(f'<circle r="{r * .023:.1f}" style="animation-name:d{i};{put(px, py)}" fill="{tint(order[0], k)}"/>')
    marks = "".join(f'<g class="so" style="animation-delay:{n * turn / 4 - turn if n else 0:.2f}s{"" if n else ";opacity:1"}">{solid(name, night, x, y, r)}</g>' for n, name in enumerate(order))
    glow = f'<circle class="hg" cx="{x}" cy="{y}" r="{r * 1.75:.0f}" fill="url(#halo)"/>' if night else ""
    ring = f'<circle class="rg" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{air}" stroke-width="3"/>'
    q = turn / 4
    return f"""<style>.dr circle{{animation:{turn}s cubic-bezier(.5,0,.15,1) infinite}}
.dr{{animation:dr {q}s linear infinite}}@keyframes dr{{0%,30.5%,79%,100%{{opacity:1}}33%,76%{{opacity:0}}}}
.so{{opacity:0;animation:so {turn}s linear infinite}}@keyframes so{{0%,6%{{opacity:0}}7.6%,19.8%{{opacity:1}}20.9%,100%{{opacity:0}}}}
.rg{{opacity:0;transform-origin:{x}px {y}px;animation:rg {q}s cubic-bezier(.1,.7,.3,1) infinite}}@keyframes rg{{0%,23%{{opacity:0;transform:scale(.9)}}25%{{opacity:.55}}48%,100%{{opacity:0;transform:scale(1.42)}}}}
.hg{{transform-origin:{x}px {y}px;animation:hg {q}s ease-in-out infinite}}@keyframes hg{{0%,16%,94%,100%{{opacity:.35}}28%{{opacity:1.6;transform:scale(1.12)}}40%,80%{{opacity:1;transform:none}}}}
{"".join(css)}</style><defs><linearGradient id="orb" x1="78%" y1="6%" x2="22%" y2="94%"><stop stop-color="#FBBF24"/><stop offset=".45" stop-color="#F97316"/><stop offset="1" stop-color="#B91C1C"/></linearGradient></defs>{glow}<g class="dr">{"".join(out)}</g>{marks}{ring}"""


def dhow(c):
    hull, sail = ("#02090d", "#e8f6ee") if c["night"] else ("#6b4424", "#ffffff")
    lamp = '<circle cx="42" cy="-10" r="2.4" fill="#ffd22e"/><circle cx="42" cy="-10" r="9" fill="#ffd22e" opacity=".22"/>' if c["night"] else ""
    return f'<g class="dhow"><g class="bob"><path d="M-46-6q10 17 26 17h34q24 0 40-26q-20 11-50 11q-30 0-50-2z" fill="{hull}"/><path d="M-6-6v-66M22-7v-46" stroke="{hull}" stroke-width="2.6"/><path d="M-34-20q36-6 44-62q14 30 8 64q-26 6-52-2z" fill="{sail}"/><path d="M8-15q24-6 30-44q9 22 4 45q-16 5-34-1z" fill="{sail}" opacity=".88"/>{lamp}</g></g>'


def scene(c, cal, phone=False):
    rnd = random.Random(21)
    # On a phone we stand closer, at the busy end of the town.
    left, up, vw, vh = (548, 170, 720, 920) if phone else (0, 0, W, H)
    orb = (left + 590, 128) if phone else (1112, 118)
    build, light, tall = city(c, cal)
    total = f'{cal["totalContributions"]:,}'
    grad = "".join(f'<stop offset="{o}%" stop-color="{k}"/>' for o, k in zip(c["stops"], c["sky"]))
    sky = []
    if c["night"]:
        for _ in range(170):
            x, y, r = rnd.random() * W, rnd.random() ** 1.3 * (400 + up) - up, 0.5 + rnd.random() ** 3 * 1.5
            tw = f' class="tw" style="animation-delay:{-rnd.random() * 9:.1f}s"' if rnd.random() < 0.4 else ""
            sky.append(f'<circle{tw} cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{.35 + rnd.random() * .6:.2f}"/>')
        sky.append('<g filter="url(#soft)" opacity=".75"><path class="au" d="M-100 260Q180 90 430 210T900 150T1400 220L1400 300Q1120 210 880 250T420 300T-100 350z" fill="url(#aur)"/><path class="au two" d="M-100 180Q260 60 560 150T1400 90L1400 150Q980 160 620 215T-100 250z" fill="url(#aur)" opacity=".7"/></g>')
        sky.append(f'<g transform="translate({orb[0]} {orb[1]})"><circle r="96" fill="#fff3c9" opacity=".07"/><circle r="62" fill="#fff3c9" opacity=".09"/><path d="M14-38a40 40 0 1 0 26 52a32 32 0 1 1-26-52z" fill="#fff3c9"/></g>')
        sky.append('<path class="st" d="M0 0l-120 34" stroke="url(#tail)" stroke-width="2.4" stroke-linecap="round"/><path class="st late" d="M0 0l-90 30" stroke="url(#tail)" stroke-width="2" stroke-linecap="round"/>')
    else:
        sky.append(f'<g transform="translate({orb[0]} {orb[1]})"><circle r="120" fill="#fff" opacity=".22"/><circle r="78" fill="#fff" opacity=".35"/><circle r="44" fill="#ffd22e"/></g>')
        for x, y, z, t in ((180, 300, 1, 90), (620, 330, .9, 120), (930, 270, .8, 80)):
            sky.append(f'<g class="cl" style="animation-duration:{t}s"><g transform="translate({x} {y}) scale({z})" fill="#fff" opacity=".75"><rect x="-60" y="0" width="130" height="20" rx="10"/><circle cx="-14" cy="0" r="22"/><circle cx="20" cy="-4" r="28"/></g></g>')
    lines = [("Sajel", "One place for a team\u2019s work"), ("Orbit", "Where Oman trades next"), ("Almni", "Learn without limits"), ("Diligion", "Where diligence meets vision")]
    wide = [494, 464, 402, 556]
    T = 24
    show = drones(c, *((left + 160, 206, 108) if phone else (850, 156, 126)), T)
    words = "".join(f'<g class="ln" style="animation-delay:{i * T / 4 - T if i else -T:.2f}s{"" if i else ";opacity:1"}"><rect class="hl" style="animation-delay:{i * T / 4 - T:.2f}s" x="64" y="186" width="{wide[i]}" height="50" rx="11" fill="#ffd22e"/><text x="80" y="221" font-size="30" font-weight="650" letter-spacing="-.4" fill="#0b1a14">{t[0]}<tspan dx="14" font-weight="480">{t[1]}</tspan></text></g>' for i, t in enumerate(lines))
    glints = "".join(f'<rect class="gl" style="animation-delay:{-rnd.random() * 6:.1f}s" x="{rnd.random() * W:.0f}" y="{634 + rnd.random() * 118:.0f}" width="{16 + rnd.random() * 60:.0f}" height="1.6" rx="1" fill="{"#ffd97a" if c["night"] else "#ffffff"}" opacity=".5"/>' for _ in range(64))
    mark = ""
    if tall:
        n, x, y, date = tall
        months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
        day = f"{int(date[8:])} {months[int(date[5:7]) - 1]}"
        x2 = min(x, W - 120)
        grow = f' transform="translate({x:.0f} {y - 28:.0f}) scale(1.45) translate({-x:.0f} {28 - y:.0f})"' if phone else ""
        mark = f'<g{grow}><g class="mk"><rect x="{x2 - 62:.0f}" y="{y - 78:.0f}" width="124" height="44" rx="11" fill="{"#ffffff" if c["night"] else "#04382c"}"/><path d="M{x - 6:.0f} {y - 35:.0f}h12l-6 7z" fill="{"#ffffff" if c["night"] else "#04382c"}"/><text x="{x2:.0f}" y="{y - 59:.0f}" text-anchor="middle" font-size="15" font-weight="700" fill="{"#0b1a14" if c["night"] else "#fff"}">{n} in a day</text><text x="{x2:.0f}" y="{y - 43:.0f}" text-anchor="middle" font-size="12" font-weight="500" fill="{"#46605a" if c["night"] else "#bfe3d6"}">{day}</text></g></g>'
    css = f"""{FACE}
.b{{animation:rise 1.1s cubic-bezier(.2,.9,.25,1.06) backwards}}@keyframes rise{{from{{transform:scaleY(0)}}}}
.tw{{animation:tw 9s ease-in-out infinite}}@keyframes tw{{0%,42%,100%{{opacity:1}}50%,88%{{opacity:.12}}}}
.bl{{animation:bl 2s steps(1) infinite}}@keyframes bl{{50%{{opacity:.15}}}}
.au{{animation:au 16s ease-in-out infinite alternate}}.two{{animation-duration:23s;animation-direction:alternate-reverse}}@keyframes au{{from{{transform:translateX(-60px) scaleY(.85)}}to{{transform:translateX(60px) scaleY(1.15)}}}}
.st{{opacity:0;animation:st 11s linear 3s infinite}}.late{{animation-delay:8.5s}}@keyframes st{{0%{{opacity:0;transform:translate(1000px,20px)}}1%{{opacity:1}}7%{{opacity:0;transform:translate(560px,150px)}}100%{{opacity:0;transform:translate(560px,150px)}}}}
.late{{animation-name:st2}}@keyframes st2{{0%{{opacity:0;transform:translate(700px,10px)}}1%{{opacity:1}}6%{{opacity:0;transform:translate(330px,130px)}}100%{{opacity:0}}}}
.cl{{animation:cl 90s linear infinite alternate}}@keyframes cl{{to{{transform:translateX(120px)}}}}
.dhow{{transform:translate(880px,712px);animation:sail 70s linear infinite}}@keyframes sail{{from{{transform:translate(-90px,712px)}}to{{transform:translate(1380px,712px)}}}}
.dhow{{animation-delay:-36s}}.bob{{animation:bob 4s ease-in-out infinite alternate}}@keyframes bob{{from{{transform:translateY(-2px) rotate(-1.2deg)}}to{{transform:translateY(3px) rotate(1.4deg)}}}}
.gl{{animation:gl 6s ease-in-out infinite}}@keyframes gl{{50%{{opacity:.06;transform:translateX(12px)}}}}
.ln{{opacity:0;animation:ln {T}s infinite}}@keyframes ln{{0%{{opacity:0;transform:translateY(8px)}}2%,23.5%{{opacity:1;transform:none}}25%,100%{{opacity:0;transform:translateY(-6px)}}}}
.hl{{transform-origin:64px 0;animation:hl {T}s cubic-bezier(.3,.8,.2,1) infinite}}@keyframes hl{{0%{{transform:scaleX(.04)}}4%,100%{{transform:none}}}}
.mk{{animation:mk .6s cubic-bezier(.2,1.4,.4,1) 3s backwards}}@keyframes mk{{from{{opacity:0;transform:translateY(12px)}}}}
{CALM}"""
    veil = '<rect y="-200" width="1280" height="960" fill="url(#veil)"/>' if c["night"] else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" role="img" aria-label="Ahmed Al Raisi. I build Sajel, Orbit, Almni and Diligion. {total} contributions in a year, drawn as a city by the sea: every day is a building.">
<style>{css}</style><defs><linearGradient id="sky" x2="0" y2="1">{grad}</linearGradient><linearGradient id="sea" x2="0" y2="1"><stop stop-color="{c["sea"][0]}"/><stop offset="1" stop-color="{c["sea"][1]}"/></linearGradient><radialGradient id="halo"><stop stop-color="#5fe0a8" stop-opacity=".2"/><stop offset="1" stop-color="#5fe0a8" stop-opacity="0"/></radialGradient><linearGradient id="aur" x2="0" y2="1"><stop stop-color="#2bf0a8" stop-opacity="0"/><stop offset=".55" stop-color="#2bf0a8" stop-opacity=".5"/><stop offset="1" stop-color="#1fb0c8" stop-opacity="0"/></linearGradient><linearGradient id="tail"><stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><linearGradient id="veil" x2="1"><stop stop-color="#020b12" stop-opacity=".34"/><stop offset=".6" stop-color="#020b12" stop-opacity="0"/></linearGradient><linearGradient id="fade" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="wet"><rect y="540" width="{W}" height="220" fill="url(#fade)"/></mask><filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="26"/></filter><filter id="run" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3 5"/></filter><clipPath id="all"><rect width="{vw}" height="{vh}" rx="{34 if phone else 22}"/></clipPath></defs>
<g clip-path="url(#all)"><g transform="translate({-left} {up})"><rect y="{-up}" width="{W}" height="{H + up}" fill="url(#sky)"/><g>{"".join(sky)}</g>
<polygon points="{ridge(rnd, 470, 190, 46, .4)}" fill="{c["far"]}"/><polygon points="{ridge(rnd, 480, 128, 36, 1.7)}" fill="{c["mid"]}"/><polygon points="{ridge(rnd, 492, 66, 28, 2.9)}" fill="{c["near"]}"/>
<rect y="488" width="{W}" height="272" fill="url(#sea)"/><g mask="url(#wet)"><g filter="url(#run)">{light}</g></g>{glints}
{build}{dhow(c)}{veil}{show}{mark}</g>
<g transform="{"translate(-16 -4)" if phone else ""}"><text x="60" y="142" font-size="92" font-weight="760" letter-spacing="-3.6" fill="{c["ink"]}">Ahmed Al Raisi</text>{words}</g></g></svg>"""


if __name__ == "__main__":
    cal = year()
    for name, colours in (("city-night", NIGHT), ("city-day", DAY)):
        for end, phone in (("", False), ("-phone", True)):
            (OUT / f"{name}{end}.svg").write_text(scene(colours, cal, phone))
