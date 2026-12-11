"""
Generate a GitHub stats card as stats.png.

Mirrors what the old third-party widgets showed:
  - github-readme-stats card: stars, commits (all time, incl. private),
    pull requests, issues, repositories contributed to
  - top languages card: top 8 languages by code size
  - streak-stats card: total contributions, current streak, longest streak

Usage:
    python generate_stats.py <github_username> <github_token>

Private commits and private repo languages are only visible to a
token that can see them (a classic personal access token with the repo scope).
"""

import sys
import json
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
    pullRequests { totalCount }
    openIssues: issues(states: OPEN) { totalCount }
    closedIssues: issues(states: CLOSED) { totalCount }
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
    """Walk every year since account creation.

    Returns (all_time_commits, sorted [(date, count), ...]). Private
    contributions are added to the commit total, as count_private=true did.
    """
    now = datetime.now(timezone.utc)
    today = now.date()
    days = {}
    commits = 0
    for year in range(start_year, now.year + 1):
        start = f"{year}-01-01T00:00:00Z"
        end = now.strftime(TS_FORMAT) if year == now.year else f"{year}-12-31T23:59:59Z"
        data = gql(
            YEAR_QUERY, {"login": username, "from": start, "to": end}, token
        )["user"]["contributionsCollection"]
        commits += data["totalCommitContributions"] + data["restrictedContributionsCount"]
        for week in data["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                d = date.fromisoformat(day["date"])
                if d.year == year and d <= today:
                    days[d] = day["contributionCount"]
    return commits, sorted(days.items())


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

    commits, days = fetch_years(username, token, created.year)
    streaks = compute_streaks(days, now.date())

    return {
        "created": created.date(),
        "streaks": streaks,
        "items": [
            ("Total stars", stars),
            ("Total commits", commits),
            ("Pull requests", user["pullRequests"]["totalCount"]),
            ("Issues", user["openIssues"]["totalCount"] + user["closedIssues"]["totalCount"]),
            ("Contributed to", user["repositoriesContributedTo"]["totalCount"]),
        ],
        "lang_size": dict(lang_size),
        "lang_color": lang_color,
    }


def fmt_date(d):
    return f"{d:%b} {d.day}, {d.year}"


def fmt_range(streak, empty_text):
    if streak["length"] == 0:
        return empty_text
    return f"{fmt_date(streak['start'])} - {fmt_date(streak['end'])}"


def render(username, data, output_path):
    card = "#1e2030"
    tile = "#24283b"
    border = "#3b4261"
    fg = "#c0caf5"
    muted = "#7982a9"
    blue = "#7aa2f7"
    amber = "#e0af68"
    green = "#9ece6a"

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.axis("off")

    def box(x, y, w, h, face, edge="none", radius=1.6, lw=1.0):
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0,rounding_size={radius}",
            facecolor=face, edgecolor=edge, linewidth=lw,
        )
        ax.add_patch(patch)
        return patch

    box(0.5, 0.5, 99, 69, card, border, radius=2.5)

    ax.text(5, 64.5, f"@{username}", fontsize=19, fontweight="bold",
            color="#ffffff", va="center")
    ax.text(95, 64.5, "GitHub overview", fontsize=10, color=muted,
            ha="right", va="center")

    # Streak panel
    streaks = data["streaks"]
    box(5, 38, 90, 20, tile)
    ax.plot([35, 35], [41, 55], color=border, linewidth=0.8)
    ax.plot([65, 65], [41, 55], color=border, linewidth=0.8)

    cols = [
        (20, f"{streaks['total']:,}", "Total contributions",
         f"{fmt_date(data['created'])} - Present", blue, False),
        (50, f"{streaks['current']['length']:,}", "Current streak",
         fmt_range(streaks["current"], "No active streak"), amber, True),
        (80, f"{streaks['longest']['length']:,}", "Longest streak",
         fmt_range(streaks["longest"], "No streak yet"), green, False),
    ]
    for cx, value, label, sub, color, ring in cols:
        if ring:
            ax.add_patch(Circle((cx, 52.4), 4.6, facecolor="none",
                                edgecolor=color, linewidth=2.4))
        ax.text(cx, 52.4, value, fontsize=21, fontweight="bold",
                color=color if not ring else "#ffffff", ha="center", va="center")
        ax.text(cx, 45, label, fontsize=9.5, fontweight="bold",
                color=fg, ha="center", va="center")
        ax.text(cx, 41.4, sub, fontsize=8, color=muted, ha="center", va="center")

    # Core stats panel
    box(5, 22, 90, 13, tile)
    for i, (label, value) in enumerate(data["items"]):
        cx = 5 + 90 / 10 * (2 * i + 1)
        ax.text(cx, 30.2, f"{value:,}", fontsize=17, fontweight="bold",
                color=fg, ha="center", va="center")
        ax.text(cx, 25.4, label, fontsize=8.5, color=muted,
                ha="center", va="center")

    # Languages
    ax.text(5, 18.6, "TOP LANGUAGES", fontsize=8, fontweight="bold",
            color=muted, va="center")

    ranked = sorted(data["lang_size"].items(), key=lambda kv: kv[1], reverse=True)
    ranked = ranked[:TOP_LANGS]
    total_size = sum(size for _, size in ranked)
    segments = [
        (f"{name} {size / total_size * 100:.1f}%", size,
         data["lang_color"].get(name, blue))
        for name, size in ranked
    ] if total_size else [("No language data", 1, border)]
    if not total_size:
        total_size = 1

    clip = box(5, 13.4, 90, 2.4, "none", radius=1.2)
    x = 5
    for _, size, color in segments:
        width = size / total_size * 90
        rect = Rectangle((x, 13.4), width, 2.4, facecolor=color, edgecolor="none")
        ax.add_patch(rect)
        rect.set_clip_path(clip)
        x += width

    for i, (label, _, color) in enumerate(segments):
        col, row = i % 4, i // 4
        lx = 5 + col * 22.5
        ly = 9.2 - row * 4.2
        ax.add_patch(Circle((lx + 0.7, ly), 0.65, facecolor=color, edgecolor="none"))
        ax.text(lx + 2.2, ly, label, fontsize=8.5, color=fg, va="center")

    fig.savefig(output_path, dpi=200, transparent=True)
    plt.close(fig)
    print(f"Saved {output_path}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python generate_stats.py <username> <token>")
        sys.exit(1)
    username, token = sys.argv[1], sys.argv[2]
    render(username, fetch_stats(username, token), "stats.png")


if __name__ == "__main__":
    main()