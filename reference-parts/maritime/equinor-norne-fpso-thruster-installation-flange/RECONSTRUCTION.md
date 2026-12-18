# Equinor Norne FPSO thruster installation flange, about 3 m and 3 t (printed in Larvik, steel and Inconel): reconstruction

Mounting flange that seats a replacement side (tunnel) thruster on the Norne FPSO; replaced together with the thruster. Equinor calls it the largest steel object printed in its industry.

Catalog row `equinor-norne-fpso-thruster-installation-flange` in [`../catalog.md`](../catalog.md). Process large-scale arc DED (process not stated; S3 mentions a converted concrete printer), machined, material HSLA steel. **Fidelity C**: the ring, drum, hole row and two eyed ears are scaled from the press photo (S3) at about 4.8 mm/px, taken from the stated 3 m diameter (S1) against the ring's 624 px height (+-15 % overall; the top of the ring is out of frame, so it is extrapolated); the hole count, the drum's depth (view angle) and the flange thickness (solved from the stated 3 t) are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `equinor-norne-fpso-thruster-installation-flange.step` and `equinor-norne-fpso-thruster-installation-flange.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing and metal additive manufacturing (AM)](https://www.equinor.com/energy/3d-printing) (Equinor, n.d. (read 2026-12)) | copyrighted, cited only | flange used when installing a thruster on the Norne ship; about 3 m diameter and 3 t; printed in Larvik; steel and Inconel; lead time 40 -> 10 weeks; Equinor, Welmax, DNV and Kongsberg Maritime |
| S2 | [3D-printing (Norwegian version)](https://www.equinor.com/no/energi/3d-printing) (Equinor, n.d. (read 2026-12)) | copyrighted, cited only | same figures in Norwegian: a flange used when installing a side thruster ('sidepropell') |
| S3 | [Printet tre tonn stor reservedel ferdig på ti uker](https://www.tu.no/artikler/printet-tre-tonn-stor-reservedel-ferdig-pa-ti-uker/526709) (Teknisk Ukeblad (tu.no), 2023-02-22) | copyrighted, cited only | teaser: a converted concrete printer saved Equinor 30 weeks on a new mounting flange ('monteringsflens') for a thruster on Norne; its lead photo (credit Kongsberg Maritime, 1200 x 683 px) shows the unpainted flange on the red thruster housing, a man in a hi-vis jacket beside it: the ring with a row of small holes, a deep drum, two pivot ears |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Grade C. S1 gives about 3 m diameter and about 3 t. S3's lead photo (1200 x 683 px) shows the unpainted flange on the thruster housing. Its outer edge is 624 px tall (extrapolated: the top is cropped), which with 3,000 mm is 4.8 mm/px; the flat face is about 33 px (160 mm), the hole row of about 5 px (26 mm) holes at about 20 px pitch, the drum about 45 px deep (300 mm after the 45 degree view) and the two eyed ears (boss 55 px, 260 mm; bore 14 px, 70 mm) are scaled from it. The flange thickness that makes the steel solid weigh 3 t is solved in `build.py` (see `t` in part.yaml).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 3000 mm | S1 (stated: approximately three meters in diameter); scale reference of the photo: the ring's outer edge is 624 px tall = 3,000 mm, so 4.8 mm/px (+-15 %) | +-150 mm |
| `mass` | 3000 kg | S1 (stated: 'weighing three tonnes') — the flange thickness is solved so the steel solid weighs this | +-10 % |
| `rim_w` | 160 mm | S3 photo: the flat face between the drum and the outer edge at the bottom is about 33 px wide (vertical, little foreshortening) at 4.8 mm/px | +-45 mm |
| `drum_wall` | 45 mm | est.: the drum's edge is thin in the photo (about 9 px at 4.8 mm/px, about 45 mm) | +-20 mm |
| `neck_len` | 300 mm | S3 photo: the drum's visible depth is about 45 px along the horizontal at 4.8 mm/px, divided by sin 45 deg for the view angle | +-100 mm |
| `bc_off` | 80 mm | S3 photo: the hole row sits at about the middle of the flat face (80 mm in from the outer edge) | +-25 mm |
| `n_bolts` | 64 holes | S3 photo: 5 holes at about 20 px spacing along the bottom, 100 mm foreshortened by about 0.7 gives about 140 mm pitch on a 2,840 mm circle; the full circle is not in frame | +-16 |
| `hole_d` | 26 mm | S3 photo: the holes are about 5 px across at 4.8 mm/px (M24 clearance) | +-8 mm |
| `ear_ang` | 20 deg | S3 photo: two ears at the bottom, one each side of the vertical, about 20 deg off it (the two eyes are 171 px apart horizontally on a ring 624 px tall) | +-8 deg |
| `ear_r` | 1620 mm | S3 photo: the right eye's center is about 350 px from the ring's center, 4.8 mm/px (the left eye reads about 300 px; perspective) | +-120 mm |
| `eye_d` | 260 mm | S3 photo: the right ear's boss is about 55 px across at 4.8 mm/px | +-50 mm |
| `eye_bore` | 70 mm | S3 photo: the bore is about 14 px across at 4.8 mm/px | +-20 mm |
| `ear_w` | 440 mm | S3 photo: the ear's neck where it leaves the ring is about 90 px wide | +-100 mm |
| `t` | 143.3 mm | S1 mass: flange thickness solved so the solid weighs 3 t with the drum and ears — filled in at build time | +-30 % |

## What the evidence pins down

- about 3 m in diameter and 3 t, steel and Inconel, printed in Larvik in 10 weeks instead of a 40-week conventional lead time (S1, S2)
- mounting flange for a side thruster on the Norne FPSO, changed together with the thruster (S1, S3)
- a flat ring face about 160 mm wide with a row of small holes, a drum about 300 mm deep, and two eyed ears at the bottom, unpainted and mounted on the thruster housing (S3 photo)

## Still guessed

- flange thickness (from the mass)
- hole count (the full circle is not in frame)
- the drum's wall and depth (oblique view)
- where the Inconel is
- that the unpainted ring is the printed part (the caption names the spare part, not the ring)
- **Plausible, not from evidence:** a ring flange with a thin cylindrical drum on one face (S3 photo), 64 M24 holes on a circle 80 mm in from the edge
- **Plausible, not from evidence:** the flange thickness (solved from the stated 3 t; the photo shows only its face)
- **Plausible, not from evidence:** Inconel drawn nowhere: it is probably a corrosion-resistant overlay on the sealing faces (not stated)

## Model and FT-1

- Bounding box 3000.0 × 3151.7 × 443.3 mm, volume 382151.1 cm³ (2999886.1 g in HSLA steel by handbook density; 1020343.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0157 (up axis z, height 443.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.011 (up axis z, height 443.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0064 (up axis z, height 443.3 mm)
- Fine features: smallest channel/hole 0.408 mm at 0.0157 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across the flange land with two bolt holes (about 108 x 47 mm) fits T3; the whole ring only at 0.015x

## Printing it on FT-1

On FT-1 the useful print is a full-size coupon from the flange face (11 mm slab with one or two 26 mm bolt holes, trimmed to T3), or a steel-on-Inconel bimetal coupon if the Inconel turns out to be an overlay; the whole ring is only a 0.015x model.

## Notes

The scale rests on the stated 3 m and an extrapolated ring height; a man beside it agrees to about 15 % (only a check). S3's teaser says a converted concrete printer was used (body text paywalled); Welmax as the printing partner is inferred from S1's list of collaborators.
