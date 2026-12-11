"""
Generate GitHub stats images, each in a dark and a light variant:

    stats-dark.png      stats-light.png        total contributions and streaks card
    languages-dark.png  languages-light.png    top languages card

Usage:
    python generate_stats.py <github_username> <github_token>

Private contributions and private repo languages require a token with access
to those private repositories and private contribution visibility enabled.
"""

import json
import math
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timezone

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle

API = "https://api.github.com/graphql"
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
TOP_LANGS = 8

CREATED_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def gql(query, variables, token):
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "stats-card",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read())
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]


def fetch_days(username, token, start_year):
    """Walk every year since account creation and collect daily contribution counts."""
    now = datetime.now(timezone.utc)
    today = now.date()
    days = {}

    for year in range(start_year, now.year + 1):
        start = f"{year}-01-01T00:00:00Z"
        end = now.strftime(TS_FORMAT) if year == now.year else f"{year}-12-31T23:59:59Z"
        cal = gql(
            YEAR_QUERY, {"login": username, "from": start, "to": end}, token
        )["user"]["contributionsCollection"]["contributionCalendar"]

        for week in cal["weeks"]:
            for day in week["contributionDays"]:
                d = date.fromisoformat(day["date"])
                if d.year == year and d <= today:
                    days[d] = day["contributionCount"]

    return sorted(days.items())


def compute_streaks(days, today):
    total = sum(count for _, count in days)

    longest = {"length": 0, "start": None, "end": None}
    run_len, run_start = 0, None
    for d, count in days:
        if count > 0:
            if run_len == 0:
                run_start = d
            run_len += 1
            if run_len > longest["length"]:
                longest = {"length": run_len, "start": run_start, "end": d}
        else:
            run_len = 0

    # A zero today does not break a streak that is still alive.
    current = {"length": 0, "start": None, "end": None}
    idx = len(days) - 1
    if idx >= 0 and days[idx][0] == today and days[idx][1] == 0:
        idx -= 1
    if idx >= 0 and days[idx][1] > 0:
        current["end"] = days[idx][0]
        while idx >= 0 and days[idx][1] > 0:
            current["length"] += 1
            current["start"] = days[idx][0]
            idx -= 1

    return {"total": total, "current": current, "longest": longest}


def fetch_stats(username, token):
    now = datetime.now(timezone.utc)
    today = now.date()
    user = gql(CREATED_QUERY, {"login": username}, token)["user"]
    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00")).date()

    lang_size = defaultdict(int)
    lang_color = {}
    cursor = None
    while True:
        repos = gql(REPOS_QUERY, {"login": username, "cursor": cursor}, token)[
            "user"
        ]["repositories"]
        for repo in repos["nodes"]:
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_size[name] += edge["size"]
                lang_color[name] = edge["node"]["color"] or "#7aa2f7"
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]

    days = fetch_days(username, token, created.year)
    streaks = compute_streaks(days, today)

    return {
        "created": created,
        "today": today,
        "streaks": streaks,
        "lang_size": dict(lang_size),
        "lang_color": lang_color,
    }


THEMES = {
    "dark": {
        "card": "#121316",
        "tile": "#18191c",
        "border": "#30343a",
        "divider": "#444950",
        "title": "#f0f6fc",
        "fg": "#f0f6fc",
        "muted": "#9ea7b3",
        "blue": "#7aa2f7",
        "amber": "#f08800",
        "green": "#9ece6a",
    },
    "light": {
        "card": "#ffffff",
        "tile": "#f6f8fa",
        "border": "#d0d7de",
        "divider": "#d0d7de",
        "title": "#1f2328",
        "fg": "#1f2328",
        "muted": "#59636e",
        "blue": "#0969da",
        "amber": "#d97706",
        "green": "#1a7f37",
    },
}


def fmt_date(d):
    return f"{d:%b} {d.day}, {d.year}"


def fmt_short_date(d):
    return f"{d:%b} {d.day}"


def fmt_current_sub(streak, today):
    if streak["length"] == 0:
        return fmt_short_date(today)
    if streak["start"] == streak["end"]:
        return fmt_short_date(streak["start"])
    return f"{fmt_short_date(streak['start'])} - {fmt_short_date(streak['end'])}"


def fmt_range(streak, empty_text):
    if streak["length"] == 0:
        return empty_text
    return f"{fmt_date(streak['start'])} - {fmt_date(streak['end'])}"


def _rgb(color):
    return tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))


def luminance(color):
    def channel(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def mix(a, b, t):
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round((x * (1 - t) + y * t) * 255):02x}" for x, y in zip(ra, rb))


def visible(color, theme):
    """Pull a language color toward the text color if it blends into the card."""
    if contrast(color, theme["card"]) < 1.8:
        return mix(color, theme["fg"], 0.45)
    return color


class Canvas:
    """A 100-unit wide drawing surface sized so one unit is 0.1 inch."""

    def __init__(self, width, height, theme, radius=1.2):
        self.theme = theme
        self.fig = plt.figure(figsize=(width / 10, height / 10))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.axis("off")
        self.box(0.4, 0.4, width - 0.8, height - 0.8,
                 theme["card"], theme["border"], radius=radius, lw=1.1)

    def box(self, x, y, w, h, face, edge="none", radius=1.2, lw=1.0):
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            facecolor=face, edgecolor=edge, linewidth=lw,
        )
        self.ax.add_patch(patch)
        return patch

    def text(self, x, y, value, size, color, weight="normal", ha="left"):
        self.ax.text(x, y, value, fontsize=size, color=color,
                     fontweight=weight, ha=ha, va="center")

    def save(self, path):
        self.fig.savefig(path, dpi=200, transparent=True)
        plt.close(self.fig)
        print(f"Saved {path}")


