# RedPoint Better Bunion patient-specific titanium resection guide (typical shape; AM Ti-6Al-4V ELI): reconstruction

Pinned onto the first metatarsal and medial cuneiform during a bunion correction, it guides the saw so the two cuts take out the wedge planned from the patient's CT, then is removed.

Catalog row `redpoint-medical-better-bunion-titanium-psi-guides` in [`../catalog.md`](../catalog.md). Process powder bed fusion (ASTM F3001), material Ti-6Al-4V ELI. **Fidelity D**: each guide is patient specific and S1 gives no dimensions; the envelope is a typical first-ray cutting guide and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `redpoint-medical-better-bunion-titanium-psi-guides.step`, `redpoint-medical-better-bunion-titanium-psi-guides.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K220717, RedPoint Medical's Better Bunion System](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220717.pdf) (US FDA (510(k) summary), 2022-06-09) | US-gov public record | 510(k) summary: single-use patient-specific Ti-6Al-4V ELI (ASTM F3001) guides from CT and the surgeon's prescription, guiding bone cuts such as first-metatarsal hallux valgus correction; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded block with a concave underside cut by a cylinder (the bone stand-in); two 1.0 mm through slots, the second tilted 10 deg, and four 1.7 mm pin holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 35 mm | est.: length along the first ray, spanning the joint (research hints) | +-10 |
| `W` | 15 mm | est.: width across the bone (research hints) | +-5 |
| `H` | 10 mm | est.: height, enough to steer the blade (research hints) | +-4 |
| `slot_w` | 1 mm | est.: slot for a small sagittal saw blade (research hints) | +-0.3 |
| `slot_len` | 11 mm | est.: slot length across the bone, leaving 2 mm side rails | +-3 |
| `slot_gap` | 5 mm | est.: spacing of the two slots at the top face | +-2 |
| `tilt` | 10 deg | est.: tilt of the second slot, which sets the correction wedge | +-6 |
| `pin_d` | 1.7 mm | est.: holes for 1.6 mm pins | +-0.3 |
| `bone_R` | 9 mm | est.: radius of the cylinder standing in for the bone's dorsomedial surface | +-3 |
| `bone_depth` | 3 mm | est.: depth of the concave underside at its center | +-1.5 |

## What the evidence pins down

- single-use patient-specific Ti-6Al-4V ELI guides (ASTM F3001) for foot and ankle osteotomy cuts such as hallux valgus correction (S1)

## Still guessed

- every dimension
- the cuts each guide carries and their angles
- the bone-matched surface
- **Plausible, not from evidence:** block size
- **Plausible, not from evidence:** two slots, one tilted to take out a wedge
- **Plausible, not from evidence:** four pin holes
- **Plausible, not from evidence:** a cylinder in place of the patient's bone surface

## Model and FT-1

- Bounding box 35.0 × 15.0 × 10.0 mm, volume 4.0 cm³ (17.6 g in Ti-6Al-4V ELI by handbook density; 10.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.995 (up axis y, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.578 (up axis y, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole guide, top face down.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print it standing on its flat top face, so both slots build vertically and stay open.

## Regulatory route

- Regulator: FDA 510(k) K220717 (2022-06-09)
