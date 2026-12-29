# Item 3. The beam stopped while the laser is on

**Answer: a stalled or missing scan command cannot leave the beam parked at power for longer than the board's dwell
limit, and in most cases the gate is gone in microseconds. A scan-head failure can: for up to about 250 ms as PR 556
ships (S2), 2 ms once the firmware checks the head's status. One class is seen by nothing: the frames leave the
board intact, one axis does not follow, and the head still reports itself healthy. The board cannot close that,
and I would not try to make it. The head's position-acknowledge bits might, in firmware, after a bench test.**

**State after PR 556's fixes of Dec 25 (added 12:56 UTC).** This item describes the branches as they stood on the
morning of Dec 25, with PR 556 at `efac29e0`. Between 11:48 and 12:41 UTC a run on PR 556 fixed the program's
side of S1 to S5, S11, S12 and B1, and I re-ran each fix. The [README](README.md)'s first table has every
finding's state now. For this item: the firmware now checks the head's status whatever the mask is, so the "about
250 ms as PR 556 ships" case becomes the firmware's own stop, which this item puts at 2 ms. In `checks/c_core.py`
after the fix no gate-on frame follows the head's death, at that check's resolution; the 2 ms itself is still an
estimate from the code and not a measurement. The same check now ends a build on one bad frame
([item 5](5-software.md), section 4, point 24). B1 is fixed in the limits block. B2, B3 and B4 stand as written.

The board sees the commands it sends, not where the mirrors are. So the cases split in two.

## 1. The command stops or stalls: the board and the firmware can see it

| Case | What ends the light | Worst case | Beam meanwhile | Source |
|---|---|---|---|---|
| Core 1 stops feeding frames (hang, DMA stall, generator behind) | the PIO runs dry with SYNC low; U10 drops ARM, the gate and the 0-10 V clamp. The firmware also drops its gate request on the stall | 38 µs after the last frame | still, at the last point sent | `main.c` lines 11 and 123-144; simulated time |
| Core 0 hangs | core 1 runs the list on, so the beam keeps moving; the heartbeat stops and U12 drops ARM | 6.1 ms | moving | `main.c` `tick()`; simulated time |
| The Pico resets, browns out or is reflashed | its pins float; R8 pulls the gate request low, and both watchdogs drop | under 38 µs | still | bring-up step 11 tests this |
| The host stops sending | the list in the Pico finishes by itself; idle frames carry gate 0 and power 0 | none: the list ends as written | parked at the middle of the bed | `idle_frame()`, `xy2.py` `park()` |
| A list commands the gate on with the beam still (a zero-speed mark, a long delay with the laser on) | refused before it runs, twice: the host's `check_list` and the firmware's own walk at LIST_END (speed floor 100 mm/s, shortest mark, delay ceilings, longest gate-on time per bed) | never runs | - | `xy2.py` `default_limits()`, `PROTOCOL.md` section 3.2 |
| The same list runs anyway (a firmware fault, or a limits block written too wide) | the board's dwell limit: the gate held high for longer than T_max clears the latch | 134 ms; 574 ms with JP2 fitted (simulated) | still | `design/spec.md` section 3a |

Two limits of that last row:

- **The dwell limit times the gate, not the mirrors.** A list that held the beam on one spot and pulsed the gate
  in bursts shorter than T_max would pass the board for as long as it ran. Only the firmware's rules stand against
  that, and they do: a mark under the speed floor is refused.
- **T_max and the firmware's own longest-gate rule do not agree for the T3 bed** (finding B1 below).

## 2. The command is fine and the mirrors do not follow: the board cannot see it

What the head does is from SCANLAB's manual for the hurrySCAN 10 and its RTC manuals (maker, a sibling product: no
hurrySCAN 25 manual is public). Quotes and links are in
[`evidence/laser_head_public.md`](evidence/laser_head_public.md), H1 to H3.

