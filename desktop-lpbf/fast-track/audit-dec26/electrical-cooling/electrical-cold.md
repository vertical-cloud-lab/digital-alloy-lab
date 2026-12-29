# Electrical, cold pass (audit 6 of 8, Dec 26 round)

Written 2026-12-28 before opening the earlier reviews (the rubber duck of Dec 18, the assumptions audit, the
ablation study, the scan controller's system review). Each item says where it is, what goes wrong, how I know, the
smallest fix, who acts and by when. Ratings follow the task: must-fix (could hurt someone, damage the laser or head,
or the machine can't work), should-fix (a week or about $500), later.

Branches read: PR 294 `499a3a4`, PR 500 `7fdcf98`, PR 506 `2837a3a`, PR 510 `bda5bdc`, PR 556 `6b4855a`,
PR 653 `43c39a4`, and later PR 508 `c7437d4` (the commissioning marks). Every listed head matched the commit in
the task (the task named none for PR 653).

Checks are in [`checks/`](checks/), each run on the PR's own tables with nothing imported from the repo:
`elec_wirelist_check.py`, `elec_heater_fault.py`, `elec_head_supply.py`, `elec_laser_circuit.py`,
`elec_node_pieces.py`, `elec_orders_vs_design.py`, `elec_cabinet_layout.py`, `elec_head_filter_sim.py`,
`elec_conductor_protection.py`, and, from the retry run, `elec_head_statespace_recheck.py`. Makers' sheets read for this pass are listed at the end.
E12 to E18 and several lines under "Checked and found right" were added after the comparison with the earlier
reviews; the retry run's additions (Dec 29) say so where they are.

**Dates.** "Before the cabinet is wired" is Jan 5 to 7 in `shop/break-plan.md`. The Jan 4 list's own notes put the
cabinet's parts in hand about Jan 7 and the wiring step's late date at Jan 19, so the wire list's changes have a
little longer than the break plan suggests; the order's changes do not.

E9, E10 and E11, and the paragraphs marked "blind check", were added later the same evening, still before I opened the
earlier reviews. The blind check is a second reader who was given six questions and the design files, not my
findings; its report is summarized at the end.

## Findings

### E1. A heater earth fault runs through two 18 AWG wires that F1 can't protect (should-fix in the cold pass; must-fix in the final report)

- **Where:** PR 506 `wiring/out/wire-list.csv` (2837a3a), wires `201-2` (X2:8 to X1:9, the 0 V to PE bond) and
  `406-3` (G5 −V to X2:7, "the bond keeps the heater bus from floating"), both 18 AWG.
- **What goes wrong:** a cartridge heater whose element touches its sheath puts the heater bus on the block, the box
  and the box's earth wire (safety kit row S17 earths the box). The current comes back through the cabinet's PE,
  then `201-2`, the X2 bridge and `406-3` to the heater supply's −V. The HRP-600-24 holds 28.4 to 36.5 A into a fault
  for as long as it lasts (Mean Well: constant current, no shutdown). F1 is 20 A: at 1.4 to 1.8 times its rating it
  may take minutes to an hour, and below 22.6 A it need never open. The two 18 AWG wires pass 160 °C in 30 to 60 s,
  and in the duct the copper melts in 3 to 8 min; at 22.6 A they still pass 160 °C in under 2.5 min. They lie in the duct with
  the mains and control wiring, and one of them is the control circuit's only earth bond.
- **How I know:** measured on the wire list (`elec_wirelist_check.py`: the loop's wires and sizes); calculated two
  ways (`elec_heater_fault.py`): a thermal transient with temperature-dependent copper resistance, and the adiabatic
  k²S² rule of IEC 60364-5-54, which gives 160 °C after 7 to 18 s. The supply's limit is from Mean Well's sheet.
- **Smallest fix (no cost):** bond G5 −V straight to the PE terminal beside it (X1:12) in 10 AWG and drop `406-3`;
  make `201-2` 14 AWG (the size of G1's own leads; README §1.2 already cuts it from 14 AWG stock for its color). In
  the same model 10 AWG stays under 105 °C at 36.5 A for an hour.
- **Two more things on the same path** (measured on the wire list):
  - No earth conductor sized for this fault joins the cabinet's PE to the frame or the box (`PE-1` to `PE-6` stay
    inside the cabinet). What is drawn (`wiring/out/core-maps.csv`) is the green/yellow core of each field cable:
    20 AWG to the gantry's frame in the 18-core trunk ("the gantry is bonded anyway; this is a second path"),
    16 AWG to the valve bodies and the gas panel's plate, and the instruments' own. None goes to the box. The fault
    current divides between those cores and the static-grounding wires (S17) with the building's earth. If the
    20 AWG core takes most of it, it passes 160 °C in 10 to 40 s (calculated, `elec_heater_fault.py`), inside the
    jacket that carries both of the G9SE's input channels. Add a 10 AWG green/yellow bond from the panel's PE stud
    to the frame and to the box.
  - If `201-2` burns open, the only paths left from PE to the control 0 V are USB grounds: the PC to the scan
    controller, and the Pi to the USB-RS485 adapter (see S1 in [`scan-io-cold.md`](scan-io-cold.md)).
- **A third way, added later** (`elec_conductor_protection.py`): a different thermal model, with the cooling worked
  out for each wire diameter and checked against four rows of the NEC's ampacity tables (it gives 81 to 94 °C
  where the tables say 90 °C). It puts the 18 AWG wire at 180 to 280 °C alone in still air and 300 to 470 °C bundled
  in the duct, at the supply's 28.4 to 36.5 A. The trunk's 20 AWG earth core, inside its jacket with the other
  cores cold, settles at 200 to 435 °C if it takes all of the fault current, 96 to 157 °C at 70 % and 46 to 61 °C
  at 40 %. So the "10 to 40 s" above is for a wire alone in air; inside the jacket it takes longer, and the end
  state is the same unless the core carries less than about half.
- **Who and when:** whoever regenerates the wire list (PR 506), before the cabinet is wired (Jan 5–7).
- **Blind check:** agrees. It traced the same loop, got 28.35 to 36.45 A from Mean Well's sheet, and with its own
  thermal model put the 18 AWG wires past 105 °C in 13 to 25 s and past 160 °C in 29 to 86 s, alone in free air.
  From Eaton's catalog it read the FAZ-B20's trip points: at the supply's lower limit the breaker is "not
  guaranteed to trip at all" in a 25 °C cabinet. It also found the 20 AWG earth core above, which I had missed.

### E2. Two Pi inputs sit on the analog HAT's reset and interrupt pins (should-fix)

- **Where:** PR 506 wire list, `623-1` (X5:36, GPIO 16, LASER_EMISSION) and `625-1` (X5:38, GPIO 20, LIMIT_OK), with
  their 10 kΩ pull-ups `PU-3` and `PU-5`; the same pins in `control/io-list.csv` rows L-12 and T-08 and the pin map in
  `control/README.md` §4 on PR 506, PR 510 and PR 556. Row P-01 says "MCC HATs use GPIO 8-11, 12, 13, 26: the pin
  map avoids them".
- **What goes wrong:** MCC's electrical specification reserves GPIO 16 and 20 for the MCC 128 ("Reset, IRQ"); the
  MCC 134's list stops at 8-11, 12, 13 and 26, which is the list the design quotes. The HAT's microcontroller is
  reset when GPIO 16 goes high (the library's own reset routine pulses it high for 1 ms), and the HAT drives
  GPIO 20.
  - *GPIO 16.* The wire list hangs a 10 kΩ pull-up to 3.3 V on it (`PU-3`). With the laser not emitting, which is
    the state all through the purge, the line sits high or half-way, depending on the HAT's own pull-down, which
    MCC doesn't publish. If the HAT reads that as high, it is held in reset and none of the three oxygen
    instruments can be read until the laser emits.
  - *GPIO 20.* The HAT's output and the LIMIT_OK opto drive the same line. If the HAT holds it high, LIMIT_OK
    reads "not OK" with the limit healthy, which blocks heating. If it holds it low, LIMIT_OK reads "OK" with K2
    dropped: K2 still cuts the heaters in hardware, but the supervisor's view is wrong.

  The reservation is the maker's; what exactly happens is suspected, not shown, because it depends on the HAT's
  circuit. In normal use the library leaves both pins alone: it drives them only in
  `mcc128_enter_bootloader()`, for a firmware update.
- **How I know:** MCC's electrical specification for the MCC 128 (Rev 1.0, Table 8: "GPIO 16, 20 (Reset, IRQ)")
  and for the MCC 134 (Table 5, no such line), both read first-hand; the daqhats library's source (`lib/mcc128.c`:
  `RESET_GPIO 16`, `IRQ_GPIO 20`); the wire list's pins checked against the 40-pin header map in
  `elec_wirelist_check.py`, which finds no other clash and one free pin (GPIO 6).
- **The same pins are in the code.** `ftctl/hw/pinode.py` on PR 510 (bda5bdc) and PR 556 (6b4855a) has
  `"LASER_EMISSION": 16` and `"LIMIT_OK": 20` in `IN_PINS`. Its comment cites "MCC electrical specs" for GPIO 8-11,
  12, 13 and 26: that is the MCC 134's list.
- **Smallest fix (no cost):** every GPIO is spoken for, so two signals have to give way. Either
  - move LASER_EMISSION and LIMIT_OK to GPIO 5 and 6. The wire list leaves GPIO 6 free; `ftctl` keeps it for
    BLOWER (the loop option's ninth output) and GPIO 5 for SIGN_LIT (the lit door sign, an option). Neither
    option is fitted on FT-1 now; or
  - read them on two spare MCC 128 channels through a 33 kΩ / 10 kΩ divider, the way `pinode.py` already reads the
    loop option's two switches (`DI_CHANNELS`). Channels 6 and 7 are free on PR 506 and PR 556, but PR 517
    (4395741) gives them to later instruments, so this route needs that thread's agreement.

  Change the wire list, `io-list.csv`, `pinode.py` and its tests together.
- **Who and when:** PR 506's and PR 556's owners, before the opto board is built and the cabinet wired (Jan 5–7).
- **Blind check:** agrees: same two pins, from the same table of MCC's specification and the same lines of the
  library, found without my notes. It also could not find the HAT's own pull-down or the IRQ pin's idle level, so
  the effect stays "suspected". A five-minute bench test settles it before the opto board is built: with the
  MCC 128 on a Pi, pull GPIO 16 to 3.3 V through 10 kΩ and see whether the board still answers.
- **Read again in the retry run (Dec 29):** in the library, `mcc128_enter_bootloader` sets GPIO 16 low and resets
  the board's micro with 1 ms pulses high, waiting for GPIO 20 to go low; nothing else in the library touches
  either pin. So the reset is active high, which is why a line held high is the risk, and the IRQ is an output of
  the HAT, so LIMIT_OK on GPIO 20 meets a driven line. MCC's MCC 134 sheet lists no reset or IRQ pins, so the
  thermocouple board is not affected; only the analog board, which reads the oxygen instruments, is.
- **Also on these pins (later):** GPIO 2 and 3 carry the Pi's fixed 1.8 kΩ pull-ups, so those two optos must sink
  1.4 to 1.8 mA where the LTV-847's guaranteed 2.4 mA is at 5 V across it, not saturated. If WATER_OK or LID_CLOSED
  reads "not OK" with the input on, halve that channel's 4.7 kΩ input resistor. The error is in the safe direction.

### E3. The head's ±15 V: the set point leaves the head under 15 V at peak current, its ground floats, and the ripple is 8 to 12 times SCANLAB's limit (should-fix for the first two, later for the third)

- **Where:** `cad/out/electrical.md` on PR 294 ("set the HDR-150-15s up by that much", 0.31 V); PR 506 wire list
  node 901 (X2:11, the midpoint of G2 and G3); `shop/jan4-changes/power.csv` row L6 (the two HDR-150-15 to order).
- **What goes wrong:**
  1. *Set point.* SCANLAB asks for ±(15 + 1.5) V: 15.0 to 16.5 V at the head. Set to 15.31 V, with the supply's
     ±1 %, 0.32 V in the cable at 6 A and the supply's own dip on a load step (Mean Well measured 450 to 560 mVp-p
     for a 4.75 A step), the head sees about 14.5 V at the worst moment. 15.9 V keeps it between 15.1 and 16.4 V.
     There is 1.5 V of window and about 1.3 V of spread, so the setting has to be made with a meter, not by eye.
  2. *Ground.* SCANLAB: "the power supply's GND connector should be connected to the mains protective earth".
     The HDR supplies are Class II with no earth terminal, and the wire list bonds the midpoint to nothing, so the
     head's ground sits wherever the supplies' leakage and the data lines leave it.
  3. *Ripple.* SCANLAB: residual ripple "should not exceed 10 mV" peak to peak; higher "may work for less demanding
     applications". The HDR-150-15 is 120 mVp-p at most and 84 mVp-p measured by its maker. The switching part
     drops under 10 mV at the head if the head has a few hundred µF inside (unknown); the line-frequency part and
     the load-step dips don't. This is position noise, not a risk to the head.
- **How I know:** makers' sheets on both sides (SCANLAB's hurrySCAN 10 manual, Rev. 2.6 e, §4.5; its 20/25/30
  pin-out sheet; Mean Well's spec sheet and its test report for the HDR-150-15); calculated in
  `elec_head_supply.py`; the missing bond measured on the wire list. The 25 mm head's own manual was not found: the
  10 mV figure is from the 10 mm head's manual and is assumed to carry over.
- **Smallest fix:** buy the two HDR-150-15 as planned. Set each to 15.90 V at its terminals with a meter, with the
  head's plug off (added later: the trimmer's range is 13.5 to 18 V, 1.5 V over the head's limit, and the
  supply's own over-voltage cut is at 18.8 to 22.5 V, so nothing but the setting protects the head). Add one
  14 AWG wire from X2:12 to X1 PE. Fit four low-ESR capacitors at the head's end of the cable (added in the retry
  run: on PR 506's lengths the set point alone no longer holds the window; see below). At stage S1, scope each rail
  at the head's plug while it scans the hardest jump pattern:
  the minimum must stay at or above 15.0 V and PWROK at 1. Only if the first marks show dither, fit two linear 15 V
  supplies (about $400, a week). The whole-machine review of the scan controller rated the ripple should-fix and
  asked for an LC filter a rail, measured at the head's plug before it is plugged in. I keep it at "later",
  because the ripple costs position noise and not the head.
- **A filter can do more harm than the ripple (simulated, after the comparison).** The head's window is 1.5 V wide
  and its current comes in 6 A pulses, and a filter rings on each pulse. `elec_head_filter_sim.py` steps one rail
  in time, with the supply tuned to Mean Well's measured response (250 mV on a 4.75 A step). Voltage at the head,
  from a 15.90 V set point with the supply's ±1 %:

  | Between the supply and the head | Lowest to highest at the head | In SCANLAB's 15.0 to 16.5 V? |
  |---|---|---|
  | as drawn (cable only) | 15.12 to 16.33 V | yes |
  | 4.7 µH and 4,700 µF at the cabinet | 15.11 to 16.26 V | yes |
  | 22 µH and 2,200 µF at the cabinet | 14.89 to 16.53 V | no, both ends |
  | 100 µH and 1,000 µF at the cabinet (the size of a catalog DC filter) | 13.74 to 18.22 V | no, by 1.3 and 1.7 V |
  | no inductor, 2,200 µF at the head's end of the cable | 15.23 to 16.22 V | yes |
  | no inductor, 4,700 µF at the head's end of the cable | 15.29 to 16.14 V | yes |

  So the hedge is not "an LC filter": it is a low-ESR capacitor of 2,200 to 4,700 µF (25 V or more) from each
  rail to GND at the head's end of the cable, where the cable's own 53 mΩ and 1.7 µH do the filtering and damp it.
  That takes the supply's switching ripple to about 2 to 5 mVp-p at the head (the same cable and capacitor in the
  frequency domain, taking the switching frequency as 65 kHz or more; Mean Well does not publish it. At 65 kHz, two
  2,200 µF a rail at 15 mΩ give 1.8 to 2.6 mVp-p and one at 30 mΩ 3.6 to 5.2: the "fix:" cases in
  `checks/out/elec_head_supply.json`, added in the retry run) and narrows
  the swing on a pulse. Four capacitors on the Jan 4 order cost about
  $10. The first run's advice was to fit them only if the scope showed more than 10 mVp-p at the head's plug
  with the head connected, since the head's own input capacitors may already do this (470 µF inside it gives 6
  to 9 mV in the same model). On PR 506's lengths they are part of the fix (below), and the scope check then
  confirms both the window and the ripple. The same run
  is a second, separate confirmation of the set point: from 15.31 V the head's lowest is 14.54 V; from 16.1 V
  its highest is 16.53 V.
