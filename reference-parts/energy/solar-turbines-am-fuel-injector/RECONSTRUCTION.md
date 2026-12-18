# Solar Turbines fuel injector made by AM in Alloy X: reconstruction

Fuel injector of a Solar Turbines gas turbine combustor, printed in Alloy X (S1). The drawing is a lean-premix injector with a feed stem, a swirler and a premix cup; the real design is not public.

Catalog row `solar-turbines-am-fuel-injector` in [`../catalog.md`](../catalog.md). Process LPBF (est.), material Hastelloy X. **Fidelity D**: The sources name the part and the alloy (Alloy X is Hastelloy X), and S3's abstract says it is a PBF-LB copy of the DLE production injector, interchangeable with it; no dimension, drawing or photo scale is public. Shape is a typical lean-premix injector of its class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`solar-turbines-am-fuel-injector.step`](solar-turbines-am-fuel-injector.step), [`solar-turbines-am-fuel-injector.stl`](solar-turbines-am-fuel-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility](../) (Cardiff University review (as cited by the Edison answer; not read for this reconstruction), 2021) | copyrighted, cited only | Solar Turbines AM fuel nozzle in Alloy X (catalog row) |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary; names ASME GT2024-122064 |
| S3 | [Design and verification of a fully interchangeable additively manufactured production injector](https://doi.org/10.1115/GT2024-122064) (Solar Turbines, ASME Turbo Expo GT2024-122064, 2024) | copyrighted, cited only | abstract, read from Crossref's public metadata: an injector printed by laser powder bed fusion (PBF-LB) to match the legacy DLE production injector, fully interchangeable with it; in-house AM technology not bound by the 45 deg build-angle rule, used to print matching flow features; fuel-air mixing, velocity and exit profiles matched; rig and full-scale engine tests verified interchangeability and equivalent performance and emissions; no dimensions in the abstract |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part and alloy; the Edison search named GT2024-122064 (Solar Turbines AM production injector), which
   was not read.
2. A stem-and-head injector is drawn at a plausible size: 10 vanes at 45 deg on a hollow hub fed from the stem bore,
   0.9 mm fuel holes, premix cup.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_od` | 52 mm | est.: injector head of a ~5-15 MW Solar machine (SoLoNOx annular combustor) | +-35 % |
| `stem_od` | 22 mm | est. | +-8 |
| `stem_len` | 110 mm | est. | +-35 % |
| `head_len` | 60 mm | est. | +-35 % |
| `flange_od` | 60 mm | est. | +-30 % |
| `vanes` | 10 count | plausible | +-3 |
| `vane_t` | 2 mm | plausible | +-0.8 |
| `vane_angle` | 45 deg | plausible | +-10 |
| `fuel_hole` | 0.9 mm | plausible: holes in vane trailing region | unknown |
| `wall` | 1.8 mm | plausible | +-0.6 |

## What the evidence pins down

- Solar Turbines makes a fuel nozzle/injector by AM in Alloy X (S1)
- Alloy X is Hastelloy X
- PBF-LB, matching and interchangeable with the DLE production injector, verified in rig and full-scale engine tests (S3)

## Still guessed

- everything but the alloy
- **Plausible, not from evidence:** 52 mm head, 22 mm stem, 170 mm long overall
- **Plausible, not from evidence:** 10 swirler vanes at 45 deg on a hollow hub, 0.9 mm fuel holes
- **Plausible, not from evidence:** the geometry

## Model and FT-1

- Bounding box 59.9 × 60.0 × 170.0 mm, volume 83.2 cm³ (684.0 g in Hastelloy X by handbook density; 222.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.2x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis x, height 59.94 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.2 (up axis y, height 59.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis y, height 59.97 mm)
- Fine features: smallest wall 0.36 mm at 0.2 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.18 mm at 0.2 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the head's swirler zone, an 11 mm slice (z 26-37 from the flame face): 52 mm OD fits the D40 plate only at 0.7x, the T3 plate at full size

## Printing it on FT-1

170 mm long; print the 11 mm swirler slice at full size on the T3 plate. The 0.9 mm fuel holes are near the hole limit.
