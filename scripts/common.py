"""Shared helpers for the profile generators: palettes, XML escaping, GitHub API, file output. Stdlib only."""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"
USER = os.getenv("PROFILE_USER", "shritej1808")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'Iowan Old Style',Palatino,'Book Antiqua',Georgia,serif"

PALETTES = {
    "dark": dict(bg="#0d1117", panel="#161b22", panel2="#1c2128", border="#30363d", text="#e6edf3", muted="#8b949e",
                 green="#3fb950", red="#f85149", yellow="#d29922", blue="#58a6ff", purple="#bc8cff", pink="#f778ba",
                 cyan="#39c5cf", orange="#ff9e64", heat=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]),
    "light": dict(bg="#ffffff", panel="#f6f8fa", panel2="#eef1f4", border="#d0d7de", text="#1f2328", muted="#656d76",
                  green="#1a7f37", red="#cf222e", yellow="#9a6700", blue="#0969da", purple="#8250df", pink="#bf3989",
                  cyan="#1b7c83", orange="#bc4c00", heat=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}


def x(s: object) -> str:
    """XML-escape text for SVG."""
    return escape(str(s), {'"': "&quot;"})


def token() -> str:
    return os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN") or ""


def _request(url: str, body: dict | None = None) -> dict | list:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": f"{USER}-profile-bot", "X-GitHub-Api-Version": "2022-11-28"}
    if token():
        headers["Authorization"] = f"Bearer {token()}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def rest(path: str) -> dict | list:
    return _request(f"https://api.github.com{path}")


def graphql(query: str, **variables) -> dict:
    res = _request("https://api.github.com/graphql", {"query": query, "variables": variables})
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]


def now() -> datetime:
    return datetime.now(timezone.utc)


def ago(iso: str | None) -> str:
    if not iso:
        return "never"
    secs = (now() - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds()
    for unit, n in (("d", 86400), ("h", 3600), ("m", 60)):
        if secs >= n:
            return f"{int(secs // n)}{unit} ago"
    return "just now"


def write_pair(name: str, render) -> None:
    """render(palette_name, palette) -> svg string; writes assets/<name>-dark.svg and -light.svg (only if changed)."""
    ASSETS.mkdir(exist_ok=True)
    for mode, pal in PALETTES.items():
        path = ASSETS / f"{name}-{mode}.svg"
        svg = render(mode, pal)
        if not path.exists() or path.read_text() != svg:
            path.write_text(svg)
