"""Project cards, each drawn in its app's own UI theme (ops terminal, finance ledger, chat, AI aurora, neo-brutalist, bank, report)."""

from __future__ import annotations

from common import MONO, SANS, SERIF, write_pair, x

W, H = 430, 232

# name, repo, theme, accent, tagline, chips, illustration
PROJECTS = [
    ("Cloud Cost Guardrail", "cloud-cost-guardrail", "finance", "#0ea47a", "Stops surprise cloud bills: rules, anomaly z-scores, Lambda kill-switch.", ["Spring Boot", "AWS SDK", "FinOps"], "spike"),
    ("DR Drill Simulator", "dr-drill-simulator", "ops", "#ff8a3d", "Inject failures into Kubernetes, measure RTO, grade the runbook A–F.", ["Kubernetes", "fabric8", "Kind e2e"], "grade"),
    ("Bank Microservices", "bank-microservices-platform", "bank", "#2dd4bf", "Config server, Eureka, gateway with circuit breakers and graceful degradation.", ["Spring Cloud", "Helm", "Resilience4j"], "mesh"),
    ("Realtime Chat", "realtime-chat", "chat", "#0891b2", "STOMP over WebSocket, JWT on CONNECT, presence and Redis fan-out.", ["WebSocket", "JWT", "Redis"], "bubbles"),
    ("AI Notes Search", "ai-notes-rag", "ai", "#db2777", "Hybrid BM25 + vector search with RRF and answers that cite sources.", ["FastAPI", "RAG", "Python"], "cite"),
    ("Snip", "url-shortener", "link", "#7c3aed", "URL shortener: cached 302s, private stats, QR codes, rate limits.", ["Redis", "System design", "QR"], "qr"),
    ("CI/CD Health Monitor", "cicd-health-monitor", "ops", "#58a6ff", "p50/p95 build time, MTTR and flaky commits across GitHub Actions.", ["GitHub API", "DevOps", "Metrics"], "bars"),
    ("DPDP Auditor", "dpdp-auditor", "report", "#b3261e", "Finds Aadhaar, PAN and cards in your DB and maps gaps to India's DPDP Act.", ["JDBC", "Privacy", "CLI"], "stamp"),
    ("GST Invoice Reader", "invoice-reader", "finance", "#4f46e5", "PDF/OCR invoices to validated data: GSTIN checksums, tax type, totals.", ["PDFBox", "OCR", "GST"], "gstin"),
    ("Invoice Chaser", "invoice-chaser", "finance", "#d97706", "Friendly-to-firm reminders, Razorpay links, aging and late-payer scores.", ["Razorpay", "WhatsApp", "Scheduling"], "ladder"),
]

THEMES = {
    "ops": {"dark": dict(bg="#070b09", fg="#d6f5e2", mut="#6f8f7d", line="#1c2a22"), "light": dict(bg="#f2f6f3", fg="#0c1912", mut="#5d7568", line="#d3ddd7"), "font": MONO, "title": MONO},
    "finance": {"dark": dict(bg="#111821", fg="#e8edf3", mut="#8593a3", line="#243140"), "light": dict(bg="#fbf9f3", fg="#13212f", mut="#6a7a89", line="#e7e2d6"), "font": SANS, "title": SERIF},
    "bank": {"dark": dict(bg="#0b1a25", fg="#e3edf4", mut="#7d93a4", line="#1e3445"), "light": dict(bg="#f4f7f9", fg="#0f2a3d", mut="#6b8193", line="#dfe6ec"), "font": SANS, "title": SERIF},
    "chat": {"dark": dict(bg="#0b1418", fg="#e6f3f7", mut="#7f9aa5", line="#22343e"), "light": dict(bg="#f1f8fb", fg="#10232b", mut="#5f7883", line="#d8e6ec"), "font": SANS, "title": SANS},
    "ai": {"dark": dict(bg="#0c0a14", fg="#f1ecff", mut="#9d93b8", line="#2a2340"), "light": dict(bg="#fcf8fd", fg="#1d1430", mut="#6f6587", line="#eadff0"), "font": SANS, "title": SANS},
    "link": {"dark": dict(bg="#161616", fg="#f6f2ea", mut="#b5ada0", line="#f6f2ea"), "light": dict(bg="#fff8ec", fg="#1b1b1b", mut="#6b6255", line="#1b1b1b"), "font": SANS, "title": SANS},
    "report": {"dark": dict(bg="#1b1a16", fg="#ece6d8", mut="#a39c8d", line="#2e2b24"), "light": dict(bg="#fffdf8", fg="#1d1b16", mut="#6f685b", line="#e4ddcd"), "font": SANS, "title": SERIF},
}


