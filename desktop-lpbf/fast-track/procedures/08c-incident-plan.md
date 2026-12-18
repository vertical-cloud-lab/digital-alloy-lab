# P-08c Incident plan, and the written emergency plan for the powder

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes, with [P-08b](08b-dust-hazard-analysis.md), the every-step video's gap at 3:13:14 (beat 8.0064: "Not done yet:
> the dust hazard analysis and the incident plan"). It is also the draft of the written emergency plan NFPA 660 asks
> for wherever combustible metals are processed, handled, used or stored (22.10.1.2, section number mapped from the
> committee draft, not read: [P-08b](08b-dust-hazard-analysis.md) §1; README §3.7 and `powder-spec.md` §6 tie it to
> 22.10.1.1's 5 lb notice). The short version is posted with the SOP ([P-06a](06a-operating-sop.md) §9). Reviewers:
> EHS (questions EHS-I1 to EHS-I4) and the LSO (question LSO-I1) in [`questions-ehs-lso.md`](questions-ehs-lso.md).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17: the room's Amerex B570, the
> eyewash and first-aid kit the room has, confirmed before the first powder (S28 and S27 wait until EHS asks; question
> EHS-O7), the glove bag, and no layer camera yet.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. Contacts (by role)

The posted copy carries the names and numbers; this public draft gives roles only.

| Who | When | Where the number is |
|---|---|---|
| **911** (campus emergencies) | fire, explosion, injury, anyone down, an O₂ alarm with someone inside | – |
| BYU Risk Management and Safety (EHS) | every incident and near miss; spills; the O₂ alarm; restarting | RMS's main line and e-mail are public (`day0/README.md` §1) |
| The LSO's office (Lab, Laser and Radiation Safety, in RMS) | any laser exposure, a stray-beam or interlock fault, a found bypass | the posted copy |
| The person in charge of FT-1, and the PI | every incident | the posted copy |
| Physical Facilities | water, power, the building exhaust, the laser's circuit | the posted copy |
| The gas supplier | a damaged cylinder or valve | the posted copy |

**Report through BYU's Incident Reporting System:** BYU's policy asks employees to report every "injury, accident,
property loss, safety concern, hazard, and/or near-miss" there (*source*: BYU's Risk Management and Safety policy, as
`notes/2026-11-20-safety-sources.md` quotes it). Students too, through whoever supervises them (question EHS-I2).

## 2. Before anything happens

1. **Tell the fire department** (the local emergency response agency) **before the first lot is ordered.** The notice
   is due at 5 lb, counting the atomizer's (*source*: NFPA 660 22.10.1.1, section number mapped from the committee
   draft, not read, via `powder-spec.md` §6 on PR 266's and PR 517's branches, both open;
   [P-08b](08b-dust-hazard-analysis.md) §1 and §3), and PR 517's first lot is 10 kg (22 lb), so the room crosses it the
   day the lot arrives (question EHS-R4). Who sends it, and whether they want a walk-through, is question EHS-I1. Tell
   them: the room (CB 154); the powder and its most-ever amount; argon cylinders and their place; a Class 4 laser inside
   a closed machine; where the Class D extinguisher and the shutoffs are; and that water must not go on the powder.
2. **Post at CB 154's door** what EHS and the fire marshal want (question EHS-I4): at least "combustible metal powder:
   no water" (*estimate*).
3. **Keep the kit where the plan says:** the room's Class D extinguisher (S3: the Amerex B570, in CB 154 since
   February 2026, issue 126), hung within 75 ft of travel of the bench (NFPA 10, `budget-35k/README.md`, the S3 cut;
   *gap*: no record says it is wall-mounted yet, `pareto/byu-built/inventory.csv`); the Class D agent and sand (S19) by
   the machine and where the glove bag is used; the room O₂ monitor (S4), which runs on FT-1's cabinet supply, so the
   room has none whenever FT-1 is locked out, unplugged or without power (question EHS-O8). FT-1 has no eyewash or
   first-aid kit of its own: S28 and S27 wait until EHS asks (`budget-35k/README.md`, the S27/S28 cut).
