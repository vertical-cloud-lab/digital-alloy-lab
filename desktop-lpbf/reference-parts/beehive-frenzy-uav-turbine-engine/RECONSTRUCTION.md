# Beehive Industries Frenzy 8 small turbojet, 200 lbf class (static structure as one printable solid): reconstruction

Low-cost, additively enabled small turbojets for swarm-class drones, cruise missiles and munitions, made by Beehive Industries under U.S. Air Force contracts. The 200 lbf Frenzy 8 passed high-altitude testing to 35,000 ft simulated at a government facility in Ohio and is funded for vehicle integration, flight testing and qualification ($29.7 million, 2025); the 100 lbf Frenzy 6 first ran in September 2025 (S2, S3).

Catalog row `beehive-frenzy-uav-turbine-engine` in [`../catalog.md`](../catalog.md). Process LPBF (not stated; 'additively enabled'), material IN718. **Fidelity D**: only thrust (200 lbf), the family's 5 to 8 in diameter range and test facts are published (S2, S3); the casing, vane rings and their sizes are a generic turbojet of that class at 8 in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`beehive-frenzy-uav-turbine-engine.step`](beehive-frenzy-uav-turbine-engine.step), [`beehive-frenzy-uav-turbine-engine.stl`](beehive-frenzy-uav-turbine-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing in defense: applications and implementation framework for smaller nations](https://doi.org/10.3390/jmmp10100428) (Journal of Manufacturing and Materials Processing 10:428, 2026) | CC BY 4.0 (text only used) | the catalog row: Frenzy low-cost turbine family, AM used extensively |
| S2 | [Beehive's 100 lbf Frenzy 6 turbojet completes first engine test](https://3dprintingindustry.com/news/beehives-100-lbf-frenzy-6-turbojet-completes-first-engine-test-256184/) (3D Printing Industry, 2025) | copyrighted, cited only | Frenzy 6 (100 lbf, 80,000 rpm, first firing September 23, flight demonstration targeted for 2027) and Frenzy 8 (200 lbf, high-altitude tests at a government facility in Ohio); $29.7 million U.S. Air Force contract; production system for more than 8,000 engines a year; 'additively enabled' |
| S3 | [AFA 2025: Beehive Industries brings 3D-printed engines to missile, UAV market (search summary)](https://www.janes.com/osint-insights/defence-news/defence/afa-2025-beehive-industries-brings-3d-printed-engines-to-missile-uav-market) (Janes, 2025-09) | copyrighted, cited only | Frenzy family: 5 to 8 in diameter, 100 to 300 lbf thrust; Frenzy 8 altitude testing to 35,000 ft simulated, incl. starts (search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 and S3 give the thrust (200 lbf for the Frenzy 8) and the family's 5 to 8 in diameters; nothing else is
   dimensioned, and no printed part is named.
2. The static structure of a generic 200 lbf single-spool turbojet is drawn as one solid at 8 in (203 mm) diameter
   and 480 mm long, with the same layout as the AECC and Alloyed reconstructions (catalog rows
   aecc-3d-printed-turbojet-drone, alloyed-300n-turbojet) scaled to this class.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 890 N | S2 (stated): 200 lbf |  |
| `case_od` | 203 mm | S3 (stated): the Frenzy family spans 5 to 8 in diameter; the Frenzy 8 is taken as 8 in | +-10 % |
| `length` | 480 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; about 2.4 diameters, like other turbojets of the class | +-25 % |
| `wall` | 1 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; thin printed casing wall | +-0.4 |
| `inlet_hub_d` | 54 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; front bearing housing | +-25 % |
| `n_inlet_struts` | 4 - | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value |  |
| `diff_r_in` | 70 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; diffuser vane ring inner radius (compressor tip about 64 mm) | +-20 % |
| `n_diff_vanes` | 21 - | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value |  |
| `vane_t` | 1.2 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value | +-0.4 |
| `tunnel_d` | 48 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; shaft tunnel | +-25 % |
| `ngv_r_in` | 46 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value | +-20 % |
| `ngv_r_out` | 76 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value; turbine tip about 75 mm radius | +-20 % |
| `n_ngv` | 17 - | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value |  |
| `nozzle_exit_d` | 142 mm | est.: sized for a 200 lbf (890 N) single-spool centrifugal turbojet; no published value | +-20 % |

## What the evidence pins down

- 200 lbf thrust (Frenzy 8) and the family's 5 to 8 in diameters and 100 to 300 lbf (S2, S3)

## Still guessed

- length and every internal size
- the combustor and the rotating parts (not drawn)
- alloys
- **Plausible, not from evidence:** the layout and every size except the 8 in diameter: 480 mm long, 1.0 mm walls, 4 intake struts, a 21-vane diffuser ring, a 17-vane NGV ring, exhaust cone on 4 struts
- **Plausible, not from evidence:** which parts are printed: not published; a one-piece casing with integral vane rings is drawn
- **Plausible, not from evidence:** IN718 and LPBF: not published

## Model and FT-1

- Bounding box 480.0 × 211.9 × 212.0 mm, volume 747.8 cm³ (6124.1 g in IN718 by handbook density; 1996.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0698x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0519 (up axis y, height 211.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0698 (up axis z, height 212.03 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0406 (up axis z, height 212.03 mm)
- Fine features: smallest wall 0.0698 mm at 0.0698 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 60-degree sector of the diffuser vane ring, or an 11 mm slice of the NGV ring (about 156 mm across, so a sector), full size on the T3 plate

## Printing it on FT-1

At about 210 x 210 x 480 mm the structure is far larger than FT-1's beds; print a full-size 11 mm sector of a vane
ring (1.2 to 1.8 mm vanes, 1.0 mm walls) on the T3 plate.
