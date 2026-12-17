# P-06b Service procedure: work with the box open or the beam tube off

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the service part of the every-step video's gap at 2:14:14 (beat 6.0011): "Not written yet: the SOP, the
> service procedure and the training records". Posted with the SOP in the wall holder by the strip doors (parts.csv
> S11). Reviewers: the LSO (§2, §3, §6; questions LSO-V1 to LSO-V3) and EHS (§3, §4; questions EHS-V1, EHS-V2 and
> EHS-A1) in [`questions-ehs-lso.md`](questions-ehs-lso.md).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What counts as service

- **Service:** any work inside the box other than a build's own steps, and any work with the beam tube off, the
  optics touched, the chain's wiring opened, or a cover taken off the electrics, the gas panel or the stages.
- **Not service** (they are in the operating SOP, [P-06a](06a-operating-sop.md) §4.2): the substrate disc, the cover
  slide, the blade's cord, the hopper and the overflow, cleaning the box.
- **Never by us:** the laser's own covers (IPG's service, or the maker's authorized partner, only). Oregon State's metal
  AM lab has a like rule for its machines: "Interlocks can only be bypassed by qualified service personnel from the
  equipment supplier" (*source*: ATAMI MAML lab SOP rev 2, read 2026-12-17). FT-1 has no supplier, so nobody bypasses
  its chain (§2).

## 2. The rule: with the box open, the guide laser only

- **With the lid open or the beam tube off, only the guide laser may light** (*source*: README §3.7;
  `day0/safety-equipment.md` §1). The chain makes this so: its two outputs open the laser's hardware interlock loops,
  and `ftctl` has no service, bypass or override mode.
- **Never jumper, bypass or tape a switch in the chain**, never block a tongue switch closed, and never fit a
  "service key". Oregon State asks anyone who defeats an interlock to leave its lab until an investigation is done
  (*source*: ATAMI MAML lab SOP rev 2); here, whoever does it comes off the authorized-user list until the LSO has
  reviewed it (*estimate*). If a task ever seems to need the main laser with the box open, stop: it needs its own written
  procedure, the LSO's approval and one of the fallback barriers (`day0/safety-equipment.md` §2 "Result" and §4). This
  procedure doesn't cover it.
- **Post the NOTICE sign** (S10) at the strip doors whenever the box is open for service: ANSI Z136.1's temporary
  controlled area for a Class 1 machine with an embedded Class 4 laser (*source*: README §3.7a).
- **The key stays in the pocket of the person doing the service** for the whole job (*source*: PR 266's
  `safety.md` §12 item 7, "key held by the person aligning").
