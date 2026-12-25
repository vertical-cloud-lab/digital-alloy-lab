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

This file is being written as the review runs. Status: the three leads from the first run are settled (below);
the seven items are in progress.

## Findings so far

None of these three needs a change to the board. Each has to be closed before the laser is fired through it.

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
