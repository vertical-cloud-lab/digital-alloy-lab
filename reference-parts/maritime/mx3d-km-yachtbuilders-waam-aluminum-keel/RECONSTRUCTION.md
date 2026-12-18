# WAAM aluminum bulb keel with internal stiffeners (KM Yachtbuilders, MX3D), 4 m, 180 kg: reconstruction

The bulb of a yacht's keel: the torpedo that holds the ballast low (lead is poured into it, S5) so the boat stays upright; printing it with internal stiffeners avoids many welded joints (S1).

Catalog row `mx3d-km-yachtbuilders-waam-aluminum-keel` in [`../catalog.md`](../catalog.md). Process WAAM (robotic wire-arc DED); surface finished by hand (S5), material Al 5356. **Fidelity C**: the bulb's side profile (nose, deepest section, flat seat, tail) and lug positions are scaled from MX3D's press photo (S4) at 2.606 mm/px in the enlarged crop, from the stated 4 m length (S1, S5) against the bulb's 1,535 px nose-to-tail (+-10 %); the width (not visible), the wall layout inside and the rib count are estimates, and the wall is the stated 8 mm (S5).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `mx3d-km-yachtbuilders-waam-aluminum-keel.step` and `mx3d-km-yachtbuilders-waam-aluminum-keel.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | MX3D WAAM aluminum keel, 4 m, 180 kg, integral ribs and beams in place of welded joints |
| S2 | [Edison Scientific search summary (this repo)](../edison/commercial-offshore-class/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row on the keel |
| S4 | [MX3D Uses WAAM to Make a 3D Printed Aluminum Boat Keel](https://www.3dnatives.com/en/a-3d-printed-aluminum-boat-keel-150920214/) (3Dnatives, 2021-09-15) | copyrighted, cited only (photo: MX3D) | lead photo (850 x 500 px, 'quille_cover.jpeg'): the finished bulb lying side-on on a six-caster dolly in the yard of the yacht builder, a yacht hull on its stand behind; a rounded nose, a flat-topped body with two lifting lugs, a long tapering tail; as-printed ripple surface |
| S5 | [Aluminium Bulb keel (MX3D case page)](https://mx3d.com/keel/) (MX3D, n.d. (read 2026-12)) | copyrighted, cited only | 'This 4m long, 8mm thick bulb keel incorporates internal stiffeners'; surface finished manually; internal volume filled with lead; designed by KM Yachtbuilders, printed by robotic WAAM; (MX3D's aluminum page names 5356 wire) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S4's photo (850 x 500 px), enlarged 3x in the crop x 90-650, y 350-490: nose tip at x 60, tail tip at x 1595 (1,535 px = 4,000 mm, 2.606 mm/px). Ten stations along the top and bottom edges give the profile (deepest about 203 px = 530 mm); each station is drawn as an ellipse 0.9 as wide as it is deep (est.) and the stations are lofted smoothly. An 8 mm wall (S5) leaves a void from the nose to about 3.5 m (from 0.2 m), with eight 8 mm ribs; a 16 mm seat pad and two lifting lugs as in the photo. The 4 m is the bulb's length, not a fin's span as the earlier version had it.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 4000 mm | S1, S5 (stated: 4 m long); the photo's bulb is 1,535 px nose to tail (enlarged crop) = 2.606 mm/px | stated |
| `mass` | 180 kg | S1 text: 180 kg (printed shell with stiffeners; the lead fill of S5 is not included, est.) | stated |
| `h_max` | 540 mm | S4 photo: deepest point 203 px of silhouette height at about 1.7 m from the nose, 2.606 mm/px | +-80 mm |
| `top_flat` | 1355 mm | S4 photo: the top edge is level for about 520 px (x 440 to 960) at 2.606 mm/px, the seat for the fin | +-200 mm |
| `nose_x` | 990 mm | S4 photo: the nose rises to the full-height top line 380 px from the tip at 2.606 mm/px | +-150 mm |
| `width_ratio` | 0.9  | est.: width 0.9 of the height (the photo is side-on, so the width is not visible) | +-0.25 |
| `skin` | 8 mm | S5: 8 mm thick | stated |
| `n_rib` | 8 count | est.: internal stiffeners (S5 says only that there are some): transverse ribs | +-4 |
| `rib_t` | 8 mm | est.: one wall thickness | +-3 mm |
| `lug_x` | 1212 mm | S4 photo: first lifting lug 465 px from the nose at 2.606 mm/px | +-120 mm |
| `lug_dx` | 572 mm | S4 photo: the two lugs are 220 px apart | +-80 mm |
| `lug_w` | 117 mm | S4 photo: each lug about 45 px wide and 45 px tall | +-30 mm |
| `lug_t` | 12 mm | est.: lug plate thickness | +-5 mm |
| `lug_hole` | 35 mm | est.: shackle pin hole | +-10 mm |

## What the evidence pins down

- 4 m long, 8 mm walls, internal stiffeners, hand-finished, filled with lead, WAAM, KM Yachtbuilders and MX3D (S1, S5)
- a rounded nose, a flat-topped body with two lifting lugs and a long tapering tail, about 540 mm deep (S4 photo)

## Still guessed

- width
- stiffener layout
- how the fin joins the bulb
- tail shape in plan view
- **Plausible, not from evidence:** an elliptical section 0.9 as wide as it is deep (the photo is side-on)
- **Plausible, not from evidence:** 8 transverse ribs inside, solid thin tail
- **Plausible, not from evidence:** a 16 mm pad on the flat top as the fin seat
- **Plausible, not from evidence:** Al 5356 (S5's aluminum page names 5356 wire for this keel)

## Model and FT-1

- Bounding box 4000.0 × 471.8 × 649.2 mm, volume 49560.4 cm³ (130839.3 g in Al 5356 by handbook density; 132326.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0233x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0233 (up axis y, height 471.76 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0089 (up axis z, height 649.18 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0052 (up axis z, height 649.18 mm)
- Fine features: smallest wall 0.186 mm at 0.0233 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size slab of the 8 mm wall with one rib (about 108 x 47 x 11 mm) fits T3; the whole bulb at 0.027x fits T3

## Printing it on FT-1

At 4 m the bulb is far beyond FT-1; print the whole bulb at 0.027x on T3 (about 108 mm long; the 8 mm wall would then be 0.2 mm, too thin) or, better, a full-size coupon of the wall and rib junction to test aluminum deposition.

## Notes

Earlier versions took 4 m as the span of a NACA fin; S5 and S4 show a bulb. 3Dnatives' text says '4 meters long and 8 meters thick' (a slip for 8 mm). The mass check below uses only the printed shell; the lead is not counted.
