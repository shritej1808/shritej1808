"""Pastel palette + the pixel sprite of Kubie (a pod that is also a cat). Shared by the fun hero and the pet."""

from __future__ import annotations

CUTE = {
    "light": dict(bg="#fff7fb", bg2="#f3ecff", card="#ffffff", ink="#3b2f4a", mut="#8a7a9b", line="#ecdff5", pink="#ff7eb6", lilac="#b69cff",
                  mint="#5fd4a8", sky="#6ec3ff", butter="#ffd36e", peach="#ffab7a", lcd="#e9f6d8", lcdink="#2e4a2b", shell1="#ffc3dc", shell2="#cdb8ff"),
    "dark": dict(bg="#17121f", bg2="#1f1830", card="#221b2e", ink="#f4ecff", mut="#a597b8", line="#3a2f4d", pink="#ff8fc1", lilac="#c3adff",
                 mint="#6fe3b6", sky="#7fcfff", butter="#ffdb85", peach="#ffb98e", lcd="#1d2a1b", lcdink="#bfe8a6", shell1="#a8507d", shell2="#6a4fb8"),
}
ROUND = "ui-rounded,'SF Pro Rounded','Nunito','Varela Round','Segoe UI',system-ui,sans-serif"

# 14x11 body: a pod with cat ears. '#' body, 'o' belly
BODY = [
    "..#........#..",
    ".##........##.",
    ".############.",
    "##############",
    "##############",
    "##############",
    "#####oooo#####",
    "####oooooo####",
    ".############.",
    "..##......##..",
    "..##......##..",
]


