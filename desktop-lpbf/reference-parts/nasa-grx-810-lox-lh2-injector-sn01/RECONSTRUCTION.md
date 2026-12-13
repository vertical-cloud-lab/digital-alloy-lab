# NASA GRX-810 LOX/liquid-hydrogen pentad injector SN01 (RAMFIRE series, 9 starts): reconstruction

LOX/liquid-hydrogen version of NASA's GRX-810 pentad injector, fired on MSFC Test Stand 115 with the RAMFIRE aluminum (6061-RAM2) regeneratively cooled nozzle in the 5,400 lbf lander-scale series: 9 starts, 302.8 s at up to 57.2 bar, with face bluing but no erosion (S1, S3).

Catalog row `nasa-grx-810-lox-lh2-injector-sn01` in [`../catalog.md`](../catalog.md). Process LPBF, material GRX-810. **Fidelity D**: no dimension is published; topology from NASA photos (S1 Fig. 15 face, Fig. 7C/8 body), size from the 5,400 lbf thrust class of the RAMFIRE hardware it fired with (S3) and the chamber render (+-20 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grx-810-lox-lh2-injector-sn01.step`](nasa-grx-810-lox-lh2-injector-sn01.step), [`nasa-grx-810-lox-lh2-injector-sn01.stl`](nasa-grx-810-lox-lh2-injector-sn01.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid Rocket Engines (AIAA 2024-0997)](https://ntrs.nasa.gov/citations/20230017675) (NASA Marshall Space Flight Center and Glenn Research Center, 2024-01) | US government work, NTRS determination GOV_PUBLIC_USE_PERMITTED | Table 1 (SN01-SN03 hot-fire record); text p. 10-13 (four injectors printed on an EOS M280, HIP, pentad elements, center torch igniter, ORCA and RAMFIRE series at MSFC TS115); Fig. 7C (injector body); Fig. 8 (build steps: post-HIP manifold rings, face polish); Fig. 10 (thrust chamber render); Figs. 14-15 (faces) |
| S4 | [Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid Rocket Engines (presentation)](https://ntrs.nasa.gov/citations/20240000067) (NASA Marshall Space Flight Center, 2024-01) | US government work (NTRS) | test conditions (Pc about 750 psig, MR ranges); injector A/B/C start counts |
| S3 | [Reactive Additive Manufacturing for Fourth Industrial Revolution Exploration Systems (RAMFIRE) Aluminum 6061-RAM2 Nozzle Testing](https://ntrs.nasa.gov/citations/20230009166) (NASA Marshall Space Flight Center, 2023) | NTRS (may include copyrighted material; cited only) | thrust class of the shared TS115 test hardware: 5,400 lbf, LOX/LH2 9 tests and 313 s (PL154) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20230017675-fig15-face.jpg`](ref-ntrs-20230017675-fig15-face.jpg): S1 Fig. 15: LOX/LH2 GRX-810 injector face before test and after 3, 6 and 9 cycles (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S1 Fig. 15 (face before and after 3, 6 and 9 tests: pentads round a center torch hole, smaller
   and more widely spread orifices than the methane units) and the common body of Figs. 7C and 8.
2. Size as for the methane unit SN03: 5,400 lbf class (S3), Pc about 750 psia (S4), throat about 2.47 in, chamber
   and face 4.35 in from the S1 Fig. 10 render (grade D, +-20 %).
3. About 640 orifices counted on the face, drawn as 128 pentads in six rings at a 7.4 mm pitch (estimate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust_class` | 5400 lbf | S3 (stated 5.4k lbf lander-scale hardware at TS115; its 9 LOX/LH2 tests match SN01's 9 starts in S1 Table 1) | +-10 % |
| `face_dia` | 110.49 mm | est.: throat from F = Cf Pc At with 5,400 lbf, 750 psia, Cf 1.5 (2.47 in), and the barrel/neck ratio of S1 Fig. 10 (215/135 px outside, 0.35 in wall) | +-20 % |
| `body_d` | 137.16 mm | S1 Fig. 10 and Fig. 7C, main body about 1.25 x the face (est.) | +-20 % |
| `top_d` | 105.41 mm | S1 Fig. 7C, top cylinder 0.63 of the lug span | +-20 % |
| `lug_span` | 167.64 mm | S1 Fig. 10, injector flange 283-320 px at 42.6 px/in (est.) | +-20 % |
| `lugs` | 12 count | S1 Fig. 7C and Fig. 8 post-HIP (scalloped flange, counted) | +-1 |
| `lug_w` | 18 mm | S1 Fig. 7C (est.) | +-5 |
| `lug_hole` | 8.4 mm | est.: 5/16 in bolt clearance | +-1.5 |
| `height` | 86 mm | S1 Fig. 10, injector about 3.4 in long between the igniter assembly and the chamber flange | +-20 % |
| `torch_hole` | 14 mm | S1 Figs. 14-15, center torch-tube hole about 0.13 of the face | +-3 |
| `impinge_dist` | 8 mm | est.: pentad satellites aimed 8 mm off the face | +-4 |
| `elements` | 128 count | S1 Fig. 15(a), about 128 pentads in six rings (counted from about 640 orifices, +-15 %) | +-15 % |
| `ring_counts` | 8, 12, 18, 24, 30, 36 count | S1 Fig. 15, estimated | +-3 per ring |
| `ring_r` | 13.0 to 50.0 mm at a 7.4 mm pitch mm | S1 Fig. 15 (a), outer ring at about 0.9 R | +-1.5 |
| `center_orifice` | 1 mm | est.: center (LOX) orifice; LH2 face holes are smaller than the CH4 unit's (S1 Fig. 15 vs 14) | +-0.3 |
| `sat_orifice` | 0.8 mm | est.: four satellite (hydrogen) orifices per element | +-0.3 |
| `sat_offset` | 3.2 mm | S1 Fig. 15, satellites spread wider than on the CH4 unit | +-0.8 |

## What the evidence pins down

- pentad elements round a center torch hole on a polished face (S1 Fig. 15)
- hot-fire record SN01: 9 starts, 302.8 s, 49.5-57.2 bar, MR 5.33-7.02 (S1 Table 1), matching the 9 LOX/LH2 tests of the 5,400 lbf RAMFIRE nozzle program PL154 (S3)

## Still guessed

- every absolute size
- element count (+-15 %)
- internal manifolding
- **Plausible, not from evidence:** absolute scale
- **Plausible, not from evidence:** element count and ring layout (about 640 face orifices read as 128 pentads)
- **Plausible, not from evidence:** internal plenums (S1 Fig. 8 shows concentric ring manifolds)
- **Plausible, not from evidence:** orifice sizes and the impingement distance
- **Plausible, not from evidence:** body shared with the methane units (S1 says all test assemblies used one igniter assembly; the body is assumed common)

## Model and FT-1

- Bounding box 167.6 × 167.6 × 86.3 mm, volume 815.9 cm³ (6853.7 g in GRX-810 by handbook density; 2178.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.174x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.128 (up axis z, height 86.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.174 (up axis z, height 86.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis z, height 86.0 mm)
- Fine features: smallest wall 0.262 mm at 0.174 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.14 mm at 0.174 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35 mm-wide, 15 mm-tall face segment with 8 pentads and the plenum, on the D40 plate

## Printing it on FT-1

Same envelope as SN03 (about 168 x 168 x 86 mm, 0.17 scale on FT-1). Print a full-size face segment on the D40
plate: 0.8 mm angled satellites at a 3.2 mm offset are near FT-1's hole limit (est.).
