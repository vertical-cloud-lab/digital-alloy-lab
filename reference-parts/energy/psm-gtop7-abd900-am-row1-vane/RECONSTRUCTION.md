# PSM GTOP7 row-1 turbine vane in ABD-900AM (SGT6-5000F / 501F class), AM: reconstruction

First-row (R1) stationary guide vane of PSM's GTOP7 upgrade for SGT6-5000F (501F-class) F-class engines, printed in ABD-900AM with improved internal cooling; it ran more than 25,000 h at Vistra's Ontelaunee Energy Center and enabled about 10 MW more gas-turbine and 4 MW more steam-turbine output (S1, S2).

Catalog row `psm-gtop7-abd900-am-row1-vane` in [`../catalog.md`](../catalog.md). Process Powder bed fusion (LPBF or EBPBF; route not stated), material Ni-based (alloy not stated). **Fidelity D**: the sources give the role, the alloy, the process family, the field hours and the plant gains, not a drawing or dimension; size comes from the 501F class and the internal cooling is a plausible two-cavity layout.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`psm-gtop7-abd900-am-row1-vane.step`](psm-gtop7-abd900-am-row1-vane.step), [`psm-gtop7-abd900-am-row1-vane.stl`](psm-gtop7-abd900-am-row1-vane.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Options for improving performance of additively manufactured nickel-base superalloys for gas turbine applications (Bridges, Shingledecker, Clark, Crudden, Kirka, Fernandez-Zelaia)](https://doi.org/10.1115/gt2023-102648) (EPRI and ORNL, ASME Turbo Expo GT2023-102648, 2023) | copyrighted, cited only | PSM GTOP7 row-1 AM guide vanes in ABD-900AM (about 35% gamma-prime) for two SGT6-5000F units at Vistra Ontelaunee; more than 25,000 h, planned life about 32,000 h; about 10 MW more gas-turbine and 4 MW more steam-turbine output, about 2.5% plant efficiency; LPBF and EBPBF material studied, super-solvus heat treatment gave about 3x creep-rupture strength for LPBF (pp. 1-2, 9, as cited in the Edison answer) |
| S2 | [Alloyed ABD-900AM nickel superalloy](https://alloyed.com/) (Alloyed, n.d.) | copyrighted, cited only | alloy name only |
| S3 | [Special Closed Sessions: PSM](https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/) (Combined Cycle Journal, n.d.) | copyrighted, cited only | PSM used AM to improve first-stage vane cooling, redesigned the vane assembly and developed its own powder alloy and process; validated in a commercial engine in 2018; GTOP7 includes the redesigned AM first-stage vane and new first- and second-stage blades (snippet from a web search, page not read in full) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give the part, alloy, field hours and plant gains; S3 says PSM redesigned the first-stage vane assembly
   for AM cooling and validated it in 2018. No dimensions are published.
2. Sizes are an F-class estimate: 140 mm span, 115 mm chord, 16 vanes on a 520 mm radius.
3. A cambered NACA-like section turning 75 deg, a cavity 4 mm inside the profile with a dividing rib at 45 % chord,
   56 in-wall channels of 1.2 mm, 10 trailing-edge slots; all plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 140 mm | est.: 501F-class row-1 vane, no size published | +-30 % |
| `chord` | 115 mm | est. | +-30 % |
| `turning` | 75 deg | est.: typical F-class first vane | +-10 deg |
| `tmax` | 0.26 - | est. | +-0.05 |
| `te_thk` | 1.5 mm | est.: cooled trailing edge | +-0.5 |
| `vane_count` | 16 count | est.: not published | +-6 |
| `mean_radius` | 520 mm | est. | +-60 |
| `platform_t` | 8 mm | est. | +-2 |
| `hook_h` | 10 mm | est. | +-3 |
| `channel_count` | 56 count | plausible | +-10 |
| `channel_dia` | 1.2 mm | plausible | unknown |
| `channel_depth` | 2 mm | plausible | unknown |
| `cavity_wall` | 4 mm | est. | +-1 |
| `te_exits` | 10 count | plausible | +-4 |

## What the evidence pins down

- row-1 hot-section guide vane of PSM's GTOP7 upgrade for SGT6-5000F (501F-class) engines, made in ABD-900AM (S1, S2)
- more than 25,000 h at Vistra Ontelaunee, planned life about 32,000 h; about 10 MW more gas-turbine and 4 MW more steam-turbine output (S1)
- PSM redesigned the vane assembly (modular design) with improved cooling, validated in a commercial engine in 2018 (S3)

## Still guessed

- every dimension
- the cooling layout
- whether the vane is a singlet or a segment
- platform and hook design
- the build route (LPBF or EBPBF)
- **Plausible, not from evidence:** all sizes (140 mm span, 115 mm chord, 16 vanes at 520 mm radius; PSM's vane is a modular design, drawn here as one singlet)
- **Plausible, not from evidence:** 56 in-wall channels of 1.2 mm 2.0 mm under the surface, a dividing rib forming leading-edge and trailing-edge cavities, 10 trailing-edge slots
- **Plausible, not from evidence:** flat platforms with hooks
- **Plausible, not from evidence:** LPBF is assumed from the study; the installed route is not stated

## Model and FT-1

- Bounding box 102.3 × 204.2 × 175.0 mm, volume 531.1 cm³ (4354.7 g in Ni-based (alloy not stated) by handbook density; 1417.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.133x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.108 (up axis x, height 102.26 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.133 (up axis x, height 102.26 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0857 (up axis z, height 175.0 mm)
- Fine features: smallest wall 0.186 mm at 0.133 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.16 mm at 0.133 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil (115 mm chord, cooling channels, cavity, TE slots) full size on the T3 plate

## Printing it on FT-1

The vane is beyond FT-1 whole. The useful print is a full-size 11 mm slice of the airfoil on the T3 plate (the
chord fits the 108 mm length): the channels leave under-millimeter walls near FT-1's resolution. Print with the
channels vertical so they stay round and can be cleared of powder.
