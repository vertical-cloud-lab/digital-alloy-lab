# SLM needle-grasping jaw pair with a cross-hatched gripping surface (Imperial College flexible robot): reconstruction

The grasping tip of a needle driver on a flexible robotic surgical instrument; printing the jaws directly lets the gripping surface carry textured features that hold a suture needle.

Catalog row `imperial-hamlyn-slm-needle-driver-jaws-flexible-robot` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material 316L. **Fidelity D**: Only the abstract was read; it names the process (direct SLM) and that gripping-surface features were compared. No dimension, alloy or drawing is available: the jaw size, the cross-hatch pitch and depth and the pivot are estimates for a typical 3-4 mm needle driver.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`imperial-hamlyn-slm-needle-driver-jaws-flexible-robot.step`](imperial-hamlyn-slm-needle-driver-jaws-flexible-robot.step), [`imperial-hamlyn-slm-needle-driver-jaws-flexible-robot.stl`](imperial-hamlyn-slm-needle-driver-jaws-flexible-robot.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing of improved needle grasping instrument for flexible robotic surgery](https://doi.org/10.1109/IROS.2017.8206072) (Seneci CA, Gras G, Wisanuvej P, Shang J, Yang G-Z, IEEE/RSJ IROS 2017, pp. 2524-2530, 2017) | copyrighted, cited only | abstract only: improved needle-grasping jaws for flexible robotic instruments, produced directly by selective laser melting; several gripping-surface feature designs compared |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract names SLM jaws with gripping-surface features, nothing more, so a 8 x 3 x 1.4 mm jaw with a 1.5 mm hub is drawn (est.).
2. The inner face carries a 0.5 mm pitch cross-hatch 0.2 mm deep (est.); a 0.8 mm pivot bore passes through the hub.
3. The second jaw is the first mirrored across the closing plane, 0.15 mm apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `jaw_len` | 8 mm | est.: needle-driver jaw length for a 3-4 mm flexible-robot instrument | +-2 mm |
| `jaw_w` | 3 mm | est.: jaw width, fits inside a 3.5 mm instrument | +-0.5 mm |
| `jaw_t` | 1.4 mm | est.: jaw thickness each | +-0.3 mm |
| `hub_r` | 1.5 mm | est.: pivot boss radius equal to half the jaw width | +-0.3 mm |
| `pivot_d` | 0.8 mm | est.: pivot pin bore | +-0.2 mm |
| `groove_pitch` | 0.5 mm | est.: cross-hatch pitch on the gripping face (feature compared in S1) | +-0.2 mm |
| `groove_depth` | 0.2 mm | est.: cross-hatch depth, 0.2 mm above FT-1's finest 'below' line | +-0.1 mm |
| `cable_d` | 0.5 mm | est.: tendon through-hole at the hub | +-0.1 mm |
| `gap` | 0.15 mm | est.: clearance between closed jaws | +-0.05 mm |

## What the evidence pins down

- jaws printed directly by SLM, not machined, with a needle-gripping surface feature (S1)

## Still guessed

- all dimensions
- the actual feature designs compared
- alloy
- **Plausible, not from evidence:** all sizes
- **Plausible, not from evidence:** cross-hatch as the gripping feature
- **Plausible, not from evidence:** 316L as the alloy
- **Plausible, not from evidence:** a bare pivot bore without the hub details
- **Plausible, not from evidence:** jaws drawn closed with 0.15 mm gap

## Model and FT-1

- Bounding box 9.5 × 3.0 × 3.0 mm, volume 0.1 cm³ (0.6 g in 316L by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.73 (up axis y, height 2.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 3.68 (up axis y, height 2.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 2.14 (up axis y, height 2.95 mm)
- Fine features: none flagged
- Full-size section that fits: the whole jaw pair at full size (about 9.5 x 3.1 x 3 mm), a dozen on the D25 sleeve

## Printing it on FT-1

The jaw pair is about 9.5 mm long and 3 mm wide, so many fit on any FT-1 bed. The 0.5 mm cross-hatch with 0.2 mm
depth sits at FT-1's resolution edge (0.4 mm walls near the limit), and the 0.8 mm pivot bore is at the hole line: a useful test of
fine textured surfaces. Print the jaws standing on their back (gripping face vertical) so the grooves are overhang-free.
