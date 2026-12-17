# LPBF curved bone-cutting chisel and triple drill sleeve (One Click Metal, 2026 showcase): reconstruction

Patient-specific orthopedic instruments printed in a hospital: the chisel cuts bone along a planned curved line and the sleeve holds three drill paths for screw placement.

Catalog row `one-click-metal-curved-bone-chisel-and-triple-drill-sleeve` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: The press item states only the two instrument types and their function; no dimension, alloy or drawing is published and the photos were not viewed. Every size is estimated from typical osteotomes and drill guides. The alloy is also assumed (316L).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.step`](one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.step), [`one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.stl`](one-click-metal-curved-bone-chisel-and-triple-drill-sleeve.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [One Click Metal showcases surgical tools made with Additive Manufacturing](https://www.metal-am.com/one-click-metal-showcases-surgical-tools-made-with-additive-manufacturing/) (Metal AM magazine, 2026-01-06) | copyrighted, cited only | existence and function: a curved bone-cutting chisel for orthopedic work and a triple drill sleeve that aligns drill paths during screw placement (search snippet; the page refused the runner, photos not viewed) |
| S2 | [One Click Metal enables patient-specific implants at Lerdsin Hospital](https://www.metal-am.com/one-click-metal-enables-patient-specific-implants-at-lerdsin-hospital/) (Metal AM magazine, 2026-01-29) | copyrighted, cited only | the machine class: laser powder bed fusion with 200 W fiber lasers (snippet) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the two tools; no numbers are published, so both are drawn as typical instruments (est.).
2. Chisel: a 35 mm long blade cut from a thin cylindrical shell (30 mm radius, 15 mm chord), a 3 mm bevel at the edge, a 6 mm
   round shaft and a 12 mm handle, 110 mm in all.
3. Sleeve: a 26 x 9 x 30 mm block with three 3 mm bores 8 mm apart, outer two splayed 8 deg. Laid on its side beside the chisel.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chisel_len` | 110 mm | est.: osteotome blade plus integral handle, typical 100-150 mm | +-30 mm |
| `blade_w` | 15 mm | est.: curved osteotome blade width, typical 10-20 mm | +-5 mm |
| `blade_t` | 1.5 mm | est.: blade thickness (0.2 mm above FT-1's 0.40 mm wall line) | +-0.5 mm |
| `blade_len` | 35 mm | est.: curved cutting blade length | +-10 mm |
| `blade_arc_r` | 30 mm | est.: blade curvature radius across its width (a gouge-like curved chisel) | +-10 mm |
| `handle_d` | 12 mm | est.: round integral handle diameter | +-3 mm |
| `sleeve_len` | 30 mm | est.: sleeve body length along the drill axes | +-8 mm |
| `sleeve_w` | 26 mm | est.: sleeve block width across three bores | +-6 mm |
| `sleeve_t` | 9 mm | est.: sleeve block thickness | +-3 mm |
| `bore_d` | 3 mm | est.: bore for a 2.5 mm drill (3.2 mm screws' pilot) with 0.5 mm clearance | +-0.5 mm |
| `bore_pitch` | 8 mm | est.: center distance of adjacent bores | +-2 mm |
| `bore_splay_deg` | 8 deg | est.: outer bores diverge from the center one by this angle (aligns screw paths) | +-4 deg |

## What the evidence pins down

- a curved chisel and a three-bore drill sleeve are LPBF instruments of one maker (S1)
- printed on a 200 W fiber-laser LPBF system (S2)

## Still guessed

- all dimensions
- alloy
- whether the sleeve bores are parallel or splayed
- handle shape
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** 316L as the alloy
- **Plausible, not from evidence:** a gouge-shaped blade with a 3 mm bevel
- **Plausible, not from evidence:** three bores splayed by 8 deg
- **Plausible, not from evidence:** the two instruments are drawn 25 mm apart side by side in one file for convenience; they are separate parts

## Model and FT-1

- Bounding box 110.0 × 37.2 × 32.0 mm, volume 13.5 cm³ (107.3 g in 316L by handbook density; 36.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.344x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis z, height 32.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.325 (up axis y, height 37.19 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.189 (up axis y, height 37.19 mm)
- Fine features: none flagged
- Full-size section that fits: the whole triple drill sleeve (about 30 x 26 x 9 mm) at full size, and the chisel blade end (35 mm)

## Printing it on FT-1

The sleeve (30 x 26 x 9 mm) fits the D40 plate whole; the chisel is 110 mm long, just over the T3 plate (108 mm usable), so print
its 35 mm blade and shaft only. The 1.5 mm blade is above FT-1's 0.40 mm wall line; the 3 mm bores are well above the
0.8 mm hole line, so the sleeve checks bore roundness over 30 mm of depth. Print the sleeve with its bores vertical.
