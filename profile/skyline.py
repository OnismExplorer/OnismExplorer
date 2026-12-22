"""夜航俯瞰：把近一年的贡献日历画成一座城，一天一栋楼，楼越高当天贡献越多。"""
import math, random
from datetime import date
from core import Doc, PLANE, n

TOP = ["#1b2747", "#2b4a86", "#3a68b8", "#5790e0", "#8dbcf7"]
FRONT = ["#111a33", "#1b3059", "#254680", "#3761a8", "#5784c9"]
SIDE = ["#0c1327", "#13213f", "#1a315c", "#27477d", "#3d6199"]


def stats(days):
    total = sum(c for _, c in days)
    best = max(days, key=lambda x: x[1])
    cur = run = 0
    for _, c in days:
        cur = cur + 1 if c else 0
        run = max(run, cur)
    return total, best, run, sum(1 for _, c in days if c)


def build(live, narrow=False):
    days = [(d["date"], d["count"]) for d in live["contributions"]["days"]]
    total, best, run, active = stats(days)
    W, H = (640, 640) if narrow else (1200, 560)
    d = Doc(W, H, "近一年的贡献，画成一座夜城", f"近一年共 {total} 次贡献，活跃 {active} 天，最长连续 {run} 天，最忙的一天是 {best[0]}，共 {best[1]} 次。")
    rng = random.Random(11)
    weeks, wk = [], []
    for ds, c in days:
        wd = (date.fromisoformat(ds).weekday() + 1) % 7
        if wd == 0 and wk:
            weeks.append(wk); wk = []
        wk.append((wd, ds, c))
    weeks.append(wk)
    weeks = weeks[-26:] if narrow else weeks[-53:]
    hz = 452 if narrow else 412
    d.defs += [f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
               '<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#070a1a"/><stop offset=".5" stop-color="#141a3d"/><stop offset=".78" stop-color="#3b2d5c"/><stop offset="1" stop-color="#8a4a5c"/></linearGradient>',
               '<linearGradient id="sea" x2="0" y2="1"><stop stop-color="#1c1b3a"/><stop offset="1" stop-color="#070a18"/></linearGradient>',
               '<radialGradient id="mo"><stop stop-color="#fff6e0"/><stop offset=".3" stop-color="#ffe9bd" stop-opacity=".28"/><stop offset="1" stop-color="#ffe9bd" stop-opacity="0"/></radialGradient>',
               '<linearGradient id="fd" x2="0" y2="1"><stop stop-color="#0a0e20" stop-opacity=".25"/><stop offset=".85" stop-color="#070a18"/></linearGradient>']
    d.add('<g clip-path="url(#fr)">', f'<rect width="{W}" height="{hz}" fill="url(#sky)"/>')
    for k in range(3):
        pts = "".join(f"M{rng.uniform(0,W):.0f} {rng.uniform(0,hz*.55):.0f}h0" for _ in range(34 if not narrow else 20))
        d.add(f'<path class="w{k}" d="{pts}" stroke="#e8edff" stroke-linecap="round" stroke-width="{1.1+k*.5:.1f}" opacity=".7"/>')
        d.css.append(f".w{k}{{animation:tw {3+k}s ease-in-out {-k*1.4:.1f}s infinite alternate}}")
    d.css.append("@keyframes tw{from{opacity:.2}to{opacity:.9}}")
    mx, my = (548, 178) if narrow else (1010, 150)
    d.add(f'<circle cx="{mx}" cy="{my}" r="92" fill="url(#mo)"/><circle cx="{mx}" cy="{my}" r="24" fill="#fff3d8"/>')
    # 远山
    for k, (base, amp, col) in enumerate(((96, 34, "#3a2f5e"), (58, 26, "#241f49"))):
        pts = [f"{x} {hz-base-amp*(math.sin(x*.009+k*2)+.55*math.sin(x*.023+k)+.25*math.sin(x*.061+k*4)):.0f}" for x in range(0, W + 20, 20)]
        d.add(f'<path d="M0 {hz}L{"L".join(pts)}V{hz}Z" fill="{col}"/>')
    # 城市
    m = max(c for w in weeks for _, _, c in w) or 1
    cw = (W - (56 if narrow else 96)) / (len(weeks) + 1.9)
    bw, dx, dy = cw * .78, cw * .27, 5.4
    x0, maxh = (W - cw * (len(weeks) + 1.75)) / 2, (190 if narrow else 188)
    def lvl(c):
        return 0 if c == 0 else min(4, 1 + int(3.999 * math.sqrt(c / m)))
    city = []
    for row in range(6, -1, -1):          # 周日在最远处，先画远的
        wd = 6 - row
        for wi, w in enumerate(weeks):
            hit = [(c, ds) for a, ds, c in w if a == wd]
            if not hit:
                continue
            c, ds = hit[0]
            rng.seed(ds)          # 同一天的窗户固定，每日更新的 diff 就很小
            x, y = x0 + wi * cw + row * dx, hz - 6 - row * dy
            hh = 2 if c == 0 else 12 + (maxh - 12) * math.sqrt(c / m)
            l = lvl(c)
            sx, sy = bw * .26, 4.2
            g = (f'<path d="M{n(x)} {n(y)}v{n(-hh)}h{n(bw)}v{n(hh)}z" fill="{FRONT[l]}"/>'
                 f'<path d="M{n(x+bw)} {n(y)}v{n(-hh)}l{n(sx)} {n(-sy)}v{n(hh)}z" fill="{SIDE[l]}"/>'
                 f'<path d="M{n(x)} {n(y-hh)}l{n(sx)} {n(-sy)}h{n(bw)}l{n(-sx)} {n(sy)}z" fill="{TOP[l]}"/>')
            if c == 0 and rng.random() < .42:      # 空地上只有街灯，不算楼
                lamp = f' class="w{rng.randrange(3)}"' if rng.random() < .2 else ""
                g += f'<circle{lamp} cx="{n(x+bw*rng.uniform(.3,.95))}" cy="{n(y-4)}" r="1.35" fill="#ffc774" opacity=".8"/>'
            if hh > 16:
                win, tw_ = [], []
                cols = 3
                for r in range(int((hh - 7) // 6.4)):
                    for q in range(cols):
                        v = rng.random()
                        if v < .62:
                            (tw_ if v < .035 else win).append(f"M{n(x+bw*(.16+q*.27))} {n(y-hh+5.5+r*6.4)}h{n(bw*.15)}")
                g += f'<path d="{"".join(win)}" stroke="#ffcf7d" stroke-width="2.7" opacity=".9"/>'
                if tw_:
                    g += f'<path class="w{rng.randrange(3)}" d="{"".join(tw_)}" stroke="#fff1cf" stroke-width="2.7"/>'
                if hh > maxh * .8:
                    ax = x + bw / 2 + sx / 2
                    g += f'<path d="M{n(ax)} {n(y-hh-2)}v-15" stroke="#8dbcf7" stroke-width="1.4"/><circle class="be" cx="{n(ax)}" cy="{n(y-hh-18)}" r="2.4" fill="#ff5d4f"/>'
                city.append(f'<g class="gr" style="animation-delay:{.2+wi*(.05 if narrow else .026)+row*.03:.2f}s;transform-origin:0 {n(y)}px">{g}</g>')
            else:
                city.append(g)
    d.css.append(".gr{animation:gr .9s cubic-bezier(.2,.9,.25,1.06) both}@keyframes gr{from{transform:scaleY(0)}to{transform:none}}"
                 ".be{animation:be 1.3s steps(2,jump-none) infinite}@keyframes be{from{opacity:1}to{opacity:.15}}")
    d.add(f'<rect y="{hz}" width="{W}" height="{H-hz}" fill="url(#sea)"/>')
    d.defs.append(f'<g id="city">{"".join(city)}</g>')
    d.add(f'<g transform="matrix(1 0 0 -.62 0 {n(hz*1.62)})" opacity=".5"><use href="#city"/></g><rect y="{hz}" width="{W}" height="{H-hz}" fill="url(#fd)"/><use href="#city"/>')
    # 水面波光
    rng.seed(11)
    for k in range(4):
        rip = "".join(f"M{rng.uniform(20,W-60):.0f} {hz+8+rng.uniform(0,H-hz-40):.0f}h{rng.uniform(14,46):.0f}" for _ in range(9))
        d.add(f'<path class="rp" style="animation-delay:{-k*1.7:.1f}s" d="{rip}" stroke="#ffcf9a" stroke-opacity=".2" stroke-width="1.4" stroke-linecap="round"/>')
    d.css.append(".rp{animation:rp 6s ease-in-out infinite alternate}@keyframes rp{from{transform:translateX(-14px)}to{transform:translateX(14px)}}")
    # 月份
    seen, lastx = None, -99
    fs = 19 if narrow else 15.5
    for wi, w in enumerate(weeks):
        mo = w[0][1][5:7]
        x = x0 + wi * cw
        if mo != seen:
            if (seen is not None or w[0][1][8:] <= "07") and x - lastx > fs * 2.6:
                d.add(d.text(f"{int(mo)}月", x, hz + (30 if narrow else 27), fs, "cjk", "#c9cde6")); lastx = x
            seen = mo
    # 文案
    p = 34 if narrow else 48
    d.add(d.text("夜航俯瞰", p, 72 if narrow else 74, 40 if narrow else 38, "cjk", "#fff3dc"))
    d.add(d.text("城市是近半年，数字是近一年" if narrow else "一天一栋楼，楼越高当天贡献越多", p, 106 if narrow else 105, 20 if narrow else 17, "cjk", "#c3c8e4"))
    facts = [(str(total), "次贡献"), (str(active), "天有灯火"), (str(run), "天最长连续"), (str(best[1]), "次，单日最多")]
    if narrow:
        for i, (a, b) in enumerate(facts):
            x, y = p + (i % 2) * 292, H - 78 + (i // 2) * 46
            d.add(d.text(a, x, y, 34, "flap", "#ffcf7d"), d.text(b, x + 74, y - 2, 20, "cjk", "#dfe2f3"))
    else:
        from core import width
        x = p
        for a, b in facts:
            d.add(d.text(a, x, H - 42, 42, "flap", "#ffcf7d")); x += width(a, 42, "flap") + 10
            d.add(d.text(b, x, H - 44, 18, "cjk", "#dfe2f3")); x += width(b, 18, "cjk") + 46
        d.add(d.text(f"{days[0][0].replace('-','.')} 至 {days[-1][0].replace('-','.')}", W - p, H - 44, 16, "sans", "#a9aecb", "end"))
    fy = 150 if narrow else 172
    path = f"M-60 {fy+34}C{W*.3:.0f} {fy-34} {W*.65:.0f} {fy-46} {W+80} {fy+8}"
    d.add(f'<g class="mo"><g opacity="0"><set attributeName="opacity" to="1" begin="2s"/><g transform="rotate(90)"><path d="{PLANE}" fill="#e9ecff"/><circle class="be" cx="15" cy="5" r="2" fill="#ff5d4f"/><circle class="be" cx="-15" cy="5" r="2" fill="#5fd68b"/></g>'
          f'<animateMotion dur="26s" begin="2s" repeatCount="indefinite" rotate="auto" path="{path}"/></g></g>')
    d.add("</g>")
    return d
