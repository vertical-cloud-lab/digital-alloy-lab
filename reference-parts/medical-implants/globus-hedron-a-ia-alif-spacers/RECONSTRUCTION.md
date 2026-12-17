# Globus HEDRON A ALIF spacer, 24 x 35 mm, 13 mm, 8 deg (AM Ti-6Al-4V ELI): reconstruction

Placed from the front of the abdomen into the lower lumbar disc space (anterior lumbar interbody fusion); the IA version carries integrated anchors. It carries the spine's compression load while the vertebrae fuse.

Catalog row `globus-hedron-a-ia-alif-spacers` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V ELI. **Fidelity B**: 24 x 35 mm, 13 mm and 8 deg are the stated size-table values (S1); the window, teeth and inserter are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`globus-hedron-a-ia-alif-spacers.step`](globus-hedron-a-ia-alif-spacers.step), [`globus-hedron-a-ia-alif-spacers.stl`](globus-hedron-a-ia-alif-spacers.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HEDRON product page (size table)](https://globusmedical.com/hedron) (Globus Medical, 2024) | copyrighted, cited only | size table (HEDRON A 24 x 35 mm, 13 mm, 8 deg), porosity, pores |
| S2 | [HEDRON Lumbar Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191391.pdf) (US FDA, 2019-09-18) | US-gov public record | 510(k) summary |
| S3 | [HEDRON Cervical Spacers 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191243.pdf) (US FDA, 2019-09-17) | US-gov public record | 510(k) summary |
| S4 | [HEDRON Cervical/Lumbar Spacers, SABLE 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222270.pdf) (US FDA, 2022-10-21) | US-gov public record | 510(k) summary |
| S5 | [HEDRON IA GUDID record (26x34, 17 mm, 20 degrees)](https://accessgudid.nlm.nih.gov/devices/00193982191665) (US FDA / NLM, 2025) | US-gov public record | depth 26, width 34, height 17, angle 20 |
| S6 | [openFDA 510(k) database record for K191391 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K191391%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

D-shaped outline (flat posterior edge, convex anterior arc, posterior corners rounded 2 mm) cut by a lordotic wedge across the AP depth; central window and teeth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | S1 size table (stated lateral width) | exact |
| `W` | 24 mm | S1 size table (stated AP depth) | exact |
| `H` | 13 mm | S1 size table (stated); taken as the anterior height (est.) | exact |
| `lordosis` | 8 deg | S1 size table (stated) | exact |
| `win_l` | 20 mm | est.: central graft window | +-3 |
| `win_w` | 11 mm | est. | +-2 |
| `tooth_pitch` | 1.6 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `back_r` | 2 mm | est.: the posterior corners of the D outline are rounded in the maker's pictures, not sharp; radius not stated | +-1 |

## What the evidence pins down

- 24 x 35 mm, 13 mm, 8 deg (S1)
- 70 % porosity, 300 um pores (S1)

## Still guessed

- outline shape
- window
- whether 13 mm is the anterior or mean height
- **Plausible, not from evidence:** D-shaped outline with 2 mm rounded posterior corners (est.)
- **Plausible, not from evidence:** single large window
- **Plausible, not from evidence:** teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** porous scaffold drawn solid in the envelope

## Model and FT-1

- Bounding box 35.0 × 24.0 × 13.0 mm, volume 5.0 cm³ (22.0 g in Ti-6Al-4V ELI by handbook density; 13.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.995x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.846 (up axis z, height 13.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.995 (up axis z, height 13.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis z, height 13.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.398 mm at 0.995 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: The lower 10.8 mm of the cage (35 x 24 mm: porous endplate, teeth and window) fits T3 at full size.

## Printing it on FT-1

Does not fit FT-1 whole at full size: laid flat (35 x 24 mm) it is 13 mm tall, over T3's 11 mm, and its footprint needs a 36 mm circle, just over D40's 35.8 mm usable. Print the lower-11mm piece (print/lower-11mm.stl, 35 x 24 x 10.8 mm, full size on T3) and the lattice coupon, or the whole cage at 0.98x on D40.
