# DMLS Ti-6Al-4V climbing prosthetic foot (Morris Technologies / EOS; 'banana' shoe-shaped foot, 152.4 x 76.2 x 50.8 mm envelope): reconstruction

A custom foot for a below-knee amputee rock climber, shaped like a climbing shoe so it can edge and toe in on holds, without the seams or fasteners of a conventional foot catching on rock. EOS DMLS made it as a single titanium piece in about 40 hours.

Catalog row `morris-technologies-dmls-ti64-climbing-prosthetic-foot` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 states the envelope (6 x 3 x 2 in), the alloy and the build time, and describes the shape in words (climbing-shoe sole with a downturned toe). The outline, thickness, toe drop and any socket or pylon interface are estimated; the printed photo was not scaled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`morris-technologies-dmls-ti64-climbing-prosthetic-foot.step`](morris-technologies-dmls-ti64-climbing-prosthetic-foot.step), [`morris-technologies-dmls-ti64-climbing-prosthetic-foot.stl`](morris-technologies-dmls-ti64-climbing-prosthetic-foot.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing helps amputee climber ascend to new heights](https://www.digitalengineering247.com/article/3d-printing-helps-amputee-climber-ascend-to-new-heights) (Digital Engineering 24/7 (J. Newman, from EOS), 2012-08-29) | copyrighted, cited only | text: designed in CAD as 'the shape of an aggressive climbing shoe with a downturned toe, like a banana'; no seams or nuts and bolts sticking out; commercial-grade Ti64 on an EOS DMLS machine at Morris Technologies; 6 x 3 x 2 in. (152.4 x 76.2 x 50.8 mm); build about 40 h. Photo (not copied) shows the printed foot |
| S2 | [21 CFR 890.3420 External limb prosthetic component](https://www.ecfr.gov/current/title-21/section-890.3420) (eCFR / US FDA, 2025) | US-gov public domain | classification (Class I) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives a 152.4 x 76.2 x 50.8 mm envelope and calls the shape a climbing shoe with a downturned toe.
2. A side profile (heel raised, sole curving down to a toe tip 14 mm below the heel underside, top surface rising to the
   50.8 mm ankle end) is extruded across 76.2 mm and intersected with a shoe-shaped plan outline (heel 50 mm, ball 76.2 mm,
   toe 38 mm).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 152.4 mm | S1 text (stated): 6 in | stated |
| `width` | 76.2 mm | S1 text (stated): 3 in | stated |
| `height` | 50.8 mm | S1 text (stated): 2 in | stated |
| `toe_drop` | 14 mm | est.: how far the toe tip sits below the heel's underside ('downturned toe', S1) | +-8 mm |
| `tip_thick` | 12 mm | est.: thickness of the toe tip, enough to edge on a hold | +-6 mm |
| `heel_w` | 50 mm | est.: heel width of a shoe-shaped sole | +-10 mm |
| `toe_w` | 38 mm | est.: toe width | +-10 mm |

## What the evidence pins down

- a 152.4 x 76.2 x 50.8 mm Ti-6Al-4V foot with a downturned toe and no seams or protruding fasteners (S1)

## Still guessed

- how it attaches to the leg
- the exact shape and wall or infill
- the sole texture or rubber
- **Plausible, not from evidence:** a solid, smooth body (the 40 h build suggests a solid or lightly hollowed part)
- **Plausible, not from evidence:** the side and plan outlines
- **Plausible, not from evidence:** no socket or pylon interface (S1 does not show how it attaches)

## Model and FT-1

- Bounding box 152.4 × 76.2 × 50.8 mm, volume 184.2 cm³ (815.9 g in Ti-6Al-4V by handbook density; 491.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.229x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.216 (up axis z, height 50.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.229 (up axis z, height 50.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.133 (up axis z, height 50.8 mm)
- Fine features: none flagged
- Full-size section that fits: the forefoot, a 47 x 47 mm cut across the ball, on the T3 plate at 11 mm height

## Printing it on FT-1

At 152 x 76 x 51 mm it does not fit FT-1. Print a forefoot slab 47 mm wide and 11 mm tall cut from the toe end (long axis
along the T3 plate), or the whole foot at 0.3x on the T3 plate. Feature sizes are all large, far above FT-1's limits.
Ti-6Al-4V is the real alloy; FT-1 stand-ins are 316L or 17-4PH.
