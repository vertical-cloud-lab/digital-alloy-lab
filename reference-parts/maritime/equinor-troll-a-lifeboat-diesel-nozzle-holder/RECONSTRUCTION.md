# Diesel nozzle holder (injector body) in IN718 for a Troll A lifeboat engine, delivered by drone (Equinor, 2020): reconstruction

Body of a fuel injector in the diesel engine of a lifeboat on the Troll A platform: it holds the injection nozzle, carries the high-pressure feed to it and houses the needle spring (S1).

Catalog row `equinor-troll-a-lifeboat-diesel-nozzle-holder` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; likely LPBF), then finish-machined (est.), material IN718. **Fidelity D**: no dimension or photo of the part is published (S1, S2); this is a typical flange-mounted nozzle holder of a small marine diesel, every dimension estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `equinor-troll-a-lifeboat-diesel-nozzle-holder.step` and `equinor-troll-a-lifeboat-diesel-nozzle-holder.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Equinor completes world's first logistics operation with a drone to an offshore installation](https://equinor.com/news/archive/20200828-drone-transport-troll) (Equinor, 2020-08-28) | copyrighted, cited only | 'a diesel nozzle holder - a critical component in the lifeboats on Troll A'; no longer manufactured; printed replica in Inconel 718; flown about 80 km by a Schiebel Camcopter S-100 |
| S2 | [Equinor brings critical 3D printed part to offshore location with a drone](https://www.3dnatives.com/en/equinor-brings-critical-3d-printed-part-to-offshore-location-with-a-drone-080920204/) (3Dnatives, 2020-09-08) | copyrighted, cited only | IN718 replica, metal AM; no part photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a stepped cylinder (17 mm lower body, 24 mm upper body), an integral slotted flange with two M8 clearance holes, and an inlet boss inclined 60 deg from the axis; then the spring chamber from the top, the spindle bore through the lower body, a 2 mm feed passage drilled from the nozzle face to the inlet, and a leak-off port. S1 and S2 publish no drawing, dimension or photo of the part, so the proportions are those of a common flange-mounted holder for a small diesel; every dimension is marked est.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 100 mm | est.: overall length of a small marine diesel's nozzle holder body (cap nut and nozzle nut not drawn) | +-20 mm |
| `d_low` | 17 mm | est.: lower body diameter for a 17 mm nozzle-nut size, common on small diesels | +-4 mm |
| `L_low` | 45 mm | est.: lower body from the nozzle face to the shoulder | +-10 mm |
| `d_up` | 24 mm | est.: upper body around the spring chamber | +-4 mm |
| `fl_len` | 52 mm | est.: integral clamping flange, two bolts | +-8 mm |
| `fl_w` | 24 mm | est. | +-4 mm |
| `fl_t` | 10 mm | est. | +-3 mm |
| `fl_z` | 58 mm | est.: flange height above the nozzle face | +-10 mm |
| `bolt_c` | 38 mm | est.: flange bolt centers | +-5 mm |
| `bolt_d` | 8.5 mm | est.: clearance for M8 | +-1 mm |
| `spring_d` | 11 mm | est.: spring chamber bore | +-2 mm |
| `spring_depth` | 58 mm | est.: spring chamber depth from the top | +-10 mm |
| `spindle_d` | 5 mm | est.: pressure spindle bore through the lower body | +-1 mm |
| `feed_d` | 2 mm | est.: drilled high-pressure feed passage | +-0.5 mm |
| `feed_off` | 5.5 mm | est.: feed passage offset from the axis | +-1 mm |
| `inlet_d` | 16 mm | est.: inlet boss for an M12 x 1.5 high-pressure pipe union | +-3 mm |
| `inlet_bore` | 10.4 mm | standard: M12 x 1.5 tap drill (thread not drawn) | +-0.3 mm |
| `leak_d` | 3 mm | est.: leak-off port | +-1 mm |

## What the evidence pins down

- a diesel nozzle holder from the lifeboat engines on Troll A, obsolete and hard to obtain, printed as a replica in IN718 and flown about 80 km by drone in August 2020 (S1)

## Still guessed

- every dimension and the mounting style
- which engine (the lifeboat engine maker is not named)
- **Plausible, not from evidence:** flange-mounted holder with an integral two-bolt flange (many small diesels use a separate clamp or a screw-in holder)
- **Plausible, not from evidence:** M12 x 1.5 inlet boss at 60 deg, drilled feed passage, spring chamber and spindle bore, leak-off port
- **Plausible, not from evidence:** cap nut, adjusting screw, spring, spindle, nozzle and nozzle nut (separate parts) not drawn

## Model and FT-1

- Bounding box 52.0 × 24.0 × 101.9 mm, volume 34.7 cm³ (284.5 g in IN718 by handbook density; 92.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.458x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.458 (up axis y, height 24.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.342 (up axis y, height 24.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.203 (up axis x, height 52.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice across the lower body (17 mm across, with the 5 mm spindle bore and the 2 mm feed passage) fits D40; the flange (52 x 24 x 10 mm) fits T3 whole

## Printing it on FT-1

The holder is about 100 mm long, so it does not fit FT-1 whole (11-15 mm build height). Full-size pieces that fit: an 11 mm slice of the lower body on D40, which tests a 2 mm high-pressure passage 2 mm from a wall in IN718, and the flange on T3.
