# Pareto study: controls and electrical from bought parts, on CB 154's 120 V circuits

Issue [#392](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/392), for PR #294's fast track. The rows
are in [`options.csv`](options.csv): `area = electrical` for circuits and supplies, `area = controls` for the rest.
There are 94 rows. The 60 that change something the safety run's gate (`gate.py` 1.15) models were checked with it
(57 calls). Four more are marked as passing without a call, because the gate's baseline already assumes them: the
plug lockouts, the 12 AWG cord, the test record (the baseline's acceptance route) and the contactor stage (what makes
the baseline's PL d true, item 6). The other 30 change nothing it models. Nine are marked as failing: eight fail the
gate (four on purpose, kept so the reason is on record, and four as findings), and the LG5924 passes it on its
maker's rating but is marked as failing for the lid (item 6). Costs and lead times are reads from Dec 9-12, most of
them today ([`reads.csv`](reads.csv), 139 reads, most with their URL and UTC time). Anything that no data sheet, quote or simulation
gives is labeled an estimate.

## Answer first

1. **The machine needs two 20 A circuits, and neither has to be new.** The YLR-300-AC draws 8.8 A at 120 V, so it
   fits a 20 A circuit (16 A continuous) by itself. It doesn't fit with the rest of the machine: 21.3 A held, 24.3 A
   at warm-up, by load with the PC and monitor ([`power-budget.md`](out/power-budget.md)). The plans that pass the gate, fastest first:

   | Plan | Laser (+ PC and monitor) | Cabinet | New circuits | Facilities work | Lead (days) |
   |---|---|---|---:|---|---|
   | [`EL-CIRC-BORROW`](options.csv) | 1PA-12, 13.3 A | 1PA-10 or 1PA-14, 12.9 A, until its instrument arrives | 0 | confirm both circuits are free | 4 / 7 / 14 |
   | [`EL-CIRC-C`](options.csv) | laser on 1PA-3,5 at 208 V (5.1 A), with its Type F receptacle changed to a 6-20R; PC and monitor on 1PA-20 | 1PA-12 | 0 | receptacle change; breaker and voltage confirmed | 7 / 14 / 28 |
   | [`EL-CIRC-A-PC`](options.csv) | 1PA-12 | new 1-pole 20 A circuit | 1 | new branch circuit (an R4939 revision) | 14 / 28 / 56 |
   | [`EL-CIRC-D`](options.csv) | new circuit | new circuit | 2 | two new branch circuits | 14 / 28 / 56 |

   Every plan that uses 1PA-12 needs the Mastrex MX120 not to be coming. Its maker asks for a 35 A circuit, which
   a NEMA 5-20 can't supply ([120 V study §4](../../fast-track/sourcing/2026-12-11-120v-lasers.md)). So if it is
   coming, 1PA-12 probably gets rebuilt for it anyway. Lead days come from the gate's
   CIRCUIT_CONFIRM and CIRCUIT_NEW weeks; the receptacle change is an estimate. **Read the laser's label first.**
   IPG publishes no input current for the YLR-300-AC: 8.8 A is its 1,000 W AC input (GoPhotonics) at power factor
   0.95. If the label shows more than 11.5 A, the PC and monitor can't share its circuit. They go on the counter
   circuit 1PA-20; a PC alone leaks less than a GFCI's 5 mA trip. A lab or retail PC in place of the Dell (3 A) must
   show at most 5.7 A beside the laser and monitor. Beside the right-sized cabinet the limit would be 1.6 A, which no
   tower meets, so the PC and monitor never join the cabinet ([`EL-CIRC-C-PCWITHCABINET`](options.csv): 17.4 A). Everything on one circuit fails
   ([`EL-CIRC-ONE`](options.csv)). If the chamber is the FT-1V vacuum cube, its pump-purge pump (McMaster
   4396K21, 7 A) fits neither circuit, so it goes on the counter circuit 1PA-20
   ([`EL-PUMP-FT1V`](options.csv): 11.5 A there with the PC and monitor of plan C). Facilities decides; the asks are under
   [Day 0](#day-0-what-to-ask-and-order).

   **The cooling run's recirculator moves the PC and monitor.** The cooling run (PR #417) recommends a CW-5000DI
   recirculator for the scan head and the beam dump with the air-cooled YLR-300-AC: up to 5.6 A at 110 V
   ([`reads.csv`](reads.csv) `cw5000di_signin`, opened), with a 10-15 A start-up inrush (the cooling run's figure).
   With the PC and monitor on the laser's circuit it fits on neither of FT-1's two: 18.9 A on the laser's, 18.5 A
   on the cabinet's. So put it beside the laser on 1PA-12 (14.4 A) and the PC and monitor on 1PA-20 (4.5 A, or
   11.5 A with FT-1V's pump), which passes the gate and needs no new circuit
   ([`EL-CIRC-BORROW-RECIRC`](options.csv)). That holds while the laser's label shows 10.4 A or less. Above that,
   and on plan C (the laser at 208 V), the recirculator joins the PC and monitor on 1PA-20 (10.1 A), and FT-1V's
   pump would then need a circuit of its own (17.1 A). 1PA-20 is a GFCI circuit, so there a nuisance trip stops the
   recirculator, and the cooling string then stops the laser mid-build: safe, but the build is lost.
2. **Buy right-sized supplies.** By strict nameplate sum, the cabinet as drawn is 20.1 A, over the 16 A that one
   cord-and-plug load may take on a 20 A circuit (NEC 210.23(B)(1)). The PC and monitor add 4.5 A wherever they plug
   in. By load the cabinet is 11.0 A at warm-up and 8.0 A held (15.5 and 12.5 A with the PC, and the monitor at its
   1.5 A rating; `electrical.json`'s load model has no monitor).
   Power-factor-corrected supplies sized to the load bring the cabinet's nameplate sum to **12.9 A** (17.4 A with
   the PC and monitor beside it, which fails, so they stay on the laser's circuit or go on 1PA-20), for $390.64 at today's prices
   ([`EL-PSU-RIGHT`](options.csv)): SDR-480-24 for the heaters, 2 × HRP-150-15,
   SDR-120-24 and HRP-150-48. The HRP-150s are enclosed supplies, not DIN-rail units, so they are screwed to the back
   panel (about 2 h more, estimate). An all-DIN-rail set ([`EL-PSU-RIGHT-DIN`](options.csv), $281.70) swaps only the
   heater, 24 V and stage supplies (SDR-480-24, SDR-120-24, SDR-120-48). It comes to 15.2 A without the PC and monitor,
   which passes with 0.8 A to spare as long as they stay off the cabinet's circuit. Both SDR-120 pages show end-of-life
   labels. **Stop the wiring ducts short of each SDR supply.** Mean Well's SDR manual asks for 40 mm above and 20 mm
   below. As drawn, the SDR-240-24 has 5 mm and 2 mm, and the SDR-480-24 (125.2 mm tall) won't fit between rail B's
   duct covers, which are 125.0 mm apart. With the ducts ended 5 mm either side of each SDR, rail A's SDR gets 42 mm
   above and 37 mm below. An SDR-480-24 on rail B's free end, under rail A's HDR supplies, gets 53 mm and 44 mm
   ([`cabinet-fit.md`](out/cabinet-fit.md), a 2-D check from the CAD's numbers). The gate uses the nameplate sum: a panel's full-load current is the sum of its loads'
   rated input currents (NEC 409.20, NFPA 79, UL 508A practice; Edison's check agrees). Facilities may still accept the
   load figure. The **15.2 A** that [`control/power-budget.csv`](../../fast-track/control/power-budget.csv) gives for
   circuit B is used by the 120 V laser study, the gate's baseline and the optimizer. It is not a nameplate sum: only
   its heater row (the HRP-600-24's 7.6 A) is a rated input. The other rows are peak loads: 400 W for the PC and
   monitor, 200 W for the scan head, 140 W for 24 V control, 70 W for the stages. Counted by nameplate, the same loads
   are 24.6 A as drawn and 17.4 A right-sized: both fail. So circuit B passes only as the right-sized cabinet alone
   (12.9 A, or 15.2 A with the all-DIN-rail set), with the PC and monitor on the laser's circuit. The cabinet's mains cord must be 12 AWG with a 5-20P, not the 14 AWG drawn in C6 ([`EL-CORD-12AWG`](options.csv)).
   Switching every supply on at once draws about 170 A of cold-start inrush as drawn, or 210 A with the right-sized
   set, which has one supply more (data sheets). Switch Q1-Q4 on in turn, which also
   protects the panel's 20 A breaker. A D-curve Q1 ([`EL-Q1-DCURVE`](options.csv), $145.17) protects only the
   cabinet's own breaker. If the process run's air-cooled intelliSCAN III 20 (its LO-HEAD-08) replaces the
   hurrySCAN 25, one 48 V HRP-300-48 takes the place of the head's two 15 V supplies: the cabinet is then 13.0 A
   right-sized, or 12.7 A with the DIN-rail set, and both still pass ([`EL-PSU-HEAD-48V`](options.csv)).
3. **Heater supply by plate** ([`power-budget.md`](out/power-budget.md), Mean Well data sheets):

   | Plate | Heaters | LRS-350-24 ($34.81) | HRP-600-24 ($153.19) | SDR-480-24 ($151.10) | RSP-1000-24 ($298.21) |
   |---|---:|---|---|---|---|
   | Ø25 sleeve | 250 W | 71 % | 39 % | **52 %** | 26 % |
   | Ø40 | 300 W | 86 % | 46 % | **62 %** | 31 % |
   | T3: three sub-size E8 bars | 400 W | over (114 %) | 62 % | **83 %** | 42 % |
   | 100 × 100 mm (estimate) | 750 W | over | over | over | 78 %; the cabinet goes to 19.9 A by nameplate and fails one 20 A circuit |
   | 120 × 120 mm (estimate) | 1,050 W | over | over | over | over: no single 24 V supply |

   The SDR-480-24 has the lowest input rating of those that carry the T3 plate (5.0 A), and it is in stock (Digi-Key,
   196). A plate bigger than T3 needs its own circuit for the heaters, or a 30 A circuit. The RSP-1000-24 is also thin
   in stock today ([`EL-HTR-RSP-1000-24`](options.csv): lead 7 / 21 / 60 days).
4. **Building the control cabinet is on the critical path.** `flat/`'s schedule
   ([`schedule_flat.md`](../../fast-track/flat/out/schedule_flat.md)) has no task for building and wiring the
   cabinet. It needs about **82 h of BYU work** (expected; 50-139 h, all estimates), apart from the interlock wiring
   and the PC, which the schedule already carries ([`hours.py`](hours.py)). With today's part leads, two people
   finish it about **Jan 5**, but FT-0's purge and heat needs it on Dec 22. The check is
   [`schedule.py`](schedule.py) → [`controls-schedule.md`](out/controls-schedule.md) (expected case, 2 people, orders
   out Dec 14):

   | Bundle | Cabinet ready (FT-0 part / all) | First coupons (flat schedule: **Jan 6**) |
   |---|---|---|
   | Staged build (panel, heaters and the gas I/O first), lab spare PC, borrowed circuits | Dec 29 / Jan 5 | **Jan 12-15** |
   | As drawn, lab spare PC, borrowed circuits (or plan C) | Jan 5 | Jan 14-15 |
   | Premade cables (−5 h of cabinet work) | Jan 5 | Jan 14-15 |
   | CLICK PLC as the I/O node (+14 h) | Jan 7 | Jan 19 |
   | The 5-day Dell config ($2,482; Dec 17 if ordered today, about Dec 19 from the Dec 14 order, estimate), new cabinet circuit | Jan 5 | Jan 21 |
   | The Dell base config ($1,010): Jan 12 if ordered today, about **Jan 14** from the Dec 14 order (estimate) | Jan 5 | Jan 27 |
   | UL 508A panel shop (3-6 weeks, estimate) | Jan 26 | Feb 4 |

   The first date in each pair assumes another pair of hands builds the cabinet; the second assumes the schedule's own
   two people build it while their other work waits. With holidays not counted, 3 weeks is Jan 8 and 6 weeks is Feb 1
   (15 and 30 working days from Dec 14). So the best bundles take about 3.5-4 weeks, and only the panel shop misses 6.
   With one person, the staged build gives Jan 22-27. **The 3-week goal (Jan 8) needs a crew of three on the
   cabinet** beside the schedule's two, from the day its parts arrive: Jan 8, or Jan 7 with the panel parts shipped
   2-day. A fourth person adds a day at most ([`controls-schedule.md`](out/controls-schedule.md), crew table;
   crowding in one cabinet is not modeled). These are rough knock-ons, not a leveled schedule. The safety
   run's field evaluation (IFC §319.3.2) needs the assembled machine, so it can't start until the cabinet is done.
   Neither can the gate's baseline route to OSHA acceptance, a custom-equipment test record BYU keeps: bond
   continuity, insulation at 500 VDC and functional tests, about 3 h (estimate), with a borrowed tester or a
   $809.25 Fluke 1507 ([`EL-TEST-RECORD`](options.csv)).
5. **Ready-made control hardware: stock is fine, and the PC is the risk.** Prices and leads are reads from Dec 9-12,
   most of them today (expected lead in calendar days to BYU; [`options.csv`](options.csv) has the low and high values):

   | Function | Pick | Expected cost | Lead | Alternatives that pass the gate |
   |---|---|---:|---:|---|
   | Scan card | used RTC4 PCIe (eBay, parts.csv L5b: $340, was $400, on the process run's 10:34Z read) | $373.80 | 7 | other used RTC4s ($615-765); RTC5 + converter ($2,521, estimate); open XY2-100 board ($152, +139 h); JCZ board ($200, +37 h) |
   | PC | a lab spare with a free PCIe slot | $0 (estimate) | 1 | retail tower ($980, estimate); Dell QCT1250 ($2,482, 5 days: Dec 17 if ordered today); the base config ($1,010) takes a month (Jan 12 if ordered today) |
   | I/O | Pi 5 node with MCC HATs, as drawn | $1,000 | 7 | CLICK PLC ($1,256); LabJack T7 ($743); USB-2408 ($829); Opta ($551, estimate); Revolution Pi ($1,750, estimate); groov RIO ($2,490) |
   | Safety relay and station | Dold LG5925-48-61-24 (AutomationDirect $143.00, 370 available; the safety run's pick, with a third safety output) + the IDEC station | $867.71 | 5 | Omron G9SE-201 as drawn ($1,000 with the station; no third output), PNOZ s4, SC10-2roe, XS26. The LG5924 passes the gate but not for the lid: it's a one-channel E-stop module |
   | Interlock switches | 2 × IDEM INCH-3-223001 + keys, 4 × 67L075 (the safety run's pick) | $164.44 | 5 | 2 × D4NS-2CF + keys as drawn ($264.12, same wiring); plain reed switches fail LAS-06 |
   | Chamber O₂ (ppm) | used Alpha Omega Series 3000 (eBay, parts.csv G5: $650, still listed on this run's 11:24Z read) | $807.65 | 8 | used Delta F ($596); new AO 3000 ($6,219); PureAire ($5,260). A 0-25 % sensor alone fails GAS-06 |
   | Room O₂ | Macurco OX-6, its relay closing the argon supply | $521.90 | 7 | a transmitter with no relay (KGD-6) fails GAS-02 |
   | Box pressure | Dwyer 616KD (4-20 mA) | $233.92 | 6 | Setra 264; Sensirion SDP810 on the Pi ($47) |
   | Cabinet | built at BYU to UL 508A practice: Saginaw 24 × 24 × 8 in. (AutomationDirect, available in about 1 business day) | $1,250 | 6 | with premade cables ($1,685, −7 h); a UL 508A panel shop ($6,500, estimate; no quote requested) |

   **The picks above total $5,708** expected ($5,102-7,018), built in stages, with borrowed circuits, the
   right-sized supplies, the 12 AWG cord and the plug lockouts. That is $3,346 without the parts the safety run also
   prices. BYU work comes to 111.5 h (69-187 h, estimates): `hours.py`'s 106 h for the whole design, plus the circuit
   request's 1.5 h, the supplies' 2 h, the lab PC's 2 h of clearing and set-up, the lockouts, and 0.2 h for the
   LG5925. The G9SE-201 and D4NS as drawn come to $5,940 with the same dates, but the G9SE-201 has no third safety
   output for item 6's contactor stage. Every bundle's totals are in [`controls-schedule.md`](out/controls-schedule.md);
   a new cabinet circuit and the 5-day Dell bring the as-drawn set to $10,422.

   **Check the RTC4 driver on the PC first.** SCANLAB's current RTC4 software package (release 2023-11-02, DLL
   460; [`reads.csv`](reads.csv) `scanlab_rtc4_sw`) lists drivers for 32- and 64-bit Windows 10, 8, 7, Vista, XP and
   2000, not Windows 11. Every new PC comes with Windows 11, whose Memory Integrity (on by default on new PCs) can block
   an older kernel driver. Install the driver on whichever PC is chosen before the card arrives. If Windows 11
   refuses it, turn Memory Integrity off for this offline controller (BYU IT's call) or use a Windows 10 lab spare.

   Nobody sells a catalog UL 508A panel for a machine like this; panel shops quote per job. A standard PLC can't be
   the interlock logic ([`CTL-SAFE-PLC`](options.csv) fails LAS-07). eBay blocked every read today, even through the
   lab Pi, so both used listings in the picks were re-read on PicClick's eBay mirror through the lab Pi rig: the
   RTC4's by the process run at 10:34Z (still up, now $340), and the O₂ analyzer's by this run at 11:24Z (still up at
   $650, "Only 1 left"). A second used AO 3000 was listed at $400 plus shipping, but it was only checked to power on
   and its supply voltage isn't stated ([`reads.csv`](reads.csv) `ao3000_picclick_400`). The safety run's
   `options.csv` prices some of the same parts (the G9SE and the SC10, the station, the Dold relay, the D4NS and
   INCH switches, the OX-6, the trace analyzers and a new circuit); 16 rows here say which, so they are counted once.
6. **The bought interlock chain passes** ([`interlock-bought.txt`](out/interlock-bought.txt), from
   [`ftctl/interlock_bought.py`](../../fast-track/control/ftctl/interlock_bought.py)). For each of the G9SE-201,
   PNOZ s4, LG5925 and SC10-2roe, with the YLR's two interlock loops, all **1,048,576** transitions keep emission off
   whenever a contact is open, and all 16 single faults are safe and detected. The mismatch latch is from each
   maker's instructions: after one channel opens, the relay stays off until the other opens too (Banner's
   [manual](https://www.turck.de/attachment/XS26_SC26_SC10%20Manual.pdf), 174868 Rev. P, calls it a concurrency
   fault, code 2.1, cleared only by cycling the input off and on, §12.5; Pilz's
   [manual](https://www.pilz.com/download/open/OM_PNOZ_s4_21396-EN-23.pdf) 21396-EN-23 blocks power-up until both
   channels open together, p. 20, with the PNOZ s4 set to detect shorts across contacts). **The Dold LG5924 isn't for the lid.**
   AutomationDirect's [sheet](https://cdn.automationdirect.com/static/specs/safetyrelay1chestop.pdf) describes a
   one-channel E-stop module, rated PL e only for an E-stop button in the same cabinet. It describes no
   cross-monitoring, and its two-channel wiring (A1(+) and S21(−)) has none. Modeled that way, it stops emission on
   every single fault, but 14 of 16 (every stuck switch contact) go undetected, so the lid's input has no diagnostic
   coverage and can't reach Category 3. A one-loop laser with K5, by contrast, leaves only a welded relay output to
   the proof test ([`CTL-SAFE-LG5924`](options.csv)). A laser
   with one interlock loop (JPT, Raycus) needs a contactor K5 with feedback on the relay's second output. With K5,
   every single fault is still safe, but a welded first output goes undetected, so it needs a proof test. Without K5
   it fails. A relay without cross-monitoring (the check's counter-example) is still safe
   on any single fault with a two-loop laser, but no stuck contact is detected, so a second fault can defeat it;
   with a one-loop laser it fails. The relays are rated PL e (Category 4), but the chain isn't: with every switch in
   one series string, ISO/TR 24119's simplified method allows at most Medium diagnostic coverage for FT-1's two
   guards (the lid and the beam tube), whether or not the lid counts as frequently used, that is opened more than
   once an hour (`pl_estimate.py`'s wear bound, 20 openings a working day, would make it so). That is enough for Category 3, which the
   gate's PL d rests on, and not for Category 4, which needs High ([Kasprzyczak 2023](https://doi.org/10.5604/01.3001.0053.9063)'s reproduction of the report's table, read
   through [Edison](edison/series-fault-masking/answer.md); neither the report nor the paper was opened here).
   One condition: the report gives None when guards are foreseeably opened together, in use or in service. If
   service takes the beam tube off with the lid open, test the beam tube's switch alone before the next build (lid
   closed, tube off: both channels must drop), or give it its own input. On its own SC10-2roe input, its stuck
   contacts are caught even when it comes off with the lid; in the series chain both are hidden
   ([`interlock-bought.txt`](out/interlock-bought.txt), "Own inputs").

   **The gate's PL d for the lid function isn't shown yet: the laser's loops are unrated**
   ([`pl-estimate.md`](out/pl-estimate.md), from [`pl_estimate.py`](pl_estimate.py), with the method of the
   [IFA's guide to ISO 13849-1](https://publikationen.dguv.de/widgets/pdf/download/article/4150); the standard
   itself wasn't read). The gate takes `achieved_pl = "d"` as the designer's estimate. The lid switch reaches PL d
   (Category 3; MTTFD capped at 100 years from IDEM's B10D of at least 1.5 million operations; Medium coverage) and
   the relay PL e. But what stops emission is the YLR's two interlock loops, and no IPG document found gives their
   category, PL or reliability. Two loops into one device count as two channels only if its maker says so, and a
   function's PL is limited by its weakest subsystem, so the function's PL is unknown. Two ways to PL d:
   - ask IPG with the order for the loops' category and PFHD ([`CTL-OUT-IPG`](options.csv), $0);
   - or put two contactors in series in the laser's supply (120 V, or 208 V in plan C), opened by the relay's
     third safety output, with their mirror contacts in its feedback loop, so a welded one blocks the next reset
     ([`CTL-OUT-2K`](options.csv): two Schneider LC1D09BD at $128.43 each, 264 at Digi-Key, plus a small box on
     the laser's cord, about $357 and 4.5 h, estimates). This is the contactor stage of the IFA's Examples 17 and
     18 (and the mains contactor of its Example 10), and a published two-contactor case reaches PL d
     ([Poisson et al. 2016](https://doi.org/10.1016/j.ress.2016.07.016), found through
     [Edison](edison/laser-interlock-output/answer.md); the paper wasn't opened). It makes the PL independent of
     the laser, for one-loop lasers too, though with one loop a welded relay output 1 or 2 goes undetected, so that
     build needs a proof test. Edison also found no fiber-laser maker's PL declaration for an interlock, which
     isn't evidence that none exists. The bought-chain check covers it: with the
     YLR's two loops and the LG5925, SC10-2roe or PNOZ s4, all 1,048,576 transitions pass and all 19 single faults
     are safe and detected, welded contactors included ([`interlock-bought.txt`](out/interlock-bought.txt)). It needs a relay with a third safety output
     (the LG5925, the PNOZ s4 or the SC10-2roe; the G9SE-201's two drive the loops), and the laser restarts after
     each lid opening, so ask IPG first. Neither row is in the bundles' totals.
7. **Software: the YLR-300-AC driver is written and tested against a simulated unit.**
   [`ftctl/hw/ylr_ac.py`](../../fast-track/control/ftctl/hw/ylr_ac.py) talks to the laser over RS-232
   (57,600 8N1) or Ethernet (TCP 10001), with power set by the scan card's analog output (as drawn) or by serial
   setpoint. It refuses setpoints below the unit's floor (RNC) and checks that emission really came on. Its
   simulated unit includes the key switch, the interlock and the 3 s start-up.
   - `python -m ftctl simulate --laser ylr-300-ac` runs the as-drawn program. Its highest power, 255 W, is 85 % of
     300 W.
   - `--laser ylr-200-ac` is refused, because the program needs 255 W.
   - The process run's fastest AlSi10Mg set ([issue #390](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/390))
     needs **297 W, 99 % of the laser**, with the optics as drawn. The check passes it with a warning (over 95 %).
     It now checks against the lower of the rating and the top of the measured calibration. So once a used unit
     is measured at, say, 285 W at 100 %, a 297 W program is refused instead of quietly running at 285 W.
     **Measure the output at 100 % at S2, into the dump in the closed box** (2026-12-13: nothing fires above the
     guide laser with the box open), and put it in `config.Laser.calibration`.
   - **125 ftctl tests pass**, 27 of them new.

   What each other option needs ([`CTL-SW-*`](options.csv),
   [`ftctl/lasers.py`](../../fast-track/control/ftctl/lasers.py); all hours are estimates):

   | Laser | ftctl backend | Laser interface hours (software part) |
   |---|---|---:|
   | YLR-300-AC, YLR-200-AC, YLR-500-AC | `ylr_ac.IpgYlrAc` (this run) | 14.8 (4) |
   | YLR-400-SM-EOS (the plan before Dec 11) | `ipg.IpgYlr` (exists) | 16.4 (4) |
   | YLM-AC + 48 V supply | none yet; probably the YLR command set (confirm) | 25.2 (12) |
   | SPI redPOWER QUBE AC | a new driver; SPI's interface manual was not read | 40.3 (28) |
   | JPT CW, Raycus RFL-C (48 V modules) | analog only, on the I/O node, plus K5 | 28.9 (16) |

   | Scan card | ftctl | Software hours (in the card's row) |
   |---|---|---:|
   | RTC4 | `hw/rtc4.py` exists | 4 |
   | RTC5 + XY2-100 converter | `hw/rtc5.py` exists | 4 |
   | Open XY2-100 board (Teensy) | firmware, a host protocol and a backend | 140 |
   | JCZ marking board | a new backend from the open galvo-plotter work | 40 |

   The bed run's stage options ([`CTL-SW-STAGE-*`](options.csv); hours are estimates, ftctl's side only):

   | Stages (bed run's rows) | ftctl | Software hours | Circuit B |
   |---|---|---:|---|
   | Zaber X-VSR20A piston, X-LSM100B/150B recoater (BR-Z-VSR20*, BR-RS-LSM*) | `hw/zaber.py` exists | 0 | as drawn |
   | Thorlabs MTS50/M-Z8 with KDC101 (BR-Z-MTS50) | a new `Axis` over Thorlabs' APT protocol | 8 (4-16) | about +1 A: the KPS201 wall supply needs an outlet in the cabinet |
   | MISUMI LX with a stepper (BR-Z-LX, BR-RS-LX) | a new `Axis` for the stepper driver | 12 (6-24) | -2.5 A without the Zaber supply, plus a stepper supply |

   **Check these when the YLR-300-AC arrives**, before the driver drives it:
   - its serial port or IP address;
   - which key-switch position allows EMON over RS-232 or Ethernet (the 24-pin guide and a public mock disagree);
   - its analog input's range (config.Laser assumes 1-10 V = 10-100 %);
   - its interlock pinout and loop count;
   - which STA bit shows an open interlock (the simulated unit uses bit 11, power supply off).
8. **BYU hours: about 106 h as drawn** (63-181 h, estimates from [`hours.py`](hours.py): 429 conductor ends, 78 I/O
   points, devices, cables and software).

   | Subsystem | Expected (h) |
   |---|---:|
   | Panel | 19.6 |
   | I/O node | 31.5 |
   | Safety chain | 15.0 |
   | Heaters | 9.0 |
   | Laser | 14.8 |
   | Scan | 7.3 |
   | PC | 8.4 |

   Changes from as drawn (expected, whole design): premade cables −7 h, a UL 508A panel shop −25 h (but 3-6 weeks),
   a CLICK PLC +14 h, an open XY2-100 board +139 h. Of the cabinet task's 82 h, premade cables save 5 h and the panel
   shop 21 h. Neither `fab/` nor `flat/` gives wiring hours, so every figure here is an
   estimate.

   An Edison literature check ([`edison/wiring-hours-and-fla/`](edison/wiring-hours-and-fla/answer.md)) found one published per-wire figure: 4.4 min to install a
   two-ended wire by hand in a production cabinet shop ([Brisse et al. 2025](https://doi.org/10.1007/978-3-031-93891-7_37);
   [Fröhlig et al. 2025](https://doi.org/10.1016/j.procir.2025.02.193)). This model's 4.2 min per conductor end is
   8.4 min per two-ended wire, 1.9× that. Edison judged the expected case defensible for a first-of-a-kind university build, but the old low case
   (1.1×) too optimistic, so the low rate is now 1.5× (3.3 min per end). No published figure exists for devices, I/O
   checkout or commissioning.

## Day 0: what to ask and order

Ask Facilities (one request, by Dec 14):
1. Is 1PA-12 free, or is the MX120 still coming? If it is coming, will 1PA-12 be rebuilt to the 35 A its maker
   asks for? (And ask the laser's seller for a photo of its label: the input current decides whether the PC can
   share its circuit, at 11.5 A or less, and whether the cooling run's recirculator can, at 10.4 A or less.)
2. Is 1PA-3,5's Type F receptacle installed and unused? What is its breaker, and is panel 1PA 208Y/120 V?
3. May the cabinet use 1PA-10 or 1PA-14 until its instrument arrives?
4. Revise R4939 for a new 120 V 20 A circuit for the cabinet. It takes 2-8 weeks, so ask now even if a borrowed
   circuit comes first.
5. Do they want the cabinet built and labeled to UL 508A, or a field evaluation (NFPA 791) of the machine? The safety
   run's gate has the field evaluation as a need before powder.
6. Only if the FT-1V vacuum cube is chosen: may its 7 A pump use the counter circuit 1PA-20, with up to 11.5 A there in
   all?
7. If the cooling run's CW-5000DI recirculator is bought: may it share 1PA-12 with the laser (14.4 A), with the PC and
   monitor on 1PA-20? On plan C it would go on 1PA-20 itself (10.1 A with the PC and monitor), where a GFCI trip
   stops the build.
8. Can Facilities (or a department) lend a 500 V insulation tester with a 200 mA bond test for the machine's test
   record? The gate's baseline accepts the assembled machine as custom equipment with test data BYU keeps (OSHA
   1910.399; its TEST_DATA need), which takes about 3 h (estimate). If no one can lend one, a Fluke 1507 is $809.25
   at TEquipment, in stock ([`EL-TEST-RECORD`](options.csv)); it isn't in the bundles' totals.

Ask IPG with the laser's order: what are the ISO 13849-1 category and PFHD (or PL) of the YLR-300-AC's two interlock
loops, and may its mains be cut at each lid opening? Without a rating, the lid function's PL d needs the contactor
stage ([`CTL-OUT-2K`](options.csv)) and a relay with a third safety output.

Order from stock on day 0:
- the cabinet's parts, with the enclosure from AutomationDirect;
- the right-sized supplies (EL-PSU-RIGHT, or EL-PSU-RIGHT-DIN if the rail layout is to stay as drawn), with one
  HRP-300-48 in place of the two 15 V supplies if the process run's LO-HEAD-08 head is chosen (EL-PSU-HEAD-48V);
- the Dold LG5925 and the station, rather than the G9SE-201: it has the third safety output the contactor stage
  needs if IPG gives no rating, and with the IDEM switches the staged bundle comes to $5,708 instead of $5,940, with
  the same dates ([`controls-schedule.md`](out/controls-schedule.md));
- the IDEM INCH-3-223001 switches and keys (or the D4NS, the same wiring);
- the MCC HATs (Digi-Key had 49 MCC 128s);
- a 12 AWG cord with a 5-20P;
- two plug lockouts.

Use a lab spare PC, or buy one at a store. Don't order the base Dell: ordered today it arrives Jan 12 (about Jan 14 from a
Dec 14 order, estimate), which puts first coupons at Jan 27.

Add "control cabinet built and checked" to `flat/`'s schedule. Start it when the panel parts arrive (about Dec 21),
and do the FT-0 part first: the panel, the heaters and the I/O for O₂, pressure and the argon valves (about 38 h).
The back panel can be wired on the bench before the box arrives.

## NFPA 70 (2023 NEC) points Facilities would check

The full table is in [`power-budget.md`](out/power-budget.md#nfpa-70-2023-nec-points).

| Topic | NEC | Point |
|---|---|---|
| Continuous load | 210.19, 210.20(A) | A build runs 2-11 h, so held load (3 h or more) must stay at or under 80 % of the breaker |
| One cord-and-plug load | 210.23(B)(1), Table 210.21(B)(2), 409.20 | 16 A on a 20 A circuit, counted from rated input currents, not a measured load |
| Fastened in place | 210.23(B)(2) | A laser or cabinet bolted in place, on a circuit that also feeds plug-in equipment, may take only 10 A |
| Receptacle | 210.21(B)(1) | A single receptacle on an individual circuit is rated for the circuit: 5-20R |
| Cords | 400.5, 400.10, 400.12, 240.5 | 12 AWG; never fixed wiring; no extension cords |
| Approval | 110.2, 110.3(B); OSHA 1910.303(a), 1910.399 | Nothing assembled is listed. Facilities may ask for UL 508A or a field evaluation; OSHA also accepts custom equipment with test data BYU keeps (bond continuity, insulation at 500 VDC, functional tests: [`EL-TEST-RECORD`](options.csv)) |
| Markings | 409.110, 670.3 | Voltage, full-load current, short-circuit rating (10 kA from the FAZ breakers), enclosure type |
| Disconnect | 110.22; OSHA 1910.147(a)(2)(iii) | The plug, under a plug lockout; the laser's receptacle marked as its disconnect |
| Working space | 110.26(A) | 3 ft in front of the cabinet if it is serviced live |
| Grounding | 250.114, 250.138 | Through each cord; cabinet, box, frame and stages bonded |
| GFCI | 210.8(B) | Keep the cabinet and laser off GFCI circuits. In plan C the PC and monitor are on 1PA-20, where a nuisance trip stops the supervisor but not the hardware chain. The cooling run's recirculator, if it goes there too (plan C, or a laser label over 10.4 A), stops the build when 1PA-20 trips, through the cooling string |
| Hazardous location | 500, 502 | Aluminum powder is Class II Group E dust; the laser, cabinet and PC stay outside any classified area |
| Inrush | 240 (coordination) | About 170 A cold start as drawn, 210 A right-sized: switch Q1-Q4 on in turn (this also protects the panel's breaker) |

## For the optimizer and the synthesis

- **Circuit plans.** The front uses plan C. [`EL-CIRC-BORROW`](options.csv) also needs no new circuit, costs
  nothing and needs only CIRCUIT_CONFIRM (4 / 7 / 14 days, against C's 7 / 14 / 28 for the receptacle change). It
  is temporary: a new circuit ([`EL-CIRC-A-PC`](options.csv)) has to follow. Plan C puts the PC and monitor (4.5 A)
  on the counter circuit 1PA-20 ([`EL-CIRC-C`](options.csv)), which `gatelink.py`'s plan C (at `6069ad85`) leaves
  out; it passes, but Facilities confirms that circuit too.
- **The cabinet build** should be a task in the weeks model. Neither `flat/` nor the lean network the optimizer's
  weeks come from (`lean_cost.BUILD_TASKS`) has one; "S2 interlocks wired and proven" covers only the safety part.
  - Duration: 82 h of BYU work (50-139 h) divided by the crew's hours. About 38 h of it (25-64 h) comes before
    FT-0's purge and heat, and the rest before FT-1 re-commission.
  - Start: when the panel parts arrive, about 7 calendar days after ordering (working day 5).
  - Crew: three people on the cabinet beside the schedule's two reach first coupons on Jan 8 (the 3-week goal); two
    reach Jan 11-12 (`crew_sensitivity` in `controls-schedule.json`).
  - The field evaluation can only start once the cabinet is done.
  - Machine-readable figures: [`out/controls-schedule.json`](out/controls-schedule.json).
- **Laser integration hours** are in the `CTL-SW-*` rows (14.8 h for the YLR-AC series).
- **Totals per bundle** (cost low / expected / high, the same without the safety run's overlapping parts, BYU hours)
  are in [`controls-schedule.md`](out/controls-schedule.md) and `controls-schedule.json` (`bundle_cost`).
- **Circuit B's current.** Use 12.9 A: the right-sized cabinet alone, with the PC and monitor (4.5 A) on the
  laser's circuit ([`EL-PSU-RIGHT`](options.csv)), or 15.2 A for the all-DIN-rail set
  ([`EL-PSU-RIGHT-DIN`](options.csv)). With the PC and monitor beside it, the right-sized cabinet is 17.4 A, which
  fails. The optimizer adds EL-PSU-RIGHT's cost and now 2 h of BYU work to each design. The 15.2 A in the gate's
  baseline and the optimizer's `gatelink.py` is mostly peak load, not rated input (item 2). It passes ELE-01, and
  so does 12.9 A, so no front point changes as long as the PC and monitor sit with the laser. The same loads by
  nameplate (24.6 A as drawn, 17.4 A right-sized) fail it. The 120 V study's "30 A shared with B: just fits (24.0 of
  24 A)" is 8.8 + 17.4 = 26.2 A by nameplate, which is over. On a 35 A circuit it still fits (26.2 of 28 A).
- **The commercial run's comparison.** It costs each bought machine's electrical work "beyond the existing 120 V
  circuit FT-1 assumes". FT-1 needs two 20 A circuits (item 1), so its own electrical row belongs in the comparison
  too: $0 with borrowed circuits or plan C's receptacle change, or a new circuit ([`EL-CIRC-*`](options.csv)).
- **The lid function's PL d** (the gate's `achieved_pl`, every design's) rests on the YLR's two interlock loops,
  which no IPG document found rates (item 6, [`pl-estimate.md`](out/pl-estimate.md)). Ask IPG with the order
  ([`CTL-OUT-IPG`](options.csv)). If IPG gives no rating, add the contactor stage ([`CTL-OUT-2K`](options.csv),
  about $357 and 4.5 h, estimates) with a relay that has a third safety output: the safety run's cheaper LG5925
  has one, as do the PNOZ s4 and the SC10-2roe; the G9SE-201 as drawn doesn't. So order the LG5925 on day 0.
  The safety run's own rule for bought machines points the same way: a maker's chain counts only if the maker states
  its PL and category in writing, and FT-1's chain ends in the YLR's loops, which IPG hasn't rated. The same applies to every assembled design with a bought laser whose
  maker doesn't rate its interlock.
- **The laser runs near its limit.** The process run's fastest AlSi10Mg set needs 297 W, 99 % of the
  YLR-300-AC (item 7). The laser's own circuit (13.3 A with the PC and monitor) doesn't change with the set.
- **The process run's air-cooled head** (LO-HEAD-08, intelliSCAN III 20) needs a 30 or 48 V supply in place of
  ±15 V. One HRP-300-48 does it, and the circuits don't change ([`EL-PSU-HEAD-48V`](options.csv): cabinet 13.0 A
  right-sized). Its card build has to match the card (XY2-100 Enhanced for the RTC4, per the process run).
- **The cooling run's recirculator** (PR #417's CW-5000DI for the scan head and the beam dump, up to 5.6 A at 110 V)
  fits beside the laser on 1PA-12 only with the PC and monitor on 1PA-20 ([`EL-CIRC-BORROW-RECIRC`](options.csv),
  item 1); the process run asks Facilities the same question. On plan C ([`EL-CIRC-C`](options.csv)) the PC and
  monitor are already on 1PA-20, and the recirculator joins them there (10.1 A), but then FT-1V's 7 A pump no
  longer fits (17.1 A), and a GFCI trip on 1PA-20 stops the build through the cooling string.
- **The cooling run's K5** (its §2.5) puts a force-guided relay, held by its flow, level, temperature and leak
  string, in series in the safety relay's two input channels. Checked as an eighth device
  ([`interlock_cooling.py`](interlock_cooling.py) → [`interlock-cooling.txt`](out/interlock-cooling.txt)): the
  four relays that pass the bought chain (LG5925, G9SE-201, PNOZ s4, SC10-2roe) each pass all 4,194,304 transitions
  with the YLR's two loops, and all 18 single faults are safe and caught when the faulty device opens alone. A stuck K5 contact is caught only that way, though: 254 of the
  255 demands (every set of devices opened together) leave it undetected, so only a cooling trip with everything
  else closed finds it. Trip the cooling string by itself at each proof test. Like the E-stop, key and bimetal
  switches, it isn't a guard in the ISO/TR 24119 count. K5 and K6 already name the contactors in the laser's supply
  (item 6's contactor stage, `CTL-OUT-2K`, and the control README's one-loop case), so the cooling relay needs a
  new name. Wiring the cooling string (the relay, the flow and level switches, the alarms and the leak detector)
  isn't in `hours.py`'s safety-chain count or in `flat/`'s "S2 interlocks wired and proven" task, and the cooling
  run gives no hours for it.
- **The chamber run's glovebox** (CH-12) adds three tongue switches to the series chain: the viewing window's steel
  cover and the two glove-port caps. Checked with ten devices (20 contacts;
  [`interlock_run.py`](interlock_run.py) → [`interlock-bought.txt`](out/interlock-bought.txt)): the G9SE-201 and the
  LG5925 each pass all **67,108,864** transitions with the YLR's two loops. All 22 single faults are safe and are
  caught when the faulty device opens alone. But if both caps come off together, a stuck contact in either is
  never caught. That is the series-chain fault masking of [ISO/TR 24119](https://www.iso.org/standard/63160.html),
  and the reason FT-1 has one lid switch, not two. The report's simplified method ([Kasprzyczak 2023](https://doi.org/10.5604/01.3001.0053.9063)'s reproduction, read
  through [Edison](edison/series-fault-masking/answer.md)) caps a series chain's diagnostic coverage by its number of guards. With none opened more than once
  an hour, 2-4 guards give at most Medium and 5-30 give Low. With one guard opened more often, one more guard
  gives Medium and 2-4 more give Low. Guards foreseeably opened together give None. The
  E-stop, key and bimetal switches aren't guards in this count. So FT-1 as drawn (two guards) gets Medium, and
  the glovebox (five) gets Low, or None with the caps opened together. Category 3 needs at least Low, so with the
  caps opened together the guard function no longer supports the gate's PL d. The chamber run's pick is CH-16,
  not the glovebox, so this matters only if the synthesis picks CH-12. These are the fixes, strongest first:
  - one interlocked door over the window and both ports, so the three become one guard (the chamber run's call);
  - their own inputs: on the SC10-2roe ([`CTL-SAFE-SC10`](options.csv), 10 input terminals), the window cover and
    each cap on its own two-channel input, with the rest of the chain on a fourth (8 of the 10 terminals, plus one
    for the reset button; Banner rates a two-terminal two-channel input up to Category 3). The controller then checks
    each input's two channels separately, which is the measure Edison's sources describe. Checked
    ([`interlock_run.py`](interlock_run.py) `own_inputs`, with each input's latch from Banner's manual): all 22
    single faults are safe, and none is hidden when the caps, or the cover and both caps, come off together;
  - weakest: take the caps off one at a time and add the cover and both caps to the daily proof test
    (`commission.chain_proof_test`'s device list). Edison notes that a written rule doesn't make opening them
    together unforeseeable.

  Separate relays for the caps, their outputs in series in the laser's loops, are not on the list. Worked through
  by hand with the model's rules, caps opened together still hide a short across one cap relay's output, since the
  other cap relay opens the same loops. So that wiring would need its own check.

  Edison found nothing published that accepts or rules out bimetal switches in the guards' series chain, and
  suggests giving thermal detection its own observable input (its engineering advice, not a source's rule). The
  safety run decides; its gate notes masking only through the daily proof test.
- **The safety run's fixes** that the optimizer adds to every design change little here. The OX-6's horn/strobe
  (SAF-O2-STROBE) is a few watts at 24 V on the OX-6's relay. The beam-catch strip's extra switch (SAF-BEAMCATCH) is
  one more contact in the series chain, which the interlock check already covers. As a third guard it keeps Medium
  coverage if the lid is opened less than once an hour; if the lid is opened more often, coverage drops to Low,
  which still supports PL d at Category 3 (the IFA's Examples 17 and 18 reach PL d with Low coverage). Wiring both
  is about 1 h (estimate).
- **The safety run's cheaper relay and switches.** Its cheapest set swaps the G9SE-201 for a Dold LG5925 and the
  D4NS-2CF for IDEM INCH-3-223001 switches, and asks this run to agree. It does:
  [`CTL-SAFE-LG5925`](options.csv) passes the interlock check, with its latch taken from Dold's instructions. The
  INCH-3's two positive-opening NC contacts take the D4NS's place one for one
  ([`CTL-ILK-INCH`](options.csv)). The wiring drawings change only in part numbers and terminal labels. Set the
  LG5925's switch S2 to manual start. With both, the staged bundle costs $5,708 instead of $5,940, with the same dates
  and +0.2 h ([`controls-schedule.md`](out/controls-schedule.md)).
- **Same parts as the safety run's rows:** count them once. The `same_parts_as_safety_run` field in
  `function_metrics` names the matching row.

## Methods

- **Power budget** ([`power_budget.py`](power_budget.py)): FT-1's `electrical.json` loads; Mean Well's data sheets
  for every supply's efficiency, power factor, input current and inrush; IPG's and other makers' data sheets for the
  lasers (via `sourcing/2026-12-11-120v-lasers.md`); CB 154's circuits from R4939 sheet E1.0
  ([`cb154-facility.md`](../../fast-track/day0/cb154-facility.md)). The PC's 3.0 A is the Dell's rated input
  (owner's manual). The monitor's 1.5 A is Dell's rating for a common 24 in. monitor (the
  P2425H family's user guide, [`reads.csv`](reads.csv) `dell_p2425h_ug`); the lab's own monitor's label governs. The YLR-300-AC's 8.8 A is GoPhotonics' 1,000 W input at
  power factor 0.95, because IPG publishes no input current.
- **Safety gate.** Each row that changes something the gate models is merged onto `gate.baseline()` with
  `gate.with_changes()` and checked with `gate.check()`. The gate is the safety run's
  (`claude/pareto-safety-20261212`, `desktop-lpbf/pareto/safety/gate.py` 1.15 at `c261bff3`), and
  [`out/gate-results.json`](out/gate-results.json) keeps every call. Every gate version this run used (1.0, 1.4, 1.5
  and 1.7 to 1.15; 1.1-1.3 and 1.6 came out between its runs and weren't run) gave the same passes and failures on the
  rows then present (`out/gate-results.json` at earlier commits keeps each run, e.g. 1.10 at `9636a605`); the two rows
  added after 1.10 were checked only with the later versions: `EL-PSU-HEAD-48V` with 1.11 to 1.15,
  `EL-CIRC-BORROW-RECIRC` with 1.13 to 1.15. 1.8 also wants each circuit's receptacle rating and its E1.0 assignment,
  1.9 a lockable disconnect for a hardwired circuit, and 1.10 Facilities' confirmation for a new circuit that E1.0
  assigns to an instrument; every circuit here gives its receptacle rating and E1.0 assignment and is cord-and-plug,
  and no new circuit here is one E1.0 assigns, so each passes on the numbers, not on a default. 1.11 changes the
  powder-name checks, GAS-06's nitrogen rule and LAS-05's duplicate check; these rows reach GAS-06 only through its
  ppm-O₂ clauses, which didn't change, and touch neither of the others. 1.12 credits a non-reactive powder only by a
  closed list of names, and no rule changed; no row here sets the powder, and every call came out as under 1.11. 1.13
  rates panels and windows with EN 12254's beam-size factor; no row here puts a rated panel or window in the beam, and
  every call came out as under 1.12. 1.14 narrows the powder list and refuses a rating tested with a beam under 1 mm;
  no row here sets either, and every call came out as under 1.13. 1.15 makes a stated panel rating restate its test
  beam; no row here states one, and every call came out as under 1.14. The gate takes a relay's PL from its maker and
  has no field for cross-monitoring, so the LG5924 passes it and is marked as failing here instead (item 6).
  `schedule.py` also merges each bundle's rows into one design and checks that, over every area. All ten bundles pass
  ([`controls-schedule.md`](out/controls-schedule.md)), on the gate baseline's `achieved_pl = "d"`, which item 6 shows
  isn't established until IPG rates the laser's loops or the contactor stage goes in.
- **Reads** ([`reads.csv`](reads.csv)): opened pages (WebFetch), the lab Pi rig (headed Chrome through a lab Pi) for
  sites that block the runner, and a price agent. The `how` column says which. Sites that blocked or needed an
  account were stopped at once, without retrying: eBay (403, even through the rig, so its listings were read on
  PicClick's eBay mirror through the rig; PicClick returns 403 to the runner itself), Digi-Key (a bot check through
  the rig), Jameco, Zoro, CDW, TrustedParts, TRC Electronics (429) and Avnet (400). No quotes were requested and nothing was added to a cart.
- **Hours** ([`hours.py`](hours.py)): per-subsystem counts of conductor ends, devices, cables and I/O points from
  FT-1's drawings, times rates (3.3 / 4.2 / 7.2 min per end; 6 / 12 / 18 min per device; 30 / 60 / 90 min per
  hand-made cable; 5 / 9 / 15 min per I/O point checked), plus fixed tasks and software. Each option changes some
  counts.
- **Schedule check** ([`schedule.py`](schedule.py)): `flat/`'s expected schedule (2 people) and its holidays.
  - Circuits are ready at the order day plus the plan's lead.
  - Parts are ready at the longest lead among the parts the panel is built from. The O₂ analyzer, scan card and
    switches plug in at the end.
  - The cabinet is ready when the parts are in plus the hours divided by (people × 6 productive h a day), in working
    days (estimates).
- **Interlock check** ([`interlock_bought.py`](../../fast-track/control/ftctl/interlock_bought.py)): a contact-level
  model of the bought chain. It covers 7 devices × 2 channels (from FT-1's interlock drawing, which has two lid
  switches, lid A and lid B; the CAD has one lid switch and one on the beam tube. One switch fewer in series only
  removes behaviors and masking, so the model is a conservative superset and its passes hold for one lid switch), the relay's monitoring and latch, the laser's
  loops, and the two-contactor stage on a third safety output (K5 and K6 with their mirror contacts in the relay's
  feedback loop, checked only with relays that have that output). From every reachable state (4), it tries every combination of the 14 contacts (2^14) with every combination
  of RESET, START, EMON and LASERON (16). It also injects every single fault: each contact stuck closed and each
  relay output welded. The glovebox run repeats this with 10 devices (2^20 contact states, 67,108,864 transitions)
  and also records which faults stay hidden when devices that open together in use (the lid's switches, the two
  caps) are opened together. The own-input runs model a controller with one two-channel input per group, each with
  its own latch. They enumerate each input's channel states rather than every contact, which is exact because the
  controller sees only each input's two channel ANDs; a contact-level run on a small chain gives the same states
  and results.
- **PL estimate** ([`pl_estimate.py`](pl_estimate.py)): the lid function as input, logic and output subsystems,
  with the formulas of the IFA's report (MTTFD and T10D from B10D, the 100-year cap on each channel, symmetrizing
  the two channels, and Table 6.7 for subsystems in series, the approximation for when their PFHD values aren't
  known). Its worked Examples 17 and 18 reach PL d at Category 3 with high MTTFD and only low coverage, so medium
  coverage does at least as well. The operations per year (the lid opened up to 20 times a working day) and the
  contactors' durability are estimates, and neither changes the PL: MTTFD stays high up to about 2,000 lid
  openings a working day. Past about 300 openings a day, or for contactors rated below about 50,000 operations,
  the part only needs replacing at T10D. Edison checked the
  approach ([`edison/laser-interlock-output/`](edison/laser-interlock-output/answer.md), task c4e35751).
- **Driver** ([`ylr_ac.py`](../../fast-track/control/ftctl/hw/ylr_ac.py),
  [`test_ylr_ac.py`](../../fast-track/control/tests/test_ylr_ac.py)). The interfaces come from IPG's YLR data sheet
  (rev 2/26) and the YLR-series command set already in `ftctl/hw/ipg.py`. The TCP port is the one two MIT-licensed
  public drivers use. Behavior details come from a public mock that has no license: facts only, and no code taken.

## Limits

- **The nameplate reading is mine, and Edison agrees.** The NEC and UL 508A count a panel's rated input currents,
  not a measured load: NEC 409.20 sizes a control panel's supply from the sum of its loads' full-load ratings, and
  NFPA 79 marks a power supply by its input rating. Edison's sources for this are grey literature (a UL 508A SCCR
  guide and a thesis), not the standards themselves, which are paywalled. Facilities decides. If they accept a
  measured load, the as-drawn supplies fit and `EL-PSU-RIGHT` becomes optional; it is cheap, so the recommendation
  stands.
- **Inrush.** The 170 A (as drawn) and 210 A (right-sized) figures are sums of data-sheet peaks; the PC would add
  about 30 A on the same circuit (estimate). No breaker trip curve was modeled. US plug-in
  breakers (QO, BR) are UL 489 breakers with maker-specific trip curves, so about 200 A for under 1 ms is a credible
  nuisance trip but not a certain one ([Collin and Djokic 2024](https://doi.org/10.24084/repqj08.503), via Edison).
  Staged switch-on also protects the panel's breaker; a D-curve Q1 protects only the cabinet's own.
- **The cabinet fit is a 2-D check** ([`cabinet_fit.py`](cabinet_fit.py)). It uses the CAD's rail and duct
  positions and the catalog's device profiles, not a CAD run (cadquery isn't installed here). The SDR-480 and
  SDR-120 take the SDR-240's clip position, since they share its 125.2 mm housing height. `EL-PSU-RIGHT`'s enclosed
  HRP-150s aren't laid out, and the HDR supplies' own clearance rule wasn't read.
- **Neither borrowed circuit is confirmed.** Sheet E1.0 assigns 1PA-10 and 1PA-14 to the tensile tester and the
  particle sizer. Borrowing one works only if its instrument isn't installed yet, and only until it is.
- **The used listings were read on PicClick's mirror, not on eBay itself**, because eBay blocks this runner and the
  rig: the AO 3000's by this run (11:24Z), the RTC4's by the process run (10:34Z). PicClick doesn't show the picked
  AO 3000's shipping, so the Dec 11 figure is kept.
- **The panel shop's cost and lead are estimates.** The rules forbid asking for a quote.
- **Every hours figure is an estimate.** So are the 6 productive hours a day and the knock-on to first coupons.
  `schedule.py` doesn't level the crew; it gives a parts-limited date and a same-crew date.
- **RTC4 on Windows 11 is untested here.** SCANLAB's readme doesn't list Windows 11, and no RTC4 was run on any
  PC; `ftctl`'s RTC4 backend has only been checked against SCANLAB's header (`RTC4expl.h`).
- **The YLR-300-AC's manual is not public.** The driver follows the YLR-series command set, and the arrival checks
  above list what to confirm on the unit.
- **ISO/TR 24119 itself wasn't read.** Its guard-count table comes from [Kasprzyczak 2023](https://doi.org/10.5604/01.3001.0053.9063), quoted through [Edison](edison/series-fault-masking/answer.md); the paper's
  site needs JavaScript and the BIS copy of the report returns 404. For the Category 3 and 4 coverage limits Edison
  cites the BGIA/IFA report on ISO 13849, which it indexes only as "Safety-related block diagram and FMEA" (2009).
  The coverage figures are maxima from the simplified method.
- **The PL estimate uses the IFA's guide, not ISO 13849-1 itself**, and its bar chart only as the guide's worked
  examples show it. Omron's D4NS sheet was blocked (HTTP 403), so the estimate uses the IDEM INCH-3's B10D; the
  D4NS needs its own. The 65 CCF points and the fault exclusion for the switch's one actuator are requirements on
  the build, not checked here.
- **The 100 × 100 and 120 × 120 mm plates are scaled by area** from the T3 plate's heaters (estimates).

## Files

| File | What |
|---|---|
| [`options.csv`](options.csv) ← [`options.py`](options.py) | the 94 rows; `out/gate-results.json` has each gate call |
| [`power_budget.py`](power_budget.py) → [`out/power-budget.md`](out/power-budget.md), `.json` | currents per circuit, heater supplies per plate, plans per laser, NFPA 70 points |
| [`reads.csv`](reads.csv) | every price and lead time read, with URL, UTC time and how it was read |
| [`hours.py`](hours.py) | BYU hours per subsystem and option (estimates) |
| [`schedule.py`](schedule.py) → [`out/controls-schedule.md`](out/controls-schedule.md), `.json` | controls and circuits against `flat/`'s dates |
| [`interlock_run.py`](interlock_run.py) → [`out/interlock-bought.txt`](out/interlock-bought.txt), `.json` | the bought chain's check (also `python -m ftctl interlock --bought`), the glovebox's, and the own-input fixes on the SC10-2roe |
| [`interlock_cooling.py`](interlock_cooling.py) → [`out/interlock-cooling.txt`](out/interlock-cooling.txt), `.json` | the cooling run's K5 as an eighth device in the bought chain (the four passing relays, 2 loops) |
| [`pl_estimate.py`](pl_estimate.py) → [`out/pl-estimate.md`](out/pl-estimate.md), `.json` | the lid function's PL by subsystem (ISO 13849-1, IFA method); `options.py` runs it |
| [`cabinet_fit.py`](cabinet_fit.py) → [`out/cabinet-fit.md`](out/cabinet-fit.md), `.json` | the DIN-rail supplies' ventilation clearance on the back panel (2-D, from the CAD's numbers) |
| [`out/lasers.txt`](out/lasers.txt) | the laser presets and what each needs (`python -m ftctl lasers`) |
| [`edison/`](edison/) | three Edison rubber-duck queries with their answers and every artifact: wiring hours and a panel's full-load current (`wiring-hours-and-fla/`), series fault masking (`series-fault-masking/`), and crediting the laser's interlock loops as the output stage (`laser-interlock-output/`) |
| `../../fast-track/control/ftctl/hw/ylr_ac.py`, `ftctl/lasers.py`, `ftctl/interlock_bought.py`, `tests/test_ylr_ac.py`, `tests/test_interlock_bought.py` | the software, additive to `ftctl` |

Rebuild: `python3 interlock_run.py && python3 interlock_cooling.py && python3 cabinet_fit.py && python3 power_budget.py && python3 options.py && python3 schedule.py &&
python3 options.py`. The second
`options.py` copies the schedule check into the rows. `options.py` reads the gate from `../safety/gate.py`, or else from the safety run's
branch.
