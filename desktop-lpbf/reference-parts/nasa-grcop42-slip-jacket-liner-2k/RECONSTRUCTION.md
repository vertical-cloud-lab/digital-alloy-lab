# NASA MSFC GRCop-42 LPBF slip-jacket chamber liner, 2K lbf class (liners 1 and 2), in its slip jacket: reconstruction

Cycle-test liner for MSFC Test Stand 115: a one-piece LPBF GRCop-42 liner with 48 integral coolant channels that slides into a stainless slip jacket carrying the pressure load (O-ring seals, retaining ring), water-cooled, behind a coaxial LOX/GH2 injector. Liner 1 ran 168 starts and 7,400 s up to 1,224 psig and MR 6.99; liner 2 ran 20 starts and 630 s up to MR 8.01, with no blanching (S1).

Catalog row `nasa-grcop42-slip-jacket-liner-2k` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-42. **Fidelity C**: the bore is stated (Dc 2.25 in, S5 Table 1) and the liner and jacket are read off NASA's section drawing (S1 Fig. 20) scaled from it; channel count and slot size from a photo of the printed liners (S1 Fig. 21); hot wall and channel taper are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-grcop42-slip-jacket-liner-2k.step`](nasa-grcop42-slip-jacket-liner-2k.step), [`nasa-grcop42-slip-jacket-liner-2k.stl`](nasa-grcop42-slip-jacket-liner-2k.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [GRCop-42 Development and Hot-fire Testing Using Additive Manufacturing Powder Bed Fusion for Channel-Cooled Combustion Chambers (AIAA-2019-4228)](https://ntrs.nasa.gov/citations/20190030433) (NASA MSFC / GRC, 2019) | US-gov public domain | Fig. 20 section drawing of the slip-jacket chamber; Fig. 21 printed liners (channel count, slot size); Table 4 and test text (1,224 psig, MR 8.01, 188 starts, 8,030 s) |
| S5 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 1: PC020B,C (1.2K) injector, Dc 2.25 in (bore of the slip-jacket liner) |
| S6 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers for Liquid Rocket Engine Applications (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | Fig. 27: the same section drawing labeled '1.2K SLM printed regen chamber with slip jacket'; Fig. 28 chamber on TS115 |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20190030433-fig21-printed-liner.jpg`](ref-ntrs-20190030433-fig21-printed-liner.jpg): S1 Fig. 21 (right): a printed GRCop-42 liner on the build plate, aft end down, with the channel exits (S1; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The bore is the 2.25 in chamber diameter of the 1.2K injector in S5 Table 1. S1 says the injector and slip-jacket
   configuration were used in earlier test programs, and S1 Fig. 20 is the same drawing as S6 Fig. 27 (the 1.2K
   GRCop-84 slip-jacket chamber), so the liner geometry is shared.
2. S1 Fig. 20 (951 px wide) was traced column by column: bore 149 px, so 1 px = 0.384 mm. Liner: throat 81 px,
   exit 166 px, wall 20 px, face to convergence 344 px, face to throat 428 px. Jacket: barrel radius 141.5 px,
   aft flange radius 237 px starting 506 px aft of the liner face.
3. The contour is a cylinder-cone-throat fit (30 deg in, Rao throat radii, 26 deg out) to those stations.
4. Channels: 48 counted on S1 Fig. 21, 1.46 x 2.5 mm at the aft face, constant angular width, open at both ends.
5. Throat check: about 2,100 lbf at 1,224 psig (Cf 1.45), the '2K-lbf class' of S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `Dc` | 57.15 mm | S5 Table 1, PC020B,C (1.2K) injector: Dc 2.25 in (stated); the AM liner replaced the heritage chamber on this injector | +-0.01 in |
| `Dt` | 31.07 mm | drawing: throat 81 px vs bore 149 px (S6 Fig. 27), scaled from Dc — check: 1,223 lbf at the 720 psia stated for PC020 with Cf 1.45, 2,110 lbf at 1,224 psig | +-3 % |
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
| `chan_count` | 48 count | S1 Fig. 21 photo of a printed liner: 26 channel exits counted on the visible half of the aft face, about 7.4 deg apart | +-2 |
| `chan_w_exit` | 1.46 mm | S1 Fig. 21: slot width 0.046 x the slot-ring radius | +-0.3 |
| `chan_h` | 2.5 mm | S1 Fig. 21: slot radial height, corrected for the view angle | +-0.5 |
| `hot_wall` | 0.8 mm | est.: plausible LPBF GRCop hot wall (S6: 'a constant hot wall thickness was maintained') | +-0.2 |
| `jacket_od` | 108.5 mm | S1 Fig. 20: jacket barrel radius 141.5 px | +-3 % |
| `jacket_fwd_z` | 10.4 mm | S1 Fig. 20: jacket starts 27 px aft of the liner's forward face | +-30 % |
| `jacket_flange_od` | 181.8 mm | S1 Fig. 20: aft flange radius 237 px | +-3 % |
| `jacket_flange_z` | 194.1 mm | S1 Fig. 20: aft flange starts 506 px aft of the liner's forward face | +-3 % |
| `jacket_flange_bolts` | 12 count | est.: S6 Fig. 28 photo of the aft flange on TS115 | +-4 |
| `jacket_bolt_hole` | 9 mm | est. | +-2 |
| `fit_clearance` | 0.15 mm | est.: slip fit between liner and jacket |  |

## What the evidence pins down

- bore 57.2 mm, throat 31.1 mm (contraction ratio 3.38), exit area ratio 4.2, liner 201 mm long and 72.5 mm OD
- thrust check: at 1,224 psig the throat gives 2111 lbf with Cf 1.45 (S1: '>2K-lbf'); the same design is NASA's 1.2K liner at 720 psia
- S1 Fig. 20 and S6 Fig. 27 are the same drawing: these GRCop-42 liners share the GRCop-84 1.2K slip-jacket liner design (catalog row nasa-grcop84-1-2k-workhorse-liners)
- 48 channels open at both end faces (S1 Fig. 21)

## Still guessed

- hot wall and channel heights along the length
- jacket internal manifolds and ports
- **Plausible, not from evidence:** 0.8 mm hot wall
- **Plausible, not from evidence:** channels with a constant angular width (1.46 mm at the aft face, about 0.76 mm at the throat)
- **Plausible, not from evidence:** jacket bolt pattern; the jacket's coolant ports, O-ring grooves and the retaining ring are not drawn

## Model and FT-1

- Bounding box 181.9 × 182.0 × 204.1 mm, volume 1480.9 cm³ (13032.3 g in GRCop-42 by handbook density; 3954.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0826x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0605 (up axis x, height 181.69 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0826 (up axis x, height 181.69 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0826 (up axis x, height 181.69 mm)
- Fine features: smallest wall 0.0661 mm at 0.0826 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.76 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.0628 mm at 0.0826 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 90 deg quadrant of the liner's aft 11 mm (12 channel slots) on the T3 plate

## Printing it on FT-1

The liner (83 mm x 201 mm) and jacket (182 mm flange) are far beyond FT-1 whole. Print the liner only:
- **Aft quadrant, full size:** the last 11 mm of the liner, a 90 deg quadrant with 12 slots of 1.46 x 2.5 mm.
- **Throat sector, full size:** a 60 deg sector of the throat, 11 mm tall, with the narrowest channels (about 0.8 mm).
GRCop-42 is not an FT-1 alloy yet; 316L or AlSi10Mg stand in for geometry checks.

## Notes

The model is a compound of the liner and the slip jacket (stainless steel in the real assembly); part.yaml's mass uses the GRCop-42 density for both. The jacket is context only.
