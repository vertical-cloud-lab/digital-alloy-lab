# Relativity Space Aeon 1: printed GRCop-42 regeneratively cooled thrust chamber with injector head: reconstruction

Aeon 1 is Relativity Space's 100 kN LOX/methane gas-generator engine: nine on Terran 1's first stage and a vacuum version on the second. Its thrust chamber is printed in NASA's GRCop-42 copper alloy with integral cooling channels, developed with NASA Marshall under Space Act Agreements and hot-fired at Stennis (S1). Terran 1 flew once, on 22 March 2023; the first stage performed nominally (S6).

Catalog row `relativity-aeon-1-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity D**: the sea-level and vacuum thrusts (S7) fix the exit diameter; chamber pressure, contraction ratio, L* and the copper chamber's extent are estimates and the inside is plausible, so this is an envelope with the right topology.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`relativity-aeon-1-engine.step`](relativity-aeon-1-engine.step), [`relativity-aeon-1-engine.stl`](relativity-aeon-1-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NASA Spinoff: Relativity Space Aeon 1 (3D-printed rocket engines built with a NASA copper alloy)](https://spinoff.nasa.gov/node/11488) (NASA, 2024-01-29) | US-gov text (images credited to Relativity Space, not reused) | powder bed fusion; GRCop-42 developed with NASA MSFC under Space Act Agreements; hot fire on Stennis E4A; nine Aeon 1 on stage 1 |
| S6 | [Terran 1](https://en.wikipedia.org/wiki/Terran_1) (Wikipedia (citing Relativity and CNBC), 2026) | CC BY-SA (text, cited) | nine Aeon 1, methane/oxygen, gas generator, 100 kN (23,000 lbf) each; AeonVac 126 kN; vehicle 2.3 m diameter |
| S5 | [Maturation and hot-fire testing of extreme environment AM alloys for rocket engine applications (as cited in the catalog row)]() (NASA, 2024) | US-gov public domain | GRCop-42 integral-channel chambers flew on Terran 1 (March 2023) |
| S7 | [Relativity Space (section on Aeon 1)](https://en.wikipedia.org/wiki/Aeon_1) (Wikipedia, 2026) | CC BY-SA (text, cited) | Aeon 1: 23,000 lbf (100 kN) sea level and 25,400 lbf (113 kN) vacuum, LNG/LOX, GRCop, fewer than 100 parts; over 500 test firings on NASA Stennis E-3 by February 2022 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 23,000 lbf at sea level and 25,400 lbf in vacuum (S7). At the same chamber pressure the difference is the
   ambient pressure times the exit area, so the exit is 366 mm across.
2. Chamber pressure is not published; 6.9 MPa (1,000 psi) is assumed. The throat then follows from the vacuum
   thrust with the ideal vacuum Cf (gamma 1.18) times 0.96 at the area ratio of that exit: Dt = 111 mm, area
   ratio 10.9.
3. Contraction ratio 3, L* 1.0 m and a 28 deg initial expansion up to area ratio 4, where a GRCop chamber
   typically meets its nozzle extension; the barrel length follows from L*.
4. Channels, manifolds, flanges and the injector head are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 102309 N | S6, S7: 23,000 lbf (100 kN) per engine, sea level | nominal |
| `pc` | 6.9 MPa | est.: 1,000 psi, typical of gas-generator LOX/methane engines of this class; not published | +-30 % |
| `thrust_vac` | 112985 N | S7: 25,400 lbf (113 kN) in vacuum (S7 gives 23,000 lbf at sea level) | +-100 lbf (rounding) |
| `De` | 366.3 mm | derived: exit area = (F_vac - F_sl) / p_atm, from the S7 thrust pair (same chamber pressure) | +-3 % (from the rounding of the two thrusts) |
| `eps_sl` | 10.91 - | derived: (De / Dt)^2 | +-15 % |
| `gamma` | 1.18 - | est.: LOX/CH4 products | +-0.02 |
| `nozzle_eff` | 0.96 - | est. | +-0.02 |
| `Dt` | 110.9 mm | derived: F_vac = Cf_vac Pc At at the area ratio set by the derived exit (solved together) | +-15 % (Pc) |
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
| `L_cyl` | 266.1 mm | derived from L* on this contour | follows L* |

## What the evidence pins down

- exit 366 mm from the 2,400 lbf gap between the stated vacuum and sea-level thrusts (S7); at an estimated 6.9 MPa the throat is 111 mm and the area ratio 10.9 (nine such exits fit the 2.3 m stage, S6)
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

- Bounding box 278.6 × 277.8 × 576.3 mm, volume 2853.3 cm³ (25109.2 g in GRCop-42 by handbook density; 7618.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0541x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0397 (up axis y, height 277.02 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0541 (up axis y, height 277.02 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0342 (up axis x, height 277.8 mm)
- Fine features: smallest wall 0.0541 mm at 0.0541 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0763 mm at 0.0541 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the throat region's channel wall, 10 mm tall, on the T3 plate

## Printing it on FT-1

At about 320 mm across and 450 mm long the chamber is far beyond FT-1. A full-size channel-wall arc (10 mm tall)
on the T3 plate tests 1.4-2.4 mm channels under a 1 mm wall. GRCop-42 is not an FT-1 alloy yet; CuCrZr or 316L
stand in for geometry checks.
