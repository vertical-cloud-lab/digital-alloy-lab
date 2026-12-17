# Duplex 2205 hex bolt made by coaxial wire-laser DED (offshore demonstrator): reconstruction

Fastener for flanged connections in cold, corrosive offshore service; the demonstrator tests whether DED can replace bar-stock machining (S1).

Catalog row `offshore-2205-duplex-bolt-wire-laser-ded` in [`../catalog.md`](../catalog.md). Process DED (coaxial wire and laser beam), material Duplex 2205. **Fidelity D**: the paper and the summary give the alloy, process and test results but no dimension; an M16 x 160 hex bolt stands for the 'narrow, tall bolt'.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `offshore-2205-duplex-bolt-wire-laser-ded.step` and `offshore-2205-duplex-bolt-wire-laser-ded.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [2205 duplex bolt by coaxial wire-laser DED (J. Mater. Eng. Perform. 35:20770-20790)](https://doi.org/10.1007/s11665-025-11152-2) (Springer / ASM, 2026-03) | copyrighted, cited only | abstract: 2205 bolt by wire-laser DED, solution annealing, -46 C Charpy, 6.6x cost against a bar-stock bolt |
| S2 | [Edison Scientific search summary (this repo)](edison/more-parts-asia-offshore-repair/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 5: a narrow, tall bolt |
| S3 | [ISO 4014 / ISO 4017 hexagon head bolts (standard dimensions)](https://www.iso.org/standard/50386.html) (ISO, 2011) | copyrighted, cited only | M16: 24 mm across flats, 10 mm head height, 2 mm pitch |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: hex head (24 mm across flats, 10 mm high, standard M16), a 16 mm shank of 160 mm and a reduced threaded end of 44 mm. The thread helix is not drawn. The paper's geometry was not read.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 16 mm | est.: M16, a common offshore flange bolt size; S2 gives only 'narrow, tall' | +-30 % |
| `L` | 160 mm | est.: length about 10 x the diameter ('tall') | +-40 % |
| `af` | 24 mm | S3: M16 hex across flats | +-1 mm |
| `head_h` | 10 mm | S3: M16 head height | +-1 mm |
| `thread_len` | 44 mm | S3: M16 thread length for L 125 to 200 mm is 2d + 12 = 44 mm | +-5 mm |
| `root` | 13.55 mm | S3: M16 minor diameter (thread root), drawn as a plain reduced cylinder | +-0.3 mm |

## What the evidence pins down

- 2205 duplex bolt by coaxial wire-laser DED, solution annealed, -46 C Charpy tested, about 6.6x the cost of a turned bar-stock bolt (S1, S2)

## Still guessed

- size, thread, head shape
- whether printed vertical, near net shape
- **Plausible, not from evidence:** M16 x 160 hex-head bolt, thread drawn as a plain reduced cylinder (no helix)
- **Plausible, not from evidence:** hex dimensions from ISO 4014 tables

## Model and FT-1

- Bounding box 27.7 × 24.0 × 170.0 mm, volume 35.8 cm³ (279.2 g in Duplex 2205 by handbook density; 95.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.458x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.458 (up axis y, height 24.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.209 (up axis x, height 27.71 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.122 (up axis x, height 27.71 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 15 mm slice of the shank and head (24 mm hex, 16 mm shank) fits D40 as a tensile-bar stand-in; the whole bolt does not fit

## Printing it on FT-1

The bolt is 170 mm tall, far above D40's 15 mm. Print the head and 5 mm of the shank full size on D40 (24 mm wide), or the whole bolt lying down at 0.6x on T3 (about 100 x 15 x 15 mm; 15 mm high is above T3's 11 mm, so scale 0.4x).

## Notes

Operator link is from the search summary and was not confirmed in the paper (see the catalog row).
