# P-06a Operating SOP: running a build on FT-1

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18 (issue 491;
> independent review fixes). Closes the SOP part of the every-step video's gap at 2:14:14 (beat 6.0011): "Not written
> yet: the SOP, the service procedure and the training records". This is the SOP posted in the wall holder by the
> strip doors (parts.csv S11), with its emergency section (§9), as the College of Engineering's lab safety plan asks
> (*source*: S11's note). **Template:** BYU's metal-AM lab's Class 4 SOP and the LSO's SOP template were to be asked
> for on day 0 (`day0/README.md` §1 and §5); neither is in the repo yet. Until they are, this draft follows PR 266's
> SOP outline (`desktop-lpbf/safety.md` §12) cut down to FT-1, and NIH's SOP template for 3D printers with metal
> powders (*source*: NIH Division of Safety, `3d-printing-sop-for-metal-powders.docx`, read 2026-12-17). Move it into
> BYU's template when that arrives. Reviewers: the LSO (§2, §4, §9.3, questions LSO-O1 to LSO-O8 and LSO-R1) and EHS
> (§3, §6, §9, questions EHS-O1 to EHS-O7) in [`questions-ehs-lso.md`](questions-ehs-lso.md). **The machine it is
> written for** is the `now` machine of the $35,000 plan ([`budget-35k/README.md`](../budget-35k/README.md)): powder
> weighed out in an argon-flushed glove bag (no glovebox yet), the room's own Class D extinguisher (an Amerex B570), the
> lab's Nilfisk vacuum once it passes its checks, and one argon cylinder, with the scan controller board (issue 551)
> in place of the Windows PC. The layer camera (MON1), the exhaust's percent-range O₂ transmitter (G6) and the extra
> thermocouples (MON6) come after the first coupons; the steps below say what is done without them.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Scope

- **Covers:** a build on FT-1 in CB 154 on the Ø40 heated well, in aluminum alloy powder (AlSi10Mg first), from the
  day's checks to the box opened after the build. The T3 bed needs a second argon cylinder on a header, which waits
  for the College's industrial hygienist (§4.1 step 4); this SOP adds it when that is settled.
- **Doesn't cover:** commissioning (S1, S2, FT-0's rungs and the LSO's Class 1 check follow the commissioning plan,
  README §3.11, until the LSO accepts the machine); service with the box open ([P-06b](06b-service.md)); the HEPA change
  ([P-08a](08a-hepa-change.md)); powder work away from the machine (P-07a to P-07h).
- **Until the LSO's Class 1 check has passed,** every emission is treated as Class 4: the people in the powder
  enclosure wear the LG1 eyewear (S2) and the NOTICE sign (S10) is posted at the strip doors (*source*:
  `day0/safety-equipment.md` §1). §4 marks the steps this changes.

## 2. Who may run it

