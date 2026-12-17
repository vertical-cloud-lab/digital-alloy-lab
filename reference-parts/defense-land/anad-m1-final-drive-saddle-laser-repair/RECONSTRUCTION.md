# M1 Abrams final drive saddle, restored by laser powder-fed deposition at Anniston Army Depot: reconstruction

A mechanical housing of the M1 Abrams final drive, the gear reduction between the transmission output and the track sprocket. Worn saddles that 'no longer meet requirements' are rebuilt at Anniston Army Depot by laser powder-fed deposition and machined back to the drawing instead of being scrapped; in 2019 it was the only part approved for this repair at the depot (S1).

Catalog row `anad-m1-final-drive-saddle-laser-repair` in [`../catalog.md`](../catalog.md). Process Laser powder-fed DED repair (build-up of the worn surface), then machined, material Carbon steel. **Fidelity D**: no drawing, dimension or usable photo is public: S1 says only that the saddle is a mechanical housing of the M1 final drive. It is drawn as a split bearing saddle of plausible size (a 200 mm bearing seat with cap-bolt ears and a mounting foot), with a 2 mm laser-deposited layer on the seat. Housing and deposit alloys are not published; cast carbon steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`anad-m1-final-drive-saddle-laser-repair.step`](anad-m1-final-drive-saddle-laser-repair.step), [`anad-m1-final-drive-saddle-laser-repair.stl`](anad-m1-final-drive-saddle-laser-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ANAD using additive remanufacturing to bring parts back to specifications](https://www.army.mil/article/226714) (Anniston Army Depot / AMC (army.mil), 2019-09-05) | US-gov public domain | the process (worn parts tested against the specification; 'tiny layers of metal powder are fed through a nozzle onto the part being rebuilt' and bonded with a laser; specimens to the depot Materials Laboratory; final cuts and measurements in the machine shop) and the part: 'only one part is approved for such a process', the saddle, a mechanical housing that is part of the M1 Abrams final drive. Its one photo (credited U.S. Army, captioned with the headline only) could not be retrieved from the runner |
| S2 | [Variety powers the Final Drive Branch](https://www.army.mil/article/219029/variety_powers_the_final_drive_branch) (Anniston Army Depot (army.mil), 2019) | US-gov public domain | context: ANAD's Final Drive Branch overhauls final drives for the M1 Abrams and other combat vehicles; no description of the saddle |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part (the saddle, a mechanical housing of the M1 final drive) and the repair: powder fed through a
   nozzle onto the worn part, fused by a laser, then specimen testing and final machining. Nothing on its shape.
2. It is drawn as the lower half of a split bearing housing: a 200 mm semicircular bearing seat in a 35 mm wall,
   one cap-bolt ear each side at the split line, gussets down to a four-bolt mounting foot.
3. The repair: the worn seat is machined back 2 mm, rebuilt by laser deposition and machined to the bore. The
   deposit is a separate half-ring unioned into the solid (the inner 2 mm of the seat).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore_d` | 200 mm | est.: a final-drive bearing seat of the 150-250 mm class; no M1 final drive dimension is public | +-30 % |
| `width` | 90 mm | est.: saddle width along the bore, about 0.45 of the bore | +-30 % |
| `wall` | 35 mm | est.: wall under the bearing seat, typical of a cast steel housing at this size | +-40 % |
| `split_h` | 150 mm | est.: split line (the seat's center) above the mounting face | +-30 % |
| `ear_len` | 45 mm | est.: cap-bolt ears beyond the wall, one bolt each side | +-30 % |
| `ear_t` | 45 mm | est.: ear depth below the split line | +-30 % |
| `cap_bolt` | 22 mm | est.: clearance for M20 cap bolts | +-4 mm |
| `foot_t` | 30 mm | est.: mounting foot thickness | +-30 % |
| `foot_bolt` | 18 mm | est.: clearance for M16 mounting bolts | +-4 mm |
| `deposit_t` | 2 mm | est.: worn layer machined off and rebuilt by laser deposition, then machined back to the bore (a typical laser-cladding build-up of 1-3 mm) | +-1 mm |

## What the evidence pins down

- the part is the saddle, a mechanical housing of the M1 Abrams final drive, and in 2019 the only part approved for laser additive remanufacturing at ANAD (S1)
- the process: powder fed through a nozzle and fused by a laser onto the worn part, then specimen testing and final machining (S1)

## Still guessed

- what the saddle looks like and which surface is rebuilt
- its size and mass
- housing and powder alloys
- **Plausible, not from evidence:** the whole shape: a split bearing saddle (semicircular seat, two cap-bolt ears, gussets, a bolted foot)
- **Plausible, not from evidence:** the rebuilt region on the bearing seat (the surface a housing most often wears)
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 360.0 × 140.0 × 150.0 mm, volume 3066.4 cm³ (24071.2 g in Carbon steel by handbook density; 8187.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0965x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0786 (up axis y, height 140.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0965 (up axis z, height 150.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0561 (up axis z, height 150.0 mm)
- Fine features: smallest wall 0.193 mm at 0.0965 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: the bearing seat rim with the rebuilt layer: a 108 x 47 x 11 mm slice across the seat and wall, full size on T3

## Printing it on FT-1

At about 410 x 140 x 150 mm the saddle is far beyond FT-1's beds (best whole-part scale about 0.07x). The useful
full-size piece is a slice through the seat: the deposited layer, the wall and the bond line, 11 mm thick, on the
T3 plate. A DED repair is a bead build-up, so an LPBF slice tests the geometry only; the real test of this repair is
a deposit-on-substrate coupon.
