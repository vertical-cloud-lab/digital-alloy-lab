# restor3d TIDAL fusion cage for TTC fusion, typical 40 x 30 mm cylinder (AM Ti-6Al-4V, K242356): reconstruction

Fills a large bone void between the tibia, talus and calcaneus in a salvage hindfoot fusion (after a failed ankle fusion or replacement); the TTC nail passes through its central hole, and the graft packed into it and its porous body fuse the three bones.

Catalog row `restor3d-tidal-fusion-cage-ttc` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additive manufacturing; laser or electron beam not named), material Ti-6Al-4V. **Fidelity D**: S1 states the central nail hole and the porous, graft-filled design but no sizes; the cylinder is a typical part of the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-tidal-fusion-cage-ttc.step`, `restor3d-tidal-fusion-cage-ttc.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [TIDAL Fusion Cage System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242356.pdf) (US FDA, 2025-03-24) | US-gov public record | porous Ti-6Al-4V cage, additive, with a central clearance hole for the TTC nail; varying shapes, heights and diameters (no numbers); DynaNail TTC and 4WEB Ankle Truss predicates |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Chamfered cylinder with a central nail hole, axial graft channels and radial windows to the nail hole (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 40 mm | est.: diameter of a cage filling a talar or tibiotalar void; no sizes in S1 | +-10 |
| `H` | 30 mm | est.: cage height | +-10 |
| `nail_hole` | 12 mm | est.: clearance hole for the TTC nail (S1 states the hole, not its size) | +-2 |
| `chamfer` | 1.5 mm | est.: edge chamfer | +-1 |
| `n_channels` | 6 count | est.: axial graft channels around the nail hole | +-3 |
| `channel_d` | 5 mm | est. | +-2 |
| `channel_r` | 13.5 mm | est.: radius of the channel circle | +-3 |
| `n_windows` | 6 count | est.: radial windows for graft packing | +-3 |
| `window_w` | 5 mm | est.: leaves a 1.75 mm web beside the graft channels | +-2 |
| `window_h` | 12 mm | est. | +-4 |

## What the evidence pins down

- porous Ti-6Al-4V cage with a central clearance hole for a TTC nail (S1)

## Still guessed

- shape (S1: varying shapes), diameter and height
- nail hole size
- porous structure
- graft openings
- **Plausible, not from evidence:** cylindrical shape, 40 mm across and 30 mm tall
- **Plausible, not from evidence:** 12 mm nail hole
- **Plausible, not from evidence:** six axial graft channels and six radial windows
- **Plausible, not from evidence:** the porous body is drawn solid

## Model and FT-1

- Bounding box 40.0 × 40.0 × 30.0 mm, volume 25.9 cm³ (114.5 g in Ti-6Al-4V by handbook density; 69.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.367 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.5 (up axis z, height 30.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm thick mid-height slab (40 x 40 mm footprint) fits T3 at full size

## Printing it on FT-1

The cage does not fit FT-1 at full size (40 x 30 mm). Print an 11 mm slab through its middle at full size on T3 (40 x 40 mm footprint): the nail hole, the graft channels and a window row.

## Regulatory route

- Regulator: FDA 510(k) K242356 (2025-03-24)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/mid-slab-11mm.stl` ([preview](print/mid-slab-11mm.png)) | 39.9 x 40 x 10.9 | T3 | an 11 mm mid-height slab of the fusion cage at full size: the nail bore, windows and webs |
