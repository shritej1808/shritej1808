"""Break my cluster: a community chaos-engineering game played through GitHub Issues.

  python chaos.py play "<issue title>" "<github login>"   # apply a visitor's move (called by .github/workflows/chaos.yml)
  python chaos.py heal                                    # the self-healing controller (cron)
  python chaos.py render                                  # just re-render the SVG + README section

Moves (issue titles, validated with a strict regex; nothing from the issue is ever executed):
  chaos: kill <pod>      pod → CrashLoopBackOff (restarts +1)
  chaos: drain <node>    node cordoned, its pods → Pending
  chaos: heal            you're on-call: fix everything (reconcile now)
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
from datetime import datetime

from common import DATA, MONO, ROOT, SANS, USER, now, write_pair, x

STATE = DATA / "cluster.json"
REPO = f"{USER}/{USER}"
MOVE = re.compile(r"^\s*chaos:\s*(kill|drain|heal)(?:\s+([a-z0-9-]{1,24}))?\s*$", re.I)
LOGIN = re.compile(r"^[A-Za-z0-9-]{1,39}(\[bot\])?$")
APPS = {"gateway": 2, "api": 3, "worker": 2, "redis": 1}
NODES = ["node-a", "node-b", "node-c"]


def fresh() -> dict:
    pods, i = [], 0
    for app, n in APPS.items():
        for k in range(1, n + 1):
            pods.append(dict(id=f"{app}-{k}", app=app, node=NODES[i % 3], status="Running", restarts=0))
            i += 1
    return dict(nodes={n: True for n in NODES}, pods=pods, events=[], breakers={}, healers={},
                totals=dict(kills=0, drains=0, heals=0, auto=0), since=now().isoformat(timespec="seconds"), worst=100)


def load() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else fresh()


def save(s: dict) -> None:
    DATA.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1))


def availability(s: dict) -> int:
    return round(100 * sum(p["status"] == "Running" for p in s["pods"]) / len(s["pods"]))


def event(s: dict, who: str, what: str) -> None:
    s["events"] = ([dict(t=now().isoformat(timespec="seconds"), who=who, what=what)] + s["events"])[:6]
    s["worst"] = min(s.get("worst", 100), availability(s))


def reconcile(s: dict, partial: bool) -> int:
    """Kubernetes-ish controller. partial=True (cron) fixes a few things per tick; False (human on-call) fixes all."""
    fixed, budget = 0, 3 if partial else 99
    for n, ready in s["nodes"].items():
        if not ready and budget:
            s["nodes"][n], fixed, budget = True, fixed + 1, budget - 1
    ready_nodes = [n for n, r in s["nodes"].items() if r] or NODES
    for i, p in enumerate(p for p in s["pods"] if p["status"] != "Running"):
        if not budget:
            break
        if p["status"] == "Pending" or not s["nodes"].get(p["node"], True):
            p["node"] = ready_nodes[i % len(ready_nodes)]
        p["status"], fixed, budget = "Running", fixed + 1, budget - 1
    return fixed


def play(title: str, login: str) -> str:
    if not LOGIN.match(login or ""):
        return "Unknown player."
    m = MOVE.match(title or "")
    if not m:
        return "Unrecognised move. Use one of the links in the README (`chaos: kill api-1`, `chaos: drain node-b`, `chaos: heal`)."
    verb, target = m.group(1).lower(), (m.group(2) or "").lower()
    s = load()
    who = f"@{login}"
    if verb == "kill":
        pod = next((p for p in s["pods"] if p["id"] == target), None)
        if not pod:
            return f"No pod called `{target}`. Pods: {', '.join(p['id'] for p in s['pods'])}."
        if pod["status"] != "Running":
            return f"`{target}` is already {pod['status']}. Pick a healthy pod 😈"
        pod["status"], pod["restarts"] = "CrashLoopBackOff", pod["restarts"] + 1
        s["totals"]["kills"] += 1
        s["breakers"][login] = s["breakers"].get(login, 0) + 1
        event(s, who, f"killed {target}")
        msg = f"💥 `{target}` is now **CrashLoopBackOff**. Availability: **{availability(s)}%**."
    elif verb == "drain":
        if target not in s["nodes"]:
            return f"No node called `{target}`. Nodes: {', '.join(NODES)}."
        if not s["nodes"][target]:
            return f"`{target}` is already drained."
        s["nodes"][target] = False
        moved = [p for p in s["pods"] if p["node"] == target]
        for p in moved:
            p["status"] = "Pending"
        s["totals"]["drains"] += 1
        s["breakers"][login] = s["breakers"].get(login, 0) + 2
        event(s, who, f"drained {target} ({len(moved)} pods evicted)")
        msg = f"🔌 Drained `{target}`; {len(moved)} pods are **Pending**. Availability: **{availability(s)}%**."
    else:
        fixed = reconcile(s, partial=False)
        if not fixed:
            return "Nothing to fix: the cluster is healthy. Maybe break something first? 😇"
        s["totals"]["heals"] += 1
        s["healers"][login] = s["healers"].get(login, 0) + fixed
        event(s, who, f"was on-call and fixed {fixed} issue{'s' if fixed > 1 else ''}")
        msg = f"🩹 Thanks for being on-call! You fixed **{fixed}** issue(s). Availability back to **{availability(s)}%**."
    save(s)
    render(s)
    return msg + f"\n\nThe board updates in a few seconds: https://github.com/{USER}"


def heal_tick() -> None:
    s = load()
    fixed = reconcile(s, partial=True)
    if fixed:
        s["totals"]["auto"] += fixed
        event(s, "🤖 controller", f"self-healed {fixed} issue{'s' if fixed > 1 else ''}")
        save(s)
    render(s)


# ----------------------------------------------------------------------------------------------------- rendering

STATUS_COL = {"Running": "green", "CrashLoopBackOff": "red", "Pending": "yellow"}


def svg(s: dict, mode: str, p: dict) -> str:
    W, H = 880, 300
    av = availability(s)
    head_col = p["green"] if av == 100 else p["yellow"] if av >= 70 else p["red"]
    out = []
    for i, n in enumerate(NODES):
        nx = 24 + i * 284
        ready = s["nodes"][n]
        out.append(f'<rect x="{nx}" y="86" width="264" height="168" rx="10" fill="{p["panel2"]}" stroke="{p["border"] if ready else p["red"]}" '
                   f'stroke-dasharray="{"0" if ready else "6 5"}"/>')
        out.append(f'<text x="{nx + 16}" y="110" class="node">{n}</text><text x="{nx + 248}" y="110" text-anchor="end" class="{"ok" if ready else "bad"} small">'
                   f'{"Ready" if ready else "SchedulingDisabled"}</text>')
        pods = [q for q in s["pods"] if q["node"] == n]
        for j, q in enumerate(pods):
            px, py = nx + 16 + (j % 2) * 122, 126 + (j // 2) * 38
            col = p[STATUS_COL.get(q["status"], "yellow")]
            anim = {"CrashLoopBackOff": "crash", "Pending": "pend"}.get(q["status"], "run")
            out.append(f'<g class="{anim}"><rect x="{px}" y="{py}" width="112" height="30" rx="7" fill="{col}" fill-opacity=".16" stroke="{col}"/>'
                       f'<circle cx="{px + 13}" cy="{py + 15}" r="4.5" fill="{col}"/><text x="{px + 24}" y="{py + 19.5}" class="pod">{x(q["id"])}</text>'
                       f'<text x="{px + 104}" y="{py + 19.5}" text-anchor="end" class="tiny">↻{q["restarts"]}</text></g>')
    last = s["events"][0] if s["events"] else None
    last_txt = f'{last["who"]} {last["what"]}' if last else "no incidents yet, be the first"
    t = s["totals"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Community chaos cluster at {av}% availability">
<style>text{{font:13px {SANS};fill:{p["text"]}}} .node{{font:700 13.5px {MONO}}} .pod{{font:600 12px {MONO}}} .tiny{{font:11px {MONO};fill:{p["muted"]}}}
.small{{font:600 11.5px {MONO}}} .ok{{fill:{p["green"]}}} .bad{{fill:{p["red"]}}} .m{{fill:{p["muted"]}}}
.crash{{animation:shake .5s ease-in-out infinite, fade 1s ease-in-out infinite}} .pend{{animation:fade 1.6s ease-in-out infinite}}
@keyframes shake{{25%{{transform:translateX(-1.5px)}}75%{{transform:translateX(1.5px)}}}} @keyframes fade{{50%{{opacity:.45}}}}
.live{{animation:fade 1.4s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{p["panel"]}" stroke="{p["border"]}"/>
<circle cx="34" cy="34" r="6" fill="{head_col}" class="live"/>
<text x="48" y="39" style="font:700 16px {MONO}">chaos-cluster</text>
<text x="200" y="39" class="m">availability <tspan style="fill:{head_col};font-weight:700">{av}%</tspan> · worst ever {s.get("worst", 100)}% · kills {t["kills"]} · drains {t["drains"]} · human heals {t["heals"]} · auto-heals {t["auto"]}</text>
<text x="34" y="66" class="m">last event: <tspan style="fill:{p["text"]}">{x(last_txt)}</tspan></text>
{"".join(out)}
<text x="{W - 24}" y="{H - 14}" text-anchor="end" class="tiny">self-healing controller runs every 2h · rendered {now().strftime("%d %b %H:%M UTC")}</text>
</svg>'''


def link(title: str, label: str) -> str:
    q = urllib.parse.urlencode({"title": title, "body": "Just press **Submit new issue**. A GitHub Action plays your move, updates the board and closes this issue within ~30 seconds."})
    return f"[{label}](https://github.com/{REPO}/issues/new?{q})"


def section(s: dict) -> str:
    av = availability(s)
    pods = " · ".join(link(f"chaos: kill {p['id']}", f"`{p['id']}`") for p in s["pods"] if p["status"] == "Running") or "_everything is already down 🔥_"
    nodes = " · ".join(link(f"chaos: drain {n}", f"`{n}`") for n, r in s["nodes"].items() if r) or "_all nodes drained_"
    def board(d: dict) -> str:
        top = sorted(d.items(), key=lambda kv: -kv[1])[:5]
        return "<br>".join(f"{i + 1}. [@{u}](https://github.com/{u}) · {n}" for i, (u, n) in enumerate(top)) or "_nobody yet_"
    ev = "\n".join(f"| {datetime.fromisoformat(e['t']).strftime('%d %b %H:%M')} | {e['who']} | {e['what']} |" for e in s["events"]) or "| – | – | no events yet |"
    return f"""<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cluster-dark.svg">
  <img alt="Live chaos cluster: {av}% available" src="assets/cluster-light.svg" width="100%">
