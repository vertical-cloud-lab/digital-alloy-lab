# Rudder stock of the heavy-lift ship M/V Rolldock Sea, cone rebuilt with three layers of Inconel 625 by laser cladding (DNV-approved procedure, 2026): reconstruction

Rudder stock: the shaft that carries the rudder blade on its lower cone and is turned by the steering gear at its upper end (S1).

Catalog row `marineshaft-dnv-rolldock-sea-rudder-stock-cone-in625` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of Inconel 625, three layers, on the rudder stock's cone; machined and blue-fitted, material HSLA steel. **Fidelity D**: S1 names the part, the cladding and the approval but gives no size, so a typical rudder stock is drawn (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-dnv-rolldock-sea-rudder-stock-cone-in625.step` and `marineshaft-dnv-rolldock-sea-rudder-stock-cone-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Keeping docking schedules on track](https://cyprusshippingnews.com/2026/06/16/keeping-docking-schedules-on-track/) (Cyprus Shipping News (MarineShaft's case note), 2026-06-16) | copyrighted, cited only | M/V Rolldock Sea, dry-docked in Portugal: the rudder stock cone's blue fit was below class tolerance; 'The repair included laser cladding of the rudder stock cone with three layers of Inconel 625'; 'The repair procedure was approved by DNV.'; machined to original dimensions and blue-fitted to the rudder blade cone; rudder stock sleeve replaced; NDT by FORCE Technology; complete in 11 days; a rudder repair for the sister ship M/V Rolldock Sky followed (no details) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A solid stock revolved from one profile: nut thread, lower cone, body and upper cone, all at typical proportions. The three clad layers (about 2.4 mm of Inconel 625) were machined back to the original cone, so they lie inside the drawn surface and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_layers` | 3 count | S1 stated: three layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes | +-0.3 mm |
| `D` | 420 mm | est.: rudder stock of a heavy-lift ship about 150 m long | +-35 % |
| `L` | 4800 mm | est. | +-40 % |
| `cone_len` | 700 mm | est.: lower cone into the rudder blade, about 1.7 D | +-30 % |
| `taper` | 0.0833333 ratio | est.: 1:12 on diameter | 1:8 to 1:15 |
| `nut_d` | 260 mm | est.: threaded end for the rudder nut | +-20 % |
| `nut_len` | 180 mm | est. | +-30 % |
| `up_cone_len` | 450 mm | est.: upper cone for the steering gear's rotor | +-30 % |
| `up_taper` | 0.0666667 ratio | est.: 1:15 on diameter | 1:10 to 1:20 |

## What the evidence pins down

- the rudder stock cone of M/V Rolldock Sea, out of class tolerance at the blue fit (S1)
- three layers of Inconel 625 by laser cladding, machined to the original size and blue-fitted to the rudder blade (S1)
- repair procedure approved by DNV; NDT by FORCE Technology; 11 days (S1)

## Still guessed

- every size of the stock and its cones
- the stock's steel
- **Plausible, not from evidence:** 420 mm across and 4.8 m long (not stated)
- **Plausible, not from evidence:** a 700 mm lower cone at 1:12 above a nut thread, and a 1:15 upper cone for the steering gear
- **Plausible, not from evidence:** no keyways or bearing liners drawn
- **Plausible, not from evidence:** forged steel drawn as HSLA steel (7.85 g/cm3)

## Model and FT-1

- Bounding box 4800.0 × 419.5 × 419.8 mm, volume 632331.8 cm³ (4963804.6 g in HSLA steel by handbook density; 1688325.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0234x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0234 (up axis y, height 419.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0074 (up axis y, height 419.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0043 (up axis y, height 419.53 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the clad lower cone (Inconel 625 over the stock steel, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad cone (three Inconel 625 layers over steel, up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

The same job replaced the rudder stock sleeve (not additive). The sister ship Rolldock Sky's rudder repair is not described and is not cataloged.
