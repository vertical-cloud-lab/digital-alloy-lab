# KLS Martin IPS Distraction, representative pair of patient-specific mandibular distraction footplates (Ti-6Al-4V, printed route; K220050): reconstruction

Anchors a stock distractor to the jaw for distraction osteogenesis: one footplate is screwed to the bone each side of the osteotomy, and the distractor body welded between them is turned daily to lengthen the bone.

Catalog row `kls-martin-ips-distraction` in [`../catalog.md`](../catalog.md). Process additive manufacturing (one of S1's two routes; process not named), material Ti-6Al-4V. **Fidelity D**: S1 states only the thickness range, materials and screw sizes; the footplates are patient specific and their outline, size and holes are typical values

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kls-martin-ips-distraction.step`, `kls-martin-ips-distraction.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K220050, KLS Martin IPS Distraction](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220050.pdf) (US FDA (510(k) summary), 2022-08-11) | US-gov public record | patient-specific footplates attached to cleared distractor bodies; 0.6-10 mm thick; additive or subtractive, CP Ti (F67) or Ti-6Al-4V (F136); screws 1.0-2.3 mm; weld strength of the Ti alloy footplate to body tested |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Each footplate is medlib.curved_plate (a rounded-rectangle outline cut from a 1.5 mm spherical shell on a 60 mm radius, with four screw holes) plus a chamfered weld tab on its inner end; the second plate is the first mirrored across the osteotomy (plain CadQuery). The build checks 1.5 mm of metal between holes and to the edges and tab.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_t` | 1.5 mm | est.: footplate thickness, inside S1's stated 0.6-10 mm range | +-0.8 |
| `plate_len` | 25 mm | est.: footplate length along the distraction vector | +-10 |
| `plate_w` | 11 mm | est.: footplate width | +-4 |
| `corner_r` | 3 mm | est.: corner radius | +-1.5 |
| `contour_R` | 60 mm | est.: radius of the bone surface the footplate is contoured to (patient specific) | +-25 |
| `screw_d` | 2 mm | S1 (stated range 1.0-2.3 mm); 2.0 mm chosen | chosen in 1.0-2.3 |
| `hole_d` | 2.1 mm | est.: clearance for the 2.0 mm screws | +-0.2 |
| `holes` | 4 count | est.: four screws per footplate | +-2 |
| `gap` | 7 mm | est.: space between the footplates' inner ends across the osteotomy at the start of distraction | +-4 |
| `tab_len` | 8 mm | est.: tab where the distractor body is welded (S1) | +-3 |
| `tab_w` | 5 mm | est. | +-1.5 |
| `tab_h` | 3 mm | est. | +-1 |

## What the evidence pins down

- patient-specific footplates attached to cleared KLS Martin distractor bodies (S1)
- 0.6-10 mm thickness range (S1)
- CP Ti or Ti-6Al-4V, additive or subtractive (S1)
- screws 1.0-2.3 mm (S1)

## Still guessed

- every outline dimension and the contour (patient specific)
- hole count and pattern
- the weld interface's shape
- which cases are printed rather than machined
- **Plausible, not from evidence:** two separate 25 x 11 mm footplates, 1.5 mm thick, 7 mm apart across the osteotomy
- **Plausible, not from evidence:** contoured on a 60 mm sphere
- **Plausible, not from evidence:** four 2.1 mm holes each, zigzagged
- **Plausible, not from evidence:** a weld tab on each inner end for the distractor body

## Model and FT-1

- Bounding box 57.0 × 11.1 × 5.9 mm, volume 1.1 cm³ (4.7 g in Ti-6Al-4V by handbook density; 2.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.86 (up axis z, height 5.92 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.628 (up axis y, height 11.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.365 (up axis y, height 11.09 mm)
- Fine features: none flagged
- Full-size section that fits: both footplates fit FT-1 at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the two footplates bone face down, tabs up; the shallow contour needs no support.

## Regulatory route

- Regulator: FDA 510(k) K220050 (2022-08-11)
