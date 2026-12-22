"""塔台雷达：提交时刻热力图。角度是一天 24 小时，圆环是周一到周日，越亮提交越多。"""
import math, random
from core import Doc, PLANE, n, width

DAYS = "一二三四五六日"
STEPS = ["#12402f", "#17714b", "#23ab69", "#69e49a", "#dcffe2"]   # 单色相，亮度单调递增
INK, SUB, LINE = "#d7f5df", "#8fbfa2", "#3f8f68"
TURN = 8     # 扫描一圈的秒数


def pt(r, deg):
    t = math.radians(deg)
    return r * math.sin(t), -r * math.cos(t)


def sector(r0, r1, a0, a1):
    p = [pt(r1, a0), pt(r1, a1), pt(r0, a1), pt(r0, a0)]
    q = [f"{n(x)} {n(y)}" for x, y in p]
    return f"M{q[0]}A{n(r1)} {n(r1)} 0 0 1 {q[1]}L{q[2]}A{n(r0)} {n(r0)} 0 0 0 {q[3]}Z"


def level(c, m):
    return min(4, int(4.999 * math.sqrt(c / m)))


def facts(M):
    total = sum(map(sum, M)) or 1
    hours = [sum(M[d][h] for d in range(7)) for h in range(24)]
    days = [sum(r) for r in M]
    h, d = hours.index(max(hours)), days.index(max(days))
    night = sum(hours[18:]) / total
    return total, h, hours[h], d, days[d], night


def scope(d, M, cx, cy, r0, step, fs):
    m = max(map(max, M)) or 1
    R = r0 + 7 * step
    d.defs += [f'<radialGradient id="crt"><stop stop-color="#0d3325"/><stop offset=".7" stop-color="#08211a"/><stop offset="1" stop-color="#05140f"/></radialGradient>',
               '<linearGradient id="bz" x2="1" y2="1"><stop stop-color="#4a5450"/><stop offset=".45" stop-color="#1d2422"/><stop offset="1" stop-color="#0b0f0e"/></linearGradient>']
    d.add(f'<g transform="translate({cx} {cy})"><circle r="{R+fs*2.5:.0f}" fill="url(#bz)"/><circle r="{R+fs*2.5-5:.0f}" fill="#07110d"/><circle r="{R+7}" fill="url(#crt)"/>')
    ticks = "".join("M{} {}L{} {}".format(*(n(v) for v in (*pt(R + 7, a), *pt(R + (15 if a % 45 == 0 else 11), a)))) for a in range(0, 360, 5))
    d.add(f'<path d="{ticks}" stroke="{LINE}" stroke-width="1.4"/>')
    # 空格子只留底色，让有提交的时段浮出来
    pad = lambda r: math.degrees(1.1 / r)
    empty = "".join(sector(r0 + k * step + 1, r0 + (k + 1) * step - 1, h * 15 + pad(r0 + k * step), (h + 1) * 15 - pad(r0 + k * step))
                    for k in range(7) for h in range(24) if not M[k][h])
    d.add(f'<path d="{empty}" fill="#0d3023" fill-opacity=".75"/>')
    # 扫描扇面：SVG 没有锥形渐变，用渐隐的薄扇片拼出来
    fan = "".join(f'<path d="M0 0L{n(pt(R+6,-a-2.6)[0])} {n(pt(R+6,-a-2.6)[1])}A{R+6} {R+6} 0 0 1 {n(pt(R+6,-a)[0])} {n(pt(R+6,-a)[1])}Z" fill="#59f29a" fill-opacity="{.34*(1-a/75)**1.7:.3f}"/>' for a in [2.5 * i for i in range(30)])
    d.add(f'<g class="sw mo">{fan}<path d="M0 0V{-(R+6)}" stroke="#b9ffd0" stroke-width="2.2"/></g>')
    d.css.append(f".sw{{animation:sw {TURN}s linear infinite}}@keyframes sw{{to{{transform:rotate(360deg)}}}}"
                 f".ec{{animation:ec {TURN}s linear infinite both}}@keyframes ec{{0%{{opacity:1}}70%,99%{{opacity:.68}}to{{opacity:1}}}}"
                 f".fl{{animation:fl {TURN}s ease-out infinite both}}@keyframes fl{{0%{{opacity:.34}}14%,to{{opacity:0}}}}")
    # 同一小时的格子一起亮，扫描线经过时闪一下再衰减；色阶之间的相对关系不变
    for h in range(24):
        cells = [(M[k][h], sector(r0 + k * step + 1, r0 + (k + 1) * step - 1, h * 15 + pad(r0 + k * step), (h + 1) * 15 - pad(r0 + k * step))) for k in range(7) if M[k][h]]
        if cells:
            dl = (h + .5) / 24 * TURN - TURN
            d.add(f'<g class="ec" style="animation-delay:{dl:.2f}s">' + "".join(f'<path d="{p}" fill="{STEPS[level(c, m)]}"/>' for c, p in cells) + "</g>"
                  f'<path class="fl" opacity="0" style="animation-delay:{dl:.2f}s" d="{"".join(p for _, p in cells)}" fill="#eafff0"/>')
    d.add(f'<circle r="{r0-3}" fill="#07180f" stroke="{LINE}" stroke-opacity=".8" stroke-width="1.4"/>')
    d.add(f'<path d="{PLANE}" fill="#f7b462" transform="rotate(45) scale({r0/32:.2f})"/>')
    for a in range(0, 24, 3):
        x, y = pt(R + 7 + fs * 1.02, a * 15)
        d.add(d.text(str(a), x, y + fs * .36, fs, "bold", INK, "middle"))
    # 星期刻在 0 点方向的左侧，压一层暗底保证能读
    for k, c in enumerate(DAYS):
        y = -(r0 + (k + .5) * step)
        d.add(f'<rect x="{n(-step*.42)}" y="{n(y-step*.42)}" width="{n(step*.84)}" height="{n(step*.84)}" rx="3" fill="#07180f" fill-opacity=".86"/>',
              d.text(c, 0, y + step * .25, step * .68, "cjk", INK, "middle"))
    d.add("</g>")


