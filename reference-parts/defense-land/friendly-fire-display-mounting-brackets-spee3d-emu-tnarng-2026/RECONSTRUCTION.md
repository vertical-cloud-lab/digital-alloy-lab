# Friendly-fire prevention display mounting bracket, cold-spray printed on SPEE3D's EMU (Tennessee ARNG, 2026): reconstruction

Bracket that holds a friendly-fire prevention display (a combat identification or blue-force display, est.) on a Tennessee Army National Guard vehicle. Soldiers cold-spray printed the brackets on SPEE3D's Expeditionary Manufacturing Unit in February 2026, where the usual route is ordering a whole assembly at high cost (S1, S2).

Catalog row `friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D XSPEE3D in the EMU), heat treated and machined (est.), material Al 6061. **Fidelity D**: the brackets are named in one sentence (S1, S2); no photo, display model, count or dimension is public, and none of the demonstration photos (S3) shows them. One bracket is drawn as a generic gusseted L-bracket with base slots and a VESA 75 display pattern. The alloy is not stated: aluminum 6061, the EMU's usual feedstock for light brackets, is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026.step`](friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026.step), [`friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026.stl`](friendly-fire-display-mounting-brackets-spee3d-emu-tnarng-2026.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [University of Tennessee, Knoxville (DARC), Tennessee Army National Guard & DEVCOM Army Research Laboratory (case study)](https://www.spee3d.com/case_study/tennessee-army-national-guard/) (SPEE3D, 2026) | copyrighted, cited only | 'Multiple survivability-critical components produced on demand, including a MEDEVAC generator cover and friendly-fire prevention mounting brackets'; the EMU (XSPEE3D printer and SPEE3Dcell post-processing) |
| S2 | [From six weeks to ten hours: SPEE3D is closing the U.S. Army's forward logistics gap](https://3dprintingindustry.com/news/from-six-weeks-to-ten-hours-spee3d-is-closing-the-u-s-armys-forward-logistics-gap-249613/) (3D Printing Industry, 2026-03-05) | copyrighted, cited only | 'mounting brackets for a friendly-fire prevention display, components that would traditionally require ordering entire assemblies at a high cost' |
| S3 | [Critical components on demand (UT Tickle College of Engineering news)](https://tickle.utk.edu/news/critical-components-on-demand/) (University of Tennessee, 2026-04) | copyrighted, cited only | photos of the demonstration and a table of printed parts (small fittings, blocks, a slotted cover); no part identifiable as the brackets |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 name the part and nothing more; S3's photos do not show it.
2. Drawn as a generic display bracket: a 100 x 60 mm base with two M8 slots, a 100 mm upright with a VESA 75 hole
   square and a 30 mm cable pass, 6 mm plate, and two 45 mm gussets.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 100 mm | est.: bracket width for a vehicle display of the tablet class | +-35 % |
| `base_d` | 60 mm | est.: base depth on the vehicle mounting surface | +-35 % |
| `upright_h` | 100 mm | est.: upright height, enough for a 75 mm hole square | +-35 % |
| `thick` | 6 mm | est.: plate thickness for an as-sprayed and machined aluminum bracket | +-35 % |
| `gusset` | 45 mm | est.: gusset legs | +-35 % |
| `vesa` | 75 mm | est.: VESA MIS-D 75 mm hole square, common on vehicle displays | +-25 mm |
| `vesa_hole` | 5.5 mm | M5 clearance (VESA 75 uses M4 or M5 screws) | +-1 mm |
| `slot_w` | 8.5 mm | est.: M8 clearance slots in the base, for adjustment on the vehicle | +-2 mm |
| `slot_l` | 20 mm | est.: base slot length | +-30 % |

## What the evidence pins down

- mounting brackets for a friendly-fire prevention display, cold-spray printed on the EMU in the February 2026 Tennessee demonstration instead of ordering a whole assembly (S1, S2)

## Still guessed

- the display and vehicle
- shape, size, count and alloy
- **Plausible, not from evidence:** the whole shape: L-bracket, gussets, base slots, VESA pattern, cable pass
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** that the display mounts on a flat face (it could be a pole or rail clamp)

## Model and FT-1

- Bounding box 100.0 × 60.0 × 100.0 mm, volume 102.7 cm³ (277.3 g in Al 6061 by handbook density; 274.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis y, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis y, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.15 (up axis x, height 100.0 mm)
- Fine features: none flagged
- Full-size section that fits: the corner with a gusset and one base slot: about 50 x 47 x 11 mm on T3, or the upright plate (6 mm) flat

## Printing it on FT-1

At about 100 x 60 x 100 mm the bracket needs about 0.11x to fit the T3 plate whole (its 11 mm build height), or lay
the upright and base as separate 6 mm plates: each is 100 mm long and fits the T3 plate's length, but the upright
(100 mm tall) does not fit its 47 mm width, so print a 47 mm strip of it. The real part is cold-sprayed; AlSi10Mg
is the LPBF stand-in.
