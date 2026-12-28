# FT-1 audit, Dec 26 (5 of 8): safety, for people first

Report only. Nothing in the design, the orders or another PR was edited. Requested in issue 664.

**Status: cold pass.** This first version was written and pushed before I opened the earlier reviews
(`shop/rubber-duck-dec18.md`, `assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`). Ratings are
provisional until each must-fix and should-fix has a second, independent confirmation; the comparison with the
earlier reviews, the single-fault table and the claim-by-claim check of the documents for the Laser Safety Officer
(LSO) and EHS are added in later commits.

## What was read, and at which commits

Every branch head matched the commit named in the request. PR 653's head, which the request did not list, is 43c39a4.

| What | Branch (PR) | Commit |
|---|---|---|
| Fast-track design, safety gate, LSO numbers sheet, kit and questions | `claude/desktop-lpbf-fast-track` (294) | 499a3a4 |
| Power, safety performance level, UPS | PR 500 | 7fdcf98 |
| Wiring, gas line, room facts | PR 506 | 2837a3a |
| Procedures, lockout, questions for EHS and the LSO | PR 505 | 59cf1d8 |
| Gas monitoring and powder | PR 517 | 4395741 |
| Firmware and supervisor | PR 556, PR 510 | 6b4855a, bda5bdc |
| Shop programs, build modules, fasteners, marks, hopper, bring-up | PRs 504, 562, 498, 508, 511, 649 | cf54bf0, 85ab455, fe653cc, c7437d4, cc3a034, 24ce205 |
| Scan controller, round 6 | `study/scan-controller-rev-a1` (653) | 43c39a4 |

Ratings: **must-fix** could hurt someone, damage the laser or head, or stop the machine working. **Should-fix** would
cost a week or about $500. Everything else is **later**.

