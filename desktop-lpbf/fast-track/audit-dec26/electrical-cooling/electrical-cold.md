# Electrical, cold pass (audit 6 of 8, Dec 26 round)

Written 2026-12-28 before opening the earlier reviews (the rubber duck of Dec 18, the assumptions audit, the
ablation study, the scan controller's system review). Each item says where it is, what goes wrong, how I know, the
smallest fix, who acts and by when. Ratings follow the task: must-fix (could hurt someone, damage the laser or head,
or the machine can't work), should-fix (a week or about $500), later.

Branches read: PR 294 `499a3a4`, PR 500 `7fdcf98`, PR 506 `2837a3a`, PR 510 `bda5bdc`, PR 556 `6b4855a`,
PR 653 `43c39a4`. Every listed head matched the commit in the task.

Checks are in [`checks/`](checks/), each run on the PR's own tables with nothing imported from the repo:
`elec_wirelist_check.py`, `elec_heater_fault.py`, `elec_head_supply.py`, `elec_laser_circuit.py`. Makers' sheets read for this pass are
listed at the end.

## Findings

### E1. A heater earth fault runs through two 18 AWG wires that F1 can't protect (should-fix)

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
  - No wire joins the cabinet's PE to the frame or the box (`PE-1` to `PE-6` stay inside the cabinet). The fault
    current gets back through the box's static-grounding wire (S17) and the building's earth, which were not chosen
    to carry 30 A. Add a 10 AWG green/yellow bond from the panel's PE stud to the frame and to the box.
  - If `201-2` burns open, the only paths left from PE to the control 0 V are USB grounds: the PC to the scan
    controller, and the Pi to the USB-RS485 adapter (see S1 in [`scan-io-cold.md`](scan-io-cold.md)).
- **Who and when:** whoever regenerates the wire list (PR 506), before the cabinet is wired (Jan 5–7).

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
  - *GPIO 20.* The HAT's output and the LIMIT_OK opto drive the same line. LIMIT_OK may then read "not OK" with the
    limit healthy, which blocks heating.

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
- **Smallest fix:** buy the two HDR-150-15 as planned. Set each to 15.90 V at its terminals with a meter. Add one
  14 AWG wire from X2:12 to X1 PE. At S1, scope each rail at the head's plug while it scans the hardest jump pattern:
  the minimum must stay at or above 15.0 V and PWROK at 1. Only if the first marks show dither, fit two linear 15 V
  supplies (about $400, a week).
- **Who and when:** the order goes as planned on Jan 4; the set point and bond at cabinet wiring; the scope check at S1.

### E4. PR 500 and PR 506 draw two different heater buses, and the wire list is the older one (should-fix)

- **Where:** PR 500 `install/power.md` §1 (7fdcf98): F1 a 20 A breaker, 10 AWG from the supply to F1, each zone
  through its own pole of K1 and K2. PR 506 wire list (2837a3a): `400-1` is 12 AWG, both zones go through pole 1 of
  K1 and K2 (`401-1`, `402-1`, twin ferrule at K2:2), and its README calls F1 "the heater fuse".
- **What goes wrong:** the cabinet gets wired from the list. One contactor pole then carries 16.7 A of its 18 A DC-1
  rating and breaks it at every E-stop, and the 12 AWG lead ahead of F1 carries the supply's 36.5 A limit until F1
  opens (172 °C after an hour in the same model as E1).
- **The heater legs stay open in both.** PR 500 says "the heater legs need a look" and passes it to the wiring run;
  the wire list bridges X3:1–4 and 9–12 with no protection a leg. Each leg is one cartridge at 2.1 A on 18 AWG
  extensions and the cartridge's own thin leads, behind 20 A and a 36.5 A source, inside the powder box.
- **Smallest fix:** regenerate the wire list from PR 500's bus; put a 5 A fuse terminal on each heater pair in place
  of X3:1–4 and 9–12 (eight positions; rail C has 14.2 mm free, so check the width), or eight in-line fuses at the
  box.
- **Who and when:** PR 506's owner with PR 500's, before wiring (Jan 5–7); the fuse terminals on the Jan 4 order.

### E5. The 24 V and 5 V distribution has no branch protection (later)

- **Where:** PR 506 wire list, nodes 200 and 205: 101 conductors of 18 AWG or smaller leave X2 on an SDR-240-24 that
  holds 11 A continuously and 15 A for 3 s at a time, and the field cables carry it on 20 AWG cores.
- **What goes wrong:** one shorted field cable or valve coil takes the whole 24 V bus down, the G9SE with it (which
  is the safe direction), and the fault has to be found with the bus dead. At 15 A an 18 AWG wire in the duct reaches
  about 160 °C in the same model; at 11 A, about 100 °C.
- **Smallest fix:** split X2's +24 V into four fused groups (the G9SE and station, the field valves and instruments,
  the door's controllers, the scan controller) with 2 to 4 A fuse terminals or an electronic 4-channel breaker.
- **Who and when:** later, with the electrician's review that PR 500 §6 already asks for.

### E6. The laser's cord is still on hold, and it gates the laser's test inside the seller's 30 days (should-fix)

- **Where:** `shop/jan4-changes/power.csv` on PR 294 (499a3a4), row "L1 (new)": a molded 14 AWG cord, L6-20P to
  IEC C13, "HOLD until Facilities answers". PR 500 `install/power.md` §2a (7fdcf98) still books 12/3 SJOOW with a
  loose L6-20P (A494-7, A494-8), which can't end in a C13.
- **What goes wrong:** the laser landed Dec 28, and the seller's 30 days end about Jan 27. Powering it needs the
  208 V circuit and this cord. The cord is the cheapest part on that path and isn't bought. If it misses the Jan 4
  order, the next ordering day is Jan 11 and the cord lands in the last week of the window.
- **How I know:** measured on the two files; calculated in `elec_laser_circuit.py`:
  - *Short circuit:* a 14 AWG cord withstands 57,000 A²s (IEC 60364-5-54, k = 115). A 20 A breaker lets through
    about 2,300 A²s at the 375 A that PR 500 gives as the least fault current at the laser, and no more than
    33,000 A²s at 2 kA. The breaker protects the cord.
  - *Overload:* the cord is rated 18 A with two loaded conductors (NEC Table 400.5(A)(1)). At 22.6 A, the most a
    20 A breaker may carry for an hour, it reaches about 77 °C in a 30 °C room. Nothing downstream can draw that
    without first opening the laser's own input fuse or breaker, whose rating is not yet read off the unit.
  - This is how every C13 cord on a 20 A circuit is used; NEC 240.5(B) treats a listed cord set as protected by the
    branch breaker. Whether that holds for a used laser with no listing mark is the electrician's call, not mine.
- **Smallest fix:**
  1. This week, with the laser in hand: confirm the inlet is a C14, and read the rating of the fuse or breaker
     beside it.
  2. On Jan 4, order both molded cords, L6-20P to C13 and L6-15P to C13 (about $32 each). Either answer from
     Facilities is then covered, for $32 more.
  3. If circuit A will not be live by about Jan 11: a 120 to 240 V step-up transformer of 500 VA or more (about
     $100) powers the laser's electronics for the no-emission check (status, hours, alarms over RS-232, the guide
     beam), which needs no water. It is not for emission.
- **Who and when:** Sterling, at the unboxing and on the Jan 4 order; Facilities' electrician for the breaker and
  receptacle.

### E7. The Pi 5 on a plain 5 V supply (later)

- **Where:** PR 506 `wiring/README.md` §3.7 (G4, an HDR-60-5, through a USB-C pigtail); `control/io-list.csv` P-01.
- **What goes wrong:** a Pi 5 that isn't offered 5 A by a USB-PD supply limits its USB ports to 0.6 A in all and
  warns of low power, unless `usb_max_current_enable=1` is set. Its USB ports feed the RS-485 adapter and the host
  beat's Pico, and later a camera. At 3 A the pigtail and its plug drop about 0.2 to 0.3 V (calculated: 0.5 m of
  16 AWG, a 0.3 m pigtail, two contacts), so 5.00 V at G4 is about 4.75 V at the Pi, where it starts to throttle.
  No file on PRs 506, 510 or 556 sets either.
