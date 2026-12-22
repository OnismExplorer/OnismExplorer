"""护照内页：每项技术一枚入境章，日期是它第一次出现在公开仓库里的月份。"""
import json, math, random
from core import Doc, ROOT, n, width

ICONS = json.loads((ROOT / "data/icons.json").read_text())
INKS = ["#23407f", "#a62b35", "#1f6b52", "#5b3a86", "#8a4a12"]


def rosette(R, a, b, lobes):
    """扭索花纹：一条波浪闭合曲线旋转多次叠成"""
    pts = []
    for i in range(0, 361, 3):
        t = math.radians(i)
        r = R * (a + b * math.cos(lobes * t))
        pts.append(f"{r*math.cos(t):.0f} {r*math.sin(t):.0f}")
    return "M" + "L".join(pts) + "Z"


def shape(kind, r):
    """返回 (外框, 内框)"""
    if kind == 0:
        return f'<circle r="{r}"/>', f'<circle r="{r-6}"/>'
    if kind == 1:
        return f'<rect x="{-r*1.2:.0f}" y="{-r*.86:.0f}" width="{r*2.4:.0f}" height="{r*1.72:.0f}" rx="9"/>', f'<rect x="{-r*1.2+6:.0f}" y="{-r*.86+6:.0f}" width="{r*2.4-12:.0f}" height="{r*1.72-12:.0f}" rx="4"/>'
    if kind == 2:
        f = lambda q: "M" + "L".join(f"{q*math.cos(math.radians(a)):.1f} {q*math.sin(math.radians(a)):.1f}" for a in range(0, 360, 60)) + "Z"
        return f'<path d="{f(r*1.14)}"/>', f'<path d="{f(r*1.14-7)}"/>'
    if kind == 3:
        return f'<ellipse rx="{r*1.28:.0f}" ry="{r*.92:.0f}"/>', f'<ellipse rx="{r*1.28-6:.0f}" ry="{r*.92-6:.0f}"/>'
    f = lambda q: "M" + "L".join(f"{q*math.cos(math.radians(a)):.1f} {q*math.sin(math.radians(a)):.1f}" for a in [22.5 + 45 * i for i in range(8)]) + "Z"
    return f'<path d="{f(r*1.06)}"/>', f'<path d="{f(r*1.06-7)}"/>'


def build(cfg, narrow=False):
    items = cfg["passport"]
    W, H = (640, 1040) if narrow else (1200, 640)
    d = Doc(W, H, "护照内页：走过的技术国度", "、".join(f"{a} {c}" for a, _, c in items))
    rng = random.Random(5)
    d.defs += [f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
               '<linearGradient id="pg"><stop stop-color="#e9e6da"/><stop offset=".5" stop-color="#f2efe4"/><stop offset="1" stop-color="#e6ebe6"/></linearGradient>',
               '<linearGradient id="fold"><stop stop-color="#3a3526" stop-opacity="0"/><stop offset=".5" stop-color="#3a3526" stop-opacity=".34"/><stop offset="1" stop-color="#3a3526" stop-opacity="0"/></linearGradient>']
    d.add('<g clip-path="url(#fr)">', f'<rect width="{W}" height="{H}" fill="url(#pg)"/>')
    # 防伪底纹
    waves = []
    for y in range(-20, H + 30, 9):
        waves.append(f"M0 {y}" + "".join(f"q{W/16:.0f} {(-1)**i*13} {W/8:.0f} 0" for i in range(8)))
    d.add(f'<path d="{"".join(waves)}" fill="none" stroke="#7fa3a0" stroke-opacity=".26"/>')
    ros = [(320, 300, 250), (320, 780, 250)] if narrow else [(300, 330, 270), (900, 330, 270)]
    for i, (x, y, R) in enumerate(ros):
        col = ["#c08a5a", "#6f8fb8"][i]
        for j, (q, u, v, lo) in enumerate(((1, .8, .2, 6), (.62, .74, .26, 5), (.3, .7, .3, 4))):
            d.defs.append(f'<path id="ro{i}{j}" d="{rosette(R*q, u, v, lo)}"/>')
            cnt = 10
            d.add(f'<g transform="translate({x} {y})" fill="none" stroke="{col}" stroke-opacity=".3" stroke-width=".8">'
                  + "".join(f'<use href="#ro{i}{j}" transform="rotate({n(k*360/lo/cnt)})"/>' for k in range(cnt)) + "</g>")
    if not narrow:
        d.add(f'<rect x="{W/2-46}" width="92" height="{H}" fill="url(#fold)"/><path d="M{W/2} 0V{H}" stroke="#5b523a" stroke-opacity=".5" stroke-dasharray="7 6"/>')
    ink, sub = "#26304a", "#5c6172"
    p = 36 if narrow else 48
    d.add(d.text("入境记录", p, 74, 40 if narrow else 36, "cjk", ink),
          d.text("日期为首次用于公开仓库的月份", p, 108 if narrow else 104, 20 if narrow else 16.5, "cjk", sub))
    if not narrow:
        d.add(d.text("Visas", W - p, 74, 30, "bold", ink, "end"))
    cols = 3 if narrow else 5
    r = 66 if narrow else 63
    for i, (nm, ic, dt) in enumerate(items):
        c, rw = i % cols, i // cols
        if narrow:
            x, y = 118 + c * 202, 206 + rw * 172
        else:
            # 每页 2-3 枚，避开中缝
            xs = [118, 300, 482, 782, 1018][c] if rw != 1 else [194, 420, 718, 900, 1082][c]
            x, y = xs, 208 + rw * 158
        x += rng.uniform(-9, 9); y += rng.uniform(-8, 8)
        rot = rng.uniform(-13, 13)
        kind = (i * 2 + rw) % 5 if narrow else (i * 3 + rw) % 5
        col = INKS[(i * 2 + rw) % 5]
        o, inn = shape(kind, r)
        ns = 17 if len(nm) < 9 else 14.5
        if narrow: ns += 1.5
        body = (f'<g fill="none" stroke="{col}"><g stroke-width="3.6">{o}</g><g stroke-width="1.3">{inn}</g></g>'
                f'<path d="{ICONS[ic]}" fill="{col}" transform="translate(-14 -43) scale(1.17)"/>'
                + d.text(nm, 0, 8, ns, "bold", col, "middle") + d.text(dt, 0, 30, 16, "flap", col, "middle", 1.2))
        # 印泥没盖实的斑驳
        spots = [(rng.uniform(-r * 1.25, r * 1.25), rng.uniform(-r, r), rng.choice([0, 0, 1, 3])) for _ in range(64)]
        sp = "".join(f"M{a:.0f} {b:.0f}h{c}" for a, b, c in spots if not (-10 < b < 34 and abs(a) < 54))   # 不遮文字
        body += f'<path d="{sp}" stroke="#eeebdf" stroke-width="2" stroke-linecap="round" opacity=".85"/>'
        d.add(f'<g transform="translate({n(x)} {n(y)}) rotate({n(rot)})"><g class="sm" style="animation-delay:{.4+i*.17:.2f}s" opacity=".88">{body}</g></g>')
    d.css.append(".sm{animation:sm .34s cubic-bezier(.5,0,.9,.5) both}@keyframes sm{from{transform:scale(2.1);opacity:0}70%{transform:scale(.96);opacity:.95}to{transform:none;opacity:.88}}")
    d.add("</g>")
    return d