- **Only people on the authorized-user list** posted in S11, trained to level B ([P-06c](06c-training-records.md);
  which of BYU's laser courses a user of a Class 1 machine needs is question LSO-O3). A level A user may do the powder
  steps under a level B user.
- **One person is responsible for each build** from the purge to safe-to-open, named in the attendance log
  ([P-07i](07i-attendance.md)).
- **The key** (the key switch in the chain, README §3.7) stays with the person responsible while a build runs, and
  otherwise in a place the LSO agrees (question LSO-O1).

## 3. Hazards and what controls them

| Hazard | Where it is | What controls it | Source |
|---|---|---|---|
| Laser: a 400 W, 1070 nm fiber laser (Class 4) inside the box | the beam path from the collimator to the plate | the closed 304 stainless box; the lid and beam-tube switches through the G9SE-201 safety relay to the laser's two interlock loops; E-stop; key switch; stray-beam thermostats; `ftctl` has no mode that emits with a guard open; the scan controller board's own gate (two watchdogs, an O₂ and sample-valve permit, a host heartbeat and a dwell limit, latched until its RESET), which is control, not part of the chain; the amber and red lights warn before and during emission ([P-06e](06e-emission-light-signs.md)) | README §3.7; `day0/safety-equipment.md` §1; `control/scan-controller/README.md` |
| Combustible metal dust: the powder, and the condensate (fume) it leaves on the walls, the cover slide and the HEPA | the hopper, the bed, the overflow and cup, the box walls, the HEPA | argon in the box while hot; vent only below 60 °C (*estimate*, `config.py` `open_plate_C`); bonded transfers, no compressed air, oil-damp wipes (question EHS-W5); small inventory | NFPA 660 ch. 22 as README §3.7 cites it; P-07a to P-07h |
| Argon (asphyxiant) | the cylinder, the panel, the box's exhaust to the building exhaust | the room O₂ monitor (S4), which closes FT-1's two argon solenoids in hardware (K4) and stops `ftctl` (ROOM_O2_LOW), though the cylinder, its regulator and the line up to the solenoids stay pressurized; one cylinder, strapped at two heights (S22) | README §3.7a; control README §1.2 and §3 |
| Hot surfaces | the plate and well block at 200 °C; the box walls near them | heaters only under argon; the 240 °C latching limit controller on its own thermocouple; the lid opens only after the plate is under 60 °C (*estimate*) | `config.py`; README §3.5 |
| Inhaled powder and fines | any open powder: the hopper fill, depowdering, sieving, cleaning | the argon-flushed glove bag for weighing out ([P-07a](07a-hopper-fill.md) §4); for open powder (the hopper fill at the machine, depowdering, cleaning), the lab's full-face respirator with NIOSH P100 filters, on a person fit-tested for it, inside BYU's respirator program (whether it is required is EHS's to say, question EHS-P1), and a second person in the room (EHS-P4) | `budget-35k/README.md` (the glove bag; the lab's two full-face respirators, in place of parts.csv S13 and S14's half mask) |
| Electrical | the laser's own 208/240 V circuit; the cabinet's, the stages' and the chiller's 120 V plugs; 24 V heaters | a lockable disconnect for the laser and plug lockouts for the rest, for any service ([P-06f](06f-lockout-tagout.md)) | README §3.10; parts.csv S26 |
| Moving parts | the recoater and the piston | low force; the lid is shut while they move in a build; a safe stop stops both; hands go into the box only with `ftctl` in IDLE or SAFE TO OPEN, no motion command running and the key out, and anything longer is P-06f's lockout of the stages (E4) | control README §1.1 |
| Water near aluminum | the chiller loop through the box | no water on aluminum powder or fines, ever; leaks stop the laser (flow switch) | control README §1.2 (COOLING_FAULT) |

## 4. Before the build

### 4.1 Once a day, before the first build (*source*: the maintenance plan's daily list, `desktop-lpbf/reliability/maintenance-plan.md`)

1. The room O₂ monitor reads about 20.9 % and its self-test passes. If not, no argon: stop and call EHS (§9.2).
2. The room's Class D extinguisher (the Amerex B570 that `budget-35k/README.md` counts as the room's, within 75 ft of
   travel of the bench, NFPA 10) and the spill kit (S19, with its Met-L-X pail) are in their places; the way to the
   building's plumbed eyewash is clear (FT-1 has no eyewash of its own: S28 waits until EHS asks). **Before the first
   powder,** EHS confirms the extinguisher's place, mounting and tag, an eyewash within 10 s and a first-aid kit
   (question EHS-O7): `day0/safety-equipment.md` still lists the room's Class D as unknown.
3. The chiller or cooling loop is on, at its setpoint and flowing before the laser is switched on.
4. **Check the one argon cylinder holds the day's builds.** FT-1 runs on one rented size-300 cylinder, about
   9.5 std m³ when full (*source*: parts.csv G2b), with no header to switch to a second. Read its gauge: what is left
   is that share of 9.5 std m³, at the fill pressure on its label. A Ø40 build needs 1.6–3.0 m³ while building, about
   0.4 m³ at the build flow while the plate heats and 0.06–0.18 m³ for the purge, so about 2–4 builds a cylinder
   (*model*, README §3.4), plus the cool-down's hold flow (§6). If what is left is less than that plus 30 %
   (maintenance plan), change the cylinder before the build, never during it, and order the next fill when one more
   build won't fit. **To change it** (between builds only, by someone trained on cylinders; who trains them is
   EHS's, question EHS-O5): close the cylinder valve; bleed the regulator through the panel until both gauges read
   zero; take the regulator off and cap the empty; move cylinders only capped and on a cylinder cart; strap the full
   one at two heights (S22) before its cap comes off; fit the regulator (CGA 580) with a sound washer; open the valve
   slowly and leak-check the joint with soap solution (*estimate* of the method); log the swap in the service log
   (task "cylinder change"). Purging the line after a swap is the gas panel's to write (*gap*: PR 506, open).
   A T3 build (about 15 std m³, *model* README §3.4) can't run on one cylinder: it waits for the second cylinder and
   its header (G2b), which wait for the College's industrial hygienist (at most two cylinders in the booth, not
   manifolded, or ask first; FT-1's count toward the atomizer's two if they stand there; `budget-35k/README.md`;
   question EHS-O5).
