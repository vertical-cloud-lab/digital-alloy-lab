# LayerWise / Xilloc custom total mandible, adult-size (representative envelope): reconstruction

Replaces the whole lower jaw: it carries the teeth (or dentures), connects to the skull at the condyles and is attached to muscle and soft tissue.

Catalog row `layerwise-xilloc-total-mandible-2012` in [`../catalog.md`](../catalog.md). Process LPBF (laser melting of titanium powder, 33 layers per mm per press), material Ti-6Al-4V. **Fidelity D**: only the mass and layer density are published (S1); the shape is a typical adult mandible, not this patient's

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`layerwise-xilloc-total-mandible-2012.step`](layerwise-xilloc-total-mandible-2012.step), [`layerwise-xilloc-total-mandible-2012.stl`](layerwise-xilloc-total-mandible-2012.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Woman, 83, has world's first lower jaw replacement, in 3D](https://abcnews.go.com/blogs/health/2012/02/07/woman-83-has-worlds-first-lower-jaw-replacement-in-3d) (ABC News, 2012-02-07) | copyrighted, cited only | case, mass 107 g, 33 layers per mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Elliptical ring body, front half only, with straight runs and rectangular rami topped with condyle spheres.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ax` | 40 mm | est.: half outer width of the body at the chin curve; adult male mandible about 100-110 mm bigonial | +-8 |
| `ay` | 36 mm | est.: outer semi-axis front to back of the body arc | +-8 |
| `wall` | 9 mm | est.: body thickness (cheek to tongue side) | +-3 |
| `body_h` | 24 mm | est.: body height at the chin (symphysis); adult about 28-32 mm | +-5 |
| `ramus_len` | 30 mm | est.: ramus front to back width | +-6 |
| `ramus_h` | 45 mm | est.: ramus height above the body | +-8 |
| `ramus_t` | 8 mm | est.: ramus thickness | +-2 |
| `ext` | 30 mm | est.: body straight run behind the arc | +-8 |
| `cond_r` | 6 mm | est.: condyle head radius | +-1.5 |

## What the evidence pins down

- mass 107 g, 33 layers per mm (S1)

## Still guessed

- every dimension
- internal structure
- **Plausible, not from evidence:** elliptical body arc
- **Plausible, not from evidence:** straight rami
- **Plausible, not from evidence:** spherical condyles
- **Plausible, not from evidence:** no teeth sockets or ceramic coating
- **Plausible, not from evidence:** solid; the real part was lighter (107 g) so was partly hollow or lattice

## Model and FT-1

- Bounding box 98.0 × 68.0 × 79.0 mm, volume 65.5 cm³ (290.1 g in Ti-6Al-4V by handbook density; 174.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.221x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.162 (up axis y, height 67.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.221 (up axis y, height 67.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.19 (up axis z, height 79.0 mm)
- Fine features: smallest wall 0.221 mm at 0.221 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.221 mm at 0.221 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 36 mm slice through the chin (body only) fits D40 at full size

## Printing it on FT-1

Does not fit FT-1 at full size (about 62 mm wide at the body, 80 mm tall); print at 50 %.

## Regulatory route

- Regulator: custom-made device (Belgium)
