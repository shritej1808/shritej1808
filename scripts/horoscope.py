"""Developer horoscope: analyses real commit history (times in IST, messages) and assigns an archetype, a 'commit sign'
and a daily prophecy. Renders a mystical, cute card with a 24-hour radial commit clock."""

from __future__ import annotations

import json
import math
import random
import re
from collections import Counter
from datetime import datetime, timedelta, timezone

from common import DATA, MONO, USER, now, rest, write_pair, x
from cute import CUTE, ROUND

IST = timezone(timedelta(hours=5, minutes=30))
SIGNS = [(0, 5, "♏", "The Vampire", "commits while the database sleeps"), (6, 9, "♈", "The Early Ram", "pushes before the coffee is brewed"),
         (10, 13, "♌", "The Lunch-hour Lion", "ships between meetings and biryani"), (14, 17, "♎", "The Standup Scales", "balances Jira and actual work"),
         (18, 21, "♐", "The After-hours Archer", "aims for prod after everyone logs off"), (22, 23, "♓", "The Midnight Fish", "swims in logs at 11pm")]
PROPHECIES = [
    "Mercury is in retrograde. So is your test coverage.", "A stranger will approve your PR without reading it. Accept this gift.",
    "Today a semicolon will betray you. Forgive it.", "The stars say: it's DNS. It's always DNS.",
    "Avoid `git push --force` until the moon is full (or forever).", "Your lucky HTTP status today is 418 ☕.",
    "A flaky test will pass on the third retry. Do not ask why.", "You will find a TODO from 2023. It was written by you.",
    "Jupiter aligns with your YAML: indentation will finally make sense.", "Someone will say 'quick call?' Run.",
    "A cache will be invalidated. One of the two hard problems is solved.", "Your next stack trace is 47 lines long. The bug is on line 1.",
    "Saturn suggests naming things. Saturn is also struggling.", "Today is a good day to delete code. Your future self sends love.",
    "The prod logs whisper your name. It's just a NullPointerException.", "Venus favours small commits and big snacks.",
    "An unexpected `kubectl get pods` will show CrashLoopBackOff. Breathe.", "You will rename a variable and fix three bugs. Magic.",
    "A Friday deploy approaches. The universe says: don't.", "Your rubber duck has the answer. Listen closely.",
    "Code review karma is strong today. Leave nice comments.", "The build is green. Take a screenshot; it won't last.",
]
LEET = re.compile(r"^(time: \d+ ms|added readme\.md file for|\[[\w-]+\])", re.I)
WEB_UPLOAD = re.compile(r"^(add|update|create|delete) (files via upload|[\w./-]+\.\w+)$", re.I)


