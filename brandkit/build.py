"""
NEFIN brand kit: gera o símbolo, o logotipo e as assinaturas (lockups) em SVG, PDF e PNG.

A marca parte do que o site já usa: o "NEFIN" da navbar (serifa no desenho da Georgia, azul USP #003082, tracking −0,02 em)
e o favicon (quadrado azul com N branco e barra dourada #C8963E). O texto vira contorno (path) a partir das
fontes instaladas, então os arquivos não dependem da fonte na máquina de quem abre.

Uso: python3 brandkit/build.py [--font gelasio|georgia] [--sheet-only]   (precisa de fontTools e do inkscape no PATH para PDF/PNG)
"""
from __future__ import annotations
import argparse
import re
import subprocess
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = Path(__file__).resolve().parent
FONTS = {
    # Georgia: a fonte do site (Microsoft, instalada pelo msttcorefonts; licença não cobre redistribuição)
    "georgia": (Path("/usr/share/fonts/truetype/msttcorefonts/georgiab.ttf"),
                Path("/usr/share/fonts/truetype/msttcorefonts/georgia.ttf")),
    # Gelasio: livre (OFL), desenhada com as mesmas métricas da Georgia; os arquivos estão em fonts/
    "gelasio": (HERE / "fonts" / "Gelasio-Bold.ttf", HERE / "fonts" / "Gelasio-Regular.ttf"),
}
DESC = ("Center for Research in Financial Economics", "of the University of São Paulo")

NAVY, NAVY_DARK, GOLD, WHITE, BLACK, GRAY = "#003082", "#00204f", "#C8963E", "#ffffff", "#111827", "#374151"

# variantes de cor: (fundo, símbolo-fundo, símbolo-letra, barra, logotipo, descritor)
VARIANTS = {
    "color":    dict(bg=None,      tile=NAVY,  glyph=WHITE, bar=GOLD,  word=NAVY,  desc=GRAY),
    "reversed": dict(bg=NAVY,      tile=WHITE, glyph=NAVY,  bar=GOLD,  word=WHITE, desc="#cdd6ea"),
    # monocromáticas: uma cor só; o N e a barra são vazados no quadrado (fill-rule evenodd)
    "black":    dict(bg=None,      tile=BLACK, glyph=None,  bar=None,  word=BLACK, desc=BLACK),
    "white":    dict(bg=NAVY_DARK, tile=WHITE, glyph=None,  bar=None,  word=WHITE, desc=WHITE),
}


class Font:
    def __init__(self, path):
        self.f = TTFont(path); self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        bp = BoundsPen(self.gs); self.gs[self.cmap[ord("H")]].draw(bp); self.cap = bp.bounds[3]

    def path(self, text, size, x, y, tracking=0.0):
        """Contorno de `text` com a linha de base em (x, y), corpo `size` (px). Devolve (d, largura)."""
        s = size / self.upm; pen = SVGPathPen(self.gs); cx = 0.0
        for ch in text:
            g = self.cmap[ord(ch)]
            self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx, y)))
            cx += self.gs[g].width * s + tracking * size
        return pen.getCommands(), cx - tracking * size

    def cap_px(self, size):
        return self.cap * size / self.upm


B = R = None   # definidas em main() conforme --font


def rounded_rect(w, h, r):
    return (f"M{r},0H{w-r}A{r},{r} 0 0 1 {w},{r}V{h-r}A{r},{r} 0 0 1 {w-r},{h}H{r}"
            f"A{r},{r} 0 0 1 0,{h-r}V{r}A{r},{r} 0 0 1 {r},0Z")


def symbol(x, y, size, v):
    """Símbolo (grade de 64): quadrado arredondado, N do logotipo com o topo em 17 e barra dourada em 50."""
    cap = 30; fs = cap / B.cap_px(1)
    _, w = B.path("N", fs, 0, 0); gx = (64 - w) / 2
    dN, _ = B.path("N", fs, gx, 17 + cap)
    bar = f"M{gx:.2f},50h{w:.2f}v3h{-w:.2f}Z"
    k = size / 64; g = f'<g transform="translate({x:.2f},{y:.2f}) scale({k:.5f})">'
    if v["glyph"] is None:   # monocromática: N e barra vazados
        return g + f'<path d="{rounded_rect(64, 64, 8)}{dN}{bar}" fill="{v["tile"]}" fill-rule="evenodd"/></g>'
    return (g + f'<path d="{rounded_rect(64, 64, 8)}" fill="{v["tile"]}"/>'
            f'<path d="{dN}" fill="{v["glyph"]}"/><path d="{bar}" fill="{v["bar"]}"/></g>')


