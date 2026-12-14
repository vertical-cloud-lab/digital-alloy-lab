# NASA GRX-810 LOX/liquid-methane pentad injector SN03 (ORCA series, 84 starts): reconstruction

Pentad-element LOX/liquid-methane injector printed in NASA's GRX-810 oxide-dispersion-strengthened alloy to show it survives where Inconel injectors erode: on MSFC Test Stand 115 (ORCA series, with a GRX-810 nozzle and a GRCop-42 chamber, lander-scale 5,400 lbf class) SN03 ran 84 starts and 2,227.9 s with only outer-row scalloping, where an Inconel 625 injector eroded after 10 starts (S1, S3).

Catalog row `nasa-grx-810-lox-lch4-injector-sn03` in [`../catalog.md`](../catalog.md). Process LPBF, material GRX-810. **Fidelity D**: no dimension is published; the topology (pentad elements in five rings round a center torch hole, squat body with a 12-lug flange, side ports, igniter mount on top) is from NASA photos (S1), and the absolute size is an estimate from the 5,400 lbf thrust class (S3) and the chamber render (+-20 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grx-810-lox-lch4-injector-sn03.step`](nasa-grx-810-lox-lch4-injector-sn03.step), [`nasa-grx-810-lox-lch4-injector-sn03.stl`](nasa-grx-810-lox-lch4-injector-sn03.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid Rocket Engines (AIAA 2024-0997)](https://ntrs.nasa.gov/citations/20230017675) (NASA Marshall Space Flight Center and Glenn Research Center, 2024-01) | US government work, NTRS determination GOV_PUBLIC_USE_PERMITTED | Table 1 (SN01-SN03 hot-fire record); text p. 10-13 (four injectors printed on an EOS M280, HIP, pentad elements, center torch igniter, ORCA and RAMFIRE series at MSFC TS115); Fig. 7C (injector body); Fig. 8 (build steps: post-HIP manifold rings, face polish); Fig. 10 (thrust chamber render); Figs. 14-15 (faces) |
| S4 | [Extreme Temperature Additively Manufactured GRX-810 Alloy Development and Hot-fire Testing for Liquid Rocket Engines (presentation)](https://ntrs.nasa.gov/citations/20240000067) (NASA Marshall Space Flight Center, 2024-01) | US government work (NTRS) | test conditions (Pc about 750 psig, MR ranges); injector A/B/C start counts |
| S3 | [Reactive Additive Manufacturing for Fourth Industrial Revolution Exploration Systems (RAMFIRE) Aluminum 6061-RAM2 Nozzle Testing](https://ntrs.nasa.gov/citations/20230009166) (NASA Marshall Space Flight Center, 2023) | NTRS (may include copyrighted material; cited only) | thrust class of the shared TS115 test hardware: 5,400 lbf, LOX/LH2 9 tests and 313 s (PL154) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20230017675-fig14-face.jpg`](ref-ntrs-20230017675-fig14-face.jpg): S1 Fig. 14: Inconel 625 injector after 10 tests, GRX-810 after 13 and after 84 tests (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S1: Fig. 14 (face after 13 and 84 tests: pentads in about five rings, center torch hole), Fig. 8
   (post-HIP view with concentric manifold rings, polished face), Fig. 7C (body with a 12-lug flange).
2. Size: S3 gives the shared TS115 hardware a 5,400 lbf class. With Pc about 750 psia (S4) and Cf about 1.5 the
   throat is about 2.47 in; the barrel-to-neck ratio of S1 Fig. 10 (215/135 px outside, less a 0.35 in wall)
   then gives a 4.35 in chamber and face, and 42.6 px/in for the rest of the render (grade D, +-20 %).
3. Element rings 8-32 (about 100 pentads) from the spacing in Fig. 14; orifices and plenums are estimates.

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
| `elements` | 100 count | S1 Fig. 14(b-c), about 100 pentads in five rings round the torch hole (counted, +-10) | +-10 % |
| `ring_counts` | 8, 14, 20, 26, 32 count | S1 Fig. 14, ring counts estimated from the element spacing | +-2 per ring |
| `ring_r` | 0.24, 0.40, 0.57, 0.74, 0.91 R - | S1 Fig. 14 (b), ring radii as fractions of the face radius | +-0.03 R |
| `center_orifice` | 1.3 mm | est.: center (LOX) orifice, about 1/85 of the face in S1 Fig. 14 | +-0.4 |
| `sat_orifice` | 0.9 mm | est.: four satellite (fuel) orifices per element | +-0.3 |
| `sat_offset` | 2.6 mm | S1 Fig. 14, satellites about 1/42 of the face from the element center | +-0.6 |

## What the evidence pins down

- pentad elements (1 + 4 orifices) in about five rings, a center torch-igniter hole (S1 Figs. 8, 14)
- body form: top cylinder with an 8-hole igniter mount, side bosses with plugs, 12-lug flange (S1 Fig. 7C, Fig. 8)
- hot-fire record SN03: 84 starts, 2,227.9 s, 43.2-52.1 bar, MR 2.68-3.19 (S1 Table 1)

## Still guessed

- every absolute size
- element count (+-10 %)
- internal manifolding
- **Plausible, not from evidence:** absolute scale (face 4.35 in from a thrust/Pc estimate)
- **Plausible, not from evidence:** internal plenums: one fuel plenum behind the faceplate and a LOX dome (S1 Fig. 8 shows concentric ring manifolds instead)
- **Plausible, not from evidence:** ox in the center, fuel in the satellites; orifice sizes; impingement distance
- **Plausible, not from evidence:** port assignments

## Model and FT-1

- Bounding box 167.6 × 167.6 × 86.3 mm, volume 810.8 cm³ (6810.6 g in GRX-810 by handbook density; 2164.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.174x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.128 (up axis z, height 86.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.174 (up axis z, height 86.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis z, height 86.0 mm)
- Fine features: smallest wall 0.262 mm at 0.174 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.157 mm at 0.174 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35 mm-wide, 15 mm-tall face segment with 6-8 pentads, angled 0.9 mm satellites and the plenum, on the D40 plate

## Printing it on FT-1

At about 168 mm across the lugs and 86 mm tall the injector fits FT-1 only at about 0.17 scale. A full-size face
segment (pentads with 0.9 mm angled satellites, 1.3 mm centers, the plenum and posts) fits the D40 plate; FT-1
would print it in 316L or IN718 as a geometry and powder-removal check, since GRX-810 powder is a NASA alloy.
