# Bed, piston and recoater from ready-made parts: Pareto study (issue 388)

**Status: first pass, 2026-12-12 07:30 UTC. The simulations (spreading and hopper DEM, CalculiX FEA, thermal scaling)
are still running, so the front below will change. Every number here is from `options.csv`, `out/combos.csv` or
`out/front.md`, which `bed_recoater.py` writes.**

## Answer so far

- **The bed's made pieces set the lead time, not the bought stages.** The Zaber and Thorlabs stages ship in 1-5 days
  (`reads.csv`, read live today). The well block, heater plate, rod, gland and rod-end block take 19 days on Xometry's
  fastest tier and 25 days on its cheapest (quoted 2026-12-11, `fast-track/fab/out/xometry-quotes.csv`).
- **The Ø40 hopper as drawn is off the front.** It drops about 6 g a stroke, which is 120 layers' worth at 30 µm
  (90 at 40 µm, PR 355). The ready-made fix is to have the same sheet shop re-cut it with the T3 hopper's 1.5 mm slit
  and 1.0 mm lips, and to pulse the vibrator with the stage parked. That is an estimate until this study's hopper DEM
  finishes. The T3 hopper lays 0.60 g a stroke (PR 355), 2.6 layers' worth on the 112 x 51 plate.
- **The igus lead-screw stage fails the 6-week threshold** (40-45 working days to ship, read 07:00 UTC).

See `out/front.md` for the current front. Methods, limits and the final answer come when the simulations finish.

## Files

| File | What |
|---|---|
| `options.csv` | component options and the front's combinations, `area = bed_recoater`, in the shared format |
| `out/combos.csv` | every combination that passes the gates, one metric per column |
| `out/front.md` | the Pareto front and the reasons the rest are off |
| `reads.csv` | each vendor price and lead time read for this study, with its URL and UTC time |
| `bed_recoater.py`, `options_data.py`, `front.py` | the study: components, combination rules, front |
| `sim/dem/` | spreading DEM (roller, rubber strip, cord, HSS) and the Ø40 hopper fix, on PR 355's LAMMPS model |
