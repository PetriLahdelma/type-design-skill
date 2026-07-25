# No-code fallback (GUI-only, computer-use)

Read this **only** when you genuinely cannot run Python/`fontTools` in this
environment and must draw in a GUI (e.g. driving Glyphs Mini via computer-use).
This is the exact situation that produced the original rectangle-stacking
failure, so the discipline here is strict.

**First, be sure.** Confirm you truly have no shell before accepting this path —
code origination (see `production.md`) is almost always available and always
better. If a shell exists, use it; generate the source and open the GUI only to
review.

## Hard rules when drawing by hand

- **Never open a rectangle/ellipse/primitives dialog to originate a letter.**
  Not for curves, not for diagonals, and not "just this one straight-sided
  glyph." Building letters by placing and unioning primitives is the failure this
  skill exists to prevent — in every genre, brutalist included.
- **Use the pen/draw tool.** Place on-curve points at the four extrema (N/S/E/W)
  of each curve; drag handles horizontal at top/bottom, vertical at the sides.
- **Enter coordinates numerically, not by pixel-eye.** Use the editor's info
  panel to set exact node X/Y and sidebearings. Do not trust pixel dragging for
  final positions.
- **Overshoot, contrast, spacing still apply** — they are not optional just
  because you're drawing by hand. See `craft.md`.
- **Still render and look.** Export or screenshot real words (`adhesion`,
  `nonon`, `HHOOHO`) at size and judge the shapes; never approve a glyph in
  isolation on the canvas.

## Glyphs Mini specifics (kept minimal)

Glyphs Mini has **no scripting API, macro panel, or plugin system** — that is
precisely why hand-driving it is fragile and code is preferred. It is a fine
surface for a **human to review** a generated file and nudge spacing/kerning, and
a poor surface for an agent to originate outlines.

> The detailed, brittle computer-use mechanics (info-box field-focus quirks,
> arrow-key nudge increments, key-repeat drop behaviour) are tooling-debug notes,
> not type-design craft. They live in the personal wiki, not in this skill. If
> you need them, look there; do not let them tempt you back toward the primitives
> dialog.
