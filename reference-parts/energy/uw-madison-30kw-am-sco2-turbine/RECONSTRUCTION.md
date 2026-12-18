# UW-Madison 30 kW internally cooled sCO2 turbine wheel (Haynes 282, metal AM), plausible radial-inflow reconstruction: reconstruction

Middle expansion stage of a recompression sCO2 Brayton cycle test loop: an internally cooled 30 kW radial turbine meant to run at about 800 C and 11 MPa (S1).

Catalog row `uw-madison-30kw-am-sco2-turbine` in [`../catalog.md`](../catalog.md). Process metal AM (process proprietary), material Haynes 282. **Fidelity D**: S1 states the 30 kW class, the Haynes 282 AM wheel, internal cooling, and the 800 C and 11 MPa design point; the geometry is proprietary and no dimension was read. A typical 72 mm radial-inflow wheel with 13 blades and plausible internal cooling passages is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uw-madison-30kw-am-sco2-turbine.step`](uw-madison-30kw-am-sco2-turbine.step), [`uw-madison-30kw-am-sco2-turbine.stl`](uw-madison-30kw-am-sco2-turbine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Experimental validation of a high-temperature test facility for future additive manufactured supercritical CO2 turbomachinery](https://doi.org/10.1115/1.4069021) (ASME J. Eng. Gas Turbines Power (as cited by the Edison answer), 2025) | copyrighted, cited only | 30 kW internally cooled sCO2 turbine of Haynes 282 made by metal AM (process proprietary) for the middle expansion stage of a recompression Brayton cycle; design point 800 C and 11 MPa; the test facility was validated to 700 C, 9 MPa and 0.40 kg/s with an orifice; turbine test pending; geometry proprietary |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 30 kW class, alloy, design point and loop validation; the wheel's geometry is proprietary.
2. A 72 mm radial-inflow wheel: a revolved hub with a bore, 13 backward-swept 1.6 mm blades trimmed to a meridional
   envelope that turns the flow from radial to axial.
3. Plausible cooling: a 3.6 x 3 mm annular cavity in the disc fed by twelve radial 1 mm holes from the bore, with twelve blind holes
   toward the blade roots.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `power_kw` | 30 kW | S1 (stated class) | 0 |
| `tip_dia` | 72 mm | est.: a typical small radial-inflow wheel at 30 kW (S1 is proprietary) | +-30 % |
| `height` | 42 mm | est. | +-30 % |
| `blades` | 13 count | est. | +-3 |
| `blade_t` | 1.6 mm | est. | +-0.5 |
| `inlet_b` | 5 mm | est.: inlet blade height | +-2 |
| `bore` | 11 mm | est.: shaft bore | +-3 |
| `cool_radial` | 12 count | plausible: radial cooling holes from the bore | +-4 |
| `cool_dia` | 1 mm | plausible | +-0.4 |
| `design_c` | 800 C | S1 (stated design point) | 0 |
| `design_mpa` | 11 MPa | S1 (stated design point) | 0 |

## What the evidence pins down

- internally cooled 30 kW sCO2 turbine wheel in Haynes 282 for the middle expansion stage of a recompression Brayton cycle (S1)
- design point 800 C and 11 MPa; test loop validated to 700 C, 9 MPa, 0.40 kg/s with an orifice; turbine test pending (S1)

## Still guessed

- every dimension
- blade shape
- the cooling-passage layout
- manufacturing process
- **Plausible, not from evidence:** 72 mm tip diameter, 42 mm tall, 13 constant-thickness blades (the real blades are 3D-twisted)
- **Plausible, not from evidence:** an unshrouded blade ring trimmed to a meridional envelope
- **Plausible, not from evidence:** a 3.6 x 3 mm annular cavity in the disc at 48 mm diameter, fed by twelve 1 mm radial holes from the bore, with twelve blind 1 mm holes up toward the blade roots
- **Plausible, not from evidence:** 11 mm bore

## Model and FT-1

- Bounding box 72.0 × 72.0 × 42.0 mm, volume 81.8 cm³ (678.5 g in Haynes 282 by handbook density; 218.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.357x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.262 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.357 (up axis z, height 42.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.289 (up axis z, height 42.0 mm)
- Fine features: smallest channel/hole 0.357 mm at 0.357 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut from the wheel through the ring cavity and two blades, full size on D40

## Printing it on FT-1

The wheel (72 mm, 42 mm tall) does not fit FT-1 whole: print at 0.36x on D40 or cut a full-size 15 mm slab through the disc
with the cooling ring. 1 mm cooling holes sit near FT-1's powder-clearing threshold; Haynes 282 is not an FT-1 alloy.
