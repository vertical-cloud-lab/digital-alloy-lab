# Optisys Ka-band 4x4 monopulse tracking array (one-piece LPBF aluminum, replaces 100 parts, 2017): reconstruction

A small directional tracking antenna for aircraft: 16 Ka-band elements whose signals a built-in monopulse network combines into sum and difference beams for pointing. Optisys printed it as one aluminum piece on a Concept Laser machine in place of a 100-part assembly, 95 % lighter, with lead time cut to about two months, and vibration-tested it (S1).

Catalog row `optisys-ka-band-4x4-monopulse-array` in [`../catalog.md`](../catalog.md). Process LPBF, material AlSi10Mg. **Fidelity D**: the sources give the band, the 4x4 monopulse layout, the material, the machine family and 'palm-sized', but no dimension; horns and the internal network are drawn at plausible Ka-band sizes.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`optisys-ka-band-4x4-monopulse-array.step`](optisys-ka-band-4x4-monopulse-array.step), [`optisys-ka-band-4x4-monopulse-array.stl`](optisys-ka-band-4x4-monopulse-array.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The Incredible Shrinking Antenna](https://3dprint.com/178724/3d-printed-antenna-one-component/) (3DPrint.com, 2017-06-21) | copyrighted, cited only | Ka-band 4x4 monopulse array for aircraft; 100 parts to 1; Concept Laser; aluminum; palm-sized; 95 % lighter |
| S2 | [3D metal AM allows 100-to-1 parts reduction for satellite maker OptiSys](https://laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100to1-parts-reduction-for-satellite-maker-optisys) (Laser Focus World, 2017) | copyrighted, cited only | 100-to-1 part reduction |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the layout (4x4, Ka-band, monopulse), aluminum, the Concept Laser machine and 'fits in the palm of a hand'.
2. Elements are drawn as pyramidal horns at a 12 mm pitch (about 1.2 wavelengths at 30 GHz) with 11 mm apertures,
   flaring over 15 mm from WR-28 waveguide (7.11 x 3.56 mm), so the face is 50 mm square (est.).
3. Below, waveguide stubs feed H-plane tees that join each 2x2 sub-array, and four channels run to rear ports with
   M2.5 flange screw holes: a plausible stand-in for the real comparator. Overall 50 x 50 x 36 mm (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pitch` | 12 mm | est.: about 1.2 wavelengths at 30 GHz (10 mm), keeps grating lobes low for a tracking array | +-3 mm |
| `aperture` | 11 mm | est.: horn aperture, pitch minus a 1 mm wall | +-3 mm |
| `wg_a` | 7.112 mm | WR-28 waveguide broad wall (Ka-band standard; band from S1, waveguide est.) | +-0.1 mm |
| `wg_b` | 3.556 mm | WR-28 waveguide narrow wall (standard; est.) | +-0.1 mm |
| `horn_depth` | 15 mm | est.: flare length | +-5 mm |
| `body_h` | 36 mm | est.: horns plus a two-level waveguide comparator | +-10 mm |
| `margin` | 1 mm | est.: outer wall beyond the outer horns | +-0.5 mm |
| `port_hole` | 2.7 mm | est.: M2.5 clearance holes for four WR-28 flange screws per port | +-0.3 mm |

## What the evidence pins down

- 4x4 elements, Ka-band, monopulse, one aluminum piece replacing 100 parts, palm-sized (S1)

## Still guessed

- element type and pitch
- the comparator (sum and difference) waveguide routing
- mounting
- **Plausible, not from evidence:** every dimension (Ka-band at about 30 GHz, WR-28 waveguide)
- **Plausible, not from evidence:** pyramidal horns (real elements may differ)
- **Plausible, not from evidence:** the internal network: H-plane tees per 2x2 sub-array and four rear ports in place of the real monopulse comparator
- **Plausible, not from evidence:** AlSi10Mg: the source says aluminum

## Model and FT-1

- Bounding box 50.0 × 50.0 × 36.0 mm, volume 63.4 cm³ (169.3 g in AlSi10Mg by handbook density; 169.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.417x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.417 (up axis z, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.3 (up axis x, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the horn face full size as an 11 mm slice (50 x 50 x 11 mm) on the T3 plate

## Printing it on FT-1

This is one of the few parts in the set that is near FT-1's scale: the 50 mm square face fits the T3 plate at full
size if printed as an 11 mm slice (the horn layer). The 3.56 mm waveguide gaps and 1 mm horn walls are well within
FT-1's resolution; internal waveguides need a drain path for powder. The whole 36 mm body fits only at 0.3x.
