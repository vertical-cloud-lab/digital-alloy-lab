# Blue Origin BE-7 lunar lander engine: printed one-piece main injector (LOX/LH2 coaxial): reconstruction

BE-7 is Blue Origin's 10,000 lbf LOX/LH2 dual-expander engine for the Blue Moon lander (throttling to 2,000 lbf for landing). Blue Origin calls the engine additively manufactured; its thrust chamber completed a fourth test series at NASA Marshall in December 2020, reaching 1,245 s of cumulative hot fire (S3). The injector meters LOX and hydrogen (heated in the cooling jacket) into the chamber.

Catalog row `blue-origin-be-7-printed-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity D**: only the thrust, propellants, cycle and that the engine is additively manufactured are public (S3, S2); the injector is a plausible 61-element coaxial design sized from the thrust with an estimated chamber pressure.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`blue-origin-be-7-printed-injector.step`](blue-origin-be-7-printed-injector.step), [`blue-origin-be-7-printed-injector.stl`](blue-origin-be-7-printed-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Blue Origin and Aerojet Rocketdyne 3D printing to push NASA's space exploration](https://3dprint.com/299780/blue-origin-and-aerojet-rocketdyne-3d-printing-to-push-nasas-space-exploration-with-3d-printing/) (3DPrint.com, 2023-04-28) | copyrighted, cited only | the catalog row's source: says only that Blue Origin uses powder bed fusion for engine components; nothing on BE-7 or a one-piece injector |
| S3 | [Blue Origin 3D printed lunar lander engine could take first woman to the Moon](https://3dprint.com/276466/blue-origin-3d-printed-lunar-lander-engine-could-take-first-woman-to-the-moon/) (3DPrint.com, 2020-12) | copyrighted, cited only | BE-7 is additively manufactured, LOX/LH2 dual expander, 10,000 lbf throttling to 2,000 lbf; fourth thrust-chamber test series at NASA Marshall from 2020-12-04, 1,245 s cumulative |
| S2 | [BE-7](https://en.wikipedia.org/wiki/BE-7) (Wikipedia, 2026) | CC BY-SA (text, cited) | 10,000 lbf, LOX/LH2 dual expander, 40-100 % throttle |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 10,000 lbf (S3, S2). Chamber pressure is not published; 5.5 MPa is assumed. With a vacuum Cf of 1.90 the
   throat is 74 mm; at contraction ratio 4 the chamber, and so the injector face, is 147 mm across.
2. Flow at an assumed 450 s and O/F 5.5 is 10.1 kg/s. Split over 61 coaxial elements: LOX at 15 m/s needs a
   3.2 mm bore; gaseous hydrogen at about 8.5 kg/m3 and 200 m/s needs a 0.89 mm annular gap
   round a 4.4 mm post.
3. The stack (faceplate, hydrogen plenum, LOX plate, LOX dome, flange) and inlets are plausible proportions.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 44482.2 N | S3, S2: 10,000 lbf (vacuum lander engine) | nominal |
| `pc` | 5.5 MPa | est.: 800 psi, plausible for a dual-expander engine (the RL10 runs 4.4 MPa); not published | +-30 % |
| `cf_vac` | 1.9 - | est.: vacuum Cf for a large-area-ratio lander nozzle | +-0.05 |
| `Dt` | 73.6 mm | derived: At = F / (Cf Pc) | +-15 % |
| `CR` | 4 - | est. | 3-5 |
| `Dc` | 147.2 mm | derived: Dt sqrt(CR); the injector face diameter | +-20 % |
| `isp` | 450 s | est.: LOX/LH2 expander vacuum Isp | +-10 s |
| `of` | 5.5 - | est.: mixture ratio | +-0.5 |
| `elements` | 61 count | plausible: rings of 1, 6, 12, 18 and 24 coaxial elements | unknown |
| `lox_bore` | 3.23 mm | derived: LOX per element at 15 m/s | +-25 % |
| `post_wall` | 0.6 mm | est. | +-0.2 |
| `h2_gap` | 0.89 mm | derived: gaseous H2 per element at about 8.5 kg/m3 and 200 m/s | +-30 % |
| `faceplate_t` | 6 mm | est. | +-2 |
| `h2_plenum_h` | 12 mm | est. | +-4 |
| `lox_plate_t` | 8 mm | est. | +-3 |
| `dome_h` | 40 mm | est.: LOX dome | +-12 |
| `body_wall` | 10 mm | est. | +-3 |
| `flange_extra` | 25 mm | est.: flange beyond the body | +-8 |
| `flange_t` | 12 mm | est. | +-4 |
| `bolts` | 16 count | est. | +-4 |
| `bolt_hole` | 8.6 mm | est.: M8 clearance | +-1 |
| `lox_inlet_bore` | 32 mm | est.: LOX inlet on the dome | +-8 |
| `h2_inlet_bore` | 24 mm | est.: hydrogen inlet into the plenum | +-6 |

## What the evidence pins down

- 10,000 lbf at an estimated 5.5 MPa: throat 74 mm, chamber (face) 147 mm at contraction ratio 4
- flows at 450 s and O/F 5.5: 10.1 kg/s, so 140 g/s of LOX and 25 g/s of hydrogen per element: LOX bore 3.2 mm, hydrogen gap 0.89 mm
- the engine is additively manufactured and its thrust chamber had 1,245 s of hot fire at NASA Marshall by December 2020 (S3)

## Still guessed

- chamber pressure and so every size
- element type and count
- whether the injector is in fact a single printed piece: neither S1 nor S3 says so
- **Plausible, not from evidence:** 61 shear-coaxial elements (LOX post, gaseous-hydrogen annulus) in five rings
- **Plausible, not from evidence:** faceplate, hydrogen plenum, LOX plate and dome stacked in one print, with one LOX and one hydrogen inlet
- **Plausible, not from evidence:** flange with 16 M8 bolts
- **Plausible, not from evidence:** IN625: the alloy is not published

## Model and FT-1

- Bounding box 219.4 × 217.5 × 92.0 mm, volume 746.9 cm³ (6304.2 g in IN625 by handbook density; 1994.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.162x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.12 (up axis z, height 91.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.162 (up axis z, height 91.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0942 (up axis z, height 91.98 mm)
- Fine features: smallest wall 0.0973 mm at 0.162 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.144 mm at 0.162 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole injector does not fit; a full-size 15 mm slice of the faceplate and hydrogen plenum (about 150 mm across) does not either, so print a 36 mm-wide strip of the face with 3 element rows on the D40 plate

## Printing it on FT-1

The injector is about 217 mm across the flange. FT-1 can take a full-size face strip (faceplate, plenum
and posts, 15 mm tall) on the D40 plate, which tests the 0.89 mm hydrogen gaps and
0.6 mm post walls: both near FT-1's limits. The whole part at about 0.18x fits the D40 plate as a
shape model only.
