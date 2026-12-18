# restor3d Veritas reverse shoulder, standard monoblock central-post glenoid baseplate with a 30 mm post, typical 28 mm diameter (AM Ti-6Al-4V, K243643): reconstruction

The scapular half of a reverse total shoulder: the post and peripheral screws fix it in the glenoid, bone grows into its porous back, and it carries the CoCr glenosphere that the humeral insert articulates on.

Catalog row `restor3d-veritas-reverse-shoulder-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing with an integrally printed porous surface (S1, S2; process not named), material Ti-6Al-4V. **Fidelity C**: the modeled baseplate's post length is stated in its GUDID record (S7, 1500-1130: 30 mm) and the screw size in S4, but not the diameter; the baseplate's diameter, thickness and screw pattern are typical values for the class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `restor3d-veritas-reverse-shoulder-system.step`, `restor3d-veritas-reverse-shoulder-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K243643, restor3d Reverse Total Shoulder Arthroplasty System](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243643.pdf) (US FDA (510(k) summary), 2025-05-19) | US-gov public record | the glenoid baseplate and humeral stems are additively manufactured with a porous surface; test list |
| S2 | [510(k) summary K253992, Veritas Reverse Total Shoulder System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253992.pdf) (US FDA (510(k) summary), 2026-05-07) | US-gov public record | the patient-specific baseplate is made the same way, with an integrally built 3D-printed porous surface |
| S3 | [Veritas instructions for use (LBL-50057-02)](https://www.restor3d.com/wp-content/uploads/2026/05/LBL-50057-02-Veritas-IFU.pdf) (restor3d, 2026-05) | copyrighted, cited only | baseplate printed from Ti-6Al-4V (ASTM F2924); central post or central screw; glenosphere taper and security screw |
| S4 | [GUDID records for Veritas rTSA (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"Veritas rTSA") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID 1500-1130 'Monoblock Central Post Baseplate, 30 mm' (post length); 4.75 mm locking and compression screws; glenospheres 32-42 mm |
| S5 | [FDA medical device recall record, Veritas standard glenoid baseplates](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRES/res.cfm?id=221495) (US FDA, 2026) | US-gov public record | peripheral screw holes of the standard baseplates are machined after printing (recall notice) |
| S6 | [510(k) summary K260556, Veritas Shoulder System (hemiarthroplasty line extension)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K260556.pdf) (US FDA (510(k) summary), 2026-07-01) | US-gov public record | later line extension; nothing taken |
| S7 | [GUDID record 1500-1130: Veritas rTSA, Monoblock Central Post Baseplate, 30 mm](https://api.fda.gov/device/udi.json?search=version_or_model_number:%221500-1130%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the modeled baseplate's stated 30 mm, read as its central post length; no diameter stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Disc with a filleted lateral edge, a Morse-type taper boss on top with a central security-screw hole, a slightly tapered central post lofted to a bullet nose, and four axial screw holes with spherical head seats (plain CadQuery). The build checks that holes keep at least 1.5 mm of metal to each other, the boss and the rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_d` | 28 mm | est.: typical reverse-shoulder baseplate diameter; not published (S3, S4) | +-3 |
| `plate_t` | 5 mm | est.: baseplate thickness | +-1.5 |
| `post_len` | 30 mm | S7 GUDID 1500-1130 (stated: Monoblock Central Post Baseplate, 30 mm; read as the post length below the bone face) | exact |
| `post_d` | 8 mm | est.: central post diameter at the plate | +-1.5 |
| `post_tip_d` | 6.5 mm | est.: post diameter at the start of the bullet nose (slight taper) | +-1 |
| `nose_len` | 4 mm | est.: bullet nose length | +-1.5 |
| `screw_n` | 4 count | est.: four peripheral screw holes (typical); S4 lists the 4.75 mm screws but not the count | +-1 |
| `screw_d` | 4.75 mm | S4 (stated: 4.75 mm locking and compression screws) | exact |
| `hole_d` | 5.2 mm | est.: clearance for the 4.75 mm screws | +-0.3 |
| `seat_d` | 6.8 mm | est.: spherical seat for the screw heads in the plate's lateral face | +-1 |
| `seat_depth` | 1.5 mm | est.: depth of the spherical seat | +-0.5 |
| `hole_pcd` | 19 mm | est.: pitch circle of the screw holes (at least 1.5 mm of metal to the rim and the boss) | +-2 |
| `boss_d` | 10 mm | est.: lateral taper boss for the glenosphere's taper lock (S3) | +-2 |
| `boss_h` | 4 mm | est. | +-1.5 |
| `boss_taper` | 3 deg | est.: boss taper half-angle (Morse-type) | +-1 |
| `security_hole_d` | 4 mm | est.: threaded hole for the glenosphere's Ti security screw (S3) | +-1 |

## What the evidence pins down

- printed Ti-6Al-4V baseplate with an integrally built porous surface (S1, S2, S3)
- monoblock central post in 15, 30 and 45 mm (S4); the modeled 1500-1130 is the 30 mm one (S7)
- 4.75 mm peripheral screws (S4)

## Still guessed

- the diameter and thickness
- that the stated 30 mm is the post's length
- post diameter and nose
- screw count, positions and angles
- the glenosphere taper's size
- the porous layer (not published)
- **Plausible, not from evidence:** a 28 mm, 5 mm thick disc
- **Plausible, not from evidence:** an 8 mm central post with a bullet nose
- **Plausible, not from evidence:** four peripheral screw holes with spherical seats
- **Plausible, not from evidence:** a lateral taper boss with a security-screw hole
- **Plausible, not from evidence:** the porous bone face is drawn solid

## Model and FT-1

- Bounding box 28.0 × 28.0 × 39.0 mm, volume 4.0 cm³ (17.6 g in Ti-6Al-4V by handbook density; 10.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.536x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis x, height 27.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.536 (up axis x, height 27.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.518 (up axis y, height 27.99 mm)
- Fine features: none flagged
- Full-size section that fits: the plate and boss with the post cut 5 mm below the bone face (28 mm across, 14 mm tall) fit D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.53x, on D40 (39.8 mm, 15 mm tall). The plate with the root of the post is the piece worth printing at full size: cut the post about 5 mm below the bone face and print it bone face down, the post stub up.

## Regulatory route

- Regulator: FDA 510(k) K243643 (2025-05-19); K253992 (2026-05-07)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/plate-and-post-root-15mm.stl` ([preview](print/plate-and-post-root-15mm.png)) | 28 x 28 x 14.7 | D40 | the baseplate at full size with its central boss and the first 5.7 mm of the post, printed bone face down: the plate's screw seats and the post's root |
