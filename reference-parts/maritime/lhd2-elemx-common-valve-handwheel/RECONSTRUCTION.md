# Small valve handwheel, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical 100 mm four-spoke handwheel): reconstruction

Manual handwheel of a small hydraulic valve aboard an amphibious assault ship.

Catalog row `lhd2-elemx-common-valve-handwheel` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2), material AlSi10Mg. **Fidelity D**: S1 and S2 name the part ('small hydraulic valve hand wheels', 'common valve hand wheels') and the 4008 aluminum but show none and give no size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lhd2-elemx-common-valve-handwheel.step` and `lhd2-elemx-common-valve-handwheel.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy ship gets large metal printer (Stars and Stripes)](https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html) (Stars and Stripes, 2022-07-22) | copyrighted, cited only | USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo |
| S2 | [Navy ship gets large metal printer (Popular Science)](https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/) (Popular Science, 2022-07-22) | copyrighted, cited only | the Navy spokesperson names the printed parts; no part photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No photo or size is published. A typical handwheel stands in: a round rim, four flat spokes, a dished rim and a hub with a stem bore.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 100 mm | est.: small hydraulic valve handwheel (S1: 'small hydraulic valve hand wheels'); no size given | +-25 mm |
| `rim` | 9 mm | est. | +-2 mm |
| `spokes` | 4 - | est. | 3-6 |
| `hub_d` | 26 mm | est. | +-5 mm |
| `hub_h` | 22 mm | est. | +-5 mm |
| `bore` | 10 mm | est.: stem bore | +-2 mm |
| `dish` | 3 mm | est. | +-3 mm |
| `spoke_w` | 8 mm | est. | +-2 mm |

## What the evidence pins down

- small hydraulic valve handwheels printed in aluminum aboard USS Essex (S1, S2)

## Still guessed

- every dimension and the style
- **Plausible, not from evidence:** 100 mm, four spokes, 9 mm rim
- **Plausible, not from evidence:** 10 mm stem bore
- **Plausible, not from evidence:** AlSi10Mg as the closest density key for 4008 aluminum (an Al-Si-Mg alloy)

## Model and FT-1

- Bounding box 100.0 × 100.0 × 22.0 mm, volume 34.3 cm³ (91.6 g in AlSi10Mg by handbook density; 91.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.47x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.47 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.358 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis z, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole wheel (100 x 100 x 22 mm) is too big for T3's height; a full-size half spoke and rim sector, 11 mm tall, fits T3

## Printing it on FT-1

100 x 100 x 22 mm: too tall for T3 (11 mm). Print at about 0.47x on T3, or a full-size half sector.

## Notes

Cheap printed handwheels are a typical shipboard first part. A DVIDS and web search for a photo found none.
