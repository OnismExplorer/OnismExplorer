"""绘图核心：文字转矢量轮廓、SVG 文档、翻牌（split-flap）机构。

README 里的 SVG 以 <img> 方式加载，不能引用外部字体，所以所有文字都转成路径，
在任何系统上看到的效果都一致。
"""
import random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
FILES = {"flap": "barlow-condensed-600", "sans": "b612-400", "bold": "b612-700", "cjk": "noto-sans-sc-500"}
_fonts = {}


def n(v):
    """紧凑的数字格式"""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Font:
    def __init__(self, key):
        self.key = key
        f = TTFont(ROOT / "fonts" / f"{FILES[key]}.woff2")
        self.cmap, self.gs, self.hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
        self.upm = f["head"].unitsPerEm

    def outline(self, ch):
        pen = SVGPathPen(self.gs, ntos=lambda v: str(round(v)))
        self.gs[self.cmap[ord(ch)]].draw(pen)
        return pen.getCommands()

    def adv(self, ch):
        return self.hmtx[self.cmap[ord(ch)]][0] / self.upm

    def capheight(self, ch="H"):
        b = BoundsPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(b)
        return b.bounds[3] / self.upm


def font(key):
    if key not in _fonts:
        _fonts[key] = Font(key)
    return _fonts[key]


def pick(key, ch):
    """当前字体没有这个字时，在中文与西文字体之间互相回退"""
    for k in (key, "sans", "cjk"):
        if ord(ch) in font(k).cmap:
            return font(k)
    raise ValueError(f"字体里没有字符 {ch!r}，请在 config.json 里换一个字")


def width(s, size, key="sans", track=0):
    return sum(pick(key, c).adv(c) * size + track for c in s) - (track if s else 0)


