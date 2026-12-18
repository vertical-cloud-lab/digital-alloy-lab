# UIUC / Tokamak Energy APOLLO free-surface lithium PFC: 3D-printed tantalum ordered-mesh flow plate (7.5 cm wide; stand-in): reconstruction

Flow plate of a free-surface liquid-lithium PFC: the printed mesh spreads and holds the flowing lithium surface under plasma.

Catalog row `uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate` in [`../catalog.md`](../catalog.md). Process Metal AM (3D-printed; process not stated), material Ta. **Fidelity D**: only the 7.5 cm width, the tantalum and the ordered-mesh form are published (S1, S2); the length, base, mesh height, strut and pitch are stand-ins.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate.step` and `uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Deuterium Implantation and Thermal Extraction in the Actively Pumped Open-Surface Lithium LOop (APOLLO) (27th PSI conference, 2026, poster 2.063 abstract)](https://plan.events.mpg.de/event/187/contributions/2905/) (University of Illinois Urbana-Champaign, Tokamak Energy, 2026) | abstract, cited only | a computationally optimized distributor spreads lithium from an inlet pipe across a 7.5 cm-wide, additively manufactured refractory metal ordered mesh in a free-surface flow channel; up to 10 cm/s and 12 g/s under an ECR H/D plasma; HyDE distillation at up to 700 C |
| S2 | [APOLLO doctoral dissertation (University of Illinois, 2025; IDEALS item 139569)](https://www.ideals.illinois.edu/items/139569) (University of Illinois Urbana-Champaign, 2025) | thesis, cited only (read via search summary; the repository refuses the runner) | a new 3D ordered-mesh flow plate printed from tantalum and installed in the APOLLO PFC, wetted over its whole surface; APOLLO commissioned January 2024 |
| S3 | [PFC Distributor Design and Testing for Integration in a Flowing Liquid Lithium Loop (APS DPP 2023, TO08.4)](https://meetings-archive.aps.org/dpp/2023/to08/4) (University of Illinois Urbana-Champaign, 2023) | copyrighted, cited only (read via search summary; the page shows the runner a browser check) | the earlier distributor was printed in 316 stainless steel by DMLS |
| S4 | [Recent Results from the Actively Pumped Open-surface Lithium Loop (APOLLO) (APS DPP 2024, PO05.7)](https://meetings-archive.aps.org/dpp/2024/po05/7) (University of Illinois Urbana-Champaign, 2024) | copyrighted, cited only (read via search summary; the page shows the runner a browser check) | 24 h of continuous flow as of July 2024; a 3D ordered foam flow plate for TEMHD drive |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 150 x 75 x 2 mm stand-in plate carrying one cell of simple cubic mesh (1 mm square struts at 3 mm pitch) inside a 2 mm rim: a block minus three orthogonal arrays of square pores, as in the UIUC LiMIT plate's lattices. Only the 75 mm width is published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 75 mm | S1: 7.5 cm-wide ordered mesh (3 in in the 2025 APS abstract) | +-1 |
| `length` | 150 mm | est.: stand-in length of the flow plate along the flow (not published) | +-50 |
| `base_t` | 2 mm | est.: base under the mesh | +-1 |
| `mesh_h` | 4 mm | est.: one cell of mesh above the base | +-2 |
| `strut` | 1 mm | est.: strut size borrowed from UIUC's printed LiMIT lattices (1 mm struts) | +-0.5 |
| `pitch` | 3 mm | est.: pitch borrowed from UIUC's printed LiMIT lattices (3 mm) | +-1 |
| `rim` | 2 mm | est.: solid rim around the mesh | +-1 |

## What the evidence pins down

- a 3D-printed refractory-metal ordered mesh, 7.5 cm wide, in a free-surface lithium flow channel (S1)
- printed from tantalum and installed in the APOLLO PFC, where lithium wetted the whole plate (S2)
- lithium flowed at up to 10 cm/s and 12 g/s under an ECR H/D plasma (S1)

## Still guessed

- the plate's length and outline
- the mesh's cell type, strut size, pitch and height
- how the plate mounts in the channel and meets the distributor
- **Plausible, not from evidence:** a 150 mm long plate
- **Plausible, not from evidence:** one cell of simple cubic mesh, 1 mm struts at 3 mm pitch
- **Plausible, not from evidence:** a 2 mm base and rim

## Model and FT-1

- Bounding box 150.0 × 75.0 × 6.0 mm, volume 40.7 cm³ (676.2 g in Ta by handbook density; 108.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.627x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.627 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.213 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.139 (up axis y, height 75.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 36 x 36 mm corner of the mesh with its base, 6 mm tall

## Printing it on FT-1

150 x 75 mm, so it does not fit FT-1 whole. A full-size 36 x 36 mm corner of the mesh is cut (print/), 6 mm tall: 1 mm struts bridging 2 mm pores over a 2 mm base, the kind of open lattice a lithium flow plate needs. The strut and pitch are stand-ins, so it tests the form, not APOLLO's exact mesh; FT-1 would print it in 316L, the alloy of APOLLO's earlier printed distributor (S3), not tantalum.
