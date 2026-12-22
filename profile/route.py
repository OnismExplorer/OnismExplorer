"""航线图：三条技术线，从后端出发，最后汇入同一座航站楼。画成机上杂志里的纸质航图。"""
import math, random
from core import Doc, PLANE, n, width

PAPER, INK, SUB = "#f1e8d5", "#23283a", "#6a6552"
BE, AI, FE = "#b8500f", "#00897a", "#4450c8"


def paper(d, W, H, seed=3):
    rng = random.Random(seed)
    d.defs += [f'<clipPath id="fr"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
               f'<radialGradient id="pp" cx=".5" cy=".42" r=".8"><stop stop-color="#f8f1e2"/><stop offset=".7" stop-color="{PAPER}"/><stop offset="1" stop-color="#dfd2b6"/></radialGradient>']
    d.add('<g clip-path="url(#fr)">', f'<rect width="{W}" height="{H}" fill="url(#pp)"/>')
    # 圆锥投影的经纬网
    ox, oy, big = W * .5, -H * .9 if W > 700 else -H * .55, []
    for k in range(4, 40):
        r = k * 62
        big.append(f"M{ox-r:.0f} {oy:.0f}A{r} {r} 0 0 0 {ox+r:.0f} {oy:.0f}")
    for k in range(-14, 15):
        t = math.radians(k * 6)
        big.append(f"M{ox:.0f} {oy:.0f}l{2600*math.sin(t):.0f} {2600*math.cos(t):.0f}")
    d.add(f'<path d="{"".join(big)}" fill="none" stroke="#a8925f" stroke-opacity=".28"/>')
    d.add(f'<rect x="13" y="13" width="{W-26}" height="{H-26}" rx="9" fill="none" stroke="#8d7a4e" stroke-opacity=".55"/>')


def compass(d, x, y, r):
    t = "".join(f'<path d="M0 {-r}V{-r+(9 if a%45 else 15)}" transform="rotate({a})"/>' for a in range(0, 360, 15))
    d.add(f'<g transform="translate({x} {y})" stroke="{SUB}" fill="none" opacity=".75"><circle r="{r}"/>{t}<g class="cp">'
          f'<path d="M0 {-r*.72:.0f}L7 0H-7Z" fill="{BE}" stroke="none"/><path d="M0 {r*.72:.0f}L7 0H-7Z" fill="{SUB}" stroke="none"/></g></g>')
    d.css.append(".cp{animation:cp 7s ease-in-out infinite alternate}@keyframes cp{from{transform:rotate(-9deg)}50%{transform:rotate(14deg)}to{transform:rotate(2deg)}}")


def line(d, k, path, col, length, dur):
    d.add(f'<path d="{path}" fill="none" stroke="{PAPER}" stroke-width="17" stroke-linejoin="round"/>'
          f'<path class="ln l{k}" pathLength="1000" d="{path}" fill="none" stroke="{col}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>')
    if k == 0:
        d.css.append(".ln{stroke-dasharray:1000;animation:ln 3.2s cubic-bezier(.45,0,.2,1) both}@keyframes ln{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}")
    d.css.append(f".l{k}{{animation-delay:{k*.35:.2f}s}}")


def plane_on(d, path, dur, begin):
    d.add(f'<g class="mo"><g opacity="0"><set attributeName="opacity" to="1" begin="{begin}s"/><path d="{PLANE}" fill="{INK}" stroke="{PAPER}" stroke-width="2.4" paint-order="stroke" transform="rotate(90)"/>'
          f'<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" rotate="auto" path="{path}" calcMode="spline" keyPoints="0;1" keyTimes="0;1" keySplines=".35 0 .65 1"/></g></g>')


def station(x, y, col, x2=None, y2=None):
    if x2 is None:
        return f'<circle cx="{x}" cy="{y}" r="9.5" fill="#fffaf0" stroke="{INK}" stroke-width="4"/>'
    return (f'<path d="M{x} {y}L{x2} {y2}" stroke="{INK}" stroke-width="23" stroke-linecap="round"/>'
            f'<path d="M{x} {y}L{x2} {y2}" stroke="#fffaf0" stroke-width="15" stroke-linecap="round"/>')


def build(cfg, narrow=False):
    return tall() if narrow else wide()


def legend(d, items, y, x, step, size):
    for i, (nm, col) in enumerate(items):
        xx = x + i * step
        d.add(f'<path d="M{xx} {y-6}h26" stroke="{col}" stroke-width="8" stroke-linecap="round"/>', d.text(nm, xx + 40, y, size, "cjk", INK))


LEG = [("后端线", BE), ("AI 线", AI), ("前端线", FE)]


