# The scan board as one part of FT-1: does the whole machine work, and fail safely, with it in?

A review asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653) and restarted from
[issue 551](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551), 2026-12-25. It follows every
connection off the board to what is on the other end, using the current FT-1 wiring (PR 506), safety and power
(PR 500), firmware (PR 556), bring-up program (PR 649), supervisor (`control/ftctl/`) and purchases (PR 294), not
the board's own description of them. From 11:30 UTC it also uses the supervisor's newer copy (PR 510), the
procedure drafts (PR 505) and the commissioning checks (PR 508). Nothing was built or measured. Nothing outside
this folder was changed.

Labels. **Verified**: read by me in the file named. **Document**: a repo document says so; I did not check it
against the maker. **Maker**: a maker's public document, linked. **Model**: the machine model in `model/`.
**Estimate**: a number I chose. **Unknown**: no source.

Ratings are `ROUNDS.md`'s: **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be
refused by the assembler; **should-fix** if it would cost a day or more on the bench or a respin; **later** for the
rest. Here "the board could fail" includes "the machine cannot work with the board in it".

## The answer

Written 12:55 UTC on 2026-12-25 and brought up to date at 13:16, 14:09 and 14:41 UTC, after the seven items, a second check of every finding I could test, and a re-run
of the fixes that PR 556 pushed while the review ran.

**It fails safely. As the branches stood this morning it could not work, and nothing that stops it is on the
board.**

- **Fails safely.** In every sequence I walked ([item 2](2-sequences.md)), a fault at or around this board ends
  with the gate to the laser low. People are not protected through the board: the safety relay opens the laser's
  own interlock loops, and the board is only told ([item 4](4-safety-split.md)). Two documents for the Laser
  Safety Officer credit the board's gate with a stop time it may not be given (S7). The two cases in which the
  board's protections would not have acted were both off the board: a dead or unplugged scan head read as
  healthy (S2), and a laser left out of modulation mode ignores the gate altogether (S3). One connection could
  damage the laser: the gate's 12 V level comes from a guide that does not describe this laser's connectors, so
  J3 stays unplugged until that input is measured (S6).
- **Could not work.** The gate could never have opened: nothing made the host beat (S1), nothing asked for the
  RESET press, and no station has the button (S4). Past that, a second build would have ended at its first layer
  (S5), a layer the controller cut short would have been logged as finished (S11), the committed scan programs
  are refused after the purge (S12), and the program cannot purge without a sensor that was deferred (S8).
