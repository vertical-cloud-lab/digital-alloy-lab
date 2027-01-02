# DTT high-field-side plasma position reflectometry: bistatic hog-horn antenna block (DMLS maraging steel prototype): reconstruction

Transmit and receive antennas behind DTT's inboard first wall that measure the plasma edge position by microwave reflectometry for real-time position control.

Catalog row `dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna` in [`../catalog.md`](../catalog.md). Process LPBF, material Maraging 300. **Fidelity B**: S1 fig. 1 is a dimensioned drawing of both horns (WR42 feed, 47.18 mm flare at 12.21 and 11.6 degrees full angle, 23.25 mm mirror section, 18.61 mm mouths, 0.5 mm septum, 19.11 mm pitch) and gives the 40.23 mm block width; the block's height is scaled from that drawing, and its depth, the front face position and the printed adapter are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna.step` and `dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design and performance analysis of a High Field Side antenna for Plasma Position Reflectometry control on DTT (Fusion Engineering and Design 201 (2024) 114275)](https://doi.org/10.1016/j.fusengdes.2024.114275) (IPFN-IST Lisbon with Consorzio RFX, ENEA, proMetheus (IPVC), Universite de Lorraine and IPP, 2024) | CC BY-NC-ND 4.0; open copy read at the CNR institutional repository (iris.cnr.it) | fig. 1: dimensioned drawing of the monostatic and bistatic hog-horn antennas and the 40.23 mm antenna block; text: 41.5 x 51 mm space between the HFS tiles and the vessel, block in place of a segment of the central first-wall cooling pipe; fig. 6: CAD and photo of the DMLS maraging-steel prototype (TruPrint 1000, layers under 20 um, Ra about 7.2 um) and the 18-110 GHz bench test |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 40.23 mm wide block; each horn is a loft from the 10.7 x 4.3 mm WR42 bore to its size 70.43 mm lower (25.77 x 18.61 mm, from the two flare angles), cut by the 45-degree mirror plane that starts at the back wall of the flare's end; the front face sits 10.40 mm in front of the horn axis, so the cavity opens through it over the mirror section. The feeds run out through the top; one carries a printed neck and WR42 flange, as in the photo.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wg_a` | 10.7 mm | S1 fig. 1: WR42 feed, broad wall 10.7 mm (side view) | +-0 (drawing) |
| `wg_b` | 4.3 mm | S1 fig. 1: WR42 feed, narrow wall 4.3 mm (front view) | +-0 (drawing) |
| `flare_len` | 47.18 mm | S1 fig. 1: flare length 47.18 mm | +-0 (drawing) |
| `mirror_len` | 23.25 mm | S1 fig. 1: mirror section 23.25 mm tall, mirror at 45 degrees | +-0 (drawing) |
| `ang_side` | 12.21 deg | S1 fig. 1: 12.21 degree full flare angle in the side view (broad-wall plane) | +-0 (drawing) |
| `ang_front` | 11.6 deg | S1 fig. 1: 11.6 degree full flare angle in the front view (narrow-wall plane) | +-0 (drawing) |
| `pitch` | 19.11 mm | S1 fig. 1: 19.11 mm between the two horn axes (14.81 mm between the feeds' inner walls) | +-0 (drawing) |
| `block_w` | 40.23 mm | S1 fig. 1: antenna block 40.23 mm wide (two 18.61 mm mouths and a 0.5 mm septum) | +-0 (drawing) |
| `top_above_flare` | 23.8 mm | scaled from S1 fig. 1 (front view): the block outline's top edge above the flare start, against the 47.18 and 23.25 mm dimensions (about 3.2 px/mm) | +-2 |
| `below_mirror` | 5.5 mm | scaled from S1 fig. 1 (front view): the block outline's bottom edge below the horns' lowest point | +-2 |
| `back_wall` | 4 mm | est.: wall behind the horns; the block must fit the 51 mm deep space (S1) | +-2 |
| `boss_w` | 16 mm | est.: printed waveguide adapter neck on one feed, from S1 fig. 6's photo | +-4 |
| `boss_h` | 14 mm | est.: adapter neck height, from S1 fig. 6's photo | +-4 |
| `flange` | 20 mm | est.: square flange, within the block's width as in S1 fig. 6's photo (a standard WR42 UG-595/U flange is 22.2 mm) | +-3 |
| `flange_t` | 4 mm | est.: flange thickness | +-1 |

## What the evidence pins down

- two pyramidal horns fed by WR42 (10.7 x 4.3 mm), 19.11 mm apart (S1 fig. 1)
- a 47.18 mm flare at 12.21 degrees (broad-wall plane) and 11.6 degrees (narrow-wall plane) full angle, then a 23.25 mm section ending in a flat 45-degree mirror (S1 fig. 1)
- 18.61 mm mouths with a 0.5 mm septum, in a 40.23 mm wide block (S1 fig. 1)
- a 41.5 x 51 mm space between the inboard tiles and the vessel (S1)

## Still guessed

- the block's depth and the exact front-face plane
- the block's height (scaled from the drawing's outline, about 100 mm)
- the adapter's size and the flange holes (not modeled)
- how the block is fixed in the first-wall module (not shown)
- **Plausible, not from evidence:** the block's depth (a 4 mm wall behind the horns)
- **Plausible, not from evidence:** the front face in the plane of the horns' front walls at the mirror start, so each mouth opens over the mirror section (20.8 mm tall)
- **Plausible, not from evidence:** the adapter neck and flange (sizes from the photo, WR42 standard flange)

## Model and FT-1

- Bounding box 24.8 × 40.2 × 117.7 mm, volume 80.8 cm³ (646.0 g in Maraging 300 by handbook density; 215.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.444x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.444 (up axis x, height 24.79 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.298 (up axis y, height 40.23 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.173 (up axis y, height 40.23 mm)
- Fine features: smallest wall 0.222 mm at 0.444 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the front 11 mm slab (100 x 40 x 11 mm) laid face-down: both mouths and the 0.5 mm septum

## Printing it on FT-1

About 100 x 40 x 25 mm (with the adapter, 118 mm tall), so it does not fit FT-1 whole. The front 11 mm of the block, laid face-down on T3, holds both mouths, the 0.5 mm septum (near FT-1's limit) and the lower part of both 45-degree mirrors, with the flares opened as channels on the cut face. The original is maraging steel; FT-1 would print it in 316L or AlSi10Mg, and the horns' surface finish (Ra 7.2 um as printed in S1) is what matters at 110 GHz.