- **With the lengths PR 506 draws, the set point alone no longer holds the window (added in the retry run, Dec 29).**
  Everything above uses the change list's 2.4 m of cable and nothing else. PR 506 (2837a3a) routes the cable at
  2.53 m and cuts it at 3.0 m (`field-cables.csv`, row `pm15`), and its wire list adds 14 AWG panel wires from each
  supply to the terminal strip X2: `900-1` (G2 +V to X2:9) is 1.14 m and `901-1` (G2 −V to X2:11) 1.12 m. The cable
  is the one the Jan 4 list buys (row B0044, A3092012-1, 12 × 20 AWG, three cores a rail). Both of my checks,
  with each length:

  | Conductors, +15 V rail, out and back | Loop | Static sum: set points that keep 15.0 to 16.5 V | Time-domain model, nothing at the head | Time-domain model, 2,200 µF at the head's end | Time-domain model, two 2,200 µF a rail (the fix as ordered) |
  |---|---|---|---|---|---|
  | the change list: 2.4 m of cable | 53 mΩ | 15.83 to 15.99 V | 15.78 to 16.07 V | 15.67 to 16.17 V | 15.62 to 16.24 V |
  | PR 506 as routed: 2.53 m and 2.26 m of panel wire | 75 mΩ | 15.96 to 15.99 V | none (15.90 V gives 14.86 to 16.44 V) | 15.78 to 16.21 V | 15.71 to 16.29 V |
  | PR 506's 3.0 m cut used whole, and the panel wire | 85 mΩ | none | none (14.76 to 16.47 V) | 15.83 to 16.23 V | 15.75 to 16.30 V |

  The last column was added in the retry run, after the fix became two capacitors a rail (a third case in both
  scripts). Contacts and terminal screws are not counted; they add a few mΩ more. (L5 in the scan controller pass had
  already used these lengths, in a static sum without the supply's dip.) The independent re-check
  `elec_head_statespace_recheck.py` (a state-space model with Runge-Kutta steps and its own tuning loop, written in
  the retry run) gives the same windows within 0.01 V. It also shows the other side: with nothing at the head, the
  cable's inductance kicks the head's voltage up by 0.38 V when a 6 A pulse ends on a 50 µs edge (0.41 V on the
  3.0 m cut), and a faster edge kicks harder; 2,200 µF at the head's end cuts that to 0.13 V. That is the side
  that protects the head. The static sum (`elec_head_supply.py`)
  takes the supply's dip on a 6 A step as 0.35 V, scaled from Mean Well's worst figure; the time-domain model
  (`elec_head_filter_sim.py`) tunes the supply to the middle of Mean Well's figures, and adds the cable's
  inductance. So two separate models agree that with PR 506's lengths the window for the set point is 30 mV wide
  or shut, and that a capacitor at the head's end opens it to about 0.4 V (two a rail, as ordered: about 0.6 V). The blind reader's wider window (15.8
  to 16.2 V on its own 97 mΩ loop, contacts included) leaves out the supply's own dip on a load step; with Mean
  Well's dip added (0.25 to 0.35 V), its resistances give 15.99 to 16.09 V at best and nothing at worst, the same
  answer by a third set of inputs. Everything here rests on that dip being real at the head's terminals, which is
  what the scope check at stage S1 measures. How much the head's own input
  capacitors already do is unknown (470 µF inside the head takes back only about 25 mV of the dip in the same
  model, on the 2.4 m cable). The low side is position error on the hardest jumps, not harm to the head; the high side, 16.5 V, is
  the one that protects it, which is why the fix is not "set it higher". So: **the four capacitors move from a
  hedge to part of E3's fix** (about 4,400 µF a rail in all, two of about 2,200 µF; anything from 2,200 to about
  5,400 µF a rail works; 25 V or more, low ESR, from each rail to GND at
  the head's end of the cable, in a small box or on the gantry beside the head; about $10 on the Jan 4 order). Fit
  them two a rail, in parallel: four of about 2,200 µF. In the model's hardest case, a 1 kHz burst of 6 A pulses
  at half duty, one capacitor a rail would carry 2.0 to 2.3 A rms and 4.5 to 4.9 A at its peak; with two a rail
  the pair carries 2.2 to 2.4 A rms and each one 1.1 to 1.2 A rms (the last sections of
  `elec_head_statespace_recheck.py`). A part that fits, read on its maker's sheet in the retry run: Nichicon's
  UHE1E222MHD (2,200 µF, 25 V, 12.5 × 35.5 mm, 105 °C) is rated 2,880 mA rms at 105 °C and 100 kHz, with a
  frequency coefficient of 1.00 at 1 kHz and 0.80 at 120 Hz, and has at most 0.020 Ω at 100 kHz and 20 °C (0.065 Ω
  at −10 °C), so the model's 30 mΩ is on the safe side in a warm room (Nichicon CAT.8100K, read in a copy CERN
  hosts). Each one runs at about 40 % of its rating. Mouser showed 2,720 in stock on Dec 29, under $2 each.
  **Mind the polarity on the −15 V rail:** there the capacitor's plus lead goes to GND and its minus lead to
  −15 V. An electrolytic fitted the other way round fails at the first power-up, and can vent, beside the head.
  Mark the box, and check each capacitor's polarity with a meter before the head is plugged in. Fit the two
  reverse diodes with them: if one supply is off or in hiccup while the other runs, its diode holds that rail
  within about 0.5 V of GND the wrong way, which an electrolytic survives; without it the head's load between the
  rails could pull the dead rail further the wrong way and reverse its capacitors (*inferred*; the head's input
  circuit is not published). *Start-up:* in
  Mean Well's own test report the HDR-150-15 rises in 10.7 ms at 115 VAC at full load (taken here as the 8.55 A it
  gives at 115 VAC). Charging 4,400 µF to 15.9 V in the same time takes about 6.5 A, plus the head's 0.5 A at
  rest: 7.0 A, less than the load it was tested starting into. Up to about 5,400 µF a rail stays under 8.55 A.
  Two 4,700 µF parts a rail (9,400 µF, about 14 A) would not, and might start the supply in its current limit or
  its hiccup, which is why the order is for four of about 2,200 µF. (Mean Well's rise time runs from 10 to 90 %
  of the output, so these currents are on the high side.) PR 506's
  next pass should shorten `900-1`, `901-1`, `901-2` and `902-1` if the panel allows (each 0.5 m saved is about
  4 mΩ). PR 506's row `pm15` also still names "3 × 1.5 mm² + shield", has no core map, and a 1.5 mm² core does
  not fit a D-sub's solder cup (the change list's own reason for its change); the regenerated list should name the
  Jan 4 cable and its nine cores by pin. The scope check at stage S1 stays the test that settles it.