def strip(d, x, y, w, h, code, big, unit, note, fs):
    """塔台用的进程单：一条一个结论"""
    d.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0c0f0e" stroke="#3c4642"/>'
          f'<rect x="{x+5}" y="{y+5}" width="{w-10}" height="{h-10}" rx="2" fill="#eef0dc"/>'
          f'<rect x="{x+5}" y="{y+5}" width="12" height="{h-10}" fill="#d9822b"/>')
    c = x + w * .30
    d.add(f'<path d="M{n(c)} {y+5}v{h-10}" stroke="#7d826c" stroke-width="1.2"/>', d.text(code, x + 32, y + h / 2 + fs * .36, fs, "cjk", "#4c5145"))
    base = y + h / 2 + h * .19
    d.add(d.text(big, c + 18, base, h * .54, "cjk" if ord(big[0]) > 255 else "flap", "#1d2420"))
    e = c + 18 + width(big, h * .54, "cjk" if ord(big[0]) > 255 else "flap") + 8
    d.add(d.text(unit, e, base, fs, "cjk", "#1d2420"), d.text(note, x + w - 20, base, fs * .9, "cjk", "#5b6052", "end"))


def build(live, narrow=False):
    M = live["rhythm"]
    total, h, hc, wd, dc, night = facts(M)
    W, H = (640, 1010) if narrow else (1200, 640)
    d = Doc(W, H, "塔台雷达：提交时刻热力图",
            f"公开仓库共 {total} 次提交。最忙的是 {h} 点，共 {hc} 次；最忙的一天是周{DAYS[wd]}，共 {dc} 次；18 点以后的提交占 {night:.0%}。")
    d.defs += [f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
               '<radialGradient id="rm" cx=".28" cy=".5" r=".9"><stop stop-color="#1a2b27"/><stop offset=".6" stop-color="#0d1615"/><stop offset="1" stop-color="#080d0d"/></radialGradient>']
    d.add('<g clip-path="url(#fr)">', f'<rect width="{W}" height="{H}" fill="url(#rm)"/>')
    L = [("最忙时段", str(h), "点", f"{hc} 次"), ("最忙一天", "周" + DAYS[wd], "", f"{dc} 次"), ("入夜之后", f"{night:.0%}"[:-1], "%", "18 点以后")]
    if narrow:
        d.add(d.text("塔台雷达", 34, 72, 40, "cjk", INK), d.text("我都在几点写代码", 34, 106, 21, "cjk", SUB))
        scope(d, M, 320, 404, 58, 27, 20)
        x, y, w, sh, gap, fs = 34, 720, 572, 66, 10, 21
        lx, ly = 34, 990
    else:
        scope(d, M, 330, 320, 64, 27, 18)
        d.add(d.text("塔台雷达", 672, 100, 38, "cjk", INK), d.text("我都在几点写代码", 672, 134, 19, "cjk", SUB))
        d.add(d.text("绕一圈是 24 小时，由内到外是周一到周日", 672, 178, 17, "cjk", SUB))
        x, y, w, sh, gap, fs = 672, 212, 480, 78, 14, 19
        lx, ly = 672, 560
    for i, (a, b, c, e) in enumerate(L):
        strip(d, x, y + i * (sh + gap), w, sh, a, b, c, e, fs)
    f2 = 19 if narrow else 16
    if narrow:
        ly = 972
    d.add(d.text("少", lx, ly, f2, "cjk", SUB))
    q = lx + f2 * 1.5
    for i, c in enumerate(STEPS):
        d.add(f'<rect x="{n(q+i*32)}" y="{ly-f2+2}" width="29" height="{f2}" rx="3" fill="{c}"/>')
    d.add(d.text("多", q + 5 * 32 + 6, ly, f2, "cjk", SUB))
    d.add(d.text(f"公开仓库 {total} 次提交，北京时间", W - (34 if narrow else 48), ly, f2, "cjk", SUB, "end"))
    d.add("</g>")
    return d