def sprite(x0: float, y0: float, px: float, body: str, belly: str, ink: str, blush: str, mood: str) -> str:
    """Kubie at (x0,y0), pixel size px. mood: happy | love | neutral | sad | sleepy | panic | dead | egg."""
    if mood == "egg":
        return (f'<ellipse cx="{x0 + 7 * px}" cy="{y0 + 6 * px}" rx="{5.5 * px}" ry="{6.5 * px}" fill="{body}"/>'
                f'<path d="M{x0 + 2.6 * px} {y0 + 6 * px} l{1.6 * px} {-1.2 * px} l{1.6 * px} {1.2 * px} l{1.6 * px} {-1.2 * px} l{1.6 * px} {1.2 * px} l{1.6 * px} {-1.2 * px} l{1.6 * px} {1.2 * px}" '
                f'stroke="{ink}" stroke-width="{px * .35}" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="{x0 + 5 * px}" cy="{y0 + 3.4 * px}" rx="{px * .9}" ry="{px * .6}" fill="#fff" opacity=".6"/>')
    out = []
    for r, row in enumerate(BODY):
        for c, ch in enumerate(row):
            if ch != ".":
                col = belly if ch == "o" else body
                if mood == "dead":
                    col = "#ffffff"
                out.append(f'<rect x="{x0 + c * px:.1f}" y="{y0 + r * px:.1f}" width="{px + .3:.1f}" height="{px + .3:.1f}" fill="{col}"/>')
    ex1, ex2, ey = x0 + 4 * px, x0 + 9 * px, y0 + 4 * px
    eyes = {
        "happy": f'<path d="M{ex1} {ey + px} q{px / 2} {-px} {px} 0 M{ex2} {ey + px} q{px / 2} {-px} {px} 0" stroke="{ink}" stroke-width="{px * .45}" fill="none" stroke-linecap="round"/>',
        "love": f'<text x="{ex1 - px * .2}" y="{ey + px * 1.4}" font-size="{px * 2}" fill="#ff4f8b">♥</text><text x="{ex2 - px * .2}" y="{ey + px * 1.4}" font-size="{px * 2}" fill="#ff4f8b">♥</text>',
        "sad": f'<rect x="{ex1}" y="{ey}" width="{px}" height="{px * 1.3}" rx="{px * .3}" fill="{ink}"/><rect x="{ex2}" y="{ey}" width="{px}" height="{px * 1.3}" rx="{px * .3}" fill="{ink}"/>'
               f'<rect class="tear" x="{ex1 + px * .2}" y="{ey + px * 1.6}" width="{px * .6}" height="{px * .9}" rx="{px * .3}" fill="#7fcfff"/>',
        "sleepy": f'<path d="M{ex1} {ey + px * .7} h{px} M{ex2} {ey + px * .7} h{px}" stroke="{ink}" stroke-width="{px * .45}" stroke-linecap="round"/>',
        "panic": f'<circle cx="{ex1 + px / 2}" cy="{ey + px / 2}" r="{px * .75}" fill="#fff" stroke="{ink}" stroke-width="{px * .25}"/><circle cx="{ex2 + px / 2}" cy="{ey + px / 2}" r="{px * .75}" fill="#fff" stroke="{ink}" stroke-width="{px * .25}"/>'
                 f'<circle cx="{ex1 + px / 2}" cy="{ey + px / 2}" r="{px * .3}" fill="{ink}"/><circle cx="{ex2 + px / 2}" cy="{ey + px / 2}" r="{px * .3}" fill="{ink}"/>'
                 f'<rect class="sweat" x="{x0 + 12.4 * px}" y="{y0 + 2 * px}" width="{px * .7}" height="{px}" rx="{px * .35}" fill="#7fcfff"/>',
        "dead": f'<path d="M{ex1} {ey} l{px} {px} m0 {-px} l{-px} {px} M{ex2} {ey} l{px} {px} m0 {-px} l{-px} {px}" stroke="{ink}" stroke-width="{px * .4}" stroke-linecap="round"/>',
    }.get(mood, f'<g class="blink"><rect x="{ex1}" y="{ey}" width="{px}" height="{px * 1.3}" rx="{px * .3}" fill="{ink}"/><rect x="{ex2}" y="{ey}" width="{px}" height="{px * 1.3}" rx="{px * .3}" fill="{ink}"/></g>')
    mouth = {"sad": f'<path d="M{x0 + 6 * px} {y0 + 6.7 * px} q{px} {-px * .8} {px * 2} 0" stroke="{ink}" stroke-width="{px * .35}" fill="none" stroke-linecap="round"/>',
             "panic": f'<ellipse cx="{x0 + 7 * px}" cy="{y0 + 6.5 * px}" rx="{px * .6}" ry="{px * .8}" fill="{ink}"/>',
             "dead": f'<path d="M{x0 + 6 * px} {y0 + 6.5 * px} h{px * 2}" stroke="{ink}" stroke-width="{px * .35}" stroke-linecap="round"/>',
             "sleepy": f'<ellipse cx="{x0 + 7 * px}" cy="{y0 + 6.4 * px}" rx="{px * .35}" ry="{px * .45}" fill="{ink}"/>'}.get(
        mood, f'<path d="M{x0 + 6 * px} {y0 + 6 * px} q{px * .5} {px * .7} {px} 0 q{px * .5} {px * .7} {px} 0" stroke="{ink}" stroke-width="{px * .35}" fill="none" stroke-linecap="round"/>')
    cheeks = "" if mood == "dead" else (f'<ellipse cx="{x0 + 2.8 * px}" cy="{y0 + 6 * px}" rx="{px * .8}" ry="{px * .45}" fill="{blush}" opacity=".75"/>'
                                         f'<ellipse cx="{x0 + 11.2 * px}" cy="{y0 + 6 * px}" rx="{px * .8}" ry="{px * .45}" fill="{blush}" opacity=".75"/>')
    halo = f'<ellipse cx="{x0 + 7 * px}" cy="{y0 - px * 1.2}" rx="{px * 3}" ry="{px * .7}" fill="none" stroke="#ffd36e" stroke-width="{px * .4}"/>' if mood == "dead" else ""
    # tiny kubernetes-wheel badge on the belly: it's a pod, after all
    wheel = "" if mood == "dead" else f'<circle cx="{x0 + 7 * px}" cy="{y0 + 7.4 * px}" r="{px * .7}" fill="none" stroke="#326ce5" stroke-width="{px * .28}"/>'
    return "".join(out) + cheeks + eyes + mouth + wheel + halo
