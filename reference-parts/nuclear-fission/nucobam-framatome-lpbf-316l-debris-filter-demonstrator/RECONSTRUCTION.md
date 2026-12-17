# Fuel-assembly debris filter plate (in-core demonstrator): reconstruction

Debris filter at the bottom of a PWR fuel assembly: a fine lattice that stops debris before it reaches the fuel rods; NUCOBAM's in-core LPBF demonstrator [S2][S3][S4]

Catalog row `nucobam-framatome-lpbf-316l-debris-filter-demonstrator` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: The rib thickness (0.45 +-0.1 mm) and maximum fillet (R0.5) are toleranced callouts on the published drawing excerpt, and the photos show the two-layer lattice (square cells under an X-rib layer) and the seven large holes (S2 Fig. 3). Cell size and plate thickness are scaled from the photos; the plate size (~214 mm, a 17x17 bottom-nozzle envelope) is an estimate and is not modeled: the model is a representative 11 x 11-cell patch.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nucobam-framatome-lpbf-316l-debris-filter-demonstrator.step`](nucobam-framatome-lpbf-316l-debris-filter-demonstrator.step), [`nucobam-framatome-lpbf-316l-debris-filter-demonstrator.stl`](nucobam-framatome-lpbf-316l-debris-filter-demonstrator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NUCOBAM European project: NUclear COmponents based on additive manufacturing](https://doi.org/10.1051/epjn/2025031) (CEA and NUCOBAM consortium, EPJ Nuclear Sci. Technol. 11 (2025), 2025) | CC BY 4.0 | abstract (via DOAJ API); full text blocked by captcha |
| S2 | [NUCOBAM: Increasing nuclear industry profitability and improving safety](https://www.innovationnewsnetwork.com/nucobam-increasing-nuclear-industry-profitability-improving-safety-2/29824/) (Innovation News Network (NUCOBAM coordinator article), 2023-02-13) | copyrighted, cited only | Fig. 3: debris filter photo, cross-section and drawing callouts; valve body photo and drawing |
| S3 | [NUCOBAM periodic reporting / results](https://cordis.europa.eu/project/id/945313/reporting) (European Commission CORDIS (project 945313), 2024) | copyrighted, cited only | debris filter chosen for its complicated shape; meets irradiation and geometric conformity requirements |
| S4 | [NUCOBAM project overview, ASME PVP2024](https://nucobam.eu/wp-content/uploads/2024/11/NUCOBAM_PVP_2024-General.pdf) (NUCOBAM consortium (CEA), 2024-07) | copyrighted, cited only | debris filter: complex shape, not pressurized, irradiated; heat treatments; BR2 irradiation 0.5-4.5 dpa |
| S5 | [NUCOBAM review: dispersion of characterization in process qualification (SMiRT 28)](https://nucobam.eu/wp-content/uploads/2025/12/2025_04_01_SMiRT28_Nucobam_review.pdf) (NUCOBAM consortium (CEA), 2025-08) | copyrighted, cited only | debris filter grid as in-core demonstrator; HIP 1150 C 3 h > 100 MPa |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

NUCOBAM's coordinator article (S2 Fig. 3) shows the printed plate, a cut view and a drawing excerpt with two callouts: ribs 0.45 +-0.1 mm and fillets R0.5 max. The cut view shows square cells below and X ribs above. The full plate (~214 mm across if it matches a 17x17 bottom nozzle, est.) would have about 2,600 cells per layer, so the model is a representative 11 x 11-cell patch (43.9 mm square, 10 mm thick) around one of the large holes: square cells with 0.45 mm walls in the lower 5 mm, and in the upper 5 mm each cell split into four triangles by an X of 0.45 mm ribs; the 12 mm hole has a 1.5 mm solid ring. The section plane runs through a row of cell centers.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rib_thickness` | 0.45 mm | S2 Fig. 3 drawing callout (stated 0.45 +-0.1) — rib (web) thickness | +-0.1 |
| `max_fillet_radius` | 0.5 mm | S2 Fig. 3 drawing callout (R0.5 MAXI) — max fillet radius | max |
| `plate_width` | 214 mm | est.: PWR 17x17 fuel-assembly bottom nozzle envelope (~214 mm); demonstrator may be reduced size — plate width (square) | +-40 |
| `plate_thickness` | 10 mm | est.: S2 cross-section photo, two lattice layers — plate thickness | +-5 |
| `cell_size` | 3.5 mm | est.: S2 photo, ~50-60 cells across the plate — cell size (square cell opening) | +-1.5 |
| `large_through_hole_diameter` | 12 mm | est.: S2 photo, ~3x cell size, matches guide-tube screw holes — large through-hole diameter | +-4 |
| `number_of_large_holes` | 7 count | S2 photo (counted) — number of large holes | +-0 |
| `patch_cells` | 11 count | modeling choice: an 11 x 11-cell representative patch around one large hole (the full ~214 mm plate has ~2,600 cells per layer) — cells per side of the modeled patch | n/a |
| `lower_layer_h` | 5 mm | est.: S2 cross-section photo, square-cell layer about half the plate thickness — square-cell layer height | +-2 |
| `boss_wall` | 1.5 mm | est.: S2 photo, a thin solid ring around each large hole — ring wall around a large hole | +-1 |

## What the evidence pins down

- ribs 0.45 +-0.1 mm, fillets R0.5 max (S2 Fig. 3 drawing callouts)
- a square-cell layer under a layer of X (triangular) ribs (S2 cross-section photo)
- seven large round holes in the plate (S2 photo)
- LPBF 316L in-core demonstrator; material irradiated in BR2 (S2, S4)

## Still guessed

- cell size (3.5 mm opening, +-1.5) and plate thickness (10 mm, +-5)
- outer size of the plate (~214 mm est.), the frame band and the hole layout
- heat treatment route
- **Plausible, not from evidence:** 5 mm square-cell layer under a 5 mm X-rib layer (split of the 10 mm thickness estimated)
- **Plausible, not from evidence:** 1.5 mm solid ring around the large hole
- **Plausible, not from evidence:** R0.5 fillets at the rib junctions are not modeled

## Model and FT-1

- Bounding box 43.9 × 43.9 × 10.0 mm, volume 6.9 cm³ (54.9 g in 316L by handbook density; 18.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.07 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.342 (up axis x, height 43.9 mm)
- Fine features: none flagged
- Full-size section that fits: the modeled patch itself (43.9 x 43.9 x 10 mm) fits the T3 plate at full size

## Printing it on FT-1

The patch prints at full size on T3 (43.9 x 43.9 x 10 mm), with the cells vertical. Its 0.45 mm ribs are near FT-1's resolution and the X layer leaves ~1 mm triangular openings to clear of powder: a direct test of whether FT-1 can make this filter. The whole ~214 mm plate would need ~0.2x, which would put the ribs far below the resolution.