How each thing is known: *measured* (on the repo's files), *calculated* or *simulated* (my own scripts in
[`checks/`](checks/), not the repo's), *data sheet* (read from the maker), or *suspected*.

## Cold findings

| # | Rating (provisional) | Finding |
|---|---|---|
| C1 | must-fix | A parked or misdirected full-power beam reaches the thin stainless box, nothing in the interlock chain can see it, and the guard the LSO is told "stays" (the beam-catch strip) is in no parts list, drawing or shop program |
| C2 | must-fix (for the sheet; it is rightly on hold) | The LSO sheet's 20 ms stop time counts the relay only. The path being certified takes up to 515 ms, or 1,015 ms with one loop failed: 206 J or 406 J on a stationary spot, not 8 J |
| C3 | should-fix | With the Pico scan controller the fast stop is firmware only. The interlock chain reaches the board as one opto input that the firmware reads; no hardware on the board drops the gate when a guard opens |
| C4 | should-fix | Room oxygen: the flow-limiting orifice is drawn after the 12.5 ft hose, the build exhaust has no duct out of the enclosure, and the percentages given to EHS ignore Provo's altitude |
| C5 | should-fix | The box's pressure relief was sized around the Saginaw door, which lifts at 22 mbar. The Wiegmann box that is coming has a clamped door, so the home-made pallet relief becomes the only relief, and its set point needs redoing against the new box |
| C6 | later (say it plainly in the documents) | The E-stop opens the laser chain and the heater contactor only. It does not stop the motors or the argon |
| C7 | known, still open (PR 500 says so itself) | The interlock chain as drawn reaches PL c (key switch PL b) against a required PL d or e, and the bought key switch has fewer contacts than the I/O list uses |
| C8 | known, still open (PR 505's README says so itself) | The $35,000 "now" machine drops parts that the software and the board need before they will run: the exhaust oxygen transmitter, the extra thermocouples, the port windows, the reset and start buttons |

### C1. A parked or misdirected beam, the thin stainless box, and the beam-catch strip that isn't there

**Place.** `desktop-lpbf/pareto/safety/README.md` §B and §B2, `pareto/safety/options.csv` row SAF-BEAMCATCH,
`fast-track/day0/safety-equipment.md` lines 29-34, 85, 115 and 301 (all 499a3a4); `fast-track/cad/ft_checks.py`
(499a3a4); `fast-track/control/io-list.csv` row S-12 (499a3a4, PRs 500, 506 and 517);
`control/scan-controller/design/spec.md` §3a (499a3a4).

**What goes wrong.** The safety gate's own geometry says a beam commanded to the head's limit lands 96-105 mm from the
lens axis at deck and floor height, while the deck's front edge is 47.5 mm from the axis and the wall is 120 mm. So a
stalled or wrongly commanded beam can sit on the box floor or on the argon feed tube (0.9 mm wall). The gate's fix is a
1/4 in. 6061 strip over the floor and the tube with one more 67L075 thermostat on it, "if the CAD's full-field
beam-hit check finds them reachable". The kit document for the LSO then lists the strip under "What stays as it was.
Nothing that makes the machine Class 1 changes".

- *Measured on the files:* the strip appears only in `day0/README.md`, `day0/safety-equipment.md` and PR 500's
  performance-level files. It is not in `parts.csv`, the full BOM, the CAD, `fab/`, the shop programs (PR 504), the
  build modules (PR 562) or any procedure (PR 505), and the I/O list has no thermostat for it (S-12 is four
  thermostats, on the beam tube and the window ring).
- *Measured on the files:* the full-field check it depends on does not exist. `cad/ft_checks.py` checks the working
  beam against the parts and says itself that "a command to its full field would put the beam on the window stack and
  the tube".
- *Calculated* ([`checks/beam.py`](checks/beam.py)): on the floor, 52.7 mm past the focus, the 400 W beam is
  Ø1.04 mm with a peak of 94 kW/cm².
- *Simulated* ([`checks/burnthrough.py`](checks/burnthrough.py), table in
  [`checks/out/burnthrough.md`](checks/out/burnthrough.md)): the front of the sheet melts in 3 to 11 ms. Time to a
  hole depends on what the melt does and on the absorptance, and I give both ends:

  | Sheet | Hole, if the melt is blown clear (lower bound) | Hole, if the melt stays until it boils, absorptance 0.60 | Same, absorptance 0.35 (cold, clean) |
  |---|---:|---:|---:|
  | 1.21 mm (18 ga) | 0.04-0.07 s | 0.4 s | 2.4 s |
  | 1.52 mm (16 ga) | 0.05-0.09 s | 0.9 s | 10.6 s |
  | 1.90 mm (14 ga, 0.075 in.) | 0.07-0.12 s | 2.6 s | holds for 30 s |
  | 3.0 mm | 0.11-0.19 s | holds for 30 s | holds for 30 s |

  So the unconfirmed wall thickness moves the answer by about three times between 16 and 14 gauge, but neither gauge
  can be called a passive guard for a parked 400 W beam: the honest range for 14 gauge runs from a tenth of a second
  to "it holds", and a floor with spatter or oxide on it sits at the fast end.
- *Measured on the files:* nothing in the certified chain watches the floor, the walls or the lid. The thermostats are
  on the tube and the window ring, and the extra thermocouples (window ring, tube, box air) are deferred in the
  $35,000 build. The only hardware limit on a parked beam is the scan controller's dwell permit (gate high for more
  than about 100 ms, or 430 ms with JP2 fitted for the T3 bars), which the spec says "is not a safety function for
  people", and which does not see a beam that is parked while the gate pulses (no motion permit; the head's status is
  read by firmware).
- *Calculated:* a bare aluminum strip would turn the problem into a reflection. At cold absorptance it sends about
  90 % of the beam on: 360 W, Ø2 mm on the front wall (16 ga: 2.6 s at absorptance 0.60; 14 ga: 8 s) or Ø5 mm on the
  lid (16 ga: 6 s; 14 ga: 19 s). The gate's screening uses a hot absorptance of 0.40, which is the careful choice for
  the strip itself and the careless one for what it reflects.

**Smallest fix.** (1) Before machining: put the strip in `parts.csv`, the CAD and the shop list, with a fifth
thermostat in the chain, a matte finish and an angle or lip that keeps its reflection off the lid and the front wall;
or fit a fixed field stop under the window so the beam cannot leave the deck. (2) Run the full-field check the gate
asked for (every command the head can reach, direct beam and first reflection, against floor, walls, lid, feed tube
and window ring). (3) In the LSO documents, stop listing the strip as existing, and say what holds a parked beam and
for how long. (4) When the box arrives, measure the wall and the door with a micrometer.

**Who and when.** The design run for (1) and (2), before the Jan 4-6 machining; Sterling for (4) when the box arrives
(about Dec 30); the documents before anything goes to the LSO.

### C2. The 20 ms on the LSO sheet

**Place.** `fast-track/day0/lso-numbers.md` lines 23-25 and `day0/lso_numbers.py` (499a3a4); PR 500
`install/safety-pl.md` §7 (7fdcf98); `control/README.md` §5 (499a3a4).

