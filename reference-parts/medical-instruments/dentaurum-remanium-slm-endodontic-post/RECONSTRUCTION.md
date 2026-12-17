# LPBF CoCrW endodontic post and core stub (remanium star CL, Concept Laser Mlab cusing R; in-vitro fracture study): reconstruction

A printed CoCrW post for an endodontically treated tooth: the shaft is cemented in the root canal and the head carries the core and crown. S1 loaded ten of them at 45 deg; they bent at 323 N.

Catalog row `dentaurum-remanium-slm-endodontic-post` in [`../catalog.md`](../catalog.md). Process LPBF, material CoCr. **Fidelity D**: S1 states only the 5 mm projection from the fixture and the build parameters. The post length (8 mm), tip and shaft widths, head width and flare are estimated from a typical custom post (S2). Nothing else is measured.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dentaurum-remanium-slm-endodontic-post.step`](dentaurum-remanium-slm-endodontic-post.step), [`dentaurum-remanium-slm-endodontic-post.stl`](dentaurum-remanium-slm-endodontic-post.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Zirconium Oxide as a Novel Material for Post-Endodontically Treated Teeth: Comparative Fracture Behavior of 3D-Printed Cobalt-Chromium, Milled Zirconium Oxide, and Quartz Fiber Posts (Materials 17(22):5611)](https://doi.org/10.3390/ma17225611) (Sokolowski A, Warchomicka FG, Seebacher L, Remschmidt B, Rieder M, Kqiku-Biblekaj L, Sokolowski A, 2024) | CC BY 4.0 | Methods: remanium star CL CoCrW powder, Concept Laser Mlab cusing R, 56 W, 500 mm/s, 30 um layers; posts project 5 mm from a custom metal fixture and are loaded at 45 deg to the post axis; n = 10; the CoCr posts bent instead of fracturing (323 N). Post length and diameter are not stated |
| S2 | [Comparison of fracture resistance between cast, CAD/CAM milling, and direct metal laser sintering metal post systems (J Prosthodont Res 60(1):23-28)](https://doi.org/10.1016/j.jpor.2015.08.001) (Bilgin MS, Erdem A, Dilber E, Ersoy I, 2016) | copyrighted, cited only | typical custom DMLS premolar post: 8 mm long, about 1 mm at the tip (used as the class typical) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 says the printed posts stand 5 mm out of a custom fixture and gives no post size, so the head is a 5 mm
   cylinder on that stated projection.
2. The post below it is drawn as a typical custom post (S2's class: 8 mm long, 1 mm tip, 1.8 mm shaft) with a
   short flare into a 3.5 mm head (all est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `head_proj` | 5 mm | S1 Methods (stated): the sample extends 5 mm from the fixture; taken as the post's coronal head standing above the fixture face | +-0.3 mm |
| `post_len` | 8 mm | est.: typical post length in a premolar root, as in S2 (8 mm); S1 gives none | +-2 mm |
| `post_tip_dia` | 1 mm | est.: tip width of a tapered post, as S2's 1 mm drill | +-0.3 mm |
| `post_top_dia` | 1.8 mm | est.: post width below the head, about 1.8 times the tip as in S2 | +-0.4 mm |
| `head_dia` | 3.5 mm | est.: a round core stub of a fixture-mounted sample, wider than the post so the load arm is stiff | +-1 mm |
| `collar_h` | 1 mm | est.: short flared transition between post and head | +-0.5 mm |

## What the evidence pins down

- the 5 mm projection above the fixture and the 45 deg load (S1)
- powder, machine and layer thickness (S1)

## Still guessed

- post length and diameter
- the cross-section (round or oval) and any serrations
- build orientation
- **Plausible, not from evidence:** a round tapered post with a hemispherical tip
- **Plausible, not from evidence:** a round head 5 mm tall standing in for the test core
- **Plausible, not from evidence:** the flare between post and head

## Model and FT-1

- Bounding box 3.5 × 3.5 × 13.0 mm, volume 0.1 cm³ (0.5 g in CoCr by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.14 (up axis y, height 3.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.72 (up axis x, height 3.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.58 (up axis x, height 3.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole post at full size, about 3.5 x 3.5 x 13 mm

## Printing it on FT-1

At about 3.5 x 3.5 x 13 mm the whole post fits FT-1 at full size, upright on the D25 sleeve (head down, tip up, so
the 1 mm tip is built last and needs no support) or lying on the T3 plate with supports under the shaft. The 1 mm
tip is well above the 0.40 mm wall line. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
