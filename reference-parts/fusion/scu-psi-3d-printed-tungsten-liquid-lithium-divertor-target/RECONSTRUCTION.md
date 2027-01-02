# SCU-PSI 3D-printed tungsten liquid-lithium divertor target plate (stand-in): reconstruction

A liquid-lithium target that feeds lithium through printed tungsten capillaries to a surface that shields itself with lithium vapor.

Catalog row `scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target` in [`../catalog.md`](../catalog.md). Process LPBF, material W. **Fidelity D**: Only S1's abstract is open, with no dimension or figure: the plate is a typical button target sized to SCU-PSI's 40 mm plasma spot (S2), and the capillary network is a plausible stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target.step` and `scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of a 3D-printed liquid lithium divertor target plate and its interaction with high-density plasma (Plasma Science and Technology, 2024)](https://doi.org/10.1088/2058-6272/ad3c6b) (Sichuan University with the Southwestern Institute of Physics, 2024-04) | abstract read (IOP article page); full text not open | printed tungsten target whose internal capillary size is set by printing; FE design for 10 MW/m2 steady state; wicking simulated and measured at 600 C (Li at the surface within 1 s, 0.062 g/s); plasma exposure in SCU-PSI, with the target temperature leveling off as the discharge current rose (vapor shielding); better heat removal than a W mesh and a multichannel capillary porous system |
| S2 | [Study of plasma interaction with liquid lithium multichannel capillary porous systems in SCU-PSI (Processes 10 (2022) 1852)](https://doi.org/10.3390/pr10091852) (Sichuan University, 2022-09) | CC BY 4.0 | the same lab's SCU-PSI device (argon plasma up to about 1e20 m-3 over a spot about 4 cm across) and its sample stack (target over a Mo lithium crucible, held by a Mo cover) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 25 mm disc, 6 mm thick, with a 2 x 1.5 mm step at its top edge for a cover ring; vertical 0.3 mm capillaries on a 1.2 mm grid over the open face, joined at mid-depth by 0.5 mm cross channels every 3.6 mm in x and y.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 25 mm | est.: a button target inside SCU-PSI's plasma spot, about 40 mm across (S2) | +-10 |
| `thick` | 6 mm | est.: a thin plate over a lithium reservoir, as in the same lab's sample stack (S2) | +-3 |
| `rim_w` | 2 mm | est.: step for the Mo cover ring that holds the target (S2's mounting) | +-1 |
| `rim_h` | 1.5 mm | est.: depth of that step | +-1 |
| `cap_d` | 0.3 mm | est.: capillary diameter; S1 gives none (the same lab's laser-made CPS used 0.12 mm holes, S2) | 0.1-0.5 |
| `pitch` | 1.2 mm | est.: capillary pitch | +-0.5 |
| `feed_d` | 0.5 mm | est.: cross-feed channels joining the capillaries at mid-depth | +-0.3 |
| `feed_pitch` | 3.6 mm | est.: one cross-feed every third capillary row | +-1 |

## What the evidence pins down

- a printed tungsten target with an internal capillary structure that wicks liquid lithium to the plasma-facing surface (S1)
- designed for 10 MW/m2 steady state (S1)
- lithium at the surface within 1 s at 600 C; 0.062 g/s average wicking rate (S1)
- exposed in SCU-PSI (argon plasma, a spot about 40 mm across) (S1, S2)

## Still guessed

- every dimension
- the capillary structure's form and size
- how the target is held and fed
- **Plausible, not from evidence:** the 25 mm by 6 mm plate and its rim step
- **Plausible, not from evidence:** 221 vertical 0.3 mm capillaries on a 1.2 mm grid
- **Plausible, not from evidence:** 0.5 mm cross-feed channels at mid-depth
- **Plausible, not from evidence:** the printing process (the abstract says only '3D printing')

## Model and FT-1

- Bounding box 25.0 × 25.0 × 6.0 mm, volume 2.6 cm³ (50.2 g in W by handbook density; 6.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.43 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.832 (up axis z, height 6.0 mm)
- Fine features: smallest channel/hole 0.3 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole stand-in fits at full size; its 0.3 mm capillaries are below FT-1's resolution

## Printing it on FT-1

The whole stand-in (25 x 25 x 6 mm) fits T3 or D40 at full size, but its 0.3 mm capillaries are below FT-1's resolution (holes under 0.4 mm, est.) and would close: printed whole it is a test of where capillaries stop clearing, not a working wick. Tungsten itself is outside FT-1's powders.
