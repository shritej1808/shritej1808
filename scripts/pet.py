"""Kubie, the README pet: a Tamagotchi played through GitHub Issues.

  python pet.py play "<issue title>" "<login>"   # visitor action (workflow: pet.yml)
  python pet.py decay                             # time passes (cron, every 3h)
  python pet.py render                            # redraw SVG + README section

Issue titles (strict regex; nothing from the issue is executed):
  pet: feed | pet: play | pet: squash | pet: nap | pet: pat | pet: deploy-friday | pet: reboot
"""

from __future__ import annotations

import json
import random
import re
import sys
import urllib.parse
from datetime import datetime

from common import DATA, MONO, ROOT, USER, now, write_pair, x
from cute import CUTE, ROUND, sprite

STATE = DATA / "pet.json"
REPO = f"{USER}/{USER}"
MOVE = re.compile(r"^\s*pet:\s*(feed|play|squash|nap|pat|deploy-friday|reboot)\s*$", re.I)
LOGIN = re.compile(r"^[A-Za-z0-9-]{1,39}(\[bot\])?$")
STAGES = [(0, "Egg"), (8, "Hatchling"), (30, "Intern"), (80, "Junior Engineer"), (180, "Senior Engineer"), (400, "Staff Engineer"), (900, "Principal Engineer")]
ACTIONS = {  # stat deltas: caffeine, happy, energy, bugs, xp
    "feed": (30, 5, 5, 0, 2), "play": (-5, 25, -15, 0, 3), "squash": (-5, 10, -10, -30, 4),
    "nap": (-10, 5, 40, 0, 1), "pat": (0, 12, 0, 0, 1), "deploy-friday": (10, -25, -10, 45, 6),
}
REPLIES = {
    "feed": ["☕ *slurp* Kubie's caffeine is at {caffeine}%. Tail wagging at 120 rpm.", "☕ Espresso injected via sidecar. Kubie vibrates happily ({caffeine}%)."],
    "play": ["🧶 You played fetch with a YAML file. Happiness {happy}%, energy {energy}%.", "🎾 Kubie chased a red dot (it was a failing test). Happiness {happy}%."],
    "squash": ["🐛💥 Bug squashed! Tech debt down to {bugs}%. Kubie gives you a tiny code review approval.", "🔨 You fixed it in prod. Nobody saw. Bugs: {bugs}%."],
    "nap": ["😴 Kubie curls up in /tmp. Energy {energy}%. Do not disturb (unless paged).", "💤 Power nap complete: garbage collection ran. Energy {energy}%."],
    "pat": ["🫳 *purr.exe* Happiness {happy}%.", "🥹 Kubie leans into the pat. Morale improved ({happy}%)."],
    "deploy-friday": ["😱 YOU DEPLOYED ON A FRIDAY. Bugs {bugs}%, happiness {happy}%. Kubie is updating its LinkedIn.", "🔥 Friday deploy shipped. The pager is now a lifestyle. Bugs {bugs}%."],
}
ACHIEVEMENTS = {
    "first-friday": ("🔥 Brave Soul", "deployed on a Friday"),
    "bug-hunter": ("🐛 Exterminator", "squashed 10 bugs"),
    "barista": ("☕ Barista", "fed Kubie 10 times"),
    "necromancer": ("🧟 Necromancer", "rebooted a crashed Kubie"),
    "best-friend": ("💖 Best Friend", "25 interactions"),
}


def fresh() -> dict:
    return dict(name="Kubie", born=now().isoformat(timespec="seconds"), alive=True, deaths=0, xp=0,
                stats=dict(caffeine=70, happy=70, energy=70, bugs=10), friends={}, counts={}, achievements={}, events=[])


def load() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else fresh()


def save(s: dict) -> None:
    DATA.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1))


def clamp(v: float) -> int:
    return max(0, min(100, round(v)))


def stage(xp: int) -> tuple[int, str]:
    lvl = 0
    for i, (need, _) in enumerate(STAGES):
        if xp >= need:
            lvl = i
    return lvl, STAGES[lvl][1]


