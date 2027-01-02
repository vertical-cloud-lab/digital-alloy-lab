# WAAM nickel aluminum bronze propeller blade section, as printed (UK D.E.E.P. project: Enki Marine, Stone Marine Propulsion, DEEP Manufacturing): reconstruction

Demonstrator: a section of a propeller blade printed in NAB by WAAM to show the process for next-generation propellers with lower emissions and radiated noise (S1).

Catalog row `deep-project-waam-nab-propeller-blade-section` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), as printed; partly machined in S1's close-up, material NAB (C95800). **Fidelity D**: no dimension is published; the shape is read from S1's photo and the size is scaled from the welding torch's gas nozzle, which is not at the part's depth.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `deep-project-waam-nab-propeller-blade-section.step` and `deep-project-waam-nab-propeller-blade-section.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [D.E.E.P. project completes WAAM 3D printed marine propeller blade section](https://3dprintingindustry.com/news/d-e-e-p-project-completes-waam-3d-printed-marine-propeller-blade-section-advancing-digitally-enabled-propulsion-systems-251088/) (3D Printing Industry, 2026-04-29) | copyrighted, cited only | NAB blade section by WAAM in a seven-month Innovate UK feasibility project; photo 1 (DEEP Manufacturing): the as-printed section on the robot cell's table, open top showing two cells; photo 2: close-up of the layered and machined surfaces |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Outer and inner lofts between two NACA-type sections (chord 420 mm at the bottom, 575 mm at the top, 16 % thick); the inner loft keeps one wall on the sides and three at the narrow ends, and a web near mid-chord splits the cavity into two cells, as the open top in S1's photo shows. The photo has no known size: the torch's gas nozzle (about 15 px, taken as 22 mm) gives about 1.4 mm/px, so the section is about 430 mm tall and 575 mm across at the top. The nozzle hangs behind the part, so this scale may be off by a third.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `H` | 430 mm | est.: S1 photo 1, about 305 px tall at about 1.4 mm/px, scaled from the torch's gas nozzle (about 15 px, taken as 22 mm); the nozzle is not at the part's depth | +-35 % |
| `c_top` | 575 mm | S1 photo 1: top section about 410 px wide | +-35 % |
| `c_bot` | 420 mm | S1 photo 1: bottom about 300 px wide (the chord grows with height) | +-35 % |
| `t_c` | 0.16  | est.: thickness-to-chord ratio of an inner-radius propeller blade section (the top is seen nearly edge-on) | +-0.04 |
| `wall` | 11 mm | S1 photo 1: the walls at the open top about 8 px thick | +-5 mm |
| `web_x` | 0.45 of chord | S1 photo 1: one internal web near mid-chord divides the section into two cells | +-0.1 |

## What the evidence pins down

- an upright, hollow airfoil-section shell with one internal web (two cells), chord growing with height, printed in NAB by WAAM (S1 photo 1)
- seven-month Innovate UK feasibility project, completed April 2026; next a full-size propeller (S1)

## Still guessed

- size
- section shape, camber and twist
- wall thickness
- **Plausible, not from evidence:** NACA-type symmetric sections (a propeller section is cambered)
- **Plausible, not from evidence:** straight, untwisted taper between two sections
- **Plausible, not from evidence:** size from the torch nozzle (scales every length)

## Model and FT-1

- Bounding box 575.5 × 92.0 × 430.0 mm, volume 4595.5 cm³ (35109.8 g in NAB (C95800) by handbook density; 12270.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.109x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.109 (up axis y, height 92.03 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0529 (up axis y, height 92.03 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0349 (up axis z, height 430.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 108 x 47 x 11 mm slab through the trailing-edge wall and the web fits T3

## Printing it on FT-1

At about 0.58 x 0.43 m the section fits FT-1 only at about 0.1x. A full-size T3 slab across the 11 mm wall and the web compares LPBF NAB with the WAAM walls, including the wall-to-web junction.
