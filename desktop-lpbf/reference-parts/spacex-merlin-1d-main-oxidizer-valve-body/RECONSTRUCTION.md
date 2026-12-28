# SpaceX Merlin 1D main oxidizer valve (MOV) body, printed (flown on Falcon 9, January 2014): reconstruction

The main oxidizer valve admits liquid oxygen from the turbopump to the Merlin 1D's injector and is opened and closed at each start and shutdown. SpaceX printed the valve body in place of a casting (printed in under two days against months for a casting); it flew on Falcon 9's Thaicom 6 launch on 6 January 2014 and was qualified to fly interchangeably with cast bodies (S1, S4).

Catalog row `spacex-merlin-1d-main-oxidizer-valve-body` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: no dimensions, drawing or openly licensed photo is public; the bore is sized from the Merlin 1D's LOX flow (S3) at a typical line velocity and the rest is a generic flanged ball-valve envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`spacex-merlin-1d-main-oxidizer-valve-body.step`](spacex-merlin-1d-main-oxidizer-valve-body.step), [`spacex-merlin-1d-main-oxidizer-valve-body.stl`](spacex-merlin-1d-main-oxidizer-valve-body.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SpaceX 3D prints oxidizer valve (Falcon 9 / Thaicom 6)](https://3dprint.com/10830/spacex-3d-print-oxidizer-valve/) (3DPrint.com (from SpaceX's 2014-07-31 release), 2014) | copyrighted, cited only | the part: MOV body of one of nine Merlin 1D engines, printed, flown 2014-01-06, qualified to fly interchangeably with cast parts; photo of the valve body (not reused) |
| S4 | [SpaceX launches 3D-printed part to space, creates printed engine chamber for crewed spaceflight](https://www.spacex.com/news/2014/07/31/spacex-launches-3d-printed-part-space-creates-printed-engine-chamber-crewed) (SpaceX, 2014-07-31) | copyrighted, cited only (page did not render for the runner) | the MOV body flew on Thaicom 6; printed in under two days against months for a casting; better strength, ductility and fracture resistance than the cast part (as quoted by S1 and Wikipedia) |
| S3 | [Merlin (rocket engine family)](https://en.wikipedia.org/wiki/SpaceX_Merlin) (Wikipedia, 2026) | CC BY-SA (text, cited) | Merlin 1D sea-level thrust about 845 kN, Isp about 282 s, LOX/RP-1, O/F about 2.36 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Merlin 1D: about 845 kN at Isp 282 s (S3), so about 305 kg/s of propellant, of which LOX is 2.36 / 3.36, about
   214 kg/s.
2. At 25 m/s (typical downstream of a LOX pump) the flow area is 75 cm^2, a 98 mm bore.
3. A generic flanged ball-valve body is drawn round that bore: face to face 2.2 bores, housing 1.6 bores, ball cavity
   1.35 bores, flanges bore + 80 mm with 8 M12 bolts, an actuator boss and a mounting lug. All estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `lox_flow` | 214 kg/s | derived: 845 kN / (282 s x 9.81) = 305 kg/s total (S3), times 2.36 / 3.36 for LOX | +-10 % |
| `line_velocity` | 25 m/s | est.: typical LOX velocity downstream of a pump discharge | 15-30 m/s |
| `bore` | 97.7 mm | derived: area = flow / (rho_LOX 1141 kg/m3 x velocity) | +-20 % |
| `face_to_face` | 215 mm | est.: 2.2 x bore, typical of a flanged ball valve | +-20 % |
| `body_od` | 156.4 mm | est.: 1.6 x bore (ball housing, about 13 mm wall over the ball) | +-15 % |
| `ball_cavity` | 131.9 mm | est.: 1.35 x bore | +-15 % |
| `flange_od` | 177.7 mm | est.: bore + 80 mm | +-15 % |
| `flange_t` | 18 mm | est. | +-5 |
| `flange_bolts` | 8 count | est. | +-4 |
| `bolt_hole` | 13 mm | est.: M12 clearance | +-2 |
| `actuator_boss_od` | 72 mm | est.: shaft boss for the actuator | +-15 |
| `actuator_boss_h` | 55 mm | est.: above the body | +-15 |
| `shaft_bore` | 26 mm | est. | +-6 |
| `lug_w` | 30 mm | est.: mounting lugs to the engine structure | +-10 |
| `lug_t` | 14 mm | est. | +-4 |
| `wall_min` | 6 mm | est.: minimum wall of the body at the ball cavity | +-2 |

## What the evidence pins down

- LOX flow about 214 kg/s per engine (S3) gives a 98 mm bore at 25 m/s
- the MOV body is a single printed piece replacing a casting, flown in one of nine Merlin 1D engines on 6 January 2014 and qualified to fly interchangeably with cast bodies (S1, S4)

## Still guessed

- valve type, bore, every outside dimension
- the alloy
- **Plausible, not from evidence:** a ball valve: the MOV's valve type is not stated in the sources read
- **Plausible, not from evidence:** all proportions (face to face 2.2 bores, housing 1.6 bores, ball cavity 1.35 bores)
- **Plausible, not from evidence:** flanges, 8 M12 bolts, actuator boss and one mounting lug
- **Plausible, not from evidence:** IN718: SpaceX did not name the alloy in the sources read

## Model and FT-1

- Bounding box 215.2 × 177.8 × 222.2 mm, volume 1938.8 cm³ (15878.8 g in IN718 by handbook density; 5176.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0845x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0619 (up axis y, height 177.59 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0845 (up axis y, height 177.59 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0746 (up axis y, height 177.59 mm)
- Fine features: none flagged
- Full-size section that fits: the flange and neck as a 10 mm-tall slice (about 200 mm across) do not fit; a 0.2x whole body on the T3 plate is the practical print

## Printing it on FT-1

The envelope (about 240 x 200 x 230 mm) is far beyond FT-1. A 0.2x model (about 48 mm) on the T3 plate, or 0.17x on
the D40 plate, shows the topology (through bore, ball cavity, actuator boss). The real part is a nickel alloy.
