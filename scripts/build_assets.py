"""プロフィール README 用の SVG を assets/ に生成する。

使い方: python scripts/build_assets.py <フォントのあるディレクトリ>
  brush.ttf  = Yuji Syuku Regular      (Google Fonts, OFL)
  mincho.ttf = Shippori Mincho B1 Bold (Google Fonts, OFL)
文字は環境によって崩れないようパスに変換する。必要: fonttools
"""
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
RED, INK, PAPER = "#c8402c", "#2b2523", "#f4ebd9"


class Font:
    def __init__(self, path):
        f = TTFont(path)
        self.gs, self.cmap, self.hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
        self.upm = f["head"].unitsPerEm

    def _draw(self, ch, x, y, size):
        pen, s = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), size / self.upm
        self.gs[self.cmap[ord(ch)]].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
        return pen.getCommands()

    def adv(self, ch, size):
        return self.hmtx[self.cmap[ord(ch)]][0] * size / self.upm

    def width(self, text, size, sp=0):
        return sum(self.adv(c, size) + sp for c in text) - sp

    def h(self, text, x, y, size, fill, anchor="start", sp=0, extra=""):
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.width(text, size, sp)
        d = ""
        for c in text:
            d += self._draw(c, x, y, size)
            x += self.adv(c, size) + sp
        return f'<path d="{d}" fill="{fill}" {extra}/>'

    def v(self, text, cx, top, size, fill, sp=0):
        d = ""
        for i, c in enumerate(text):
            d += self._draw(c, cx - self.adv(c, size) / 2, top + i * (size + sp) + size * 0.88, size)
        return f'<path d="{d}" fill="{fill}"/>'


def svg(w, h, title, body, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f"{body}</svg>\n"
    )


