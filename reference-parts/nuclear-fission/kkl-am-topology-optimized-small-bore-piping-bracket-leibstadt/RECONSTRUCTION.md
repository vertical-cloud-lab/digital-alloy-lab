# Topology-optimized LPBF small-bore piping bracket: reconstruction

Bracket that stiffens a small-bore pipe connection against vibration fatigue at Leibstadt (KKL) [S1]

Catalog row `kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt` in [`../catalog.md`](../catalog.md). Process LPBF, material not stated (stainless steel assumed; 316L density used). **Fidelity D**: Nothing about the shape or size is readable: the article that shows the bracket (S1) refused direct fetches, and its content is known only from a search summary (topology-optimized with nTopology, verified by stress and modal analysis, printed by LPBF). The model is a generic strut bracket for a 1 in line in a 150 mm envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.step`](kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.step), [`kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.stl`](kkl-am-topology-optimized-small-bore-piping-bracket-leibstadt.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Transforming nuclear power: the game-changing potential of additive manufacturing](https://amchronicle.com/insights/transforming-nuclear-power-the-game-changing-potential-of-additive-manufacturing) (AM Chronicle, 2024) | copyrighted, cited only | KKL small-bore piping bracket, nTopology topology optimization, stress and modal analysis, LPBF (content via search summary; direct fetch 403) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The only source is a search summary of an AM Chronicle article (S1): a KKL small-bore piping bracket designed by topology optimization in nTopology, verified by stress and modal analysis, and printed by LPBF. With no figure, the bracket is drawn as a generic optimized strut frame in the researcher's 150 mm envelope for an assumed 1 in line: a 100 x 60 mm plate with four M10 holes, four tapered struts that merge in pairs at two nodes, and from each node three struts to the bottom and sides of a 30 mm-wide split clamp ring with M8 lugs. Struts are cone frustums with spherical joints.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pipe_outer_diameter_supported` | 33.4 mm | est.: small-bore line, assumed 1 in. NPS (0.5-2 in. range) — pipe outer diameter supported | +-25 |
| `bracket_envelope` | 150 mm | est.: fits a typical LPBF build plate — bracket envelope | +-75 |
| `plate_l` | 100 mm | est.: base plate bolted to a stiff structure, within the 150 mm envelope — base plate length (x) | +-30 |
| `plate_w` | 60 mm | est. — base plate width (y) | +-20 |
| `plate_t` | 10 mm | est. — base plate thickness | +-4 |
| `plate_bolt` | 11 mm | est.: clearance for M10 anchor bolts — base plate bolt hole | +-2 |
| `plate_bolt_x` | 38 mm | est. — bolt hole position, +-x | +-10 |
| `plate_bolt_y` | 18 mm | est. — bolt hole position, +-y | +-8 |
| `pipe_axis_z` | 120 mm | est.: pipe axis height above the mounting face, so the clamp tops out near the 150 mm envelope — pipe axis height | +-40 |
| `clamp_t` | 8 mm | est.: clamp ring wall — clamp ring radial thickness | +-3 |
| `clamp_w` | 30 mm | est.: clamp ring width along the pipe — clamp ring width | +-10 |
| `lug_len` | 16 mm | est.: bolted lugs at the split of the clamp — clamp lug projection | +-5 |
| `lug_h` | 12 mm | est. — clamp lug height | +-4 |
| `lug_bolt` | 9 mm | est.: clearance for M8 clamp bolts — clamp lug bolt hole | +-2 |
| `strut_d_base` | 12 mm | est.: lower struts of a topology-optimized bracket for a ~1 in line — strut diameter at the base | +-4 |
| `strut_d_top` | 9 mm | est.: upper struts — strut diameter at the clamp | +-3 |
| `foot_x` | 22 mm | est.: strut feet inboard of the anchor bolts — strut foot position, +-x | +-10 |
| `foot_y` | 15 mm | est. — strut foot position, +-y | +-8 |
| `node_x` | 12 mm | est.: the two strut pairs merge at nodes under the clamp — strut node position, +-x | +-8 |
| `node_z` | 70 mm | est. — strut node height | +-20 |
| `side_z` | -5 mm | est.: upper side struts meet the clamp ring just below its mid-height — side strut attachment height, relative to the pipe axis | +-10 |

## What the evidence pins down

- a small-bore piping bracket for KKL, designed by topology optimization (nTopology), checked by stress and modal analysis and printed by LPBF (S1)

## Still guessed

- every dimension, the pipe size and the strut layout
- alloy
- whether it was installed
- **Plausible, not from evidence:** the whole geometry: a bolted base plate, branching tapered struts (four from the plate merging at two nodes, then to the clamp) and a split clamp ring with bolted lugs on a 1 in (33.4 mm) pipe

## Model and FT-1

- Bounding box 100.0 × 77.4 × 144.7 mm, volume 130.2 cm³ (1035.0 g in not stated (stainless steel assumed; 316L density used) by handbook density; 347.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.194x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.142 (up axis y, height 77.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.194 (up axis y, height 77.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis x, height 100.0 mm)
- Fine features: none flagged
- Full-size section that fits: a strut node (two base struts merging) with 20 mm of each strut, about 50 x 40 x 11 mm, on the T3 plate

## Printing it on FT-1

The bracket is about 100 x 82 x 145 mm, so FT-1 takes it whole only at about 0.19x (D40). Topology-optimized struts are the typical LPBF feature: print a node at full size on T3, or the whole bracket at the best scale to see whether the 9-12 mm struts hold their shape without supports.
