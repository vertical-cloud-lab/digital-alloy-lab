# Firefly Aerospace Reaver printed injector head and combustion chamber (tap-off cycle, LOX/RP-1, Alpha stage 1): reconstruction

Reaver is the first-stage engine of Firefly's Alpha (four per stage), a LOX/RP-1 tap-off-cycle engine that drives its turbopump with hot gas bled from the main chamber instead of a preburner (S2, S3). Trade press reports that its injector head and combustion chamber are 3D printed (S1).

Catalog row `firefly-reaver-printed-injector-chamber` in [`../catalog.md`](../catalog.md). Process LPBF (est.; source says 3D printed), material IN718. **Fidelity D**: trade press says the injector head and chamber are printed (S1) and Firefly publishes the vacuum thrust (S3), but no dimension is public; the chamber is sized for 200 kN at an assumed 6 MPa.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`firefly-reaver-printed-injector-chamber.step`](firefly-reaver-printed-injector-chamber.step), [`firefly-reaver-printed-injector-chamber.stl`](firefly-reaver-printed-injector-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Firefly Aerospace buys SciTec, expanding into defense and data](https://3dprint.com/321416/firefly-aerospace-buys-scitec-expanding-into-defense-and-data/) (3DPrint.com, 2025-10-16) | copyrighted, cited only | Reaver and Miranda include 3D printed injector heads and combustion chambers |
| S2 | [Firefly Aerospace success story: Low-Cost Expendable Launch Technology](https://www.darpa.mil/sites/default/files/Firefly-Aerospace-Success-Report-1.pdf) (DARPA (SBIR), 2021-04-16) | US-gov public domain (approved for public release) | tap-off cycle; thrust-to-weight 94:1 |
| S3 | [Alpha](https://fireflyspace.com/alpha) (Firefly Aerospace, 2026) | copyrighted, cited only | 4x Reaver, 801 kN vacuum total, Isp 295.6 s, LOX/RP-1 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Vacuum thrust per engine is 801/4 = 200 kN (S3). With an assumed 6 MPa chamber pressure and vacuum Cf 1.75 the
   throat is about 156 mm.
2. A 250 mm chamber (250 mm cylindrical, 110 mm convergent) and a regenerative section to area ratio 8 (441 mm exit);
   1.5 mm liner, 3 mm coolant annulus, 4 mm jacket (est.).
3. A 400 mm injector-head flange with 18 bolts under a LOX dome with an axial inlet, and a radial tap-off boss with a
   50 mm bore 80 mm below the face (plausible).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust_vac` | 200.25 kN | S3: 801 kN vacuum for four engines (stated), divided by four | +-1 % |
| `pc` | 6 MPa | est.: moderate chamber pressure for a tap-off engine | +-30 % |
| `cf` | 1.75 - | est.: vacuum thrust coefficient for the full nozzle | +-5 % |
| `throat_dia` | 156 mm | derived: At = F / (Cf x Pc) | +-15 % |
| `chamber_dia` | 249 mm | est.: contraction ratio about 2.6 | +-15 % |
| `chamber_len` | 250 mm | est. | +-70 mm |
| `conv_len` | 110 mm | est. | +-30 mm |
| `exit_dia` | 441 mm | est.: printed regenerative section to area ratio 8 | +-20 % |
| `nozzle_len` | 330 mm | est. | +-80 mm |
| `liner` | 1.5 mm | est. | +-0.5 mm |
| `gap` | 3 mm | est.: coolant passage (continuous annulus) | +-1 mm |
| `jacket` | 4 mm | est. | +-1.5 mm |
| `head_od` | 400 mm | est.: injector head flange | +-60 mm |
| `tapoff_dia` | 50 mm | est.: tap-off hot-gas port bore | +-15 mm |

## What the evidence pins down

- printed injector head and combustion chamber (S1)
- tap-off cycle (S2)
- 200 kN vacuum per engine (S3)

## Still guessed

- all geometry
- the split between printed pieces
- the real tap-off location and cooling layout
- **Plausible, not from evidence:** every dimension (6 MPa, contraction 2.6, area ratio 8 assumed)
- **Plausible, not from evidence:** one-piece head and chamber with a continuous coolant annulus
- **Plausible, not from evidence:** a radial tap-off port 80 mm below the injector face
- **Plausible, not from evidence:** IN718: the alloy is not public

## Model and FT-1

- Bounding box 458.1 × 457.8 × 933.0 mm, volume 12174.5 cm³ (99709.4 g in IN718 by handbook density; 32506.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0328x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.024 (up axis y, height 457.78 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0328 (up axis y, height 457.78 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.021 (up axis y, height 457.78 mm)
- Fine features: smallest wall 0.0492 mm at 0.0328 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall through the tap-off boss on the T3 plate

## Printing it on FT-1

The chamber is about 0.45 m across and 0.8 m long (est.), beyond FT-1. A full-size wall segment through the tap-off
boss keeps the liner, coolant passage and port at true size.
