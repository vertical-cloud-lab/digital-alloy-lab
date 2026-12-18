# M1 Abrams final drive saddle, restored by laser powder-fed deposition at Anniston Army Depot: reconstruction

A mechanical housing of the M1 Abrams final drive, the gear reduction between the transmission output and the track sprocket. Worn saddles that 'no longer meet requirements' are rebuilt at Anniston Army Depot by laser powder-fed deposition and machined back to the drawing instead of being scrapped; in 2019 it was the only part approved for this repair at the depot (S1).

Catalog row `anad-m1-final-drive-saddle-laser-repair` in [`../catalog.md`](../catalog.md). Process Laser powder-fed DED repair (build-up of the worn surface), then machined, material Carbon steel. **Fidelity D**: no drawing or dimension is public. S1's one photo (uncaptioned) shows a cast housing under the laser DED nozzle: a cylindrical boss with a stepped rim on a wider sloping body with a lug; it is taken to be the saddle (in 2019 the only part approved for the process), and drawn from it with the scale set by an assumed 50 mm nozzle body (+-30 %). The hidden faces are plausible fill-ins. Housing and deposit alloys are not published; cast carbon steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`anad-m1-final-drive-saddle-laser-repair.step`](anad-m1-final-drive-saddle-laser-repair.step), [`anad-m1-final-drive-saddle-laser-repair.stl`](anad-m1-final-drive-saddle-laser-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ANAD using additive remanufacturing to bring parts back to specifications](https://www.army.mil/article/226714) (Anniston Army Depot / AMC (army.mil), 2019-09-05) | US-gov public domain | the process (worn parts tested against the specification; 'tiny layers of metal powder are fed through a nozzle onto the part being rebuilt' and bonded with a laser; specimens to the depot Materials Laboratory; final cuts and measurements in the machine shop) and the part: 'only one part is approved for such a process', the saddle, a mechanical housing that is part of the M1 Abrams final drive; its one photo (credited U.S. Army, captioned with the headline only; api.army.mil image 563798) shows an operator at an enclosed laser DED cell with a cast housing under the nozzle, from which the shape is read |
| S2 | [Variety powers the Final Drive Branch](https://www.army.mil/article/219029/variety_powers_the_final_drive_branch) (Anniston Army Depot (army.mil), 2019) | US-gov public domain | context: ANAD's Final Drive Branch overhauls final drives for the M1 Abrams and other combat vehicles; no description of the saddle |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part (the saddle, a mechanical housing of the M1 final drive) and the repair: powder fed through a
   nozzle onto the worn part, fused by a laser, then specimen testing and final machining.
2. S1's only photo shows a depot operator at an enclosed laser DED cell with a cast housing under the nozzle; it is
   taken to be the saddle. Read off it, as ratios of the boss diameter: bore 0.84, boss height 0.33, body 1.5 wide
   at its foot closing to 1.15, body height 0.54, a lug with a cross hole 0.1 across high on the sloping side, a
   vertical slot through the boss wall. The scale comes from the nozzle body (assumed about 50 mm): a 200 mm boss.
3. The repair: the boss bore is machined back 2 mm, rebuilt by laser deposition and machined to size. The deposit
   is a separate ring unioned into the solid (the inner 2 mm of the bore).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `boss_od` | 200 mm | S1 photo: the boss is about 4.1 nozzle-body widths across, with the nozzle body assumed about 50 mm (a typical coaxial powder nozzle); the operator's hand, nearer the camera, gives at least 125 mm — sets the scale | +-30 % |
| `bore_d` | 168 mm | S1, the bore leaves a wall about 0.08 of the boss diameter at the rim | +-15 % |
| `boss_h` | 66 mm | S1, boss height above its ledge about 0.33 of its diameter | +-20 % |
| `ledge` | 6 mm | S1, a narrow ledge ring at the boss's foot (width est.) | +-50 % |
| `ledge_h` | 8 mm | est.: ledge height | +-50 % |
| `body_w_bot` | 300 mm | S1, the body below spans about 1.5 boss diameters at its foot | +-20 % |
| `body_w_top` | 230 mm | S1, the body's sloping sides close to about 1.15 boss diameters at the top | +-20 % |
| `body_d` | 200 mm | est.: body depth front to back (the side faces are hidden behind the operator's arm) | +-30 % |
| `body_h` | 108 mm | S1, the body is about 0.54 of the boss diameter tall | +-25 % |
| `lower_bore` | 140 mm | est.: a stepped, smaller bore through the body (bearing shoulder) | +-25 % |
| `lug_hole` | 20 mm | S1, the lug's cross hole is about 0.1 of the boss diameter | +-30 % |
| `slot_w` | 17 mm | S1, a vertical slot through the boss wall from the rim to the ledge, about 0.085 of the boss diameter wide | +-30 % |
| `deposit_t` | 2 mm | est.: worn bore surface machined back and rebuilt by laser deposition, then machined to size (a typical build-up of 1-3 mm); S1's nozzle is aimed at the bore | +-1 mm |

## What the evidence pins down

- the part is the saddle, a mechanical housing of the M1 Abrams final drive, and in 2019 the only part approved for laser additive remanufacturing at ANAD (S1)
- the process: powder fed through a nozzle and fused by a laser onto the worn part, then specimen testing and final machining (S1)

## Still guessed

- absolute size (scaled from the nozzle)
- which surfaces are rebuilt
- housing and powder alloys
- how the saddle sits in the final drive
- **Plausible, not from evidence:** the identification of S1's photographed housing as the saddle
- **Plausible, not from evidence:** the back and side faces, the stepped lower bore and the second lug (hidden in S1)
- **Plausible, not from evidence:** the rebuilt region as a layer on the boss bore (S1's nozzle is aimed at it)
- **Plausible, not from evidence:** every absolute dimension

## Model and FT-1

- Bounding box 300.0 × 212.0 × 182.0 mm, volume 4372.0 cm³ (34320.0 g in Carbon steel by handbook density; 11673.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0824x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0604 (up axis z, height 182.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0824 (up axis z, height 182.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.065 (up axis y, height 212.0 mm)
- Fine features: smallest wall 0.165 mm at 0.0824 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the boss wall with the rebuilt bore layer: a 108 x 47 x 11 mm slice across the rim, full size on T3

## Printing it on FT-1

At about 300 x 200 x 180 mm the saddle is far beyond FT-1's beds (best whole-part scale about 0.07x). The useful
full-size piece is a slice through the boss wall: the deposited layer, the wall and the bond line, 11 mm thick, on
the T3 plate. A DED repair is a bead build-up, so an LPBF slice tests the geometry only; the real test of this repair is
a deposit-on-substrate coupon.
