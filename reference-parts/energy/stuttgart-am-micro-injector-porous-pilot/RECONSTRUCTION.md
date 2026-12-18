# Stuttgart AM micro-injector with porous pilot plate (IN718 LPBF, 400 um channels, 200 um pores): reconstruction

Fuel-injection insert for hydrogen-rich gas-turbine burners: a field of microchannels mixes fuel and air and a porous pilot plate keeps the flame from flashing back (S1).

Catalog row `stuttgart-am-micro-injector-porous-pilot` in [`../catalog.md`](../catalog.md). Process LPBF (75 W, 1,000 mm/s, 20 um layers, 30 um spot), material IN718. **Fidelity D**: S1 states the feature sizes (400 um channels, 200 um pores, porosity 0.32) and the process parameters, but no overall size or layout is read from a figure. The body, channel field and pilot plate are plausible shapes built around the stated feature sizes, with a few hundred features instead of thousands.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`stuttgart-am-micro-injector-porous-pilot.step`](stuttgart-am-micro-injector-porous-pilot.step), [`stuttgart-am-micro-injector-porous-pilot.stl`](stuttgart-am-micro-injector-porous-pilot.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AM enabled injection systems for enhanced fuel flexibility](https://doi.org/10.1051/e3sconf/202566301012) (E3S Web of Conferences 663:01012, 2025) | CC BY 4.0 | IN718 micro-injector with static mixer and a porous pilot plate; 400 um microchannels, 200 um micropores, porosity 0.32 in the porous region; LPBF (75 W, 1,000 mm/s, 20 um layers, 30 um spot); 80% H2 / 20% CH4 with air at equivalence ratio 0.55 (1,647 K adiabatic flame temperature); read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 400 um channels, 200 um pores and porosity 0.32; no overall dimensions are read.
2. A 24 mm x 12 mm body carries about 250 straight 0.4 mm channels on a 1.1 mm hex pitch, leaving a central 6 mm pilot
   region.
3. The pilot region is a plenum from below closed by a 2.5 mm porous plate with 0.2 mm hex pores at 0.336 mm pitch,
   which gives a 0.32 porosity (ligaments of 0.14 mm, below FT-1's resolution threshold).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chan_dia` | 0.4 mm | S1 (stated: 400 um microchannels) | +-0.05 |
| `pore_dia` | 0.2 mm | S1 (stated: 200 um micropores) | +-0.03 |
| `porosity` | 0.32 - | S1 (stated, porous region) | +-0.03 |
| `pore_pitch` | 0.336 mm | derived: hex pattern of 0.2 mm pores giving porosity 0.32 | +-0.02 |
| `body_dia` | 24 mm | est.: lab-scale injector insert | +-8 |
| `body_h` | 12 mm | est. | +-4 |
| `chan_pitch` | 1.1 mm | est.: plausible hex pitch for 400 um channels | +-0.3 |
| `chan_field_r` | 9 mm | est. | +-3 |
| `pilot_dia` | 6 mm | est. | +-2 |
| `pilot_t` | 2.5 mm | est.: porous plate thickness | +-1 |

## What the evidence pins down

- 400 um microchannels and 200 um micropores, porosity 0.32 in the porous region (S1)
- IN718 by LPBF at 75 W, 1,000 mm/s, 20 um layers, 30 um spot (S1)
- 80% H2 / 20% CH4 and air, equivalence ratio 0.55, 1,647 K adiabatic flame temperature (S1)

## Still guessed

- overall size and shape
- channel layout and count
- pilot plate size, thickness and pore pattern
- the static mixer's geometry
- **Plausible, not from evidence:** 24 mm body with a 28 mm flange, 12 mm tall
- **Plausible, not from evidence:** about 250 microchannels of 0.4 mm on a hex 1.1 mm pitch (the real part has far more and a space-filling mixer geometry)
- **Plausible, not from evidence:** 6 mm porous pilot plate 2.5 mm thick above a plenum, about 340 hex pores of 0.2 mm
- **Plausible, not from evidence:** thin flange ring

## Model and FT-1

- Bounding box 28.0 × 28.0 × 12.0 mm, volume 5.0 cm³ (41.2 g in IN718 by handbook density; 13.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis z, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.25 (up axis z, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.743 (up axis z, height 12.0 mm)
- Fine features: smallest wall 0.136 mm full size: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.2 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole insert (28 mm flange, 12 mm tall) fits the D40 circle at full size, so print it whole

## Printing it on FT-1

At 28 mm x 12 mm the whole insert fits FT-1's D40 plate at full size. The
0.2 mm pores with 0.14 mm ligaments are below FT-1's wall threshold and the 0.4 mm channels are at its hole threshold:
this is a direct FT-1 resolution benchmark (S1's own LPBF used a 30 um spot). Print with the axis vertical; expect
the pores to close or stay powder-filled at FT-1's 76 um spot.
