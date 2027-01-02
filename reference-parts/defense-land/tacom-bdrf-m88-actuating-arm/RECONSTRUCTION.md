# M88 recovery vehicle actuating arm, BDRF temporary-use part printed in metal at Rock Island Arsenal: reconstruction

An actuating arm (lever) in one of the M88 Hercules recovery vehicle's mechanical linkages; which one is not published. TACOM's Battle Damage Repair and Fabrication program prints temporary-use replacements for hard-to-get or obsolete ground-vehicle parts at Rock Island Arsenal, and the printed M88 arm outperformed the original in key tests (S1, S2).

Catalog row `tacom-bdrf-m88-actuating-arm` in [`../catalog.md`](../catalog.md). Process Metal AM at RIA-JMTC (process not stated; LPBF assumed), from a scan and CAD model, material 17-4PH. **Fidelity D**: nothing about the arm is public beyond its name and that it beat the original in key tests (S1): no photo, dimension, function or alloy. It is drawn as a generic forged-style actuating lever (a keyed drive boss and a clevis eye joined by an I-section arm). RIA-JMTC prints in steel and titanium (S1); 17-4PH steel is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `tacom-bdrf-m88-actuating-arm.step` and `tacom-bdrf-m88-actuating-arm.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Maj. Gen. Lalor showcases advanced manufacturing, other key TACOM initiatives at AUSA Global Force](https://www.army.mil/article/284278) (TACOM (army.mil), 2025-04-30) | US-gov public domain | some BDRF-produced parts, 'such as an M88 actuating arm', outperformed their original counterparts in key tests; 'more than 50 different lines of approved temporary use parts'; Rock Island Arsenal's printers make parts 'using titanium and steel'; no photo of the arm |
| S2 | [Additive manufacturing advances support Army ground vehicle readiness, extend fight](https://www.army.mil/article/283566) (DEVCOM GVSC (army.mil), 2025) | US-gov public domain | the BDRF process (3D scan, CAD model, AM machines; temporary replacements for hard-to-get or obsolete parts; some tested better than the originals); photos of unnamed BDRF parts made at RIA-JMTC |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the part and its test result; nothing else about it is public.
2. Drawn as a generic actuating lever: a 52 mm drive boss, 32 mm tall, with a 1 in keyed bore; a 38 mm eye boss
   200 mm away with a 16 mm clevis-pin hole; an arm 40 to 28 mm wide and 18 mm thick, pocketed on both faces to an
   8 mm web.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `centers` | 200 mm | est.: boss-to-boss length of an actuating lever on a 56-70 t recovery vehicle | +-40 % |
| `hub_od` | 52 mm | est.: drive boss on its shaft | +-30 % |
| `hub_h` | 32 mm | est.: drive boss height | +-30 % |
| `shaft_d` | 25.4 mm | est.: 1 in shaft bore | +-30 % |
| `key_w` | 6.35 mm | est.: 1/4 in keyway | +-2 mm |
| `eye_od` | 38 mm | est.: eye boss for the clevis or rod end | +-30 % |
| `eye_h` | 24 mm | est.: eye boss height | +-30 % |
| `pin_d` | 16 mm | est.: clevis-pin hole | +-30 % |
| `arm_t` | 18 mm | est.: arm thickness at the rim | +-30 % |
| `web_t` | 8 mm | est.: web between the rims (forged I-section) | +-30 % |
| `arm_w_root` | 40 mm | est.: arm width at the drive boss | +-30 % |
| `arm_w_tip` | 28 mm | est.: arm width at the eye | +-30 % |

## What the evidence pins down

- an M88 part printed under TACOM's BDRF program at RIA-JMTC that outperformed the original in key tests (S1)
- BDRF parts are temporary-use replacements for hard-to-get or obsolete parts, made from scans and CAD models (S2)

## Still guessed

- which mechanism the arm actuates (brake, steering, spade or hoist linkage)
- geometry, size and alloy
- the print process
- **Plausible, not from evidence:** the whole shape and size
- **Plausible, not from evidence:** the keyed drive boss and the clevis eye
- **Plausible, not from evidence:** the I-section arm

## Model and FT-1

- Bounding box 245.0 × 52.0 × 32.0 mm, volume 136.5 cm³ (1064.9 g in 17-4PH by handbook density; 364.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.344x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis z, height 32.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.146 (up axis z, height 32.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0849 (up axis z, height 32.0 mm)
- Fine features: none flagged
- Full-size section that fits: the drive boss with its keyed bore: about 52 x 52 mm, cut to an 11 mm slice, full size on T3

## Printing it on FT-1

At about 245 x 52 x 32 mm the arm needs about 0.34x to fit FT-1 whole (the T3 plate's 11 mm build height). Full size, the drive boss with the keyway
(an 11 mm slice, about 60 x 47 mm with the arm root) fits the T3 plate. The real alloy and process are not
published.
