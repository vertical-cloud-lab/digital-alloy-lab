# GE Research binder-jet 316L heat-exchanger core (hexagonal, 39.19 mm across flats, about 140 mm long): reconstruction

Heat-exchanger core for the sCO2 power block of a concentrating-solar plant at about 590 C: hexagonal cores of trifurcating 1-2 mm channels, made by binder jetting and sintering (cheaper than LPBF for large cores), are packed 19 to a shell (S1).

Catalog row `ge-research-binder-jet-sco2-recuperator` in [`../catalog.md`](../catalog.md). Process Binder jetting (cured, depowdered, sintered), material 316L. **Fidelity C**: The width (target 39.19 mm, five cores measured) and the 0.75 mm wall are stated in GE's slides (S2); the length is measured from a photo of a core on an inch ruler, and the channel rows from S1's cross-section (scaled to the stated width). The trifurcating splits and merges along the core, the end bosses, ports and plenums are not published and are drawn plausibly or not at all.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-research-binder-jet-sco2-recuperator.step`](ge-research-binder-jet-sco2-recuperator.step), [`ge-research-binder-jet-sco2-recuperator.stl`](ge-research-binder-jet-sco2-recuperator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Binder Jet Additive Manufacturing Process and Material Characterization for High Temperature Heat Exchangers Used in Concentrated Solar Power Applications (Metals 13(3):617)](https://doi.org/10.3390/met13030617) (GE Research, 2023) | CC BY 4.0, except Fig. 2, which is marked as GE copyright (cited and measured only, not copied) | 316L binder-jet cores, 98-98.7% dense after sintering; trifurcating cells with 1-2 mm channels splitting and merging every 1-3 channel diameters; about 590 C cyclic service above 90 bar; Fig. 1b photo of a hexagonal core with end bosses and the 19-core concept; Fig. 2 cross-section of a printed core (measured for the channel rows: in-row period about 2.6 mm, a third-period shift per row, about 15 rows across) |
| S2 | [Novel Binderjet Additive HXs: A Pathway to 5 cents/kWh CSP (Gen3 CSP Summit slides)](https://www.osti.gov/biblio/1900036) (GE Research (OSTI 1900036), 2021-08-23) | copyrighted, cited only | slide 6: width of five printed cores 43a-HX2-1 to -5, measured across three face pairs, target 39.19 mm, averages 38.58-39.49 mm; wall 0.75 mm within target (histogram mean 0.751 mm); holes within +-0.25 mm; overall dimensions within +-5 mm; core sections held 10,000 psi; photo of core 43-HX2-1 on an inch ruler (about 5.5 in long, measured by us) |
| S3 | [Binderjet Additive Manufacturing for Complex Heat Exchanger Geometries (SolarPACES 2020 extended abstract)](https://www.osti.gov/biblio/1900034) (GE Research (OSTI 1900034), 2020) | copyrighted, cited only | design point 260 bar and 588 C; flow passages on the order of 1 mm; 0.355 mm thin-wall variant; eight identical cores printed, 1.44% of the powder left after de-powdering |
| S4 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (slide 6) gives the cores' target width, 39.19 mm across the hexagon (five cores measured 38.58-39.49 mm), and
   0.75 mm walls. Core 43-HX2-1 lies on an inch ruler in the same slide: 5.5 in (140 mm) including its end bosses.
2. S1's cross-section of a printed core (Fig. 2) shows rows of round channels with an in-row period of about 2.6 mm
   and each row shifted a third of a period, about 15 rows across. The model draws 1.8 mm channels in 15 rows 2.45 mm
   apart, which leaves walls of 0.8 mm, close to the stated 0.75 mm.
3. Even rows run from a 3 mm plenum at each end, fed through 12 mm ports in 24 mm end bosses; odd rows stand for the
   second stream and are closed at both ends. The splits and merges every 1-3 diameters (S1) are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `core_af` | 39.19 mm | S2 slide 6 (stated target width; five cores measured 38.58-39.49 mm) | +-1.1 |
| `overall_len` | 140 mm | S2 slide 6 photo, measured: core 43-HX2-1 spans 5.5 in on the ruler | +-7 |
| `wall` | 0.75 mm | S2 slide 6 (stated: 0.75 mm, measured mean 0.751 mm) | +-0.05 |
| `chan_dia` | 1.8 mm | S1 (stated 1-2 mm channels); 1.6-2.0 mm measured in S1 Fig. 2 | +-0.2 |
| `row_period` | 2.6 mm | S1 Fig. 2, measured: in-row period 2.4-2.9 mm | +-0.25 |
| `row_pitch` | 2.45 mm | S1 Fig. 2, measured: row pitch 2.1-2.6 mm, about 15 rows across the core | +-0.25 |
| `row_shift` | 0.333 period | S1 Fig. 2, measured: each row shifted about a third of the period (a three-row repeat) | +-0.05 |
| `boss_dia` | 24 mm | S1 Fig. 1b and S2 photos, rough: about 0.6 of the hexagon's width | +-6 |
| `boss_len` | 10 mm | plausible | +-5 |
| `port_dia` | 12 mm | plausible: bore of the end boss | +-4 |
| `plenum_depth` | 3 mm | plausible: end plenum of the boss-fed stream | +-1.5 |
| `edge_wall` | 1.2 mm | plausible: outer skin | +-0.4 |
| `density` | 98.35 % | S1 (stated 98-98.7% of full density) | +-0.4 |
| `design_p` | 260 bar | S3 (stated design point) | 0 |
| `design_t` | 588 C | S3 (stated design point) | 0 |
| `chan_a` | 83 count | count in this model (boss-fed stream, even rows) | 0 |
| `chan_b` | 90 count | count in this model (second stream, odd rows, ends closed) | 0 |

## What the evidence pins down

- hexagonal cores, target 39.19 mm wide, five measured at 38.58-39.49 mm (S2)
- 0.75 mm walls (S2); 1-2 mm trifurcating channels that split and merge every 1-3 diameters (S1)
- core 43-HX2-1 about 140 mm long with an end boss at each end (S2 photo, measured)
- 316L, 98-98.7% dense after sintering (S1); design point 260 bar and 588 C (S3); core sections held 10,000 psi (S2)

## Still guessed

- the cell shape along the core
- how the two streams enter and leave
- boss and port sizes
- sinter-shrinkage compensation
- **Plausible, not from evidence:** straight 1.8 mm channels in rows (the trifurcating splits and merges every 1-3 diameters are not drawn)
- **Plausible, not from evidence:** even rows fed from 3 mm end plenums behind 24 mm bosses with 12 mm ports; odd rows drawn closed at both ends, since the second stream's manifold is not published
- **Plausible, not from evidence:** a 1.2 mm skin and plain flat faces (the printed cores show rows of bumps over the cells)

## Model and FT-1

- Bounding box 140.0 × 45.3 × 39.2 mm, volume 111.3 cm³ (884.9 g in 316L by handbook density; 297.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.281x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.281 (up axis z, height 39.19 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.252 (up axis z, height 39.19 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.146 (up axis z, height 39.19 mm)
- Fine features: smallest wall 0.211 mm at 0.281 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.505 mm at 0.281 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slice across the core (45.3 x 39.2 mm), full size on the T3 plate

## Printing it on FT-1

The core (140 mm long) exceeds FT-1's beds; an 11 mm slice across it fits T3 at full size and holds about 200 channels of
1.8 mm with 0.8 mm walls, open at both cut faces. 316L is FT-1's second powder, but this part was binder jetted and
sintered: LPBF is a stand-in, and the slice tests the channel and wall sizes, not the trifurcations.
