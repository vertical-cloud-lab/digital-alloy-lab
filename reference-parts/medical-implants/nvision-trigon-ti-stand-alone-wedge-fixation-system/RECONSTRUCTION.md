# Nvision Trigon Ti stand-alone Cotton wedge, 16 x 16 mm, 8 mm (AM titanium): reconstruction

Holds a Cotton (medial cuneiform) or Evans opening-wedge osteotomy open while it fuses, fixed by its own two screws into the bone on either side (stand-alone) or with a plate.

Catalog row `nvision-trigon-ti-stand-alone-wedge-fixation-system` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V. **Fidelity D**: S1 states only footprint and thickness ranges and the screw size; the modeled size is the smallest stated footprint at a thickness inside the range, and the screw layout and window are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nvision-trigon-ti-stand-alone-wedge-fixation-system.step`, `nvision-trigon-ti-stand-alone-wedge-fixation-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K192645, Trigon Ti Stand-Alone Wedge Fixation System](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K192645.pdf) (US FDA (510(k) summary), 2019-12-23) | US-gov public record | 510(k) summary: AM titanium with an organized lattice; footprints 16 x 16 to 20 x 22 mm, thickness 5-12 mm; two 2.5 mm screws 10-20 mm long; rectangular and kidney-shaped footprints |
| S2 | [GUDID record COP-16-16-08: Implant: 16mm x 16mm x 8mm Cotton PEEK HA Wedge (Trigon HA, the PEEK sibling)](https://api.fda.gov/device/udi.json?search=version_or_model_number:%22COP-16-16-08%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | supporting only: the Trigon family lists a 16 x 16 x 8 mm Cotton size (length 16, width 16, depth 8 mm) for its PEEK HA wedge; GUDID has no Trigon Ti wedge records, so the Ti size is not confirmed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.wedge with a central graft window; two inclined 2.7 mm holes with counterbores enter the thick end face and leave through the top and bottom faces.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 16 mm | S1 (stated smallest footprint, 16 x 16 mm); depth along the taper | exact |
| `W` | 16 mm | S1 (stated smallest footprint, 16 x 16 mm) | exact |
| `t_big` | 8 mm | est.: a thickness inside S1's stated 5-12 mm range; the PEEK HA sibling has a 16 x 16 x 8 mm Cotton size (S2) | +-3 |
| `t_small` | 2 mm | est.: thin end of the taper | +-1 |
| `screw_d` | 2.5 mm | S1 (stated): 2.5 mm screws | exact |
| `hole_d` | 2.7 mm | est.: screw clearance hole | +-0.2 |
| `cbore_d` | 4 mm | est.: counterbore for the screw head | +-0.5 |
| `screw_y` | 4 mm | est.: screw holes 4 mm either side of the center line | +-1.5 |
| `screw_angle` | 35 deg | est.: screw angle from the wedge mid-plane, up and down | +-10 |
| `win_l` | 5 mm | est.: graft window, along the taper | +-2 |
| `win_w` | 6 mm | est.: graft window, across | +-2 |
| `corner_r` | 2 mm | est. | +-1 |

## What the evidence pins down

- 16 x 16 mm smallest footprint, 5-12 mm thickness range (S1)
- two 2.5 mm screws (S1)
- additively manufactured titanium with an organized lattice (S1)

## Still guessed

- thickness of this size
- screw trajectory
- window
- lattice cell and pore size
- titanium alloy grade (S1 says titanium; Ti-6Al-4V assumed)
- **Plausible, not from evidence:** 8 mm thick end (inside the stated 5-12 mm) and 2 mm thin end
- **Plausible, not from evidence:** screw-hole positions and angles
- **Plausible, not from evidence:** graft window
- **Plausible, not from evidence:** the organized lattice is drawn solid in the envelope

## Model and FT-1

- Bounding box 16.0 × 16.0 × 8.0 mm, volume 1.1 cm³ (4.7 g in Ti-6Al-4V by handbook density; 2.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.38 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.71 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.992 (up axis z, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, lying on one bone face.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Print the whole wedge lying on one bone face; the window builds straight up and the small inclined screw holes are usually self-supporting.

## Regulatory route

- Regulator: FDA 510(k) K192645 (2019-12-23)