5. Read the HEPA's pressure drop and the last build's log; act on anything flagged, and change the element at
   [P-08a](08a-hepa-change.md) §2's point. (*Gap:* FT-1's design has no gauge on the HEPA yet, beat 8.0061; PR 517,
   still open, adds one (G4b). Until it is fitted, log "not read" and the builds since the last change.) Once the
   housing's isolation valves are fitted ([P-08a](08a-hepa-change.md) §6), check that both are open, with their
   handles tied open: a shut valve stops the cross-flow and pushes the box toward its relief.
6. **The chain's proof test, with the laser off:** `ftctl`'s `chain_proof_test` asks you to open the E-stop, the key,
   the lid and the beam tube one at a time; each must drop SAFETY_OK on its own, and the chain re-arms with SAFETY
   RESET (*source*: `control/ftctl/commission.py`). Then the emission light's half of the test: press LASER START
   with emission off (EMOFF), so amber lights and the laser can't emit, and open each device again: amber goes dark
   within 500 ms each time ([P-06e](06e-emission-light-signs.md) §3; `day0/safety-equipment.md` §2 row 6). Any
   device that doesn't open the chain: stop, tag the machine "Do not use", and tell the person in charge of the
   machine. No build until it is fixed and the test passes.

### 4.2 Every build

Hands go into the box only with `ftctl` in IDLE (or SAFE TO OPEN), no motion command running and the key out; the
piston and the recoater are moved only with hands out of the box ([P-07a](07a-hopper-fill.md),
[P-07d](07d-substrate-disc.md)).

1. **Fit and check the substrate disc** ([P-07d](07d-substrate-disc.md)): bead-blasted, never polished; screws torqued;
   level.
2. **Fit a clean cover slide** under the window; scrap one that is pitted or has burned-in spots (maintenance plan,
   every build).
3. **Look along the blade's silicone cord**; cut a new one at any nick (maintenance plan).
4. **Clean the gap around the plate** and check the piston runs its full stroke. Vacuum it only with the lab's Nilfisk
   CFM 118EXP, and only once it has passed its two checks: its nameplate shows Class II Div 1 Group E, and Nilfisk has
   accepted AlSi10Mg in writing (`budget-35k/README.md`; question EHS-P5). Until then, brush it out
   ([P-07e](07e-depowder.md) §3 step 7).
5. **Empty the overflow and the calibration cup** ([P-07c](07c-cup-overflow-refill.md)); **weigh out a dried lot in
   the glove bag** ([P-07a](07a-hopper-fill.md) §4); **then fill the hopper in the box,** at the machine with the lid
   open, in the PPE for open powder and with a second person in the room (P-07a §5; question EHS-P4). If the lot is
   new, calibrate the dose ([P-07c](07c-cup-overflow-refill.md) §2).
