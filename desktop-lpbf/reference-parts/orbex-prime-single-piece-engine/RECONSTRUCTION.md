# Orbex Prime single-piece printed LOX/propane thrust chamber (nickel alloy, SLM 800), scaled from Orbex's photos: reconstruction

Second-stage engine of Orbex Prime, a 19 m, 1.3 m diameter (2019 figures; Orbex later gave 1.45 m) small launcher burning LOX and (renewable) propane (S1, S4). The thrust chamber, with its regenerative channels and injector, was printed as a single nickel-alloy piece on an SLM 800 and unveiled at Orbex's Forres headquarters in February 2019 (S1). Orbex's photos (S2, S3) show it hung from the second stage's aft ring on a gimbal frame, fed through flexible lines, with a large welded sheet-metal nozzle extension (exit about 1 m) bolted to the printed flare's flange.

Catalog row `orbex-prime-single-piece-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: the outline is scaled from Orbex's own CC BY-SA photos (S2, S3) using the stage's stated 1.3 m diameter (S1): chamber OD, neck OD, flange OD and the head-to-throat, converging and flare lengths are scaled (+-10 to 20 %, mostly from the perspective correction); the SLM 800's stated 260 x 800 mm (S1) bounds them; wall stack, channels, the injector head's interior and the bolt count are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`orbex-prime-single-piece-engine.step`](orbex-prime-single-piece-engine.step), [`orbex-prime-single-piece-engine.stl`](orbex-prime-single-piece-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SLM Solutions 3D prints landmark single-piece rocket engine for Orbex](https://3dprintingindustry.com/news/slm-solutions-3d-prints-landmark-single-piece-rocket-engine-for-orbex-148726/) (3D Printing Industry, 2019-02-11) | copyrighted, cited only | single piece, nickel alloy, SLM 800 (260 x 500 mm bed, parts up to 800 mm tall); LOX/propane; 90 % shorter turnaround and over 50 % lower cost than CNC machining; Prime 19 m tall, 1.3 m diameter |
| S2 | [Orbex Prime rocket engine (File:Orbex Prime rocket engine.jpg)](https://commons.wikimedia.org/wiki/File:Orbex_Prime_rocket_engine.jpg) (Orbex, via Wikimedia Commons, 2019-02-07) | CC BY-SA 4.0 (author: Orbex) | oblique close-up of the second-stage engine hanging off the stage's aft ring: the printed chamber with the ORBEX logo, throat neck, printed flare and bolted flange, and the start of the welded sheet-metal nozzle extension; the aft ring (stage diameter) is the scale |
| S3 | [Orbex Prime rocket second stage (File:Orbex Prime rocket second stage.jpg)](https://commons.wikimedia.org/wiki/File:Orbex_Prime_rocket_second_stage.jpg) (Orbex, via Wikimedia Commons, 2019-02-07) | CC BY-SA 4.0 (author: Orbex) | side view of the second-stage engineering prototype with fairing; the nozzle extension exit against the stage diameter |
| S4 | [Prime (rocket)](https://en.wikipedia.org/wiki/Prime_(rocket)) (Wikipedia, 2026) | CC BY-SA 4.0 (text) | both stages 1.45 m in diameter (citing Orbex's later launch-vehicle page); second stage has one pressure-fed engine, first stage six gas-generator engines |

Committed reference images (public domain or openly licensed only):

- [`ref-orbex-engine-2019.jpg`](ref-orbex-engine-2019.jpg): second-stage engine on the stage's aft ring: printed chamber, neck, flare, bolted flange, extension (S2; CC BY-SA 4.0, Orbex)
- [`ref-orbex-second-stage-2019.jpg`](ref-orbex-second-stage-2019.jpg): second-stage prototype: nozzle-extension exit against the stage diameter (S3; CC BY-SA 4.0, Orbex)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Scale: in S2 (1920 px wide) the stage's aft ring is a 1052 px ellipse (major axis) for the stated 1.3 m (S1):
   0.809 px/mm at the ring. Its 0.53 ellipse ratio puts the view 58 deg off the axis, so axial lengths are
   foreshortened by 0.85 and the chamber, 0.79 m along the axis from the ring, is about 0.42 m nearer the camera;
   with the camera 1.6 to 3.3 m away that magnifies it 1.15 to 1.35 times (1.24 used): about 1.0 px/mm.
2. Measured: chamber 240 px across, neck 125 px, flange 220 px; head end to neck 350 px, cylinder end to neck 78 px,
   neck to flange 52 px (lengths divided by 0.85). The 240 mm chamber fits the SLM 800's 260 mm side (S1); the
   later 1.45 m stage figure (S4) would make it 268 mm, so the 2019 1.3 m figure is used.
3. Gas side: wall stack 4.5 mm (est.) inside those outer diameters gives Dc = 231 mm and Dt = 116 mm;
   the converging cone (32 deg) and a 250 mm cylinder put the throat 372 mm from the
   injector face; a short bell flares to 177 mm at the flange.
4. S3: the extension exit is 220 px against 295 px of stage at the aft end, about 0.98 m, area ratio about
   71; the extension itself is sheet metal (weld seams in S2) and is not drawn.
5. Plausible: 72 channels under a 1 mm hot wall up to a propane manifold just upstream of the flange (a pipe enters
   there in S2), an integral head with a fuel ring, LOX dome and 80 orifices, a LOX inlet on the axis, a tap boss.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bed_w` | 260 mm | S1: SLM 800 bed 260 x 500 mm (stated); the chamber's largest diameter must fit the 260 mm side | exact |
