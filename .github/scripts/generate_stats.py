import html, json, os, urllib.request
from pathlib import Path

USERNAME = os.environ["GITHUB_REPOSITORY_OWNER"]
TOKEN = os.environ["GITHUB_TOKEN"]
query = """
query($login: String!) {
  user(login: $login) {
    name
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar { totalContributions }
    }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
      totalCount
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes { stargazerCount }
    }
  }
}
"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
)
with urllib.request.urlopen(req, timeout=15) as r:
    u = json.loads(r.read().decode("utf-8"))["data"]["user"]

cc = u["contributionsCollection"]
stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
prs = cc["totalPullRequestContributions"]
issues = cc["totalIssueContributions"]
contribs_to = u["repositoriesContributedTo"]["totalCount"]
total = cc["contributionCalendar"]["totalContributions"]
display_name = html.escape((u["name"] or USERNAME).split()[0])

rows = [
    ("Total Stars Earned:", stars, "#fbbf24"),
    ("Total Commits (1y):", commits, "#34d399"),
    ("Total PRs:", prs, "#60a5fa"),
    ("Total Issues:", issues, "#f87171"),
    ("Contributed to:", contribs_to, "#a78bfa"),
]
row_svg = "".join(
    f'<circle cx="28" cy="{62+i*23}" r="3.5" fill="{c}"/>'
    f'<text x="42" y="{66+i*23}" fill="#e2e8f0" font-size="13" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="600">{lbl}</text>'
    f'<text x="242" y="{66+i*23}" fill="#f8fafc" font-size="13" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="end">{val}</text>'
    for i, (lbl, val, c) in enumerate(rows)
)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 185" width="420" height="185">
  <rect width="420" height="185" rx="8" fill="#0d1117"/>
  <text x="24" y="34" fill="#fbbf24" font-size="16" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700">{display_name}'s GitHub Stats</text>
  {row_svg}
  <circle cx="340" cy="98" r="46" fill="none" stroke="#1e293b" stroke-width="8"/>
  <circle cx="340" cy="98" r="46" fill="none" stroke="#fbbf24" stroke-width="8" stroke-dasharray="289" stroke-dashoffset="48" stroke-linecap="round" transform="rotate(-90 340 98)"/>
  <text x="340" y="96" fill="#f8fafc" font-size="22" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">{total}</text>
  <text x="340" y="114" fill="#94a3b8" font-size="10.5" font-family="Segoe UI,Ubuntu,sans-serif" text-anchor="middle">1y contribs</text>
</svg>'''
Path("dist").mkdir(exist_ok=True)
Path("dist/stats.svg").write_text(svg, encoding="utf-8")
