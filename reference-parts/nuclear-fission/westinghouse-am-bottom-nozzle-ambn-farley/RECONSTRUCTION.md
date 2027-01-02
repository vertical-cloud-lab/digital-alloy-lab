# Additively manufactured debris-filtering bottom nozzle, Alloy 718 (Westinghouse AMBN, Farley lead use assemblies): reconstruction

Bottom end fitting of a 17x17 PWR fuel assembly: seats the assembly on the lower core plate, takes the guide-thimble screws, spreads the coolant flow into the rod bundle and, with its printed mesh, stops debris before it can fret the fuel rods (S2, S7).

Catalog row `westinghouse-am-bottom-nozzle-ambn-farley` in [`../catalog.md`](../catalog.md). Process LPBF (likely; Westinghouse prints Alloy 718 on an EOS M 290, S7), material Alloy 718. **Fidelity C**: The envelope (8.426 in square, S8), the 17 x 17 cell grid on the 12.598 mm pitch (S5) and the 25 bosses at the guide-thimble and instrument positions are fixed by public data and match Westinghouse's photo (S3); cell openings and corners are scaled from the photo against the pitch. The height, legs and skirt are typical-nozzle estimates and the fine mesh is drawn as a coarse 2 x 2 sub-grid.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-am-bottom-nozzle-ambn-farley.step`](westinghouse-am-bottom-nozzle-ambn-farley.step), [`westinghouse-am-bottom-nozzle-ambn-farley.stl`](westinghouse-am-bottom-nozzle-ambn-farley.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Westinghouse's Additive Manufacturing Innovation Improves Safety and Efficiency in Operating Nuclear Reactors (copy in WNE 2025 innovation awards)](https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20WH1.pdf.coredownload.604566037.pdf) (Westinghouse Electric Company, 2024-06-26) | copyrighted, cited only | four LTAs at Farley Q1 2024; 65% -> 96% debris resistance; photo of AM bottom nozzle |
| S2 | [Additively Manufactured Bottom Nozzle (AMBN) flysheet v4](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf) (Westinghouse Electric Company, 2025) | copyrighted, cited only | Alloy 718, dual mesh, lowered skirt, 13x smaller particles, 8 LUAs, PIE fall 2025, 10 CFR 50.59, MIT irradiation |
| S3 | [Fuel assemblies with 3D-printed bottom nozzles tested](https://world-nuclear-news.org/articles/fuel-assemblies-with-3d-printed-bottom-nozzles-tes) (World Nuclear News, 2024-06-27) | copyrighted, cited only | photo of the AM bottom nozzle (Westinghouse image) |
| S4 | [US 11,120,918 B2, Nuclear fuel assembly debris filtering bottom nozzle](https://patents.google.com/patent/US11120918B2/en) (Westinghouse Electric Co LLC, 2021-09-14) | US patent (public domain drawings) | FIGS. 4-13 fine-mesh spire filter, spring members; dimension ranges in the description; DMLM Inconel example |
| S5 | [BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)](https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/9/643/files/2024/07/BEAVRS_2.0.2_spec.pdf) (MIT Computational Reactor Physics Group, 2018) | copyrighted, cited only | 17x17 lattice: assembly pitch 21.50364 cm, pin pitch 1.25984 cm, guide tube radii 0.56134/0.60198 cm; Fig. 32: bottom of fuel rod 35.0 cm, bottom of support plate 20.0 cm (nozzle + lower core plate lumped); Fig. 14 guide tube map |
| S6 | [Westinghouse AM Thimble Plugging Device / Advanced Debris Filtering Bottom Nozzle Implementation Process (US NRC Workshop on Advanced Manufacturing), ADAMS ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf) (Westinghouse Electric Company (Non-Proprietary Class 3) / US NRC, 2020-12) | copyrighted, cited only | TPD selected Dec 2014; form-fit-function equivalence; 10 CFR 50.59; MIT-reactor irradiated AM 316 SS and Alloy 718 tensile specimens (~50 each, RT and 572 F); autoclave 2016-2018; three confirmatory builds; axial pull, lateral bending, baseplate weld tests; dye penetrant; 50x microstructure; density; ASTM E8 bars; PIE plan; AM ADFBN LTA plan (4 to 8) with GSI-191 |
| S7 | [Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) (Westinghouse Electric Company / US NRC, 2023-10) | copyrighted, cited only | EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests |
| S8 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | Table 4.1-1: 17x17 rod pitch 0.496 in, overall assembly dimensions 8.426 x 8.426 in, system pressure 2250 psia, inlet temperatures (AP1000 535.0 F, typical XL plant 561.2 F); section 4.1 text on bottom nozzle, top nozzle and thimble plugs |
| S9 | [US 4,900,507 A, Nuclear fuel assembly debris filter bottom nozzle](https://patents.google.com/patent/US4900507A/en) (Westinghouse Electric Corp., 1990-02-13) | US patent (public domain drawings) | conventional DFBN (FIGS. 1-3 of US 11,120,918 cite it): flow holes ~0.190 +-0.008 in diameter at ~16 per square inch with ~0.140 in long 12-15 deg inlet chamfers; earlier nozzles used 0.25 and 0.50 in holes |
| S10 | [US 12,683,033 B2, Debris filtering arrangement for nuclear fuel assembly bottom nozzle and bottom nozzle including same](https://patents.google.com/patent/US12683033B2/en) (Westinghouse Electric Co LLC, 2026-07-14) | US patent (public domain drawings) | fine-mesh spire filters housed inside the nozzle body; double nested filter layers (120, 220) spaced ~0.050-0.25 in; spire height h2 0.250-0.600 in; lattice width 0.005-0.075 in, thickness 0.010-0.100 in; apertures stop 0.040-0.100 in debris; venturi holes 0.020-0.200 in; conventional DFBN passes debris below ~0.200 in; embodiments made by direct metal laser melting |
| S11 | [US 12,531,164 B2, Bottom nozzle with internal debris filter](https://patents.google.com/patent/US12531164B2/en) (Westinghouse Electric Co LLC, 2026-01-20) | US patent (public domain drawings) | venturi flow passages with X-shaped filtering ligaments co-formed by AM; ligament thickness T 0.005-0.050 in; passage bore 0.100-0.500 in; stops ~0.08 in debris vs ~0.2 in for the conventional DFBN |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The square envelope, the 17 x 17 cell grid at the BEAVRS pitch and the boss positions (the standard 17x17 guide-thimble map in `nf_common.GT_17x17`) come from public data; Westinghouse's photo (S3, not committed) confirms the layout and gives the cell opening (0.83 of the pitch) and chamfered corners. Below the top grid the model has two thin mesh layers (a 2 x 2 sub-grid per cell, coarser than the real mesh), posts carrying the thimble-screw bosses, a side skirt and four corner legs, the last three sized as a typical bottom nozzle.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 214.02 mm | S8 Table 4.1-1 (17x17 overall assembly dimensions 8.426 in, stated); the AMBN keeps the existing envelope (S7) — nozzle outer width (square) | +-0.3 |
| `pitch` | 12.598 mm | S5 (pin pitch 1.25984 cm, stated); S8 0.496 in — cell pitch = fuel rod pitch | +-0.01 |
| `n_cells` | 17 count | S3 photo (17 x 17 cells) and S5 (17x17 lattice) — cells per side | +-0 |
| `cell_open` | 10.4 mm | S3 photo: square cell opening about 0.83 of the pitch, scaled from the 17-cell row — cell opening (square, rounded corners) | +-0.8 |
| `cell_r` | 2 mm | S3 photo: rounded cell corners — cell corner radius | +-1 |
| `height` | 68 mm | est.: typical Westinghouse 17x17 bottom nozzle; BEAVRS lumps nozzle and lower core plate into 150 mm [S5]; the AMBN keeps the existing envelope (S7) — overall nozzle height including legs | +-15 |
| `top_layer` | 20 mm | est.: depth of the top cell grid that holds the first mesh (S3 photo shows the mesh recessed a few mm) — top filter grid depth | +-8 |
| `mesh_t` | 1 mm | S4: lattice strut width 0.005-0.075 in (0.13-1.9 mm); 1.0 mm drawn — mesh strut width (drawn) | +-0.9 |
| `mesh_open` | 4.5 mm | drawn: a 2 x 2 sub-grid per cell stands in for the fine mesh; S4 gives debris stops of 0.040-0.100 in (1.0-2.5 mm), finer than drawn — drawn mesh opening | +-2 |
| `second_layer_z` | 30 mm | est.: the flysheet calls it dual-mesh filtering (S2); a second sub-grid 10 mm below the first — depth of the second mesh layer below the top face | +-10 |
| `skirt_t` | 5 mm | est.: side skirt wall; the flysheet mentions a lowered side skirt (S2) — side skirt thickness | +-2 |
| `leg` | 30 mm | est.: corner leg (pad) size typical of 17x17 bottom nozzles — corner leg square size | +-8 |
| `leg_h` | 12 mm | est.: legs stand below the skirt so the nozzle seats on the lower core plate — leg height below the skirt | +-6 |
| `pin_hole` | 13 mm | est.: lower core plate alignment-pin hole in two diagonal legs — alignment pin hole diameter | +-3 |
| `chamfer` | 8 mm | S3 photo: chamfered vertical corners — corner chamfer | +-3 |
| `boss_od` | 12.6 mm | S3 photo: guide-thimble bosses fill one cell; S5 guide thimble OD 12.04 mm — guide-thimble boss diameter | +-1 |
| `boss_hole` | 6.5 mm | S3 photo: tapped hole for the thimble screw, about half the boss — thimble screw hole diameter | +-1.5 |
| `boss_h` | 2 mm | S3 photo: bosses stand slightly proud of the grid — boss height above the top face | +-1 |

## What the evidence pins down

- 8.426 in (214.0 mm) square envelope unchanged from the conventional nozzle (S7, S8)
- 17 x 17 cells on the rod pitch with mesh in each cell; bosses at the 24 guide thimbles and the instrument tube (S3 photo, S5)
- Alloy 718 replacing 304 stainless (S2); dual-mesh filtering (S2); same pressure drop as the existing nozzle (S7)

## Still guessed

- height (+-15 mm), skirt and legs
- mesh form, depth and the spacing of the two mesh layers
- boss height and screw-hole size
- **Plausible, not from evidence:** fine filter mesh drawn as two 1 mm sub-grids with 4.5 mm openings (the real mesh stops 1.0-2.5 mm debris, S4)
- **Plausible, not from evidence:** skirt, corner legs, alignment-pin holes and the 68 mm height follow a typical 17x17 bottom nozzle, not the AMBN itself
- **Plausible, not from evidence:** posts under the bosses that carry the thimble screws down through the mesh

## Model and FT-1

- Bounding box 214.0 × 214.0 × 70.0 mm, volume 577.7 cm³ (4731.7 g in Alloy 718 by handbook density; 1542.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.123 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0713 (up axis z, height 70.0 mm)
- Fine features: smallest wall 0.157 mm at 0.157 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.707 mm at 0.157 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 5 x 5-cell corner of the top filter grid with one guide-thimble boss (63 x 63 mm, cut to 47 mm deep and 11 mm tall for T3; or a 3 x 3 patch on D40)

## Printing it on FT-1

The nozzle is 214 mm square: far beyond FT-1. The useful FT-1 piece is a full-size filter patch: 3 x 3 cells with mesh (38 x 38 x 11 mm) on the D40 plate, or a 8 x 3-cell strip on T3. That is exactly the feature that makes the part worth printing: 1-2 mm struts and openings that only powder bed fusion can make, in Alloy 718. Expect the mesh struts to be near FT-1's limits; check powder removal from the closed cells.
