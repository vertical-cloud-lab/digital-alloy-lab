# GE90-94B T25 sensor housing (four-lobe flange, connector boss, racetrack body, blade, shield and tip duct): reconstruction

Houses the T25 sensor (compressor inlet temperature and pressure) at the inlet to the GE90-94B's high-pressure compressor and shields its electronics from icing and the airflow. It bolts to the engine case through a four-hole flange; the sensing strut reaches into the core flow and two connectors on the outer boss feed the engine control. In 2015 it was the first 3D printed part FAA-certified to fly in a GE commercial engine, retrofitted to more than 400 GE90-94B engines (S1).

Catalog row `ge90-94b-t25-sensor-housing` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome. **Fidelity C**: shape and proportions from GE's two published photos of the part (S1 photos A and B), scaled from the flange bolt holes taken as 1/4 in bolt clearance and cross-checked against the electrical connector (a MIL-DTL-38999 size 9 shell would make it 17 % larger): +-25 %. Stated: cobalt-chrome, fist-sized, function and location. Scaled from the photos: hole size and pitch, flange, boss, body, blade and overall length. Estimated: the body and blade thickness, the tip duct and shield details, every internal bore and wall (the inside is not visible).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge90-94b-t25-sensor-housing.step`](ge90-94b-t25-sensor-housing.step), [`ge90-94b-t25-sensor-housing.stl`](ge90-94b-t25-sensor-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The FAA cleared the first 3D printed part to fly in GE jet engines](https://www.ge.com/news/reports/the-faa-cleared-the-first-3d-printed-part-to-fly-2) (GE Reports, 2015-04-14) | copyrighted, cited only (photo copies in the private vendor cache, not committed) | text: fist-sized, cobalt-chrome, houses the T25 sensor at the high-pressure compressor inlet, shields its electronics from icing and airflow. Photo A (tumblr_inline_nmtag9spfU1qzgziy_540.jpg): the whole sensor assembly, 3/4 view, with the four-hole flange, connector boss with two connectors, strut, shield and tip duct. Photo B (header, tumblr_inline_nmtaf2ahkG1qzgziy_540.jpg): front view of the strut and its marking 'SENSOR, T25 / RMTAERO 60678 / 350-719-502-0' |
| S5 | [GE Begins Retrofitting 400 GE90 Jet Engines With First Ever 3D Printed Component, A Sensor Housing](https://3dprint.com/58327/ge90-3d-print-sensor-housing/) (3DPrint.com, 2015) | copyrighted, cited only | function: shields the T25 sensor electronics from icing and airflow (was S2 in the first version of this file) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. GE published two photos of the part (S1): photo A shows the whole sensor assembly in a 3/4 view, photo B the strut
   face-on with the part marking. Topology and proportions come from these (copies in the private cache, not
   committed).
2. Scale: in photo A the four flange holes are 20.5 px across on a 146 px square pattern, and the larger connector's
   thread is 42 px across. A 1/4 in bolt clearance hole (6.6 mm) gives 0.32 mm/px; a 38999 size 9 connector would give
   0.38 mm/px. The mean, 0.35 mm/px (+-25 %), is used.
3. The flange plane is seen about 62 deg off its normal (the hole pattern's other side shows 68 of 146 px), so axial
   lengths in photo A are divided by cos 28 deg: flange center to tip 300 px, about 119 mm.
4. Photo B fixes the body height (0.47 of its width) and the blade width (0.73 of the body width); the body width
   (113 px in photo A) sets both.
5. Not visible and estimated: body and blade thickness, internal bores, wall thickness, the shield's curvature and the
   tip duct's form.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hole_dia` | 7.175 mm | S1 photo A, 20.5 px; scale from the assumed 1/4 in bolt clearance and the connector — sets the scale with the connector: 0.35 mm/px | +-25 % |
| `hole_pitch` | 51.1 mm | S1 photo A, 146 px between holes on the in-plane side; pattern taken as square | +-25 % |
| `lobe_r` | 7.5 mm | S1 photo A, each lobe about twice the hole diameter across | +-2 mm |
| `flange_core` | 50 mm | S1 photo A, the scallops between lobes reach about 8 mm inside the lobe tips (core about 50 mm) | +-25 % |
| `flange_t` | 6 mm | S1 photo A, flange edge about 17 px | +-2 mm |
| `boss_dia` | 26.95 mm | S1 photo A, round connector boss 77 px across | +-25 % |
| `boss_h` | 16 mm | S1 photo A, boss height above the flange (est. from the shading) | +-5 mm |
| `conn_bore` | 11 mm | est.: seat for the 42 px (about 14.7 mm) connector; the connector itself is not part of the housing | +-3 mm |
| `conn2_dia` | 15.05 mm | S1 photo A, side boss for the second connector, 43 px | +-25 % |
| `conn2_ang` | 50 deg | S1 photo A, second connector axis about 50 deg off the housing axis | +-10 deg |
| `body_w` | 39.55 mm | S1 photo A, racetrack body 113 px long behind the flange | +-25 % |
| `body_t` | 22 mm | est.: racetrack body thickness about half its length (photo A shading) | +-5 mm |
| `body_len` | 18.5885 mm | S1 photo B, body 0.47 of its width (230 of 490 px), times body_w | +-25 % |
| `blade_w` | 28.8715 mm | S1 photo B, blade 0.73 of the body width (360 of 490 px) | +-25 % |
| `blade_t` | 12 mm | est.: blade thickness (edge-on face not measurable) | +-4 mm |
| `overall_flow_len` | 119.35 mm | S1 photo A, flange center to tip 300 px, divided by cos 28 deg | +-25 % |
| `tip_len` | 52 mm | S1 photo A, shield and tip duct about 150 px along the axis (foreshortened) | +-30 % |
| `duct_w` | 24 mm | S1 photo A, rectangular tip duct (est. from 70 px, foreshortened) | +-30 % |
| `duct_h` | 16 mm | S1 photo A, tip duct depth (est.) | +-30 % |
| `wall` | 1.5 mm | est.: thinnest wall of the tip duct and shield | +-0.5 mm |
| `core_bore` | 8 mm | est.: wire and sensor-element bore from the connector boss to the tip | +-3 mm |
| `shield_ang` | 35 deg | S1 photo A, the swept shield crosses the strut at about 35 deg | +-10 deg |

## What the evidence pins down

- the topology: a four-lobe bolted flange with a round connector boss carrying two angled connectors on the outer side, and on the flow side a racetrack body, a flat blade, a swept shield and an open tip duct (S1 photos)
- proportions of flange, boss, body, blade and length (+-10-15 % on the ratios)
- absolute size, about 66 x 66 mm flange and about 140 mm long, to +-25 % (rests on the assumed bolt size)

## Still guessed

- the absolute scale (the bolt and connector sizes are assumed, not stated)
- the internal sensor cavity, anti-icing features and wall thicknesses
- the exact twist of the shield and the tip duct's openings
- **Plausible, not from evidence:** the internal bores (connector seats, the 8 mm wire and element bore to the tip)
- **Plausible, not from evidence:** the tip duct's exact form and the shield's curvature (drawn as a straight 2 mm plate at 35 deg)
- **Plausible, not from evidence:** body and blade thickness

## Model and FT-1

- Bounding box 66.1 × 66.1 × 142.4 mm, volume 61.7 cm³ (None g in cobalt-chrome by handbook density; 164.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.227x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.166 (up axis x, height 66.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.227 (up axis x, height 66.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.145 (up axis y, height 66.09 mm)
- Fine features: smallest wall 0.341 mm at 0.227 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the four-lobe flange with the connector-boss root, an 11 mm slice at full size on the T3 plate (about 66 x 66 mm, too deep for T3's 51 mm: rotate 45 deg or use a 0.7x scale)

## Printing it on FT-1

At about 66 x 66 x 140 mm the housing is far taller than FT-1's 11-15 mm builds. Useful prints: the flange alone (6 mm
thick, four 7.2 mm holes, scalloped lobes) at about 0.7x on the T3 plate, or a full-size 11 mm slice of the racetrack
body and blade root lying flat. The whole part fits only at about 0.1x. In AlSi10Mg it is a shape check only; the real
part is cobalt-chrome.
