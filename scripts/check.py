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


def stroke_geom(glyphset, gname):
    """Return (straight_fraction, corner_curve_fraction, n_curves) for a glyph.
    straight_fraction = share of the outline perimeter that is straight, axis-aligned
    line (a real bowl is mostly curve). corner_curve_fraction = share of curve
    segments whose endpoints both sit near a bbox corner (i.e. cosmetic corner radii
    on a box, not a drawn bowl)."""
    import math
    if gname not in glyphset:
        return None
    rec = RecordingPen(); glyphset[gname].draw(rec)
    bp = BoundsPen(glyphset); glyphset[gname].draw(bp)
    if not bp.bounds:
        return None
    xmn, ymn, xmx, ymx = bp.bounds
    w, h = (xmx - xmn) or 1, (ymx - ymn) or 1
    def dist(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
    def near_corner(p):
        return min(p[0] - xmn, xmx - p[0]) < 0.20 * w and min(p[1] - ymn, ymx - p[1]) < 0.20 * h
    straight = curved = 0.0; ncurve = corner = 0; last = start = None
    for op, args in rec.value:
        if op == "moveTo":
            last = start = args[0]
        elif op == "lineTo":
            if last is not None: straight += dist(last, args[0])
            last = args[0]
        elif op in ("curveTo", "qCurveTo"):
            end = args[-1]
            if last is not None and end is not None:
                curved += dist(last, end); ncurve += 1
                if near_corner(last) and near_corner(end): corner += 1
                last = end
        elif op == "closePath":
            if last is not None and start is not None: straight += dist(last, start)
            last = None
    total = straight + curved
    if total <= 0:
        return None
    return straight / total, (corner / ncurve if ncurve else 0.0), ncurve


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

    # --- rounded-rectangle / washer detector: a round must be MOSTLY curve ---
    # (Closes the loophole where four cosmetic corner fillets flip has_off=True and a
    #  flat-sided box passes as a bowl. This is the rectangle failure in disguise.)
    for ch in "OoCcGQ":
        g = gname(ch)
        if not g:
            continue
        sg = stroke_geom(gs, g)
        if not sg:
            continue
        straight_frac, corner_frac, ncurve = sg
        if ncurve == 0:
            continue  # pure-rect case already handled above
        if straight_frac > 0.60 or corner_frac > 0.85:
            fail(f"glyph '{ch}' is a rounded rectangle, not a bowl: "
                 f"{int(straight_frac*100)}% of its outline is straight axis-aligned line "
                 f"and its curves are only corner radii. A round is mostly curve, thickest "
                 f"at the side extrema. Cosmetic fillets on a box are the rectangle failure "
                 f"in disguise — draw a modulated bowl.")

    # --- advance-fit: advances must track glyph widths (n/o spacing), caps OR lowercase ---
    letters = [gname(c) for c in "abcdefghijklmnopqrstuvwxyz" if gname(c) and gname(c) in gs]
    if len(letters) < 6:                                   # caps-only build: don't skip spacing
        letters = [gname(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if gname(c) and gname(c) in gs]
    if len(letters) >= 8:
        advs, widths = [], []
        for g in letters:
            try: a = font["hmtx"][g][0]
            except Exception: continue
            oi = outline_info(gs, g)
            if oi and oi[3]:
                advs.append(a); widths.append(oi[3][2] - oi[3][0])
        if len(advs) >= 8 and statistics.pstdev(widths) > 25:
            n = len(advs); ma = sum(advs) / n; mw = sum(widths) / n
            cov = sum((advs[i] - ma) * (widths[i] - mw) for i in range(n))
            va = sum((x - ma) ** 2 for x in advs); vw = sum((x - mw) ** 2 for x in widths)
            r = cov / ((va * vw) ** 0.5) if va > 0 and vw > 0 else 0.0
            if r < 0.5:
                fail(f"advances are not fit to glyph widths (correlation r={r:.2f}): they were "
                     f"bucketed to a few constants instead of derived per glyph. The n/o "
                     f"spacing pass was skipped (this is the flat-advance failure, "
                     f"gerrymandered around the a-z-only check).")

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
    if kind == "ufo":
        print(f"\n{len(FAILS)} failure(s), {len(WARNS)} warning(s). PARTIAL — the .ufo path "
              f"skips the shape gate (rounded-rect/washer, overshoot, fit). Compile with "
              f"fontmake and re-run on the .ttf. This is NOT a passing gate.")
        sys.exit(2)
    if FAILS:
        print(f"\n{len(FAILS)} failure(s), {len(WARNS)} warning(s). NOT done.")
        sys.exit(1)
    print(f"\n0 failures, {len(WARNS)} warning(s). This is the mechanical FLOOR, not 'done'. "
          f"It cannot see rhythm, proportion, curve quality or fit beyond these heuristics. "
          f"Now run the INDEPENDENT critic pass (SKILL.md step 7): a fresh reviewer scores "
          f"the specimen against a reference. Do not declare the work good yourself.")
    sys.exit(0)


if __name__ == "__main__":
    main()
