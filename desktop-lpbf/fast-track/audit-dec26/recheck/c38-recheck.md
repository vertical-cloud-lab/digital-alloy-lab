# C-38 recheck: the lid and the E-stop before arming (Dec 30, 2026)

Sterling asked for a second look at PR 669's lid and E-stop changes (audit 7, finding C-38: with the laser unarmed, an
open lid or a pressed E-stop did not stop the stages or the heaters). I checked them from the code, not from the
PR's summaries:

- this branch's `control/ftctl/` as of `0a7d1805` (the fix is `b644b61e`; `6cc16403` touched `commission.py`,
  `config.py` and `hw/pinode.py` for other findings);
- PR 556 (`claude/xy2-100-linux-20261217` at `6b4855a3`) with `fixes/patches/pr-556/0001` and `0002` applied;
- PR 556's join of PR 510 (`claude/ft1-ftctl-features-20261217` at `bda5bdc4`, the commit `tests/pr510_join.py` pins
  and the branch's head today), made with PR 556's own `pr510_join.join()`.

In short: the fix does what it says inside `Supervisor.run()`. Outside it, and in three other cases, the stages or
the heaters still kept going. Each case now has a test and a fix (section 3). Decision 20's option (a) leaves the
heaters on with the lid open. Corrected text for the row is in section 4.

## 1. How the inputs are read and what stops what

