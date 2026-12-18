# LimaCorporate SMR TT metal back glenoid, Small-R baseplate, 27 mm (est.) with a medium peg (Trabecular Titanium, K161120): reconstruction

The metal back of an anatomic or reverse shoulder glenoid: seated on the scapula's glenoid face, held by the bone-ingrowth peg and screws, it takes the polyethylene insert or glenosphere.

Catalog row `limacorporate-smr-tt-metal-back-glenoid` in [`../catalog.md`](../catalog.md). Process EBM (Trabecular Titanium; S3), material Ti-6Al-4V. **Fidelity D**: no dimensions are published for this baseplate; the 27 mm diameter is transferred from the sibling Augmented 360 S-R baseplate's GUDID record (S5), so the envelope is still an estimate

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `limacorporate-smr-tt-metal-back-glenoid.step`, `limacorporate-smr-tt-metal-back-glenoid.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K191746, SMR TT Augmented Glenoid System](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K191746.pdf) (US FDA (510(k) summary), 2019-11-22) | US-gov public record | TT augmented glenoid: Trabecular Titanium metal back |
| S2 | [510(k) summary K161120, SMR TT Metal Back Glenoid, Bone Graft instruments](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K161120.pdf) (US FDA (510(k) summary), 2017-02-21) | US-gov public record | metal back glenoid with central peg and screws |
| S3 | [510(k) summary K112898 (definition of Trabecular Titanium as EBM)](https://www.accessdata.fda.gov/cdrh_docs/pdf11/K112898.pdf) (US FDA (510(k) summary), 2012-12-21) | US-gov public record | Trabecular Titanium is EBM; Delta TT cup micro-CT values (porosity 72.3 %, pore 841 um, strut 472 um) |
| S4 | [GUDID record 1375.15.605: SMR TT Metal Back Baseplate (Ti6Al4V) - Small R; and 1375.14.652: SMR TT Metal Back Peg (Ti6Al4V) - S-R Medium](https://api.fda.gov/device/udi.json?search=device_description:%22TT+METAL+BACK%22&limit=20) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the modular baseplate-plus-peg build and the sizes (Small-R, Small, Standard; pegs Short to X-Long); the Small-R baseplate with a medium peg is modeled; no dimensions are listed |
| S5 | [GUDID record 1375.15.524: SMR TT Augmented 360 Baseplate S-R +4mm, Dia. 27 mm](https://api.fda.gov/device/udi.json?search=identifiers.id:%2208033390162104%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | 27 mm diameter stated for the S-R baseplate of the sibling Augmented 360, transferred to the TT Metal Back Small-R as an estimate |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Disc baseplate with a cylindrical peg tapering to a bullet nose and two screw holes (superior and inferior); the 27 mm diameter comes from the sibling Augmented 360 S-R record (S5), the rest are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 27 mm | est.: S5 GUDID 1375.15.524 states Dia. 27 mm for the S-R baseplate of the sibling SMR TT Augmented 360; the TT Metal Back Small-R (S4) is taken to share it. It fits inside the glenoid face (about 25-30 mm front to back) | +-2 |
| `plate_t` | 4 mm | est.: baseplate thickness | +-1.5 |
| `peg_d` | 10 mm | est.: central Trabecular Titanium peg diameter (S4 peg for the S-R plate) | +-2 |
| `peg_len` | 15 mm | est.: medium peg length below the plate (S4 lists Short to X-Long) | +-5 |
| `screw_n` | 2 count | est.: two screws, superior and inferior; the count is not published for this baseplate | +-2 |
| `screw_hole_d` | 4.8 mm | est.: clearance for 4.5 mm screws | +-0.5 |
| `screw_pcd` | 18 mm | est.: screw hole pitch circle; keeps about 2 mm of metal to the rim and 1.6 mm to the peg | +-3 |
| `taper_d` | 10 mm | est.: central socket for the insert or glenosphere connector (superior face) | +-3 |

## What the evidence pins down

- metal-back glenoid with a Trabecular Titanium central peg and screws (S1, S2)
- modular baseplate plus peg, sizes Small-R, Small, Standard (S4)
- 27 mm S-R diameter on the sibling baseplate (S5)

## Still guessed

- the diameter (transferred from S5)
- plate thickness, peg and screw sizes
- porous layer thickness
- **Plausible, not from evidence:** 27 mm plate, 4 mm thick, inside a glenoid face about 25-30 mm front to back
- **Plausible, not from evidence:** 10 mm x 15 mm peg with bullet nose
- **Plausible, not from evidence:** two 4.8 mm screw holes, superior and inferior
- **Plausible, not from evidence:** taper socket

## Model and FT-1

- Bounding box 27.0 × 27.0 × 19.0 mm, volume 3.0 cm³ (13.2 g in Ti-6Al-4V by handbook density; 7.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.789x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.579 (up axis z, height 19.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.789 (up axis z, height 19.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.77 (up axis z, height 19.0 mm)
- Fine features: smallest wall 0.371 mm at 0.789 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.663 mm at 0.789 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole plate with the root of the peg, 11 mm tall, fits T3 and D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.78x, on D40 (39.8 mm, 15 mm tall). Lay it plate down with the peg up, or print the plate-and-peg-root-11mm piece (the whole plate with the root of the peg) and the lattice coupon at full size.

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
| `print/plate-and-peg-root-11mm.stl` ([preview](print/plate-and-peg-root-11mm.png)) | 27 x 27 x 10.9 | D40 | the whole baseplate at full size with the root 6.9 mm of its central peg |
