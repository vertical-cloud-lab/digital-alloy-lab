# Re-check of the must-fix and should-fix rows (issue 666, Dec 29)

The first run of this audit stopped at 01:20 UTC on Dec 29 when its seat ran out of credits. This folder holds the
re-check it had planned, done by the retry. The aim was a second look at each must-fix and should-fix row in
`../README.md`, made without the audit's rig or its outputs. No branch head named in the hand-off had moved when it
started (checked 01:23 UTC). Paths below are under `desktop-lpbf/fast-track/`.

## C-38: the lid and the E-stop while the program is not armed

**Second check: confirmed, and the rating stays must-fix.**

The first run found this on its own rig (`../harness/unarmed_stops.py`). This check uses none of the rig: no board
model, no fake USB link, no host beat. `c38_cli.py` builds the machine the way `python -m ftctl simulate` does
(`ftctl/__main__.py` `cmd_simulate`). It uses the repository's own named faults, `lid_open` and `estop` from
`FAULTS` in `ftctl/__main__.py`, and the `synthetic` scan program, so the refusals of C-03 do not end the run early.
A listener on the simulated clock records both stages' positions, the plate temperature and the supervisor's state
every 0.5 s. The one thing it shares with the rig is `ftctl`'s own plant model, `hw/sim.py`.

On PR 556 (6b4855a), with no fault, the purge ends at 213.5 s, the heat-up at 1,030.0 s and the home at 1,040.9 s,
when the laser is armed.

| Cause, at | Version | State at the cause | Stages in the next 120 s | Plate | The program's first reaction |
|---|---|---|---|---|---|
| Lid opened, 600 s | PR 556 | heat-up, plate 199.0 °C | not commanded until 1,030 s, then homed with the lid open | heaters stay on, up to 202.5 °C | 1,634.9 s: `INTERLOCK_OPEN`, "operator prompt 'safety_reset' not answered in 600 s" |
| E-stop, 600 s | PR 556 | heat-up, 198.8 °C | not commanded | the E-stop's third contact drops K1, so it falls to 61.7 °C | 2,913.5 s: `HEAT_TIMEOUT` after 2,700 s. The E-stop is never named |
| Lid opened, 1,031.4 s | PR 556 | home, recoater moving at 10.2 mm | **piston 15.5 mm, recoater 28.7 mm: both finish their moves** | heaters stay on | 1,634.9 s: `INTERLOCK_OPEN` at the 600 s prompt |
| E-stop, 1,031.4 s | PR 556 | the same | **the same 15.5 mm and 28.7 mm** | heaters off | the same, at 1,634.9 s |
| Lid opened, 600 s | PR 510 joined with PR 556 | heat-up, 199.0 °C | homed at 1,030 s with the lid open | up to 202.5 °C | 1,634.9 s, as on PR 556 |
| Lid opened, 1,031.4 s | the join | home | 15.5 mm and 28.7 mm | heaters stay on | 1,634.9 s |
| E-stop, 1,031.4 s | the join | home | 15.5 mm and 28.7 mm | heaters off | 1,634.9 s |

The join is `/tmp/joined510`, made by `../harness/setup.sh`. The results are in `out/c38-*.json`.

What I read for this check, separately from the runs:

- `ftctl/supervisor.py:313-316` (6b4855a): `SAFETY_OK` is checked only under `if self.armed:`. `LID_CLOSED` is
  in `INPUTS` and `pinode.py`, and no line of the supervisor reads it. The first place the chain is asked about is
  `arm()` (`:556-558`), after the purge, the heat-up and the home, and that prompt waits 600 s.
- PR 510 (bda5bdc) and the join have the same `if self.armed:` gate (`supervisor.py:395`, joined `:397`). PR 510
  reads `ESTOP_OK` and `LID_CLOSED` from its input module (`hw/pinode.py:49`), but uses them only in
  `contacts.open_contacts()`, which names the open contact in `arm()`'s prompt. That also comes after the home.
- `ftctl/faults.py` (6b4855a), the repository's own table, says `INTERLOCK_OPEN` is detected "while the build runs",
  and that its action is to "stop both stages where they are (a person may be at the lid)".
- PR 500 (7fdcf98) `install/safety-pl.md` §1: the E-stop (SF3) and the lid (SF1) switch the laser's two interlock
  loops through the G9SE-201. The E-stop's NC3 also drops the heater contactor K1. Neither touches the stages.
  `install/power.md:259`: "The PC and the Zaber supply plug in beside the cabinet, not through Q1."

So nothing in hardware stops the stages when the E-stop is pressed or the lid is opened, and the software notices
only once it has finished homing and asks for SAFETY RESET. The forces involved are a pinch or crush hazard to a
hand in the box, not a laser hazard. Zaber gives 25 N continuous for the X-LSM150B recoater and 100 N for the
X-VSR20A piston of PR 556's default set (`../datasheets/claims.csv:77-78`). I did not check the thrust of the used
X-LSM150A that was bought for the recoater. The as-bought screw piston is about 700 N at stall (calculated in
`../piston/`). The fix is still small: stop both
stages and the heat on `LID_CLOSED` low or `K1_ON` off in every state, and correct the sentence in PR 505's
procedures until then.

## The new process box (Sterling's Dec 23 order): found fine for the controls

The Wiegmann SSN4161208 has the same outside size as the Saginaw SCE-16EL1208SSLP it replaces, 16 × 12 × 8 in (PR
294 `README.md:624`). `ftctl`'s gas model uses `box_volume_L = 23.5` from the CAD (`ftctl/config.py:16`, 6b4855a),
and the purge's timeout is 3,600 s, against about 3 to 5 minutes in the CFD. A box of the same size does not
change either one. The lid switch's bracket and key on the new door are a mechanical item, so they are listed for
the other audits.
