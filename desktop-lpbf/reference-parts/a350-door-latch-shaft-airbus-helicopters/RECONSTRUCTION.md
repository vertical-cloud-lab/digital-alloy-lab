# A350 XWB door latch locking shaft (shaft with cams and lever, envelope): reconstruction

Locking shaft in the A350 XWB passenger-door latch mechanism; Airbus Helicopters prints it in titanium in series.

Catalog row `a350-door-latch-shaft-airbus-helicopters` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: photos only (S1); no dimensions. A shaft with two cam lobes, a lever and a hollow core is a plausible latch-shaft form.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`a350-door-latch-shaft-airbus-helicopters.step`](a350-door-latch-shaft-airbus-helicopters.step), [`a350-door-latch-shaft-airbus-helicopters.stl`](a350-door-latch-shaft-airbus-helicopters.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Airbus Helicopters to start large-scale printing of A350 XWB components (via search summaries)](https://web.archive.org/web/20260722073433/https://www.airbus.com/en/newsroom/press-releases/2018-09-airbus-helicopters-to-start-large-scale-printing-of-a350-xwb) (Airbus / EOS / 3DPrint.com, 2018-09) | copyrighted, cited only | context and stated facts only; no image committed |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 150 mm hollow shaft (22 mm OD, 10 mm bore) with two elliptical cam lobes, a lever with a pin hole and three cross holes stands in for the shaft, which was designed to print without supports.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 150 mm | est.: plausible, no published value | +-30 % |
| `dia` | 22 mm | est.: plausible, no published value | +-30 % |
| `cam_r` | 20 mm | est.: plausible, no published value | +-30 % |
| `cam_t` | 14 mm | est.: plausible, no published value | +-30 % |
| `lever_len` | 50 mm | est.: plausible, no published value | +-30 % |
| `lever_t` | 12 mm | est.: plausible, no published value | +-30 % |
| `bore` | 10 mm | est.: plausible, no published value | +-40 % |
| `pin_dia` | 6 mm | est.: plausible, no published value | +-40 % |

## What the evidence pins down

- Airbus Helicopters (Donauworth) announced in 2018 it would print the A350 XWB passenger-door locking shaft in titanium on EOS LPBF machines, about 3 years of development and qualification

## Still guessed

- all dimensions and the hollow core
- **Plausible, not from evidence:** hollow core, cam lobes, lever and cross holes (shape from the type of mechanism, not from the photo)

## Model and FT-1

- Bounding box 150.1 × 70.1 × 28.1 mm, volume 65.4 cm³ (289.8 g in Ti-6Al-4V by handbook density; 174.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.393x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.393 (up axis z, height 28.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.228 (up axis z, height 28.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.137 (up axis y, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: the 12 x 50 mm pinned lever with its pin hole and fillets, at full size on T3

## Printing it on FT-1

The shaft is 150 x 70 x 28 mm with its lever, so the whole part goes on T3 at 0.39 scale (the 10 mm bore becomes 3.9 mm; cross holes 2 mm). A 40 mm length with one cam lobe (22 mm shaft, 28 mm lobe) is 28 mm tall, so even that needs 0.39 scale; the plain hollow shaft section (22 mm OD) on its side is also taller than 11 mm. Best full-size test: the lever (12 x 50 x 15 mm) on T3. Titanium is not an FT-1 alloy yet.
