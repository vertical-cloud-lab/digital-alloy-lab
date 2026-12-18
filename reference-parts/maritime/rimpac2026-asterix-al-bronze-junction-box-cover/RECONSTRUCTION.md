# Junction box cover ('cover box'), MV Asterix at RIMPAC 2026: aluminum bronze, cold spray printed and machined ashore: reconstruction

Bolted lid of a cast bronze cable junction box (gland-entry type) on a bulkhead aboard MV Asterix.

Catalog row `rimpac2026-asterix-al-bronze-junction-box-cover` in [`../catalog.md`](../catalog.md). Process cold spray (SPEE3D XSPEE3D in an Expeditionary Manufacturing Unit, reachback at the Knoxville Armory), heat treated and machined (S1), material CuAl8 (C61000). **Fidelity C**: the outline and features are read from two SPEE3D photos (S2, S3); the size is scaled from the bolt heads (taken as M8) and the fingers holding the cover, which agree within 15 %; the height, dome and walls are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `rimpac2026-asterix-al-bronze-junction-box-cover.step` and `rimpac2026-asterix-al-bronze-junction-box-cover.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D joint-force partners use cold spray to produce parts at sea](https://www.spee3d.com/spee3d-joint-force-partners-use-cold-spray-to-produce-parts-at-sea/) (SPEE3D, 2026-08-25) | copyrighted, cited only | 32 parts at RIMPAC 2026 (24 by reachback at the Knoxville Armory, 8 at sea aboard MV Asterix), 29 heat treated and machined; caption: the aluminium bronze cover box printed and machined by UTK DARC and TNARNG and installed on MV Asterix |
| S2 | [Photo: aluminium bronze cover box installed on MV Asterix (RIMPAC 2026)](https://www.spee3d.com/wp-content/uploads/2026/08/Aluminium-Bronze-cover-box_RIMPAC-2026-TNARNG-UTK-DARC-1200x1600.jpg) (SPEE3D, 2026-08) | copyrighted, cited only | the cover bolted on the box, seen head-on (1200 x 1600 px): round body, two diagonal ears with 8.8 hex bolts, a flat rim, a domed center and a flat top boss |
| S3 | [Photo: the cover in a hand beside the opened junction box](https://www.spee3d.com/wp-content/uploads/2026/08/Aluminium-Bronze-cover-box_RIMPAC-2026-TNARNG-UTK-DARC-2.jpg) (SPEE3D, 2026-08) | copyrighted, cited only | the underside (768 x 1024 px): a black gasket ring near the rim, a bowl-shaped inside, the bolts through the ears; the bronze box with a terminal block and cable glands |
| S4 | [Aluminum Bronze (material page)](https://www.spee3d.com/material/cual8-2/) (SPEE3D, accessed 2026-12-18) | copyrighted, cited only | SPEE3D's cold spray aluminum bronze: Al 7-8 %, Cu balance; heat treated YS 165 MPa, UTS 350 MPa (XY) and 300 MPa (Z), elongation 16 % (XY) and 9 % (Z), 95 HB, corrosion rate 0.048 mm/yr |
| S5 | [Cold spray metal 3D printing goes to sea](https://www.marinelink.com/news/cold-spray-metal-d-printing-goes-sea-542225) (Marine Link, 2026-08-19) | copyrighted, cited only | the same captions; the EMU is an XSPEE3D printer with a SPEE3Dcell post-processing and machining unit |
| S6 | [SPEE3D's cold spray AM helps to produce 32 mission-critical parts at sea](https://3dadept.com/spee3ds-cold-spray-am-helps-to-produce-32-mission-critical-parts-at-sea/) (3D ADEPT Media, 2026-08-31) | copyrighted, cited only | the two photos, described as a bronze cover fitted to an electrical enclosure |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2 shows the fitted cover head-on: the body circle is about 343 px across, the dome starts at about 0.67 of it and the flat boss spans about 0.27; the bolt centers sit at about 0.54 of the diameter from the center, on two diagonal ears. With the 8.8 bolts taken as M8 (hex heads about 45 px) the body is about 102 mm across; in S3 the fingers holding it (40-47 px, read as 17-18 mm) and the bolt shanks (about 21 px, read as 8 mm) give 89-92 mm, so 95 mm is drawn. S3 also shows the underside: a black gasket ring at about 0.83-0.92 of the diameter and a smooth bowl inside it. The dome's rise is not visible in either photo and is estimated.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 95 mm | S2 and S3 photos: scaled from the M8 bolt heads (S2, about 102 mm) and the fingers and bolt shanks (S3, 89-92 mm) | +-10 % |
| `flange_t` | 6 mm | S3 photo: rim and ear edge about 5 mm at the bolt-shank scale; est. | +-2 mm |
| `dome_d` | 68 mm | S2 photo: the dome starts at about 0.67 of the body diameter (64 mm); drawn at 68 mm so the bowl inside keeps a wall | +-6 mm |
| `boss_d` | 25.6 mm | S2 photo: flat top boss about 0.27 of the body diameter | +-3 mm |
| `height` | 24 mm | est.: the dome's rise is not visible head-on; S3's bowl looks about a fifth of the diameter deep | +-6 mm |
| `cup_d` | 60 mm | S3 photo: bowl mouth inside the gasket seat (0.62-0.77 of the body diameter); drawn at 0.63 | +-8 mm |
| `cup_depth` | 18 mm | est.: S3's bowl, leaving a 6 mm top | +-5 mm |
| `gasket_id` | 79 mm | S3 photo: gasket inner edge about 0.83 of the body diameter | +-5 mm |
| `gasket_od` | 87.4 mm | S3 photo: gasket outer edge about 0.92 of the body diameter | +-5 mm |
| `gasket_seat` | 1.5 mm | est.: depth of the gasket seat (the gasket itself is not modeled) | +-1 mm |
| `bolt_r` | 51.5 mm | S2 photo: bolt centers about 0.54 of the body diameter from the center | +-4 mm |
| `ear_r` | 9.5 mm | S2 photo: ear end radius, about 1.4 bolt-head widths across | +-2 mm |
| `bolt_hole` | 9 mm | M8 clearance (ISO 273 medium), for the 8.8 hex bolts in S2 | +-0.5 mm |

## What the evidence pins down

- a round lid with two diagonal bolt ears, a flat rim, a domed center and a flat top boss (S2)
- a gasket ring near the rim and a bowl-shaped inside (S3)
- bolted to a bronze cable junction box with 8.8 hex bolts (S2, S3)
- aluminum bronze, printed and machined ashore, installed on MV Asterix during RIMPAC 2026 (S1)

## Still guessed

- diameter (+-10 %)
- height, dome profile and wall thickness
- gasket seat
- the alloy's exact grade
- **Plausible, not from evidence:** rim and ears 6 mm thick
- **Plausible, not from evidence:** dome 24 mm tall, bowl 18 mm deep with a 6 mm top
- **Plausible, not from evidence:** a 1.5 mm gasket seat
- **Plausible, not from evidence:** CuAl8 (C61000) as the density key: S1 says 'aluminium bronze', and SPEE3D's aluminum bronze is Al 7-8 %, Cu balance (S4)

## Model and FT-1

- Bounding box 122.0 × 95.0 × 24.0 mm, volume 44.0 cm³ (342.4 g in CuAl8 (C61000) by handbook density; 117.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.458x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.458 (up axis z, height 24.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.293 (up axis z, height 24.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.171 (up axis z, height 24.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm-thick radial slice from the axis to an ear tip (61 x 24 mm: dome, bowl, gasket seat and bolt hole) fits T3 at full size

## Printing it on FT-1

122 x 95 x 24 mm with the ears: too big for FT-1 at full size. Print it at about 0.46x on T3, or a full-size 11 mm-thick radial slice from the axis to an ear tip (61 x 24 mm) lying on its cut face.

## Notes

The second photo also shows the box: cast bronze, four cable entries, a terminal block inside. The hatch knob made aboard the same ship is cataloged separately.
