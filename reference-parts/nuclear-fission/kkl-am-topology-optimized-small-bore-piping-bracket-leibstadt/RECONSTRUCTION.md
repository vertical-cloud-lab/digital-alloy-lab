# Topology-optimized LPBF small-bore piping bracket (main bracket, head bracket and main-line clamps): reconstruction

Bracket that ties a small-bore drain line and its valve back to the main line at Leibstadt (KKL), raising the natural frequency of the branch against vibration fatigue [S1]

Catalog row `kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt` in [`../catalog.md`](../catalog.md). Process LPBF, material not stated (stainless steel assumed; 316L density used). **Fidelity D**: S1 gives the layout but no dimension: two printed pieces, a main bracket and a head bracket, with clamps for the main-line pipe, supporting a small-bore line and its drain valve off the main line. Pipe sizes, the strut layout and every dimension are assumed, and S1's photos were not used for scaling.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.step`](kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.step), [`kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.stl`](kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Transforming nuclear power: the game-changing potential of additive manufacturing](https://amchronicle.com/insights/transforming-nuclear-power-the-game-changing-potential-of-additive-manufacturing) (AM Chronicle, 2024) | copyrighted, cited only | KKL small-bore piping bracket: goal of a high natural frequency; two separate printed pieces, a main bracket and a head bracket, plus clamps for the main-line pipe; topology optimization in nTopology inside the printer's build volume; stress and modal analysis; LPBF; support removal, surface finishing and machining of critical surfaces; bolted connections torqued at installation and a validation of function afterwards; photo captions 'Initial situation of the small-bore pipe with a drain valve, attached to the main line' and 'Final assembly mounted on the main line, small bore line and drain valve'. No dimension, pipe size, alloy or printer is stated |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 (AM Chronicle) describes the KKL bracket in text and photo captions: a small-bore pipe with a drain valve attached to a main line; a new bracket made of two pieces (a main bracket and a head bracket) with clamps for the main-line pipe, topology-optimized in nTopology inside the printer build volume, verified by stress and modal analysis, printed by LPBF, then support-removed, surface-finished, machined on critical surfaces and installed with torqued bolts. No dimension or pipe size is stated, so the layout is drawn with assumed sizes: an NPS 4 main line with two 30 mm-wide saddles 60 mm either side of an NPS 1 branch hanging below it; from each saddle three tapered struts merge at a node, and each node sends two struts to a 40 x 12 x 40 mm bolting pad beside the branch 110 mm below the main line, with a cross strut between the nodes. The head bracket is a 6 mm pinch ring, 25 mm tall, on the branch, with a tab bolted to the pad by two M8 bolts; the clamps are the upper halves of the saddles, bolted through 16 mm lugs. The pieces are separate solids with a 0.5 mm gap.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pipe_outer_diameter_supported` | 33.4 mm | est.: the small-bore line with the drain valve (S1), assumed 1 in. NPS (0.5-2 in. range) — small-bore (branch) pipe outer diameter | +-25 |
| `main_pipe_od` | 114.3 mm | est.: main line assumed NPS 4; the main-line clamps were printed on one build plate with the head bracket (S1), so the line is at most a few inches — main-line pipe outer diameter | +-55 |
| `bracket_envelope` | 250 mm | est.: each piece was designed to fit the printer build volume (S1), which is not named; 250 mm is an EOS M 290-class plate — largest piece must fit this build plate | +-75 |
| `clamp_t` | 8 mm | est.: saddle and clamp wall on the main line — main-line saddle and clamp radial thickness | +-3 |
| `clamp_w` | 30 mm | est.: saddle and clamp width along the main line — main-line saddle and clamp width | +-10 |
| `saddle_x` | 60 mm | est.: the two saddles straddle the branch connection on the main line — saddle position along the main line, +-x from the branch | +-25 |
| `lug_len` | 16 mm | est.: bolted lugs at the clamp split — clamp lug projection | +-5 |
| `lug_h` | 12 mm | est. — clamp lug height | +-4 |
| `lug_bolt` | 9 mm | est.: clearance for M8 bolts — bolt hole diameter (clamps, pad, head bracket) | +-2 |
| `valve_drop` | 110 mm | est.: from the main-line surface to the head bracket just above the drain valve — head bracket height below the main-line surface | +-50 |
| `head_t` | 6 mm | est.: head bracket ring wall — head bracket ring wall | +-2 |
| `head_h` | 25 mm | est.: head bracket ring height along the small-bore line — head bracket ring height | +-10 |
| `pad_off` | 25 mm | est.: the bolting pad stands off to one side of the small-bore line — pad face offset from the small-bore pipe surface | +-10 |
| `pad_w` | 40 mm | est. — bolting pad width and height | +-10 |
| `pad_t` | 12 mm | est. — bolting pad thickness | +-4 |
| `strut_d_base` | 12 mm | est.: struts from the saddles — strut diameter at the saddles | +-4 |
| `strut_d_top` | 9 mm | est.: struts at the pad — strut diameter at the pad | +-3 |
| `foot_angle` | 35 deg | est.: side feet on each saddle, either side of its bottom — saddle foot angle from the bottom | +-15 |
| `node_x` | 32 mm | est.: the struts from each saddle merge at one node — strut node position, +-x | +-10 |
| `node_y` | 30 mm | est.: nodes lean toward the pad side — strut node position, y | +-10 |
| `node_z` | -112 mm | est.: about halfway from the saddles down to the pad — strut node height (main-line axis at 0) | +-25 |

## What the evidence pins down

- a small-bore piping bracket for KKL, designed by topology optimization (nTopology) for a high natural frequency, checked by stress and modal analysis and printed by LPBF (S1)
- two printed pieces, a main bracket and a head bracket, plus clamps for the main-line pipe; supports removed, surfaces finished and critical surfaces machined (S1)
- installed on a main line, a small-bore line and a drain valve at Leibstadt, bolts torqued, and validated after installation (S1)

## Still guessed

- every dimension, both pipe sizes and the strut layout
- alloy and printer
- the installation date
- **Plausible, not from evidence:** a main bracket that saddles the main line either side of the branch and carries a strut frame down to a bolting pad beside the drain valve; a head bracket that pinches the small-bore line and bolts to the pad; two main-line clamp halves
- **Plausible, not from evidence:** pipe sizes: NPS 4 main line and NPS 1 small-bore line

## Model and FT-1

- Bounding box 150.0 × 162.3 × 252.6 mm, volume 328.6 cm³ (2612.8 g in not stated (stainless steel assumed; 316L density used) by handbook density; 877.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.1x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0733 (up axis x, height 150.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.1 (up axis x, height 150.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0799 (up axis x, height 150.0 mm)
- Fine features: none flagged
- Full-size section that fits: a strut node (three saddle struts merging) with 20 mm of each strut, about 50 x 40 x 11 mm, on the T3 plate; or the head bracket whole, which is about 40 x 85 x 25 mm

## Printing it on FT-1

The assembly is about 150 x 160 x 250 mm, so FT-1 takes it whole only at a small scale. The strut nodes are the typical LPBF feature: print a node at full size on T3 to see whether the 9-12 mm struts hold their shape without support; the head bracket is the one piece near FT-1 size.
