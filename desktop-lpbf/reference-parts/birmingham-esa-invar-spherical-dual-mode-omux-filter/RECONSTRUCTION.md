# University of Birmingham 4th-order spherical dual-mode Invar OMUX channel filter, 11.48 GHz (LPBF, silver plated): reconstruction

Narrowband channel filter for a satellite output multiplexer (OMUX), where each high-power channel is filtered before the channels are combined on a manifold to the antenna; Invar's near-zero expansion keeps the passband from drifting as the filter heats (tempco < 2 ppm/K over 20-160 C), removing the need for compensation hardware (S1).

Catalog row `birmingham-esa-invar-spherical-dual-mode-omux-filter` in [`../catalog.md`](../catalog.md). Process LPBF, material Invar 36. **Fidelity C**: the two cavity radii and the center frequency are stated (S1, B-level for the resonators); the shell, irises, waveguide ports and flanges are estimates because the paper's figures were not reachable.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`birmingham-esa-invar-spherical-dual-mode-omux-filter.step`](birmingham-esa-invar-spherical-dual-mode-omux-filter.step), [`birmingham-esa-invar-spherical-dual-mode-omux-filter.stl`](birmingham-esa-invar-spherical-dual-mode-omux-filter.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A Narrowband 3-D Printed Invar Spherical Dual-Mode Filter With High Thermal Stability for OMUXs](https://doi.org/10.1109/tmtt.2022.3152795) (University of Birmingham (Qian, Wang et al.), IEEE Trans. Microwave Theory Tech., 2022) | copyrighted, cited only | cavity radii 10.954-11.025 mm; 4th order; 11.483 GHz, 0.47 % FBW; Concept Laser M2; post-processing; porosity 2.3 %; IL about 1 dB; Qu about 5,800; tempco < 2 ppm/K over 20-160 C (row data; the accepted manuscript at research.birmingham.ac.uk refused the runner) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Cavity radii (10.954 and 11.025 mm) and the 11.483 GHz center frequency from S1; check: the sphere's TM101 mode
   (ka = 2.744) for r = 10.954 mm is at 11.95 GHz unloaded, so the stated passband sits about 4 % lower, as the
   coupling irises and perturbations would put it.
2. WR-75 waveguide (19.05 x 9.525 mm) from the band; 2 mm shell, 7 mm iris and 9 mm port slots are estimates.
3. The real filter's outer form (the paper's figures) was not reachable; spheres with stubs and flanges are drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `f0` | 11.483 GHz | S1 (stated) | +-0 |
| `cavity_r1` | 10.954 mm | S1 (stated, smaller of the two radii) | +-0.005 |
| `cavity_r2` | 11.025 mm | S1 (stated, larger of the two radii) | +-0.005 |
| `wall` | 2 mm | est.: printed Invar shell around each sphere | +-0.7 |
| `iris_dia` | 7 mm | est.: inter-cavity coupling aperture for 0.47 % FBW | +-2 |
| `iris_thk` | 2 mm | est. | +-1 |
| `wg_a` | 19.05 mm | standard WR-75 (Ku band, 10-15 GHz) broad wall, chosen from the band | +-0 |
| `wg_b` | 9.525 mm | standard WR-75 narrow wall | +-0 |
| `wg_len` | 15 mm | est.: waveguide stub to the flange | +-5 |
| `port_iris_w` | 9 mm | est.: input/output coupling slot width | +-3 |
| `flange` | 38.3 mm | est.: square WR-75 flange (UBR120-size); at this cavity spacing the two flanges merge into one port plate | +-3 |
| `flange_t` | 5 mm | est. | +-2 |
| `flange_hole` | 3.4 mm | est.: M3 clearance, 4 holes | +-0.5 |
| `bump_r` | 1.2 mm | plausible: mode-coupling perturbations at 45 deg instead of tuning screws | unknown |

## What the evidence pins down

- two spherical dual-mode cavities of radius 10.954 and 11.025 mm (S1); the sphere's TM101 mode alone falls at 11.95 GHz for r = 10.954 mm, close to the stated 11.483 GHz once coupling and perturbations load it
- 4th order from two dual-mode cavities; Ku band, so WR-75 waveguide interfaces (est.)
- Invar printed on a Concept Laser M2, EDM-removed, ground, vibration-polished and silver plated (S1)

## Still guessed

- iris shapes and sizes, the coupling elements and how the I/O is arranged
- wall thickness and outer shape (likely a block with mounting feet rather than bare spheres)
- flanges
- **Plausible, not from evidence:** mode-coupling bumps at 45 deg
- **Plausible, not from evidence:** input/output on top of each sphere through WR-75 stubs
- **Plausible, not from evidence:** the inter-cavity circular iris size
- **Plausible, not from evidence:** flange size and holes

## Model and FT-1

- Bounding box 62.3 × 38.3 × 41.1 mm, volume 21.1 cm³ (170.1 g in Invar 36 by handbook density; 56.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.392x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.287 (up axis y, height 38.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.392 (up axis y, height 38.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.313 (up axis y, height 38.3 mm)
- Fine features: none flagged
- Full-size section that fits: the inter-cavity iris region (a 30 mm disc of shell with the 7 mm iris, 6 mm thick) full size on the D40 plate

## Printing it on FT-1

The filter is about 62 x 38 x 41 mm: it fits the T3 plate's footprint but not its 11 mm height, so the whole part
prints at about 0.27x on T3 or 0.39x on D40, which detunes it completely (RF parts only work full size). Useful
FT-1 prints are full-size details: the inter-cavity iris plate, or a quarter-sphere shell segment (r 11 mm,
2 mm wall) to measure the as-printed radius against the 10.954 mm target and the surface roughness that sets Q.