def wide():
    W, H = 1200, 560
    d = Doc(W, H, "航线图：从 Java 后端到 AI 全栈", "三条技术线：后端线自 2023 年 10 月 CarRental 起，AI 线自 2024 年 3 月 chatgpt-api 起，前端线自 2025 年 6 月 blog-react 起，2026 年 12 月汇入 zhilecto。")
    paper(d, W, H)
    d.add(d.text("航线图", 48, 74, 38, "cjk", INK), d.text("按首次提交的先后排列，间距不代表时长", 184, 72, 17, "cjk", SUB))
    legend(d, LEG, 71, 800, 122, 18)
    yA, yB, yF, xe, ye = 210, 320, 430, 1034, 320
    pB = f"M70 {yB}H{xe}"
    pA = f"M250 {yB}L360 {yA}H{xe-110}L{xe} {yB}"
    pF = f"M660 {yB}L770 {yF}H{xe-110}L{xe} {yB}"
    line(d, 0, pB, BE, 0, 0); line(d, 1, pA, AI, 0, 0); line(d, 2, pF, FE, 0, 0)
    for p, du, b in ((pB, 13, 3.4), (pA, 15, 5), (pF, 12, 7.5)):
        plane_on(d, p, du, b)
    # (x, y, 名称, 日期, 标签方向)
    S = [(84, yB, "CarRental", "2023.10", 1, None), (195, yB, "ORMFramework", "2024.01", -1, None),
         (380, yA, "chatgpt-api", "2024.03", -1, None), (502, yA, "chatglm-sdk", "2024.03", -1, None),
         (306, yB, "template", "2024.03", 1, None), (412, yB, "orientation", "2024.03", 1, None), (530, yB, "datasource-router", "2024.09", -1, None),
         (644, yA, "mcp-demo", "2025.03", -1, (644, yB)), (790, yF, "blog-react", "2025.06", 1, None), (908, yF, "drag-builder", "2026.01", 1, (908, yB))]
    for i, (x, y, nm, dt, up, link) in enumerate(S):
        g = station(x, y, INK, *(link or ()))
        if up < 0:
            a, b = y - 44, y - 24
        else:
            a, b = y + 38, y + 58
        anc = "middle"
        if x < 100:
            anc, x = "start", x - 14
        g += d.text(nm, x, a, 17, "bold", INK, anc) + d.text(dt, x, b, 14.5, "sans", SUB, anc)
        d.add(f'<g class="st" style="animation-delay:{.5+(S[i][0]/xe)*2.6:.2f}s">{g}</g>')
    d.css.append(".st{animation:st .5s ease-out both}@keyframes st{from{opacity:0}to{opacity:1}}")
    # 终点
    d.add(f'<g class="st" style="animation-delay:3.2s"><circle class="pu" cx="{xe}" cy="{ye}" r="34" fill="none" stroke="{INK}" stroke-width="2"/>'
          f'<circle cx="{xe}" cy="{ye}" r="31" fill="#fffaf0" stroke="{INK}" stroke-width="5"/><path d="{PLANE}" fill="{BE}" transform="translate({xe} {ye}) rotate(45) scale(1.15)"/>'
          + d.text("zhilecto", xe + 46, ye + 3, 23, "bold", INK) + d.text("2026.12", xe + 46, ye + 26, 15.5, "sans", SUB) + "</g>")
    d.css.append(f".pu{{transform-origin:{xe}px {ye}px;animation:pu 2.6s ease-out infinite}}@keyframes pu{{from{{transform:scale(1);opacity:.7}}to{{transform:scale(1.9);opacity:0}}}}")
    compass(d, 118, 466, 44)
    d.add("</g>")
    return d


def tall():
    W, H = 640, 1050
    d = Doc(W, H, "航线图：从 Java 后端到 AI 全栈", "后端线、AI 线、前端线，2026 年 12 月汇入 zhilecto。")
    paper(d, W, H)
    d.add(d.text("航线图", 36, 72, 40, "cjk", INK), d.text("按首次提交排列", W - 36, 70, 20, "cjk", SUB, "end"))
    legend(d, LEG, 122, 40, 180, 23)
    xA, xB, xF, ye = 200, 320, 440, 950
    pB = f"M{xB} 190V{ye}"
    pA = f"M{xB} 300L{xA} 400V840L{xB} {ye}"
    pF = f"M{xB} 620L{xF} 720V840L{xB} {ye}"
    line(d, 0, pB, BE, 0, 0); line(d, 1, pA, AI, 0, 0); line(d, 2, pF, FE, 0, 0)
    for p, du, b in ((pB, 13, 3.4), (pA, 15, 5), (pF, 12, 7.5)):
        plane_on(d, p, du, b)
    S = [(xB, 194, "CarRental", "2023.10", 1, None), (xB, 272, "ORMFramework", "2024.01", 1, None),
         (xA, 420, "chatgpt-api", "2024.03", -1, None), (xA, 494, "chatglm-sdk", "2024.03", -1, None),
         (xB, 362, "template", "2024.03", 1, None), (xB, 438, "orientation", "2024.03", 1, None), (xB, 514, "datasource-router", "2024.09", 1, None),
         (xA, 590, "mcp-demo", "2025.03", -1, (xB, 590)), (xF, 746, "blog-react", "2025.06", 1, None), (xF, 822, "drag-builder", "2026.01", 1, (xB, 822))]
    for x, y, nm, dt, side, link in S:
        g = station(x, y, INK, *(link or ()))
        a = "start" if side > 0 else "end"
        g += d.text(nm, x + side * 26, y + 2, 21, "bold", INK, a) + d.text(dt, x + side * 26, y + 25, 18, "sans", SUB, a)
        d.add(f'<g class="st" style="animation-delay:{.5+y/ye*2.4:.2f}s">{g}</g>')
    d.css.append(".st{animation:st .5s ease-out both}@keyframes st{from{opacity:0}to{opacity:1}}")
    d.add(f'<g class="st" style="animation-delay:3.2s"><circle class="pu" cx="{xB}" cy="{ye}" r="34" fill="none" stroke="{INK}" stroke-width="2"/>'
          f'<circle cx="{xB}" cy="{ye}" r="31" fill="#fffaf0" stroke="{INK}" stroke-width="5"/><path d="{PLANE}" fill="{BE}" transform="translate({xB} {ye}) rotate(45) scale(1.15)"/>'
          + d.text("zhilecto", xB + 52, ye + 4, 28, "bold", INK) + d.text("2026.12", xB + 52, ye + 31, 19, "sans", SUB) + "</g>")
    d.css.append(f".pu{{transform-origin:{xB}px {ye}px;animation:pu 2.6s ease-out infinite}}@keyframes pu{{from{{transform:scale(1);opacity:.7}}to{{transform:scale(1.9);opacity:0}}}}")
    compass(d, 98, 940, 48)
    d.add("</g>")
    return d
