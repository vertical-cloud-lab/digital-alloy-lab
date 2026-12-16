# Chapter 8: maintenance and failure recovery

90 beats, about 21 minutes of narration (`es.py check 8`). The chapter walks through FT-1's scheduled service
task by task, the spares, what the supervisor does when something fails, the 27 causes of downtime ranked by
working days lost, 16 fault groups (symptom, diagnosis, fix, downtime cost, safe restart), and what the
reliability study could not settle.

| Beats | Section |
|---|---|
| 8.0001-05 | Title, sources, availability, the downtime split, the changes the plan assumes |
| 8.0006-08 | The schedule at a glance; daily checks; end of day |
| 8.0009-19 | Every build: before (cover slide, cord, piston gap, powder, argon and cooling, plate, arming, purge), during and after, the downtime log |
| 8.0020-26 | Weekly, monthly, six-monthly; the filter change |
| 8.0027-29 | Spares, in three tables |
| 8.0030-33 | When something fails: hardware first, the safe stop, the logs, hold and resume |
| 8.0034-37 | The faults ranked by days down and by events; the study's own chart |
| 8.0038-84 | 16 fault groups, in the order of the ranking |
| 8.0085-90 | What the study could not settle; sensitivity; missing pieces; where the files disagree |

## Rebuilding

```bash
python desktop-lpbf/fast-track/video/every-step/ch8/build_storyboard.py
```

It reads the study's files and `ftctl`'s config, draws the charts in `assets/` (1300 x 880, dark theme,
inside `es.py`'s `heavy_slot`) and writes `storyboard.json`. Each number on screen is read from a source file
wherever one exists, so a change to the study or the config flows into the chapter on the next run. The
day figures per cause come from `out/summary.md`, which rounds the simulation's unrounded means. The CSV keeps
two decimals, and rounding those again can differ by 0.1, so it is used only where the summary leaves a
cause out (G2 with the changes). `STORYBOARD.md` is written by `es.py md 8`.

## Sources

- `desktop-lpbf/reliability/README.md`: the reliability study (issue 448). It supplies the availability
  figures, the ranking, the field cases, the second-year estimate and the spares totals.
- `desktop-lpbf/reliability/maintenance-plan.md`: every scheduled task, its interval, the time it takes, the
  cause it guards against, the spares table and the filter-change requirements.
- `desktop-lpbf/reliability/causes.csv`, `model-inputs.csv`: rates, hands-on times, waits and lost-build
  shares per cause, with each change and its cost.
- `desktop-lpbf/reliability/out/summary.md`, `out/downtime_by_cause.csv`, `out/changes_ranked.csv`: the
  model's results, including the sensitivity tables and the rough second year.
- `desktop-lpbf/reliability/downtime-log.csv`: the log's columns (no rows yet).
- `desktop-lpbf/reliability/img/downtime-by-cause.png`: shown full width (8.0037).
- `desktop-lpbf/fast-track/control/README.md`: the safety chain, the arming checks, the safe-stop order, the
  watchdogs, the commissioning tests (focus ladder, hot piston test, dose calibration).
- `desktop-lpbf/fast-track/control/ftctl/faults.py`, `states.py`, `supervisor.py`, `logger.py`, `config.py`,
  `commission.py`, and `control/io-list.csv`: the 26 fault codes, the states, the thresholds and whether
  `config.py`'s comments call them sourced or estimated, and what gets logged.
- `desktop-lpbf/fast-track/cooling/README.md`: the chilled-water ride-through (the loop warms 2.2 K/min, the
  laser trips after 1.6-2.9 min) and the dew-point check.
- `desktop-lpbf/fast-track/README.md`: the purge times (CFD and `ftctl`), the back-reflection commissioning
  step, and the backup shutter.
- `desktop-lpbf/analysis/optics/back-reflection/README.md` and its figures `surface_finish_16mm.png`
  and `tilted_ladder_plate.png`: the power returned by each plate finish, and the tilt rule.
- `desktop-lpbf/fast-track/parts.csv`: part prices for the spares, and the cover slide.
- `desktop-lpbf/fast-track/img/cad-cooling-skid.png`: the cooling skid (8.0069).
- `desktop-lpbf/fast-track/video/v4/procedure.yaml` and `out/timeline.json`: tools and fasteners for each
  part, and where in v4 each part is placed. The 21 clips come from v4's 720p chapters 3-6 with `"crop": "v4"`.

## Tags

- `source`: read from the files above, from `ftctl`'s code, or from a public listing or catalog that
  `parts.csv` records.
- `model`: the study's Monte Carlo model (`availability_model.py`, 20,000 simulated years per scenario), the
  back-reflection analysis, the cooling ride-through and the purge CFD.
- `estimate`: the study's per-cause rates, times and waits (it labels them so), the plan's task times, and
  the thresholds that `config.py` marks as estimates (O₂ trip, window warn and stop, hold timeout,
  heat-up timeout, the soft heater limit and the bimetal switch).
- `gap`: anything not designed, written, set or quoted yet.

People appear only by role: the operator, Facilities, EHS, the build team.

## Gaps shown on screen

Red banners (28 beats, `es.py gaps 8`):

- The changes the plan assumes are proposals in `causes.csv`, not yet adopted in the design (8.0005).
- The chain proof test is daily in `control/README.md` §2.2 and monthly in the maintenance plan (8.0008).
- `ftctl` doesn't write the stroke-current check or log the piston current each layer (8.0011, 8.0067).
- No pressure transducers on the argon manifold and no automatic changeover (8.0013, 8.0056).
- There's only one input for the whole interlock chain (`SAFETY_OK`, plus `LID_CLOSED`), so `ftctl` can't
  name the open contact (8.0015, 8.0072).
- No box-pressure transmitter. The purge time is also open: 3.1 min in the CFD, 14.6 min in `ftctl`'s
  simulation (8.0016).
- The Pi's camera capture, the spread check and the per-stroke current log are not written (8.0017, 8.0075).
- The HEPA element's rated final pressure drop, which sets when it's changed, isn't chosen. Nothing measures
  the drop either (8.0020, 8.0061).
- No pass band is set for the monthly laser power check (8.0021).
- The monthly checks aren't scripted in `ftctl`'s commissioning module (8.0023).
- The certified span gas and the spare analyzer cell are not quoted (8.0024).
- The filter procedure isn't written; it has to be agreed with EHS before the first aluminum build
  (8.0026, 8.0062).
- `ftctl` has no hold and resume: today every fault ends in SAFE_STOP → STOPPED with the heaters off
  (8.0032, 8.0033).
- It isn't known whether this IPG unit has back-reflection protection, or at what power it trips (8.0049).
- The Teensy XY2-100 fallback controller named in the design is not written (8.0052).
- There are no PC or SD-card images, no read-only root on the Pi and no spare Pi yet (8.0059).
- No dust hazard analysis or incident plan yet (8.0064).
- Facilities' chilled-water shutdowns and outage notices to the operator are not arranged (8.0069).
- The dew-point check at arming is not in `ftctl` (8.0070).
- The breakaway blade mount and the cover over the recoater stage are not designed (8.0080).
- No UPS on the controls (8.0084).
- The closing list of missing pieces (8.0088).

Gaps tagged in the facts panels and lists: no published fleet downtime, MTBF, MTTR or service bulletins for
LPBF machines; the regulator's fault rate (not in the study); the time for six-monthly service (not given in the
plan); the time lost on other lab-built machines (not reported); the HEPA element's rated final drop; and the
window's argon sweep (not modeled, no CFD).

