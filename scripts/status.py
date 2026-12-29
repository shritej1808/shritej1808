"""status page: every project's latest CI runs as an uptime board, statuspage.io style. Regenerated daily."""

from __future__ import annotations

import json

from common import DATA, MONO, SANS, USER, ago, now, rest, write_pair, x

SERVICES = [
    ("cloud-cost-guardrail", "Cloud Cost Guardrail", "Java"), ("dr-drill-simulator", "DR Drill Simulator", "Java"),
    ("invoice-reader", "GST Invoice Reader", "Java"), ("dpdp-auditor", "DPDP Auditor", "Java"),
    ("invoice-chaser", "Invoice Chaser", "Java"), ("bank-microservices-platform", "Bank Microservices", "Java"),
    ("cicd-health-monitor", "CI/CD Health Monitor", "Java"), ("url-shortener", "Snip URL Shortener", "Java"),
    ("realtime-chat", "Realtime Chat", "Java"), ("ai-notes-rag", "AI Notes Search", "Python"), ("expense-tracker", "Expense Tracker", "Java"),
]
BARS = 30


def fetch() -> list[dict]:
    cache = DATA / "status.json"
    out = []
    try:
        for repo, name, lang in SERVICES:
            runs = rest(f"/repos/{USER}/{repo}/actions/runs?per_page={BARS}&exclude_pull_requests=true")["workflow_runs"]
            done = [r for r in runs if r["status"] == "completed" and r["conclusion"] in ("success", "failure", "timed_out")]
            ok = sum(r["conclusion"] == "success" for r in done)
            out.append(dict(repo=repo, name=name, lang=lang,
                            bars=[r["conclusion"] for r in reversed(runs[:BARS])],
                            last=runs[0]["conclusion"] or runs[0]["status"] if runs else "none",
                            when=runs[0]["updated_at"] if runs else None,
                            rate=round(100 * ok / len(done), 1) if done else 100.0))
        DATA.mkdir(exist_ok=True)
        cache.write_text(json.dumps(out, indent=1))
    except Exception as e:
        print("status: GitHub API failed, using cache:", e)
        out = json.loads(cache.read_text())
    return out


def render(svcs: list[dict], mode: str, p: dict) -> str:
    W, row = 880, 40
    failing = [s for s in svcs if s["last"] in ("failure", "timed_out")]
    running = [s for s in svcs if s["last"] in ("in_progress", "queued")]
    if failing:
        head, color = f"{len(failing)} service{'s' if len(failing) > 1 else ''} degraded", p["red"]
    else:
        head, color = "All systems operational", p["green"]
    avg = sum(s["rate"] for s in svcs) / max(1, len(svcs))
    H = 112 + row * len(svcs) + 26
    rows = []
    for i, s in enumerate(svcs):
        y = 112 + i * row
        dot = {"success": p["green"], "failure": p["red"], "timed_out": p["red"]}.get(s["last"], p["yellow"])
        bars = []
        for j, c in enumerate([None] * (BARS - len(s["bars"])) + s["bars"]):
            col = {"success": p["green"], "failure": p["red"], "timed_out": p["red"], None: p["panel2"]}.get(c, p["yellow"])
            bars.append(f'<rect x="{430 + j * 11}" y="{y - 13}" width="8" height="22" rx="2" fill="{col}"><title>{x(c or "no data")}</title></rect>')
        pulse = ' class="beat"' if s["last"] == "success" else ""
        rows.append(f'''<g><circle cx="38" cy="{y - 2}" r="5.5" fill="{dot}"{pulse}/>
<text x="54" y="{y + 2}" class="name">{x(s["name"])}</text><text x="250" y="{y + 2}" class="m">{x(s["lang"])} · {x(ago(s["when"]))}</text>
{"".join(bars)}<text x="{W - 24}" y="{y + 2}" text-anchor="end" class="pct">{s["rate"]:.0f}%</text>
<line x1="24" y1="{y + 18}" x2="{W - 24}" y2="{y + 18}" stroke="{p["border"]}" stroke-opacity=".5"/></g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Status page: {x(head)}">
<style>text{{font:13.5px {SANS};fill:{p["text"]}}} .m{{fill:{p["muted"]};font-size:12.5px}} .name{{font-weight:600}}
.pct{{font:600 13px {MONO};fill:{p["text"]}}} .mono{{font-family:{MONO}}}
.beat{{animation:beat 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}} @keyframes beat{{50%{{opacity:.35}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{p["panel"]}" stroke="{p["border"]}"/>
<rect x="24" y="20" width="{W - 48}" height="46" rx="8" fill="{color}"/>
<text x="44" y="49" style="fill:#fff;font-weight:700;font-size:17px">{x(head)}</text>
<text x="{W - 44}" y="49" text-anchor="end" style="fill:#fff;font-size:12.5px;opacity:.92" class="mono">avg CI success {avg:.1f}% · checked {x(now().strftime("%d %b %H:%M UTC"))}</text>
<text x="430" y="88" class="m">last {BARS} CI runs (oldest → newest)</text><text x="{W - 24}" y="88" text-anchor="end" class="m">success</text>
{"".join(rows)}
</svg>'''


def main() -> None:
    svcs = fetch()
    write_pair("status", lambda mode, p: render(svcs, mode, p))


if __name__ == "__main__":
    main()
