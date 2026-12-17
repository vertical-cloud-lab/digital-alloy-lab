# M1 Abrams engine cooling impeller (propeller) fan, LPBF printed in AF96 steel by ARL: reconstruction

Cooling-air fan in the M1 Abrams engine compartment (the sources say it cools 'the fan motor in the tank engine' and keeps the air flow, and so the vehicle's temperature, even). Desert sand drawn through it grinds the blades down and can leave the tank unable to run, and spares can take more than a year, so ARL printed replacements in its AF96 steel; usable, but not qualified (S1-S3).

Catalog row `arl-m1-abrams-af96-turbine-impeller-fan` in [`../catalog.md`](../catalog.md). Process LPBF, material AF-96. **Fidelity D**: no identified photo, drawing or dimension of the fan is public; S1's photo of ARL-printed parts shows two unidentified, out-of-focus bladed rotors in the background, which fit an axial form. It is drawn as a generic unshrouded axial fan impeller (9 twisted flat-plate blades on a keyed hub, 200 mm across) of a size a 2019 LPBF machine could build. The material, AF96 steel by LPBF, is stated (S2, S3).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arl-m1-abrams-af96-turbine-impeller-fan.step`](arl-m1-abrams-af96-turbine-impeller-fan.step), [`arl-m1-abrams-af96-turbine-impeller-fan.stl`](arl-m1-abrams-af96-turbine-impeller-fan.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D steel printing at forefront of modernization, readiness](https://www.army.mil/article/234017) (Army News Service (army.mil), 2020-03-31) | US-gov public domain | 'The ARL team successfully printed a replacement propeller fan for the battle tank'; sand 'gets sucked in and grinds down the blades'; spare parts can take more than a year; its photo of a table of ARL-printed metal parts (DoD photo, Feb 10, 2020; api.army.mil image 1baf61b4) shows, out of focus behind a bracket, two bladed rotors: a dark one with broad swept blades and a lighter one with about ten blades. Neither is identified as the fan; they support an axial form but give no dimensions |
| S2 | [Researchers 3-D print ultra-strong steel parts from powder](https://www.army.mil/article/217861) (US Army CCDC Army Research Laboratory (army.mil), 2019-03-12) | US-gov public domain | AF96 powder printed by laser powder bed fusion; 'We've printed some impeller fans for the M1 Abrams ... turbine engine and we can deliver that part - they can use it, and it works. But it's not a qualified part'; photos of a researcher with a sample part (not the fan) |
| S3 | [U.S. Army Develop Ultra-Strong 3-D Printed Steel Parts to Revolutionize Battlefield Logistics](https://dsiac.dtic.mil/articles/u-s-army-develop-ultra-strong-3-d-printed-steel-parts-to-revolutionize-battlefield-logistics) (DSIAC (DTIC), 2019-03-26) | US-gov public domain | the fans 'cool the fan motor in the tank engine' and 'allow air to flow evenly, controlling the temperature of the vehicle'; no photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The sources give the function, the alloy (AF96) and the process (LPBF), and no geometry.
2. A generic unshrouded axial impeller is drawn: a 70 mm keyed hub, 40 mm long, and nine flat-plate blades lofted
   from a 46 x 5 mm root section at 50 deg to the plane of rotation to a 40 x 2.5 mm tip at 28 deg, trimmed to a
   200 mm tip circle (small enough for a 250 mm LPBF plate).
3. Thick roots and tips are a nod to the sand erosion the sources describe.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_d` | 200 mm | est.: an engine-compartment cooling fan small enough for a 250 mm LPBF build plate (the common size in 2019); nothing published | +-50 % |
| `hub_d` | 70 mm | est.: hub-to-tip ratio 0.35, typical of a low-pressure axial fan | +-30 % |
| `hub_len` | 40 mm | est.: hub length to carry the root chord | +-30 % |
| `blades` | 9 count | est.: a common blade count for a small axial cooling fan | +-3 |
| `root_chord` | 46 mm | est.: about 2 root pitches' worth of solidity at the hub | +-30 % |
| `tip_chord` | 40 mm | est.: slight taper to the tip | +-30 % |
| `root_t` | 5 mm | est.: root thickness, thickened against sand erosion and bending | +-40 % |
| `tip_t` | 2.5 mm | est.: tip thickness | +-40 % |
| `root_angle` | 50 deg | est.: blade angle from the plane of rotation at the root | +-10 deg |
| `tip_angle` | 28 deg | est.: blade angle at the tip (the twist keeps the flow even along the span) | +-10 deg |
| `bore` | 25 mm | est.: motor shaft bore | +-30 % |
| `key_w` | 8 mm | est.: keyway width for a 25 mm shaft | +-2 mm |

## What the evidence pins down

- AF96 steel powder printed by laser powder bed fusion at ARL, Aberdeen Proving Ground (S2, S3)
- the job: cooling air in the Abrams engine compartment, where ingested sand grinds the blades down (S1, S3)
- delivered and 'it works', but not a qualified part (S2)

## Still guessed

- axial or centrifugal
- the whole geometry and size
- which motor or engine accessory it fits
- **Plausible, not from evidence:** the axial (propeller) form: S1 says 'propeller fan', S2 and S3 'impeller fans', and S1's photo has two axial-looking rotors in the background (unidentified); a centrifugal impeller is still possible
- **Plausible, not from evidence:** blade count, twist, flat-plate sections, the keyed bore
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 198.6 × 200.0 × 40.0 mm, volume 226.0 cm³ (1773.9 g in AF-96 by handbook density; 603.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.237x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.237 (up axis z, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: the hub with blade roots: a 47 mm wide, 11 mm thick slice across the hub, full size on T3

## Printing it on FT-1

At about 200 x 200 x 40 mm the impeller needs about 0.24x to fit FT-1 whole (the T3 plate's 47 mm width). The
useful full-size piece is a hub slice with two or three blade roots, 11 mm tall, on the T3 plate; or a single blade
laid flat. Blade overhangs need supports in any orientation but hub-down.
