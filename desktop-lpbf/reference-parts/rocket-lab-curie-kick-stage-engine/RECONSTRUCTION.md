# Rocket Lab Curie 120 N kick-stage engine (3D printed, restartable; Electron kick stage from 2018): reconstruction

Curie is the engine of the Electron kick stage, the small third stage that circularizes payload orbits after the second stage and can relight several times, then deorbit itself; it also propels Photon spacecraft. Rocket Lab prints it, as it prints the Rutherford (S1). It first flew on 21 January 2018 (S1, S3).

Catalog row `rocket-lab-curie-kick-stage-engine` in [`../catalog.md`](../catalog.md). Process LPBF (est.; sources say 3D printed), material IN718. **Fidelity D**: only the thrust (120 N) and the fact that the engine is printed are public; the contour is sized from the thrust with assumed chamber pressure and area ratio, and the head is a plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rocket-lab-curie-kick-stage-engine.step`](rocket-lab-curie-kick-stage-engine.step), [`rocket-lab-curie-kick-stage-engine.stl`](rocket-lab-curie-kick-stage-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Interview: Rocket Lab reaches orbit for first time, announces new advance in 3D printing powered mission](https://3dprintingindustry.com/news/interview-rocket-lab-reaches-orbit-first-time-announces-new-advance-3d-printing-powered-mission-127880/) (3D Printing Industry, 2018-01-23) | copyrighted, cited only | Curie is 3D printed like Rutherford; restartable; revealed on the 21 January 2018 flight |
| S2 | [The Kick Stage: Responsible Orbital Deployment](https://rocketlabcorp.com/updates/the-kick-stage-responsible-orbital-deployment/) (Rocket Lab, 2019) | copyrighted, cited only | kick stage photos (page refused the runner) |
| S3 | [Curie (rocket engine)](https://en.wikipedia.org/wiki/Curie_(rocket_engine)) (Wikipedia, 2026) | CC BY-SA 4.0 (text; no image used) | thrust 120 N, Isp about 320 s, first flight January 2018 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 120 N (S3). Chamber pressure 1 MPa and a vacuum Cf of 1.8 (area ratio about 50) are assumed, giving an
   8.4 mm throat.
2. A 22 mm chamber (35 mm long) with a 12 mm convergent and a 70 mm bell to a 60 mm exit; 1.2 mm liner plus 0.8 mm
   outer wall (no coolant passage drawn).
3. A 36 mm injector head with two side propellant inlets, eight 0.8 mm orifices and a 48 mm square flange (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 120 N | S3 (stated, 120 N / 27 lbf) | +-5 % |
| `pc` | 1 MPa | est.: pressure-fed in-space engine | +-50 % |
| `cf` | 1.8 - | est.: vacuum thrust coefficient at area ratio about 50 | +-5 % |
| `throat_dia` | 9.21 mm | derived: At = F / (Cf x Pc) | +-30 % |
| `chamber_dia` | 22 mm | est.: contraction ratio about 6 | +-6 mm |
| `chamber_len` | 35 mm | est. | +-10 mm |
| `conv_len` | 12 mm | est. | +-4 mm |
| `exit_dia` | 65.1 mm | derived: area ratio 50 (est.) | +-30 % |
| `nozzle_len` | 70 mm | est.: bell about 80 % of a 15 deg cone | +-20 mm |
| `wall` | 1.2 mm | est.: chamber and nozzle wall (no regenerative cooling drawn) | +-0.5 mm |
| `head_dia` | 36 mm | est.: injector head with two propellant ports | +-8 mm |
| `head_len` | 22 mm | est. | +-6 mm |
| `port_dia` | 3 mm | est.: propellant inlet bores | +-1 mm |

## What the evidence pins down

- thrust class 120 N (S3)
- a printed, restartable liquid engine on the kick stage (S1)

## Still guessed

- all geometry
- propellants (undisclosed)
- nozzle material and cooling
- **Plausible, not from evidence:** every dimension (1 MPa chamber pressure, area ratio 50 assumed)
- **Plausible, not from evidence:** an injector head with two side inlets and a square mounting flange
- **Plausible, not from evidence:** IN718: the alloy is not public
- **Plausible, not from evidence:** no regenerative cooling drawn

## Model and FT-1

- Bounding box 69.1 × 69.1 × 139.0 mm, volume 51.7 cm³ (423.3 g in IN718 by handbook density; 138.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.217x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.159 (up axis x, height 69.06 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.217 (up axis x, height 69.06 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis x, height 69.06 mm)
- Fine features: smallest wall 0.261 mm at 0.217 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.174 mm at 0.217 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole engine at 0.3x (about 18 x 18 x 39 mm) lying down on the D40 plate, or the head and chamber full size (48 x 48 x 70 mm) at 11 mm slices

## Printing it on FT-1

At about 60 x 60 x 140 mm (est.) the engine does not fit FT-1 whole. The injector head and chamber, cut into a
full-size 11 mm slice through the axis, fit the T3 plate and keep the 0.8 mm orifices and 1.2 mm walls at true
size. The thin bell needs supports when printed on its side.
