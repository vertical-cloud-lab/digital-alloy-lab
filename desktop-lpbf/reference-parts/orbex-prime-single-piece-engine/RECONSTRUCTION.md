# Orbex Prime single-piece printed LOX/propane engine (nickel alloy, SLM 800): envelope reconstruction: reconstruction

Engine of Orbex Prime, a 19 m, 1.3 m diameter small launcher burning LOX and (renewable) propane (S1). The engine, including its regenerative cooling and injector, was printed as a single nickel-alloy piece on an SLM 800 and unveiled at Orbex's Forres headquarters in February 2019, then billed as the largest single-piece printed rocket engine (S1).

Catalog row `orbex-prime-single-piece-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: no dimension, thrust or pressure is published; the envelope is bounded by the SLM 800's stated 260 mm bed side and 800 mm height (S1) and sized with thrust-class physics, so it is a plausible shape with the right topology only.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`orbex-prime-single-piece-engine.step`](orbex-prime-single-piece-engine.step), [`orbex-prime-single-piece-engine.stl`](orbex-prime-single-piece-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SLM Solutions 3D prints landmark single-piece rocket engine for Orbex](https://3dprintingindustry.com/news/slm-solutions-3d-prints-landmark-single-piece-rocket-engine-for-orbex-148726/) (3D Printing Industry, 2019-02-11) | copyrighted, cited only | single piece, nickel alloy, SLM 800 (260 x 500 mm bed, parts up to 800 mm tall); LOX/propane; 90 % shorter turnaround and over 50 % lower cost than CNC machining; Prime 19 m tall, 1.3 m diameter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Bound: the engine was printed in one piece on an SLM 800 (S1: 260 x 500 mm bed, 800 mm height), so the exit with
   its wall and manifold is kept inside 240 mm (est.) and the length under 800 mm.
2. Area ratio 10 (est.) gives Dt = 69 mm; at 40 bar (est.) the ideal sea-level Cf 1.44 gives about
   22 kN.
3. Contraction ratio 3.5 and L* 1.1 m (est.) give a 269 mm cylinder; 80 % bell; plausible channels, a
   manifold near the exit, an integral head with 48 orifices, a LOX inlet on the axis.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bed_w` | 260 mm | S1: SLM 800 bed 260 x 500 mm (stated); the one-piece engine's exit must fit the 260 mm side | exact |
| `bed_h` | 800 mm | S1: parts up to 800 mm tall (stated) | exact |
| `pc` | 40 bar | est.: not published | +-30 % |
| `gamma` | 1.2 - | est.: LOX / propane | +-0.03 |
| `eps` | 10 - | est.: first-stage class nozzle | +-4 |
| `cf_eff` | 0.97 - | est. | +-0.02 |
| `exit_od` | 240 mm | est.: exit plus wall and manifold kept inside the 260 mm bed side less margins | +-15 mm |
| `contraction` | 3.5 - | est. | +-1 |
| `lstar` | 1100 mm | est.: L* for LOX / hydrocarbon | +-250 mm |
| `conv_angle` | 30 deg | est. | +-8 deg |
| `hot_wall` | 1 mm | est. | unknown |
| `chan_h` | 2 mm | est. | unknown |
| `closeout` | 1.5 mm | est. | unknown |
| `chan_n` | 60 count | est.: plausible regenerative channels | unknown |
| `chan_frac` | 0.5 - | est. | unknown |
| `head_h` | 45 mm | est.: integral injector head | +-15 mm |
| `orifice_d` | 1.5 mm | est. | unknown |

## What the evidence pins down

- one piece, nickel alloy, built on an SLM 800, so it fits 260 x 500 x 800 mm (S1)
- with the exit inside the 260 mm side, the throat is about 69 mm and the sea-level thrust about 22 kN at 40 bar (est.)

## Still guessed

- thrust, chamber pressure and every dimension
- which Prime stage the engine belongs to
- **Plausible, not from evidence:** everything: contour, chamber pressure (40 bar) and area ratio (10), channels, manifold, the integral injector head and inlets
- **Plausible, not from evidence:** IN718 for S1's unnamed 'nickel alloy'

## Model and FT-1

- Bounding box 254.5 × 241.0 × 655.6 mm, volume 1632.7 cm³ (13371.7 g in IN718 by handbook density; 4359.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0533x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0459 (up axis y, height 239.56 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0533 (up axis x, height 253.76 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.031 (up axis x, height 253.76 mm)
- Fine features: smallest wall 0.0533 mm at 0.0533 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0799 mm at 0.0533 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the throat wall, 10 mm tall, on the T3 plate

## Printing it on FT-1

The engine (about 0.25 m across and 0.6 m long) is beyond FT-1 whole. Print a 100 mm arc of the throat wall with its
2 mm channels on the T3 plate, or a 36 mm core of the injector head on the D40 plate.
