# Mainsail pulley (mainsheet block), Italy's Nacra 17 at Paris 2024: grade 23 titanium by PBF (typical dinghy block, size est.): reconstruction

Block on the mainsheet, the line that trims the mainsail; the smaller, lighter block lowers the boat's center of gravity (S1).

Catalog row `trentino-sviluppo-nacra17-ti64-mainsheet-pulley` in [`../catalog.md`](../catalog.md). Process Metal powder bed fusion (Trentino Sviluppo), grade 23 titanium (Ti-6Al-4V ELI); supports generated automatically (S1), material Ti-6Al-4V. **Fidelity D**: S1 gives the alloy, process and savings (about 60 % less volume, almost 50 % less mass) but no dimension or scaled photo; the form is a typical dinghy mainsheet block.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `trentino-sviluppo-nacra17-ti64-mainsheet-pulley.step` and `trentino-sviluppo-nacra17-ti64-mainsheet-pulley.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AM automation software helps sailing team win gold at the Paris Olympics (case study)](https://www.materialise.com/en/inspiration/cases/am-automation-software-paris-olympics-sailing-gold-medal) (Materialise, 2024) | copyrighted, cited only | a custom pulley system connected to the Nacra 17's mainsail, printed by Trentino Sviluppo in grade 23 titanium by metal powder bed fusion (Materialise Magics and e-Stage for Metal+ supports); about 60 % less volume and almost 50 % less weight than the original, lowering the center of gravity; the crew competed at Paris 2024 with the boat and its AM parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the alloy, process and savings are published. Two thin cheeks with lightening holes hold a sheave on its axle, joined by a head with a shackle hole and a becket below.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `sheave_d` | 45 mm | est.: sheave of a dinghy mainsheet block | +-12 mm |
| `sheave_w` | 12 mm | est.: sheave width | +-3 mm |
| `cheek_t` | 2.5 mm | est.: thin titanium cheeks | +-1 mm |
| `head_l` | 28 mm | est.: head with the shackle hole | +-8 mm |
| `head_hole` | 6.5 mm | est.: shackle pin hole | +-1.5 mm |
| `axle_d` | 6 mm | est.: sheave axle | +-1.5 mm |
| `becket_hole` | 5 mm | est.: becket at the bottom for the line's end | +-1.5 mm |

## What the evidence pins down

- a pulley system on the Nacra 17's mainsail, printed in grade 23 titanium by PBF, about 60 % smaller and almost 50 % lighter than the original, raced at Paris 2024 (S1)

## Still guessed

- every dimension and the form
- how many sheaves the system has
- **Plausible, not from evidence:** a 45 mm sheave between 2.5 mm cheeks with three 6 mm lightening holes each
- **Plausible, not from evidence:** a head with a shackle hole and a becket

## Model and FT-1

- Bounding box 55.0 × 18.0 × 85.0 mm, volume 20.4 cm³ (90.3 g in Ti-6Al-4V by handbook density; 54.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.611x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis y, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.416 (up axis y, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.242 (up axis y, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: none cut: a guessed shape (grade D); the whole block fits T3 at 0.61x

## Printing it on FT-1

55 x 18 x 85 mm: the whole block fits T3 at 0.61x, lying on a cheek. A guessed shape (grade D), so no print piece is cut until better geometry turns up.

## Notes

The Nacra 17 is a foiling catamaran raced in the Olympics' mixed multihull event. The crew won gold at Paris 2024 (S1).
