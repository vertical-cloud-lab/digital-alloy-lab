# SpaceX Raptor 3 engine envelope (integrated cooling and secondary flow circuits; LPBF parts on Velo3D machines): reconstruction

Raptor 3 is the full-flow staged-combustion LOX/methane engine of Starship and Super Heavy. SpaceX says it integrates the cooling and secondary flow circuits into the engine's components, removing external lines, bolted joints and heat shields (S1); trade press reports that Raptor 3 parts are printed on Velo3D LPBF machines under a license deal (S2). It produces about 280 tf at 1,525 kg (S3).

Catalog row `spacex-raptor-3-integrated-am-hardware` in [`../catalog.md`](../catalog.md). Process LPBF (reported; parts not named), material IN718. **Fidelity D**: no Raptor dimension is in the sources read and SpaceX does not say which parts are printed; the chamber is sized from the published thrust at an assumed chamber pressure, and the rest is a coarse envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`spacex-raptor-3-integrated-am-hardware.step`](spacex-raptor-3-integrated-am-hardware.step), [`spacex-raptor-3-integrated-am-hardware.stl`](spacex-raptor-3-integrated-am-hardware.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SpaceX Optimizes Raptor 3 Engine With the Help of DfAM and 3D Printing](https://www.3dnatives.com/en/spacex-optimizes-raptor-3-dfam-3d-printing-120820244/) (3Dnatives, 2024-08-12) | copyrighted, cited only | integrated cooling and secondary flow circuits; no bolted connections or heat shields |
| S2 | [SpaceX secures Velo3D licensing and service agreement in $8 million deal](https://www.metal-am.com/spacex-secures-velo3d-licensing-and-service-agreement-in-8-million-deal/) (Metal AM magazine, 2025) | copyrighted, cited only | Velo3D Sapphire machines for Raptor 3 parts |
| S3 | [SpaceX Raptor](https://en.wikipedia.org/wiki/SpaceX_Raptor) (Wikipedia, 2026) | CC BY-SA 4.0 (text; no image used) | Raptor 3: 280 tf, 1,525 kg (SpaceX card, August 2024) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 2,746 kN (280 tf, S3). With an assumed 35 MPa and Cf 1.6 the throat is about 250 mm.
2. A 375 mm chamber (320 mm cylindrical, 140 mm convergent) and a regenerative nozzle to a 1.3 m exit (est.);
   1.5 mm liner, 3 mm coolant annulus, 6 mm jacket.
3. Injector dome, a box-section manifold ring around the chamber and two 380 x 700 mm turbopump envelopes with
   hot-gas ducts (plausible), as a coarse picture of the integrated engine.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 2746 kN | S3: 280 tf sea level (stated) | +-10 % (sources disagree, 250-280 tf) |
| `pc` | 35 MPa | est.: about 350 bar, widely reported for Raptor but not in the sources read | +-15 % |
| `cf` | 1.6 - | est.: sea-level thrust coefficient | +-5 % |
| `throat_dia` | 250 mm | derived: At = F / (Cf x Pc) | +-15 % |
| `chamber_dia` | 375 mm | est.: contraction ratio about 2.3 | +-15 % |
| `chamber_len` | 320 mm | est. | +-100 mm |
| `conv_len` | 140 mm | est. | +-50 mm |
| `exit_dia` | 1300 mm | est.: sea-level nozzle exit of about 1.3 m | +-15 % |
| `nozzle_len` | 1400 mm | est. | +-300 mm |
| `liner` | 1.5 mm | est. | +-0.5 mm |
| `gap` | 3 mm | est.: coolant passage (continuous annulus) | +-1 mm |
| `jacket` | 6 mm | est. | +-2 mm |
| `pump_dia` | 380 mm | est.: oxygen and methane turbopump envelopes | +-100 mm |
| `pump_h` | 700 mm | est. | +-200 mm |

## What the evidence pins down

- thrust class 280 tf and engine mass 1,525 kg (S3)
- integrated cooling and secondary flow circuits (S1)
- LPBF on Velo3D machines for Raptor 3 parts (S2)

## Still guessed

- all geometry
- the printed part list
- **Plausible, not from evidence:** everything except the thrust: chamber pressure, contour, nozzle exit, manifold ring, pump envelopes
- **Plausible, not from evidence:** which parts are printed (not published)
- **Plausible, not from evidence:** IN718: SpaceX uses its own alloys

## Model and FT-1

- Bounding box 1376.0 × 1317.3 × 2175.0 mm, volume 214876.7 cm³ (1759840.3 g in IN718 by handbook density; 573720.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0114x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0084 (up axis y, height 1317.31 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0114 (up axis y, height 1317.31 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0087 (up axis x, height 1376.0 mm)
- Fine features: smallest wall 0.0171 mm at 0.0114 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm segment of the chamber wall at the throat on the T3 plate

## Printing it on FT-1

The engine is over 1.3 m across (est.); only a scale model (about 0.03x) or a full-size wall segment fits FT-1.
