# FT-1 audit, Dec 26 round, 6 of 8: electrical and cooling

Written 2026-12-28 and 29 for issue 665: the first run stopped at about 01:00 UTC when its allowance ran out, and
a retry run carried on from its last commit (section 2). Report only: no design file, order list or other branch
was changed.

**The one-line answer: ready after named changes.** The Jan 4 order can go once the list is merged with the
install and wiring branches and about a dozen small lines are added (section 3). Three hole tables need a look
before anything is drilled (the cabinet's back panel, the scan controller's box, and the process box if it has no
ground studs). The wire list has to be regenerated before the cabinet is wired from it.

## 1. The five findings that matter most

1. **The booster pump can put far more water pressure on the laser than its 3.5 bar rating (C1, must-fix).** One
   small valve, set by hand, is all that holds the pressure down. The pump's own safety valve is set to 17 bar,
   and the motor holds 6 bar all day. If the valve is stuck or turned the wrong way, the laser's inlet sees 3 to
   8 bar, and the scan head's branch, which its maker limits to under 4 bar, sees 4 to 9 bar at its tee. Set the
   valve on a dummy loop before the laser is ever connected, put the head's needle valve on its inlet side, and
   add a second valve as a backup (about $50, on the Jan 4 order).
2. **A shorted heater would overheat two thin wires in the cabinet, and no breaker would stop it (E1, must-fix,
   with E4 and E11).** The heater supply pushes 28 to 36 A into a short for as long as it lasts. The path back runs
   through two 18 AWG wires that pass 160 °C in under a minute; the 20 A breaker may take minutes or never open.
   The fix costs nothing: one thick wire from the heater supply's minus to earth. The wire list also draws an
   older heater bus than the power design, has no fuse on any heater, and the breaker itself has no place on the
   panel where it fits (E11). And it lands the heater bus on the wrong output terminal of both solid-state relays
   (E14): wired that way the heaters would stay on whatever their controllers do, until a limit trips.
3. **The oxygen instruments as wired (E13 and E15, must-fix as checks; E2 and S1).** The used trace
   analyzer is wired for 24 V on the terminals its manual calls BAT+ and BAT-, and the manual warns that a
   battery pack, if the unit has that option, can overcharge and explode on outside DC power. Look inside it
   before it is wired. The room monitor's alarm contact, the one that shuts the argon off, is named in the wiring
   for terminals that only the monitor's other relay has; wired there, a dead monitor would read "air is good".
   Rename two wire ends, and before the first argon pull the monitor's plug and watch the argon permit drop.
   Two signals sit on pins that the analog board keeps for its own reset and interrupt, so the board may be held
   in reset whenever the laser is not emitting, which is the whole purge. And a wire is missing: the oxygen
   instruments' supply current gets home only through a USB cable's ground. Every one of these fixes is free,
   and all are needed before the cabinet is wired.
4. **The used laser's 30 days are running, and three cheap steps decide whether it is tested safely in time
   (E6, C3, S5).** It was due Dec 28, so the seller's 30 days from delivery end about Jan 27 to 30. Order both
   possible cords on Jan 4 instead of holding the cord. Test its water circuit with 2 bar of air before any water
   goes in. Measure its modulation input before the scan controller's 12 V gate is ever plugged into it. Its
   first test at power also waits for the chiller and the loop's parts, which the Jan 4 list puts in hand about
   Jan 12: a week's slip there moves that test into the window's last days.
5. **The Jan 4 order list and the cooling loop are not what will be built (E9 and C4).** The list is made from
   the base branch and lacks 29 of the 39 parts that the install and wiring branches mark "now", among them the
   heater breaker, the terminal blocks for the laser's and scan controller's signals, the Pi's input board and
   the 18-core station cable. The cooling loop to be ordered exists only as notes in a spreadsheet; the wiring,
   the supervisor and the procedures each describe an older loop, and its fittings are one $150 line with no part
   numbers (about two dozen parts joint by joint, with BSP adapters at the chiller). One run before Jan 4 should
   merge the lists and draw the loop with its fittings named.

## 2. How the audit was done

- **Scope.** The wire list, supplies, fuses, grounding, plugs, inrush, the 208 V circuit and the laser's cord,
  the ripple at the scan head, the cabinet's heat and layout; the chiller, booster, relief, flow switch and
  hoses, and what happens when the water stops; and what connects to the scan controller (not the board).
- **Branches read.** PR 294 `499a3a4` (the base, and this branch's parent), PR 500 `7fdcf98`, PR 505 `59cf1d8`,
  PR 506 `2837a3a`, PR 508 `c7437d4`, PR 510 `bda5bdc`, PR 517 `4395741`, PR 556 `6b4855a`, PR 649 `24ce205`,
  PR 653 `43c39a4`. Every head matched the commit named in the task; the task named no commit for PR 653.
  PRs 498, 504, 511 and 562 (fasteners, shop programs, hopper, build modules) hold nothing in this topic.
- **Cold first.** The three topic files were written and pushed before any earlier review was opened:
  [`electrical-cold.md`](electrical-cold.md) (E1 to E11; E12 to E18 were added afterwards),
  [`cooling-cold.md`](cooling-cold.md) (C1 to C11; C12 and the joint table [`cooling-joints.md`](cooling-joints.md)
  came in the retry run) and [`scan-io-cold.md`](scan-io-cold.md) (S1 to S5, L1 to L10). The cooling and scan controller passes were each
  done by a helper; I then checked their top five items myself (the "second look" at the end of each file).
- **My own checks.** Sixteen scripts in [`checks/`](checks/) (section 9), each working from the branches' own
  tables and from makers' sheets, with nothing imported from the repo. Makers' sheets were read first-hand:
  Mean Well, SCANLAB, MCC, Eaton, Omron, WEG, Weidmüller, Crydom, Procon, Aquatrol, Gems, TEYU, Parker, IPG (a
  sibling laser), Waveshare, Alpha Omega, Macurco, PATLITE, Omega, AutomationDirect (ProSense; the SOLO's manual),
  Phoenix Contact, Raspberry Pi, Digital Loggers and Wiegmann, and McMaster-Carr's pages for the flowmeter. None
  is committed here; each file lists its links.
- **A second, independent way for each must-fix and should-fix.** For the electrical items, a second reader
  was given six questions and the design files, not my findings; it read the sheets and did its own sums, and
  agreed on all six (E1, E2, E3, E4, E6, S1). The others have a second calculation, a second search or a named
  bench test in the table below.
- **Then the earlier reviews.** The Dec 18 shop review (`shop/rubber-duck-dec18.md`; written Dec 19, so some files
  call it the Dec 19 review), the assumptions audit (PR 561), the ablation study (PR 564) and the scan controller's
  reviews (PR 653) were opened only after the cold files were pushed. Every finding is labeled in section 4 and
  compared in section 5.
- **After the comparison** I went on checking: each instrument's supply against its maker's manual (which found
  E13), the solid-state relays' terminals against their maker's sheet (which found E14), a time-domain simulation
  of the head's supply rail, and a sweep of every conductor against what its supply can hold. A helper then read
  every other bought device's terminals in the wire list against its maker's drawing, with the solid-state relays
  given to it blind: it found E14 again on its own, and E15 to E18. I read the pages behind each of those myself.
- **The retry run (Dec 29, from 01:10 UTC)** picked up from the first run's last commit (dcaffcd). It finished
  the head cable's length sweep that the first run had left uncommitted, which changed E3's fix, and then sized
  that fix: four capacitors of about 2,200 µF, two a rail, with their ripple current, the supplies' start-up into
  them at 8.55 A, and the −15 V rail's polarity. It read SCANLAB's series sheet for the head's water (new note
  under the cooling's checked items, and C1's 4 bar for the head is now the maker's figure); checked the booster's
  power relay, a mains dropout, the new process box's bonding (E8) and the swapped DE-9 (L9); read the chiller
  seller's store data (C7) and Mouser's stock for the supplies; added second ways for C3 and C5; re-read every
  branch head more than once (none had moved); and modeled the head's supply a second, independent way
  (`elec_head_statespace_recheck.py`, which agrees within 1 to 2 mV). It ran three helpers, one at a time or two
  at once: one on every water joint of loop R, one on the report's consistency, and one that read the retry run's
  own edits with fresh eyes. I checked their results before using them. The joint table is
  [`cooling-joints.md`](cooling-joints.md): it adds detail to C1, C4, C7 and C8 and no new finding, and one of its
  items was wrong (corrected there). The fresh-eyes read corrected E3's start-up limit (about 5,400 µF a rail, not
  6,000) and E8's label (PR 508's check 2 already rules out hinges and anodized joints), and tidied a dozen lines.
