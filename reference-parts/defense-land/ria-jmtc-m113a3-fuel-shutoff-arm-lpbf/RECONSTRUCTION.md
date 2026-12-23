# M113A3 fuel shut-off arm, reverse engineered from the cast-aluminum original and printed by LPBF at RIA-JMTC: reconstruction

Lever in the fuel shut-off linkage of the M113A3 armored personnel carrier's diesel engine, the control that stops the engine. The cast-aluminum original fails often; Army Ordnance warrant officers scanned one, rebuilt it in CAD and printed it by laser powder bed fusion at Rock Island Arsenal in July 2025 (S1).

Catalog row `ria-jmtc-m113a3-fuel-shutoff-arm-lpbf` in [`../catalog.md`](../catalog.md). Process LPBF, from a 3D scan of the cast original, material AlSi10Mg. **Fidelity D**: no photo, drawing or dimension of the arm is public (S1's photos show training only). It is drawn as a generic clamp-hub control lever: a split hub with a pinch bolt on the shut-off shaft, a main arm to a cable-pin boss and a short return-spring arm. The printed alloy is not stated; AlSi10Mg, the like-for-like LPBF replacement for cast aluminum, is assumed (a steel such as 17-4PH is as likely, given the original's failures).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `ria-jmtc-m113a3-fuel-shutoff-arm-lpbf.step` and `ria-jmtc-m113a3-fuel-shutoff-arm-lpbf.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Transforming Advanced Manufacturing Within the Ordnance Corps](https://www.army.mil/article/290034) (US Army Ordnance School (army.mil), 2026-01-29) | US-gov public domain | 'a fuel shut-off arm for the M113A3 armored personnel carrier that causes frequent failures. They were able to take the original arm made of cast aluminum, conduct a 3D scan, transfer it to the CAD software, and manufacture the part using a laser powder bed fusion 3D printer'; the warrant officers made 'multiple parts that exceeded original equipment manufacturer specifications'; photos show training at Fort Lee only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the part, the cast-aluminum original, its frequent failures and the scan-CAD-LPBF workflow; no
   geometry.
2. Drawn as a generic clamp-hub lever: a 28 mm hub, 16 mm tall, on a 1/2 in shaft with a 1.5 mm clamp slit and a
   1/4 in pinch bolt; a main arm 75 mm to a 16 mm boss with a 1/4 in clevis-pin hole, tapering 18 to 12 mm wide and
   8 mm thick; a 34 mm return-spring arm at 110 deg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arm_len` | 75 mm | est.: shaft to cable-pin centers for a hand-cable shut-off lever on a diesel governor | +-35 % |
| `hub_od` | 28 mm | est.: hub boss on the shut-off shaft | +-30 % |
| `hub_h` | 16 mm | est.: hub height along the shaft | +-30 % |
| `shaft_d` | 12.7 mm | est.: 1/2 in shaft bore (the M113A3's 6V53T engine is inch-dimensioned) | +-30 % |
| `slit` | 1.5 mm | est.: clamp slit through the hub, closed by a pinch bolt | +-0.5 mm |
| `pinch_d` | 6.6 mm | est.: clearance for a 1/4 in pinch bolt across the slit | +-1 mm |
| `arm_t` | 8 mm | est.: arm thickness, cast-lever proportions | +-30 % |
| `arm_w_root` | 18 mm | est.: arm width at the hub | +-30 % |
| `arm_w_tip` | 12 mm | est.: arm width at the tip boss | +-30 % |
| `tip_od` | 16 mm | est.: tip boss for the cable clevis pin | +-30 % |
| `pin_d` | 6.5 mm | est.: 1/4 in clevis-pin hole | +-1 mm |
| `spring_arm` | 34 mm | est.: a short second arm for the return spring, about 110 deg from the main arm | +-40 % |
| `spring_hole` | 4.5 mm | est.: spring hook hole | +-1 mm |

## What the evidence pins down

- an arm in the M113A3's fuel shut-off linkage whose cast-aluminum original 'causes frequent failures' (S1)
- the workflow: 3D scan of the original, CAD, LPBF print, by five 914A warrant officers at RIA-JMTC in July 2025 (S1)

## Still guessed

- the geometry and size
- the printed alloy
- whether it is cable- or rod-operated
- **Plausible, not from evidence:** the whole shape (clamp hub, main arm, spring arm)
- **Plausible, not from evidence:** inch-sized shaft and pin holes
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 105.0 × 51.9 × 16.0 mm, volume 19.3 cm³ (51.6 g in AlSi10Mg by handbook density; 51.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.688x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.331 (up axis z, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.196 (up axis y, height 51.95 mm)
- Fine features: none flagged
- Full-size section that fits: the whole arm fits FT-1 at reduced scale; full size, the hub with the clamp and the arm root (about 50 x 30 x 11 mm) on T3

## Printing it on FT-1

At about 105 x 56 x 16 mm the arm needs about 0.69x to fit the T3 plate whole (its 11 mm build height limits it).
At full size it fits the T3 plate's footprint lying flat if the hub is cut to 11 mm; the 1.5 mm clamp slit is the
fine feature. LPBF AlSi10Mg is FT-1's own alloy, so this one can be printed in the assumed material.
