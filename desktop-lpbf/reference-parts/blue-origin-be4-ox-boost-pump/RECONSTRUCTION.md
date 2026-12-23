# Blue Origin BE-4 oxidizer boost pump housing (one-piece printed aluminum with integral flow passages; outside from Blue Origin's photo): reconstruction

The BE-4's oxidizer boost pump raises the pressure of the liquid oxygen arriving from the tank so the main oxidizer turbopump does not cavitate; it is driven by a multi-stage hydraulic turbine. Blue Origin printed the housing as one aluminum part with integral flow passages and printed the turbine stages, nozzles and rotors in Monel; the printed OBP was first tested with a main pump in 2016 (S1, S3). The BE-4 powers Vulcan Centaur (first flight January 2024) and New Glenn (S2); whether flight engines keep this printed housing is not stated.

Catalog row `blue-origin-be4-ox-boost-pump` in [`../catalog.md`](../catalog.md). Process LPBF (est.; the sources say only that it is 3D printed), material AlSi10Mg. **Fidelity C**: the outside (stepped flange with a ring of about 40 bolt holes, barrel, upper bulge, top collar, the bolted side cover and its fittings) is read from Blue Origin's photo of the printed housing (S3) and scaled from the technician in the frame (+-20 %); the inside (bore, turbine-drive manifold, feed holes, hub and struts) is plausible, since no source shows it.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`blue-origin-be4-ox-boost-pump.step`](blue-origin-be4-ox-boost-pump.step), [`blue-origin-be4-ox-boost-pump.stl`](blue-origin-be4-ox-boost-pump.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Blue Origin's Liquid-Fueled BE-4 Rocket Engine Utilizes Additive Manufacturing to Make Boost Pump Components](https://3dprint.com/163811/additive-manufacturing-blue-origin/) (3DPrint.com (quoting Blue Origin), 2017-02-02) | copyrighted, cited only | printed aluminum housing with integral flow passages, printed Monel turbine stages |
| S2 | [Edison answer, rocket propulsion, part 12 (BE-4)]() (Edison Scientific (lab query), 2026) | lab-generated summary | BE-4 role and thrust class; first Vulcan flight January 2024 |
| S3 | [Jeff Bezos gives a geeky boost to Blue Origin's BE-4 rocket engine boost pump](https://www.geekwire.com/2017/jeff-bezos-blue-origin-be4-ox-boost-pump/) (GeekWire, 2017-01-19) | copyrighted, cited only (photo credited to Blue Origin; private copy in the lab's vendor cache) | photo of the printed OBP housing on a bench with a technician measuring its top face (630 x 812 px); text quoting Blue Origin: one printed aluminum housing with complex internal flow passages, Monel turbine stages, nozzles and rotors, tested 2016-2017 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3's photo (630 x 812 px copy) shows the printed housing on a bench, seen from slightly above, with a technician
   measuring its top face. Silhouette widths and heights were read on a pixel grid: flange 289 px, step ring 269 px,
   lower barrel 267 px, bulge 292 px at its widest, top collar 217 px; flange bottom to collar top 284 px.
2. Scale: the technician's eyeglass frame (91 px, taken as 138 +-8 mm) and head breadth (116 px, about 155 mm)
   give 1.34-1.52 mm/px at his face; his face is roughly 0.15 m behind the housing's axis, so the axis scale is taken
   as 1.25 mm/px (+-20 %). The -4 AN fittings' 9/16 in hexes (about 12 px) and a #10 bolt pitch for the 40 flange
   holes are consistent with it.
3. The profile is revolved (the bulge as a spline through six silhouette points); the side cover (84 px, 8 bolts,
   hex plug) sits 19 degrees right of the camera axis, with two fittings below it and one on the left.
4. Inside, which S3 does not show, a plausible layout: a 240 mm inlet bore, an annular turbine-drive manifold
   filling the bulge with 24 feed holes into the bore, and below it the discharge cavity, a 7 mm shell inside the
   barrel with a conical roof (self-supporting when printed upright), a 300 mm outlet through the flange and a hub
   on five struts.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 1.25 mm/px | S3 photo: the technician's eyeglass frame (91 px, taken as 138 +-8 mm) and head breadth (116 px, about 155 mm) give 1.34-1.52 mm/px at his face, which is roughly 0.15 m behind the housing's axis; corrected to the axis (est. x0.85). Consistent with the 9/16 in hexes of the -4 AN fittings (about 12 px) and a #10 bolt pitch on the flange (about 40 holes) | +-20 % |
| `flange_od` | 361.25 mm | S3, flange silhouette 289 px | +-20 % |
| `flange_t` | 35 mm | S3, flange edge about 28 px at the silhouette | +-30 % |
| `bolt_circle` | 348.75 mm | S3, row of about 40 small holes on the flange's top face, 275-283 px across at the silhouette (placed between the step ring and the rim) | +-20 % |
| `n_bolts` | 40 count | S3, about 22 px spacing along the front of the hole row (40 +-4) | +-4 |
| `bolt_hole` | 5.2 mm | est.: #10 clearance; holes about 4 px across in S3 | +-1.5 mm |
| `step_od` | 336.25 mm | S3, narrow step ring between barrel and flange (about 12 px tall) | +-20 % |
| `barrel_od` | 333.75 mm | S3, lower barrel 267 px across | +-20 % |
| `bulge_od` | 365 mm | S3, widest point of the upper bulge 292 px across, about 205 px above the flange bottom | +-20 % |
| `collar_od` | 271.25 mm | S3, top collar 217 px across | +-20 % |
| `height` | 355 mm | S3, flange bottom to collar top at the silhouette, 284 px | +-20 % |
| `wall` | 7 mm | est.: pressure wall of an aluminum low-pressure LOX housing | +-3 mm |
| `inlet_bore` | 240 mm | est.: top opening, collar OD less a 15 mm sealing face (not visible in S3) | +-25 mm |
| `outlet_bore` | 300 mm | est.: outlet through the flange, inside the bolt circle (not visible in S3) | +-30 mm |
| `cover_dia` | 105 mm | S3, round bolted cover on the bulge, 84 px across, 8 bolts | +-20 % |
| `cover_bc` | 89.375 mm | S3, cover bolt circle 71.5 px | +-20 % |
| `cover_angle` | 19 deg | S3, cover center 47 px right of the axis on the bulge (asin 47/150) | +-5 |
| `fitting_hex` | 14.3 mm | S3: the small fittings read as -4 AN (9/16 in hex, about 12 px) (est.) | +-3 mm |
| `manifold_holes` | 6 mm | plausible: 24 turbine-nozzle feed holes from the manifold into the bore (not visible) | unknown |

## What the evidence pins down

- a single printed aluminum housing with integral internal flow passages (S1, S3)
- the outside: a flange with about 40 small bolt holes and a narrow step, a plain lower barrel, an upper bulge about 9 % wider than the barrel, a short top collar, a round 8-bolt cover with a hex plug on the bulge, and -4-size fittings below it and on the left (S3)
- overall about 360 mm across the flange and 355 mm tall (S3, +-20 %)

## Still guessed

- absolute scale (+-20 %, from a person in the frame)
- everything inside the housing
- the back of the housing, which S3 does not show
- **Plausible, not from evidence:** every internal feature: the 240 mm inlet bore, the annular turbine-drive manifold inside the bulge with 24 feed holes into the bore, the discharge cavity below it (a 7 mm shell inside the barrel with a conical roof and a 300 mm outlet), the hub on five struts, and the blind holes in the top sealing face
- **Plausible, not from evidence:** a 7 mm wall
- **Plausible, not from evidence:** AlSi10Mg (the sources say aluminum)
- **Plausible, not from evidence:** the side rib and boss sizes

## Model and FT-1

- Bounding box 377.4 × 388.4 × 355.0 mm, volume 6399.5 cm³ (17086.6 g in AlSi10Mg by handbook density; 17086.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0423x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.031 (up axis z, height 355.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0423 (up axis z, height 355.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0423 (up axis z, height 355.0 mm)
- Fine features: smallest wall 0.296 mm at 0.0423 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.22 mm at 0.0423 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 11 mm slice through the bulge at the feed-hole height (manifold, 7 mm walls, one 6 mm feed hole), about 100 x 47 mm on the T3 plate; or a 0.1x model on the D40 plate

## Printing it on FT-1

At about 362 x 362 x 355 mm the housing is far beyond FT-1's beds (best is about 0.1x on the D40 plate, which brings
the 7 mm walls to 0.7 mm and the 5 mm bolt holes to 0.5 mm). The useful full-size test is an 11 mm slice through
the bulge at the feed-hole height, cut to a 100 x 47 mm arc on the T3 plate: it holds the outer wall, the
manifold's closed annular passage, the bore wall and a feed hole, which is the integral-passage feature Blue
Origin printed the housing for.
