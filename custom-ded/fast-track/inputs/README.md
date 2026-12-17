# Inputs copied from other folders

`meltpool_fusion_power.csv`: rows of `custom-ded/sim/meltpool/process_windows.csv` (the melt-pool worker's model, issue 469) at v = 10 mm/s for Cu, NAB, CuNi 90/10 and CuNi 70/30, read 2026-12-16. `P_fusion_wall` is the power the model needs to fuse onto a wall, `P_fusion_thick` onto a thick plate of the same alloy (W of beam for lasers, W of arc for GTAW and PTA). Refresh with `inputs.py --meltpool <path to process_windows.csv>`.
