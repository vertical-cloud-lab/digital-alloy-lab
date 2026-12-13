# PW1500G stator sync-ring bracket (envelope reconstruction): reconstruction

Bracket that carries the sync ring of the variable stator vanes in the PW1500G (Airbus A220) compressor; one of the first AM parts to enter service on a Pratt & Whitney engine (S1).

Catalog row `pw1500g-ams-stator-sync-ring-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material not named. **Fidelity D**: the press names only the part and the lead-time saving; a small clevis bracket on a base is the plausible shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`pw1500g-ams-stator-sync-ring-bracket.step`](pw1500g-ams-stator-sync-ring-bracket.step), [`pw1500g-ams-stator-sync-ring-bracket.stl`](pw1500g-ams-stator-sync-ring-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pratt & Whitney to deliver first entry-into-service jet engine parts produced by additive manufacturing](https://www.metal-am.com/pratt-whitney-to-deliver-first-entry-into-service-jet-engine-parts-produced-by-additive-manufacturing/) (Metal AM / press, 2015-04) | copyrighted, cited only | the part: PW1500G compressor stator sync-ring bracket (AMS); up to 15 months of lead time saved |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimensions are public. A 38 x 22 mm base with two bolt holes and a two-ear clevis with a 4.5 mm pin hole is drawn as a plausible small bracket (grade D).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 38 mm | est.: plausible for this part type, not published | +-12 mm |
| `base_w` | 22 mm | est.: plausible for this part type, not published | +-8 mm |
| `base_t` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `clevis_h` | 20 mm | est.: plausible for this part type, not published | +-8 mm |
| `clevis_gap` | 7 mm | est.: plausible for this part type, not published | unknown |
| `clevis_t` | 3 mm | est.: plausible for this part type, not published | unknown |
| `pin_hole` | 4.5 mm | est.: plausible for this part type, not published | unknown |
| `bolt_hole` | 4 mm | est.: plausible for this part type, not published | unknown |

## What the evidence pins down

- a compressor stator-vane sync-ring bracket for the PW1500G, in service by 2015

## Still guessed

- all dimensions
- alloy
- whether it is a clevis or a tab
- **Plausible, not from evidence:** bolted base with a clevis (two ears and a pin hole)
- **Plausible, not from evidence:** all dimensions

## Model and FT-1

- Bounding box 38.0 × 22.5 × 23.0 mm, volume 3.7 cm³ (None g in not named by handbook density; 10.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.667x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.489 (up axis y, height 22.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.667 (up axis y, height 22.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.537 (up axis y, height 22.5 mm)
- Fine features: none flagged
- Full-size section that fits: the base with the lower 10 mm of the clevis ears at full size on T3, or the whole bracket at 0.65x on D40

## Printing it on FT-1

The whole bracket is 38 x 22 x 23 mm: taller than the 15 mm D40 builds, so it prints whole at about 0.67x on D40. At full size, print the base with the lower 10 mm of the ears (3 mm ears, 4 mm bolt holes) on T3.