def mood(s: dict) -> str:
    st = s["stats"]
    if not s["alive"]:
        return "dead"
    if s["xp"] < STAGES[1][0]:
        return "egg"
    if st["energy"] < 18:
        return "sleepy"
    if st["bugs"] > 70:
        return "panic"
    if st["caffeine"] < 20 or st["happy"] < 25:
        return "sad"
    if st["happy"] > 80 and st["caffeine"] > 40:
        return "love"
    if st["happy"] > 55:
        return "happy"
    return "neutral"


MOOD_TEXT = {
    "egg": "is still an egg. Every interaction = XP. Help it hatch!", "dead": "kernel panicked 👻. Someone please `pet: reboot`.",
    "sleepy": "is asleep (energy low). zzz… OOMKilled by tiredness.", "panic": "is PANICKING: tech debt is on fire 🔥",
    "sad": "is sad and under-caffeinated. Feed me?", "love": "is extremely happy and caffeinated. Peak 10x engineer.",
    "happy": "is happy and shipping features.", "neutral": "is idling at 3% CPU. Waiting for a PR review.",
}


def event(s: dict, who: str, what: str) -> None:
    s["events"] = ([dict(t=now().isoformat(timespec="seconds"), who=who, what=what)] + s["events"])[:6]


def grant(s: dict, login: str, key: str) -> str:
    got = s["achievements"].setdefault(key, [])
    if login in got:
        return ""
    got.append(login)
    name, why = ACHIEVEMENTS[key]
    return f"\n\n🏆 **Achievement unlocked: {name}** ({why})"


def play(title: str, login: str) -> str:
    if not LOGIN.match(login or ""):
        return "Unknown player."
    m = MOVE.match(title or "")
    if not m:
        return "Kubie tilts its head 🐱❓ Use one of the buttons in the README: `pet: feed`, `pet: play`, `pet: squash`, `pet: nap`, `pet: pat`, `pet: deploy-friday`."
    act = m.group(1).lower()
    s = load()
    who = f"@{login}"
    extra = ""
    if act == "reboot":
        if s["alive"]:
            return "Kubie is alive and well. Rebooting a healthy pod is how outages start 🙃"
        s.update(alive=True, stats=dict(caffeine=60, happy=60, energy=60, bugs=20))
        s["deaths"] += 1
        event(s, who, "rebooted Kubie from a kernel panic 🧟")
        extra = grant(s, login, "necromancer")
        msg = "🔁 `systemctl restart kubie`… it's ALIVE! Thank you, on-call hero."
    else:
        if not s["alive"]:
            return "👻 Kubie has kernel-panicked and can't do that. Open `pet: reboot` to bring it back."
        dc, dh, de, db, dx = ACTIONS[act]
        st = s["stats"]
        overflow = st["caffeine"] + dc > 100 and act == "feed"
        st.update(caffeine=clamp(st["caffeine"] + dc), happy=clamp(st["happy"] + dh), energy=clamp(st["energy"] + de), bugs=clamp(st["bugs"] + db))
        before = stage(s["xp"])[0]
        s["xp"] += dx
        msg = random.choice(REPLIES[act]).format(**st)
        if overflow:
            msg += "\n\n⚠️ Caffeine overflow! Kubie is now vibrating at 4 GHz. Maybe a `pet: nap`?"
        after, name = stage(s["xp"])
        if after > before:
            msg += f"\n\n🎉 **Kubie evolved into a {name}!**"
            event(s, "✨ evolution", f"Kubie became a {name}")
        event(s, who, {"feed": "fed Kubie ☕", "play": "played with Kubie 🧶", "squash": "squashed a bug 🐛", "nap": "tucked Kubie in 😴",
                       "pat": "patted Kubie 🫳", "deploy-friday": "DEPLOYED ON FRIDAY 😱"}[act])
        c = s["counts"].setdefault(login, {})
        c[act] = c.get(act, 0) + 1
        if act == "deploy-friday":
            extra += grant(s, login, "first-friday")
        if c.get("squash", 0) >= 10:
            extra += grant(s, login, "bug-hunter")
        if c.get("feed", 0) >= 10:
            extra += grant(s, login, "barista")
    s["friends"][login] = s["friends"].get(login, 0) + 1
    if s["friends"][login] >= 25:
        extra += grant(s, login, "best-friend")
    save(s)
    render(s)
    return msg + extra + f"\n\nKubie {MOOD_TEXT[mood(s)]}\nSee it live: https://github.com/{USER}"


