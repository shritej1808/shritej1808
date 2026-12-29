"""Animated terminal hero: `kubectl describe engineer shritej` types itself out (pure SVG + CSS, works inside GitHub's <img>)."""

from __future__ import annotations

from common import MONO, write_pair, x

W, LH, PAD, CW = 880, 22, 26, 8.43  # width, line height, padding, approx monospace char width at 14px

SCRIPT = [
    ("cmd", "kubectl describe engineer shritej"),
    ("kv", "Name:", "Shritej KV"),
    ("kv", "Role:", "Software Engineer @ Dell Technologies"),
    ("kv", "Location:", "Bengaluru, India"),
    ("status", "Status:", "Running", "  (uptime: since 2023, restarts: 0)"),
    ("kv", "Stack:", "Java · Spring Boot · Kubernetes · React · Python · Go"),
    ("kv", "Focus:", "backend systems, platform reliability, developer tooling"),
    ("kv", "Shipped:", "10 projects · every one with tests, CI and docs"),
    ("blank",),
    ("head", "Events:"),
    ("event", "Normal", "Scheduled", "Assigned to node bengaluru-1 (Dell Technologies)"),
    ("event", "Normal", "Pulled", 'Image "coffee:latest" already present on machine'),
    ("event", "Normal", "Started", "Started container curiosity"),
    ("event", "Warning", "Chaos", "Visitors may kill pods below. Self-healing is on."),
    ("blank",),
    ("cmd", "./say-hi.sh --to you"),
    ("out", "hey 👋  thanks for dropping by. Scroll down: the cluster is yours to break."),
]


def render(mode: str, p: dict) -> str:
    rows, t = [], 0.4
    y = 70
    css = []
    for i, line in enumerate(SCRIPT):
        kind = line[0]
        if kind == "blank":
            y += LH * 0.6
            continue
        if kind == "cmd":
            text = line[1]
            dur = max(0.5, len(text) * 0.045)
            cover_w = len(text) * CW + 12
            rows.append(
                f'<g class="l l{i}"><text x="{PAD}" y="{y}" class="prompt">❯</text>'
                f'<text x="{PAD + 22}" y="{y}" class="cmd">{x(text)}</text>'
                f'<rect class="cover c{i}" x="{PAD + 20}" y="{y - 15}" width="{cover_w}" height="20"/></g>')
            # fail-safe: the cover's resting position is off the text, so viewers without animation still see everything
            css.append(f".l{i}{{animation:show .01s {t:.2f}s backwards}}.c{i}{{transform:translateX({cover_w}px);animation:type{i} {dur:.2f}s steps({len(text)}) {t + .05:.2f}s backwards}}"
                       f"@keyframes type{i}{{from{{transform:translateX(0)}}to{{transform:translateX({cover_w}px)}}}}")
            t += dur + 0.35
        else:
            if kind == "kv":
                body = f'<tspan class="key">{x(line[1])}</tspan><tspan x="{PAD + 120}">{x(line[2])}</tspan>'
            elif kind == "status":
                body = (f'<tspan class="key">{x(line[1])}</tspan><tspan x="{PAD + 120}" class="ok">● {x(line[2])}</tspan>'
                        f'<tspan class="muted">{x(line[3])}</tspan>')
            elif kind == "head":
                body = f'<tspan class="key">{x(line[1])}</tspan>'
            elif kind == "event":
                cls = "warn" if line[1] == "Warning" else "muted"
                body = (f'<tspan x="{PAD + 16}" class="{cls}">{x(line[1])}</tspan><tspan x="{PAD + 100}" class="key2">{x(line[2])}</tspan>'
                        f'<tspan x="{PAD + 200}">{x(line[3])}</tspan>')
            else:
                body = f'<tspan class="hi">{x(line[1])}</tspan>'
            rows.append(f'<text x="{PAD}" y="{y}" class="l l{i}">{body}</text>')
            css.append(f".l{i}{{animation:show .25s {t:.2f}s backwards}}")
            t += 0.12
        y += LH
    cursor_y = y
    rows.append(f'<g class="l lc"><text x="{PAD}" y="{cursor_y}" class="prompt">❯</text>'
                f'<rect class="cursor" x="{PAD + 22}" y="{cursor_y - 14}" width="9" height="18"/></g>')
    css.append(f".lc{{animation:show .01s {t:.2f}s backwards}}")
    h = int(cursor_y + 30)
    pulse = p["green"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="Terminal: kubectl describe engineer shritej">
<style>
  text{{font:14px {MONO};fill:{p["text"]};white-space:pre}}
  .prompt{{fill:{p["pink"]};font-weight:700}} .cmd{{fill:{p["text"]};font-weight:600}}
  .key{{fill:{p["blue"]};font-weight:700}} .key2{{fill:{p["purple"]}}} .muted{{fill:{p["muted"]}}}
  .ok{{fill:{pulse};font-weight:700;animation:pulse 2s ease-in-out infinite}} .warn{{fill:{p["yellow"]}}} .hi{{fill:{p["cyan"]}}}
  .cover{{fill:{p["panel"]}}} .cursor{{fill:{p["text"]};animation:blink 1s steps(1) infinite}}
  @keyframes show{{from{{opacity:0}}to{{opacity:1}}}} @keyframes blink{{50%{{opacity:0}}}} @keyframes pulse{{50%{{opacity:.45}}}}
  {"".join(css)}
  @media (prefers-reduced-motion:reduce){{.l,.cover{{animation:none!important}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="12" fill="{p["panel"]}" stroke="{p["border"]}"/>
<path d="M1 13a12 12 0 0 1 12-12h{W - 26}a12 12 0 0 1 12 12v23H1z" fill="{p["panel2"]}"/>
<line x1="1" y1="36" x2="{W - 1}" y2="36" stroke="{p["border"]}"/>
<circle cx="22" cy="18.5" r="6" fill="#ff5f57"/><circle cx="42" cy="18.5" r="6" fill="#febc2e"/><circle cx="62" cy="18.5" r="6" fill="#28c840"/>
<text x="{W / 2}" y="23" text-anchor="middle" class="muted" style="font-size:12.5px">shritej@dell: ~/career — zsh</text>
{"".join(rows)}
</svg>'''


def main() -> None:
    write_pair("hero", render)


if __name__ == "__main__":
    main()
