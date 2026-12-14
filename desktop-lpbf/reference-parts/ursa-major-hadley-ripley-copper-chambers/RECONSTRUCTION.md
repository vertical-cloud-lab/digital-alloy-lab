# Ursa Major Hadley 5,000 lbf ORSC engine: printed GRCop-42 regeneratively cooled thrust chamber with injector head (Ripley is the 35-50k lbf scale-up): reconstruction

Hadley is Ursa Major's 5,000 lbf LOX/kerosene oxygen-rich staged-combustion engine for small launch and hypersonic test vehicles; Ripley is the 35,000-50,000 lbf engine built the same way. Both use thrust chambers printed in NASA's GRCop-42 copper alloy with integral cooling channels (S1). Ripley's first iteration was hot-fired in 2021 at 35,000 lbf and later raised to 50,000 lbf (S1).

Catalog row `ursa-major-hadley-ripley-copper-chambers` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity D**: only thrust, propellants, cycle and alloy are public (S1, S2); chamber pressure, area ratios, contraction ratio and L* are typical estimates, so this is an envelope with the right topology.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ursa-major-hadley-ripley-copper-chambers.step`](ursa-major-hadley-ripley-copper-chambers.step), [`ursa-major-hadley-ripley-copper-chambers.stl`](ursa-major-hadley-ripley-copper-chambers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ursa Major delivers its first copper-based 3D printed engine](https://www.tctmagazine.com/additive-manufacturing-3d-printing-news/ursa-major-delivers-its-first-copper-based-3d-printed-engine/) (TCT Magazine, 2023) | copyrighted, cited only | GRCop-42 (Cu-Cr-Nb) printed thrust chambers; Ripley hot fire at 35,000 lbf raised to 50,000 lbf; EOS partnership |
| S2 | [Ursa Major Technologies (company and engine pages)](https://en.wikipedia.org/wiki/Ursa_Major_Technologies) (Ursa Major / Wikipedia, 2026) | CC BY-SA (text, cited) | Hadley: 5,000 lbf LOX/kerosene oxygen-rich staged combustion engine |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 5,000 lbf (S2), taken at sea level. Chamber pressure is not published; 8.3 MPa (1,200 psi) is assumed for
   a small oxygen-rich staged-combustion engine, with a sea-level area ratio of 14.
2. Throat from At = F / (Cf Pc), ideal sea-level Cf (gamma 1.20) times 0.96: Dt = 47 mm.
3. Contraction ratio 4, L* 1.0 m and a 28 deg initial expansion to area ratio 5, where the copper chamber is drawn
   ending at a flange; the barrel length follows from L*.
4. Channels, manifolds, flanges and the injector head are plausible shapes only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 22241.1 N | S2: 5,000 lbf (Hadley), taken at sea level | nominal |
| `pc` | 8.3 MPa | est.: 1,200 psi, plausible for a small oxygen-rich staged-combustion engine; not published | +-30 % |
| `eps_sl` | 14 - | est.: sea-level nozzle area ratio at 8 MPa | +-4 |
| `gamma` | 1.2 - | est.: LOX/RP-1 products | +-0.02 |
| `nozzle_eff` | 0.96 - | est. | +-0.02 |
| `Dt` | 47 mm | derived: At = F / (Cf Pc), Cf at the sea-level area ratio above | +-15 % (Pc) |
| `eps_cu` | 5 - | est.: copper chamber drawn to area ratio 5 at a flange for a nozzle extension | +-2 |
| `CR` | 4 - | est.: typical contraction ratio for a 40 mm-class throat | 3-6 |
| `Lstar` | 1000 mm | est.: typical LOX/kerosene L* (1.0-1.3 m) | +-200 |
| `conv_half_angle` | 30 deg | est. | +-5 deg |
| `R1_over_Rt` | 1 - | est. |  |
| `R2_over_Rt` | 1.5 - | est.: Rao convention |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `div_half_angle` | 28 deg | est.: initial expansion angle up to the copper chamber's exit | +-5 deg |
| `hot_wall` | 0.8 mm | plausible (NASA GRCop-42 chambers use about 0.8-1.0 mm), not published | +-0.3 |
| `chan_h` | 2 mm | plausible, not published | unknown |
| `outer_wall` | 1.5 mm | plausible, not published | +-0.5 |
| `chan_count` | 48 count | plausible, not published | unknown |
| `chan_w_barrel` | 1.8 mm | plausible, not published; about 1.0 mm at the throat | unknown |
| `manifold_w` | 10 mm | est. | +-4 |
| `manifold_h` | 6 mm | est. | +-2 |
| `inj_flange_t` | 10 mm | est. | +-4 |
| `aft_flange_t` | 8 mm | est.: bolted flange for the nozzle extension | +-3 |
| `aft_flange_w` | 14 mm | est. | +-5 |
| `bolts` | 16 count | est. | +-4 |
| `bolt_hole` | 5.5 mm | est.: M5 clearance | +-1 |
| `inj_dome_h` | 40 mm | est.: injector head; in an ORSC engine the oxygen-rich turbine exhaust enters here | +-15 |
| `port_od` | 14 mm | est. | +-4 |
| `port_bore` | 7 mm | est. | +-2 |
| `lox_inlet_od` | 34 mm | est.: hot oxidizer-rich gas inlet on the injector head | +-10 |
| `L_cyl` | 217.6 mm | derived from L* on this contour | follows L* |

## What the evidence pins down

- 5,000 lbf at an estimated 8.3 MPa and area ratio 14: throat 47 mm, sea-level exit 176 mm
- Ripley at 50,000 lbf with the same assumptions: throat about 149 mm
- printed GRCop-42 thrust chambers (S1)

## Still guessed

- chamber pressure (so the throat, +-15 %)
- all lengths
- every wall and channel
- the preburner, turbopump and valves are not drawn
- **Plausible, not from evidence:** 48 axial channels (1.8 mm wide in the barrel, about 1.0 mm at the throat, 2 mm tall) under a 0.8 mm hot wall
- **Plausible, not from evidence:** the copper chamber ending at area ratio 5 with a bolted flange for a nozzle extension
- **Plausible, not from evidence:** manifolds, ports and the injector head (element pattern not drawn)

## Model and FT-1

- Bounding box 142.0 × 141.6 × 383.8 mm, volume 678.0 cm³ (5966.4 g in GRCop-42 by handbook density; 1810.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0903x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0779 (up axis y, height 141.22 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0903 (up axis x, height 141.61 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0525 (up axis x, height 141.61 mm)
- Fine features: smallest wall 0.0722 mm at 0.0903 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.084 mm at 0.0903 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the throat region (about 60 mm outside) as a 10 mm-tall ring on the T3 plate is too wide; a half ring (about 60 x 30 mm) with 1.0 mm channels fits

## Printing it on FT-1

At about 140 mm across and 300 mm long the chamber is beyond FT-1. A full-size half ring of the throat (10 mm tall)
on the T3 plate tests 1.0 mm channels under a 0.8 mm wall, close to FT-1's limits; the whole chamber at about 0.12x
fits the D40 plate as a shape model. GRCop-42 is not an FT-1 alloy yet.
