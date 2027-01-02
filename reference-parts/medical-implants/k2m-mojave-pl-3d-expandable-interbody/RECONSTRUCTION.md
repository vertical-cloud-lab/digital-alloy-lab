# K2M MOJAVE PL 3D expandable cage, 11 x 24 mm, 9 mm collapsed (3D-printed Ti, ASTM F3001): reconstruction

Inserted collapsed from behind into the lumbar disc space, then expanded so the front and back heights restore disc height and lordosis; it holds bone graft while the vertebrae fuse.

Catalog row `k2m-mojave-pl-3d-expandable-interbody` in [`../catalog.md`](../catalog.md). Process powder bed fusion (Lamellar 3D Titanium Technology), material Ti-6Al-4V ELI (ASTM F3001). **Fidelity B**: 11 x 24 mm and the 9 mm collapsed / 12 mm expanded heights are stated in the GUDID record (S5); the outline details and the expansion mechanism are not public.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `k2m-mojave-pl-3d-expandable-interbody.step`, `k2m-mojave-pl-3d-expandable-interbody.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MOJAVE Expandable Interbody System 510(k) summary (K171097)](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K171097.pdf) (US FDA, 2017-05-10) | US-gov public record | materials (ASTM F3001) |
| S2 | [MOJAVE Expandable Interbody System 510(k) summary (K163364)](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163364.pdf) (US FDA, 2017-03-15) | US-gov public record | original clearance, same materials |
| S3 | [K2M Launches MOJAVE 3D-Printed Expandable Posterior Lumbar Interbody](https://www.orthoworld.com/k2m-launches-mojave-3d-printed-expandable-posterior-lumbar-interb) (ORTHOWORLD, 2017-06-22) | copyrighted, cited only | 3D printing |
| S4 | [K2M Launches MOJAVE PL 3D Expandable Interbody](https://www.orthoworld.com/k2m-launches-mojave-pl-3d-expandable-interbody) (ORTHOWORLD, 2018-05-16) | copyrighted, cited only | US launch |
| S5 | [FDA GUDID device record 7012-2112409C-G3, MOJAVE Expandable Interbody with Set Screw, Size 11x24x9-12 mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%227012-2112409C-G3%22) (US FDA / NLM, 2026-12) | US-gov public record | 11 x 24 mm, 9 mm collapsed, 12 mm expanded |
| S6 | [MOJAVE Expandable Interbody System 510(k) summary (K193203)](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193203.pdf) (US FDA, 2020-02-18) | US-gov public record | later clearance, same materials |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Bullet outline extruded flat at the 9 mm collapsed height; windows, teeth and the inserter hole cut from it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 24 mm | S5 GUDID (stated length) | exact |
| `W` | 11 mm | S5 GUDID (stated width) | exact |
| `H` | 9 mm | S5 GUDID (stated collapsed height; 12 mm expanded) | exact |
| `nose` | 6 mm | est.: bullet nose length | +-2 |
| `tip_w` | 4 mm | est. | +-1 |
| `window_l` | 9 mm | est.: central graft window | +-3 |
| `window_w` | 4.5 mm | est. | +-1 |
| `side_window_l` | 7 mm | est.: lateral window | +-2 |
| `side_window_h` | 3.5 mm | est. | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.5 mm | est. | +-0.2 |
| `inserter_d` | 4 mm | est.: inserter and expansion-driver hole at the trailing end | +-0.5 |

## What the evidence pins down

- 11 x 24 mm footprint; 9 mm collapsed and 12 mm expanded (S5)
- ASTM F3001 titanium (S1)

## Still guessed

- nose, windows and teeth
- the split into printed endplates and machined mechanism parts
- the Lamellar porous structure, which has no published pore size
- **Plausible, not from evidence:** bullet nose
- **Plausible, not from evidence:** graft and side windows
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the expansion wedge and set screw are not modeled: the cage is in its collapsed state

## Model and FT-1

- Bounding box 24.0 × 11.0 × 9.0 mm, volume 1.5 cm³ (None g in Ti-6Al-4V ELI (ASTM F3001) by handbook density; 4.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.22 (up axis z, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.41 (up axis z, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.819 (up axis z, height 9.0 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole cage lying flat.

## Regulatory route

- Regulator: FDA 510(k) K163364 (2017-03); K171097 (2017-05); K193203 (2020-02)
