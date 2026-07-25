#!/usr/bin/env python3
"""
The pattern for EVERY curved glyph: on-curve points at the four extrema (N/S/E/W),
off-curve handles horizontal at top/bottom and vertical at the sides, and
overshoot past the metric lines. This draws lowercase `o` as an outer + inner
contour and saves a one-glyph UFO you can open or compile.

Contrast it with a rectangle: this is why `o` is not a box.

    python draw_o_example.py           # writes o-demo.ufo
    pip install ufoLib2

Metrics here: 1000 UPM, x-height 500, round overshoot 12 (so the bowl runs
-12..512, not 0..500).
"""
import ufoLib2

UPM, XH, OVER = 1000, 500, 12
STEM_V, STEM_H = 90, 78          # horizontal stroke drawn thinner (optical)
# a near-circular handle factor; shorter => firmer curve
K = 0.55


def bowl(pen, cx, cy, rx, ry):
    """Draw one closed bowl (ellipse-like) counter-clockwise with extrema points
    at N/S/E/W and cubic handles. cx,cy center; rx,ry radii."""
    kx, ky = rx * K, ry * K
    E = (cx + rx, cy); N = (cx, cy + ry); W = (cx - rx, cy); S = (cx, cy - ry)
    pen.moveTo(E)
    pen.curveTo((cx + rx, cy + ky), (cx + kx, cy + ry), N)   # E -> N
    pen.curveTo((cx - kx, cy + ry), (cx - rx, cy + ky), W)   # N -> W
    pen.curveTo((cx - rx, cy - ky), (cx - kx, cy - ry), S)   # W -> S
    pen.curveTo((cx + kx, cy - ry), (cx + rx, cy - ky), E)   # S -> E
    pen.closePath()


font = ufoLib2.Font()
font.info.unitsPerEm = UPM
font.info.ascender, font.info.descender = 750, -250
font.info.xHeight, font.info.capHeight = XH, 700
font.info.familyName, font.info.styleName = "Demo", "Regular"

g = font.newGlyph("o")
g.unicode = 0x6F                      # <- without this the glyph is tofu
g.width = 560                         # <- set explicitly (n/o spacing), never leave default

pen = g.getPen()
cx, cy = 280, XH / 2
# outer bowl: overshoots top and bottom (ry = XH/2 + OVER)
bowl(pen, cx, cy, rx=230, ry=XH / 2 + OVER)
# inner counter (clockwise so it subtracts); note the horizontal stroke (top/bottom
# of the ring) ends up thinner than the vertical sides -> optical evenness
inner_ry = XH / 2 + OVER - STEM_H
inner_rx = 230 - STEM_V
# reverse winding for the counter
kx, ky = inner_rx * K, inner_ry * K
E = (cx + inner_rx, cy); N = (cx, cy + inner_ry); W = (cx - inner_rx, cy); S = (cx, cy - inner_ry)
pen.moveTo(E)
pen.curveTo((cx + inner_rx, cy - ky), (cx + kx, cy - inner_ry), S)
pen.curveTo((cx - kx, cy - inner_ry), (cx - inner_rx, cy - ky), W)
pen.curveTo((cx - inner_rx, cy + ky), (cx - kx, cy + inner_ry), N)
pen.curveTo((cx + kx, cy + inner_ry), (cx + inner_rx, cy + ky), E)
pen.closePath()

# minimal .notdef + space so it's a real (tiny) font
nd = font.newGlyph(".notdef"); nd.width = 560
p = nd.getPen(); p.moveTo((40, 0)); p.lineTo((520, 0)); p.lineTo((520, 700)); p.lineTo((40, 700)); p.closePath()
sp = font.newGlyph("space"); sp.width = 250; sp.unicode = 0x20
font.glyphOrder = [".notdef", "space", "o"]

font.save("o-demo.ufo", overwrite=True)
print("wrote o-demo.ufo — inspect it, or: fontmake -u o-demo.ufo -o ttf")
print("Note the on-curve points at N/S/E/W, the 12u overshoot top & bottom, and "
      "the thinner horizontal ring (78 vs 90) so the bowl looks even. A box has "
      "none of these.")
