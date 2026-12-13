# F-22 cockpit kick panel bracket (titanium): reconstruction

Bracket in the F-22 cockpit kick panel; a printed titanium part replaced an aluminum one when the original was out of production (S1).

Catalog row `f22-cockpit-kick-panel-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material Titanium (Ti-6Al-4V assumed; replaced an aluminum part). **Fidelity D**: only the name, the material swap and the process are published (S1); the shape is a plausible L-bracket.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`f22-cockpit-kick-panel-bracket.step`](f22-cockpit-kick-panel-bracket.step), [`f22-cockpit-kick-panel-bracket.stl`](f22-cockpit-kick-panel-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [F-22 Raptor fitted with 3D printed titanium part](https://3dprintingindustry.com/news/f-22-raptor-fitted-with-3d-printed-titanium-part-147384/) (3D Printing Industry, 2019-01-18) | copyrighted, cited only | names the part (cockpit kick panel bracket) and the change from aluminum to titanium; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing geometric is published (S1). An L-bracket with a gusset, two edge flanges, three fastener holes and two lightening holes, about 90 x 50 x 35 mm, stands in for it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `leg_a` | 90 mm | est.: palm-to-forearm size bracket | +-35 mm |
| `leg_b` | 50 mm | est. | +-20 mm |
| `width` | 35 mm | est. | +-15 mm |
| `thk` | 3 mm | est.: sheet-bracket thickness | +-1.5 mm |
| `hole` | 5 mm | est.: fastener clearance | +-1.5 mm |
| `lighten` | 14 mm | est.: lightening hole | unknown |
| `flange` | 8 mm | est.: edge stiffening flange height | +-4 mm |

## What the evidence pins down

- titanium, replacing an aluminum bracket in the cockpit kick panel

## Still guessed

- everything geometric
- **Plausible, not from evidence:** L shape with gusset and edge flanges
- **Plausible, not from evidence:** all dimensions, hole sizes and positions

## Model and FT-1

- Bounding box 90.0 × 35.0 × 50.0 mm, volume 18.6 cm³ (None g in Titanium (Ti-6Al-4V assumed; replaced an aluminum part) by handbook density; 49.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.348x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis y, height 35.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.348 (up axis y, height 35.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.215 (up axis z, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the horizontal leg (90 x 35 x 3 mm plus flanges) at full size flat on the T3 plate

## Printing it on FT-1

Whole part is 90 x 35 x 53 mm; on the T3 plate it must be laid on its side (53 mm tall exceeds 11 mm), so FT-1's best scale is lower. Print the **horizontal leg with its flanges** (90 x 35 x 11 mm) at full size on the T3 plate: it checks 3 mm walls and 5 mm holes. Titanium is not an FT-1 alloy yet; use 316L or AlSi10Mg for geometry.
