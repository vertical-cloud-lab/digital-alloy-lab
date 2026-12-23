# 3D-printed pressure-retaining valve housing (body) for a T5-series ball valve: reconstruction

Pressure-retaining housing of a ball valve field-tested at Olkiluoto in 2021, the first valve with a 3D-printed housing tested in a nuclear plant [S1][S3]

Catalog row `neles-am-ball-valve-housing-olkiluoto` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not stated), material stainless steel (grade not stated; 316L density used). **Fidelity D**: Only the 20 x 40 cm overall size is stated (S1, S2), and it may include the gear operator. The layout (two 4-bolt raised-face flanges, short necks, a rounded center and a top stem neck) comes from the press photo (S5) without a scale object; the flange size and bore are estimates matched to an NPS 1 high-pressure-class flange.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`neles-am-ball-valve-housing-olkiluoto.step`](neles-am-ball-valve-housing-olkiluoto.step), [`neles-am-ball-valve-housing-olkiluoto.stl`](neles-am-ball-valve-housing-olkiluoto.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fortum involved in testing a valve produced using 3D printing technology at Olkiluoto](https://www.fortum.com/media/2021/05/fortum-involved-testing-valve-produced-using-3d-printing-technology-olkiluoto) (Fortum, 2021-05-05) | copyrighted, cited only | housing 20 x 40 cm, T5 ball valve, Neles supplier, TVO installed, photo |
| S2 | [Valve Created Using 3D Printing Technology](https://valve-world-americas.com/?p=61553) (Valve World Americas, 2021-05-17) | copyrighted, cited only | housing 20 x 40 cm, pressure-retaining, tensile and impact tests, SUV-size printer |
| S3 | [3D printed valve body tested at Olkiluoto NPP](https://www.neimagazine.com/news/3d-printed-valve-body-tested-at-olkiluoto-npp-8726009/) (Nuclear Engineering International, 2021-05-06) | copyrighted, cited only | test at Olkiluoto, T5 ball valve inside |
| S4 | [Neles has delivered its first valve with 3D printed valve body for field testing](https://www.powermag.com/press-releases/neles-has-delivered-its-first-valve-with-3d-printed-valve-body-for-field-testing/) (Neles (via POWER Magazine press releases), 2021-05-05) | copyrighted, cited only | body pressure-retaining, material tests, first non-pressure-retaining printed metal parts 2018 |
| S5 | [TVO and Fortum tested the first valve featuring a 3D printed housing](https://www.euronuclear.org/news/tvo-fortum-test-valve-3d-printed-housing-olkiluoto/) (European Nuclear Society, 2021-05-06) | copyrighted, cited only | photo of the flanged valve with gear operator and hand wheel |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Fortum and Valve World state only that the printed housing is 20 x 40 cm (S1, S2); the researcher read the 40 cm as the valve with its gear operator and took the 20 cm as the face-to-face. The press photo (S5) shows a short rounded body between two 4-bolt raised-face flanges with a bore about 0.18 of the flange OD, and a top neck with a bracket for the gear operator. A 150 mm flange with four bolts and a ~27 mm bore matches an ASME B16.5 NPS 1 Class 900/1500 flange, whose recalled thickness, raised face and bolt circle are used. The body is a 100 mm sphere with 52 mm necks to the flanges and a 50 mm stem neck to an ISO 5211 F07-size mounting flange, with a 27 mm through bore, a 60 mm ball cavity and a 16 mm stem bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_long_dimension` | 400 mm | S1/S2 (stated '20 x 40 centimeters'; est.: likely the valve with its gear operator, since the S5 photo shows a short body) — overall long dimension | +-10 |
| `overall_short_dimension` | 200 mm | S1/S2 (stated) — overall short dimension | +-10 |
| `flange_bolt_holes` | 4 count per flange | S5 photo — flange bolt holes | exact |
| `bore_flange_od_ratio` | 0.18 ratio | S5 photo (bore ~35 px, flange ~190 px) — bore / flange OD ratio | +-0.04 |
| `flange_outer_diameter` | 150 mm | est.: S5 photo, flange about 0.75 x the 200 mm short dimension if that is the face-to-face — flange outer diameter | +-40 |
| `face_to_face_length` | 200 mm | est.: S5 photo shows face-to-face about 1.2-1.3 x flange OD; matched to the stated 20 cm — face-to-face length | +-40 |
| `flange_t` | 28 mm | est.: ASME B16.5 NPS 1 Class 900/1500 flange thickness (1.12 in, recalled, not read from the standard); a 150 mm OD with four holes and a ~27 mm bore matches that flange — flange thickness | +-8 |
| `raised_face_d` | 51 mm | est.: ASME B16.5 NPS 1 raised face (2.00 in, recalled); S5 photo shows raised faces — raised-face diameter | +-6 |
| `raised_face_h` | 6.4 mm | est.: ASME B16.5 raised-face height for Class 400 and above (0.25 in, recalled) — raised-face height | +-4 |
| `bolt_circle` | 101.6 mm | est.: ASME B16.5 NPS 1 Class 900/1500 bolt circle (4.00 in, recalled) — flange bolt circle | +-10 |
| `bolt_hole_d` | 25.4 mm | est.: ASME B16.5 NPS 1 Class 900/1500 bolt hole (1.00 in for 7/8 in bolts, recalled) — flange bolt hole | +-5 |
| `center_d` | 100 mm | est.: S5 photo, the rounded center section is about two thirds of the flange OD — center (ball chamber) section diameter | +-20 |
| `neck_d` | 52 mm | est.: S5 photo, short necks between the center section and the flanges, about one third of the flange OD — end neck outer diameter | +-12 |
| `cavity_d` | 60 mm | est.: ball chamber for a ~27 mm full-bore ball with seats — ball cavity diameter | +-10 |
| `stem_neck_d` | 50 mm | est.: S5 photo, top neck carrying the stem and the gear-operator bracket — stem neck outer diameter | +-12 |
| `stem_neck_top` | 85 mm | est.: S5 photo, top neck rises a little above the center section — stem neck top above the flow axis | +-20 |
| `stem_bore` | 16 mm | est.: stem bore for an NPS 1 ball valve — stem bore | +-4 |
| `mount_flange_d` | 90 mm | est.: ISO 5211 F07-size top mounting flange for the gear-operator bracket — top mounting flange diameter | +-15 |
| `mount_flange_t` | 12 mm | est. — top mounting flange thickness | +-4 |
| `mount_pcd` | 70 mm | est.: ISO 5211 F07 bolt circle (70 mm, recalled) — top mounting flange bolt circle | +-5 |
| `mount_hole_d` | 9 mm | est.: M8 clearance (ISO 5211 F07 uses four M8) — top mounting flange holes | +-1 |

## What the evidence pins down

- a two-flange ball-valve housing with 4-bolt raised-face flanges and a top stem neck carrying a gear operator (S5 photo)
- bore about 0.18 of the flange OD (S5 photo)
- the valve with its housing is about 20 x 40 cm (S1, S2)
- pressure-retaining printed housing; T5 ball valve internals are standard stainless parts (S1, S4)

## Still guessed

- absolute size: the 200 mm face-to-face and 150 mm flange are matched to the stated 20 cm, which may mean something else
- nominal size and pressure class
- wall thicknesses and the internal cavity
- alloy and printing process (not stated)
- **Plausible, not from evidence:** flanges sized as ASME B16.5 NPS 1 Class 900/1500 (150 mm OD, 4 holes on a 101.6 mm circle, 28 mm thick) from recalled table values
- **Plausible, not from evidence:** 100 mm rounded center, 52 mm necks, 60 mm ball cavity, 16 mm stem bore
- **Plausible, not from evidence:** ISO 5211 F07-size top mounting flange
- **Plausible, not from evidence:** the body joint that lets the ball in (end piece or top entry) is not modeled

## Model and FT-1

- Bounding box 200.0 × 149.9 × 160.0 mm, volume 1425.8 cm³ (11335.3 g in stainless steel (grade not stated; 316L density used) by handbook density; 3807.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.1x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0734 (up axis y, height 149.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.1 (up axis y, height 149.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0867 (up axis z, height 159.98 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the flow and stem axes, trimmed to about 108 x 47 mm around the ball cavity and bore, on the T3 plate

## Printing it on FT-1

The housing is about 200 x 150 x 160 mm, too big for FT-1 whole (best about 0.1x, on the D40 plate). The slab through the ball cavity, bore and stem bore at full size is the useful coupon: it holds the thick pressure wall around the cavity and the internal bores that would need support or a self-supporting (teardrop) roof when printed with the flow axis horizontal.
