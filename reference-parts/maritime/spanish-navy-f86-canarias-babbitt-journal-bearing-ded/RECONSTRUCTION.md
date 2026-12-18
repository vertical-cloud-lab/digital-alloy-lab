# Propulsion shaft-line bearing shell (lower half) of the frigate Canarias (F-86), Babbitt lining redeposited by wire-laser DED: reconstruction

Lower half of a plain bearing in the propeller shaft line (the paper also calls it a thrust bearing); the shaft runs on the Babbitt layer, which wears first, so the DED lining restores a shell whose cast lining had worn away (S3).

Catalog row `spanish-navy-f86-canarias-babbitt-journal-bearing-ded` in [`../catalog.md`](../catalog.md). Process Wire-laser DED (Meltio) of tin Babbitt on the steel shell, then machined to the bore, material 316L. **Fidelity B**: S3's Figure 1 is a dimensioned drawing: the bore (280.32 mm), body (332.16 mm) and rib (412.36 mm) diameters, the 585 mm length, the 452 mm lined length and the 28 mm flanges come from it. The drawing is schematic (not to scale), and the rib count and width, flange width, bolt holes and notch depth are read off its unscaled 3D view.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spanish-navy-f86-canarias-babbitt-journal-bearing-ded.step` and `spanish-navy-f86-canarias-babbitt-journal-bearing-ded.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Repair and remetalization of naval journal bearings using DED-Lw (Diaz de Baldasano et al.)](https://doi.org/10.1007/s40964-026-01952-w) (Progress in Additive Manufacturing 11:11707-11722, 2026-10) | copyrighted, cited only | the journal version of S3: Babbitt (about 89 Sn, 3 Cu wt%) by DED-Lw, coating about 2 mm, sea trial 88-131 rpm, 46-48 C |
| S2 | [Edison literature summary, more parts (Asia, offshore, repair)](../edison/more-parts-asia-offshore-repair/answer.md) (Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md), 2026-12-17) | search summary (this repo) | table row and paragraph on Canarias; no bearing dimensions |
| S3 | [Repair and remetalization of naval journal bearings using DED-Lw (preprint, version 1)](https://doi.org/10.21203/rs.3.rs-8801170/v1) (Research Square, 2026-03-20) | CC BY 4.0 | Figure 1, a dimensioned drawing: (b) diameters 280.32, 332.16 and 412.36 mm and a 47.44 mm offset; (c) section A-A, lengths 585.00 and 452.00 mm, 28.00 mm, and 170.00, 40.00 and 20.00 mm along the flange; (a) a 3D view of a half shell with outer ribs and bolted split-line flanges. Section 2.1.3: a semi-cylindrical bearing shell from a Santa Maria-class (F-80) frigate; section 3.3: installed aboard F-86 Canarias, ultrasonic (ISO 16811), radial loads, Prussian blue (API 686), sea trial 8 July 2025 at 88-131 rpm, 46-48 C against a 121 C limit |
| S4 | [Edison literature search: published dimensions for grade D maritime parts (wave 6)](../edison/d-grade-part-dimensions/answer.md) (Edison Scientific (this repo), 2026-12-18) | search summary (this repo) | part 8: points to Figure 1 of S1/S3 and lists its numbers |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A repair part: the Babbitt layer is part of the solid. The steel half shell runs the full 585 mm with a 23.9 mm wall (332.16 mm outside, 284.32 mm bore under the lining), four outer ribs to 412.36 mm and 28 mm split-line flanges with bolt holes and a notch 170 mm from one end. The 2 mm Babbitt lining covers the central 452 mm and is machined to the 280.32 mm bore (S3 Fig. 1). Volume the DED head deposited: the lining, about 401 cm3 (about 3.0 kg at 7.4 g/cm3), plus machining stock (not given).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 280.32 mm | S3 Fig. 1b: diameter 280.32 mm, the bore (our reading: the finished Babbitt bore after machining) | +-0.5 mm |
| `body_od` | 332.16 mm | S3 Fig. 1b: diameter 332.16 mm (our reading: the shell body's outside, the hatched wall in the end view) | +-2 mm |
| `rib_od` | 412.36 mm | S3 Fig. 1b: diameter 412.36 mm (our reading: the outer ribs seen beyond the section) | +-2 mm |
| `length` | 585 mm | S3 Fig. 1c: overall length 585.00 mm | +-1 mm |
| `lined_length` | 452 mm | S3 Fig. 1c: 452.00 mm (our reading: the Babbitt-lined bore length, centered) | +-5 mm |
| `flange_t` | 28 mm | S3 Fig. 1c: 28.00 mm (our reading: thickness of the split-line flanges) | +-2 mm |
| `babbitt_t` | 2 mm | S3 section 2.1.3: coating about 2 mm thick before final machining | +-0.5 mm |
| `flange_r` | 236 mm | est.: outer edge of the split-line flanges, from their proportion to the ribs in S3 Fig. 1b (the drawing is not to scale) | +-15 mm |
| `n_ribs` | 4 count | est.: ribs counted in S3 Fig. 1a's 3D view | +-1 |
| `rib_w` | 30 mm | est.: rib width (not dimensioned in S3) | +-10 mm |
| `notch_x` | 170 mm | S3 Fig. 1c: 170.00 mm from the end to the flange feature (our reading: a notch in each flange) | +-5 mm |
| `notch_w` | 40 mm | S3 Fig. 1c: 40.00 mm (our reading: the notch width) | +-5 mm |
| `notch_d` | 15 mm | est.: notch depth into the flange (not dimensioned) | +-8 mm |
| `n_bolts` | 3 count | est.: holes per flange in S3 Fig. 1a (two near one end, one at the other) | +-1 |
| `bolt_d` | 22 mm | est.: bolt hole diameter (not dimensioned) | +-4 mm |

## What the evidence pins down

- a semi-cylindrical (half) bearing shell of a propulsion shaft line, with a tin Babbitt sliding layer (S3 2.1.3)
- bore 280.32 mm, body 332.16 mm and ribs 412.36 mm in diameter, 585 mm long, lined for 452 mm, 28 mm split-line flanges (S3 Fig. 1)
- lining about 2 mm, deposited from 1.6 mm wire in beads about 2 x 4 mm with 40 % overlap (S3 2.1)
- installed aboard Canarias; sea trial 8 July 2025 at 88-131 rpm, 46-48 C against a 121 C limit (S3 3.3)

## Still guessed

- rib count and width
- flange width, bolt holes and notch depth
- the 47.44 mm offset in Fig. 1b (perhaps a pin or oil hole), not modeled
- the upper half, which S3 does not describe
- **Plausible, not from evidence:** which feature each diameter and length labels (our reading of Fig. 1, stated per dimension)
- **Plausible, not from evidence:** 4 ribs 30 mm wide, the flanges' outer edge at 236 mm from the axis, 3 bolt holes of 22 mm per flange, a 15 mm deep notch
- **Plausible, not from evidence:** material key 316L for the shell (S3 uses AISI 316 as its substrate; the real shell's alloy is not stated separately); the Babbitt (about 7.4 g/cm3) is modeled in the same solid

## Model and FT-1

- Bounding box 585.0 × 472.0 × 205.9 mm, volume 11938.4 cm³ (94910.6 g in 316L by handbook density; 31875.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0534x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0534 (up axis z, height 205.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0476 (up axis z, height 205.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0318 (up axis y, height 472.0 mm)
- Fine features: smallest wall 0.107 mm at 0.0534 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm-thick slice across the wall at the bottom of the shell (2 mm lining, 24 mm shell, 40 mm rib: about 66 x 100 mm) fits T3 and tests the thin lining on a thick backing

## Printing it on FT-1

The shell is about 472 x 206 x 585 mm and about 95 kg in steel, far above FT-1. A full-size 11 mm slice of the wall through a rib fits T3; printing it in one alloy tests only the geometry, not the Sn-Cu Babbitt (which LPBF can't print onto steel anyway).

## Notes

The part is a repair: the Babbitt volume in the solid (the 2 mm lining) is what the Meltio head deposited, replacing the centrifugally cast lining (S3). Canarias (F-86) is a Santa Maria-class (F-80) frigate, which is how S3 identifies the bearing. Material key 316L stands for the steel shell; the Babbitt is lighter, so the mass is slightly high.
