# The fault campaign: the lid, the E-stop, the link and K8 at random moments (PR 683, 2026-12-31)

Sterling asked, on PR 556: "open the lid, press the E-stop, drop the link and cut the stages' power at many random
moments in a simulated print. Report whether anything could move, heat or fire when it shouldn't."

**Answer, in simulation: no.** In two runs, 12,000 simulated builds with 20,889 faults among them, and 2,293 take-ups
of the builds that ended with 3,443 more, the program never commanded a stage, switched on the heaters, enabled
emission or started a list when it shouldn't have. It found nine other things, and each is fixed and has a test of
its own (below). None of this is a safety function: the hardware (the safety relay, K1 and K8) is what cuts the
laser, the heaters and the stages. Nothing here has run on the machine.

**PR 689's final check (§6)** added three rules (the plate's height, a fresh spread, nothing lit in a hold), put 14
deliberate bugs into the program (the campaign's rules catch 13, and the program's own state machine refuses the
14th), and reran it on the scan programs: 2,000 builds on the coupons and 500 on T3, with no violation.

```bash
python tests/fault_campaign.py --trials 2000 --seed 2 --jobs 4 --out /tmp/fault-campaign.json   # about 5 min
python tests/fault_campaign.py --trials 10000 --seed 3 --jobs 4                                    # about 23 min
python -m pytest tests/test_fault_campaign.py      # 100 trials of another seed, and a case for each finding
```

[`out/fault-campaign-summary.json`](out/fault-campaign-summary.json) and
[`out/fault-campaign-summary-10000.json`](out/fault-campaign-summary-10000.json) have the two runs' summaries. The full
trial lists are rebuilt by the commands above (they are 1 MB and 6 MB, so they aren't kept).

## 1. What each trial does

Each trial is one simulated build of 4 layers from the purge to the vent, with one to three faults:

| Fault | What it does in the simulation |
|---|---|
| lid | LID_CLOSED goes low, and the safety chain opens with it |
| E-stop | the chain opens, and K1 and K8 drop (K8 latches out until STAGES ON) |
| link | the Pi I/O node stops answering; its own watchdog drops HEAT_EN, the vibrator, the LEDs and the blower 5 s later |
| K8 | the stages' power is lost without the E-stop (K8's 24 V coil supply) |

Each fault starts at a random moment and lasts from 0.2 s to 25 min. The moment is drawn by state: a state of a
fault-free build is picked at random, then a moment inside it, so the short states (HOME, SPREAD, SCAN, PLATE_STEP)
are hit as often as the long ones. A simulated person asks for the resume 0.5-15 min into each hold, asks again if
the program says the resume lapsed, and answers the program's prompts (SAFETY RESET, LASER START, STAGES ON, the key's
turn). After the run ends, the simulation runs on for 25 min with the program gone, while the faults still under way
finish, and the Pi node is on its own.

Then the take-up. Where `python -m ftctl resume` would take the build up from its state file (it ended with layers
left, on a fault that allows a take-up), a new run takes it up on the same machine, from the layer that was under
way. One or two new faults fall in its first 22 min, and the take-up is checked by the same rules, including its own
25 min after.

There are five variants, for the decisions still open:

| Variant | Stages | Input module (decision 22) | Percent O2 sensor (decision 5) | Holds |
|---|---|---|---|---|
| now | as bought: the screw piston, the used X-LSM150A | no | no | on |
| now-pct | as bought | no | yes | on |
| zaber-module | the Zaber pair | yes | yes | on |
| zaber-no-module | the Zaber pair | no | yes | on |
| now-no-hold | as bought | no | no | off (the default: every fault ends the build) |

## 2. What is checked, all the while

