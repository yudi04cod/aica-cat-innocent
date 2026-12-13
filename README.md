[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/yudi04cod/aica-cat-innocent/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/yudi04cod/aica-cat-innocent/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

# One Image: The Cat Is Innocent

A single-frame visual gag, rendered entirely in code: a plump orange cat
sits primly with its eyes closed in serene, too-calm innocence — while a
tipped milk jug, a big white puddle, and a bold trail of milky pawprints
lead straight to its one milk-dipped paw. A milk moustache drips from its
chin. No caption: the pawprint trail carries the whole joke, readable at
thumbnail size.

## Run

```sh
python3 main.py
```

Python 3 standard library only — no Pillow, no network. `main.py` contains
its own tiny supersampled rasteriser (scanline polygon/ellipse fills, thick
lines) and a PNG encoder built on `zlib` + `struct`. It writes a
deterministic 1024×1024 PNG (byte-identical on every run, well under 1 MiB)
to `/output/entry.png`, falling back to `./output/entry.png` when `/output`
is not writable.

Referral code: 38m33ybw
