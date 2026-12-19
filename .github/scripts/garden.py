import os
import json
import urllib.request
import urllib.error

from datetime import datetime, timedelta, timezone


# ==========================================
# CONFIGURATION
# ==========================================

TOKEN = os.environ.get("CONTRIBUTION_TOKEN")

if not TOKEN:
    raise RuntimeError(
        "CONTRIBUTION_TOKEN secret is missing."
    )


USERNAME = "PoojyaRajvanshi"

COLORS = {
    "background": "#0A3323",
    "moss": "#839958",
    "beige": "#F7F4D5",
    "rose": "#D3968C",
    "midnight": "#105666",
    "phlox": "#CAA9F3",
    "verbena": "#B37AD4"
}


# ==========================================
# FETCH GITHUB CONTRIBUTIONS
# ==========================================

end = datetime.now(timezone.utc)
start = end - timedelta(days=364)

query = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    login
    contributionsCollection(
      from: $from
      to: $to
    ) {
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

payload = {
    "query": query,
    "variables": {
        "from": start.isoformat(),
        "to": end.isoformat()
    }
}

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps(payload).encode(),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Poojya-Contribution-Garden"
    }
)

try:
    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read())

except urllib.error.HTTPError as error:
    raise RuntimeError(
        f"GitHub API returned HTTP {error.code}: "
        f"{error.read().decode()}"
    )

if result.get("errors"):
    raise RuntimeError(
        f"GitHub GraphQL error: {result['errors']}"
    )

viewer = result["data"]["viewer"]

if viewer["login"].lower() != USERNAME.lower():
    raise RuntimeError(
        f"Unexpected GitHub account: {viewer['login']}"
    )

weeks = (
    viewer["contributionsCollection"]
    ["contributionCalendar"]["weeks"]
)

print(f"Fetched {len(weeks)} contribution weeks.")


# ==========================================
# BOTANICAL ILLUSTRATIONS
# ==========================================

def draw_plant(count, x, y):

    # EMPTY DAY
    if count == 0:
        return ""

    # GROWING PLANT: 1-2
    if count <= 2:

        return f"""
        <path
          d="M{x+7} {y+14} Q{x+7} {y+8} {x+7} {y+5}"
          stroke="{COLORS['moss']}"
          stroke-width="1.8"
          fill="none"/>

        <ellipse
          cx="{x+4}" cy="{y+9}"
          rx="3.5" ry="2.5"
          transform="rotate(-35 {x+4} {y+9})"
          fill="{COLORS['moss']}"/>

        <ellipse
          cx="{x+10}" cy="{y+6}"
          rx="3.5" ry="2.5"
          transform="rotate(35 {x+10} {y+6})"
          fill="{COLORS['moss']}"/>
        """

    # BLOOMING FLOWER: 3
    if count == 3:

        return f"""
        <path
          d="M{x+7} {y+14} L{x+7} {y+7}"
          stroke="{COLORS['moss']}"
          stroke-width="2"/>

        <circle cx="{x+7}" cy="{y+2}"
          r="2.5" fill="{COLORS['phlox']}"/>

        <circle cx="{x+3}" cy="{y+5}"
          r="2.5" fill="{COLORS['verbena']}"/>

        <circle cx="{x+11}" cy="{y+5}"
          r="2.5" fill="{COLORS['verbena']}"/>

        <circle cx="{x+7}" cy="{y+8}"
          r="2.5" fill="{COLORS['phlox']}"/>

        <circle cx="{x+7}" cy="{y+5}"
          r="1.5" fill="{COLORS['beige']}"/>
        """

    # FULL BLOOM: 4-5+
    return f"""
    <path
      d="M{x+7} {y+14} L{x+7} {y+6}"
      stroke="{COLORS['moss']}"
      stroke-width="2"/>

    <ellipse cx="{x+7}" cy="{y+2}"
      rx="2.5" ry="4"
      fill="{COLORS['phlox']}"/>

    <ellipse cx="{x+3}" cy="{y+5}"
      rx="2.5" ry="4"
      transform="rotate(-55 {x+3} {y+5})"
      fill="{COLORS['verbena']}"/>

    <ellipse cx="{x+11}" cy="{y+5}"
      rx="2.5" ry="4"
      transform="rotate(55 {x+11} {y+5})"
      fill="{COLORS['verbena']}"/>

    <ellipse cx="{x+4}" cy="{y+9}"
      rx="2.5" ry="3"
      fill="{COLORS['rose']}"/>

    <ellipse cx="{x+10}" cy="{y+9}"
      rx="2.5" ry="3"
      fill="{COLORS['rose']}"/>

    <circle cx="{x+7}" cy="{y+5}"
      r="2.2" fill="{COLORS['beige']}"/>
    """


# ==========================================
# GENERATE SVG GARDEN
# ==========================================

CELL_WIDTH = 16
CELL_HEIGHT = 19

OFFSET_X = 18
OFFSET_Y = 48

# Dynamic width prevents the final week being clipped.
WIDTH = OFFSET_X * 2 + len(weeks) * CELL_WIDTH

HEIGHT = 190

svg = [
    f"""
    <svg xmlns="http://www.w3.org/2000/svg"
         viewBox="0 0 {WIDTH} {HEIGHT}"
         width="100%"
         role="img">

    <rect
      width="100%"
      height="100%"
      rx="14"
      fill="{COLORS['background']}"/>

    <text
      x="18"
      y="25"
      fill="{COLORS['beige']}"
      font-size="15"
      font-family="Georgia, serif">
      Poojya's little contribution garden ✿
    </text>
    """
]

for week_index, week in enumerate(weeks):

    for day_index, day in enumerate(
        week["contributionDays"]
    ):

        count = day["contributionCount"]

        x = OFFSET_X + week_index * CELL_WIDTH
        y = OFFSET_Y + day_index * CELL_HEIGHT

        svg.append(
            draw_plant(count, x, y)
        )

svg.append(f"""
    <text
      x="18"
      y="183"
      fill="{COLORS['rose']}"
      font-size="10"
      font-family="Georgia, serif">
      Every little contribution helps something grow ✧
    </text>

    </svg>
""")

os.makedirs("assets", exist_ok=True)

with open(
    "assets/contribution-garden.svg",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(svg))

print("🌸 Contribution garden generated successfully!")