**What goes wrong.** The sheet has three rows for "energy on a stationary spot before the beam stops": 1 ms (0.4 J,
"laser gate and wiring"), 20 ms (8.0 J, "safety relay into the laser's interlock loop") and 100 ms (40 J, "a slow
path"). The 20 ms is the safety relay alone (its outputs open within 15 ms). The relay then opens the laser's
interlock loops, and the laser's own response is the rest of the path: per PR 500's reading of IPG's guide, diode
power is off within 500 ms, and within 1,000 ms if one loop has failed. So the path the LSO is asked to accept is
**up to 515 ms, or 1,015 ms with one fault**, which PR 500 states correctly and the sheet does not.

- *Calculated* (400 W × time): 206 J at 515 ms and 406 J at 1,015 ms, against the sheet's 8 J: 26 and 51 times more.
- The 1 ms row is not a safety path at all: it is the gate line, driven by firmware (see C3).
- *Calculated* (ISO 13855 hand speed, 1.6 m/s): a hand moves about 0.8 m in 515 ms, so a guard that can be opened
  faster than that (the beam tube's half-shells first, then the lid) needs either guard locking or a measured opening
  time. PR 500 says the lid's opening time has not been measured and no locking option is chosen.

**Smallest fix.** Replace the 20 ms row with "up to 515 ms by the makers' figures (1,015 ms with one interlock loop
failed), 206 J and 406 J; measured value: to be filled in at the arrival check", drop or relabel the 1 ms and 100 ms
rows as not safety-rated, and measure the real drop time on the bench when the laser arrives (a photodiode on the
guide beam or the laser's own "emission" output against the loop opening). **Who:** the next run on the LSO sheet;
Sterling for the bench measurement. **When:** before the sheet goes to the LSO. No Jan 4 order depends on it unless a
guard lock is chosen.

### C3. The fast stop is firmware only

**Place.** PR 556 `control/xy2-100/README.md` (FW-10; 6b4855a), PR 506 `wiring/README.md` and
`wiring/out/tables.md` (2837a3a), `control/scan-controller/design/spec.md` §3a (499a3a4), round 6 on PR 653 (43c39a4).

**What goes wrong.** With the RTC4 or RTC5 card, relay K3 pulled the card's /STOP input in hardware when the chain
opened. With the Pico 2 board that is being ordered, SAFETY_OK goes to opto input IN3, and the firmware stops the list
and refuses to arm. The board's hardware permits are the oxygen relay, the host heartbeat and the dwell limit; the
spec says "nothing from the G9SE chain or the interlocks passes through it". K3's cable to the RTC4 is a "later"
fallback. So between a guard opening and the laser's own shutdown (C2), the only thing that shortens the exposure is
code. *Measured on the files.*

**Smallest fix.** Don't claim the fast path anywhere. If a shorter stop is wanted in hardware, the place is outside
the board: K3's spare contact in series with the gate line to the laser (or the laser's modulation enable). **Who:**
the wiring run. **When:** before the wiring is built; not a Jan 4 order item (K3 is already in the list).

### C4. Room oxygen

**Place.** PR 506 `wiring/GAS.md` (2837a3a) lines 17 and 26-29, `day0/cb154-facility.md` (2837a3a) line 25, PR 505
`procedures/questions-ehs-lso.md` (59cf1d8), `pareto/safety/README.md` §E (499a3a4).

**What goes wrong.**

1. *Measured on the files:* GAS.md's text puts the flow cap "right after the regulator", but its line order is
   regulator, line relief, **hose, inlet adapter, orifice**. A hose that comes off or splits is then upstream of both
   the orifice and the solenoids that the room monitor closes, so nothing limits or stops the release but the
   cylinder valve.
2. *Measured on the files:* no duct from the box exhaust to the building exhaust is drawn, so the build's argon ends
   up in the powder enclosure (about 37 m³).
3. *Calculated* ([`checks/room_o2.py`](checks/room_o2.py), [`checks/out/room_o2.md`](checks/out/room_o2.md)), with
   no fresh air: the T3 build's exhaust takes the enclosure to 19.5 % in about half an hour; a hose off upstream of
   the orifice (300 std L/min, my estimate) in about 7 minutes, and one whole cylinder leaves the enclosure near
   15 %. The repo's figure for the same release is "about 17 %", because it treats standard liters as room liters:
   at Provo's pressure a standard liter fills about 1.16 L.
4. *Calculated:* at Provo, 19.5 % oxygen is the partial pressure of 16.7 % at sea level and 20.9 % is that of 17.9 %.
   The percent alarm is still the legal one, but the margin to symptoms is thinner than the documents imply.
5. *Suspected, needs a fact from Facilities:* the room sheet says the dehumidifier "supplies 337-391 CFM through a
   MERV 13 filter". If that is outside air, every case above is covered (185 CFM holds 19.5 % against the hose-off
   case). If it recirculates, none is. The documents for EHS do not say which.
