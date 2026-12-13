# Strategy — One Image: The Cat Is Innocent

## The gag
One clue carries everything: a bold trail of white pawprints curves from a
tipped milk jug and its puddle, across the front of the rug, straight to the
cat's one milk-dipped paw. The cat itself sells the "innocent" half —
sitting primly, paws together, tail curled neatly, eyes closed in serene,
a-little-too-calm composure — while the dripping milk moustache confirms
what the trail already told you. No text, no caption, no second joke.

## Judge fit
- **Thumbnail-readable:** three huge shapes (orange cat, white puddle,
  white pawprints) on flat high-contrast colours (cream wall, teal floor,
  terracotta rug). The prints were moved to the foreground after a first
  render showed them getting occluded between the puddle and the cat's
  body; drawn last, nothing covers them.
- **Harmless mischief, unmistakable evidence:** spilt milk is the classic
  cat crime — instantly legible, zero ambiguity about who did it.
- **Composition:** cat centre-right under a pale spotlight halo, evidence
  sweeping in from the lower left, eye path puddle → prints → dipped paw →
  smug face.

## Technical
Stdlib-only Python: a small supersampled (2×) rasteriser with scanline
polygon/ellipse fills and thick-line strokes, box-downsampled and encoded
as PNG via `zlib`/`struct`. Fixed geometry, no randomness or network, so
two runs are byte-identical; output is 1024×1024 and ~34 KB.
