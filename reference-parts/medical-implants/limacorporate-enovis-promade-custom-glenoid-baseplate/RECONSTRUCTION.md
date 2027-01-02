# LimaCorporate (Enovis) ProMade custom glenoid baseplate, typical 28 mm with a posterior augment (EBM Ti-6Al-4V): reconstruction

The scapular half of a reverse shoulder: screwed into the glenoid, with its augment filling the patient's bone loss, it carries the glenosphere that the humeral cup articulates on.

Catalog row `limacorporate-enovis-promade-custom-glenoid-baseplate` in [`../catalog.md`](../catalog.md). Process EBM (S1; Trabecular Titanium), material Ti-6Al-4V. **Fidelity D**: the baseplate is patient specific and no dimensions are published (S1); this is a typical part of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-enovis-promade-custom-glenoid-baseplate.step`, `limacorporate-enovis-promade-custom-glenoid-baseplate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A review of the design, manufacture, and outcomes of custom total joint replacement implants available in the United States](https://doi.org/10.1016/j.jcot.2024.102354) (J Clin Orthop Trauma 49:102354, 2024-02) | copyrighted, cited only | ProMade custom implants by LimaCorporate: patient-specific glenoid baseplate, EBM Ti-6Al-4V with Trabecular Titanium, custom-made route; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Disc with a lateral boss, a tapered central peg and a wedge augment (the disc's outline below the plate cut by an inclined plane), with four axial screw holes through plate and augment (plain CadQuery).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 28 mm | est.: typical reverse-shoulder baseplate diameter (patient specific; no sizes in S1) | +-4 |
| `plate_t` | 4 mm | est.: baseplate thickness | +-1 |
| `boss_d` | 11 mm | est.: boss that takes the glenosphere's taper | +-2 |
| `boss_h` | 3 mm | est. | +-1 |
| `peg_d` | 7 mm | est.: central peg | +-1.5 |
| `peg_len` | 15 mm | est.: peg length below the plate | +-5 |
| `hole_d` | 4.6 mm | est.: clearance for 4.5 mm class screws | +-0.6 |
| `hole_r` | 9.5 mm | est.: radius of the four-hole circle | +-1.5 |
| `aug_depth` | 10 mm | est.: greatest depth of the augment at the posterior rim (patient specific) | +-5 |
| `aug_reach` | 1.5 mm | est.: the augment wedge ends 1.5 mm past the center line | +-3 |

## What the evidence pins down

- patient-specific EBM Ti-6Al-4V glenoid baseplate with Trabecular Titanium (S1)

## Still guessed

- every dimension and the augment's shape (patient specific)
- screw count, size and angles
- the glenosphere interface
- the Trabecular Titanium layer (no product values)
- the 23-shoulder outcomes study in the catalog row is known only from a literature-search summary and is unverified
- **Plausible, not from evidence:** 28 mm disc, 4 mm thick, with a glenosphere boss
- **Plausible, not from evidence:** central peg
- **Plausible, not from evidence:** four axial screw holes
- **Plausible, not from evidence:** a posterior wedge augment, 10 mm deep at the rim
- **Plausible, not from evidence:** the Trabecular Titanium bone face is drawn solid

## Model and FT-1

- Bounding box 28.0 × 28.0 × 22.0 mm, volume 4.2 cm³ (18.7 g in Ti-6Al-4V by handbook density; 11.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 21.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.682 (up axis z, height 21.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.682 (up axis z, height 21.99 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and augment with the peg and boss cut off, 14 mm tall, fit D40 at full size

## Printing it on FT-1

The baseplate does not fit FT-1 at full size (the peg and boss make it 22 mm tall). Print the plate and augment with the peg and boss cut off, 14 mm tall and 28 mm across, at full size on D40.

## Regulatory route

- Regulator: custom-made device

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-augment-14mm.stl` ([preview](print/plate-and-augment-14mm.png)) | 28 x 28 x 14 | D40 | the plate and its patient-specific augment at full size, with the peg and boss cut off |
