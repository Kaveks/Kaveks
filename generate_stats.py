"""
Generate a GitHub stats card as stats.png.

Usage:
    python generate_stats.py <github_username> <github_token>
"""

import sys
import json
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import matplotlib.pyplot as plt

API = "https://api.github.com/graphql"

PROFILE_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER,
                 isFork: false, privacy: PUBLIC) {
      totalCount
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
    return payload


def fetch_stats(username, token):
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=365)
    fmt = "%Y-%m-%dT%H:%M:%SZ"

    profile = gql(
        PROFILE_QUERY,
        {"login": username, "from": start.strftime(fmt), "to": now.strftime(fmt)},
        token,
    )["data"]["user"]
    cc = profile["contributionsCollection"]

    stars = 0
    repo_count = 0
    lang_size = defaultdict(int)
    lang_color = {}
    cursor = None
    while True:
        repos = gql(REPOS_QUERY, {"login": username, "cursor": cursor}, token)[
            "data"
        ]["user"]["repositories"]
        repo_count = repos["totalCount"]
        for repo in repos["nodes"]:
            stars += repo["stargazerCount"]
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_size[name] += edge["size"]
                lang_color[name] = edge["node"]["color"] or "#7aa2f7"
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]

    return {
        "rows": [
            ("Commits (12 months)", cc["totalCommitContributions"]),
            ("Pull requests", cc["totalPullRequestContributions"]),
            ("Issues", cc["totalIssueContributions"]),
            ("Code reviews", cc["totalPullRequestReviewContributions"]),
            ("Stars earned", stars),
            ("Public repos", repo_count),
            ("Followers", profile["followers"]["totalCount"]),
        ],
        "lang_size": dict(lang_size),
        "lang_color": lang_color,
    }


def render(username, data, output_path):
    bg, ax_bg, fg, accent, grid = "#1a1b27", "#1e2030", "#c0caf5", "#7aa2f7", "#3b4261"
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "text.color": fg, "figure.facecolor": bg}
    )

    fig, (ax_text, ax_lang) = plt.subplots(
        1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [1, 1.2], "wspace": 0.25}
    )
    fig.patch.set_facecolor(bg)

    ax_text.set_facecolor(ax_bg)
    ax_text.set_xlim(0, 1)
    ax_text.set_ylim(0, 1)
    ax_text.set_xticks([])
    ax_text.set_yticks([])
    for spine in ax_text.spines.values():
        spine.set_edgecolor(grid)
    rows = data["rows"]
    step = 1 / (len(rows) + 1)
    for i, (label, value) in enumerate(rows):
        y = 1 - step * (i + 1)
        ax_text.text(0.06, y, label, ha="left", va="center", fontsize=11, color=fg)
        ax_text.text(
            0.94, y, f"{value:,}", ha="right", va="center",
            fontsize=11, fontweight="bold", color=accent,
        )

    ax_lang.set_facecolor(ax_bg)
    sizes = sorted(data["lang_size"].items(), key=lambda kv: kv[1], reverse=True)[:6]
    total = sum(data["lang_size"].values()) or 1
    names = [n for n, _ in sizes][::-1]
    pcts = [s / total * 100 for _, s in sizes][::-1]
    colors = [data["lang_color"].get(n, accent) for n in names]
    bars = ax_lang.barh(names, pcts, color=colors, edgecolor=bg)
    for bar, pct in zip(bars, pcts):
        ax_lang.text(
            bar.get_width() + 0.8, bar.get_y() + bar.get_height() / 2,
            f"{pct:.1f}%", va="center", fontsize=9, color=fg,
        )
    ax_lang.set_xlim(0, max(pcts + [1]) * 1.25)
    ax_lang.set_title("Top languages", fontsize=12, fontweight="bold", color=fg, pad=10)
    ax_lang.tick_params(colors=fg, labelsize=10)
    ax_lang.set_xticks([])
    for spine in ("top", "right", "bottom"):
        ax_lang.spines[spine].set_visible(False)
    ax_lang.spines["left"].set_edgecolor(grid)

    fig.suptitle(f"@{username} GitHub stats", fontsize=14, fontweight="bold", color="#ffffff")
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=bg)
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