- **Stock:** Mouser's API showed 38 HDR-150-15 in stock on Dec 28 and a factory lead of 132 days, and the same 38
  again on Dec 29 at about 02:00 UTC (retry run; Digi-Key's API refused its token, but its web page showed 14 in
  stock as 1866-5577-ND at about 02:51 UTC, with a 17-week standard lead time: a second source for two).
  `budget-35k/bought.csv` still has the Dec 18 order as "pending" with no order e-mail, which matches Sterling's
  word that the two supplies are not bought. Order from stock on Jan 4; a backorder would end stage S1. (The heater
  supply, the HRP-600-24, is bought: the same file's row H2b, ordered Dec 18 and shipped Dec 21.)
- **Who and when:** the supplies and the four capacitors on the Jan 4 order; the set point and bond at cabinet
  wiring; the scope check at stage S1.
- **Blind check:** agrees on the set point and the floating midpoint. With its own resistances (76.9 mΩ a loop,
  plus 10 mΩ a leg for contacts) the head sees 14.4 to 14.5 V from 15.00 V and 14.7 to 14.85 V from 15.31 V at
  6 A; it puts the window for the set point at 15.8 to 16.2 V. It could not get a SCANLAB manual, so the ripple
  limit and the "GND to PE" rule rest on my reading alone (the hurrySCAN 10 manual, fetched twice).

### E4. PR 500 and PR 506 draw two different heater buses, and the wire list is the older one (should-fix)

- **Where:** PR 500 `install/power.md` §1 (7fdcf98): F1 a 20 A breaker, 10 AWG from the supply to F1, each zone
  through its own pole of K1 and K2. PR 506 wire list (2837a3a): `400-1` is 12 AWG, both zones go through pole 1 of
  K1 and K2 (`401-1`, `402-1`, twin ferrule at K2:2), and its README calls F1 "the heater fuse".
- **What goes wrong:** the cabinet gets wired from the list. One contactor pole then carries 16.7 A and breaks it
  at every E-stop, and the 12 AWG lead ahead of F1 carries the supply's 36.5 A limit until F1 opens (172 °C after
  an hour in the same model as E1; 119 °C bundled in the kinder second model: over the wire's rating in both). The pole's rating: PR 500 gives 18 A in DC-1, which I first repeated. WEG's
  catalog (page 36) gives the CWB12 20 A a pole in DC-1 at 24 V; 18 A is its DC-3 figure. So one pole for both
  zones is at 84 % of its rating, not 93 %, and a pole a zone at 42 %.
- **The heater legs stay open in both.** PR 500 says "the heater legs need a look" and passes it to the wiring run;
  the wire list bridges X3:1–4 and 9–12 with no protection a leg. Each leg is one cartridge at 2.1 A on 18 AWG
  extensions and the cartridge's own thin leads, behind 20 A and a 36.5 A source, inside the powder box.
- **Smallest fix:** regenerate the wire list from PR 500's bus; put a 5 A fuse terminal on each heater pair in place
  of X3:1–4 and 9–12 (eight positions; rail C has 14.2 mm free, so check the width), or eight in-line fuses at the
  box.
  Phoenix UT 4-HESI (5X20), part 3046032, is one that fits: 6.2 mm pitch against the DN-T12-A's 6 mm, so eight
  add about 2 mm to rail C; 6.3 A, up to 6 mm² wire; 6,394 in stock at Mouser on Dec 28 at about $7 each (Mouser's
  API; width and rating from distributors' listings, Phoenix's own page refused the runner). A leg fuse also ends
  E1's fault in well under a second for any fault beyond it, because a 5 A fuse sees 28 to 36 A. Buy ceramic
  5 x 20 mm fuses (1,500 A breaking capacity) rated for DC: a glass 5 A fuse is only made to break 50 A (IEC
  60127-2: 35 A or ten times its rating), and the heater supply's output capacitors give more than its 36 A
  limit for the first instant of a short (my estimate; Mean Well gives no figure).
- **Who and when:** PR 506's owner with PR 500's, before wiring (Jan 5–7); the fuse terminals on the Jan 4 order.
- **F1 also has no place that fits:** see E11. The heater supply has three −V and three +V screws (Mean Well's
  sheet), so E1's bond and the two zone returns each get their own.
- **Blind check:** agrees, and lists five differences: F1 as a fuse with no part against a booked breaker; 12 against
  10 AWG ahead of F1; one contactor pole against one a zone; no leg protection in either; and the 18 AWG bond that
  only PR 506 has. Its words: a builder "would wire PR 506's list around PR 500's breaker: the less protective
  choice on every point". It adds that in a lead-to-lead short the zone's SSR (20 A) carries 28 to 36 A for as long
  as F1 takes.

### E5. The 24 V and 5 V distribution has no branch protection (later)

- **Where:** PR 506 wire list, nodes 200 and 205: 101 conductors of 18 AWG or smaller leave X2 on an SDR-240-24 that
  holds 11 A continuously and 15 A for 3 s at a time, and the field cables carry it on 20 AWG cores.
- **What goes wrong:** one shorted field cable or valve coil takes the whole 24 V bus down, the G9SE with it (which
  is the safe direction), and the fault has to be found with the bus dead.
- **It is not a fire risk on the 24 V side** (added later; `elec_conductor_protection.py`, every wire and cable
  core against what its supply can hold). Mean Well's sheet: the supply "works within 110 ~ 150% rated output
  power for more than 3 seconds and then shut down", and limits and shuts down within 2 s above that. At the 11 A
  it can hold for good, an 18 AWG wire runs at 65 °C alone and 80 °C bundled in the duct, and the cable cores at
  59 to 67 °C (the 20 AWG cores 59 to 64; the fan's 0.5 mm² pair 67). The 2 to 3 s bursts use a tenth to a quarter of what those wires survive (I²t against k²S²). If
  the supply retries every few seconds into a dead short, the wires still stay near 100 °C. My first model, with a
  fixed and harsher cooling figure, gave 100 °C at 11 A and 160 °C at 15 A; the supply does not hold 15 A.
- **One 5 V branch can run over its rating.** The LED drivers' trigger leaves the cabinet on the Pi's own 5 V: wires
  `528-1`, `529-1` and `206-2` (22 AWG), then 2 x 0.75 mm² to two BNC plugs. The Pi's supply (HDR-60-5) holds 6.8
  to 10.4 A into a fault for as long as 2.5 V is left at its terminals ("Constant current limiting", "Hiccup mode
  when output voltage <50%"). A short at the far end of that cable is a loop of 0.31 Ω, which leaves 2.1 to 3.3 V:
  a supply whose limit is 8 A or more stays in constant current. The Pi browns out, and the three 22 AWG wires run
  at 75 to 95 °C alone in air and 98 to 135 °C bundled in the duct (calculated), on the 105 °C wire that the Jan 4
  list names (row B0415; thinner 80 °C wire would reach 157 °C). Smallest fix: a 0.5 A fuse in `528-1`, or a series
  resistor sized from the drivers' input current. The trigger's field cable is a later purchase
  (`field-cables.csv`: "later (MON2, MON3)"), so the fuse can go in with it. The other 5 V wires are fine: a short
  inside the cabinet leaves under 2.5 V, so the supply hiccups.
- **Smallest fix:** split X2's +24 V into four fused groups (the G9SE and station, the field valves and instruments,
  the door's controllers, the scan controller) with 2 to 4 A fuse terminals or an electronic 4-channel breaker.
- **One branch should not wait:** the scan controller's 24 V lead (X4:31 to J1, 20 AWG). Rounds 5 and 6 of the
  board's review found that a reversed J1 plug is a dead short of the 24 V supply through the board's ground,
  its 0 Ω link to the box and PE, with nothing to open it, and asked for a 1 to 2 A fused terminal at X4:31 and a
  polarity check with a meter before J1 is first plugged in on the machine. Neither is in PR 506 or PR 649 yet.
  An in-line fuse holder in that lead needs no rail space (rail B has 8 mm).
- **Who and when:** the scan controller's fuse at wiring; the rest later, with the electrician's review that
  PR 500 §6 already asks for.

### E6. The laser's cord is still on hold, and it gates the laser's test inside the seller's 30 days (should-fix)

- **Where:** `shop/jan4-changes/power.csv` on PR 294 (499a3a4), row "L1 (new)": a molded 14 AWG cord, L6-20P to
  IEC C13, "HOLD until Facilities answers". PR 500 `install/power.md` §2a (7fdcf98) still books 12/3 SJOOW with a
  loose L6-20P (A494-7, A494-8), which can't end in a C13.
- **What goes wrong:** the laser was due Dec 28, and the seller's 30 days from delivery end about Jan 27 to 30. Powering it needs the
  208 V circuit and this cord. The cord is the cheapest part on that path and isn't bought. If it misses the Jan 4
  order, the next ordering day is Jan 11 and the cord lands in the last week of the window.
- **How I know:** measured on the two files; calculated in `elec_laser_circuit.py`:
  - *Short circuit:* a 14 AWG cord withstands 57,200 A²s (IEC 60364-5-54, k = 115). A 20 A breaker lets through
    about 2,300 A²s at the 375 A that PR 500 gives as the least fault current at the laser, and no more than
    33,000 A²s at 2 kA. The breaker protects the cord.
  - *Overload:* the cord is rated 18 A with two loaded conductors (NEC Table 400.5(A)(1)). At 22.6 A, the most a
    20 A breaker may carry for an hour, it reaches about 77 °C in a 30 °C room. Nothing downstream can draw that
    without first opening the laser's own input fuse or breaker, whose rating is not yet read off the unit.
  - This is how every C13 cord on a 20 A circuit is used; NEC 240.5(B) treats a listed cord set as protected by the
    branch breaker. Whether that holds for a used laser with no listing mark is the electrician's call, not mine.
- **Smallest fix:**
  1. This week, once the laser is in hand: confirm the inlet is a C14, read the rating of the fuse or breaker
     beside it, and see whether both lines are fused (on 208 V both are live; PR 500 §2a already says to switch
     the laser off at the two-pole disconnect, never at its own switch alone).
  2. On Jan 4, order both molded cords, L6-20P to C13 and L6-15P to C13 (about $32 each). Either answer from
     Facilities is then covered, for $32 more. *Added in the retry run:* the L6-20P cord is a stock part (the
     change list's L-com PPA00017-6FT; Tripp Lite's P011-006 is another), but I found no L6-15P to C13 cord at
     L-com, McMaster or Tripp Lite. A search summary shows one at Infinite Cables (10 ft, 14 AWG SJT, 15 A 250 V;
     not read first-hand). Failing that, a field-wired L6-15P on a C13 cord with bare leads does the same job.
  3. If circuit A will not be live by about Jan 11: run the no-emission check (status, hours, alarms over RS-232,
     the guide beam) somewhere else. The Dec 19 shop review's way is another 208 or 240 V receptacle on campus for
     an hour; a 120 to 240 V step-up transformer of 500 VA or more (about $100) is a second way. Neither is for
     emission. Whether this laser boots and stays fault-free with no water is not known (the Dec 19 questions ask
     IPG): I first wrote that the check needs no water, which nobody has confirmed.
- **Who and when:** Sterling, at the unboxing and on the Jan 4 order; Facilities' electrician for the breaker and
  receptacle.
- **Blind check:** agrees: "buy the listed molded cord, after reading the inlet off the laser". Its k²S² figure
  for 14 AWG is the same 57,200 A²s; it puts the cord at about 68 °C at 20 A. It adds the case where the breaker
  would not protect the cord against a short: a stiff panel within about 25 ft (over about 2 kA at the cord).
  PR 500 gives 100 ft, so this is far off, but the branch's length is Facilities' number to confirm.

### E7. The Pi 5 on a plain 5 V supply (later)

- **Where:** PR 506 `wiring/README.md` §3.7 (G4, an HDR-60-5, through a USB-C pigtail); `control/io-list.csv` P-01.
- **What goes wrong:** a Pi 5 that isn't offered 5 A by a USB-PD supply limits its USB ports to 0.6 A in all and
  warns of low power, unless `usb_max_current_enable=1` is set. Its USB ports feed the RS-485 adapter and the host
  beat's Pico, and later a camera. At 3 A the pigtail and its plug drop about 0.2 to 0.3 V (calculated: 0.5 m of
  16 AWG, a 0.3 m pigtail, two contacts), so 5.00 V at G4 is about 4.75 V at the Pi, where it starts to throttle.
  No file on PRs 506, 510 or 556 sets either.
- **Smallest fix:** set G4 to 5.15 to 5.20 V at its terminals (its range is 4.5 to 5.5 V); put
  `usb_max_current_enable=1` in the Pi's `config.txt`; use the powered hub that S3 asks for.
- **The same file needs three more lines, and no branch has the file yet.** `dtoverlay=spi0-1cs`, or GPIO 7
  (K1_ON) is taken by the SPI driver as a chip select (the I/O list and `pinode.py` say so in a comment); I²C off,
  because WATER_OK and LID_CLOSED are on GPIO 2 and 3; and the serial port off on the header, because SAFETY_OK
  and LASER_PS_ACTIVE are on GPIO 14 and 15. Write the four settings into one checked-in file.
- **The two analog boards' stack needs two lines in the wiring notes** (added later). `pinode.py` on PR 556
  (6b4855a, lines 105 and 113) opens the thermocouple board at address 0 and the analog board at address 1. An MCC
  board is at address 0 with no jumper, and at address 1 with a jumper on A0; MCC's install notes say "There must
  always be a board at address 0". The model stacks the analog board under the thermocouple board, which is the
  order MCC advises ("position the MCC 134 farthest from the Raspberry Pi board"), so the lower board is the one
  that needs the jumper: the opposite of counting up from the Pi. No file on PRs 506, 510 or 556 gives the
  jumpers. MCC also says to "Connect all desired field wiring to the installed board - the screw terminals will
  not be accessible once additional boards are installed above it": the analog board's five wires (`701-1`,
  `702-1`, `703-1`, `709-1`, `206-5`) and its three shunts go on before the thermocouple board does. PR 510's
  `control/recovery.md` already has the step that reads the boards' EEPROMs.
- **The Pi is bought as a bare board** (added later; row B0358, with no cooler on any list). Raspberry Pi's
  documentation: "When the core temperature is between 80°C and 85°C, the Arm cores will be progressively
  throttled back", and for the Pi 5 it says to use one of its two fan options. Under two stacked boards, in
  cabinet air at 41 to 53 °C, expect throttling; MCC also asks for a steady airflow over the thermocouple
  board. The Active Cooler costs about $5: check that it clears the analog board above it before buying, or
  aim the cabinet's fan at the stack. Log the CPU temperature in the first heated run, as the heat line below
  says.
- **Who and when:** the Pi's image (PR 510 or PR 556), at cabinet wiring.

### E8. The laser and the cabinet are earthed through two different circuits (later)

- **Where:** PR 506 wire `201-6` (the control 0 V to the laser's status common, X4:20), the `laser_status` cable
  and the RS-232 lead; circuit A (the laser) and circuit B (the cabinet) in PR 500.
- **What goes wrong:** the signal cables are then the only bond between two earths. Any difference between the
  two receptacles' earths, or a fault on either circuit, drives current through a 20 AWG core and, in the cabinet,
  through the 18 AWG bond of E1. The scan controller's gate and 0-10 V are isolated (PR 653), so they are not in
  this path.
- **Smallest fix:** a 10 AWG bond from the laser's earth stud to the cabinet's PE stud, with E1's bond to the
  frame.
- **Who and when:** at installation of the laser (S1).
- **The project's own pass mark needs these bonds** (added later). PR 508's commissioning chapter (c7437d4,
  `commissioning/README.md`, check 2, "protective-earth bonds") asks for 0.1 Ω or less, by 4-wire measurement,
  from the cabinet's PE bar to the frame, the box shell with its door and lid, the laser chassis, the chiller and
  the scan head, and says "Never land mains on an assembly that fails." As PR 506 draws it, the box has no
  conductor at all; the laser and the chiller reach the cabinet's PE only through their own cords and the
  building's wiring (tens of meters of 12 AWG, well over 0.1 Ω); and the frame's 20 AWG core is about 0.07 Ω
  before its two terminals (2.1 m at 33 mΩ/m), and is too thin for the 25 A test that the chapter cites: held at
  that current it settles near 160 °C inside its cable (E1's third way). So the check fails on the day unless the
  bonds are made first: 10 AWG
  green/yellow, ring lugs and star washers, to the frame, the box, the laser, the chiller and the head's mount.
  None of these is in the wire list or on an order list.
- **The new process box** (added in the retry run, Dec 29). Sterling ordered a Wiegmann SSN4161208 on Dec 23 in
  place of the Saginaw box. Wiegmann's own sheet gives a single door with clamps, continuously welded 304 seams and
  external mounting feet, 24 lb; it lists no ground stud and no gauge (*sheet*). PR 508's check 2 wants the box
  shell, and its door and lid "through their jumpers, not through hinges", each at 0.1 Ω or less from the cabinet's
  PE bar. The door is the box's top as the box
  is laid on its back, and it carries the relief, the purge vent, the window ring and the camera port (PR 506
  `drawings/door-top.dxf`). A hinge and a gasket are not a bond. So the box needs a bond point on its shell and a
  short braid across the hinge, each a through-bolt (M6 or 1/4 in.) with a star washer under a ring lug, unless the
  box arrives with studs. Look for studs when it is unpacked (about Dec 30), and if there are none, add the holes
  to the box's hole table before it is machined (Jan 4 to 6): one on the shell for the bond bolt, which also takes
  the braid's shell end, and one on the door for the braid's other end. A 10 AWG bond and a braid strap are a few
  dollars. Rated later; for the shop audit, every box hole table is drawn for the Saginaw door (0.075 in., quarter-
  turn latches, origin at its front-left corner), and the Wiegmann box has clamps and an unconfirmed wall.
- **The frame is anodized** (added in the retry run). The scan-head frame is 80/20 30-3030 and 45-4545 (`parts.csv`
  row "E4"), whose standard finish is clear anodizing, an insulator. The frame's 10 AWG bond needs a lug on a serrated
  T-nut or a star washer that cuts through it, and the joints between members are not bonds. PR 508's check 2
  already says so ("Anodize is an insulator, so hinges and anodized joints never count") and already asks for each
  section of the frame that carries a bonded part, so this part is known; what is missing is the jumpers and star
  washers on the wire list and an order list. The head's mount has its own bond in E1's list, which is the right
  answer for anything powered on the frame (later).

### E9. The Jan 4 list is built on the base branch, and it lacks the parts the install and wiring branches call for (should-fix)

- **Where:** `shop/out/jan4.csv` on PR 294 (499a3a4), built by `shop/jan4_list.py` from that branch's
  `budget-35k/out/plan-rows.csv` and the three change files in `shop/jan4-changes/`. PR 500's rows are in its own
  `install/bom-rows.csv` (7fdcf98) and PR 506's in its own `wiring/out/bom-rows.csv` (2837a3a). Neither branch is
  merged into PR 294: `git merge-base --is-ancestor` says no for both, and for PR 505, PR 510 and PR 556.
- **What goes wrong:** the cabinet is wired from PR 506's list, on PR 500's power design, with the parts that the
  Jan 4 list buys. Of the 39 rows those two branches mark "now", 29 are not on the Jan 4 list by part number
  (about $1,200). Some are superseded or belong to other audits (the gas panel's parts, the loose L6-20P). The
  ones that stop the electrical build:
  - **F1**, the heater bus's breaker (FAZ-B20-1-NA-L-SP), and its 10 AWG lead. On no list. PSC stock has 12 to
    18 AWG only.
  - **Q1.** The list buys the 20 A FAZ-C20-2-NA. PR 500 changed it to the 15 A FAZ-C15-2-NA-L because 20 A does not
    protect the cabinet's 14 AWG wiring.
  - **X4**, the 16 double-level blocks (Phoenix UTTB 2,5) for the laser's, station's and scan controller's signals.
    The list has single-level DN-T12-A blocks, and rail B has 8 mm free.
  - **The Pi's input board** (W28: three LTV-847 and passives). The list's board is the Modbus one that PR 506
    replaced because safety inputs should not ride a polled bus. Without it the Pi reads no input.
  - **The station's cable.** The list buys the 12-core L602012-1; PR 506 needs 17 cores and buys the 18-core
    L602018-1.
  - **The safety parts** differ too (a 4-hole station box against a 5-hole, two D4NS-2CF against three D4NS-4CF, a
    key switch, a START button): for the safety audit.
  - **One plate thermocouple** (added later; not among the 29). PR 506's wire list (`TC-P`, `TC-L`, `TC-B`) and
    I/O list (row T-05) have three ungrounded type K thermocouples: one in the plate for its controller, a second
    in the plate for the limit controller, and one in the block. `parts.csv` H3 says three. The Jan 4 list buys
    two: the block's (B0202, an Omega KMTXL-062U-6, ungrounded) and one for the plate (B0201, "not chosen", with
    no junction type). With one short, either the limit controller has no sensor, or one thermocouple is shared
    by two instruments, and then the limit hangs on the same sensor as the control it backs up. Buy two plate
    probes, ungrounded as the I/O list says (about $45 more). Both makers require that junction type, so it has
    to be on the row: the SOLO's manual says "Use only ungrounded thermocouples", and Omega's sheet says the
    same for the 24 V CN708. Counted two ways: the rows of `shop/out/jan4.csv` (499a3a4) and of
    `bom-full/bom-full.csv` on PR 506.
  - **The fallback for the two temperature controllers would change the door's wiring** (added later). The list's
    row for the SOLO SL4848-VR-D (B0365) says three were in stock on Dec 19, two are needed, and "If gone, the
    SL4848-VR (AC supply)" is the substitute. The wire list feeds both controllers 24 V on the door loop (wires
    `200-15`, `201-12`, `200-16`, `201-13`), and nothing on the door is at mains voltage. The AC model would need
    120 V taken to the door through a fuse, on other wires. If the fallback is bought, the wire list has to change
    with it; the row should say so.

  Each one missed on Jan 4 waits for Jan 11.
- **How I know:** measured on the files, two ways. `elec_orders_vs_design.py` looks every "now" part number of
  the two branches up in `jan4.csv`, the change files and `bought.csv` (output in
  `checks/out/elec_orders_vs_design.txt`). Separately, a search of `jan4.csv`, `plan-rows.csv` and `adds.csv` on
  PR 294 for the parts' names ("UTTB", "LTV-847", "FAZ-C15", "FAZ-B20", "18-core") finds none, and PR 294's
  `adds.csv` has no A494 row.
- **Smallest fix:** one run, before Jan 4, that merges the "now" rows of PR 500 and PR 506 into the Jan 4 list and
  drops the base rows they replace (the C20, the 12-core cable, the 4-hole box), with this audit's additions:
  eight fuse terminals (E4), 10 AWG wire in red, black and green/yellow (E1), two FAZ-D6 if wanted.
- **Who and when:** whoever owns the Jan 4 list (Sterling approves), before Jan 4.

### E10. The breakers' terminals are drawn with ferrules, which Eaton advises against (later)

- **Where:** PR 506 wire list: every wire on Q1 to Q4 and F1 has a ferrule (2.5 or 4 mm²), and Q2:1 and Q3:1 each
  take two wires (`102-1` with `102-2`, `102-2` with `102-3`).
- **What the maker says:** Eaton's FAZ-NA catalog: one wire 18 to 6 AWG, two wires 18 to 10 AWG, and "Eaton does
  not recommend the use of wire ferrules or crimping terminals".
- **Smallest fix:** land bare stranded wire in the breakers' terminals, to the torque in the leaflet that comes
  with each breaker. Two 14 AWG wires in one terminal are allowed. PR 500's 10 AWG lead fits F1.
- **Who and when:** at wiring.

### E11. The back panel's layout was checked along the rails, not up and down: F1 does not fit where it is put, and two devices can't be wired from below (later, but before the panel is drilled)

- **Where:** PR 506 `wiring/README.md` §4.1 and §4.2, `wiring/out/positions.json` and
  `wiring/out/holes-back-panel.csv` (2837a3a).
- **What goes wrong:**
  1. *F1.* PR 506 puts it on rail C between SSR2 and X3. Eaton's breaker is 105 mm tall. The heater supply's cover
     is 49.6 mm under rail C's center and the duct's edge 51 mm over it: 100.6 mm in all. By the model's own boxes
     F1 runs 2.6 mm into the supply and 1.8 mm into the duct, before any wire is bent into it. No other rail has
     17.7 mm free (§4.1: 4.8, 8.2 and 0 mm).
  2. *K1 and K2.* Their lower terminals (2, 4, 6) are 11.6 mm above the heater supply's cover. A 12 AWG wire can't
     come up into a terminal in that space. The SSRs' heat sinks are 5.6 mm above the same cover and 6.9 mm under
     the duct, so little air moves through their fins (2.7 W each: not a heat problem).
  3. *The G9SE.* It is 124 mm tall (Omron's drawing) and fills the bay between the two ducts on rail B: 1.0 mm
     above, 0.0 mm below. Its wires have to leave in front of the ducts and come back in beside it.
  4. *The SDR-240* has 4.5 and 2.0 mm to the ducts over the back third of its depth; its terminals are forward of
     them. At a third of its rated load this is not a heat problem.
- **How I know:** measured on the files (`elec_cabinet_layout.py` on the layout export, output in
  `checks/out/elec_cabinet_layout.txt`); data sheets: AutomationDirect's drawings for the FAZ-B20-1-NA-L-SP
  (105.0 x 17.7 x 73.0 mm) and the CWBS12-33-30C03 (44.8 x 78.4 x 98.7 mm, which the model matches), Omron's
  G9SE drawing (124 mm).
- **Smallest fix:** in PR 506's next pass, check each device's height against its bay. Two ways out for the heater
  bus: put F1 on rail A beside Q4, where the breakers have 12 to 15 mm to the ducts, and take the USB-RS485
  adapter off that rail (it is a dongle on a printed carrier); and stand the heater supply off rail C's devices
  by 25 mm or more, for example on the cabinet's side wall, with its 10 AWG leads.
- **Who and when:** PR 506's owner, before the back panel is drilled from the hole table. If it is found at
  wiring instead, it costs hours, and the easy way out then is to leave F1 off, which is E1's fault with nothing
  in its way.
- **Checked and fine in the same run:** the door's controllers clear what is behind them by 53 mm or more with
  the door shut.

### E12. The contactors' coils have no suppressors (later)

Added after the comparison with the earlier reviews: the installed review of the scan controller asks for "a
suppressor on every coil", and S2 covers only the valves.

- **Where:** PR 506 wire list (2837a3a): `320-1` (the HEAT_EN relay's contact KA6:14 to K1's coil) and `212-1` (the
  CN708's relay contact to K2's coil). No suppressor, diode or snubber is in the wire list, the README or
  `wiring/out/bom-rows.csv`.
- **What goes wrong:** each WEG CWBS12 coil is 5.8 W at 24 VDC (about 0.24 A) and is switched off by a small relay
  contact. With nothing across the coil the contact arcs at every switch-off, and the edge runs in the duct beside
  the controllers' and the Pi's wiring. The usual results are a shorter life for the CN708's and the interface
  relay's contacts and an occasional reset of a controller. Nothing is damaged at once.
- **How I know:** measured on the wire list; WEG's CWB catalog (page 7 for the coil's power, page 21 for the
  plug-in suppressors: varistor VRBE49 for 12 to 60 V, diode DIBC33, diode with Zener DIZBC26). WEG notes that
  the plain diode makes the contactor six times slower to open and the Zener type four times; for heaters either
  is acceptable, and the varistor costs the least time.
- **What is already covered:** the eight output modules (Weidmüller 8937920000) have a free-wheeling diode on
  their load side (the maker's sheet), so the interface relays' own coils are suppressed.
- **Smallest fix:** two plug-in suppressors on the Jan 4 order, clipped onto K1 and K2.
- **Who and when:** the Jan 4 list's owner; fitted at wiring.

### E13. The trace analyzer is wired for 24 V on its battery terminals; if it has the battery option, its maker says the batteries may explode (must-fix, as a check before it is wired)

Found late in the audit, after the comparison, while checking each instrument's supply against its maker's manual.
No design file and no earlier review mentions it.

- **Where:** PR 506 `wiring/out/core-maps.csv`, cable `ao3000`, cores 1 and 2: X3:36 (+24 V) to the analyzer's
  terminal 29 and X3:41 to terminal 30 (2837a3a). `control/io-list.csv` row G-05 on PR 506 and PR 510 (bda5bdc):
  "18-32 VDC supply (terminals 29/30)". The analyzer is the used Alpha Omega Series 3000 in
  `budget-35k/bought.csv` (499a3a4).
- **What goes wrong:** the maker's manual names terminals 29 and 30 BAT+ and BAT-, and says: "The battery option
  should never be used when the analyzer is powered from a separate DC source. This will cause the batteries to
  overcharge which may cause the batteries to explode." The battery pack (NiMH) is a factory option. This unit was
  bought used, and no file says whether it has one. If it does, the wiring as drawn puts the cabinet's 24 V on
  that pack for as long as the cabinet is on.
- **How I know:** data sheet: Alpha Omega's instruction manual, rev. 4.0619, section 2.2.1 ("wire to terminals 29
  (BAT+) and 30 (BAT-)") and the note under "Optional Battery Operation" on its page 19. Measured on the files:
  the two cores. Whether this unit has the option is not known.
- **Smallest fix:** before the analyzer is wired, read its model number against the manual's section 4.1 and swing
  out its front panel to look for a battery pack. If there is one, take it out (a pack of that age may be leaking
  as well), or leave cores 1 and 2 off and run the analyzer from 115 VAC on its own cord, which is how the maker
  ships it. Write the answer into row G-05.
- **Who and when:** whoever unpacks the analyzer, before the `ao3000` cable is connected (cabinet wiring, Jan 5 to
  7; the first purge is Jan 12 to 13).
- **Second confirmation:** the look inside the unit is the real one. On paper, the two passages were found again
  with a second text extractor on the same file; I found no other edition of the manual to compare. *Retry run
  (Dec 29):* read again, word for word, in section 2.2.1 ("If the primary power to the instrument is direct
  current (DC), wire to terminals 29 (BAT+) and 30 (BAT-). Please see cautionary note on page 19 regarding battery
  operation") and on page 19. The manual gives the DC input as 18 to 32 VDC, so the cabinet's 24 V is the maker's
  own way to power it; only the battery option makes it dangerous.
- **Either way S1 changes a little:** on AC the analyzer's supply current leaves the 0V-AI group, and the stray
  return of S1 falls to the two OX-6 transmitters' share.

### E14. Both heater SSRs are drawn with their outputs reversed (should-fix)

Found late, while reading each device's terminals off its maker's sheet. I had this down as "checked and right"
from memory until I looked at the drawing. No design file and no earlier review mentions it.

- **Where:** PR 506 `wiring/out/wire-list.csv` (2837a3a): `403-1` (K2:2 to SSR1:1, "heater bus -> SSR1 output +"),
  `403-2` (K2:2 to SSR2:1), `404-1` (SSR1:2 to X3:1, "SSR1 output -> plate heaters +") and `405-1` (SSR2:2 to X3:9).
  The list takes terminal 1 as the positive output.
- **What the maker says:** on the Crydom D1D20 the output is terminal 1 (-) and terminal 2 (+); the input is
  3 (+) and 4 (-). "Input and output polarity must be observed." With the relay between the supply and the load,
  the maker's drawing puts the supply's + on terminal 2 and the load on terminal 1.
- **What goes wrong:** the output is a MOSFET ("Mosfet Output", the sheet). A MOSFET connected backwards conducts
  through its own diode whatever its gate does. Wired as the list says, both heater zones would be on at full
  power, 200 W each, whenever K1 and K2 are closed, and neither SOLO could switch its zone off. The plate and the
  block would climb past any set point until the supervisor's 225 °C soft limit opens K1 or the CN708 opens K2 at
  240 °C. The limits are there for this, so nothing should be damaged. But the first heat-up overshoots by as much
  as the set point was under 225 °C, the block's zone has only the software limit, and the natural diagnosis is
  "the SSR has failed shorted": a re-order and a week, for two swapped wires a relay. PR 508's commissioning
  chapter (c7437d4) would not catch it early: its proof of the cutout (check 12, the CN708 set to 100 °C) passes
  with the relays reversed, and the first heat (check 12a, a 100 °C set point) is where it would show, as a run
  to the soft limit.
- **How I know:** the terminals: data sheet, two editions with separate drawings (Sensata's current 1-DC sheet,
  whose wiring diagram marks the relay "1 ... +2" and "4 ... +3"; Crydom's older sheet, "1 (-)", "2 (+)", "3 (+)",
  "4 (-)"), each drawing rendered and read. The rows: measured on the wire list. The consequence: inferred from
  the output type; the sheets do not describe a reversed output, so it is suspected until tried.
- **Smallest fix (no cost):** in the wire list, land the heater bus on terminal 2 of each SSR and take the heaters
  from terminal 1. At wiring, before the heaters are connected: a 24 V lamp or a resistor as the load, the SOLO's
  output off, and the lamp must be dark.
- **Who and when:** PR 506's owner when the list is regenerated; whoever wires the cabinet (Jan 5 to 7).
- **Second confirmation:** the two editions agree; the lamp test is the real one. A second reader, given the
  relays' rows and not this finding, reached the same result from the maker's sheet and from Crydom's
  installation sheet for DC relays ("1 (-)", "2 (+)" for all but the DC60 series); see "The terminal check"
  below. It adds two things: reversed, each relay makes 6 to 8 W in its diode, not the 3 W its heat sink was
  sized for; and the rows to change are lines 382 to 385 of `wiring/make_wiring.py`, with the X3 texts at lines
  186 and 190.
- **Fine on the same part:** the control side (SOLO OUT1 + to terminal 3, - to terminal 4) is right. The SOLO's
  14 V pulse gives the relay its 10 mA. Cartridge heaters are not the inductive load that the sheet wants a
  diode on. The D1D20's surge rating is 42 A for 10 ms, so in E4's lead-to-lead short the relay is the weak part.

### E15. The room oxygen monitor's alarm contact is named for terminals that only its fan relay has (must-fix, as two names and one test before the first argon)

Found by the terminal check, after the comparison. No design file and no earlier review mentions it.

- **Where:** PR 506 `wiring/out/core-maps.csv`, cable `o2_room`, cores 4 and 5 (2837a3a): X3:37 (+24 V) to "alarm
  relay 1 COM", and X3:45 (to K4's coil) to "alarm relay 1 NC (closed = O2 OK)". `control/io-list.csv` rows G-07
  and G-08: "alarm relay NC in K4's coil circuit".
- **What goes wrong:** K4 is the argon permit. It holds both argon valves open only while the room's monitor says
  the air is good. The Macurco OX-6 has two relays:
  - the **alarm** relay has two terminals, marked ALARM A and B. It has no COM and no NC. Whether it is open or
    closed while the air is good is a menu setting ("Arc": normally open by default, or normally closed);
  - the **fan** relay has the three terminals marked NO, COM and NC. By default it acts at 20.2 % after a
    3 minute delay.

  Someone wiring from the core map finds "COM" and "NC" only on the fan relay. A changeover relay's NC side is
  closed when the monitor has no power, so a dead or unplugged monitor would hold the argon permit in, and a real
  alarm would act three minutes late. Wired to ALARM A and B at the default setting, K4 never pulls in, which
  someone will notice and correct. Set to normally closed it should open on an alarm and on loss of power, but
  the manual does not say what the contact does with the monitor unpowered.
- **How I know:** data sheet: Macurco's OX-6 user instructions, read first-hand: the rear view on page 7 (one plug
  marked "4-20mA + -" and "Power AC or DC", the other "ALARM A B" and "FAN NO COM NC"); page 6 ("The alarm relay
  can be configured to normally open (default) (N.O.) or normally closed (N.C.)"); page 7 ("The dry contact, SPDT
  fan relay has three terminals"); the defaults on pages 10 and 11. Measured on the files: the two cores' names.
  The alarm contact's state without power: not known.
- **Smallest fix (no cost):** name the two far ends "ALARM A" and "ALARM B", and add "Arc = nC, alarm at 19.5 %"
  to the row. Before the first argon, with the monitor set and wired: pull its power plug and see K4 drop; then
  bring the sensor under 19.5 % (breath, or the bump gas) and see K4 drop at once, not after a delay. Put that
  test in the commissioning chapter: PR 508 times the monitor's response, not this. The monitor also opens the
  contact for 10 s at every power-up (its "Power Up Test"), which is harmless here.
- **Who and when:** whoever regenerates the wire list; the commissioner, before the first argon (about Jan 12).
- **Second confirmation:** the terminal check's reader found it in the manual; I then read the same pages and
  the rear-view drawing myself. The pull-the-plug test is the real one. *A third read, in the retry run (Dec 29):
  the same copy of Macurco's user instructions, fetched and read again without the first run's notes:* "There are two terminals for the dry alarm relay contacts,
  again with no polarity preference", "configured to normally open (default) (N.O.) or normally closed (N.C.)";
  "The dry contact, SPDT fan relay has three terminals. The common (COM.), normally open (N.O.) and the normally
  closed (N.C.)"; only the fan relay has a delay setting (default 3 minutes); and "any internal detector problem
  will cause the fan & alarm relay to activate". It does not say what the alarm contact does with no power.
- **Why must-fix:** the core map's own note asks for a fail-safe setting and says to check the manual, so a
  careful installer gets this right. But the names point at the one contact that is not fail-safe, what it
  defeats is the room's oxygen protection, and the fix is two names and a two-minute test. Someone weighing it
  by likelihood alone could fairly call it should-fix.

### E16. The oxygen monitors' current loops are drawn with three wires where the maker draws four (later)

I first rated this should-fix, for the exhaust monitor's cable. The exhaust monitor and its cable are a later
purchase (`budget-35k/out/later.csv` row G6; PR 506 `wiring/README.md` §3.5), so on FT-1's first builds only the
room monitor is there, and its cable has spare cores.

- **Where:** `core-maps.csv`, cables `o2_room` and `o2_exh`, core 3 of each: one core to "OX-6 4-20 mA out", none
  to the output's minus terminal; the loop comes back on the supply's minus core (X3:39, X3:40).
  `field-cables.csv`: `o2_exh` is a 4-core cable with every core used, marked "later (G6)".
- **What goes wrong:** the OX-6's output is a pair, marked "4-20mA + -", beside a power pair that takes AC or DC
  of either polarity. Macurco's one hookup drawing uses "four conductor cable": the output pair to the panel's
  two loop terminals and the power pair to its supply. A power input that takes either polarity has a rectifier
  behind it, so the output's minus is probably not the same point as either power terminal (inferred). With that
  terminal left open the reading may be right, offset, pegged or absent; the manual does not say and I can't.
  The room monitor's reading backs its alarm relay in software (`control/README.md`, ROOM_O2_LOW: "its 4-20 mA
  below 19.5 %, or that signal lost"); the relay itself is E15. Once the exhaust monitor is fitted, its reading
  is what lets the heaters start (under 1 %) and the lid open (19.5 % or more) (`io-list.csv` G-06), and a
  reading pegged high would allow the lid.
- **How I know:** data sheet: the same manual, page 7 (rear view) and page 9 ("Typical connection to the Macurco
  DVP-120 Control Panel": "-1 LOOP", "+1 LOOP", "+24 VDC", "24 V RET"; "Transducer power connections are
  non-polarized"), read first-hand. Measured on the files. The effect on the reading: suspected.
- **Smallest fix:** give the room monitor's output minus its own core to X3:39, so that the 250 Ω shunt sits
  across the monitor's own pair: the room cable has six spare cores. When the exhaust monitor is bought, buy its
  cable with five cores, not four. When the room monitor is in hand, try the hookup on the bench with a
  milliammeter and a 250 Ω resistor: 17.4 mA in room air (the manual's figure). Switch the 4-20 mA output on in
  the menu: the manual gives its default as off on page 5 and on on page 11.
- **Also from the manual:** "Connect the OX-6 to Class 2 power supply only." The cabinet's 24 V supply is 240 W,
  which is not Class 2 (100 VA). A small fuse in the monitor's feed is the practical answer and belongs with
  E5's branch fuses; a small Class 2 supply for the monitor is the letter of it.
- **Who and when:** whoever regenerates the wire list; a ten-minute bench test when the monitor arrives (about
  Jan 11); the cable when G6 is bought.
- **Second confirmation:** two readers of the same pages; the bench test is the real one.

### E17. The stack light is drawn with one of its two power leads, and the other's inrush then goes through the laser's status outputs (should-fix)

- **Where:** `core-maps.csv`, cable `stack`: core 1, X4:19 (the laser's "emission on" output) to the red tier;
  core 2, X4:18 (its "power supply active" output) to amber; core 3, X4:21 to green; core 5, X4:20 "common" to
  "the tower's power lead (yellow or gray: check PATLITE's manual...)"; core 4 spare.
- **What goes wrong:** PATLITE's LR tower has two power leads, gray and yellow, and every wiring drawing in its
  catalog connects both: yellow through a 1 A fuse to one pole of the supply, gray to the other pole, the one the
  signal contacts switch. Its table of contact ratings carries this note: "An inrush current of 0.7A flows
  through the signal line when the Gray power source line is disconnected. Be sure to select an external contact
  which can withstand the capacity." Here two of the signal lines are driven directly by the used laser's status
  outputs, which the core map itself rates at 100 mA. Each time the laser lights a tier, that output would pass
  up to 0.7 A for up to 0.5 ms.
- **How I know:** data sheet: PATLITE's LR series catalog, page 10 (the wiring drawings and the "External Contact
  Capacity" table), read first-hand; AutomationDirect's LR4 sheet shows the same leads. Measured on the core map.
  Whether the laser's outputs would survive it is not known: its interface is undocumented (S5).
- **Smallest fix (no cost):** land gray on the spare core 4, to +24 V, and yellow on core 5, to 0 V, with
  PATLITE's 1 A fuse. For a used laser with unknown outputs it is better still to drive the red and amber tiers
  from two interface relays or from the Pi, so that each laser output carries one small load. The row's load
  estimate also needs correcting: it gives the "emission on" output's three loads as "about 25 mA in all", and
  the red tier alone is 40 mA (PATLITE's table, and the `stack` row). This joins S5's rule: nothing is connected
  to the laser's interface until that interface has been measured.
- **Who and when:** whoever regenerates the wire list; before the `stack` cable is connected at X4.
- **Second confirmation:** two readers of PATLITE's page; I rendered and read the drawing and the table's note.

### E18. Smaller points from the terminal check (later)

- **Thermocouple legs and colors.** No row names a thermocouple's minus terminal (SOLO 5, CN708 2, the MCC 134's
  CHxL). The harness pairs are listed as "yellow/red", the US color code for type K, in which **red is the
  minus leg**; the extensions to the MCC 134 are listed as "green", the IEC code (green plus, white minus). Two
  codes on one machine, one of them with red as minus, is how a thermocouple gets landed backwards. A reversed
  thermocouple reads downward as it heats, so its controller would drive to full power, and a reversed limit
  thermocouple would never trip. Name both legs and both colors in the rows, and before the heaters are
  connected warm each junction by hand and see every reading rise.
- **Three relay contacts carry less than their maker's minimum.** Phoenix gives the PLC-RSC-24DC/21 a "Minimum
  switching voltage 12 V AC/DC" and "Min. switching current 10 mA". `528-1` and `529-1` (KA7) switch the LED
  drivers' 5 V trigger; `331-1` and `332-1` (K3) close a logic-level stop input; `230-3` (KA2) feeds an input
  of about 5 mA. A power contact that only ever carries logic current can stop conducting after months. The
  same family has gold-contact inserts.
- **K1 and K2's auxiliary contacts** feed inputs of about 4.9 mA (`609-1`, `605-1`); WEG gives their reliable
  minimum as 17 V and 5 mA. A 2.2 kΩ input resistor on those two channels (about 10 mA) puts them inside it.
- **The output modules' names.** The wire list's IN+, IN-, 5V, +24V, 0V and OUT are, on the Weidmüller part,
  TTL, 0 V, +5 V DC (control side) and +24 V DC, 0 V, 14 (load side). The function is right. The maker's symbol
  shows a cross-connection point only on the control side's 0 V and the load side's +24 V, so the "bridged U1-U8"
  links for 5 V and the load side's 0 V may have to be wires.
- **The trace analyzer's output follows its range.** Its manual: three-range analyzers autorange, and "Without use
  of the TTL signals, the interface device cannot distinguish which range is in use". The I/O list reads the
  loop as 0 to 10,000 ppm and no range terminal is wired. Lock the analyzer to one range (the manual's own
  advice for a data logger) and write the range into row G-05. The core map also joins the analyzer's analog
  ground (13) and its BAT- (30) at X3:41; the manual does not say whether they are common inside. A continuity
  check with the power off answers it.
- **F1's rating on DC.** Eaton's own table gives 48 VDC to the FAZ-NA; for the "-NA-L" part that PR 500 names the
  48 VDC figure is on the seller's cut sheet only. Read it off the breaker's label.
- **Spare screws.** The HRP-600 has three -V and three +V screws and the HDR-60 two of each, so the twin
  ferrules drawn at G5 and G4 are not needed. Both, and the SSRs, have barrier screws, which want ring or fork
  terminals where the list gives 4 mm² ferrules.
- **The CN708's relay** is rated on AC only ("16A @ 240 VAC resistive"). It breaks K2's coil, 0.24 A at 24 VDC:
  one more reason for E12's suppressor.

## Checked and found right

- **The supplies' data in PR 500's inrush table** match Mean Well's sheets: 35 A cold start at 115 VAC for the
  HDR-150 and the HRP-600, 33 A for the SDR-240, 30 A for the HDR-60; the sums (70, 63, 35, 168 A) follow.
- **The HRP-600-24's overload behavior** is as PR 500 says: constant current at 105 to 135 %, recovering on its own.
- **The HDR-150-15 gives 8.55 A at 115 VAC**, not the 9.5 A `cad/out/electrical.md` uses, so 6 A is 70 % of it, not
  63 %. Still enough.
- **POWER IN's pins** in PR 506's terminal table (X2:10, 12, 14) match SCANLAB's current sheet: +15 V on 4, 5, 9;
  GND on 3, 7, 8; −15 V on 1, 2, 6.
- **Every Pi header pin in the wire list** is the GPIO its row says it is, and all 18 signals are on the pins
  that `ftctl/hw/pinode.py` (PR 556) gives them.
- **The SSRs** sit on 2.0 °C/W heat sinks (B0388), so 8.3 A a zone is not a heat problem. The maker's sheet, read
  later: a D1D20 is 0.039 Ω at most when on, and a 2 °C/W sink is what it needs for its full 20 A at 40 °C. At
  8.35 A it makes 3 to 5 W, which puts its case 6 to 10 K over the cabinet's air (calculated).
- **What the outputs do while the Pi boots.** A Pi holds GPIO 0 to 8 pulled up and the rest pulled down until
  software takes them. ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, VIBRATOR, HEAT_EN and BEACON are on GPIO 17, 27, 22,
  23, 24, 25 and 18, all pulled down: no valve opens and the heaters stay off. Only LEDS (GPIO 4) may light.
- **The door is bonded** (`PE-4`), and so are the cabinet's body and the shield bar.
- **F1 carries the heaters in a warm cabinet.** Eaton's table gives a 20 A FAZ-NA 19.2 A at 50 °C and 18.8 A at
  55 °C; the eight heaters draw 16.7 A, and only at warm-up.
- **The thermocouples are not shared.** The plate's goes to its SOLO, the limit's to the CN708 and the block's to
  its SOLO, each its own ungrounded type K probe; the MCC 134's channels 2 and 3 take two more probes (PR 506 wire
  list and `control/io-list.csv` T-01 to T-08).
- **The analog inputs' shunts sit at the analog board** (wires `701-1` to `703-1`, each "250 ohm ... shunt
  (CH0-AGND)"), so the stray return current of S1 does not shift the oxygen readings. MCC gives the inputs
  ±30 V powered and ±20 V unpowered; an open shunt would put at most the instruments' 24 V on one.
- **The output modules do not tie the Pi's ground to the control 0 V.** Weidmüller's sheet for 8937920000 gives
  them an optocoupler, with more than 3 mm between control and load sides.
- **Every other bus carries what its supply can hold** (`elec_conductor_protection.py`): the ±15 V wiring
  (14 AWG, 9.0 to 11.5 A) runs at 54 to 59 °C in the duct and the head's cable, three 20 AWG cores a rail, at about
  35 °C; the 5 V feeds to the Pi (16 and 18 AWG) at 54 to 77 °C; the 24 V wiring as in E5.
- **The heaters get about 23 V of the 24 V** (hand sum, with both zones on): 0.3 V in the cabinet's 12 AWG, 0.2 V
  in F1 and the two contactor poles, up to 0.33 V in the solid-state relay (0.039 Ω at 8.35 A) and 0.14 V in
  3 m of 1.5 mm² pair. That is 8 % less power than the nameplate, against 400 W fitted for 165 W held, and the
  supply's trimmer can put it back.
- **The AC side** (the same script). Every mains wire in the cabinet is 14 AWG. A UL 489 breaker may pass 135 %
  of its rating for up to an hour, so that is the test: behind the 6 A and 10 A branch breakers the wire stays
  under 65 °C in the duct; behind PR 500's 15 A main it reaches 68 °C at 15 A and 85 °C at 20 A. Behind the
  20 A main that the Jan 4 list still buys it reaches 84 °C at 20 A and 116 °C at 27 A, over the wire's 105 °C.
  That is PR 500's own reason for the 15 A main (its §2), found again here a second way; the five supplies at
  full rated load draw 17.4 A together (Mean Well's sheets). One more reason for E9's breaker change. The 15 A
  main still has room: PR 500 puts the cabinet's real peak at 8.5 A, every heater on, and 5.3 A held
  (`install/out/power.json`, Q1, 7fdcf98), and the 24 V supply's own budget is 140 W at most against its 240 W
  (PR 506 `control/power-budget.csv`, the 24 V row, which counts the valves, lamps, coils and instruments; the
  scan controller's board is not in it and adds a few watts, *estimate*; added in the retry run).
- **The output modules switch on from the Pi's 3.3 V:** Weidmüller gives the cut-in at about 2 V. Their 5 V
  auxiliary supply is allowed ±5 %, which E7's 5.15 to 5.20 V set point still meets.
- **The thinnest field cable** is the vibrator's 0.14 mm² pair, which runs into the process box. It is fed from the
  12 V converter (a DDR-30G-12), which limits at 110 to 150 % of 2.5 A (Mean Well's sheet): at 3.75 A that pair
  runs about 30 to 40 K over its surroundings (estimate).

- **Circuit A's numbers in PR 500 §2a** hold in my own arithmetic: 203 to 207 V at the laser on a nominal 208 V
  service (100 ft of 12 AWG and a 6 ft cord, 10.5 A), 193 V if the service is at the bottom of ANSI C84.1's Range
  A. PR 500's three steps for a low reading (measure, ask IPG, buck-boost) are the right ones. A 15 A or a 20 A
  two-pole breaker both carry 125 % of the label's 10 A.
- **Inrush.** With each supply's bulk capacitor estimated from its hold-up time (Mean Well's sheets), the cold-start
  pulse's I²t against a half-cycle at the breaker's lowest instantaneous release gives margins of 3.4 (Q2), 8 (Q3),
  19 (Q4) and 4 (Q1, everything at once). PR 500 has 3, 4, 34 and 3 from a fixed 1 ms pulse: the same conclusion, and
  Q2 is the tight one. Its plan (close the breakers one at a time; a D6 if Q2 or Q3 trips) is right. One addition:
  after a short interruption the supplies' thermistors are still hot and the pulse is several times larger, so
  wait a minute before closing a breaker again. Two FAZ-D6 breakers on the Jan 4 order ($58) would save a week if
  Q2 does trip.
- **The cabinet's heat.** My own count of the losses comes to about 140 W with every heater on, against the
  design's 139 W. The design spreads it over all six faces (1.24 m²). With the back against the frame, IEC 60890's
  effective area is 0.92 m², so the rise is about 28 K, not 20 K, with every heater on, and 16 K with the heaters
  held. In a 25 °C room that is 41 °C held, and 53 °C only if the warm-up load lasted for hours. Mean Well's curves
  allow full output to about 50 °C, and no supply here is above 70 % of its rating. The Pi 5 is rated to 50 °C
  ambient, so it is the first part to watch: log its CPU temperature in the first heated run.
- **The cabinet's cord and plug.** The 5-15P (Fastenal 0701958) and the M20 gland (6 to 12 mm) take 12/3 SJOOW
  (about 11 mm); the gland is at the top of its range, so try it before the panel is punched.

## Not checked

- The laser's own input fuse or breaker, its earth leakage and its inrush: nothing published; read or measure them
  on the unit (PR 500 §3 and §4 already ask for the measurements).
- The UPS (PR 500 `install/ups.md`): it is marked `later`, and FT-1 runs without it.
- How long the 24 V supply waits between retries into a short: Mean Well does not say.
- The hurrySCAN 25's own manual (the 10 mm head's was used for the supply limits).
- The safety chain's wiring (G9SE, door and lid switches, the laser's interlock): left to the safety audit.

## For the other audits

- **Schedule:** `shop/break-plan.md` wires the cabinet on Tue Jan 5. The cabinet itself, its breakers, the 24 V
  supply, the contactors, the Pi and its HATs are on the Jan 4 list, whose own notes put them in hand about Jan 7
  (Jan 12 to 13 for the Pi). The list's need-by for the wiring step is Jan 19.
- **Safety:** the Jan 4 list's station box, door switches and station cable are the older ones (E9).
- **Build modules or safety:** the block's heater zone has no hardware limit of its own. The CN708 reads the
  plate's thermocouple only (PR 510 `control/io-list.csv` rows T-05 and T-06), so a shorted SSR2 is stopped by the
  plate's limit once the plate reaches 240 °C, or by software.
- **Powder safety:** the heater leads inside the box are behind a 20 A breaker and a 36.5 A source (E4). A chafed
  lead would glow before F1 opens.
- **Orders:** `control/io-list.csv` T-01 names McMaster 3714N36 for the plate heaters; `parts.csv` H1 buys
  LulzBot KT-CP0013. Check the lead gauge of the part that is bought before choosing the leg fuses.
- **Firmware:** E2's pin moves need the same change in `ftctl`'s pin map and its tests.

## The blind check

A second reader got six questions (heater faults, the Pi's pins, the ±15 V, the two heater buses, the 0 V returns,
the laser's cord), the design files and nothing of mine. It read the makers' sheets itself and wrote its own
calculations. Its six answers agree with E1, E2, E3, E4, S1 and E6; the differences are noted under each finding.
What it added that I did not have:

- the 20 AWG earth core to the gantry (now in E1);
- Eaton's advice against ferrules (E10);
- the SSR's overload in a lead-to-lead short (now in E4);
- GPIO 7's overlay and the two other boot settings (now in E7);
- the HDR-150-15 goes into hiccup when its output falls under half (Mean Well's sheet), where `parts.csv` L6 says
  it "limits current ... instead of hiccuping". In a series pair one rail can then be up with the other down. The
  two reverse diodes on the Jan 4 change list (15SQ045, "ADD") cover that: make sure they are ordered and fitted;
- `control/power-budget.csv` still names the head's supply as an LRS-100-15.

What it could not check: SCANLAB's ripple limit and grounding rule (no manual reached it), the MCC 128's own
pull-down and IRQ level (not published), the heaters' lead gauge (stated nowhere), and Eaton's plotted trip curve
(it interpolated between the catalog's points).

## The terminal check

After E13 and E14 a helper read each bought device's terminals in the wire list against the maker's own
document, rendering each drawing and reading it. It was given the solid-state relays' rows without E14. I then
read the pages behind every mismatch myself. Its working report is not committed; the documents are in the table
below.

**It found E14 on its own**, from Sensata's sheet and from Crydom's installation sheet, and it followed E1's fault
path as well without being asked (a heater fault to earth returns through `406-3` and `201-2`).

**What matches the makers' drawings:**

| Device | Terminals as the wire list has them | Maker's document |
|---|---|---|
| SOLO SL4848-VR-D (both) | OUT1 minus on 1 and plus on 2; thermocouple plus on 4; RS-485 DATA- on 9 and DATA+ on 10; supply 0 V on 11 and +V on 12 | AutomationDirect's SOLO manual, chapter 2, pages 2-10 and 2-11 |
| Omega CN708 | probe plus on 1; supply on 7 and 8, either way round; relay COM on 10 and NO on 11, closed while healthy with c3 = No | Omega M-4628 |
| WEG CWBS12-33-30C03 | coil A1 and A2 (no polarity); poles 1-2; auxiliary 13-14 is a built-in NO | WEG 50070878, page 13 |
| Phoenix PLC-RSC-24DC/21 | 11 common, 12 NC, 14 NO | Phoenix's catalog extract for 2966171 |
| Mean Well SDR-240, HDR-150, HDR-60, HRP-600, DDR-30 | every input and output terminal as named | each spec sheet's mechanical drawing |
| Omron G9SE-201 | A1 plus, A2 minus; T33 to +24 V with T31 and T32 for manual reset; X1 is a 100 mA PNP output carrying about 28 mA | Omron's data sheet |
| Alpha Omega 3000, current output | 12 is the output, 13 analog ground | its manual, section 2.2.4 |
| MCC 128, MCC 134 | CH0 to CH2 with AGND in single-ended mode, which `pinode.py` sets; CH2 and CH3 are pairs | MCC's electrical specifications |
| Eaton FAZ-NA | 1-2 and 3-4; either feed direction | Eaton's catalog extract |
| Waveshare USB TO RS485 | A+, B-, GND; its own 120 Ω ends the near end of the bus | Waveshare's page |

**What does not:** the solid-state relays' outputs (E14); the room monitor's alarm contact (E15); the monitors'
current loops (E16); the stack light's second power lead (E17). The smaller points are in E18.

**What could not be read first-hand:** which of A1 and A2 is plus on the Phoenix relays (its diode means a
reversed coil simply does not pick up, which the first I/O test shows); the OX-6's alarm contact with the
monitor unpowered, and whether its output minus is common with a power terminal; the Alpha Omega's largest loop
resistance; Eaton's own DC rating for the "-NA-L" breaker; what a D1D20 does reversed (inferred from the
maker's equivalent circuit); which screw on the Weidmüller module carries which name.

## Makers' sheets read for this pass

| What | Source | What was read |
|---|---|---|
| Mean Well HDR-150 spec (file dated 2026-10-09) | https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF | rated current at 115 VAC, ripple, adjust range, overload, inrush |
| Mean Well HDR-150-15 test report | https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-15-rpt.pdf | ripple measured 84 mVp-p; dynamic load 560 and 450 mVp-p |
| Mean Well HRP-600 spec (2026-11-27) | https://www.meanwell.com/Upload/PDF/HRP-600/HRP-600-SPEC.PDF | overload type, inrush, leakage |
| Mean Well SDR-240 spec | https://www.meanwell.com/Upload/PDF/SDR-240/SDR-240-SPEC.PDF | overload type, peak current, inrush |
| Mean Well HDR-60 spec | https://www.meanwell.com/Upload/PDF/HDR-60/HDR-60-SPEC.PDF | overload, inrush |
| SCANLAB hurrySCAN 20, 25, 30 pin-out sheet (2021, German) | https://scanlab.de/sites/default/files/2021-03/Pin-out_hurrySCAN20-30_de.pdf | POWER IN and DIGITAL IN pins |
| SCANLAB hurrySCAN 10 manual, Rev. 2.6 e, pp. 9 and 23 | https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html?page=23 | supply voltage, ripple limit, soft start, GND to PE, PWROK |
| SCANLAB installation tips | https://scanlab.de/en/service/installation-tips | supply types and currents |
| MCC DAQ HAT library source | https://github.com/mccdaq/daqhats (`lib/mcc128.c`, `lib/util.c`) | the GPIO pins the MCC 128 drives |
| MCC 128 and MCC 134 electrical specifications | https://mccdaq.github.io/daqhats/_static/esmcc128.pdf, https://mccdaq.github.io/daqhats/_static/esmcc134.pdf | "Raspberry Pi GPIO pins used" (Tables 8 and 5) |
| Eaton FAZ-NA catalog (AutomationDirect's copy) | https://cdn.automationdirect.com/static/specs/eatonfazna.pdf | trip points, ambient derating, wire sizes, the note on ferrules |
| AutomationDirect's drawings for FAZ-B20-1-NA-L-SP and CWBS12-33-30C03; Omron's G9SE data sheet (the dimension drawing) | https://cdn.automationdirect.com/static/drawings/2d/FAZ-B20-1-NA-L-SP.pdf, https://cdn.automationdirect.com/static/drawings/2d/CWBS12-33-30C03.pdf, https://www.farnell.com/datasheets/2548570.pdf | heights, widths and depths for E11 |
| Alpha Omega Series 3000 instruction manual, rev. 4.0619, section 2.2.1 and page 19 | https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf | the DC supply's terminals (BAT+, BAT-) and the warning on DC power with the battery option |
| Phoenix UT 4-HESI (5X20), 3046032 | Mouser's API (stock, price); distributors' listings (pitch 6.2 mm, 6.3 A, to 6 mm²) | a fuse terminal for the heater legs |
| WEG CWB contactors catalog (50041278), pages 7, 21 and 36 | https://static.weg.net/medias/downloadcenter/h10/h7f/WEG-CWB-contactors-50041278-en.pdf | the DC coil's power, the plug-in suppressors, DC-1 and DC-3 currents a pole |
| Weidmüller MOS 5VTTL/24VDC 0,1A (8937920000) data sheet, a distributor's copy | https://asset.conrad.com/media10/add/160267/c1/-/en/000505475DS02/datasheet-505475-weidmueller-ssr-8937920000-01-a-switching-voltage-max-24-v-dc-1-pcs.pdf | optocoupler, control to load side spacing, the load side's free-wheeling diode |
| Mean Well DDR-30 spec | https://www.meanwell.com/Upload/PDF/DDR-30/DDR-30-SPEC.PDF | overload: 110 to 150 %, constant current |
| Macurco OX-6 user instructions (20 pages) | https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf | the two plugs' markings, the alarm and fan relays, the four-conductor hookup, "Class 2 power supply only", the defaults |
| PATLITE LR series catalog, page 10 | https://www.farnell.com/datasheets/2182563.pdf | the two power leads, the wiring drawings, the 0.7 A inrush note |
| AutomationDirect SOLO manual, chapter 2 | https://cdn.automationdirect.com/static/manuals/solocontrolm/ch2.pdf | the SL4848-VR terminal drawing, the DC models' supply terminals |
| Omega CN708 manual, M-4628 | https://assets.omega.com/manuals/M4628.pdf | the wiring diagram, parameters c2, c3 and r3, the relay's rating |
| WEG CWBS safety contactors catalog (50070878) | https://static.weg.net/medias/downloadcenter/h43/h0c/WEG-contactors-for-safety-applications-CWBS-50070878-en.pdf | terminal numbering, DC-1 rating, the auxiliary contacts' minimum load |
| Phoenix Contact catalog extracts for 2966171 and 2961105 | https://media.digikey.com/pdf/Data%20Sheets/Phoenix%20Contact%20PDFs/2966171.pdf | contact numbering, minimum switching load, the coil's diodes |
| Crydom installation sheet for DC-output panel relays | a distributor's copy, read in the terminal check | "1 (-)", "2 (+)" for generic DC relays |
| MCC DAQ HAT documentation: installing boards, and the MCC 134's best practices | https://mccdaq.github.io/daqhats/hardware.html, https://mccdaq.github.io/daqhats/overview.html | the address jumpers, "There must always be a board at address 0", wiring before stacking, the thermocouple board farthest from the Pi |
| Raspberry Pi documentation, frequency management and thermal control (its source file) | https://github.com/raspberrypi/documentation/blob/develop/documentation/asciidoc/computers/raspberry-pi/frequency-management.adoc | throttling from 80 °C, the Pi 5's fan options |
| Sensata (Crydom) 1-DC series data sheet, a distributor's copy; Crydom's older 1-DC sheet, a distributor's copy | https://www.farnell.com/datasheets/4427472.pdf, https://www.aptecelectronics.com/manuals/crydom_1dc.pdf | the wiring diagrams (output 1 -, 2 +; input 3 +, 4 -), "Mosfet Output", input current, surge current |
| Mean Well SDR-240 and HDR-60 specs (again, for the overload text) | as above | what each supply does into a fault |
| Wiegmann SSN4161208 product sheet (retry run) | https://hubbellcdn.com/specsheet/SSN4161208.pdf | clamps, welded seams, external feet, 24 lb; no gauge or ground stud given |
| SCANLAB hurrySCAN series data sheet, a distributor's copy (retry run) | Laser 2000's copy of SCANLAB's "06_hurrySCAN" | power requirements (max. 6 A for the 20 to 30 mm heads), water and air requirements |
| Nichicon UHE series data sheet (CAT.8100K), a copy hosted by CERN (retry run) | https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/UHE-Aluminium-Capacitor_Nichicon.pdf | UHE1E222MHD: 12.5 × 35.5 mm, 0.020 Ω at 100 kHz and 20 °C, 2,880 mA rms at 105 °C and 100 kHz; the frequency coefficients |