def draw_flame(ax, cx, cy, size, color):
    """Draw a compact flame icon centered at (cx, cy)."""
    pts = []
    steps = 36
    for i in range(steps):
        t = i / (steps - 1)
        angle = math.pi * (1.0 - t)
        rx = size * 0.52 * (1.0 - 0.35 * t)
        ry = size * 0.65 * (1.0 - 0.25 * t)
        pts.append((cx + rx * math.cos(angle), cy - size * 0.1 + ry * math.sin(angle)))
    tip = (cx + size * 0.06, cy + size * 0.85)
    inner_right = (cx + size * 0.24, cy + size * 0.25)
    inner_left = (cx - size * 0.14, cy + size * 0.12)
    poly = Polygon(
        pts + [inner_left, tip, inner_right],
        closed=True, facecolor=color, edgecolor="none",
    )
    ax.add_patch(poly)


def render_stats(username, data, theme, path):
    t = theme
    cv = Canvas(100, 42, t, radius=1.2)
    ax = cv.ax

    streaks = data["streaks"]
    ax.plot([34, 34], [6.5, 35.5], color=t["divider"], linewidth=0.9)
    ax.plot([66, 66], [6.5, 35.5], color=t["divider"], linewidth=0.9)

    # Left: Total Contributions
    cv.text(18, 25.5, f"{streaks['total']:,}", 21, t["fg"], "bold", "center")
    cv.text(18, 15.0, "Total Contributions", 11.5, t["fg"], "normal", "center")
    cv.text(18, 8.2, f"{fmt_date(data['created'])} - {fmt_date(data['updated'])}", 9.0, t["muted"], "normal", "center")

    # Center: Current Streak with ring and flame at top
    ring_y = 26.2
    ring_r = 6.6
    arc = Arc(
        (50, ring_y), ring_r * 2, ring_r * 2,
        angle=0, theta1=108, theta2=72,
        color=t["amber"], linewidth=2.6, capstyle="round",
    )
    ax.add_patch(arc)
    draw_flame(ax, 50, ring_y + ring_r - 0.2, 2.5, t["amber"])
    cv.text(50, ring_y, f"{streaks['current']['length']:,}", 18.5, t["fg"], "bold", "center")
    cv.text(50, 15.0, "Current Streak", 11.5, t["amber"], "bold", "center")
    cv.text(50, 8.2, fmt_current_sub(streaks["current"], data["today"]), 9.0, t["muted"], "normal", "center")

    # Right: Longest Streak
    cv.text(82, 25.5, f"{streaks['longest']['length']:,}", 21, t["fg"], "bold", "center")
    cv.text(82, 15.0, "Longest Streak", 11.5, t["fg"], "normal", "center")
    cv.text(82, 8.2, fmt_range(streaks["longest"], "No streak yet"), 9.0, t["muted"], "normal", "center")

    cv.save(path)


def render_languages(data, theme, path):
    t = theme
    cv = Canvas(100, 29, t, radius=2.0)
    ax = cv.ax

    cv.text(5, 23.6, "Top languages", 14, t["title"], "bold")
    cv.text(95, 23.6, "by code size", 9, t["muted"], ha="right")

    ranked = sorted(data["lang_size"].items(), key=lambda kv: kv[1], reverse=True)
    ranked = ranked[:TOP_LANGS]
    total_size = sum(size for _, size in ranked)
    if total_size:
        segments = [
            (f"{name} {size / total_size * 100:.1f}%", size,
             visible(data["lang_color"].get(name, t["blue"]), t))
            for name, size in ranked
        ]
    else:
        segments = [("No language data", 1, t["border"])]
        total_size = 1

    clip = cv.box(5, 15.4, 90, 2.6, "none", radius=1.3)
    x = 5
    for _, size, color in segments:
        width = size / total_size * 90
        rect = Rectangle((x, 15.4), width, 2.6, facecolor=color, edgecolor="none")
        ax.add_patch(rect)
        rect.set_clip_path(clip)
        x += width

    for i, (label, _, color) in enumerate(segments):
        col, row = i % 4, i // 4
        lx = 5 + col * 22.5
        ly = 10.6 - row * 4.4
        ax.add_patch(Circle((lx + 0.7, ly), 0.7, facecolor=color, edgecolor="none"))
        cv.text(lx + 2.2, ly, label, 8.5, t["fg"])

    cv.save(path)


def main():
    if len(sys.argv) < 3:
        print("Usage: python generate_stats.py <username> <token>")
        sys.exit(1)
    username, token = sys.argv[1], sys.argv[2]
    plt.rcParams["font.family"] = "DejaVu Sans"
    data = fetch_stats(username, token)
    for name, theme in THEMES.items():
        render_stats(username, data, theme, f"stats-{name}.png")
        render_languages(data, theme, f"languages-{name}.png")


if __name__ == "__main__":
    main()