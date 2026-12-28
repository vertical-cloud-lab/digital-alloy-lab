# A380 spoiler actuator valve block (Liebherr, titanium LPBF; valve bores and curved tubes, size estimated): reconstruction

Hydraulic valve block of the A380 spoiler actuator (primary flight control): it carries the actuator's control valves and routes hydraulic fluid between them and the cylinder it is mounted under. Liebherr printed it in titanium with TU Chemnitz and Airbus; it performs like the forged block, is 35 % lighter with fewer parts (S1, S5) and flew on an A380 on 30 March 2017.

Catalog row `a380-liebherr-spoiler-actuator-valve-block` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: topology from Liebherr's photos of the printed block alone and on the actuator (S6), confirmed on the whole flight-test actuator by an openly licensed ILA 2018 photo (S8): cylindrical valve bores with capped ends, joined by curved external tubes, with a connector boss and screwed cover pads. No dimension or scale object is published (S8 has none either: only the placard and the actuator); the 140 mm length is estimated from the block's size relative to the actuator cylinder (+-40 %) and every other size is a photo proportion times that estimate. Bores and tube walls are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a380-liebherr-spoiler-actuator-valve-block.step`](a380-liebherr-spoiler-actuator-valve-block.step), [`a380-liebherr-spoiler-actuator-valve-block.stl`](a380-liebherr-spoiler-actuator-valve-block.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [World premiere: first 3D printed primary flight control component flown on an Airbus aircraft](https://3dprint.com/171292/3d-print-hydraulic-aircraft-part/) (Liebherr / 3DPrint.com coverage, 2017-04-14) | copyrighted, cited only | stated facts: titanium powder, laser melted, 35 % lighter than the forged block, fewer parts, flown on an A380 on 30 March 2017 |
| S5 | [World Premier: First Ever 3D Printed Primary Flight Control Component from Liebherr-Aerospace Flown on an Airbus Aircraft (press information)](https://www-assets.liebherr.com/media/bu-media/lhbu-corp/news/corp_news_2017/corp_f_2017_04/corp_13_17/corp_aer_9/liebherr-airbus-first-flight-3d-flight-control-actuator-april2017.pdf) (Liebherr-Aerospace, 2017-04) | copyrighted, cited only | same performance as the titanium-forged block, 35 % lighter, fewer parts; developed with Airbus and Chemnitz University of Technology |
| S6 | [Lift off: 3D Printing for Airbus A380 Systems](https://www.tu-chemnitz.de/tu/pressestelle/aktuell/7973/en) (TU Chemnitz (photos credited to Liebherr-Aerospace), 2017-04-27) | copyrighted, cited only (photo copies in the private vendor cache, not committed) | photo 7973-1: the printed valve block alone (cylindrical valve bores with capped ends, curved external tubes, an electrical connector boss, screwed cover pads); photo 7973-0: the block mounted under the actuator cylinder; proportions and the size estimate |
| S8 | [ILA 2018, Schönefeld (1X7A5261): Spoiler actuator with 3D printed valve block](https://commons.wikimedia.org/wiki/File:ILA_2018,_Sch%C3%B6nefeld_(1X7A5261).jpg) (Matti Blume, via Wikimedia Commons (photo taken on Liebherr-Aerospace's stand, ILA Berlin 2018), 2018-04-25) | CC BY-SA 4.0 (author's own work) | the complete spoiler actuator (rear eye, cylinder, rod-end clevis) with the printed valve block, its curved external tubes, capped valve ends, cover plate and yellow port cap, on a placard 'Spoiler Actuator with 3D Printed Valve Block' and 'Flying on A380 Test Aircraft'; topology check only (no scale object) |

Committed reference images (public domain or openly licensed only):

- [`ref-ila2018-spoiler-actuator.jpg`](ref-ila2018-spoiler-actuator.jpg): the A380 flight-test spoiler actuator with the printed valve block on Liebherr's ILA 2018 stand (960 px copy of the Commons file) (S8; CC BY-SA 4.0 (Matti Blume, Wikimedia Commons))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S6 (TU Chemnitz's release, photos credited to Liebherr-Aerospace) shows the printed block alone and mounted under
   the actuator cylinder. The block is a cluster of cylindrical valve bores with capped ends (two parallel, two
   crossing them), joined by curved external tubes, with a round electrical connector boss and screwed cover pads.
   This replaces the first version's drilled rectangular block.
2. No scale object appears and no size is published. In the actuator photo the block is about 2.3 cylinder diameters
   long; with an assumed 60 mm cylinder that gives 140 mm (+-40 %).
3. Valve, boss and tube diameters are proportions read off the block photo times that length. Three representative
   tube arcs are drawn; bores, depths and walls are estimates.
4. Upgrade pass (2026-12-13): an openly licensed photo of the same flight-test actuator on Liebherr's ILA 2018 stand
   (S8, CC BY-SA 4.0, committed as ref-ila2018-spoiler-actuator.jpg) shows the printed block in place between the
   rear eye and the rod-end clevis, with its curved tubes, capped valve ends, cover plate and yellow port cap. It
   confirms the S6 topology, but it has no scale object (only the placard and the 3D printed stand), and no
   dimension of the actuator is published, so the size stays an estimate and the grade stays D.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 140 mm | S6 photo 7973-0: the block is about 2.3 actuator-cylinder diameters long; cylinder OD est. 60 mm — sets the scale; all other sizes are proportions of S6 photo 7973-1 times this estimate | +-40 % |
| `main_od` | 30 mm | S6 photo 7973-1, main spool-valve cylinder about 0.21 of the block length | +-40 % |
| `main_bore` | 14 mm | est.: no published value; spool bore | +-40 % |
| `aux_od` | 24 mm | S6 photo 7973-1, second parallel valve cylinder about 0.17 of the length | +-40 % |
| `aux_bore` | 10 mm | est.: no published value | +-40 % |
| `cross_od` | 26 mm | S6 photo 7973-1, the two capped cross valves (red caps) about 0.19 of the length | +-40 % |
| `cross_bore` | 12 mm | est.: no published value | +-40 % |
| `conn_od` | 22 mm | S6 photo 7973-1, electrical connector boss (yellow cap) about 0.16 of the length | +-40 % |
| `tube_od` | 10 mm | S6 photo 7973-1, curved external tubes about 0.07 of the length | +-40 % |
| `tube_bore` | 6 mm | est.: no published value; leaves a 2 mm tube wall | +-40 % |
| `tab_t` | 6 mm | est.: no published value; mounting tabs | +-50 % |
| `bolt_dia` | 6.5 mm | est.: no published value; 1/4 in or M6 bolt clearance | +-30 % |

## What the evidence pins down

- the topology: a near-net manifold of cylindrical valve bores (two parallel, two crossing) tied together by curved external tubes, with an electrical connector boss, rather than a drilled block (S6, S8)
- proportions of the valve cylinders to the block (+-15 %)

## Still guessed

- the absolute size (no scale object; 140 mm from the actuator proportion and an assumed 60 mm cylinder)
- bores, wall and tube thickness, port sizes, the exact valve layout and tube count
- Ti-6Al-4V (S1 says titanium powder)
- **Plausible, not from evidence:** the internal bores, their depths and the tube bores (none visible)
- **Plausible, not from evidence:** the routing of the three tubes (S6 shows several; three representative arcs are drawn)
- **Plausible, not from evidence:** the mounting tabs and hole size

## Model and FT-1

- Bounding box 140.0 × 93.0 × 47.6 mm, volume 159.6 cm³ (707.2 g in Ti-6Al-4V by handbook density; 426.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.231x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.231 (up axis z, height 47.57 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.229 (up axis z, height 47.57 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.145 (up axis y, height 93.0 mm)
- Fine features: none flagged
- Full-size section that fits: one valve cylinder with a curved tube root: an 11 mm slice, about 100 x 50 mm, at full size on T3

## Printing it on FT-1

At an estimated 140 x 100 x 45 mm the block is far taller than FT-1's builds; the whole part fits only at about 0.2x,
where the 2 mm tube walls fall below FT-1's limits. A useful full-size print is a slice through one valve cylinder and
the root of a curved tube (about 100 x 50 x 11 mm on T3), which tests the near-net tube walls and the self-supporting
tube arches. Titanium is the real material; AlSi10Mg is a shape check only.
