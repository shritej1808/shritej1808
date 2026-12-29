"""Live neofetch-style card: GitHub stats, language mix and a 26-week contribution strip, regenerated daily."""

from __future__ import annotations

import json
from datetime import date

from common import DATA, MONO, USER, graphql, now, write_pair, x

QUERY = """query($login:String!){ user(login:$login){ name createdAt company location
  followers{totalCount} pullRequests{totalCount}
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){ totalCount nodes{ name stargazerCount
    languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
  contributionsCollection{ totalCommitContributions totalPullRequestContributions totalIssueContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount date } } } } } }"""

# 5x7 pixel-art monogram drawn with rects (box-drawing characters render as tofu on machines without the right font)
GLYPHS = {
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
}
SKIP_LANGS = {"Jupyter Notebook", "HTML", "CSS", "Dockerfile", "Shell", "Batchfile", "PowerShell", "Procfile", "Smarty", "Mustache"}


def fetch() -> dict:
    cache = DATA / "stats.json"
    try:
        u = graphql(QUERY, login=USER)["user"]
    except Exception as e:  # keep the last good card if the API is unavailable
        print("stats: GitHub API failed, using cache:", e)
        return json.loads(cache.read_text())
    langs: dict[str, list] = {}
    stars = 0
    for r in u["repositories"]["nodes"]:
        stars += r["stargazerCount"]
        edges = [e for e in r["languages"]["edges"] if e["node"]["name"] not in SKIP_LANGS]
        total = sum(e["size"] for e in edges) or 1
        for e in edges:   # each repo counts once, split by its own language mix (a committed venv can't dominate)
            langs.setdefault(e["node"]["name"], [0, e["node"]["color"] or "#888"])[0] += e["size"] / total
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cur = best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif d["date"] != days[-1]["date"]:   # today may still be empty
            break
    c = u["contributionsCollection"]
    out = dict(name=u["name"] or USER, created=u["createdAt"][:10], company=(u["company"] or "").lstrip("@"), location=u["location"] or "",
               followers=u["followers"]["totalCount"], prs=u["pullRequests"]["totalCount"], repos=u["repositories"]["totalCount"],
               stars=stars, commits=c["totalCommitContributions"], contributions=c["contributionCalendar"]["totalContributions"],
               streak=cur, best=best, langs=sorted(([k, round(v[0], 3), v[1]] for k, v in langs.items()), key=lambda t: -t[1])[:7],
               days=[[d["date"], d["contributionCount"]] for d in days[-26 * 7:]], updated=now().strftime("%Y-%m-%d %H:%M UTC"))
    DATA.mkdir(exist_ok=True)
    cache.write_text(json.dumps(out, indent=1))
    return out


def uptime(created: str) -> str:
    a, b = date.fromisoformat(created), now().date()
    months = (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)
    return f"{months // 12} years, {months % 12} months" if months >= 12 else f"{months} months"