6. **Check the build file:** the right bed, the right program, the build start for this disc (P-07d), and its argon
   need against what is left in the cylinder, plus 30 % (§4.1 step 4; maintenance plan).
7. **Close the lid,** latch it, and check the beam tube is on.
8. **Before the Class 1 check has passed only:** post the NOTICE sign (S10) at the strip doors, and everyone inside
   the strip doors puts on LG1 eyewear (S2) before step 9 (*source*: `day0/safety-equipment.md` §1).
9. **Start the build in `ftctl`.** First, with the box still in air, check that the P1 BYPASS test plug is out: the
   alignment log's last row says so (`permit_bypass`), and the board reports P1 not made ([P-06d](06d-alignment.md)
   rule 12; *gap*: `ftctl` doesn't show the board's permits yet). `ftctl` purges, heats, homes and then asks you to
   arm (*source*: `control/ftctl/supervisor.py`; *gap*: with the exhaust's percent O₂ transmitter, G6, cut to `later`,
   `ftctl` as written faults on its missing signal and never opens the trace analyzer's sample valve, so it can't
   purge; [README](README.md) §4 finding 20):
   - "Close the lid, turn the key on, press SAFETY RESET";
   - "Press LASER START".
   `ftctl` then sends EMON, and the red lamp lights. Then press PERMIT RESET, the scan controller board's panel button
   on J9. The board's permit sets only while every permit holds (the trace analyzer's O₂ relay and the sample valve,
   the host heartbeat), and it starts off at power-up (*source*: `control/scan-controller/design/spec.md` §3a). **No
   station has the button yet** (*gap*), and the board's own RESET, SW2, is inside a box that
   [P-06f](06f-lockout-tagout.md) §4 opens only under lockout, with the board off. So until the button is wired, no
   build runs unless the LSO agrees another way (question LSO-L5; P-06d rule 14). After the permit drops mid-build,
   find and log the cause before pressing it (§7 step 4).
   It won't arm with a contact in the chain open, or with the laser's back-reflection alarm standing (issue 451). The
   operator's screen and commands are still to be written (*gap*); this SOP names `ftctl`'s states, not buttons.
   **Watch the lights at the day's first arm:** amber at LASER START, then the red tier and the red EMISSION ON lamp
   when the laser is switched on, before the first layer. If either stays dark, stop the build before the first layer
   and tag the machine ([P-06e](06e-emission-light-signs.md) §3).
10. **Sign the attendance log** ([P-07i](07i-attendance.md)) with the build id and the time.

## 5. During the build

