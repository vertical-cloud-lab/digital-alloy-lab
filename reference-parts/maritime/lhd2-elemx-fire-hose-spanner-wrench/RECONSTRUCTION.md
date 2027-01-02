# Fire hose spanner wrench, USS Essex (LHD 2): 4008 aluminum on an ElemX (typical universal hose spanner, size est.): reconstruction

Hand tool for tightening and loosening fire hose couplings (a tool, not an installed component).

Catalog row `lhd2-elemx-fire-hose-spanner-wrench` in [`../catalog.md`](../catalog.md). Process ADDiTEC ElemX liquid-metal printing (aluminum wire), aboard (S1, S2), material AlSi10Mg. **Fidelity D**: S1 and S2 list the tool only; no photo or size. The model is a typical universal spanner shape with every dimension estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `lhd2-elemx-fire-hose-spanner-wrench.step` and `lhd2-elemx-fire-hose-spanner-wrench.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy ship gets large metal printer (Stars and Stripes)](https://www.stripes.com/theaters/asia_pacific/2022-07-22/navy-3d-printer-elemx-rimpac-6729038.html) (Stars and Stripes, 2022-07-22) | copyrighted, cited only | USS Essex printed 4008 aluminum parts aboard on an ADDiTEC ElemX; lists the parts; no part photo |
| S2 | [Navy ship gets large metal printer (Popular Science)](https://www.popsci.com/technology/navy-ship-gets-large-metal-printer/) (Popular Science, 2022-07-22) | copyrighted, cited only | the Navy spokesperson names the printed parts; no part photo |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No photo or size is published. A typical spanner stands in: a flat handle with a hanging hole and a curved head carrying two pins for the coupling lugs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `handle_len` | 180 mm | est.: typical universal hose spanner is about 250 mm; shortened for the printer | +-40 mm |
| `handle_w` | 24 mm | est. | +-6 mm |
| `t` | 7 mm | est. | +-2 mm |
| `head_ri` | 30 mm | est.: inner radius of the hooked head over a hose coupling lug ring | +-6 mm |
| `head_ro` | 42 mm | est. | +-6 mm |
| `head_arc` | 150 deg | est.: head sweep | +-30 deg |
| `pin_d` | 7 mm | est.: lug pin diameter | +-2 mm |
| `pin_h` | 9 mm | est. | +-3 mm |

## What the evidence pins down

- a fire hose spanner wrench was among the metal parts printed aboard USS Essex (S1, S2)

## Still guessed

- its shape and size
- **Plausible, not from evidence:** a curved head with two lug pins and a flat handle
- **Plausible, not from evidence:** 180 mm length, 7 mm thickness
- **Plausible, not from evidence:** AlSi10Mg as the closest density key for 4008 aluminum

## Model and FT-1

- Bounding box 81.1 × 210.2 × 16.0 mm, volume 37.6 cm³ (100.5 g in AlSi10Mg by handbook density; 100.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.514x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.514 (up axis z, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.17 (up axis x, height 81.14 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0989 (up axis x, height 81.14 mm)
- Fine features: none flagged
- Full-size section that fits: the whole wrench (about 81 x 210 x 16 mm) is too long for T3's 112 x 51; the head and the first 60 mm of handle, full size, 81 x 80 mm laid flat (7 mm high, without pins) fits T3

## Printing it on FT-1

About 84 x 230 x 16 mm: too long for FT-1 flat (T3 is 112 x 51), and with its pins 16 mm tall (T3 allows 11 mm). Print the head and 30 mm of handle laid flat without pins (about 81 x 75 x 7 mm) at full size, or the whole tool at about 0.51x on T3.

## Notes

A typical tool shape; there is no published photo.