def decay() -> None:
    s = load()
    if s["alive"] and s["xp"] >= STAGES[1][0]:
        st = s["stats"]
        st.update(caffeine=clamp(st["caffeine"] - 9), happy=clamp(st["happy"] - 5), energy=clamp(st["energy"] - 6), bugs=clamp(st["bugs"] + 4))
        if st["caffeine"] == 0 and st["happy"] == 0:
            s["alive"] = False
            event(s, "💀 kernel", "Kubie kernel-panicked from neglect")
        save(s)
    render(s)


# ------------------------------------------------------------------------------------------------ rendering
def bar(xp_: float, y: float, label: str, val: int, col: str, c: dict, invert: bool = False) -> str:
    w = 300
    warn = (val > 70) if invert else (val < 25)
    return (f'<text x="{xp_}" y="{y}" class="lab">{x(label)}</text>'
            f'<rect x="{xp_ + 118}" y="{y - 12}" width="{w}" height="14" rx="7" fill="{c["line"]}"/>'
            f'<rect x="{xp_ + 118}" y="{y - 12}" width="{max(8, w * val / 100):.0f}" height="14" rx="7" fill="{col}" class="fill{" warnbar" if warn else ""}"/>'
            f'<text x="{xp_ + 428}" y="{y}" class="val">{val}%</text>')


def svg(s: dict, mode: str, _p: dict) -> str:
    c = CUTE[mode]
    W, H = 880, 400
    md = mood(s)
    lvl, sname = stage(s["xp"])
    nxt = STAGES[lvl + 1][0] if lvl + 1 < len(STAGES) else None
    age = (now() - datetime.fromisoformat(s["born"])).days
    st = s["stats"]
    body = {0: c["butter"], 1: c["peach"], 2: c["pink"], 3: c["pink"], 4: c["lilac"], 5: c["sky"], 6: c["mint"]}[lvl]
    pet = sprite(98, 118, 9, body, "#ffffff" if mode == "light" else c["shell1"], c["lcdink"], "#ff6fa5", md)
    fx = ""
    if md == "love":
        fx = "".join(f'<text x="{80 + i * 50}" y="150" class="heart" style="animation-delay:{i * .6}s">♥</text>' for i in range(4))
    elif md == "sleepy":
        fx = "".join(f'<text x="{205 + i * 14}" y="{130 - i * 14}" class="zzz" style="animation-delay:{i * .5}s;font-size:{14 + i * 4}px">z</text>' for i in range(3))
    elif md == "panic":
        fx = "".join(f'<text x="{70 + i * 58}" y="{120 + (i % 2) * 70}" class="fire" style="animation-delay:{i * .3}s">🔥</text>' for i in range(4))
    elif md == "dead":
        fx = f'<text x="160" y="250" text-anchor="middle" class="mono" style="fill:{c["lcdink"]};font-size:11px">KERNEL PANIC</text>'
    anim = {"dead": "ghost", "sleepy": "breathe", "panic": "shake", "egg": "wobble"}.get(md, "bob")
    last = s["events"][0] if s["events"] else None
    nxt_txt = f"{s['xp']}/{nxt} XP to next stage" if nxt else f"{s['xp']} XP · max level"
    ach = sum(len(v) for v in s["achievements"].values())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Kubie the README pet: {x(sname)}, {x(MOOD_TEXT[md])}">
