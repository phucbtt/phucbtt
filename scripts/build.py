#!/usr/bin/env python3
"""Draws the README images. Standard library only.

  python3 scripts/build.py static   banner.svg and status.svg
  python3 scripts/build.py live     languages.svg and contributions.svg, from the
                                    GitHub API (needs GITHUB_TOKEN)
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "phucbtt"
WEEKS = 26
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "data"
OUT = ROOT / "assets"
GLYPHS = json.loads((DATA / "glyphs.json").read_text(encoding="utf-8"))

NAVY, BLUE, EDGE, SOFT, ORANGE, INK = "#0a1c48", "#1766b8", "#7ad7ff", "#a9d8f5", "#ff6a2b", "#ffffff"

CSS = """
.a{transform-box:fill-box;transform-origin:center}
@keyframes on{from{opacity:0}}
@keyframes key{40%{transform:translateY(16%);filter:brightness(1.7)}}
@keyframes up{from{opacity:0;transform:translateY(20px)}}
@keyframes slide{from{opacity:0;transform:translateX(30px)}}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes pop{from{opacity:0;transform:scale(.2)}}
@keyframes wave{0%,8%,100%{opacity:1}4%{opacity:.35}}
@keyframes shine{0%{transform:translateX(-260px)}22%,100%{transform:translateX(1240px)}}
@keyframes ring{50%{transform:scale(1.28);opacity:.35}}
@keyframes star{50%{opacity:.3}}
@keyframes halo{50%{transform:scale(1.06);opacity:.65}}
@keyframes cloud{50%{transform:translateX(34px)}}
@keyframes float{50%{transform:translateY(-12px)}}
@keyframes eye{0%,86%,100%{opacity:1}92%{opacity:.15}}
@keyframes scar{50%{stroke:#fff;stroke-width:4}}
@keyframes scarf{25%{transform:rotate(5deg) scaleX(1.06)}70%{transform:rotate(-6deg) scaleX(.95)}}
@keyframes hop{0%,78%,90%,100%{transform:translateY(0)}84%{transform:translateY(-20px)}95%{transform:translateY(-9px)}}
@keyframes scan{0%{transform:translateY(0);opacity:0}1%{opacity:.55}27%{opacity:.55}28.5%,100%{transform:translateY(750px);opacity:0}}
.on{animation:on .05s linear backwards}
.key{animation:key .26s ease-out backwards}
.up{animation:up .5s cubic-bezier(.2,.8,.2,1) backwards}
.slide{animation:slide .45s cubic-bezier(.2,.8,.2,1) backwards}
.grow{animation:grow linear backwards;transform-origin:0 50%}
.pop{animation:pop .35s ease-out backwards}
.live{animation:pop .35s ease-out var(--d) backwards,wave 9s ease-in-out calc(var(--d) + 3s) infinite}
.shine{animation:shine 7s ease-in-out 2s infinite backwards}
.ring{animation:on .2s linear 1.5s backwards,ring 2.4s ease-in-out 1.7s infinite}
.sa-star{animation:star 4.8s ease-in-out infinite}
.sa-halo{animation:halo 7s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.sa-cloud{animation:cloud 22s ease-in-out infinite}
.sa-float{animation:float 6s ease-in-out infinite}
.sa-eye{animation:eye 5s ease-in-out infinite}
.sa-scar{animation:scar 3.2s ease-in-out infinite}
.sa-scarf{animation:scarf 1.7s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 20%}
.sa-hop{animation:hop 6s ease-out infinite}
.sa-row{animation:on .12s linear backwards}
.scan{animation:scan 8s linear .3s infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


# ---------- drawing helpers

def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


def width(text, size, weight=700):
    return sum(GLYPHS[str(weight)][c][0] for c in text) * size / 1000


def text(s, x, top, size, fill=INK, weight=700, anchor="start", extra=""):
    """Text as outlines. `top` is the top of the line's own 1.3em box."""
    if anchor != "start":
        x -= width(s, size, weight) * (1 if anchor == "end" else 0.5)
    k, base, d = size / 1000, top + 0.992 * size, []
    for c in s:
        adv, path = GLYPHS[str(weight)][c]
        op, num = "", ""
        cmds = []
        for ch in path + "Z":
            if ch.isalpha():
                if op:
                    cmds.append((op, num))
                op, num = ch, ""
            else:
                num += ch
        for op, num in cmds:
            v = [float(q) for q in num.replace("-", " -").replace(",", " ").split()]
            if op == "H":
                d.append("H" + n(x + v[0] * k))
            elif op == "V":
                d.append("V" + n(base - v[0] * k))
            elif op == "Z":
                d.append("Z")
            else:
                d.append(op + " ".join(f"{n(x + a * k)} {n(base - b * k)}" for a, b in zip(v[::2], v[1::2])))
        x += adv * k
    return f'<path fill="{fill}"{extra} d="{"".join(d)}"/>'


def cut(x, y, w, h, c, fill, extra=""):
    """A box with its top left and bottom right corners cut."""
    p = [(x + c, y), (x + w, y), (x + w, y + h - c), (x + w - c, y + h), (x, y + h), (x, y + c)]
    return f'<path fill="{fill}"{extra} d="M{"L".join(f"{n(a)} {n(b)}" for a, b in p)}Z"/>'


def window(title, tag, h, inner, label):
    c, b, bar = 20.5, 4.5, 72.4
    return svg(1280, h, label, "".join((
        cut(0, 0, 1280, h, c, EDGE), cut(b, b, 1280 - 2 * b, h - 2 * b, c, NAVY),
        f'<path fill="{BLUE}" d="M{b + c} {b}H{1280 - b}V{bar}H{b}V{b + c}Z"/>',
        text(title, 42.9, 16.5, 33.28), text(tag, 1237.1, 20.5, 26.62, "#ffd9c7", 600, "end"), inner)))


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(label, {chr(34): "&quot;"})}"><style>{CSS}</style>{body}</svg>\n')


def group(cls, delay, body):
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{body}</g>'


# ---------- images

def banner():
    keys = "Hi, I'm Phucs."
    at = lambda k: 0.5 + k * 0.14
    o = [(DATA / "scene.svg").read_text(encoding="utf-8")]
    size = 110.08
    for line, top, ks in (("Hi,", 160, (0, 1, 2)), ("I'm Phúc.", 286.5, (4, 5, 6, 7, 8, 9, 10, 11, 13))):
        x = 64
        for c, k in zip(line, ks):
            if c == "ú":  # the plain letter first; its mark arrives with the "s" key
                o.append(group("on", at(12), text("ú", x, top, size, ORANGE)))
                o.append(group("on", at(k), text("u", x, top, size, INK, extra=f' stroke="{INK}"')))
            elif c != " ":
                o.append(group("on", at(k), text(c, x, top, size)))
            x += width(c, size)
    o += [cut(64, 474.8, 1152, 71.9, 15.4, EDGE), cut(66, 476.8, 1148, 67.9, 15.4, NAVY)]
    for k, c in enumerate(keys):
        x, tone = 86.5 + k * 79.63, k == 12
        o.append(group("a key", at(k), cut(x, 489.7, 71.9, 42.2, 7.7, ORANGE if tone else "#1b3f86")
                       + (text(c, x + 36, 492.3, 28.16, "#14060a" if tone else INK, anchor="middle") if c != " " else "")))
    return svg(1280, 580, "Hi, I'm Phúc. A hooded player with two blades and a white rabbit face a giant wolf under a full moon.",
               '<clipPath id="f"><path d="M0 0H1280V580H0Z"/></clipPath><g clip-path="url(#f)">' + "".join(o) + "</g>")


def status():
    rows = (("Player", None), ("Name", "Phuc Bui"), ("Main job", "IT Executive"), ("Sub job", "DevOps engineer"),
            ("Home base", "Hanoi, Vietnam"), ("Equipment", None), ("Servers", "Linux, Windows"), ("Containers", "Docker"),
            ("Edge", "Cloudflare"), ("Network", "pfSense, MikroTik"), ("Automation", "Python, n8n"))
    size, left, right = 38.4, 457.6, 1237.1
    o = [f'<svg x="42.9" y="173.6" width="371.2" height="511" viewBox="0 0 552 760" font-family="ui-monospace,Menlo,Consolas,'
         f'\'DejaVu Sans Mono\',monospace" font-size="10" font-weight="700">{(DATA / "portrait.svg").read_text(encoding="utf-8")}'
         f'<rect class="scan" width="552" height="10" fill="{EDGE}" opacity="0"/></svg>']
    top = 101.1
    for i, (k, v) in enumerate(rows):
        if i == 5:
            top += 21.8
        if v is None:
            x = left + width(k, size) + 18
            row = text(k, left, top, size, "#ff9a6b") + f'<path fill="#2a5aa8" d="M{n(x)} {n(top + 24.9)}H{right}v2H{n(x)}Z"/>'
        else:
            a, b, y = left + width(k, size, 500) + 17, right - width(v, size) - 15, top + 36.5
            row = (text(k, left, top, size, SOFT, 500) + text(v, right, top, size, anchor="end")
                   + f'<path d="M{n(a)} {n(y)}H{n(b)}" stroke="#3f6fbd" stroke-width="3" stroke-dasharray="3 3"/>')
        o.append(group("slide", 0.4 + i * 0.09, row))
        top += 58.23
    return window("Status", LOGIN, 790, "".join(o),
                  "Status. " + ". ".join(f"{k}: {v}" for k, v in rows if v) + ". With a portrait drawn in text characters.")


SLOTS = {"Rust": "#e8602a", "Python": "#3d8fe8", "C#": "#b48c12"}


def languages(sizes):
    """Top three languages and the rest. A language keeps its colour whatever its rank."""
    total = sum(sizes.values())
    if not total:
        raise SystemExit("No language data; keeping the current image.")
    top = sorted(sizes, key=sizes.get, reverse=True)[:3]
    free = [c for k, c in SLOTS.items() if k not in top]
    items = [(k, sizes[k], SLOTS.get(k) or free.pop(0)) for k in top]
    rest = total - sum(v for _, v, _ in items)
    if rest:
        items.append(("Other", rest, "#6f86b5"))
    pct = [int(100 * v / total) for _, v, _ in items]
    for i in sorted(range(len(items)), key=lambda i: 100 * items[i][1] / total - pct[i], reverse=True)[:100 - sum(pct)]:
        pct[i] += 1
    x0, x1, gap = 42.9, 1237.1, 3.2
    room, x, t, o = x1 - x0 - gap * (len(items) - 1), x0, 0.3, []
    for _, v, c in items:
        w, d = room * v / total, 1.1 * v / total
        o.append(f'<rect class="a grow" style="animation-delay:{t:.2f}s;animation-duration:{d:.2f}s" x="{n(x)}" y="104.7" width="{n(w)}" height="33.3" fill="{c}"/>')
        x, t = x + w + gap, t + d
    o.append(f'<clipPath id="b"><path d="M{x0} 104.7H{x1}V138H{x0}Z"/></clipPath><linearGradient id="s"><stop stop-color="#fff" stop-opacity="0"/>'
             '<stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '<g clip-path="url(#b)"><rect class="shine" x="0" y="104.7" width="239" height="33.3" fill="url(#s)" transform="translate(-260)"/></g>')
    size = 38.4
    names = [k if all(c in GLYPHS["700"] for c in k) else "?" for k, _, _ in items]
    ws = [35.8 + width(k, size) + 12.8 + width(f"{p}%", size, 500) for k, p in zip(names, pct)]
    step, x = (x1 - x0 - sum(ws)) / max(1, len(ws) - 1), x0
    for i, (k, p, w, (_, _, c)) in enumerate(zip(names, pct, ws, items)):
        o.append(group("up", 0.7 + i * 0.15, f'<path fill="{c}" d="M{n(x)} 177h23v23h-23Z"/>' + text(k, x + 35.8, 162.5, size)
                       + text(f"{p}%", x + 48.6 + width(k, size), 162.5, size, SOFT, 500)))
        x += w + step
    return window("Language mastery", "share of code, public repos", 250, "".join(o),
                  "Share of code in public repositories: " + ", ".join(f"{k} {p}%" for k, p in zip(names, pct)))


RAMP = ("#14306a", "#1f5ca8", "#3a8fe0", "#7ccaf7", "#dcf5ff")


def contributions(days):
    """`days` maps each date shown to its count; the first date is a Sunday."""
    dates = sorted(days)
    first, busy = dates[0], sorted(v for v in days.values() if v)
    cuts = [busy[len(busy) * k // 4] for k in (1, 2, 3)] if busy else []
    level = lambda v: 1 + sum(v >= c for c in cuts) if v else 0
    best = max(dates, key=lambda d: (days[d], d)) if busy else None
    run = streak = 0
    for d in dates:
        run = run + 1 if days[d] else 0
        streak = max(streak, run)
    o, ring = [], ""
    for wd, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(text(name, 42.9, 150.2 + wd * 43.5, 29.44, SOFT, 500))
    for d in dates:
        w, wd = divmod((d - first).days, 7)
        x, y, delay = 117.7 + w * 43.27, 150.9 + wd * 43.5, 0.3 + w * 0.045 + wd * 0.02
        if d.day == 1:
            late = w >= WEEKS - 1
            o.append(text(f"{d:%b}", x + 37.5 if late else x, 99.7, 29.44, SOFT, 500, "end" if late else "start"))
        style = f"--d:{delay:.2f}s" if days[d] else f"animation-delay:{delay:.2f}s"
        o.append(f'<rect class="a {"live" if days[d] else "pop"}" style="{style}" x="{n(x)}" y="{n(y)}" width="37.5" height="37.8" fill="{RAMP[level(days[d])]}"/>')
        if d == best:
            ring = f'<rect class="a ring" x="{n(x - 2.2)}" y="{n(y - 2.2)}" width="42" height="42.3" fill="none" stroke="{ORANGE}" stroke-width="4.5"/>'
    o.append(ring)
    total, active = sum(days.values()), len(busy)
    stats = [(total, "total"), (active, "active day" if active == 1 else "active days"), (streak, "day streak" if streak == 1 else "days, longest streak")]
    if best:
        stats.append((days[best], f"best day, {best:%b} {best.day}"))
    ws = [width(str(v), 43.52) + 10.2 + width(s, 25.6) + (36 if i == 3 else 0) for i, (v, s) in enumerate(stats)]
    x, step = 42.9, (1194.2 - sum(ws)) / (len(ws) - 1)
    for i, ((v, s), w) in enumerate(zip(stats, ws)):
        q, body = x, ""
        if i == 3:
            body, q = f'<rect x="{n(x + 2.2)}" y="497" width="25.5" height="25.5" fill="none" stroke="{ORANGE}" stroke-width="4.5"/>', x + 36
        body += text(str(v), q, 480.4, 43.52) + text(s, q + width(str(v), 43.52) + 10.2, 498.4, 25.6, SOFT)
        o.append(group("up", 1.5 + i * 0.15, body))
        x += w + step
    return window("Contributions", f"last {WEEKS} weeks", 570, "".join(o),
                  f"Contribution calendar for the last {WEEKS} weeks: {total} contributions on {active} days, longest streak {streak} days")


# ---------- data

QUERY = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name languages(first:20){edges{size node{name}}}}}}}"""


def first_sunday(today):
    return today - dt.timedelta(days=(today.weekday() + 1) % 7 + 7 * (WEEKS - 1))


def parse(reply, today):
    if reply.get("errors") or not (reply.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub API error: {reply.get('errors') or reply}")
    user, start = reply["data"]["user"], first_sunday(today)
    seen = {dt.date.fromisoformat(d["date"]): d["contributionCount"]
            for w in user["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    days = {start + dt.timedelta(i): 0 for i in range((today - start).days + 1)}
    days.update({d: c for d, c in seen.items() if d in days})
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"].lower() != LOGIN:  # this repository only draws the profile
            for e in repo["languages"]["edges"]:
                sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    return days, sizes


def fetch(today):
    span = {"login": LOGIN, "from": f"{first_sunday(today)}T00:00:00Z", "to": f"{today}T23:59:59Z"}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": span}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": f"{LOGIN}-profile"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return parse(json.load(r), today)


def save(**images):
    OUT.mkdir(exist_ok=True)
    for name, content in images.items():
        (OUT / f"{name}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "static":
        save(banner=banner(), status=status())
    elif mode == "live":
        day_counts, code_sizes = fetch(dt.datetime.now(dt.timezone.utc).date())
        save(languages=languages(code_sizes))
        print(f"{sum(day_counts.values())} contributions in the last {WEEKS} weeks")
        if any(day_counts.values()):
            save(contributions=contributions(day_counts))
        else:  # a private profile can hide the counts from the API
            print("::warning::GitHub returned no contributions; keeping the current calendar.")
    else:
        raise SystemExit(__doc__)
