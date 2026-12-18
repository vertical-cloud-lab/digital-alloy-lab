# K2M CAPRI corpectomy cage, 14 x 18 mm, 18 mm collapsed (Ti-6Al-4V ELI, ASTM F3001): reconstruction

Replaces a vertebral body removed for tumor, fracture or deformity; it spans the gap between the vertebrae above and below and holds bone graft while they fuse, with plates or screws and rods for support.

Catalog row `k2m-capri-corpectomy-cage` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001 alloy), material Ti-6Al-4V ELI (ASTM F3001). **Fidelity B**: the 14 x 18 mm footprint and 18-21 mm height range are stated in the GUDID record (S4); the outline, windows, teeth and mechanism are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `k2m-capri-corpectomy-cage.step`, `k2m-capri-corpectomy-cage.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [CAPRI Corpectomy Cage System 510(k) summary (K170055)](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K170055.pdf) (US FDA, 2017-04-13) | US-gov public record | materials (ASTM F3001) |
| S2 | [CAPRI Corpectomy Cage System 510(k) summary (K171704)](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171704.pdf) (US FDA, 2017-08-31) | US-gov public record | materials |
| S3 | [SANTORINI and CAPRI Corpectomy Cage Systems 510(k) summary (K180665)](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K180665.pdf) (US FDA, 2018-11-28) | US-gov public record | materials, cervical indication |
| S4 | [FDA GUDID device record 7512-21821L0-G3, CAPRI Corpectomy Cage with Set Screw, Size 14x18mm, 18-21mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%227512-21821L0-G3%22) (US FDA / NLM, 2026-12) | US-gov public record | 14 x 18 mm footprint, 18-21 mm height |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded-rectangle outline extruded to the 18 mm collapsed height; graft bore, side windows, teeth and the inserter hole cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 18 mm | S4 GUDID (stated width, 18 mm) | exact |
| `W` | 14 mm | S4 GUDID (stated length, 14 mm) | exact |
| `H` | 18 mm | S4 GUDID (stated range 18-21 mm; modeled collapsed) | exact |
| `corner_r` | 5 mm | est.: rounded outline | +-2 |
| `bore_l` | 9 mm | est.: central graft bore | +-2 |
| `bore_w` | 6 mm | est. | +-1.5 |
| `side_window_l` | 6 mm | est.: lateral windows | +-2 |
| `side_window_h` | 8 mm | est. | +-2 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.5 mm | est. | +-0.2 |
| `inserter_d` | 3.5 mm | est.: inserter and set-screw hole | +-0.5 |

## What the evidence pins down

- 14 x 18 mm footprint; 18 mm collapsed, 21 mm expanded (S4)
- ASTM F3001 titanium alloy (S1, S3)

## Still guessed

- outline shape
- bore and windows
- teeth
- which features are printed
- **Plausible, not from evidence:** rounded outline
- **Plausible, not from evidence:** central graft bore
- **Plausible, not from evidence:** side windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the expansion mechanism and end caps are not modeled: the cage is drawn collapsed, as one solid

## Model and FT-1

- Bounding box 18.0 × 14.0 × 18.0 mm, volume 2.5 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001) by handbook density; 6.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis y, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.07 (up axis y, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.833 (up axis x, height 18.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall). Print the whole cage lying on one 18 x 18 mm side, so it stands 14 mm tall.

## Regulatory route

- Regulator: FDA 510(k) K170055 (2017-04); K171704 (2017-08); K180665 (2018-11); K211320 (2022-02)