4. **Confirm before the first powder** (question EHS-O7; no powder in the room until each is confirmed):
   - a plumbed eyewash reachable within 10 s of the bench (ANSI Z358.1 as commonly cited, unchecked against the
     standard), flushed weekly. The inventory has none confirmed: "A drench hose in the connecting lab's sink was
     planned and the enclosure's eye-rinse sink was unfinished in Oct 2026; nothing confirms either works" (*source*:
     `pareto/byu-built/inventory.csv`);
   - a first-aid kit in or by the room (the inventory has no record of one, *source*: the same file);
   - the nearest AED (*gap*: to find on site);
   - the Class D extinguisher's place, mounting and inspection tag (step 3).
5. **Know the way out, and who does what** (*gap*: to fill in on site, with EHS, and post with the SOP):
   - the evacuation route from CB 154 and the assembly point outside;
   - where the nearest fire alarm pull station is;
   - who leads (*estimate*: the person running the build, or the person in charge of FT-1 if present) and who calls
     911 (*estimate*: the second person, from outside the room), so nobody waits for the other.
6. **Tell the room's other users** (the atomizer's users in CB 154) and the neighbors who share its air (*gap*: who
   they are): FT-1 uses argon; what the room O₂ alarm sounds like and that it means leave at once; that the monitor
   closes only FT-1's argon, not the atomizer's; and that it is dark while FT-1 is locked out (question EHS-O8).
7. **Train everyone** on this plan ([P-06c](06c-training-records.md) §3, level B) and walk through it once a year (§6).

## 3. Scenarios

The first steps are those posted in [P-06a](06a-operating-sop.md) §9; this adds who to tell and what comes after.

