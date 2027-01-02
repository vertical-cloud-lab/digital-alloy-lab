# Tubing hanger protector for a subsea well (Aker Solutions for Aker BP, LPBF): reconstruction

A temporary cap that protects the control interfaces of a subsea tubing hanger while the tubing is run (S1, S2).

Catalog row `aker-solutions-aker-bp-tubing-hanger-protector` in [`../catalog.md`](../catalog.md). Process LPBF from recycled steel powder, material 316L. **Fidelity D**: S1 gives the powder mass (13 kg against 227 kg forged) and the function; no dimension was published, so a thin-walled cap sized to about 13 kg is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aker-solutions-aker-bp-tubing-hanger-protector.step` and `aker-solutions-aker-bp-tubing-hanger-protector.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The resource savings in a 3D printing partnership](https://www.akersolutions.com/news/news-archive/2023/the-resource-savings-in-a-3d-printing-partnership) (Aker Solutions, 2023-09-06) | copyrighted, cited only | 13 kg of steel powder per protector against 227 kg for the forged route; recycled powder from workshop waste; photo of the protector |
| S2 | [Norwegian oil leader 3D prints critical subsea part](https://3dprint.com/303280/norwegian-oil-leader-3d-prints-critical-subsea-part/) (3DPrint.com, 2023-09-22) | copyrighted, cited only | LPBF; the protector shields the tubing hanger's hydraulic and electrical controls during tubing installation; photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 260 mm, 150 mm tall cap in plain CadQuery: 9 mm shell, top plate with a 120 mm opening, six ribs, a bottom rim, two lifting lugs and three windows. Sized only by the 13 kg mass of S1; the printed photo was not scaled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 13 kg | S1 text: 13 kg of powder per protector (taken as the part's mass) | stated |
| `OD` | 260 mm | est.: a cap over the tubing hanger neck, sized so the shell and ribs come to 13 kg; not published | +-35 % |
| `H` | 150 mm | est.: cap height | +-35 % |
| `wall` | 9 mm | est.: shell wall for a printed steel cap | +-35 % |
| `top_t` | 10 mm | est.: top plate thickness | +-35 % |
| `bore` | 120 mm | est.: central opening for the running tool and tubing | +-35 % |
| `eye_d` | 30 mm | est.: lifting eye hole diameter | +-35 % |
| `win_w` | 50 mm | est.: window width for the hydraulic and electrical control-line connections | +-35 % |
| `win_h` | 60 mm | est.: window height | +-35 % |

## What the evidence pins down

- LPBF protector using 13 kg of steel powder versus 227 kg for the forged route; shields the tubing hanger's hydraulic and electrical controls during tubing installation (S1, S2)

## Still guessed

- all dimensions
- the real interface to the hanger
- alloy
- **Plausible, not from evidence:** cylindrical thin-walled cap with a top plate, six ribs, a bottom rim and two lifting lugs
- **Plausible, not from evidence:** three windows for the control-line connections
- **Plausible, not from evidence:** stainless steel as the alloy (S1: steel powder from scrap; conventional protectors are stainless)

## Model and FT-1

- Bounding box 272.0 × 272.0 × 202.0 mm, volume 1519.6 cm³ (12080.9 g in 316L by handbook density; 4057.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0743x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0545 (up axis z, height 201.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0743 (up axis z, height 201.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0743 (up axis z, height 201.99 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm ring segment of the shell and top plate (wall 9 mm, rim) fits T3 for testing thin steel walls; the whole cap at 0.07x fits D40

## Printing it on FT-1

The cap is 260 mm across, too large for FT-1; print a 40 x 11 mm slice of the wall and rim on T3, or the whole at 0.07x on D40.

## Notes

Overlaps the downhole and well-tools thread.
