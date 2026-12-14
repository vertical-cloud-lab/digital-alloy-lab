# NASA MSFC 1.2K lbf LOX/GH2 workhorse slip-jacket chamber liner (LPBF GRCop-84; PG034, PH034, PH171): reconstruction

Water-cooled LOX/GH2 workhorse liner for MSFC Test Stand 115: it slides into a stainless slip jacket that carries the load, with O-ring seals at both ends and a retaining ring aft, behind a 32-element shear-coax injector, and serves as the bed for C-C nozzle extensions and channel-wall nozzles. PG034 (GRCop-84, MSFC M2) ran 25 starts and 2,365 s; PH034 (GRCop-84, ASRC Federal) 19 starts and 1,805 s; PH171 (C-18150, Moog) 10 starts and 1,443 s (S1).

Catalog row `nasa-grcop84-1-2k-workhorse-liners` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity C**: the bore is stated (Dc 2.25 in, S1 Table 1); the rest of the gas-side contour and the wall are read off NASA's section drawing (S2 Fig. 27) scaled from that bore, and the channel count and slot size off a photo of a printed liner (S4 Fig. 21); hot wall and channel taper are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grcop84-1-2k-workhorse-liners.step`](nasa-grcop84-1-2k-workhorse-liners.step), [`nasa-grcop84-1-2k-workhorse-liners.stl`](nasa-grcop84-1-2k-workhorse-liners.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1: PC020B,C (1.2K) injector, Dc 2.25 in, 720 psia; Table 2 hot-fire record; Figs. 19-21 |
| S2 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | Fig. 27 section drawing of the 1.2K chamber with slip jacket (proportions); design pressures; Fig. 23 |
| S4 | [GRCop-42 Development and Hot-fire Testing Using Additive Manufacturing Powder Bed Fusion for Channel-Cooled Combustion Chambers (AIAA-2019-4228)](https://ntrs.nasa.gov/citations/20190030433) (NASA MSFC / GRC, 2019) | US-gov public domain | Fig. 20 (same drawing as S2 Fig. 27); Fig. 21 photo of printed liners on the plate (channel count, slot size) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20190030433-fig20-slip-jacket.png`](ref-ntrs-20190030433-fig20-slip-jacket.png): S4 Fig. 20 (same as S2 Fig. 27): section of the slip-jacket chamber with the AM liner (S4; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The bore is the 2.25 in chamber diameter of the PC020B,C 1.2K injector in S1 Table 1 (the liner replaced the
   heritage chamber behind this injector).
2. NASA's section drawing (S2 Fig. 27, reprinted as S4 Fig. 20) was traced column by column (951 px wide); the
   barrel bore is 149 px, so 1 px = 0.384 mm. Throat 81 px, exit 166 px, wall 20 px, forward face to start of
   convergence 344 px, face to throat 428 px, overall 526 px.
3. A cylinder-cone-throat contour (30 deg convergence, R1 = 20 mm, Rao throat radii, 26 deg divergence) was fitted
   to those stations; the face-to-throat length comes out within 1 % of the drawing.
4. Channels: 48 (counted on S4 Fig. 21, 26 exits on the visible half of the aft face), 1.46 x 2.5 mm at the aft
   face, constant angular width, open through both end faces.
5. Checks: the throat gives about 1,220 lbf at 720 psia and about 2,100 lbf at 1,224 psig with Cf 1.45, matching
   the 1.2K and 2K labels NASA uses for the same liner design.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `Dc` | 57.15 mm | S1 Table 1, PC020B,C (1.2K) injector: Dc 2.25 in (stated); the AM liner replaced the heritage chamber on this injector | +-0.01 in |
