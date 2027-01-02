# UC Davis / CMU micro-pin-array sCO2 solar receiver panel, Haynes 282 (LPBF), 170 x 170 mm, 6,587 pins: reconstruction

Receiver panel of a solar tower that heats supercritical CO2 directly: concentrated sunlight (100 W/cm2) falls on a 0.5 mm Haynes 282 plate and heats the CO2 flowing through 6,587 pins behind it, from 500 C to about 720 C at 200 bar (S1).

Catalog row `cmu-ucdavis-micro-pin-sco2-receiver-panel` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290 at Carnegie Mellon, 40 um layers), material Haynes 282. **Fidelity B**: S1 states the panel and channel sizes, the plate and wall thicknesses, the pin size, height, pitch, stagger and count, the rib lattice and the header tube count and size. The header bars and pipe stubs are scaled from S1's CAD figures (+-10-20 %), and the pin fillets are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cmu-ucdavis-micro-pin-sco2-receiver-panel.step`](cmu-ucdavis-micro-pin-sco2-receiver-panel.step), [`cmu-ucdavis-micro-pin-sco2-receiver-panel.stl`](cmu-ucdavis-micro-pin-sco2-receiver-panel.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of additively manufactured micro-pin array solar thermal receiver panels for sCO2 power cycles (M.S. thesis)](https://escholarship.org/uc/item/9nm643px) (University of California, Davis (eScholarship), 2023) | copyrighted, cited only | 17 x 17 cm panel (p. 26, Table 4); pin channel 16.6 x 16.5 cm, pins over 158.8 mm (pp. 45-53); pins 1.2 mm diameter, 2.1 mm tall, ST 2.16 mm, SL 1.87 mm, 60 degree stagger, 0.4 mm fillets (Table 4, p. 29); 6,587 pins and 0.5 mm plates above and below them (p. 35); back ribs 1 mm tall, 0.5 mm thick, 10 mm spacing (p. 51); 2 mm flux-face overhang (p. 31); headers along two opposite edges with 23 tubes of 2.25 mm (2 of 2.125 mm) into the pins and one pipe from each header center (pp. 29-31, Fig. 14); LPBF of Haynes 282 at CMU, 40 um layers, heat treatments (pp. 68-71); the first panel cracked in hot testing, the second held 750 C at 200 bar for 2 h (pp. 77-80); design point 500 C in, about 720 C out, 200 bar, 100 W/cm2 |
| S2 | [Additively manufactured metallic micro-pin array receivers (DOE SETO Receivers and Reactors Workshop)](https://www.energy.gov/sites/default/files/2024-02/4.3%20VinodNarayanan_UCDavis_microchannel.pdf) (UC Davis, 2024-02-15) | cited only | project team (UC Davis, CMU and partners); EOS M290 build at CMU; four full-scale panels on one plate at a partner; five panels passed pressure tests at temperature; on-sun testing scheduled for early 2024 |
| S3 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 170 x 170 mm flux face (2 mm overhang), the 166 x 165 mm channel with pins over 158.8 mm of its length,
   1.2 mm pins 2.1 mm tall on a 2.16 mm transverse and 1.87 mm longitudinal pitch with rows offset 60 degrees (6,587
   pins), 0.5 mm plates, and a diagonal rib lattice on the back (1 mm tall, 0.5 mm thick, 10 mm apart).
2. The pins fill 86 rows of 77 and 76 (6,579 pins). Each is its own solid reaching 0.05 mm into both plates: fused,
   they make plate faces with 6,579 holes that need over 7 GB to mesh, so the STEP and STL hold them as separate
   bodies (a slicer merges them).
3. Two header bars run along the inlet and outlet edges over the pin-free ends; their size (about 20 mm across, a 15 mm
   channel) and the 21.3 mm pipes are scaled from S1's CAD figures. Each header drops 23 tubes of 2.25 mm (the central two
   2.125 mm) through the back wall into the channel.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `panel` | 170 mm | S1 (stated: 17 x 17 cm flux face, with a 2 mm overhang all around) | +-0.5 |
