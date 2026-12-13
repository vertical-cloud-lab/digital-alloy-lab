# Southampton / SSTL additively manufactured high-temperature resistojet (concentric-tube heater, plausible): reconstruction

Electrothermal (resistojet) thruster for small satellites: electricity heats the propellant gas directly in a printed concentric-tube heat exchanger, which also recovers heat; the gas leaves through a nozzle at about 80-100 s.

Catalog row `southampton-sstl-printed-resistojet` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity D**: the architecture (monolithic concentric thin-walled tubes acting as heater and regenerative heat exchanger ending in a nozzle) is published (S1, S2); dimensions are taken from the analogous J3 resistojet (S2) and an unverified 16.5 mm maximum diameter (S3).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`southampton-sstl-printed-resistojet.step`](southampton-sstl-printed-resistojet.step), [`southampton-sstl-printed-resistojet.stl`](southampton-sstl-printed-resistojet.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Endurance testing of engineering model additive-manufactured high temperature resistojets made from Inconel 625 and tantalum (Materials & Design 2022)](https://eprints.soton.ac.uk/477282/) (University of Southampton and SSTL, 2022-10) | CC BY 4.0 per the eprint page (full text not retrievable here: bot check) | abstract: eight engineering-model thrusters, five Inconel 625 at 30 W, three tantalum at 60 W; 6000 and 10000 heating cycles (4000 required) |
| S2 | [Multiphysics Model Validation of Resistojets with Concentric Tubular Heat Exchanger (EUCASS 2017)](https://www.eucass.eu/doi/EUCASS2017-378.pdf) (University of Southampton and SSTL, 2017) | copyrighted by the authors, published by EUCASS (cited only) | concentric tubular heat exchanger resistojet concept; the J3 resistojet's nozzle (throat 1.31 mm, inlet tube 2.10 mm, 18 deg half angle, area ratio 100) and tube thicknesses (0.70, 0.165, 0.125, 0.40 mm; struts 1 mm; nozzle skirt 0.7 mm) - used as scale analogs only |
| S3 | [Endurance testing of the additively manufactured STAR resistojet (search summaries of the prototype)](https://eprints.soton.ac.uk/417912/) (University of Southampton, 2019) | cited only; page returned 403 | a prototype with maximum diameter 16.5 mm (a figure quoted in a search summary, not verified) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Architecture from S1 and S2: concentric thin-walled tubes in one printed piece forming the heater and regenerative heat
   exchanger, ending in a conical nozzle; here 5 tubes of 0.4 mm wall on a 1.0 mm pitch gap, 16.5 mm outside diameter
   (S3, unverified), flow zig-zagging because alternate tubes are open at opposite ends.
2. The nozzle borrows J3's 18 deg half angle and area ratio 100 (S2) with a 0.6 mm throat; the bore expands to a
   6.0 mm exit.
3. A 3 mm base flange, struts between tubes at three angles (1 mm, as in J3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_max` | 16.5 mm | S3 search summary (maximum diameter 16.5 mm); unverified | +-2 |
| `n_tubes` | 5 count | S1 context: concentric thin-walled cylinders (five in a Robinson et al. table, via search summary) | +-1 |
| `tube_wall` | 0.4 mm | S2 analog (J3 outer heater tube 0.40 mm); LPBF minimum thin wall | +-0.15 |
| `gap` | 1 mm | plausible radial flow gap (S2's J3 uses 2 mm cold-flow tubes) | +-0.4 |
| `hx_len` | 20 mm | plausible; a quoted 8 mm 'length' in a search summary is not reconciled | +-10 |
| `base_od` | 22 mm | plausible mounting flange | +-4 |
| `base_thk` | 3 mm | plausible | +-1 |
| `throat_d` | 0.6 mm | plausible for 30 W argon (J3's 1.31 mm is for 3 kW hydrogen) | +-0.3 |
| `exit_half` | 18 deg | S2 (J3 conical nozzle, 18 deg half angle) as analog | +-4 |
| `area_ratio` | 100 - | S2 (J3 area ratio 100) as analog | +-40 |
| `strut` | 1 mm | S2 (J3 struts 1 mm) as analog | +-0.3 |

## What the evidence pins down

- monolithic concentric-tube heat exchanger with integrated nozzle, Inconel 625 and tantalum, 30 W / 60 W (S1, S2)

## Still guessed

- every dimension of the actual STAR/HTR thruster; electrical interface; support part added after the retrofit
- **Plausible, not from evidence:** tube count, radii, gaps, length, strut layout, base flange, throat size, nozzle, flow routing (alternating tube ends)

## Model and FT-1

- Bounding box 22.0 × 22.0 × 34.3 mm, volume 2.7 cm³ (23.1 g in IN625 by handbook density; 7.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis x, height 21.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.682 (up axis x, height 21.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.545 (up axis y, height 21.99 mm)
- Fine features: smallest wall 0.273 mm at 0.682 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.682 mm at 0.682 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole heat exchanger and flange (22 mm across, about 36 mm tall) as a 15 mm tall half: the lower 15 mm at full size on the D25 sleeve

## Printing it on FT-1

The assembly is 22 mm across the flange and about 34 mm tall; the D25 sleeve (20.8 mm usable,
15 mm builds) takes the lower 15 mm at full size: base and tubes. The 0.4 mm tube walls with 1 mm gaps are at FT-1's
resolution limit (0.4 mm walls, 1 mm channels): a good test of thin concentric walls, powder removal from 1 mm annular
gaps, and strut bridging. The nozzle (0.6 mm throat) is below FT-1's resolution, so print the heat exchanger
only. Inconel 625 is not yet an FT-1 alloy; 316L is a stand-in (the Southampton group also built a 316L version).
