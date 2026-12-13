# MHI/JAXA LE-9 additively manufactured injector body (H3 first-stage LOX/LH2 expander-bleed engine): reconstruction

The LE-9 is the expander-bleed LOX/LH2 first-stage engine of Japan's H3 launcher (two or three per vehicle, 150 tonf vacuum). JAXA and MHI print its injector body and elements, combustion chamber manifold, turbopump casing, bent pipes and valve casings, all pressure shells that carry engine loads, to cut lead time and cost; the AM parts are qualified per part and then verified in engine firing tests (S1).

Catalog row `mhi-jaxa-le9-am-injector-components` in [`../catalog.md`](../catalog.md). Process LPBF (est.; S1 says metal 3D printer), material IN718. **Fidelity D**: S1 names the AM parts and gives the engine's thrust but no part dimension; the injector body is sized from 150 tonf at an assumed 10 MPa, and its internal layout is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mhi-jaxa-le9-am-injector-components.step`](mhi-jaxa-le9-am-injector-components.step), [`mhi-jaxa-le9-am-injector-components.stl`](mhi-jaxa-le9-am-injector-components.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing in Japanese Flagship Launch Vehicles (in Japanese)](https://jaxa.repo.nii.ac.jp/record/2000207/files/AC2200023000.pdf) (JAXA (Journal of the Gas Turbine Society of Japan), 2022) | copyrighted, cited only | AM target parts (injector body and elements, chamber manifold, turbopump casing, bent pipes, valve casings); Table 2 LE-9 specification; Figs. 12-13 |
| S2 | [Additive manufacturing development for LE-9 engine (IAC-18) / Laser Metal Deposition for LE-9 (IAC-19)](https://iafastro.directory/iac/archive/browse/IAC-18/C4/3/46867/) (MHI / JAXA (IAF), 2018-2019) | copyrighted, cited only | more than 10 AM parts in the qualification model |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 1,471 kN vacuum (S1 Table 2). With an assumed 10 MPa and vacuum Cf 1.85 the throat is about 320 mm; the
   injector face is drawn at the chamber diameter (contraction about 2.6), about 510 mm.
2. A 60 mm face plate with a hydrogen cavity, 73 coaxial element bores on three rings and the center, a LOX dome
   with an axial inlet, a hydrogen box-ring manifold with one inlet, and a flange with 30 bolts (all est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust_vac` | 1471 kN | S1 Table 2 (stated, 150 tonf vacuum at 100 %) | +-1 % |
| `pc` | 10 MPa | est.: chamber pressure of a large expander-bleed engine (not in S1) | +-25 % |
| `cf` | 1.85 - | est.: vacuum thrust coefficient | +-5 % |
| `throat_dia` | 318 mm | derived: At = F / (Cf x Pc) (sets the injector size) | +-15 % |
| `face_dia` | 509 mm | est.: chamber diameter at contraction ratio about 2.6 = injector face | +-15 % |
| `flange_od` | 749 mm | est.: bolted flange to the main combustion chamber, bolts outside the hydrogen manifold | +-60 mm |
| `face_t` | 60 mm | est.: face plate plus hydrogen cavity plus LOX plate | +-20 mm |
| `element_hole` | 10 mm | est.: coaxial element bores, 73 drawn (real count not public) | +-4 mm |
| `dome_wall` | 12 mm | est.: LOX dome wall | +-4 mm |
| `lox_inlet` | 150 mm | est.: LOX inlet bore | +-40 mm |
| `h2_ring` | 50 mm | est.: hydrogen manifold box section | +-20 mm |

## What the evidence pins down

- the AM part set: injector body and elements, combustion chamber manifold, turbopump casing, bent pipes and valve casings (S1)
- 150 tonf vacuum, LOX/LH2, mixture ratio 5.9, expander bleed cycle (S1 Table 2)

## Still guessed

- all geometry
- element count and type
- which pieces are printed in one part
- **Plausible, not from evidence:** every dimension (10 MPa, contraction about 2.6)
- **Plausible, not from evidence:** 73 coaxial element bores on three rings plus the center
- **Plausible, not from evidence:** LOX dome with axial inlet, hydrogen box-ring manifold with one inlet, hydrogen cavity in the face plate
- **Plausible, not from evidence:** IN718: the alloy is not public

## Model and FT-1

- Bounding box 843.3 × 748.6 × 384.5 mm, volume 24240.1 cm³ (198526.8 g in IN718 by handbook density; 64721.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.039x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0286 (up axis z, height 384.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.039 (up axis z, height 384.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0246 (up axis z, height 384.5 mm)
- Fine features: smallest wall 0.312 mm at 0.039 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.39 mm at 0.039 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice of the face plate across two element rings (about 100 x 47 mm) on the T3 plate

## Printing it on FT-1

The injector body (about 0.65 m across, est.) is beyond FT-1. A full-size 11 mm slice of the face plate across two
rings of element bores fits the T3 plate and shows the bores and hydrogen cavity at true size.