def wrap(text: str, n: int) -> list[str]:
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


def illus(kind: str, a: str, c: dict) -> str:
    """A small, theme-coloured illustration on the right side of the card."""
    X, Y = 300, 70
    if kind == "spike":
        pts = " ".join(f"{X + i * 9},{Y + 70 - (8 + (i % 3) * 3)}" for i in range(11)) + f" {X + 99},{Y + 12} {X + 108},{Y + 20}"
        return (f'<polyline points="{pts}" fill="none" stroke="{a}" stroke-width="3" stroke-linejoin="round" class="draw"/>'
                f'<line x1="{X}" y1="{Y + 36}" x2="{X + 110}" y2="{Y + 36}" stroke="{c["mut"]}" stroke-dasharray="4 4"/>'
                f'<text x="{X}" y="{Y + 30}" class="tiny">budget</text><circle cx="{X + 99}" cy="{Y + 12}" r="5" fill="#e5484d" class="blink"/>')
    if kind == "grade":
        return (f'<text x="{X + 52}" y="{Y + 62}" text-anchor="middle" style="font:800 64px {MONO};fill:{a}">A</text>'
                f'<rect x="{X}" y="{Y + 78}" width="104" height="8" rx="2" fill="{c["line"]}"/><rect x="{X}" y="{Y + 78}" width="70" height="8" rx="2" fill="{a}" class="grow"/>'
                f'<text x="{X}" y="{Y + 102}" class="tiny">RTO 21s / 90s</text>')
    if kind == "bars":
        hs = [30, 42, 28, 55, 38, 61, 33, 47, 70, 40, 52]
        return "".join(f'<rect x="{X + i * 10}" y="{Y + 80 - h}" width="7" height="{h}" rx="1.5" fill="{"#e5484d" if i == 8 else a}" class="grow" style="animation-delay:{i * .06:.2f}s"/>' for i, h in enumerate(hs)) + f'<text x="{X}" y="{Y + 98}" class="tiny">p95 1m54s · MTTR 7m</text>'
    if kind == "mesh":
        nodes = [(X + 55, Y + 10, "gateway"), (X + 5, Y + 75, "accounts"), (X + 55, Y + 75, "cards"), (X + 105, Y + 75, "loans")]
        lines = "".join(f'<line x1="{X + 55}" y1="{Y + 18}" x2="{nx}" y2="{ny - 8}" stroke="{a}" stroke-width="1.5" class="flow"/>' for nx, ny, _ in nodes[1:])
        return lines + "".join(f'<circle cx="{nx}" cy="{ny}" r="8" fill="{c["bg"]}" stroke="{a}" stroke-width="2.5"/><text x="{nx}" y="{ny + 22}" text-anchor="middle" class="tiny">{n}</text>' for nx, ny, n in nodes)
    if kind == "bubbles":
        return (f'<rect x="{X}" y="{Y + 4}" width="96" height="28" rx="14" fill="{c["line"]}"/><text x="{X + 12}" y="{Y + 22}" class="tiny" style="fill:{c["fg"]}">anyone up?</text>'
                f'<rect x="{X + 22}" y="{Y + 42}" width="92" height="28" rx="14" fill="{a}"/><text x="{X + 34}" y="{Y + 60}" class="tiny" style="fill:#fff">deploying 🚀</text>'
                f'<g class="typing"><circle cx="{X + 12}" cy="{Y + 92}" r="3.5" fill="{c["mut"]}"/><circle cx="{X + 24}" cy="{Y + 92}" r="3.5" fill="{c["mut"]}"/><circle cx="{X + 36}" cy="{Y + 92}" r="3.5" fill="{c["mut"]}"/></g>')
    if kind == "cite":
        return (f'<rect x="{X}" y="{Y + 4}" width="116" height="10" rx="5" fill="{c["line"]}"/><rect x="{X}" y="{Y + 22}" width="90" height="10" rx="5" fill="{c["line"]}"/>'
                f'<rect x="{X + 94}" y="{Y + 20}" width="20" height="14" rx="4" fill="{a}"/><text x="{X + 104}" y="{Y + 31}" text-anchor="middle" class="tiny" style="fill:#fff;font-weight:700">1</text>'
                f'<rect x="{X}" y="{Y + 40}" width="104" height="10" rx="5" fill="{c["line"]}"/><text x="{X}" y="{Y + 76}" class="tiny">BM25 ⊕ vector → RRF</text>')
    if kind == "qr":
        import random
        rnd = random.Random(7)
        cells = "".join(f'<rect x="{X + 8 + i * 8}" y="{Y + 4 + j * 8}" width="7" height="7" fill="{c["fg"]}"/>' for i in range(11) for j in range(11)
                        if (i < 3 and j < 3) or (i > 7 and j < 3) or (i < 3 and j > 7) or rnd.random() < .45)
        return cells + f'<text x="{X + 8}" y="{Y + 106}" class="tiny">/github → 302</text>'
    if kind == "stamp":
        return (f'<g transform="rotate(-8 {X + 55} {Y + 30})"><rect x="{X}" y="{Y + 12}" width="112" height="34" rx="4" fill="none" stroke="{a}" stroke-width="2.5"/>'
                f'<text x="{X + 56}" y="{Y + 35}" text-anchor="middle" style="font:700 12px {MONO};fill:{a};letter-spacing:2px">DPDP 2023</text></g>'
                + "".join(f'<rect x="{X}" y="{Y + 64 + i * 13}" width="{w}" height="8" rx="2" fill="{col}" class="grow"/>' for i, (w, col) in enumerate([(100, "#e5484d"), (78, "#d29922"), (56, "#8b5cf6")])))
    if kind == "gstin":
        return (f'<text x="{X}" y="{Y + 22}" style="font:600 13px {MONO};fill:{c["fg"]}">29ABCDE1234F1Z<tspan style="fill:{a};font-weight:800">W</tspan></text>'
                f'<text x="{X}" y="{Y + 44}" class="tiny">mod-36 checksum ✓</text><text x="{X}" y="{Y + 62}" class="tiny">CGST = SGST ✓</text>'
                f'<text x="{X}" y="{Y + 80}" class="tiny" style="fill:#e5484d">IGST on intra-state ✗</text>')
    if kind == "ladder":
        steps = ["-3d", "due", "+3", "+7", "+15"]
        return "".join(f'<circle cx="{X + 8 + i * 25}" cy="{Y + 40}" r="{5 + i}" fill="{a}" opacity="{.35 + i * .15:.2f}" class="grow" style="animation-delay:{i * .15:.2f}s"/>'
                       f'<text x="{X + 8 + i * 25}" y="{Y + 70}" text-anchor="middle" class="tiny">{s}</text>' for i, s in enumerate(steps)) + f'<text x="{X}" y="{Y + 92}" class="tiny">friendly → firm</text>'
    return ""


