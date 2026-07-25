#!/usr/bin/env python3
"""
Render a specimen so you can JUDGE THE SHAPES (SKILL.md step 7). You cannot tell
a good curve from a bad one by reading coordinates — you have to see the word,
at size, next to a reference.

    python render_specimen.py MyFont.ttf                     # specimen only
    python render_specimen.py MyFont.ttf --ref Georgia.ttf   # side-by-side

Writes specimen.png next to the font. Requires Pillow.
"""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont

WORDS = [
    "adhesion  HAMBURGEVONS",
    "nno oon nonon HHOOHO",
    "The quick brown fox jumps",
    "0123456789  .,:;'\"!?-()",
]
SIZES = [96, 48, 28, 18]


def strip(font_path, sizes, invert=False, width=1400):
    bg, fg = (0, 0, 0) if invert else (255, 255, 255), (255, 255, 255) if invert else (20, 20, 20)
    rows = []
    for i, size in enumerate(sizes):
        try:
            f = ImageFont.truetype(font_path, size)
        except Exception as e:
            f = ImageFont.load_default()
        text = WORDS[i % len(WORDS)]
        img = Image.new("RGB", (width, int(size * 1.6)), bg)
        d = ImageDraw.Draw(img)
        d.text((20, int(size * 0.15)), text, font=f, fill=fg)
        rows.append(img)
    h = sum(r.height for r in rows)
    out = Image.new("RGB", (width, h), bg)
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("--ref", help="reference font to compare against")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    panels = [("YOUR FONT", strip(a.font, SIZES)),
              ("YOUR FONT (reversed)", strip(a.font, SIZES[:2], invert=True))]
    if a.ref:
        panels.append((f"REFERENCE: {os.path.basename(a.ref)}", strip(a.ref, SIZES)))

    label_h = 34
    width = max(p.width for _, p in panels)
    total = sum(p.height + label_h for _, p in panels) + 20
    canvas = Image.new("RGB", (width, total), (245, 245, 245))
    d = ImageDraw.Draw(canvas)
    lf = ImageFont.load_default()
    y = 10
    for title, p in panels:
        d.text((20, y), title, font=lf, fill=(120, 120, 120)); y += label_h
        canvas.paste(p, (0, y)); y += p.height

    out = a.out or os.path.splitext(a.font)[0] + "-specimen.png"
    canvas.save(out)
    print("wrote", out)
    print("Now LOOK at it: are rounds overshooting the flats? is the colour even "
          "in 'nonon'/'HHOOHO'? do O and D differ? does it hold up next to the "
          "reference? Fix what your eye flags — the render is the judge, not the numbers.")


if __name__ == "__main__":
    main()
