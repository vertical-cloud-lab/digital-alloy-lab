# W7-X divertor tile cooling specimen: LPBF CuCrZr channel with a gyroid (TPMS) turbulence promoter (100 x 50 x 10 mm gyroid section, hydraulically tested): reconstruction

Test article for a TPMS-cooled CuCrZr heat sink for W7-X divertor tiles: the gyroid raises heat transfer for a given pressure drop, and printing makes it possible.

Catalog row `w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity B**: the gyroid section (100 x 50 x 10 mm), the 25 mm inlet and outlet transitions, the 10 x 10 x 5 mm cell and the 1.2 mm wall are stated in S1's text and fig. 6-7; the shell wall, port size and the gyroid's phase are estimated, and the gyroid is a stair-stepped stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen.step` and `w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design, manufacture, test and simulations of W7-X divertor tiles realized in Additive Manufacturing (MSc thesis, Energy and Nuclear Engineering)](https://webthesis.biblio.polito.it/41052/1/tesi.pdf) (Politecnico di Torino, with IPP Greifswald, 2026) | thesis, cited only | sec. 2.1 and fig. 6: sample 100 mm along the flow, 25 mm empty inlet and outlet sections, 10 mm high, 50 mm wide; fig. 7-8: gyroid from nTop, unit cell 10 x 10 x 5 mm, wall 1.2 mm, shifted so the first channel meets the inlet; fig. 9: the printed CuCrZr sample on its build plate (printed by Fraunhofer IGCV, ref. 29), roughness 30 um, heat treated; sec. 2.2: water at 30 C, 10 bar, nominal 0.5 kg/s (Re about 7000); sec. 2.5.3: JUDITH HHF test at FZJ planned for end 2026, 10-20 MW/m2 in 1 MW/m2 steps, predicted 2.67 bar pressure drop at 0.5 kg/s; sec. 2.5.4 and fig. 23: pressure drop measured at Politecnico di Milano agrees with CFD without a roughness model |
| S2 | [Design of a 10 MW/m2-heat-flux removal system for a W7-X divertor tile using triply periodic minimal surfaces (Case Studies in Thermal Engineering 63, 105405)](https://doi.org/10.1016/j.csite.2024.105405) (Politecnico di Torino, Politecnico di Milano, 2024) | CC BY 4.0 (cited only) | the gyroid tile design the specimen follows (10 x 10 x 5 mm cell), as summarized in S1 sec. 1 and 2.1 |
| S3 | [Tungsten based divertor development for Wendelstein 7-X (Nucl. Mater. Energy 37, 101506)](https://doi.org/10.1016/j.nme.2023.101506) (IPP and partners, 2023) | CC BY 4.0 (cited only) | context: the W7-X tungsten divertor's CuCrZr heat sink, made by LPBF or by diffusion welding of machined plates; 10 MW/m2 steady state design load |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rectangular CuCrZr channel 100 mm long, 50 mm wide and 10 mm high inside a 1.5 mm shell (est.), filled with a sheet gyroid (cell 10 x 10 x 5 mm, so 10 x 5 x 2 cells; 1.2 mm wall from the level set). Lofted 25 mm transitions at each end take the flow from the rectangle to a round 10 mm port with an 8 mm stub (both est.). The gyroid is built in 0.5 mm layers traced from the level set (`_lib/tpms.py`).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `gy_len` | 100 mm | S1 sec. 2.1, fig. 6: 100 mm along the main flow direction (the gyroid section) | +-0 |
| `tr_len` | 25 mm | S1 sec. 2.1, fig. 6: 25 mm empty sections at the inlet and at the outlet | +-0 |
| `ch_h` | 10 mm | S1 sec. 2.1, fig. 6: height 10 mm, read as the gyroid channel (two 5 mm cells) — the drawing does not say whether 10 and 50 mm are inside or outside the shell; inside fits a whole number of cells (10 x 5 x 2) | +-2 |
| `ch_w` | 50 mm | S1 sec. 2.1, fig. 6: width 50 mm, read as the gyroid channel (five 10 mm cells) | +-3 |
| `cell_x` | 10 mm | S1 sec. 2.1: unit cell 10 x 10 x 5 mm (10 mm along the flow) | +-0 |
| `cell_y` | 10 mm | S1 sec. 2.1: unit cell 10 x 10 x 5 mm (10 mm across) | +-0 |
| `cell_z` | 5 mm | S1 sec. 2.1: unit cell 10 x 10 x 5 mm (5 mm in height) | +-0 |
| `gy_wall` | 1.2 mm | S1 sec. 2.1: gyroid wall thickness 1.2 mm (sheet gyroid; level set chosen for a 1.2 mm mean wall) | +-0 |
| `shell` | 1.5 mm | est.: shell wall around the channel (not given; S1 fig. 8 shows a thin shell) | +-0.7 |
| `port_id` | 10 mm | est.: round inlet and outlet bore at the end of each transition (S1 fig. 6, scaled by eye) | +-3 |
| `stub_len` | 8 mm | est.: straight tube stub beyond each transition (S1 fig. 6) | +-4 |
| `layer` | 0.5 mm | modeling step of the stair-stepped gyroid stand-in (not a property of the part) | +-0 |

## What the evidence pins down

- gyroid section 100 mm long, 25 mm inlet and outlet sections, 10 mm high, 50 mm wide (S1 fig. 6)
- gyroid unit cell 10 x 10 x 5 mm with 1.2 mm walls, from nTop (S1 sec. 2.1)
- LPBF CuCrZr printed by Fraunhofer IGCV, roughness 30 um, heat treated for conductivity (S1)
- pressure drop measured at Politecnico di Milano matches CFD without a roughness model (S1 fig. 23)

## Still guessed

- shell thickness and whether 10 and 50 mm are inside or outside the shell
- port diameter
- which cell axis is the 5 mm one (taken as the height, giving two cells through the 10 mm channel)
- how the heated face is closed (S1 fig. 9 shows one large face with the gyroid exposed)
- **Plausible, not from evidence:** 1.5 mm shell around the channel
- **Plausible, not from evidence:** lofted rectangle-to-round transitions ending in 10 mm bores
- **Plausible, not from evidence:** gyroid phase (S1 shifts it so the first channel meets the inlet; not reproduced)
- **Plausible, not from evidence:** the gyroid drawn in 0.5 mm layers

## Model and FT-1

- Bounding box 166.0 × 53.0 × 13.0 mm, volume 51.7 cm³ (459.9 g in CuCrZr by handbook density; 138.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.653x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.653 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.215 (up axis y, height 53.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.125 (up axis y, height 53.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 30 x 30 x 11 mm field of the gyroid on its bottom shell; a 20 x 20 x 13 mm closed column

## Printing it on FT-1

Does not fit FT-1 whole (166 mm with transitions and stubs). Two full-size pieces are cut (print/): a 30 x 30 x 11 mm field of the gyroid on the bottom shell, open at the top (T3), and a 20 x 20 x 13 mm column through the closed channel with both shells (D40). They test 1.2 mm TPMS walls over 10 x 10 x 5 mm cells, the gyroid's unsupported overhangs, a roof printed over the lattice, and powder removal from a closed lattice. Both are glued into single watertight solids (pieces.py).
