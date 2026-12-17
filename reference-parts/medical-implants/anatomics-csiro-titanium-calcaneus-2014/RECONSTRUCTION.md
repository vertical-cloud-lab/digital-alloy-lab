# Anatomics / CSIRO titanium calcaneus, 2014 (generic adult heel-bone envelope, EBM Ti-6Al-4V): reconstruction

Replaces the heel bone of a patient after a tumor or severe destruction: the Achilles tendon attaches at the back, the talus sits on its upper facets, and the cuboid meets its front face.

Catalog row `anatomics-csiro-titanium-calcaneus-2014` in [`../catalog.md`](../catalog.md). Process EBM (Arcam A1), material Ti-6Al-4V. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `anatomics-csiro-titanium-calcaneus-2014.step`, `anatomics-csiro-titanium-calcaneus-2014.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Manufacturing a human heel in titanium via 3D printing](https://www.mja.com.au/journal/2015/202/3/manufacturing-human-heel-titanium-3d-printing) (Med J Aust (Barnes), 2015-02-16) | copyrighted, cited only | case report: Ti-6Al-4V powder, EBM on an Arcam A1, custom calcaneus |
| S2 | [3D heel in world first surgery](https://www.csiro.au/en/news/all/news/2014/october/3d-heel-in-world-first-surgery) (CSIRO, 2014-10) | copyrighted, cited only | supporting |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Six elliptical sections lofted along the heel-bone axis, a sustentaculum shelf added on the medial side, the sole flattened, then scaled to 80 x 40 x 50 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 80 mm | est.: adult calcaneus length 70-85 mm (anatomy; not in the sources) | +-8 |
| `W` | 40 mm | est.: width at the tuberosity about 40 mm | +-6 |
| `H` | 50 mm | est.: height at the posterior facet 45-55 mm | +-6 |

## What the evidence pins down

- Ti-6Al-4V powder, electron beam melting on an Arcam A1 (S1)

## Still guessed

- all dimensions and the shape; the porous regions and suture holes are not modeled
- **Plausible, not from evidence:** entire shape
- **Plausible, not from evidence:** sustentaculum shelf
- **Plausible, not from evidence:** flat sole

## Model and FT-1

- Bounding box 80.0 × 39.8 × 50.0 mm, volume 77.8 cm³ (344.6 g in Ti-6Al-4V by handbook density; 207.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.377x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.276 (up axis y, height 39.82 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.377 (up axis y, height 39.82 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.247 (up axis z, height 49.98 mm)
- Fine features: none flagged
- Full-size section that fits: A 10 mm thick horizontal slab of the lower body, printed flat.

## Printing it on FT-1

About 80 x 40 x 50 mm: too tall for FT-1 at full size; print at 0.2 scale, or the lower 10 mm slab lying flat.

## Regulatory route

- Regulator: custom-made device (Australia)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 80 x 36.9 x 10.8 | T3 | the bottom 10.9 mm of the calcaneus at full size, printed flat (heel to front) |
