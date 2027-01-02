# UW-Madison 30 kW internally cooled sCO2 turbine wheel (Haynes 282, metal AM), 53.6 mm, plausible radial-inflow shape: reconstruction

Middle expansion stage of a recompression sCO2 Brayton cycle test loop: an internally cooled 30 kW radial turbine meant to run at about 800 C and 11 MPa and 80,000 rpm (S1, S4).

Catalog row `uw-madison-30kw-am-sco2-turbine` in [`../catalog.md`](../catalog.md). Process metal AM (process proprietary), material Haynes 282. **Fidelity D**: S3 states the wheel diameter (53.594 mm) and S1 and S4 the speed, power and design point, but the geometry was designed by an industry partner and is proprietary (S4); no drawing or photo of the wheel is public. A patent under the same DOE award (S5) shows the type: a radial-inflow rotor with hollow, internally cooled blades. The blades, hub and cooling passages here are plausible, drawn at a 72 mm reference and scaled to the stated diameter.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uw-madison-30kw-am-sco2-turbine.step`](uw-madison-30kw-am-sco2-turbine.step), [`uw-madison-30kw-am-sco2-turbine.stl`](uw-madison-30kw-am-sco2-turbine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Experimental validation of a high-temperature test facility for future additive manufactured supercritical CO2 turbine testing](https://doi.org/10.1115/1.4069021) (ASME J. Eng. Gas Turbines Power 147(11) (accepted manuscript OSTI 3107265), 2025) | copyrighted, cited only | 30 kW internally cooled sCO2 turbine of Haynes 282 made by metal AM for the middle of three expansion stages; design point 800 C and 11 MPa, 80,000 rpm; the test facility was validated to 700 C, 9 MPa and 0.40 kg/s with an orifice standing in for the turbine |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |
| S3 | [Scaling considerations for supercritical carbon dioxide cycles including turbomachinery loss models](https://doi.org/10.1016/j.applthermaleng.2026.130646) (Applied Thermal Engineering 295, 130646 (accepted manuscript OSTI 3030710), 2026) | copyrighted, cited only | Table 1, the baseline turbine (the one installed in S1's facility): wheel diameter 53.594 mm with 0.508 mm radial and 0.762 mm axial clearance; labyrinth seal 13.462 mm (8 teeth, 1.69 mm pitch, 0.25 mm thick); generator rotor 42.600 mm with a 1.2 mm gap |
| S4 | [Design of a high-temperature test facility for an additive manufactured supercritical carbon dioxide turbine (paper 104)](https://sco2symposium.com/proceedings2024/104-paper.pdf) (8th International sCO2 Power Cycles Symposium, 2024) | copyrighted, cited only | the turbine-generator was designed and built by an industry partner (RTX's research center) and is proprietary; 800 C, 11 MPa in, 8 MPa out, 0.43 kg/s; blade cooling flow 0.05 kg/s of CO2 at 500 C |
| S5 | [Additively manufactured radial turbine rotor with cooling manifolds (US 11,680,487 B2)](https://patents.google.com/patent/US11680487B2) (Hamilton Sundstrand Corporation (RTX); government interest under DOE award DE-EE0009138, this project's award, 2023-06-20) | US patent, cited only | radial-inflow rotor (hub, swept blades, conical nose) with impingement holes in the back face feeding internal manifolds and a manifold inside each blade that exits through trailing-edge jets; eight blades as drawn; schematic, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3's Table 1 gives the baseline turbine of S1's facility a 53.594 mm wheel; S1 and S4 give the 30 kW class, the
   Haynes 282 AM wheel, the design point and 80,000 rpm; S4 says the turbine-generator is an industry partner's
   proprietary design.
2. A typical radial-inflow wheel is drawn at a 72 mm reference: a revolved hub with a bore and backward-swept blades
   trimmed to a meridional envelope that turns the flow from radial to axial, with eight blades as in S5's drawing.
3. Plausible cooling: an annular cavity in the disc fed by twelve radial holes from the bore, with twelve blind holes
   toward the blade roots. The whole wheel is then scaled by 0.744 to the stated 53.594 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `power_kw` | 30 kW | S1 (stated class) | 0 |
| `tip_dia` | 53.594 mm | S3 Table 1 (stated: turbomachine wheel diameter, 2.110 in) | +-0.05 |
| `speed` | 80000 rpm | S1, S4 (stated design speed; tip speed about 225 m/s, derived) | 0 |
| `seal_od` | 13.462 mm | S3 Table 1 (labyrinth seal behind the wheel; not modeled) | 0 |
| `gen_rotor` | 42.6 mm | S3 Table 1 (generator rotor; not modeled) | 0 |
| `clear_rad` | 0.508 mm | S3 Table 1 (radial clearance; the final report's 2 mil tip clearance conflicts) | - |
| `height` | 31.3 mm | est.: a typical radial-inflow wheel's height for its diameter | +-30 % |
| `blades` | 8 count | S5 (eight blades as drawn in the patent; the count is not stated) | +-3 |
| `blade_t` | 1.19 mm | est. (S5's blades are hollow; drawn solid here) | +-0.4 |
| `inlet_b` | 3.7 mm | est.: inlet blade height | +-1.5 |
| `bore` | 8.2 mm | est.: shaft bore | +-2 |
| `cool_radial` | 12 count | plausible: radial cooling holes from the bore (S5 feeds its manifolds from the back face) | +-4 |
| `cool_dia` | 0.74 mm | plausible | +-0.3 |
| `design_c` | 800 C | S1, S4 (stated design point) | 0 |
| `design_mpa` | 11 MPa | S1, S4 (stated design point) | 0 |

## What the evidence pins down

- wheel diameter 53.594 mm, 0.508 mm radial and 0.762 mm axial clearance (S3)
- internally cooled 30 kW sCO2 turbine wheel in Haynes 282 for the middle of three expansion stages, 80,000 rpm (S1)
- design point 800 C, 11 MPa in and 8 MPa out, 0.43 kg/s, with 0.05 kg/s of 500 C CO2 for blade cooling (S4)
- radial-inflow rotor with hollow blades, cooling manifolds and trailing-edge jets in a patent under the same DOE award (S5)

## Still guessed

- every dimension except the diameter
- blade count and shape
- the cooling-passage layout
- manufacturing process
- **Plausible, not from evidence:** 31 mm tall, 8 constant-thickness blades (the real blades are 3D-twisted and hollow, S5)
- **Plausible, not from evidence:** an unshrouded blade ring trimmed to a meridional envelope
- **Plausible, not from evidence:** a 2.7 x 2.2 mm annular cavity in the disc at 36 mm diameter, fed by twelve 0.74 mm radial holes from the bore, with twelve blind holes up toward the blade roots (S5 feeds its manifolds from impingement holes in the back face instead)
- **Plausible, not from evidence:** 8.2 mm bore

## Model and FT-1

- Bounding box 53.6 × 53.6 × 31.3 mm, volume 33.0 cm³ (273.3 g in Haynes 282 by handbook density; 88.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.48x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.352 (up axis z, height 31.26 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.48 (up axis z, height 31.26 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.388 (up axis z, height 31.26 mm)
- Fine features: smallest channel/hole 0.74 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.355 mm at 0.48 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole wheel at about 0.48x on D40, or a full-size 15 mm slab of the disc with the cooling cavity on D40

## Printing it on FT-1

The wheel (53.6 mm, 31 mm tall) does not fit FT-1 whole: print at about 0.48x on D40, or a full-size 15 mm slab of the
disc with the cooling cavity. Its 0.74 mm cooling holes are below FT-1's expected powder-clearing size; Haynes 282 is not
an FT-1 alloy.