</picture>

| Your move | Click one, then press **Submit new issue** |
| --- | --- |
| 💥 **Kill a pod** | {pods} |
| 🔌 **Drain a node** | {nodes} |
| 🩹 **Be the on-call SRE** | {link("chaos: heal", "`heal the cluster`")} |

<table><tr><td valign="top" width="50%">

**😈 Top chaos engineers**<br>
{board(s["breakers"])}

</td><td valign="top" width="50%">

**🛟 Top SREs**<br>
{board(s["healers"])}

</td></tr></table>

<details><summary><b>Recent incidents</b></summary>

| When (UTC) | Who | What |
| --- | --- | --- |
{ev}

</details>"""


def render(s: dict | None = None) -> None:
    s = s or load()
    write_pair("cluster", lambda mode, p: svg(s, mode, p))
    readme = ROOT / "README.md"
    if readme.exists():
        txt = readme.read_text()
        new = re.sub(r"<!--CHAOS:START-->.*?<!--CHAOS:END-->", lambda _: f"<!--CHAOS:START-->\n{section(s)}\n<!--CHAOS:END-->", txt, flags=re.S)
        if new != txt:
            readme.write_text(new)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "render"
    if cmd == "play":
        print(play(sys.argv[2], sys.argv[3]))
    elif cmd == "heal":
        heal_tick()
    else:
        if not STATE.exists():
            save(fresh())
        render()