- **Ratings** follow the task. Must-fix: it could hurt someone, damage the laser or head, or the machine can't
  work. Should-fix: a week or about $500. Everything else is later.

## 3. What to do, by date

**This week, as the laser, head, analyzer and stage arrive (all were due Dec 28):**

| Step | Why |
|---|---|
| Read the laser's power inlet (a C14?), the rating of the fuse or breaker beside it, and whether both lines are fused. Photograph every connector on its rear panel and note each one's gender. If its RS-232 port is a DE-9 plug, label the head's ±15 V cable and the RS-232 lead before either is made up: once E3's bond is in, a swap shorts the head's supply through the laser's signal ground. Read the thread and size (or push-in) of its two water ports: they decide row A41b | E6, S5, L9, C4 |
| Measure the head's water and air push-ins (6 mm, 8 mm or 1/4 in.) before the 6 mm tube (B0084) and A41's push-to-connects are bought | C4, C12 |
| Let the crate stand a day at room temperature, then hold 2 bar of dry air or nitrogen on the laser's water circuit for 15 minutes with a gauge. A falling gauge is a leak: tell the seller inside the window | C3 |
| Ask IPG for the interface description and the water limits for this serial number (Sterling) | S5, C5 |
| Plug nothing from the scan controller's J3 into the laser until the BNC input's current has been read against voltage, 0 to 5 V, from a bench supply limited to 10 mA | S5 |
| Open the trace analyzer and look for a battery pack; read its model number against its manual. If it has one, take it out or run the analyzer from its own 115 VAC cord, not from the cabinet's 24 V | E13 |

**On the Jan 4 order:**

