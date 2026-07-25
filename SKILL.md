---
name: type-design
description: >-
  Use when ORIGINATING new letterforms from scratch — designing, drawing, or
  drafting a typeface, font, glyph set, or lettering system. Triggers include
  work in Glyphs / Glyphs Mini / FontForge / RoboFont / Birdfont, files with
  .glyphs / .ufo / .designspace extensions, fontTools / defcon / ufoLib2 /
  glyphsLib / fontmake code, and any request to "make / design / draw a font or
  typeface" even when no tool is named. Enforces genre choice, named metrics,
  Bézier-contour construction with overshoot and stroke contrast, n/o spacing,
  a rendered-specimen feedback loop, and code-first origination — and blocks the
  classic failure of substituting GUI primitives (rectangles/ellipses) for real
  letterform drawing. Do NOT use for selecting, pairing, licensing, or applying
  an EXISTING typeface (font-family CSS, brand fonts, UI copy — that's a
  typography/design-system task), nor for web-font DELIVERY (subsetting,
  @font-face, woff2 — that's a build task).
---

# Type Design

## Why this skill exists

Agents asked to "make a font" reach for whatever primitive is easiest to place
precisely — usually rectangles — union a pile of them, and produce **exact
geometry with illiterate letterforms**: no curves, no overshoot, no spacing,
`O` and `D` identical. That is *modular block lettering by accident*, not type
design. The tool's convenience drove the design. This skill inverts that: the
letters' needs drive the tool, and the work is verified by looking at rendered
words, not by trusting coordinates.

Two things are separable, and you need both: the **craft** (contours, metrics,
overshoot, spacing, optical correction) and the **production path** (how the
outlines actually get made). Getting the craft right in a technically broken
file, or a technically clean file full of rectangles, both fail.

## First: scope the request (don't over-produce)

- **Novelty / display / one word / "just something quick"** → run the *minimum*
  path: pick a genre, set metrics, draw the requested glyphs as real contours,
  space them, render a specimen, stop. Skip masters, full character sets, and
  kerning classes. Say plainly it's a sketch.
- **Ship-quality / a real family / "a usable font"** → run the full process
  below, and set honest expectations (see *Reality check*).
- **"Do it properly" / "make it good" / redo-after-a-sketch-was-rejected** → this
  is NOT the sketch path, even if the final scope is small (e.g. caps-only). Run
  the full process with the independent critic and the full Definition of done.
  The *Reality check* covers your curve-**judgment** limits only; it is **not**
  permission to skip spacing, components, or iteration, which are mechanical and
  within reach regardless of judgment. Do not quietly downgrade a "properly" ask
  back to "sketch."

Match effort to the ask. A poster header does not need a `.designspace` — but
"redo it properly" is a request for real work, not a smaller sketch.

## The process

Work in this order. Each step must leave a **checkable artifact**, not a claim.

1. **Choose genre + intent, and write it down.** Humanist, geometric, grotesque,
   slab, or modular/display. This is not decoration — it fixes the numbers you
   use in steps 2 and 4. Record it in a `DESIGN.md` (or the source header) with
   the genre's parameters from the table below.

2. **Set the metric system as named values.** UPM (1000 default), cap height,
   x-height, ascender, descender, baseline; **overshoot** for rounds and points;
   **vertical and horizontal stem weights** and their **contrast ratio**;
   **stress axis** (see table). Put these in the font source, not just prose —
   `check.py` reads them back.

3. **Draw control glyphs first:** `n o H O` **plus one diagonal (`v` or `A`) and
   one bowl-on-stem (`b` or `p`).** These surface the problems that matter
   (arch/stem junctions, diagonals, round modulation). Lock proportion, weight,
   and spacing on this set before expanding. Also draw a control word (`adhesion`,
   `HAMBURGEVONS`). **`n` and `o` are drawn first for a reason: they carry the
   font's DNA and every other letter reuses their parts.** `n` = a stem + an arch
   that become the straights (`h m u r b d p q`); `o` = a modulated bowl that
   becomes the rounds (`b c d e p q`); `H`/`O` do the same at cap scale. Draw the
   controls once, promote the shared shapes to components (step 6), and derive the
   rest by adapting them rather than redrawing. This inheritance, not per-glyph
   care, is what keeps a family consistent. See `references/control-characters.md`
   for the full which-curves-first + reuse map and sources.

4. **Choose origination method — default to code.** Glyphs Mini and other GUIs
   have no reliable way for you to place Bézier points precisely (Glyphs Mini has
   no scripting API at all), and hand-nudging pixels is exactly what produced the
   original failure. So **originate outlines as coordinates in code** (UFO via
   `fontTools`/`defcon`/`ufoLib2`, or `.glyphs` via `glyphsLib`), computing
   on-curve points **at the curve extrema (N/S/E/W)** analytically. Open a GUI
   only to *review* a rendered file. Fall back to manual GUI point-placement
   **only** if code execution is truly unavailable here — and if so, read
   `references/no-code-fallback.md` first. See `references/production.md` for the
   exact pipeline and the worked `o` example in `scripts/draw_o_example.py`.

   > **Code precision is not shape quality.** Typing exact coordinates is
   > *easiest* for axis-aligned boxes — so it will pull you straight back to
   > programmatic rectangles, the same failure in a new medium. The genre
   > parameters (curves, stress, modulation) and the specimen render (step 7)
   > are what keep you honest.

5. **Space with the n/o method, then kern the exceptions.** `n` fixes the
   straight-stem sidebearings (its two sides differ: left = full stem, right
   slightly less under the arch); `o` fixes the round sidebearing (**smaller than
   the straight SB but still positive** — reserve *negative* sidebearings for
   overhanging forms like `T f r V W Y` and quotes). Derive every other glyph
   per-side by inheritance (`b` = n-left / o-right; `c e` = o; `h m u` = n).
   Space caps and figures separately. Set the **word-space** width (≈ a lowercase
   `i` advance). Never leave a flat advance on every glyph.

6. **Reuse via components.** Shared shapes (arches `n→m→h`, bowls `b→d→p→q`,
   accents on bases via anchors) are UFO/`.glyphs` components, not re-drawn or
   copy-pasted outlines. This is the mechanical form of the control-character
   method (step 3, `references/control-characters.md`): the `n` stem/arch and the
   `o` bowl are the masters; edits to them propagate to every straight and round.

7. **Render a specimen, then get an INDEPENDENT critique — you cannot grade your
   own curves.** Rasterize control words + a spacing-diagnostic string (`HOOHOH`,
   `nonon`, `oooo`) + real words + digits/punctuation to PNG
   (`scripts/render_specimen.py`), at text and display size, reversed pass
   included, **beside a named reference font at the same cap-height.** Then
   **dispatch a fresh reviewer** (a subagent given ONLY the specimen + reference,
   never the build code or your rationale) to score a fixed rubric 1–5:
   modulation (bowls curved, not washers), proportional consistency, spacing
   rhythm, distinctiveness (`O`/`D`/`Q`/`C`), junction cleanliness, and "drawn vs
   constructed-from-primitives." Write it to `CRITIC.md`. Any dimension below 3
   routes back to steps 4–5. Iterate **at least twice** with a *materially
   different* specimen and a written note of what each pass changed. If you
   cannot name changes you made after looking, you did not look.

8. **Verify and export.** Run `python scripts/check.py <compiled .ttf>` — it must
   exit 0. It fails on what self-attestation hides: rounded-rectangle/"washer"
   rounds (mostly-straight outline with curves only at corners), advances not fit
   to glyph widths (caps or lowercase), `O` not overshooting `H`, `O ≈ D`, purely
   axis-aligned rectangles, and missing `space` / `.notdef` / cmap / vertical
   metrics. **The gate is a FLOOR, not a pass to "done"** — it cannot see rhythm,
   proportion, or overall quality; that is what step 7's independent critic is
   for. (Run it on the compiled `.ttf`; the `.ufo` path is partial and exits
   non-zero on purpose.) Then compile with `fontmake` and validate with
   `fontbakery check-universal`.

## Genre → parameters (these numbers get *used*, in steps 2 and 4)

| Genre | Stress axis | Contrast (H stroke ÷ V) | Aperture | Terminals | Notes |
|---|---|---|---|---|---|
| Geometric | Vertical (thins at 12/6) | ~0.85–0.95 | Closed, circular `o` | Blunt/flat | `a g` often single-story; near-monolinear |
| Humanist | Angled (~1–2 & 7–8 o'clock) | ~0.70–0.85 | Open | Flaring/calligraphic | Two-story `a g`; warmest |
| Grotesque/Neo | Vertical, slight | ~0.80–0.90 | Semi-open | Cut horizontal | The Helvetica/Univers family space |
| Slab | Vertical | ~0.90–1.0 + heavy serifs | Semi | Rectangular serifs | Serifs are structural, bracket or not |
| Modular/Display | Declared per design | Declared | Declared | Declared | **Still a designed system** — see below |

**"Monolinear" ≈ contrast 1.0 in intent, but you still draw horizontals ~10–15%
thinner so they *look* equal, round stems ~2–5% heavier than straight stems, and
you still taper round strokes (an `O` is thickest at the side extrema, thinning
toward the top/bottom joins). A constant-width ring reads as a washer, not a letter.**

### Modular / "brutalist" is not a loophole

A modular face is a *designed system*, not "I unioned rectangles." If you go
modular you must still: (a) define a named **stroke module** and derive shared
shapes as real **components**; (b) keep **overshoot-equivalent**; (c) keep letters
**distinct** (`O ≠ D`, `O ≠ 0`); (d) pass the specimen and `check.py`; and
(e) **draw at least one genuinely curved letter (`O` `C` `S`) as a modulated
stroke** — thickest at the side extrema, thinning to the top/bottom joins — that
passes `check.py`'s washer test. You may **not** declare the taper away in
`DESIGN.md`; "display face" is not an exemption from drawing a curve.

**A rounded rectangle is a rectangle.** Corner radii are not letterform curves;
a flat-sided ring is a washer, not a round. **Originating letters by placing and
Boolean-unioning primitives of ANY kind — rectangles, ellipses,
rounded-rectangles, triangles/polygons, or parallelogram "bands" — is prohibited
in every genre, brutalist included.** `check.py` now fails a "round" glyph whose
outline is mostly straight line with curves only at the corners. That is the
original failure wearing a disguise, and it is exactly the trap this skill's own
author fell into.

**Genre choice is not difficulty avoidance.** Modular/Display is the one genre
with no externally-checkable numbers, so reaching for it to dodge real curves and
diagonals is a tell. In `DESIGN.md`, state what the genre lets you avoid and
confirm you chose it for the design, not for ease. Choosing it does not lower the
bar; the modulation, junction-thinning, and contrast rules in `craft.md` still
apply.

## Red flags — a pre-flight check before each glyph and each tool call

Re-scan this list against *what you are about to do right now*. It is an
interrupt, not background reading.

- **About to open a rectangle/ellipse/primitive dialog to build a round or
  diagonal letter** → stop; draw a contour with points at the extrema. Primitives
  never originate letters.
- **About to call a glyph done and its round/pointed extrema sit exactly on
  cap/x-height/baseline** → add overshoot first.
- **About to start the next glyph and the last few share one advance width** →
  run a spacing pass now, not later.
- **About to judge a glyph as the only thing on the canvas** → type it into a
  control word and judge it there; never approve a glyph in isolation.
- **About to draw glyph #2 without a written genre, named metrics, and stem
  weights** → do steps 1–2 first.
- **Every stroke so far is one uniform width with square junctions** → apply the
  contrast + junction thinning the genre calls for.
- **You picked an overshoot/contrast number from a table and never looked at the
  rendered result** → render and compare; the number is a starting point to tune
  by eye, never a value to ship unchecked.
- **The only surface available is a GUI/computer-use session with no code** →
  this is the setup that caused the original failure. Confirm you truly cannot
  shell out to `fontTools`; if you genuinely cannot, use slow pen-tool point
  placement and do **not** open a primitives dialog under time pressure.

## Definition of done

`check.py` exiting 0 is **necessary, not sufficient** — that is the trap that
shipped a font of rounded rectangles as "good." Done requires ALL of:

- `scripts/check.py` on the **compiled `.ttf`** exits 0 (structural + shape gate).
- `CRITIC.md` exists: an **independent** reviewer scored the specimen and every
  rubric dimension is ≥ 3 (step 7). You did not grade your own curves.
- **≥ 2 specimen iterations**, each with a written note of what changed and why.
- A **"defects I can see" list of ≥ 3** concrete problems in the current result,
  with what you did about each. A defect list of zero is itself the red flag.
- `DESIGN.md` records genre + metrics + decisions, and states scope explicitly
  (e.g. "uppercase-only, lowercase deferred").
- For anything shipping: `fontmake` compiles and `fontbakery check-universal`
  passes its mandatory checks.

**Report honestly.** Do not use evaluative adjectives about your own output
("good", "professional", "a world apart") — state concrete limitations and the
specific glyphs that need a human designer's eye.

## Guardrails

- **Originality.** Original outlines only. Do not clone or trace a named existing
  typeface, reuse another font's coordinates, or use a trademarked family name.
  Font software and family names are protected.
- **Reality check.** An agent drawing type unaided is unlikely to reach
  professional quality — it cannot fully see a curve. Say so. For anything real,
  recommend human review by someone who reads curves, or licensing an existing
  font. This skill makes the work *competent and technically sound*, not a
  substitute for a type designer.

## Non-goals (say so, don't silently half-ship)

Italics, hinting, and non-Latin scripts are out of scope unless asked — name them
as deferred rather than shipping a "font" that breaks outside `a–z 0–9` + basic
punctuation.

## References

- `references/control-characters.md` — which curves to draw first (`n o H O`) and
  the full reuse map: decompose the controls into a stem + arch + bowl and derive
  the rest by adapting them. The consistency lever. Read before step 3. Sourced
  from Design With FontForge and Ohno Type School.
- `references/craft.md` — anatomy, Bézier/extrema discipline, overshoot &
  contrast numbers, the full n/o spacing method, optical corrections, diacritics.
- `references/production.md` — the exact code pipeline (UFO → `fontmake`), cmap /
  `.notdef` / metrics that prevent tofu, overlap/winding/extrema handling,
  validation. Read this before step 4.
- `references/no-code-fallback.md` — manual-drawing discipline when code is
  genuinely unavailable.
- `scripts/check.py` — the executable gate (step 8).
- `scripts/render_specimen.py` — specimen renderer (step 7).
- `scripts/draw_o_example.py` — minimal worked example: `o` as two contours with
  extrema + overshoot.
