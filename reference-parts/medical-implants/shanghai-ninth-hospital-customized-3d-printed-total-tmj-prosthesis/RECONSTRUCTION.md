# Shanghai Ninth People's Hospital customized total TMJ prosthesis, printed Ti-6Al-4V mandibular handle, typical adult case (Arcam A1): reconstruction

The mandibular half of a total temporomandibular joint replacement: screwed to the ramus, it replaces the condyle and carries the CoCrMo condylar head that articulates in the polyethylene fossa.

Catalog row `shanghai-ninth-hospital-customized-3d-printed-total-tmj-prosthesis` in [`../catalog.md`](../catalog.md). Process 3D printed on an Arcam A1 (an EBM machine; S1 does not name the process), material Ti-6Al-4V. **Fidelity D**: the handle is patient specific and S1 gives no dimensions; this is a typical adult handle of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `shanghai-ninth-hospital-customized-3d-printed-total-tmj-prosthesis.step`, `shanghai-ninth-hospital-customized-3d-printed-total-tmj-prosthesis.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [An innovative total temporomandibular joint prosthesis with customized design and 3D printing additive fabrication: a prospective clinical study](https://doi.org/10.1186/s12967-018-1759-1) (Zheng J, Chen X, Jiang W, et al.; Journal of Translational Medicine 17:4, 2019-01-03) | CC BY 4.0 | three components (UHMWPE fossa, CoCrMo condylar head on a machine taper, Ti-6Al-4V mandibular handle printed on an Arcam A1, bone face sandblasted); screws to the ramus; figures of the parts, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plate outline (rectangle narrowing to the neck) extruded 3 mm and filleted, a cylindrical neck and a short cone with a chamfered end (the male taper), and six through holes in two staggered columns (plain CadQuery). The build checks 1.5 mm of metal between holes and to the edges.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_len` | 45 mm | est.: handle length along the adult ramus, below the neck | +-8 |
| `plate_w` | 12 mm | est.: handle width | +-3 |
| `plate_t` | 3 mm | est.: handle thickness | +-1 |
| `neck_len` | 8 mm | est.: neck from the plate's top to the taper | +-3 |
| `neck_d` | 7 mm | est.: round neck diameter | +-1.5 |
| `taper_len` | 7 mm | est.: male taper for the CoCrMo condylar head (S1: machine taper) | +-2 |
| `taper_d0` | 6 mm | est.: taper diameter at its base | +-1 |
| `taper_angle` | 3 deg | est.: taper half-angle | +-1.5 |
| `hole_n` | 6 count | est.: screw holes (TMJ handles usually take five to eight) | +-2 |
| `hole_d` | 2.3 mm | est.: clearance for 2.0 mm screws | +-0.3 |
| `hole_pitch` | 6 mm | est.: hole spacing along the plate | +-1.5 |

## What the evidence pins down

- printed Ti-6Al-4V handle (Arcam A1), sandblasted bone face, screwed to the ramus (S1)
- CoCrMo condylar head on a machine taper, UHMWPE fossa (S1, not modeled)

## Still guessed

- every dimension (patient specific)
- the plate's contour on the ramus
- hole count and pattern
- the taper's size
- **Plausible, not from evidence:** a flat 45 x 12 x 3 mm plate along the ramus's posterior border
- **Plausible, not from evidence:** six staggered 2.3 mm screw holes
- **Plausible, not from evidence:** a 7 mm round neck ending in a 3 deg male taper for the condylar head

## Model and FT-1

- Bounding box 12.0 × 7.0 × 60.0 mm, volume 2.0 cm³ (8.8 g in Ti-6Al-4V by handbook density; 5.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.57 (up axis y, height 7.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.596 (up axis x, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.346 (up axis x, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole handle fits FT-1 at full size laid flat

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Lay it flat, bone face down; the round neck and taper then print lying along the bed.

## Regulatory route

- Regulator: custom device in clinical study (ChiCTR-ONC-16009712)