def svg(w, h, body, v, pad=0):
    bg = ""   # arquivos sempre transparentes; o fundo de cada variante só aparece na folha de prova
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}">{bg}{body}</svg>\n')


def wordmark(v, cap=40):
    size = cap / B.cap_px(1); m = cap * 0.5
    d, w = B.path("NEFIN", size, m, m + cap, tracking=-0.02)
    return svg(w + 2 * m, cap + 2 * m, f'<path d="{d}" fill="{v["word"]}"/>', v)


def mark(v, s=64):
    m = s * 0.25
    return svg(s + 2 * m, s + 2 * m, symbol(m, m, s, v), v)


def horizontal(v, s=64, descriptor=True):
    """Símbolo à esquerda; NEFIN e, se pedido, o descritor em duas linhas à direita, separados por um fio."""
    m = s * 0.25; gap = s * 0.28; x = m + s + gap
    if not descriptor:
        cap = s * 0.50; size = cap / B.cap_px(1)
        d, w = B.path("NEFIN", size, x, m + (s + cap) / 2, tracking=-0.02)
        return svg(x + w + m, s + 2 * m, symbol(m, m, s, v) + f'<path d="{d}" fill="{v["word"]}"/>', v)
    cap = s * 0.50; size = cap / B.cap_px(1)
    d, w = B.path("NEFIN", size, x, m + s * 0.5 + cap / 2, tracking=-0.02)
    rule_x = x + w + gap * 0.9
    dsize = s * 0.205; line = dsize * 1.25
    y1 = m + s / 2 - line / 2 + R.cap_px(dsize) / 2 - 1; y2 = y1 + line
    tx = rule_x + gap * 0.9
    d1, w1 = R.path(DESC[0], dsize, tx, y1)
    d2, w2 = R.path(DESC[1], dsize, tx, y2)
    body = (symbol(m, m, s, v) + f'<path d="{d}" fill="{v["word"]}"/>'
            f'<rect x="{rule_x:.2f}" y="{m + s*0.18:.2f}" width="{s*0.025:.2f}" height="{s*0.64:.2f}" fill="{v["bar"] or v["word"]}"/>'
            f'<path d="{d1}" fill="{v["desc"]}"/><path d="{d2}" fill="{v["desc"]}"/>')
    return svg(tx + max(w1, w2) + m, s + 2 * m, body, v)


def horizontal_stacked(v, s=64):
    """Símbolo à esquerda; à direita, NEFIN com o descritor em duas linhas logo abaixo, alinhados à esquerda.
    O topo do NEFIN alinha com o topo do símbolo e a última linha do descritor com a base dele."""
    m = s * 0.25; x = m + s + s * 0.28
    cap = s * 0.50; size = cap / B.cap_px(1); gap = s * 0.15
    dsize = (s - cap - gap) / (R.cap_px(1) + 1.3); line = dsize * 1.3
    d, w = B.path("NEFIN", size, x, m + cap, tracking=-0.02)
    y1 = m + cap + gap + R.cap_px(dsize); y2 = y1 + line
    body = symbol(m, m, s, v) + f'<path d="{d}" fill="{v["word"]}"/>'
    ws = []
    for t, yy in zip(DESC, (y1, y2)):
        dd, wt = R.path(t, dsize, x, yy); ws.append(wt)
        body += f'<path d="{dd}" fill="{v["desc"]}"/>'
    return svg(x + max(w, *ws) + m, s + 2 * m, body, v)


def stacked(v, s=96):
    """Símbolo em cima, NEFIN embaixo, descritor em duas linhas; tudo centralizado."""
    cap = s * 0.42; size = cap / B.cap_px(1)
    _, w = B.path("NEFIN", size, 0, 0, tracking=-0.02)
    dsize = s * 0.13; line = dsize * 1.3
    ws = [R.path(t, dsize, 0, 0)[1] for t in DESC]
    m = s * 0.3; W = max(w, *ws, s) + 2 * m; cx = W / 2
    y_word = m + s + s * 0.30 + cap; y1 = y_word + s * 0.30 + R.cap_px(dsize); y2 = y1 + line
    d, _ = B.path("NEFIN", size, cx - w / 2, y_word, tracking=-0.02)
    body = symbol(cx - s / 2, m, s, v) + f'<path d="{d}" fill="{v["word"]}"/>'
    for t, wt, yy in zip(DESC, ws, (y1, y2)):
        dd, _ = R.path(t, dsize, cx - wt / 2, yy)
        body += f'<path d="{dd}" fill="{v["desc"]}"/>'
    return svg(W, y2 + m, body, v)


