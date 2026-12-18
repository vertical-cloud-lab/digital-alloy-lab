# Clutch locking device of a diesel engine, destroyer Gwanggaeto the Great (ROKN), worn part rebuilt by laser-wire DED: reconstruction

Locking device in the clutch train of a diesel engine of a destroyer; worn, it is out of service until rebuilt, and a new one takes over three months (S1).

Catalog row `rokn-gwanggaeto-diesel-clutch-lock-repair` in [`../catalog.md`](../catalog.md). Process Laser-wire DED repair (robot arm, wire feeder and laser; KITECH), then machining, material AISI 4340. **Fidelity D**: S1 and S2 name the part, its job, its process and that the damaged area was narrow and thin, but give no dimensions and the photos show no scale; it is drawn as a plausible toothed locking ring with a thin rim.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `rokn-gwanggaeto-diesel-clutch-lock-repair.step` and `rokn-gwanggaeto-diesel-clutch-lock-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy ship engine parts repaired by metal 3D printing (The Asia Business Daily)](https://www.asiae.co.kr/en/article/2023041014093163595) (The Asia Business Daily, 2023-04-10) | copyrighted, cited only | clutch locking device, a reducer in the diesel engine; worn; replacement takes more than 3 months; laser-wire DED repair |
| S2 | [Navy engine part repaired by metal wire 3D printing (Financial News)](https://www.fnnews.com/news/202304100929066510) (Financial News (fnnews), 2023-04-10) | copyrighted, cited only | robot arm, wire feeder and laser; damaged area narrow and thin; photos of the repair and the installation; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A repair part: the repaired thin rim is part of the solid. A toothed ring of 180 mm outside diameter and 110 mm bore with 30 teeth, a thin rim (3 mm) at the end face and 6 web holes. The sector rebuilt by DED is taken as 50 deg of the rim, about 4.1 cm3 deposited. Since the sources describe the repair and not the part, this is a stand-in of the right class.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 180 mm | est.: a clutch lock ring of a medium-speed marine diesel gear, no size published | +-40 % |
| `bore` | 110 mm | est.: bore of the lock ring on its hub | +-40 % |
| `length` | 48 mm | est.: axial length of the toothed section | +-40 % |
| `n_teeth` | 30 count | est.: external lock teeth | +-10 |
| `tooth_h` | 9 mm | est.: tooth height | +-3 mm |
| `rim_t` | 3 mm | S1/S2: damaged area narrow and thin; est. a 3 mm thin retaining rim at one end | +-1.5 mm |
| `rim_h` | 14 mm | est.: radial height of the rim above the tooth root | +-5 mm |
| `repair_arc` | 50 deg | est.: sector of the rim rebuilt by DED (S1/S2: narrow area) | +-30 deg |
| `n_holes` | 6 count | est.: lubrication/lock holes through the web | +-2 |
| `hole_d` | 7 mm | est.: hole diameter | +-2 mm |

## What the evidence pins down

- a clutch locking device that acts as a reducer in the diesel engine (S1)
- repaired by laser-wire DED with a robot, wire feeder and laser; a made-to-order replacement takes more than three months (S1, S2)
- the damaged area was narrow and thin (S1, S2)

## Still guessed

- form and size of the whole part
- alloy
- where on the part the damage was
- **Plausible, not from evidence:** the whole form: toothed ring with a thin end rim and web holes
- **Plausible, not from evidence:** all dimensions
- **Plausible, not from evidence:** AISI 4340 as the steel (S1, S2: material not stated)
- **Plausible, not from evidence:** the repaired sector: a 50 deg arc of the thin rim

## Model and FT-1

- Bounding box 189.9 × 190.0 × 51.0 mm, volume 650.6 cm³ (5107.0 g in AISI 4340 by handbook density; 1737.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.216x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.216 (up axis z, height 51.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.188 (up axis z, height 51.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.11 (up axis z, height 51.0 mm)
- Fine features: none flagged
- Full-size section that fits: the ring is about 190 mm across and 51 mm tall; a full-size 11 mm slice through three teeth and the thin rim (about 50 x 40 mm) fits T3

## Printing it on FT-1

About 190 x 190 x 51 mm: too wide for FT-1 at full size. A full-size slice of a few teeth with the 3 mm rim tests the narrow, thin feature that was damaged and repaired; the whole ring at about 0.21x fits T3.

## Notes

A repair: the damaged volume is a narrow, thin region; the deposited volume in the model is the 50 deg sector of the 3 mm rim. The part's real design is not public.
