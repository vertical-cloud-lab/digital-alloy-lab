# H-60 magnesium gearbox housing, cold-spray repair region (coupon envelope): reconstruction

Cold-spray repair of corroded or worn magnesium gearbox housings on the H-60 helicopter family (S1, unverified); the feature is a patched area on a curved housing wall.

Catalog row `h60-magnesium-gearbox-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process Cold spray (repair, not printed); the coupon could be LPBF-printed as a test substrate, material Magnesium casting alloy (ZE41A assumed for H-60 transmission housings; not verified). **Fidelity D**: no geometry is published (S1 not opened); the coupon is an envelope for a patched housing wall.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`h60-magnesium-gearbox-cold-spray-repair.step`](h60-magnesium-gearbox-cold-spray-repair.step), [`h60-magnesium-gearbox-cold-spray-repair.stl`](h60-magnesium-gearbox-cold-spray-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MP-AVT-373-19 cold spray](https://www.sto.nato.int/publications/STO Meeting Proceedings/STO-MP-AVT-373/MP-AVT-373-19.pdf) (NATO STO, unknown) | unknown, not opened (cited only) | reported (via search summary) cold-spray repair approvals for magnesium gearbox housings; no geometry |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published. The repaired feature is reconstructed as an envelope: a curved housing-wall coupon with a blended-out circular pocket and the cold-spray deposit in it. Sizes are guesses typical of a depot cold-spray repair.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `housing_radius` | 140 mm | est.: curved gearbox housing wall region | +-100 % |
| `arc_len` | 60 mm | est.: width of the coupon along the arc | +-50 % |
| `height` | 80 mm | est.: axial height of the coupon | +-50 % |
| `wall` | 6 mm | est.: housing wall thickness | +-50 % |
| `pocket_dia` | 26 mm | est.: the corroded or worn area blended out before spraying | +-60 % |
| `pocket_depth` | 1.5 mm | est.: depth of blended-out damage (cold spray repairs are typically about 1-2 mm deep) | +-60 % |
| `clear` | 0.2 mm | est.: gap drawn between substrate and deposit so they print as separate solids | n/a |

## What the evidence pins down

- it is a cold-spray repair of a gearbox housing, not a new part

## Still guessed

- housing geometry, damage shape and depth, deposit material
- **Plausible, not from evidence:** curved wall coupon with one circular repair pocket and its deposit (drawn as a separate solid)
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 9.6 × 62.7 × 80.6 mm, volume 29.5 cm³ (None g in Magnesium casting alloy (ZE41A assumed for H-60 transmission housings; not verified) by handbook density; 78.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.757x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.757 (up axis x, height 9.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.353 (up axis x, height 9.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.242 (up axis y, height 62.09 mm)
- Fine features: none flagged
- Full-size section that fits: a 50 mm tall slice of the coupon through the repair patch at full size on the T3 plate

## Printing it on FT-1

The coupon is about 60 x 80 x 7 mm, so on the T3 plate the best whole-part scale is about 0.8 (the 80 mm height lies along the 112 mm axis); at full size print a 50 mm tall slice of it, which includes the repair patch. Its value to FT-1 is as a **substrate for a cold-spray or LPBF repair-process test**, not as a likeness; the real housing and damage are not public.
