# Patient-specific porous tantalum acetabular block (Paprosky III), about 45 x 35 x 25 mm (estimated envelope): reconstruction

Fills a massive acetabular bone defect in revision hip surgery: screwed to the pelvis, it restores support for the revision cup, which is cemented or pressed against its seat, and bone grows into its porous tantalum.

Catalog row `zhejiang-xiangya-patient-specific-3d-printed-porous-tantalum-blocks` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ta. **Fidelity D**: the blocks are patient-specific and the abstracts (S1, S2) give no dimensions; the envelope and shape are a typical acetabular augment

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `zhejiang-xiangya-patient-specific-3d-printed-porous-tantalum-blocks.step`, `zhejiang-xiangya-patient-specific-3d-printed-porous-tantalum-blocks.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Early effectiveness of patient-specific three-dimensional-printed porous tantalum blocks for hip revision in patients with Paprosky type III massive acetabular bone defects (Shi Y, Zhong G, Aierxiding Abulaiti, et al.)](https://doi.org/10.7507/1002-1892.202605083) (Zhongguo Xiu Fu Chong Jian Wai Ke Za Zhi 40(11):1734-1742, 2026-11-15) | copyrighted, cited only | patient-specific printed porous tantalum blocks for Paprosky III acetabular defects under a revision cup, 17 hips (no dimensions) |
| S2 | [Knee Reconstruction Using 3D-Printed Porous Tantalum Augment in the Treatment of Charcot Joint (Hua L, Lei P, Hu Y)](https://doi.org/10.1111/os.13484) (Orthopaedic Surgery 14(11):3125-3128, 2022-09-02) | open access, cited only | a customized printed tantalum knee augment for a Charcot knee (not modeled) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A box with rounded vertical corners, cut by a sloped plane into a wedge, with a spherical seat for the cup cut into one face and two screw holes through to the bone face, in plain CadQuery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 45 mm | est.: block length along the acetabular rim (patient-specific) | +-15 |
| `W` | 35 mm | est.: block depth from the cup seat to the bone face at its thick end | +-10 |
| `T` | 25 mm | est.: block height (patient-specific) | +-10 |
| `taper_deg` | 12 deg | est.: the bone face slopes so the block thins toward one end, like a wedge augment | +-8 |
| `cup_od` | 62 mm | est.: a revision cup typical of Paprosky III reconstructions (58-66 mm) | +-4 |
| `seat_depth` | 8 mm | est.: depth of the spherical cup seat at its center | +-3 |
| `corner_r` | 5 mm | est.: corner rounding | +-2 |
| `n_screws` | 2 count | est.: augments of this kind take two or three screws | +-1 |
| `hole_d` | 6.5 mm | est.: clearance for 6.5 mm cancellous screws | +-1 |
| `hole_x` | 10 mm | est.: screw holes 10 mm either side of the middle | +-4 |

## What the evidence pins down

- printed porous tantalum blocks fill Paprosky III acetabular defects under a revision cup (S1)

## Still guessed

- the whole shape (patient-specific)
- the screw count and positions
- the lattice
- the knee augment of S2 (not modeled)
- **Plausible, not from evidence:** a wedge block about 45 x 35 x 25 mm
- **Plausible, not from evidence:** spherical seat for a 62 mm revision cup
- **Plausible, not from evidence:** two screw holes
- **Plausible, not from evidence:** the porous tantalum drawn solid

## Model and FT-1

- Bounding box 45.0 × 34.4 × 25.0 mm, volume 27.3 cm³ (452.6 g in Ta by handbook density; 72.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.6x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.44 (up axis z, height 25.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.6 (up axis z, height 25.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.404 (up axis y, height 34.43 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of the block across its screw holes (about 45 x 35 x 11 mm) fits T3 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.60x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: an 11 mm slice across the screw holes, laid flat, which shows the cup seat and the wedge.

## Regulatory route

- Regulator: custom device, clinical case series (China); no registration stated

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/lower-slab-11mm.stl` ([preview](print/lower-slab-11mm.png)) | 45 x 34.4 x 10.8 | T3 | the block's lower 10.9 mm at full size, cut flat: its porous body, the cup seat's edge and the screw holes |
