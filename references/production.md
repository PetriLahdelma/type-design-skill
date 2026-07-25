# Production pipeline

**Read this before SKILL.md step 4.** The point of code-first origination: you
cannot draw a Bézier by eye through a GUI, and **Glyphs Mini has no scripting
API, macro panel, or plugin system** (unlike full Glyphs.app). So generate a
correct source in code, verify by rendering, and use any GUI only for a human's
visual sign-off — never to originate outlines.

A font can have beautiful outlines and still render as **tofu** (blank boxes) or
break line-spacing everywhere, because the parts that make it a *font* (encoding,
`.notdef`, advance widths, vertical metrics) are metadata you must set
explicitly. These are the most likely "looks fine, is actually broken" failures.

## Libraries (all current PyPI names)

`fontTools`, `defcon` or `ufoLib2` (UFO objects), `glyphsLib` (only if you also
want a `.glyphs` source for full Glyphs.app), `booleanOperations` and/or
`skia-pathops` (overlap removal), `fontmake` (compile), `fontbakery` (validate),
`ufonormalizer` (git-diff hygiene only — **not** a QA tool). `Pillow` for
rendering specimens; `uharfbuzz` if you want real shaping.

## Default pipeline

1. Genre + metrics (SKILL.md steps 1–2).
2. `font = ufoLib2.Font()`; set `font.info`: `unitsPerEm`, `ascender`,
   `descender`, `capHeight`, `xHeight`, and the vertical metrics below.
3. Build each glyph's contours via a point pen (`glyph.getPointPen()`), placing
   on-curve points **at literal N/S/E/W extrema computed from the geometry.** Do
   not rely on a later "insert extrema" pass — no packaged fontTools/ufo2ft pen
   or filter does this reliably.
4. **`glyph.unicodes = [codepoint]` for every encoded glyph** (use
   `fontTools.agl.AGL2UV` for names→codepoints). Missing this = empty cmap =
   tofu in every app, no matter how good the outlines.
5. **`glyph.width` set per glyph** from the n/o spacing method. Nothing derives
   it from the bounding box; a naive loop reproduces the flat-advance bug inside
   a "correct" pipeline.
6. Shared shapes as real components (`glyph.components`); base/mark `glyph.anchors`
   for auto mark features.
7. **Create `.notdef` explicitly** — literal name `.notdef`, index 0 via
   `public.glyphOrder`, drawn as a real box (not empty). `fontmake` does not
   generate it and `fontbakery` flags its absence.
8. Remove overlaps explicitly so you can inspect the result:
   `skia-pathops` (fast, use it for union-heavy geometric/modular sets) or
   `booleanOperations.union`. `fontmake` also removes overlaps at compile unless
   `--keep-overlaps`; doing it yourself first lets you verify winding.
9. **Contour direction:** UFO/PostScript convention is outer = CCW, inner = CW.
   You don't hand-manage the TrueType flip — `ufo2ft`'s
   `ReverseContourDirectionFilter` + `CubicToQuadraticFilter` handle PS→TT at
   compile. Your job: contours that are internally consistent and
   non-self-intersecting (guaranteed if you unioned in step 8).
10. `font.save("Family-Style.ufo")`, then `python -m ufonormalizer Family-Style.ufo`
    for clean diffs.
11. Kerning into `font.kerning` + `font.groups`; anything beyond pairs (mark,
    mkmk, liga, calt, ss01) into a `features.fea` referenced from the UFO.
12. **Compile:** `fontmake -u Family-Style.ufo -o ttf otf`. For masters, build a
    `.designspace` and check compatibility first with
    `fontTools.varLib.interpolatable`, then `fontmake -m Family.designspace -o variable`.
13. **Validate:** `fontbakery check-universal Family-Style.ttf`. Treat non-trivial
    FAILs as blocking — it catches missing `.notdef`, empty cmap, OS/2 problems.
14. **Render & inspect** (SKILL.md step 7) with `scripts/render_specimen.py`.
15. Only now open the compiled font in a GUI for the human's sign-off. (Verify
    whether Glyphs Mini opens `.ufo`/`.otf`/`.ttf` before assuming it's the
    review surface — don't assume.)

## fontinfo / vertical metrics (or line-height breaks everywhere)

Set these in `font.info`, not defaults:
`openTypeOS2WeightClass`, `openTypeOS2WidthClass`,
`openTypeHheaAscender/Descender/LineGap`,
`openTypeOS2TypoAscender/Descender/TypoLineGap`,
`openTypeOS2WinAscent/WinDescent`, and `openTypeOS2Selection` including
`USE_TYPO_METRICS` (bit 7) so the typo metrics are honored cross-platform.

## Naming discipline

Glyph names: unique, ASCII, ≤ 63 chars, AGL-conformant (`a`, `A`, `zero`,
`comma`, `f_i`). Family/style/version/nameID records must be set or the font
won't install or be selectable.

## Required inventory before calling it a font

`.notdef`, `space`, `A–Z`, `a–z`, `0–9`, core punctuation (`. , : ; ' " ! ? -
– — ( )`). A set that stops at `adhesion` is a sketch, not a font — say so.

## Minimal worked example

See `scripts/draw_o_example.py` — draws lowercase `o` as an outer + inner contour
with on-curve points at the four extrema and correct overshoot, in ~30 lines of
`ufoLib2`. Use it as the pattern for every curved glyph.
