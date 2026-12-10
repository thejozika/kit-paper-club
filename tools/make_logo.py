"""Build the KIT Paper Club logo as self-contained SVGs (text converted to paths).

Run:  uvx --with fonttools --with brotli python -I tools/make_logo.py
Writes docs/logo/*.svg. Font: Roboto (KIT's web font), weights cut from the variable font in docs/fonts.
"""
import pathlib

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "docs" / "fonts" / "Roboto-973a21a5.woff2"
OUT = ROOT / "docs" / "logo"
OUT.mkdir(exist_ok=True)

GREEN = "#009682"   # KIT green
YELLOW = "#FCE500"  # KIT yellow
INK = "#262626"


def instance(weight):
    f = TTFont(str(FONT))
    return instantiateVariableFont(f, {"wght": weight})


def text_path(font, text, x, baseline, size, tracking=0.0):
    """Return (svg path d, advance width) for text set at x/baseline."""
    upm = font["head"].unitsPerEm
    scale = size / upm
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    ds, cursor = [], x
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        # font units are y-up; SVG is y-down
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, baseline)))
        ds.append(pen.getCommands())
        cursor += hmtx[name][0] * scale + tracking
    return " ".join(d for d in ds if d), cursor - x - tracking


bold, medium = instance(700), instance(500)


def mark(page, lines, x=0, y=0, s=1.0, fold=GREEN):
    """Document icon: page with folded corner (KIT green) and a highlighted line (KIT yellow)."""
    def t(px, py):
        return f"{x + px * s:.2f},{y + py * s:.2f}"
    r = 6 * s
    page_d = (f"M{t(0, 6)} Q{t(0, 0)} {t(6, 0)} L{t(80, 0)} L{t(112, 32)} L{t(112, 136)} "
              f"Q{t(112, 142)} {t(106, 142)} L{t(6, 142)} Q{t(0, 142)} {t(0, 136)} Z")
    fold_d = f"M{t(80, 0)} L{t(112, 32)} L{t(86, 32)} Q{t(80, 32)} {t(80, 26)} Z"
    bars = [(18, 54, 76, YELLOW), (18, 78, 76, lines), (18, 102, 52, lines)]
    rects = "".join(
        f'<rect x="{x + bx * s:.2f}" y="{y + by * s:.2f}" width="{w * s:.2f}" height="{11 * s:.2f}" rx="{5.5 * s:.2f}" fill="{c}"/>'
        for bx, by, w, c in bars)
    return f'<path d="{page_d}" fill="{page}"/><path d="{fold_d}" fill="{fold}"/>{rects}'


def write(name, svg_body, w, h, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Paper Club, Karlsruhe am KIT">{rect}{svg_body}</svg>\n')


def full(page, lines, word, sub):
    p1, w1 = text_path(bold, "Paper", 160, 82, 72, -1.5)
    p2, w2 = text_path(bold, "Club", 160, 152, 72, -1.5)
    p3, w3 = text_path(medium, "KARLSRUHE · AM KIT", 162, 188, 15, 3.2)
    body = (mark(page, lines, 24, 30)
            + f'<path d="{p1} {p2}" fill="{word}"/><path d="{p3}" fill="{sub}"/>')
    width = int(160 + max(w1, w2, w3) + 24)
    return body, width


# Full logo, light background (website header, documents)
body, w = full("#FFFFFF", INK, INK, GREEN)
write("paper-club-light.svg", body.replace('fill="#FFFFFF"', 'fill="#FFFFFF" stroke="#D9D9D9" stroke-width="2"', 1), w, 206)
# Full logo, dark background (as in the sketch: slides, social media)
body, w = full("#F5F1E8", INK, "#F5F1E8", "#9FCFC8")
write("paper-club-dark.svg", body, w, 206, bg="#1F2326")
# Mark only (favicon, avatars)
write("paper-club-mark.svg", mark("#FFFFFF", INK, 22, 9, fold="#00594C"), 156, 160, bg=GREEN)
# Icon only, transparent (site header)
icon = mark("#FFFFFF", INK, 3, 3).replace('fill="#FFFFFF"', 'fill="#FFFFFF" stroke="#262626" stroke-width="5" stroke-linejoin="round"', 1)
write("paper-club-icon.svg", icon, 118, 148)
print("wrote", sorted(p.name for p in OUT.iterdir()))
