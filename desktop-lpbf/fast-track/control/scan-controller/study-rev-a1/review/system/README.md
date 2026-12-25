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
the machine model is in `model/`, two more findings came out of it (S4, S5), one from the makers' documents (S6),
and four from following the wires and the purchase list off the board (S7 to S10). All seven items are written:
[interfaces](1-interfaces.md), [sequences](2-sequences.md), [beam stopped](3-beam-stopped.md),
[safety split](4-safety-split.md), [software](5-software.md), [people](6-people.md) and
[the changes, on the board and elsewhere](7-changes.md). Second checks of S2 to S5, S8, S9 and B1 are done and
are written into each finding; they confirmed all seven and turned up S11, S12 and S13. S13 also corrects what
items 2 and 6 first said about pause and resume. The evidence is in two files that helper agents wrote and I
spot-checked: [`evidence/other_ends.md`](evidence/other_ends.md) (what is on the other end of every pin) and
[`evidence/laser_head_public.md`](evidence/laser_head_public.md) (what the makers' public documents say about the
laser and the head).

## Findings so far

S1 to S3, S5 and S7 to S13 need no change to the board. S4 and S6 can be closed without one, but each has a small
board option that is the cleaner fix if the board is reordered. S1 to S4, S6 and S7 have to be closed before the
laser is fired through the board. Findings B1 to B3 are in [item 3](3-beam-stopped.md), and nine smaller ones on
the software are in [item 5](5-software.md) section 4.

### S1. The host heartbeat that the gate needs has no source (must-fix; wiring, parts and host software)

- **Where:** J4 pin 4 (IN4), from cabinet terminal X4:30 by wire 851.
- **What goes wrong:** permit P2 needs a signal of 20 Hz or more on IN4 (`design/spec.md` §3a). Wire 851 starts at
  "(USB GPIO adapter, issue 549)" and is marked open. No parts list holds an adapter. No program toggles a pin: the
  host driver's "heartbeat" thread sends USB STATUS packets, which feed the firmware's own host timeout, not IN4.
  The Pi's header has no pin left ("GPIO 6, the last free pin"). With no beat, P2 stays false, the permit latch
  cannot set, and `GATE_FINAL` stays low for good. That is the safe direction, but the machine cannot mark.
- **What was known:** the wiring plan marks the adapter "open" itself, and the Dec 23 machine-fit review noted
  that "the heartbeat adapter isn't on any order". What I add: no program toggles a pin either, the Pi has no pin
  for it, and the beat has to stop when the supervisor's loop does (the fix below).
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
  the periodic status read. Add two arrival steps: emission on, gate low, analog at full scale: no light; and
  gate high, analog at 0 V: read the power. Goes to the supervisor and the laser's arrival checks.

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
- **Second check, on the firmware's C code:** with the permit input false, as it is until someone presses RESET,
  the first `start()` returns `ARM: NAK PERMIT` (`checks/c_core.py`).
- **How sure:** high.
- **Smallest fix (no board change):** an optocoupler and one resistor on J9's header, inside the box (the same
  circuit as IN1 to IN3: 24 V through 4.7 kΩ into the LED, the transistor across J9). Its 24 V side comes from a
  second contact block on the station's SAFETY RESET button, or from a button of its own, over a spare core of the
  status cable, which has six. No logic node leaves the box, and no new hole or gland is needed. Then a step in
  `arm()` that asks for the press and waits for the controller's PERMIT flag. Goes to PR 506 and PR 556.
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
- **Board option for round 4 (should-fix if the board is respun for other reasons; not a reason to respin):** put
  those two parts on the board as a fifth input like IN1 to IN3, and drop J9. The gate review also flagged J9's
  bare node for having no series resistor.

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

### S8. The purchase plan defers the percent-O2 sensor, and the control program cannot run without it (should-fix; purchases and supervisor)

- **Where:** `fast-track/budget-35k/decisions.csv`, row "Exhaust percent-O2 transmitter (G6)": "later", "defer",
  "after first coupons" (PR 294's branch, Dec 19); `ftctl/supervisor.py` `_check()` lines 288-293, `startup()`
  lines 471-475 and `finish()` line 894; `ftctl/hw/pinode.py` lines 37-51 (PR 556; PR 510's copy reads the same).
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
- **How sure:** high.
- **Smallest fix:** after each layer's wait, read the controller's fault and its end-of-list report, and raise the
  real cause; log the report's end code and frame count with the layer. Goes to PR 556 (F6 in
  [item 7](7-changes.md)).

### S12. The committed scan programs end a build on this path after a few layers, and the refusal comes after the purge and heat-up (should-fix; supervisor and scan programs)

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