| `Dt` | 31.07 mm | drawing: throat 81 px vs bore 149 px (S2 Fig. 27), scaled from Dc — check: 1,223 lbf at the 720 psia stated for PC020 with Cf 1.45, 2,110 lbf at 1,224 psig | +-3 % |
| `L_cyl` | 131.9 mm | drawing: forward face to start of convergence 344 px | +-2 % |
| `conv_half_angle` | 30 deg | drawing: steepest convergence 27-31 deg | +-3 deg |
| `R1` | 20 mm | fit to the drawing's face-to-throat length (428 px = 164 mm) | +-5 |
| `R2_over_Rt` | 1.5 - | est.: Rao convention, matches the drawing's rounded throat |  |
| `Rd_over_Rt` | 0.382 - | est.: Rao convention |  |
| `div_half_angle` | 26 deg | fit to the drawing: throat to exit 92 px (35 mm) for an exit radius of 83 px | +-3 deg |
| `De` | 63.7 mm | drawing: exit radius 83 px (area ratio 4.2) | +-3 % |
| `wall` | 7.67 mm | drawing: liner wall 20 px in the barrel, about the same through the throat | +-10 % |
| `aft_flange_od` | 82.5 mm | drawing: aft lip radius 107.5 px | +-3 % |
| `aft_flange_len` | 8.1 mm | drawing: aft lip 21 px long | +-20 % |
| `chan_count` | 48 count | S4 Fig. 21 photo of a printed liner: 26 channel exits counted on the visible half of the aft face, about 7.4 deg apart | +-2 |
| `chan_w_exit` | 1.46 mm | S4 Fig. 21: slot width 0.046 x the slot-ring radius | +-0.3 |
| `chan_h` | 2.5 mm | S4 Fig. 21: slot radial height, corrected for the view angle | +-0.5 |
| `hot_wall` | 0.8 mm | est.: plausible LPBF GRCop hot wall (S2: 'a constant hot wall thickness was maintained') | +-0.2 |

## What the evidence pins down

- bore 57.2 mm, throat 31.1 mm, contraction ratio 3.38, exit area ratio 4.2; face to throat 166 mm, overall 201 mm, liner OD 72.5 mm
- thrust check: 720 psia x At x Cf 1.45 = 1227 lbf (1.2K class); at 1,224 psig it is 2111 lbf (the GRCop-42 '2K' liners)
- L* = 20.4 in
- 48 channels open at both ends (inlet and outlet for each channel, S1)
- the one-piece liner fits the 250 mm M2 build box (S2)

## Still guessed

- hot wall thickness and channel heights along the length
- O-ring grooves and the injector seat at the forward end (not drawn)
- **Plausible, not from evidence:** 0.8 mm hot wall
- **Plausible, not from evidence:** channels drawn with a constant angular width (1.46 mm at the aft face, about 0.76 mm at the throat); S2 says the real channels change cross section between barrel, throat and nozzle with smooth transitions

## Model and FT-1

- Bounding box 82.4 × 82.5 × 200.9 mm, volume 279.1 cm³ (2459.3 g in GRCop-84 by handbook density; 745.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.166x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.133 (up axis x, height 82.45 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.166 (up axis y, height 82.47 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0966 (up axis y, height 82.47 mm)
- Fine features: smallest wall 0.133 mm at 0.166 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.76 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.126 mm at 0.166 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the aft 11 mm of the liner (exit lip with 48 channel slots, about 83 mm across) on the T3 plate, or a 25 mm-long throat sector

## Printing it on FT-1

The liner is 83 mm across and 199 mm long: too big for FT-1 whole (best whole-part scale about 0.17, lying on its side on the D40 plate).
- **Aft end ring, full size:** the last 11 mm of the liner (83 mm lip, 48 slots of 1.46 x 2.5 mm) fits the T3
  plate (107 x 47 mm usable) only as a 47 mm-wide chord segment; a 90 deg quadrant (12 slots) fits comfortably.
- **Throat sector, full size:** a 60 deg sector of the throat, 11 mm tall, has the narrowest channels
  (about 0.8 mm), right at FT-1's powder-clearing limit (0.8 mm est.).
GRCop-84 is not an FT-1 alloy yet; 316L or AlSi10Mg stand in for geometry checks.
