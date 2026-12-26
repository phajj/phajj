"""Update the weekday activity card.

Run from anywhere: GH_TOKEN=... GITHUB_REPOSITORY_OWNER=phajj python3 scripts/update_activity_stats.py
"""

import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_PATH = ROOT / "profile-stats" / "weekdays.svg"

API_URL = "https://api.github.com/graphql"
REQUEST_TIMEOUT = 30  # Seconds

WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]  # GitHub counts from Sunday = 0

# Card layout in pixels, with colors matching the github_dark cards
CARD_WIDTH = 340
CARD_HEIGHT = 195
CARD_PADDING = 25
BAR_WIDTH = 24
BASELINE = 160  # Bottom of the bars
MAX_BAR_HEIGHT = 80
BACKGROUND_COLOR = "#0D1117"
TITLE_COLOR = "#58A6FF"
BAR_COLOR = "#1F6FEB"
TEXT_COLOR = "#C3D1D9"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { weekday contributionCount } }
      }
    }
  }
}
"""


def fetch_user(login: str, token: str) -> dict:
    """Fetch the past year's contributions."""
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    request = urllib.request.Request(API_URL, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        result = json.load(response)

    # GraphQL reports errors in the body, even with a 200 status
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub query failed. Check the token and username: {result.get('errors')}")
    return result["data"]["user"]


def count_by_weekday(weeks: list[dict]) -> list[int]:
    """Add up contributions per weekday, starting from Sunday."""
    totals = [0] * len(WEEKDAYS)
    for week in weeks:
        for day in week["contributionDays"]:
            totals[day["weekday"]] += day["contributionCount"]
    return totals


def render_bar(index: int, total: int, highest: int) -> str:
    """Draw one weekday's bar, with its count above and its name below."""
    column_width = (CARD_WIDTH - 2 * CARD_PADDING) / len(WEEKDAYS)
    center = CARD_PADDING + column_width * (index + 0.5)
    left = center - BAR_WIDTH / 2
    height = MAX_BAR_HEIGHT * total / max(highest, 1)  # Avoids dividing by zero
    top = BASELINE - height
    radius = min(4, height)  # Only the top corners are rounded

    bar = (
        f'<path fill="{BAR_COLOR}" d="M{left:.1f},{BASELINE} V{top + radius:.1f} '
        f"q0,-{radius:.1f} {radius:.1f},-{radius:.1f} h{BAR_WIDTH - 2 * radius:.1f} "
        f'q{radius:.1f},0 {radius:.1f},{radius:.1f} V{BASELINE} Z"/>'
    )
    count = f'<text class="label" x="{center:.1f}" y="{top - 7:.1f}">{total}</text>'
    name = f'<text class="label" x="{center:.1f}" y="{BASELINE + 18}">{WEEKDAYS[index]}</text>'
    return bar + count + name


def render_card(totals: list[int]) -> str:
    """Draw the whole weekday card as an SVG."""
    highest = max(totals)
    bars = "\n  ".join(render_bar(index, total, highest) for index, total in enumerate(totals))
    summary = ", ".join(f"{name}: {total}" for name, total in zip(WEEKDAYS, totals))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" \
viewBox="0 0 {CARD_WIDTH} {CARD_HEIGHT}" role="img" aria-labelledby="title description">
  <title id="title">Contributions by Weekday</title>
  <desc id="description">Past year. {summary}</desc>
  <style>
    text {{ font-family: 'Segoe UI', Ubuntu, sans-serif; fill: {TEXT_COLOR}; }}
    .title {{ font-size: 18px; font-weight: 600; fill: {TITLE_COLOR}; }}
    .label {{ font-size: 12px; text-anchor: middle; }}
  </style>
  <rect width="100%" height="100%" rx="4.5" fill="{BACKGROUND_COLOR}"/>
  <text class="title" x="{CARD_PADDING}" y="35">Contributions by Weekday</text>
  <text x="{CARD_PADDING}" y="52" font-size="11">Past year</text>
  {bars}
</svg>
"""


def main() -> None:
    """Fetch the data, then write the card."""
    login = os.environ.get("GITHUB_REPOSITORY_OWNER")
    token = os.environ.get("GH_TOKEN")
    if not login or not token:
        raise SystemExit("Missing GITHUB_REPOSITORY_OWNER or GH_TOKEN. Set both before running.")

    user = fetch_user(login, token)
    totals = count_by_weekday(user["contributionsCollection"]["contributionCalendar"]["weeks"])

    card = render_card(totals)
    CARD_PATH.write_text(card, encoding="utf-8")


if __name__ == "__main__":
    main()
