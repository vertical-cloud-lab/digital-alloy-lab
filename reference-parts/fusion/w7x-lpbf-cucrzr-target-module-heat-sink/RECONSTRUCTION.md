# W7-X tungsten divertor: single-piece LPBF CuCrZr target-module heat sink with integrated manifold (280 mm mock-up): reconstruction

Water-cooled CuCrZr heat sink of a W7-X divertor target module, one printed part instead of many welded elements.

Catalog row `w7x-lpbf-cucrzr-target-module-heat-sink` in [`../catalog.md`](../catalog.md). Process LPBF, material CuCrZr. **Fidelity D**: the 280 x 280 mm mock-up size, the ~50 mm module thickness and the one-inlet/one-outlet integrated manifold are stated (S1, S2); channel layout, thickness split and ports are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `w7x-lpbf-cucrzr-target-module-heat-sink.step` and `w7x-lpbf-cucrzr-target-module-heat-sink.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor (IAEA FEC 2025 synopsis)](https://conferences.iaea.org/event/392/contributions/35734/attachments/19767/33819/RICHOU_TECH.pdf) (CEA IRFM, IPP, FZJ, F4E and partners, 2025) | copyrighted, cited only | single CuCrZr heat sink with integrated manifold, one inlet and one outlet; ~1 mm Cu interlayer; 10 MW/m2; fig. 2 AM mock-up |
| S2 | [Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)](https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf) (CEA IRFM for EUROfusion WPDIV, 2024-10-15) | copyrighted, cited only | module about 0.4 x 0.6 m x 50 mm; mock-up CuCrZr part 280 x 280 mm; 99.8 % dense |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Flat 280 x 280 mm CuCrZr plate with parallel channels fed from two integrated edge manifolds and one inlet and one outlet port on the back, following S1's description (single heat sink, integrated manifold, two connections). The W cover and the Cu interlayer go on the top face and are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 280 mm | S2: mock-up CuCrZr part 280 mm x 280 mm | +-0 |
| `wid` | 280 mm | S2: mock-up CuCrZr part 280 mm x 280 mm | +-0 |
| `thk` | 40 mm | S2: full module about 50 mm thick including W armor and interlayer; heat sink taken as 40 mm (est.) | +-10 |
| `ch_w` | 8 mm | est.: rectangular channels under the plasma face | +-3 |
| `ch_h` | 6 mm | est. | +-3 |
| `ch_pitch` | 14 mm | est.: 19 channels across the 280 mm width | +-4 |
| `ch_depth` | 5 mm | est.: CuCrZr between channel roof and the plasma face (a 1 mm Cu interlayer and W cover go on top) | +-2 |
| `man_w` | 24 mm | est.: integrated inlet and outlet manifolds along two edges | +-8 |
| `man_h` | 16 mm | est. | +-6 |
| `port_od` | 28 mm | est.: one inlet and one outlet connection on the back (S1) | +-8 |
| `port_id` | 20 mm | est. | +-6 |
| `port_len` | 30 mm | est. | +-10 |

## What the evidence pins down

- one CuCrZr LPBF part per target module with the manifold inside, one inlet and one outlet (S1)
- LPBF mock-up 280 x 280 mm, 99.8 % dense, helium-leak tight without HIP (S1, S2)
- 10 MW/m2 steady-state design load; W or W95NiFe cover on a ~1 mm Cu interlayer (S1)

## Still guessed

- the channel shape and count
- the plasma-face shaping (the real target follows W7-X's 3D divertor surface)
- the port positions
- **Plausible, not from evidence:** 19 parallel rectangular channels between two edge manifolds
- **Plausible, not from evidence:** 40 mm heat-sink thickness
- **Plausible, not from evidence:** ports on the back face

## Model and FT-1

- Bounding box 280.0 × 280.0 × 70.0 mm, volume 2790.4 cm³ (24806.9 g in CuCrZr by handbook density; 7450.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0916 (up axis z, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0536 (up axis x, height 280.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 60 x 40 x 11 mm corner through the manifold and three channel inlets

## Printing it on FT-1

Far larger than FT-1. Print a full-size corner coupon (about 60 x 40 x 11 mm) that cuts through the edge manifold and three channel ends: it tests closed channels and the manifold roof without supports.
