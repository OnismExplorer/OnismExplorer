"""主视觉：站在出发信息牌前，看着转动的地球。"""
import json, math, random
from core import Doc, ROOT, n, PLANE

LAND = json.loads((ROOT / "data/land.json").read_text())
# 亮起灯火的城市（经纬度）
CITIES = [(-0.1, 51.5), (2.3, 48.9), (13.4, 52.5), (37.6, 55.8), (116.4, 39.9), (127, 37.6), (139.7, 35.7), (-74, 40.7),
          (-87.6, 41.9), (-122.4, 37.8), (-79.4, 43.7), (-123.1, 49.3), (-3.7, 40.4), (12.5, 41.9), (29, 41), (18, 59.3),
          (25, 60.2), (-21.9, 64.1), (-149.9, 61.2), (76.9, 43.2), (87.6, 43.8), (126.6, 45.8), (108.9, 34.3), (82.9, 55),
          (-6.3, 53.3), (21, 52.2), (30.5, 50.4), (-104.9, 39.7), (-73.6, 45.5), (131.9, 43.1), (44.8, 41.7), (69.2, 41.3)]
SPIN = 90


def globe(d, cx, cy, R, bottom, dot):
    d.defs += [
        f'<radialGradient id="sea" gradientUnits="userSpaceOnUse" cx="{cx+R*.45:.0f}" cy="{cy-R*.86:.0f}" r="{R*1.1:.0f}"><stop stop-color="#2b4f86"/><stop offset=".35" stop-color="#14294f"/><stop offset="1" stop-color="#070d1f"/></radialGradient>',
        f'<radialGradient id="air" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R*1.16:.0f}"><stop offset=".855" stop-color="#8ecbff" stop-opacity=".75"/><stop offset=".875" stop-color="#5b9cf0" stop-opacity=".34"/><stop offset=".93" stop-color="#3a66c4" stop-opacity=".1"/><stop offset="1" stop-color="#3a66c4" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="sun"><stop stop-color="#fff3d6"/><stop offset=".08" stop-color="#ffd694" stop-opacity=".95"/><stop offset=".25" stop-color="#ff9d5c" stop-opacity=".5"/><stop offset=".55" stop-color="#f2604f" stop-opacity=".18"/><stop offset="1" stop-color="#f2604f" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="{cx-R*.75:.0f}" x2="{cx+R*.8:.0f}"><stop stop-color="#7fc0ff" stop-opacity=".25"/><stop offset=".55" stop-color="#bfe1ff"/><stop offset=".8" stop-color="#ffe2b0"/><stop offset="1" stop-color="#ff9d5c" stop-opacity=".7"/></linearGradient>']
    sx, sy = cx + R * .60, cy - R * .80
    d.add(f'<g class="dawn"><ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="{R*.72:.0f}" ry="{R*.34:.0f}" fill="url(#sun)" transform="rotate(34 {sx:.0f} {sy:.0f})"/></g>')
    d.css.append(".dawn{animation:dawn 9s ease-in-out infinite alternate}@keyframes dawn{from{opacity:.72}to{opacity:1}}")
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R*1.16:.0f}" fill="url(#air)"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#sea)"/>')
    # 同一条经线上的点，x 都正比于 sin(经度)，所以整条经线只需一个 scaleX 动画；
    # 正弦缓动正好等于球面自转的投影。点用零长度圆头描边画，non-scaling-stroke 保证不被压扁
    g = [f'<g transform="translate({cx} {cy}) rotate(-14)">']
    ease = "animation-timing-function:cubic-bezier(.37,0,.63,1)"
    d.css.append(f".s{{animation:me {SPIN}s infinite;fill:none;stroke:#7fb2ee;stroke-opacity:.82;stroke-linecap:round;stroke-width:{dot}px;vector-effect:non-scaling-stroke}}"
                 f"@keyframes me{{0%{{transform:scaleX(-1);visibility:visible;{ease}}}50%{{transform:scaleX(1);visibility:visible}}50.01%,to{{transform:scaleX(-1);visibility:hidden}}}}")
    def phase(lo):
        lam = math.radians(lo - 20)
        return -(((lo + 180) / 360) % 1) * SPIN, math.sin(lam), "" if math.cos(lam) > 0 else ' visibility="hidden"'
    for lo, lats in LAND.items():
        dl, sx0, hid = phase(float(lo))
        pts = "".join(f"M{R*math.cos(math.radians(a)):.0f} {-R*math.sin(math.radians(a)):.0f}h.01" for a in lats)
        g.append(f'<path class="s" d="{pts}" transform="scale({sx0:.3f} 1)" style="animation-delay:{dl:.1f}s"{hid}/>')
    d.css.append(f".c{{animation:{SPIN}s infinite}}")     # 必须写在 .c0… 之前，否则简写会清掉 animation-name
    for i, (lo, la) in enumerate(CITIES):
        r, y = R * math.cos(math.radians(la)), -R * math.sin(math.radians(la))
        dl, sx0, hid = phase(lo)
        d.css.append(f".c{i}{{animation-name:c{i}}}@keyframes c{i}{{0%{{transform:translateX({-r:.0f}px);visibility:visible;{ease}}}50%{{transform:translateX({r:.0f}px);visibility:visible}}50.01%,to{{transform:translateX({-r:.0f}px);visibility:hidden}}}}")
        g.append(f'<g class="c c{i}" transform="translate({r*sx0:.0f} 0)" style="animation-delay:{dl:.1f}s"{hid}><use href="#ct" y="{y:.0f}"/></g>')
    d.defs += ['<radialGradient id="cg"><stop stop-color="#fff0cf"/><stop offset=".25" stop-color="#ffc56b"/><stop offset=".4" stop-color="#ff9f45" stop-opacity=".35"/><stop offset="1" stop-color="#ff9f45" stop-opacity="0"/></radialGradient>',
               f'<circle id="ct" r="{R*.034:.1f}" fill="url(#cg)"/>']
    g.append("</g>")
    d.add(*g)
    # 地平线附近罩一层大气，遮住球面边缘挤在一起的点
    d.defs.append(f'<radialGradient id="haze" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R}"><stop offset=".86" stop-color="#16305f" stop-opacity="0"/><stop offset=".965" stop-color="#234a8c" stop-opacity=".72"/><stop offset="1" stop-color="#5f9df0" stop-opacity=".95"/></radialGradient>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#haze)"/>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#rim)" stroke-width="2.2"/>')
    d.add(f'<rect x="0" y="{bottom-150}" width="{d.w}" height="150" fill="url(#fade)"/>')
    d.defs.append('<linearGradient id="fade" x2="0" y2="1"><stop stop-color="#060a16" stop-opacity="0"/><stop offset="1" stop-color="#060a16" stop-opacity=".88"/></linearGradient>')


def flights(d, cx, cy, R, narrow):
    paths = [(1.05, -48, 30, 15, 0), (1.095, 40, -36, 21, 5), (1.03, -20, 52, 18, 9)]
    for k, (f, a, b, dur, dl) in enumerate(paths):
        r = R * f
        p = lambda t: (cx + r * math.sin(math.radians(t)), cy - r * math.cos(math.radians(t)))
        (x1, y1), (x2, y2) = p(a), p(b)
        sw = 1 if b > a else 0
        path = f"M{x1:.0f} {y1:.0f}A{r:.0f} {r:.0f} 0 0 {sw} {x2:.0f} {y2:.0f}"
        L = r * math.radians(abs(b - a))
        d.add(f'<path d="{path}" fill="none" stroke="#bcd9ff" stroke-opacity=".22" stroke-width="1.2" stroke-dasharray="2 7"/>')
        d.add(f'<g class="mo"><path class="t{k}" d="{path}" fill="none" stroke="#ffe0ac" stroke-width="2" stroke-linecap="round" stroke-dasharray="{L*.16:.0f} {L*1.2:.0f}" stroke-dashoffset="{L*.17:.0f}"/>'
              f'<path d="{PLANE}" fill="#fff7e8" transform="scale(0)"><animateMotion dur="{dur}s" begin="{dl}s" repeatCount="indefinite" path="{path}" rotate="auto"/>'
              f'<animateTransform attributeName="transform" type="rotate" values="90" dur="{dur}s" begin="{dl}s" repeatCount="indefinite"/></path></g>')
        d.css.append(f".t{k}{{animation:t{k} {dur}s linear {dl}s infinite}}@keyframes t{k}{{from{{stroke-dashoffset:{L*.16:.0f}}}to{{stroke-dashoffset:{-L*.84:.0f}}}}}")


def big_board(d, cfg, rng, x, y, rows, cw, ch, gap, total):
    """rows: [(名字片段, 问候片段)]"""
    pool = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    out = []
    for ri, (a, b, x0) in enumerate(rows):
        for ci, (p, q) in enumerate(zip(a, b)):
            col = ci + ri * 3
            t = .25 + col * .07
            st = [(0, " ")]
            def roll(t, target, k):
                for _ in range(k):
                    st.append((t, rng.choice(pool))); t += .11
                st.append((t, target))
            roll(t, p, 3 + col % 3)
            home = len(st) - 1
            roll(13 + col * .06, q, 2)
            roll(18.6 + col * .05, " ", 1)
            out.append(d.flap_loop(st, home, x0 + ci * (cw + gap) + cw / 2, y + ri * (ch + 14) + ch / 2, cw, ch, "#f6eddc", total))
    return out


def ticker(d, msgs, cells, x, y, cw, ch, gap, total, rng):
    msgs = [m.ljust(cells) if cells > 12 else (" " * ((cells - len(m)) // 2) + m).ljust(cells) for m in msgs]
    slot = total / len(msgs)
    pool = "起飞降落云海星河山川昼夜南北东西"
    out = []
    for c in range(cells):
        st = [(0, msgs[0][c])]
        for k in range(1, len(msgs) + 1):
            t, new = k * slot - 1.6 + c * .05, msgs[k % len(msgs)][c]
            if new == st[-1][1]:
                continue
            st.append((t, rng.choice(pool))); st.append((t + .11, new))
        if st[-1][1] != st[0][1]:
            st.append((total - .3, st[0][1]))
        x0 = x + c * (cw + gap) + cw / 2
        out.append(d.flap_loop(st, 0, x0, y + ch / 2, cw, ch, "#f7b462", total) if len(st) > 1 else
                   f'<g transform="translate({n(x0)} {n(y+ch/2)})"><use href="#{d.flap_defs(st[0][1], cw, ch, "#f7b462")}t"/><use href="#{d.flap_defs(st[0][1], cw, ch, "#f7b462")}b"/>{d.hinge(cw)}</g>')
    return out


def build(cfg, narrow=False):
    rng = random.Random(7)
    h = cfg["hero"]
    W, H = (640, 720) if narrow else (1200, 640)
    d = Doc(W, H, "Onism Explorer", "出发信息牌翻出 ONISM EXPLORER，背后是缓缓转动的地球。")
    d.defs += [f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
               '<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#050817"/><stop offset=".45" stop-color="#0b1736"/><stop offset="1" stop-color="#1d3566"/></linearGradient>',
               '<linearGradient id="bd" x2="0" y2="1"><stop stop-color="#2b2e36"/><stop offset=".06" stop-color="#17191f"/><stop offset=".94" stop-color="#101216"/><stop offset="1" stop-color="#07080a"/></linearGradient>']
    d.add('<g clip-path="url(#fr)">', f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    for k in range(5):
        d.css.append(f".w{k}{{animation:tw {3+k*.9:.1f}s ease-in-out {-k*1.3:.1f}s infinite alternate}}")
        pts = "".join(f"M{rng.uniform(0,W):.0f} {rng.uniform(0,H*.62):.0f}h0" for _ in range(26 if not narrow else 16))
        d.add(f'<path class="w{k}" d="{pts}" stroke="#dfeaff" stroke-linecap="round" stroke-width="{1+k*.45:.1f}" opacity=".7"/>')
    d.css.append("@keyframes tw{from{opacity:.2}to{opacity:.95}}")
    if narrow:
        cx, cy, R = 320, 1010, 560
    else:
        cx, cy, R = 600, 1160, 800
    globe(d, cx, cy, R, H, 3.8 if narrow else 6.4)
    flights(d, cx, cy, R, narrow)
    total = 20
    name, hi = h["name"], h["greeting"]
    if narrow:
        a, b = name.split(" ", 1)
        c, e = (hi.split(" ", 1) + [""])[:2]
        cols = max(len(a), len(b)); cw, ch, gap = 60, 92, 6
        bw = cols * (cw + gap) - gap; x = (W - bw) / 2
        rows = [(a.ljust(cols), c.ljust(cols), x), (b.ljust(cols), e.ljust(cols), x)]
        bx, by, bbw, bbh = x - 26, 56, bw + 52, 370
        fy = by + 58; ty = fy + 2 * ch + 14 + 24; tw, th, tg, cells = 38, 50, 5, 12
    else:
        cols = max(len(name), len(hi)); cw, ch, gap = 68, 112, 6
        bw = cols * (cw + gap) - gap; x = (W - bw) / 2
        rows = [(name.ljust(cols), hi.ljust(cols), x)]
        bx, by, bbw, bbh = x - 32, 54, bw + 64, 290
        fy = by + 62; ty = fy + ch + 26; tw, th, tg, cells = 44, 58, 5, 16
    for rx in (bx + bbw * .16, bx + bbw * .84):
        d.add(f'<rect x="{rx-4:.0f}" y="0" width="8" height="{by+4}" fill="#1b1d23"/><rect x="{rx-4:.0f}" y="0" width="2" height="{by+4}" fill="#4a4e59"/>')
    d.add(f'<rect x="{bx-3:.0f}" y="{by+8}" width="{bbw+6:.0f}" height="{bbh+4}" rx="14" fill="#02040a" opacity=".45"/>'
          f'<rect x="{bx:.0f}" y="{by}" width="{bbw:.0f}" height="{bbh}" rx="12" fill="url(#bd)" stroke="#3b3f49" stroke-width="1.2"/>')
    # 牌头
    d.add(f'<rect x="{x:.0f}" y="{by+18}" width="28" height="28" rx="5" fill="#f7b462"/><path d="{PLANE}" fill="#14161b" transform="translate({x+14:.0f} {by+32}) rotate(45) scale(.72)"/>')
    d.add(d.text("出发", x + 40, by + 40, 22, "cjk", "#f7b462"), d.text("Departures", x + 94, by + 39.5, 20, "bold", "#f7b462"))
    d.add(d.text("GitHub", x + bw, by + 39.5, 18, "sans", "#a9adb8", "end"))
    d.add(*big_board(d, cfg, rng, x, fy, rows, cw, ch, gap, total))
    tot = cells * (tw + tg) - tg
    if narrow:
        d.add(*ticker(d, h["ticker"], cells, (W - tot) / 2, ty, tw, th, tg, 24, rng))
    else:
        d.add(d.text("下一站", x, ty + 25, 22, "cjk", "#e9e4d8"), d.text("Next destination", x, ty + 49, 15, "sans", "#a9adb8"))
        d.add(*ticker(d, h["ticker"], cells, x + bw - tot, ty, tw, th, tg, 24, rng))
    d.add("</g>")
    return d
