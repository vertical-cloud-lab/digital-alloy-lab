# NASA MSFC AM C103 green-propulsion thruster and thrust stand-off (1 N class): reconstruction

Reaction chamber and thermal stand-off of a 1 N-class green monopropellant (AF-M315E-type) thruster developed at NASA Marshall: the stand-off holds the hot chamber off the valve and spacecraft through thin legs, and the chamber holds the catalyst bed (S2: printed iridium lattice catalysts). Printed in the niobium alloy C103, they were hot-fire tested and moved AM C103 from TRL 3 to 5 at an order of magnitude lower material cost than machining from bar (S1).

Catalog row `nasa-msfc-c103-green-propulsion-thruster` in [`../catalog.md`](../catalog.md). Process LPBF (GE Concept Laser M2 at Castheon), material C103. **Fidelity D**: both parts' layout and proportions come from S1 Fig. 14 (a photo), but the only scale is an assumed #4 clearance for the stand-off's bolt holes (+-30 %); walls and internals are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-msfc-c103-green-propulsion-thruster.step`](nasa-msfc-c103-green-propulsion-thruster.step), [`nasa-msfc-c103-green-propulsion-thruster.stl`](nasa-msfc-c103-green-propulsion-thruster.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacture of Refractory Alloy C103 for Propulsion Applications (AIAA 2020-3500)](https://ntrs.nasa.gov/citations/20205003679) (NASA MSFC (Mireles, Rodriguez), Castheon Inc. (Gao), ATI Specialty Alloys (Philips), 2020) | NTRS copy GOV_PERMITTED (public use permitted); Fig. 14 committed | Fig. 14 photo of the printed thruster (chamber, nozzle, mounting cup) and stand-off (six-hole base, legs, top boss, feed tube); GE Concept Laser M2 at Castheon (80 um spot); maximum unsupported overhang 40-45 deg; hot-fire tests; TRL 3 to 5 |
| S2 | [Additive Manufacture of Refractory Metal Green Propulsion Thrusters (abstract)](https://ntrs.nasa.gov/citations/20205011825) (NASA MSFC (Mireles, Cavender, Perry, McKinney), 2020) | US government work (cited only) | C103, Mo and W reaction chambers and thrust stand-offs plus iridium ultra-fine lattice catalysts for 1 N green propulsion thrusters |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20205003679-fig14.jpg`](ref-ntrs-20205003679-fig14.jpg): S1 Fig. 14, the printed C103 thruster (left) and stand-off (right) (S1; US government work, public use permitted (NTRS GOV_PERMITTED))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 Fig. 14 (335 px photo) shows both parts side by side. The stand-off's six bolt holes (14 px) are taken as #4
   clearance (3.1 mm), giving 0.224 mm/px (+-30 %).
2. Read off Fig. 14: chamber 65 px wide and 130 px long above the cup, nozzle 55 px at the exit and 62 px long,
   neck 14 px, cup 125 x 122 px; stand-off 170 px across the bolt bosses and 260 px tall, legs 15 px, top boss
   70 px, central tube 8 px.
3. The throat bore (0.8 mm) follows from 1 N at about 200 psia; walls are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bolt_hole` | 3.1 mm | est.: #4 clearance; 14 px in S1 Fig. 14 — sets the photo scale (0.224 mm/px) | +-0.5 mm |
| `chamber_od` | 14.56 mm | S1 Fig. 14, chamber 65 px across | +-30 % |
| `chamber_len` | 29.12 mm | S1 Fig. 14, chamber from the cup's rim to the convergent, 130 px | +-30 % |
| `nozzle_exit_od` | 12.32 mm | S1 Fig. 14, nozzle exit 55 px | +-30 % |
| `nozzle_len` | 13.888 mm | S1 Fig. 14, cone 62 px long | +-30 % |
| `throat_od` | 3.136 mm | S1 Fig. 14, neck 14 px across | +-40 % |
| `throat_id` | 0.8 mm | est.: 1 N (S2) at about 200 psia chamber pressure needs a throat near 0.8 mm | +-0.3 mm |
| `cup_od` | 28 mm | S1 Fig. 14, mounting cup 125 px | +-30 % |
| `cup_h` | 27.328 mm | S1 Fig. 14, cup 122 px tall | +-30 % |
| `wall` | 0.8 mm | plausible thin chamber wall, not published | unknown |
| `so_base_across` | 38.08 mm | S1 Fig. 14, stand-off base about 170 px across the bolt bosses | +-30 % |
| `so_height` | 58.24 mm | S1 Fig. 14, stand-off 260 px tall | +-30 % |
| `so_leg_w` | 3.36 mm | S1 Fig. 14, legs about 15 px wide | +-30 % |
| `so_top_od` | 15.68 mm | S1 Fig. 14, top boss 70 px | +-30 % |
| `feed_tube_od` | 1.792 mm | S1 Fig. 14, central tube about 8 px | +-40 % |

## What the evidence pins down

- two printed C103 parts: a chamber with a conical nozzle seated in a mounting cup, and a truss stand-off with a six-bolt base, legs, a top boss and a central feed tube (S1 Fig. 14)
- 1 N green-propellant class (S2); C103 by L-PBF on a Concept Laser M2 (S1)

## Still guessed

- absolute scale (hinges on the bolt size)
- all wall thicknesses and internal geometry
- how the stand-off and the thruster join
- **Plausible, not from evidence:** 0.8 mm chamber and nozzle walls; the 0.8 mm throat (from the 1 N class, S2)
- **Plausible, not from evidence:** the injector orifice, feed port and the mounting cup's lower spigot
- **Plausible, not from evidence:** three stand-off legs (the photo shows at least three)
- **Plausible, not from evidence:** the catalyst bed (S2: iridium ultra-fine lattice) is not drawn

## Model and FT-1

- Bounding box 74.1 × 33.8 × 80.4 mm, volume 11.4 cm³ (100.6 g in C103 by handbook density; 30.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.357x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.326 (up axis y, height 33.78 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.357 (up axis y, height 33.78 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.207 (up axis y, height 33.78 mm)
- Fine features: smallest wall 0.286 mm at 0.357 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.286 mm at 0.357 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole thruster (about 28 x 28 x 74 mm) at 0.2x on the D25 sleeve, or a full-size 11 mm-tall slice of the stand-off base with its six bolt bosses (38 mm across) on the D40 plate

## Printing it on FT-1

Both parts are small: the thruster is about 28 mm across and 74 mm tall, the stand-off about 38 mm across and 58 mm
tall. Neither fits FT-1's 11-15 mm build heights whole at full size. The stand-off base with its bosses and the
feet of the legs (an 11 mm-tall slice, 38 mm across) fits the D40 plate at full size; the whole stand-off at 0.25x
fits the D25 sleeve as a strut-overhang test (S1 found 40-45 deg the limit for unsupported C103 overhangs). C103
itself is not an FT-1 alloy; 316L stands in for geometry checks.
