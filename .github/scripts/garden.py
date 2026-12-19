import os
import json
import urllib.request
from datetime import datetime, timedelta, timezone

TOKEN = os.environ["CONTRIBUTION_TOKEN"]

QUERY = """
query {
  viewer {
    contributionsCollection(
      from: "%s"
      to: "%s"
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

end = datetime.now(timezone.utc)
start = end - timedelta(days=364)

query = QUERY % (
    start.strftime("%Y-%m-%dT00:00:00Z"),
    end.strftime("%Y-%m-%dT23:59:59Z")
)

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query}).encode(),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
)

with urllib.request.urlopen(request) as response:
    result = json.loads(response.read())

weeks = (
    result["data"]["viewer"]
    ["contributionsCollection"]
    ["contributionCalendar"]["weeks"]
)

# Botanical colour palette
COLORS = {
    "seed": "#D3968C",
    "sprout": "#839958",
    "plant": "#105666",
    "flower": "#B37AD4",
    "bloom": "#CAA9F3"
}

def draw_plant(count, x, y):

    # 0 contributions: completely empty
    if count == 0:
        return ""

    # 1–2 contributions: growing plant
    if count <= 2:
        return f"""
        <path d="M{x+7} {y+14} Q{x+7} {y+8} {x+7} {y+5}"
        stroke="#839958" stroke-width="2" fill="none"/>

        <ellipse cx="{x+4}" cy="{y+9}"
        rx="3.5" ry="2.5"
        transform="rotate(-35 {x+4} {y+9})"
        fill="#839958"/>

        <ellipse cx="{x+10}" cy="{y+6}"
        rx="3.5" ry="2.5"
        transform="rotate(35 {x+10} {y+6})"
        fill="#839958"/>
        """

    # 3 contributions: blooming flower
    if count == 3:
        return f"""
        <path d="M{x+7} {y+14} L{x+7} {y+7}"
        stroke="#839958" stroke-width="2"/>

        <circle cx="{x+7}" cy="{y+5}"
        r="3" fill="#B37AD4"/>

        <circle cx="{x+4}" cy="{y+3}"
        r="2.5" fill="#B37AD4"/>

        <circle cx="{x+10}" cy="{y+3}"
        r="2.5" fill="#B37AD4"/>

        <circle cx="{x+7}" cy="{y+1}"
        r="2.5" fill="#CAA9F3"/>

        <circle cx="{x+7}" cy="{y+5}"
        r="1.5" fill="#F7F4D5"/>
        """

    # 4–5 contributions: fully bloomed flower
    return f"""
    <path d="M{x+7} {y+14} L{x+7} {y+5}"
    stroke="#839958" stroke-width="2.2"/>

    <ellipse cx="{x+7}" cy="{y+2}"
    rx="2.5" ry="4" fill="#CAA9F3"/>

    <ellipse cx="{x+3}" cy="{y+5}"
    rx="2.5" ry="4"
    transform="rotate(-55 {x+3} {y+5})"
    fill="#B37AD4"/>

    <ellipse cx="{x+11}" cy="{y+5}"
    rx="2.5" ry="4"
    transform="rotate(55 {x+11} {y+5})"
    fill="#B37AD4"/>

    <ellipse cx="{x+4}" cy="{y+9}"
    rx="2.5" ry="3"
    transform="rotate(-45 {x+4} {y+9})"
    fill="#D3968C"/>

    <ellipse cx="{x+10}" cy="{y+9}"
    rx="2.5" ry="3"
    transform="rotate(45 {x+10} {y+9})"
    fill="#D3968C"/>

    <circle cx="{x+7}" cy="{y+5}"
    r="2.2" fill="#F7F4D5"/>
    """

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" '
    'viewBox="0 0 850 180" width="100%">',

    '<rect width="850" height="180" rx="12" '
    'fill="#0A3323"/>',

    '<text x="18" y="25" fill="#F7F4D5" '
    'font-size="15" font-family="Georgia">'
    'Poojya’s little contribution garden ✿'
    '</text>'
]

cell_width = 16
cell_height = 19
offset_x = 18
offset_y = 42

for week_index, week in enumerate(weeks):

    for day_index, day in enumerate(
        week["contributionDays"]
    ):

        count = day["contributionCount"]

        x = offset_x + week_index * cell_width
        y = offset_y + day_index * cell_height

        svg.append(
            draw_plant(count, x, y)
        )

svg.append("""
<text x="18" y="174" fill="#D3968C"
font-size="10" font-family="Georgia">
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

print("Contribution garden generated!")
