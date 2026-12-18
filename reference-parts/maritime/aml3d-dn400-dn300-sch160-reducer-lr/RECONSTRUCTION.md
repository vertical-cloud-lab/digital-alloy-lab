# AML3D WAAM concentric reducer DN400 x DN300 Schedule 160 (Lloyd's Register witnessed pressure test): reconstruction

Pressure-rated pipe fitting joining a DN400 and a DN300 Schedule 160 line; the first reducer of its kind witnessed by Lloyd's Register for a WAAM part (S1).

Catalog row `aml3d-dn400-dn300-sch160-reducer-lr` in [`../catalog.md`](../catalog.md). Process WAAM (AML3D WAM), as-deposited blank with machined weld ends, material Low-carbon steel. **Fidelity B**: S1 states length (850 mm), diameter (450 mm) and wall (41 mm), and the pipe sizes are standard (S3); the transition contour and the straight lands are drawn as a standard concentric reducer would be.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-dn400-dn300-sch160-reducer-lr.step` and `aml3d-dn400-dn300-sch160-reducer-lr.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of wire arc additive manufacturing (Materials 19(21):4631)](https://doi.org/10.3390/ma19214631) (MDPI Materials, 2026-10) | CC BY 4.0 | AML3D reducer, 940 kg, 850 x 450 mm, 41 mm wall, 35 MPa for 60 min, LR witnessed |
| S2 | [Edison Scientific search summary (this repo)](../edison/navy-surface-submarine/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row on the AML3D reducer |
| S3 | [ASME B36.10M welded and seamless wrought steel pipe (standard tables)](https://www.asme.org/codes-standards/find-codes-standards/b36-10-welded-seamless-wrought-steel-pipe) (ASME, 2018) | copyrighted, cited only | NPS 16 OD 406.4 mm, Sch 160 wall 40.5 mm; NPS 12 OD 323.9 mm, Sch 160 wall 33.3 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A revolved wall profile: a 450 mm OD large-end land, a straight cone, and a small-end land at 340 mm OD, all with the stated 41 mm wall (S1). The small-end OD is the NPS 12 pipe OD (323.9 mm, S3) plus weld stock; the bore of 258 mm then matches the NPS 12 Schedule 160 bore. The model's mass is about a third of the stated 940 kg: the stated envelope and wall cannot give 940 kg as a thin-wall shell, so the printed blank is probably much thicker (machining stock) than the 41 mm finished wall.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 850 mm | S1 text: 850 mm long | stated |
| `D_big` | 450 mm | S1 text: 450 mm diameter (read as the large-end outside diameter, bigger than the 406.4 mm NPS 16 pipe: weld stock) | stated |
| `wall` | 41 mm | S1 text: 41 mm wall | stated |
| `D_small` | 340 mm | S3: NPS 12 OD 323.9 mm plus 8 mm stock per side, so that a 41 mm wall leaves the NPS 12 Sch 160 bore (257.4 mm) | +-3 mm |
| `L_end_big` | 100 mm | est.: straight length at the large end, a weld-end land | +-30 mm |
| `L_end_small` | 100 mm | est.: straight length at the small end | +-30 mm |
| `bevel` | 37.5 deg | ASME B16.25 standard weld bevel angle | +-2.5 |
| `mass` | 940 kg | S1 text: 940 kg (stated; see notes: the stated envelope gives about a third of it) | stated |

## What the evidence pins down

- 850 mm long, 450 mm diameter, 41 mm wall, DN400 to DN300 Schedule 160, 940 kg, WAAM by AML3D, tested to 35 MPa for 60 min with Lloyd's Register (S1)

## Still guessed

- the transition contour (concentric cone assumed)
- end-land lengths
- small-end outside diameter
- why 940 kg (see notes)
- **Plausible, not from evidence:** a straight conical transition with 100 mm straight lands at each end
- **Plausible, not from evidence:** constant 41 mm wall (S1 gives one wall value)
- **Plausible, not from evidence:** steel grade (S1: not published; low-carbon steel density used)
- **Plausible, not from evidence:** weld bevels not drawn

## Model and FT-1

- Bounding box 449.9 × 449.9 × 850.0 mm, volume 38745.1 cm³ (304148.9 g in Low-carbon steel by handbook density; 103449.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0333x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0245 (up axis x, height 449.85 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0333 (up axis x, height 449.85 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0221 (up axis x, height 449.85 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm full-size ring slice (wall 41 mm, 450 mm OD) is too wide for T3 or D40; print a 41 x 11 mm wall coupon cut from the cone

## Printing it on FT-1

Full size is 850 mm and about 300 kg modeled. On FT-1 print only a wall coupon (41 mm radial section, 11 mm tall, 30 mm wide) on T3 to test thick-section steel deposition, or the whole reducer at 0.05x.

## Notes

Mass mismatch: the model weighs about 300 kg against the 940 kg in S1; the difference is probably stock or a thicker wall in the as-printed blank. Row says the review cites AML3D's release; the release itself was not read.
