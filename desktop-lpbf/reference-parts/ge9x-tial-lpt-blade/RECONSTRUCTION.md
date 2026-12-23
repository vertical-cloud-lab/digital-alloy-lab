# GE9X titanium-aluminide LPT blade (stated length, plausible airfoil): reconstruction

Low-pressure turbine blade of the GE9X: printed in TiAl by electron-beam melting at Avio Aero, lighter than the nickel alloy it replaces (S1, S2).

Catalog row `ge9x-tial-lpt-blade` in [`../catalog.md`](../catalog.md). Process EBM, material TiAl (Ti-48Al-2Cr-2Nb). **Fidelity D**: the 40 cm length is stated by GE (S5); the chord, platform and tip-shroud lengths are scaled to it from a GE photo of Avio's printed blades for four engines (S2), but which blade is the GE9X's is not stated and the phone in the photo would make the two largest 413-455 mm, so only proportions are used; airfoil sections, twist, root and platform width are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge9x-tial-lpt-blade.step`](ge9x-tial-lpt-blade.step), [`ge9x-tial-lpt-blade.stl`](ge9x-tial-lpt-blade.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Avio produces jet engine titanium turbine blades using high power EBM](https://www.metal-am.com/avio-produces-jet-engine-titanium-turbine-blades-using-high-power-electron-beam-melting-system/) (Metal AM magazine, 2018) | copyrighted, cited only | TiAl blades by EBM for the GE9X LPT |
| S2 | [This electron gun builds jet engines](https://www.ge.com/news/reports/this-electron-gun-builds-jet-engines) (GE Reports, 2014) | copyrighted, cited only | TiAl LPT blades by EBM; photo 'Avio 3D-printed LPT blades for the LEAP, GEnx, GE90 and GE9X jet engines' (four blades and a BlackBerry Curve-type phone), read for the chord, platform and shroud proportions |
| S3 | [Secondary press reports of blade length](see catalog row) (press (per catalog), 2018) | copyrighted, cited only | blades about 40 cm long (superseded by S5) |
| S5 | [Adding it up: this factory is 3D printing arm-sized metal parts for the world's largest jet engine](https://www.ge.com/news/reports/adding-it-up-this-factory-is-3d-printing-arm-sized-metal-parts-for-the-worlds-largest-jet-engine/) (GE Reports, 2019) | copyrighted, cited only | Cameri's Arcam printers each build 'several of the 40-centimeter-long blades at once'; 'arm-sized' GE9X blades (read directly 2026-12-13) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Length from GE's own report: '40-centimeter-long blades' (S5). Chord, platform and tip-shroud lengths are read from the GE Reports photo of Avio's printed LPT blades (S2: the two largest blades, as fractions of their length) and scaled to 40 cm; the phone in that photo would make those blades 413-455 mm, so which one is the GE9X's is uncertain. The airfoil is lofted through six cambered sections made from a NACA 4-digit thickness distribution (an airfoil family chosen only for shape; real LPT sections differ) with chord, thickness and stagger varying root to tip. Root and platform width are stand-ins; no drawing is public.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 400 mm | S5 (stated: '40-centimeter-long blades'), taken as root to tip-shroud top | +-20 mm |
| `root_chord` | 82 mm | S2 photo: projected airfoil width just above the platform, 0.19-0.22 of the length on the two largest blades, at S5's 40 cm (a projected width, so a lower bound) | +-15 % |
| `tip_chord` | 90 mm | S2 photo: projected width below the tip shroud, 0.21-0.24 of the length, at 40 cm — the photo shows the airfoil nearly parallel-sided, slightly wider at the tip | +-15 % |
| `root_t_ratio` | 0.14 - | est.: thickness to chord, typical LPT section | +-0.03 |
| `tip_t_ratio` | 0.07 - | est.: plausible for this part type, not published | +-0.02 |
| `camber` | 0.07 - | est.: NACA 4-digit style maximum camber as a fraction of chord, standing in for a turbine section | +-0.03 |
| `twist_root` | 20 deg | est.: plausible for this part type, not published | +-10 deg |
| `twist_tip` | 48 deg | est.: plausible for this part type, not published — stagger relative to the axial direction, root to tip | +-10 deg |
| `platform_l` | 130 mm | S2 photo: the largest blade's platform is 107 px of 325 px, at 40 cm | +-25 % |
| `platform_w` | 50 mm | est.: plausible for this part type, not published | unknown |
| `platform_t` | 3 mm | est.: plausible for this part type, not published | unknown |
| `root_h` | 35 mm | est.: plausible for this part type, not published | unknown |
| `root_w` | 28 mm | est.: plausible for this part type, not published | unknown |
| `root_l` | 50 mm | est.: plausible for this part type, not published | unknown |
| `shroud_l` | 130 mm | S2 photo: the largest blade's tip shroud (with two seal fins) is 106 px of 325 px, at 40 cm | +-25 % |
| `shroud_t` | 3.5 mm | est.: plausible for this part type, not published | unknown |
| `sections` | 6 count | plausible loft sections | - |

## What the evidence pins down

- 40 cm length (S5)
- TiAl by EBM, GE9X low-pressure turbine
- a nearly parallel-sided airfoil about 0.2 of the length wide, with a platform and a two-fin tip shroud each about a third of the length long (S2 photo)

## Still guessed

- airfoil family, chord, twist and stagger
- root form
- tip shroud and seals
- which of the LPT stages this is
- **Plausible, not from evidence:** six lofted cambered sections (chord 82 to 90 mm from the photo; thickness ratio 14 to 7 %, stagger 20 to 48 deg assumed)
- **Plausible, not from evidence:** fir-tree root, platform and tip shroud (sizes and the 3 serrations)
- **Plausible, not from evidence:** the blade is solid (real LPT blades may be hollow)

## Model and FT-1

- Bounding box 130.0 × 66.9 × 400.0 mm, volume 265.0 cm³ (1033.4 g in TiAl (Ti-48Al-2Cr-2Nb) by handbook density; 707.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.165x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.165 (up axis y, height 66.88 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.089 (up axis x, height 130.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0517 (up axis x, height 130.0 mm)
- Fine features: smallest wall 0.165 mm at 0.165 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a 10 mm-tall mid-span slice of the airfoil (about 86 x 10 mm) at full size on the T3 plate

## Printing it on FT-1

At 400 mm the blade is far beyond FT-1; the best whole-part scale is about 0.19x, lying on the T3 plate. Print a 10 mm slice of the airfoil at mid-span, at full size, standing on the T3 plate (about 86 mm chord) to measure thin-edge fidelity, or the root block with its serrations. TiAl is not an FT-1 alloy: use Ti-6Al-4V or 316L as a stand-in.
