# A330 fuel scavenge jet pump (Eaton, printed AlSi10Mg): outline traced from Eaton's photo: reconstruction

Scavenge jet pump of the A330 fuel system (two per shipset): a motive-flow orifice entrains residual fuel and transports it (S1). Eaton's printed AlSi10Mg version replaced an assembly of 11+ parts with one, 30 % lighter, and is EASA certified (S1).

Catalog row `eaton-a330-fuel-scavenge-jet-pump` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the outline (beaded tube, body, perpendicular flared fitting, mounting pad, small end fitting and the web under the tube) is traced from Eaton's photo of the printed pump (S1 slide 10), but its scale rests on an assumed fitting size (the large fitting taken as a -12, which makes the small one a -3, consistent); the flow path inside and which port is which are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`eaton-a330-fuel-scavenge-jet-pump.step`](eaton-a330-fuel-scavenge-jet-pump.step), [`eaton-a330-fuel-scavenge-jet-pump.stl`](eaton-a330-fuel-scavenge-jet-pump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Eaton Aerospace Additive Manufacturing, 7th Joint EASA-FAA AM Workshop](https://www.wichita.edu/industry_and_defense/NIAR/Documents/1120-DAH-Eaton-2024-Eaton-Aerospace-FAA-EASA-AM-Workshop-Final.pdf) (Eaton, 2024-09-17) | copyrighted, cited only | slide 10: photo of the printed jet pump (side view, 544 x 200 px as embedded) and CAD views of the conventional and additive pumps; AlSi10Mg L-PBF, Titchfield UK, 2 jet pumps per shipset, 30 % lighter, 11+ parts to 1, 40 % shorter lead time, EASA certified; outline traced, no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Slide 10 of S1 shows the printed pump side-on (544 x 200 px as embedded). Its outline was read at 2x with pixel
   ticks: beaded end 42 px, tube 31.5 px tapering to 26 px, a body about 60 px across, a pad 47 x 70 px with a hole,
   a small male fitting 21 px across, and a perpendicular male flared fitting 58 px across on a 60 px hex boss.
2. Scale: the large fitting is taken as a -12 flare (1-1/16-12 thread, 27.0 mm), so 1 px = 0.466 mm and the part is
   about 231 mm long; the small fitting then reads 9.8 mm, close to a -3 (9.5 mm), so the pair is consistent. The
   size is still an assumption (grade D).
3. Inside, a plausible jet-pump path: motive bore through the pad and small fitting to a 2.4 mm orifice in a suction
   chamber fed by the large fitting, an 8.8 mm mixing throat along the narrow tube and a diffuser to the beaded end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px_scale` | 0.466 mm/px | S1 slide 10: large fitting thread 58 px taken as 27.0 mm (-12 flare, assumed) | +-12 % (fitting size assumed) |
| `length` | 230 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): 495 px from the beaded end to the small fitting's tip | +-12 % |
| `bead_dia` | 19.6 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): beaded open end, 42 px | +-15 % |
| `bead_len` | 6 mm | est.: bead length (the photo shows a short lip) | +-3 |
| `tube_od_end` | 14.7 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): tube behind the bead, 31.5 px | +-15 % |
| `tube_od_mid` | 12.1 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): narrowest tube, 26 px, about a third of the way along | +-15 % |
| `body_od` | 27 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): body beside the fitting boss, 57-67 px (flats for the data-matrix marks not drawn; kept under the boss diameter) | +-15 % |
| `body_x0` | 126 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): the tube flares into the body from 240 to 300 px | +-15 % |
| `body_x1` | 191 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): body to the mounting pad, 410 px | +-15 % |
| `pad_len` | 22 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): mounting pad 47 px long | +-15 % |
| `pad_h` | 32.6 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): mounting pad 70 px tall | +-15 % |
| `pad_w` | 20 mm | est.: pad thickness (seen face-on in the photo) | +-6 |
| `pad_hole` | 5.8 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): hole in the pad face, 12.5 px | +-20 % |
| `small_fit_dia` | 9.8 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): small male fitting thread, 21 px (a -3 is 9.5 mm) | +-15 % |
| `small_fit_len` | 17.7 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): small fitting, 38 px long | +-15 % |
| `boss_x` | 141 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): fitting axis 303 px from the beaded end | +-12 % |
| `boss_dia` | 27.9 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): hex boss 60 px across | +-15 % |
| `boss_len` | 14 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): boss below the body, 30 px | +-20 % |
| `fit_dia` | 27 mm | assumed: -12 flare fitting, 1-1/16-12 thread (the scale reference) | +-12 % |
| `fit_len` | 23.3 mm | S1 slide 10 photo, scaled from the large fitting (assumed -12): threaded fitting, 50 px long | +-15 % |
| `fit_bore` | 18 mm | est.: bore of a -12 (3/4 in) flared tube end | +-3 |
| `wall` | 1.6 mm | est.: thin AM tube wall | +-0.5 |
| `throat_dia` | 8.8 mm | est.: mixing throat inside the narrowest tube (wall 1.6 mm) | +-30 % |
| `orifice_dia` | 2.4 mm | est.: motive orifice (S1: 'utilizes orifice to accelerate and transport fuel') | +-40 % |
| `motive_bore` | 5 mm | est.: motive bore through the pad and small fitting | +-1.5 |
| `chamber_dia` | 20 mm | est.: suction chamber in the body | +-25 % |
| `gusset_t` | 3 mm | S1 photo shows a web from the tube's underside to the boss; thickness est. | +-1 |

## What the evidence pins down

- the part's outline and port layout, from the photo of the printed pump (S1 slide 10)
- AlSi10Mg L-PBF, 2 jet pumps per shipset, 11+ parts to 1, 30 % lighter, EASA certified (S1)

## Still guessed

- the absolute size (+-12 %)
- the internal passages
- the mounting-pad interface
- **Plausible, not from evidence:** the scale (large fitting assumed -12; a -14/-4 pair would make the part 12 % larger)
- **Plausible, not from evidence:** the flow path: motive flow through the small fitting to a 2.4 mm orifice, suction through the large fitting, mixing throat in the narrow tube, outlet at the beaded end
- **Plausible, not from evidence:** pad thickness and hole position; wall 1.6 mm; the data-matrix flats are not drawn

## Model and FT-1

- Bounding box 230.7 × 27.9 × 67.1 mm, volume 69.2 cm³ (184.7 g in AlSi10Mg by handbook density; 184.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.394x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.394 (up axis y, height 27.9 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.155 (up axis y, height 27.9 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.09 (up axis y, height 27.9 mm)
- Fine features: none flagged
- Full-size section that fits: the body with the motive nozzle and the fitting boss, split along the axis, as a 10 mm-tall slice about 60 x 30 mm on the T3 plate

## Printing it on FT-1

At about 231 mm long the pump does not fit FT-1 whole (about 0.45x on T3 lying down). A full-size 10 mm slice through
the body, nozzle and boss fits the T3 plate; AlSi10Mg is an FT-1 alloy.
