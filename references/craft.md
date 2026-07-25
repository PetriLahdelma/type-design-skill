# Craft reference

These are **starting ranges from professional practice, not laws.** Every number
here must be confirmed against a rendered word (SKILL.md step 7), because
false-precision-instead-of-judgment is the same failure this skill fights, one
level up. Values assume 1000 UPM with cap height ~700; scale proportionally.

## Table of contents
1. Anatomy vocabulary
2. Bézier & extrema discipline
3. Overshoot
4. Stroke contrast, stress, and modulation
5. Spacing (the n/o method) and kerning
6. Optical corrections
7. Diacritics, components, anchors

---

## 1. Anatomy vocabulary

Stem (vertical stroke), bowl (curved enclosing stroke, e.g. of `b o`), counter
(enclosed space), aperture (opening of `c e s a`), terminal (stroke end), spur,
crossbar (`A E H f t`), arch (`n m h`), shoulder, apex/vertex (`A`/`V` points),
ear (`g`), tail (`Q j y`), overshoot, ink trap. Use the right word — it keeps
decisions precise.

## 2. Bézier & extrema discipline

- **On-curve points sit at the four extrema** of every curve — the topmost,
  bottommost, leftmost, rightmost points (N/S/E/W). Compute these analytically
  when generating in code; there is **no reliable automated "insert extrema"
  tool** (see production.md), so put them there at construction time.
- **Handles are horizontal at N/S extrema and vertical at E/W extrema.** Tangent
  continuity depends on it.
- **Handle length ≈ a consistent fraction of the segment**: ~0.5–0.55 of the
  quarter-arc for a near-circular curve, **shorter for firmer/more rectangular
  tension** (most text faces run firmer than a true circle). Keep paired handles
  balanced.
- **Anti-kink rule:** at a curve→straight transition, use a tangent point whose
  handle is **collinear with the straight segment**. A handle that isn't
  collinear there produces a visible kink.
- Handles never cross each other or overshoot the next on-curve point. Use the
  **fewest points that describe the shape** — extra points invite bumps.

## 3. Overshoot

Round and pointed forms must extend past the metric line or they look optically
short. Rule of thumb: **~1.5–2.5% of the reference height**, scaling **up with
weight** and **down for large display sizes**.

At 1000 UPM / cap ~700:
- Round caps (`O C G Q`): **~10–15 u** over cap, and the same under baseline.
- Pointed caps (`A V W`, apex/vertex): **~+3–6 more than rounds (~15–20 u)** —
  points need more.
- Lowercase round (`o c e`): **~10–14 u** over x-height and under baseline
  (nearly the cap figure in absolute terms — don't make it timid).
- Flat-topped/flat-bottomed glyphs (`H E z`) get **no** overshoot.

Pick a candidate, render `HOHOHO` / `nono` (step 7), and adjust until the round
and the flat look level. Never ship the table value unchecked.

## 4. Stroke contrast, stress, and modulation

- **Stress axis (decide in step 1).** *Vertical stress*: round strokes thinnest
  at 12 & 6 o'clock (geometric, modern). *Angled/humanist stress*: thinnest at
  ~1–2 & 7–8 o'clock. This single decision governs where every round stroke
  tapers, and getting it absent is exactly what makes an `O` read as a rectangle.
- **Optical thinning (applies even to "monolinear").** Horizontals are drawn
  **~10–15% thinner** than verticals so a nominally single-weight design *looks*
  even (ratio ~0.85–0.90). "Monolinear" describes the intent, not a 1.00 ratio in
  the outlines.
- **Round stems ~2–5% heavier** than straight stems (a round `o` stem next to an
  `n` stem must look equal, so it's drawn slightly fatter).
- **Diagonals:** a single diagonal is a touch heavier than a stem; where
  diagonals meet/cross (`x w`), lighten them so the junction doesn't clot.
- **Round modulation/taper:** even in a monolinear design an `O` is thickest at
  the side extrema and thins toward the top/bottom joins — draw the taper. A
  constant-width ring is the rectangle-mistake wearing a curve.
  - **NOT THIS:** an `O` with flat, straight vertical sides and rounded corners
    (a rounded rectangle / stadium). Flat sides on an `O` are a **failure, not a
    style** — the side *is* the thickest, most-curved part of the stroke, and it
    must actually curve. "Brutalist/display" does not exempt you: `check.py`'s
    washer test fails a round whose outline is mostly straight line. If you catch
    yourself building the bowl as `RRECT − RRECT` (an offset rounded rectangle),
    stop — that is the disguised rectangle failure.

## 5. Spacing — the n/o method — and kerning

Spacing is half of type design. The method derives everything from two glyphs:

- **`n` sets the straight-stem sidebearings.** Its two sides differ: the **left**
  side bearing is the full stem value; the **right** is slightly less because the
  arch pulls in under it.
- **`o` sets the round sidebearing** — measured to the side extremum, **smaller
  than the straight SB but still positive** (~60–85% of it). Round-to-round
  (`oo`) and round-to-straight (`no`) should read as even as `nn`.
- **Negative sidebearings** are only for **overhanging** forms — `T` arms, `f`,
  `r` arm, `V W Y` apex, quotes, sometimes `L P`. An `o` never gets a negative SB
  (that would collide `oo`).
- **Inherit per side** for everything else: `b` = n-left / o-right; `d q p` are
  the mirror/rotations; `c e` = o both sides; `h m u r` = n. Diagonals and caps
  get their own passes.
- **Word space** ≈ a lowercase `i` advance (derive from the spacing, don't guess).
- **Kern only the exceptions** the spacing can't solve — `AV To Yo r. F. LT P.`
  and similar. Prefer **kerning classes/groups** over individual pairs.
- Proof spacing with repeated strings: `nnnn oooo nonon HHOOHO`, plus running
  paragraphs at text size.

## 6. Optical corrections (what "looks right" ≠ "measures equal")

- **Crossbars aren't mathematically centered.** `E F H` middle bar sits slightly
  **above** geometric center; `A` crossbar sits **below** center.
- **Junction thinning (always):** subtract local weight where an arch, bowl, or
  diagonal meets a stem, to kill dark spots (`n`, `b`, `p`, `a`, `v`, `A`). This
  is different from **ink traps** — deliberate notches cut at junctions for
  small-size/newsprint robustness, a stylistic/optical-size choice, not the
  default fix.
- **Round & pointed overshoot** (section 3) is an optical correction, not
  ornament.
- **Rounds and diagonals are drawn heavier** than they'd measure, to look equal
  (sections 4).
- **Weight distribution:** thin the insides of tight junctions before you thin
  the outside silhouette.

## 7. Diacritics, components, anchors

- Build accented glyphs as **base + mark components** joined by **anchors**
  (`top`, `bottom`, `ogonek`, etc.). In UFO, `glyph.anchors` on the base + mark
  auto-generate the `mark`/`mkmk` OpenType features via `ufo2ft`.
- Reuse structural shapes as components (`n`'s arch into `m h`; `o`'s bowl into
  `b d p q c e`). Components keep the family consistent and edits cheap.
- Ligatures (`f_i`, `f_l`) and any non-pair behavior (`liga calt ss01`) go in a
  hand-written `features.fea` referenced from the UFO — kerning/groups compile to
  GPOS automatically, but features do not.
