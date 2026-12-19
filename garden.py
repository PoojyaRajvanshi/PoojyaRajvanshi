"""Botanical contribution garden: plants (levels 0-5) + a magical light that
travels through every cell. Writes an animated SVG.  DEMO=1 -> fake data."""
import json
import math
import os
import random
import urllib.error
import urllib.request
from datetime import date

USERNAME = "PoojyaRajvanshi"
OUT = os.environ.get("OUT", "assets/contribution-garden.svg")

BG, BG2 = "#0A3323", "#061f15"
MOSS, BEIGE, ROSE, MID = "#839958", "#F7F4D5", "#D3968C", "#105666"
PHLOX, VERB, PERI = "#CAA9F3", "#B37AD4", "#7997E6"
PETALS = [PHLOX, ROSE, VERB, PERI, "#E7B8DD"]  # lavender / pink shades

C, P = 15, 18          # cell size, pitch
LEFT, TOP = 42, 58
W = 1012


# ------------------------------------------------------------ data
def fetch():
    if os.environ.get("DEMO"):
        rnd = random.Random(7)
        weeks, d0 = [], 0
        for w in range(53):
            days = []
            for d in range(7):
                if w == 52 and d > 3:
                    break
                r = rnd.random()
                n = 0 if r < .45 else rnd.choice([1, 1, 2, 2, 3, 4, 5, 7])
                days.append({"date": f"2026-{1 + w * 7 // 31 % 12:02d}-{1 + d:02d}",
                             "contributionCount": n, "weekday": d})
            weeks.append({"contributionDays": days})
        return weeks, sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])

    token = os.environ.get("CONTRIBUTION_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Set CONTRIBUTION_TOKEN (or GITHUB_TOKEN).")
    q = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{totalContributions weeks{contributionDays{
      date contributionCount weekday}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": USERNAME}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "poojya-garden"})
    try:
        with urllib.request.urlopen(req) as r:
            res = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"GitHub API {e.code}: {e.read().decode()}")
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["weeks"], cal["totalContributions"]


# ------------------------------------------------------------ art
def petals_ring(cx, cy, r, pr, n=5, off=-90):
    return "".join(
        f'<circle cx="{cx + r * math.cos(math.radians(off + i * 360 / n)):.2f}" '
        f'cy="{cy + r * math.sin(math.radians(off + i * 360 / n)):.2f}" r="{pr}"/>'
        for i in range(n))


def lotus_petals(color):
    g = '<g transform="translate(7.5 8.5)">'
    for a in (-64, 64):
        g += f'<ellipse cy="-5.2" rx="2.3" ry="5.6" transform="rotate({a})" fill="{VERB}" opacity=".85"/>'
    for a in (-38, 38):
        g += f'<ellipse cy="-5.8" rx="2.4" ry="6.2" transform="rotate({a})" fill="{color}"/>'
    for a in (-14, 14):
        g += f'<ellipse cy="-6" rx="2.2" ry="6.4" transform="rotate({a})" fill="#F2C6C0"/>'
    g += f'<ellipse cy="-6.2" rx="2.1" ry="6.6" fill="{BEIGE}" opacity=".92"/>'
    g += '<circle cy="-2.4" r="1" fill="#F7E08A"/></g>'
    return g


def leaf(d, f=MOSS):
    return f'<path d="{d}" fill="{f}"/>'


def defs():
    s = f"""
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<radialGradient id="orb"><stop offset="0" stop-color="{BEIGE}" stop-opacity=".95"/><stop offset=".35" stop-color="{PHLOX}" stop-opacity=".6"/><stop offset="1" stop-color="{VERB}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{PHLOX}" stop-opacity=".55"/><stop offset="1" stop-color="{PHLOX}" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="1.3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<!-- level 1 : sprout -->
<g id="l1"><path d="M7.5 15V10.5" stroke="{MOSS}" stroke-width="1.4" stroke-linecap="round"/>
{leaf("M7.5 11C4.5 11.2 3 9.6 3 7.4 6 7.4 7.5 8.8 7.5 11Z")}{leaf("M7.5 10.2C10.3 10.2 12 8.6 12 6.4 9 6.4 7.5 7.9 7.5 10.2Z", "#9fb374")}</g>
<!-- level 2 : young plant -->
<g id="l2"><path d="M7.5 15V5.5" stroke="{MOSS}" stroke-width="1.5" stroke-linecap="round"/>
{leaf("M7.5 12.4C3.5 12.6 1.8 10.4 1.8 8 5.8 8 7.5 9.8 7.5 12.4Z")}{leaf("M7.5 9.8C11 9.8 13 7.8 13 5.2 9.2 5.2 7.5 7.1 7.5 9.8Z", "#9fb374")}{leaf("M7.5 6C6 5 6 3.4 7.5 2.2 9 3.4 9 5 7.5 6Z", "#b5c98a")}</g>
<!-- level 3 : bud -->
<g id="l3"><path d="M7.5 15V6.5" stroke="{MOSS}" stroke-width="1.5" stroke-linecap="round"/>
{leaf("M7.5 12.6C4 12.8 2.4 10.8 2.4 8.6 6 8.6 7.5 10.4 7.5 12.6Z")}{leaf("M7.5 11C10.6 11 12.4 9.2 12.4 7 9 7 7.5 8.6 7.5 11Z", "#9fb374")}
<path d="M7.5 7.4C4.8 6 4.8 2.8 7.5 0.6 10.2 2.8 10.2 6 7.5 7.4Z" fill="currentColor"/>
<path d="M7.5 7.4C5 7.9 3.4 6.4 3.2 4.2 5.5 4.5 7 5.6 7.5 7.4ZM7.5 7.4C10 7.9 11.6 6.4 11.8 4.2 9.5 4.5 8 5.6 7.5 7.4Z" fill="currentColor" opacity=".75"/>
<path d="M7.5 7V2.6" stroke="{BEIGE}" stroke-opacity=".5" stroke-width=".6"/></g>
<!-- level 4 : flower -->
<g id="l4"><path d="M7.5 15V6" stroke="{MOSS}" stroke-width="1.5" stroke-linecap="round"/>
{leaf("M7.5 12.8C4 13 2.2 11 2.2 8.8 5.8 8.8 7.5 10.6 7.5 12.8Z")}{leaf("M7.5 10.4C10.8 10.4 12.6 8.6 12.6 6.6 9.2 6.6 7.5 8.2 7.5 10.4Z", "#9fb374")}
<g fill="currentColor" opacity=".95">{petals_ring(7.5, 4.4, 3.1, 2.4)}</g>
<circle cx="7.5" cy="4.4" r="1.7" fill="{BEIGE}"/><circle cx="7.5" cy="4.4" r=".7" fill="{ROSE}"/></g>
<!-- level 5 : lotus in full bloom -->
<g id="l5"><circle cx="7.5" cy="4.5" r="11" fill="url(#halo)" class="pulse"/>
<path d="M7.5 15V8" stroke="{MOSS}" stroke-width="1.5" stroke-linecap="round"/>
{leaf("M7.5 13C3.6 13.2 1.8 11.2 1.8 9 5.6 9 7.5 10.8 7.5 13Z")}{leaf("M7.5 12C11 12 13 10.2 13 8 9.4 8 7.5 9.6 7.5 12Z", "#9fb374")}
<g filter="url(#glow)">{lotus_petals("currentColor")}</g>
<path class="tw" d="M13.2 0.6l.55 1.3 1.3.55-1.3.55-.55 1.3-.55-1.3-1.3-.55 1.3-.55z" fill="{BEIGE}"/></g>
"""
    return s


CSS = """
.sw{animation:sway 4.6s ease-in-out infinite alternate;transform-origin:7.5px 15px}
@keyframes sway{from{transform:rotate(-4.5deg)}to{transform:rotate(4.5deg)}}
.tw{animation:tw 2.8s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
.pulse{animation:pulse 3.2s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}
.blink{animation:tw 1.6s steps(2,end) infinite}
text{font-family:'Courier New',monospace}
.serif{font-family:Georgia,serif}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def pos(c, r):
    return LEFT + c * P, TOP + r * P


def build(weeks, total):
    nweeks = len(weeks)
    out = []
    height = TOP + 7 * P + 56

    # --- plants
    rnd = random.Random(42)
    plants = []
    for c, w in enumerate(weeks):
        for d in w["contributionDays"]:
            n = d["contributionCount"]
            if n == 0:
                continue  # empty day stays completely empty
            lvl = min(n, 5)
            x, y = pos(c, d["weekday"])
            col = PETALS[(c * 7 + d["weekday"] * 3) % len(PETALS)]
            delay = -rnd.random() * 4.6
            plants.append(
                f'<g transform="translate({x} {y})" style="color:{col}">'
                f'<use class="sw" href="#l{lvl}" style="animation-delay:{delay:.2f}s"/></g>')

    # --- travelling light path (snakes through every column)
    pts = []
    for c in range(nweeks):
        x = LEFT + c * P + C / 2
        ys = [TOP + C / 2, TOP + 6 * P + C / 2]
        if c % 2:
            ys.reverse()
        pts += [(x, ys[0]), (x, ys[1])]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'viewBox="0 0 {W} {height}" width="100%" role="img" '
               f'aria-label="Botanical contribution garden of {USERNAME}">')
    out.append(f"<style>{CSS}</style><defs>{defs()}"
               f'<clipPath id="r"><rect width="{W}" height="{height}" rx="16"/></clipPath></defs>')
    out.append(f'<g clip-path="url(#r)"><rect width="{W}" height="{height}" fill="url(#bg)"/>')

    # faint cyber grid
    for gx in range(0, W, 34):
        out.append(f'<path d="M{gx} 0V{height}" stroke="{PERI}" stroke-opacity=".035"/>')
    for gy in range(0, height, 34):
        out.append(f'<path d="M0 {gy}H{W}" stroke="{PERI}" stroke-opacity=".035"/>')
    out.append(f'<rect width="{W}" height="2" fill="{PHLOX}" opacity=".13">'
               f'<animate attributeName="y" values="0;{height};0" dur="9s" repeatCount="indefinite"/></rect>')

    # fireflies
    fr = random.Random(3)
    for i in range(9):
        fx, fy = fr.randint(40, W - 40), fr.randint(40, height - 40)
        dx, dy = fr.choice([-1, 1]) * fr.randint(30, 80), fr.randint(-30, 30)
        dur = fr.randint(9, 18)
        out.append(
            f'<circle cx="{fx}" cy="{fy}" r="1.6" fill="{BEIGE}" filter="url(#glow)">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="M0,0 C{dx / 2},{-dy} {dx},{dy} {dx},0 S{dx / 2},{dy} 0,0"/>'
            f'<animate attributeName="opacity" values=".1;1;.1" dur="{fr.randint(2, 5)}s" repeatCount="indefinite"/></circle>')

    # header
    out.append(f'<g transform="translate(22 12) scale(1.3)" style="color:{PHLOX}"><use href="#l4"/></g>')
    out.append(f'<text x="48" y="32" class="serif" font-size="18" font-style="italic" fill="{BEIGE}">'
               f"Poojya's little contribution garden</text>")
    out.append(f'<text x="{W - 24}" y="32" text-anchor="end" font-size="12" fill="{PHLOX}" opacity=".85">'
               f'{total} blooms in the last year</text>')
    out.append(f'<text x="{W - 24}" y="47" text-anchor="end" font-size="10" fill="{PERI}" opacity=".7">'
               f'// garden.exe <tspan class="blink">●</tspan> live</text>')

    # month labels
    last = -9
    prev_m = None
    for c, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        m = int(w["contributionDays"][0]["date"][5:7])
        if m != prev_m and c - last >= 3:
            out.append(f'<text x="{LEFT + c * P}" y="{TOP - 7}" font-size="10" fill="{MOSS}">'
                       f'{date(2000, m, 1).strftime("%b")}</text>')
            last = c
        prev_m = m
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="{LEFT - 8}" y="{TOP + r * P + 11}" text-anchor="end" font-size="9" fill="{MOSS}" opacity=".8">{name}</text>')

    # light trail + plants + orb
    out.append(f'<path d="{path}" fill="none" stroke="{PHLOX}" stroke-opacity=".07" stroke-dasharray="2 6"/>')
    out += plants
    dur = 70
    for i, (rad, op) in enumerate([(2.2, .35), (2.8, .5), (3.4, .65), (4, .8), (4.6, .9)][::-1]):
        out.append(
            f'<circle r="{rad}" fill="{PHLOX}" opacity="{op}" filter="url(#glow)">'
            f'<animateMotion dur="{dur}s" begin="{(5 - i) * .16:.2f}s" repeatCount="indefinite" path="{path}"/></circle>')
    out.append(
        f'<g><circle r="15" fill="url(#orb)"/><circle r="2.6" fill="{BEIGE}" filter="url(#glow)"/>'
        f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></g>')

    # legend
    ly = TOP + 7 * P + 24
    out.append(f'<text x="{LEFT}" y="{ly + 10}" font-size="10" fill="{MOSS}">less</text>')
    lx = LEFT + 34
    out.append(f'<circle cx="{lx + 7}" cy="{ly + 8}" r="5" fill="none" stroke="{MOSS}" stroke-opacity=".45" stroke-dasharray="2 2"/>')
    out.append(f'<text x="{lx + 7}" y="{ly + 30}" text-anchor="middle" font-size="9" fill="{MOSS}">0</text>')
    for lvl in range(1, 6):
        x = lx + lvl * 30
        col = PETALS[lvl % len(PETALS)]
        out.append(f'<g transform="translate({x} {ly - 3})" style="color:{col}"><use href="#l{lvl}"/></g>')
        out.append(f'<text x="{x + 7}" y="{ly + 30}" text-anchor="middle" font-size="9" fill="{MOSS}">{lvl if lvl < 5 else "5+"}</text>')
    out.append(f'<text x="{lx + 6 * 30 + 4}" y="{ly + 10}" font-size="10" fill="{MOSS}">more</text>')
    out.append(f'<text x="{W - 24}" y="{ly + 10}" text-anchor="end" font-size="10" fill="{PERI}" opacity=".7">1 commit = 1 seed · every day counts</text>')

    # frame + corner brackets
    out.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="16" fill="none" stroke="{PHLOX}" stroke-opacity=".28"/>')
    for (x, y, sx, sy) in ((10, 10, 1, 1), (W - 10, 10, -1, 1), (10, height - 10, 1, -1), (W - 10, height - 10, -1, -1)):
        out.append(f'<path d="M{x} {y + 14 * sy}V{y}H{x + 14 * sx}" fill="none" stroke="{VERB}" stroke-opacity=".7" stroke-width="1.4"/>')
    out.append("</g></svg>")
    return "".join(out)


if __name__ == "__main__":
    weeks, total = fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(weeks, total))
    print(f"garden written -> {OUT} ({total} contributions)")
