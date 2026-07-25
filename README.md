# type-design skill

A [Claude Code](https://claude.com/claude-code) / Agent skill that makes an AI
agent design typefaces the way a competent type designer would — and stops it
from doing the thing agents reflexively do: **stacking rectangle primitives and
calling it a font.**

> Asked to "make a brutalist font," an agent will happily union a pile of
> axis-aligned rectangles into shapes with exact geometry and illiterate
> letterforms: no curves, no overshoot, no spacing, `O` and `D` identical. That
> is modular block-lettering by accident, not type design. This skill inverts
> the failure: the letters' needs drive the tool, and the work is verified by
> looking at rendered words, not by trusting coordinates.

## What it enforces

- **Genre first** (humanist / geometric / grotesque / slab / modular), which
  fixes the numbers you use downstream.
- **Named metrics** — UPM, cap/x-height, overshoot zones, stem weights, stress
  axis — recorded in the source, not narrated in chat.
- **Bézier contours** with on-curve points at the extrema, **overshoot** on
  rounds/points, and **optical stroke contrast** — never primitives.
- **Code-first origination** (fontTools / UFO → `fontmake`); the GUI is a review
  surface, because you cannot draw a curve precisely through pixels.
- **n/o spacing** before kerning; per-glyph advance widths, never a flat default.
- **A rendered-specimen feedback loop** — judge the shapes in real words, beside
  a reference, at size.
- **An executable gate** (`scripts/check.py`) that mechanically fails the classic
  mistakes so they can't be self-attested.

## Repository layout

```
SKILL.md                     the skill: process, genre table, red flags, gate
references/
  craft.md                   anatomy, béziers/extrema, overshoot, contrast, spacing, optics
  production.md              the code pipeline: UFO -> fontmake; cmap/.notdef/metrics that prevent tofu
  no-code-fallback.md        manual-drawing discipline when code is genuinely unavailable
scripts/
  check.py                   the gate — run on a .ttf/.otf (or .ufo); exits non-zero on failures
  render_specimen.py         renders control words beside a reference font (Pillow)
  draw_o_example.py          minimal worked example: 'o' as two contours with extrema + overshoot
docs/
  EVALUATION.md              measured with-skill vs baseline results
```

## Install

As a personal Claude Code skill (auto-triggers on typeface/font work):

```bash
# copy
cp -R type-design-skill ~/.claude/skills/type-design
# or symlink so edits track the repo
ln -s "$(pwd)/type-design-skill" ~/.claude/skills/type-design
```

Then any request to design, draw, or extend a typeface/glyphs will pull it in.
It deliberately does **not** trigger on choosing/pairing/applying an existing
font, `font-family` CSS, or web-font delivery (`woff2`/`@font-face`).

## Dependencies

The craft guidance is tool-agnostic; the scripts and the recommended pipeline
need Python packages:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

- **Required for the scripts:** `fonttools`, `ufoLib2`, `pillow` (`defcon` if you
  run `check.py` on a `.ufo`).
- **For the full pipeline:** `fontmake` (compile), `fontbakery` (validate),
  `skia-pathops` / `booleanOperations` (overlap removal).

## The gate, quickly

```bash
python scripts/check.py MyFont.ttf
```

Fails on: flat advance widths, `O` not overshooting `H`, horizontal stem ≥
vertical stem, `O ≈ D` (a curve squared into the same box), curved glyphs with no
off-curve points, any glyph that is only axis-aligned rectangles, and missing
`space` / `.notdef` / cmap / vertical metrics. Warnings cover sketch-stage gaps
(no digits/punctuation yet). See `docs/EVALUATION.md` for proof it catches the
real failure and passes a well-made font.

## Provenance

Built spec → adversarial LLM-council review (type designer, font engineer,
skills author, red-teamer) → refine → build, then validated against baseline runs
(see `docs/EVALUATION.md`). Editor-specific computer-use mechanics (e.g. Glyphs
Mini) are intentionally kept out of the skill as tooling-debug notes.

## Related

- **[glyphs-mini-mcp](https://github.com/PetriLahdelma/glyphs-mini-mcp)** — a
  companion MCP server for building/editing `.glyphs` fonts in **Glyphs Mini**,
  which has no Python API or plugin system (so the in-app
  [thierryc/Glyphs-mcp](https://github.com/thierryc/Glyphs-mcp) can't run on it).
  It edits the `.glyphs` file on disk with `glyphsLib` and renders specimen PNGs
  via `fontmake` — the same code-first, render-and-look loop this skill enforces,
  exposed as MCP tools (`add_rectangle` for stems, `add_ellipse` for real bowls,
  `add_component` for reuse, `render_specimen`, `open_in_mini`).

## License

MIT — see [LICENSE](LICENSE).
