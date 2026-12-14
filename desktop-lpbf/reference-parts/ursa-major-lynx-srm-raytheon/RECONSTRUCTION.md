# Ursa Major Lynx solid rocket motor for Raytheon / US Army: metal additively manufactured motor case (envelope): reconstruction

Ursa Major's Lynx combines metal additive manufacturing with product-agnostic tooling so that several solid rocket motor designs can share one production line. A long-range SRM developed with Raytheon this way flew twice at Naval Air Weapons Station China Lake for the US Army (reported December 2024); the motor case carries the chamber pressure and the flight loads and holds the propellant grain (S1).

Catalog row `ursa-major-lynx-srm-raytheon` in [`../catalog.md`](../catalog.md). Process AM (Lynx: metal printing with product-agnostic tooling; process not published), material Ti-6Al-4V. **Fidelity D**: the only published size is an upper bound (S2: diameter under 10 in, range under 1,000 km); no material, length or list of printed parts is public, so this is a generic printed tactical SRM case (domes, polar boss, nozzle flange, launch lugs) at an assumed 230 mm diameter.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ursa-major-lynx-srm-raytheon.step`](ursa-major-lynx-srm-raytheon.step), [`ursa-major-lynx-srm-raytheon.stl`](ursa-major-lynx-srm-raytheon.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Ursa Major's new 3D printed solid rocket motor completes successful flight test](https://3dprintingindustry.com/news/ursa-majors-new-3d-printed-solid-rocket-motor-completes-successful-flight-test-235216/) (3D Printing Industry, 2024-12-19) | copyrighted, cited only | long-range SRM made with Ursa Major's Lynx process (metal 3D printing with product-agnostic tooling), developed with Raytheon, flown twice at NAWS China Lake for the US Army; next flight 2025, qualification 2026; Ursa Major also printing the Navy Mk 104 dual-thrust motor |
| S2 | [Ursa Major tests long-range rocket motor for Army as firm eyes growth](https://www.defensenews.com/land/2024/12/18/ursa-major-tests-long-range-rocket-motor-for-army-as-firm-eyes-growth/) (Defense News, 2024-12-18) | copyrighted, cited only | Ursa Major's CEO: the motor has a diameter of less than 10 inches and a range of less than 1,000 km; Raytheon program not named |
| S3 | [RTX's Raytheon and Ursa Major conduct successful flight test (press release)](https://www.rtx.com/news/news-center/2024/12/18/rtxs-raytheon-and-ursa-major-conduct-successful-flight-test) (RTX, 2024-12-18) | copyrighted, cited only | advanced long-range solid rocket motor for the U.S. Army (Raytheon Land and Air Defense Systems, Tucson); nearly 300 static test fires in 2024; flight tests in 2025, qualification 2026 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No dimensions are published. A 230 mm case with a 1.0 m cylinder is assumed for scale.
2. The wall (3 mm) is sized for an assumed 10 MPa maximum pressure: hoop stress 383 MPa, reasonable for a
   titanium alloy with margin. Domes are 2:1 ellipsoids with a forward boss and an aft flange; two launch lugs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `case_od` | 230 mm | est.: under the stated upper bound of 10 in (254 mm) (S2: 'a diameter of less than 10 inches'); the exact size is not published | 230-254 (est.) |
| `cyl_len` | 1000 mm | est.: cylindrical length | unknown |
| `wall` | 3 mm | est.: metal case wall for about 10 MPa at this diameter (thin-wall hoop stress about 380 MPa) | +-1 |
| `dome_ratio` | 2 - | est.: 2:1 ellipsoidal domes |  |
| `fwd_boss_r` | 30 mm | est.: forward polar boss (igniter port) radius | +-10 |
| `fwd_boss_h` | 20 mm | est. | +-8 |
| `aft_open_r` | 60 mm | est.: aft opening for the nozzle | +-15 |
| `aft_flange_t` | 14 mm | est.: integral nozzle-attach flange | +-5 |
| `aft_flange_w` | 18 mm | est. | +-6 |
| `lug_l` | 60 mm | est.: launch lug / hanger | +-20 |
| `lug_w` | 20 mm | est. | +-6 |
| `lug_h` | 14 mm | est. | +-5 |
| `mdp` | 10 MPa | est.: maximum expected operating pressure used for the wall estimate | unknown |

## What the evidence pins down

- a long-range SRM made with Ursa Major's Lynx metal-printing process, developed with Raytheon and flown twice at NAWS China Lake for the US Army; a further flight planned for 2025 and qualification for 2026 (S1)
- diameter under 10 in (254 mm) and range under 1,000 km (S2); nearly 300 static fires in 2024 (S3)

## Still guessed

- every dimension (only the 10 in upper bound is public)
- which parts are printed
- the alloy
- the propellant grain, liner, insulation and nozzle are not drawn
- **Plausible, not from evidence:** the whole size: 230 mm diameter, 1.0 m cylinder, 3 mm wall
- **Plausible, not from evidence:** 2:1 ellipsoidal domes, a forward igniter boss, an aft nozzle-attach flange and two launch lugs
- **Plausible, not from evidence:** that the case is the printed part (S1 says only that Lynx, a metal-printing process, made the motor)
- **Plausible, not from evidence:** Ti-6Al-4V: no alloy is stated

## Model and FT-1

- Bounding box 230.0 × 243.7 × 1129.0 mm, volume 2717.7 cm³ (12039.6 g in Ti-6Al-4V by handbook density; 7256.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0478x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0478 (up axis x, height 230.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0315 (up axis x, height 230.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0183 (up axis x, height 230.0 mm)
- Fine features: smallest wall 0.143 mm at 0.0478 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 10 mm-tall ring of the case wall (230 mm across) does not fit; a 100 mm arc of it with a launch lug, 11 mm tall, fits the T3 plate

## Printing it on FT-1

The assumed case is 230 mm across and 1.2 m long. FT-1 can take a 100 mm arc of the 3 mm wall with a launch lug
(11 mm tall) on the T3 plate, or the forward dome and boss at about 0.15x on the D40 plate as a shape model.
