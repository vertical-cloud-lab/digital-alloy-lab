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

Union of ellipsoids for the posterior tuberosity, the body, the plantar surface, the anterior process, the convex posterior facet and the sustentaculum tali; sphere cuts for the concave cuboid face and the seat of the talar head, a cylinder cut for the sulcus calcanei; then scaled to 80 x 42 x 44 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 80 mm | est.: adult calcaneus length 70-85 mm in published adult anatomy (not in the sources; patient specific) | +-8 |
| `W` | 42 mm | est.: width across the sustentaculum tali, about 38-45 mm in adults | +-5 |
| `H` | 44 mm | est.: height from the plantar tuberosity to the top of the posterior facet, about 40-48 mm | +-5 |
| `tub_h` | 36 mm | est.: height of the posterior tuberosity (raw model, before scaling) | +-5 |
| `sust_out` | 10 mm | est.: medial overhang of the sustentaculum tali beyond the body (raw model) | +-3 |
| `boehler` | 30 deg | est.: Boehler's angle of the upper outline (normal adult range 20-40 deg) | +-8 |
| `cuboid_r` | 30 mm | est.: radius of the concave cuboid face | +-10 |

## What the evidence pins down

- Ti-6Al-4V powder, electron beam melting on an Arcam A1 (S1)

## Still guessed

- all dimensions and the shape; the porous regions, suture holes and internal structure are not modeled
- **Plausible, not from evidence:** generic calcaneus shape: rounded posterior tuberosity, curved underside rising forward, convex posterior facet, sustentaculum tali shelf, concave seat over the middle and anterior facets, sulcus, concave cuboid face

## Model and FT-1

- Bounding box 80.0 × 42.0 × 43.9 mm, volume 56.3 cm³ (249.4 g in Ti-6Al-4V by handbook density; 150.3 g in AlSi10Mg), valid solid: False.
- **FT-1:** does not fit full size; best is 0.357x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.262 (up axis y, height 41.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.357 (up axis y, height 41.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.247 (up axis z, height 43.93 mm)
- Fine features: none flagged
- Full-size section that fits: An 11 mm thick horizontal slab of the lower body (heel to front), printed flat.

## Printing it on FT-1

PLACEHOLDER

## Regulatory route

- Regulator: custom-made device (Australia)
