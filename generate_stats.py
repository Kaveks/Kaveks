"""
Generate GitHub stats images, each in a dark and a light variant:

    stats-dark.png      stats-light.png        numbers and streaks card
    languages-dark.png  languages-light.png    top languages card

Mirrors the third-party widgets while reconciling contribution totals:
- streak-stats style: total contributions, current streak, longest streak
  from the daily contribution calendar
- github-readme-stats style: stars, commits (incl. private/restricted),
  pull requests, issues, reviews/other contributions, and repositories
  contributed to
- top languages card: top 8 languages by code size

Usage:
    python generate_stats.py <github_username> <github_token>

Private commits and private repo languages require a token with access
to those private repositories and private contribution visibility enabled.
"""

import json
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timezone

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

API = "https://api.github.com/graphql"
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
TOP_LANGS = 8

USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositoriesContributedTo(
      first: 1
      contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]
    ) { totalCount }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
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
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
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


def fetch_years(username, token, start_year):
    """Walk every year since account creation and sum all contribution types."""
    now = datetime.now(timezone.utc)
    today = now.date()
    days = {}
    totals = {
        "commits": 0,
        "restricted": 0,
        "prs": 0,
        "issues": 0,
        "reviews": 0,
        "repos": 0,
    }

    for year in range(start_year, now.year + 1):
        start = f"{year}-01-01T00:00:00Z"
        end = now.strftime(TS_FORMAT) if year == now.year else f"{year}-12-31T23:59:59Z"
        cc = gql(
            YEAR_QUERY, {"login": username, "from": start, "to": end}, token
        )["user"]["contributionsCollection"]

        totals["commits"] += cc["totalCommitContributions"]
        totals["restricted"] += cc["restrictedContributionsCount"]
        totals["prs"] += cc["totalPullRequestContributions"]
        totals["issues"] += cc["totalIssueContributions"]
        totals["reviews"] += cc["totalPullRequestReviewContributions"]
        totals["repos"] += cc["totalRepositoryContributions"]

        for week in cc["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                d = date.fromisoformat(day["date"])
                if d.year == year and d <= today:
                    days[d] = day["contributionCount"]

    return totals, sorted(days.items())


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
    user = gql(USER_QUERY, {"login": username}, token)["user"]
    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))

    stars = 0
    lang_size = defaultdict(int)
    lang_color = {}
    cursor = None
    while True:
        repos = gql(REPOS_QUERY, {"login": username, "cursor": cursor}, token)[
            "user"
        ]["repositories"]
        for repo in repos["nodes"]:
            stars += repo["stargazerCount"]
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_size[name] += edge["size"]
                lang_color[name] = edge["node"]["color"] or "#7aa2f7"
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]

    totals, days = fetch_years(username, token, created.year)
    streaks = compute_streaks(days, now.date())

    all_commits = totals["commits"] + totals["restricted"]
    #reviews_and_other = totals["reviews"] + totals["repos"]
    reviews_and_other = totals["reviews"]

    return {
        "created": created.date(),
        "streaks": streaks,
        "items": [
            ("Total stars", stars),
            ("Total commits", all_commits),
            ("Pull requests", totals["prs"]),
            ("Issues", totals["issues"]),
            ("Reviews & repos", reviews_and_other),
        ],
        "lang_size": dict(lang_size),
        "lang_color": lang_color,
    }


THEMES = {
    "dark": {
        "card": "#1a1b27",
        "tile": "#24283b",
        "border": "#3b4261",
        "title": "#ffffff",
        "fg": "#c0caf5",
        "muted": "#9aa5ce",
        "blue": "#7aa2f7",
        "amber": "#e0af68",
        "green": "#9ece6a",
    },
    "light": {
        "card": "#ffffff",
        "tile": "#f6f8fa",
        "border": "#d0d7de",
        "title": "#1f2328",
        "fg": "#1f2328",
        "muted": "#59636e",
        "blue": "#0969da",
        "amber": "#9a6700",
        "green": "#1a7f37",
    },
}


def fmt_date(d):
    return f"{d:%b} {d.day}, {d.year}"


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

    def __init__(self, height, theme):
        self.theme = theme
        self.fig = plt.figure(figsize=(10, height / 10))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, height)
        self.ax.axis("off")
        self.box(0.5, 0.5, 99, height - 1, theme["card"], theme["border"], radius=2.5)

    def box(self, x, y, w, h, face, edge="none", radius=1.6, lw=1.0):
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


def render_stats(username, data, theme, path):
    t = theme
    cv = Canvas(50, t)
    ax = cv.ax

    cv.text(5, 44.5, f"@{username}", 19, t["title"], "bold")
    cv.text(95, 44.5, "GitHub stats", 10, t["muted"], ha="right")

    streaks = data["streaks"]
    cv.box(5, 20, 90, 19, t["tile"], t["border"], lw=0.6)
    ax.plot([35, 35], [22.5, 36.5], color=t["border"], linewidth=0.8)
    ax.plot([65, 65], [22.5, 36.5], color=t["border"], linewidth=0.8)

    cols = [
        (20, f"{streaks['total']:,}", "Total contributions",
         f"{fmt_date(data['created'])} - Present", t["blue"], False),
        (50, f"{streaks['current']['length']:,}", "Current streak",
         fmt_range(streaks["current"], "No active streak"), t["amber"], True),
        (80, f"{streaks['longest']['length']:,}", "Longest streak",
         fmt_range(streaks["longest"], "No streak yet"), t["green"], False),
    ]
    for cx, value, label, sub, color, ring in cols:
        if ring:
            ax.add_patch(Circle((cx, 33.6), 4.4, facecolor="none",
                                edgecolor=color, linewidth=2.4))
        cv.text(cx, 33.6, value, 21, t["fg"] if ring else color, "bold", "center")
        cv.text(cx, 26.2, label, 9.5, t["fg"], "bold", "center")
        cv.text(cx, 22.9, sub, 8, t["muted"], ha="center")

    cv.box(5, 5, 90, 12, t["tile"], t["border"], lw=0.6)
    for i, (label, value) in enumerate(data["items"]):
        cx = 5 + 90 / 10 * (2 * i + 1)
        cv.text(cx, 12.4, f"{value:,}", 17, t["fg"], "bold", "center")
        cv.text(cx, 8, label, 8.5, t["muted"], ha="center")

    cv.save(path)


def render_languages(data, theme, path):
    t = theme
    cv = Canvas(29, t)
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