| Case | What the head does (maker) | Who notices | Light on a beam that is not following |
|---|---|---|---|
| The head loses its ±15 V | PowerOK goes to 0; "the laser must be turned off immediately"; the beam may be deflected "in an unintended direction" | the status word: firmware only if a mask is set (S2); otherwise the supervisor's 0.2 s poll | **250 ms as shipped (bound; 0 to 150 ms in eight simulated runs, `checks/c_core.py`); 2 ms with the mask (0 frames in the same runs)** |
| The head overheats | TempOK goes to 0 first, with no need to stop at once. At a higher temperature PowerOK goes to 0, the output stage switches off and "the scanner's position is stationary". **It restarts by itself on cooling** | as above | as above. The firmware's fault is latched, so the laser does not come back with the head |
| The head's cable is pulled, or the head side of the board dies (PS1, U31, U30) | no clock reaches the head, so no status comes back; the board's STATUS input idles high: all ones (verified: `kicad/design.py` R20-R22, U38) | as above. A head that is unpowered but still plugged in may read as noise, not all ones (unknown) | as above |
| **One data pair is lost** (X or Y: a broken wire, one driver or isolator channel) | unknown for SCANLAB. Another maker's receiver discards the bad words for that axis and keeps the last good position | **nobody: the clock and the status word are still good** | **the rest of the layer.** The beam moves on one axis only. A vector that runs along the dead axis becomes a standing spot for as long as that vector lasts, tens of milliseconds, again and again |
| A galvo jams, or its driver fails with PowerOK still 1 | PosAck for that axis reads 0 when set and real position differ by more than 0.5 % of the field | **nobody: no program reads PosAck.** The supervisor checks the power and temperature bits only; the firmware's mask is 0 | the rest of the layer |
| Noise corrupts frames on the cable | unknown for SCANLAB; another maker discards them | nobody, unless it lasts | as long as the burst |

## 2a. The gate is on and nothing asked for it (added 13:18 UTC, built on the gate review)

The [gate review](../gate/README.md) covers the board's side of this. It found no new single fault that turns the
gate on with no request, names the two that remain (the Pico's request pin held high, and U27's own output stuck
high), and at 12:57 UTC added a third that depends on the individual U27. Those faults and the board-side figures
are that review's. This section follows each one off the board; that part is mine, read from the firmware and the
driver. One script checks the two facts below on the firmware's C core; the rest is by reading.

Two facts decide what a stray gate does:

