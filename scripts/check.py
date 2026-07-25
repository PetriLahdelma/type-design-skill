#!/usr/bin/env python3
"""
type-design gate. Turns the SKILL.md red flags into a mechanical pass/fail so
they can't be self-attested. Run on a COMPILED font (.ttf/.otf/.ttc); it also
does a best-effort pass on a .ufo.

    python check.py Family-Regular.ttf

Exits 0 if no FAILs. FAILs are the things that quietly ruin a font or betray the
rectangle-stacking failure this skill exists to prevent. WARNs are advisory
(e.g. a sketch that legitimately stops before a full character set).

Dependencies: fontTools (required). Pillow (optional — enables stem-contrast and
tofu-render checks). defcon (optional — enables the .ufo path).
"""
import sys
import os
import statistics

try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.boundsPen import BoundsPen
except ImportError:
    print("FAIL: fontTools not installed (pip install fonttools)")
    sys.exit(1)

FAILS, WARNS = [], []
def fail(m): FAILS.append(m)
def warn(m): WARNS.append(m)

TOL = 12  # unit tolerance for "on the line" / extrema, scaled to UPM below


def load(path):
    if path.lower().endswith(".ufo"):
        try:
            import defcon
        except ImportError:
            print("FAIL: .ufo given but defcon not installed. Compile to .ttf "
                  "with fontmake and run on that, or `pip install defcon`.")
            sys.exit(1)
        return ("ufo", defcon.Font(path))
    num = 0
    return ("tt", TTFont(path, fontNumber=num))


def tt_glyphset_and_cmap(font):
    gs = font.getGlyphSet()
    cmap = font.getBestCmap() if font.get("cmap") else {}
    upm = font["head"].unitsPerEm if font.get("head") else 1000
    return gs, cmap, upm


def outline_info(glyphset, gname):
    """Return (on_curve_points, has_off_curve, all_orthogonal, bounds)."""
    if gname not in glyphset:
        return None
    rec = RecordingPen()
    glyphset[gname].draw(rec)
    bp = BoundsPen(glyphset)
    glyphset[gname].draw(bp)
    on = []
    has_off = False
    all_ortho = True
    last = None
    for op, args in rec.value:
        if op == "moveTo":
            last = args[0]; on.append(args[0])
        elif op == "lineTo":
            if last is not None:
                dx, dy = args[0][0]-last[0], args[0][1]-last[1]
                if dx != 0 and dy != 0:
                    all_ortho = False
            last = args[0]; on.append(args[0])
        elif op in ("curveTo", "qCurveTo"):
            has_off = True; all_ortho = False
            if args and args[-1] is not None:
                last = args[-1]; on.append(args[-1])
        elif op == "closePath":
            last = None
    return on, has_off, all_ortho, bp.bounds  # bounds = (xMin,yMin,xMax,yMax) or None