| # | What happens | First steps (P-06a §9) | Tell | Don't |
|---:|---|---|---|---|
| 1 | **Fire, smoke or a glow in the box** | E-stop; lid shut; if it spreads or you're unsure, leave, pull the alarm, 911 | 911 if more than a small fire; EHS; the person in charge | open the lid; water, CO₂, foam or air on it |
| 2 | **A metal fire outside the box** (a spill, a waste can, the HEPA during a change; the glove bag itself is scenario 15) | a trained person smothers a small one with the Class D agent or sand, or the room's Class D extinguisher (the Amerex B570); otherwise leave, alarm, 911 | 911; EHS; report any extinguisher use to Risk Management (`safety.md` §12) | sweep or stir burning powder; use the extinguisher's jet close up, which can scatter powder (*estimate*) |
| 3 | **A flash or bang** (a dust cloud ignited) | everyone out; alarm; 911 | 911; EHS | go back in; clean up; a second cloud is the danger (*estimate*) |
| 4 | **Room O₂ alarm** | leave; keep others out, the atomizer's users too; the monitor has closed FT-1's argon, not the cylinder or the atomizer's | EHS; 911 if anyone is down | go back in to shut a valve; enter without EHS (no entry without SCBA and a second person, `safety.md` §12); re-enter or reset the alarm before the cause is found and O₂ reads at least 20.5 % for 5 minutes at every sensor (*source*: PR 266's `safety.md` §5.2, its "Reset" row; re-entry is EHS's, question EHS-O6) |
| 5 | **Laser exposure, or a suspected one** | E-stop; key off; the eyes or skin seen the same hour (an eye doctor for an eye) | the LSO; EHS; through the incident system | touch the machine until the LSO says so |
| 6 | **Powder in the eyes, on the skin, breathed in** | the plumbed eyewash confirmed in §2 step 4, 15 min (FT-1 has none of its own); wash skin; fresh air; medical care if symptoms | EHS | rub the eyes; use compressed air on clothes |
| 7 | **A large spill** | [P-07b](07b-spill-response.md) §4: stop, keep people out, call EHS | EHS | sweep it dry; vacuum it before the lab's Nilfisk (S20) has passed its two checks (`budget-35k/README.md`, the S20 cut; question EHS-P5) |
| 8 | **A burn from the plate or block** | brush powder off; cool running water; the first-aid kit confirmed in §2 step 4 (FT-1's S27 waits until EHS asks); medical care if more than small | EHS | – |
| 9 | **Electrical shock** | power off first (the laser's disconnect, the plugs); 911 | 911; EHS; Facilities | touch the person before the power is off |
| 10 | **Chiller water leak** | E-stop; keep the water from powder; power off the chiller | the person in charge; Facilities if building water | mop powder with water |
| 11 | **Power cut** | everything stops; the argon valves close (normally closed), so the box sits on its argon with no flow, and as it cools its gas shrinks and air can leak in (*model*: 2.87 mbar a kelvin, PR 506's `wiring/out/gas-calc.md`); the room O₂ monitor is dark until the mains return (*source*: PR 500's `install/ups.md`, open; the UPS is `later`). The lid shut; treat the box as hot until the power is back and the plate reads under 60 °C, then vent ([P-06a](06a-operating-sop.md) §9.6 and §7); close the cylinder valve, and nobody stays in the room alone while the monitor is dark (*estimate*; question EHS-O8) | the person in charge | open the lid on a hot plate; restart before the stages are homed with the recoater clear of the part (P-06a §9.6) |
| 12 | **A cylinder falls, or a valve is damaged** | leave it if it is leaking; leave the room if the O₂ monitor alarms | EHS; the gas supplier | lift or move a leaking cylinder |
| 13 | **A near miss**: a failed proof test, a switch found jumpered, a stray-beam trip with no cause, a can found warm | make safe; tag the machine | the person in charge; EHS (and the LSO for anything laser) through the incident system | carry on with the build |
| 14 | **A fire outside the box lit by a stray beam** (cables, tape or plastic near the beam path) | E-stop and key off, which stops the beam; then as scenario 2 with powder near it; with none near, the nearest ABC extinguisher (*gap*: whether CB 154 has one); if it spreads, leave, pull the alarm, 911 | 911 if more than a small fire; the LSO; EHS | re-arm before the LSO has seen it (question LSO-I1) |
| 15 | **A fire in the glove bag** | its polyethylene film is fuel: don't try to save it. If only the oil can's contents burn, put its lid on; a small flame, the Class D agent or sand over the bag; if the film burns or it spreads, leave, pull the alarm, 911 | 911 if more than a small fire; EHS | open the bag to look; water, CO₂ or air on it |

## 4. After any incident

1. **Make it safe** and look after people first.
2. **Lock out and tag FT-1** (parts.csv S26): "Out of service: incident, do not use", with the date and your name
   ([P-06f](06f-lockout-tagout.md) §5).
3. **Keep the evidence:** `ftctl`'s build log and its HDF5 file, the camera frames once the layer camera is fitted
   (MON1 is `later`, `budget-35k/README.md`, the MON1 cut), the attendance log, the powder log, photos of the scene.
   Don't clean up more than safety needs until EHS (and the LSO for a laser incident) has seen it (*estimate*).
4. **Report** the same day through the Incident Reporting System (§1).
5. **Investigate** with EHS (and the LSO): what happened, why, what changes. Changes to the machine or the procedures
   go through management of change ([P-08b](08b-dust-hazard-analysis.md) §9).
6. **Restart only with EHS's written OK** (and the LSO's for a laser incident), after the checks in
   [P-06b](06b-service.md) §5 and the chain's proof test. Who signs is question EHS-I3.
7. **Tell every trained user** what happened and what changed ([P-06c](06c-training-records.md) §5).
8. **Log the downtime** (`desktop-lpbf/reliability/downtime-log.csv`, cause X2). The reliability study expects a lockout
   0.05–0.3 times a year, for weeks or months each time (*estimate*: beat 8.0064), so 3.7 days a year as designed and
   1.4 with the dust hazard analysis and this plan in place (*model*: beat 8.0064).

## 5. Laser incidents: the LSO's route

The LSO's own reporting and medical route applies to any exposure or suspected exposure (question LSO-I1: which
clinic sees laser eye injuries, and what the LSO needs in the report). The report gives the laser (a 400 W, 1070 nm
fiber laser, IPG YLR-400-SM-EOS), what was open, what the chain and `ftctl` logged, and who was there.

## 6. Drills

Once a year (*estimate*), and when a new user reaches level B: walk through scenarios 1, 4 and 5 at the machine, with
the kit in hand, timing how long it takes to reach the E-stop, the extinguisher, the plumbed eyewash (within 10 s,
§2 step 4), the fire alarm pull station and the door, then walk the route to the assembly point (§2 step 5). Record it
in the training records ([P-06c](06c-training-records.md)).
