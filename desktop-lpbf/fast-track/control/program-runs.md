# The scan programs, purge to vent, on the joined control program (PR 683, 2026-12-31)

Sterling's request, part 3: run the real programs (PR 682), not the synthetic one, from purge to vent in simulation,
at 30 mm and at 15 mm, and compare what the simulated controller drew with what each file asked for.
[`tests/program_runs.py`](tests/program_runs.py) does this; the results are in
[`out/program-runs.json`](out/program-runs.json), and `tests/test_program_runs.py` runs a few layers of each case in
the suite.

Each build is the supervisor on the simulated machine (purge, heat, home, every layer, cool-down, vent), with the
XY2-100 driver and the controller's fake behind it. Each list the controller ran is checked against its layer
([`tests/drawn.py`](tests/drawn.py)):

- every line is present, in order, through the same points;
- each line has its power and speed;
- the laser gate turns on and off within 10 um of each run's ends, at 98% of the mark speed or more, by PR 682's
  galvo model (`process/sky_ends.py`), with the program's own sky-writing (run-in 1597.5 us, run-out 497.5 us,
  timelag 500 us);
- no power is lit that the layer doesn't ask for, and nothing above 50 W is lit inside the keep-out.

| Case | Layers | Runs checked | Result | Worst start / end (um) | Slowest at the gate (on / off) | Closest lit to the lens axis |
|---|---|---|---|---|---|---|
| coupons, 30 mm | 500 of 500 | 133,956 | passes | 6.1 / 4.7 | 98.1% / 98.3% | 30.5 mm |
| coupons, 15 mm | 500 of 500 | 267,578 | passes | 6.4 / 5.1 | 98.1% / 98.2% | 18.2 mm |
| rung 1, 30 and 15 mm | 1 of 1 | 14 | passes | 1.3 / 0.8 | 99.1% / 99.5% | 31.2 mm |
| rung 2, 30 and 15 mm | 1 of 1 | 15 | passes | 1.6 / 1.2 | 99.5% / 99.6% | 33.4 mm |
| T3, 30 mm | 366 of 366 | 531,086 | **84 run ends short** | 46.9 / 89.9 | 58.6% / 65.3% | 32.1 mm |
| T3, 15 mm | 366 of 366 | 812,133 | **126 run ends short** | 46.9 / 89.9 | 58.6% / 65.3% | 16.1 mm |
| rungs 1 and 2 over 300 W (4 files) | | 0 | refused, as they must be | | | |

Every build ran from purge to vent. The four files with lines above 300 W are refused before anything purges,
heats or arms ("the scan controller would refuse 1 of 1 layers (POWER 1) ... This run purged, heated and marked
nothing").

## What still disagrees: T3's contour seams

The T3 runs that end short are all contour runs (150 W, 800 mm/s) whose seam lands within 0.7 mm of a corner, in
21 of the 366 layers (4 runs a layer at 30 mm, 6 at 15 mm: two per bar). PR 682's `split_loop` leaves a short
piece, 0.05 to 0.71 mm, on the far side of a 90 degree corner. A run that starts or ends on that piece starts or
ends while the mirrors are still turning, so the gate goes on or off up to 90 um from the end, at 59 to 65% of the
mark speed. The worst is the 0.05 mm seam overlap (`SEAM_OVERLAP_MM`) just past a corner in layer 0: the gate goes
off 89.9 um short. This is in the scan files, not in the control program. Keeping seams at least about 1 mm from
corners in `process/scan_rules.py` and regenerating T3 should clear it; `test_t3_every_run_ends_melted` is a strict
xfail until then.
