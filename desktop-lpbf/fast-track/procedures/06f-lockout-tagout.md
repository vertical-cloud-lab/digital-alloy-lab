# P-06f Lockout/tagout: FT-1's energy control procedure

> **DRAFT for review with EHS (BYU's lockout and electrical safety programs) and the laser safety officer (LSO). Not
> approved.** Version 0.1, 2026-12-17 (issue 491). Written for the LSO's request of 2026-12-16 (by e-mail): lockout
> and tagout wherever maintenance has a shock hazard. It replaces the short lockout table that was
> [P-06b](06b-service.md) §4, and covers every energy on FT-1, not only the electrical ones, because one lockout has
> to make the machine safe for the task. Written for the `now` machine under the $35,000 hardware cap
> (`budget-35k/README.md`): the Ø40 and T3 beds, the TEYU chiller on its own 120 V circuit, one argon cylinder, the
> used Zaber recoater, the BYU-built screw piston, and the scan controller board in place of the Windows PC (issue
> 551). Posted: §3's table, on one page, with the SOP in the wall holder (parts.csv S11). Reviewers: EHS (all;
> questions EHS-V1, EHS-V2 and EHS-L1 to EHS-L4) and the LSO (§3 E7, §4) in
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
    sources and stored energy, so it needs this one. The procedure must give its scope and purpose, the steps to shut
    down, isolate, block and secure, the steps to place, remove and transfer locks and tags, and how to test that the
    lockout works ((c)(4)(ii)).
  - OSHA 29 CFR 1910.333(b)(2), work on de-energized electrical equipment: "Control circuit devices, such as push
    buttons, selector switches, and interlocks, may not be used as the sole means for deenergizing circuits or
    equipment. Interlocks for electric equipment may not be used as a substitute for lockout and tagging
    procedures." A qualified person verifies the de-energized condition with test equipment ((b)(2)(iv)(B)).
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
| **Qualified person** (electrical) | as BYU's electrical safety program defines it (question EHS-L2) | the meter test in §5 step 7 before work inside the cabinet or anywhere 120 V or 240 V conductors are exposed |
| **The person in charge of FT-1** | named by the PI | keeps this procedure current, holds the spare keys under BYU's rule for removing an absent person's lock (§6), and arranges the yearly inspection (§7) |

## 3. FT-1's energies and where each is isolated

| # | Energy | Size | Isolation point | Device | Stored energy, and how it is released | How the isolation is verified |
|---|---|---|---|---|---|---|
| E1 | **The laser's mains (circuit A)** | 200–240 V single phase; the label says 10 A; a dedicated 15 A two-pole circuit (*source*: `control/README.md` §3) | the circuit's lockable disconnect within reach of the laser, which Facilities fits and marks (*source*: `control/README.md` §3; `day0/README.md` §3). If the electrician gives the laser a plug instead, its plug | a padlock through a hasp on the disconnect (S26 kit, B0521); or a plug lockout (B0522) | the laser's internal capacitors stay inside its covers, which only IPG opens. Wait the discharge time IPG's manual gives before touching the laser's terminals (*gap* until the manual arrives) | the laser's panel lights out; press LASER START: no amber tier ([P-06e](06e-emission-light-signs.md) §2) |
| E2 | **The control cabinet (circuit B)** | 120 V on a 20 A circuit; Q1 inside is a 2-pole 20 A breaker (*source*: `cad/ft_electrical.py`, bom-full B0354). Inside: the 24 V control supply, the HRP-600-24 heater supply, the two ±15 V head supplies, the Pi node, the SOLO controllers, SSRs and contactors | the cabinet's mains plug (14 AWG SJOOW cord) at the outlet | a plug lockout (B0522) | the supplies' input capacitors: wait 5 min after unplugging before opening the cabinet (*estimate*: check each supply's data sheet) | the Pi's and the supplies' lights out; then, before touching anything inside, the meter test at Q1's line terminals (§5 step 7) |
| E3 | **The scan controller board, and the PC only if it comes back** | the board: 24 V DC from the cabinet's control supply, 4 W at most (*source*: `control/scan-controller/enclosure/README.md`, its lid label), so it is isolated with E2. The Windows PC is `later`, bought only if the board misses its Jan 12 bench gate (`budget-35k/README.md`, the Windows PC's cut); if it comes back, it is 120 V on its IEC cord | the board: E2. A PC: its cord at the outlet | the board: E2's lock. A PC: unplug it and keep the plug in sight and in reach, or a fourth plug lockout (question EHS-V1) | none worth releasing | the board's PWR LED dark; a PC doesn't start |
| E4 | **The stages' 48 V supply (circuit B), and motion** | 120 V in, 48 V out; the recoater (used Zaber X-LSM150A) and the screw piston move | the Zaber supply's NEMA 5-15P plug (*source*: `cad/ft_electrical.py`, `zaber_ac`); the piston's driver with the cabinet (E2) (*estimate*: where the BYU-built piston's supply sits isn't drawn yet) | a plug lockout (B0522) | gravity on the piston's platen: lower it to its bottom stop before unplugging (§5 step 3); a ball screw can be back-driven | jog each stage from `ftctl` or Zaber Launcher: nothing moves |
| E5 | **The chiller (circuit C)** | 120 V on its own 20 A circuit, up to 17.4 A (TEYU CW-6000DN; *source*: `control/README.md` §3) | its plug | a plug lockout (B0522: the third one, §8) | the compressor's capacitor stays inside its covers (TEYU's service only); the loop's water pressure (E11) | its panel dark; its switch starts nothing |
| E6 | **The room O₂ monitor** (S4) | its own supply | **never locked out for FT-1's work:** it guards the room while anyone is in it | – | – | it reads about 20.9 % |
| E7 | **Laser radiation** | 400 W, 1070 nm (Class 4) | E1, and the key | E1's lock; the key in the authorized person's pocket | – | E1's check; the EMISSION lamp dark ([P-06d](06d-alignment.md) §6 step 1) |
| E8 | **Argon pressure** | a full cylinder at its stamped pressure; the regulator's outlet; the box at +5 to +10 mbar (*source*: README §3.4) | the cylinder valve, closed | a tag on the valve (S26's tags): the kit has no valve lockout (question EHS-L3) | bleed the panel and the box through the exhaust: the regulator's gauges at zero, the box at room pressure | both gauges at zero |
| E9 | **Heat** | the plate and well block at up to 200 °C | the heaters' supply (in E2) | E2's lock | cool down: the plate and block under 60 °C (*estimate*, `config.py` `open_plate_C`), or the heat-resistant gloves (S24) | the plate's thermocouple, read before E2 is unplugged, or a touch-free thermometer |
| E10 | **Gravity** | the piston's platen with the disc | – | – | lowered to its bottom stop before E4 is unplugged | it rests on its stop |
| E11 | **Chilled water** | the loop's pressure, a few bar at most (*estimate*) | E5, and the loop's valves if the loop is opened | E5's lock | open a drain into a tray, away from powder | no flow at the flowmeter |
| E12 | **Powder and fines** | combustible metal dust | not an energy to lock out | – | depowder and clean the box before the work ([P-07e](07e-depowder.md)) | [P-06b](06b-service.md) §3 step 3 |