def render(s: dict, mode: str, p: dict) -> str:
    W, H = 880, 330
    px, logo, n = 17, [], 0
    for gi, ch in enumerate("SK"):
        for r, row in enumerate(GLYPHS[ch]):
            for c, on in enumerate(row):
                if on == "#":
                    fill = p["cyan"] if gi == 0 else p["pink"]
                    logo.append(f'<rect x="{40 + gi * 112 + c * px}" y="{48 + r * px}" width="{px - 3}" height="{px - 3}" rx="3" fill="{fill}" '
                                f'style="animation-delay:{n * .025:.3f}s"/>')
                    n += 1
    logo = f'<g class="px">{"".join(logo)}</g>'

    rows = [
        ("title", f"{USER}@github"), ("rule", ""),
        ("OS", "Java 21 · Spring Boot 3 · Linux"), ("Host", s["company"] or "Dell Technologies"),
        ("Kernel", "Software Engineer"), ("Uptime", uptime(s["created"]) + f"  (joined {s['created']})"),
        ("Location", s["location"] or "Bengaluru"), ("Packages", f"{s['repos']} public repos · {s['stars']} stars"),
        ("sep", "GitHub · last 12 months"),
        ("Contributions", f"{s['contributions']:,}  ·  commits {s['commits']:,}  ·  PRs {s['prs']:,}"),
        ("Streak", f"{s['streak']} day{'s' * (s['streak'] != 1)} current  ·  {s['best']} day{'s' * (s['best'] != 1)} best"), ("Followers", f"{s['followers']:,}"),
    ]
    out, y = [], 64
    for k, v in rows:
        if k == "title":
            out.append(f'<text x="300" y="{y}" class="title"><tspan class="a">{x(USER)}</tspan><tspan class="m">@</tspan><tspan class="a">github</tspan></text>')
        elif k == "rule":
            out.append(f'<text x="300" y="{y - 6}" class="m">{"─" * 24}</text>')
            y -= 6
        elif k == "sep":
            out.append(f'<text x="300" y="{y}" class="m">── {x(v)} {"─" * 12}</text>')
        else:
            out.append(f'<text x="300" y="{y}"><tspan class="k">{x(k)}</tspan><tspan class="m">: </tspan><tspan>{x(v)}</tspan></text>')
        y += 19.5
    # language bar
    total = sum(l[1] for l in s["langs"]) or 1
    bx, bw, by = 34, 812, 288
    seg, lx = [], bx
    legend, gx = [], bx
    for name, size, color in s["langs"]:
        w = bw * size / total
        seg.append(f'<rect x="{lx:.1f}" y="{by}" width="{max(w, 2):.1f}" height="8" fill="{color}"/>')
        lx += w
        pct = f"{100 * size / total:.0f}%"
        legend.append(f'<circle cx="{gx + 5}" cy="{by + 26}" r="5" fill="{color}"/><text x="{gx + 15}" y="{by + 30}" class="small">{x(name)} <tspan class="m">{pct}</tspan></text>')
        gx += 22 + (len(name) + len(pct) + 1) * 7.2
    # contribution strip (26 weeks)
    heat, maxc = [], max([d[1] for d in s["days"]] + [1])
    for i, (_, cnt) in enumerate(s["days"]):
        wk, dy = divmod(i, 7)
        lvl = 0 if cnt == 0 else min(4, 1 + int(3 * cnt / maxc))
        fill = p["heat"][lvl] if lvl else p["border"]
        op = "" if lvl else ' fill-opacity=".55"'
        heat.append(f'<rect x="{34 + wk * 9.2:.1f}" y="{214 + dy * 9.2:.1f}" width="7.6" height="7.6" rx="1.6" fill="{fill}"{op}/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + 20}" viewBox="0 0 {W} {H + 20}" role="img" aria-label="neofetch-style GitHub stats for {x(USER)}">
<style>text{{font:13.5px {MONO};fill:{p["text"]};white-space:pre}} .logo{{fill:{p["cyan"]};font-size:15px;font-weight:700}}
.k{{fill:{p["orange"]};font-weight:700}} .m{{fill:{p["muted"]}}} .a{{fill:{p["pink"]};font-weight:700}} .title{{font-size:15px}} .small{{font-size:12px}}
.heat rect,.px rect{{animation:pop .5s ease-out backwards}} @keyframes pop{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H + 18}" rx="12" fill="{p["panel"]}" stroke="{p["border"]}"/>
{logo}
<text x="34" y="205" class="m small">last 26 weeks</text>
<g class="heat">{"".join(heat)}</g>
{"".join(out)}
<rect x="{bx}" y="{by}" width="{bw}" height="8" rx="4" fill="{p["panel2"]}"/>
<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="8" rx="4"/></clipPath><g clip-path="url(#bar)">{"".join(seg)}</g>
{"".join(legend)}
<text x="{W - 20}" y="{H + 12}" text-anchor="end" class="m small">refreshed {x(s["updated"])} by GitHub Actions</text>
</svg>'''


def main() -> None:
    s = fetch()
    write_pair("stats", lambda mode, p: render(s, mode, p))


if __name__ == "__main__":
    main()
