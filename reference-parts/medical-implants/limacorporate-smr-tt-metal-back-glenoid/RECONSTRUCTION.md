# LimaCorporate SMR TT metal back glenoid, generic 40 mm (Trabecular Titanium, K161120): reconstruction

The metal back of an anatomic or reverse shoulder glenoid: seated on the scapula's glenoid face, held by the bone-ingrowth peg and screws, it takes the polyethylene insert or glenosphere.

Catalog row `limacorporate-smr-tt-metal-back-glenoid` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium; S3), material Ti-6Al-4V. **Fidelity D**: no dimensions are published; a typical baseplate with a central peg and four screws is modeled

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-smr-tt-metal-back-glenoid.step`, `limacorporate-smr-tt-metal-back-glenoid.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K191746, SMR TT Augmented Glenoid System](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191746.pdf) (US FDA (510(k) summary), 2019-11-22) | US-gov public record | TT augmented glenoid: Trabecular Titanium metal back |
| S2 | [510(k) summary K161120, SMR TT Metal Back Glenoid, Bone Graft instruments](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161120.pdf) (US FDA (510(k) summary), 2017-02-21) | US-gov public record | metal back glenoid with central peg and screws |
| S3 | [510(k) summary K112898 (definition of Trabecular Titanium as EBM)](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Trabecular Titanium is EBM; Delta TT cup micro-CT values (porosity 72.3 %, pore 841 um, strut 472 um) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Disc baseplate with a cylindrical peg tapering to a bullet nose and four peripheral screw holes; all sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 40 mm | est.: typical metal-back glenoid baseplate diameter; no value in S1-S3 | +-6 |
| `plate_t` | 4 mm | est.: baseplate thickness | +-1.5 |
| `peg_d` | 12 mm | est.: central peg diameter | +-3 |
| `peg_len` | 18 mm | est.: central peg length below the plate | +-5 |
| `screw_n` | 4 count | est.: four peripheral screws | +-1 |
| `screw_hole_d` | 4.8 mm | est.: clearance for 4.5 mm screws | +-0.5 |
| `screw_pcd` | 28 mm | est.: screw hole pitch circle diameter | +-4 |
| `taper_d` | 12 mm | est.: central socket for the polyethylene insert taper (superior face) | +-3 |

## What the evidence pins down

- metal-back glenoid with a Trabecular Titanium central peg and screws (S1, S2)

## Still guessed

- all dimensions
- porous layer thickness
- **Plausible, not from evidence:** 40 mm plate, 4 mm thick
- **Plausible, not from evidence:** 12 mm x 18 mm peg with bullet nose
- **Plausible, not from evidence:** four 4.8 mm screw holes
- **Plausible, not from evidence:** taper socket

## Model and FT-1

- Bounding box 40.0 × 40.0 × 22.0 mm, volume 6.3 cm³ (28.0 g in Ti-6Al-4V by handbook density; 16.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.682 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.52 (up axis z, height 22.0 mm)
- Fine features: smallest wall 0.32 mm at 0.682 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.573 mm at 0.682 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: none needed; print the whole part at 0.68x on D40

## Printing it on FT-1

Does not fit FT-1 at full size (40 mm wide, 22 mm tall); print at 0.68x on D40 and the full-size lattice coupon.

## Regulatory route

- Regulator: FDA 510(k) K133349 (2014-06-03); K191746 (2019-11-22)

## Lattice (representative unit cell)

The outer envelope above is the reconstruction; the porous structure is represented by one parametric unit cell, solved so its computed porosity and pore size match the sourced values (method in `../_lib/medlib.py`). It is a stand-in with the right numbers, not a copy of the maker's lattice.

![lattice](lattice.png)

- Cell type: **hexagonal** (est.: Trabecular Titanium is hexagon-like in the Delta TT micro-CT; assumed the same here)
- Sourced pore um: 841 (S3 via Delta TT cup micro-CT (est. transfer))
- Sourced strut um: 472 (same)
- Sourced porosity pct: 72.3 (same)
- Sourced porous layer mm: 1.35 (est.: Delta TT lattice layer)
- Modeled: cell 1.3 x 2.25 x 1.3 mm, strut 0.438 mm (cell size from the sourced pore size, strut diameter from the sourced porosity)
- Computed on the model: porosity 70.9 %, pore size 841 um (mean local thickness), largest sphere 1066 um, mean void intercept 867 um
- FT-1 coupon `print/lattice-coupon.stl` (in the release zip): [10.0, 10.0, 4.0] mm, fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall); none flagged

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-peg-root-11mm.stl` ([preview](print/plate-and-peg-root-11mm.png)) | 40 x 40 x 10.9 | T3 | the whole baseplate at full size with the root 6.9 mm of its central peg |