## Where the files disagree (8.0089)

- The interlock chain proof test is daily in `control/README.md` §2.2 and monthly in `maintenance-plan.md`.
- The purge to 1000 ppm takes 3.1 min in the gas CFD and 14.6 min in `ftctl`'s simulation
  (`fast-track/README.md`).
- `causes.csv` (L2) still says a tilted polished plate could return 320-330 W. The back-reflection
  analysis (§10.3) and the plan give 217-225 W.
- `control/README.md` says there are 22 fault codes; `faults.py` has 26.
- `ftctl`'s safe stop turns the heaters off, while the study's hold keeps the plate hot.

## The estimates that matter most

- First-year design faults (X4): 3-10 a year, about 15 working days down: the largest cause and the least
  certain input. Halved or doubled, FT-1 with the changes comes to 87 % or 80 %.
- Waits for used parts as designed: a laser 10-60 working days, a scan head 5-30, a window or lens 3-15.
- Availability is a model on estimated inputs: 59 % (49-68) as designed, 84 % (77-91) with the changes,
  69 % for a commercial machine in a university lab.
- Halving or doubling every rate moves FT-1 with the changes between 73 % and 92 %.
- Thresholds that `config.py` marks as estimates: the O₂ trip at 1500 ppm, the window warning and stop at
  55/65 °C, the heater limits at 225/240 °C.

## Not done

- No narration audio or render, as the brief said (`es.py tts` and `render` were not run).
- `fault-fan-room.png` was dropped: the box-fan beat uses v4's clip of the fan instead.
- Fault groups 15 and 16 (the box fan and room, power loss) are short, because each cause costs well under
  a working day a year as designed (G2 0.2, F2 0.3, F1 0.1).
- The filter change and the hold and resume steps are shown as the study proposes them, since neither
  procedure exists yet.
- Prices that were never quoted (O₂ cell, span gas, safety relay, made parts) appear as estimates or gaps.