- **What the analog output holds.** Between lists the firmware sends idle frames with power 0, so `AOUT` is at 0 V
  (`idle_frame()` in `xy2_core.c`). Inside a list the driver sends a power only when it changes, and sends 0
  after the last mark (`load_layer()`'s record builder in `xy2.py`). Run on the firmware's C core at 13:34 UTC
  ([`checks/analog_between_marks.py`](checks/analog_between_marks.py), three layers of the test program,
  simulated): every gate-off frame between two marks carries the marking power, 26 to 34 ms a layer; the first
  jump is at power 0 until 0.1 ms before the first mark; and every frame after the last mark is at 0.
- **Where the beam is.** Between lists it rests at the middle of the active bed's box (`park()` in `xy2.py`; the
  same script reads the controller's position after each list: the park point). That
  is on the part or on powder, not on a dump, and the recoater crosses it on every layer.

| Case | On the board (gate review) | The rest of the machine | Light |
|---|---|---|---|
| The request pin held high (a firmware fault or a stuck pin), with the permits true and the latch set | the dwell limit clears the latch at T_max, and it stays clear until RESET is pressed | the firmware reads the latch and raises PERMIT, "the latch cleared with its inputs true"; the supervisor ends the layer, or asks for RESET at the next one (`checks/sequences_on_the_rig.py`, the gate-on timer's row). Each press given without finding the cause buys one more T_max | 75 to 134 ms, or 324 to 574 ms with JP2 fitted (simulated), at what `AOUT` holds |
| U27's output stuck high, or `GATE_OUT` bridged to `+12V_L` | nothing on the board ends it: U27 and R34 are the last parts before J3 | nothing reads the gate line. Every GPIO is in use, and the supervisor sees only what the laser reports about itself. From `EMON` on, the laser gives whatever it gives at 0 V onto the middle of the bed between lists, and the layer's power through every jump | until emission is switched off. What could notice: the read of the laser's power after `EMON` (F19), if the power at 0 V is large enough to read; marks along the jumps in the layer photo; the person doing test A2 |
| A U27 whose IN- threshold sits about 0.1 V or more above its IN+ threshold, and a laser-side supply event while armed with no request | (theirs, simulated) the gate on for 13 µs to 1.3 ms at the full 12 V when `+5V_L` drops out alone, and at up to 4.3 V on the way up in some ramps, dips and stalls | see the list below for which machine events could cause it | one pulse: 0.4 J at the supervisor's default 300 W ceiling for 1.3 ms (arithmetic) along a jump, or the 0 V level between lists |

**Which machine events reach the laser-side supplies.** `+12V_L` comes from PS2, an isolated converter fed from
the board's 5 V, and `+5V_L` from a 78L05 after it. The board's 5 V comes from a buck converter whose enable
divider switches it off when the 24 V at J1 falls under 11.6 V and on again above 12.4 V (`design/spec.md`: the
LASER domain's row, U22, and R4/R5). By reading, not simulated:

- A sag of the cabinet's 24 V that stays above 11.6 V does not reach the laser side.
- A loss of 24 V long enough to reset the Pico takes both laser-side rails down together. That is the gate
  review's ramp down, which turned the gate on in none of its runs. The return is a power-up with the board not
  armed, which the Q2 change covers.
- `+5V_L` falling alone, the gate review's worst case, takes a fault on the board itself: U22, or a short on its
  rail. I found no wiring or sequence event that does it.
- What is left is an interruption of a few milliseconds: long enough for the 5 V rail to dip, too short to reset
  the Pico, so the rails dip and come back with the board still armed. A plug at J1 that is not pushed home, or a
  cabinet terminal that opens for a moment, would do that. It is the only machine event I can find that makes
  the gate review's "dips and stalls" while armed. J1's header is the plain right-angle type
  (`KF2EDGR-5.08-2P` in `kicad/design.py`), which holds its plug by friction.

**What it changes.**

- Nothing for people. The housing is closed whenever the laser's interlock loops are, whatever the gate does
  ([item 4](4-safety-split.md)).
- **The power the laser gives at 0 V with the gate high is the number that sizes the stuck-gate case**, and nobody
  has it for this unit: IPG's generic guides give 1 V as 10 % of the maximum current and do not say what 0 V
  gives ([`evidence/laser_head_public.md`](evidence/laser_head_public.md)). If it is zero, a gate stuck on does
  nothing between layers, and inside a layer it marks along the jumps, which the layer photo shows. If 0 V gives
  the 10 % floor, the laser stands on the middle of the bed through every recoat, and the blade passes under it.
  Test A2's second step measures it. F19 then goes from later to should-fix if the answer is not zero, because
  it is the only automatic check in the machine that sees a gate stuck on before the first list.
- It supports the gate review's request to run its bench check armed, on every board that will drive a laser. No
  other part of the machine would see a pulse of that length.

## 3. What a standing beam does, and what ends it if nothing else does

- **The laser may end it itself.** The repo's back-reflection study estimates that a standing beam digs a
  symmetric keyhole that returns up to 150 W to the laser (estimate: `fast-track/README.md`, issue 451). IPG's
  guides say a high back reflection switches emission off and latches a status bit until it is reset (maker,
  generic guide). The threshold for this unit is "pre-installed" and unknown, and whether this used unit has the
  protection at all is still owed in writing (`safety.md` section 4.2). So the standing beam is first a risk to the
  laser. That is why the 250 ms in S2 is rated must-fix.
- **The enclosure must hold it passively.** Rule LAS-13 and `safety.md` section 4.2 already require that, with no
  credit for scanning (item 4). The dwell limit must not be counted there.
- **The plate and the part take it.** 250 ms at the default 300 W ceiling is 75 J in one spot.

## 4. Findings

**B1. For the T3 bed the firmware allows a longer gate-on time than a short-running board will pass, and nothing
checks that JP2 is fitted (should-fix; firmware limits and the bring-up list; a small board option).**

- **Where:** `default_limits()` in `ftctl/hw/xy2.py` lines 400-427 (PR 556); JP2 and the dwell timer U52
  (`design/spec.md` section 3a); `bring-up/CHECKLIST.md` step 8 (PR 649).
- **What goes wrong:** the T3 bed's contours hold the gate for 293 ms, so that bed needs JP2 fitted: without it
  the board cuts the gate at 75-134 ms. The firmware's limit for the bed is 400 ms, set against "the board's
  dwell timer is 430 ms with JP2". But 430 ms is the nominal value: the simulated range is 324 to 574 ms. A board
  at the short end passes the 293 ms contour with 10 % to spare and trips on any run between 324 and 400 ms that
  the firmware has accepted. The Pico cannot read JP2, so a board with the jumper missing (a spare, for instance)
  is accepted, purged and heated, and then stops at the first contour with a PERMIT fault. The bring-up list
  records each board's time with JP2 open only. For the round beds the same mismatch is smaller: the firmware
  allows 100 ms and a short board cuts at 75 ms, against programs that hold 50.2 ms at most.
- **How I checked:** verified by reading the three files. The times are simulated (`sim/spice/README.md`) and the
  293 ms and 50.2 ms are the firmware comment's own figures. Nothing was measured.
- **Second check (10:48 UTC), on the firmware's own C core:** [`checks/gate_on_runs.py`](checks/gate_on_runs.py)
  ran both committed build programs through PR 556's driver into the C core and counted the frames with the gate
  on, which is what the dwell timer would see. The two figures were worked out for the RTC4 card; on this path
  they come out the same: the longest unbroken gate is **292.72 ms** on the T3 bed (layers 0 and 200) and
  **50.24 ms** on the Ø40 (five layers), simulated. Then single 100 mm marks on the T3 bed: the C core accepted
  and ran gate-on times of 300, 330, 360 and 390 ms, and 410 ms was refused (`GATE_LONG`). Three of those four
  are longer than the shortest simulated board time with JP2 fitted, 323.6 ms. With JP2 open the 292.72 ms
  contour is 2.2 times the longest board time (133.6 ms), so a T3 build on a board without the jumper stops at
  its first contour on every board, not only a short one. A T3 layer sent to a controller set for the Ø40 bed is
  refused (`BOX`), so the wrong limits row fails safe.
- **What the board's own notes already say:** `sim/spice/README.md` change 1 lists the thin margin against the
  293 ms contours (1.10 times at the short corner) and proposes C62 = 3.9 µF, which would give about 369 ms
  there. That finding is theirs. What this one adds is the firmware's side: its 400 ms limit is above the short
  corner with either capacitor, and neither the firmware nor the bring-up list knows whether JP2 is fitted.
- **What the procedures thread already says (added 11:39 UTC):** PR 505 found the other half of this on Dec 18. The
  commissioning lists hold the gate far past the limit (PR 508's power ladder for 5 s, its dump circle for about
  1 s), so its alignment draft cuts every list into gates of 50 ms or less, and its lockout draft fits JP2 only
  for the T3 bed and logs both jumpers (README section 4 finding 21; `06d-alignment.md` rule 13;
  `06f-lockout-tagout.md` section 4). PR 556's own rule (`GATE_LONG`, 100 ms) refuses both
  lists when they are loaded, before the board's timer is reached: I ran PR 508's builders through PR 556's driver
  ([`checks/commissioning_lists.py`](checks/commissioning_lists.py), simulated, 11:47 UTC). One loop of the dump
  circle passes, and on this controller it holds the gate for 40.7 ms, not the 31 ms that the circle's length
  gives: the gate stays on through the polygon delay at each of its 36 corners. That is still under their 50 ms
  and under the board's 75.3 ms short corner (1.85 times). The T3 bed's margin with JP2 fitted is what this
  finding adds.
- **How sure:** high that the numbers disagree. Whether any board is that short: unknown until step 8 is run.
- **Smallest fix:** in bring-up step 8, measure each board's dwell time with JP2 fitted as well as open, and write
  both on the board's sheet. Set each bed's `gate_on_max` under the installed board's measured time, not the
  nominal one. Add "JP2 fitted? measured time?" to the spare-board swap list (item 6). PR 649 and PR 556's bench
  list.
- **Board option, withdrawn:** I first proposed bringing JP2's state to a spare GPIO, so the firmware could refuse
  a bed whose gate-on limit is longer than the board's. The gate review notes that every GPIO is in use, and the
  measured time on the board's sheet does the job with no parts ([item 7](7-changes.md)).

**B2. The firmware and the supervisor ignore the two status bits that say a mirror is not where it was told to be
(should-fix as a bench question; firmware).**

- **Where:** `status_bits` in `ftctl/hw/xy2.py` (PosAck X and Y are named, bits 3 and 4), `_check()` and `arm()`
  in `supervisor.py` (only `power` and `temp` are tested), the firmware's status mask (0).
- **What goes wrong:** a jammed or dead axis with the head's supply still good is seen by nothing (section 2).
  PosAck is the head's own signal for exactly that.
- **Why it is a bench question first:** PosAck drops whenever the error passes 0.5 % of the field, which a long
  jump will do for a moment. It needs a filter (for example: PosAck low for more than a few milliseconds while the
  gate is on), and the filter's length has to come from watching this head.
- **How sure:** medium. The bit's meaning is from the hurrySCAN 10 manual, and SCANLAB's and another maker's
  tables disagree on which bit is X and which is Y.
- **Second check (13:20 UTC):** [`checks/posack_ignored.py`](checks/posack_ignored.py), on the firmware's C core
  at PR 556's `9ebcd61a`, simulated. With PosAck X or Y low in both copies of the status byte from 20 ms into a
  list to its end, the list runs to its END: 84,945 frames with the bit low, 82,215 of them with the gate on, no
  fault, the controller still armed. The driver reads the bit as false and nothing uses it:
  `scanctl.require_head()` tests `power` and `temp` only, and the default mask since S2's fix is those two bits.
  With the two PosAck bits added to the mask by hand, the controller stops at once with `HEAD_STATUS`, as it does
  for TempOK with the default mask. So one mask value switches the path on. What is missing is the filter: the
  firmware acts on a single frame (F23), and a real head drops PosAck for a moment on every long jump, so the
  mask alone would end every build at its first long jump. F23's "bad on N polls running" is that filter, and
  the bench log gives N.
- **Smallest fix:** add PosAck to `PROTOCOL.md` section 6's bench list: log the status word through a test
  pattern with jumps and marks, then decide the filter and add both bits to the mask. PR 556.

**B4. The dwell timer has been tried with one long gate; a build gives it hundreds of gates less than a
millisecond apart (should-fix as a bench step; a question, not a known fault; added 11:47 UTC).**

- **Where:** U52 (74LVC1G123) with C61, 1 µF, and with JP2 another 3.3 µF (`design/spec.md` section 3a);
  the cases in `sim/spice/README.md` section 4; `bring-up/CHECKLIST.md` step 8 (PR 649).
- **What the timer is asked to do:** open a fresh window at every rising edge of the gate. The board's simulation
  tries a 50.2 ms gate, a gate held past the limit and a burst of fifty 2 µs pulses, with the one-shot as an ideal
  timer. Step 8 holds the gate once for 0.5 s.
- **What a build gives it** ([`checks/commissioning_lists.py`](checks/commissioning_lists.py), frames from the
  firmware's C core, simulated): layer 0 of the coupon program is 477 gates of 4.0 to 50.2 ms with gaps down to
  0.63 ms; layer 0 of the T3 program is 771 gates of 41.7 to 292.7 ms with gaps down to 1.33 ms; PR 508's burned
  grid is 155 gates of 1.3 to 3.3 ms, 0.83 ms apart.
- **Why I ask:** the maker gives the part's pulse width with 28 pF, 0.01 µF and 0.1 µF, and its retrigger time
  grows with the capacitor (TI's SN74LVC1G123 data sheet, sections 5.6 to 5.9 and figure 5-7, read today). The
  board uses 1 µF and 4.3 µF. The simulation notes know this and widen the timing constant as an estimate.
  Nothing I read says what the real part does when it is triggered again 0.6 ms after a 40 ms gate with a
  capacitor that size.
- **What could go wrong:** a window that comes up short clears the latch in the middle of a layer and ends the
  build, dark. A window that comes up long makes the limit looser than the board's sheet says. I have no evidence
  of either.
- **How sure:** low that there is a problem. High that it is untested, in simulation and in the bring-up list.
- **Smallest fix:** one more bring-up step on the first board: a minute of 40 ms on and 0.6 ms off with JP2 open,
  then 250 ms on and 1.3 ms off with JP2 fitted: no trip. Then step 8's long gate straight after: it must still
  trip inside its band. PR 649. If either fails it is a matter for the gate review, and it applies to every
  round of the board alike.
- **The shortest gap the controller lets through is 10 µs (added 14:54 UTC).** Firmware 2.0.5 (PR 556,
  `1e5a3d36`) limits a stretch of gate-on time, and a stretch ends when the gate is off for one 0.5 µs cell or
  more. Through the driver, six 61 ms marks end to end at six powers come out as six gates of 61.3 ms: 0.30 ms
  apart with the committed timing, and 0.01 ms apart (one frame) with the scan program's mark delay set to
  0.26 ms; at 0.25 ms they join and are refused ([`checks/joined_marks.py`](checks/joined_marks.py), cases 1, 8
  and 5; simulated, d40 bed, the same on firmware 2.0.4). The controller counts those as six gates of 61 ms,
  each under its 67.8 ms limit. Whether U52 opens a fresh window after a gap of 10 µs is the question above at
  its sharpest: if it does not, the board sees one gate of 366 ms and its timer cuts the layer. So the bench
  step should end with the shortest gap, 61 ms on and 10 µs off. If the timer needs longer than that, the
  controller's rule can take a least gap for a new stretch (PR 556), set from what the bench finds.

**B3. A lost data pair is seen by nothing (later; no fix proposed on the board).**

- **What it would take to see it:** the mirrors' real position, which the board does not have, or a second look at
  the process (the planned photodiode or camera). A read-back of the board's own line drivers would catch a dead
  driver channel but not a broken wire, and it adds parts on the isolated side. I would not add it.
- **What limits it today:** the list's own length (one layer), the next layer's photograph if someone looks, and
  the fact that it takes a single-pair fault in a shielded, strain-relieved cable.
- **Cheap help:** run a small square with the guide beam and look at it. A dead axis draws a line. PR 505's
  alignment draft already does this when the head arrives and "again after work on the board" (task A4, box
  open). I first wrote "daily" (corrected 11:39 UTC): that needs the lid open before every build, and a guide-beam
  command that no program has yet.

## 5. What I did not check

Whether SCANLAB's head holds its last position, parks or runs to a stop when the clock stops or a frame is bad: no
public SCANLAB text says, and its manuals warn only that a powered head without a live controller may deflect the
beam "in an arbitrary direction". A bench test with the guide beam, pulling J2 and then each pair in turn, would
answer it in ten minutes and should be on the head's arrival list.