- **The guide laser:** don't look into the collimator, the scan head's aperture or a fiber end, even with only the guide
  laser on. (Its class and power are in IPG's manual for this unit, *gap* until the laser arrives; question LSO-V2.)

## 3. Before any service

1. **Two people** for any task that needs a lockout (§4): a second person in the room for the whole job
   ([P-07i](07i-attendance.md) §2.D, *estimate*; lone work is question EHS-A1).
2. **The machine is in SAFE TO OPEN or cold:** the plate and block under 60 °C (*estimate*, `config.py`
   `open_plate_C`), the box at air (percent-range O₂ ≥ 19.5 %, parts.csv G6). If a build stopped on a fault, vent it as
   in [P-06a](06a-operating-sop.md) §7 first.
3. **Depowder and clean the box** before the work ([P-07e](07e-depowder.md)), so the work isn't done in powder: the hopper
   empty or capped, the overflow and cup emptied ([P-07c](07c-cup-overflow-refill.md)), the box wiped damp. The PPE
   for open powder until that is done ([P-07a](07a-hopper-fill.md) §2).
4. **Key off and out,** in the pocket of the person doing the work.
5. **Lock out what the task touches** (§4), tag it with your name and the date.
6. **Post the NOTICE sign** at the strip doors.
7. **Write the job in the service log** ([`forms/service-log.csv`](forms/service-log.csv)): the task, the lockout
   points, who.

## 4. Lockout: what to isolate, by task

The energies on FT-1 (after PR 266's list in `safety.md` §8, cut down to FT-1):

| Energy | How it is isolated | Source |
|---|---|---|
| The laser's 208/240 V supply | its lockable disconnect, put in by Physical Facilities (beat 6.0010), locked and tagged | README §3.10; parts.csv S26 |
| The laser's internal stored energy | wait the discharge time in IPG's manual after the disconnect opens | *gap*: from the manual |
| The 120 V controls (PC, Pi, scanner supply, stage controllers, chiller) | unplug each; a plug lockout (S26) on each plug | parts.csv S26; whether the cord-and-plug exception covers this is question EHS-V1 |
| The 24 V heater supply | unplugged with the controls; the CN708 limit latched | `config.py` |
| Argon | closed at the cylinder and at the panel; the panel and box vented to the room through the exhaust | README §3.4 |
| Chilled water | the chiller off, and its valves closed if the loop is opened | maintenance plan |
| Heat | the plate and block under 60 °C, or the heat-resistant gloves (S24) | *estimate* |
| The stages | their controllers unplugged with the controls | control README |

| Task (examples) | Lock out | Who (training level, [P-06c](06c-training-records.md)) |
|---|---|---|
| Clean the window's top face, the door gasket, the rod's O-ring gland | key out only | B |
| Change the window, the window ring, or the camera port's window | the laser's disconnect; argon closed | C |
| Take off the beam tube, the collimator or the scan head; route the fiber | the laser's disconnect; the 120 V controls | C, and tell the LSO before (§6) |
| Work on the chain: a tongue switch, the G9SE-201, the stray-beam thermostats, the E-stop, the key switch | the laser's disconnect; the 120 V controls | C, and the LSO told before (question LSO-V3) |
| Heaters, thermocouples, the limit controller | the 120 V controls and the 24 V supply; cold | C |
| The stages, the recoater, the piston, the vibrator | the 120 V controls | C |
| The gas panel, the solenoid valves, the O₂ analyzers | argon closed at the cylinders; the panel vented | C |
| The chiller loop | the chiller off; the laser's disconnect | C |
| The 208/240 V circuit or its disconnect | not us: Physical Facilities (question EHS-V2) | Facilities |
| The HEPA element | its own procedure, [P-08a](08a-hepa-change.md) | D |

## 5. After any service: before the next build

1. **Remove the lockouts** only when everyone's lock is off and the tools are out of the box.
2. **The chain's proof test** (`ftctl`'s `chain_proof_test`, [P-06a](06a-operating-sop.md) §4.1 step 6): each device
   opens the chain on its own. After work on the chain itself, also time the drop with the laser's supply on and
   emission off, as at commissioning (*source*: `day0/safety-equipment.md` §2 #6, the drop under 500 ms).
3. **What else to check, by what was touched:**
   - the window, its ring or a box panel: the pressure-decay check (hold the closed box at +10 mbar, log the decay,
     *source*: maintenance plan) and the Class 1 question below;
   - the beam path (collimator, head, tube, fiber): the guide spot on the target through the closed path, then the
     focus ladder in the closed box (*source*: maintenance plan, monthly);
   - heaters or thermocouples: each thermocouple against a reference (maintenance plan, monthly); the limit controller
     is proven as at commissioning (*gap*: how to prove the 240 °C cutout without overheating the plate isn't written,
     beat 6.0059);
   - the gas panel: a leak check, then the O₂ sensors' zero and span (maintenance plan);
   - the stages: home, run the full stroke, read the current (maintenance plan, every build);
   - the chiller loop: the flow switch stops the laser when the flow stops (COOLING_FAULT, control README §1.2).
4. **Take the NOTICE sign down** once the box is closed and the checks pass.
5. **Close the service log row:** what was done, what was checked, the result, and a downtime-log row
   (`desktop-lpbf/reliability/downtime-log.csv`) if the machine was out of service.

## 6. Changes the LSO hears about

- **Before the work:** anything that opens the beam path or the chain (§4's table).
- **After it:** whether the Class 1 check has to be repeated. Changing the window, its ring, the camera port, a box
  panel, the beam tube or the head may change what leaks; which of these needs a new check, and which a new
  registration, is the LSO's to say (question LSO-V1; Stanford's manual, as `safety.md` §3 cites it, re-registers a
  Class 3B or 4 laser after a major modification).
- **A change that alters the machine** (a new part in the chain, a viewing window, a second laser) goes through
  management of change ([P-08b](08b-dust-hazard-analysis.md) §9) as well.
