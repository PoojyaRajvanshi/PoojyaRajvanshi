"""
The Living Garden — Botanical GitHub Contribution Calendar Generator.
Queries GitHub's GraphQL API for real contribution data and renders an
atelier-themed SVG where each day grows from empty soil to full bloom.
Set DEMO=1 to preview locally with deterministic sample data.
"""
import json
import math
import os
import random
import urllib.error
import urllib.request
from datetime import date

USERNAME = os.environ.get("GITHUB_USERNAME", "PoojyaRajvanshi")
OUT = os.environ.get("OUT", "assets/contribution-garden.svg")

# Digital Atelier Palette
BG_TOP = "#051A12"
BG_MID = "#0A3323"
BG_BOT = "#0E3E2B"
SOIL = "#2B241E"
SOIL_HIGHLIGHT = "#463A30"
MOSS = "#839958"
LEAF_LIGHT = "#A8BC7C"
IVORY = "#F7F4D5"
ROSE = "#D3968C"
PHLOX = "#CAA9F3"
VERBENA = "#B37AD4"
PETALS = [PHLOX, ROSE, VERBENA, "#D8BDF7", "#E7B8DD"]

CELL = 15
PITCH = 18
LEFT = 46
TOP = 72
WIDTH = 1016


def fetch_contributions():
    """Fetch real contribution calendar via GitHub GraphQL API (or DEMO mode)."""
    if os.environ.get("DEMO"):
        rnd = random.Random(7)
        weeks = []
        for w in range(53):
            days = []
            for d in range(7):
                if w == 52 and d > 3:
                    break
                r = rnd.random()
                if r < 0.44:
                    n = 0
                elif r < 0.66:
                    n = 1
                elif r < 0.82:
                    n = rnd.choice([2, 3])
                elif r < 0.93:
                    n = rnd.choice([4, 5, 6])
                else:
                    n = rnd.choice([7, 9, 11])
                days.append({
                    "date": f"2026-{1 + (w * 7 // 31) % 12:02d}-{1 + d:02d}",
                    "contributionCount": n,
                    "weekday": d,
                })
            weeks.append({"contributionDays": days})
        total = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
        return weeks, total

    token = os.environ.get("CONTRIBUTION_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("Set CONTRIBUTION_TOKEN (or GITHUB_TOKEN) to fetch contribution data.")

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                weekday
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "digital-atelier-garden",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            res = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        raise RuntimeError(f"GitHub API {err.code}: {err.read().decode('utf-8', errors='replace')}")

    if res.get("errors"):
        raise RuntimeError(f"GraphQL errors: {res['errors']}")

    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["weeks"], cal["totalContributions"]


def level_for_count(count):
    """Map contribution count to 0 (soil) .. 4 (full bloom)."""
    if count <= 0:
        return 0
    if count == 1:
        return 1
    if count <= 3:
        return 2
    if count <= 6:
        return 3
    return 4


def petals_ring(cx, cy, r, pr, n=5, off=-90):
    return "".join(
        f'<circle cx="{cx + r * math.cos(math.radians(off + i * 360 / n)):.2f}" '
        f'cy="{cy + r * math.sin(math.radians(off + i * 360 / n)):.2f}" r="{pr}"/>'
        for i in range(n)
    )


def lotus_bloom(color):
    parts = ['<g transform="translate(7.5 8.5)">']
    for angle in (-60, 60):
        parts.append(f'<ellipse cy="-5" rx="2.2" ry="5.4" transform="rotate({angle})" fill="{VERBENA}" opacity="0.85"/>')
    for angle in (-34, 34):
        parts.append(f'<ellipse cy="-5.6" rx="2.3" ry="6" transform="rotate({angle})" fill="{color}"/>')
    for angle in (-13, 13):
        parts.append(f'<ellipse cy="-5.9" rx="2.1" ry="6.2" transform="rotate({angle})" fill="#F2C6C0"/>')
    parts.append(f'<ellipse cy="-6.1" rx="2" ry="6.4" fill="{IVORY}" opacity="0.95"/>')
    parts.append('<circle cy="-2.2" r="1" fill="#F7E08A"/></g>')
    return "".join(parts)


def defs():
    soil_base = (
        f'<path d="M2.2 14.2 Q7.5 11.4 12.8 14.2 Z" fill="{SOIL}"/>'
        f'<path d="M3.8 14.2 Q7.5 12.4 11.2 14.2 Z" fill="{SOIL_HIGHLIGHT}" opacity="0.7"/>'
    )
    return f"""
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{BG_TOP}"/>
      <stop offset="55%" stop-color="{BG_MID}"/>
      <stop offset="100%" stop-color="{BG_BOT}"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop offset="0%" stop-color="{PHLOX}" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="{PHLOX}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="firefly">
      <stop offset="0%" stop-color="{IVORY}" stop-opacity="1"/>
      <stop offset="45%" stop-color="{PHLOX}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{PHLOX}" stop-opacity="0"/>
    </radialGradient>
    <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="1.3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>

    <!-- 0: Empty soil -->
    <g id="l0">
      {soil_base}
      <circle cx="5.5" cy="13.2" r="0.5" fill="{MOSS}" opacity="0.35"/>
      <circle cx="9.6" cy="13.4" r="0.45" fill="{MOSS}" opacity="0.28"/>
    </g>

    <!-- 1: Seed -->
    <g id="l1">
      {soil_base}
      <ellipse cx="7.5" cy="11.6" rx="1.7" ry="2.3" transform="rotate(-14 7.5 11.6)" fill="{LEAF_LIGHT}"/>
      <path d="M7.5 10.2 C7.8 8.7 8.9 8.1 9.8 8.3" fill="none" stroke="{MOSS}" stroke-width="1.1" stroke-linecap="round"/>
    </g>

    <!-- 2: Growing leaves -->
    <g id="l2">
      {soil_base}
      <path d="M7.5 13.5 V6.2" stroke="{MOSS}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M7.5 11.2 C3.8 11.4 2.2 9.4 2.2 7.2 C5.6 7.2 7.5 9 7.5 11.2 Z" fill="{MOSS}"/>
      <path d="M7.5 9.2 C10.8 9.2 12.6 7.4 12.6 5.2 C9.2 5.2 7.5 7 7.5 9.2 Z" fill="{LEAF_LIGHT}"/>
    </g>

    <!-- 3: Blooming flower -->
    <g id="l3">
      {soil_base}
      <path d="M7.5 13.5 V6.2" stroke="{MOSS}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M7.5 11.8 C4.2 12 2.6 10.2 2.6 8.2 C5.8 8.2 7.5 9.8 7.5 11.8 Z" fill="{MOSS}"/>
      <path d="M7.5 10.2 C10.4 10.2 12.2 8.6 12.2 6.8 C9.2 6.8 7.5 8.2 7.5 10.2 Z" fill="{LEAF_LIGHT}"/>
      <g fill="currentColor" opacity="0.95">{petals_ring(7.5, 4.4, 3.0, 2.3)}</g>
      <circle cx="7.5" cy="4.4" r="1.6" fill="{IVORY}"/>
      <circle cx="7.5" cy="4.4" r="0.65" fill="{ROSE}"/>
    </g>

    <!-- 4: Fully grown flower (Lotus) -->
    <g id="l4">
      <circle cx="7.5" cy="4.8" r="10.5" fill="url(#halo)" class="pulse"/>
      {soil_base}
      <path d="M7.5 13.5 V8" stroke="{MOSS}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M7.5 12.2 C3.8 12.4 2.2 10.6 2.2 8.6 C5.8 8.6 7.5 10.2 7.5 12.2 Z" fill="{MOSS}"/>
      <path d="M7.5 11.2 C10.8 11.2 12.6 9.6 12.6 7.6 C9.2 7.6 7.5 9.2 7.5 11.2 Z" fill="{LEAF_LIGHT}"/>
      <g filter="url(#glow)">{lotus_bloom("currentColor")}</g>
      <path class="tw" d="M13 0.8 l0.5 1.1 1.1 0.5 -1.1 0.5 -0.5 1.1 -0.5 -1.1 -1.1 -0.5 1.1 -0.5 z" fill="{IVORY}"/>
    </g>
    """


CSS = """
.sw { animation: sway 5s ease-in-out infinite alternate; transform-origin: 7.5px 14px; }
@keyframes sway { from { transform: rotate(-3.5deg); } to { transform: rotate(3.5deg); } }
.tw { animation: tw 3.2s ease-in-out infinite; }
@keyframes tw { 0%, 100% { opacity: 0.3; } 50% { opacity: 1; } }
.pulse { animation: pulse 3.6s ease-in-out infinite; }
@keyframes pulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 0.95; } }
.serif { font-family: Georgia, 'Times New Roman', serif; }
.mono { font-family: 'Courier New', Courier, monospace; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


def pos(col, row):
    return LEFT + col * PITCH, TOP + row * PITCH


def build_svg(weeks, total):
    height = TOP + 7 * PITCH + 66
    rnd = random.Random(42)
    cells = []

    for c, w in enumerate(weeks):
        for d in w["contributionDays"]:
            count = d["contributionCount"]
            lvl = level_for_count(count)
            x, y = pos(c, d["weekday"])
            if lvl == 0:
                cells.append(f'<g transform="translate({x} {y})"><use href="#l0"/></g>')
            elif lvl == 1:
                cells.append(f'<g transform="translate({x} {y})"><use href="#l1"/></g>')
            else:
                col = PETALS[(c * 7 + d["weekday"] * 3) % len(PETALS)]
                delay = -rnd.random() * 5.0
                cells.append(
                    f'<g transform="translate({x} {y})" style="color:{col}">'
                    f'<use class="sw" href="#l{lvl}" style="animation-delay:{delay:.2f}s"/></g>'
                )

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {WIDTH} {height}" width="100%" role="img" '
        f'aria-label="The Living Garden — Contribution Calendar of {USERNAME}">',
        f'<style>{CSS}</style>',
        f'<defs>{defs()}<clipPath id="clip"><rect width="{WIDTH}" height="{height}" rx="18"/></clipPath></defs>',
        f'<g clip-path="url(#clip)"><rect width="{WIDTH}" height="{height}" fill="url(#bg)"/>',
    ]

    fr = random.Random(9)
    for _ in range(8):
        fx, fy = fr.randint(60, WIDTH - 60), fr.randint(50, height - 45)
        dx, dy = fr.choice([-1, 1]) * fr.randint(24, 64), fr.randint(-20, 20)
        dur = fr.randint(10, 18)
        out.append(
            f'<circle cx="{fx}" cy="{fy}" r="5" fill="url(#firefly)">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" '
            f'path="M0,0 C{dx / 2},{-dy} {dx},{dy} {dx},0 S{dx / 2},{dy} 0,0"/>'
            f'<animate attributeName="opacity" values="0.2;0.95;0.2" dur="{fr.randint(3, 6)}s" repeatCount="indefinite"/></circle>'
        )

    out.append(f'<g transform="translate(24 18) scale(1.35)" style="color:{PHLOX}"><use href="#l3"/></g>')
    out.append(f'<text x="54" y="34" class="serif" font-style="italic" font-size="19" fill="{IVORY}">The Living Garden</text>')
    out.append(f'<text x="54" y="50" class="mono" font-size="10.5" fill="{LEAF_LIGHT}" opacity="0.85">real GitHub contributions · updated daily</text>')
    out.append(f'<text x="{WIDTH - 28}" y="34" text-anchor="end" class="serif" font-size="14" fill="{PHLOX}">{total} blooms planted in the last year</text>')
    out.append(f'<text x="{WIDTH - 28}" y="50" text-anchor="end" class="mono" font-size="10" fill="{ROSE}" opacity="0.85">@{USERNAME}</text>')

    last_label_col = -9
    prev_month = None
    for c, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        m = int(w["contributionDays"][0]["date"][5:7])
        if m != prev_month and c - last_label_col >= 3:
            out.append(
                f'<text x="{LEFT + c * PITCH}" y="{TOP - 9}" class="mono" font-size="10" fill="{LEAF_LIGHT}">'
                f'{date(2000, m, 1).strftime("%b")}</text>'
            )
            last_label_col = c
        prev_month = m

    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(
            f'<text x="{LEFT - 10}" y="{TOP + row * PITCH + 11}" text-anchor="end" '
            f'class="mono" font-size="9.5" fill="{MOSS}">{name}</text>'
        )

    out.extend(cells)

    ly = TOP + 7 * PITCH + 26
    legend_items = [
        (0, "Empty soil", PHLOX),
        (1, "Seed", LEAF_LIGHT),
        (2, "Growing leaves", MOSS),
        (3, "Blooming flower", PHLOX),
        (4, "Full bloom", ROSE),
    ]
    lx = LEFT
    for lvl, label, col in legend_items:
        out.append(f'<g transform="translate({lx} {ly - 4})" style="color:{col}"><use href="#l{lvl}"/></g>')
        out.append(f'<text x="{lx + 20}" y="{ly + 8}" class="mono" font-size="10" fill="{IVORY}" opacity="0.88">{label}</text>')
        lx += 24 + len(label) * 6.5 + 18

    out.append(
        f'<text x="{WIDTH - 28}" y="{ly + 8}" text-anchor="end" class="serif" font-style="italic" font-size="11.5" fill="{LEAF_LIGHT}">'
        f'soil → seed → leaves → blossom → lotus</text>'
    )

    out.append(f'<rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{height - 1.5}" rx="18" fill="none" stroke="{PHLOX}" stroke-opacity="0.26" stroke-width="1.2"/>')
    out.append("</g></svg>")
    return "".join(out)


if __name__ == "__main__":
    weeks, total = fetch_contributions()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build_svg(weeks, total))
    print(f"Living garden written -> {OUT} ({total} contributions)")
