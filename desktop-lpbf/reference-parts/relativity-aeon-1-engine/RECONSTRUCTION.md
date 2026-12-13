# Relativity Space Aeon 1: printed GRCop-42 regeneratively cooled thrust chamber with injector head: reconstruction

Aeon 1 is Relativity Space's 100 kN LOX/methane gas-generator engine: nine on Terran 1's first stage and a vacuum version on the second. Its thrust chamber is printed in NASA's GRCop-42 copper alloy with integral cooling channels, developed with NASA Marshall under Space Act Agreements and hot-fired at Stennis (S1). Terran 1 flew once, on 22 March 2023; the first stage performed nominally (S6).

Catalog row `relativity-aeon-1-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity D**: only the thrust (100 kN), propellants and cycle are public (S6) and the alloy and process (S1); chamber pressure, area ratios, contraction ratio and L* are typical estimates, so this is an envelope with the right topology.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`relativity-aeon-1-engine.step`](relativity-aeon-1-engine.step), [`relativity-aeon-1-engine.stl`](relativity-aeon-1-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA Spinoff: Relativity Space Aeon 1 (3D-printed rocket engines built with a NASA copper alloy)](https://spinoff.nasa.gov/node/11488) (NASA, 2024-01-29) | US-gov text (images credited to Relativity Space, not reused) | powder bed fusion; GRCop-42 developed with NASA MSFC under Space Act Agreements; hot fire on Stennis E4A; nine Aeon 1 on stage 1 |
| S6 | [Terran 1](https://en.wikipedia.org/wiki/Terran_1) (Wikipedia (citing Relativity and CNBC), 2026) | CC BY-SA (text, cited) | nine Aeon 1, methane/oxygen, gas generator, 100 kN (23,000 lbf) each; AeonVac 126 kN; vehicle 2.3 m diameter |
| S5 | [Maturation and hot-fire testing of extreme environment AM alloys for rocket engine applications (as cited in the catalog row)]() (NASA, 2024) | US-gov public domain | GRCop-42 integral-channel chambers flew on Terran 1 (March 2023) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 100 kN at sea level (S6). Chamber pressure is not published; 6.9 MPa (1,000 psi) is assumed as typical of
   gas-generator methane engines of this size, with an area ratio of 13 for a sea-level nozzle.
2. Throat from At = F / (Cf Pc) with the ideal sea-level Cf (gamma 1.18) times 0.96: Dt = 110 mm.
3. Contraction ratio 3, L* 1.0 m and a 28 deg initial expansion up to area ratio 4, where a GRCop chamber
   typically meets its nozzle extension; the barrel length follows from L*.
4. Channels, manifolds, flanges and the injector head are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 100000 N | S6: 100 kN (23,000 lbf) per engine, sea level | nominal |
| `pc` | 6.9 MPa | est.: 1,000 psi, typical of gas-generator LOX/methane engines of this class; not published | +-30 % |
| `eps_sl` | 13 - | est.: sea-level nozzle area ratio for a 7 MPa first-stage engine | +-4 |
| `gamma` | 1.18 - | est.: LOX/CH4 products | +-0.02 |
| `nozzle_eff` | 0.96 - | est. | +-0.02 |
| `Dt` | 109.7 mm | derived: At = F / (Cf Pc), Cf at the sea-level area ratio above | +-15 % (Pc) |
| `eps_cu` | 4 - | est.: GRCop chambers usually end near area ratio 3-5 at a flange for a nozzle extension | +-1.5 |
| `CR` | 3 - | est.: typical contraction ratio for a 100 mm-class throat | 2.5-4 |
| `Lstar` | 1000 mm | est.: typical LOX/methane L* (0.9-1.2 m) | +-200 |
| `conv_half_angle` | 30 deg | est. | +-5 deg |
| `R1_over_Rt` | 1 - | est. |  |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `div_half_angle` | 28 deg | est.: initial expansion angle up to the copper chamber's exit | +-5 deg |
| `hot_wall` | 1 mm | plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published | +-0.3 |
| `chan_h` | 3 mm | plausible, not published | unknown |
| `outer_wall` | 2 mm | plausible, not published | +-0.5 |
| `chan_count` | 90 count | plausible, not published | unknown |
| `chan_w_barrel` | 2.4 mm | plausible, not published; about 1.4 mm at the throat | unknown |
| `manifold_w` | 16 mm | est. | +-5 |
| `manifold_h` | 9 mm | est. | +-3 |
| `inj_flange_t` | 14 mm | est. | +-5 |
| `aft_flange_t` | 12 mm | est.: bolted flange for the nozzle extension | +-4 |
| `aft_flange_w` | 22 mm | est. | +-6 |
| `bolts` | 24 count | est. | +-6 |
| `bolt_hole` | 6.6 mm | est.: M6 clearance | +-1 |
| `inj_dome_h` | 70 mm | est.: injector head with LOX dome (printed per the catalog row) | +-20 |
| `port_od` | 24 mm | est. | +-6 |
| `port_bore` | 14 mm | est. | +-4 |
| `lox_inlet_od` | 56 mm | est.: LOX inlet on the injector head | +-12 |
| `L_cyl` | 266.8 mm | derived from L* on this contour | follows L* |

## What the evidence pins down

- 100 kN sea level at an estimated 6.9 MPa and area ratio 13: throat 110 mm, sea-level exit 396 mm (nine of these fit the 2.3 m stage, S6)
- GRCop-42 by powder bed fusion with integral channels, developed with NASA MSFC (S1, S5)

## Still guessed

- chamber pressure (so the throat, +-15 %)
- all lengths and the split between the copper chamber and the nozzle extension
- every wall and channel
- the turbopump, gas generator and valves are not drawn
- **Plausible, not from evidence:** 90 axial channels (2.4 mm wide in the barrel, about 1.4 mm at the throat, 3 mm tall) under a 1.0 mm hot wall
- **Plausible, not from evidence:** the copper chamber ending at area ratio 4 with a bolted flange for a nozzle extension (not drawn)
- **Plausible, not from evidence:** manifolds, ports and the domed injector head (element pattern not drawn)

## Model and FT-1

- Bounding box 276.2 × 275.4 × 574.6 mm, volume 2812.8 cm³ (24752.5 g in GRCop-42 by handbook density; 7510.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0546x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0401 (up axis y, height 274.64 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0546 (up axis y, height 274.64 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0343 (up axis x, height 275.41 mm)
- Fine features: smallest wall 0.0546 mm at 0.0546 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.077 mm at 0.0546 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the throat region's channel wall, 10 mm tall, on the T3 plate

## Printing it on FT-1

At about 320 mm across and 450 mm long the chamber is far beyond FT-1. A full-size channel-wall arc (10 mm tall)
on the T3 plate tests 1.4-2.4 mm channels under a 1 mm wall. GRCop-42 is not an FT-1 alloy yet; CuCrZr or 316L
stand in for geometry checks.
