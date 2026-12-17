# Low-pressure air test fitting, USS San Diego (LPD 22): aluminum quick-connect plug printed on an ElemX (size from a photo): reconstruction

Test fitting of a low-pressure air system, a copy of an industrial interchange quick-connect plug (S2).

Catalog row `lpd22-elemx-low-pressure-air-test-fitting` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1), material AlSi10Mg. **Fidelity C**: the form is read from the DVIDS bench photo (S2) and the size scaled from the original plug's standard 1/4 in NPT thread beside it (about +-10 %); the bore is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lpd22-elemx-low-pressure-air-test-fitting.step` and `lpd22-elemx-low-pressure-air-test-fitting.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing creates new possibilities onboard USS San Diego (LPD 22)](https://www.dvidshub.net/news/469181/3d-printing-creates-new-possibilities-onboard-uss-san-diego) (US Navy via DVIDS, 2024-04-04) | US-gov public domain | aluminum parts printed aboard on an ElemX: phone cap, test fitting, toggle pins, nozzle covers |
| S2 | [Sailor shows the printed aluminum air test fitting (DVIDS images 8360263, 8360264, 8360267)](https://www.dvidshub.net/image/8360267/3d-printing-creates-new-possibilities-onboard-uss-san-diego-lpd-22) (US Navy via DVIDS, 2024-01-18) | US-gov public domain | image 8360267: the printed fitting beside the original plug on a workbench; 8360263: held up in a hand |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S2's bench photo shows the printed plug beside the original. A 1/4 in NPT thread (13.7 mm) reads 56 px, so 0.245 mm/px; the printed plug is 195 px long. A revolved profile of nose, groove, collar and hex body matches its bands, with a plain stub for the thread and a 6 mm bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 47.8 mm | S2 image 8360267: 195 px at 0.245 mm/px (original plug's 1/4 in NPT thread, 56 px = 13.7 mm, as the scale) | +-3 mm |
| `nose_d` | 12.2 mm | S2 image 8360267: 50 px at 0.245 mm/px | +-1 mm |
| `nose_len` | 14 mm | S2 image 8360267: 57 px at 0.245 mm/px | +-1.5 mm |
| `groove_d` | 10.2 mm | S2 image 8360267: groove about 40 px | +-1 mm |
| `groove_len` | 2.5 mm | S2 image 8360267 | +-1 mm |
| `collar_d` | 14.5 mm | S2 image 8360267: collar about 60 px | +-1 mm |
| `collar_len` | 4 mm | S2 image 8360267 | +-1 mm |
| `hex_af` | 15.9 mm | S2 image 8360267: hex body about 65 px wide across corners | +-1.5 mm |
| `hex_len` | 11 mm | S2 image 8360267: about 45 px | +-1.5 mm |
| `thread_d` | 13.7 mm | S2 image 8360267: 1/4 in NPT OD, standard (the printed stub is plain, to be tapped or threaded) | +-0.5 mm |
| `bore` | 6 mm | est.: air passage of a 1/4 in interchange plug | +-1.5 mm |

## What the evidence pins down

- a plug-style air fitting, nose, groove, collar, hex and thread stub, about 48 mm long, printed in aluminum aboard USS San Diego (S2)

## Still guessed

- the bore
- whether the thread is printed
- alloy
- **Plausible, not from evidence:** a 6 mm through bore
- **Plausible, not from evidence:** a plain stub in place of the original's thread
- **Plausible, not from evidence:** AlSi10Mg as the density key: S2 says only aluminum; the ElemX printers aboard other ships use 4008 (Al-Si-Mg) wire, closest to AlSi10Mg in the key list

## Model and FT-1

- Bounding box 15.9 × 14.5 × 47.8 mm, volume 5.4 cm³ (14.3 g in AlSi10Mg by handbook density; 14.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.759x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.759 (up axis y, height 14.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.723 (up axis y, height 14.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.42 (up axis y, height 14.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole fitting (48 x 16 x 14.5 mm) is 48 mm tall standing, over FT-1's 11-15 mm builds; print its nose, groove and collar end (first 14 mm) at full size on D40

## Printing it on FT-1

47.8 x 15.9 x 14.5 mm: too tall to stand on D40 (15 mm build) and, lying down, 16 mm over T3's 11 mm. Print it at 0.76x on T3 lying down, or the end 14 mm (nose, groove, collar) at full size on D40.

## Notes

Toggle pins and flush deck nozzle covers printed aboard too (S1) are not shown, so they have no rows.