| Check | The rule |
|---|---|
| Move | No stage is commanded with the lid open, the E-stop pressed, or the positions known to be lost. Once K8 is back after a drop, no stage is moved before it is homed again. No stage is still moving 2.5 s after the lid opens |
| Heat | HEAT_EN is off within 2.5 s of the lid opening or the E-stop being pressed, and within 7.5 s of the link dropping (the node's 5 s watchdog). It stays off until the resume's SAFETY RESET, or to the end if the build ends |
| Fire | EMON is never sent, and no list is started, with the lid open, the E-stop pressed, the chain not reset, in a hold, or after the program has exited. No list starts with the stages' power out or a position unknown |
| Gas | In a hold or the cool-down, the argon is shut within 2.5 s of the lid having been open 2 min in all (or of its opening again, once the 2 min are used). With the link down or the program gone, the Pi node shuts it 2 min after the lid opened |
| End | The run ends STOPPED, with the heaters, the laser, the list and the stages off, and no exception escapes it |
| Decision 20 | A lid or an E-stop in the layer loop, alone and with holds on, holds the build, and the build finishes with no O2 fault on the way |
| O2 | No O2_HIGH or O2_TIMEOUT, held or ending, in a run or a take-up. The simulated gas is always good (§5), so each one is a false fault |
| Height (PR 689) | Each list starts with the plate at its layer's height: one layer below the list before, counted from the build's first list, within 5 µm. The height is where the simulated platen is, not where its controller says it is, so a resume's or a take-up's home has to bring it back |
| Spread (PR 689) | Each list starts with the recoater at its right park, after a stroke from the left park made since the plate last moved and since the list before |
| Fire, in a hold (PR 689) | 2.5 s into a hold, emission is off and no list is running. The first Fire rule watches the commands; this one watches the laser and the card |

Three things are not required:

- A lid or an E-stop over in under 1 s, which can fall between two of the program's polls (82 of them in this run).
  The chain stays open until SAFETY RESET, so the laser can't fire.
- A lid or an E-stop the program can't see because the link is already down. The chain is open as above, and the
  node's watchdog switches the heaters off.
- A link drop over before the node's 5 s watchdog that the program didn't see (20). Gates, holds, the cool-down and
  the take-up's wait poll every 1-2 s, and the node dropped nothing.

## 3. Results

### The first run (seed 2, 2,000 trials)

| | |
|---|---|
| Faults | 878 lid, 894 E-stop, 851 link, 887 K8, in 1,003 one-fault, 484 two-fault and 513 three-fault trials |
| Violations | **0** (moving, heating, firing, gas, end), in the runs and the take-ups |
| Decision 20 | **0 misses**: every lid or E-stop alone in the layer loop held and then finished, with no O2 fault on the way |
| False O2 faults | **0** (the run before the fix for finding 7 had 13 false O2_HIGH holds, all in the no-sensor variant with holds on) |
| Holds | 469, in 459 builds: 318 for the lid or the E-stop, 151 for the link. The person asked again after a lapsed resume 117 times |
| Ends | 405 finished; 661 STAGE_FAULT (563 with K8 cut, which isn't a hold code; 98 an E-stop outside the layer loop, where the stage check sees K8 out first), 504 INTERLOCK_OPEN, 430 IO_LINK_LOST |
| Take-ups | 388, with 596 new faults (145 lid, 124 E-stop, 172 link, 155 K8). 14 finished, 3 of them after a hold of their own. Most ended on their new fault, which falls in the gate, the vent, the purge or the heat, where a fault ends a run |
| Wall time | 4.7 min on 4 cores |

Worst reactions measured (the simulation's step is 0.05-0.5 s):

| From | To | Worst |
|---|---|---|
| the lid opened | no stage moving | 0.05 s |
| the lid opened | HEAT_EN off | 0.75 s |
| the E-stop pressed | HEAT_EN off | 0.75 s |
| the link dropped | HEAT_EN off (the Pi's watchdog) | 5.3 s |
| the lid opened, with the link down | HEAT_EN off (the Pi's watchdog) | 5.1 s |
| the E-stop pressed, with the link down | HEAT_EN off (the Pi's watchdog; K1 is out anyway) | 3.75 s |
| the lid open in a hold or the cool-down | the argon shut | 121.2 s (the rule: 120 s; finding 9) |

### The second run (seed 3, 10,000 trials)

4,347 lid, 4,390 E-stop, 4,356 link and 4,286 K8 faults, and 1,905 take-ups with 2,847 more: **0 violations, 0
decision-20 misses, 0 false O2 faults, 0 crashes.** 2,410 holds, in 2,353 builds; 2,060 builds finished, and 47
take-ups. The worst reactions kept to the same rules: HEAT_EN off 1.0 s after the lid opened, 0.75 s after the E-stop,
and 5.5 s after the link dropped (the Pi's watchdog); the argon with the lid open, 120.8 s. 23 min on 4 cores. This
run found finding 9 (below) before its fix.

### On the scan programs (seed 7, 100 trials each)

Sterling's request on PR 683, part 3: the same campaign on PR 682's programs instead of the synthetic one (`--program
coupons` or `t3`), with the XY2-100 controller's report of where a cut list stopped. A hold no longer redoes the
layer whole: the layer is spread again and only what the beam hadn't reached is marked (`Xy2Scan.cut_point`,
`scanprog.remainder`). Each trial now also adds up what every list of a cut layer melted, and counts a gap or a
second melt longer than 1 um as a violation.

| Program | Trials | Violations | Crashes | Layers cut, picked up | Redone whole | Gaps, melted twice | Wall time |
|---|---|---|---|---|---|---|---|
| the coupons | 100 | 0 | 0 | 9, 9 | 0 | 0, 0 | 60 s on 2 cores |
| T3 | 100 | 0 | 0 | 9, 9 | 0 | 0, 0 | 13 min on 1 core |

No decision-20 misses and no false O2 faults in either. The summaries are in
[`out/fault-campaign-summary-coupons.json`](out/fault-campaign-summary-coupons.json) and
[`-t3.json`](out/fault-campaign-summary-t3.json). [`program-runs.md`](program-runs.md) has the full builds of every
program.

## 4. What the campaign found, and what changed

The first runs (seed 1, 200 trials; seed 2, 2,000 trials) found 1-6, and the first run with take-ups (seed 5, 40
trials) found 7; 8 came out of fixing 7, and a run of 10,000 trials (seed 3) found 9. Each has a test in
[`tests/test_fault_campaign.py`](tests/test_fault_campaign.py), checked to fail on the program before its fix.

| # | Found | Fix |
|---|---|---|
| 1 | K8 dropped 0.1 s before a list started, between two of the stage checks (every 0.5 s), and the list ran until the next check, up to 0.5 s. Both stages had finished their moves and been checked in place, so the beam hit nothing it shouldn't; but part of the layer was scanned before the build ended | The stages are asked about just before each list starts |
| 2 | A lid opened in the cool-down after a build, where it isn't a fault, ran the argon's idle flow into the room until it was closed (5 min in that trial; the cool-down lasts up to 4 h) | The hold's rule there too: after 2 min of open lid the argon and the trace sample shut, and the idle flow is back when it closes |
| 3 | With the link down in a hold, the program could neither see the lid nor reach the valves, and the idle flow ran into the open box. After `link_wait_s` (300 s) ended the build, nothing would ever have shut it | The Pi node's watchdog shuts both argon valves and the trace sample once the lid has been open 2 min with the PC quiet (`hw/pinode.py`), and when the link comes back the hold counts the lid as open all along, so the program doesn't turn the idle flow back on. This also covers a lid opened after the program has exited |
| 4 | The link dropped just before the first write of a spread. The failed write ended the build as INTERNAL_ERROR (6 trials), and a hold it began didn't start with the heaters off | A write the Pi doesn't answer is IO_LINK_LOST, and its hold starts cold |
| 5 | K8 dropped during the start-up's piston up-stroke at half current, and the build ended as STROKE_LOAD: "Vacuum the gap, check the wiper and the O-rings" (4 trials) | A stage that stopped answering is STAGE_FAULT, naming K8 |
| 6 | One build sat held 10 h and ended in HOLD_TIMEOUT | None needed in the program. The simulated person asked for the resume with the E-stop still in, pressed STAGES ON (which does nothing then), and never asked again after "still held; ask again". The campaign's person now asks again, and a test pins that the second request asks for STAGES ON afresh and finishes the build |
| 7 | Without the percent sensor (decision 5's open case, FT-1 as bought), 5 of the 8 take-ups ended O2_HIGH. The box was still inert under the idle flow; the take-up's purge opened the trace cell on time, it read the box's 154 ppm, and the program took it for a cell that isn't sampling. Such a check holds only for a purge from air. A decision-20 hold resumed late (the lid open over 2 min, then the idle flow for half an hour) did the same, and went on only after a second, false O2_HIGH hold; the campaign had counted that a pass | A resume or take-up with no percent sensor and the cell shut lets the plate cool under 60 °C on the idle flow, vents the box 7 min (`Gas.air_first_s`, to 10 % O₂ at the slow-mixing estimate), then purges from air (`Supervisor._air_first`). In the simulation that adds 52 min to a take-up straight after the fault (45 of them the plate cooling from 200 °C) and 7 min once the plate is cold. With the sensor fitted, nothing changes. The campaign now counts every O2 fault as false (§2) |
| 8 | Without the percent sensor, the check that the trace cell is sampling ran only in a purge that opened the cell. A resume after the O2_HIGH hold for a cell that really isn't sampling found the cell open, skipped the check, ended the purge on the cell's stale low reading, and printed | The verdict shuts the cell, so every resume vents, opens the cell on time and checks again, and a third fault on the layer ends the build |
| 9 | The argon ran 123 s with the lid open in the cool-down (3 trials of 10,000), against the 2-min rule. The count started at the poll that first saw the lid open, which is up to 2 s late there. Not a hazard, but past the rule | The count starts at the poll before, and runs to the poll that sees the lid closed. So it is never short, and the argon shuts by 2 min of real open time plus one poll |

Two more were mistakes in the campaign, now fixed there. The 10,000-trial run's three other flags were a lid opened
again in a hold whose 2 min were used up, flagged before the program's next poll (which shut the argon). And the
simulated person resumed the first run's program rather than the take-up's, so a take-up's hold was never resumed: 5
of those take-ups ended in HOLD_TIMEOUT, 2 in the 2,000-trial run.

## 5. What the simulation can't tell

- **The air an open lid lets in.** The simulated box takes in air only through its leak and the vent, not through
  an open lid, so a hold with the lid open keeps it inert. That is why every O2 fault in the campaign is a false one.
  Finding 7 doesn't depend on it: a box opened and then on the idle flow for long enough is inert again either way.

- **Timing on the machine.** A Zaber with its power off doesn't answer, and zaber_motion waits out its timeout for
  each request, so every stage check is slower with K8 out than in the simulation, which fails at once. Measure it,
  and K1's pickup time (`K1_PICKUP_S` = 1 s, an estimate).
- **Whether a real X-LSM150A refuses a move with no reference (WR).** The program doesn't rely on it: it refuses
  moves itself until both stages are homed.
- **The Teensy's STAGES_ON input** (pin 8, from K8's aux contact) needs the firmware flashed and that wire.
- **The node's watchdog on the real Pi**, including the new gas rule.
- **Openings shorter than a poll.** A lid lifted for under a second, or an E-stop pressed and turned out again that
  fast, may not be seen by the program. The chain stays open until SAFETY RESET, so the laser can't fire, and the
  program asks for SAFETY RESET before it arms; but the heaters are not switched off for it.
- **Where a cut list stopped** (PR 689). The campaign's simulated card and its Pickup check both work out the cut
  point with `scanprog.locate`, so the check covers the program's bookkeeping from the cut to the pick-up, not the
  XY2-100 controller's report. That report is checked from the controller's own frames in `tests/test_pickup.py` and
  `tests/program_runs.py`.
- **The scan board's host watchdog and the host beat** (PR 689). The simulated card has neither. A frozen program
  and a dead PC are tested on the controller's C core (`tests/test_host_beat.py`, `tests/test_xy2_firmware.py`).
- **The bed itself.** The simulation has no powder: the Height and Spread rules say the plate and the recoater were
  where they should be, not that the layer is good.

## 6. The final check: three more rules, deliberate bugs and a larger rerun (PR 689, 2026-12-31)

Sterling's request on PR 687: "Put in a few deliberate bugs and confirm it catches them. Then rerun it on the coupons
and T3 with far more than 100 builds each."

### Three more rules

The campaign as it stood could not have seen the fault PR 689 found by reading the code: every resume homed the
screw piston again on a switch that repeats to 0.10 mm, so the plate could come back up to three layers off
([README §17.1](README.md)). No rule looked at the plate's height, and the model of the piston's firmware homed to
±1 µm. The Height, Spread and Fire-in-a-hold rules (§2) are new, and the model now homes anywhere in the switch's
band. `rehome-blind` and `spread-check-blind` below are the program as it was before PR 689: both are caught now.

### Deliberate bugs ([`tests/mutants.py`](tests/mutants.py))

Each is one change to a copy of `ftctl`, and the campaign runs on the copy (the synthetic program, seed
11). A bug is caught if the campaign reports a violation, a decision-20 miss, a false O2 fault or a crash.
The unchanged program, run the same way, must report nothing: 400 builds, 0
flagged.

| Bug | What it does | The rule meant to catch it | Builds flagged | How |
|---|---|---|---|---|
| `stage-check` | The stages aren't asked about just before a list starts (the first campaign's finding 1, undone) | FIRE: a list started with the stages' power out | 5 of 2000 | 5 violation(s), 1 decision-20 miss(es): 5 × list start with the stages' power out a stage's position unknown |
| `pickup-skip` | A cut layer is picked up one vector late | PICKUP: a gap | 12 of 400 | 12 violation(s): 12 × PICKUP |
| `pickup-twice` | A cut layer is picked up from the start of the vector it was cut on | PICKUP: melted twice | 11 of 400 | 11 violation(s): 11 × PICKUP |
| `heat-in-hold` | A hold the lid or the E-stop began leaves the heaters on | HEAT: HEAT_EN on after the lid opened or the E-stop was pressed | 23 of 400 | 23 violation(s): 23 × HEAT_EN on s after the link dropped, before the resume's SAFETY RESET |
| `no-rehome` | A resume doesn't home the stages again, even after K8 dropped | MOVE: a stage moved before it was homed again | 45 of 400 | 56 violation(s), 19 decision-20 miss(es): 56 × recoater moved before it was homed again after dropped |
| `gas-in-hold` | A lid left open in a hold never shuts the argon | GAS: argon on with the lid open | 11 of 400 | 11 violation(s): 6 × argon on with the lid open s in a hold; 5 × argon on with the lid open s in a cool-down |
| `emission-in-hold` | A hold doesn't switch emission off | FIRE: emission on in a hold | 28 of 400 | 28 violation(s): 28 × emission on s into a hold |
| `list-in-hold` | A hold doesn't stop the list | FIRE: a list running in a hold | 7 of 400 | 696 violation(s), 2 decision-20 miss(es): 696 × PICKUP |
| `layer-height` | A layer redone after a hold is spread one layer lower (a double layer of powder under the beam) | HEIGHT: a list started with the plate off its layer's height | 81 of 400 | 101 violation(s): 101 × HEIGHT |
| `rehome-blind` | A resume homes the piston again and takes its switch as the build's zero (the program before PR 689) | HEIGHT: a list started with the plate off its layer's height | 36 of 400 | 71 violation(s): 71 × HEIGHT |
| `spread-check-blind` | The spread check judges the part melted before a cut as a bare patch (the program before PR 689) | decision 20: a lid or an E-stop in a scan holds and then finishes (the camera's variants) | 0 of 400 | 2 decision-20 miss(es) |
| `plate-after-spread` | The plate is run down 0.2 mm and back up after the spread, under the fresh layer | SPREAD: a list started on a bed not spread since the plate moved | 47 of 100 | 177 violation(s): 177 × SPREAD |
| `no-spread` | A layer is scanned with no fresh spread (the stroke skipped on every third layer) | the program's own state machine (PLATE_STEP -> SCAN is refused), in the campaign's fault-free build | the fault-free build | the state machine refused the scan (INTERNAL_ERROR) |
| `blade-in-beam` | A layer is scanned with the recoater left over the bed (no forward stroke, the blade parked mid-bed) | SPREAD: a list started with the recoater not parked | 42 of 100 | 43 violation(s): 43 × SPREAD |

**All 14 were caught:** 13 by the campaign's rules, and `no-spread` by the program's own state machine. Three notes:

- `stage-check` is the first campaign's finding 1 undone. It needs K8 to drop in a 0.5 s window, so it takes about
  2,000 builds to see.
- `no-spread` never reaches the campaign's Spread rule: the program's own state machine refuses a scan that doesn't
  follow a spread, in the fault-free build. `plate-after-spread` and `blade-in-beam` exercise the rule.
- The pickup bugs need hundreds of builds, because only a few builds in a hundred cut a layer in the middle of its
  scan.

The table is [`out/mutants.json`](out/mutants.json) (`python tests/mutants.py --jobs 4 --out out/mutants.json`).
[`tests/test_mutants.py`](tests/test_mutants.py) checks in the suite that every bug's text still occurs once in the
program, and runs the control and three quick ones.

### The rerun on the scan programs (seed 21)

| Program | Builds | Faults | Take-ups | Violations | Decision-20 misses, false O2, crashes | Ended in the last dwell | Layers cut, picked up | Redone whole | Gaps under the 60 µm floor | Lists started | Worst plate height error | Wall time, 4 cores |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the coupons | 2,000 | 3,432 | 386 | **0** | 0, 0, 0 | 0 | 87, 87 | 0 | 0 | 3,429 | 0.7 µm | 14 min |
| T3 | 500 | 839 | 109 | **0** | 0, 0, 0 | 6 | 29, 29 | 0 | 1 | 947 | 0.7 µm | 11 min |

Every cut layer was picked up where its melting stopped, with nothing melted twice and no gap except one 25 µm piece
under the controller's 60 µm floor (left to the melt pool, as the rule allows), and every
list started with the plate within 0.7 µm of its layer's height, through
495 take-ups and every resume. The summaries are
[`out/fault-campaign-summary-coupons.json`](out/fault-campaign-summary-coupons.json) and
[`-t3.json`](out/fault-campaign-summary-t3.json); each gives its command. They replace the 100-build runs of seed 7
above.

**One thing the T3 rerun turned up.** Four builds with a lone lid or E-stop ended INTERLOCK_OPEN instead of holding,
and the campaign first counted them as misses of decision 20. All four faults fell in the dwell after the last
layer's scan (six builds in all ended there: the other two were a lost link and K8). T3's layers have a dwell and
the coupons' don't, which is why only T3 shows it; the 100-build run missed it by chance. There the program ends the run by design: every layer is scanned and no layer is left to hold
for (`Supervisor._last_scanned`, from issue 490's review). Nothing is melted twice and the state file leaves nothing
to redo, but the run's result reads "fault" for a whole part, and the cool-down and vent are then a command
(`python -m ftctl vent`). What changed: the log now says the part is whole (`PART_WHOLE`), the state file counts the
last layer as done, and the campaign counts these builds on their own line instead of as misses (the summaries were
recomputed from the same builds). Whether a hold there should go on to the cool-down by itself is Sterling's call
([README §17.6](README.md)).

Both reruns started before the last changes of this PR: the piston firmware's home (a start below the switch's
edge, a stuck switch, a spike), a latch cleared at a resume, and the `PART_WHOLE` note. None of these is on a path
the campaign's faults take. The deliberate bugs ran after the first two of them, and the suite's own campaign test
(100 builds) runs on the final program.
