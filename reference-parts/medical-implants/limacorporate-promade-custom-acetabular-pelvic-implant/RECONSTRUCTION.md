# LimaCorporate ProMade custom acetabular and pelvic implant, generic 56 mm flanged cup (EBM Ti-6Al-4V, Trabecular Titanium): reconstruction

A patient-matched cup with flanges that bridges a large acetabular or pelvic defect (revision or tumor surgery): the cup replaces the acetabulum, the flanges are screwed to the remaining ilium, ischium and pubis, and it carries the polyethylene liner for the femoral head.

Catalog row `limacorporate-promade-custom-acetabular-pelvic-implant` in [`../catalog.md`](../catalog.md). Process EBM (S1; Trabecular Titanium regions), material Ti-6Al-4V. **Fidelity D**: the implant is patient specific and no dimensions are published (S1); the flanged cup is a generic case of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-promade-custom-acetabular-pelvic-implant.step`, `limacorporate-promade-custom-acetabular-pelvic-implant.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A review of the design, manufacture, and outcomes of custom total joint replacement implants available in the United States](https://doi.org/10.1016/j.jcot.2024.102354) (J Clin Orthop Trauma 49:102354, 2024-02) | copyrighted, cited only | ProMade point-of-care workflow, EBM Ti-6Al-4V with Trabecular Titanium regions, custom-made and compassionate-use routes; patient-specific acetabular and pelvic implants (no dimensions) |
| S2 | [Clinical and radiographic outcomes of a trabecular titanium acetabular component in hip arthroplasty: results at minimum 5 years follow-up](https://doi.org/10.1186/s12891-015-0822-9) (BMC Musculoskelet Disord, 2015-12) | copyrighted, cited only | clinical series of the off-the-shelf Delta TT cup (context only; no dimensions used) |
| S3 | [Trabecular titanium cups in hip revision surgery: a systematic review](https://doi.org/10.21037/aoj-23-28) (Annals of Joint, 2023-10) | copyrighted, cited only | Trabecular Titanium family porosity about 65 % and mean pore size about 640 um (the lattice); a review paper, values not specific to ProMade |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical cup (medlib.acetabular_shell) with iliac, ischial and pubic flanges made as sectors of a sleeve hanging from the rim, turned outward about the rim tangent onto the bone and trimmed at the face plane, with radial screw holes. All sizes are estimates for a generic case.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 56 mm | est.: typical cup size for a custom pelvic reconstruction (patient specific; no sizes in S1) | +-8 |
| `wall` | 4 mm | est.: overall cup wall (dense plus Trabecular Titanium) | +-1 |
| `n_holes` | 3 count | est.: dome screw holes | +-2 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm cancellous screws | +-0.5 |
| `hole_polar` | 30 deg | est.: dome holes about 30 deg from the pole | +-10 |
| `apex_hole_d` | 6 mm | est.: apical hole | +-1.5 |
| `rim_band` | 4.5 mm | est.: seat for the liner (S1: polyethylene liner machined from bar stock) | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `flange_t` | 3.5 mm | est.: flange thickness | +-1 |
| `iliac_len` | 40 mm | est.: iliac flange length from the rim (patient specific) | +-15 |
| `iliac_span` | 70 deg | est.: angular width of the iliac flange at the rim (about 38 mm) | +-20 |
| `iliac_flare` | 50 deg | est.: iliac flange turned out so it lies about 40 deg below the face plane, on the outer table of the ilium | +-15 |
| `ischial_len` | 28 mm | est.: ischial flange length | +-10 |
| `ischial_span` | 40 deg | est. | +-15 |
| `ischial_flare` | 35 deg | est. | +-15 |
| `pubic_len` | 22 mm | est.: pubic flange length | +-8 |
| `pubic_span` | 30 deg | est. | +-10 |
| `pubic_flare` | 55 deg | est. | +-15 |
| `flange_hole_d` | 6.9 mm | est.: flange screw holes for 6.5 mm screws | +-1.5 |

## What the evidence pins down

- patient-specific EBM Ti-6Al-4V acetabular/pelvic implant with Trabecular Titanium regions (S1)

## Still guessed

- every dimension (each implant is planned from the patient's CT)
- flange layout and screws
- which surfaces are Trabecular Titanium
- the lattice uses Trabecular Titanium family values from a review paper (S3), not ProMade data
- **Plausible, not from evidence:** 56 mm cup and 4 mm wall
- **Plausible, not from evidence:** iliac, ischial and pubic flanges, their sizes, angles and screw holes
- **Plausible, not from evidence:** three dome holes and an apical hole
- **Plausible, not from evidence:** the Trabecular Titanium regions are drawn solid in the envelope; see the lattice section

## Model and FT-1

- Bounding box 78.4 × 104.2 × 30.5 mm, volume 26.5 cm³ (117.4 g in Ti-6Al-4V by handbook density; 70.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.36x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.36 (up axis z, height 30.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.334 (up axis z, height 30.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.194 (up axis z, height 30.53 mm)
- Fine features: smallest wall 0.38 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.137 mm at 0.36 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.64 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.231 mm at 0.36 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the cup's polar cap inside a 35.7 mm circle, 14.9 mm tall, fits D40 at full size

## Printing it on FT-1

The implant does not fit FT-1 at full size. Print the cup's polar cap as a full-size section (the dome inside a 35.7 mm circle and 14.9 mm tall, D40), the iliac flange's screw-hole region as an 11 mm piece on T3, and the lattice coupon (`print/lattice-coupon.stl`).

## Regulatory route

- Regulator: custom-made device / compassionate use

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **hexagonal** (Lima's Trabecular Titanium is a regular cell structure built from hexagonal cells; a hexagonal cell stands in for it, as for the Delta TT cup in this field)
- Sourced pore um: 640 (S3 review: mean pore size of the Trabecular Titanium family (about 640 um); not ProMade data)
- Sourced porosity pct: 65 (S3 review: Trabecular Titanium family porosity (about 65 %); not ProMade data)
- Modeled: cell 1.04 x 1.79 x 1.04 mm, strut 0.381 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 65.6 %, pore size 640 um (mean local thickness), largest sphere 816 um, mean void intercept 656 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [8.0, 8.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); smallest wall 0.381 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.64 mm full size: near FT-1's resolution (< 0.8 mm, est.)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 11.8 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
