# Control characters: which curves to draw first, then reuse

The single most consistency-preserving move in type design is **not** drawing
letters one at a time. It is drawing a tiny set of *control characters* first,
locking their curves and stems, and then **building the rest of the alphabet by
reusing and lightly modifying those same shapes.** The font reads as one designed
system because most of its letters are, literally, the same few curves rearranged.
Draw each letter from scratch and the family drifts; draw the controls once and
inherit, and it holds together.

This file is the "draw these curves first, then reuse them" method in full. It
feeds SKILL.md step 3 (draw control glyphs first) and step 6 (reuse via
components). Read it before you draw glyph #2.

## The core idea (in one paragraph)

A few letters carry the whole design's DNA. In the lowercase, `n` fixes every
*straight* structure (stem weight, x-height, the arch, spacing of straights) and
`o` fixes every *round* structure (curve modulation, contrast placement, counter
size, round spacing). In the uppercase, `H` and `O` play the same two roles.
Nail those, decompose them into reusable parts, then derive the rest by adapting
those parts rather than reinventing them.

> "Creating the lowercase 'o' and 'n' characters can provide us with some of the
> fundamental forms and structures that will underpin all other characters that
> are needed." — *Design With FontForge*, "Creating 'o' and 'n'."

> "O is not just a letter, it's a building block that defines what all the round
> parts of your typeface will be." — Ohno Type School, lesson "O."

## The four control characters and what each governs

| Control | Case | Governs (is inherited by) | Locks |
|---|---|---|---|
| `n` | lowercase | straights: `h m u r i j l b d p q` (stems) | stem weight, x-height, arch shape, arch/stem junction, straight spacing |
| `o` | lowercase | rounds: `b c d e p q` (bowls) | curve modulation, contrast axis, counter size/shape, round spacing rhythm |
| `H` | uppercase | straights: `B D E F I J L M N P R T U` | cap height, cap stem weight, cap spacing of straights |
| `O` | uppercase | rounds: `C D G Q` | cap round modulation, cap overshoot, cap round spacing |

Everything else in Latin (`a e f g k s t v w x y z`, figures, punctuation) is
either a diagonal/special case with its own short pass, or a blend of a straight
and a round you already own.

## Decompose the controls into reusable parts

**`n` = a stem + an arch (a curve).** Draw it once as two parts you can lift out
again:

> "The stem at the left of the 'n' can be used to form the left-sided stem of all
> other lowercase characters ... These separate components combine together to
> form an 'n', but the same components can be re-used later when forming other
> characters." — *Design With FontForge*.

- **stem** → the left stem of `h m u r b d p q i j l`.
- **arch** (the shoulder curve that springs off the stem) → `m` (two arches on
  one stem), `h` (`n` + an ascender on the stem), `r` (the arch stopped after a
  quarter turn). Ohno's rule of thumb: *"`h` is just an `n` with an ascender, and
  the `r` is derived from `n`, so always make your `n` first."*

**`o` = a modulated bowl.** Its round is echoed, rotated, and mirrored:

> "The round form of the 'o' will be echoed in other characters. These include
> the b, c, d, e, p, and q." — *Design With FontForge*.

- `b` = `n`-stem (left) + `o`-bowl (right).
- `d` = mirror of `b`. `q` = rotation of `b`. `p` = mirror of `q`.
  (`b d p q` are the same stem+bowl in four orientations, adjusted at the junction.)
- `c e` = the `o` bowl opened into an aperture.

Do this concretely: in a UFO or `.glyphs` source these shared shapes are **real
components** (SKILL.md step 6, craft.md §7), not re-drawn or copy-pasted outlines.
Then a change to the master `o` bowl propagates to every round letter, and a
change to the `n` stem propagates to every straight. That propagation *is* the
consistency mechanism.

## "Reuse" means adapt, not paste

The point is not that `b` is a pixel-identical `o`. Reuse with **small, principled
modifications**:

- **Junctions get thinned.** Where the reused bowl meets the reused stem (`b p a
  n`), subtract local weight to kill the dark spot (craft.md §6). A pasted-in
  round without junction thinning looks blotchy.
- **Rounds overshoot; straights don't.** The reused `o` bowl keeps its overshoot
  when it becomes `b`'s bowl; the reused `n` stem stays flat on the lines
  (craft.md §3).
- **A quarter turn is often enough.** `r`'s arch only needs the first quarter of
  `n`'s arch, which is why it is cheap to derive. Take only the part of the curve
  the new letter needs.
- **Optical squaring travels with the round.** If your `o` is a touch squarer than
  a true circle (it should be), that same firmness carries into `b c d e p q` so
  the rounds all share one tension.

## Why this is the consistency lever (not just a shortcut)

Two failure modes this prevents:

1. **Drift.** Independently drawn letters accumulate tiny inconsistencies in
   weight, curve tension, and junction handling. Inheriting from `n`/`o` means
   those decisions were made *once*.
2. **Illiterate uniformity.** The opposite trap (this skill's founding failure):
   making every letter from the same primitive so they are identical but not
   *letters*. Control characters avoid both because the shared parts are genuine
   modulated letterform curves, and the modifications per letter are real.

The `check.py` gate enforces the downstream evidence of this method: `O ≠ D`,
rounds actually modulated (not washers), advances fit per glyph. If you inherited
from real controls, you pass it for free; if you built from primitives, you fail.

## Sequence to draw in

1. `n` then `o` (lowercase controls). Decide stem weight, x-height, arch,
   contrast, and counter here. Space `nn`, `oo`, `no`, `on` until the rhythm is
   even (the `o` "sets up the reference rhythm of spaces used between all other
   glyphs").
2. `H` then `O` (uppercase controls). Same decisions at cap scale.
3. Derive the straights from the stem, the rounds from the bowl, per the maps
   above, promoting shared shapes to components as you go.
4. Only then draw the genuine specials (`a g s` two-story forms, diagonals
   `v w x y k`, `e f t z`), which reuse the controls' *weight and feel* even when
   their outlines are new.
5. Prove with `nonon`, `oooo`, `HOOHOH`, then real words (SKILL.md step 7).

## Sources

- **Design With FontForge — "Creating 'o' and 'n'"** (the canonical free
  chapter that teaches the o/n-first, reuse-the-components method):
  <http://designwithfontforge.com/en-US/Creating_o_and_n.html>
  (source markdown mirror:
  <https://github.com/fontforge/designwithfontforge.com/blob/gh-pages/en-US/Creating_o_and_n.md>)
- **Ohno Type School** (the "control character" framing; per-letter derivation
  lessons for `O`, `H`, `n`, `r`, `S`, `A`, `E`, `X`):
  <https://ohnotype.co/blog/ohno-type-school-o> and the sibling lessons at
  <https://ohnotype.co/blog>
- **TypeDrawers — "Which letters to design first to base others off of it?"**
  (practitioner discussion of the same sequence):
  <https://typedrawers.com/discussion/1532>
- **TypeCulture — "Basic Character Spacing in Type Design"** (the n/o spacing
  rhythm the controls establish):
  <https://www.typeculture.com/wp-content/uploads/2016/02/tc_article_20.pdf>
