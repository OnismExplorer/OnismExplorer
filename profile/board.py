"""出发航班表：每个仓库一行，单独成图，这样在 README 里每行都能点。"""
import random
from datetime import datetime, timezone
from core import Doc, PLANE, n, width

POOL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STAR = "M0-9L2.6-3 9-2.6 4.1 1.6 5.7 8 0 4.5-5.7 8-4.1 1.6-9-2.6-2.6-3Z"


def status(pushed, now=None):
    days = ((now or datetime.now(timezone.utc)) - datetime.fromisoformat(pushed.replace("Z", "+00:00"))).days
    if days <= 45:
        return "登机中", "#5fd68b", True
    if days <= 365:
        return "巡航中", "#f7b462", False
    return "已抵达", "#9aa3b5", False


def panel(d, W, H):
    d.defs.append('<linearGradient id="bd" x2="0" y2="1"><stop stop-color="#262932"/><stop offset=".07" stop-color="#17191f"/><stop offset="1" stop-color="#101216"/></linearGradient>')
    d.add(f'<rect x=".6" y=".6" width="{W-1.2}" height="{H-1.2}" rx="9" fill="url(#bd)" stroke="#3b3f49" stroke-width="1.2"/>')


def head(narrow=False):
    W, H = (640, 66) if narrow else (1200, 70)
    d = Doc(W, H, "出发航班：精选项目")
    panel(d, W, H)
    d.add(f'<rect x="24" y="{H/2-15}" width="30" height="30" rx="5" fill="#f7b462"/><path d="{PLANE}" fill="#14161b" transform="translate(39 {H/2}) rotate(45) scale(.78)"/>')
    y = H / 2 + 8
    if narrow:
        d.add(d.text("精选项目", 68, y, 24, "cjk", "#f7b462"), d.text("点击任意一行登机", W - 24, y - 1, 19, "cjk", "#a9adb8", "end"))
    else:
        d.add(d.text("最近更新", 68, y, 21, "cjk", "#f7b462"), d.text("目的地", 200, y, 21, "cjk", "#f7b462"),
              d.text("航线说明", 716, y, 21, "cjk", "#f7b462"), d.text("状态", 1064, y, 21, "cjk", "#f7b462"))
    return d


def row(i, item, info, narrow=False, now=None):
    rng = random.Random(item["repo"])
    zh, col, blink = status(info["pushed_at"], now)
    date = info["pushed_at"][2:4] + "." + info["pushed_at"][5:7]
    name = item["repo"].upper()
    W, H = (640, 158) if narrow else (1200, 92)
    d = Doc(W, H, f'{item["repo"]}：{item["desc"]}', f'{item["tech"]}，{zh}，{info["stars"]} 星')
    panel(d, W, H)
    dl = .25 + i * .16
    stars = info["stars"]
    if narrow:
        cw, ch, g = 31, 48, 3
        for c, x in enumerate(name.ljust(17)):
            d.add(d.flap_once(x, 24 + c * (cw + g) + cw / 2, 46, cw, ch, "#f6eddc", dl + c * .035, 2 + c % 3 if x != " " else 1, rng, POOL))
        d.add(d.text(item["desc"], 24, 105, 23, "cjk", "#e9e4d8"), d.text(item["tech"], 24, 135, 18, "sans", "#a9adb8"))
        lx, ly = W - 112, 128
        d.add(d.text(zh, W - 24, 136, 22, "cjk", col, "end"))
        if stars:
            t = str(stars)
            d.add(d.text(t, W - 24, 105, 20, "sans", "#e9e4d8", "end"),
                  f'<path d="{STAR}" fill="#f7b462" transform="translate({n(W-24-width(t,20)-14)} 98)"/>')
    else:
        cw, ch, g = 26, 46, 2.5
        for c, x in enumerate(date):
            d.add(d.flap_once(x, 24 + c * (cw + g) + cw / 2, H / 2, cw, ch, "#f7b462", dl + c * .04, 2, rng, "0123456789"))
        for c, x in enumerate(name.ljust(17)):
            d.add(d.flap_once(x, 200 + c * (cw + 2.8) + cw / 2, H / 2, cw, ch, "#f6eddc", dl + .1 + c * .035, 2 + c % 3 if x != " " else 1, rng, POOL))
        d.add(d.text(item["desc"], 716, 43, 19.5, "cjk", "#e9e4d8"), d.text(item["tech"], 716, 68, 15.5, "sans", "#a9adb8"))
        lx, ly = 1072, 37
        d.add(d.text(zh, 1088, 44, 20, "cjk", col))
        if stars:
            t = str(stars)
            d.add(f'<path d="{STAR}" fill="#f7b462" transform="translate(1072 62.5) scale(.76)"/>', d.text(t, 1088, 68, 16, "sans", "#e9e4d8"))
    cls = ' class="bl"' if blink else ""
    d.add(f'<circle{cls} cx="{lx}" cy="{ly}" r="5.5" fill="{col}"/>')
    if blink:
        d.css.append(".bl{animation:bl 1.6s ease-in-out infinite alternate}@keyframes bl{from{opacity:1}to{opacity:.25}}")
    return d
