# The scan board as one part of FT-1: does the whole machine work, and fail safely, with it in?

A review asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653) and restarted from
[issue 551](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551), 2026-12-25. It follows every
connection off the board to what is on the other end, using the current FT-1 wiring (PR 506), safety and power
(PR 500), firmware (PR 556), bring-up program (PR 649), supervisor (`control/ftctl/`) and purchases (PR 294), not
the board's own description of them. Nothing was built or measured. Nothing outside this folder was changed.

Labels. **Verified**: read by me in the file named. **Document**: a repo document says so; I did not check it
against the maker. **Maker**: a maker's public document, linked. **Model**: the machine model in `model/`.
**Estimate**: a number I chose. **Unknown**: no source.

Ratings are `ROUNDS.md`'s: **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be
refused by the assembler; **should-fix** if it would cost a day or more on the bench or a respin; **later** for the
rest. Here "the board could fail" includes "the machine cannot work with the board in it".

This file is being written as the review runs. Status: the three leads from the first run are settled (S1-S3),
the machine model is in `model/`, and two more findings came out of it (S4, S5); the seven items are in progress.

## Findings so far

S1 to S3 and S5 need no change to the board. S4 can be closed without one, but an isolated RESET input is the
cleaner fix if the board is reordered. Each has to be closed before the laser is fired through the board.

### S1. The host heartbeat that the gate needs has no source (must-fix; wiring, parts and host software)

- **Where:** J4 pin 4 (IN4), from cabinet terminal X4:30 by wire 851.
- **What goes wrong:** permit P2 needs a signal of 20 Hz or more on IN4 (`design/spec.md` §3a). Wire 851 starts at
  "(USB GPIO adapter, issue 549)" and is marked open. No parts list holds an adapter. No program toggles a pin: the
  host driver's "heartbeat" thread sends USB STATUS packets, which feed the firmware's own host timeout, not IN4.
  The Pi's header has no pin left ("GPIO 6, the last free pin"). With no beat, P2 stays false, the permit latch
  cannot set, and `GATE_FINAL` stays low for good. That is the safe direction, but the machine cannot mark.
- **How I checked (verified):** PR 506's `wiring/make_wiring.py` line 459 and `wiring/out/wire-list.csv` row 851-1;
  a search for the adapter in `budget-35k/`, `bom-full/`, `parts.csv`, `control/xy2-100/bom.csv` and
  `wiring/out/bom-rows.csv` on the four branches (no hit); PR 556's `ftctl/hw/xy2.py` lines 932-946 (`_beat` calls
  `self.status()`) and `ftctl/hw/pinode.py` line 31.
- **How sure:** high.
- **Smallest fix:** choose the adapter, add it to the parts list and to wire 851, and have the supervisor's own
  loop toggle it. A free-running thread or a hardware PWM keeps beating when the program hangs, which is the case
  P2 is there for. Goes to PR 556 (host driver), PR 506 (wire 851) and `budget-35k`.

### S2. The firmware's scan-head check is off until someone sets a mask (must-fix; firmware)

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
- **How sure:** high for the code (verified). Where limp or saturated mirrors point, and what 0.2 s at power does
  there, is unknown.
- **Smallest fix:** in `head_ok()`, return false for all ones and all zeros whatever the mask is. That needs no
  knowledge of the bit order, and it makes the code match `PROTOCOL.md`. Then set `status_mask_min` on the bench.
  Goes to PR 556.

### S3. Nothing confirms the laser is in modulation mode before emission is switched on (must-fix; supervisor and arrival checks)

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
- **How sure:** high that the check is missing (verified). How this laser answers is unknown until it is on the
  bench.
- **Smallest fix:** after `configure()`, read the status word and require "modulation enabled" and "external
  control enabled" before `EMON`; after `EMON` with the gate low, require the laser's power reading to be off
  before the first list; repeat the mode check in the periodic status read. Add one arrival step: emission on,
  gate low, analog at full scale, no light. Goes to the supervisor and the laser's arrival checks.

### S4. Nothing in the machine presses the board's RESET (must-fix; wiring and supervisor, with one board option)

- **Where:** the permit latch U56, its button SW2 and header J9 (`design/spec.md` section 3a); `connect()`,
  `startup()` and `arm()` in `ftctl/supervisor.py`; PR 506's wiring plan.
- **What the installed review already found:** with the lid on, nobody can reach SW2, and the box has no button.
  I build on that here.
- **What goes wrong:** the latch sets only on a RESET press while every permit holds, and clears when any permit
  drops. `connect()` shuts TRACE_SAMPLE at every program start, and `startup()` opens it again only once the box is
  under 1.5 % O2. So permit P1 is false at the start of every run, and the latch needs a press in every build,
  after the purge and before the first layer, not only "after power-up or a trip". The supervisor has no step for
  it: `arm()` asks for SAFETY RESET and LASER START and nothing else. The wiring plan has one RESET button, the
  safety relay's (wires 311 and 312); nothing goes to J9. As planned, the first layer's ARM is refused (`NAK
  PERMIT`) after the purge, the heat-up and the homing, and the run ends with `INTERNAL_ERROR`.
- **How I checked:** verified by reading `supervisor.py` lines 453-461, 471-478 and 541-566, and
  `wiring/make_wiring.py` lines 353-354 (PR 506; a search for J9 or a second RESET finds nothing). Model:
  `model/out/startup.md` reaches marking in no order without a press, and "board RESET before the first scan
  starts" and "purge done before board RESET" are the two order rules it adds.
- **How sure:** high.
- **Smallest fix (no board change):** a second contact block on the panel's RESET button, or a button of its own,
  closing J9 through a small relay beside the board, so that no logic node leaves the box; and a step in `arm()`
  that asks for the press and waits for the controller's PERMIT flag. Goes to PR 506 and PR 556.
- **Board option for round 4 (should-fix):** make RESET a fifth isolated 24 V input like IN1 to IN3. Then the
  panel's button drives it over ordinary cabinet wiring, and J9's bare logic node, which the gate review also
  flagged for having no series resistor, never leaves the board.

### S5. A fault left by the last run ends the next run at its first layer (should-fix; host driver and supervisor)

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
- **How sure:** high for the software. It needs the board's latch to behave as its spec says, which is simulated,
  not measured.
- **Smallest fix:** DISARM before `finish()` vents and in `safe_stop()`; send RESET_FAULT in `arm()` after the
  operator's presses, and report a refusal there by name, before `EMON`. Add a test that runs two builds in a row
  with the permit tied to TRACE_SAMPLE. Goes to PR 556.
