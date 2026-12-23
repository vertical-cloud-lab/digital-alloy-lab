# SI-BONE iFuse Bedrock Granite SAI implant 095040BG, 9.5 x 40 mm, open head (Ti-6Al-4V ELI): reconstruction

Placed from the sacrum through the SI joint into the ilium (sacral-alar-iliac trajectory), it anchors a spinal fusion rod construct to the pelvis and fuses the SI joint through its porous sleeve.

Catalog row `si-bone-ifuse-bedrock-granite` in [`../catalog.md`](../catalog.md). Process powder bed fusion (porous sleeve; whole-implant process not stated, S1), material Ti-6Al-4V ELI. **Fidelity B**: the outer diameter and length are stated for one listed implant, GUDID 095040BG (S4); reading the length as the shank below the head, and the head, post and thread form, are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `si-bone-ifuse-bedrock-granite.step`, `si-bone-ifuse-bedrock-granite.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iFuse Bedrock Granite Implant System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222774.pdf) (US FDA, 2022-12-22) | US-gov public record | porous fusion sleeve with threaded length attached to a solid post; 5.5 or 6.0 mm rods; Ti-6Al-4V ELI |
| S2 | [iFuse Bedrock Granite Implant System GUDID records (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22iFuse%20Bedrock%20Granite%20Implant%20System%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | GUDID: 9.5 mm diameter, 40-120 mm lengths, closed-head and open-head versions |
| S3 | [openFDA 510(k) database record for K222774 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K222774%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |
| S4 | [GUDID record 095040BG: 9.5 mm x 40 mm iFuse Bedrock Granite Implant](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22095040BG%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | outer diameter 9.5 mm and length 40 mm of the modeled implant (sterile; GMDN spinal bone screw) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A sawtooth profile revolved about the axis gives the threaded sleeve; a post, a cylindrical head and a rod slot are added; a thin cannula runs through the sleeve.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `major_d` | 9.5 mm | S4 GUDID 095040BG (stated outer diameter) | exact |
| `thread_len` | 40 mm | S4 GUDID 095040BG (stated length; 40 mm is the shortest of 40-120 mm, chosen so the part stays printable; taken as the shank below the head, as labeled bone-screw lengths are, est.) | exact |
| `thread_depth` | 1 mm | est. | +-0.4 |
| `pitch` | 3 mm | est. | +-1 |
| `tip_len` | 5 mm | est. | +-2 |
| `post_d` | 6 mm | est.: solid post above the sleeve | +-1 |
| `neck_len` | 6 mm | est.: post between sleeve and head | +-2 |
| `head_d` | 11.5 mm | est.: tulip head diameter | +-1.5 |
| `head_h` | 11 mm | est. | +-2 |
| `rod_d` | 5.5 mm | S1 (stated rod size 5.5 or 6.0 mm) | exact |
| `cannula_d` | 2 mm | est.: guidewire channel through the sleeve | +-0.5 |

## What the evidence pins down

- 9.5 mm outer diameter and 40 mm length of implant 095040BG (S4); 40-120 mm lengths offered (S2)
- 5.5 or 6.0 mm rods (S1)

## Still guessed

- whether the 40 mm length excludes the head (taken as the shank, est.)
- thread form
- head and post sizes
- pore structure
- whether only the sleeve is printed (S1 does not say)
- **Plausible, not from evidence:** ring teeth in place of the thread
- **Plausible, not from evidence:** tulip head and rod slot sized for a 5.5 mm rod
- **Plausible, not from evidence:** post and neck diameters
- **Plausible, not from evidence:** the sleeve is drawn solid in the envelope; the real one is porous

## Model and FT-1

- Bounding box 11.5 × 11.5 × 57.0 mm, volume 2.9 cm³ (12.9 g in Ti-6Al-4V ELI by handbook density; 7.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.957x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.957 (up axis y, height 11.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.624 (up axis x, height 11.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.362 (up axis x, height 11.5 mm)
- Fine features: none flagged
- Full-size section that fits: end-15mm: the first 15 mm of the threaded sleeve at full size (9.5 x 9.5 x 14.8 mm), standing on a D40 plate; the 11.5 mm head is taller than T3 allows lying down.

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.95x, on T3 (112 x 51 mm, 11 mm tall). At 57 mm overall it is short enough for T3's 112 mm length, but lying down the 11.5 mm tulip head is taller than T3's 11 mm build height, and standing up it is far taller than the 15 mm a D40 or D25 plate allows. Print it at the scale above lying on a T3 plate, or the full-size piece end-15mm (the tip of the threaded sleeve, standing on a D40 plate).

## Regulatory route

- Regulator: FDA 510(k) K222774 (2022-12); K220195 (2022-05)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/end-15mm.stl` ([preview](print/end-15mm.png)) | 9.5 x 9.5 x 14.8 | D40 | the first 14.9 mm of the implant from its z = 0 end at full size, standing on end: the thread or porous sleeve section |