| | This branch (and PR 556 with 0002) |
|---|---|
| Lid | `LID_CLOSED`, the D4NS's NO contact on the Pi's GPIO 3 through the opto board. Read in every poll's snapshot. Not debounced and not latched on the PC. Pull-ups make an unplugged opto board read open, which is the safe direction |
| E-stop | No input of its own on FT-1 (PR 510 adds `ESTOP_OK` on an RS-485 module; the check reads it when it is there). It is seen as `K1_ON` low while heat is commanded (the E-stop's third contact drops K1, after a 1 s pickup time), and as `SAFETY_OK` low while armed. The G9SE latches `SAFETY_OK` until SAFETY RESET |
| Poll period | 0.05 s in moves, homing, spreads and scans; 0.5 s in the purge, the heat-up, prompts and the preflight hold; 2 s in the cooldown and the vent (where an open lid is only a warning) |
| Stages | `Axis.stop()` (Zaber `stop`, not waiting) on the piston (X-VSR20A) and the recoater (X-LSM150B). These are the only motors apart from the vibrator, which is switched off at its relay (the NC contact brakes it). Nothing in hardware stops them: neither the lid nor the E-stop removes their 48 V (decision 15) |
| Heaters | `Supervisor.heaters(False)`: SV 0 on both SOLO PID controllers (plate and block; the PID loops run in the SOLOs, not on the PC) and `HEAT_EN` off, which drops K1 and the heater supply. The E-stop drops K1 in hardware too |
| Pi watchdog | Five seconds with no request from the PC: the Pi drops `HEAT_EN`, `VIBRATOR`, `LEDS` and `BLOWER` itself. It cannot stop the stages, which hang off the PC's serial port |

## 2. State by state, after the fixes below

| State | Lid opened | E-stop pressed |
|---|---|---|
| IDLE, nothing heating or moving | warning only; nothing to stop | not seen; nothing to stop |
| PURGE | fault before the argon valve opens, and at the next 0.5 s poll | K1 if the heaters started early (overlap); else nothing is heating or moving |
| HEAT | fault within 0.5 s (`test_lid_opened_in_the_heat_up_stops_the_heaters`) | K1, within about 1 s (`test_estop_in_the_heat_up_is_seen_on_the_heater_contactor`) |
| HOME (both stages homing, not through `move()`) | fault within one poll. `run()`'s safe stop stops both stages (`test_stops_while_the_stages_home`) | K1 (the heaters are on) |
| READY and the layer loop, closed-loop HOLD, DWELL | armed: `SAFETY_OK` and `LID_CLOSED` | armed: `SAFETY_OK` |
| a stage move outside a build (a jog, a commissioning routine) | fault before the stage is commanded, or within one poll on the way; the stage, the other stage, the vibrator and the heaters stop (fix 2) | K1 if heating. Otherwise, if the chain was closed when the move began, it is seen as the chain opening (fix 3). If the chain was already open: not seen |
| commissioning routines | as above, then `safe_stop` (fix 1) | as above, then `safe_stop` |
| `chain_proof_test` | exempt by design (it opens each device on purpose); nothing moves. The heaters stay on if it is run hot | exempt; K1 drops in hardware |
| COOLDOWN, VENT | warning; heaters already off, no stage commanded | nothing to stop |
| SAFE_STOP, STOPPED | nothing is commanded and nothing polls | the same |
| I/O link lost | `IO_LINK_LOST`: `safe_stop` stops both stages (they are on the PC). It skips the heaters on purpose, and the Pi's watchdog drops `HEAT_EN` 5 s after the PC goes quiet. `RemoteIoNode` retries a call once on a socket error; an error the Pi sends back is not retried | the same |
| input stale or opto board unplugged | unplugged reads open: a fault, the safe direction. The dangerous case is an input stuck closed, which the daily proof test now finds (fix 4) | not applicable |
| lid opened and shut faster than a poll | missed on `LID_CLOSED`. In a move begun with the chain closed, the G9SE's latch catches it (fix 3). Otherwise nobody can reach in within 50 to 500 ms, so I left it | not applicable |
| E-stop pressed during a blocking move | no move blocks: `move_abs` and `home` are called with `wait=False`, and the poll runs while the stage travels | the same |

## 3. Where the stages or the heaters kept going, and the fixes

Every test below is in `control/tests/test_unarmed_stops.py`. The first seven fail on `0a7d1805`'s code and pass now.

1. **The hot piston test took a lid fault for a stall** (`test_the_stall_margin_test_does_not_take_the_lid_or_the_estop_for_a_stall[lid, estop]`).
   Its stall-margin loop caught every `Fault`. When the lid opened (or the E-stop was pressed) on the first stall
   stroke, `hot_piston_test` returned `lowest_current_that_moved: None` as a result, logged no fault, and left
   `HEAT_EN` on, the plate zone running and the state READY. Now only a STAGE_FAULT counts as a stall, and the run
   current is restored in a `finally`.
2. **No safe stop outside `run()`** (`test_a_commissioning_routine_stops_everything_on_a_lid_fault`,
   `test_a_move_of_ones_own_stops_the_heaters_too`). A fault raised in a commissioning routine, or in a person's own
   `sup.move()`, stopped only the stage being moved. With the lid opened during a focus-ladder line, the heaters stayed
   on, the list kept running and the state stayed READY, while the fault's text said "the stages and the heaters are
   stopped". On the machine the Pi's watchdog would drop `HEAT_EN` 5 s after the PC went quiet, but not while anything
   kept polling. Two changes:
   - `_check_lid_estop` now stops both stages, the vibrator and the heaters (`Supervisor._halt`) before it raises, so
     the text is true whoever catches the fault.
   - Each `commission.py` routine (`focus_ladder`, `hot_piston_test`, `dose_calibration`, `dose_spread_test`,
     `chain_proof_test`) runs `safe_stop` on any fault, exception or Ctrl-C, as `run()` does.
3. **An E-stop in a cold, unarmed bench move** (`test_an_estop_in_a_cold_bench_move_stops_the_stage_once_the_chain_is_reset`,
   `test_a_lid_opened_and_shut_inside_one_poll_of_a_move_is_still_seen`). With the heaters off and the laser not
   armed, nothing saw the E-stop, and the recoater ran its whole 60 mm. A move begun with `SAFETY_OK` high now stops
   when `SAFETY_OK` goes low: the E-stop is in the chain, and the G9SE latches it, so a lid that bounces inside one
   poll is caught too. The test now stops the recoater 5.8 mm in, at the poll where the button was pressed.
   `test_a_move_begun_with_the_chain_open_is_not_stopped_by_it` checks the other side: with the key turned off before
   a powder test, the move runs, and it is not counted as an E-stop.
   **Still not seen:** an E-stop pressed while the chain is already open (never reset since power-up, or the key off),
   the heaters are off and the laser is unarmed. Closing that needs hardware: either `ESTOP_OK` (a fourth contact
   block on the E-stop into a spare MCC 128 channel through a divider, as `pinode.py` describes for `SIGN_LIT`), or
   decision 15's contactor on the stages' 48 V.
4. **A stuck lid input passed the daily proof test** (`test_the_chain_proof_test_finds_a_stuck_lid_input`). C-38
   depends on `LID_CLOSED`, but `chain_proof_test` watched only `SAFETY_OK`. With the lid's input stuck closed, the
   test passed and an open lid would have stopped nothing before arming. The lid's row now carries `lid_input`, and a
   `LID_INPUT` warning is logged when the input did not follow the lid.
5. **On the joined code, PR 510's monthly `interlock_monitor_check` was ended by C-38** at its first device
   (INTERLOCK_OPEN, "E-stop pressed (ESTOP_OK low) in READY", run after startup; `c38/monthly.py`). It opens the
   devices on purpose, as `chain_proof_test` does, but did not set `chain_test`. This is a fifth place where C-38
   meets PR 510, beyond the patch's four conflict rules. Patch 0002 adds an EXTRA rule for `commission.py`, so the
   check runs with C-38 exempt and with the safe stop on a fault. A new scenario, "3 monthly interlock check, hot",
   and the test `test_s13_the_monthly_interlock_check_runs_on_the_joined_code` (fake and core) cover it.

Patch 0002 was regenerated the way the patches README describes: made against a clean `6b4855a3` and tested there
after 0001. It carries fixes 1 to 4 for PR 556's copy, all 18 tests, and the join changes: `_c38_move`'s template
now keeps the new `_chain_at_move` lines (without that change the join silently dropped them), plus fix 5. The
supervisor still has seven conflicts, each settled by a rule. The README rows follow the code.

## 4. Decision 20

**What the code shows** (PR 510's `_hold`, `_hold_heaters`, `_gate_step`; measured on the joined code with
`c38/hold_heat.py` and `c38/k1_after.py`, the case-1a event: the lid opened 0.3 s into layer 1's list and shut 60 s
later):

- **Nothing moves while held: true.** The hold stops the list, sends EMOFF, stops both stages and the vibrator,
  stops the recorder, and puts the loop at rest. Nothing in its loop commands a stage.
- **Nothing heats while held: false under (a).** `_hold_heaters` keeps the heaters on while the exhaust's percent O₂
  sensor reads under 1 %, whatever the lid. With C-38 standing down while held, the heaters stayed on for the whole
  minute the lid was open: 31 of 31 samples had K1 on. The simulator lets no air in through an open lid, so on the
  machine the time depends on how fast the sensor passes 1 %, and with argon pooled in the box that has not been
  measured. The hold's message, which is C-38's, says "the heaters are stopped".
- **After an E-stop in a hold, the heaters come back by themselves.** K1 drops while the E-stop is pressed. When it
  is released, K1 picks up again, because `HEAT_EN` is still on. With the chain still open (`SAFETY_OK` 0), the plate
  went from 198 °C back to 201 °C. Nothing asks for SAFETY RESET first.
- **A held build can't move again without SAFETY RESET: true.** The resume needs a request (the remote `resume`),
  then `SAFETY_OK` and `LASER_PS_ACTIVE` low (the key off, or the chain already open), then `SAFETY_OK` high again
  (SAFETY RESET at the machine). Only then come the purge, the heat-up, the homing and LASER START.
- **"A two-line change": about right in size, but it does not deliver what (a) says.** Adding `or self.held` to
  `_check`'s guard makes case 1a hold once, redo layer 1 and finish. The case still fails on its message check: C-38's
  check runs before the armed chain check, so the hold is named "lid open (LID_CLOSED low) in SCAN" and not PR 510's
  "the lid is open". A second line is needed (the case's expected words, or the order of the two checks). Even with
  both, the heaters stay on with the lid open.

**A third option that keeps both rules** (`c38/opt_c.py` makes it on a joined tree, about ten lines): while held, an
open lid, a pressed E-stop, or K1 off with heat commanded switches the heaters off and keeps them off until the
resume's SAFETY RESET, without ending the build. Measured: the heaters went off at the lid's first poll and came back
only with the resume. After the E-stop was released, K1 stayed off and the plate cooled (201 °C to 167 °C over
400 s). The build finished as case 1a expects; only the message words differ, as for (a). Whichever option is chosen,
`_hold_heaters` has to read the lid. As joined today, it switches the heaters back on for one hold poll before C-38
ends the build.

**Corrected row 20** (for the owner of `decisions.md`):

> | 20 | A lid opened, or the E-stop pressed, mid-layer once PR 510 joins (its hold, issue 490, off by default) | (a) The hold takes it, and C-38's check stands down while the build is held. Nothing moves until a resume is asked for and finished at the machine with SAFETY RESET, but the hold keeps the heaters on while the exhaust reads under 1 % O₂, lid open or not. In the simulation they stayed on for the whole minute the lid was open, and after an E-stop released in a hold, K1 picked up and the plate reheated with the chain still open. (b) C-38 ends the build, so a hold never starts for the lid or the E-stop. (c) The hold takes it, and in the hold an open lid, a pressed E-stop or K1 off switches the heaters off until the resume's SAFETY RESET | (c): nothing moves or heats with the lid open, and a held build can still finish. About ten lines in the joined supervisor (C-38's check, `_hold_heaters`, the end of the hold), and case 1a's expected words ("lid open", the name C-38 gives it). Not two lines. PR 510's two lid-hold cases fail until then ([patches](patches/README.md), [recheck](../recheck/c38-recheck.md) §4) | Before PR 510 joins PR 556 |

## 5. Test counts

| Code | Before | After |
|---|---|---|
| This branch, `control/` (`python -m pytest -q`) | 191 passed | **199 passed** (8 new) |
| PR 556 `6b4855a3`, 0001 then 0002 | Dec 29's 0002: **625 passed, 1 skipped, 2 failed** | Dec 30's 0002: **635 passed, 1 skipped, 2 failed** (8 new in `test_unarmed_stops.py`, 2 for the monthly check on the joined code) |

The PR said 620, 1 and 2 for Dec 29's 0002. The five extra passes here are `tests/test_xy2_pio.py`. This environment
has `pioemu`, so that module's six tests are collected (five pass, one is skipped for want of `pioasm`). Without
`pioemu` the module is one skip. A clean `6b4855a3` collects 616 tests here, where the PR counted 611. Both runs fail
the same two tests: case "1a hold, lid", fake and core (decision 20). The join is not cached: the suite remakes it
from PR 510's pinned commit, so these counts include the joined scenarios.

## 6. Left as they are

- **IO_LINK_LOST and the heaters.** `safe_stop` does not command the heaters off when the link is lost, and leaves
  that to the Pi's watchdog: at most 5 s after the PC goes quiet on this branch. On the joined code, PR 510 holds
  IO_LINK_LOST for up to `link_wait_s` (300 s). The Pi's handler calls `touch()` before it runs a request, so a Pi
  that answers with errors (a HAT read failing) keeps its watchdog fed. `HEAT_EN` then stays on with the lid unread
  for up to 300 s. This is for PR 510 to settle.
- **The proof tests run hot.** `chain_proof_test`, and on the joined code `interlock_monitor_check`, exempt C-38, so
  if they are run after startup (as the tests do), the lid is opened with the heaters on. Nothing moves. Whether these
  checks should switch the heaters off first is a question for the runbook.
- **PR 510's input module not answering** (`DI_OK` false) makes `LID_CLOSED` and `ESTOP_OK` read open. On the joined
  code, C-38 then stops with "lid open". That is the safe direction, but the device is misnamed. PR 510 alone only
  warns (`DI_LINK`).
- **For the owners of other files:** `fixes/fixes.md` (C-38 row: "Ten new tests" is now 18) and `fixes/decisions.md`
  row 20 (section 4).

The numbers above are also in [`../fixes/checks/c38-recheck.json`](../fixes/checks/c38-recheck.json). Scripts (run against a joined tree that PR 556's `pr510_join.join()` makes, with `tests/pr510_scenarios.py` copied
in): `c38/one_case.py` (one scenario), `c38/hold_heat.py` (the heaters while the lid or the E-stop is open in a hold),
`c38/k1_after.py` (K1 after an E-stop is released in a hold), `c38/opt_c.py` (option (c) applied to a joined tree)
and `c38/monthly.py` (PR 510's monthly check on the joined code).
