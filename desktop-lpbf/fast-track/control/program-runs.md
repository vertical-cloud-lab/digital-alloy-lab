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
| T3, 30 mm | 366 of 366 | 531,086 | passes | 6.2 / 5.0 | 98.1% / 98.3% | 32.1 mm |
| T3, 15 mm | 366 of 366 | 812,133 | passes | 6.2 / 5.1 | 98.1% / 98.3% | 16.1 mm |
| rungs 1 and 2 over 300 W (4 files) | | 0 | refused, as they must be | | | |

Every build ran from purge to vent. The four files with lines above 300 W are refused before anything purges,
heats or arms ("the scan controller would refuse 1 of 1 layers (POWER 1) ... This run purged, heated and marked
nothing").

## T3's contour seams (fixed later on Dec 31)

The first run of this table had T3 ending 84 runs short at 30 mm and 126 at 15 mm. All were contour runs (150 W,
800 mm/s) whose seam landed within 0.7 mm of a corner, in 21 of the 366 layers. `split_loop` left a short piece,
0.05 to 0.71 mm, on the far side of a 90 degree corner. A run that started or ended on that piece did so while the
mirrors were still turning, so the gate switched up to 90 um from the end, at 59 to 65% of the mark speed.

`process/scan_rules.py` now keeps every seam 1 mm (`CORNER_CLEAR_MM`) from every corner: a seam that would fall
closer is moved along the contour by the least that clears it (`clear_of_corners`). A run can be up to 2 mm longer
or shorter than the other five (37.9 to 39.9 mm), and the count of runs allows for that (51.4 ms of gate at most,
against the 54.2 ms the rule allows). Both T3 files were regenerated, pass the controller's checks
(`process/check_programs.py`), and were run again here: every one of the 366 layers passes at both keep-outs, with
the worst end 6.2 um from where it is commanded.

`tests/test_program_runs.py` now holds T3 to the same checks as the coupons, runs the layers whose seams used to
fall on a corner (0, 48, 137, 233 at 30 mm; 89, 144, 281 at 15 mm), and checks every layer of both stored files for
a contour run that starts or ends within 1 mm of a corner.
