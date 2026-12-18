# Canine trochlear ridge prosthesis (TRP), DMLS Grade 5 titanium, medium-dog size (Nicetto and Longo): reconstruction

Raises a deficient femoral trochlear ridge so the kneecap stays in its groove in a dog with patellar luxation, as an alternative to deepening the groove (S1).

Catalog row `nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 (abstract) gives the use (dogs with patellar luxation, 60 trochleae), Grade 5 titanium on a TRUMPF TruPrint 2000 (search snippets), and a two-part shape (a ridge part and a rectangular press-fit part in the bone; also a search snippet). No dimensions: the 20 mm length, 45 mm curvature, 8 x 5 mm section and the 0.8 mm plate are estimates for a medium dog: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.step`](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.step), [`nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.stl`](nicetto-trumpf-truprint2000-ti64-canine-trochlear-ridge-prosthesis.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Trochlear Ridge Prostheses for Reshaping Femoral Trochlear Ridges in Dogs with Patellar Luxation](https://doi.org/10.1055/s-0043-1776331) (Vet Comp Orthop Traumatol 37(02):98-106 (Nicetto T, Longo F), DOI 10.1055/s-0043-1776331, 2024) | CC BY-NC-ND 4.0 | abstract (read through NCBI E-utilities): workflow, case counts and outcomes; printer, alloy and shape from search snippets of the full text (pages blocked by bot checks); the use, the counts and the two-part idea |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the clinical use and counts; the two-part shape comes from a search snippet of the full text.
2. The ridge part is a trapezoid profile (8 mm base, 2.2 mm crest, 5 mm high) revolved about a 45 mm radius through the
   angle that gives a 20 mm length.
3. The plate is a 14 x 10 x 0.8 mm box centered under the ridge's mid point, reaching 0.4 mm into the wedge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 20 mm | est.: ridge prosthesis length for a medium dog (S1 gives none; patient-specific) | +-8 mm |
| `curv_r` | 45 mm | est.: radius of curvature of the ridge along its length | +-15 mm |
| `base_w` | 8 mm | est.: ridge wedge base width | +-2 mm |
| `top_w` | 2.2 mm | est.: ridge crest width | +-0.8 mm |
| `height` | 5 mm | est.: ridge wedge height above the bone surface | +-2 mm |
| `plate_t` | 0.8 mm | est.: press-fit plate thickness (research note: intraosseous plate thickness) | +-0.3 mm |
| `plate_l` | 14 mm | est.: press-fit plate length along the ridge | +-4 mm |
| `plate_d` | 10 mm | est.: press-fit plate depth into the bone | +-3 mm |

## What the evidence pins down

- a two-part implant: a ridge part and a rectangular press-fit part in the bone (S1, from a search snippet)
- Grade 5 titanium on a TruPrint 2000 (S1, from search snippets)

## Still guessed

- every dimension
- the ridge's curvature and profile
- whether the plate has holes, ribs or a porous surface
- **Plausible, not from evidence:** a curved ridge wedge 20 mm long, 8 mm wide at the base and 5 mm high, with an asymmetric crest
- **Plausible, not from evidence:** a straight rectangular press-fit plate 14 x 10 mm and 0.8 mm thick, centered under the wedge
- **Plausible, not from evidence:** a medium-dog size (each real implant is patient-specific)

## Model and FT-1

- Bounding box 12.0 × 21.1 × 15.0 mm, volume 0.7 cm³ (3.0 g in Ti-6Al-4V by handbook density; 1.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.918 (up axis x, height 11.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.25 (up axis x, height 11.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.952 (up axis z, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole implant, about 12 x 21 x 15 mm, at full size on the D25 sleeve

## Printing it on FT-1

At full size it fits the D25 sleeve. The 0.8 mm plate is above FT-1's 0.40 mm wall limit; print the ridge down with
the plate pointing up, or the plate flat if the thin face needs a test.