def logo(v, cap=40, descriptor=True):
    """Logo principal: NEFIN, uma linha dourada da largura do NEFIN e, se pedido, o descritor em duas linhas.
    O corpo do descritor é escolhido para que a primeira linha tenha exatamente a largura do NEFIN."""
    m = cap * 0.5; size = cap / B.cap_px(1)
    d, w = B.path("NEFIN", size, m, m + cap, tracking=-0.02)
    rule_y = m + cap + cap * 0.22; rule_h = cap * 0.085
    body = (f'<path d="{d}" fill="{v["word"]}"/>'
            f'<rect x="{m:.2f}" y="{rule_y:.2f}" width="{w:.2f}" height="{rule_h:.2f}" fill="{v["bar"] or v["word"]}"/>')
    bottom = rule_y + rule_h
    if descriptor:
        _, w1 = R.path(DESC[0], 1, 0, 0); dsize = w / w1; line = dsize * 1.3
        y1 = bottom + cap * 0.32 + R.cap_px(dsize)
        for i, t in enumerate(DESC):
            dd, _ = R.path(t, dsize, m, y1 + i * line)
            body += f'<path d="{dd}" fill="{v["desc"]}"/>'
        bottom = y1 + line + dsize * 0.25   # folga para os descendentes da segunda linha
    return svg(w + 2 * m, bottom + m, body, v)


ASSETS = {
    "nefin-logo": logo,                                          # principal
    "nefin-logo-no-descriptor": lambda v: logo(v, descriptor=False),
    "nefin-symbol": mark,                                        # logo curto: ícone, favicon, avatar
}


def main():
    global B, R
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", choices=FONTS, default="gelasio")
    ap.add_argument("--sheet-only", action="store_true", help="só a folha de prova (sheet_<font>.png)")
    a = ap.parse_args()
    B, R = (Font(p) for p in FONTS[a.font])
    out = {}
    for name, fn in ASSETS.items():
        for vname, v in VARIANTS.items():
            out[f"{name}_{vname}"] = fn(v)
    sheet(out, HERE / f"sheet_{a.font}.png")
    if a.sheet_only:
        return
    for sub in ("svg", "pdf", "png"):
        (HERE / sub).mkdir(exist_ok=True)
    for stem, src in out.items():
        p = HERE / "svg" / f"{stem}.svg"; p.write_text(src)
        subprocess.run(["inkscape", str(p), f"--export-filename={HERE/'pdf'/(stem+'.pdf')}"],
                       check=True, capture_output=True)
        subprocess.run(["inkscape", str(p), "--export-width=2000",
                        f"--export-filename={HERE/'png'/(stem+'.png')}"], check=True, capture_output=True)
        print(stem)


def sheet(out, dest):
    """Folha de prova: cada assinatura em cada variante, sobre o fundo a que se destina."""
    rows, y, W = [], 40, 1800
    for name in ASSETS:
        x = 40; hmax = 0
        for vname, v in VARIANTS.items():
            src = out[f"{name}_{vname}"]
            w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src).groups())
            cw = (W - 80 - 3 * 30) / 4; k = min(cw / w, 200 / h); ch = 220
            bg = v["bg"] or "#ffffff"
            inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", src)
            rows.append(f'<rect x="{x}" y="{y}" width="{cw:.1f}" height="{ch}" fill="{bg}" stroke="#e5e7eb"/>'
                        f'<g transform="translate({x + (cw - w*k)/2:.1f},{y + (ch - h*k)/2:.1f}) scale({k:.4f})">{inner}</g>')
            x += cw + 30
        y += 220 + 30
    tmp = dest.with_suffix(".svg"); tmp.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y+10}" '
                                    f'width="{W}" height="{y+10}"><rect width="100%" height="100%" fill="#f3f4f6"/>'
                                    + "".join(rows) + "</svg>")
    subprocess.run(["inkscape", str(tmp), f"--export-filename={dest}"], check=True, capture_output=True)
    tmp.unlink()


if __name__ == "__main__":
    main()