<defs><linearGradient id="shell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["shell1"]}"/><stop offset="1" stop-color="{c["shell2"]}"/></linearGradient>
<pattern id="lcdg" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="{c["lcd"]}"/><rect width="1" height="4" fill="{c["lcdink"]}" opacity=".05"/></pattern></defs>
<style>text{{font-family:{ROUND};fill:{c["ink"]}}} .mono{{font-family:{MONO}}} .lab{{font-size:15px;font-weight:700}} .val{{font:700 13px {MONO};fill:{c["mut"]}}}
.h1{{font-size:30px;font-weight:800}} .m{{fill:{c["mut"]};font-size:14px}}
.bob{{animation:bob 1.4s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}} @keyframes bob{{50%{{transform:translateY(-6px) scale(1.03,.97)}}}}
.breathe{{animation:br 3s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}} @keyframes br{{50%{{transform:scale(1.04,.96)}}}}
.shake{{animation:sk .25s linear infinite}} @keyframes sk{{25%{{transform:translateX(-2px)}}75%{{transform:translateX(2px)}}}}
.wobble{{animation:wb 1.2s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}} @keyframes wb{{25%{{transform:rotate(-6deg)}}75%{{transform:rotate(6deg)}}}}
.ghost{{animation:gh 3s ease-in-out infinite;opacity:.85}} @keyframes gh{{50%{{transform:translateY(-10px);opacity:.5}}}}
.blink{{animation:bl 3.5s infinite;transform-box:fill-box;transform-origin:center}} @keyframes bl{{0%,93%,100%{{transform:scaleY(1)}}96%{{transform:scaleY(.1)}}}}
.heart{{fill:#ff4f8b;font-size:20px;animation:up 2.4s ease-in infinite}} .zzz{{fill:{c["lcdink"]};font-weight:800;animation:up 2.4s ease-in infinite}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}30%{{opacity:1}}to{{opacity:0;transform:translateY(-40px)}}}}
.fire{{font-size:18px;animation:fl .6s ease-in-out infinite alternate}} @keyframes fl{{to{{transform:translateY(-4px) scale(1.1)}}}}
.tear,.sweat{{animation:drop 1.6s ease-in infinite}} @keyframes drop{{from{{transform:translateY(0);opacity:1}}to{{transform:translateY(12px);opacity:0}}}}
.fill{{animation:grow 1s cubic-bezier(.2,.8,.2,1) backwards;transform-box:fill-box;transform-origin:left}} @keyframes grow{{from{{transform:scaleX(0)}}}}
.warnbar{{animation:grow 1s backwards,pulse 1.2s ease-in-out 1s infinite}} @keyframes pulse{{50%{{opacity:.45}}}}
.btn{{animation:press 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}} @keyframes press{{0%,90%,100%{{transform:scale(1)}}95%{{transform:scale(.85)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="2"/>
<path d="M160 22 C 268 22 300 120 300 220 C 300 320 240 378 160 378 C 80 378 20 320 20 220 C 20 120 52 22 160 22 Z" fill="url(#shell)" stroke="{c["ink"]}" stroke-opacity=".15" stroke-width="2"/>
<ellipse cx="110" cy="60" rx="34" ry="10" fill="#fff" opacity=".35" transform="rotate(-20 110 60)"/>
<rect x="58" y="92" width="204" height="178" rx="22" fill="{c["ink"]}" opacity=".18"/>
<rect x="66" y="100" width="188" height="162" rx="16" fill="url(#lcdg)"/>
<text x="76" y="118" class="mono" style="font-size:10px;fill:{c["lcdink"]};opacity:.7">KUBIE-OS · LV{lvl}</text>
<g class="{anim}">{pet}</g>{fx}
<g><circle cx="105" cy="318" r="15" fill="{c["card"]}" class="btn" style="animation-delay:0s"/><circle cx="160" cy="330" r="15" fill="{c["card"]}" class="btn" style="animation-delay:1s"/><circle cx="215" cy="318" r="15" fill="{c["card"]}" class="btn" style="animation-delay:2s"/>
<text x="105" y="323" text-anchor="middle" class="mono" style="font-size:12px;font-weight:700">A</text><text x="160" y="335" text-anchor="middle" class="mono" style="font-size:12px;font-weight:700">B</text><text x="215" y="323" text-anchor="middle" class="mono" style="font-size:12px;font-weight:700">C</text></g>
<text x="340" y="64" class="h1">{x(s["name"])} <tspan style="fill:{c["pink"]}">·</tspan> <tspan style="font-size:20px;fill:{c["lilac"]}">{x(sname)}</tspan></text>
<text x="342" y="92" class="m">{x(MOOD_TEXT[md])}</text>
{bar(342, 138, "☕ caffeine", st["caffeine"], c["peach"], c)}
{bar(342, 172, "💖 happiness", st["happy"], c["pink"], c)}
{bar(342, 206, "⚡ energy", st["energy"], c["butter"], c)}
{bar(342, 240, "🐛 tech debt", st["bugs"], c["mint"] if st["bugs"] <= 70 else "#ff5d6c", c, invert=True)}
<text x="342" y="284" class="m"><tspan style="font-weight:700;fill:{c["ink"]}">age</tspan> {age}d · <tspan style="font-weight:700;fill:{c["ink"]}">lives used</tspan> {s["deaths"]} · <tspan style="font-weight:700;fill:{c["ink"]}">achievements</tspan> {ach} · {x(nxt_txt)}</text>
<rect x="342" y="304" width="500" height="56" rx="14" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>
<text x="360" y="328" class="m" style="font-size:12px">LATEST</text>
<text x="360" y="348" style="font-size:14.5px">{x(f'{last["who"]} {last["what"]}' if last else "nobody has said hi yet. be the first 🥺")}</text>
<text x="{W - 24}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:10.5px;fill:{c["mut"]}">stats decay every 3h · rendered {now().strftime("%d %b %H:%M UTC")}</text>
</svg>'''


def link(action: str, label: str) -> str:
    q = urllib.parse.urlencode({"title": f"pet: {action}", "body": "Press **Submit new issue** 🐾 Kubie will react in ~30 seconds and reply here."})
    return f"[{label}](https://github.com/{REPO}/issues/new?{q})"


def section(s: dict) -> str:
    md = mood(s)
    buttons = (" &nbsp;·&nbsp; ".join([link("feed", "☕ feed"), link("play", "🧶 play"), link("pat", "🫳 pat"), link("squash", "🐛 squash a bug"),
                                        link("nap", "😴 nap"), link("deploy-friday", "😱 deploy on Friday")])
               if s["alive"] else link("reboot", "🔁 **reboot Kubie** (it kernel-panicked 👻)"))
    friends = sorted(s["friends"].items(), key=lambda kv: -kv[1])[:6]
    fr = " · ".join(f"[@{u}](https://github.com/{u}) ({n})" for u, n in friends) or "_no friends yet 🥺, be the first_"
    ach = [f"{ACHIEVEMENTS[k][0]} → " + ", ".join(f"@{u}" for u in v[-3:]) for k, v in s["achievements"].items() if v]
    ev = "\n".join(f"| {datetime.fromisoformat(e['t']).strftime('%d %b %H:%M')} | {e['who']} | {e['what']} |" for e in s["events"]) or "| – | – | the egg is quiet… |"
    return f"""<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pet-dark.svg">
  <img alt="Kubie the README pet: {MOOD_TEXT[md]}" src="assets/pet-light.svg" width="100%">
</picture>

<p align="center"><b>{buttons}</b></p>

**💞 Kubie's best friends:** {fr}{"<br>" + "<br>".join(ach) if ach else ""}

<details><summary><b>📜 Kubie's diary</b></summary>

| When (UTC) | Who | What |
| --- | --- | --- |
{ev}

</details>"""


def render(s: dict | None = None) -> None:
    s = s or load()
    write_pair("pet", lambda mode, p: svg(s, mode, p))
    readme = ROOT / "README.md"
    if readme.exists():
        txt = readme.read_text()
        new = re.sub(r"<!--PET:START-->.*?<!--PET:END-->", lambda _: f"<!--PET:START-->\n{section(s)}\n<!--PET:END-->", txt, flags=re.S)
        if new != txt:
            readme.write_text(new)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "render"
    if cmd == "play":
        print(play(sys.argv[2], sys.argv[3]))
    elif cmd == "decay":
        decay()
    else:
        if not STATE.exists():
            save(fresh())
        render()
