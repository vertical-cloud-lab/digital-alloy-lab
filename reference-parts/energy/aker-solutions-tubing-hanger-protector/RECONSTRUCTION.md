# Aker Solutions / Aker BP printed subsea tubing hanger protector (recycled steel powder, DNV-ST-B203): reconstruction

Temporary protective cap on a subsea tubing hanger: it covers the hanger's hydraulic and electric couplers while the tubing is run. Printing it from site scrap used 13 kg of powder instead of machining 227 kg of stainless steel (S1).

Catalog row `aker-solutions-tubing-hanger-protector` in [`../catalog.md`](../catalog.md). Process LPBF (DMG Mori Lasertec), recycled steel powder, material 316L. **Fidelity D**: S1 and S2 give the function, the powder and conventional masses, the process and the standards, with one photo and no dimensions or alloy. The annular cap, its ribs, bosses and slots are plausible, sized so the model weighs about the 13 kg powder budget.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aker-solutions-tubing-hanger-protector.step`](aker-solutions-tubing-hanger-protector.step), [`aker-solutions-tubing-hanger-protector.stl`](aker-solutions-tubing-hanger-protector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The resource savings in a 3D printing partnership](https://www.akersolutions.com/news/news-archive/2023/the-resource-savings-in-a-3d-printing-partnership) (Aker Solutions, 2023-09-06) | copyrighted, cited only | tubing hanger protector shielding the tubing hanger's hydraulic and electric control components during tubing installation; 13 kg of steel powder against 227 kg of steel for the conventional stainless protector; over 80% of the powder from the Tranby site's own scrap (F3nice), printed by Additech; API level 1, certified to DNV-SE-0568 and DNV-ST-B203; 34 kg CO2 against 237 kg |
| S2 | [Norwegian oil leader 3D prints critical subsea part](https://3dprint.com/303280/norwegian-oil-leader-3d-prints-critical-subsea-part/) (3DPrint.com, 2023) | copyrighted, cited only | LPBF on a DMG Mori Lasertec machine (catalog row) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give the function, the masses, the recycled powder, the process and the standards; no dimension is public.
2. The model is an inverted-U annular cap (300 mm across, 160 mm bore, 70 mm tall) with eight radial ribs, four retaining-screw bosses and four handling slots, sized so its mass (`model_mass`) is about 80% of the 13 kg of powder S1 states (the rest for supports and machining stock, our assumption).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 300 mm | est.: top of a subsea tubing hanger (S1 gives no size) | +-60 |
| `id` | 160 mm | est.: clears the production bore and running-tool interface | +-40 |
| `height` | 70 mm | est. | +-20 |
| `top_t` | 9 mm | est.: chosen with the walls so the part weighs about 80% of the 13 kg powder budget (S1), leaving some for supports and machining | +-2 |
| `wall_t` | 8 mm | est. | +-2 |
| `n_ribs` | 8 count | est.: radial stiffening ribs under the top plate | +-4 |
| `rib_t` | 5 mm | est. | +-2 |
| `n_bolts` | 4 count | est.: retaining screws | +-2 |
| `bolt_d` | 14 mm | est.: M12 clearance | +-3 |
| `n_slots` | 4 count | est.: lifting / handling slots in the outer skirt | +-2 |
| `model_mass` | 10.1 kg | computed from the model at 7.95 g/cm3; S1: 13 kg of powder |  |

## What the evidence pins down

- shields the tubing hanger's hydraulic and electric control components during tubing installation (S1)
- 13 kg of powder against 227 kg of steel; over 80% of the powder from site scrap; 34 kg CO2 against 237 kg (S1)
- API level 1 with DNV-SE-0568 and DNV-ST-B203 (S1); LPBF on a DMG Mori Lasertec (S2)

## Still guessed

- every dimension
- the shape (cap, sleeve or cover)
- the steel grade
- **Plausible, not from evidence:** 300 mm annular cap, 160 mm bore, 70 mm tall
- **Plausible, not from evidence:** 9 mm top plate, 8 mm inner and outer skirts, eight 5 mm ribs
- **Plausible, not from evidence:** four retaining-screw bosses and four handling slots
- **Plausible, not from evidence:** alloy drawn as 316L (S1 says steel; conventional ones are stainless)

## Model and FT-1

- Bounding box 299.8 × 299.9 × 70.0 mm, volume 1264.4 cm³ (10052.2 g in 316L by handbook density; 3376.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0693 (up axis z, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab across the cap's wall and one rib (70 x 70 mm) on T3; or a 0.16x scale model lying flat on T3

## Printing it on FT-1

The protector is about 300 mm across, so on FT-1 it is a 0.16x model on T3 or a full-size slab of its cross-section on T3. Its
interest for the lab is the feedstock: powder atomized from site scrap and qualified to DNV-ST-B203, which is the route the
atomizer could take with the lab's own steel scrap.
