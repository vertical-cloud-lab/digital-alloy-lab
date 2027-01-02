# One-piece additively manufactured PWR fuel-assembly holddown spring (replaces the 3-leaf Westinghouse-style spring pack), prototype: reconstruction

Holds the fuel assembly down against hydraulic lift on its top nozzle while allowing axial growth; one of the spring sets of a 17x17 top nozzle, pressed by the upper core plate (S1)

Catalog row `novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes` in [`../catalog.md`](../catalog.md). Process powder bed fusion (laser prototypes A and B; EB also evaluated), material Alloy 718 (assumed; alloy not stated). **Fidelity D**: No drawing or photo of the printed spring is public (S1, S3). The model is a plausible one-piece three-leaf spring sized from the 17x17 top-nozzle envelope (S2), the 1/8 x 3/4 in fatigue specimen that S1 says simulates the spring section, and the roughly 1.5 in working deflection on S1 slide 5.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes.step`](novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes.step), [`novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes.stl`](novatech-am-one-piece-pwr-fuel-holddown-spring-prototypes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of SMR Holddown Springs and Upper Nozzle Interfaces: Research Performance Progress Report (AMM Program Review Meeting, December 2020; DOE award DE-SC0017990)](https://www.energy.gov/ne/articles/fy-2020-advanced-methods-manufacturing-program-review-meeting) (NovaTech (Lynchburg, Virginia) / US DOE Office of Nuclear Energy, Advanced Methods for Manufacturing program review, 2020-12) | copyrighted, cited only | Deck linked from this DOE meeting page (posted 2021-03-02): slide 3 objectives (one-piece AM replacement for a Westinghouse-style fuel assembly holddown spring; fewer parts; match the load-deflection curve; keep interfaces; LCF and SCC performance); slide 4 accomplishments (several one-piece designs, multiple prototype springs fabricated, orientation optimization); slide 5 load-deflection plot 'AM holddown spring prototypes' (standard spring vs. laser prototypes A and B, load in lbf vs. displacement in inches); slides 6-11 low-cycle-fatigue rig, 1/8 x 3/4 x 5 in specimen, surface-finish variants; slide 12 SCC tests (ASTM G38 C-rings in a simulated PWR autoclave; ASTM E647 constant strain); slide 15 milestones; slide 18 adoption (3-leaf and 4-leaf, 15x15 and 17x17, TRL 5). The deck carries a 'NovaTech proprietary information' banner but is posted publicly by DOE; only summary facts are used. |
| S2 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | 17x17 fuel assembly: overall dimensions 8.426 x 8.426 in; rod pitch 0.496 in; top and bottom grids Alloy 718 (context for the top nozzle envelope) |
| S3 | [Additive Manufacturing of Nuclear Fuel Assembly End Fittings and Associated Components (Advanced Methods for Manufacturing Newsletter, Issue 12, pp. 27-28)](https://www.energy.gov/sites/default/files/2021/02/f82/ne-amm-newletter-sep-2020.pdf) (NovaTech (Innovative Technologies International, Inc.) / US DOE Office of Nuclear Energy AMM program, 2020-09) | copyrighted, cited only | SMR hold-down spring section: single-piece replacement for the 3-leaf Westinghouse-style spring; laser and EB powder bed processes evaluated; shot peening and grinding; multiple prototypes fabricated to pick process and orientation; load tests used to tune ANSYS and LS-Dyna models; Fig. 2 prototype load-deflection curves; Fig. 3 LCF data; AM service providers acknowledged for awards DE-SC0015902, DE-SC0017990, DE-SC0018799 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

One spring set, built as a side profile extruded across the leaf width: a clamp block holding three leaves, each a circular arc tangent to the clamp face; the top leaf rises from the block to a free tip 40 mm above the nozzle top at 150 mm, and two shorter leaves under it follow concentric arcs 1 mm apart. Every size is an estimate from the envelope and the test data in S1; the printed design itself is unpublished.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nozzle_width` | 214 mm | S2 Table 4.1-1: 17x17 assembly 8.426 in square (stated); the top nozzle is taken as the same envelope (est.) — top nozzle envelope (record: bounds the spring length along one side) | +-2 |
| `leaf_t` | 3.175 mm | est.: S1 slide 7, the 1/8 in thick fatigue specimen is "designed to simulate actual spring geometry" — leaf thickness | +-1 |
| `leaf_w` | 19.05 mm | est.: S1 slide 7, the 3/4 in wide fatigue specimen — leaf width | +-4 |
| `n_leaves` | 3 count | S1 slide 3 and S3: one-piece replacement for the 3-leaf Westinghouse-style spring — leaves | +-0 |
| `spring_len` | 150 mm | est.: a spring runs along most of one side of the 214 mm top nozzle from its clamp corner — spring length, clamp end to the top-leaf tip | +-30 |
| `free_height` | 40 mm | est.: S1 slide 5 shows about 1.5 in (38 mm) of working deflection, so the tip stands about 40 mm above the nozzle top — free height of the top-leaf tip above the nozzle top | +-10 |
| `clamp_len` | 30 mm | est.: clamped length under the clamp and spring screw — clamp block length | +-10 |
| `clamp_hole` | 10.5 mm | est.: clearance for a 3/8 in spring (clamp) screw — clamp screw hole | +-3 |
| `leaf_gap` | 1 mm | est.: gap that keeps printed leaves apart so they flex separately (the stacked leaves of the conventional pack touch) — gap between printed leaves | +-0.5 |
| `mid_leaf_len` | 110 mm | est.: shorter leaves under the top leaf stiffen the root, as in a conventional leaf pack — middle leaf length (from the clamp end) | +-25 |
| `low_leaf_len` | 70 mm | est. — bottom leaf length (from the clamp end) | +-20 |

## What the evidence pins down

- one printed piece replacing the 3-leaf (or 4-leaf) Westinghouse-style spring pack, same interfaces and load-deflection curve (S1, S3)
- target load about 600 lbf at about 1.5 in deflection (S1 slide 5)
- leaf section simulated by a 1/8 x 3/4 in fatigue specimen (S1 slide 7)

## Still guessed

- the whole form: NovaTech designed several one-piece springs and published none
- length, curvature, leaf count in the printed design and how the leaves join
- alloy (not stated; conventional springs are Alloy 718)
- **Plausible, not from evidence:** three leaves fused into one clamp block and separated by 1 mm gaps beyond it
- **Plausible, not from evidence:** circular-arc leaves of 150, 110 and 70 mm, the top one rising to 40 mm
- **Plausible, not from evidence:** a 10.5 mm clamp-screw hole through the block; no hooked tip (the conventional top leaf is captured at the far corner)

## Model and FT-1

- Bounding box 150.7 × 19.1 × 39.8 mm, volume 20.5 cm³ (167.5 g in Alloy 718 (assumed; alloy not stated) by handbook density; 54.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.577x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.577 (up axis y, height 19.05 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.236 (up axis z, height 39.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.137 (up axis z, height 39.83 mm)
- Fine features: smallest channel/hole 0.577 mm at 0.577 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the clamp block and the first 70 mm of all three leaves, full size, cut to 11 mm wide and printed on its side on T3 (100 x 40 x 11 mm)

## Printing it on FT-1

At 150 x 19 x 40 mm the spring fits FT-1 whole only at about 0.58x on T3, printed on its side. A full-size piece is more useful: the clamp block and the root of all three leaves, cut to 11 mm wide and laid on its side on T3, which shows whether FT-1 keeps the 1 mm gaps between leaves open. Spring performance depends on surface finish (S1 tested peening, grinding and polishing), so plan on finishing the leaves.