def hero(night):
    W, H, HZ = 840, 380, 292
    c = (
        dict(sky="#111a30", sky2="#26365a", disc="#f3e2b3", torii="#d84a33", isle="#0c1426", isle2="#18233f",
             wave="#0e1830", line="#6f8fc0", text="#f4ebd9", sub="#b9c4da")
        if night else
        dict(sky=PAPER, sky2="#f0d9bd", disc=RED, torii=INK, isle="#8d9aa0", isle2="#c2c2b6",
             wave="#21406a", line=PAPER, text=INK, sub="#6b5d52")
    )
    rnd = random.Random(7)
    b = [f'<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset=".3" stop-color="{c["sky"]}"/>'
         f'<stop offset="1" stop-color="{c["sky2"]}"/></linearGradient>'
         f'<clipPath id="r"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
         f'<g id="w">' + "".join(f'<circle r="{r}" fill="{c["wave"]}" stroke="{c["line"]}" stroke-width="1.4"/>' for r in (28, 20, 12, 4)) + "</g></defs>",
         f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#s)"/>']
    if night:
        for _ in range(55):
            b.append(f'<circle class="st" cx="{rnd.randint(10, W-10)}" cy="{rnd.randint(8, 230)}" r="{rnd.choice([.7, 1, 1.4])}" '
                     f'fill="#fff" style="animation-delay:-{rnd.random()*5:.1f}s"/>')
    b.append(f'<circle class="disc" cx="372" cy="172" r="122" fill="{c["disc"]}"/>')
    b.append(f'<path d="M-10 300 Q60 226 130 256 Q190 232 262 300Z M470 300 Q560 244 640 262 Q740 216 850 268 V300Z" fill="{c["isle2"]}"/>')
    b.append(f'<path d="M-10 300 Q40 258 96 272 Q140 270 186 300Z M600 300 Q680 262 760 276 Q810 262 850 284 V300Z" fill="{c["isle"]}"/>')
    # 鳥居
    b.append(f'<g transform="translate(372 {HZ})" fill="{c["torii"]}">'
             '<path d="M-112 -166 Q0 -142 112 -166 L106 -147 Q0 -126 -106 -147Z"/>'
             '<path d="M-96 -141 Q0 -121 96 -141 L93 -131 Q0 -112 -93 -131Z"/>'
             '<path d="M-82 -98H82V-84H-82Z M-9 -126H9V-98H-9Z"/>'
             '<path d="M-60 -132H-45L-48 12H-68Z M60 -132H45L48 12H68Z"/>'
             '<path d="M-86 -54H-34V-46H-86Z M34 -54H86V-46H34Z M-86 -62H-78V12H-88Z M86 -62H78V12H88Z M-42 -62H-34L-32 12H-40Z M42 -62H34L32 12H40Z"/></g>')
    # 青海波
    for i in range(7):
        y, off = HZ + 24 + i * 14, 28 * (i % 2)
        row = "".join(f'<use href="#w" x="{x}" y="{y}"/>' for x in range(-56 + off, W + 85, 56))
        b.append(f'<g class="wv" style="animation-delay:-{i*1.1:.1f}s">{row}</g>')
    b.append(BRUSH.v("古風なエンジニア", 778, 20, 28, c["text"], 1))
    b.append(BRUSH.v("目指してます", 734, 50, 23, c["text"], 1))
    b.append(f'<g transform="translate(718 204)"><rect width="32" height="32" rx="4" fill="{RED}"/>'
             + MINCHO.v("広島", 16, 2, 13.5, PAPER) + "</g>")
    b.append(BRUSH.h("eityamo", 36, 66, 46, c["text"]))
    b.append(MINCHO.h("Thanx, World", 39, 94, 16, c["sub"], sp=1))
    b.append("</g>")
    css = ("@keyframes wv{0%,to{transform:translateX(-9px)}50%{transform:translateX(9px)}}.wv{animation:wv 8s ease-in-out infinite}"
           "@keyframes st{0%,to{opacity:.9}50%{opacity:.25}}.st{animation:st 5s ease-in-out infinite}")
    return svg(W, H, "古風なエンジニア目指してます - eityamo / Hiroshima, Japan", "".join(b), css)


def museum():
    b = ['<defs><linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffe9b0" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#ffe9b0" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e9c873"/><stop offset=".5" stop-color="#a87a2c"/><stop offset="1" stop-color="#e3bd62"/></linearGradient></defs>',
         '<rect width="412" height="236" rx="12" fill="#5d1f22"/><path d="M0 206H412V224A12 12 0 0 1 400 236H12A12 12 0 0 1 0 224Z" fill="#3a1315"/>'
         '<path d="M0 203H412V207H0Z" fill="#c79a45"/>']
    for i, x in enumerate((22, 98, 174)):
        b.append(f'<path d="M{x+24} 0H{x+40}L{x+76} 176H{x-12}Z" fill="url(#l)"/>'
                 f'<rect x="{x}" y="44" width="64" height="92" fill="url(#g)"/><rect x="{x+7}" y="51" width="50" height="78" fill="{PAPER}"/>'
                 f'<rect x="{x+17}" y="146" width="30" height="11" fill="#efe6d2"/><path d="M{x+21} 150H{x+43}M{x+21} 153.500H{x+36}" stroke="#8a7a66" stroke-width="1"/>')
    # アメリカンドッグ / コロッケ / からあげ串
    b.append('<path d="M54 94V124" stroke="#d9b77c" stroke-width="4" stroke-linecap="round"/><rect x="43" y="56" width="22" height="48" rx="11" fill="#b96a24"/>'
             '<path d="M49 63Q47 76 49 88" stroke="#e6a65a" stroke-width="3" fill="none" stroke-linecap="round"/>'
             '<path d="M55 62q6 5 0 10t0 10t0 10" stroke="#c8301f" stroke-width="3" fill="none" stroke-linecap="round"/>')
    b.append('<ellipse cx="130" cy="91" rx="20" ry="27" fill="#a85f1f"/><ellipse cx="129" cy="89" rx="17" ry="24" fill="#cf8a38"/>')
    r = random.Random(3)
    for _ in range(26):
        b.append(f'<circle cx="{129+r.uniform(-12,12):.1f}" cy="{89+r.uniform(-17,17):.1f}" r="1.3" fill="{r.choice(["#f0c078", "#9a5518"])}"/>')
    b.append('<path d="M206 55V126" stroke="#d9b77c" stroke-width="3.500" stroke-linecap="round"/>')
    for y, dx in ((68, -1), (87, 1), (106, -1)):
        b.append(f'<path d="M{191+dx} {y}q1 -11 14 -10q16 -1 16 10q0 10 -14 10q-17 0 -16 -10Z" fill="#a9581c"/><path d="M{197+dx} {y-3}q5 -5 12 -3" stroke="#e0a050" stroke-width="2.500" fill="none" stroke-linecap="round"/>')
    b.append(MINCHO.v("ホットスナック", 368, 22, 21, PAPER, 1) + MINCHO.v("美術館", 336, 88, 21, PAPER, 1))
    b.append('<path d="M304 24V178" stroke="#c79a45" stroke-width="1"/>' + MINCHO.v("じっくり選べます", 285, 24, 12, "#e8cf9a", 2))
    b.append(MINCHO.h("hotsnack-gallery", 22, 226, 12, "#e8cf9a", sp=.5))
    return svg(412, 236, "ホットスナック美術館", "".join(b))


def todoke():
    L = "#8b7b6b"
    b = ['<rect width="412" height="236" rx="12" fill="#31506b"/>',
         f'<g transform="rotate(-2 206 118)"><rect x="36" y="20" width="340" height="206" fill="#1c3145" opacity=".5"/><rect x="32" y="14" width="340" height="206" fill="{PAPER}"/>',
         MINCHO.h("反抗期届", 202, 58, 30, INK, "middle", 12),
         f'<g fill="none" stroke="{L}" stroke-width="1"><rect x="52" y="76" width="300" height="104"/><path d="M52 110H352M52 145H352M122 76V180"/></g>']
    for i, (k, v) in enumerate((("届出人", "わたし"), ("届出先", "親"), ("理由", "なんとなく"))):
        y = 98 + i * 34.5
        b.append(MINCHO.h(k, 87, y, 13, L, "middle", 2) + BRUSH.h(v, 138, y + 2, 19, INK))
    b.append(MINCHO.h("上記のとおり、反抗期を宣言します。", 52, 203, 12, INK))
    b.append(f'<g class="hk"><g transform="rotate(-12 312 146)" fill="none" stroke="{RED}" stroke-width="3.500"><circle cx="312" cy="146" r="33"/>'
             + BRUSH.h("受理", 312, 155, 25, RED, "middle", extra='stroke="none"') + "</g></g></g>")
    css = "@keyframes hk{0%,12%{opacity:0;transform:scale(1.7)}18%,to{opacity:.88;transform:scale(1)}}.hk{transform-origin:312px 146px;opacity:.88;animation:hk 4s ease-in 1 both}"
    return svg(412, 236, "反抗期届", "".join(b), css)


def nafuda():
    names = ["Claude Code", "Orca", "n8n", "TypeScript", "Next.js", "Node.js", "Ruby", "Rails", "SQL", "Docker", "Linux"]
    r, b = random.Random(5), ['<rect x="4" y="12" width="832" height="9" rx="3" fill="#7a5230"/><rect x="4" y="12" width="832" height="3" rx="1.500" fill="#a67a4d"/>']
    step = (840 - 28 - 58) / (len(names) - 1)
    for i, n in enumerate(names):
        x, wood = round(14 + i * step, 1), r.choice(["#e3c08c", "#dcb67f", "#e8c998"])
        b.append(f'<g class="f" style="transform-origin:{x+29:.1f}px 16px;animation-delay:-{r.random()*6:.1f}s">'
                 f'<path d="M{x+29:.1f} 14V36" stroke="{RED}" stroke-width="2.500"/><rect x="{x}" y="30" width="58" height="150" rx="3" fill="{wood}" stroke="#a67a4d"/>'
                 f'<path d="M{x+12} 31Q{x+9} 100 {x+13} 179M{x+46} 31Q{x+50} 90 {x+45} 179" stroke="#c99e66" fill="none" opacity=".7"/><circle cx="{x+29}" cy="39" r="3" fill="#7a5230"/>'
                 f'<g transform="translate({x+22.5:.1f} 52) rotate(90)">' + MINCHO.h(n, 0, 0, min(20, 20 * 114 / MINCHO.width(n, 20, .6)), INK, sp=.6) + "</g></g>")
    css = "@keyframes f{0%,to{transform:rotate(-1.1deg)}50%{transform:rotate(1.1deg)}}.f{animation:f 6s ease-in-out infinite}"
    return svg(840, 190, "、".join(names), "".join(b), css)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    BRUSH, MINCHO = Font(d / "brush.ttf"), Font(d / "mincho.ttf")
    OUT.mkdir(exist_ok=True)
    for name, s in {"hero-light": hero(False), "hero-dark": hero(True), "work-hotsnack": museum(), "work-hankouki": todoke(), "tools": nafuda()}.items():
        (OUT / f"{name}.svg").write_text(s)
        print(name, len(s) // 1024, "KB")
