# Lufthansa Technik V2500 inlet-cowl anti-ice duct A-Link (LPBF titanium spare part, Premium Aerotec, EASA 2022): reconstruction

A small load-bearing link in the inlet cowl of the IAE V2500 engine: nine of them hold the ring-shaped hot-air anti-ice duct, and vibration wears their holes so they are replaced every few years. Lufthansa Technik designed a titanium LPBF replacement for the forged original, Premium Aerotec prints it at Varel, and EASA certified it in 2022 (S1).

Catalog row `lufthansa-technik-v2500-anti-ice-a-link` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: the source gives the function, material, process and count per engine but no dimension or drawing; the A-shaped three-eye link and its size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lufthansa-technik-v2500-anti-ice-a-link.step`](lufthansa-technik-v2500-anti-ice-a-link.step), [`lufthansa-technik-v2500-anti-ice-a-link.stl`](lufthansa-technik-v2500-anti-ice-a-link.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Load-bearing metal 3D printed A-Link spare part approved by EASA](https://www.voxelmatters.com/load-bearing-metal-3d-printed-a-link-spare-part-approved-by-easa/) (VoxelMatters, 2022-06-09) | copyrighted, cited only | V2500 anti-icing, nine per inlet cowl, titanium to 300 C, LPBF, replaces a forging |
| S2 | [Lufthansa Technik and Premium AEROTEC reach milestone in additive manufacturing](https://www.lufthansa-technik.com/en/lufthansa-technik-and-premium-aerotec-reach-milestone-in-additive-manufacturing-6126cb796458a46b) (Lufthansa Technik, 2022-06) | copyrighted, cited only | release with photo (not opened) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function, the count (nine per inlet cowl), titanium and LPBF; no size.
2. Drawn as an A: two cowl-side eyes 50 mm apart and a duct-side eye 45 mm above them, 16 mm bosses with 6.4 mm bores,
   8 mm thick, joined by 7 x 5 mm legs and a cross bar (all est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_span` | 50 mm | est.: distance between the two cowl-side eyes | +-20 mm |
| `apex_h` | 45 mm | est.: height of the duct-side eye above the base line | +-20 mm |
| `eye_od` | 16 mm | est.: eye boss diameter | +-5 mm |
| `bore` | 6.4 mm | est.: 1/4 in bolt or bushing bore | +-1.5 mm |
| `thick` | 8 mm | est.: eye thickness | +-3 mm |
| `web_w` | 7 mm | est.: leg width | +-2 mm |
| `web_t` | 5 mm | est.: leg thickness | +-2 mm |

## What the evidence pins down

- titanium LPBF replacement for a forged link; nine per V2500 inlet cowl fix the anti-ice duct ring; up to 300 C (S1)

## Still guessed

- shape, size and hole sizes
- bushings
- **Plausible, not from evidence:** the A shape with three eyes and a cross bar (from the name)
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** Ti-6Al-4V: the source says titanium

## Model and FT-1

- Bounding box 66.0 × 61.0 × 8.0 mm, volume 7.2 cm³ (31.7 g in Ti-6Al-4V by handbook density; 19.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.787x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.787 (up axis z, height 8.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.478 (up axis z, height 8.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.278 (up axis z, height 8.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole link full size lying flat would need 66 x 61 mm: print it at 0.75x on the T3 plate, or a full-size 11 mm slab of the apex eye and legs

## Printing it on FT-1

The link (about 66 x 61 x 8 mm, est.) is a little wider than the T3 plate's 47 mm usable depth when lying flat, so
print it at 0.75x or turn it on edge as an 11 mm slab; the 5 mm legs and 6.4 mm bores are well within FT-1's range.