| `bed_h` | 800 mm | S1: parts up to 800 mm tall (stated) | exact |
| `stage_d` | 1300 mm | S1: Prime 1.3 m diameter (stated, 2019, the date of the photos); S4 gives 1.45 m for the later design, which would make the chamber wider than the SLM 800 bed, so 1.3 m is used | +-0 / +150 mm |
| `ring_px` | 1052 px | S2 at 1920 px wide: major axis of the stage's aft-ring ellipse (measured) | +-15 px |
| `persp` | 1.24 - | S2: the chamber sits about 0.42 m nearer the camera than the ring (0.79 m along the axis, seen 58 deg off-axis from the ring's 0.53 ellipse ratio); with the camera 1.6 to 3.3 m from the ring this magnifies it 1.15 to 1.35 times (est.) | +-0.10 |
| `fore` | 0.85 - | S2: axial lengths foreshortened by sin 58 deg (from the ring's ellipse ratio 0.53) | +-0.04 |
| `chamber_od` | 240 mm | S2: 240 px across at 0.809 x 1.24 px/mm (scaled); within the SLM 800's 260 mm side (S1) | +-20 mm |
| `neck_od` | 125 mm | S2: outer surface at the throat neck, 125 px (scaled) | +-15 mm |
| `flange_od` | 220 mm | S2: bolted flange where the sheet-metal extension starts, 220 px (scaled) | +-20 mm |
| `head_to_throat` | 412 mm | S2: 350 px from the chamber's rounded head end to the neck, / 0.85 (scaled) | +-45 mm |
| `conv_len` | 92 mm | S2: 78 px from the end of the cylinder to the neck, / 0.85 (scaled) | +-15 mm |
| `throat_to_flange` | 61 mm | S2: 52 px from the neck to the flange's bolt circle, / 0.85 (scaled) | +-12 mm |
| `ext_exit_d` | 980 mm | S3: nozzle-extension exit 220 px against the 295 px stage at the aft end, x 1.3 m (scaled); drawn only as the flange the extension bolts to | +-120 mm |
| `hot_wall` | 1 mm | est. | unknown |
| `chan_h` | 2 mm | est. | unknown |
| `closeout` | 1.5 mm | est. | unknown |
| `chan_n` | 72 count | est.: plausible regenerative channels | unknown |
| `chan_frac` | 0.5 - | est. | unknown |
| `head_h` | 40 mm | est.: the rounded head end seen in S2 holds the injector | +-15 mm |
| `head_round` | 15 mm | S2: the head end is rounded (drawn as a 15 mm chamfer, est.) | +-8 mm |
| `flange_t` | 12 mm | est.: flange thickness | +-4 mm |
| `bolt_n` | 24 count | S2: bolts visible on the near half of the flange (about 10), so about 24 in all (est.) | +-4 |
| `bolt_d` | 6.6 mm | est.: M6 clearance | unknown |
| `orifice_d` | 1.5 mm | est. | unknown |
| `pc` | 15 bar | est.: pressure-fed second-stage engine (S4), illustrative only | +-50 % |
| `gamma` | 1.2 - | est.: LOX / propane | +-0.03 |
| `cf_eff` | 0.97 - | est. | +-0.02 |

## What the evidence pins down

- one printed piece: rounded injector head, chamber, throat neck and a short flare ending at the bolted flange of a separate welded sheet-metal nozzle extension (S2)
- chamber about 240 mm across and 473 mm from the head to the flange; throat about 116 mm (contraction 4.0); area ratio 2.3 at the flange and about 71 at the extension exit (S2, S3 scaled)
- illustrative vacuum thrust about 30 kN at 15 bar (est.)

## Still guessed

- chamber pressure, thrust and propellant split
- the cooling layout (channels drawn plausibly)
- whether the first-stage engines share the chamber
- **Plausible, not from evidence:** wall stack 1.0 / 2.0 / 1.5 mm and 72 channels
- **Plausible, not from evidence:** the injector head's interior (fuel ring, LOX dome, 80 orifices) and the inlet sizes
- **Plausible, not from evidence:** the 24-bolt pattern and 12 mm flange
- **Plausible, not from evidence:** the instrumentation boss
- **Plausible, not from evidence:** IN718 for S1's unnamed 'nickel alloy'

## Model and FT-1

- Bounding box 239.8 × 250.9 × 513.0 mm, volume 2414.4 cm³ (19773.8 g in IN718 by handbook density; 6446.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0626x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0459 (up axis x, height 239.77 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0626 (up axis x, height 239.77 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0387 (up axis y, height 250.94 mm)
- Fine features: smallest wall 0.0626 mm at 0.0626 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0939 mm at 0.0626 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm arc of the throat neck wall with its channels, 10 mm tall, on the T3 plate

## Printing it on FT-1

The printed chamber (about 0.24 m across and 0.5 m long) is beyond FT-1 whole. Print a 100 mm arc of the throat-neck
wall with its 2 mm channels on the T3 plate, or a 36 mm core of the injector head on the D40 plate.
