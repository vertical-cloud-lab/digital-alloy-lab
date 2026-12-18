# ITER first-wall beam mock-up, SLM and EBM in 316L(N)-IG (grade C): reconstruction

Backbone of an ITER first-wall panel: carries the fingers and their cooling water.

Catalog row `iter-first-wall-beam-slm-ebm-316ln-mockups` in [`../catalog.md`](../catalog.md). Process LPBF and EB-PBF, material 316L. **Fidelity C**: S1's fig. 10 states the overall dimensions on the CAD view (163 x 161 x 279 mm) and photographs the part from several sides; the features are scaled from photo (b) and the CAD view against those dimensions. Depths and internal routing are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `iter-first-wall-beam-slm-ebm-316ln-mockups.step` and `iter-first-wall-beam-slm-ebm-316ln-mockups.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing of ITER first wall panel parts by two approaches: selective laser melting and electron beam melting (Fusion Eng. Des. 116, 24-33)](https://doi.org/10.1016/j.fusengdes.2017.01.032) (Stockholm University, Mid Sweden University and partners, 2017) | copyrighted, cited only (text not read: the repository record sits behind a bot check; figures read from the publisher's image files, not redistributed) | fig. 10: overall dimensions on the CAD view and photos of the SLM and EBM builds; fig. 11: overhang section |
| S2 | [F4E's collaboration for 3D printing develops technology and stimulates industry](https://fusionforenergy.europa.eu/news/f4es-collaboration-for-3d-printing-develops-technology-and-stimulates-industry) (Fusion for Energy, 2018-01-03) | copyrighted, cited only | mock-ups about 20 x 20 x 30 cm; EBM corner mock-up photo; densities |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 279 mm tall body, 89 x 149 mm, under a 43 mm top bar that spans the full 163 mm and overhangs the body by 74 mm, as photo (b) shows and the support block in photo (a) confirms. The bar and a ridge stand 12 mm proud of the front face, so the depth is 161 mm. Scaled from photo (b) against the 279 and 163 mm dimensions, the front face carries, top to bottom: a 46 x 23 mm window, a concave groove 48 mm tall, a 46 x 21 mm window, a 24 mm ridge with two ring grooves, and an 81 mm pocket holding an 18 x 37 mm rectangular nozzle. The top face has a 60 x 45 mm pocket, its floor sloping at fig. 11's 31.5 degrees, a 50 x 12 mm slot and the valley along the bar. Under the overhang, the side face has a 30 mm opening and a row of four small holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 163 mm | S1 fig. 10d: 163 mm along the top bar | +-0 |
| `depth` | 161 mm | S1 fig. 10d: 161 mm | +-0 |
| `height` | 279 mm | S1 fig. 10d: 279 mm, the build height in fig. 10a | +-0 |
| `body_w` | 89 mm | S1 fig. 10b, scaled against the 163 mm bar: width of the body under it | +-8 |
| `bar_h` | 43 mm | S1 fig. 10b, scaled against the 279 mm height | +-5 |
| `bar_d` | 55 mm | S1 fig. 10a, scaled: depth of the top bar | +-10 |
| `valley_r` | 20 mm | S1 fig. 10a: concave valley along the top of the bar, radius scaled | +-6 |
| `front_set` | 12 mm | S1 fig. 10b: the bar and the ridge stand proud of the front face (est. from the shading) | +-6 |
| `win_w` | 46 mm | S1 fig. 10b, scaled: width of the two windows and the bottom pocket | +-5 |
| `win1_z` | 210 mm | S1 fig. 10b, scaled: bottom of the upper window (23 mm tall, just under the bar) | +-8 |
| `win2_z` | 118 mm | S1 fig. 10b, scaled: bottom of the middle window (21 mm tall) | +-8 |
| `win_depth` | 60 mm | est.: window and pocket depth (dark in the photo) | +-25 |
| `groove_z` | 180 mm | S1 fig. 10b, scaled: center of the concave groove (48 mm tall) | +-8 |
| `groove_r` | 30 mm | S1 fig. 10b, scaled from its 48 mm height and about 9 mm depth | +-8 |
| `ridge_z` | 103 mm | S1 fig. 10b, scaled: center of the convex ridge (24 mm tall) | +-6 |
| `pocket_h` | 81 mm | S1 fig. 10b, scaled: bottom pocket height, from 3 mm above the base | +-8 |
| `nozzle` | 18 mm | S1 fig. 10b, scaled: the rectangular nozzle in the bottom pocket (18 x 37 mm) | +-4 |
| `top_pocket` | 60 mm | S1 fig. 10a, scaled: rectangular pocket in the top face (60 x 45 mm) | +-10 |
| `top_pocket_depth` | 80 mm | est.: deep in fig. 10a; its floor tapers at 31.5 deg, as in fig. 11 | +-30 |
| `slot_l` | 50 mm | S1 fig. 10a, scaled: slot beside the pocket (50 x 12 mm) | +-10 |
| `side_bore` | 30 mm | S1 fig. 10b and 10d: round opening low on the side face under the bar, scaled | +-8 |
| `tc_holes` | 6 mm | S1 fig. 10d: row of four small holes on the side face (size est.) | +-2 |
| `wall` | 8 mm | est.: thinnest wall between features | +-3 |

## What the evidence pins down

- overall 163 x 161 x 279 mm, built 279 mm tall (S1 fig. 10)
- a top bar overhanging the body on one side, supported to the plate in the SLM build (S1 fig. 10a)
- front face: two windows, a concave groove, a ridge with two ring grooves and a deep bottom pocket holding a rectangular nozzle (S1 fig. 10b, 10d)
- top face: a rectangular pocket and a slot beside a concave valley (S1 fig. 10a)
- 316L(N) ITER-grade powder printed by SLM (99.9 % dense) and EBM (99.8 % dense) (S2)

## Still guessed

- depths of every pocket and bore
- the internal coolant routing
- feature sizes to +-5-10 mm
- **Plausible, not from evidence:** window, pocket and bore depths
- **Plausible, not from evidence:** the internal routing (none is drawn; the top pocket's tapered floor stands for fig. 11's 31.5 degree overhang)
- **Plausible, not from evidence:** the bar's depth and valley radius

## Model and FT-1

- Bounding box 163.0 × 161.0 × 279.0 mm, volume 3194.0 cm³ (25392.5 g in 316L by handbook density; 8528.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0932x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0683 (up axis y, height 161.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0932 (up axis y, height 161.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0646 (up axis x, height 163.0 mm)
- Fine features: smallest channel/hole 0.559 mm at 0.0932 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slice through the bottom pocket and its rectangular nozzle, full size

## Printing it on FT-1

Too big for FT-1 (0.17x on T3). The 11 mm slice through the bottom pocket and its nozzle, full size, tests a thin-walled rectangular nozzle standing in a deep pocket, in 316L like the original.