def card(pr: tuple, mode: str) -> str:
    name, repo, theme, accent, tag, chips, kind = pr
    t = THEMES[theme]
    c = t[mode]
    deco = ""
    if theme == "ops":
        deco = (f'<pattern id="g" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M18 0H0V18" fill="none" stroke="{c["line"]}" stroke-width=".8"/></pattern>'
                f'<rect width="{W}" height="{H}" rx="10" fill="url(#g)"/><rect x="0" y="0" width="{W}" height="4" fill="{accent}"/>')
    elif theme == "finance":
        deco = f'<rect x="0" y="0" width="6" height="{H}" fill="{accent}"/><line x1="22" y1="66" x2="{W - 22}" y2="66" stroke="{c["line"]}" stroke-width="1"/>'
    elif theme == "bank":
        deco = f'<path d="M0 10a10 10 0 0 1 10-10h{W - 20}a10 10 0 0 1 10 10v48H0z" fill="#0f2a3d"/>'
    elif theme == "chat":
        deco = f'<circle cx="{W - 40}" cy="20" r="90" fill="{accent}" opacity=".12"/><circle cx="30" cy="{H}" r="70" fill="#7c3aed" opacity=".08"/>'
    elif theme == "ai":
        deco = (f'<defs><radialGradient id="a1"><stop offset="0" stop-color="#db2777" stop-opacity=".45"/><stop offset="1" stop-color="#db2777" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="a2"><stop offset="0" stop-color="#7c3aed" stop-opacity=".45"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="a3"><stop offset="0" stop-color="#06b6d4" stop-opacity=".35"/><stop offset="1" stop-color="#06b6d4" stop-opacity="0"/></radialGradient></defs>'
                f'<circle cx="60" cy="10" r="120" fill="url(#a1)" class="drift"/><circle cx="{W - 40}" cy="40" r="130" fill="url(#a2)" class="drift2"/><circle cx="{W / 2}" cy="{H + 20}" r="120" fill="url(#a3)"/>')
    elif theme == "report":
        deco = f'<line x1="22" y1="64" x2="{W - 22}" y2="64" stroke="{c["line"]}" stroke-width="3" stroke-dasharray="1 0"/><line x1="22" y1="68" x2="{W - 22}" y2="68" stroke="{c["line"]}"/>'
    border = (f'stroke="{c["line"]}" stroke-width="2.5"' if theme == "link" else f'stroke="{c["line"]}"')
    shadow = f'<rect x="7" y="7" width="{W - 8}" height="{H - 8}" rx="12" fill="{c["fg"] if mode == "light" else "#000"}"/>' if theme == "link" else ""
    cw = W - 8 if theme == "link" else W - 2
    ch = H - 8 if theme == "link" else H - 2
    title_col = "#f1f7fb" if theme == "bank" else c["fg"]
    title = f'<text x="24" y="{40 if theme != "bank" else 36}" class="t" style="fill:{title_col}">{x(name)}</text>'
    if theme == "ops":
        title = f'<text x="24" y="40" class="t"><tspan style="fill:{accent}">$ </tspan>{x(repo)}<tspan class="cur" style="fill:{accent}">▍</tspan></text>'
    lines = "".join(f'<text x="24" y="{94 + i * 20}" class="d">{x(l)}</text>' for i, l in enumerate(wrap(tag, 34)))
    cx, chips_svg = 24, []
    for chp in chips:
        w = len(chp) * 6.9 + 18
        chips_svg.append(f'<rect x="{cx}" y="{H - 48}" width="{w:.0f}" height="22" rx="{4 if theme in ("ops", "report", "bank") else 11}" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".45"/>'
                         f'<text x="{cx + w / 2:.0f}" y="{H - 33}" text-anchor="middle" class="chip" style="fill:{accent if mode == "light" or theme != "bank" else "#5eead4"}">{x(chp)}</text>')
        cx += w + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{x(name)}: {x(tag)}">
