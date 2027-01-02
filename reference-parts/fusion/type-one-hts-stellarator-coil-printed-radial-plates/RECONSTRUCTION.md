# Type One Energy printed stainless support plates (top and bottom) for a non-planar HTS stellarator coil: reconstruction

Structural plate that holds and positions the superconducting tape of a stellarator coil.

Catalog row `type-one-hts-stellarator-coil-printed-radial-plates` in [`../catalog.md`](../catalog.md). Process Wire DED (WAAM / laser-beam hot-wire), two pieces per plate, welded and machined, material 316L. **Fidelity D**: S3 gives the plates' role, process, the 2.8 m cable in 1.5 turns, the 10 cm bend radius, the twelve M6 threads and the tolerances, and shows the D-shaped ring plates in fig. 3.4; the overall size, warp, section and grooves are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `type-one-hts-stellarator-coil-printed-radial-plates.step` and `type-one-hts-stellarator-coil-printed-radial-plates.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Stellarator magnets using high temperature superconductors and advanced manufacturing (APS DPP 2022, JM09.10)](https://meetings-archive.aps.org/dpp/2022/jm09/10/) (Type One Energy and partners, 2022) | copyrighted, cited only (read via search summary) | printed non-planar stainless radial plates for a demonstration HTS coil |
| S2 | [High temperature superconductor and 3D additive manufacturing for non-planar stellarator coils (APS DPP 2020, CO08.10)](https://meetings-archive.aps.org/dpp/2020/co08/10/) (Type One Energy and partners, 2020) | copyrighted, cited only (read via search summary) | approach |
| S3 | [Demonstration High Temperature Superconducting Non-Planar Stellarator Magnet with Advanced Manufactured Assemblies (final technical report, ARPA-E DE-AR0001287)](https://www.osti.gov/biblio/2565718) (Type One Energy Group with UW-Madison, MIT PSFC and CFS, 2025-05-02) | US government-funded report (OSTI), cited only | fig. 3.4: CAD of the two plates with the MINOAN coil, the four printed pieces, the finished plates; sec. 3.3: WAAM / laser-beam hot-wire DED, twelve M6x1 threads, +0.25 mm; MINOAN 1.5 turns, 2.8 m, Ic 2150 A at 77 K |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two D-shaped ring plates (straight side, 10 cm corner bends, half-ellipse far side) swept along a non-planar loop as ruled lofts through 96 sections, each with two grooves on the face that meets the other plate, and twelve holes on the outer land. The loop length is set so one turn is about 1.6 m of cable.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `cable_len` | 2800 mm | S3: MINOAN coil wound from 2.8 m of VIPER cable in 1.5 turns | +-0 |
| `bend_r` | 100 mm | S3: bend radii as tight as 10 cm | +-0 |
| `loop_len` | 1600 mm | est.: centerline length of one turn, (2.8 m - ~0.4 m of leads) / 1.5 turns | +-250 |
| `half_h` | 300 mm | est.: half height of the D, set with half_w so one turn is about 1.6 m (S3 fig. 3.4 shape) | +-80 |
| `half_w` | 260 mm | est.: depth of the D's curved side beyond the corner bends (S3 fig. 3.4 proportions) | +-80 |
| `warp` | 40 mm | est.: out-of-plane amplitude of the non-planar loop (two waves per turn) | +-30 |
| `ring_w` | 80 mm | est.: width of each plate's ring (S3 fig. 3.4b proportions) | +-25 |
| `plate_t` | 25 mm | est.: thickness of each plate | +-10 |
| `gap` | 0.5 mm | est.: gap between the plates once clamped | +-0.5 |
| `groove_w` | 12.5 mm | est.: groove for a ~12 mm VIPER cable (S3 mentions an 11-mm-diameter fallback design) | +-2 |
| `groove_d` | 6.5 mm | est.: groove depth in each plate (half the cable, plus clearance) | +-2 |
| `groove_sp` | 16 mm | est.: spacing of the two grooves (1.5 turns put two passes side by side) | +-4 |
| `n_holes` | 12 count | S3: twelve M6x1 threads in the bottom plate, holes in the top plate | +-0 |
| `tap_d` | 5 mm | M6x1 tap drill (threads drawn plain) | +-0 |
| `clear_d` | 6.4 mm | M6 clearance hole in the top plate | +-0.2 |

## What the evidence pins down

- two printed stainless plates clamp a 1.5-turn coil of 2.8 m of VIPER cable (S3)
- bend radii as tight as 10 cm (S3)
- twelve M6x1 threads in the bottom plate, holes in the top (S3)
- plates within +0.25 mm, coil position within +1 mm (S3)

## Still guessed

- the overall size and non-planar shape
- the plate section, groove size and spacing
- **Plausible, not from evidence:** the D outline and its size
- **Plausible, not from evidence:** the out-of-plane warp
- **Plausible, not from evidence:** the ring section and the two grooves
- **Plausible, not from evidence:** where the twelve holes sit

## Model and FT-1

- Bounding box 440.0 × 679.8 × 130.5 mm, volume 5980.5 cm³ (47545.3 g in 316L by handbook density; 15968.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0843x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0843 (up axis z, height 130.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0527 (up axis z, height 130.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0306 (up axis z, height 130.5 mm)
- Fine features: smallest wall 0.295 mm at 0.0843 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.421 mm at 0.0843 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab across one plate's ring (both grooves), full size

## Printing it on FT-1

About 440 x 680 x 140 mm, far beyond FT-1. The features to test are the two cable grooves and the 3.5 mm land between them: an 11 mm slab across one plate's ring fits T3 at full size.