- **Today.** Between 11:48 and 12:41 UTC a run on PR 556 fixed the program's side of S1 to S5, S11, S12 and B1,
  and at 13:02 it tested hold, resume and take-up on a join of the two supervisors (S13). At 13:25 it took up
  four of my notes on its fixes, and at 13:54 it added a count of failed status frames (the first half of F23).
  At 14:28 and 14:35 it pushed what its own fresh review of those fixes found (`7ab2b11d`, `1e5a3d36`), one of
  them a hole in B1's fix that my re-check had not tried.
  I re-ran each fix with the script that had found the problem ([the section on those fixes](#findings-fixed-on-pr-556-today-re-run-from-the-reviews-side)).
  What is left is hardware, wiring, purchases and documents: the table below, and [item 7](7-changes.md) by file
  and thread.
- **For the reorder.** Nothing here has to go on the board. The one option I offered, RESET as a fifth isolated
  24 V input, was built and checked by round 4 as its item 6 and **not kept** (13:37 UTC): with the station's
  button stuck closed, a dip of the field 24 V sets the permit latch with nobody pressing. That finding is
  round 4's, and it corrects a line of my guidance. It applies to the off-board route as well, so the wiring
  row W2 now says how to wire the button with that in mind ([item 7](7-changes.md), section 1; updated
  13:53 UTC). Every round keeps the same 5-pin J4, so spares stay alike. Round 4's unfitted footprint at J3
  would take the divider that S6 may call for, if the laser's input turns out to be a high-impedance one.
  Round 4's final board is a drop-in for round 2 from the machine's side: same connectors, pins and firmware
  (its circuit source compared with rev A's at 13:57 UTC, and the three board files compared at 14:20 UTC: all 51
  outside parts in the same place with the same nets, and net by net only C79's two pads differ), and it
  closes the one power-up order in which the
  gate could pulse in front of an enabled laser. I did not review its layout or order files.

| | Finding | Rating | Where the fix belongs | State at 14:09 UTC, Dec 25 (unchanged at 14:41) |
|---|---|---|---|---|
| S1 | The host beat that the gate needs has no source | must-fix | PR 556 (program), PR 506 (wire 851), purchases | program done on PR 556 (`a12107f5`, and `6a848ab6` for a beat that is not the program's) and tried here. **Open:** one more Pico and lead on a parts list, the wire and its return, a start-up command that uses it |
| S2 | A dead or unplugged scan head reads as healthy | must-fix | PR 556 firmware | done (`c201c71d`), re-run. The status mask and the 2003 head's framing are bench work. **New with the fix:** one bad status frame now ends a build, and nothing counts bad frames (F23, should-fix). The count is in since `578a8650` (13:54 UTC); the filter is open |
| S3 | Nothing confirms the laser is in modulation mode before emission | must-fix | PR 556 supervisor; first emission | the program's check is done (`25e8fee7`), re-run. **Open:** the two-minute test at first emission (A2) |
| S4 | No station has the board's RESET, and the program never asks for the press | must-fix | PR 556 supervisor; PR 506; one board option | the prompt is done (`4c8bb18a`), tried here. **Open:** the station's button (W2). Round 4 built the board option and did not keep it (13:37 UTC); W2 carries what it found |
| S6 | The gate's 12 V level against a laser input nobody has measured | must-fix as an arrival rule | the laser's arrival sheet; a board option | **open** |
| S7 | Stop times given to the Laser Safety Officer credit the gate | must-fix | PR 500's `safety-pl.md`; `day0/` | **open**; the larger half was PR 561's finding |
| S5 | A fault left by the last run ends the next one | should-fix | PR 556 | done (`4c8bb18a`), re-run |
| S8 | The percent-O2 sensor is deferred and the program cannot run without it | should-fix | purchases, or PR 562's `--no-pct` joined to this driver | **open**; PR 505 and PR 562 found it first |
| S9 | The head's planned ±15 V supplies have 12 times the ripple a sibling head's manual allows | should-fix | purchases | **open** |
| S10 | Six USB serial devices on a Pi with four ports; PR 510's choice of host not carried into the wiring | should-fix | PR 510, PR 506 | **open** |
| S11 | A layer the controller cut short is logged as finished | should-fix | PR 556 | done (`8ea3d223`), re-run |
| S12 | The committed scan programs are refused, and only after the purge | should-fix | PR 556; the scan programs | the early check is done (`58ea02d1`), re-run. **Open:** the programs still break the rules (F13) |
| S13 | Hold, resume and take-up (PR 510) have never been joined to this board's driver | should-fix | PR 556 with PR 510 | tested on PR 556 (`9ebcd61a`) on a join of the two branches, and run here: 11 cases on two controllers, all resume or are taken up. **Open:** the merge itself, which is PR 510's |
| B1 | A bed's gate-on limit above the board's own timer | should-fix | PR 556; bring-up | done (`2fd579e2`), re-run. The rule limited each mark and not a stretch of marks that join; PR 556's own review found that, and firmware 2.0.5 closes it (`1e5a3d36`), re-run at 14:52. **Open:** measure each board and write its time |
| B2 | The status bits that say a mirror is not where it was told to be are ignored | should-fix as a bench question | PR 556's bench list | **open**; shown a second way on the fixed firmware (`posack_ignored.py`): a whole list runs with the bit low |
| B4 | The dwell timer has been tried with one long gate, not with a build's train of gates | should-fix as a bring-up step | PR 649 | **open** |
| F21 | A call that keeps the supervisor's loop for more than about 2.4 s clears the board's latch | should-fix once a camera is fitted | PR 556, PR 510 | new with S1's fix. The rule is written on PR 556 (`6a848ab6`). **Open:** time the real calls on the Pi |
| F23 | One bad status frame from the head ends a build | should-fix as a bench question | PR 556 firmware | new with S2's fix. The count of failed frames is done (`578a8650`), re-run. **Open:** the filter, tried here on a copy of the C core (`status_filter_trial.py`) |
| B3 | A lost data pair is seen by nothing | later | none proposed | noted |

S1 to S13 are written out under [The findings](#the-findings); B1 to B4 are in [item 3](3-beam-stopped.md).
Smaller points are in the item files, and every proposed change is a row in [item 7](7-changes.md). Parts of S1,
S4, S7, S8, S11 and B1 had been found by other FT-1 threads before this review;
[the section on what they had found](#what-other-ft-1-threads-had-already-found-added-1139-utc-extended-1149-utc)
says which part was whose.

## What is in this folder

| File | What it is |
|---|---|
| [1-interfaces.md](1-interfaces.md) | every pin that leaves the board, what the far end drives or expects, and whether they match |
| [2-sequences.md](2-sequences.md) | power-up in any order, a first build, a stop, a crash, a cable out, a restart |
| [3-beam-stopped.md](3-beam-stopped.md) | what acts, and how fast, when the beam stops moving with the laser on (B1 to B4) |
| [4-safety-split.md](4-safety-split.md) | what protects people, what protects the machine, and where documents mix the two |
| [5-software.md](5-software.md) | firmware, bring-up program and supervisor against the board, pin by pin and step by step |
| [6-people.md](6-people.md) | assembly, a wrong plug, testing, repair, and swapping a spare board in the middle of a build |
| [7-changes.md](7-changes.md) | every change, by file or thread: on the board, and everywhere else |
| `checks/` | the scripts behind the findings and their results (table below) |
| `model/` | a small model of the machine around the board (`machine.py`, `run.py`), used for items 2 and 3 |
| `evidence/` | two surveys that helper agents wrote and I spot-checked: [`other_ends.md`](evidence/other_ends.md) (what is on the other end of every pin) and [`laser_head_public.md`](evidence/laser_head_public.md) (what the makers' public documents say about the laser and the head) |

The scripts in `checks/`. All are simulations or arithmetic; nothing was built or measured. `checks/*.json` holds
the results on PR 556 at `efac29e0`, as the review found it; `checks/after-58ea02d1/`,
`checks/after-2fd579e2/`, `checks/after-9ebcd61a/`, `checks/after-213aabbe/`, `checks/after-578a8650/`,
`checks/after-7ab2b11d/` and `checks/after-1e5a3d36/` hold
the same scripts' results after PR 556's fixes. `checks/drop_in_board_files.json` does not depend on PR 556: it
reads this branch's three board files (the ordered board's at `b14bc1a3`, round 2's at `78173e59`, round 4's at
`86b8ba46`) and PR 506's core map at `2837a3a2`. `checks/pins_from_the_board_files.json` reads the same three
files, PR 556's firmware at `578a8650` and PR 649's bring-up program at `24ce2057` (`7ab2b11d` did not change
the firmware).

| Script | What it checks | Finding |
|---|---|---|
| `c_core.py` | the firmware's own C code, built for the host: no head, a head that dies mid-layer, no RESET press, a fault left behind, a cut layer | S2, S4, S5, S11 |
| `laser_mode.py` | whether anything notices a laser that is not in modulation mode | S3 |
| `second_build.py` | two builds in a row | S5 |
| `reset_prompt.py` | the RESET press as the supervisor asks for it, with the board's latch modeled; cases 5 and 6: a latch that sets itself after a 24 V dip (round 4's finding) | S4, F24 |
| `host_beat_chain.py` | PR 556's host beat from the machine's side: a busy loop, a hung loop, an unplugged or wrong Pico | S1 |
| `layer_upload_size.py` | how much a layer's load sends to the controller between two polls | S1 |
| `no_pct_sensor.py` | a build with no percent-O2 sensor fitted | S8 |
| `refused_layers.py` | where in a build the controller's rules stop the committed programs | S12 |
| `hold_resume.py` | PR 510's hold, resume and take-up on this board's driver | S13 |
| `pr556_joined_run.py` | PR 556's own joined test of hold, resume and take-up, run from here and put in one table | S13 |
| `gate_on_runs.py` | the longest gate-on time per bed against the board's own timer | B1 |
| `joined_marks.py` | marks that join: whether the gate-on limit holds a stretch of marks or only each one (the hole PR 556's own review found in B1's fix); and the shortest gap between gates that the rule lets through | B1, B4 |
| `commissioning_lists.py` | whether PR 508's commissioning lists pass this controller | B1, B4, C1, C2 |
| `host_stops.py` | how long the firmware marks on after the host stops sending | item 2 |
| `sequences_on_the_rig.py` | five faults in the middle of a layer on PR 556's own rig after its fixes: what stops, what is left, what the next run needs | item 2 |
| `one_bad_status_frame.py` | what one wrong status frame from the head does, for one 1 ms poll, in a list and between lists | S2, F23 |
| `posack_ignored.py` | whether anything acts when the head's status says a mirror is not where it was told to be | B2 |
| `analog_between_marks.py` | what the 0-10 V output holds while the gate is off, and where the beam rests | item 3, section 2a |
| `status_filter_trial.py` | F23's filter tried on a temporary copy of the C core: count polls, or count milliseconds | F23 |
| `status_filter_supervisor.py` | the same filter with the supervisor running: one wrong frame at one of its own 0.2 s reads of the head | F23 |
| `no_startup_run.py` | what a run started without its start-up steps does | item 5 |
| `bench_head_test.py` | what the board will do for the scan head's first test on the bench | A8 |
| `reset_input_filter.py` | how short a pulse would set the latch through a fifth isolated input | item 7, section 1 |
| `drop_in_board_files.py` | the ordered board's, round 2's and round 4's board files compared from the outside: outline, holes, connectors, pin nets; and round 4's printed pin names against their pads and the wiring plan's names | item 7, section 8 |
| `pins_from_the_board_files.py` | the pin numbers in PR 556's firmware and PR 649's bring-up program, and item 1's connector pins, against the nets on the pads in the three board files; which parts sit on each status input's net (IN3 reaches only the Pico); and the 27 chip pins that S1, S2, S4 and item 3 rest on | items 1, 3, 4 and 5 |

**What the last two scripts add (written 14:28 UTC).** Until 14:20 UTC everything this review said about the board
itself came from the board's description (`design/spec.md`, the circuit source) or from the other reviews. These
two scripts read the three board files that could be made (the ordered board's, round 2's and round 4's) and
check the statements the findings rest on. All held, on all three:

| Statement | Where it is used | In the board files |
|---|---|---|
| The connectors, holes, button, jumpers, Pico, test points and LEDs are in the same place with the same nets | item 7, section 8 (round 4 as a drop-in) | 51 parts; none differs between round 2 and round 4; the ordered board differs from round 2 in three connectors' drilled holes only |
| Round 4's circuit is round 2's plus C79 and five values | the same | 130 nets on each board; two differ, each by one pad of C79 |
| Each program drives and reads the pins the board gives it | item 5, section 1 | PR 556's firmware 22 of 22, PR 649's bring-up program 21 of 21; the Pico's footprint is numbered as the Pico |
| The connector pins are as item 1's tables say | item 1 | J1, J2 (25 pins and the shell), J3, J4, J9: every pad |
| Round 4's printed pin names stand at the right pins | item 6 | 14 of 14, and they match the wiring plan's names for the seven cores that land on the board |
| Only the Pico reads IN3, the safety relay's signal | item 4, section 3; S7 | the net has the Pico's pad, a pull-up and its optocoupler, and nothing else |
| The STATUS pair idles at 1 with the cable out | S2 | R21 from the head side's 3.3 V to the + line, R22 from the - line to its 0 V, the receiver always enabled |
| The frame watchdog watches SYNC, the firmware watchdog WD_HB; the gate needs the request and both | item 3 | U10, U12, U11 and U13: 10 pins |
| The latch is clocked by the RESET press and cleared when a permit drops | S4; item 7, section 1 | SW2 and J9 on one node; U53 and U56: 6 pins |
| The host-beat timer is triggered from IN4; the permit's gate takes IN1 and IN2 | S1 | U51 and U50 |

For the last four rows the pin functions are the parts' usual pinouts as I know them; I did not open the data
sheets for this check. A net's name is the schematic's. Nothing here was built or measured, and none of it is a
check of the layout, which is the layout review's.

## Findings fixed on PR 556 today, re-run from the review's side

Written at 12:24 UTC for the first six, extended at 12:50 UTC for S1 and B1 and at 13:16 UTC for S13.

At 11:22 UTC Sterling asked a run on PR 556 to fix nine of these findings in the firmware and the supervisor. It
reproduced all nine with this folder's `checks/` scripts first. By 12:09 it had pushed fixes for six, and by 12:41
for two more: the host beat (S1) and the gate-on limits (B1). S13 followed at 13:02 (its
[progress comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556#issuecomment-8064596605)). I
ran my scripts again, unchanged, on its head at 12:09 (`58ea02d1`), at 12:41 (`2fd579e2`) and at 13:02
(`9ebcd61a`), and wrote four more for what the fixes add (`reset_prompt.py`, `bench_head_test.py`,
`host_beat_chain.py`, `pr556_joined_run.py`). The first results stay in `checks/*.json` (PR 556 at `efac29e0`);
the later ones are in `checks/after-58ea02d1/`, `checks/after-2fd579e2/`, `checks/after-9ebcd61a/`,
`checks/after-213aabbe/`, `checks/after-578a8650/`, `checks/after-7ab2b11d/` and `checks/after-1e5a3d36/`. Simulated, as before: no hardware. At 13:25 the same run took up five of the notes
below (`6a848ab6`) and wrote into its own README what the other documents need (`213aabbe`); note 11 has my
re-run of those.

| Finding | Their commit | My script | At `efac29e0` | After the fix |
|---|---|---|---|---|
| S2, a dead head reads healthy | `c201c71d` | `c_core.py` | no head: ARM and the list accepted, 83,971 gate-on frames; head dies mid-layer: gate on for up to 150 ms more | no head: `NAK HEAD`; head dies mid-layer: `HEAD_STATUS` at once, 0 gate-on frames after |
| S3, laser mode not confirmed | `25e8fee7` | `laser_mode.py` | emission switched on with the mode bits clear; 2 layers complete | `LASER_FAULT` before emission is enabled, in both cases |
| S4, no prompt for RESET | `4c8bb18a` | `reset_prompt.py` (new), with the latch modeled between the supervisor and the controller | every case ends at `ARM: NAK PERMIT`, with emission already switched on | asked once per build, and emission is switched on only after the press. Never pressed: a fault after 600 s that says so, emission never switched on. Permit lost in the pause between layers: asked again, and the build completes |
| S5, a fault left by the last run | `4c8bb18a` | `second_build.py`, `c_core.py` | second build: 0 layers, `INTERNAL_ERROR` | second build: 2 layers, no fault left |
| S11, a cut layer logged complete | `8ea3d223` | `c_core.py` | 7 of 8 layers logged complete; 7 of 8 builds reported complete | 0 of 8 and 0 of 8; the fault names the cause |
| S12, refused after the purge | `58ea02d1` | `refused_layers.py` | stops after 0.29 h and 0.23 h of purge and heat (simulated time) | stops before the purge: "Nothing was purged, heated or marked" |
| S1, no source for the host beat (the program's half) | `a12107f5` | `host_beat_chain.py` (new), on PR 556's own test rig | by reading: the driver's "heartbeat" is USB packets, and nothing toggles a pin | a spare Pico beats at 50 Hz on a 400 ms lease, which the driver renews only while the supervisor's loop has checked in within 2 s. Two program runs in a row complete, with one RESET press each. Loop hung 0.3 s into a list: the list is cut 2.65 to 2.85 s later. Beat Pico unplugged: cut 0.6 s later |
| B1, a bed's gate-on limit above the board's own timer | `2fd579e2` | `gate_on_runs.py`, `refused_layers.py`, `commissioning_lists.py` | the round beds allow 100 ms and the T3 bed 400 ms, against a board timer of 75 to 134 ms (JP2 open) or 324 to 574 ms (JP2 fitted); single marks of 300 to 390 ms are accepted | every bed is held to 67.8 ms until this board's own time is measured and written into the limits block; a 300 ms mark and the T3 program's layer 0 are refused when checked, before the purge |
| S13, hold, resume and take-up never joined to this driver | `9ebcd61a` | `pr556_joined_run.py` (new), which runs PR 556's own join and its eleven cases | on my own join (`hold_resume.py`), with the board's RESET on the SAFETY RESET button and no software change: 0 of 7 cases resumed | on PR 556's join, on the fake controller and on the C core: 11 of 11 end complete with nothing left behind. A layer cut by the lid, the board's O2 relay, the gate-on limit or a lost reply is held once and redone; an ended build is taken up on the same board and on a spare one; no cut layer is logged complete |

Unchanged at `2fd579e2`: `hold_resume.py` (S13, still on that run's list), `no_pct_sensor.py` (S8),
`no_startup_run.py` and `host_stops.py`; and `c_core.py`, `second_build.py`, `laser_mode.py`, `reset_prompt.py` and
`bench_head_test.py` give what they gave at `58ea02d1`, so the last two fixes broke none of the first six. S12's
fix means the committed scan programs now stop at the start: 298 of 500 coupon layers are refused (F13). With B1's
fix all 366 T3 layers are (242 before), 215 of them by `GATE_LONG`, until the block is written for a board
measured with JP2 fitted.

**At `9ebcd61a` (S13's commit, re-run at 13:16 UTC):** all 16 scripts ran again and none changed its outcome. The
only differences are frame counts that moved by one in `c_core.py`, `host_stops.py` and `hold_resume.py`,
because the driver now reads the controller's position before it plans a list. `hold_resume.py` gives what it
gave before because it is my own join: PR 510's supervisor with only PR 556's driver file dropped in, so it has
none of PR 556's new calls. PR 556's join is the better test now, and `pr556_joined_run.py` runs it (note 10).

**Read from the machine's side: eleven notes, for that run, PR 505, PR 506 and PR 510.** The sixth is a small
fault in the fixes. The ninth is a consequence of a fix that I asked for. The tenth is S13. The eleventh says
which of the first nine PR 556 has since taken up: notes 2 and 6, and three parts of note 7.

1. **The press now comes before `EMON`, and PR 505's draft has it after.** `arm()` asks for the board's RESET with
   the laser still off, then sets and reads back the laser's mode, then sends `EMON`. PR 505's operating draft
   has "`ftctl` then sends EMON, and the red lamp lights. Then press PERMIT RESET" (`06a-operating-sop.md`, lines
   129-130). For the board either order works: the latch sets on the press whenever P1 and P2 are true, and the
   gate still needs a list. Before `EMON` is the better of the two, because a refusal then comes with the laser
   off, and nothing waits for a person with emission enabled. The draft and the program have to say the same
   thing, so this is a line for PR 505 (A11). My row F4 said "after `EMON`", following the draft; corrected.
2. **The prompt names a button nobody may reach.** It reads "Press RESET on the scan controller board (its PERMIT
   LED, D62, is off)". SW2 and D62 are inside the board's box, and PR 505's lockout draft makes opening that box
   a job with the key out (`06f-lockout-tagout.md`, section 4). The button the operator will have is the
   station's PERMIT RESET (W2). Suggested wording: "Press PERMIT RESET at the station (on the bench: SW2 on the
   board)", with the cause in the prompt when it comes between layers, since PR 505's rule is to press "only when
   you know why the permit is off" (F18).
3. **The heartbeat program was next on that run's list when this was written; it is in now.** Note 7 has what
   I found when I tried it.
4. **S2's fix and the head's first test.** The controller now refuses to arm unless the status word has its fixed
   bits where SCANLAB's manuals put them. The head was built in 2003, and how it frames its status is
   unconfirmed ([item 1](1-interfaces.md)). `checks/bench_head_test.py` shows what still works if it differs:
   single `GOTO` steps, with nothing on J4 and no arming, on both versions of the firmware. So the head's
   acceptance test should start with `GOTO` steps and a read of the raw status frame, and not depend on a list
   (A8).
5. **Still open from F2:** one read of the laser's output power (`ROP`) after `EMON` and before the first list.
   With the gate low it must be zero. The mode bits are what the laser says about itself; this is the one check
   of what it does (F19, later). A2 is the same test done by a person at first emission.
6. **A permit lost just as a list ends is reported as a cut layer (added 12:26 UTC; later).** In
   `reset_prompt.py` case 3 the host beat is lost for a moment after the list's last frame and before the
   supervisor has read the controller's report. The build ends with "the scan controller cut the list short (END
   after 111696 of 111696 frames); the layer is not complete: fault PERMIT (the host beat stopped)". The layer was
   complete: the report says END with every frame. The same loss a moment later, in the pause, gets the RESET
   prompt and the build carries on (case 4). `after_list()` counts the controller's present fault against the
   layer; the layer's own report already has a fault field. It fails toward stopping, and the window is one poll
   of the supervisor per layer, so it is rare (F20).
7. **The beat chain does what S1 needed (added 12:50 UTC).** P2 is now made by a chain that stops when the
   supervisor's loop does, and the Pico's pin is low from power-up until the program feeds it. Against what
   [item 5](5-software.md), section 4, point 21 asked for, two things are not in: the board's own port is still
   opened by name (`/dev/ttyACM0`) with two Picos on the host (F10), and nothing checks that IN4 is silent before
   the first feed (F17, which is now three lines: read the status between `beat.open()` and `beat.start()`).
   [`checks/host_beat_chain.py`](checks/host_beat_chain.py) tries six cases that its tests do not have. What it
   shows, none of it a fault in the chain:
   - **A step that keeps the supervisor's loop for more than about 2.4 s clears the latch (should-fix, F21).**
     While the laser can fire, every wait in the supervisor polls at 0.5 s or faster. The one call with no poll
     in it is a layer's load, which the simulation gives no time at all. A coupon layer is up to 1,931 records in
     23 acknowledged packets, and a T3 layer up to 9,462 records, 114 kB in 113 packets
     ([`checks/layer_upload_size.py`](checks/layer_upload_size.py)). At 3 to 5 ms a packet over USB (my estimate,
     not timed) that is about 0.1 s and 0.3 to 0.6 s, so a plain build should stay clear; the first dry run on the
     Pi has to show it. The layer loop also calls the camera twice a layer, and only a simulated camera exists. With a capture that takes
     2.0 s, nothing happens. At 2.3 s the Pico's lease runs out once and the latch holds. At 2.6 s or more the
     latch clears at every capture, and each layer asks for RESET again: 4 presses for 3 layers. With nobody
     there, the build stops at layer 0 after 600 s with "RESET was not pressed". The warning does name the host
     beat. The 2 s came from this review's own row F3, so this is on me as much as on the fix. Smallest fix: one
     line where the camera's `capture()` is declared and in `host-beat/README.md`'s table, "a call from the layer
     loop returns within 1 s or runs off the loop".
   - **The number meant for sizing reads 2.0 s on every complete run (later, F22).** Cooldown and the vent poll
     every 2.0 s (`supervisor.py` lines 890 and 902), after the controller is disarmed. So `worst_checkin_gap_s`
     says 2.0 s whatever the build did, and `host-beat/README.md` tells the reader to use it before shortening the
     2 s. On a real clock those two waits will also let the lease run out now and then. That is harmless there
     (the laser is off and the controller disarmed), but it will show as `expired` counts on the Pico and a
     blinking D61. Smallest fix: poll those two waits at 0.5 s, or keep the worst gap while armed apart.
   - **A missing or wrong beat Pico at the start is reported as `INTERNAL_ERROR`**, "unexpected: BeatError(...)"
     or "unexpected: OSError(...)". It stops before the purge and the text says what is wrong; only the code is
     the general one (later, with F22).
   - **For PR 506 (W1): wire 851 has no return.** The plan draws it as one wire from the adapter to X4:30. The
     Pico's ground has to reach `0V_F` too, or the LED's 4 mA comes back through the scan board's own USB cable.
     `host-beat/README.md` says the ground "ties the Pi's USB ground to the cabinet's 24 V return ... which the
     plan has to accept or isolate". That tie is already there: J4 pin 5 and J1's 0 V share terminal X4:32 in one
     twin ferrule (`wiring/out/core-maps.csv` rows 128 and 132), and the scan board's logic ground goes to the Pi
     over its USB cable. So the beat Pico adds a second path between the same two grounds, not a new tie. Run its
     two wires as a pair, and put both Picos on the same hub. X4:32 already holds a twin ferrule, so the return
     needs a terminal of its own.
8. **B1's fix puts the board's measured time in the Pico's flash, and nothing reads JP2 (added 12:50 UTC).** The
   limits block now carries `board_gate_max`, and a bed whose limit is not under it takes no list. That closes B1
   as long as the number matches the board. Two cases where it would not, both for the lists people follow
   (B-4, and the T3 changeover in PR 505's drafts):
   - The Pico is moved to a spare board. Its block still has the first board's time. With JP2 in the same state
     on both boards, no list the block allows is cut on a board inside the simulated range: the round beds'
     67.8 ms is under the shortest time with JP2 open (75.3 ms), and the T3 bed's 300 ms is under the shortest
     with JP2 fitted (324 ms), though by 8 % and not the 10 % the block's own rule asks for. The risk is a spare
     that still has JP2 open in a machine set up for T3 bars, which is the next case. PR 556's `PROTOCOL.md`
     section 6 already says to measure again "whenever JP2 changes or the Pico moves to another board"; the
     spare-board list has to say it too.
   - JP2 is taken off after the block was written with it fitted. The controller then accepts a 293 ms contour
     and the board cuts it at 75 to 134 ms: B1 as it was, reachable only by that slip. A label on the lid with
     the measured time, the date and JP2's state costs nothing.
   The T3 bed also waits for that measurement before it can run at all, which is the right way round.
9. **S2's fix has a side I did not think through when I asked for it: one bad status frame now ends a build
   (added 13:02 UTC; should-fix as a bench question, F23).** The firmware checks the head's frame on every 1 ms
   poll while armed, on the last frame received, with no parity check, no "bad on N polls running" and no count
   of failed frames. In [`checks/one_bad_status_frame.py`](checks/one_bad_status_frame.py) one bit wrong for one
   poll cuts the list at once and disarms the controller, during a list and in the pause between lists alike.
   Before the fix the same frame did nothing, because nothing was looking. How often a real frame fails is
   unknown: the head is a 2003 unit with no manual, the status sampling is only simulated, and the cable shares
   a cabinet with stepper drives and a relay that work between layers. Smallest fix: count failed frames in the
   loop that already reads every frame, report the count, and fault on three bad polls running (3 ms, against
   the 150 ms this path had and the 75 ms the board's own timer allows). The head's first test then has a number
   to read ([item 5](5-software.md), section 4, point 24).
   *Tried at 13:45 UTC on a temporary copy of the C core
   ([`checks/status_filter_trial.py`](checks/status_filter_trial.py), simulated; PR 556's files untouched).
   The filter works, with one correction to what I asked for: it has to count milliseconds, not polls, because
   every USB packet polls too, and three packets inside one millisecond trip a count of three polls. Counted as
   "every poll bad for 2 ms", one or two bad ticks no longer end the list, a bad tick in the pause no longer
   refuses the next list, and a head that dies is cut after 300 frames (3 ms) instead of 100. The filter is in
   the core, so it can be written and tested on the runner; only the count of failed frames needs `main.c`. The
   count is the half that cannot be left out: with the filter alone, a line that is bad at every other poll
   runs a whole list and nothing reports it.*
10. **S13's fix is a test on a join, and the merge is still to come (added 13:16 UTC).** PR 556 did not merge
    PR 510. Its `tests/pr510_join.py` makes the joined `ftctl/` in a temporary folder, from PR 510's pinned commit
    (`bda5bdc4`) and its own tree, and `tests/pr510_scenarios.py` runs eleven cases on it. I ran both from here
    ([`checks/pr556_joined_run.py`](checks/pr556_joined_run.py); result in `checks/after-9ebcd61a/`). On the fake
    controller and on the firmware's C core, all eleven end complete, with no fault left, the controller disarmed
    and emission off. A layer cut by the lid, by the board's O2 relay, by the gate-on limit or by a lost reply is
    held once and redone. A permit lost in the pause needs no hold, only the RESET prompt. A build ended by a
    fault is taken up from its state file, on the same board and on a spare one. No layer that the controller
    cut short is logged complete, and the board's RESET is asked for again only where the latch had cleared (two
    presses at most in one run). Those are the rows of [item 2](2-sequences.md), section 4, with the fixes in.
    Three things for the threads that carry this on:
    - **Until the branches meet, no program has both.** PR 556's supervisor has this board's driver and no hold.
      PR 510's has the hold and no driver for this board. The join takes five conflicts settled in three files
      and one change to PR 510's own loop; `pr510_join.py` lists them (`RESOLVE` and `EXTRA`) and fails if either
      branch moves so that the lists no longer fit. Where PR 510's commit is not in the clone, its tests are
      skipped, not failed, so look for "skipped" in the suite's last line. PR 562's `--no-pct` (S8) is on a third
      copy and in neither.
    - **The join found a fault that neither PR 556's suite nor my scripts had.** After a list that was cut short
      the mirrors are wherever they stopped, and the driver planned the next list from the park point. That list
      came out a few frames off its plan, and S11's new check read the redo of a held layer as cut short, so it
      was held again. `load_layer()` now plans from the position the controller reports.
    - **The joined layer loop has more calls that keep the loop (F21).** PR 510's loop adds the PicoScope
      recorder, whose `stop()` joins its reader thread for up to 5 s (`hw/picoscope.py`), and the spread check on
      each layer's photo, beside the camera's `capture()`. The simulation gives each of them no time. The hold's
      own loop polls once a second against the feeder's 2 s (`hold.poll_s`; worst gap 1.0 s in PR 556's case with
      the real beat chain). A lapse during a hold is harmless, because the resume's `arm()` asks for RESET again.
      A lapse in every layer is F21.
11. **Five of these notes were taken up on PR 556 at 13:25 UTC (`6a848ab6`), and I re-ran them (added 13:34 UTC).**
    The 19 scripts that run PR 556's code ran again on its head `213aabbe`; the results are in
    `checks/after-213aabbe/`.
    - **Note 2 (F18), done.** The prompt now reads "press PERMIT RESET at the station (on the bench: SW2 on the
      scan controller board)", gives the cause when the permit was lost between layers, and ends "Press it only
      when you know why the permit is off", which is PR 505's rule. Read in the code.
    - **Note 6 (F20), done.** `reset_prompt.py` case 3 now completes: both layers, a second RESET prompt for the
      permit lost in the pause, no fault.
    - **Note 7, the beat that is not the program's (F17), done.** With something else driving IN4 from before the
      start, the run stops at `connect()` with the cause named, before the purge, with no feed sent and no list
      run (`host_beat_chain.py`, new case 7). New case 8 shows what the check is for: with another source on IN4
      and the loop hung 0.3 s into a 5.02 s list, the list runs to its end, 4.72 s with nothing watching it.
    - **Note 7, the sizing figure and the fault's name (F22), done.** The longest check-in gap with the
      controller armed is kept apart: 0.1 s in a plain run on the rig, and the length of the blocking call in
      case 2. A missing or wrong beat Pico now ends as `RTC_ERROR` with a plain message. A broken wire to IN3
      now ends with "look at the wire from the safety relay to the board's IN3, and at that input"
      (`sequences_on_the_rig.py`).
    - **Note 7, the 2 s rule (F21), written down.** It is now where the camera's `capture()` is declared and in
      the beat's README. The real calls are still to be timed on the Pi.
    - **Still open from these notes,** as that commit says: F23 (note 9), F19 (note 5), F16 and F10. Of F23,
      the filter can be written and tested on the runner; note 9 has a trial of it (added 13:45 UTC).
    - **F23's count followed at 13:54 UTC (`578a8650`, firmware 2.0.4; added 14:07 UTC).** The firmware counts
      the status frames it reads and the ones that fail, `STATUS` reports both, and the supervisor logs a rise
      after each layer. All 20 scripts ran again on that head (`checks/after-578a8650/`): the 19 that existed
      give the same results as at `213aabbe`, value for value. In the trial's noisy-line case (the frame bad
      at every other poll for a whole list, with the trial's filter in) the count reads 42,500 failed frames
      of 92,026, so that case is no longer silent. The filter is still open, by that run's choice: it waits
      for what the count reads on the bench. Its README adds a point I had missed: the supervisor's own
      0.2 s check of the head acts on one frame too, and would need the same patience. Tried here at 14:11 UTC
      ([`checks/status_filter_supervisor.py`](checks/status_filter_supervisor.py), simulated): with the trial's
      filter in the firmware and one wrong frame in hand at one of the supervisor's reads, the controller
      raises no fault, and the supervisor ends the build itself with `SCANNER_FAULT`. So the filter has two
      places to go: the firmware's poll and `scanctl.require_head`.
    - **That run's own fresh review of its fixes, supervisor side, followed at 14:28 UTC (`7ab2b11d`; added
      14:39 UTC).** Its helpers reviewed the fixes, and it fixed what they found. A fault raised while the
      operator is asked for RESET keeps its own code and actions. A list loaded after one that was cut short
      always starts with a jump, gate off, to its first vector. A layer of more than 16,384 records is refused
      before the purge. A pulled USB cable is reported as the scan card's fault. The safe stop disarms the
      controller last. The report of a list that a fault cut goes in the layer's row. Those findings are that
      run's, not mine, and I only read them. All 21 scripts ran again on that head (`checks/after-7ab2b11d/`):
      - 18 give the same results as at `578a8650`, value for value. `reset_prompt.py` is one of them, so F24 is
        as it was: a latch that sets itself in the pause still gets no prompt.
      - `pr556_joined_run.py` differs in 16 values of 1,345, all of them the new report of a cut layer. In the
        two take-up cases where the lid cuts a layer, on both engines, that layer now has a report (FAULT at
        29,961 of 108,749 frames on the C core) and its row says it did not end, where both were missing. The
        summary is the same: 11 cases on
        each engine, all ending complete and clean, and the same three files in conflict with PR 510.
      - `hold_resume.py` differs in one value of 1,210: the list after a cut one is 7 frames shorter, the first
        jump now being planned from where the mirrors stopped.
      - `layer_upload_size.py` differs in three timings of the host's own code, by a millisecond.

      No earlier fix's result changed.
    - **A hole in B1's fix that my re-check had not tried, found by that run's review and closed in firmware
      2.0.5 (`1e5a3d36`, 14:35 UTC; added 14:52 UTC).** At 12:50 UTC I re-ran B1's fix with the committed programs
      and with single long marks, and wrote "done". I did not try marks that join. That run's fresh review did:
      the rule limited each run's gate window, and the executor keeps the gate on from one run into the next
      when no mark delay lies between them (its case: six 61 ms marks with a power change between each two,
      368 ms). The fix makes the rule limit the stretch, in the firmware and in the driver's check. From the
      review's side ([`checks/joined_marks.py`](checks/joined_marks.py), through the driver's `load_layer()` into
      the C core, d40 bed, limit 67.8 ms; simulated):

      | Six 61 ms marks end to end | Firmware 2.0.4 (`7ab2b11d`) | Firmware 2.0.5 (`1e5a3d36`) |
      |---|---|---|
      | six powers, the committed timing (mark delay 0.55 ms) | taken: six gates of 61.3 ms | the same |
      | one power (one polyline) | refused, `GATE_LONG` | the same |
      | six powers, the mark delay set to 0 | **taken: the gate on for 366.3 ms unbroken** | refused by the driver's check, `GATE_LONG` |
      | the same, with the driver's check switched off | taken: 366.3 ms | refused by the controller, `NAK LIMIT`, rule `GATE_LONG` |

      So with the committed timing the hole was not reachable through the driver, and a scan program with a
      mark delay of 0 reached it. On the board that list would have been cut by the dwell timer in the middle
      of a layer (75 to 134 ms with JP2 open, simulated), which is the outcome B1's fix was to prevent. The
      gate stays under the board's own protection either way. All 21 earlier scripts ran again on `1e5a3d36`
      (`checks/after-1e5a3d36/`): the same results as at `7ab2b11d`, value for value, but for one host timing.
      The same push has fixes to the beat Pico's program and its feeder (`99015eb3`: a timer that a garbage
      collection could stop, an over-long line, the port opened again after a replug); `host_beat_chain.py`
      gives the same results. Those findings are that run's.
    - **One line for PR 506.** PR 556's README now lists what the wiring plan, the purchase list, the bring-up
      list and the procedures need, and it agrees with [item 7](7-changes.md) except in one place: it has the
      station's button "wired to the board's J9". J9 is a bare logic node on the latch's clock. It should not
      leave the box on a wire: the button should reach it through an optocoupler inside the box (W2). *Since
      13:37 UTC round 4's fifth input is not kept, and W2 carries the limit that run found: a stuck contact and
      a dip of the 24 V set the latch with no press ([item 7](7-changes.md), section 1; added 13:53 UTC).*

## What other FT-1 threads had already found (added 11:39 UTC, extended 11:49 UTC)

I read PR 505's procedure drafts late, at 11:30 UTC, after all seven items were written. They were revised for
this board on Dec 18, and they had found several of these gaps a week before I did. I had written S1's software
half, S4 and S8 as mine. The findings and items are corrected where they stand; this table is the record. "Still
open" was read on Dec 25 at each owning branch's head: PR 506, PR 556 and PR 510 last changed on Dec 18, PR 508
on Dec 17, PR 294 on Dec 23.

| Here | Already in PR 505 on Dec 18 | Still open? | What this review adds |
|---|---|---|---|
| S1, the host beat | "neither `ftctl` nor PR 556 sends it yet"; PR 556's 20 Hz heartbeat "is a status request over USB" (`06d-alignment.md` rule 12; `questions-ehs-lso.md`, the list for other threads) | yes: wire 851 "open", no adapter on any list, no code | the Pi has no free pin; the beat has to follow the supervisor's loop, and why a loop toggle and a free-running one both fail (model) |
| S4, the board's RESET | the J9 button, which it names PERMIT RESET, "is on no station" and no parts list; SW2 is inside a box opened only under lockout; "nothing fires until the button is wired" (README section 4 finding 22; `06d` rule 14; `06e` section 7 finding 3; question LSO-L5). Its operating draft has the press in every build, after `EMON` (`06a` section 4.2 step 9) | yes: PR 506 has no button; `arm()` has no prompt on either supervisor | the program neither asks nor waits, so a late press ends the run (`ARM: NAK PERMIT`, C core); every resume and take-up needs the press too (S13); J9 is a bare logic node that should not leave the box on a wire |
| S8, the percent-O2 sensor | all of it: without G6 "no build can purge, and P1 is never made", read on both supervisors (README section 4 findings 10 and 20; question LSO-L4) | yes: the budget row still defers G6; neither supervisor runs without it | a run that shows it (`checks/no_pct_sensor.py`) |
| S11, the cause of a permit drop | "`ftctl` doesn't show the board's permits yet", and the operator is to find "which permit" in the board's report before pressing PERMIT RESET (`06a` step 9; `06d` rules 12 and 14) | yes | the aborted layer is logged complete (7 of 8 simulated runs), and the cause is on the wire, unread |
| B1, gate-on time against the dwell limit | PR 508's power ladder holds the gate for 5 s and its dump circle for about 1 s, against about 100 ms; every list is to be cut into gates of 50 ms or less; JP2 only for the T3 bed, both jumpers logged (finding 21; `06d` rule 13; `06f` section 4) | yes: PR 508 | the T3 bed's margin with JP2 fitted (292.7 ms against a 323.6 ms short corner, both simulated) |
| Item 6, the laser's BNC | "Never a function generator, a jumper or a wire on the laser's modulation input"; the control README's generator test is ruled out (`06d` rule 12; finding 26) | the control README still has the test | a tag on the lead; S6's measurement with the laser off |
| S10, which computer | the board "drives the head from the Pi 5"; "the Pi 5 (C2), which runs `ftctl`" (`01-receiving.md`; `06e` section 2) | – | corrected earlier from PR 510 |

Two more threads, read by my second helper and then checked by me at 11:49 UTC:

| Here | Already found, and where | Still open? | What this review adds |
|---|---|---|---|
| S7, the LSO's stop times | **PR 561, the assumptions audit (Dec 18)**, row EHS-10, marked `mismatch`: "400 W x 0.5 s = 200 J (400 J at 1 s), not 8 J", "The LSO table understates the energy on the interlock path by 25x", and the /STOP path "is not counted as a safety function" (`assumptions-audit/assumptions.csv` line 182; `areas/EHS-notes.md` lines 20-22) | yes: the sheet on PR 294's branch (Dec 23) still has the 20 ms row | the sheet's 1 ms row credits this board's gate; with this board the request's "/STOP ... stops in hardware" no longer holds at all (IN3 is read by firmware); and an answer, from the board's side, to the audit's open decision CTL-02 ("what must carry the stop (K3 to the card, the gate)"): neither can |
| S6, the gate's level | **PR 561**, rows CTL-03 (`inconsistent`) and CTL-04: the figures are from IPG's 24-pin guide, "the 2015 EOS unit's connector and a YLR-SM sheet not read"; "whether this unit has an analog input at all is unknown" | yes | the guide's text searched (no BNC, no 15-pin connector); what 12 V does to a TTL or a 50 Ω input; the rule that holds J3 back |
| S1 and S4 | **PR 620, the every-step video's storyboard (Dec 22)** shows both as gaps on screen: the heartbeat's "USB GPIO adapter" is open, and "Not designed: a PERMIT RESET button on the interlock station" | yes | as above |

Theirs, and new to this review: a **P1 BYPASS test plug** for closed-box commissioning before the gas system exists
(`06d` rule 12, question LSO-L4; now in [item 4](4-safety-split.md) and [item 6](6-people.md)), and a **lockout
row for any work on the board**, which changes what a board swap costs (`06f-lockout-tagout.md` section 4; item 6
section 5.1).

Not in PR 505 or PR 508, in the passages I read (the board's passages of P-01, P-06a to P-06f, the questions and
README section 4; PR 508's README sections 5 and 6), nor in the helper's survey of PR 561, PR 562, PR 564 and
PR 620: S2's default mask, S3, S5, S9, S12, S13 and the gate half of S7.

**From the base branch and PR 562 (added 12:09 UTC).** The second helper's survey also covered PR 294's branch
(issue 550's study in `control/custom-control/`, `budget-35k/`, `shop/`, `day0/`) and PR 562. I had read
`budget-35k/` and `day0/` myself, but not the Dec 19 shop review or PR 562. Each line below I then read myself on
the branch named.

| My finding | What was already there | Where | What this review still adds |
|---|---|---|---|
| S1 | The beat's source was planned and priced on Dec 17 as addition A14 of issue 550's study: "a Pi output through a USB GPIO adapter", $5 to $20 (its estimate), due "before first light" on this path. The same README lists A14 a second time under "After first coupons". No budget, shop or wiring row followed. PR 649's bring-up kit has a bench source: a second Pico running `host_beat.py` | `control/custom-control/README.md` lines 264, 282 and 287 and `additions.csv` line 15 (PR 294's branch); `bring-up/pico/host_beat.py` (PR 649) | The bench source runs by itself, so it must never become the machine's source (S1 below; F17) |
| S4 | The same study's permit board: "A front-panel button resets it, and only once every permit is true again" | `control/custom-control/gate-permit-board.md` lines 20-21 | as in the first table |
| S8 | **PR 562 (issue 544) found it and wrote the fix on Dec 17-18:** `Gas.pct_fitted` and `--no-pct` in its copy of `ftctl`, because "FT-1 as bought could not have started a build" | `build-modules/README.md` lines 505-508 on `claude/build-modules-20261217` | That its copy has the RTC drivers and not this board's (`hw/xy2.py` is only on PR 556), so the fix is on a third copy of the supervisor: S13's problem again |
| Item 1's "nothing at the other end", and the purchases in item 7 | **The Dec 19 shop review** found the board's three mating plugs "missing from every list", and the lead to the laser, the laser's M12 mates and a USB to RS-232 set as well. It put them on the Jan 4 change list, the lead and the mates to be added once the laser's rear panel is photographed. It added a reverse diode across each ±15 V supply, and left the earth bond of the ±15 V midpoint for PR 506 to decide | `shop/rubber-duck-dec18.md` section 8; `shop/jan4-changes/power.csv`; `shop/out/questions-dec19.md`, question 6 | The beat's source and the RESET button, which are on neither list; the level of the MODULATION input, which question 6 does not ask the maker (S6); the supplies' ripple (S9) |
| B1 and PR 508's lists | The same review's table of what must be true before firing above low power: "`dump_circle_layer` chains about 32 loops into one gate of about 1 s" against PR 505's 50 ms rule, and two power ladders on different PRs | `shop/rubber-duck-dec18.md` section 6, rows 10 and 11 | That this controller refuses the lists (run), and what one loop takes |
| The schedule (new to this review) | "Only A30 can drive the head: no RTC4 or PC was bought." The head's return window closes Jan 21-25, the laser's Jan 27-30, and the board's bench gate is Jan 12. The order of five boards placed Dec 18 was "cancelled and refunded Dec 21", with "about 7-10 working days after the new order" | `shop/rubber-duck-dec18.md` section 8; `budget-35k/README.md`, row A30 (Dec 23) | What it means for the reorder decision ([item 7](7-changes.md), section 8) |

## The findings

S1 to S3, S5 and S7 to S13 need no change to the board. S4 and S6 can be closed without one, but each has a small
board option that is the cleaner fix if the board is reordered. S1 to S4, S6 and S7 have to be closed before the
laser is fired through the board. Findings B1 to B4 are in [item 3](3-beam-stopped.md), and the smaller ones on
the software are in [item 5](5-software.md) section 4. Each finding below is as it was written when found; the
line in italics under its heading says where it stands now.

### S1. The host heartbeat that the gate needs has no source (must-fix; wiring, parts and host software)

*State at 12:55 UTC: the program is written on PR 556 (`a12107f5`) and tried here (`checks/host_beat_chain.py`). The Pico, its wire and its return, and a start-up command that uses it are still open.*

- **Where:** J4 pin 4 (IN4), from cabinet terminal X4:30 by wire 851.
- **What goes wrong:** permit P2 needs a signal of 20 Hz or more on IN4 (`design/spec.md` §3a). Wire 851 starts at
  "(USB GPIO adapter, issue 549)" and is marked open. No parts list holds an adapter. No program toggles a pin: the
  host driver's "heartbeat" thread sends USB STATUS packets, which feed the firmware's own host timeout, not IN4.
  The Pi's header has no pin left ("GPIO 6, the last free pin"). With no beat, P2 stays false, the permit latch
  cannot set, and `GATE_FINAL` stays low for good. That is the safe direction, but the machine cannot mark.
- **What was known:** the wiring plan marks the adapter "open" itself, the Dec 23 machine-fit review noted that
  "the heartbeat adapter isn't on any order", and the procedures thread said on Dec 18 that "neither `ftctl` nor
  PR 556 sends it yet" (PR 505, `06d-alignment.md` rule 12). I read that last one at 11:30 UTC and had written
  "no program toggles a pin either" as mine (corrected 11:39 UTC). What I add: a week later none of the three
  branches has moved, the Pi has no pin for it, and the beat has to stop when the supervisor's loop does (the
  fix below).
- **What was planned, and a bench source that must stay on the bench (added 12:09 UTC).** Issue 550's study
  planned the source on Dec 17: addition A14, "a Pi output through a USB GPIO adapter", $5 to $20 (its estimate),
  due before first light on this path (`control/custom-control/README.md` line 264, PR 294's branch). It never
  became a row in the budget, the shop lists or the wiring. On the bench there is a source: PR 649's bring-up kit
  uses a second Pico running `host_beat.py`, which sends 20 Hz for as long as it has power. That is right for
  proving the circuit. In the machine it would make P2 true with no control program running at all, and my own
  purchase row said "a spare Pico would do" without saying so. The machine's beat has to be made edge by edge by
  the control program (F3). F17 has the program check for it: at `connect()`, before the program's first beat,
  the board must report the host beat absent.
- **How I checked (verified):** PR 506's `wiring/make_wiring.py` line 459 and `wiring/out/wire-list.csv` row 851-1;
  a search for the adapter in `budget-35k/`, `bom-full/`, `parts.csv`, `control/xy2-100/bom.csv` and
  `wiring/out/bom-rows.csv` on the four branches (no hit); PR 556's `ftctl/hw/xy2.py` lines 932-946 (`_beat` calls
  `self.status()`) and `ftctl/hw/pinode.py` line 31.
- **How sure:** high.
- **Smallest fix:** choose the adapter (a spare Pico on USB would do; the bring-up kit already drives IN4 from
  one), add it to the parts list and to wire 851, and drive it from a small thread that toggles the pin at 20 Hz
  only while a counter that the supervisor's loop bumps has moved within a time you choose, say 2 s. Goes to PR 556
  (host driver), PR 506 (wire 851) and `budget-35k`.
- **Correction (10:03 UTC):** this fix first read "have the supervisor's own loop toggle it". That is wrong: the
  loop uploads each layer over USB between layers, the beat would stop there, the latch would clear, and the build
  would end. A free-running thread or a hardware PWM is wrong the other way: it keeps beating when the program
  hangs, which is the case P2 is there for (model: 60 s of marking against 333 ms). See
  [item 5](5-software.md) section 4, point 2.

### S2. The firmware's scan-head check is off until someone sets a mask (must-fix; firmware)

*State at 14:07 UTC: fixed on PR 556 (`c201c71d`) and re-run here. The mask and the 2003 head's status framing are still bench work. With the check always on, one bad frame ends a build: F23, whose count of failed frames is in since `578a8650` and whose filter is open.*

- **Where:** `head_ok()`, `control/xy2-100/firmware/core/xy2_core.c` line 741, and its Python twin,
  `ftctl/hw/xy2.py` line 1258 (PR 556).
- **What goes wrong:** the STATUS line idles high on the board: R21 and R22 bias the receiver U38 to a 1 with the
  cable unplugged, and U32's output defaults high with the head side unpowered (`kicad/design.py` lines 229-249).
  So a missing or unpowered head returns a status word of all ones. `PROTOCOL.md` (line 97) says a word of all
  ones or all zeros is never "head OK". The code is `m == 0 || ((raw & m) == m && raw != 0 && raw != 0xFFFFF)`:
  with a mask of 0 it returns true without looking. The mask is 0 by default in the limits block
  (`status_mask_min`) and in the driver's CONFIG (`status_mask`). Until the bench sets one, the firmware arms and
  marks with no head.
- **What still protects:** the supervisor reads the status itself and treats a stuck word as "nothing OK"
  (`xy2.py` line 1100), before arming and every 0.2 s while scanning (`supervisor.py` lines 328-332 and 561-563).
  So a head that fails during a layer is marked onto for up to about 0.2 s plus the host's reaction.
- **Second check, on the firmware's own C code:** PR 556 builds its firmware core for the host. With that build
  and the branch's driver (`checks/c_core.py`, result in `checks/c_core.json`): a status word of all ones from
  the start and the mask at 0, ARM and EXECUTE are accepted, the "head OK" flag is set, and the layer runs to its
  end, 83,971 of its 86,926 frames with the gate on. With the mask at 0xC0 the same ARM is refused (`NAK HEAD`).
  A head that dies 20 ms into a layer: with the mask at 0 the firmware raises no fault and keeps the gate on for
  the rest of the layer; with 0xC0 it stops within one poll. With the whole supervisor on top, the gate stayed on
  for 0 to 150 ms after the head died in eight simulated cases 50 ms apart; the bound from the code's two periods
  is the 0.2 s check plus the stop itself.
- **How sure:** high for the code (verified, then run). Where limp or saturated mirrors point, and what 0.2 s at
  power does there, is unknown.
- **Smallest fix:** in `head_ok()`, return false for all ones and all zeros whatever the mask is. That needs no
  knowledge of the bit order, and it makes the code match `PROTOCOL.md`. Better, also require the word's fixed
  bits: SCANLAB's RTC manuals show one bit that is always 0, one that is always 1, and the status byte sent twice
  (`evidence/laser_head_public.md`, H1), which catches a stuck line of either polarity. Then set `status_mask_min`
  on the bench. Goes to PR 556.
- **Maker's word on it:** when the head's PowerOK bit drops, "the laser must be turned off immediately"
  (hurrySCAN 10 manual, a sibling of the lab's head; same evidence file, H2).
- **Where a person would catch it (added 11:39 UTC):** PR 505's alignment draft has the same rule as a pass mark
  when the head arrives: "a word of all ones or all zeros is a stuck line, never 'head OK'" (`06d-alignment.md`
  task A2). That covers the first plug-in. It does not cover a head that dies, or a cable that comes off, later
  with the mask still at 0.

### S3. Nothing confirms the laser is in modulation mode before emission is switched on (must-fix; supervisor and arrival checks)

*State at 12:55 UTC: the program's check is on PR 556 (`25e8fee7`) and re-run here. The test at first emission (A2) is still open.*

- **Where:** `configure()` in `ftctl/hw/ipg.py` (line 72) and `ftctl/hw/ylr_ac.py` (line 147); the arming steps in
  `ftctl/supervisor.py` lines 551-565.
- **What goes wrong:** every protection on the board acts through the laser's gate (modulation) input, except the
  0-10 V clamp. `configure()` sends `EEC`, `EMOD`, `DGM`, `DLE`, `ABF` and raises only if the laser answers `BCMD`
  or `ERR`. It never reads the status word back to see that modulation (bit 12) and external control (bit 4) are
  on, and the supervisor checks only the back-reflection bit before `EMON`. The lab's laser is a used unit built
  for another machine maker; `ipg.py`'s header says its port, baud rate and command set are unconfirmed. If
  modulation is not on, the laser ignores the gate: the frame watchdog, the firmware watchdog, the O2 and host
  permits and the dwell limit then switch a signal the laser is not listening to.
- **What still protects:** with analog control working, the firmware sends DAC code 0 outside a list
  (`idle_frame()`, `xy2_core.c` line 536), and the board clamps `AOUT` to 0 V whenever ARM is false. Neither passes
  through the gate. Inside a list the power code is held across jumps and delays, so the laser would stay on
  through them. If analog control did not take effect either, and a set point is stored, the laser emits at `EMON`
  with the beam parked.
- **A limit on that protection:** it assumes 0 V on the analog pin means no light. IPG's guide does not say what
  the laser does below 1 V, and FT-1's I/O list says "below 1 V the laser holds its 10 % minimum" (no source). If
  that is right, the clamp and the firmware's code 0 leave 40 W on with the gate ignored ([item 1](1-interfaces.md),
  J3-3).
- **Second check, by running it** (`checks/laser_mode.py`, result in `checks/laser_mode.json`): on PR 556's
  simulated machine, with a laser whose status word shows modulation off, or modulation and analog control both
  off, the supervisor still switches emission on and completes a two-layer build with no fault and no warning.
  The project's own model of the laser (`YlrAcSim`, scaled to 400 W) then gives, with emission on and the gate
  low: 0 W in modulation mode; 400 W with modulation off and 10 V on the analog input; 200 W with both modes off
  and a stored set point of 50 %. That model puts 0 W below its 10 % floor, where the I/O list says the laser
  holds 10 %: the two documents disagree, and the laser will decide.
- **How sure:** high that the check is missing (verified). How this laser answers is unknown until it is on the
  bench.
- **Smallest fix:** after `configure()`, read the status word and require bit 12 (modulation enabled) and bit 4
  (analog power control enabled), as IPG's guides define them (`evidence/laser_head_public.md`, L4), before
  `EMON`; check the head before `EMON`, not after it ([item 5](5-software.md) section 4, point 1); after `EMON`
  with the gate low, require the laser's power reading to be off before the first list; repeat the mode check in
  the periodic status read. Add two steps at the first emission into the dump (task A7 in PR 505's
  `06d-alignment.md`), both at the 10 % floor first, so that a laser which ignores its gate puts 40 W into the
  dump and not 400 W: emission on, gate low, analog at the floor: no light; and gate high, analog at 0 V: read
  the power. The first can be a list with a power set point and a wait and no mark: the controller accepts it and
  holds the analog output at the set value for the whole wait with the gate low (`checks/commissioning_lists.py`,
  simulated). Goes to the supervisor and to PR 505.
- **Corrected 11:39 UTC:** the first test read "analog at full scale", as an arrival step. PR 505's drafts allow no
  emission on arrival and take first light to 10, 25 and 50 % before full power, so the test belongs at A7 and
  starts at the floor. PR 508's check 6 (the gate pulsed at 1 to 50 kHz, a photodiode in the dump's mouth) would
  also show a laser that ignores its gate, but it comes after A7, and its photodiode is an option that is not
  bought (`commissioning/README.md` section 6).

### S4. No station has the board's RESET button, and the program never asks for the press (must-fix; wiring and supervisor, with one board option)

*State at 13:53 UTC: the prompt is on PR 556 (`4c8bb18a`) and tried here (`checks/reset_prompt.py`). The station's button is still open. Round 4 built the board option as its item 6 and did not keep it (13:37 UTC): a 24 V button that is stuck closed sets the latch again after a dip of the 24 V. The same holds for the optocoupler on J9 below, and [item 7](7-changes.md), section 1, has what that changes.*

- **Where:** the permit latch U56, its button SW2 and header J9 (`design/spec.md` section 3a); `connect()`,
  `startup()` and `arm()` in `ftctl/supervisor.py`; PR 506's wiring plan.
- **What was already found:** the installed review: with the lid on, nobody can reach SW2, and the box has no
  button. The procedures thread, on Dec 18 (PR 505; I read it at 11:30 UTC, after writing this finding as mine,
  and its title then read "Nothing in the machine presses the board's RESET"): the board's J9 button, which it
  names PERMIT RESET, "is on no station" and on no parts list, SW2 is inside a box that its lockout draft opens
  only with the board off, and "nothing fires until the button is wired or the LSO agrees another way" (its
  README section 4 finding 22, `06d-alignment.md` rule 14, `06e` section 7 finding 3, question LSO-L5). Its
  operating draft has the press as a step in every build, after `EMON` (`06a-operating-sop.md` section 4.2
  step 9). A week later PR 506 still has no button.
- **What this review adds:** the program side below (no prompt and no wait, so a late press ends the run), the
  same gap in every resume and take-up (S13), and that J9 is a bare logic node that should not leave the box on
  a wire.
- **What goes wrong:** the latch sets only on a RESET press while every permit holds, and clears when any permit
  drops. `connect()` shuts TRACE_SAMPLE at every program start, and `startup()` opens it again only once the box is
  under 1.5 % O2. So permit P1 is false at the start of every run, and the latch needs a press in every build,
  after the purge and before the first layer, not only "after power-up or a trip". The supervisor has no step for
  it: `arm()` asks for SAFETY RESET and LASER START and nothing else, and nothing waits for the board's PERMIT
  flag before the first layer. The wiring plan has one RESET button, the safety relay's (wires 311 and 312);
  nothing goes to J9. As planned, or with a button fitted and pressed a moment late, the first layer's ARM is
  refused (`NAK PERMIT`) after the purge, the heat-up and the homing, and the run ends with `INTERNAL_ERROR`.
- **How I checked:** verified by reading `supervisor.py` lines 453-461, 471-478 and 541-566, and
  `wiring/make_wiring.py` lines 353-354 (PR 506; a search for J9 or a second RESET finds nothing). Model:
  `model/out/startup.md` reaches marking in no order without a press, and "board RESET before the first scan
  starts" and "purge done before board RESET" are the two order rules it adds.
- **Second check, on the firmware's C code:** with the permit input false, as it is until someone presses RESET,
  the first `start()` returns `ARM: NAK PERMIT` (`checks/c_core.py`).
- **How sure:** high.
- **Smallest fix (no board change):** an optocoupler and one resistor on J9's header, inside the box (the same
  circuit as IN1 to IN3: 24 V through 4.7 kΩ into the LED, the transistor across J9). Its 24 V side comes from a
  PERMIT RESET button of its own on the station, as PR 505 asks, over a spare core of the status cable, which
  has six. No logic node leaves the box, and no new hole or gland is needed. Then a step in `arm()`, after
  `EMON` where PR 505's operating draft puts the press, that asks for it and waits for the controller's PERMIT
  flag. Goes to PR 506 and PR 556.
- **Corrected 11:39 UTC:** this fix first offered a second contact block on SAFETY RESET as an alternative. I
  withdraw it. PR 505's rule is that PERMIT RESET is pressed "only when you know why the permit is off"
  (`06d-alignment.md` rule 14), and a shared button would set the permit with every safety reset.
- **The step in `arm()` is the part that cannot be left out (added 11:16 UTC).** `arm()` asks for SAFETY RESET only
  when the safety relay is open, so a shared button is not pressed at all when the relay is already closed. And
  when a build is taken up again, the SAFETY RESET press comes before the purge, with the sample valve shut, and
  does nothing to the latch: in `checks/hold_resume.py` that case ends with `ARM: NAK PERMIT`, and with the press
  asked for at the end of `arm()` it completes (S13, simulated). Whether a second press of SAFETY RESET with the
  relay already closed is harmless to the relay I have not checked against its data sheet; a button of its own
  avoids the question.
- **This answers the installed review's question, "Where is RESET pressed?":** at the station. The press comes
  once per build at a moment the program chooses, between two other station presses, so a button on the box wall
  would have the operator walk to the box in the middle of the arming prompts.
- **What the latch does with a stuck button (verified in `design/spec.md` section 3a):** U56 is clocked by RESET's
  edge, so a welded contact or a held button gives one press and never another. It cannot re-arm the gate by
  itself.
  **Corrected 13:53 UTC:** that holds for SW2 and for a plain contact on J9. It does not hold for a button that
  reaches the node through an optocoupler fed from the field 24 V, on the board or off it: a dip of that 24 V
  releases the node and presses it again, after the permits have come back. Round 4's run found this
  (`round4/circuit-checks/README.md`, "Item 6"); I had carried the property over without checking it.
- **Board option for round 4 (should-fix if the board is respun for other reasons; not a reason to respin):** put
  those two parts on the board as a fifth input like IN1 to IN3, and drop J9. The gate review also flagged J9's
  bare node for having no series resistor.
- **Round 4 has taken this up (added 12:00 UTC).** Sterling's 11:22 UTC request for round 4 makes it the last
  item, kept only if the barriers need no change. What the machine needs from that input is in
  [item 7](7-changes.md), section 1: the new terminal as pin 6 beside `0V_F`, SW2 kept, J9 left empty, one
  capacitor so that noise on the station's wire cannot clock the latch, and the name PERMIT RESET.
- **Round 4's result (added 13:53 UTC): built, checked, not kept.** The input passed every board check and moved
  no barrier, and failed on the stuck-button case above. So the station's button goes the off-board way (W2),
  wired so that a stuck contact shows, and the program should say when a permit comes back with no press
  asked for (F24). In [`checks/reset_prompt.py`](checks/reset_prompt.py), case 5, a latch that sets itself in
  the pause lets the build go on with nobody asked (simulated).

### S5. A fault left by the last run ends the next run at its first layer (should-fix; host driver and supervisor)

*State at 12:55 UTC: fixed on PR 556 (`4c8bb18a`) and re-run here.*

- **Where:** `open()` and `start()` in `ftctl/hw/xy2.py` (lines 1029-1092), `finish()` in `ftctl/supervisor.py`
  (lines 863-899), `RESET_FAULT` in `xy2_core.c` (lines 987-990). All PR 556.
- **What goes wrong:** the firmware stays armed between layers and after the last one (`end_list()` leaves
  `armed` set, and the supervisor never sends DISARM). `finish()` then shuts TRACE_SAMPLE to vent the box, P1 drops,
  the latch clears, and the firmware's 1 ms poll latches a PERMIT fault. The same happens after an O2 trip, a
  host-beat drop-out or a dwell-limit trip, and an E-stop latches INTERLOCK. The driver clears faults in one
  place only, `open()`, at the start of the next run, when the valve is shut and the safety relay may not be reset
  yet. The firmware refuses to clear PERMIT while the permit is low and INTERLOCK while SAFETY_OK is low, and the
  driver passes over that refusal ("its cause remains: ARM will say so"). Nothing sends RESET_FAULT again. After the
  purge, the heat-up and the prompts, `start()` raises "controller fault PERMIT: reset_fault() first". So **every
  build after a completed one fails at its first layer**, until the Pico loses both USB and 24 V. After an
  E-stop the first new run is lost the same way, unless SAFETY RESET is pressed before the program is started.
- **How I checked, two ways:** verified by reading the four functions. Then reproduced with PR 556's own
  supervisor, driver and Python copy of the firmware on its simulated machine (`checks/second_build.py`, result in
  `checks/second_build.json`): with the fake controller's permit tied to the sample valve, the first build
  completes and leaves `PERMIT` latched; the second ends with `INTERNAL_ERROR: controller fault PERMIT:
  reset_fault() first` at layer 0. The model shows the same (`model/out/recovery.md`). PR 556's tests never run a
  whole build on the XY2 controller with the permit tied to anything, which is why they pass.
- **Third check, on the firmware's C code** (`checks/c_core.py`): the same two builds with the C core in place of
  the Python copy give the same result, and step by step at the driver: armed after the last layer; fault `PERMIT`
  when the valve shuts; `RESET_FAULT` refused (`NAK PERMIT`) while it is shut; the next run's first layer refused
  with "controller fault PERMIT: reset_fault() first".
- **The same mechanism stops every resume (added 11:16 UTC):** joined to PR 510's hold and take-up, every
  resume and every take-up fails on the fault the controller still holds, even after a hold that a person asked
  for (S13).
- **How sure:** high for the software. It needs the board's latch to behave as its spec says, which is simulated,
  not measured.
- **Smallest fix:** DISARM before `finish()` vents and in `safe_stop()`; send RESET_FAULT in `arm()` after the
  operator's presses, and report a refusal there by name, before `EMON`. Add a test that runs two builds in a row
  with the permit tied to TRACE_SAMPLE. Goes to PR 556.

### S6. The gate's 12 V level comes from a guide that does not describe this laser's connectors, and nothing holds J3 back until the input is measured (must-fix as a rule for the arrival checks; a board option for round 4)

- **Where:** J3 pins 1-2 (`GATE_OUT`, 12 V from U27 through R34, 100 Ω) to the laser's MODULATION INPUT, a BNC;
  J3 pins 3-4 (`AOUT`, 0-10 V) to its ANALOG CONTROL connector, a DA-15.
- **What the machine-fit review found (Dec 23):** 12 V suits the "5 to 24 VDC, 6 mA" modulation input in IPG's
  guide P21-010106, and the BNC's impedance is an open item.
- **Correction (10:29 UTC), what the control plan already has:** `control/README.md` section 5 says the guide
  "gives the functions to look for, not the pins" for this unit, and its arrival table already lists the gate's
  "input impedance" and "the threshold with a 0-5 V square wave from a function generator". My first write-up
  read as if nobody had planned that measurement. What is missing is narrower: the board's spec and the
  machine-fit review treat 12 V as settled; nothing says that J3 stays unplugged until that row of the table is
  filled in; and nothing says which result would call for a change at the board.
- **What the assumptions audit already says (added 11:49 UTC):** PR 561's rows CTL-03 and CTL-04 (Dec 18) mark the
  gate figures as taken from the 24-pin guide with "the 2015 EOS unit's connector and a YLR-SM sheet not read",
  and say "whether this unit has an analog input at all is unknown".
- **What the shop review already asks (added 12:09 UTC):** its question 6 to the laser's maker asks for "the
  pin-outs of ANALOG CONTROL (DA-15), INTERLOCK and RESET (M12) and the RS-232 port", because the board's gate
  and 0-10 V "are wired to these", and its Jan 4 change list holds the lead to the laser until the rear panel is
  photographed (`shop/out/questions-dec19.md`; `shop/jan4-changes/power.csv`, row L7). Neither asks what level
  or load the MODULATION input takes, which is what this finding turns on.
- **What I add:** that guide is not the EOS variant's. It is IPG's generic YLR-series guide (April 2015, Rev. B):
  its interface is a 24-pin Harting connector, and its text has no BNC, no 15-pin connector and no M12. Only the
  reseller's file name says "eos". The lab's laser has a BNC, a DA-15 and M12 interlock and reset connectors, and no
  public document describes any of them. So the 12 V level, the 6 mA load and the 1-10 V scaling all rest on a
  sibling product. If the BNC is a TTL input, 12 V can damage it. If it is terminated in 50 Ω, the gate reaches
  only 4 V, R34 (an 0603) dissipates 0.64 W, and the gate alone asks 80 mA of a laser-side supply rated 83 mA for
  everything: the gate then fails dark, at a time nobody can predict. The safety chain's laser end has the same
  source: PR 506's wiring plan already leaves that end of the interlock cable open until the laser arrives, but
  PR 500's calculation takes the two loops, the 500 ms and the laser's PL d from the generic guide (their ground,
  noted here because the document is the same).
- **How I checked:** the helper read the guide (`evidence/laser_head_public.md`, "Read this first" and L2, L3,
  L8). I then downloaded it myself and searched its text: "EOS" 0 hits, "BNC" 0, "15-pin" 0, "M12" 0, "Harting" 4;
  pin 15, "Modulation +", reads "5 to 24 VDC, 6 mA, 20 µs". The laser's panel connectors are in
  `fast-track/sourcing/2026-12-11-laser-and-used-parts.md` (row 3). U27 is a UCC27517 on `+12V_L`, and PS2 is a 1 W
  B0512S (`design/spec.md` lines 155 and 168).
- **How sure:** high that the source does not cover this unit. What the BNC really is: unknown until measured.
- **Smallest fix (procedure, before J3 is ever plugged into the laser):** with the laser off, measure the BNC from
  center to shell with a meter (resistance both ways, diode test), and the shell to chassis. Then, still with the
  laser's emission off, feed it from a bench supply limited to 10 mA and read the current from 0 to 5 V. About
  6 mA that stays flat from 5 V up is the guide's input, and 12 V is then inside its range. About 50 Ω, or a
  current that keeps rising, is not, and the board must not drive it at 12 V. The level at which light follows the
  gate belongs to first light, in the closed box at low power. Do the same for the analog pin once the DA-15's
  pin-out is known. Record all of it in the laser's arrival sheet. Goes to the arrival checks (PR 294's thread)
  and `installed/CABLES.md`.
- **Correction (10:26 UTC):** this fix first said "find the level at which the laser reports modulation". The
  laser reports its mode, not the pin, so that test needs light and cannot be an unpowered arrival check.
- **Board option for round 4 (later; decide after the measurement):** a solder jumper that feeds U27 from `+5V_L`
  instead of `+12V_L` (the UCC27517 runs from 4.5 V), and R34 in a 1206 footprint so that its value can follow
  the input found. I would not choose values now: 5 V through today's 100 Ω gives 4.4 V into the guide's 6 mA
  input, under its 5 V minimum (my arithmetic), so a blind "5 V option" could be wrong the other way. On the five
  rev A boards the same is a bodge: lift U27's supply pin, or put a divider in the BNC adapter.

### S7. The stop times given to the Laser Safety Officer credit the gate and leave out the laser's own 500 ms (must-fix; documents)

Written up in [item 4](4-safety-split.md). In short: FT-1's numbers sheet for the LSO
(`fast-track/day0/lso-numbers.md`) gives the time before a stationary beam stops as 1 ms by "laser gate (12 µs)
and wiring" and 20 ms by "safety relay into the laser's interlock loop". The first is this board's gate path,
which nobody may count. The second leaves out the laser's own time to remove diode power: PR 500's safety
calculation gives up to 515 ms for the whole path, and 1,015 ms with one loop failed (206 J and 406 J at 400 W,
against the sheet's 8 J). The request that sends the sheet also says the scan card's list "stops in hardware",
which was the RTC4's /STOP input; this board's IN3 is read by firmware only. The Pareto safety study's newer
table already has the 500 ms row. No change to the board. Goes to PR 294 (`day0/lso_numbers.py`,
`day0/README.md` section 1.2) and PR 500's thread.

**Corrected 11:49 UTC: the second half of this was already found.** The assumptions audit (PR 561, Dec 18) marks its
row EHS-10 as a mismatch: "400 W x 0.5 s = 200 J (400 J at 1 s), not 8 J", "The LSO table understates the energy
on the interlock path by 25x". I had not read the audit and wrote the whole finding as mine. What this review adds
is the gate half (the 1 ms row and the "/STOP" sentence, which this board changes) and the date: a week later the
sheet is unchanged, and the request it goes with has not been sent.

### S8. The purchase plan defers the percent-O2 sensor, and the control program cannot run without it (should-fix; purchases and supervisor)

- **Where:** `fast-track/budget-35k/decisions.csv`, row "Exhaust percent-O2 transmitter (G6)": "later", "defer",
  "after first coupons" (PR 294's branch, Dec 19); `ftctl/supervisor.py` `_check()` lines 288-293, `startup()`
  lines 471-475 and `finish()` line 894; `ftctl/hw/pinode.py` lines 37-51 (PR 556; PR 510's copy reads the same).
- **What was known (added 11:39 UTC):** all of it. The procedures thread found this on Dec 18 and read it on both
  supervisors: "no build can purge, and P1 is never made" (PR 505's README section 4, findings 10 and 20;
  question LSO-L4). I read that at 11:30 UTC, after finding it again from the board's side and writing it up as
  mine. What I add is the run below and the date: on Dec 25 the budget row still defers the sensor, and neither
  supervisor has a way to run without it.
- **Corrected 12:09 UTC: a third copy of the supervisor has one.** PR 562 (issue 544, head Dec 18) added
  `Gas.pct_fitted` and `--no-pct` to its copy of `ftctl`, for this reason: "`ftctl` needed it in four places …
  So FT-1 as bought could not have started a build" (`build-modules/README.md` lines 505-508). I had not read
  PR 562; the second helper's survey found it and I checked it on the branch. That copy has the RTC4 and RTC5
  drivers and no `hw/xy2.py`, and the flag is on none of PR 556, PR 510, PR 505 or the base branch
  (`git grep pct_fitted`, 0 hits on each). So the fix for S8 is written; what is missing is one supervisor that
  has it together with this board's driver (S13). With that path the sample valve opens 103 s into the purge, so
  IN2 is true early and P1 then rests on the analyzer's relay alone while the cell is over its range. What that
  relay does over range is one more thing for the analyzer's arrival sheet (A5).
- **Why it is this board's business:** IN2 senses the coil of the trace analyzer's sample valve, and permit P1
  needs it. The supervisor opens that valve only once the percent sensor reads under 1.5 % O2, so the cell never
  sits in air.
- **What goes wrong:** the budget row gives what is lost as "no percent-range O2 reading on the exhaust; the lid
  opens after a timed air purge". But with the transmitter unfitted its 4-20 mA loop reads open, and the
  supervisor ends every run at its first check with `O2_HIGH: o2_pct signal lost`. With that check taken out, the
  purge never opens the sample valve, IN2 never goes high, the board's latch can never set, and the purge times
  out. The supervisor has no timed purge and no timed vent (`finish()` waits up to 3 h for 19.5 % on the same
  sensor). The likely answer on the day is to force the valve open, which puts the trace cell in air and takes
  the meaning out of half of P1.
- **How I checked, two ways:** verified by reading the row and the three functions. Then ran PR 556's supervisor
  on its simulated machine with that loop open from the start (`checks/no_pct_sensor.py`, result in
  `checks/no_pct_sensor.json`): fault `O2_HIGH`, "o2_pct signal lost (4-20 mA loop below 3.6 mA)", at 0.0 s; and
  with the lost-signal check bypassed for that channel, `O2_TIMEOUT` with the sample valve never opened.
- **How sure:** high for the software. Whether the purchase decision still stands is for PR 294.
- **Smallest fix:** buy the transmitter with the first order (the control README prices it at about $600,
  document). The other way is a supervisor mode with a timed purge before the valve opens and a timed vent,
  which trusts a timer to keep the cell out of air. Goes to PR 294 (`budget-35k/decisions.csv`) and PR 556.

### S9 and S10 (should-fix; a purchase and a decision)

Written up in [item 1](1-interfaces.md) section 4. S9: the head's planned ±15 V supplies (not ordered yet) have a
rated ripple of 120 mV peak to peak, against the 10 mV that SCANLAB's manual for a sibling head allows. S10: the
supervisor's code runs on a Windows PC, the budget says there is no PC and the Pi is the host, and nothing moves
it (corrected 11:24 UTC: that was wrong. PR 510 decides it, in its `recovery.md` and its README section 15:
`ftctl` runs on the Pi 5 beside the I/O node. What is left: PR 510 is not merged, the wiring plan and the code's
defaults have not followed, and nobody has counted six USB serial devices onto the Pi's four ports); the board's USB lead, the heartbeat adapter (S1) and the laser's serial adapter all wait on that.

### S11. A layer that the controller aborts is logged as finished, and if it is the last layer the build is reported complete (should-fix; supervisor)

*State at 12:55 UTC: fixed on PR 556 (`8ea3d223`) and re-run here.*

- **Where:** `build()` and `wait_until()` in `ftctl/supervisor.py` (lines 366-379 and 328-334, PR 556).
- **What goes wrong:** when the board's latch clears mid-layer (O2, the host beat, the dwell limit), the firmware
  aborts the list and is at once "not busy". The supervisor waits for "not busy", tested every 0.05 s, and reads
  the controller's fault only every 0.2 s, so the wait usually ends first, as a normal end of the layer. The layer
  is logged complete. The fault surfaces at the next layer's start as `INTERNAL_ERROR`, one layer late and under
  the wrong name. If the aborted layer is the last one, nothing surfaces: the build is reported complete with a
  layer that was cut short. For test bars that is a bad specimen with a clean record.
- **How I checked, two ways:** first by reading ([item 5](5-software.md) section 4, point 8). Then by running PR 556's
  supervisor and driver on the firmware's C core, dropping the permit at eight moments 50 ms apart in a layer
  (`checks/c_core.py`): the aborted layer was logged complete in 7 of 8 cases; with the drop in the last layer,
  the build was reported "complete" in 7 of 8. In the eighth the 0.2 s check came first and raised
  `RTC_ERROR: RTC5 get_last_error = 8`. The controller's own report of that list says end code 3 after 1,981 of
  86,926 frames, so the information is there to be read (simulated machine; no hardware).
- **The cause is already on the wire (added 11:21 UTC):** the controller's status and end-of-list report carry
  `permit_drop`, which says what was missing when the latch opened: O2, the sample valve, the host beat, or the
  latch itself with both permits true (the dwell limit, or RESET not pressed). The driver decodes it and the
  supervisor never reads it (0 uses in `supervisor.py`). The one abort in eight that it did catch was reported
  as "RTC5 get_last_error = 8".
- **With PR 510's hold it reaches the part (added 11:16 UTC):** the cut layer is logged complete, the hold lands on
  the next layer, that one is redone, and the build ends "complete". In `checks/hold_resume.py` the cut layer ran
  29,963 of 108,749 frames and was never marked again (simulated).
- **What the procedures already lean on (added 11:39 UTC):** PR 505's drafts have the operator find "which permit"
  in the board's report before pressing PERMIT RESET, and mark it as a gap that "`ftctl` doesn't show the
  board's permits yet" (`06d-alignment.md` rules 12 and 14; `06a-operating-sop.md` step 9). F6 closes that gap.
- **How sure:** high.
- **Smallest fix:** after each layer's wait, read the controller's fault and its end-of-list report, and raise the
  real cause; log the report's end code and frame count with the layer. Goes to PR 556 (F6 in
  [item 7](7-changes.md)).

### S12. The committed scan programs end a build on this path after a few layers, and the refusal comes after the purge and heat-up (should-fix; supervisor and scan programs)

*State at 12:55 UTC: the check before the purge is on PR 556 (`58ea02d1`) and re-run here. The programs themselves still break the controller's rules (F13).*

Found 10:49 UTC, while checking B1 a second way.

- **Where:** `check_recipe()` and `build()` in `ftctl/supervisor.py` (the `load_layer` call), `Xy2Scan.load_layer()`
  in `ftctl/hw/xy2.py`, `inward_program()` in `ftctl/backref.py` (PR 556); the programs in `process/out/`, made by
  `process/scan_program.py`.
- **What is already known, and whose it is:** the firmware refuses a list with a still or slow lit run
  (`RUN_SLOW`, `MARK_SHORT`), which is right. PR 556's README (section 5) says the first-coupon program fails
  this at 216 of its 500 layers and "needs fixing before first light on this path".
- **What this adds:**
  1. The supervisor turns each program's hatch toward the lens axis before it hands a layer to the card. Counted
     that way, 298 of the 500 layers are refused, not 216.
  2. The T3 program fails too, and PR 556's README does not count it: 84 of 366 layers as committed, 242 of 366
     as the supervisor hands them over.
  3. The supervisor's whole-recipe check, the one that runs before the purge, does not apply the controller's
     rules. So the refusal arrives layer by layer. A build purges, heats, marks 3 layers on the Ø40 bed (1 on
     the T3) and ends with `INTERNAL_ERROR: unexpected: Xy2Error("the layer breaks the controller's limits:
     RUN_SLOW at record 8 (MARK_ABS)")`. A stopped build cannot be carried on ([item 2](2-sequences.md)
     section 4), so the plate, the powder bed and the argon are spent. A later program that breaks a rule only
     on a late layer would do the same after hours of building.
- **Does it fail safe?** Yes. The laser never fires on a refused layer.
- **How I checked:** [`checks/refused_layers.py`](checks/refused_layers.py), simulated, no hardware. PR 556's own
  host check over every layer of both programs: for the file as committed it gives 216, PR 556's own number,
  which is the check on my loop. The first three refused layers of each program, handed to the firmware's C core
  past the host's check: each refused, `NAK LIMIT`, rule `RUN_SLOW`, at the same record. Then PR 556's supervisor
  on the C core over layers 0 to the first refused one, which gives the stop quoted above.
- **How sure:** high for the counts and for where the build stops. I did not trace why the turning adds refused
  layers; `inward_program()` logs that it reverses or splits vectors, and split vectors are shorter.
- **Smallest fix:** in `check_recipe()`, when the scan card has a `check()`, build every layer's records and
  run it before the purge, and name the layer, rule and record as a recipe fault. Then fix the programs: the
  hatch generator's zero-length and 20 µm marks (issue 550 found them) and whatever the turning adds. F12 and F13
  in [item 7](7-changes.md).

### S13. Hold, resume and the take-up of an ended build exist on PR 510, have never been joined to this board's driver, and joined as they stand none of them works (should-fix; supervisor and driver)

*State at 13:16 UTC: tested on PR 556 (`9ebcd61a`) on a join of the two branches made in a temporary folder; I ran
it here and all eleven cases resume or are taken up ([note 10](#findings-fixed-on-pr-556-today-re-run-from-the-reviews-side)). The merge itself is still PR 510's.
`checks/hold_resume.py` is my own cruder join and gives what it gave before.*

Found 11:16 UTC. It also corrects two things I wrote: item 2 said there was no pause to walk, and item 6 said a
build could not be carried on after a program restart. Both hold for PR 556's supervisor only.

- **Where:** PR 510's `ftctl/supervisor.py` (`_hold()`, `_resume()`, `arm()`, `run(resume_layer=)`) and
  `ftctl/__main__.py` (`resume`); PR 556's `ftctl/hw/xy2.py` (`start()`, `open()`, `stop()`). PR 510's tree has no
  XY2-100 driver, and PR 556's supervisor has no hold.
- **What goes wrong when the two are joined:**
  1. **Every resume and every take-up fails at its first layer.** The firmware latches a fault whenever a permit
     or the safety input drops while it is armed, and the hold's own `scan.stop()` latches one too. Nothing in the
     supervisor clears it. `start()` then raises "controller fault INTERLOCK (or PERMIT, or STOPPED):
     reset_fault() first". With the hold on, that is taken as a second hold on the same layer, the resume fails
     again, and the build ends.
  2. **The board's RESET is needed again after any hold in which the latch cleared, and nothing asks for it**
     (S4). In a take-up the one SAFETY RESET press comes before the purge, when the sample valve is shut.
  3. **An O2 rise in the pause between layers is waited out by the supervisor but latched by the board.** The
     next layer then fails as `INTERNAL_ERROR`, and the log names the wrong cause.
  4. **A layer the board cuts short is logged complete (S11), so the hold lands on the next layer.** That one is
     redone, and the build ends "complete" with the cut layer never redone.
- **How I checked:** [`checks/hold_resume.py`](checks/hold_resume.py), simulated, no hardware: PR 510's `ftctl`
  with PR 556's driver dropped in, the firmware's C core as the controller, and the board's latch modeled as
  logic (set by a RESET press while the valve is open and the analyzer's relay closed; cleared when either
  drops). Seven cases, each with the board's RESET modeled three ways; the table is in
  [item 2](2-sequences.md) section 4. With the board's RESET on the SAFETY RESET button and no software
  change: 0 of 7 resume. With RESET asked for at the end of `arm()` (F4): only the take-up on a spare board. With `RESET_FAULT` there as well (F5): 7 of 7, one of them
  with a layer that ran 29,963 of 108,749 frames and was logged complete (point 4).
- **How sure:** medium to high. The join is mine, and a real merge may differ. The latch is my reading of
  `design/spec.md` section 3a, and the relay's trip point is taken as the supervisor's 1,500 ppm.
- **Does it fail safe?** Yes. Every failure is a refused layer.
- **What it changes for a spare board:** on PR 510's supervisor a spare can go in mid-build, as a take-up, once F4
  is in ([item 6](6-people.md) section 5.1).
- **Smallest fix:** F4, F5 and F6 in [item 7](7-changes.md), which S4, S5 and S11 already ask for, and one test
  where the two branches are merged: a hold, a resume and a take-up with the permit behind a latch (F14).
