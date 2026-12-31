# The lid and E-stop fix (C-38), checked by Fable (Dec 31, 01:30 UTC)

**The fix is right in what it covers. I found three more places where the heaters or the stages kept going, and
fixed them. The E-stop case left open is wider than the notes say. Decision 20's option (c) is right.**

I read `control/ftctl/supervisor.py` and `commission.py` and ran the tests before reading the Dec 30 notes
([`c38-recheck.md`](c38-recheck.md)). Run from `control/`: scripts in [`c38-fable/`](c38-fable/).

## 1. What I ran

- **This branch's control tests:** 199 passed before my changes, **203 now** (4 new).
- **A sweep** ([`c38-fable/sweep.py`](c38-fable/sweep.py)): the lid opened, or the E-stop pressed, at 72 moments
  spread over all 15 states of a simulated three-layer build, 144 runs. Two seconds after each, no stage was moving
  and the heater supply was off, in every run. The most a stage travelled after an event was 5.2 mm.
- **Targeted cases** the sweep can't reach ([`c38-fable/probe.py`](c38-fable/probe.py),
  [`probe_x.py`](c38-fable/probe_x.py)): below.
- **PR 556 with patches 0001 and 0002 as they stood:** 635 passed, 1 skipped, 2 failed, as the notes say.
- **PR 556 with 0001 and the new 0002** (the three fixes below ported, on a clean `6b4855a3`): 639 passed, 1 skipped,
  2 failed. The two failures are the same two: PR 510's "1a hold, lid" case, which is decision 20.

## 2. Found and fixed

| | Before | Now | Test |
|---|---|---|---|
| **A heater controller that doesn't answer** | `heaters(False)` told the plate's controller, then the block's, then dropped `HEAT_EN`. With the plate's SOLO silent, the first call raised. A lid opened in the heat-up was reported as a fault and the run ended STOPPED, with `HEAT_EN` on and both loops running. On the machine the Pi's watchdog would have dropped it 5 s after the PC went quiet | `HEAT_EN` goes off first (it drops K1 and the supply), then each controller is told on its own, and the error is still logged | `test_the_heater_supply_goes_off_when_a_controller_does_not_answer` |
| **A lid opened while the stages home cold** (a homing sent straight to the axes, as on a commissioning bench and in the tests' own `homed()`) | Only a warning, which said "no stage is commanded". The piston ran on 11.8 mm and the recoater 80.6 mm | An open lid stops any stage that is moving, whoever started it. The stages are asked only while the lid is open | `test_a_lid_opened_while_the_stages_home_on_a_bench_stops_them`, `test_a_lid_open_with_nothing_moving_is_still_only_a_warning` |
| **The proof test run hot** (the Dec 30 notes left this for the runbook) | It opens the lid on purpose and is exempt from the check. Run after start-up, the plate was heating at 201 °C with the lid open | It switches the heaters off before the first device is opened, and they stay off. Run it cold, before the purge | `test_the_chain_proof_test_switches_the_heaters_off_first` |

All three are in patch 0002 for PR 556's copy too.

## 3. Still wrong: the E-stop when the heaters are off and the laser is unarmed

The notes say an E-stop is missed only "with the chain already open (never reset, or the key off)". It is wider than
that. FT-1 has no input for the E-stop, so cold and unarmed the program can see it only as the safety chain opening,
and it looks at the chain only during a stage move, comparing with how the chain stood when that move began.

| Case, heaters off, laser unarmed | What happened |
|---|---|
| Chain reset, E-stop pressed while the recoater is on its way | Stopped within 6 mm (the Dec 30 fix) |
| **Chain reset, E-stop pressed while the stages rest between two strokes** (the person weighing the cup in `dose_spread_test`) | **Not seen. Two more dose-and-spread cycles ran** |
| Chain open (key off), E-stop pressed during a move | Not seen. The recoater ran its 60 mm |

The program can't tell the E-stop from the key here, and a test from Dec 30 allows a move after the key is turned
off on purpose. So this is not a bug I could fix without changing that choice. The ways to close it:

1. **Give the E-stop its own input** (`ESTOP_OK`; the check already reads it when it is there). This is the fix.
2. **Decision 15's contactor** on the stages' 48 V.
3. **A software stopgap:** once the chain has been seen closed, refuse the next stage move if it has opened since.
   It would also refuse a move after the key is turned off, until SAFETY RESET or a restart. Not made here.

With the lid open no stage moves in any of these cases, so the exposure is with the lid shut. Decision 15 said the
program stops the stages "in every state"; I corrected that row, open item 9 and the README.

## 4. Decision 20: option (c) is right

I made a joined tree with PR 556's own `pr510_join.join()`, applied `c38/opt_c.py` and reran the measurements.

| Lid opened, or E-stop pressed, 0.3 s into layer 1 and held 60 s | With (c) |
|---|---|
| Heater supply | Off at the first poll, and back only with the resume, 205 s later |
| Build | Held, resumed after SAFETY RESET, all four layers finished |
| E-stop released, nobody resumes | K1 stays off; the plate cools from 201 °C to 167 °C in 400 s |

Why (c) and not the others:

- **(a) is wrong:** the heaters stay on with the lid open, and after an E-stop is released they come back by
  themselves. Nothing should restart after an E-stop without a deliberate reset.
- **(b) is safe but throws the build away** for a lid that was bumped, which is what PR 510's hold exists to avoid.
- **(c) keeps both rules.** It also covers a lid opened during a hold that began for another reason, which is
  likely: the hold's own prompt asks a person to "clear the cause".

Three things for whoever writes (c), read from PR 510's code and not run:

- **Start the hold cold when the lid or the E-stop began it.** Without an `ESTOP_OK` input the sketch learns of the
  E-stop only from K1, so the hold's first poll switches `HEAT_EN` back on for one poll (1 s). K1 stays out, so
  nothing heats, but the output should not be written at all.
- **Use the K1 pickup time** (`K1_PICKUP_S`) in the hold's check, as the main check does.
- **The argon's idle flow keeps running in a lid-open hold,** for up to `Hold.timeout_s` (10 h). Only the room
  oxygen monitor stands behind that. PR 510 should shut the argon, or shorten the hold, while the lid is open.

## 5. Left as they are

- **I/O link lost:** `safe_stop` leaves the heaters to the Pi's watchdog (5 s here; up to 300 s on the joined code,
  which is in request 1).
- **A closed-loop planner that blocks** delays the lid check, since nothing polls while it runs. It is off by default.
- **A stage that doesn't answer with the lid open** is a warning, not a fault: it can't be stopped either.
