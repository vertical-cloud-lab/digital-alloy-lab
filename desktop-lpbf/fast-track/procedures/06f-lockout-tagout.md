# P-06f Lockout/tagout: FT-1's energy control procedure

> **DRAFT for review with EHS (BYU's lockout and electrical safety programs) and the laser safety officer (LSO). Not
> approved.** Version 0.2, 2026-12-18 (issue 491), revised after an independent review. Written for the LSO's request of
> 2026-12-16 (by e-mail): lockout and tagout wherever maintenance has a shock hazard. It replaces the short lockout
> table that was [P-06b](06b-service.md) §4, and covers every energy on FT-1, not only the electrical ones, because one
> lockout has to make the machine safe for the task. Written for the `now` machine under the $35,000 hardware cap
> (`budget-35k/README.md`): the Ø40 and T3 beds, the TEYU chiller on its own 120 V circuit, one argon cylinder, the used
> Zaber recoater, the BYU-built screw piston, and the scan controller board in place of the Windows PC (issue 551).
> Posted: §3's table, on one page, with the SOP in the wall holder (parts.csv S11). Reviewers: EHS (all; questions
> EHS-V1, EHS-V2, EHS-L1 to EHS-L4 and EHS-O8) and the LSO (§3 E7, §4, the board's row) in
> [`questions-ehs-lso.md`](questions-ehs-lso.md).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Purpose, scope and the rules it follows

- **Purpose:** to keep anyone working on FT-1 from being hurt by the machine starting, a circuit being live, or stored
  energy being released while they work. Shock is the hazard the LSO named; the same lockout also keeps the laser from
  emitting and the stages from moving.
- **Covers:** every service and maintenance task in [P-06b](06b-service.md) that needs a lockout (§4), the HEPA change
  ([P-08a](08a-hepa-change.md)), and any work inside the control cabinet.
- **Doesn't cover:** work inside the laser (IPG's service only), inside the chiller (TEYU's service only), and on the
  building's wiring, the laser's circuit or its disconnect (Physical Facilities). Those people use their own lockout,
  and they and we tell each other what each has locked (OSHA 1910.147(f)(2)).
- **No energized work.** Nobody works on or near exposed live parts on FT-1. Where a task seems to need it (finding a
  fault in a live supply, for example), stop: it needs BYU's electrical safety program and a qualified person
  (question EHS-L2).
- **The rules** (*source*: eCFR, read 2026-12-17):
  - OSHA 29 CFR 1910.147, the control of hazardous energy: a written procedure is required unless a machine has a
    single energy source, no stored energy and one lockout device ((c)(4)(i)'s eight conditions). FT-1 has several
    sources and stored energy, so it needs this one. In full, (c)(4)(ii): "The procedures shall clearly and
    specifically outline the scope, purpose, authorization, rules, and techniques to be utilized for the control of
    hazardous energy, and the means to enforce compliance including, but not limited to, the following: (A) A specific
    statement of the intended use of the procedure; (B) Specific procedural steps for shutting down, isolating,
    blocking and securing machines or equipment to control hazardous energy; (C) Specific procedural steps for the
    placement, removal and transfer of lockout devices or tagout devices and the responsibility for them; and (D)
    Specific requirements for testing a machine or equipment to determine and verify the effectiveness of lockout
    devices, tagout devices, and other energy control measures." Scope and purpose are above; authorization and
    enforcement are §2; the steps are §5 and §6; the tests are §5 step 7.
  - OSHA 29 CFR 1910.333(b)(2), work on de-energized electrical equipment: "Control circuit devices, such as push
    buttons, selector switches, and interlocks, may not be used as the sole means for deenergizing circuits or
    equipment. Interlocks for electric equipment may not be used as a substitute for lockout and tagging
    procedures." A qualified person verifies the de-energized condition with test equipment, and the test "shall
    also determine if any energized condition exists as a result of inadvertently induced voltage or unrelated voltage
    backfeed" ((b)(2)(iv)(B), read 2026-12-18). On FT-1 that is the laser's status lines, which bring the laser's own
    24 V into the cabinet at X4:18 and X4:19, "live with the cabinet off" (*source*: PR 506, open,
    `wiring/out/wire-list.csv`, wires 602-1 and 603-1).
  - BYU's own lockout program is behind a BYU sign-in and hasn't been read
    (*source*: `desktop-lpbf/notes/2026-11-20-safety-sources.md`); this draft moves into its form when EHS sends it
    (question EHS-V1).
- **The E-stop, the key switch and the interlock chain are not lockout.** The E-stop doesn't cut mains: the Pi, the
  scan controller board, the O₂ monitors and the argon keep running (*source*: `control/README.md` §3, written when a
  PC stood where the board is). The chain only opens the laser's interlock loops; the board's gate drops on its own
  watchdogs, but that is control, not isolation (*source*: `control/scan-controller/README.md`, "The fail-safe rule").

## 2. Who does what

| Role | Who | What |
|---|---|---|
| **Authorized person** | level C in [P-06c](06c-training-records.md), with BYU's lockout training | applies and removes their own locks and tags, verifies, does the work |
| **Affected people** | everyone else who uses CB 154 (FT-1's operators, the atomizer's users) | told before a lockout and after it ends; never touch a lock or tag, never plug in a locked plug |
| **Qualified person** (electrical) | as BYU's electrical safety program defines it (question EHS-L2) | the meter test in §5 step 7 before work inside the cabinet or anywhere 120 V or 208 V conductors are exposed |
| **The person in charge of FT-1** | named by the PI | keeps this procedure current, holds the spare keys under BYU's rule for removing an absent person's lock (§6), and arranges the yearly inspection (§7) |

**Authorization:** the person in charge of FT-1 names each authorized person, for the tasks they are signed off on,
on the authorized-user list ([P-06c](06c-training-records.md) §4). Nobody else applies or removes a lock on FT-1.
**Enforcement:** anyone who removes or defeats another person's lock or tag, or works on FT-1 without the lockout this
procedure asks for, comes off the authorized-user list until the person in charge of FT-1 and EHS have reviewed what
happened; BYU's own program's discipline applies as well (*estimate*; question EHS-V1).

## 3. FT-1's energies and where each is isolated

| # | Energy | Size | Isolation point | Device | Stored energy, and how it is released | How the isolation is verified |
|---|---|---|---|---|---|---|
| E1 | **The laser's mains (circuit A)** | 208 V single phase on a 20 A two-pole breaker: Facilities' new circuit (*source*: PR 500, open, `install/power.md` §2a, from Facilities' walkthrough of Dec 17; `control/README.md` §3 still says 15 A). The label says 200–240 V, 10 A. On 208 V both of the laser's supply terminals are live, at 120 V to ground, and its own switch or fuse may open only one of them | the lockable two-pole disconnect near the machine that the work order asks Facilities for (*source*: PR 500 §2a; `day0/README.md` §3). The laser's L6-20P plug, in the L6-20R receptacle PR 500 suggests, is downstream of it and isn't the lockout point. Never isolate at the laser's own switch | a padlock through a hasp on the disconnect (S26 kit, B0521). If Facilities fits no disconnect, the L6-20 plug needs a twist-lock plug lockout sized for it (*gap*: not bought; B0522 is the small size, for 120 V plugs) | the laser's internal capacitors stay inside its covers, which only IPG opens. Wait the discharge time IPG's manual gives before touching the laser's terminals (*gap* until the manual arrives) | the laser's panel lights out; press LASER START: no amber tier ([P-06e](06e-emission-light-signs.md) §2). (*Gap*: the `now` station, B0426, has no LASER START button. PR 506, open, adds one with a five-hole station, `wiring/out/bom-rows.csv` W08 and W17, both `now`. Until it is fitted, the laser's panel lights are the check) |
| E2 | **The control cabinet (circuit B)** | 120 V; Q1 inside is a 2-pole 20 A breaker (*source*: `cad/ft_electrical.py`, bom-full B0354). PR 500 (open, `install/power.md`) builds the cabinet for a NEMA 5-15P plug and changes Q1 to 15 A. Inside: the 24 V control supply, the HRP-600-24 heater supply, the two ±15 V head supplies, the Pi node, the SOLO controllers, SSRs and contactors | the cabinet's mains plug (14 AWG SJOOW cord) at the outlet | a plug lockout (B0522) | the supplies' input capacitors: wait 5 min after unplugging before opening the cabinet (*estimate*: check each supply's data sheet) | the Pi's and the supplies' lights out; then, before touching anything inside, the meter test at Q1's line terminals, and the backfeed test at X4:18 and X4:19 (§5 step 7) |
| E3 | **The scan controller board, and the PC only if it comes back** | the board: 24 V DC from the cabinet's control supply, 4 W at most (*source*: `control/scan-controller/enclosure/README.md`, its lid label), so it is isolated with E2. The Windows PC is `later`, bought only if the board misses its Jan 12 bench gate (`budget-35k/README.md`, the Windows PC's cut); if it comes back, it is 120 V on its IEC cord | the board: E2. A PC: its cord at the outlet | the board: E2's lock. A PC: unplug it and keep the plug in sight and in reach, or a fourth plug lockout (question EHS-V1) | none worth releasing | E2's check (the board's PWR LED is inside its closed box); a PC doesn't start |
| E4 | **The stages' 48 V supply (circuit B), and motion** | 120 V in, 48 V out; the recoater (used Zaber X-LSM150A) and the screw piston move | the Zaber supply's (PS14S-48V37) NEMA 5-15P plug (*source*: `cad/ft_electrical.py`, `zaber_ac`). It feeds the piston's CL42T driver too: "Both 48 V feeds from the PS14S-48V37" pass through the stage board (*source*: `control/custom-pcbs/README.md`). With E2 locked and E4 live, the CL42T is powered and holding | a plug lockout (B0522) | gravity on the piston's platen: lower it to its bottom stop before unplugging (§5 step 3); a ball screw can be back-driven | the supply's and the drivers' LEDs dark; turn the Zaber stage's knob: nothing moves. (With E2 locked the Pi is off, so a jog from `ftctl` tests nothing) |
| E5 | **The chiller (circuit C)** | 120 V on its own 20 A circuit, up to 17.4 A (TEYU CW-6000DN; *source*: `control/README.md` §3) | its plug | a plug lockout (B0522: the third one, §8) | the compressor's capacitor stays inside its covers (TEYU's service only); the loop's water pressure (E11) | its panel dark; its switch starts nothing |
| E6 | **The room O₂ monitor** (S4, a Macurco OX-6) | 24 V from the cabinet's control supply (*source*: `control/power-budget.csv`, "2 x OX-6"; `control/io-list.csv` G-07), so **an E2 lockout turns it off**, and with it the only O₂ alarm the repo knows of in CB 154, the atomizer's included (S4's note in parts.csv lists none for the atomizer's argon; day 0's EHS question 1 asks) | E2 | E2's lock | – | it reads about 20.9 % before E2 is locked. **While E2 is locked:** the cylinder closed and the line bled first (§5 step 3); no argon used in the room, FT-1's or the atomizer's, unless a portable O₂ monitor (borrowed from EHS, question EHS-O4) reads where people work; the atomizer's users told (*estimate*; question EHS-O8, which also asks for a supply that no FT-1 lockout touches) |
| E7 | **Laser radiation** | 400 W, 1070 nm (Class 4) | E1, and the key | E1's lock; the key in the authorized person's pocket | – | E1's check; the EMISSION lamp dark ([P-06d](06d-alignment.md) §6 step 1) |
| E8 | **Argon pressure** | a full cylinder at its stamped pressure; the regulator's outlet; the box at +5 to +10 mbar (*source*: README §3.4) | the cylinder valve, closed | a tag on the valve (S26's tags): the kit has no valve lockout (question EHS-L3) | close the cylinder, then bleed the line through the ARGON and VENT valves **with E2 still on** (they are 24 V normally closed valves on the cabinet's supply, *source*: `control/io-list.csv` G-01 to G-03, so they can't open once E2 is locked) and the room monitor reading: the regulator's gauges at zero, the box at room pressure | both gauges at zero, read before E2 is locked |
| E9 | **Heat** | the plate and well block at up to 200 °C | the heaters' supply (in E2) | E2's lock | cool down: the plate and block under 60 °C (*estimate*, `config.py` `open_plate_C`), or the heat-resistant gloves (S24) | the plate's thermocouple, read before E2 is unplugged, or a touch-free thermometer |
| E10 | **Gravity** | the piston's platen with the disc | – | – | lowered to its bottom stop before E4 is unplugged | it rests on its stop |
| E11 | **Chilled water** | the loop's pressure, a few bar at most (*estimate*) | E5, and the loop's valves if the loop is opened | E5's lock | open a drain into a tray, away from powder | no flow at the flowmeter |
| E12 | **Powder and fines** | combustible metal dust | not an energy to lock out | – | depowder and clean the box before the work ([P-07e](07e-depowder.md)) | [P-06b](06b-service.md) §3 step 3 |

**Shock hazards, in short:** E1 (208 V), E2, E4 and E5 (120 V), and E3 only if a PC comes back. The 24 V heater
and control circuits (the scan controller board's included), the 48 V stage circuit and the ±15 V head supply aren't
shock hazards on their own (*estimate*), but their supplies' 120 V sides are inside the cabinet, so any work inside it
is E2's lockout and meter test.

## 4. Lockout points by task

| Task (examples) | Lock out | Training level ([P-06c](06c-training-records.md)) |
|---|---|---|
| Clean the window's top face, the door gasket | the key out only: no circuit is opened. The key is a control device, not an isolating one (OSHA 1910.147(b)), so these tasks touch nothing that moves or carries current | B |
| The piston rod's O-ring gland | E4 (the piston's driver is on the stages' 48 V); the piston lowered (E10) | C |
| Change the window, the window ring, or the camera port's window (once fitted) | E1; E8 | C |
| Take off the beam tube, the collimator or the scan head; route the fiber | E1; E2 (the ±15 V head supply and the scan controller board); tell the LSO before ([P-06b](06b-service.md) §6) | C, and L for the re-alignment ([P-06d](06d-alignment.md) A16) |
| Work on the chain: a tongue switch, the G9SE-201, the stray-beam thermostats, the E-stop, the key switch, the emission lamps | E1; E2; tell the LSO before (question LSO-V3) | C |
| Anything inside the control cabinet | E1; E2; the meter test and the backfeed test (§5 step 7) | C, with the qualified person for the test |
| The scan controller board: opening its box, the JP1 (SERVICE) and JP2 (longer dwell) jumpers, new firmware, its cables, the P1 BYPASS test plug ([P-06d](06d-alignment.md) rule 12) | the key out; E1; E8 bled before E2 is locked (§5 step 3); E2 (for new firmware the board can run from the laptop's USB, with E1 still locked); tell the LSO before (question LSO-V3). Log both jumpers' state, the firmware version and whether the P1 plug is in (the alignment log's `permit_bypass`). The board's own PERMIT RESET (SW2) is inside this box, so it can't set the permit for a run: the board is off while E2 is locked (P-06d rule 14). JP1 off before any emission; JP2 fitted only for the T3 bed, whose bars' contours run 293 ms against the 100 ms limit without it (*source*: `control/scan-controller/design/spec.md`, P3). Then [P-06d](06d-alignment.md) A4 and the chain's proof test | C, and L for A4 |
| Heaters, thermocouples, the CN708 limit controller | E2; cold (E9) | C |
| The stages, the recoater's blade, the piston, the vibrator | E2; E4; the piston lowered (E10) | C |
| The gas panel, the solenoid valves, the O₂ analyzers | E8, bled before E2 is locked; E2 if their wiring is touched (the room monitor goes dark with it, E6) | C |
| The chiller loop: hoses, the flow switch, the head's or the dump's water | E5; E1 (no laser without cooling); E11 | C |
| The HEPA element ([P-08a](08a-hepa-change.md)) | E8, bled before E2 is locked; E2 (the heaters, the Pi and the board can't start while the housing is off); E4, since the stages run off their own plug (*estimate*: nothing in the box moves while its exhaust is open). The room monitor goes dark with E2 (E6) | D, with a level B person (P-08a §4) |
| The 208/240 V circuit or its disconnect; the room's outlets | not us: Physical Facilities (question EHS-V2) | Facilities |
| Inside the laser or the chiller | not us: IPG, TEYU | – |

## 5. The steps

1. **Prepare.** Know the energies the task touches (§3, §4), have your lock, tags and the plug lockouts, and plan the
   order. Write the job in the service log ([`forms/service-log.csv`](forms/service-log.csv)) with its lockout
   points.
2. **Tell the affected people** in CB 154 what will be locked out and for how long.
3. **Shut down normally,** in this order:
   - `ftctl` to IDLE, or SAFE TO OPEN after a build ([P-06a](06a-operating-sop.md) §6); EMOFF; the key off and out,
     into your pocket;
   - the piston lowered to its bottom stop and the recoater parked, from `ftctl`;
   - the heaters off and the bed cooling (E9);
   - **the argon, while the cabinet (E2) is still on:** close the cylinder (E8) and let the line bleed through the
     argon valves into the box and out through the exhaust, until both gauges read zero. The valves are 24 V normally
     closed on the cabinet's supply, so once E2 is off the line stays pressurized up to them. (*Gap*: `ftctl` has no
     command that opens one valve by hand; until it has, close the cylinder near the end of a build's cool-down, with
     the plate under 60 °C and before the vent, while `ftctl` still flows argon.) Do this for any task that locks E2,
     whether or not it touches the gas;
   - **if E2 will be locked,** read the room O₂ monitor (about 20.9 %) and tell the people in CB 154, the atomizer's
     users included, that it goes dark until E2 is back on (E6; question EHS-O8).
4. **Isolate:** open the laser's disconnect (E1) and unplug what the task needs (E2 to E5).
5. **Lock and tag** each isolation point: your lock through the disconnect's hasp or the plug lockout, and a tag with
   your name, the date and the task. One lock per person per point; a second person adds their own lock to the hasp
   or the lockout (§6).
6. **Release stored energy:** wait 5 minutes for the supplies (E2, *estimate*); check that the argon gauges still
   read zero (E8, bled in step 3); let the bed cool (E9); drain the loop if it will be opened (E11).
7. **Verify, before touching anything:**
   - **try to start** what you locked out: LASER START gives no amber (where the station has the button, §3 E1), the
     stage supply's and the drivers' LEDs stay dark and the Zaber stage's knob moves nothing, the chiller doesn't
     start, the Pi's and the supplies' lights stay dark. Then put each control back to off;
   - **for work inside the cabinet or anywhere 120 V or 208 V conductors are exposed,** a qualified person tests for
     absence of voltage with a meter rated for the circuit (CAT III, *estimate*): test the meter on a known live
     source, test the conductors (line to neutral, line to ground, neutral to ground), then test the meter again
     (*estimate* of the method; OSHA 1910.333(b)(2)(iv)(B) requires the test, and BYU's program says how and who,
     question EHS-L2). **Test for backfeed** as well: the laser's status lines at X4:18 and X4:19 (to X4's 0 V)
     carry the laser's own 24 V and are live whenever the laser is on, even with the cabinet unplugged; with E1 locked
     they should read zero (§1).
8. **Do the work.**
9. **Release, in this order:**
   - tools and parts out of the box and the cabinet; covers, guards, the beam tube and the cabinet's door back;
   - everyone clear of the machine;
   - **each person removes only their own lock and tag** (OSHA 1910.147(e)(3));
   - tell the affected people the lockout is over;
   - re-energize: the chiller first (E5), then the cabinet and the stages (E2 to E4), the laser last (E1); open the
     argon (E8) when the next build needs it;
   - after E2 is back on: the room O₂ monitor reads about 20.9 % again (E6), and tell the people in CB 154;
   - the scan controller board's beam permit starts latched off at power-up: a level B user presses PERMIT RESET (the
     panel button on J9, not wired yet; [P-06d](06d-alignment.md) rule 14) only when the next emission is about to run
     (*source*: `control/scan-controller/design/spec.md`, P1 to P3; [P-06a](06a-operating-sop.md) §4.2 step 9);
   - the checks after service ([P-06b](06b-service.md) §5): the chain's proof test, the emission light's check
     ([P-06e](06e-emission-light-signs.md) §3) and whatever the task touched.
10. **Close the service log row**, with the lockout points and the times locked and released.

## 6. Special cases

- **Two or more people:** each puts their own lock on each point they work under (the kit's hasp takes several), and
  nobody's lock comes off until their part is done (OSHA 1910.147(f)(3)).
- **Personal locks:** OSHA asks that locks be "singularly identified" and used for nothing else ((c)(5)(ii)). The
  kit's three padlocks are keyed alike (*source*: bom-full B0521), so one key opens all three. **Until BYU's program
  issues personal locks** (question EHS-L1), the three are used by one authorized person at a time, who keeps the
  key on them; a second person locks on with their own BYU-issued lock.
- **A job that runs past one person's day:** the person taking over puts their lock on before the other takes theirs
  off (OSHA 1910.147(f)(4)).
- **A lock whose owner is gone:** only under BYU's procedure for removing an absent person's lock, with the person in
  charge of FT-1 (OSHA 1910.147(e)(3)'s exception; question EHS-L4). Never cut a lock or pull a plug lockout otherwise.
- **Testing or positioning during the job** (jogging a stage, reading a thermocouple): tools out, people clear, your
  locks off, power on for the test, then off and locked again before work goes on (OSHA 1910.147(f)(1)). **During a
  lockout, the laser's disconnect (E1) stays locked through every test.** Guide-laser work is not done under a
  lockout: the guide laser needs E1 on, so it is P-06d's open-box work ([P-06d](06d-alignment.md) §2 and §6), done
  with E1's lock off, the box open, the chain open (so the main laser can't emit), the key in the aligner's pocket,
  and nobody's hands in the cabinet.
- **Outside service** (IPG, TEYU, Facilities, an electrician): they lock out under their own procedure; we tell them
  what FT-1 has (§3), and they tell us what they lock (OSHA 1910.147(f)(2)).

## 7. Training and the yearly inspection

- **Training** (level C, [P-06c](06c-training-records.md)): BYU's lockout training; this procedure read and initialed;
  each isolation point found and locked once with a trainer, with the verification. Affected people learn what a lock
  and tag mean and that they never touch them (OSHA 1910.147(c)(7)). Retraining when the machine or this procedure
  changes.
- **Once a year,** an authorized person who doesn't use this procedure watches a lockout, reviews each user's part in
  it, fixes what's wrong, and certifies it with the date, the machine, the people and the inspector
  (OSHA 1910.147(c)(6)). Log it in the service log as task "lockout inspection".

## 8. Parts

All in the `now` set under the $35,000 cap (`budget-35k/README.md`, "Kept": lockout/tagout, S26):

| Part | bom-full row | Qty for FT-1 | What for |
|---|---|---:|---|
| Lockout/tagout kit, electrical: 3 keyed-alike padlocks, hasps, 12 tags, breaker lockouts (Uline H-3402) | B0521 | 1 | E1's padlock and hasp; the tags |
| Plug lockout, small (Uline H-3435, $20.00) | B0522 | **3** (was 2) | E2, E4 and E5's plugs. The chiller came into the `now` set with the $35,000 plan, on its own plug, so a third is added: +$20.00 (`bom-full/lines/monitoring-safety.csv`) |

**PR 506 goes the other way.** On its branch (open, read 02:20 UTC 2026-12-18) B0522 drops from two to one, "the
laser is locked out at Facilities' lockable disconnect" (`wiring/out/bom-rows.csv` W32, `later`). The laser never
needed a plug lockout here: its disconnect takes the kit's hasp and padlock. This procedure needs one for each 120 V
plug (E2, E4 and E5). If PR 506 merges as it is, each plug without a lockout stays in the authorized person's sight
and reach for the whole job, under the cord-and-plug exception: "the plug being under the exclusive control of the
employee performing the servicing or maintenance" (OSHA 1910.147(a)(2)(iii)(A)), which question EHS-V1 asks EHS to
accept. Otherwise B0522 goes back to three.

**Not bought:** a cylinder-valve lockout, until EHS says a tag is not enough (question EHS-L3); a CAT III meter,
assumed to be the lab's or the shop's (question EHS-L2); a twist-lock lockout for the laser's L6-20 plug, needed
only if Facilities fits no disconnect (§3 E1). Any of these needs a matching cut: $29 is left under the cap
(`budget-35k/README.md`, 2026-12-18).