6. Known in PR 505 (EHS-O8): the room monitor is fed from the machine's own 24 V supply, so it is dark exactly when
   the cabinet is locked out or tripped.

**Smallest fix.** Move the orifice to the regulator outlet, as the text already says (no cost). Ask Facilities whether
the 337-391 CFM is fresh air. Duct the exhaust out of the enclosure, or state the build-time limit without it. Redo
the percentages for EHS at Provo's pressure. Power the room monitor from the wall. **Who:** the gas run and Sterling.
**When:** before first argon in the room; the orifice position before the gas panel is plumbed.

### C5. Pressure relief and the new box

**Place.** PR 506 `wiring/GAS.md` pallet-relief section (2837a3a); `fast-track/README.md` §3.1 (499a3a4).

**What goes wrong.** The pallet relief (Ø32 seat, 161 g, lifts at 18.5 mbar) was given a window of 18.5-20 mbar
because the Saginaw door's corners lift at 22 mbar: the door was the backstop. The Wiegmann SSN4161208 that is
arriving closes with clamps, so the door may hold far more, and the shop-made pallet is then the only passive relief
between a blocked exhaust and whatever gives first (the gasket, or the Ø100 window's seal). The leak-decay test
plugs the exhaust on purpose, so that test rests on the pallet alone. *Measured on the files; the Wiegmann's door
behavior is not known yet.*

**Smallest fix.** When the box arrives: measure the pressure at which the clamped door starts to leak, and set the
relief window from that and from the window seal. Prove the pallet lifts (a hand-pump test) before every decay test.
**Who:** Sterling at the bench, then the gas run. **When:** after Dec 30, before the first purge.

### C6. What the E-stop does not do

**Place.** `fast-track/control/README.md` §2 and §3, `control/io-list.csv` rows for the E-stop (499a3a4).

The E-stop's two channels open the laser chain and its third contact drops the heater contactor. The motors and the
argon keep running, and mains stays on ("The E-stop does not cut mains"). Keeping argon on after a stop is defensible
(hot powder stays inert), and the moving parts are inside a closed box. But the safety gate's own rule asks for motion
and heat, and a person told "hit the E-stop" in an argon alarm will find that it doesn't stop the gas. *Measured on
the files.* **Smallest fix:** say on the label and in the documents exactly what the button stops, and name the argon
shutoff (cylinder valve, and the monitor's own relay) beside it. **Later**, unless the LSO or EHS asks for more.

### C7 and C8. Known and still open

- **C7.** PR 500's `install/safety-pl.md` already reports that the chain as drawn is below its required performance
  level (PL c, key switch PL b, against PL d or e), that the lid switch and the two tube switches in series mask each
  other's faults, and that the fix costs $143-340, which is not in the "now" list. The bought key switch (1 NO +
  1 NC) does not have the three contacts the I/O list uses.
- **C8.** PR 505's README lists, among its own findings, that the $35,000 build defers the exhaust percent-oxygen
  transmitter that the supervisor needs to finish a purge, the extra thermocouples (the supervisor then faults on an
  open thermocouple), the port windows (leaving open bores in a Class 1 enclosure unless plugged with metal), and the
  reset and start buttons the board and the laser need.

Both need an owner and a date before first light; neither is new.

## Still to come in this audit

Stop-time and exposure numbers with their own script; powder fire and the HEPA change; lockout; the pressure-relief
numbers for the new box; the state of the machine after every single fault; the claim-by-claim check of the LSO and
EHS documents; a second confirmation of each must-fix and should-fix; then the comparison with the earlier reviews.

## For the other audits

- **Mechanical / CAD:** the deck "sits on the box's four panel studs", and the door, clamps, hinge side and relief
  position are all drawn for the Saginaw box. The Wiegmann SSN4161208 needs its own check of stud pattern, door
  flange, clamp positions and where the window ring and tongue switch land.
- **Controls / firmware:** the "now" build has no way to make permit P1 without the trace analyzer's relay wired, and
  no PERMIT RESET or LASER START button on any station (PR 505 README items 10, 20, 22).
- **Optics:** the full-field ray check (C1) is also what decides whether the beam can reach the window ring or the
  tube wall at full power.
