# 3D-printed anti-vibration pipe supports: reconstruction

Anti-vibration support that ties a small branch line (with its hand-wheel valve) to the run pipe it branches from, in service at Ringhals 3 and 4 since 2024 [S1]

Catalog row `ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4` in [`../catalog.md`](../catalog.md). Process LPBF (PBF-LB; est.: the AM route Ringhals qualified, S1), material 316L. **Fidelity D**: No dimension is published. Ringhals' photo of the installed support (S1) fixes the layout (two tapered arms from bolted bands on a horizontal run pipe, merging into a clamp on the vertical branch above a hand-wheel valve); its size rests on an assumed ~280 mm hand wheel, so every length is +-25-30 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4.step`](ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4.step), [`ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4.stl`](ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Expanding nuclear power layer by layer](https://www.ri.se/en/expanding-nuclear-power-layer-by-layer) (RISE Research Institutes of Sweden, 2024) | copyrighted, cited only | supports printed at RISE installed in Ringhals 3 and 4 spring-summer 2024; PBF-LB and 316L qualification; photos credited to Ringhals |
| S2 | [3D-Druck haelt schwedische Kernkraftwerke in Schuss](https://www.3dnatives.com/de/3d-druck-haelt-schwedische-kernkraftwerke-in-schuss-190520251/) (3Dnatives, 2025-05-19) | copyrighted, cited only | photo caption: 3D-printed pipe holders before installation at Ringhals 3; low-pressure parts only |
| S3 | [3D-printade delar ska saekra framtiden foer Ringhals](https://www.svt.se/nyheter/lokalt/halland/3d-printade-delar-ska-sakra-framtiden-for-ringhals) (SVT Nyheter Halland, 2025-05-23) | copyrighted, cited only | metal parts printed with RISE; own spare-part production; video of printer |
| S4 | [3D-printed components secure the future of nuclear power](https://group.vattenfall.com/press-and-media/newsroom/2025/3d-printed-components-secure-the-future-of-nuclear-power/) (Vattenfall, 2025-04-28) | copyrighted, cited only | photo caption: 3D-printed pipe supports before installation at Ringhals 3; AM components installed in all three Swedish plants, so far only where not exposed to high pressure; Ringhals co-financed a RISE-managed printer in 2017; plans virtual stores of CAD models (read through the lab's network on 2026-12-18) |
| S5 | [3-D Printing Nuclear Reactors](https://thebreakthrough.org/journal/no-20-spring-2024/3-d-printing-nuclear-reactors) (The Breakthrough Institute (Breakthrough Journal No. 20), 2024) | copyrighted, cited only | attributes Ringhals anti-vibration supports to Framatome (conflicts with S1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No drawing or dimension is published. The researcher scaled Ringhals' photo of the installed support (S1) from the valve hand wheel (assumed ~280 mm): run pipe ~114 mm (NPS 4), branch ~60 mm (NPS 2), ~350 mm tall and ~300 mm across. The model puts a 40 mm-wide bolted band on the run pipe each side of the branch, and a 40 mm-tall bolted clamp on the branch 350 mm below the top of the bands. Each arm is a chain of cone frustums with spheres at the joints along a cubic Bezier curve that drops straight down from its band for about half the height and then turns inward to the branch clamp, tapering from 40 to 28 mm. The pipe bores are cut through everything last. The real arms are topology-optimized and organic; this is their layout, not their shape.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `run_pipe_outer_diameter` | 114 mm | est.: S1 installed photo, run pipe ~160 px vs hand wheel ~435 px, assuming a ~280 mm hand wheel (typical for a small globe valve); nearest size NPS 4 — run pipe outer diameter | +-25 |
| `branch_pipe_outer_diameter` | 60 mm | est.: S1 installed photo, branch ~80 px with the same scale; nearest size NPS 2 — branch pipe outer diameter | +-15 |
| `support_height` | 350 mm | est.: S1 installed photo, ~545 px with the same scale — support height (run-pipe clamps to branch clamp) | +-100 |
| `arm_count` | 2 count | S1 photos (two curved arms per support) — arm count | exact |
| `support_width` | 300 mm | est.: S1 installed photo, ~460 px with the same scale — support width across the two run-pipe clamps | +-90 |
| `band_t` | 10 mm | est.: radial thickness of the bolted clamp bands (S1 installed photo shows bands thinner than the arms) — clamp band radial thickness | +-4 |
| `band_w` | 40 mm | est.: axial width of each clamp band, about the arm thickness — clamp band width | +-15 |
| `arm_d_top` | 40 mm | est.: researcher shape notes, arms about 25-40 mm thick, thickest at the run-pipe bands — arm diameter at the run-pipe band | +-10 |
| `arm_d_bot` | 28 mm | est.: arms taper toward the branch clamp (S1 photo) — arm diameter at the branch clamp | +-8 |
| `branch_clamp_h` | 40 mm | est.: height of the split clamp around the branch, about the arm thickness — branch clamp height | +-15 |
| `lug_len` | 24 mm | est.: bolted lug projecting from each clamp (hex nuts visible in S1) — bolt lug projection | +-8 |
| `lug_h` | 30 mm | est.: bolt lug height — bolt lug height | +-10 |
| `bolt_hole_run` | 14 mm | est.: clearance hole for M12 clamp bolts — bolt hole, run-pipe bands | +-3 |
| `bolt_hole_branch` | 11 mm | est.: clearance hole for M10 clamp bolts — bolt hole, branch clamp | +-3 |
| `arm_drop` | 0.55 fraction of the height | est.: S1 photo, the arms run nearly straight down for about half the height before turning inward — Bezier control point: straight-down part of the arm | +-0.15 |

## What the evidence pins down

- two arms per support, from two bands on the run pipe (one each side of the branch) to one clamp on the branch (S1 photos)
- run pipe ~NPS 4 and branch ~NPS 2, support ~350 mm tall and ~300 mm wide (scaled from S1 with an assumed hand-wheel size)
- installed in Ringhals 3 and 4 in 2024, printed by RISE (S1)

## Still guessed

- absolute scale (from an assumed hand-wheel diameter)
- arm cross-sections and paths (topology-optimized in reality)
- clamp and lug details
- alloy and process (316L by PBF-LB is the route Ringhals qualified, S1; not stated for the supports)
- **Plausible, not from evidence:** arm sections (40 tapering to 28 mm round) and their Bezier paths
- **Plausible, not from evidence:** clamp bands 10 mm thick and 40 mm wide with bolted lugs (M12 and M10 clearance holes)
- **Plausible, not from evidence:** the split of each band into two halves is not modeled (bands and lugs drawn as one piece)

## Model and FT-1

- Bounding box 300.0 × 178.0 × 349.9 mm, volume 978.0 cm³ (7774.7 g in 316L by handbook density; 2611.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0843x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0618 (up axis y, height 178.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0843 (up axis y, height 178.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.05 (up axis x, height 300.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm-thick slice through one arm where it joins a run-pipe band (about 100 x 47 mm), on the T3 plate

## Printing it on FT-1

The support is about 300 x 180 x 350 mm, far beyond FT-1 (best about 0.08x, on the D40 plate). Print a full-size slice of the arm-to-band junction on T3 to test the thick organic section and its fillet, or the whole support at small scale as a shape model (thin lugs will be lost).
