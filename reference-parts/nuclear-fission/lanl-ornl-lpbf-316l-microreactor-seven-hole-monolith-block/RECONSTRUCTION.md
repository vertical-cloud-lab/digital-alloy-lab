# Microreactor hex-block test article (LPBF 316L, seven holes, UAM-embedded sensors): reconstruction

Electrically heated stand-in for a section of a heat-pipe microreactor's monolithic core block: one central Na heat pipe, six cartridge heaters that simulate fuel, and embedded fiber-optic and thermocouple sensors [S1]

Catalog row `lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M400-4) + UAM sensor embedding, material 316L. **Fidelity C**: The 280 mm length, the ~18 mm heater radius and the 12.7 mm heater diameter are stated in the text (S1). The across-flats size and the two hole diameters are not: they are scaled from the transverse schematic (S1 Fig. 4) against the stated 18 mm radius. The schematic looks drawn to scale, since its heaters scale to 13.0 mm against the stated 12.7 mm, but it is still a figure, so the grade is C. The sensor channels are rough estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block.step`](lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block.step), [`lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block.stl`](lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Performance of Microreactor Test Article with Embedded Sensors during Testing in the Single Primary Heat Extraction and Removal Emulator (ORNL/TM-2022/2619, milestone M3AT-22OR0804011)](https://doi.org/10.2172/1886457) (Oak Ridge National Laboratory with Idaho National Laboratory, DOE-NE Microreactor Program, 2022-09) | US-gov public domain | Sec. 2.2 hex block design (seven through holes, heaters ~18 mm from center, LPBF 316L on an EOS M400-4 at LANL, UAM sensor embedding); Fig. 2 machined sensor channels, SS304 foils, end view of the seven holes (photo); Fig. 3 photo and axial schematic (280 mm long, embedded region 25 mm from each end, sensor positions); Fig. 4 transverse cross-section schematic (hex, holes, sensor channels); Sec. 2.3 SPHERE setup and 24 h temperature profile; Sec. 3 strain, temperature and heat-pipe efficiency results; Sec. 3.2 heater diameter (6.35 mm = half the heater diameter), 279 mm block height, ~3 mm from embedded TC to the outer surface |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The report (S1) states the 280 mm length, that the seven holes are one central heat-pipe hole and six heater holes ~18 mm from the center, and the 12.7 mm heater diameter. Its transverse schematic (Fig. 4, rendered at 300 dpi) was measured in pixels: the heater circles sit on a 196 px radius, which is the stated 18 mm, so 0.092 mm/px. At that scale the drawn heaters are 13.0 mm (12.7 mm stated), which shows the schematic is close to scale. The hexagon is 622 px flat to flat (57 mm) and 716 px corner to corner (65.7 mm, a regular hexagon of 56.9 mm across flats). The heater holes, to the outer edge of the BN paste ring, are 14.7 mm and the heat-pipe ring is 16.5 mm. The model is a regular hexagonal prism with the seven through holes, flats at +-Y as in Fig. 4, and the heaters behind the flats. Two vacant floating-fiber channels run under the foil cover on the +Y sensor face, from the bottom end of the embedded region out through the top end. The embedded TC and fiber grooves are filled by the sensors and SS304 foils, so they are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `block_length` | 280 mm | S1 Fig. 3 caption (stated; 279 mm in Sec. 3.2) — block length | +-1 |
| `heater_hole_radius_from_center` | 18 mm | S1 Sec. 2.2 (stated '~18 mm from the center') — heater hole radius from center | +-0.5 |
| `cartridge_heater_diameter` | 12.7 mm | S1 Sec. 3.2 (stated: 6.35 mm is half the heater diameter) — cartridge heater diameter | +-0.1 |
| `across_flats` | 57 mm | S1 Fig. 4 scaled from the stated 18 mm heater radius (622 px flat-to-flat vs 196 px radius at 300 dpi; across corners 716 px = 65.7 mm) — across flats | +-2 |
| `heater_hole_diameter` | 14.7 mm | S1 Fig. 4 scaled (outer edge of the BN paste ring, 160 px at 300 dpi) — heater hole diameter | +-0.8 |
| `heat_pipe_hole_diameter` | 16.5 mm | S1 Fig. 4 scaled (heat-pipe ring outer edge, 180 px at 300 dpi) — heat pipe hole diameter | +-1 |
| `embedded_region_offset_from_each_end` | 25 mm | S1 Fig. 3 caption (stated) — embedded region offset from each end | +-1 |
| `floating_fiber_channel_width` | 1.6 mm | est.: S1 Fig. 4 inset, scaled roughly against the top heater arc (inset scale uncertain) — floating fiber channel width | +-0.5 |
| `floating_fiber_channel_depth` | 1.6 mm | est.: S1 Fig. 4 inset (U-shaped channel about as deep as wide) — floating fiber channel depth | +-0.8 |
| `floating_fiber_channel_offset_from_face_` | 6 mm | est.: S1 Fig. 4 inset (channels either side of the embedded TCs, inside the embedded fibers) — floating fiber channel offset from face center | +-2 |
| `uam_foil_cover_over_the_channels` | 1 mm | est.: 'multiple foils' welded over the sensors (S1 Sec. 2.2); foil count and thickness not stated — UAM foil cover over the channels | +-0.5 |

## What the evidence pins down

- 280 mm long hexagonal block (S1 Fig. 3)
- seven through holes: central heat pipe plus six heaters on an ~18 mm radius (S1 Sec. 2.2)
- 12.7 mm cartridge heaters (S1 Sec. 3.2)
- heaters sit behind the flats, sensor face on one flat (S1 Fig. 4)
- embedded-sensor region from 25 mm below the top end to 25 mm above the bottom end (S1 Fig. 3)

## Still guessed

- across flats (~57 mm, scaled, +-2 mm)
- heater and heat-pipe hole diameters (scaled, +-1 mm)
- sensor channel sizes, depth and positions; the filled TC and fiber grooves under the foils are not modeled
- any end chamfers, fixturing features or other details not shown
- **Plausible, not from evidence:** two vacant floating-fiber channels, 1.6 x 1.6 mm, 6 mm either side of the sensor-face center under a 1 mm foil cover, open at the top end (channels are shown in S1 Fig. 2a and Fig. 4; sizes and depth estimated)

## Model and FT-1

- Bounding box 65.8 × 57.0 × 280.0 mm, volume 441.5 cm³ (3510.2 g in 316L by handbook density; 1178.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.193x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.193 (up axis y, height 57.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.125 (up axis x, height 65.82 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0728 (up axis x, height 65.82 mm)
- Fine features: smallest wall 0.193 mm at 0.193 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.309 mm at 0.193 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice of the hex block (57 mm across flats with all seven holes) does not fit T3 (51 mm deep); a 0.8x slice fits T3, or print a full-size 40 mm x 11 mm wedge with the heat-pipe hole, two heater holes and the sensor face

## Printing it on FT-1

The 280 mm block does not fit FT-1 whole. The useful coupon is a slice across the block: the hexagon is 57 mm across flats and 65.7 mm across corners, so a full-size slice is 10 mm too deep for the T3 plate (47 mm usable). Print the slice at 0.8x (45.6 mm across flats, 11 mm tall, axis vertical) on T3, or print a full-size 11 mm tall wedge containing the central hole, two heater holes and the sensor face with its channels. The 2.4 mm ligament between the heater and heat-pipe holes and the 1.6 mm channels are well above FT-1's resolution. Axis-vertical holes print round without supports.
