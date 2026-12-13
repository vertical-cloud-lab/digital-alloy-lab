# Intuitive Machines Nova-C VR900 main engine: EBAM refractory upper nozzle section (envelope model): reconstruction

Upper section of the nozzle of the VR900 LOX/liquid-methane main engine of Intuitive Machines' Nova-C lander, the engine that braked IM-1 'Odysseus' to the first US lunar landing since 1972 (February 2024). Sciaky built it by EBAM wire deposition in a refractory alloy in about 16 h; it sits between the engine's chamber/throat and the lower nozzle (S1, S2).

Catalog row `intuitive-machines-nova-c-engine-nozzle-upper` in [`../catalog.md`](../catalog.md). Process DED-wire-EB (EBAM), material C103. **Fidelity D**: the role (upper section of the descent engine nozzle), refractory alloy, EBAM process and 16 h build are stated (S2), but no dimension is published; the section is sized from a throat derived from an assumed 900 lbf thrust and 1.2 MPa chamber, between plausible area ratios 6 and 20.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`intuitive-machines-nova-c-engine-nozzle-upper.step`](intuitive-machines-nova-c-engine-nozzle-upper.step), [`intuitive-machines-nova-c-engine-nozzle-upper.stl`](intuitive-machines-nova-c-engine-nozzle-upper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal Engine Nozzle 3D Printed for Intuitive Machines' Lunar Mission](https://3dprint.com/310466/metal-engine-nozzle-3d-printed-for-intuitive-machines-lunar-mission/) (3DPrint.com, 2023) | copyrighted, cited only | photo; three upper sections made, two for hot fire (page refused the runner) |
| S2 | [Intuitive Machines Lands on the Moon Using Sciaky EBAM-Made Part (press release)](https://sciaky.com/news/press-releases/ebam-part-lands-on-moon-with-intuitive-machines) (Sciaky, 2024-02) | copyrighted, cited only (search summary) | upper section of the main engine nozzle in a refractory alloy, built in about 16 h by EBAM; two more sections for hot-fire testing; met expectations in flight |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Throat: At = F / (Cf Pc) with F = 900 lbf (read from the VR900 designation), Pc = 1.2 MPa and Cf = 1.85, all
   estimates: about 48 mm.
2. The printed section is assumed to run from area ratio 6 to 20 with a bell-like wall whose angle falls from 28 to
   14 deg; that sets its length (about 124 mm).
3. Flanges, wall and alloy (C-103 niobium drawn) are plausible; no figure with dimensions was found (S1 refused the
   runner).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 4003.4 N | est.: VR900 read as a 900 lbf-class engine (designation); not stated in the sources read | +-20 % |
| `chamber_pressure` | 1.2 MPa | est.: pressure-fed LOX/methane lander engine (about 175 psia) | +-40 % |
| `thrust_coeff` | 1.85 - | est.: vacuum Cf, LOX/methane, area ratio about 50 | +-0.08 |
| `throat_dia` | 47.9 mm | derived: At = F/(Cf Pc) (estimate) | +-25 % |
| `eps_top` | 6 - | plausible: the printed section starts where the cooled chamber hands over | unknown |
| `eps_bottom` | 20 - | plausible: joint to a lower nozzle extension | unknown |
| `angle_top` | 28 deg | est.: bell wall angle near the start of the section | +-6 |
| `angle_bottom` | 14 deg | est.: bell wall angle at the joint | +-5 |
| `wall` | 1.5 mm | est.: radiation-cooled refractory wall | +-0.7 |
| `top_flange_w` | 18 mm | plausible | unknown |
| `top_flange_t` | 6 mm | plausible | unknown |
| `top_bolts` | 24 count | plausible | unknown |
| `bot_flange_w` | 12 mm | plausible | unknown |
| `bot_flange_t` | 4 mm | plausible | unknown |
| `bot_bolts` | 32 count | plausible | unknown |
| `bolt_hole` | 5.5 mm | plausible: M5 clearance | unknown |

## What the evidence pins down

- upper section of the main (descent) engine nozzle of the Nova-C lander, refractory alloy, Sciaky EBAM, about 16 h per part; three made, two hot-fired, one flew on IM-1, which landed in February 2024 (S1, S2)
- throat about 48 mm for 900 lbf at 1.2 MPa (estimate)

## Still guessed

- thrust and chamber pressure of the VR900
- where the section starts and ends
- contour, wall, flanges and the alloy
- **Plausible, not from evidence:** alloy drawn as C-103 niobium (S2 says only 'refractory alloy')
- **Plausible, not from evidence:** area ratios of the section's ends
- **Plausible, not from evidence:** bell wall angles
- **Plausible, not from evidence:** both bolted flanges
- **Plausible, not from evidence:** 1.5 mm wall

## Model and FT-1

- Bounding box 241.3 × 241.4 × 124.2 mm, volume 176.1 cm³ (1558.1 g in C103 by handbook density; 470.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.121x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0886 (up axis z, height 124.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.121 (up axis z, height 124.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0862 (up axis z, height 124.09 mm)
- Fine features: smallest wall 0.181 mm at 0.121 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.665 mm at 0.121 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 mm arc of the top flange and the first 9 mm of wall (R about 60 mm), on the T3 plate

## Printing it on FT-1

At about 241 mm across the bottom flange and 124 mm tall, the section is about 0.12x on FT-1 as a whole. Print a
full-size arc of the top flange with the start of the 1.5 mm bell wall on the T3 plate. C-103 is not an FT-1 alloy;
IN718 stands in for geometry.