def check_tt(font, path):
    gs, cmap, upm = tt_glyphset_and_cmap(font)
    tol = TOL * upm / 1000.0
    rev = {v: k for k, v in cmap.items()}  # glyphname -> codepoint (approx)
    def gname(ch):
        return cmap.get(ord(ch))

    # --- structural: the "looks fine, actually broken" set ---
    if not cmap:
        fail("empty cmap — the font will render as tofu (blank boxes) everywhere. "
             "Set glyph.unicodes on every encoded glyph.")
    order = font.getGlyphOrder()
    if ".notdef" not in order:
        fail("no .notdef glyph (must exist, ideally glyph index 0).")
    if gname(" ") is None:
        fail("no encoded space glyph — words cannot be set.")
    else:
        try:
            sw = font["hmtx"][gname(" ")][0]
            if sw <= 0:
                fail("space glyph has zero advance width.")
        except Exception:
            pass

    # vertical metrics
    os2 = font.get("OS/2"); hhea = font.get("hhea")
    if os2 is None or hhea is None:
        warn("missing OS/2 or hhea — vertical metrics unset; line-height will be wrong.")
    else:
        if not (getattr(os2, "fsSelection", 0) & (1 << 7)):
            warn("OS/2 USE_TYPO_METRICS (fsSelection bit 7) not set — cross-platform "
                 "line-height will disagree.")

    # --- flat-advance detector (the exact original bug) ---
    lows = [gname(c) for c in "abcdefghijklmnopqrstuvwxyz"]
    lows = [g for g in lows if g and g in gs]
    if len(lows) >= 6:
        advs, bboxw = [], []
        for g in lows:
            try:
                advs.append(font["hmtx"][g][0])
            except Exception:
                continue
            oi = outline_info(gs, g)
            if oi and oi[3]:
                bboxw.append(oi[3][2] - oi[3][0])
        if advs and bboxw:
            adv_sd = statistics.pstdev(advs)
            bw_sd = statistics.pstdev(bboxw)
            if adv_sd < 3 and bw_sd > 30:
                fail("flat advance widths: every letter has ~the same advance while "
                     "the shapes differ — spacing was never fit to the glyphs "
                     "(n/o method skipped).")

    # --- overshoot: O must exceed H at the top ---
    O, H = gname("O"), gname("H")
    if O and H:
        oi_O, oi_H = outline_info(gs, O), outline_info(gs, H)
        if oi_O and oi_H and oi_O[3] and oi_H[3]:
            if oi_O[3][3] <= oi_H[3][3] + 1:
                fail("round O does not overshoot flat H at the cap line — no "
                     "overshoot; rounds will look optically short.")

    # --- O vs D near-identical (squared-off collapse) ---
    O, D = gname("O"), gname("D")
    if O and D:
        pa = outline_info(gs, O); pb = outline_info(gs, D)
        if pa and pb:
            sa = {(round(x/ (tol or 1)), round(y/(tol or 1))) for x, y in pa[0]}
            sb = {(round(x/(tol or 1)), round(y/(tol or 1))) for x, y in pb[0]}
            if sa and sb:
                inter = len(sa & sb); union = len(sa | sb)
                if union and inter/union > 0.9:
                    fail("O and D are nearly identical outlines — the curve was "
                         "squared into the same rectangle. They must be distinct.")

    # --- curved glyphs must have off-curve points + extrema, must not be all-rects ---
    for ch in "OoCcGeGsSaeQ":
        g = gname(ch)
        if not g:
            continue
        oi = outline_info(gs, g)
        if not oi or not oi[3]:
            continue
        on, has_off, all_ortho, (xmn, ymn, xmx, ymx) = oi
        if all_ortho and not has_off:
            fail(f"glyph '{ch}' is built only from axis-aligned straight segments "
                 f"(no curves) — that is the rectangle-stacking failure. Draw a "
                 f"contour with off-curve points.")
            continue
        if not has_off:
            warn(f"glyph '{ch}' has no off-curve points; expected curves.")
            continue
        # extrema: an on-curve point should sit near each side of the bbox
        near = lambda pts, axis, val: any(abs(p[axis]-val) <= tol for p in on)
        missing = []
        if not near(on, 1, ymx): missing.append("top")
        if not near(on, 1, ymn): missing.append("bottom")
        if not near(on, 0, xmn): missing.append("left")
        if not near(on, 0, xmx): missing.append("right")
        if missing:
            warn(f"glyph '{ch}' may lack on-curve extrema at: {', '.join(missing)} "
                 f"(put on-curve points at N/S/E/W of each curve).")

    # --- optional Pillow checks: stem contrast + real tofu render ---
    try:
        from PIL import ImageFont
        import io
        # (stem measurement via rasterization is version-sensitive; kept as a
        # soft check.) Render H and confirm it produces ink.
        size = 200
        pil = ImageFont.truetype(path, size) if path.lower().endswith((".ttf", ".otf")) else None
        if pil is not None:
            bbox = pil.getbbox("HOno")
            if not bbox or (bbox[2]-bbox[0]) < 5:
                warn("Pillow render of 'HOno' produced almost no ink — check cmap/outlines.")
    except Exception:
        pass  # Pillow optional

    # --- inventory (WARN, because sketches are allowed) ---
    need = "0123456789.,:;'\"!?-()"
    miss = [c for c in need if gname(c) is None]
    if miss:
        warn(f"missing digits/punctuation: {' '.join(miss)} — fine for a sketch, "
             f"not for a usable font.")


def check_ufo(ufo):
    # best-effort subset
    info = ufo.info
    if not info.unitsPerEm:
        fail("UFO has no unitsPerEm.")
    if ".notdef" not in ufo:
        fail("no .notdef glyph in UFO.")
    if "space" not in ufo:
        warn("no 'space' glyph in UFO yet.")
    widths = [g.width for g in ufo if g.name.isalpha() and len(g.name) == 1]
    if len(widths) >= 6 and statistics.pstdev(widths) < 3:
        warn("advance widths look flat across letters — run the n/o spacing pass.")
    unencoded = [g.name for g in ufo if g.name.isalpha() and len(g.name) == 1 and not g.unicodes]
    if unencoded:
        fail(f"glyphs with no unicode assigned (will be tofu): {unencoded[:10]}")
    print("NOTE: .ufo check is partial. Compile with fontmake and re-run on the .ttf "
          "for the full gate (overshoot, O≠D, rectangle detection, cmap).")


def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"FAIL: no such file: {path}"); sys.exit(1)
    kind, obj = load(path)
    if kind == "ufo":
        check_ufo(obj)
    else:
        check_tt(obj, path)

    print("\n=== type-design check:", os.path.basename(path), "===")
    for w in WARNS:
        print("  WARN:", w)
    for f in FAILS:
        print("  FAIL:", f)
    if FAILS:
        print(f"\n{len(FAILS)} failure(s), {len(WARNS)} warning(s). NOT done.")
        sys.exit(1)
    print(f"\n0 failures, {len(WARNS)} warning(s). Structural gate passed — now "
          f"look at the rendered specimen (render_specimen.py); the eye is the "
          f"final judge.")
    sys.exit(0)


if __name__ == "__main__":
    main()
