# LayerWise / Xilloc custom total mandible, adult-size (representative envelope): reconstruction

Replaces the whole lower jaw: it carries the teeth (or dentures), connects to the skull at the condyles and is attached to muscle and soft tissue.

Catalog row `layerwise-xilloc-total-mandible-2012` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting of titanium powder, 33 layers per mm per press), material Ti-6Al-4V. **Fidelity D**: only the mass and layer density are published (S1); the shape is a typical adult mandible, not this patient's

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `layerwise-xilloc-total-mandible-2012.step`, `layerwise-xilloc-total-mandible-2012.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Woman, 83, has world's first lower jaw replacement, in 3D](https://abcnews.go.com/blogs/health/2012/02/07/woman-83-has-worlds-first-lower-jaw-replacement-in-3d) (ABC News, 2012-02-07) | copyrighted, cited only | case, mass 107 g, 33 layers per mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Parabolic arch swept as a 10 mm band and extruded to the body height; flat rami with coronoid, sigmoid notch and condylar neck; capsule condyles. A typical adult envelope, not the patient.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `half_span` | 47 mm | est.: half the bigonial width; adult mandibles are about 90-105 mm across the angles | +-6 |
| `arch_depth` | 72 mm | est.: chin to the line between the angles; adults about 65-80 mm | +-8 |
| `wall` | 10 mm | est.: body thickness (cheek to tongue side) | +-3 |
| `body_h` | 28 mm | est.: body height; adults about 25-33 mm at the chin | +-5 |
| `ramus_w` | 30 mm | est.: minimum front-to-back breadth of the ramus; adults about 28-35 mm | +-5 |
| `ramus_h` | 30 mm | est.: condyle top above the body; ramus height from the angle about 55-60 mm | +-6 |
| `ramus_t` | 7 mm | est.: ramus thickness | +-2 |
| `cond_r` | 5 mm | est.: condyle head radius front to back | +-1.5 |
| `cond_len` | 16 mm | est.: condyle head length side to side | +-3 |

## What the evidence pins down

- mass 107 g, 33 layers per mm (S1)

## Still guessed

- every dimension
- internal structure
- **Plausible, not from evidence:** parabolic body arch of constant height
- **Plausible, not from evidence:** flat rami with a coronoid process, sigmoid notch and condylar neck
- **Plausible, not from evidence:** capsule-shaped condyles
- **Plausible, not from evidence:** no teeth sockets, nerve channels or ceramic coating
- **Plausible, not from evidence:** solid: the envelope would weigh about three times the stated 107 g in Ti-6Al-4V, so most of the real part must be hollow or porous

## Model and FT-1

- Bounding box 119.0 × 98.0 × 61.0 mm, volume 74.7 cm³ (331.0 g in Ti-6Al-4V by handbook density; 199.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.246x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.18 (up axis z, height 61.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.246 (up axis z, height 61.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.158 (up axis z, height 61.0 mm)
- Fine features: smallest wall 0.246 mm at 0.246 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.246 mm at 0.246 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slab of the chin and front body fits T3 at full size

## Printing it on FT-1

Does not fit FT-1 at full size (about 120 mm across the condyles and 61 mm tall). Print the chin (`print/chin-slab-11mm.stl`: the front of the body, 11 mm of its height, flat) at full size, or the whole jaw at about 0.2x.

## Regulatory route

- Regulator: custom-made device (Belgium)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/chin-slab-11mm.stl` ([preview](print/chin-slab-11mm.png)) | 81.8 x 46 x 10.9 | T3 | the chin and front of the jaw at full size, the lower 10.9 mm of the body, flat on its lower border |
