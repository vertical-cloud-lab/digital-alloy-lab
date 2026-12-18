# Doosan gas turbine combustor nozzle with internal channels (LPBF on EOS systems): reconstruction

Air-fuel mixing nozzle of a Doosan gas turbine combustor, printed with internal fuel channels that mix the fuel into the air better; Doosan reports 68 % less unmixed fuel and a 50 % shorter production lead time (S1).

Catalog row `doosan-eos-gas-turbine-combustor-nozzle` in [`../catalog.md`](../catalog.md). Process LPBF, material Ni-based (alloy not stated). **Fidelity D**: The EOS case study (read) gives results (50 % shorter lead time, 68 % less unmixed fuel, NOx 15 ppm) but no dimension, alloy or drawing; the nozzle is a typical premix nozzle with internal channels.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`doosan-eos-gas-turbine-combustor-nozzle.step`](doosan-eos-gas-turbine-combustor-nozzle.step), [`doosan-eos-gas-turbine-combustor-nozzle.stl`](doosan-eos-gas-turbine-combustor-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Doosan Achieves Unmatched Efficiency in Gas Turbine Parts](https://3d.eos.info/case-study-doosan) (EOS case study, n.d.) | copyrighted, cited only | page read for this reconstruction: several EOS 3D printing systems (no model named); nozzle production lead time cut by 50 %; complex internal channel design cut unmixed fuel by 68 %; NOx as low as 15 ppm and CO 10 ppm; no dimensions, material or part count |
| S2 | [Edison literature search: industrial and power-generation gas turbines](../edison/gas-turbines-power/answer.md) (this repository, edison/gas-turbines-power/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 was read: it gives only results and that EOS machines were used.
2. A nozzle shell of 64 mm OD with eight 3 mm channels in the 11 mm wall, a feed gallery and collar, 1 mm jets into the
   bore and an inner swirler is drawn at a plausible size.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 64 mm | est.: premix nozzle of a heavy-duty can combustor | +-35 % |
| `bore` | 42 mm | plausible | +-12 |
| `length` | 95 mm | est. | +-35 % |
| `channels` | 8 count | plausible: axial fuel channels in the shell wall | +-4 |
| `channel_dia` | 3 mm | plausible | +-1 |
| `jet_dia` | 1 mm | plausible: radial fuel jets into the bore | unknown |
| `vanes` | 10 count | plausible: inner swirler | +-4 |
| `vane_t` | 2.2 mm | plausible | +-0.8 |
| `hub_od` | 14 mm | plausible | +-5 |

## What the evidence pins down

- internal-channel combustor nozzle, LPBF on several EOS systems (S1)
- lead time down 50 %, unmixed fuel down 68 %, NOx as low as 15 ppm and CO 10 ppm (S1)

## Still guessed

- all dimensions
- channel layout
- alloy
- whether these nozzles are in service
- **Plausible, not from evidence:** 64 mm OD, 95 mm long
- **Plausible, not from evidence:** eight 3 mm axial channels in the shell wall, four rows of 1 mm radial jets
- **Plausible, not from evidence:** an inner 10-vane swirler on a 14 mm hub
- **Plausible, not from evidence:** alloy (not named)

## Model and FT-1

- Bounding box 76.0 × 76.0 × 95.0 mm, volume 186.5 cm³ (1529.3 g in Ni-based (alloy not stated) by handbook density; 498.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.198x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.145 (up axis y, height 75.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.198 (up axis y, height 75.96 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.176 (up axis y, height 75.96 mm)
- Fine features: smallest channel/hole 0.198 mm at 0.198 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm slice through the jet row (z 37-48 from the inlet), 64 mm OD, full size on the T3 plate

## Printing it on FT-1

64 x 95 mm: print the 11 mm slice through a jet row at full size on the T3 plate (or the D40 plate at 0.56x).