| Line | Why |
|---|---|
| Merge the "now" rows of PR 500 `install/bom-rows.csv` and PR 506 `wiring/out/bom-rows.csv` into the list, and drop the base rows they replace (the 20 A main breaker, the 12-core station cable, the 4-hole station box, the Modbus input board) | E9 |
| The heater breaker F1 (FAZ-B20-1-NA-L-SP) and 10 AWG wire in red, black and green/yellow | E9, E1, E4 |
| A second thermocouple for the plate: the wire list has one for the plate's controller and one for the limit controller, and the list buys one (row B0201, whose junction type is not given). Buy both as type K, ungrounded, like the block's (B0202). About $45 | E9 |
| Nine fuse terminals with 5 x 20 mm fuses (Phoenix UT 4-HESI (5X20), 3046032, or the like): eight at 5 A for the heaters, one at 1 to 2 A for the scan controller's 24 V lead | E4, E5 |
| Both molded laser cords, L6-20P to C13 (the change list's L-com PPA00017-6FT) and L6-15P to C13 (not at L-com, McMaster or Tripp Lite; see E6), once the inlet is confirmed | E6 |
| The two HDR-150-15 from stock, with their two reverse diodes | E3 |
| Four valve plugs with a built-in suppressor (or four 1N4007), and two clip-on suppressors for the contactors K1 and K2 | S2, E12 |
| Two Raspberry Pi Picos, two USB leads and a powered USB hub (or move PR 556's row X01 onto the list) | S3 |
| The scan controller's reset button, with its optocoupler and cable if it goes at the station | S4 |
| A second relief valve (set to about 42 psi), a spare ball valve, a push button, a 3/8 in. spring check valve and a compound gauge for the booster's suction: about $120 | C1, C2, C9 |
| Four low-ESR capacitors of about 2,200 µF at 25 V or more, for the head's end of the ±15 V cable (about $10), two a rail in parallel (about 4,400 µF a rail; each one carries about 1.2 A rms on the hardest pulses; Nichicon UHE1E222MHD, rated 2.88 A, is one that fits and was in stock; more than about 5,400 µF a rail could make the supplies start in their current limit), and a small box for them by the head. On the −15 V rail the plus lead goes to GND: mark the box and check with a meter before the head is plugged in. With the cable and panel wires PR 506 draws, the set point alone no longer keeps the head inside 15.0 to 16.5 V on 6 A pulses (E3, added Dec 29). Not a catalog LC filter: see E3 | E3 |
| Optional hedge: two FAZ-D6 breakers ($58) in case Q2 (both head supplies) or Q3 (the 24 V and 5 V supplies) trips its FAZ-C6 on inrush | inrush |
| Before the order: the loop R page (C4), so that row A41 is bought as named parts. Joint by joint that is about two dozen joining parts and as many clamps (`cooling-joints.md`), with R 1/2 (BSP) adapters at the chiller, an elbow between the flow switch and the meter, and tees for the two gauges. A41's $150 is probably $200 to $250 short (estimate) | C4 |

**Before the cabinet is wired from PR 506's list (Jan 5 to 7 in the break plan):** regenerate the list with

- PR 500's heater bus: 10 AWG to F1, one contactor pole a zone, a fuse a heater (E4);
- the heater supply's minus bonded straight to PE in 10 AWG, wire `406-3` dropped, wire `201-2` in 14 AWG, and
  10 AWG bonds from the PE stud to the frame, the box, the laser's earth stud, the chiller and the head's mount
  (the parts PR 508's bond check lists), plus the scan box's strap (E1, E8);
- one wire from X3:39 to X2:7 (S1) and one from X2:12 to PE (E3); the head's ±15 V cable named as the Jan 4 cable
  (A3092012-1, three cores a rail, by pin) in place of "3 × 1.5 mm²", and its panel wires shortened if the panel
  allows (E3);
- LASER_EMISSION and LIMIT_OK moved off GPIO 16 and 20, with `io-list.csv`, `pinode.py` and its tests (E2);
- the heater bus on terminal 2 of each solid-state relay and the heaters on terminal 1 (E14), with a lamp test
  before the heaters are connected;
- a fuse in the scan controller's 24 V lead and one in the LED trigger's 5 V wire (E5), bare wire in the breakers'
  terminals (E10), the two reverse diodes, and the water string's three missing runs (C4);
- the room monitor's alarm cores named "ALARM A" and "ALARM B", with "Arc = nC" in the row (E15); a fourth core
  for the room monitor's current loop and a small fuse in its feed (E16); the stack light's gray lead on the
  cable's spare core to +24 V (E17); and both legs and colors of every thermocouple (E18).

The same steps are in [`actions.csv`](actions.csv), one row each, for the run that combines the eight audits.

**Before drilling or machining:**

- The cabinet's back panel: F1 does not fit on rail C, and the heater supply sits too close under K1 and K2
  (E11).
- The scan controller's box: the hole for the reset button or its cable (S4), and a status cable that fits its
  gland (L1).
- The process box (the Wiegmann SSN4161208 due about Dec 30): look for ground studs when it is unpacked; if there
  are none, its hole table gets a bond-bolt hole on the shell, which also takes one end of a braid across the
  hinge, and one on the door for the braid's other end (E8). Its other hole tables were drawn for the Saginaw
  door: passed to the shop audit (section 8).

**At commissioning:** set each HDR-150-15 to 15.90 V with a meter before the head is plugged in (its trimmer goes
to 18 V; the head's limit is 16.5 V), and the Pi's supply to 5.15 to 5.20 V (E3, E7); set the relief on a dummy
loop, read the dead-head pressure, and connect the laser only if it reads under 3.3 bar (C1); test the booster's
start in both power-up orders (C2); set the chiller's alarm to 3 K over its set point (C6); at 10 % power into the
dump, stop the booster and log which trip acts first (C5); scope both rails at the head's plug (E3). Before the
first argon, pull the room oxygen monitor's power plug and see the argon permit (K4) drop, then bring its sensor
under 19.5 % and see K4 drop at once (E15); on the bench, switch the room monitor's 4-20 mA output on in its menu
and see its loop read about 17.4 mA in room air (E16); lock the trace analyzer to one range, write it into row
G-05, and check with the power off whether its terminals 13 and 30 are common (E18). Before the heaters are
connected, do E14's lamp test and warm each thermocouple by hand to see its reading rise (E18). In PR 508's bond
check, measure every frame section that carries a bonded part, not only the one with the lug, as its check 2
already asks (E8). In the first hour at power, log the head's TEMPOK and the marks' drift (C12).

## 4. Every finding, with its label against the earlier reviews

Each finding's full text (the place, what goes wrong, how I know, the smallest fix, who and when) is in its
topic file. "Label" is one of: **new**; **known, open** (an earlier review has it and the design files don't
yet); **known, fixed**; **differs** (an earlier conclusion that I think is wrong). No finding is known and
fixed as a whole; three have a fixed part (S3's program, S4's prompt, L7's silkscreen). Five are must-fix and
fifteen should-fix (E3's row holds three parts); the rest are later.

### Must-fix

| ID | What goes wrong | Place (commit) | How I know, and the second way | Smallest fix | Who, by when | Label |
|---|---|---|---|---|---|---|
| C1 | One hand-set relief valve is all that keeps the booster's pressure under the laser's 3.5 bar. Stuck or set wrong, the laser's inlet sees 3.0 to 8.0 bar; the pump's own relief is set to 250 psi and the motor holds 6 bar without tripping. The head's branch is on the same line, and SCANLAB's series sheet limits it to under 4 bar (read Dec 29): its tee sees 4 to 9 bar in the same cases. The gauge at the laser's inlet is past its 5.2 bar limit in two of the three (5.3 and 8.0 bar), and at the top of the dead-head case (about 10 to 15 bar) so are the flowmeter and the clamped hose barbs, both rated 150 psi (10.3 bar; `cooling-joints.md`) | `shop/jan4-changes/cooling.csv` rows A36, A37, A39; `cooling/layouts.py` (499a3a4) | Procon's model matrix and catalog, Aquatrol's catalog (data sheets); my own hydraulic model (`cooling_hydraulics.py`). Second: I decoded the pump's code separately, worked the motor's power by hand, and scaled the line's drop by hand | Set the relief on a dummy loop, read the dead-head pressure, then connect the laser; a second relief at about 42 psi; the head's needle valve on its inlet side | Sterling: Jan 4 order. The commissioner: before the laser's first water (about Jan 12) | **new**. The Dec 18 review sets its single relief "with the laser's line on the gauges" |
| E1 | A heater shorted to its sheath returns 28 to 36 A through two 18 AWG wires (`201-2`, `406-3`). They pass 160 °C in 30 to 60 s; F1 may take minutes to an hour. The drawn earth to the frame is a 20 AWG core | PR 506 `wiring/out/wire-list.csv`, `core-maps.csv` (2837a3a) | Measured on the wire list; Mean Well's sheet; a thermal transient and the adiabatic rule (`elec_heater_fault.py`). Second: the blind reader's own model gives 29 to 86 s to 160 °C | Bond the heater supply's minus to PE in 10 AWG; drop `406-3`; `201-2` in 14 AWG; 10 AWG bonds to the frame and box | PR 506's owner, before the cabinet is wired (Jan 5 to 7) | **new**. The missing frame bond alone is known, open |
| S5 | The laser's real interface is undocumented. The scan controller's gate is a fixed 12 to 14 V; if this laser's BNC input is a clamped 5 V input, the first connection pushes tens of mA into it | Round 6 `design.py` J3, PR 653 (43c39a4); PR 649 `bring-up/CHECKLIST.md` (24ce205) | IPG's guide for the other generation (data sheet); suspected for this unit. Second: PR 649's checklist confirms the level and has no step that measures the laser first; the whole-machine review reached the same rule | Measure the BNC input from a supply limited to 10 mA before J3 is plugged in; ask IPG for this unit's interface | Sterling, this week; whoever first connects J3 | **known, open** |
| E13 | The used trace analyzer is wired for 24 VDC on its terminals 29 and 30, which its maker calls BAT+ and BAT-. With the battery option fitted, the maker says outside DC power overcharges the pack, "which may cause the batteries to explode". Nobody has recorded whether this unit has the option | PR 506 `wiring/out/core-maps.csv`, cable `ao3000` cores 1, 2 (2837a3a); `control/io-list.csv` G-05 (bda5bdc) | Alpha Omega's manual, section 2.2.1 and page 19 (data sheet); the cores measured on the files; the option on this unit is unknown. Second: the passages re-read with a second extractor; the look inside the unit settles it | Look for a battery pack before wiring. If there is one, remove it or run the analyzer on its own AC cord | Whoever unpacks the analyzer, before the cabinet is wired (Jan 5 to 7) | **new** |
| E15 | The room oxygen monitor's alarm contact, which holds the argon permit K4, is named "alarm relay 1 COM" and "NC" in the core map. The OX-6's alarm relay has two terminals, A and B, set open or closed in a menu; COM and NC exist only on its fan relay, which acts later (3 minutes, by default) and whose NC side stays closed when the monitor has no power | PR 506 `wiring/out/core-maps.csv`, cable `o2_room` cores 4, 5; `control/io-list.csv` G-07, G-08 (2837a3a) | Macurco's user instructions, pages 6, 7, 10 and 11 (data sheet); the names measured on the files; the contact's state without power is not in the manual. Second: found by the terminal check's reader, then read again by me | Name the cores "ALARM A" and "ALARM B" and add "Arc = nC"; before the first argon, pull the monitor's plug and see K4 drop | Whoever regenerates the wire list; the commissioner, before the first argon (about Jan 12) | **new** |

Rating notes. C1 and S5 are must-fix because the part at risk is the laser and each fix is one written step;
by likelihood alone either could be called should-fix. E13 is must-fix only as a check: it matters if this
unit has the battery option, and a look inside takes two minutes. E15 is must-fix in the same way: the design
means the contact to be fail-safe and says to check the manual, but the names lead to the contact that is not,
and what it guards is the room's air. I rated E1 should-fix in the cold pass and raised it
here: an unprotected conductor that passes 160 °C inside a duct with mains wiring is a fire risk, and the task's
rule is "could hurt someone". I rated S5 should-fix in the cold pass too; the whole-machine review rates it
must-fix as an arrival rule, and I agree.

### Should-fix

| ID | What goes wrong | Place (commit) | How I know, and the second way | Smallest fix | Who, by when | Label |
|---|---|---|---|---|---|---|
| E2 | LASER_EMISSION and LIMIT_OK are on GPIO 16 and 20, which MCC reserves for the MCC 128's reset and interrupt. The pull-up on GPIO 16 may hold the analog board in reset whenever the laser is not emitting | PR 506 wire list rows `623-1`, `625-1` (2837a3a); `ftctl/hw/pinode.py` on PR 510 (bda5bdc) and PR 556 (6b4855a) | MCC's specification (Table 8) and the library's source (data sheet); the effect is suspected. Second: the blind reader found the same two pins from the same table | Move the two signals to GPIO 5 and 6, or read them on two analog channels. A five-minute bench test shows the effect | PR 506 and PR 556, before the input board is built (Jan 5 to 7) | **new** |
| E3 | The head's ±15 V. Set to 15.3 V, the head sees about 14.5 V at its 6 A peaks, under SCANLAB's 15.0 V floor. With the cable and panel wires PR 506 draws (2.53 m and 2.26 m, 75 mΩ a loop), no set point keeps 15.0 to 16.5 V on 6 A pulses without a capacitor at the head's end. The supplies' midpoint is bonded to nothing | `cad/out/electrical.md` (499a3a4); PR 506 wire list node 901, rows `900-1`, `901-1`, `field-cables.csv` row `pm15` (2837a3a) | SCANLAB's and Mean Well's sheets; calculated (`elec_head_supply.py`). Second: the blind reader's own resistances give 14.7 to 14.85 V and a set-point window of 15.8 to 16.2 V (without the supply's dip; with it, 15.99 to 16.09 V at best); a time-domain simulation gives 14.54 V from 15.31 V, and 15.12 to 16.33 V from 15.90 V on the 2.4 m cable. On PR 506's lengths the static sum leaves a 30 mV window and the simulation none; 2,200 µF at the head's end opens it to 15.78 to 16.21 V, and two a rail (the fix as ordered) to 15.71 to 16.29 V. A second, independent model of the rail (state space, Runge-Kutta, its own tuning; `elec_head_statespace_recheck.py`) gives the same windows within 0.01 V | Set each supply to 15.90 V with a meter; four capacitors at the head's end of the cable; one wire, X2:12 to PE; scope the rails at the head | Jan 4 order (the supplies and capacitors); the rest at wiring and at stage S1 | set point: **differs** (the Dec 18 review keeps 15.3 V). Bond: **known, open**. Cable length: **new** |
| E4 | The wire list draws the older heater bus: 12 AWG ahead of F1, both zones through one contactor pole (16.7 A of its 20 A), and no fuse on any heater | PR 500 `install/power.md` §1 (7fdcf98) against PR 506 wire list rows `400-1`, `401-1`, `402-1` (2837a3a) | Measured on the two files. Second: the blind reader lists the same five differences | Regenerate the list from PR 500; a 5 A fuse a heater | PR 506 with PR 500, before wiring; fuse terminals on Jan 4 | **new**. Leg protection alone is known, open |
| E6 | The laser's cord is on hold, and it gates the laser's test inside the seller's 30 days | `shop/jan4-changes/power.csv` row "L1 (new)" (499a3a4); PR 500 §2a (7fdcf98) | Measured on the files; the cord's short-circuit and overload sums (`elec_laser_circuit.py`). Second: the blind reader's sums match (57,200 A²s; 68 °C at 20 A) | Read the inlet now; order both molded cords on Jan 4 | Sterling; Facilities for the breaker and receptacle | **known, open**. The Dec 18 review holds the cord until Facilities answers; I would order both now, for $32 more |
| E9 | The Jan 4 list lacks 29 of the 39 "now" parts of PR 500 and PR 506 (about $1,200), and buys a 20 A main breaker where PR 500 changed it to 15 A | `shop/out/jan4.csv` (499a3a4) against PR 500 `install/bom-rows.csv` (7fdcf98) and PR 506 `wiring/out/bom-rows.csv` (2837a3a) | Measured: `elec_orders_vs_design.py`. Second: `git merge-base` shows neither branch is in PR 294, and a text search of the lists for the parts' names finds none | One run that merges the rows and drops the replaced ones | The Jan 4 list's owner, before Jan 4 | **new** |
| E14 | Both heater SSRs are drawn with their outputs reversed: the heater bus lands on terminal 1, which the maker marks minus. A MOSFET relay wired backwards conducts whatever its input does, so both zones would heat at full power until the 225 °C soft limit or the 240 °C limit trips | PR 506 wire list rows `403-1`, `403-2`, `404-1`, `405-1` (2837a3a) | Crydom's sheet, two editions with separate drawings (data sheet); the rows measured on the file; the consequence inferred from the output type. Second: the two editions agree; a lamp test at wiring settles it | Swap the two output wires on each relay in the wire list; test with a lamp before the heaters are connected | PR 506's owner, before wiring (Jan 5 to 7) | **new** |
| E17 | The stack light is drawn with one of its two power leads. PATLITE: with the gray lead open, "An inrush current of 0.7A flows through the signal line". Two of the signal lines are the used laser's status outputs, rated 100 mA in the core map | PR 506 `core-maps.csv`, cable `stack` (2837a3a) | PATLITE's LR catalog, page 10 (data sheet); measured on the core map; whether the laser's outputs survive it is unknown. Second: two readers of the same page | Gray on the spare core to +24 V, yellow to 0 V with a 1 A fuse; or drive the two tiers from relays | Whoever regenerates the wire list, before the cable is connected | **new** |
| S1 | The three oxygen instruments' 0 V and the Pi's ground have no wire to the control 0 V. About 0.5 to 0.7 A returns through the USB-RS485 adapter's ground; pull that plug and the instruments go off. A short across one instrument's supply would send the 24 V supply's 15 A or more the same way, through the analog board, the Pi and a USB cable | PR 506 wire list nodes 201, 206, 709, 219; `terminals.csv` X2:16, X3:39-41 (2837a3a) | Measured: a graph of the wire list and bridges (`scanio_ground_graph.py`). Second: I traced the same nodes by hand first, and the blind reader found the same gap | One 18 AWG wire, X3:39 to X2:7 | PR 506's owner, before wiring | **new**, and **differs**: three reviews took the tie as drawn (wire 206's note says so; no row does it) |
| S2 | The valve coils have no diodes. The scan controller's IN2 hangs on one coil's switched side and sees about -276 V for 0.4 to 1.5 ms at each switch-off, across a 200 V resistor | PR 506 wire `524-2` (2837a3a); round 6 `design.py` R42 (43c39a4) | Calculated (`scanio_coil_kick.py`); the valve's cut sheet. Second: my own hand sum gives the same figures, and rounds 5 and 6 of the board's review give 1.2 to 2.1 kV for the unclamped case | A suppressor plug or a diode on all four valves | PR 506's owner; Jan 4 list | **known, open**. One earlier line, "The input survives it", I think is wrong; the reviews ask for the diode at one valve |
| S3 | Nothing on an order list makes the host beat, so the scan controller's permit can never set | PR 556 `control/xy2-100/host-beat/README.md` (6b4855a); `shop/out/jan4.csv` (499a3a4) | Measured: no list names a Pico or a hub. Second: PR 556's own row X01 is marked "not on the order list" | Two Picos, two leads, a powered hub on Jan 4 | The Jan 4 list's owner | **known, open** (the program part is fixed on PR 556) |
| S4 | The scan controller's PERMIT RESET is inside a box under six screws; no button, hole or cable exists for it | PR 653 `enclosure/README.md`, round 6 `design.py` J9 (43c39a4); PR 556 `ftctl/scanctl.py` line 228 (6b4855a) | Measured on the files. Second: `ROUNDS.md` item 11 lists it as open | Decide the place (the board's review chose the station, through an optocoupler in the box), then add the hole, button and cable | The enclosure's owner, before the box is machined | **known, open** (the prompt is fixed). My cold fix, a button in the box's wall, was the option the review had turned down |
| C2 | The booster may never start: its power relay is fed through the chiller's alarm contact, and a stopped pump of this type blocks the chiller's flow | `shop/jan4-changes/cooling.csv`, the power relay row (499a3a4); PR 505 `procedures/06f-lockout-tagout.md` (59cf1d8) | Procon's and TEYU's documents; the outcome is suspected. Second: the logic re-read by me; a ten-minute bench test settles it | The bench test on arrival; a push button and a check valve on Jan 4 (about $20) | Sterling: Jan 4. The commissioner: on arrival | **new** |
| C3 | The used laser's water circuit gets no pressure test after December freight | PR 505 `procedures/01-receiving.md` line 115 (59cf1d8) | Measured on the file; whether it froze is suspected. Second: a search of six branches finds one water pressure test, the building skid's (`cooling/README.md` §2.7), with the laser and head valved off | 2 bar of air for 15 minutes before any water | Whoever unboxes the laser, Dec 29 to Jan 5 | **new**. The freeze risk itself is known, open |
| C4 | Loop R has no drawing, wiring or commissioning steps; four branches describe four older loops. The wiring puts the flow switch in the head's return. Its joints are one $150 line, A41, with no part numbers; the barbs and tees the list does name are all the dump's (retry run, `cooling-joints.md`) | `cooling/layouts.py`, `cooling/series.md` (499a3a4); PR 500 `install/chilled-water.md` (7fdcf98); PR 506 `field-cables.csv` (2837a3a); PR 510 `supervisor.py` (bda5bdc) | Measured on the files. Second: a search of five branches for "booster", "Aquatrol" and "FS-380" finds them only on PR 294 | One page before Jan 4: the loop in order, the fittings by part number (about two dozen, with BSP adapters at the chiller), the three missing wire runs, the start-up order | A run on the cooling thread; Sterling approves | **known, open**; the joint-by-joint detail is new |
| C5 | The flow switch proves 1.2 to 2.3 L/min, 35 to 65 % of the laser's minimum, and acts only through software, only while armed | `shop/jan4-changes/cooling.csv` row A40 (499a3a4); PR 510 `ftctl/supervisor.py` lines 395-403, `faults.py` line 71 (bda5bdc) | Gems' sheet; calculated. Second: the code re-read by me, and Gems' page re-read in the retry run (0.50 gpm ±20 %, differential up to 20 %: 1.2 to 2.3 L/min by hand) | Put the switch and meter in the laser's return; at 10 % power, stop the booster and see which trip acts | The person bringing up the laser, at stage S2 | **known, open**. That it acts only in software while armed is new |

Three of these (S3, S4 and E9's missing parts) are of the kind "the machine can't arm or be built until it is
done". I rated them by what a late fix costs, an ordering cycle, because nothing is damaged. The whole-machine
review rates the host beat and the reset must-fix.

### Later

| ID | What | Smallest fix | Label |
|---|---|---|---|
| E3 (ripple) | The HDR-150-15's ripple is 84 to 120 mVp-p against SCANLAB's 10 mVp-p: position noise, not a risk to the head. The LC filter that the earlier review asks for can push the head out of its voltage window: with 22 µH or more a rail, a 6 A pulse swings the head's supply by 1.3 V or more (simulated, `elec_head_filter_sim.py`) | Scope the rails at the head. The capacitors that E3's set point now needs at the head's end also take the switching ripple to about 2 to 5 mVp-p; no inductor | **known, open** (rated should-fix by the whole-machine review). On the cure I **differ**: no inductor |
| E5 | No branch fuses on the 24 V and 5 V buses. A reversed plug on the scan controller's 24 V lead is a dead short with nothing to open it. On the 24 V side no wire overheats (the supply shuts down in 2 to 3 s over 11 A; checked wire by wire). On the 5 V side one branch can: a short on the LED trigger cable holds 8 to 10 A in three 22 AWG wires (98 to 135 °C in the duct, on 105 °C wire) | A 1 to 2 A fuse in the scan controller's lead and a 0.5 A fuse in the trigger's wire `528-1` now; four fused groups later | scan controller's lead: **known, open**. The rest: **new** |
| E7 | The Pi 5 on a plain 5 V supply limits its USB ports and may throttle; its boot settings (`dtoverlay=spi0-1cs` and three more) are in no file | Set the supply to 5.15 to 5.20 V; one checked-in config file | **new** |
| E8 | The laser and the cabinet are earthed through two circuits, joined only by signal cables. PR 508's own commissioning check 2 (c7437d4) asks for 0.1 Ω or less from the cabinet's PE bar to the frame, the box, the laser, the chiller and the scan head before mains is landed; as PR 506 draws it, the box, the laser and the chiller would fail it. Added Dec 29: the new Wiegmann box's sheet lists no ground stud, and its door (the top, with the relief, vent and window) bonds only through a hinge and a gasket; the 80/20 frame is anodized | 10 AWG bonds from the cabinet's PE stud to each, made before that check; on the Wiegmann box, a bond bolt on the shell and a braid across the hinge in its hole table before machining, unless it arrives with studs; serrated T-nuts or star washers on the frame | **differs**: the installed review accepts the lead's shield as the join. The box and frame parts: PR 508's check 2 already rules out hinges and anodized joints, so that is known; the Wiegmann box's missing stud, and the holes its hole table lacks, are **new** |
| E10 | The wire list puts ferrules on the breakers, which Eaton advises against | Bare stranded wire, to the leaflet's torque | **new** |
| E11 | F1 does not fit on rail C (2.6 mm into the heater supply, 1.8 mm into the duct); K1's and K2's lower terminals are 11.6 mm above the heater supply; the G9SE fills its bay | Check each device's height in PR 506's next pass, before the panel is drilled | **differs**: the Dec 18 review's "The cabinet's layout holds them" was a check along the rails |
| E12 | K1's and K2's 24 VDC coils (5.8 W each, WEG's catalog) are switched off by small relay contacts with no suppressor: contact wear and noise beside the controllers' wiring | Two of WEG's plug-in suppressors on the Jan 4 order | **known, open** (the installed review asks for one on every coil) |
| E16 | The OX-6 oxygen monitors' current loops are drawn with three wires: the output's minus terminal is not landed. The maker draws four conductors, and a power input that takes either polarity, so the two minus points are probably not the same. The reading may be right, offset or absent. Only the room monitor is in the first builds (the exhaust one is a later purchase), and its cable has spare cores | A fourth core for the room monitor's loop; a bench test with a milliammeter; a 5-core cable when the exhaust monitor is bought | **new** |
| E18 | Smaller points from the terminal check: no row names a thermocouple's minus leg, and the machine mixes the US color code (red is minus) with the IEC one; three relay contacts and two contactor auxiliaries carry less than their makers' minimum current; the output modules' terminal names are not the part's; the trace analyzer's current output follows its range, and nothing tells the Pi which range; F1's DC rating is on the seller's sheet only | Name both legs and colors, and warm each thermocouple by hand before the heaters are connected; lock the analyzer to one range | **new** |
| L1 to L10 | The status cable is too thick for its gland; the laser harness is undrawn; a second 0 V to PE bond at the board; one head plug's gender open; the analyzer's alarm relay is not fail-safe as shipped; a 5 V input on a 24 V strip; the USB lead's route; two DE-9 plugs that can be swapped; no I/O list rows for the board's edge | see `scan-io-cold.md` | L10 **new**; the others **known, open** (L7's silkscreen is fixed; on L3 the installed review would keep the 0 Ω link and write the second bond down, which is as good) |
| C6 | With default settings the chiller's own alarm comes 7 to 11 minutes after it stops chilling; the water passes 25 °C in 2 to 3.4 | Constant-temperature mode; alarm at 3 K over | **new** |
| C7 | The CW-6000 at the chosen seller may be a 220 V unit: its store lists the CW-5200 as two SKUs by voltage and the CW-6000 as one, with no voltage. It shows as available on Dec 29 (the earlier sold-out report is not borne out) | Order only on the seller's word for voltage, current and pump | **known, open** |
| C8 | The dump's flow switch has no input to land on; its tap-water hoses bring an unlimited supply into the box | Attend the test; braided hose; a tray | **known, open**; the flooding point is new |
| C9 | The booster draws 9 L/min through the chiller's pump; the CW-5200's smallest pump leaves the suction at Procon's limit | A compound gauge on the suction; ask which pump | **new** |
| C10 | Water chemistry is undecided, and the pump's carbon fines go to the flow switch and laser | Read both manuals before the first fill; a filter after the pump | **known, open**. The Dec 18 review's strainer "which also guards the laser" is on the suction side, ahead of the pump: **differs** |
| C11 | Small data corrections (the power relay's input is 3.3 to 48 V by its maker, not 3 to 60 V) | Correct the rows | **differs**, trivially |
| C12 | The head gets about 1 L/min of water; SCANLAB's series sheet gives 5 L/min as typical, and under 4 bar (added Dec 29). Under 1 K of warming at FT-1's power (estimate); the 4 bar is what C1's stuck relief would exceed at the head unless its needle valve is on the inlet side | Write the choice on C4's page; log TEMPOK and drift in the first hour at power; needle valve on the head's inlet side | **new** |

## 5. Compared with the earlier reviews

A helper matched every finding against the four reviews and checked each quote word for word; I then read the
passages behind the labels that matter.

- **Count.** Of 48 items (E3 in four parts and E8 in two; L5 folded into E3), 22 are new, 22 are known and still
  open, and 4 turn on an earlier conclusion that I think is wrong (E3's set point, E8, E11, C11), with S1, S2, C10
  and E3's ripple cure each holding one such point besides (E5 counts as known, open for its scan controller
  lead). None is known and fixed. The first run counted 45 items and 19 new; the
  retry run added three new ones (E3's cable length, E8's box, C12). E8's frame point, also from the retry run,
  turned out to be in PR 508's check 2 already, so it counts with the box and adds nothing.
- **Almost nothing the earlier reviews asked for has reached the design files.** PRs 500, 505, 506 and 510
  last changed on Dec 18. Apart from program changes on PR 556 and the board's silkscreen, the reviews' items
  are still open: no beat Pico, hub, coil diode, reset button or fused scan controller lead is on a list or a
  drawing.
- **Earlier conclusions I think are wrong.**
  - *The head's set point.* "Set each HDR-150-15 to about 15.3 V" (Dec 18 review). Two separate calculations
    give about 14.5 to 14.85 V at the head at its peaks from that setting. 15.9 V is inside the window: its
    middle on the change list's 2.4 m cable, and inside the 15.71 to 16.29 V that PR 506's lengths leave once the
    four capacitors are fitted (15.78 to 16.21 V with one a rail).
  - *The Pi's ground.* Round 5, round 6 and the whole-machine review each say the Pi's ground is tied to the
    control 0 V, citing wire 206. Wire `206-5` joins X2:16 to the analog board's ground and its note claims the
    tie, but X2:16 is not bridged to X2:5-8 and no other row makes it. The installed review's bench test
    ("USB under 20 mA") would have shown it: I expect about 0.5 to 0.7 A there.
  - *The coil kick.* "The input survives it" (installed review). Rounds 5 and 6 and my sums say the resistor
    is over its voltage rating at every switch-off.
  - *The cabinet's layout.* "The cabinet's layout holds them (model)" (Dec 18 review). Along the rails, yes; up
    and down, F1 does not fit and three devices have no room for their wires.
  - *The strainer.* It is on the booster's suction, so it does not guard the laser from the pump's own fines.
- **Where an earlier review was right and my cold pass was not.**
  - E1: I first wrote that no wire joins the cabinet's PE to the machine's metal. The field cables' green and
    yellow cores do (20 AWG to the gantry). The finding now says no conductor sized for the fault exists.
  - E2: my first evidence about the library's start-up routine was wrong; MCC's specification is the evidence.
  - E6: I wrote that a no-emission check of the laser needs no water. Nobody knows that; the Dec 19 questions
    ask IPG.
  - S4: my fix (a button in the box's wall) is the one the board's review had already turned down.
- **In the earlier reviews, in my topic, and not found by my cold pass.** I checked each against the files:

  | Item | Where it stands |
  |---|---|
  | A reversed plug on the scan controller's 24 V lead shorts the cabinet's 24 V through the board's ground and PE | Open: no fuse in PR 506 or PR 649. Now in E5 and on the Jan 4 lines above |
  | The laser's label reads 1/N/PE; on a 208 V two-pole circuit both of its terminals are live | PR 500 §2a has the rule (switch off at the two-pole disconnect). Reading whether both lines are fused is now in E6 |
  | A suppressor on every coil | Open. S2 covers the valves; E12 the contactors. The interface relays' coils are covered: the output modules that drive them have a free-wheeling diode (Weidmüller's sheet) |
  | The scan box's PE strap is in no wire list, and 0.5 m can't reach | Open; listed with E1's bonds |
  | The two reverse diodes for the ±15 V pair | On the Jan 4 list; not in the wire list |
  | Circuit B's margin | Summed by hand from Mean Well's efficiencies and power factors, not in a script: about 8 A through the cabinet's plug at warm-up with the head at its peaks (PR 500: 8.5 A), and about 14 A with the PC and the stage supply at their largest inputs (PR 500: 14.0 A). That fits a 15 A or a 20 A circuit with nothing else on it, as PR 500 says |
  | GFCI and earth leakage on the laser's circuit | Open; PR 500 §4 asks for the measurement on day 1 |
  | Whether water must flow whenever the laser is powered | Open with IPG; E6's third step now says so |
  | The head's bench test inside its own return window needs the two 15 V supplies | They are not bought. Mouser had 38 in stock on Dec 28 and Digi-Key 14 on Dec 29; order on Jan 4 |

## 6. Checked and found fine

Electrical (details in `electrical-cold.md`):

- PR 500's inrush data match Mean Well's sheets, and its plan (close the breakers one at a time, a D-curve if
  one trips) is right. My own margins are 3.4, 8, 19 and 4; the head supplies' breaker is the tight one.
- Circuit A's voltage (203 to 207 V at the laser; 193 V on a low service) and its breaker arithmetic hold.
- The cabinet's heat: about 140 W, 28 K over the room at warm-up with the back against the frame, 16 K held.
  Fine for every supply; the Pi 5 is the first part to watch.
- F1 carries the heaters' 16.7 A in a warm cabinet: Eaton gives a 20 A FAZ 19.2 A at 50 °C.
- Every Pi header pin in the wire list is the GPIO its row names, and all 18 signals match `ftctl`'s pin map.
  No output that opens a valve or enables heat is on a pin the Pi pulls up at boot.
- The head's POWER IN pins match SCANLAB's sheet. The HDR-150-15 gives 8.55 A at 115 VAC, enough for 6 A peaks.
- The thermocouples: the plate's, the limit's and the block's each go straight to their own instrument, and the
  two on the MCC 134 are separate probes. None is shared.
- The analog inputs: each 250 Ω shunt sits at the analog board between its channel and AGND, so S1's stray
  return current does not shift the readings. An open shunt puts at most the instruments' 24 V on an input
  rated ±30 V powered and ±20 V unpowered.
- The output modules (Weidmüller 8937920000) are optocouplers (the maker's sheet), so they do not tie the Pi's
  ground to the control 0 V.
- The thinnest field cable, the vibrator's 0.14 mm² pair into the process box, is fed from the 12 V converter,
  which limits at 2.75 to 3.75 A (Mean Well). It runs about 30 to 40 K warm at that (estimate).
- Every conductor against the most its supply can hold into a fault (`elec_conductor_protection.py`, a thermal
  model checked against the NEC's ampacity tables): the 24 V wiring stays at 65 to 80 °C and its cable cores at
  59 to 67 °C; the ±15 V wiring at 54 to 59 °C; the head's cable at about 35 °C. Only the heater bus's 18 AWG
  bond (E1), its 12 AWG lead ahead of F1 (E4), the mains wiring behind the 20 A main the Jan 4 list still buys
  (E9), and, at the top of the Pi supply's range, the LED trigger's 22 AWG wires (E5) come out over their
  ratings.
- The output modules switch on from the Pi's 3.3 V (cut-in about 2 V, Weidmüller), and the solid-state relays'
  control side is drawn the right way round and gets its 10 mA from the SOLO's 14 V pulse (Crydom).
- Every other bought device's terminals, read against its maker's drawing: the two SOLO controllers, the CN708,
  the contactors, the interface relays' contacts, all six supplies, the G9SE's supply and reset terminals, the
  trace analyzer's current output, both analog boards, the breakers and the RS-485 adapter all match the wire
  list (the table under "The terminal check" in `electrical-cold.md`).
- The door is bonded, and the door's controllers clear what is behind them by 53 mm or more.
- The cabinet's cord, plug and gland fit each other; the gland is at the top of its range.
- The loads (retry run): PR 500's 15 A main has room, since PR 500 puts the cabinet's real peak at 8.5 A (the
  supplies' nameplates sum to 17.4 A), and PR 506's 24 V row is 140 W against the supply's 240 W. Both head
  supplies are on one breaker (Q2), so a trip can't leave the head with one rail; one supply in hiccup still
  can, which is what the two reverse diodes are for.

Cooling (details in `cooling-cold.md`):

- With the relief working at 35 psi the laser gets 3.6 to 5.9 L/min at 1.7 to 2.6 bar, inside IPG's window in
  every case swept; a blocked laser line reads 2.6 to 3.5 bar. The change from 45 to 35 psi was right.
- The relief valve's size and kind, the flow switch's part and rating, the chiller's alarm contact (it opens on
  power loss, by TEYU's table), and circuit C's load (15.1 A with a 110 V CW-6000 and the booster).
- The hose: Parker's 801 Push-Lok in 3/8 in. is rated 350 psi (2.4 MPa) and water to 85 °C (Parker's catalog 4400,
  page A-38, read first-hand in a distributor's copy): ten times the working pressure and above the 17 bar worst
  case. The rating is for Parker's own Push-Lok fittings (its 82 series), which take no clamps; row A41 says
  "barbs and clamps" with no part numbers, so name the fittings on C4's page. Parker rates its clamped brass barbs
  to 150 psi, under the 17 bar worst case (C1). The smallest bend is 75 mm.
- Condensation: a 22 °C set point is far above any winter dew point in the room.
- The head: with the relief working, its branch never sees more than the relief's pressure, and losing its flow
  costs drift, not damage (C12). With the relief stuck or set wrong it sees 4 to 9 bar, over SCANLAB's 4 bar: that
  is C1, whose fix also puts the head's needle valve on its inlet side.

Scan controller connections (details in `scan-io-cold.md`):

- J2 agrees with SCANLAB's sheet on all 25 pins; the XY2-100 cable on the change list is right.
- Round 6 has the same connectors and pins as rev A at the board's edge, so PRs 506, 556 and 649 still fit it.
- A cut wire or a dead supply reads as "not OK" on each of IN1 to IN3, and a dead head faults either way.

### Plugs and their mates

Every plug pair in this topic, read from `shop/out/jan4.csv` (499a3a4), PR 506's `field-cables.csv` (2837a3a) and
the makers' sheets. "No vendor" means the row says "(vendor to choose)".

| Pair | Device side | Mating part, and where it is listed | Stands |
|---|---|---|---|
| Laser power | IEC C14 inlet (the listing's photos; confirm on the unit) | A molded cord, C13 to L6-20P or L6-15P: row "L1 (new)", priority 1, on hold | E6: order both |
| Laser MODULATION and ANALOG CONTROL | A BNC and a DA-15 (genders unread) | One line, "DA-15 male + hood, BNC cable", no vendor, held for the rear-panel photos; the board's J3 plug (Phoenix 1803594) is listed | L2, S5: no cable is named |
| Laser RS-232 | DE-9 (gender unread) | A USB to RS-232 set, no vendor | L9: if the laser's port is a plug (male), the head's ±15 V cable fits it and would put 15 V from an 8.5 A supply on a serial port. Read the gender this week; tag both cables |
| Laser INTERLOCK and RESET | M12 receptacles (coding and pins unread) | Two field-wireable M12 plugs, no vendor, held for the photos | for the safety audit |
| Head DIGITAL IN | DB-25 female (SCANLAB's sheet) | Two DB-25 male solder-cup plugs and the cable ("Belden 8105 class"): both priority 1, no vendor | Pins checked and right |
| Head POWER IN | DE-9 male (SCANLAB's sheet) | Row B0049: "gender to suit each socket", no part number | L4: it must be a socket |
| Scan controller J1 (24 V) | 2-pin 5.08 mm header | Phoenix 1757019, two, priority 1, no vendor | Fits. A reversed plug is a dead short: fuse the lead (E5) |
| Scan controller J4 (status) and J3 (laser) | 5-pin and 4-pin 3.81 mm headers | Phoenix 1803604 and 1803594, two each, no vendor | Fit. The status cable is too thick for the box's gland (L1) |
| Scan controller USB | micro-B on the Pico | A lead through a gland: on no list | L8 |
| Cabinet mains | (none) | PR 500: 12/3 SJOOW (about 11 mm) with a 5-15P (Fastenal 0701958) through an M20 gland (6 to 12 mm). The Jan 4 list and PR 506 still have 14/3 | Either fits the gland; the 12/3 is at the top of its range, and PR 500 asks to check that the plug grips it. One more row for E9's merge |
| Chiller, booster and power relay | The chiller's own cord; the motor has leads only; the relay has its own plug and four outlets | "a 3-wire cord set for the booster's motor" inside row A41, no part number | C11: two plugs need a duplex receptacle on circuit C |
| Chiller alarm port | A port on the chiller's rear, pins to find with a meter | A two-core lead: on no cable list | C4 |
| Valves | An 18 mm DIN plug on each of the three Jan 4 valves; DIN 43650-A on the argon main valve | PR 506 draws conduit and junction boxes for three of the four | S2: plugs with suppressors; redraw |
| Water: chiller, laser, head | Rp 1/2 on the chiller; the laser's fittings unread (row A41b, held); the head's push-ins 6 mm, 8 mm or 1/4 in. (measure) | 3/8 in. hose, barbs and adapters inside row A41, no part numbers; joint by joint in `cooling-joints.md` | C4, C7 |
| Pi power | USB-C | A pigtail from the 5 V supply | E7 |

Mouser's API on Dec 28 shows the three Phoenix plugs in stock (21,993, 15,137 and 6,740) at $2 to $5 each. It
does not list the 15SQ045 diode that the reverse-diode row (qty 2) names: choose a part a vendor stocks.

## 7. What I could not check

- **The laser itself:** its manual, its interface, its input fuse, its water limits and pressure drop, its
  earth leakage and inrush. No document for the 2015 EOS unit is public. C1's 3.5 bar is a sibling model's
  figure and the repo's reading of the label.
- **The hurrySCAN 25's own manual.** The supply limits are from the 10 mm head's manual; the blind reader
  could not get either, so the ripple limit and the "ground to PE" rule rest on my reading alone.
- **The MCC 128's own pull-down on GPIO 16 and its interrupt pin's idle level** (not published): E2's effect
  needs the bench test.
- **TEYU's flow-alarm delay and how much leaks past a stopped Procon:** C2's outcome needs the bench test.
- **The chiller seller's product pages** (the runner was refused twice; the store's search data was read in the
  retry run, C7), the head's wetted materials, and the dump's sheet. The flowmeter's pressure rating and SCANLAB's water data for the head were read in the retry run.
- **The laser's water ports and the head's push-ins** (thread and size, or push-in): neither is in the files,
  and rows A41b and A41 wait on them (`cooling-joints.md`, section 5).
- **Facilities' answer on circuit A**, and whether IPG or the sellers have answered since Dec 19: nothing is
  recorded in the files.
- **The safety chain's wiring** (the G9SE, the door and lid switches, the laser's interlock): left to the
  safety audit.
- **The UPS** (PR 500 `install/ups.md`): marked `later`; FT-1 runs without it.
- **What a reversed D1D20 really does** (E14) and **how long the 24 V supply waits between retries**: neither
  maker says.
- **From the terminal check:** what the OX-6's alarm contact does with the monitor unpowered, and whether its
  output minus is common with a power terminal (E15, E16: two bench tests); which of A1 and A2 is plus on the
  Phoenix relays (their site refused the runner; a wrong guess shows at the first I/O test and harms nothing);
  Eaton's own DC rating for the "-NA-L" breaker; the trace analyzer's largest loop resistance.
- Nothing here was measured on hardware. Every "calculated" figure is a model with stated inputs.

## 8. For the other audits

- **Safety.** The Jan 4 list's station box, door switches and station cable are older than PR 506's (E9). The
  block heater's zone has no hardware limit of its own: the CN708 reads the plate's thermocouple only (PR 510
  `control/io-list.csv` T-05, T-06). COOLING_FAULT has no hardware action and is raised only while armed (C5).
  A lead I could not open (retry run): a search summary of IPG's pre-installation guide for a YLR-2000 says a
  customer's chiller must have a flow monitor wired to the laser's interlock, and calls it mandatory. If this
  laser's papers say the same, a software-only trip would not meet it. If the EOS laser has no "emission on" output, the emission lamps have no source (S5). A shorted SSR on the
  block's zone is stopped only by software, by the E-stop or by the plate's limit. The block's SOLO has alarm
  relays that PR 506 leaves unwired (AutomationDirect's quick-start guide, read through a search summary); one
  of them could give that zone its own hardware stop. I did not design it. From the earlier
  reviews, not checked by me: 0 V on the laser's analog line may be 10 % power, and the hardware
  emission-enable input is not wired.
- **Shop programs and the process box (added Dec 29).** The Wiegmann SSN4161208 has screw clamps, welded seams and
  external feet by its maker's sheet, which gives no gauge or ground stud. Every process-box hole table I met is
  drawn for the Saginaw door: PR 506's `drawings/door-top.dxf` (the relief and the purge vent, "the Saginaw door,
  0.075 in. 304", origin at its front-left corner, the latch side), and the back wall's glands for the heater, the
  vibrator and the box-air probe (`field-cables.csv`). Re-check each against the box that arrives before any of
  them is cut.
- **Powder safety and the process box.** Until each heater has its fuse, the heater leads inside the box are
  behind a 20 A breaker and a 36 A source (E4). The dump's tap-water hoses run into the box (C8). The well
  block's eight heater leads are spliced inside the box, about 215 mm from the cartridges, under polyolefin
  heat-shrink (rows B0146, B0205; `cad/vendor/motion-powder/FIDELITY.md`). The wire on both sides of each
  splice is a 200 °C type; polyolefin sleeving is usually a 125 or 135 °C material (the row gives no rating).
  By my estimate the copper is within about 10 K of the air around it at that distance, so it turns on the
  air's temperature beside the block: measure it in the first heat, or use PTFE sleeves. A sleeve that
  softens there bares a splice next to earthed metal, which is E1's fault.
- **Gas and oxygen.** The room monitor's alarm contact and its power-loss test (E15) and the monitors' current
  loops (E16) are in this report because they are wiring; the chain they belong to is yours. The trace
  analyzer's current output follows whichever of its ranges is active, and nothing tells the Pi which: lock it
  to one range (E18). The OX-6's maker asks for a Class 2 supply, and the cabinet's 24 V is not one (E16).
  The trace analyzer is a used unit with a 30-day return: power it on its own AC cord and
  check its cell this week, after E13's look inside. Its alarm relay is not fail-safe as shipped, and its
  instrument-fault relay is not wired (L6). The three valves on the Jan 4 list take DIN plugs where PR 506 draws conduit (S2).
- **Firmware.** E2's pin moves need `pinode.py` and its tests. The fault text and `now_set()` describe the old
  cooling loop. The Pi's boot settings are in no file (E7). The head's STATUS is sampled 100 ns after the
  clock's edge, and the round trip sums to 126 to 290 ns from data sheets (suspected; see `scan-io-cold.md`).
- **Procedures.** `06f-lockout-tagout.md` powers the chiller before the cabinet, the order that may lock the
  booster out (C2). `06a-operating-sop.md` says a chiller leak stops the laser on its flow switch; on a pumped
  loop a leak after the switch does not, until the tank is empty (about 80 s).
- **Orders and schedule.** Of the Jan 4 list's 414 rows, 42 have no vendor yet and 37 no part number. Five of
  the 42 are priority 1 (a working day of slack or less), four of them in this topic: the scan controller's 24 V
  plug, the two reverse diodes for the ±15 V supplies, and the XY2-100 cable with its DB-25 plugs. The break plan
  wires the cabinet on Jan 5; the Jan 4 list's own notes put the
  cabinet's parts in hand about Jan 7 and the Pi about Jan 12 to 13. `io-list.csv` T-01 names one cartridge
  heater and `parts.csv` H1 buys another: check the lead gauge of the one bought before choosing the fuses.
  The cooling fittings (row A41) have no part numbers; joint by joint they are about two dozen parts and as many
  clamps (`cooling-joints.md`). The two temperature controllers were three in stock on
  Dec 19 and can't be backordered; the row's fallback is an AC model, which would put mains on the cabinet's
  door (E9). The list buys one thermocouple for the plate where the wiring needs two (E9).

## 9. Files in this folder

| File | What it is |
|---|---|
| `electrical-cold.md` | E1 to E18 in full, with the blind reader's check and the terminal check |
| `actions.csv` | section 3 as a table: when, who, what, which finding, a cost estimate |
| `cooling-cold.md` | C1 to C12 in full, with my second look at C1 to C5 |
| `cooling-joints.md` | loop R joint by joint: each port, what mates, what each part is rated for, what the Jan 4 list is missing (retry run) |
| `scan-io-cold.md` | S1 to S5 and L1 to L10 in full, with my second look at S1 to S5 |
| `checks/elec_wirelist_check.py` | the wire list against the Pi's header, the HATs' pins and each source's current |
| `checks/elec_heater_fault.py` | the heater fault: wire temperature against time, two ways |
| `checks/elec_head_supply.py` | the head's voltage window, the cable's drop and the ripple |
| `checks/elec_head_filter_sim.py` | one 15 V rail stepped in time on 6 A pulses, with and without a filter, and at each cable length with none, one or two capacitors a rail at the head (needs numpy) |
| `checks/elec_head_statespace_recheck.py` | the same rail as a state space solved with RK4 and tuned on its own, in plain Python; also the head-end capacitor's current and the window with two capacitors a rail (retry run) |
| `checks/elec_laser_circuit.py` | circuit A's voltage, the cord's protection, inrush margins, the cabinet's heat |
| `checks/elec_node_pieces.py` | the wire list's nodes and the Pi's signals against `ftctl` |
| `checks/elec_orders_vs_design.py` | the "now" parts of PR 500 and PR 506 against the Jan 4 list |
| `checks/elec_cabinet_layout.py` | room above and below each device on the back panel |
| `checks/elec_conductor_protection.py` | every wire and cable core against the most its supply holds into a fault |
| `checks/scanio_pinmap.py`, `scanio_ground_graph.py`, `scanio_coil_kick.py` | the head's connector, the 0 V graph, the coil's kick |
| `checks/cooling_hydraulics.py`, `cooling_thermal_circuit.py`, `cooling_second_look.py` | the loop's pressures and flows; warm-up times and circuit C; the hand checks of C1 |
| `checks/out/` | each script's saved output |

The scripts that read design files take the paths as arguments (CSV and JSON tables, and round 6's netlist);
the others hold their inputs, with each source named beside the number. Each one's header says how to run it.
At the end of the retry run (Dec 29, about 02:45 UTC) all sixteen were run again on fresh copies of their inputs
(`git archive` of 499a3a4, 7fdcf98, 2837a3a and round 6's netlist at 43c39a4), and each reproduced its saved
output, except that `scanio_pinmap.json` records the path its netlist was read from (now the path in the repo,
at 43c39a4), and `elec_node_pieces.py` printed the same pieces in another order; it now sorts them.

**Where the pass was not fully cold.** The design files themselves cite the Dec 19 review in places (the change
lists' notes, the header of `cooling/series.md`), and the helpers read those files. The scan controller pass
met three pointers to earlier reviews, listed in its file. One of my own text searches showed a single table
row of the Dec 18 review before the comparison began. None of these supplied a finding.
