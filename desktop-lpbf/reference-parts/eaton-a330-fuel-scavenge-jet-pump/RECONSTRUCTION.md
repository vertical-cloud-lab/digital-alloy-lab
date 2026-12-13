# A330 fuel scavenge jet pump (motive nozzle, mixing throat and diffuser in one printed body): reconstruction

Scavenge jet pump of the A330 fuel system: a motive-flow nozzle entrains residual fuel from the tank bottom through a suction port into a throat and diffuser.

Catalog row `eaton-a330-fuel-scavenge-jet-pump` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: S1 (a workshop slide deck) shows a photo comparison of the conventional and additive pump with no dimensions. The geometry is a standard jet-pump layout (nozzle, suction chamber, throat, diffuser) at an estimated size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`eaton-a330-fuel-scavenge-jet-pump.step`](eaton-a330-fuel-scavenge-jet-pump.step), [`eaton-a330-fuel-scavenge-jet-pump.stl`](eaton-a330-fuel-scavenge-jet-pump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Eaton Aerospace Additive Manufacturing, 7th Joint EASA-FAA AM Workshop](https://www.wichita.edu/industry_and_defense/NIAR/Documents/1120-DAH-Eaton-2024-Eaton-Aerospace-FAA-EASA-AM-Workshop-Final.pdf) (Eaton, 2024-09-17) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Textbook jet-pump layout with a 14 mm motive inlet, a 4.5 mm nozzle, an 18 mm side suction port, a 9 mm, 45 mm-long throat and a 20 mm outlet diffuser, 150 mm long in a 1.6 mm shell.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 150 mm | est.: plausible, no published value | +-30 % |
| `body_od` | 34 mm | est.: plausible, no published value | +-30 % |
| `inlet_dia` | 14 mm | est.: plausible, no published value | +-30 % |
| `nozzle_dia` | 4.5 mm | est.: plausible, no published value; motive orifice | +-40 % |
| `throat_dia` | 9 mm | est.: plausible, no published value | +-30 % |
| `throat_len` | 45 mm | est.: plausible, no published value | +-30 % |
| `outlet_dia` | 20 mm | est.: plausible, no published value | +-30 % |
| `suction_dia` | 18 mm | est.: plausible, no published value | +-30 % |
| `wall` | 1.6 mm | est.: plausible, no published value; AM thin wall | +-40 % |
| `flange_t` | 4 mm | est.: plausible, no published value | +-40 % |

## What the evidence pins down

- Eaton states an additive jet pump replaced a conventional fuel scavenge jet pump on the A330 (S1), where an orifice accelerates fuel and transports it

## Still guessed

- every dimension; the real pump may be a freeform bent body
- **Plausible, not from evidence:** body contours and station positions of the nozzle, throat and diffuser
- **Plausible, not from evidence:** the single-piece consolidation; wall 1.6 mm

## Model and FT-1

- Bounding box 150.1 × 48.3 × 34.5 mm, volume 32.9 cm³ (87.8 g in AlSi10Mg by handbook density; 87.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.324x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.324 (up axis z, height 33.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.236 (up axis y, height 48.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.137 (up axis y, height 48.0 mm)
- Fine features: none flagged
- Full-size section that fits: the nozzle end (motive inlet, 4.5 mm nozzle, 34 mm chamber), 60 mm long, as a half-shell split along the axis, printed at 0.6 scale on T3

## Printing it on FT-1

The pump is 150 x 48 x 35 mm, so the whole part fits only at 0.32 scale on T3 lying down (nozzle 1.5 mm, 1.6 mm walls become 0.5 mm: near the limit). A full-size test is a half-pump split along its axis (17 mm tall still too high for T3, fine on D40 at 15 mm only for the nozzle end), or the nozzle-to-throat portion at 0.6 scale. AlSi10Mg is an FT-1 alloy.
