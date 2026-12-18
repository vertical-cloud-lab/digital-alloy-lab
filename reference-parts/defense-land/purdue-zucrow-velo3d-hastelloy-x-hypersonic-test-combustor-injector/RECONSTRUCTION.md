# Fuel injector for Purdue Zucrow Laboratories' hypersonic ground-test combustor, printed in Hastelloy X: reconstruction

A fuel injector for the test combustor that Purdue's Zucrow Laboratories built with Velo3D to recreate Mach 5-6 flight conditions on the ground. Its passages set the turbulent mixing of fuel and air that holds 'a very powerful flame in a very compact volume' (S1). Five variants were printed in Hastelloy X, given light cleanup machining and run in a research-scale combustor in 2022; the chosen design was to be arrayed, printed as one piece, in a full-scale burner (S1).

Catalog row `purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion (Velo3D Sapphire), light cleanup machining, material Hastelloy X. **Fidelity D**: the shape and proportions are read from the one published photo of the five printed variants (S3), but nothing of known size is in the frame and no dimension is published, so the 60 mm body diameter is an estimate (+-40 %) and every other length is a ratio of it. The internal passages (where fuel and air enter, the vane angle) are not visible and are drawn plausibly.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector.step`](purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector.step), [`purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector.stl`](purdue-zucrow-velo3d-hastelloy-x-hypersonic-test-combustor-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed metal parts go hypersonic](https://ctemag.com/news/3d-printed-metal-parts-go-hypersonic/) (Cutting Tool Engineering (CTE) magazine, from Purdue and Velo3D, 2022-09-26) | copyrighted, cited only | the parts: fuel injectors 'made out of Hastelloy X', printed on a 'Velo3D Sapphire system'; 'five different designs' of the flow passages 'ran ... through a gauntlet of hypersonic-relevant test conditions'; 'a little bit of cleanup machining' before installation 'into our research-scale combustor'; the next step, an array of injectors 'into a single piece, 3D-printed component' for 'a very large 3D-printed burner' |
| S2 | [3D-printed metal parts go hypersonic, at zero miles per hour](https://www.rdworldonline.com/3d-printed-metal-parts-go-hypersonic-at-zero-miles-per-hour/) (R&D World, 2022-08-11) | copyrighted, cited only | the same account; photo of the test cell |
| S3 | [3D Printed Metal Parts Go Hypersonic at Zero MPH](https://additivemanufacturing.media/news/3d-printed-metal-parts-go-hypersonic-at-zero-mph) (Additive Manufacturing (Gardner Business Media), 2022-12-30) | copyrighted, cited only (photo credit Velo3D; kept out of the repo) | photo of the five printed injector variants on a table: the shape and every proportion used here |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3's photo shows the five printed variants. Each has a cup-shaped body, a wider rim with four small notches, a
   face with a central annular opening holding about ten radial vanes (seen end-on in the part lying on its side),
   and a hollow post that flares from about 0.25 to 0.50 body diameters and stands about 0.85 body diameters above
   the face.
2. Proportions were read on the rightmost part and corrected for the view angle (about 24 degrees above the face,
   from the rim's ellipse).
3. No scale object is in the photo, so the body diameter is set to 60 mm, a typical size for a single-element
   research combustor injector (est.). The vanes are drawn as flat plates tilted 35 degrees to make swirl,
   between the center tube and a thin shroud ring under the opening; the center tube is drawn down to the open
   bottom as the post's feed.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_d` | 60 mm | est.: S3's photo has no scale object and no dimension is published; a research-scale single-element combustor injector of about 2-2.5 in is assumed — sets the scale; other lengths are ratios read from S3's photo (rightmost part, about 255 px across its body, viewed about 24 degrees above the face plane) | +-40 % |
| `body_h` | 28 mm | S3 photo: the body below the rim is about 0.46 of its diameter tall (corrected for the view angle) | +-20 % of body_d |
| `body_wall` | 3 mm | est.: wall of the cup-shaped body (not visible in S3) | +-50 % |
| `rim_d` | 75 mm | S3 photo: the rim is about 1.25 times the body diameter | +-10 % of body_d |
| `rim_t` | 4 mm | S3 photo: the rim band is about 0.07 of the body diameter thick | +-40 % |
| `rim_notch` | 4 mm | S3 photo: four small notches in the rim (width est.) | +-50 % |
| `face_t` | 4 mm | est.: thickness of the face plate | +-50 % |
| `opening_d` | 32 mm | S3 photo: the face's central opening is about 0.53 of the body diameter | +-15 % of body_d |
| `post_base_d` | 15 mm | S3 photo: the post is about 0.25 of the body diameter where it leaves the face | +-20 % of body_d |
| `post_top_d` | 30 mm | S3 photo: about 0.50 of the body diameter at its top | +-15 % of body_d |
| `post_top_bore` | 20 mm | S3 photo: the bore is about 0.65 of the post's top diameter | +-20 % |
| `post_h` | 51 mm | S3 photo: the post stands about 0.85 body diameters above the face (corrected for the view angle) | +-20 % of body_d |
| `vanes` | 10 count | S3 photo of the part lying on its side: about ten radial vanes in the opening | +-2 |
| `vane_t` | 1.6 mm | est.: vane thickness | +-50 % |
| `vane_h` | 8 mm | est.: axial height of the vanes below the face | +-50 % |
| `swirl` | 35 deg | est.: vane angle to the axis; the photo shows the vanes end-on, so their angle is not seen | +-20 deg |

## What the evidence pins down

- Hastelloy X, Velo3D Sapphire, five flow-passage variants tested in a research-scale combustor (S1)
- in S3's photo: the cup body, the notched rim, the annular opening with about ten radial vanes, and the hollow post flaring from about 0.25 to 0.50 body diameters

## Still guessed

- every absolute size
- which stream (fuel or air) flows through the post and which through the vanes
- the operating pressure and temperature
- **Plausible, not from evidence:** the size (body diameter 60 mm)
- **Plausible, not from evidence:** the hollow body with an open bottom and the center tube down to it
- **Plausible, not from evidence:** the vanes' swirl angle and height
- **Plausible, not from evidence:** the face plate's thickness
- **Plausible, not from evidence:** the 1.6 mm shroud ring under the opening that holds the vanes' outer ends

## Model and FT-1

- Bounding box 74.9 × 74.9 × 83.0 mm, volume 48.7 cm³ (400.1 g in Hastelloy X by handbook density; 130.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.2x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.147 (up axis x, height 74.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.2 (up axis x, height 74.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.2 (up axis x, height 74.91 mm)
- Fine features: smallest wall 0.32 mm at 0.2 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the swirler at full size: an 11 mm slice across the face with the ten 1.6 mm vanes, the center tube and the opening's edge, cut to 47 x 47 mm for T3

## Printing it on FT-1

The injector (about 75 x 75 x 83 mm) is taller than FT-1's beds and Hastelloy X is not an FT-1 powder. A full-size
47 x 47 x 11 mm slice through the swirler (`print/`) fits T3 and tests what matters for FT-1: ten thin, inclined
vanes under the face plate's overhang, around the center tube. In 316L it is a geometry and process proxy.
