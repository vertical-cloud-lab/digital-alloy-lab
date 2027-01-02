# Core baffle (vygorodka) of the reactor internals, 1 m high fragment made by laser DMD: reconstruction

Core baffle of a VVER reactor's internals: the thick ring that fills the space between the hexagonal core outline and the core barrel, shaping the coolant flow and shielding the vessel; this is a 1 m printed fragment [S1][S2]

Catalog row `rusat-prometey-dmd-vver-toi-core-baffle-fragment` in [`../catalog.md`](../catalog.md). Process laser DED (direct metal deposition, powder), material 08Kh18N10T-type 18Cr-10Ni-Ti stainless steel (7.90 g/cm3 used). **Fidelity D**: The fragment's 1 m height and the printer's 2.2 m x 1 m envelope are stated (S1) and the alloy class is known (S2), but no drawing or photo of the fragment is published. The model is a 60 deg sector of a VVER-type baffle: a thick ring whose inner contour follows the outer assemblies of a 163-assembly hexagonal core (VVER-1000 lattice, est. for VVER-TOI), with vertical cooling channels.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rusat-prometey-dmd-vver-toi-core-baffle-fragment.step`](rusat-prometey-dmd-vver-toi-core-baffle-fragment.step), [`rusat-prometey-dmd-vver-toi-core-baffle-fragment.stl`](rusat-prometey-dmd-vver-toi-core-baffle-fragment.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [New 3D printer will benefit nuclear industry, says Rosatom](https://world-nuclear-news.org/articles/3d-printer-can-print-large-sized-parts-of-reactors) (World Nuclear News, 2023-05-23) | copyrighted, cited only | RusAT DMD printer, 2.2 m x 1 m envelope, 8 t, two robots, 1 m high baffle fragment; photo (RusAT) |
| S2 | [Creating an element of the reactor vessel internals of the VVER by directed metal deposition (DMD) methods](https://doi.org/10.1016/j.matpr.2020.09.090) (NRC Kurchatov Institute - CRISM Prometey, Materials Today: Proceedings 38, 1946-1951, 2020-10-31) | copyrighted, cited only | VVER-TOI baffle chosen for direct laser growth; 18Cr-10Ni-Ti powder; properties studied (abstract) |
| S3 | [V Rosatome vpervye na 3D-printere napechatana detal' dlya yadernogo ob'ekta (press release, Russian)](https://atommedia.online/wp-content/uploads/2024/11/koleso-6-11-10.00.docx) (Rosatom Fuel Division (TVEL), via Atommedia, 2024-11-06) | copyrighted, cited only | VVER-TOI internals baffle among 10 reference parts of different safety classes |
| S4 | [Rosatom 3D-prints first part for use in a nuclear facility](https://world-nuclear-news.org/articles/rosatom-3d-prints-first-part-for-use-in-a-nuclear-facility) (World Nuclear News, 2024-11-06) | copyrighted, cited only | reference parts list (anti-debris filter, VVER-TOI baffle) |
| S5 | [Modelling of residual stresses, radiation swelling and stressed state of in-service WWER-1000 reactor baffle](https://doi.org/10.15407/tpwj2016.04.03) (E.O. Paton Electric Welding Institute (NASU), The Paton Welding Journal 2016 No. 4, 2016) | copyrighted, cited only | Fig. 1 drawing of the WWER-1000 (V-338) baffle central ring section with weld locations; rings welded from forged segments by electroslag welding; metal thickness at the welds 76-79 mm; weld length 814 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

WNN reports a 1 m high baffle fragment printed by RusAT's DMD machine (2.2 m x 1 m envelope, S1); CRISM Prometey chose the VVER-TOI baffle for direct laser growth in 18Cr-10Ni-Ti steel (S2). No fragment geometry is published. The model is a 1 m tall, 60 deg sector of a 3.45 m baffle ring (chord 1.73 m, within the envelope), centered on a corner of the core outline. Its inner contour is cut by hexagonal prisms at every assembly position of a 163-assembly core (rings 0-7 less the six ring-7 corners) on a 236 mm pitch, each 2 mm larger than the 234 mm assembly on every flat. Vertical 20 mm cooling channels are drilled wherever a 10 mm ligament fits, on rows 40 mm apart. The half section is horizontal at mid-height to show the plan contour.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fragment_height` | 1000 mm | S1 (stated as 1 meter high) — fragment height | +-50 |
| `max_fragment_envelope_diameter` | 2200 mm | S1 (printer limit, stated) — max fragment envelope diameter | upper bound |
| `baffle_outer_diameter` | 3450 mm | est.: fits inside a VVER-1000/1200 core barrel of ~3.5 m inner diameter — baffle outer diameter (full ring) | +-150 |
| `cooling_channel_diameter` | 20 mm | est.: vertical coolant channels through the baffle wall — cooling channel diameter | +-10 |
| `ring_wall_thickness_at_segment_welds` | 77.5 mm | S5 (stated 76-79 mm; conventional WWER-1000 baffle, VVER-TOI assumed similar) — ring wall thickness at segment welds (WWER-1000 V-338 baffle) | +-1.5 |
| `ring_height` | 814 mm | S5 (stated weld length 814 mm, read as the ring height, est. meaning) — ring height (weld length of a segment joint, WWER-1000) | +-20 |
| `baffle_radial_wall_thickness_away_from_w` | 200 mm | est.: stepped inner contour; thickest at the polygon corners — baffle radial wall thickness away from welds (max) | +-80 |
| `fa_pitch` | 236 mm | researcher shape notes: VVER-1000-type core lattice pitch 236 mm (est. for VVER-TOI) — fuel assembly lattice pitch | +-2 |
| `fa_flats` | 234 mm | est.: VVER-1000 fuel assembly width across flats (recalled) — fuel assembly width across flats | +-2 |
| `fa_gap` | 2 mm | est.: radial clearance between the outer assemblies and the baffle — assembly-to-baffle gap | +-1.5 |
| `core_rings` | 7 count | est.: 163-assembly VVER core = hexagonal rings 0-7 less the six ring-7 corners — hexagonal rings of assemblies | exact for VVER-1000/1200 |
| `sector_angle` | 60 deg | est.: one 60 deg sector (the core's hexagonal symmetry), chord 1.73 m, inside the printer's 2.2 m envelope (S1) — fragment sector angle | +-20 |
| `channel_ligament` | 10 mm | est.: minimum metal between a cooling channel and any surface — cooling-channel ligament | +-5 |
| `channel_spacing` | 1.5 deg | est.: angular pitch of candidate channel positions on each row — cooling-channel angular pitch | +-0.5 |

## What the evidence pins down

- 1 m high fragment of a reactor-internals baffle printed by DMD (S1); VVER-TOI baffle chosen for direct laser growth (S2)
- 18Cr-10Ni-Ti austenitic stainless powder (S2)
- printer envelope 2.2 m diameter x 1 m height (S1)
- conventional WWER-1000 baffle: rings of forged segments, 76-79 mm thick at the welds, 814 mm long welds (S5)

## Still guessed

- which part of the ring was printed and its angular extent
- outer diameter and inner contour of the VVER-TOI baffle
- cooling-channel layout
- **Plausible, not from evidence:** 60 deg sector centered on a corner of the core outline
- **Plausible, not from evidence:** 3.45 m outer diameter
- **Plausible, not from evidence:** cooling channels (20 mm) placed wherever a 10 mm ligament fits, on rows 40 mm apart in radius
- **Plausible, not from evidence:** VVER-1000 lattice (pitch 236 mm, 234 mm across flats) used for VVER-TOI

## Model and FT-1

- Bounding box 424.0 × 1725.0 × 1000.0 mm, volume 211070.6 cm³ (1667457.7 g in 08Kh18N10T-type 18Cr-10Ni-Ti stainless steel (7.90 g/cm3 used) by handbook density; 563558.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0259x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0259 (up axis x, height 424.05 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.018 (up axis x, height 424.05 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0121 (up axis z, height 1000.0 mm)
- Fine features: smallest channel/hole 0.518 mm at 0.0259 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 108 x 47 x 11 mm slice across the thinnest wall with a cooling channel, on the T3 plate

## Printing it on FT-1

The fragment is about 1.7 m across and 1 m tall (and was made by powder DED, not LPBF): FT-1 can only make a ~0.03x shape model or a full-size slice of the wall with a cooling channel for material comparison.