<style>text{{font-family:{t["font"]};fill:{c["fg"]}}} .t{{font:700 21px {t["title"]};letter-spacing:-.3px}} .d{{font-size:13.5px;fill:{c["mut"]}}}
.tiny{{font-size:11.5px;fill:{c["mut"]};font-family:{MONO}}} .chip{{font:600 11.5px {MONO}}}
.cur{{animation:b 1s steps(1) infinite}} .blink{{animation:b 1.2s ease-in-out infinite}} @keyframes b{{50%{{opacity:0}}}}
.grow{{animation:g .9s cubic-bezier(.2,.8,.2,1) backwards;transform-box:fill-box;transform-origin:left bottom}} @keyframes g{{from{{transform:scale(.05)}}}}
.draw{{stroke-dasharray:400;animation:d 2.2s ease-out backwards}} @keyframes d{{from{{stroke-dashoffset:400}}}}
.flow{{stroke-dasharray:4 4;animation:f 1s linear infinite}} @keyframes f{{to{{stroke-dashoffset:-8}}}}
.typing circle{{animation:b 1.2s infinite}} .typing circle:nth-child(2){{animation-delay:.2s}} .typing circle:nth-child(3){{animation-delay:.4s}}
.drift{{animation:dr 9s ease-in-out infinite alternate}} .drift2{{animation:dr 11s ease-in-out infinite alternate-reverse}} @keyframes dr{{to{{transform:translate(30px,18px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="clip"><rect width="{cw}" height="{ch}" x="1" y="1" rx="12"/></clipPath>
{shadow}<rect x="1" y="1" width="{cw}" height="{ch}" rx="12" fill="{c["bg"]}" {border}/>
<g clip-path="url(#clip)">{deco}</g>
{title}{lines}{illus(kind, accent, c)}{"".join(chips_svg)}
<text x="{cw - 16}" y="{H - 33}" text-anchor="end" class="tiny" style="fill:{accent}">view repo →</text>
</svg>'''


def main() -> None:
    for pr in PROJECTS:
        write_pair(f"card-{pr[1]}", lambda mode, p, pr=pr: card(pr, mode))


if __name__ == "__main__":
    main()