**Shock hazards, in short:** E1 (200–240 V), E2, E4 and E5 (120 V), and E3 only if a PC comes back. The 24 V heater
and control circuits (the scan controller board's included), the 48 V stage circuit and the ±15 V head supply aren't
shock hazards on their own (*estimate*), but their supplies' 120 V sides are inside the cabinet, so any work inside it
is E2's lockout and meter test.

## 4. Lockout points by task

| Task (examples) | Lock out | Training level ([P-06c](06c-training-records.md)) |
|---|---|---|
| Clean the window's top face, the door gasket, the rod's O-ring gland | the key out only: no circuit is opened | B |
| Change the window, the window ring, or the camera port's window (once fitted) | E1; E8 | C |
| Take off the beam tube, the collimator or the scan head; route the fiber | E1; E2 (the ±15 V head supply and the scan controller board); tell the LSO before ([P-06b](06b-service.md) §6) | C, and L for the re-alignment ([P-06d](06d-alignment.md) A16) |
| Work on the chain: a tongue switch, the G9SE-201, the stray-beam thermostats, the E-stop, the key switch, the emission lamps | E1; E2; tell the LSO before (question LSO-V3) | C |
| Anything inside the control cabinet | E1; E2; the meter test (§5 step 7) | C, with the qualified person for the test |
| Heaters, thermocouples, the CN708 limit controller | E2; cold (E9) | C |
| The stages, the recoater's blade, the piston, the vibrator | E2; E4; the piston lowered (E10) | C |
| The gas panel, the solenoid valves, the O₂ analyzers | E8; E2 if their wiring is touched | C |
| The chiller loop: hoses, the flow switch, the head's or the dump's water | E5; E1 (no laser without cooling); E11 | C |
| The HEPA element ([P-08a](08a-hepa-change.md)) | E8; E2 (the stages and heaters can't start while the housing is off) | D |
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
   - the argon closed at the cylinder (E8) if the task needs it.
4. **Isolate:** open the laser's disconnect (E1) and unplug what the task needs (E2 to E5).
5. **Lock and tag** each isolation point: your lock through the disconnect's hasp or the plug lockout, and a tag with
   your name, the date and the task. One lock per person per point; a second person adds their own lock to the hasp
   or the lockout (§6).
6. **Release stored energy:** wait 5 minutes for the supplies (E2, *estimate*); bleed the argon (E8); let the bed cool
   (E9); drain the loop if it will be opened (E11).
7. **Verify, before touching anything:**
   - **try to start** what you locked out: LASER START gives no amber, the stages don't jog, the chiller doesn't
     start, the Pi and the scan controller board's LEDs stay dark. Then put each control back to off;
   - **for work inside the cabinet or anywhere 120 V or 240 V conductors are exposed,** a qualified person tests for
     absence of voltage with a meter rated for the circuit (CAT III, *estimate*): test the meter on a known live
     source, test the conductors (line to neutral, line to ground, neutral to ground), then test the meter again
     (*estimate* of the method; OSHA 1910.333(b)(2)(iv)(B) requires the test, and BYU's program says how and who,
     question EHS-L2).
8. **Do the work.**
9. **Release, in this order:**
   - tools and parts out of the box and the cabinet; covers, guards, the beam tube and the cabinet's door back;
   - everyone clear of the machine;
   - **each person removes only their own lock and tag** (OSHA 1910.147(e)(3));
   - tell the affected people the lockout is over;
   - re-energize: the chiller first (E5), then the cabinet and the stages (E2 to E4), the laser last (E1); open the
     argon (E8) when the next build needs it;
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
  locks off, power on for the test, then off and locked again before work goes on (OSHA 1910.147(f)(1)). **The laser's
  disconnect (E1) stays locked through any test with the box open:** only the guide laser may light with the box open
  ([P-06d](06d-alignment.md) §2), and the guide laser needs E1 on, so guide-laser work happens with E1 unlocked but
  the box open, the chain open and nobody's hands in the cabinet. Those tasks are P-06d's, not this procedure's.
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

**Not bought:** a cylinder-valve lockout, until EHS says a tag is not enough (question EHS-L3); a CAT III meter,
assumed to be the lab's or the shop's (question EHS-L2).
