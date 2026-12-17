# Crank disk, LPBF Inconel 718 (ProGRAM JIP case study, Kongsberg, printed by Aidro): reconstruction

Crank disk of a pitch-changing hub (our reading): the blade foot bolts to it and the eccentric crankpin turns it to change the pitch.

Catalog row `kongsberg-program-jip-lpbf-crank-disk-inconel-718` in [`../catalog.md`](../catalog.md). Process LPBF (Aidro), Inconel 718, material IN718. **Fidelity D**: S1 shows photos of a round printed disk and names the alloy and process; it gives no size and the photo has no scale, so a plausible disk is drawn at a size that fits an LPBF plate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-program-jip-lpbf-crank-disk-inconel-718.step` and `kongsberg-program-jip-lpbf-crank-disk-inconel-718.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Oil and gas industry consortium completes two projects to accelerate adoption of AM](https://3dprintingindustry.com/news/oil-and-gas-industry-consortium-completes-two-projects-to-accelerate-adoption-of-am-169056/) (3D Printing Industry, 2020-03-13) | copyrighted, cited only | ProGRAM JIP case study: Kongsberg crank disk, LPBF Inconel 718, printed by Aidro; photos of a round disk; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a 180 mm disk, 30 mm thick, with a 110 mm boss, six M10 bolt holes on an 85 mm circle, a 30 mm eccentric crankpin bore 58 mm off axis and a 24 mm central bore. Illustrative only; no source dimension.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 180 mm | est.: sized for an LPBF build plate of about 250 mm; the S1 photos give no scale | +-35 % |
| `t` | 30 mm | est.: disk thickness | +-30 % |
| `boss_d` | 110 mm | est.: raised boss that the blade foot bolts to | +-25 % |
| `boss_h` | 8 mm | est.: boss height | +-4 mm |
| `bolts` | 6 count | est.: bolts on the boss | +-2 |
| `bolt_d` | 9 mm | est.: M10 tap drill/clearance | +-2 mm |
| `bolt_circle` | 85 mm | est.: bolt circle on the boss | +-12 mm |
| `pin_bore` | 30 mm | est.: eccentric bore for the crankpin | +-10 mm |
| `pin_off` | 58 mm | est.: crankpin offset from the disk axis | +-15 mm |
| `ctr_bore` | 24 mm | est.: central bore (lube or the blade stud) | +-10 mm |

## What the evidence pins down

- a crank disk (a round disk) printed in Inconel 718 by LPBF by Aidro for the Kongsberg case study of the ProGRAM JIP (S1)

## Still guessed

- all dimensions
- its features and how it is used
- whether it is a full-size or a reduced-size part
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** boss and its bolt circle
- **Plausible, not from evidence:** eccentric crankpin bore and a central bore
- **Plausible, not from evidence:** the function (a crank disk of a CPP hub is our reading)

## Model and FT-1

- Bounding box 179.9 × 179.9 × 38.0 mm, volume 793.1 cm³ (6495.3 g in IN718 by handbook density; 2117.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.261x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.261 (up axis z, height 38.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.199 (up axis z, height 38.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 38.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm-thick slice of the disk through the pin bore and the boss (about 110 x 30 mm) fits T3 and tests an Inconel 718 section

## Printing it on FT-1

180 x 180 x 38 mm: the disk does not fit FT-1 whole. A full-size 11 mm-thick slice through the boss and the pin bore fits T3; the whole disk at about 0.26x fits T3.

## Notes

The row suspects this is the same crank-disk design as the WAAM carbon-steel disc (kongsberg-program-jip-waam-crank-disc-carbon-steel); the sources do not say.
