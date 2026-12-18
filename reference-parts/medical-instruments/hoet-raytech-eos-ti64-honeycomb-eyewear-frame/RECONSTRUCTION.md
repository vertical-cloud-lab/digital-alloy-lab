# Titanium honeycomb spectacle frame (Hoet / Raytech, EOS M 290, Ti64; typical adult frame size): reconstruction

Holds prescription lenses in front of the eyes; the honeycomb keeps the frame light and flexible. Hoet prints frames on demand, which cut its surplus stock by 30-40 % (S1).

Catalog row `hoet-raytech-eos-ti64-honeycomb-eyewear-frame` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M 290), material Ti-6Al-4V. **Fidelity D**: stated: EOS M 290, EOS Titanium Ti64, honeycomb structure (S1). No dimension was found; the frame size is a typical adult frame and the honeycomb cell is estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`hoet-raytech-eos-ti64-honeycomb-eyewear-frame.step`](hoet-raytech-eos-ti64-honeycomb-eyewear-frame.step), [`hoet-raytech-eos-ti64-honeycomb-eyewear-frame.stl`](hoet-raytech-eos-ti64-honeycomb-eyewear-frame.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal 3D printing for glasses frames (Hoet customer story)](https://www.eos.info/en-us/industries/customer-success-stories/hoet-additive-manufacturing-for-lifestyle-products-3d-printed-glasses-frames) (EOS GmbH, n.d.) | copyrighted | photos of honeycomb titanium frames; quotes: eyeglass frames with a honeycomb structure made of titanium using the EOS M 290 / EOS Titanium Ti64 |
| S2 | [Seeing the world through 3D printed frames](https://3dprintingindustry.com/news/seeing-world-3d-printed-frames-19688/) (3D Printing Industry, 2013) | copyrighted | (search snippet); quotes: (search snippet) the first glasses to be made from 3D printed metal |
| S3 | [21 CFR 886.5842 Spectacle frame](https://www.ecfr.gov/current/title-21/section-886.5842) (eCFR / FDA, 2025) | US-gov public domain | classification; quotes: A spectacle frame is a device made of metal or plastic intended to hold prescription spectacle lenses |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the machine, material and the honeycomb idea only.
2. A typical adult frame is drawn: two 48 x 38 mm elliptic lens openings with 5 mm rims, an 18 mm gap bridged by a bar,
   and two 130 mm straight temples.
3. A ring of 34 hexagonal through-cells (3.0 mm corner to corner) runs around each rim; each temple has a row of
   hexagonal windows.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `lens_w` | 48 mm | est.: lens opening width (a typical adult frame is 48-54 mm) | +-4 mm |
| `lens_h` | 38 mm | est.: lens opening height | +-4 mm |
| `rim` | 5 mm | est.: rim width around each lens, wide enough for one row of honeycomb cells | +-1.5 mm |
| `bridge` | 18 mm | est.: gap between the rims (bridge size 16-20 mm) | +-3 mm |
| `front_t` | 4 mm | est.: front thickness | +-1 mm |
| `temple_len` | 130 mm | est.: temple length (typical 135-145 mm, shortened to the printed straight arm) | +-10 mm |
| `temple_h` | 6.5 mm | est.: temple height | +-1 mm |
| `temple_t` | 2.4 mm | est.: temple thickness | +-0.5 mm |
| `cell` | 3 mm | est.: honeycomb cell, corner to corner (the real cell size is not published) | +-1 mm |
| `wall` | 1 mm | est.: minimum wall between cells | +-0.3 mm |

## What the evidence pins down

- EOS M 290, EOS Titanium Ti64, honeycomb structure on a spectacle frame (S1)

## Still guessed

- all sizes
- cell pattern and size
- hinge or joint
- rim profile
- **Plausible, not from evidence:** elliptic lens openings with a 5 mm rim of through hexagonal cells
- **Plausible, not from evidence:** a flat bridge bar
- **Plausible, not from evidence:** straight temples with a row of hexagonal windows, joined to the front by solid endpieces (printed frames use a hinge or a flexible joint)
- **Plausible, not from evidence:** 48 x 38 mm lenses, 18 mm bridge, 130 mm temples

## Model and FT-1

- Bounding box 138.0 × 48.0 × 133.0 mm, volume 8.6 cm³ (38.3 g in Ti-6Al-4V by handbook density; 23.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.229x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.229 (up axis y, height 48.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 48.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.113 (up axis z, height 133.0 mm)
- Fine features: smallest wall 0.229 mm at 0.229 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.595 mm at 0.229 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the front at full size on the T3 plate, standing on its lower edge

## Printing it on FT-1

The frame is about 138 x 48 x 133 mm and does not fit FT-1 whole; print the front alone (about 138 x 48 mm, at 0.8x) lying flat
on the T3 plate, or the whole frame at about 0.4x. The 1.0 mm cell walls are above the 0.40 mm line, and the 2.6 mm
cell openings above the 0.8 mm line.
