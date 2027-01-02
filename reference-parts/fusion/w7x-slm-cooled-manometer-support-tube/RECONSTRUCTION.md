# Wendelstein 7-X manometer support tube ('plugin') made by SLM with integral cooling pipes (envelope): reconstruction

Holds a neutral-gas pressure gauge about 2 m into a W7-X port; the built-in pipes cool it against plasma radiation.

Catalog row `w7x-slm-cooled-manometer-support-tube` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: S1 states the length, the process and that the tubes carry built-in cooling pipes; the diameter, wall, pipes and material are not published, so the model is an envelope with a plausible pipe layout.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-slm-cooled-manometer-support-tube.step` and `w7x-slm-cooled-manometer-support-tube.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Neutral gas pressure gauges in magnetic confinement fusion: From ASDEX Upgrade/W7-X to ITER/SPARC and beyond (invited) (Rev. Sci. Instrum. 97, 103550)](https://doi.org/10.1063/5.0349923) (Max Planck Institute for Plasma Physics (IPP), 2026-10) | CC BY 4.0 | sec. IV.B: gauges sit in about 2 m long support tubes ('plugins'); some manometer support tubes were made with inherent cooling pipes by selective laser melting; fig. 7b marks water-cooled and uncooled tubes; fig. 8 CAD of a gauge head aligned within +-15 deg of the field |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 2 m tube with two cooling pipes fused along its top, bored through and joined by a cross bore in a block at the gauge end; every size but the length is an estimate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 2000 mm | S1: about 2 m long support tubes | +-200 |
| `od` | 50 mm | est.: support tube outer diameter (not published) | +-20 |
| `wall` | 3 mm | est. | +-1.5 |
| `pipe_od` | 8 mm | est.: integral cooling pipes along the tube (S1 states the pipes, not their size) | +-3 |
| `pipe_id` | 5 mm | est. | +-2 |
| `pipe_ang` | 35 deg | est.: pipes either side of the top line | +-20 |
| `end_t` | 12 mm | est.: closed gauge-end block joining the two pipes | +-5 |

## What the evidence pins down

- about 2 m long support tubes holding W7-X neutral-gas gauges (S1)
- some made with inherent cooling pipes by selective laser melting; installed, water cooled (S1 fig. 7b)

## Still guessed

- everything but the length
- whether the tube was printed whole or in welded sections
- **Plausible, not from evidence:** tube diameter and wall
- **Plausible, not from evidence:** two pipes joined at the gauge end
- **Plausible, not from evidence:** the material (316L assumed; not stated)

## Model and FT-1

- Bounding box 2000.0 × 50.0 × 51.9 mm, volume 995.7 cm³ (7915.6 g in 316L by handbook density; 2658.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0577x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0577 (up axis z, height 51.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0179 (up axis z, height 51.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0104 (up axis z, height 51.91 mm)
- Fine features: smallest wall 0.173 mm at 0.0577 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.288 mm at 0.0577 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: none (envelope only)

## Printing it on FT-1

None useful: the geometry is an envelope. Print nothing from this part until a drawing is found.
