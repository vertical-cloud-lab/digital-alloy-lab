# Titanium compressor blade with a LENS DED tip repair (Optomec CS-250 / Acme automated cell, 2022): reconstruction

Restores the worn tips of titanium compressor blades, so blades whose tips were rubbed short by the casing go back into service instead of being scrapped. Acme's line grinds the damaged tip flat, Optomec's CS-250 5-axis LENS cell lays titanium back on in argon along tool paths fitted to each blade's measured wear and distortion, and a finishing station blends the deposit to the airfoil; capacity is 85,000 blades a year, for commercial MRO and U.S. DoD engine repair centers (S1).

Catalog row `optomec-acme-blade-tip-repair` in [`../catalog.md`](../catalog.md). Process DED-powder (LENS) repair, material Ti-6Al-4V. **Fidelity D**: no blade or deposit geometry is published (S1 names only the cell, titanium compressor blades and the capacity); the blade, its dovetail and the as-clad tip deposit are representative estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`optomec-acme-blade-tip-repair.step`](optomec-acme-blade-tip-repair.step), [`optomec-acme-blade-tip-repair.stl`](optomec-acme-blade-tip-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Two companies unveil automated work cell for additive repair of turbine parts](https://www.digitalengineering247.com/article/two-companies-unveil-automated-work-cell-for-additive-repair-of-turbine-parts/Additive-Manufacturing) (Digital Engineering 24/7, 2022-09-16) | copyrighted, cited only | Optomec CS-250 5-axis LENS DED cladding machine plus Acme blade-tip grinding and post-clad finishing stations, pallet and robot handling; argon atmosphere; tool paths adapt to each blade's wear and distortion; capacity 85,000 titanium compressor blades a year; process certified by civil aviation authorities |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process and capacity only, so the blade is representative: a mid-stage titanium compressor blade,
   50 mm span and 30 mm chord, cambered sections thinning from 8 % to 4 % thick with 22 deg of twist, on a platform
   and axial dovetail.
2. The repair is drawn as delivered by the cladding station: the airfoil ends at the 1.5 mm ground plane and a
   2.3 mm deposit (the restored tip plus about 0.8 mm overbuild) stands 0.25 mm proud of each face, ready for
   post-clad finishing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 50 mm | est.: representative mid-stage titanium compressor blade; no published value | +-50 % |
| `chord` | 30 mm | est.: representative mid-stage titanium compressor blade; no published value | +-50 % |
| `tc_root` | 0.08 - | est.: representative mid-stage titanium compressor blade; no published value; thickness/chord at the root | +-0.02 |
| `tc_tip` | 0.04 - | est.: representative mid-stage titanium compressor blade; no published value; thickness/chord at the tip | +-0.015 |
| `camber` | 0.05 - | est.: representative mid-stage titanium compressor blade; no published value; NACA-style camber | +-0.02 |
| `twist` | 22 deg | est.: representative mid-stage titanium compressor blade; no published value; stagger change root to tip | +-10 |
| `ground` | 1.5 mm | est.: worn tip ground back before cladding (S1: a tip-grinding station precedes cladding) | +-1 |
| `clad_h` | 2.3 mm | est.: deposit height, the ground-off 1.5 mm plus about 0.8 mm overbuild for finishing | +-1 |
| `clad_over` | 0.25 mm | est.: as-clad bead stands proud of each airfoil face before post-clad finishing | +-0.15 |
| `root_w` | 34 mm | est.: representative mid-stage titanium compressor blade; no published value; dovetail root length | +-40 % |
| `root_h` | 10 mm | est.: representative mid-stage titanium compressor blade; no published value | +-40 % |
| `platform_t` | 2.5 mm | est.: representative mid-stage titanium compressor blade; no published value | +-1 |

## What the evidence pins down

- the repair sequence: tip grinding, 5-axis LENS cladding in argon with tool paths adapted to each blade, then post-clad finishing (S1)
- titanium compressor blades, 85,000 a year (S1)

## Still guessed

- which engine, stage and blade
- deposit height and overbuild
- alloy grade
- **Plausible, not from evidence:** the blade: 50 mm span, 30 mm chord, NACA-style cambered sections thinning from 8 % to 4 %, 22 deg twist, platform and axial dovetail
- **Plausible, not from evidence:** the repair: the worn tip ground back 1.5 mm, then 2.3 mm of deposit standing 0.25 mm proud of each face before finishing
- **Plausible, not from evidence:** Ti-6Al-4V: S1 says titanium only

## Model and FT-1

- Bounding box 34.0 × 16.0 × 63.2 mm, volume 7.0 cm³ (30.9 g in Ti-6Al-4V by handbook density; 18.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.688x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis y, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.507 (up axis y, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.322 (up axis x, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: the blade's top 11 mm with the deposit (about 32 x 8 x 11 mm) on the T3 or D40 plate, as a thin-airfoil tip coupon

## Printing it on FT-1

The whole blade (about 34 x 16 x 64 mm) is too tall for FT-1, but the airfoil's top 11 mm, tip deposit included,
fits either plate full size. Its 1.2 mm tip thickness is printable; the sharp leading and trailing edges are below
FT-1's resolution and print rounded. This is a stand-in geometry for DED tip repair, not a specific engine's blade.
