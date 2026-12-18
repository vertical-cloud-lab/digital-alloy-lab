# Shaft-line journal bearing of the frigate Canarias (F-86), Babbitt lining redeposited by wire-laser DED on an AISI 316 shell: reconstruction

Journal (and thrust) bearing that carries the propeller shaft; the Babbitt layer is the sliding surface and wears first, so the DED lining restores a bearing whose cast lining had failed or aged (S1).

Catalog row `spanish-navy-f86-canarias-babbitt-journal-bearing-ded` in [`../catalog.md`](../catalog.md). Process Wire-laser DED (Meltio), Babbitt on an AISI 316 shell, machined to the bore, material 316L. **Fidelity D**: S1 states the lining (about 2 mm, beads 2 x 4 mm, 40 % overlap) and the shell alloy but not the bearing's size; the 320 mm bore and length are a typical size for a frigate shaft line, drawn as a one-piece bush with flange.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spanish-navy-f86-canarias-babbitt-journal-bearing-ded.step` and `spanish-navy-f86-canarias-babbitt-journal-bearing-ded.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Wire-laser DED remetalization of Babbitt shaft-line bearings, frigate Canarias (F-86)](https://doi.org/10.1007/s40964-026-01952-w) (Progress in Additive Manufacturing 11:11707-11722 (Spanish Navy, Meltio and research partners), 2026-10) | copyrighted, cited only | Babbitt (about 89 Sn, 3 Cu wt%) on an AISI 316 shell, coating about 2 mm, beads about 2 x 4 mm with 40 % overlap, 1.6 mm wire; sea trial 88-131 rpm, bearing 46-48 C (limit 121 C) |
| S2 | [Edison literature summary, more parts (Asia, offshore, repair)](https://doi.org/10.1007/s40964-026-01952-w) (Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md), 2026-12-17) | search summary (this repo) | table row and paragraph on Canarias; no bearing dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A repair part: the Babbitt layer is part of the solid. The shell (AISI 316) is a bush of 320 mm bore with a 30 mm wall and a bolted flange; inside it the finished Babbitt lining is a 2 mm sleeve (S1), with an axial oil groove at the top and a radial feed hole. Volume deposited by the DED head: the 2 mm lining sleeve, about 647 cm3 (about 4.8 kg at 7.4 g/cm3), plus machining stock (S1 does not give it). The bearing is not drawn split because S1 does not say.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 320 mm | est.: finished bore of a frigate shaft-line bearing; shaft about 300 mm for a 4 MW-class twin-shaft frigate at 88-131 rpm (S1 gives the speeds only) | +-25 % |
| `length` | 320 mm | est.: L/D about 1 for a slow-speed Babbitt journal bearing | +-25 % |
| `babbitt_t` | 2 mm | S1 text: coating about 2 mm thick (finished lining after machining, our reading) | +-0.5 mm |
| `shell_t` | 30 mm | est.: AISI 316 shell wall under the lining | +-10 mm |
| `flange_od` | 520 mm | est.: mounting flange of the shell | +-20 % |
| `flange_t` | 30 mm | est.: flange thickness | +-10 mm |
| `n_bolts` | 8 count | est.: bolts on the flange | +-2 |
| `bolt_d` | 26 mm | est.: M24 clearance | +-2 mm |
| `oil_groove_w` | 24 mm | est.: axial oil distribution groove in the lining at the top | +-8 mm |
| `oil_port_d` | 16 mm | est.: lube oil feed hole through the shell | +-4 mm |
| `bead_h` | 2 mm | S1 text: beads about 2 mm high | +-0.2 mm |
| `bead_w` | 4 mm | S1 text: beads about 4 mm wide, 40 % overlap | +-0.3 mm |

## What the evidence pins down

- a plain journal bearing of the shaft line: a steel shell with a thin tin Babbitt sliding layer (S1)
- the lining is about 2 mm thick, laid in beads about 2 mm high and 4 mm wide with 40 % overlap from 1.6 mm wire (S1)
- sea trial July 2025 at 88-131 rpm, 46-48 C against a 121 C limit (S1)

## Still guessed

- bearing bore, length and shell geometry
- whether the real bearing is split
- oil groove layout
- **Plausible, not from evidence:** bore 320 mm, length 320 mm, shell wall, flange and bolts (S1 gives none)
- **Plausible, not from evidence:** axial oil groove and the feed hole
- **Plausible, not from evidence:** shell material 316L stands for AISI 316; the lining (89 Sn, 3 Cu Babbitt, about 7.4 g/cm3) is modeled in the same solid

## Model and FT-1

- Bounding box 519.7 × 519.8 × 320.0 mm, volume 14059.7 cm³ (111774.4 g in 316L by handbook density; 37539.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0469x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0344 (up axis z, height 320.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0469 (up axis z, height 320.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.04 (up axis z, height 320.0 mm)
- Fine features: smallest wall 0.0938 mm at 0.0469 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.75 mm at 0.0469 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm axial slice of the lining and shell wall (about 110 mm of the 320 mm arc) fits T3 and tests a 2 mm Babbitt-thin wall on a steel backing

## Printing it on FT-1

The bearing is 520 x 520 x 320 mm, far above FT-1. A full-size 11 mm-thick slice of the wall, an arc of the lining (2 mm) and shell (30 mm), fits T3; printing it in a single alloy only tests the 2 mm wall and thin sliding layer, not the Sn-Cu Babbitt (which LPBF cannot print on steel anyway).

## Notes

The part is a repair: the Babbitt volume in the solid (the 2 mm sleeve) is what the Meltio head deposited, redone from the centrifugally cast lining (S1). Material key 316L stands for the AISI 316 shell; the Babbitt (about 7.4 g/cm3) is lighter, so the mass is slightly high.