def fetch() -> dict:
    cache = DATA / "horoscope.json"
    since = (now() - timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        repos = [r["name"] for r in rest(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
        commits = []
        for repo in repos:
            for page in (1, 2):
                try:
                    batch = rest(f"/repos/{USER}/{repo}/commits?author={USER}&since={since}&per_page=100&page={page}")
                except Exception:
                    break
                commits += [(c["commit"]["author"]["date"], c["commit"]["message"].split("\n")[0].strip()) for c in batch]
                if len(batch) < 100:
                    break
        hours, days = Counter(), Counter()
        verbs, night, friday, fri_eve, weekend, fixes, uploads, leet, lengths = Counter(), 0, 0, 0, 0, 0, 0, 0, []
        for iso, msg in commits:
            t = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(IST)
            hours[t.hour] += 1
            days[t.weekday()] += 1
            night += t.hour >= 22 or t.hour < 5
            friday += t.weekday() == 4
            fri_eve += t.weekday() == 4 and t.hour >= 16
            weekend += t.weekday() >= 5
            w = re.sub(r"[^a-z]", "", msg.split(" ")[0].lower().split("(")[0].split(":")[0]) if msg else ""
            if w:
                verbs[w] += 1
            fixes += w in ("fix", "fixed", "fixes", "bugfix", "hotfix")
            uploads += bool(WEB_UPLOAD.match(msg))
            leet += bool(LEET.match(msg))
            lengths.append(len(msg))
        n = max(1, len(commits))
        out = dict(total=len(commits), hours=[hours[h] for h in range(24)], night=round(100 * night / n), friday=round(100 * friday / n),
                   fri_eve=fri_eve, weekend=round(100 * weekend / n), fix=round(100 * fixes / n), uploads=round(100 * uploads / n), leet=round(100 * leet / n),
                   verbs=verbs.most_common(3), avg_len=round(sum(lengths) / n) if lengths else 0,
                   busiest_day=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][max(range(7), key=lambda d: days[d])] if commits else "—")
        DATA.mkdir(exist_ok=True)
        cache.write_text(json.dumps(out, indent=1))
        return out
    except Exception as e:
        print("horoscope: GitHub API failed, using cache:", e)
        return json.loads(cache.read_text())


def archetype(h: dict) -> tuple[str, str]:
    if h.get("leet", 0) >= 25:
        return "🧠 LeetCode Grinder", f"{h['leet']}% of commits are LeetCode solutions auto-synced by LeetHub"
    if h["night"] >= 30:
        return "🦉 Nocturnal Debugger", f"{h['night']}% of commits land between 10pm and 5am IST"
    if h["friday"] >= 25:
        return "😱 Friday Deployer", f"{h['friday']}% of commits are on Fridays ({h['fri_eve']} after 4pm!)"
    if h["uploads"] >= 15:
        return "🖱️ Drag-and-Drop Engineer", f"{h['uploads']}% of commits are 'Add files via upload'"
    if h["fix"] >= 25:
        return "🩹 The Fixer", f"{h['fix']}% of commits start with 'fix'"
    if h["weekend"] >= 30:
        return "🏖️ Weekend Warrior", f"{h['weekend']}% of commits are on weekends"
    return "☀️ Respectable Daytime Coder", "commits at civilised hours (suspicious)"


def render(h: dict, mode: str, _p: dict) -> str:
    c = CUTE[mode]
    W, H = 880, 400
    peak = max(range(24), key=lambda i: h["hours"][i]) if h["total"] else 12
    sign = next(sg for sg in SIGNS if sg[0] <= peak <= sg[1])
    arch, why = archetype(h)
    rnd = random.Random(now().strftime("%Y-%m-%d") + USER)
    prophecy = rnd.choice(PROPHECIES)
    lucky = rnd.choice(["git stash", "kubectl rollout undo", "Ctrl+Z", "rm -rf node_modules", "--dry-run", "a rubber duck", "LGTM", "200 OK"])
    cx, cy, r0, r1 = 180, 205, 58, 150
    mx = max(h["hours"] + [1])
    spokes = []
    for hr in range(24):
        a = math.radians(hr * 15 - 90)
        ln = r0 + (r1 - r0) * h["hours"][hr] / mx
        col = c["lilac"] if 6 <= hr < 18 else c["pink"]
        if hr == peak:
            col = c["butter"]
        x1, y1, x2, y2 = cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + ln * math.cos(a), cy + ln * math.sin(a)
        spokes.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="9" stroke-linecap="round" class="spoke" style="animation-delay:{hr * .04:.2f}s"><title>{hr}:00 IST · {h["hours"][hr]} commits</title></line>')
    ticks = "".join(f'<text x="{cx + (r1 + 16) * math.cos(math.radians(hh * 15 - 90)):.0f}" y="{cy + (r1 + 16) * math.sin(math.radians(hh * 15 - 90)) + 4:.0f}" text-anchor="middle" class="tick">{hh}</text>' for hh in (0, 6, 12, 18))
    rnd2 = random.Random(5)
    stars = "".join(f'<text x="{rnd2.randint(20, W - 20)}" y="{rnd2.randint(18, H - 18)}" class="star" style="animation-delay:{rnd2.random() * 3:.1f}s;font-size:{rnd2.choice([8, 10, 12])}px">✦</text>' for _ in range(26))
    verbs = ", ".join(f"“{v}” ×{n}" for v, n in h["verbs"]) or "—"
    rows = [("total commits (12 mo)", f'{h["total"]:,}'), ("night owl index", f'{h["night"]}%'), ("friday commits", f'{h["friday"]}%  ({h["fri_eve"]} after 4pm)'),
            ("weekend commits", f'{h["weekend"]}%'), ("favourite words", verbs), ("busiest day", h["busiest_day"]), ("avg message length", f'{h["avg_len"]} chars')]
    rs = "".join(f'<text x="372" y="{168 + i * 22}" class="row"><tspan class="k">{x(k)}</tspan><tspan x="560">{x(v)}</tspan></text>' for i, (k, v) in enumerate(rows))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Developer horoscope for {x(USER)}: {x(arch)}, {x(sign[3])}. {x(prophecy)}">
<defs><linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["bg2"]}"/><stop offset="1" stop-color="{c["bg"]}"/></linearGradient></defs>
<style>text{{font-family:{ROUND};fill:{c["ink"]}}} .tick{{font:11px {MONO};fill:{c["mut"]}}} .row{{font-size:14px}} .k{{fill:{c["mut"]}}}
.star{{fill:{c["butter"]};animation:tw 3s ease-in-out infinite}} @keyframes tw{{50%{{opacity:.15}}}}
.spoke{{animation:grow .8s cubic-bezier(.2,.8,.2,1) backwards}} @keyframes grow{{from{{opacity:0}}}}
.orbit{{animation:spin 30s linear infinite;transform-origin:{cx}px {cy}px}} @keyframes spin{{to{{transform:rotate(360deg)}}}}
.float{{animation:fl 3s ease-in-out infinite}} @keyframes fl{{50%{{transform:translateY(-4px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="url(#sky)" stroke="{c["line"]}" stroke-width="2"/>
{stars}
<circle cx="{cx}" cy="{cy}" r="{r1 + 4}" fill="none" stroke="{c["line"]}" stroke-dasharray="2 6"/>
<g class="orbit"><circle cx="{cx + r1 + 4}" cy="{cy}" r="5" fill="{c["butter"]}"/></g>
{"".join(spokes)}{ticks}
<circle cx="{cx}" cy="{cy}" r="{r0 - 6}" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>
<text x="{cx}" y="{cy + 2}" text-anchor="middle" style="font-size:34px" class="float">{sign[2]}</text>
<text x="{cx}" y="{cy + 26}" text-anchor="middle" class="tick">peak {peak}:00 IST</text>
<text x="372" y="56" style="font-size:13px;fill:{c["mut"]};letter-spacing:2px">DEVELOPER HOROSCOPE · {x(now().strftime("%d %b %Y").upper())}</text>
<text x="372" y="90" style="font-size:27px;font-weight:800">{x(arch)}</text>
<text x="372" y="116" style="font-size:14px;fill:{c["mut"]}">{x(why)}</text>
<text x="372" y="142" style="font-size:15px"><tspan style="font-weight:800;fill:{c["pink"]}">{sign[2]} {x(sign[3])}</tspan><tspan style="fill:{c["mut"]}"> · {x(sign[4])}</tspan></text>
{rs}
<rect x="364" y="326" width="492" height="50" rx="16" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>
<text x="382" y="348" style="font-size:13.5px;font-weight:700">🔮 {x(prophecy)}</text>
<text x="382" y="367" style="font-size:12px;fill:{c["mut"]}">lucky command: <tspan class="tick" style="font-size:12px;fill:{c["ink"]}">{x(lucky)}</tspan> · based on {h["total"]} real commits, recomputed daily</text>
</svg>'''


def main() -> None:
    h = fetch()
    write_pair("horoscope", lambda mode, p: render(h, mode, p))


if __name__ == "__main__":
    main()
