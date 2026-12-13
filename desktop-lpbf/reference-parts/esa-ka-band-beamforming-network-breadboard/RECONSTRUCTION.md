# ESA miniaturized Ka-band beam-forming network breadboard (plausible WR-28 1:4 divider tree): reconstruction

Beam-forming network of a Ka-band phased-array or multi-beam antenna: waveguide power dividers and combiners, printed as one miniaturized block instead of many machined and brazed parts.

Catalog row `esa-ka-band-beamforming-network-breadboard` in [`../catalog.md`](../catalog.md). Process LPBF, material aluminum (assumed). **Fidelity D**: S1 is a study summary with no dimensions or figures; the layout is a plausible unit cell (1:4 divider) in standard WR-28.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`esa-ka-band-beamforming-network-breadboard.step`](esa-ka-band-beamforming-network-breadboard.step), [`esa-ka-band-beamforming-network-breadboard.stl`](esa-ka-band-beamforming-network-breadboard.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Miniaturised Ka Band Beam Forming Networks Using Additive Manufacturing Techniques](https://resilience.esa.int/?p=18496) (ESA, 2021) | copyrighted, cited only (study summary; no figures used) | ESA study of printed Ka-band beam-forming networks (BFN); the breadboard is a printed waveguide network |
| S2 | [WR-28 rectangular waveguide, standard inner size 7.112 x 3.556 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | inner cross-section assumed for Ka band |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Ka band means WR-28 (7.112 x 3.556 mm). A BFN is mostly power dividers; the unit cell drawn is a 1:4 tree of
   H-plane T-junctions with mitered bends, 10 mm output pitch.
2. 0.8 mm walls, 80 mm block, four mounting holes. All plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 7.112 mm | WR-28 inner width (standard, Ka band) | assumed |
| `wr_b` | 3.556 mm | WR-28 inner height | assumed |
| `wall` | 0.8 mm | plausible | +-0.3 |
| `block_len` | 80 mm | plausible | +-30 |
| `out_pitch` | 10 mm | plausible output spacing (about 1 free-space wavelength at 30 GHz) | +-3 |
| `n_out` | 4 count | plausible: a 1:4 divider as the unit cell of a BFN | unknown |
| `flange` | 19 mm | assumed WR-28 flange (UG-599/U-class), 19 mm square, 4 holes | assumed |

## What the evidence pins down

- Ka band and printed (additive) waveguide beam-forming networks are the subject of the ESA study (S1)

## Still guessed

- everything geometric: layout, guide, layers, material, mass
- **Plausible, not from evidence:** WR-28 guide, a 1:4 H-plane T-junction tree, output spacing, wall, block size, mounting holes

## Model and FT-1

- Bounding box 80.0 × 44.7 × 5.2 mm, volume 12.9 cm³ (None g in aluminum (assumed) by handbook density; 34.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.05 (up axis z, height 5.16 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.391 (up axis z, height 5.16 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.26 (up axis y, height 44.71 mm)
- Fine features: none flagged
- Full-size section that fits: the whole divider (80 x 45 x 5.2 mm) at full size on the T3 plate

## Printing it on FT-1

The whole block is 80 x 45 x 5.2 mm and lies flat on the T3 plate at full size (usable area 108 x 47 mm). The 3.6 mm guide height
and 0.8 mm walls are printable on FT-1; a 3.6 mm flat-roof guide bridging 7.1 mm is a mild overhang. RF-wise, Ka
band at 30 GHz needs wall roughness under about 1 um to keep loss low: as printed roughness will be several times that,
so use it for geometry and powder removal tests, and plating or smoothing for RF.
