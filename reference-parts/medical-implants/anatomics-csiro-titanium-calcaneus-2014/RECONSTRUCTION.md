# Anatomics / CSIRO titanium calcaneus, 2014 (generic adult heel-bone shape, EBM Ti-6Al-4V): reconstruction

Replaces the heel bone of a patient after a tumor or severe destruction: the Achilles tendon attaches at the back, the talus sits on its upper facets, and the cuboid meets its front face.

Catalog row `anatomics-csiro-titanium-calcaneus-2014` in [`../catalog.md`](../catalog.md). Process EBM (Arcam A1), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions (patient specific); the envelope is a typical adult calcaneus and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `anatomics-csiro-titanium-calcaneus-2014.step`, `anatomics-csiro-titanium-calcaneus-2014.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing a human heel in titanium via 3D printing](https://www.mja.com.au/journal/2015/202/3/manufacturing-human-heel-titanium-3d-printing) (Med J Aust (Barnes), 2015-02-16) | copyrighted, cited only | case report: Ti-6Al-4V powder, EBM on an Arcam A1, custom calcaneus |
| S2 | [3D heel in world first surgery](https://www.csiro.au/en/news/all/news/2014/october/3d-heel-in-world-first-surgery) (CSIRO, 2014-10) | copyrighted, cited only | supporting |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A smooth loft of six elliptical sections from the tuberosity to the anterior process (the tallest one carries the convex posterior facet), closed by ellipsoid caps at the heel and the front; an ellipsoid for the sustentaculum tali; sphere cuts for the concave cuboid face and the seat of the talar head (anterior and middle facets), with the sulcus calcanei as the low ground between seat and facet; then scaled to 80 x 42 x 44 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 80 mm | est.: adult calcaneus length 70-85 mm in published adult anatomy (not in the sources; patient specific) | +-8 |
| `W` | 42 mm | est.: width across the sustentaculum tali, about 38-45 mm in adults | +-5 |
| `H` | 44 mm | est.: height from the plantar tuberosity to the top of the posterior facet, about 40-48 mm | +-5 |
| `tub_h` | 30 mm | est.: height of the posterior tuberosity in the raw model, before scaling to H; its top sits below the posterior facet | +-5 |
| `sust_out` | 10 mm | est.: medial overhang of the sustentaculum tali beyond the body (raw model; adult shelf about 10-12 mm) | +-3 |
| `boehler` | 30 deg | est.: Boehler's angle of the upper outline (normal adult range 20-40 deg) | +-8 |
| `cuboid_r` | 30 mm | est.: radius of the concave cuboid face | +-10 |

## What the evidence pins down

- Ti-6Al-4V powder, electron beam melting on an Arcam A1 (S1)

## Still guessed

- all dimensions and the shape; the porous regions, suture holes and internal structure are not modeled
- **Plausible, not from evidence:** generic calcaneus shape: rounded posterior tuberosity, curved underside rising forward, convex posterior facet, sustentaculum tali shelf, concave seat over the middle and anterior facets, sulcus, concave cuboid face

## Model and FT-1

- Bounding box 80.0 × 41.9 × 44.0 mm, volume 56.2 cm³ (249.2 g in Ti-6Al-4V by handbook density; 150.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.358x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.263 (up axis y, height 41.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.358 (up axis y, height 41.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.257 (up axis z, height 44.0 mm)
- Fine features: none flagged
- Full-size section that fits: An 11 mm thick horizontal slab of the lower body (heel to front), printed flat.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.35x, on D40 (39.8 mm, 15 mm tall). For a full-size piece, print the lower 11 mm slab (heel to front), `print/lower-slab-11mm.stl`, flat on T3.

## Regulatory route

- Regulator: custom-made device (Australia)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 47.8 x 29.9 x 10 | T3 | the bottom 10.9 mm of the calcaneus at full size, printed flat (heel to front) |
