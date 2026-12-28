# NASA MSFC Nanolaunch 100 lbf LOX/propane six-element swirl-coax injector (one-piece LPBF, 2012): reconstruction

Injector for a 100 lbf LOX/propane thruster built for NASA's Nanolaunch (cubesat-scale launcher) work, one of MSFC's first AM injectors: six swirl-coax elements with the fuel annulus split into discrete orifices, a direct spark igniter, a printed partition that gives the film cooling its own circuit, and a Pc port routed between the manifolds, all in one printed piece with as-printed orifices; two units were hot-fired in November 2013 at 130 psia (S1).

Catalog row `nasa-nanolaunch-100lbf-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: chamber diameter (1.125 in) and element count are stated in S1 Table 1; the flange, body, ports and face pattern are scaled from the S1 Fig. 7 photos, with the scale set by placing the element ring inside the stated chamber (+-15 %); internal routing is plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-nanolaunch-100lbf-injector.step`](nasa-nanolaunch-100lbf-injector.step), [`nasa-nanolaunch-100lbf-injector.stl`](nasa-nanolaunch-100lbf-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (6 swirl-coax elements, Dc 1.125 in, 130 psia, Inco 625); p. 8 text (fuel annulus split into discrete orifices, convoluted Pc port, printed film-coolant partition with its own feeds, one piece, as-printed orifices, only igniter threads and LOX-bore honing machined); Fig. 7 photos of the back and face; Fig. 8 water flow |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig7-nanolaunch.jpg`](ref-ntrs-20180006344-fig7-nanolaunch.jpg): S1 Fig. 7, the Nanolaunch injector: back (left) and face (right) (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1 Table 1): six swirl-coax elements, Dc 1.125 in, 130 psia, Inconel 625.
2. Scale: in the S1 Fig. 7 face photo the element ring has a 28 px radius on a 250 px disc. Setting the element
   ring at 0.56 of the stated chamber radius gives 0.29 mm/px, a 72 mm flange; a 1/4 in feed tube in the Fig. 8
   water-flow photo gives about the same (+-15 %).
3. Body tiers, bosses and the igniter boss scaled from the Fig. 7 back photo (35 deg view; heights corrected).
4. Internal routing drawn to match S1's description (separate fuel, LOX and film circuits); sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chamber_dia` | 28.575 mm | S1 Table 1, Dc (stated 1.125 in) | +-0.01 in |
| `elements` | 6 count | S1 Table 1 (stated) | exact |
| `flange_od` | 72 mm | S1 Fig. 7 face photo: disc 250 px; elements on a 28 px radius set at 0.56 of the chamber radius (est.), giving 0.29 mm/px; a 1/4 in feed tube in Fig. 8 gives about the same | +-15 % |
| `flange_t` | 5.3 mm | S1 Fig. 7 back photo, rim 0.073 of the flange OD | +-1.5 |
| `bolts` | 8 count | S1 Fig. 7 (counted) | exact |
| `bolt_hole` | 5.8 mm | S1 Fig. 7 face photo, 20 px | +-1.0 |
| `bolt_circle` | 61.6 mm | S1 Fig. 7 face photo, holes at 0.855 of the disc radius | +-3 |
| `elem_ring_r` | 8 mm | S1 Fig. 7 face photo, 28 px | +-1.2 |
| `lox_hole` | 2.1 mm | S1 Fig. 7 face photo, 7.5 px | +-0.5 |
| `fuel_orifices` | 8 count per element | S1 Fig. 7 face photo, small orifices round each LOX hole (6-9 resolved) | +-2 |
| `fuel_orifice_d` | 0.5 mm | S1 Fig. 7 face photo, about 1.7 px (at the limit of the photo) | +-0.2 |
| `fuel_orifice_r` | 2.5 mm | S1 Fig. 7 face photo, 8.5 px from the LOX hole center | +-0.6 |
| `igniter_hole` | 3 mm | S1 Fig. 7 face photo, center hole 10.6 px | +-0.6 |
| `pc_port` | 1.2 mm | S1 Fig. 7 face photo, small hole near the center (the Pc tap, est.) | +-0.4 |
| `body_d` | 42 mm | S1 Fig. 7 back photo, lower body 0.58 of the flange OD | +-4 |
| `body_h` | 24.7 mm | S1 Fig. 7 back photo, flange top to shoulder (corrected for a 35 deg view) | +-4 |
| `tier_d` | 30 mm | S1 Fig. 7 back photo, upper tier 0.42 of the flange | +-3 |
| `boss_d` | 24.5 mm | S1 Fig. 7 back photo, top boss 0.34 of the flange | +-3 |
| `boss_top` | 64 mm | S1 Fig. 7 back photo, overall height about 0.89 of the flange OD | +-8 |
| `igniter_thread` | 14 mm | est.: the top boss bore (0.20 of the flange) fits a 14 mm spark plug; S1 says the igniter threads were machined | +-2 |
| `film_holes` | 24 count | est.: film-cooling orifices just inside the chamber wall (not resolved in the photo) | unknown |
| `port_boss_d` | 8.5 mm | S1 Fig. 7 back photo, radial port bosses 0.12 of the flange | +-1.5 |
| `film_tube_d` | 4.5 mm | S1 Fig. 7 back photo, two radial tubes on the flange (film-coolant feeds, est.) | +-1 |

## What the evidence pins down

- six swirl-coax elements on a 1.125 in chamber (S1 Table 1)
- each LOX hole ringed by discrete fuel orifices instead of an annulus; a center spark-igniter hole and a small Pc tap (S1 text and Fig. 7)
- 8-bolt flange, stepped conical body with three radial port bosses, two radial film-feed tubes on the flange, top igniter boss (S1 Fig. 7)

## Still guessed

- absolute scale (+-15 %)
- internal walls and cavity sizes
- orifice diameters (the photo resolves them only as dots)
- **Plausible, not from evidence:** internal routing: fuel plenum, fuel ring manifold, LOX cavity, film-coolant partition cavity and their feeds (S1 describes them; no section is published)
- **Plausible, not from evidence:** the Pc tap's convoluted path (not drawn: the face tap and the port bore are drawn blind)
- **Plausible, not from evidence:** 24 film-cooling holes
- **Plausible, not from evidence:** port assignments

## Model and FT-1

- Bounding box 72.1 × 72.1 × 64.1 mm, volume 66.1 cm³ (557.5 g in IN625 by handbook density; 176.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.234x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.172 (up axis z, height 64.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.234 (up axis z, height 64.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.234 (up axis z, height 64.0 mm)
- Fine features: smallest wall 0.164 mm at 0.234 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.117 mm at 0.234 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole face disc at full size: a 72 mm flange is too wide, so print the central 36 mm (elements, igniter, film ring) 15 mm tall on the D40 plate

## Printing it on FT-1

At 72 mm across and 64 mm tall the injector fits FT-1 whole only at about 0.23 scale. A full-size core (the
central 36 mm: six elements with 0.5 mm fuel orifices, the 3 mm igniter hole and the film-cooling ring, 15 mm
tall) fits the D40 plate. The 0.5 mm as-printed orifices are near FT-1's limit and match how NASA used them
(as printed, S1). Print face up.
