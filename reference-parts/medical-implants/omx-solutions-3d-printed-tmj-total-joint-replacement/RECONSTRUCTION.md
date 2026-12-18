# OMX Solutions 3D printed TMJ total joint replacement, condylar component, typical adult case (taken as Ti-6Al-4V): reconstruction

The mandibular half of a total temporomandibular joint replacement: screwed to the ramus, it replaces the condyle, and its head articulates in the fossa component fixed to the skull base.

Catalog row `omx-solutions-3d-printed-tmj-total-joint-replacement` in [`../catalog.md`](../catalog.md). Process 3D printing (S1-S3; process not named), material Ti-6Al-4V. **Fidelity D**: the component is patient matched or custom and the papers read give no dimensions or material; this is a typical condylar component of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `omx-solutions-3d-printed-tmj-total-joint-replacement.step`, `omx-solutions-3d-printed-tmj-total-joint-replacement.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A personalized 3D-printed prosthetic joint replacement for the human temporomandibular joint: From implant design to implantation (Ackland DC, Robinson D, Redhead M, et al.)](https://doi.org/10.1016/j.jmbbm.2017.01.048) (Journal of the Mechanical Behavior of Biomedical Materials 69:404-411, 2017-05) | copyrighted, cited only | personalized 3D printed TMJ prosthesis: design, chewing-load stresses in the condylar component and screws, first implantation |
| S2 | [Design and clinical outcome of a novel 3D-printed prosthetic joint replacement for the human temporomandibular joint (Ackland D, Robinson D, Lee PVS, Dimitroulis G)](https://doi.org/10.1016/j.clinbiomech.2018.05.006) (Clinical Biomechanics 56:52-60, 2018-07) | copyrighted, cited only | condyle geometry studied (neck length, thickness, head shape); 3D printed and implanted |
| S3 | [A new three-dimensional, print-on-demand temporomandibular prosthetic total joint replacement system: Preliminary outcomes (Dimitroulis G, Austin S, Sin Lee PV, Ackland D)](https://doi.org/10.1016/j.jcms.2018.05.028) (Journal of Cranio-Maxillofacial Surgery 46(8):1192-1198, 2018-08) | copyrighted, cited only | 50 devices in 38 patients; patient-matched (80 %) or fully customized (20 %); screws placed to avoid the mandibular nerve |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plate outline (straight posterior border, widening forward toward the angle) extruded 3 mm and filleted; a cylindrical neck and a sphere for the head; seven through holes (plain CadQuery). The build checks 1.5 mm of metal between holes and to the posterior border.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_len` | 55 mm | est.: ramus plate length below the neck | +-10 |
| `plate_t` | 3 mm | est.: plate thickness | +-1 |
| `w_bottom` | 16 mm | est.: plate width near the angle of the mandible | +-4 |
| `w_top` | 9 mm | est.: plate width under the neck | +-2 |
| `neck_len` | 9 mm | est.: neck length (S2 studied it as a design variable) | +-3 |
| `neck_d` | 6 mm | est.: neck diameter | +-1.5 |
| `head_d` | 9 mm | est.: condylar head diameter | +-2 |
| `hole_n` | 7 count | est.: screw holes | +-2 |
| `hole_d` | 2.2 mm | est.: clearance for 2.0 mm screws | +-0.3 |

## What the evidence pins down

- 3D printed, patient-matched or custom TMJ prosthesis with a condylar component screwed to the ramus (S1, S3)
- screws placed to avoid the mandibular nerve (S3)
- neck length, thickness and head shape are design variables (S2)

## Still guessed

- every dimension and the material
- the head's shape (S2 studied sphericity)
- hole count and positions
- whether the head is integral or a separate part
- **Plausible, not from evidence:** a 55 mm ramus plate, 3 mm thick, widening from 9 to 16 mm toward the angle
- **Plausible, not from evidence:** seven 2.2 mm screw holes kept toward the posterior border
- **Plausible, not from evidence:** a 6 mm neck and an integral 9 mm round condylar head
- **Plausible, not from evidence:** the alloy (Ti-6Al-4V is the usual choice; not named in the abstracts)

## Model and FT-1

- Bounding box 15.4 × 9.0 × 72.0 mm, volume 2.4 cm³ (10.6 g in Ti-6Al-4V by handbook density; 6.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.23 (up axis y, height 8.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.497 (up axis x, height 15.43 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.289 (up axis x, height 15.43 mm)
- Fine features: none flagged
- Full-size section that fits: the plate alone, without the neck and head, fits T3 at full size laid flat

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it flat, bone face down; the neck and head then print lying along the bed, and the head needs support under it.

## Regulatory route

- Regulator: Australia (TGA/ARTG status not verified in a primary source)
