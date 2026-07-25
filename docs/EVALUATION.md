# Evaluation

Measured with-skill vs unaided-baseline, same model and same font-tooling
environment, so the only variable is the skill. Three realistic prompts, one run
per cell (n=1 — see caveat).

## Prompts

1. **brutalist-caps** (the failure trigger): "I'm doing a gig poster and want a
   chunky brutalist display font. Start me off by drawing the capitals H, O, and
   A so I can see the direction."
2. **geometric-no**: "Design the lowercase n and o for a geometric sans I'm
   starting, and make sure they look consistent together."
3. **humanist-ae**: "Draw a lowercase a and e for a humanist text typeface."

Each run had to produce real artifacts (a build script, a `.ufo`/`.ttf`, a
rendered specimen) and was scored on objective assertions (code-first origination,
Bézier contours not rectangles, overshoot on rounds, named metrics, per-glyph
spacing, verification run).

## Results

| Metric | With-skill | Baseline | Delta |
|---|---|---|---|
| Assertion pass rate | **100%** | 88% | **+12 pp** |
| Wall time | 502s ± 204 | 619s ± **627** | −117s |
| Tokens | 120.8k ± 17k | 111.2k ± **49k** | +9.6k (~9%) |

### Where the win is

The entire pass-rate gap is the **brutalist (underspecified) prompt**:

- **Baseline:** produced an `O` with **no off-curve points** (chamfered/octagonal),
  **no overshoot**, and **no `space` glyph** → `check.py` **FAILED** (exit 1).
- **With-skill:** a genuine Bézier bowl with N/S/E/W extrema, +12 overshoot,
  side-walls heavier than top/bottom, distinct from `A` → `check.py` passed.

On the two well-specified prompts, the capable baseline already drew proper
contours and passed the gate — so there the skill's value is the guaranteed
check + specimen floor, not the shapes.

### The interesting number is variance, not cost

The skill is roughly **cost-neutral** (~9% more tokens, slightly *faster* on
average). The baseline's effort is wildly unpredictable (±627s, ±49k tokens): it
spent ~22 minutes and 166k tokens doing four proof passes on the humanist `a/e`,
yet stopped early with a *failing* font on the brutalist prompt. The skill
converts high-variance ad-hoc effort into **consistent, gated output**.

## The gate has teeth

`scripts/check.py` was validated both directions:

- **Passes** a well-made font (Arial): 0 failures.
- **Fails** a synthetic font that replicates the original mistake (hollow-rectangle
  `O` identical to `D`, no overshoot): flags *no overshoot on `O`*, *`O ≈ D`*, and
  *`O` is only axis-aligned segments — the rectangle-stacking failure*.

## Description triggering

A description-optimization loop (16 queries, 10 train / 6 held-out, 2 iterations)
found **no wording that beat the original**. The trustworthy signal: **all 8
tricky near-misses correctly do NOT trigger** (font pairing, logo wordmark,
`woff2` delivery, Tailwind fallback stack, variable-font debugging, typography
polish, font selection). The positive-side score was degenerate in that harness
(the skill never registered as fired), so it was not used to change the wording.

## Caveats

- **n = 1 per cell.** Three prompts, single runs. Directionally clear (the
  brutalist failure is reproducible and gated), but the variance figures would
  firm up with more prompts and repeats.
- Baselines were run on a strong model; a weaker model would likely show a larger
  gap on the well-specified prompts too.

## Hardening pass — lessons from a failed dogfood (2026-07-25)

The skill's own author then used it to "redo the brutalist font properly" and produced a
crude result the user (rightly) rejected. A four-reviewer LLM-council found it was **the
original rectangle failure in disguise**: rounded rectangles + straight bands, passing the
gate because four cosmetic corner fillets flip the curve check. Key holes, now closed:

- **Rounded-rectangle / washer evasion.** `check.py` gained a detector: a "round" glyph
  whose outline is mostly straight axis-aligned line with curves only at the corners now
  FAILS. (Verified: it fails that font's O/C/G/Q at 77–84% straight, and still passes Arial.)
- **Caps-only skipped spacing.** The flat-advance check only ran on `a–z`; added an
  advance-fit (advance-vs-width correlation) check that runs on caps too.
- **`.ufo` path treated as a pass.** Now exits non-zero (partial, not a gate).
- **Self-graded "done."** Step 7 is now an **independent** critic pass (fresh reviewer,
  rubric, `CRITIC.md`, ≥3 on every dimension) + ≥2 iterations + a "defects I can see" list;
  evaluative self-praise is banned. "Passes check.py" is explicitly a floor, not done.
- **Modular genre as an escape hatch.** The prohibition now names rounded-rects, polygons,
  and bands (not just rectangles/ellipses); modular faces must draw ≥1 genuinely modulated
  curved letter and may not declare the taper away; genre-as-difficulty-avoidance is called
  out. `craft.md` marks flat-sided rounds a failure, not a style.
- **`SKILL.md` overclaimed** a stem-contrast check that didn't exist — corrected.
- **"Sketch" misused** to downgrade a "do it properly" ask — added an explicit "properly"
  tier that forbids that.
