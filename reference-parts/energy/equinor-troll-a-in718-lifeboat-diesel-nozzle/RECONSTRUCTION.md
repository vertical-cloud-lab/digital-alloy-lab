# Equinor printed Inconel 718 diesel nozzle (holder) for a Troll A lifeboat engine, delivered by drone (2020): reconstruction

Fuel-injection part of a lifeboat's diesel engine on an offshore platform: the original is out of production, so Equinor re-modeled and printed it in Inconel 718 and flew it out by drone (S1).

Catalog row `equinor-troll-a-in718-lifeboat-diesel-nozzle` in [`../catalog.md`](../catalog.md). Process Metal AM (process not named; LPBF, est.), material IN718. **Fidelity D**: S1 gives the part's name, alloy and story with no dimension or drawing; S2 calls it a diesel nozzle holder, scanned and redesigned before printing. The holder's body, flange, ports and passages are a plausible small marine-diesel injector nozzle holder.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`equinor-troll-a-in718-lifeboat-diesel-nozzle.step`](equinor-troll-a-in718-lifeboat-diesel-nozzle.step), [`equinor-troll-a-in718-lifeboat-diesel-nozzle.stl`](equinor-troll-a-in718-lifeboat-diesel-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Drone delivers replacement component to North Sea Troll platform](https://www.offshore-mag.com/regional-reports/north-sea-europe/article/14182548/drone-delivers-replacement-component-to-north-sea-troll-platform) (Offshore Magazine, 2020-08-28) | copyrighted, cited only | a diesel nozzle for a lifeboat on Troll A, no longer made and hard to get, redesigned, modeled in 3D and printed in Inconel 718; flown 80 km from Mongstad by a Camcopter S-100 (Nordic Unmanned) in about an hour |
| S2 | [Equinor 3D prints obsolete parts to be delivered offshore by drone](https://3dprint.com/272565/equinor-3d-prints-obsolete-parts-to-be-delivered-offshore-drone/) (3DPrint.com, 2020) | copyrighted, cited only | read: the part flown out was a diesel nozzle holder, an obsolete part that was 3D scanned, redesigned and printed in Inconel 718; no dimension or photo of the part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part and alloy and tells the delivery; S2's summary calls it a nozzle holder. No dimension is public.
2. The model is a small marine-diesel injector nozzle holder: a 21 mm body on a 17 mm nozzle-nut spigot with a 16 mm top, a two-bolt clamp flange, a side inlet boss, a 2.5 mm fuel passage offset 6 mm from the axis down to the nozzle face, an 8 mm spring chamber and a leak-off port.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_d` | 21 mm | est.: nozzle holder body of a small marine diesel | +-5 |
| `body_len` | 50 mm | est. | +-15 |
| `spigot_d` | 17 mm | est.: nozzle-nut thread envelope (M17 x 1 class) | +-3 |
| `spigot_len` | 20 mm | est. | +-6 |
| `top_d` | 16 mm | est. | +-4 |
| `top_len` | 15 mm | est. | +-5 |
| `flange_l` | 46 mm | est.: two-bolt clamp flange | +-10 |
| `flange_w` | 22 mm | est. | +-5 |
| `flange_t` | 8 mm | est. | +-3 |
| `clamp_hole` | 9 mm | est.: M8 clearance | +-2 |
| `inlet_d` | 6 mm | est.: fuel inlet bore in the side boss | +-2 |
| `fuel_d` | 2.5 mm | est.: drilled-equivalent fuel passage | +-0.8 |
| `spring_d` | 8 mm | est.: spring chamber | +-2 |
| `leak_d` | 3 mm | est.: leak-off port | +-1 |

## What the evidence pins down

- a diesel nozzle (holder) for a lifeboat engine on Troll A, no longer made, redesigned and printed in Inconel 718 (S1, S2)
- flown 80 km from Mongstad to Troll A by drone on 28 August 2020 (S1)

## Still guessed

- which engine and which part exactly
- every dimension
- the internal passages
- **Plausible, not from evidence:** 21 mm body with a 17 mm nozzle-nut spigot, 85 mm overall
- **Plausible, not from evidence:** 46 x 22 mm two-bolt clamp flange
- **Plausible, not from evidence:** side inlet boss with a 6 mm bore, a 2.5 mm offset fuel passage to the nozzle face, an 8 mm spring chamber and a 3 mm leak-off

## Model and FT-1

- Bounding box 46.0 × 31.5 × 85.0 mm, volume 27.2 cm³ (223.0 g in IN718 by handbook density; 72.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.413x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.349 (up axis y, height 31.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.413 (up axis y, height 31.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.24 (up axis y, height 31.5 mm)
- Fine features: smallest wall 0.31 mm at 0.413 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slab through the fuel passage and spring chamber on T3; or the whole holder at about 0.4x on D40

## Printing it on FT-1

The holder is about 46 x 31 x 85 mm. A full-size 11 mm slab through the offset fuel passage and the spring chamber fits T3 and
tests a 2.5 mm passage running 70 mm along a part with 0.75 mm between it and the chamber. FT-1 has no nickel alloy yet; in 316L
or AlSi10Mg the piece is a geometry test only.
