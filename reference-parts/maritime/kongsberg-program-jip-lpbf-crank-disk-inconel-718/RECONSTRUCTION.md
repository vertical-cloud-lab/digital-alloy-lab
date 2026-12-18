# Crank disk, LPBF Inconel 718 (ProGRAM JIP case study, Kongsberg, printed by Aidro): reconstruction

Crank disk of a pitch-changing hub (our reading): the blade foot bolts to it and the off-axis crankpin turns it to change the pitch.

Catalog row `kongsberg-program-jip-lpbf-crank-disk-inconel-718` in [`../catalog.md`](../catalog.md). Process LPBF (Aidro), Inconel 718, material IN718. **Fidelity D**: S1's photo fixes the layout (crankpin stub, collared bore, five threaded and one plain hole, stepped rim) and its proportions, but it gives no size and nothing in the photo has a known size, so the disk is drawn at a size that fits an LPBF plate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-program-jip-lpbf-crank-disk-inconel-718.step` and `kongsberg-program-jip-lpbf-crank-disk-inconel-718.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Oil and gas industry consortium completes two projects to accelerate adoption of AM](https://3dprintingindustry.com/news/oil-and-gas-industry-consortium-completes-two-projects-to-accelerate-adoption-of-am-169056/) (3D Printing Industry, 2020-03-13) | copyrighted, cited only | ProGRAM JIP case study: Kongsberg crank disk, LPBF Inconel 718, printed by Aidro on an EOS M290; photo of the machined disk on a carpet (layout read from it; no object of known size); no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery, laid out from S1's photo of the machined disk: a 180 mm disk 30 mm thick with a stepped rim, a 40 mm crankpin stub 63 mm off axis, a 27 mm central bore in a raised collar, five 12 mm threaded holes (three on an outer arc, two on an inner one) and one 16 mm plain hole. The proportions come from the photo; the size is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 180 mm | est.: sized for an LPBF build plate of about 250 mm; nothing in the S1 photo has a known size | +-35 % |
| `t` | 30 mm | est.: disk thickness, about 0.17 of the diameter in the S1 photo | +-30 % |
| `flange_h` | 4 mm | S1 photo: a narrow step (flange) around the bottom of the rim; size est. | +-2 mm |
| `flange_w` | 3 mm | est.: radial width of the step | +-2 mm |
| `pin_d` | 40 mm | S1 photo: crankpin stub about 0.22 of the disk diameter | +-25 % |
| `pin_h` | 27 mm | S1 photo: stub height about 0.15 of the disk diameter (perspective makes this rough) | +-50 % |
| `pin_r` | 63 mm | S1 photo: stub center about 0.35 of the diameter off the axis, close to the rim | +-15 % |
| `ctr_bore` | 27 mm | S1 photo: central bore about 0.15 of the diameter | +-25 % |
| `collar_d` | 43 mm | S1 photo: raised collar around the central bore, about 0.24 of the diameter | +-25 % |
| `collar_h` | 2 mm | est.: collar height | +-1.5 mm |
| `tap_d` | 12 mm | S1 photo: five threaded holes about 0.07 of the diameter (taken as M14, tap drill 12 mm) | +-3 mm |
| `plain_d` | 16 mm | S1 photo: one plain hole about 0.09 of the diameter | +-4 mm |

## What the evidence pins down

- a crank disk printed in Inconel 718 by LPBF (EOS M290) by Aidro for the Kongsberg case study of the ProGRAM JIP (S1)
- its layout and proportions: an off-axis crankpin stub near the rim, a collared central bore, five threaded holes and one plain hole, a stepped rim (S1 photo)

## Still guessed

- all absolute dimensions
- the thread size
- how it is used
- whether it is a full-size or a reduced-size part
- **Plausible, not from evidence:** the 180 mm diameter and every other absolute dimension
- **Plausible, not from evidence:** the hole positions, read from an oblique photo
- **Plausible, not from evidence:** the function (a crank disk of a CPP hub is our reading)

## Model and FT-1

- Bounding box 179.9 × 179.9 × 57.0 mm, volume 714.3 cm³ (5850.3 g in IN718 by handbook density; 1907.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.199x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.193 (up axis z, height 57.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.199 (up axis z, height 57.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 57.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm-thick slice through the crankpin stub and the central bore (about 108 x 57 mm laid flat) fits T3 and tests an Inconel 718 section

## Printing it on FT-1

180 x 180 x 57 mm with the crankpin stub: the disk does not fit FT-1 whole. A full-size 11 mm-thick slice through the stub and the central bore fits T3; the whole disk fits at about 0.2x on D40.

## Notes

The row suspects this is the same crank-disk design as the WAAM carbon-steel disc (kongsberg-program-jip-waam-crank-disc-carbon-steel); the sources do not say.
