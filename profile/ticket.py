"""登机牌：通往博客，右侧是能扫的二维码。"""
from core import Doc, PLANE, n

INK, SUB, RED = "#23283a", "#6b6757", "#b8500f"


def build(cfg, narrow=False):
    import segno
    W, H = (640, 560) if narrow else (1200, 330)
    d = Doc(W, H, "登机牌：从 GitHub 前往 onism.cn", "点击或扫码前往个人博客 onism.cn")
    d.defs += ['<linearGradient id="tk" x2="0" y2="1"><stop stop-color="#fbf6ea"/><stop offset="1" stop-color="#efe5cf"/></linearGradient>']
    cut = 392 if narrow else 880
    if narrow:
        shape = f"M18 0H{W-18}a18 18 0 0 1 18 18V{cut-14}a14 14 0 0 0 0 28V{H-18}a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18V{cut+14}a14 14 0 0 0 0-28V18A18 18 0 0 1 18 0Z"
        bar = f"M18 0H{W-18}a18 18 0 0 1 18 18V70H0V18A18 18 0 0 1 18 0Z"
        perf = f"M26 {cut}H{W-26}"
    else:
        shape = f"M18 0H{cut-14}a14 14 0 0 0 28 0H{W-18}a18 18 0 0 1 18 18V{H-18}a18 18 0 0 1-18 18H{cut+14}a14 14 0 0 0-28 0H18a18 18 0 0 1-18-18V18A18 18 0 0 1 18 0Z"
        bar = f"M18 0H{cut-14}a14 14 0 0 0 28 0H{W-18}a18 18 0 0 1 18 18V66H0V18A18 18 0 0 1 18 0Z"
        perf = f"M{cut} 24V{H-24}"
    d.defs.append(f'<clipPath id="tc"><path d="{shape}"/></clipPath>')
    d.add('<g clip-path="url(#tc)">', f'<rect width="{W}" height="{H}" fill="url(#tk)"/><path d="{bar}" fill="{RED}"/>')
    d.add(f'<path d="{PLANE}" fill="#fff3dc" transform="translate(46 34) rotate(45) scale(.95)"/>', d.text("登机牌", 74, 43, 26, "cjk", "#fff3dc"),
          d.text("Boarding pass", 166, 42, 20, "bold", "#fff3dc"))
    if not narrow:
        d.add(d.text("扫码登机", cut + 40, 42, 22, "cjk", "#fff3dc"))
    a, b, y = "GITHUB", "ONISM.CN", 192 if narrow else 184
    size = 66 if narrow else 84
    xr = W - 36 if narrow else cut - 44
    d.add(d.text("出发地", 36, y - size * .95, 19, "cjk", SUB), d.text("目的地", xr, y - size * .95, 19, "cjk", SUB, "end"))
    d.add(d.text(a, 36, y, size, "flap", INK), d.text(b, xr, y, size, "flap", INK, "end"))
    x1, x2 = (228, 374) if narrow else (296, 540)
    ym = y - size * .34
    arc = f"M{x1} {ym:.0f}Q{(x1+x2)/2:.0f} {ym-(30 if narrow else 54):.0f} {x2} {ym:.0f}"
    d.add(f'<path d="{arc}" fill="none" stroke="{RED}" stroke-width="2.6" stroke-dasharray="1 8" stroke-linecap="round"/><circle cx="{x1}" cy="{ym:.0f}" r="5" fill="{INK}"/><circle cx="{x2}" cy="{ym:.0f}" r="5" fill="none" stroke="{INK}" stroke-width="2.6"/>')
    d.add(f'<g class="mo"><g><path d="{PLANE}" fill="{RED}" transform="rotate(90) scale(1.25)"/><animateMotion dur="5s" repeatCount="indefinite" rotate="auto" path="{arc}" calcMode="spline" keyPoints="0;1;1" keyTimes="0;.8;1" keySplines=".4 0 .4 1;0 0 1 1"/></g></g>')
    f = [("乘客", "你"), ("座位", "靠窗"), ("航程", "随笔与学习笔记")]
    yy = y + (56 if narrow else 48)
    xs = [36, 150, 290] if narrow else [36, 200, 380]
    for x, (k, v) in zip(xs, f):
        d.add(d.text(k, x, yy, 18 if narrow else 17, "cjk", SUB), d.text(v, x, yy + 36, 27 if narrow else 28, "cjk", INK))
    if narrow:
        d.add(d.text("点击这张登机牌即可起飞", 36, cut - 34, 21, "cjk", RED))
    else:
        d.add(d.text("点击这张登机牌即可起飞", 36, H - 24, 17, "cjk", RED))
    d.add(f'<path d="{perf}" stroke="{SUB}" stroke-opacity=".6" stroke-width="2.4" stroke-dasharray="2 9" stroke-linecap="round"/>')
    m = [list(r) for r in segno.make("https://onism.cn", error="m", micro=False).matrix]
    q = 132 if narrow else 196
    u = q / len(m)
    qx, qy = (W - 36 - q, cut + 18) if narrow else (cut + (W - cut - q) / 2, 66 + (H - 66 - q) / 2 + 2)
    path = "".join(f"M{n(qx+i*u)} {n(qy+j*u)}h{n(u+.05)}v{n(u+.05)}h{n(-u-.05)}z" for j, r in enumerate(m) for i, v in enumerate(r) if v)
    d.add(f'<path d="{path}" fill="{INK}"/>')
    if narrow:
        d.add(d.text("扫码登机", 36, cut + 72, 32, "cjk", INK), d.text("onism.cn", 36, cut + 110, 24, "bold", RED))
    d.add("</g>")
    return d
