# Hypersonix DART AE airframe (3 m envelope): reconstruction

Airframe of the DART AE hypersonic test vehicle, described by Hypersonix as the first entirely 3D-printed airframe of a hypersonic launch vehicle; flew on a DIU-supported suborbital launch in 2026 (S1, S2).

Catalog row `hypersonix-dart-ae-airframe` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated), material High-temperature alloys; Inconel 718 reported for the printed engine (trade press). **Fidelity D**: only the 3 m length and the all-printed claim are stated (S1); the outline is a plausible hypersonic wedge body with swept wing-body blend.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`hypersonix-dart-ae-airframe.step`](hypersonix-dart-ae-airframe.step), [`hypersonix-dart-ae-airframe.stl`](hypersonix-dart-ae-airframe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DART AE](https://hypersonix.com/dart-ae/) (Hypersonix, 2026) | copyrighted, cited only | stated length (3 m) and mass; the first entirely 3D-printed airframe of a hypersonic launch vehicle |
| S2 | [Cassowary Vex mission success](https://diu.mil/latest/cassowary-vex-mission-success-diu-achieves-suborbital-launch-of-hypersonic) (US Defense Innovation Unit, 2026) | US-gov public domain | mission summary (search summary only) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only length is stated. A hollow shell is built by intersecting a side profile with a swept planform, minus the same with 3 mm inward offsets, plus a rectangular duct through the body; sizes are guesses.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 3000 mm | S1 (stated 3 m; trade press gives 3.5 m) | +-500 mm |
| `body_w` | 420 mm | est.: fuselage width | +-40 % |
| `body_h` | 260 mm | est.: fuselage height | +-40 % |
| `span` | 900 mm | est.: wing span | +-40 % |
| `wall` | 3 mm | est.: printed skin | unknown |
| `duct_w` | 140 mm | est.: scramjet flowpath width | +-50 % |
| `duct_h` | 70 mm | est. | +-50 % |
| `nose_len` | 900 mm | est.: forebody ramp length | +-40 % |

## What the evidence pins down

- 3 m overall length (3.5 m in some trade press)

## Still guessed

- everything but the length
- **Plausible, not from evidence:** body 420 x 260 mm, 900 mm span, 3 mm skin, a through-flow duct
- **Plausible, not from evidence:** all outlines (the OEM photos are copyrighted and not used)

## Model and FT-1

- Bounding box 3000.0 × 420.0 × 260.0 mm, volume 9881.0 cm³ (None g in High-temperature alloys; Inconel 718 reported for the printed engine (trade press) by handbook density; 26382.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0374x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0374 (up axis z, height 260.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0119 (up axis y, height 420.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0069 (up axis y, height 420.0 mm)
- Fine features: smallest wall 0.112 mm at 0.0374 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 40 x 40 mm patch of the 3 mm skin with one rib (full size) on the D40 plate

## Printing it on FT-1

3 m long: impossible on FT-1 whole (best scale about 0.01). Print a **flat 3 mm skin coupon with a 2 mm rib** at full size as a thin-wall test, or a 1:30 model (100 mm long) as a shape check on T3, where the 3 mm skin becomes 0.1 mm (below resolution).
