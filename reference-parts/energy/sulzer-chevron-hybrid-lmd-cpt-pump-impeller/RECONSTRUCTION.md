# Sulzer / Chevron CPT process-pump impeller built by laser metal deposition and 5-axis milling on a forged core: reconstruction

Impeller of a refinery process pump handling a corrosive fluid. Built from a forged core by laser deposition and milling in days instead of the 15-20 weeks a casting takes, it ran in service and passed inspection afterwards (S1).

Catalog row `sulzer-chevron-hybrid-lmd-cpt-pump-impeller` in [`../catalog.md`](../catalog.md). Process Hybrid: forged core, then powder laser metal deposition alternating with 5-axis milling, material Steel (grade not stated). **Fidelity D**: S1 gives the pump, the process chain and the service history, with photos of trials but no dimensions, vane count or alloy. The model is a plausible closed CPT-class impeller; which features came from the forging and which were deposited is not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sulzer-chevron-hybrid-lmd-cpt-pump-impeller.step`](sulzer-chevron-hybrid-lmd-cpt-pump-impeller.step), [`sulzer-chevron-hybrid-lmd-cpt-pump-impeller.stl`](sulzer-chevron-hybrid-lmd-cpt-pump-impeller.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Chevron: hybrid machining (case study)](https://www.sulzer.com/en/shared/case-studies/chevron-hybrid-machining) (Sulzer, n.d.) | copyrighted, cited only | Sulzer CPT pump in corrosive service; a forging machined to the impeller core, then laser metal deposition of 50-100 um powder alternating with 5-axis CNC milling in one cell; built in days (a casting takes 15-20 weeks); tested at Sulzer, installed on site in 2019; dimensional and metallurgical inspection after removal found it in excellent condition |
| S2 | [Sulzer creates hybrid AM process for Chevron](https://www.turbomachinerymag.com/sulzer-creates-hybrid-am-process-for-chevron/) (Turbomachinery International, n.d.) | copyrighted, cited only | read: same project; the eye and core are 5-axis machined from a forging, then material is added by laser metal deposition (50-100 um powder) and finish-machined in the same hybrid cell, repeated until the impeller is complete; days against 15-20 weeks for a casting; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the pump, the hybrid process and the history; no dimension is public.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 250 mm back shroud with hub, a conical front shroud with a wear-ring land, six backward-swept vanes and a keyed bore. In the real part, the hub and back shroud would come from the machined forging and the vanes and front shroud from the deposit (our reading of S1).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 250 mm | est.: impeller of a CPT-class chemical process pump (S1 gives no size) | +-80 |
| `eye` | 105 mm | est. | +-20 |
| `hub` | 70 mm | est. | +-12 |
| `bore` | 45 mm | est. | +-10 |
| `hub_len` | 58 mm | est. | +-15 |
| `b2` | 16 mm | est. | +-6 |
| `b1` | 40 mm | est. | +-10 |
| `shroud_t` | 5 mm | est. | +-1.5 |
| `n_vanes` | 6 count | est. | +-2 |
| `vane_t` | 5 mm | est. | +-1.5 |
| `wrap` | 90 deg | est. | +-25 |
| `r_in` | 56 mm | est. | +-10 |
| `ring_od` | 125 mm | est.: front wear-ring land | +-15 |

## What the evidence pins down

- impeller of a Sulzer CPT pump in corrosive service for Chevron (S1)
- forged core, then laser metal deposition of 50-100 um powder alternating with 5-axis milling in one cell; built in days against 15-20 weeks for a casting (S1)
- installed 2019; excellent condition at the post-removal dimensional and metallurgical inspection (S1)

## Still guessed

- every dimension
- the vane count and shape
- the alloy
- how much of the impeller is forging and how much is deposit
- **Plausible, not from evidence:** 250 mm closed impeller with a 105 mm eye
- **Plausible, not from evidence:** six backward-swept 5 mm vanes, 90 degrees of wrap, 16 mm outlet width
- **Plausible, not from evidence:** 5 mm shrouds, wear-ring land, keyed 45 mm bore

## Model and FT-1

- Bounding box 249.8 × 250.0 × 84.0 mm, volume 816.0 cm³ (6405.3 g in Steel (grade not stated) by handbook density; 2178.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.143x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.131 (up axis z, height 84.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.143 (up axis z, height 84.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0832 (up axis z, height 84.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the hub and one vane passage on T3; or a 0.14x scale model on D40

## Printing it on FT-1

The impeller is about 250 mm across: a 0.14x model on D40 or a full-size slab through a vane passage on T3. FT-1 cannot reproduce the hybrid deposit-and-mill route, but the slab shows the closed passage that the deposition had to build between milling passes.
