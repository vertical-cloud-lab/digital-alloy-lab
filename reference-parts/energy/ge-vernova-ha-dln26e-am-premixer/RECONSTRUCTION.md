# GE Vernova HA-class DLN 2.6e fuel-air premixer (micromixer), made by DMLM: reconstruction

Fuel-air premixer at the head end of the DLN 2.6e combustor of GE's 7HA and 9HA gas turbines: air passes through many small tubes and picks up fuel from a plenum, so the fuel and air mix within a short length and hydrogen blends can burn without flashback. GE prints it as one piece, which removed the thousands of brazed joints of the earlier assembly (S1).

Catalog row `ge-vernova-ha-dln26e-am-premixer` in [`../catalog.md`](../catalog.md). Process LPBF (DMLM), material Ni-based (alloy not stated). **Fidelity D**: The sources only say the premixer is a printed micromixer that removed thousands of brazed joints (S1); no dimension, tube count or drawing is public. Size and layout are a typical micromixer.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-vernova-ha-dln26e-am-premixer.step`](ge-vernova-ha-dln26e-am-premixer.step), [`ge-vernova-ha-dln26e-am-premixer.stl`](ge-vernova-ha-dln26e-am-premixer.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon fuel flexibility]() (Cardiff University review (as cited by the Edison answer; not read for this reconstruction), 2021) | copyrighted, cited only | HA fuel-air mixing nozzle and DLN 2.6e premixers printed by DMLM; thousands of brazed joints removed; 30+ printed concepts rig tested; about 50 vol% H2 tested |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary of S1 and press items |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function, the DMLM process, the brazed-joint saving and the concept count; GE's figures show a
   micromixer (a bundle of small tubes). No dimensions are public.
2. The module is a 96 mm shell with 37 tubes (7 mm bore, 1.2 mm wall, 12 mm hex pitch) between a plenum's two plates
   and an exit plate, with 1 mm radial fuel holes in each tube and a radial feed. All sizes are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 96 mm | est.: HA-class premixer module, a few inches across (typical of a can with 5-7 premixers) | +-30 % |
| `length` | 130 mm | est.: typical micromixer module (tubes 60-100 mm) | +-30 % |
| `tube_pitch` | 12 mm | plausible: hex array of micro-tubes | +-4 |
| `tube_id` | 7 mm | plausible: micromixer tube of a few mm | +-3 |
| `tube_wall` | 1.2 mm | plausible | +-0.4 |
| `tubes` | 37 count | plausible: 4 hex rings (1+6+12+18) | +-20 |
| `fuel_hole` | 1 mm | plausible: radial fuel holes in the tube wall | unknown |
| `plenum_len` | 30 mm | plausible | +-10 |
| `plate` | 5 mm | plausible | +-2 |
| `shell_wall` | 3 mm | plausible | +-1 |
| `feed_bore` | 10 mm | plausible | unknown |

## What the evidence pins down

- printed by DMLM, in the commercial DLN 2.6e (S1)
- replaced brazed assemblies, thousands of joints (S1)
- more than 30 printed concepts rig tested; about 50 vol% H2 tested (S1)

## Still guessed

- every dimension
- tube count and layout
- fuel passages
- alloy
- **Plausible, not from evidence:** 96 mm OD, 130 mm long module
- **Plausible, not from evidence:** 37 mixing tubes of 7 mm bore on a 12 mm hex pitch
- **Plausible, not from evidence:** one fuel plenum with 1 mm radial fuel holes in each tube wall, one radial feed
- **Plausible, not from evidence:** all internal passages
- **Plausible, not from evidence:** alloy (S1 does not name it; a Ni alloy such as Hastelloy X or IN625 is typical)

## Model and FT-1

- Bounding box 101.9 × 96.0 × 130.0 mm, volume 316.8 cm³ (2597.8 g in Ni-based (alloy not stated) by handbook density; 845.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.156x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.115 (up axis y, height 95.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.156 (up axis y, height 95.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.129 (up axis y, height 95.95 mm)
- Fine features: smallest wall 0.188 mm at 0.156 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.156 mm at 0.156 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the plenum zone, a slab 11 mm tall (z 20-31) across the full 96 mm bundle, shows all 37 tubes and their 1 mm fuel holes; the T3 plate holds 108 x 47 mm of it

## Printing it on FT-1

At 96 x 130 mm the module is too big for FT-1. Slice 11 mm at the fuel-hole height: the tube bores (7 mm) are easy,
the 1 mm fuel holes are near the FT-1 hole limit.
