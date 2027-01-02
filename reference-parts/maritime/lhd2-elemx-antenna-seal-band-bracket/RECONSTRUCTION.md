# Antenna seal band bracket, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical band saddle bracket, size est.): reconstruction

Bracket for a seal clamp band on an antenna (est. from the name).

Catalog row `lhd2-elemx-antenna-seal-band-bracket` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2), material AlSi10Mg. **Fidelity D**: the Navy's list names the part only; no photo, size or function is given, and the shape is a guess from the name.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lhd2-elemx-antenna-seal-band-bracket.step` and `lhd2-elemx-antenna-seal-band-bracket.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy ship gets large metal printer (Stars and Stripes)](https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html) (Stars and Stripes, 2022-07-22) | copyrighted, cited only | USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo |
| S2 | [Navy ship gets large metal printer (Popular Science)](https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/) (Popular Science, 2022-07-22) | copyrighted, cited only | the Navy spokesperson names the printed parts; no part photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the name is published. A saddle bracket stands in: a slotted base, a rounded saddle across it and a thin through-slot for the clamp band.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 70 mm | est. | +-20 mm |
| `base_w` | 36 mm | est. | +-10 mm |
| `t` | 5 mm | est. | +-1.5 mm |
| `saddle_h` | 22 mm | est.: height of the saddle that carries the band | +-8 mm |
| `band_w` | 19 mm | est.: a 3/4 in stainless band clamp | +-3 mm |
| `band_t` | 1.2 mm | est.: band thickness; slot is 1.2 mm over this | +-0.4 mm |
| `slot_w` | 7 mm | est.: M6 mounting slots | +-1 mm |
| `slot_l` | 16 mm | est. | +-4 mm |

## What the evidence pins down

- an 'antenna seal band bracket' was among the parts printed aboard USS Essex (S2)

## Still guessed

- what it is and every dimension
- **Plausible, not from evidence:** a slotted base, a saddle and a band slot
- **Plausible, not from evidence:** 70 x 36 mm base, 5 mm thick
- **Plausible, not from evidence:** AlSi10Mg as the closest density key for 4008 aluminum

## Model and FT-1

- Bounding box 70.0 × 36.0 × 22.0 mm, volume 23.3 cm³ (62.1 g in AlSi10Mg by handbook density; 62.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.475 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.296 (up axis y, height 36.0 mm)
- Fine features: smallest channel/hole 0.6 mm at 0.5 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bracket (70 x 36 x 22 mm) is too tall for T3's 11 mm build; at full size laid on its side it is 70 x 22 mm by 36 mm, also too tall; print at 0.5x on T3

## Printing it on FT-1

70 x 36 x 22 mm: 22 mm high, so 0.5x on T3 (11 mm) at full width, or a full-size half (11 mm tall) cut at the saddle's mid-height.

## Notes

Sketchy by design: only the name is known.