- **Attendance** follows [P-07i](07i-attendance.md). Until an alarm reaches the operator outside CB 154 (question
  EHS-A2), the operator or a second trained person stays in the room for the whole build; commissioning builds (until
  the Class 1 check and P-07i §2.A's run of builds with no safety stop) are also watched in person for the first
  hour.
- **What to watch:** the O₂ trend, the plate and block temperatures, the cylinder's gauge and the flow, and the
  lights. FT-1 has no layer camera yet (MON1 comes after the first coupons, `budget-35k/README.md`), so nobody sees the
  bed during a build: a short feed or a part standing proud shows only when the box is opened (*gap*). Until the
  camera comes, spreading is checked by eye on test layers, cold, with the lid open and the key out, as in the
  dose calibration ([P-07c](07c-cup-overflow-refill.md) §2), and the first builds are short (*estimate*).
- **What `ftctl` does on its own** (*source*: control README §1.1–1.2): holds before a layer above 1000 ppm O₂ or a box
  air above 45 °C (the Zaber stages are rated to 50 °C); aborts a layer above 1500 ppm (*source*: `config.py`: 1000
  ppm is EOS's threshold for aluminum, 1500 ppm an *estimate*; question EHS-D5); safe-stops on any fault in its list
  (the chain, the laser, back reflection, cooling, O₂, room O₂, the stages, thermocouples, over-temperature, the
  window ring, stray beam and others, control README §1.2). (*Gap*: as written, `ftctl` also needs the window-ring,
  beam-tube and box-air thermocouples (MON6) and the exhaust's percent-range O₂ transmitter (G6), and faults or waits
  without them; both come after the first coupons. [README](README.md) §4, findings 10 and 13.)
- **Never open the lid during a build.** The chain cuts the laser, but the plate is at 200 °C and the box is full of
  argon and fresh condensate. A planned stop to refill the hopper or empty the overflow is not allowed yet
  ([P-07c](07c-cup-overflow-refill.md) §4).
- **Never lean on the lid,** shut or open, and never push the open lid backward. A full lean, 1,000 N on its front edge,
  puts 216 MPa at the clamps, and pushing the open lid back puts about 205 MPa into the flange under the hinge, both
  past the 140 MPa working limit (*model*: [box-feet](../shop/box-feet/README.md) §5). The lid's top is at or above
  elbow height, so put tools and forearms on the bench, not on the box.
- **A reading that looks wrong** (the O₂ creeping up layer after layer, a temperature drifting, the flow falling, a
  noise from the recoater): stop the build gracefully (`request_stop`), let it cool and vent (§6), and log why. Once
  the layer camera is fitted, a frame that looks wrong (a streak across the bed, a part standing proud, a bare patch
  two layers running) is a reason too.

## 6. After the build

1. **`ftctl` ends the build itself** (*source*: control README §1.1): EMOFF, heaters off, argon at the hold flow until
   the plate and block are under 60 °C (COOLDOWN, *estimate*), then argon off and air in slowly through the inlet
   filter until the percent-range sensor reads at least 19.5 % O₂ (VENT; NIST AMMT's rule, *source*), then SAFE TO
   OPEN and the beacon. For the first coupon build that is about 47 min of cooling and 19 min of venting (*model*,
   beats 7.0057 and 7.0058). (*Gap*: the percent-range sensor, G6, comes after the first coupons. The $35,000 plan
   opens the lid after a timed air purge instead, with the room O₂ monitor still guarding people
   (`budget-35k/decisions.csv`), but `ftctl`'s VENT still waits for G6's reading; until one of the two changes, vent
   by hand for the time in §7 step 3. [README](README.md) §4, finding 10.)
2. **Don't open before SAFE TO OPEN.** If you must (a person or a fire, never for the build), see §9.
3. **Key off and out** once the build is done.
4. **Open the lid with the PPE for open powder** (the full-face respirator with NIOSH P100 filters, which also covers
   the eyes, the FR coat and nitrile gloves, [P-07a](07a-hopper-fill.md) §2), with a second person in the room
   (question EHS-P4), and depowder ([P-07e](07e-depowder.md)).
   Then the powder goes to reuse or waste
   ([P-07f](07f-powder-reuse.md), [P-07h](07h-fines-waste.md)), the coupons to the saw ([P-07g](07g-coupon-removal.md)),
   and the disc to its log ([P-07d](07d-substrate-disc.md)).
5. **Log:** `ftctl`'s build log is kept with the build's files; note the HEPA's pressure drop, the powder used and
   recovered (powder log), any stop in the downtime log (`desktop-lpbf/reliability/downtime-log.csv`), and close the
   attendance log entry.

## 7. After a fault or a safe stop

`ftctl`'s safe stop (*source*: control README §1.1): stops the scan, EMOFF, stops both stages where they are, vibrator
off, heaters off, argon kept flowing unless the room's O₂ is low. The layer in progress is logged incomplete.
PR 510 (still open) adds a hold (HELD) after some faults instead of a stop. It is off by default until the LSO and EHS
have reviewed it, and this SOP assumes it stays off: every fault ends the build (question LSO-O5).

1. **Read the fault code and the log** before touching anything. Note the time and the code in the downtime log.
2. **Keep the lid shut** while the plate is hot. The box is under argon; let it cool.
3. **To vent after a safe stop** (*gap*: `ftctl` has no command that runs the cool-down and vent after a safe stop; its
   safe stop ends in STOPPED. Until one is written, an operator does it by hand): when the plate and block read under
   60 °C, close the argon at the panel, open the slow vent, and wait for the exhaust's percent-range O₂ transmitter
   (parts.csv G6) to read at least 19.5 %. Until G6 is fitted, vent for a set time instead (*gap*: how long is
   for EHS to set, question EHS-O4; *estimate*: at least the 19 min of the model in §6, step 1, which assumes a
   10 L/min air flow through the inlet filter, `config.py` `vent_flow_Lpm`, itself an estimate: set the vent's
   flowmeter to at least that). Read a portable O₂ meter at the lid's edge as it starts to open (borrowed from EHS, if
   EHS can lend one) and close it again if the meter reads under 19.5 %. Then open as in §6.
4. **Don't re-arm** until the cause is found:
   - BACK_REFLECTION: inspect the plate and the layer, and the optics with the box open on the guide laser only
     ([P-06b](06b-service.md)); then reset the laser's errors (*source*: control README §1.2).
   - INTERLOCK_OPEN or STRAY_BEAM with nobody at the lid: tag the machine "Do not use" and tell the person in charge of
     the machine and the LSO (question LSO-O2: which stops the LSO wants to hear about).
   - ROOM_O2_LOW: §9.2.
   - A trip of the scan controller board's permits (the O₂ relay or the sample valve, the host heartbeat, the dwell
     limit) latches its gate off until its RESET: find why before pressing it (`control/scan-controller/README.md`).
   - Any fault you don't understand: stop and ask; don't retry.
5. **A held or stopped build's parts** are marked, and kept out of fatigue tests unless the mark is machined away
   (maintenance plan, "If the build is held").

## 8. End of the day

The laser off and keyed off, the key put away (§2); argon closed at the cylinder; the chiller left running or switched
off as IPG's and TEYU's manuals say (*gap*: neither is in the repo yet), and never set below the dew point (IPG asks
21–25 °C at the laser's inlet, "always above dew point", *source*: `budget-35k/README.md`, "Cooling"); powder and
waste in closed, labeled metal containers in their places (*source*: the maintenance plan's daily list); the room's
powder inventory updated ([P-07f](07f-powder-reuse.md) §4).

## 9. Emergencies (the posted section)

The full plan, with what happens after each, is [P-08c](08c-incident-plan.md). **The posted copy carries the names
and phone numbers** of the people in charge of the machine, the LSO's office and EHS; this public draft leaves them
out. Campus emergencies: **911**.

### 9.1 Fire, smoke or a glow in the box

1. Press the E-stop. It opens the laser's interlock loops and drops the heaters; `ftctl` then safe-stops the stages.
   It doesn't cut mains (*source*: control README §3).
2. Leave the lid shut. A fire inside the closed box under argon has little oxygen; opening it feeds it (*estimate*;
   the safe stop keeps the argon flowing unless the room's O₂ is low, control README §1.1).
3. If anything burns outside the box, or the box glows or smokes: leave, pull the fire alarm, call 911. Tell the fire
   department there is aluminum powder, argon cylinders and a Class 4 laser.
4. **Never water, CO₂, a foam or compressed air on a metal fire.** A small fire may be fought only by a person trained
   on the room's Class D extinguisher (the Amerex B570) or by smothering it with the Class D agent or dry sand (S19);
   otherwise leave.
5. Report any use of an extinguisher to Risk Management (*source*: `safety.md` §12 item 9).

### 9.2 Room O₂ alarm

1. Leave the room. Don't go back in to shut anything. The monitor closes FT-1's two argon solenoids in hardware (K4)
   and `ftctl` safe-stops (*source*: control README §1.2 and §3), but the cylinder valve, the regulator and the line
   up to the solenoids stay pressurized, so a leak there goes on. A whole cylinder in the powder enclosure would take
   its O₂ to about 17 % (*model*, question EHS-O6).
2. Keep others out and call EHS; call 911 if anyone is down inside, and tell them argon is in use and the cylinder
   valve is open. Nobody goes in until EHS or the fire department says so (PR 266's outline says no entry without
   SCBA and a second person, `safety.md` §12 item 9: an outline, not EHS's rule). The alarm is reset only once O₂
   reads at least 20.5 % at every sensor (*source*: `safety.md` §5.2).
3. Re-entry, closing the cylinder and the restart: as EHS says (questions EHS-O1 and EHS-O6).

### 9.3 Laser exposure, or a suspected one

1. E-stop, key off.
2. Get the eyes or the skin seen the same hour by a doctor (an eye doctor for an eye); tell them it was a 1070 nm,
   400 W fiber laser (*source*: `safety.md` §12 item 9).
3. Report to the LSO and Risk Management. Don't touch the machine until the LSO says so.

### 9.4 Powder on a person, in the eyes, or breathed in

- Eyes: the building's plumbed eyewash for 15 minutes (FT-1 has no station of its own; S28 waits until EHS asks,
  `budget-35k/README.md`; that one is within 10 s is EHS-O7's to confirm); then medical care.
- Skin and clothes: brush off away from any ignition source; wash with soap and water; bag the clothes
  ([P-07b](07b-spill-response.md) §6).
- Breathed in, with coughing or shortness of breath: fresh air; medical care.

### 9.5 Burns, cuts, electrical shock

- A burn: brush any powder off first, then cool running water (first-aid practice; the posted first-aid text is
  EHS's to confirm, question EHS-O2); the building's first-aid kit (S27 waits until EHS asks); medical care for
  anything more than a small one.
- Electrical shock: don't touch the person until the power is off (the laser's disconnect, the machine's plug); 911.

### 9.6 Water leak, power cut

- A chiller leak: the laser stops on its flow switch; E-stop; don't let water reach powder; damp-wipe only after the
  powder is safe ([P-07b](07b-spill-response.md)).
- A power cut: everything stops at once (the laser, the heaters, the Pi, the 24 V control and the stages), the argon
  valves close because they are normally closed, and the room's O₂ monitor is dark until the mains return (*source*:
  PR 500, open, `install/ups.md`). Leave the lid shut, and treat the box as hot and under argon until the power is
  back and the plate reads under 60 °C; then vent as in §7.3. Nothing hazardous restarts by itself: the chain needs
  SAFETY RESET, the laser its key and LASER START. The stages lose their positions, so move the recoater clear of the
  part before they home (*gap*: whether the used Zaber may be pushed by hand unpowered). The UPS is `later` (PR 500;
  beat 8.0084), and PR 510, still open, teaches `ftctl` to read one and resume from its state file.

## 10. Records

`ftctl`'s build log; the attendance log ([`forms/attendance-log.csv`](forms/attendance-log.csv)); the powder log
([`forms/powder-log.csv`](forms/powder-log.csv)); the disc log ([`forms/disc-log.csv`](forms/disc-log.csv)); the
downtime log (`desktop-lpbf/reliability/downtime-log.csv`); training records ([P-06c](06c-training-records.md)).

## 11. Approval

| | Role | Date |
|---|---|---|
| Written by | the lab (this draft) | 2026-12-17; revised 2026-12-18 |
| Reviewed | EHS | |
| Reviewed | the LSO | |
| Approved | the PI | |

The signed copy is kept by the lab, not in this public repo. Who signs it, and whether it must move into BYU's
template first, is the LSO's to say (question LSO-O4). Review the SOP each year, after any change to the machine or the
powder, and after any incident (*estimate*; NFPA's management of change, [P-08b](08b-dust-hazard-analysis.md);
whether EHS re-approves each change is question EHS-O3).
