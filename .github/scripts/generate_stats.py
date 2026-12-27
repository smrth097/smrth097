import datetime as dt, json, os, urllib.request
from pathlib import Path

USERNAME = os.environ["GITHUB_REPOSITORY_OWNER"]
TOKEN = os.environ["GITHUB_TOKEN"]
query = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER) { nodes { stargazerCount } }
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

rows = [
    ("Total Stars Earned:", stars, "#fbbf24"),
    ("Total Commits:", commits, "#34d399"),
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
stats_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 185" width="420" height="185">
  <rect width="420" height="185" rx="8" fill="#0d1117"/>
  <text x="24" y="34" fill="#fbbf24" font-size="16" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700">GitHub Stats</text>
  {row_svg}
  <circle cx="340" cy="98" r="46" fill="none" stroke="#1e293b" stroke-width="8"/>
  <circle cx="340" cy="98" r="46" fill="none" stroke="#fbbf24" stroke-width="8" stroke-dasharray="289" stroke-dashoffset="48" stroke-linecap="round" transform="rotate(-90 340 98)"/>
  <text x="340" y="96" fill="#f8fafc" font-size="22" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">{total}</text>
  <text x="340" y="114" fill="#94a3b8" font-size="10.5" font-family="Segoe UI,Ubuntu,sans-serif" text-anchor="middle">contribs</text>
</svg>'''

days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
fmt = lambda s: dt.date.fromisoformat(s).strftime("%b %-d")
longest = cur_len = 0
longest_s = longest_e = cur_s = ""
for d in days:
    if d["contributionCount"] > 0:
        if cur_len == 0:
            cur_s = d["date"]
        cur_len += 1
        if cur_len > longest:
            longest, longest_s, longest_e = cur_len, cur_s, d["date"]
    else:
        cur_len = 0

active = list(days)
if active and active[-1]["contributionCount"] == 0:
    active.pop()
streak, streak_s, streak_e = 0, "", (active[-1]["date"] if active else "")
for d in reversed(active):
    if d["contributionCount"] > 0:
        streak += 1
        streak_s = d["date"]
    else:
        break

first_active = next((d["date"] for d in days if d["contributionCount"] > 0), days[0]["date"])
total_range = f"{fmt(first_active)}, {first_active[:4]} - Present"
streak_range = f"{fmt(streak_s)} - {fmt(streak_e)}" if streak > 0 else "No active streak"
longest_range = f"{fmt(longest_s)} - {fmt(longest_e)}" if longest > 0 else "—"

streak_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 185" width="420" height="185">
  <rect width="420" height="185" rx="8" fill="#0d1117"/>
  <line x1="140" y1="28" x2="140" y2="157" stroke="#334155" stroke-width="1"/>
  <line x1="280" y1="28" x2="280" y2="157" stroke="#334155" stroke-width="1"/>
  <text x="70" y="88" fill="#60a5fa" font-size="26" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">{total}</text>
  <text x="70" y="114" fill="#e2e8f0" font-size="12" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="600" text-anchor="middle">Total Contributions</text>
  <text x="70" y="135" fill="#34d399" font-size="10.5" font-family="Segoe UI,Ubuntu,sans-serif" text-anchor="middle">{total_range}</text>
  <circle cx="210" cy="70" r="34" fill="none" stroke="#fbbf24" stroke-width="5"/>
  <circle cx="210" cy="36" r="10" fill="#0d1117"/>
  <path d="M210 27c2.5 3.5 5 6.2 5 9.2a5 5 0 0 1-10 0c0-1.6.9-3.4 2.1-4.8-.1 1.4.6 2.3 1.4 2.6-.4-2.3.1-4.7 1.5-7z" fill="#f87171"/>
  <text x="210" y="79" fill="#c084fc" font-size="26" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">{streak}</text>
  <text x="210" y="124" fill="#fbbf24" font-size="12" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">Current Streak</text>
  <text x="210" y="143" fill="#34d399" font-size="10.5" font-family="Segoe UI,Ubuntu,sans-serif" text-anchor="middle">{streak_range}</text>
  <text x="350" y="88" fill="#60a5fa" font-size="26" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="700" text-anchor="middle">{longest}</text>
  <text x="350" y="114" fill="#e2e8f0" font-size="12" font-family="Segoe UI,Ubuntu,sans-serif" font-weight="600" text-anchor="middle">Longest Streak</text>
  <text x="350" y="135" fill="#34d399" font-size="10.5" font-family="Segoe UI,Ubuntu,sans-serif" text-anchor="middle">{longest_range}</text>
</svg>'''

Path("dist").mkdir(exist_ok=True)
Path("dist/stats.svg").write_text(stats_svg, encoding="utf-8")
Path("dist/streak.svg").write_text(streak_svg, encoding="utf-8")