class Doc:
    def __init__(self, w, h, title, desc=""):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.defs, self.css, self.body, self._glyphs, self._flaps = [], [], [], {}, {}

    def add(self, *s):
        self.body.extend(s)

    def glyph(self, f, ch):
        k = (f.key, ch)
        if k not in self._glyphs:
            self._glyphs[k] = f"g{len(self._glyphs)}"
            self.defs.append(f'<path id="{self._glyphs[k]}" d="{f.outline(ch)}"/>')
        return self._glyphs[k]

    def text(self, s, x, y, size, key="sans", fill="#fff", anchor="start", track=0, extra=""):
        """返回文字的 SVG 片段；y 是基线"""
        w = width(s, size, key, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        out = [f'<g fill="{fill}" {extra}>']
        for ch in s:
            f = pick(key, ch)
            if ch != " ":
                k = size / f.upm
                out.append(f'<use href="#{self.glyph(f, ch)}" transform="matrix({k:.4f} 0 0 {-k:.4f} {n(x)} {n(y)})"/>')
            x += f.adv(ch) * size + track
        return "".join(out) + "</g>"

    # ---------- 翻牌 ----------
    def flap_defs(self, ch, w, h, ink):
        """一张字牌的上半与下半，铰链在 y=0"""
        k = (ch, w, h, ink)
        if k in self._flaps:
            return self._flaps[k]
        i = f"f{len(self._flaps)}"
        self._flaps[k] = i
        tag = f"{n(w)}x{n(h)}".replace(".", "_")
        if not any(f'id="ct{tag}"' in d for d in self.defs):
            r = n(max(2, w * .07))
            self.defs += [
                f'<clipPath id="ct{tag}"><rect x="{n(-w/2)}" y="{n(-h/2)}" width="{n(w)}" height="{n(h/2-.8)}"/></clipPath>',
                f'<clipPath id="cb{tag}"><rect x="{n(-w/2)}" y=".8" width="{n(w)}" height="{n(h/2-.8)}"/></clipPath>',
                f'<rect id="kt{tag}" x="{n(-w/2)}" y="{n(-h/2)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="url(#ft)"/>',
                f'<rect id="kb{tag}" x="{n(-w/2)}" y="{n(-h/2)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="url(#fb)"/>']
            if "ft" not in self._glyphs:
                self._glyphs["ft"] = 1
                self.defs += [
                    '<linearGradient id="ft" x2="0" y2="1"><stop stop-color="#34373f"/><stop offset=".5" stop-color="#25282f"/></linearGradient>',
                    '<linearGradient id="fb" x2="0" y2="1"><stop offset=".5" stop-color="#1c1e24"/><stop offset="1" stop-color="#2a2d34"/></linearGradient>']
        t = ""
        if ch != " ":
            f = pick("flap", ch)
            size = h * (.80 if f.key == "flap" else .62)
            size = min(size, w * .94 / max(f.adv(ch), .01))
            base = size * (f.capheight() if f.key == "flap" else .76) / 2
            t = self.text(ch, 0, base, size, "flap", ink, "middle")
        self.defs += [f'<g id="{i}t" clip-path="url(#ct{tag})"><use href="#kt{tag}"/>{t}</g>',
                      f'<g id="{i}b" clip-path="url(#cb{tag})"><use href="#kb{tag}"/>{t}</g>']
        return i

    def flap_once(self, ch, cx, cy, w, h, ink, delay, flips, rng, pool, d=.09):
        """加载时翻几下，停在 ch。静态样式就是最终字，所以减弱动态时也能正常阅读"""
        seq = [" "] + [rng.choice(pool) for _ in range(flips)] + [ch]
        last = len(seq) - 1
        ids = [self.flap_defs(c, w, h, ink) for c in seq]
        o = [f'<g transform="translate({n(cx)} {n(cy)})">', f'<use href="#{ids[last]}t"/>']
        for j in range(last - 1, -1, -1):
            o.append(f'<use href="#{ids[j]}t" class="fa" opacity="0" style="animation-delay:{delay+j*d:.2f}s"/>')
        o.append(f'<use href="#{ids[0]}b"/>')
        for j in range(1, last + 1):
            c = "" if j == last else ' opacity="0"'
            o.append(f'<use href="#{ids[j]}b" class="la"{c} style="animation-delay:{delay+(j-.5)*d:.2f}s"/>')
        if ".fa{" not in "".join(self.css):
            self.css.append(f".fa{{animation:fa {d/2:.3f}s ease-in both}}.la{{animation:la {d/2:.3f}s ease-out both}}"
                            "@keyframes fa{from{transform:scaleY(1);opacity:1}98%{opacity:1}to{transform:scaleY(0);opacity:0}}"
                            "@keyframes la{from{transform:scaleY(0);opacity:0}2%,to{opacity:1}to{transform:scaleY(1)}}")
        return "".join(o) + self.hinge(w) + "</g>"

    @staticmethod
    def hinge(w):
        """铰链处的黑缝，同时盖住多层字牌抗锯齿叠出来的杂色"""
        return f'<path d="M{n(-w/2)} 0h{n(w)}" stroke="#0d0e12" stroke-width="{n(max(2.6, w*.045))}"/>'

    def flap_loop(self, states, home, cx, cy, w, h, ink, total, d=.1):
        """无限循环的字牌。states=[(时刻, 字)]，首尾应为同一个字，这样循环处看不出接缝"""
        clean = [states[0]]
        for t, c in states[1:]:
            clean.append((t, c))
        ids = [self.flap_defs(c, w, h, ink) for _, c in clean]
        m = len(clean)
        o = [f'<g transform="translate({n(cx)} {n(cy)})"><use href="#{ids[-1]}t"/>']
        pc = lambda t: f"{t/total*100:.4f}%"
        for j in range(m - 2, -1, -1):
            t = clean[j + 1][0]
            k = f"k{len(self.css)}"
            self.css.append(f"@keyframes {k}{{0%,{pc(t)}{{transform:scaleY(1);opacity:1;animation-timing-function:ease-in}}{pc(t+d/2)}{{transform:scaleY(.04);opacity:1}}{pc(t+d/2+.002)},to{{transform:scaleY(.04);opacity:0}}}}")
            s = ' opacity="0"' if j < home else ""
            o.append(f'<use href="#{ids[j]}t" class="lp{total}"{s} style="animation-name:{k}"/>')
        o.append(f'<use href="#{ids[0]}b"/>')
        for j in range(1, m):
            t = clean[j][0] + d / 2
            k = f"k{len(self.css)}"
            self.css.append(f"@keyframes {k}{{0%,{pc(t)}{{transform:scaleY(.04);opacity:0}}{pc(t+.002)}{{transform:scaleY(.04);opacity:1;animation-timing-function:ease-out}}{pc(t+d/2)},to{{transform:scaleY(1);opacity:1}}}}")
            s = ' opacity="0"' if j > home else ""
            o.append(f'<use href="#{ids[j]}b" class="lp{total}"{s} style="animation-name:{k}"/>')
        if not any(c.startswith(f".lp{total}{{") for c in self.css):
            self.css.append(f".lp{total}{{animation:{total}s linear infinite both}}")
        return "".join(o) + self.hinge(w) + "</g>"

    def render(self):
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}.mo{display:none}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
                f"<title>{escape(self.title)}</title><desc>{escape(self.desc)}</desc>"
                f'<style>{css}</style><defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


PLANE = "M0-15C1.6-15 2.6-12 2.6-9V-4L15 4V7L2.6 3.2V9.5L6.5 12.6V14.6L0 12.8-6.5 14.6V12.6L-2.6 9.5V3.2L-15 7V4L-2.6-4V-9C-2.6-12-1.6-15 0-15Z"