- **Smallest fix:** set G4 to 5.15 to 5.20 V at its terminals (its range is 4.5 to 5.5 V); put
  `usb_max_current_enable=1` in the Pi's `config.txt`; use the powered hub that S3 asks for.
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
- **The SSRs** sit on 2.0 °C/W heat sinks (B0388), so 8.3 A a zone is not a heat problem.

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
- The contactors' and relays' coil suppression other than the valves' (S2): read off the parts.
- The hurrySCAN 25's own manual (the 10 mm head's was used for the supply limits).
- The safety chain's wiring (G9SE, door and lid switches, the laser's interlock): left to the safety audit.

## For the other audits

- **Build modules or safety:** the block's heater zone has no hardware limit of its own. The CN708 reads the
  plate's thermocouple only (PR 510 `control/io-list.csv` rows T-05 and T-06), so a shorted SSR2 is stopped by the
  plate's limit once the plate reaches 240 °C, or by software.
- **Powder safety:** the heater leads inside the box are behind a 20 A breaker and a 36.5 A source (E4). A chafed
  lead would glow before F1 opens.
- **Orders:** `control/io-list.csv` T-01 names McMaster 3714N36 for the plate heaters; `parts.csv` H1 buys
  LulzBot KT-CP0013. Check the lead gauge of the part that is bought before choosing the leg fuses.
- **Firmware:** E2's pin moves need the same change in `ftctl`'s pin map and its tests.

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
