"""Cute hero: Kubie on a pastel banner with a rotating speech bubble, plus a fake `npm install shritej` that types itself."""

from __future__ import annotations

import json

from common import DATA, MONO, write_pair, x
from cute import CUTE, ROUND, sprite

QUOTES = [
    "it works on my cluster ✨",
    "i run on coffee and YAML",
    "have you tried kubectl delete pod?",
    "99 little bugs in the code…",
    "git push --force? not today 🙅",
    "my code doesn't have bugs, just surprise features",
]


def render(mode: str, _p: dict) -> str:
    c = CUTE[mode]
    try:
        s = json.loads((DATA / "stats.json").read_text())
    except Exception:
        s = dict(contributions=0, repos=0)
    W, H = 880, 470
    n, cyc = len(QUOTES), 3.2
    bubbles = "".join(
        f'<text x="372" y="118" class="q" style="animation-delay:{i * cyc:.1f}s">{x(q)}</text>' for i, q in enumerate(QUOTES))
    npm = [
        ("cmd", "npm install shritej"),
        ("warn", "npm WARN deprecated sleep@1.0.0: replaced by coffee@latest"),
        ("warn", 'npm WARN peer "deadlines@^yesterday" not satisfied'),
        ("warn", "npm WARN optional dep work-life-balance@2.0 skipped (platform: bengaluru)"),
        ("ok", f"added 1 software engineer, 10 side projects and {s.get('contributions', 0)} contributions"),
        ("ok", "found 0 vulnerabilities (that we know of) ✔"),
    ]
    lines, t = [], 1.0
    for i, (kind, txt) in enumerate(npm):
        y = 318 + i * 22
        if kind == "cmd":
            w = len(txt) * 8.1 + 10
            lines.append(f'<text x="56" y="{y}" class="mono"><tspan fill="{c["pink"]}">$ </tspan>{x(txt)}</text>'
                         f'<rect class="cover" x="72" y="{y - 15}" width="{w}" height="20" style="transform:translateX({w}px);animation:type 1.3s steps({len(txt)}) {t}s backwards"/>')
            t += 1.5
        else:
            col = {"warn": c["peach"], "ok": c["mint"]}[kind]
            lines.append(f'<text x="56" y="{y}" class="mono line" style="fill:{col};animation-delay:{t:.2f}s">{x(txt)}</text>')
            t += .35
    kubie = sprite(150, 120, 11, c["pink"], c["shell2"] if mode == "light" else c["lilac"], c["ink"], "#ff4f8b", "happy")
    sparkles = "".join(f'<text x="{sx}" y="{sy}" class="spark" style="animation-delay:{d}s">✦</text>' for sx, sy, d in
                       [(120, 110, 0), (330, 150, .7), (110, 230, 1.4), (300, 95, 2.1), (60, 170, .4)])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hi, I'm Shritej. Kubie the pod-cat says hi. npm install shritej output.">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg2"]}"/></linearGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="{c["line"]}"/></pattern></defs>
<style>
text{{font-family:{ROUND};fill:{c["ink"]}}} .mono{{font:13.5px {MONO};fill:{c["ink"]}}}
.title{{font-size:46px;font-weight:800;letter-spacing:-1px}} .sub{{font-size:17px;fill:{c["mut"]}}}
.q{{font-size:17px;font-weight:700;fill:{c["ink"]};opacity:0;animation:say {n * cyc}s infinite}}
@keyframes say{{0%{{opacity:0;transform:translateY(4px)}}3%,{100 / n - 3:.1f}%{{opacity:1;transform:none}}{100 / n:.1f}%,100%{{opacity:0}}}}
.bob{{animation:bob 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}} @keyframes bob{{50%{{transform:translateY(-8px) scale(1.02,.98)}}}}
.blink{{animation:blink 4s infinite;transform-box:fill-box;transform-origin:center}} @keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
.spark{{font-size:16px;fill:{c["butter"]};animation:tw 2.8s ease-in-out infinite}} @keyframes tw{{50%{{opacity:.15;transform:scale(.6)}}}}
.shadow{{animation:sh 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}} @keyframes sh{{50%{{transform:scaleX(.8);opacity:.5}}}}
.cover{{fill:{c["card"]}}} @keyframes type{{from{{transform:translateX(0)}}}}
.line{{animation:pop .3s ease-out backwards}} @keyframes pop{{from{{opacity:0;transform:translateX(-6px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}} .q:first-of-type{{opacity:1}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="url(#bg)" stroke="{c["line"]}" stroke-width="2"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="url(#dots)" opacity=".7"/>
{sparkles}
<ellipse cx="227" cy="252" rx="62" ry="8" fill="{c["ink"]}" opacity=".12" class="shadow"/>
<g class="bob">{kubie}</g>
<path d="M352 80 h470 a18 18 0 0 1 18 18 v34 a18 18 0 0 1 -18 18 h-452 l-24 16 l6 -16 a18 18 0 0 1 -18 -18 v-34 a18 18 0 0 1 18 -18z" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>
{bubbles}
<text x="352" y="210" class="title">hi, i'm <tspan fill="{c["pink"]}">shritej</tspan> <tspan class="wave">👋</tspan></text>
<text x="354" y="240" class="sub">software engineer @ dell · bengaluru · professional yaml whisperer</text>
<rect x="36" y="284" width="{W - 72}" height="160" rx="16" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>
<circle cx="58" cy="298" r="0" fill="none"/>
{"".join(lines)}
<text x="{W - 52}" y="432" text-anchor="end" class="mono" style="fill:{c["mut"]};font-size:11.5px">kubie v{s.get("repos", 1)}.0 · the README pet ↓</text>
</svg>'''


def main() -> None:
    write_pair("fun-hero", render)


if __name__ == "__main__":
    main()
