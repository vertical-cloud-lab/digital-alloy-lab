# DIII-D high-field-side reflectometer: LPBF GRCop-84 double-ridged horn antenna (41.5 mm version): reconstruction

Microwave horn of DIII-D's high-field-side scrape-off-layer reflectometer, printed in GRCop-84 for the ridges.

Catalog row `diii-d-grcop84-reflectometer-horn-antennas` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity B**: every internal design variable of the printed antenna (waveguide, slot, ridges, cavity, horn length and aperture) is in S1 table A.1 and the ridge law in S1 eq. 6; the wall thickness, outer body and mounting ears are estimated from S1 fig. 4.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-grcop84-reflectometer-horn-antennas.step` and `diii-d-grcop84-reflectometer-horn-antennas.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Automated design of an additive manufactured compact broadband antenna for plasma reflectometry (Fusion Eng. Des. 211, 114810)](https://doi.org/10.1016/j.fusengdes.2025.114810) (MIT Plasma Science and Fusion Center; Oak Ridge National Laboratory, 2025-02) | copyrighted, cited only (DOE accepted manuscript: https://www.osti.gov/biblio/3027582) | table A.1 design variables of both printed versions; eq. 6 ridge law; sec. 3: 41.5 mm tall, 19.6 x 24.5 mm aperture; fig. 2 variable definitions; fig. 4 3D model with mounting and coax holes; fig. 7 build plate; fig. 13 the 57 mm pair installed; GRCop-84 by SLM, chemo-mechanically finished (Ra 0.83 um) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rectangular block around a 14.5 x 5.8 x 12.5 mm waveguide, then a lofted shell flaring over 27 mm to a 24.5 x 19.6 mm mouth (2 mm walls, est.). Two 7.22 mm ridges leave a 1.74 mm slot in the waveguide; in the horn, two 5 mm ridges follow S1's exponential gap law until they meet the walls at the mouth. A coax-pin hole enters one broad wall 5 mm in front of the back wall; mounting ears with four holes sit at the back.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `total` | 41.5 mm | S1 sec. 3: total height 41.5 mm | +-0 |
| `ap_h` | 19.6 mm | S1 sec. 3: aperture 19.6 x 24.5 mm inside the walls (19.6 across the ridges) | +-0 |
| `ap_w` | 24.5 mm | S1 table A.1: horn width 24.5 mm | +-0 |
| `horn_len` | 27 mm | S1 table A.1: horn height (axial length of the flare) 27 mm | +-0 |
| `wg_len` | 12.5 mm | S1 table A.1: waveguide length 12.5 mm | +-0 |
| `wg_w` | 14.5 mm | S1 table A.1: waveguide width (ridge side) 14.5 mm | +-0 |
| `wg_h` | 5.8 mm | S1 table A.1: waveguide height 5.8 mm | +-0 |
| `wg_ridge_w` | 7.22 mm | S1 table A.1: waveguide ridge width 7.22 mm | +-0 |
| `s0` | 1.74 mm | S1 table A.1: slot width between the ridges 1.74 mm (s0 in eq. 6) | +-0 |
| `cavity` | 5 mm | S1 table A.1: cavity length, back wall to the coax pin center, 5 mm | +-0 |
| `ridge_w` | 5 mm | S1 table A.1: ridge width in the horn 5 mm | +-0 |
| `lam` | 0.085 1/mm | S1 table A.1: ridge decay constant 0.085 (per mm; gives the 19.6 mm aperture at 27 mm) | +-0 |
| `wall` | 2 mm | est.: back wall 41.5 - 27 - 12.5 = 2 mm; side walls taken the same | +-1 |
| `pin_d` | 1.8 mm | est.: coax pin hole; S1 gives the pin as '0.7 inch' (read as 0.07 in, 1.78 mm) | +-0.5 |
| `ear_w` | 32 mm | est.: mounting ears at the back with four holes (S1 fig. 4) | +-6 |
| `ear_t` | 3 mm | est. | +-1 |
| `ear_hole` | 2.2 mm | est.: M2 clearance | +-0.5 |

## What the evidence pins down

- 41.5 mm tall; 24.5 x 19.6 mm aperture; 27 mm horn on a 12.5 mm double-ridged waveguide (S1)
- 1.74 mm slot between 7.22 mm waveguide ridges; 5 mm horn ridges receding by gap = 2(exp(0.085x)-1)+1.74 (S1)
- SLM GRCop-84, chemo-mechanically finished to Ra 0.83 um; pair installed in an HFS tile, operating since 2022 (S1)

## Still guessed

- wall thickness and outer shape
- the coax boss and mounting
- the ridge transition at the throat
- **Plausible, not from evidence:** 2 mm walls throughout
- **Plausible, not from evidence:** straight-flared outer shell
- **Plausible, not from evidence:** mounting ears with four M2 holes at the back
- **Plausible, not from evidence:** waveguide ridges running from the back wall to the throat

## Model and FT-1

- Bounding box 32.0 × 23.6 × 41.5 mm, volume 7.5 cm³ (65.9 g in GRCop-84 by handbook density; 20.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.636x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.466 (up axis y, height 23.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.636 (up axis y, height 23.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.451 (up axis x, height 32.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm center slab (both ridges, slot and flare), lying on its cut face

## Printing it on FT-1

Too tall to stand on FT-1 (41.5 mm). Print an 11 mm slab through the antenna's center, lying on its cut face: it holds the whole exponential ridge profile, the 1.74 mm slot and the flare at full size.
