import json, os, random, urllib.request
from pathlib import Path

USERNAME = os.environ["GITHUB_REPOSITORY_OWNER"]
TOKEN = os.environ["GITHUB_TOKEN"]
query = 'query($login: String!) { user(login:$login) { contributionsCollection { contributionCalendar { weeks { contributionDays { contributionLevel } } } } } }'
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "onepiece-contrib"},
)
with urllib.request.urlopen(req, timeout=15) as r:
    data = json.loads(r.read().decode("utf-8"))

lmap = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
weeks = [[lmap[d["contributionLevel"]] for d in w["contributionDays"]] for w in data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]]
colors = ["#161b22", "#1e3a8a", "#2563eb", "#60a5fa", "#fbbf24"]
cell, gap, pad_x, pad_y, dur = 11, 3, 66, 36, 5.5
step = cell + gap
width = pad_x + len(weeks) * step - gap + 24
height = pad_y + 7 * step + 26

rects = []
for wi, days in enumerate(weeks):
    x = pad_x + wi * step
    t_hit = 0.03 + 0.69 * (wi / max(1, len(weeks) - 1))
    t0, t1, t2 = max(0.01, t_hit - 0.02), t_hit + 0.01, min(0.94, t_hit + 0.05)
    for di, lvl in enumerate(days):
        y, c = pad_y + di * step, colors[lvl]
        rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="#161b22"/>')
        if lvl > 0:
            rects.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{c}">'
                f'<animate attributeName="fill" values="{c};{c};#fde047;{c};{c}" keyTimes="0;{t0:.3f};{t1:.3f};{t2:.3f};1" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;1;1;0;0;1" keyTimes="0;{t0:.3f};{t1:.3f};{t2:.3f};0.96;1" dur="{dur}s" repeatCount="indefinite"/>'
                f'</rect>'
            )

random.seed(7)
stars = [f'<circle cx="{random.randint(20, width-20)}" cy="{random.randint(6, 22)}" r="1.1" fill="#e2e8f0"><animate attributeName="opacity" values="0.15;0.95;0.15" dur="{round(random.uniform(1.8,4.0),1)}s" repeatCount="indefinite"/></circle>' for _ in range(16)]
snow = [f'<circle cx="0" cy="0" r="1.8" fill="#e0f2fe" opacity="0.75"><animateTransform attributeName="transform" type="translate" from="{px} -5" to="{px-35} {height+5}" dur="{round(5.5+i*0.8,1)}s" begin="{round(i*0.7,1)}s" repeatCount="indefinite"/></circle>' for i, px in enumerate([random.randint(80, width-20) for _ in range(9)])]

mid_y = pad_y + 3 * step + 5
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <rect width="{width}" height="{height}" rx="10" fill="#0d1117"/>
  {"".join(rects)}{"".join(stars)}{"".join(snow)}
  <g>
    <animateTransform attributeName="transform" type="translate" values="38 0; {width-1} 0; {width-1} 0" keyTimes="0;0.72;1" dur="{dur}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.08;0.68;0.76;1" dur="{dur}s" repeatCount="indefinite"/>
    <path d="M-12 {mid_y-36} Q14 {mid_y-26} -6 {mid_y-12}" stroke="#fbbf24" stroke-width="3.5" stroke-linecap="round" fill="none"/>
    <path d="M-6 {mid_y-16.2} Q24 {mid_y-2.2} -2 {mid_y+11.8}" stroke="#fef08a" stroke-width="4.2" stroke-linecap="round" fill="none"/>
    <path d="M-12 {mid_y+9} Q14 {mid_y+23} -6 {mid_y+33}" stroke="#fbbf24" stroke-width="3.5" stroke-linecap="round" fill="none"/>
  </g>
  <g transform="translate(14, {pad_y+18}) scale(1.32)">
    <animateTransform attributeName="transform" type="translate" additive="sum" values="0 0; 2 -1; 0 0" dur="0.8s" repeatCount="indefinite"/>
    <rect x="7" y="29" width="4.5" height="7" rx="1.2" fill="#0f172a"/>
    <rect x="14.5" y="29" width="4.5" height="7" rx="1.2" fill="#0f172a"/>
    <path d="M5 17 L21 17 L23 30 L3 30 Z" fill="#451a03"/>
    <rect x="7" y="17" width="12" height="12" rx="2" fill="#451a03"/>
    <rect x="7" y="24.5" width="12" height="3.2" fill="#d97706"/>
    <rect x="11" y="17" width="4" height="7.5" fill="#f5cba7"/>
    <line x1="11.5" y1="18" x2="14.5" y2="23" stroke="#991b1b" stroke-width="1"/>
    <path d="M5 17 Q13 14 21 17 L20 20 Q13 18 6 20 Z" fill="#e2e8f0"/>
    <circle cx="8" cy="18.5" r="1.5" fill="#fbbf24"/>
    <circle cx="18" cy="18.5" r="1.5" fill="#fbbf24"/>
    <circle cx="13" cy="11.5" r="5.6" fill="#f5cba7"/>
    <path d="M7.2 10.5 Q13 3.5 18.8 10.5 Z" fill="#111827"/>
    <path d="M7 9 L10 5 L13 7 L16 4.5 L19 9" stroke="#16a34a" stroke-width="1.8" fill="none" stroke-linejoin="round"/>
    <path d="M7.5 9.5 L2 7 L4 11 Z" fill="#111827"/>
    <circle cx="15.5" cy="11" r="1.1" fill="#111827"/>
    <line x1="14.3" y1="9" x2="16.7" y2="13" stroke="#991b1b" stroke-width="0.9"/>
    <line x1="13" y1="14.5" x2="32" y2="11" stroke="#f8fafc" stroke-width="2" stroke-linecap="round"/>
    <rect x="16" y="12.5" width="1.8" height="3.5" rx="0.6" fill="#fbbf24"/>
    <line x1="18" y1="20" x2="35" y2="13" stroke="#fef08a" stroke-width="2.2" stroke-linecap="round"/>
    <circle cx="19" cy="19.6" r="1.5" fill="#fbbf24"/>
    <line x1="18" y1="24" x2="34" y2="30" stroke="#fbbf24" stroke-width="2.2" stroke-linecap="round"/>
    <circle cx="19" cy="24.4" r="1.5" fill="#fbbf24"/>
  </g>
</svg>'''
Path("dist").mkdir(exist_ok=True)
Path("dist/onepiece_contrib.svg").write_text(svg, encoding="utf-8")
