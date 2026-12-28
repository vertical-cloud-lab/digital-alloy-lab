# Intuitive Machines Nova-C VR900 main engine: EBAM refractory upper section (chamber, throat and start of the expansion): reconstruction

Radiation-cooled upper section of the VR900 LOX/liquid-methane main engine of Intuitive Machines' Nova-C lander, the engine that braked IM-1 'Odysseus' to the first US lunar landing since 1972 (February 2024): the chamber bolted to the injector at its top flange, the throat and the start of the expansion, which a lower nozzle section continues. Sciaky built it by EBAM wire deposition in a refractory alloy in about 16 h (S1, S2).

Catalog row `intuitive-machines-nova-c-engine-nozzle-upper` in [`../catalog.md`](../catalog.md). Process DED-wire-EB (EBAM), material C103. **Fidelity D**: stated: the part's role (upper section of the main engine nozzle), refractory alloy, EBAM process, 16 h build (S1, S2) and the engine's 900 lbf thrust class (S3). Read off photos (S1): the shape, a flanged chamber about 2.4 diameters long, a throat 0.44 of its outside diameter and a steep expansion cone, all as ratios. Estimated: the absolute size, which hangs on a throat derived from the thrust class and an assumed 1.2 MPa chamber pressure (+-25 %), the wall, flanges and alloy. No photo carries a known dimension, so grade D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`intuitive-machines-nova-c-engine-nozzle-upper.step`](intuitive-machines-nova-c-engine-nozzle-upper.step), [`intuitive-machines-nova-c-engine-nozzle-upper.stl`](intuitive-machines-nova-c-engine-nozzle-upper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal Engine Nozzle 3D Printed for Intuitive Machines' Lunar Mission (M. Kremenetsky)](https://3dprint.com/310466/metal-engine-nozzle-3d-printed-for-intuitive-machines-lunar-mission/) (3DPrint.com, 2024-06-12) | copyrighted, cited only (photos courtesy of Sciaky and of Intuitive Machines; not reused) | text: three engine nozzles by Sciaky EBAM, two for hot-fire testing, in 'an expensive, difficult to deposit refractory alloy'. Photo 1 (Sciaky): the three parts standing on a table, flange up; photo 2 (Intuitive Machines): the engine hot-firing on a test stand. Proportions read off both (page read through the lab network, 2026-12-13) |
| S2 | [Intuitive Machines Lands on the Moon Using Sciaky EBAM-Made Part (press release)](https://sciaky.com/news/press-releases/ebam-part-lands-on-moon-with-intuitive-machines) (Sciaky, 2024-02) | copyrighted, cited only (search summary) | upper section of the main engine nozzle in a refractory alloy, built in about 16 h by EBAM; two more sections for hot-fire testing; met expectations in flight |
| S3 | [Intuitive Machines' Moon lander Odysseus reaches lunar orbit](https://spaceflightnow.com/?p=65438) (Spaceflight Now, 2024-02) | copyrighted, cited only (search summary) | VR900: a 900 lbf thrust class LOX/liquid-methane engine; 408 s lunar orbit insertion burn |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Shape from S1's two photos (copyrighted, cited only): Sciaky's photo of the three as-built parts gives the flange,
   chamber, convergence and throat as ratios of the chamber's outside diameter Dc; Intuitive Machines' hot-fire photo
   gives the finished expansion cone (length 0.63 Dc, exit 1.47 Dc).
2. Absolute scale: throat At = F / (Cf Pc) with F = 900 lbf (S3, thrust class), Cf = 1.80 and Pc = 1.2 MPa (est.):
   dt = 48.6 mm. With a 3 mm wall the throat is 55 mm outside, so Dc = 125 mm.
3. Resulting section: 426 mm tall, flange 184 mm, exit 184 mm; contraction ratio
   6.0, exit area ratio 13, L* 1.9 m (consistency checks, not evidence).
4. Flanges, bolts and the 3 mm wall are plausible; C-103 is drawn for the unnamed refractory alloy.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 4003.4 N | S3 (900 lbf thrust class, stated as a class, not a measured value) | +-15 % |
| `chamber_pressure` | 1.2 MPa | est.: pressure-fed LOX/methane lander engine (about 175 psia) | +-40 % |
| `thrust_coeff` | 1.8 - | est.: vacuum Cf of LOX/methane for the flight nozzle | +-0.1 |
| `throat_dia` | 48.6 mm | derived: At = F / (Cf Pc) (estimate; sets the absolute scale) | +-25 % |
| `wall` | 3 mm | est.: machined EBAM refractory chamber wall | +-1.5 |
| `throat_od_ratio` | 0.438095 x Dc | S1 photo 1: throat outside 46 px vs chamber 105 px | +-12 % |
| `flange_ratio` | 1.47619 x Dc | S1 photo 1: top flange 155 px across | +-5 % |
| `flange_t_ratio` | 0.104762 x Dc | S1 photo 1: flange rim about 11 px thick | +-30 % |
| `chamber_len_ratio` | 2.42857 x Dc | S1 photo 1: straight chamber 255 px from the flange to the start of the convergence (S1 photo 2 reads 2.8 including the injector end) | +-15 % |
| `conv_len_ratio` | 0.361905 x Dc | S1 photo 1: convergence 38 px long | +-25 % |
| `div_len_ratio` | 0.631579 x Dc | S1 photo 2: expansion cone 60 px long vs chamber 95 px | +-20 % |
| `exit_od_ratio` | 1.47368 x Dc | S1 photo 2: exit rim 140 px across vs chamber 95 px | +-10 % |
| `exit_flange_w` | 8 mm | plausible: joint to the lower nozzle section (S2 calls this the upper section); S1 photo 1 shows a large rough as-built ring there, machined away in photo 2 | unknown |
| `exit_flange_t` | 5 mm | plausible | unknown |
| `top_bolts` | 24 count | plausible | unknown |
| `bot_bolts` | 24 count | plausible | unknown |
| `bolt_hole` | 5.5 mm | plausible: M5 clearance | unknown |
| `chamber_od` | 124.6 mm | derived: throat outside diameter (dt + 2 wall) / throat_od_ratio | +-30 % |

## What the evidence pins down

- upper section of the main (descent) engine nozzle of the Nova-C lander, refractory alloy, Sciaky EBAM, about 16 h per part; three made, two hot-fired, one flew on IM-1, which landed in February 2024 (S1, S2)
- the section is the flanged chamber, the throat and the start of the expansion, as Sciaky's photo of the three parts and Intuitive Machines' hot-fire photo show (S1)
- proportions (S1 photos): chamber 2.43 Dc long, throat 0.44 Dc outside, flange 1.48 Dc, expansion 0.63 Dc long to an exit of 1.47 Dc
- with the estimated 49 mm throat: contraction ratio 6.0, exit area ratio 13 and L* 1.9 m, all plausible for a LOX/methane lander engine

## Still guessed

- thrust and chamber pressure of the VR900 (only the 900 lbf class is public)
- absolute size
- wall, flange and bolt details
- the lower nozzle section that continues the expansion
- **Plausible, not from evidence:** alloy drawn as C-103 niobium (S1 and S2 say only 'refractory alloy')
- **Plausible, not from evidence:** chamber pressure, hence the absolute size
- **Plausible, not from evidence:** uniform 3 mm wall
- **Plausible, not from evidence:** bolt circles of both flanges
- **Plausible, not from evidence:** an exit flange to a lower nozzle section

## Model and FT-1

- Bounding box 199.5 × 199.6 × 426.3 mm, volume 678.8 cm³ (6007.8 g in C103 by handbook density; 1812.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0752x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0551 (up axis x, height 199.55 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0752 (up axis x, height 199.55 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0445 (up axis y, height 199.57 mm)
- Fine features: smallest wall 0.226 mm at 0.0752 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.414 mm at 0.0752 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 mm arc of the top flange with the first 9 mm of chamber wall, on the T3 plate; or the throat region scaled to the D40 plate

## Printing it on FT-1

At about 184 mm across the flange and 426 mm tall, the section is far beyond FT-1 as a whole. Print
a full-size arc of the top flange with the start of the 3 mm chamber wall on the T3 plate, or a 0.1x chamber-throat-
expansion model on the D40 plate to check the contour. C-103 is not an FT-1 alloy; IN718 stands in for geometry.
