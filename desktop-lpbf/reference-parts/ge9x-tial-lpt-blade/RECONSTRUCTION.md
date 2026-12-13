# GE9X titanium-aluminide LPT blade (stated length, plausible airfoil): reconstruction

Low-pressure turbine blade of the GE9X: printed in TiAl by electron-beam melting at Avio Aero, lighter than the nickel alloy it replaces (S1, S2).

Catalog row `ge9x-tial-lpt-blade` in [`../catalog.md`](../catalog.md). Process EBM, material TiAl (Ti-48Al-2Cr-2Nb). **Fidelity D**: only the length (about 40 cm, secondary) and the process and material are public; airfoil sections, twist, root and shroud are plausible (C for the length, D for the rest).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge9x-tial-lpt-blade.step`](ge9x-tial-lpt-blade.step), [`ge9x-tial-lpt-blade.stl`](ge9x-tial-lpt-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Avio produces jet engine titanium turbine blades using high power EBM](https://www.metal-am.com/avio-produces-jet-engine-titanium-turbine-blades-using-high-power-electron-beam-melting-system/) (Metal AM magazine, 2018) | copyrighted, cited only | TiAl blades by EBM for the GE9X LPT |
| S2 | [This electron gun builds jet engines](https://www.ge.com/news/reports/this-electron-gun-builds-jet-engines) (GE Reports, 2018) | copyrighted, cited only | TiAl LPT blades by EBM (text only) |
| S3 | [Secondary press reports of blade length](see catalog row) (press (per catalog), 2018) | copyrighted, cited only | blades about 40 cm long |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Length from the secondary 40 cm figure (S3). The airfoil is lofted through six cambered sections made from a NACA 4-digit thickness distribution (an airfoil family chosen only for shape; real LPT sections differ) with chord, thickness and stagger varying root to tip. Root, platform and shroud are stand-in blocks. No drawings or scaled photos are public.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 400 mm | S3 (about 40 cm, secondary press), taken as root platform to tip | +-50 mm |
| `root_chord` | 55 mm | est.: scaled for a late-stage LPT blade of that length | +-15 mm |
| `tip_chord` | 80 mm | est.: plausible for this part type, not published — late-stage LPT blades widen with radius | +-20 mm |
| `root_t_ratio` | 0.14 - | est.: thickness to chord, typical LPT section | +-0.03 |
| `tip_t_ratio` | 0.07 - | est.: plausible for this part type, not published | +-0.02 |
| `camber` | 0.07 - | est.: NACA 4-digit style maximum camber as a fraction of chord, standing in for a turbine section | +-0.03 |
| `twist_root` | 20 deg | est.: plausible for this part type, not published | +-10 deg |
| `twist_tip` | 48 deg | est.: plausible for this part type, not published — stagger relative to the axial direction, root to tip | +-10 deg |
| `platform_l` | 60 mm | est.: plausible for this part type, not published | unknown |
| `platform_w` | 50 mm | est.: plausible for this part type, not published | unknown |
| `platform_t` | 3 mm | est.: plausible for this part type, not published | unknown |
| `root_h` | 35 mm | est.: plausible for this part type, not published | unknown |
| `root_w` | 28 mm | est.: plausible for this part type, not published | unknown |
| `root_l` | 50 mm | est.: plausible for this part type, not published | unknown |
| `shroud_l` | 40 mm | est.: plausible for this part type, not published | unknown |
| `shroud_t` | 3.5 mm | est.: plausible for this part type, not published | unknown |
| `sections` | 6 count | plausible loft sections | - |

## What the evidence pins down

- about 40 cm overall length
- TiAl by EBM, GE9X low-pressure turbine

## Still guessed

- airfoil family, chord, twist and stagger
- root form
- tip shroud and seals
- which of the LPT stages this is
- **Plausible, not from evidence:** six lofted cambered sections with chord 55 to 80 mm, thickness ratio 14 to 7 %, stagger 20 to 48 deg
- **Plausible, not from evidence:** fir-tree root, platform and tip shroud (sizes and the 3 serrations)
- **Plausible, not from evidence:** the blade is solid (real LPT blades may be hollow)

## Model and FT-1

- Bounding box 60.9 × 59.6 × 400.0 mm, volume 172.1 cm³ (671.2 g in TiAl (Ti-48Al-2Cr-2Nb) by handbook density; 459.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.185x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.185 (up axis y, height 59.45 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0892 (up axis y, height 59.45 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0518 (up axis y, height 59.45 mm)
- Fine features: smallest wall 0.185 mm at 0.185 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 10 mm-tall mid-span slice of the airfoil (about 70 x 10 mm) at full size on the T3 plate

## Printing it on FT-1

At 400 mm the blade is far beyond FT-1; the best whole-part scale is about 0.19x, lying on the T3 plate. Print a 10 mm slice of the airfoil at mid-span, at full size, standing on the T3 plate (about 70 mm chord) to measure thin-edge fidelity, or the root block with its serrations. TiAl is not an FT-1 alloy: use Ti-6Al-4V or 316L as a stand-in.
