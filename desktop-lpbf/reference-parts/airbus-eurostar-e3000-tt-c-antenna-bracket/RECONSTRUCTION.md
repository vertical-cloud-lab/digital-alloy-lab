# Eurostar E3000 TMTC antenna bracket (Airbus Defence and Space UK / 3T RPD, LPBF aluminum, 2015): reconstruction

Structural bracket that mounts the telemetry and telecommand (TMTC) antennas on Airbus Defence and Space's Eurostar E3000 telecom satellites. Developed in the UK under the National Space Technology Programme (Innovate UK, UK Space Agency) and printed by 3T RPD, it was Airbus DS UK's first flight-qualified printed aluminum part (2015): one laser-melted piece in place of a riveted box of four parts and 44 rivets, 35 % lighter and 40 % stiffer (S1).

Catalog row `airbus-eurostar-e3000-tt-c-antenna-bracket` in [`../catalog.md`](../catalog.md). Process LPBF (3T RPD), material AlSi10Mg. **Fidelity C**: topology and proportions from Airbus's photo and design-evolution figure (S4, S5), scaled from the foot holes read as M5 clearance (+-30 %); no dimension or mass is published, so member sizes are photo readings and estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-eurostar-e3000-tt-c-antenna-bracket.step`](airbus-eurostar-e3000-tt-c-antenna-bracket.step), [`airbus-eurostar-e3000-tt-c-antenna-bracket.stl`](airbus-eurostar-e3000-tt-c-antenna-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Airbus Defence and Space develops aluminium bracket for new Eurostar E3000 satellite platforms](https://www.metal-am.com/airbus-defence-and-space-develops-aluminium-bracket-for-new-eurostar-e3000-satellite-platforms/) (Metal AM magazine, 2015-03) | copyrighted, cited only (read through the lab network 2026-12-13) | aluminum alloy, single laser-melted part for mounting the TMTC antennas, 35 % lighter and 40 % stiffer than the four-part, 44-rivet bracket, flight qualification passed, made by 3T RPD |
| S4 | [Airbus division 3D prints aluminium components for new Eurostar satellite (with Airbus images)](https://www.tctmagazine.com/airbus-division-3d-prints-aluminium-components-for-new-eurostar-satellite/) (TCT Magazine, 2015-03-19) | copyrighted, cited only (images kept in the private cache) | Airbus figure 'Evolution of existing multi-part bracket to ALM concept' (riveted box with a slanted top, the optimized members inside it, final design) and the photo of the printed bracket |
| S5 | [Airbus Defence and Space receives 3-D printed satellite parts](https://www.satellitetoday.com/technology/2015/03/20/airbus-defence-and-space-receives-3-d-printed-satellite-parts/) (Via Satellite, 2015-03-20) | copyrighted, cited only (photo kept in the private cache) | 768 x 1024 photo of the printed bracket (Airbus Defence and Space Ltd 2015): four feet with one hole each, two lens-shaped arches, slanted two-bolt pads at the top |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4's figure shows the original riveted box (four feet flanges, a slanted top with the antenna holes), the
   optimized members inside the box's envelope, and the final design: two lens-shaped arches on four feet, each
   ending in a slanted pad, joined by cross struts. S5's photo shows the printed part with two inserts in each top pad
   and one hole in each foot.
2. Scale: the foot holes (about 11 px at the nearest foot) are read as M5 clearance (5.5 mm), 0.5 mm/px at the
   feet; 0.42 mm/px is used for the whole part to allow for the perspective toward the top (+-30 %).
3. Read off S5 at that scale: about 336 mm tall, feet about 105 x 63 mm apart, top pads about 139 mm apart and about
   63 mm long, outer beams about 14 mm and inner members about 10 mm thick, struts about 7 mm.
4. No mass is published (only "35 % lighter"), so the members follow the photo, not a mass check.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `foot_hole` | 5.5 mm | est.: M5 clearance; sets the photo scale (about 11 px at the nearest foot in S5) | +-1 mm |
| `height` | 336 mm | S5 photo, feet to arch tops about 800 px, scaled | +-30 % |
| `foot_dx` | 105 mm | S5 photo, front to back foot of one arch about 250 px (oblique) | +-30 % |
| `foot_dy` | 63 mm | S5 photo, left to right arch at the feet about 150 px | +-30 % |
| `top_dy` | 139 mm | S5 photo, the two top pads about 330 px apart (arches lean outward, S4 figure) | +-30 % |
| `pad_len` | 63 mm | S5 photo, top pad about 150 px long with two holes about 130 px apart | +-30 % |
| `pad_w` | 22 mm | est.: S5 photo, top pad width about half its hole spacing | +-6 mm |
| `pad_t` | 7 mm | est.: pad thickness | +-3 mm |
| `pad_tilt` | 35 deg | S4 figure: the original box's top face slants about 35 deg | +-10 deg |
| `pad_hole` | 5.5 mm | est.: M5 clearance, two per top pad (S5 photo shows two inserts per pad) | +-1 mm |
| `foot_w` | 19 mm | S5 photo, foot pads about 45 px across | +-30 % |
| `foot_t` | 5 mm | est.: foot pad thickness | +-2 mm |
| `outer_r` | 7 mm | S5 photo, outer arch beam about 30 px wide at mid height (14 mm) | +-2 mm |
| `inner_r` | 5 mm | S5 photo, inner arch member about 22 px wide | +-2 mm |
| `strut_r` | 3.5 mm | S5 photo, cross struts about 15 px wide | +-1.5 mm |
| `bulge` | 29 mm | S5 photo / S4 figure, the outer beam bows about 70 px beyond its chord | +-40 % |

## What the evidence pins down

- four bolted feet, two lens-shaped arches leaning outward, a slanted two-bolt antenna pad at the top of each arch, cross struts (S4, S5)
- single printed part replacing four parts and 44 rivets; 35 % lighter and 40 % stiffer (S1)

## Still guessed

- every size (scale +-30 %)
- the pad tilt (taken from the original box's slanted top)
- fastener sizes
- **Plausible, not from evidence:** absolute scale (hinges on the foot holes being M5 clearance)
- **Plausible, not from evidence:** the alloy grade: S1 says aluminum alloy; AlSi10Mg is the usual choice for LPBF in 2015 (not stated)
- **Plausible, not from evidence:** member paths drawn as straight segments; the real beams are blended freeform shapes
- **Plausible, not from evidence:** the cross-strut layout between the arches

## Model and FT-1

- Bounding box 132.3 × 161.0 × 336.1 mm, volume 205.3 cm³ (548.3 g in AlSi10Mg by handbook density; 548.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0995x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0834 (up axis x, height 131.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0995 (up axis x, height 131.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0598 (up axis y, height 161.0 mm)
- Fine features: smallest channel/hole 0.547 mm at 0.0995 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one top antenna pad with its two holes and the roots of both arch members (about 70 x 30 x 11 mm) on the T3 plate

## Printing it on FT-1

At about 0.34 m tall the bracket fits FT-1's T3 plate only at about 0.03x. A full-size slice of one top pad (two
M5 holes, the outer beam and inner member roots, about 70 x 30 x 11 mm) fits the T3 plate, as does a foot with its
hole and the two member roots. FT-1's AlSi10Mg is the likely alloy family.