| `chan_x` | 165 mm | S1 (pin-array channel length in the flow direction) | +-0.5 |
| `chan_y` | 166 mm | S1 (channel width; 16.6 x 16.5 cm) | +-0.5 |
| `pin_len` | 158.8 mm | S1 (length of the pin field along the flow) | +-0.5 |
| `gap` | 2.1 mm | S1 Table 4 (pin height, the channel gap) | +-0.05 |
| `pin_d` | 1.2 mm | S1 Table 4 | +-0.05 |
| `st` | 2.16 mm | S1 Table 4 (transverse pitch; rows offset 60 degrees) | +-0.01 |
| `sl` | 1.87 mm | S1 Table 4 (longitudinal pitch) | +-0.01 |
| `n_pins` | 6587 count | S1 p. 35 (stated; the model has 6,579) | 0 |
| `plate` | 0.5 mm | S1 pp. 35, 51 (flux plate and back wall) | +-0.05 |
| `rib_h` | 1 mm | S1 p. 51 (back-face rib lattice) | +-0.1 |
| `rib_t` | 0.5 mm | S1 p. 51 | +-0.05 |
| `rib_s` | 10 mm | S1 p. 51 (rib spacing; diagonal grid, Fig. 14a) | +-0.5 |
| `tube_n` | 23 count | S1 pp. 30-31 (tubes from each header into the pin channel) | 0 |
| `tube_d` | 2.25 mm | S1 pp. 30-31 (2 central tubes 2.125 mm) | +-0.05 |
| `hdr_od` | 20 mm | S1 Fig. 16 (header top 17-19 mm above the panel, about 21-23 mm above the flux face; measured, +-10 %), kept inside the panel edge | +-3 |
| `hdr_id` | 15 mm | S1 Fig. 17b (header channel about 12-15 mm, measured from the CFD body, +-20 %) | +-3 |
| `hdr_len` | 160 mm | S1 Fig. 16 (about 168 mm, measured) and p. 30 (capped a few millimeters before the side edges) | +-8 |
| `pipe_od` | 21.3 mm | S1 Fig. 16 (inlet pipe about 21-22 mm, measured; close to 1/2 in NPS, which S1 does not state) | +-1.5 |
| `pipe_id` | 15.8 mm | plausible: 1/2 in schedule 40 bore | unknown |
| `pipe_h` | 45 mm | plausible: printed pipe stub height above the flux face (S1's pipes bend along the header and were welded to longer pipes or fittings) | unknown |

## What the evidence pins down

- 170 x 170 mm flux face over a 166 x 165 mm channel, 0.5 mm plates (S1)
- 6,587 pins 1.2 mm across and 2.1 mm tall, ST 2.16 and SL 1.87 mm, 60 degree stagger (S1)
- back ribs 1 mm tall, 0.5 mm thick, 10 mm apart; 23 header tubes of 2.25 mm per header (S1)
- Haynes 282 by LPBF at CMU; the second panel held 750 C at 200 bar for 2 h (S1)

## Still guessed

- header cross-section and the pipe route
- tube angles
- edge details of the overhang
- **Plausible, not from evidence:** round header bars 20 mm across on a 14 mm foot, over the pin-free ends
- **Plausible, not from evidence:** the 23 tubes per header drawn straight down into the channel (S1 angles 12 of them at 90 degrees and 11 at 0 degrees)
- **Plausible, not from evidence:** straight 1/2 in pipe stubs 45 mm tall at the header centers (S1's pipes bend along the header)
- **Plausible, not from evidence:** no internal lattice diffuser in the inlet header
- **Plausible, not from evidence:** pins without their 0.4 mm end fillets

## Model and FT-1

- Bounding box 171.3 × 170.0 × 45.0 mm, volume 99.3 cm³ (823.4 g in Haynes 282 by handbook density; 265.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.244x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis z, height 45.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 45.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0882 (up axis y, height 170.0 mm)
- Fine features: smallest wall 0.122 mm at 0.244 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.235 mm at 0.244 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 50 x 40 mm piece of the pin field with its ribs (4.1 mm tall), full size on T3

## Printing it on FT-1

The panel is 170 mm square, too big for FT-1. A full-size 50 x 40 mm piece of the pin field with both 0.5 mm plates and
the back ribs fits T3 (4.1 mm tall): about 500 pins of 1.2 mm with 0.96 mm gaps in a 2.1 mm channel, open on all four
cut faces for powder removal, and the thin flux plate's flatness. (A piece up to 100 x 45 mm also fits T3, but its cut
is much heavier to compute.)
