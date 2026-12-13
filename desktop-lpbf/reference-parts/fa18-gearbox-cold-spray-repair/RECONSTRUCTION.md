# F/A-18 gearbox housing, cold-spray repair region (coupon envelope): reconstruction

Cold-spray repair of F/A-18 gearbox housings at FRC Southwest (S1, not read); the feature is a patched area on a curved housing wall.

Catalog row `fa18-gearbox-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process Cold spray (repair, not printed); the coupon could be LPBF-printed as a test substrate, material Housing alloy not stated (aluminum or magnesium cast alloy); aluminum stand-in. **Fidelity D**: no geometry is published (S1 returned HTTP 403); the coupon is an envelope for a patched housing wall.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`fa18-gearbox-cold-spray-repair.step`](fa18-gearbox-cold-spray-repair.step), [`fa18-gearbox-cold-spray-repair.stl`](fa18-gearbox-cold-spray-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NAVAIR cold spray fact sheet (FRC Southwest)](https://frcsw.navair.navy.mil/Portals/34/Documents/PAO%20Document%20Resources/COLD%20SPRAY.pdf) (US Navy FRCSW, unknown) | US-gov public domain | cold-spray repair program; not read (403), facts from search summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published. The repaired feature is reconstructed as an envelope: a curved housing-wall coupon with a blended-out circular pocket and the cold-spray deposit in it. Sizes are guesses typical of a depot cold-spray repair.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `housing_radius` | 110 mm | est.: curved gearbox housing wall region | +-100 % |
| `arc_len` | 50 mm | est.: width of the coupon along the arc | +-50 % |
| `height` | 80 mm | est.: axial height of the coupon | +-50 % |
| `wall` | 5 mm | est.: housing wall thickness | +-50 % |
| `pocket_dia` | 22 mm | est.: the corroded or worn area blended out before spraying | +-60 % |
| `pocket_depth` | 1.2 mm | est.: depth of blended-out damage (cold spray repairs are typically about 1-2 mm deep) | +-60 % |
| `clear` | 0.2 mm | est.: gap drawn between substrate and deposit so they print as separate solids | n/a |

## What the evidence pins down

- it is a cold-spray repair of a gearbox housing, not a new part

## Still guessed

- housing geometry, damage shape and depth, deposit material
- **Plausible, not from evidence:** curved wall coupon with one circular repair pocket and its deposit (drawn as a separate solid)
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 8.3 × 52.3 × 80.5 mm, volume 20.5 cm³ (None g in Housing alloy not stated (aluminum or magnesium cast alloy); aluminum stand-in by handbook density; 54.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.907x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.907 (up axis x, height 8.13 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.376 (up axis x, height 8.13 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.259 (up axis y, height 51.82 mm)
- Fine features: none flagged
- Full-size section that fits: a 50 mm tall slice of the coupon through the repair patch at full size on the T3 plate

## Printing it on FT-1

The coupon is about 50 x 80 x 6 mm, so on the T3 plate the best whole-part scale is about 0.8 (the 80 mm height lies along the 112 mm axis); at full size print a 50 mm tall slice of it, which includes the repair patch. Its value to FT-1 is as a **substrate for a cold-spray or LPBF repair-process test**, not as a likeness; the real housing and damage are not public.
