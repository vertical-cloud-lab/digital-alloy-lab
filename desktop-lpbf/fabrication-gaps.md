# Fabrication gaps: what the MIT "How to Make (Almost) Anything" crosswalk shows we haven't planned

For [issue #344](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/344), 2026-12-09. byu-vcl
[issue #554](https://github.com/vertical-cloud-lab/byu-vcl/issues/554) compared MIT's MAS.863 with everything the lab's
24 repos have used or considered. Its write-up,
[`docs/mit-htmaa/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/dac6b5fd0c6925a5e1cbf5edb96d49489caace7e/docs/mit-htmaa/README.md)
(byu-vcl branch `claude/issue-554-20261209-1706` at dac6b5f), ends with seven skills the lab has not used yet. Five of them,
and the FPGA half of a sixth, touch the desktop LPBF printer: no bench oscilloscope, no board made in-house and no
FPGA, no CNC milling of our own parts, no laser or waterjet cut, and no 3D scan. Its joining row (§3.8) adds one more:
TIG welding was considered, never used, and the lab has no helium leak test on record. This file applies them to
the full machine ([PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266), this branch's base) and
to FT-1 ([PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294), read at
[6b02246](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track)).

For each item: what is already decided (linked), what is missing, the cost to the nearest $500, the time, who does it,
and when it is needed against the two schedules. Prices are list prices read on 2026-12-09 from makers' and
distributors' pages, not quotes, unless a line says otherwise. Hours are estimates unless a line names their source.
Nobody was contacted.

**The schedules used below.**

- **FT-1 is built first** ([`decisions.md`](decisions.md) item 1). Its day 0 is the day its orders go out. The used IPG
  arrives in about a week (item 2) and is tested inside a 30-day return window
  ([`cost-scenarios.md`](cost-scenarios.md)). The shop's hours set its date: one person finishes FT-1's pieces on
  working day 20.7, two on day 10.6. First tracks come at 3.2-9.0 weeks, first coupons at 4.2-11.0 weeks and FT-1T3's
  first bars at 4.6-12.0 weeks
  ([FT-1 README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/README.md)).
- **The full machine follows** in the phases of [README §5](README.md#5-phased-plan): phase 2 machines the chamber and
  proves the gas loop, phase 3 is full builds, phase 4 monitoring, phase 5 closed-loop control. On
  [`route_calcs.py`](analysis/route/route_calcs.py)'s hybrid route its first leak test comes 7-12 weeks after the PO,
  and the module's honing loop sets that date ([`robot-build/manufacturing-route.md`](robot-build/manufacturing-route.md)).
  The new IPG arrives 10-12 weeks after IPG has the order, plus BYU's PO time.

## Short answers

1. **Oscilloscope.** FT-1's own arrival checks already assume a scope, a function generator, a ±15 V bench supply and a
   peak-hold clamp meter, and the lab owns none of them. The two PicoScopes in the BOMs are recorders wired into the
   machines, not bench tools. Buy a 4-channel, 12-bit, 200 MHz mixed-signal scope with 16 logic channels and a
   built-in generator, a high-voltage and a low-voltage differential probe, a DC current probe, a bench supply and a
   clamp meter:
   **about $7,000-8,000** (a budget set is about $3,500). **It goes on FT-1's day-0 order**, because the used laser's
   step response has to be measured inside its 30-day return window.
2. **Electronics to make.** One custom board: the analog front end of the FPGA closed-loop box, on a bought Red Pitaya.
   Everything else is bought (heater control, key switch, relays, sensor breakouts) and only wired. The front end is
   **53-90 h of design and test, about $2,000** with the board and the enable hardware, plus 40-80 h for the
   controller's code. It is not needed before FT-1 is running coupons: closed-loop.md runs mode 2 on coupons, then
   mode 3 on FT-1.
3. **Machining.** A desktop CNC does not pay on the full machine: a Carvera could make 33 of the 52 parts the hybrid
   sends out, but saves only **$1,200** against JLCCNC ($5,600 against US quotes) for **98-111 more lab hours**, and the
   honing loop still sets the date. As FT-1's second spindle it would finish FT-1's pieces on day **10.7 instead of
   20.7** (one person in BYU's shop, one at the Carvera), but only if it were cutting when FT-1's shop days start, and
   FT-1 was chosen today: a Carvera ordered now cuts from about working day 12-17. Ordered now, it is in time for half
   of FT-1T3's pieces (11 of 22), then for machining every tensile bar, and for fixtures. **About $6,000-7,500** with
   tooling ([`analysis/out/fabgaps/desktop_cnc.md`](analysis/out/fabgaps/desktop_cnc.md)).
4. **Sheet and cut parts.** §4 lists both machines' sheet, cut and shim parts (25 lines). SendCutSend and OSH Cut
   instant-quoted part of the full machine's sheet on 2026-11-22, and should_cost.csv estimates the rest: about $1,500,
   plus about $1,400 for the two base plates' profiles. FT-1's sheet is planned for SendCutSend but not quoted. Keep
   SendCutSend for sheet: BYU's lasers (the HBLL makerspace's and EB 117's) are for acrylic, not metal. A waterjet (EB
   117's, or CTB 108's, staff-run and billed by quote) is the in-house fallback, and the base plates need one or a
   change of material: SendCutSend's MIC-6 stops at 0.5 in., and the plates are 15 mm. The other gaps: the 1.0 mm FKM
   sheet for the windows' flat rings (the main, camera and monitoring windows) has no part number, and nothing says
   how the rings are cut (punch or knife, never a laser). **About $500.**
5. **Vacuum fabrication and leak testing.** The acceptance test exists (rate of rise, < 1e-3 mbar/min, read on the
   BOM's Pirani), but there is no helium leak detector, no acceptance number for any joint but the rod end, and nobody
   is named to weld the eight vacuum-boundary weldments. The repo's own estimates for the rod glands and a shaft-sealed
   blower are at or above the whole leak budget. §5 gives per-joint criteria, who could weld and test, and the
   commissioning sequence. **About $1,500-3,000**: a helium detector rented by the day from LACO in Salt Lake City,
   helium and a spray gun ($1,000-1,500), and a capacitance gauge ($500-1,500), because a Pirani's reading depends on
   the gas and the limit is only 25 % above the expected rise. Needed for the full machine's first leak test, 7-12 weeks after its PO.
6. **3D scanning.** The Bambu S1 comes in January, after FT-1's first-week pieces that fit its used parts (the
   scan-head plate MK-09a, needed by working day 4, fits a hurrySCAN 25 drawn from the 20/30's brochure and listing
   photos; the lens collar MK-10c by day 5), so measure those parts by hand as they arrive and scan them later for the
   record. From January it checks as-built parts, weldments and printed blanks to about 0.05-0.1 mm. It cannot check
   sealing faces (0.025-0.05 mm flatness), roughness, H7 bores or gland depths.
   **$0-2,500** (the scanner is bought; it needs a Windows PC with an NVIDIA GPU).

## Ranked: what to do first

| Rank | Do this | Why now | Cost | Who | By when |
|---|---|---|---|---|---|
| 1 | **Buy the bench set** (§1): scope with logic and generator, an HV and a low-voltage differential probe, a DC current probe, ±15 V bench supply, clamp meter | FT-1's arrival checks need it in week 1; the used laser's step response must be measured inside its 30-day return window | $7,000-8,000 | whoever places FT-1's day-0 order | FT-1 day 0 |
| 2 | **Measure FT-1's used parts as they arrive** (§6): the hurrySCAN 25's entrance face and bolt pattern, the LINOS lens's flange and thread, the laser's collimator, the box's door return and studs, by hand against the drawings MK-09a and MK-10c are cut from; scan them when the S1 comes; confirm a Windows PC with an NVIDIA GPU | the scan head is drawn from the 20/30 housing's brochure and listing photos, and the door's return is to be measured on delivery; MK-09a (scan-head flange plate, FT-1 state S1) and MK-10c (lens collar, state S2) are needed by FT-1's working days 4 and 5 ([plan](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/fab/out/plan.md)), and the S1 comes in January | $0-2,500 | the person receiving FT-1's parts | on arrival, by hand; scans in January |
| 3 | **Name the welder and the helium test for the vacuum weldments** (§5.2): ask LACO Technologies and BYU's PF Manufacturing Shop (108 CTB); settle the bin's grip fin | the module weldment is on the honing loop, the full machine's critical path; route_calcs' 2-5 day wait for a welder assumes one exists | quote needed | the full machine's lead | before the full machine's PO |
| 4 | **Put the leak-test kit in the full machine's BOM** (§5.1): a helium detector rental for 2-3 days, helium and a spray gun; a capacitance gauge for the rate of rise; the per-joint limits in the blower's (G4) quote request | the BOM has no way to find a leak, its Pirani reads the rate of rise only roughly, and G4's blower, "the largest open purchase", must be hermetic to meet the budget | $1,500-3,000 | the full machine's lead | ordered with the full machine's PO; detector booked for its first leak test |
| 5 | **Source the gasket sheet and the cutting method** (§4) | the FKM sheet for the windows' 1.0 mm flat rings has no part number, and the main and camera windows need it for phase 2's leak tests | about $500 | the full machine's lead | with the full machine's PO |
| 6 | **Decide on a desktop CNC** (§3) | too late to speed FT-1's own pieces (FT-1 was chosen today); in time for half of FT-1T3's pieces, then the tensile bars and fixtures | $6,000-7,500 | Sterling | with FT-1's day-0 orders if it is to make FT-1T3's pieces; otherwise at FT-1T3's first bars |
| 7 | **Design the closed-loop front-end board** (§2) | mode 3 is tried on FT-1 first, after mode 2 on coupons ([`closed-loop.md`](monitoring/closed-loop.md) §4.4, §7) | about $2,000 | a student with circuit design, reviewed by someone who has laid out mixed-signal boards | start at FT-1's first coupons; done by phase 5 |

## 1. An oscilloscope and the bench instruments around it

**Already decided.**

- **The closed-loop plan** ([`monitoring/closed-loop.md`](monitoring/closed-loop.md) §3.2) asks to "measure the
  YLR-500-U3's analog step response on delivery: 10-90 % steps from the controller into the beam dump, timed with a fast
  photodiode", and gives FT-1's used laser the same test inside its return window
  ([`drafts/pr294-changes.md`](drafts/pr294-changes.md) §3). Its latency chain puts the laser at 50-60 µs (NIST's
  YLR-1000-SM) in a 65-100 µs loop.
- **FT-1's arrival checks**
  ([`control/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/control/README.md)
  §5) already call for "a scope on PS Active, open each device in turn and time the drop (< 500 ms)", "scope both
  [LASERON and ANALOG OUT1] to check levels and the laser delays", "the threshold with a 0-5 V square wave from a
  function generator, the response at 1, 10 and 50 kHz", "a ±15 V bench supply limited to 0.5 A" for the 2003 scan head,
  and "inrush at first power-up with a peak-hold clamp meter". None of these instruments is in FT-1's
  [`parts.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/parts.csv)
  or the full machine's BOM.
- **The recorders.** The full machine's monitoring digitizer is a PicoScope 4444 (4 differential channels, 20 MHz,
  12-14 bit; [`monitoring-bom.csv`](monitoring-bom.csv) M1-01), all four channels taken by photodiodes A and B, the
  AE sensor and LASERON. FT-1's is a PicoScope 4824A (8 single-ended channels, 20 MHz, $2,999;
  [PR 294 comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237106058)).
  Both are wired into the machine and run by the supervisor's code.
- **What the lab has** (byu-vcl's
  [`lab-supplies.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/9c49a13/docs/lab-supplies.md), Order 1,
  ordered 2026-11-04): a Klein MM420 multimeter and a Hakko FX-888DX soldering station. The crosswalk's §3.5: "Not yet.
  An oscilloscope".
- **The vertical lab's sibling note** ([byu-vcl #555](https://github.com/vertical-cloud-lab/byu-vcl/issues/555), PR
  [#556](https://github.com/vertical-cloud-lab/byu-vcl/pull/556), open today) times its tray coupling with a Pico
  logger and says "a bench scope (about $500) would help" bring up its dock controller. The set below covers that work
  too: buy one set for the lab, not two.

**What's missing.** A bench instrument that is not part of either machine. The PicoScopes can't stand in for it: they
are the thing being debugged when the sync box, the photodiode split or the trigger is wrong; they have no logic
channels for the scan card's XY2-100 or SL2-100 lines, the FPGA box's I/O or the interlock chain; they are 20 MHz; and
the 4824A's inputs are single-ended and ground-referenced, so they can't measure across the heater's 24 V switching
or at the laser's analog input on its own ground without a differential probe, and must never touch the mains side.

**What it has to do.**

| Need | Why | Spec |
|---|---|---|
| Bandwidth | the slowest thing is the laser (50-60 µs), but the FPGA box's I/O runs on a 125 MHz clock and its edges are 1-3 ns; XY2-100 is a 2 MHz clock | ≥ 100 MHz; 200 MHz to time the FPGA box's edges |
| Channels | ANALOG OUT1, a fast photodiode, LASERON and the gate at once, plus a scan-card bus or the class bits | 4 analog + 16 digital (an MSO) |
| Resolution | 10-90 % of a 0-10 V step, the power clamp's limit to ±20 mV, the 10-bit RTC4 output's 10 mV steps | 12-bit ADC |
| Memory | a 1-2 s layer's vectors at 10 MS/s, or 10 ms at 1 GS/s; then many vector starts overlaid | ≥ 50 Mpts a channel, with segmented capture |
| Triggering on laser modulation | LASERON or the gate's edge, with a delay to the photodiode | edge, pulse width, delay |
| Triggering on scan-card signals | a vector-class pattern on the 4 class bits; the XY2-100 sync frame | pattern (logic) trigger on the digital channels |
| Triggering on faults | the watchdog's heartbeat stopping; PS Active dropping when an interlock opens | dropout / timeout and runt triggers |
| Decode | the Pi HAT's SPI and I²C, the RS-232 to the laser, the RS-485 to the PLC | UART, SPI, I²C (standard on all three models below); XY2-100 has no decoder, so export and decode in Python |
| Generator | the gate threshold at 1, 10 and 50 kHz; a recipe step into the front end | a built-in 25 MHz arbitrary generator |
| Isolation | the heaters' 24 VDC bus (contactors K1 and K2, then the SSRs) on both machines; the laser's analog input on its own ground; the mains side of the laser (200-240 V) and of the 24 V supplies | a low-voltage differential probe (±70 V is enough) for the floating signals, and one high-voltage differential probe (≥ 600 V CAT III) for the mains side; never a ground clip on a floating or mains node |
| Current | the heater's current (10.4 A DC on the full machine), the SSR's switching, inrush | a DC-capable (Hall-effect) current probe, ≥ 100 kHz, ≥ 50 A peak, and a clamp meter with inrush capture |

**Three scopes that meet it, new and used.**

| Model | Specs | Price | Notes |
|---|---|---|---|
| **Siglent SDS2204X HD** or **SDS2354X HD** (recommended) | 200 / 350 MHz, 4 ch, 12-bit, 2 GSa/s, 200 Mpts/ch, 80,000 segments; edge, pulse, window, runt, interval, dropout, pattern, delay and serial triggers; I²C, SPI, UART, CAN, LIN decode standard; 16 logic channels with the SPL2016 probe; 25 MHz generator as a license | $2,759 / $3,449 (siglentna.com; the 350 MHz in stock at TEquipment); SPL2016 $546; generator license $298 | **$3,500-4,500 with logic and generator** |
| **Rigol DHO924S** (budget) | 250 MHz, 4 ch, 12-bit, 1.25 GSa/s, 50 Mpts (10 Mpts a channel with all four on), 25 MHz generator built in, 16 digital with the PLA2216 probe; I²C, SPI, UART, CAN, LIN decode included | $899 (TEquipment, in stock); PLA2216 $399 | **about $1,500**; the shallow memory per channel is its weak point |
| **PicoScope 5444D MSO** | 200 MHz, 4 ch + 16 digital, 8-16 bit flexible resolution, 512 MS, generator, 18 serial decoders; PC-based | $3,845 (TEquipment, in stock) | same software and SDK as the machines' PicoScopes, but needs a laptop on the bench |
| Used: **Keysight MSOX3054A** | 500 MHz, 4 + 16 ch, 8-bit, 4 Mpts | $3,960 (eBay listing, search snippet; condition not read) | shallow memory and 8 bits; buy only with a warranty |

The Tektronix MSO24 (200 MHz, 8-bit, 10 Mpts, $4,460 at TEquipment) meets most of the spec for more money. Keysight's
DSOX3034G ($15,107 list with three years of support) has only 4 Mpts. Rigol's DHO4204 has neither logic channels nor
a generator.

**The rest of the bench.**

| Item | Choice | Price |
|---|---|---|
| HV differential probe, for the mains side | Siglent DPB1300 (50 MHz, ±1,300 V; 600 V CAT III, 1,000 V CAT II; in stock at siglentna.com) or Micsig DP1500 (100 MHz, ±1,500 V; Saelig, search snippet; CAT rating not read) | $562 or $355 |
| Low-voltage differential probe, for the floating signals (the heater bus, the laser's analog input) | Pico TA041 (25 MHz, ±70 V at 10:1) | $499 |
| Current probe | Siglent CP4070A (DC-300 kHz, 70 A rms, 200 A peak, 300 V CAT III) or Micsig CP2100A (DC-800 kHz, 100 A peak, 300 V CAT III) | $914 or $260 |
| Bench supply | Siglent SPD3303X-E (two isolated 0-32 V 3.2 A channels, so CH1− to CH2+ gives ±15 V with a limit on each rail; plus 2.5/3.3/5 V) or Rigol DP832A | $459 or $619 |
| Clamp meter with inrush | Fluke 376 FC or Klein CL810 (Klein's page lists "Inrush"; price at TestEquity, search snippet) | $700 or $163 |
| Cables, BNC tees, 50 Ω feed-through terminations, a fast photodiode for the step test | estimate | $300-500 |

**Cost: about $7,000-8,000** for the Siglent set with Siglent probes and the Fluke, **about $3,500** for the Rigol set
with the Micsig HV probe, the TA041, the Micsig current probe and the Klein.

**Time.** A day to set up, compensate the probes and learn the triggers. Then **the first week of measurements on
FT-1**, in this order (each step's limits are FT-1's own):

1. **Before the laser is powered:** the scan head on the bench supply at 0.5 A, then its PowerOK and TempOK; the 24 V
   supply's ripple; the Pi I/O node's relay outputs.
2. **Interlocks:** a scope on PS Active, open each device in turn, time the drop (< 500 ms).
3. **The laser's interfaces:** the gate's threshold with a 0-5 V square wave from the built-in generator, and its
   response at 1, 10 and 50 kHz with the beam in the dump; whether the unit has an analog input at all.
4. **The step response** (the return-window test): 10-90 % steps into the analog input, the beam into the dump, a fast
   photodiode on the dump's scatter. Trigger on the step; read the delay and the 10-90 % rise. Compare with NIST's
   50-60 µs.
5. **The scan card:** LASERON and ANALOG OUT1 levels with the key off, then the laser-on and laser-off delays against
   the head's position in a test list (the RTC4's 10-bit output is 10 mV a step at 0-10 V).
6. **The heater:** the 24 V bus across the SSR through the low-voltage differential probe, and the heater's current on
   the current probe: its time-proportioned duty and the contactors' drop. Then the inrush of the laser and the
   supplies together with the clamp meter, and the laser's mains input with the HV probe.

On the full machine the same kit does the YLR-500-U3's step test on delivery (phase 3), the SL2-100 timing on the logic
channels, the FPGA box's latency, watchdog and relay transfer (phase 5), and the PLC's thermocouple loop.

**Who.** The person commissioning FT-1's controls, for about 5 working days in FT-1's first two weeks after the laser
arrives. The lab has no scope work on record (crosswalk §3.5), so an hour with someone from ECEn's ELC, or a lab that
times lasers, would be worth it.

**When.** Ordered on FT-1's day 0 with the laser. The pages read showed the recommended parts in stock (the SDS2354X
HD "Ships Tomorrow" at TEquipment); the SDS2204X HD's stock was not shown, and Rigol's DP832 (not the DP832A) ships in
8 weeks.

## 2. The electronics we'd have to make

**Already decided.**

- **[`electrical.md`](electrical.md):** the full machine's controls are bought: a Productivity1000 PLC with the
  P1-04THM thermocouple module, a Banner XS26 safety controller, a Crydom D1D20 DC SSR, WEG contactors K1/K2, a
  DwyerOmega CN708 latching limit and an Omron K8DT, with a Pi 5 in PB2 and PN532 (NFC) and NAU7802 (load cell)
  breakouts. **"Custom PCBs: no"**; an optional Pi HAT is priced at about $60-80 at JLCPCB (§5).
- **FT-1** ([`control/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/control/README.md)):
  two SOLO SL4848-VR-D PIDs with two Crydom D1D20s (two heater zones), a CN708 and contactors K1 and K2 on the 24 V
  heater bus; an Omron G9SE-201 safety relay, D4NS-2CF interlock switches on the lid and the beam tube, a key switch
  and an E-stop; an RTC4 PCIe card (the Teensy XY2-100 controller is only the
  fallback); a Pi I/O node with an MCC 134 thermocouple HAT, an MCC 128 analog HAT, a ULN2803A relay interface to 8 DIN
  relays, a 16-channel opto board and a USB-RS485 adapter (~$700). Its "relay and input boards" are still a part to
  choose; `parts.csv` C3 carries them in its $600-750 estimate.
- **The closed-loop box** ([`closed-loop.md`](monitoring/closed-loop.md) §3.3-§4.3): route A, a Red Pitaya STEMlab
  125-14 between the RTC6's ANALOG OUT1 and the laser's analog input, running PyRPL; a key switch whose relay's NC
  contacts pass the recipe straight through (the fail-safe path); an analog power ceiling with a locked trimmer; a
  watchdog relay, "a process function, not a safety function". BOM option T6 at quantity 0: $1,500 ($1,000 board,
  $500 enable hardware). **"Not designed: the controller's front end, the enable relay circuit, the clamp, or the
  controller's code."**
- **Monitoring:** a sync breakout box (M1-07: 8 BNCs, an isolated 5 V DC-DC, hand-drilled, $40-90 estimate), Pololu
  5740 digital isolators ($2.95, M1-06), a Pico 2 with a buffer in PB2, and a DIN breakout in the drawer
  ([`monitoring/sync-and-data.md`](monitoring/sync-and-data.md)).
- **The lab's record** (crosswalk §3.5 and §3.7): one PCB designed and ordered (the doser's, which worked on 2026-08-07, in
  KiCad then EasyEDA), perfboard for the stirrer, KiCad 9 through PCBSchemaGen, ngspice in LaMAGIC. No board milled, no
  surface-mount assembly, no FPGA.

**What's missing: a buy-or-make call per board, and the design path for the one custom board.**

| Electronics | Call | What gets made here | Design and test hours | Cost (nearest $500) | Needed |
|---|---|---|---|---|---|
| **FPGA closed-loop box** (route A) | **dev board + one custom board**: a bought Red Pitaya STEMlab 125-14; a custom analog front end | the front end: photodiode inputs from the monitoring buffers; ANALOG OUT1 scaled into the Red Pitaya; its ±1 V output scaled to the laser's 0-10 V with the **power ceiling** (a precision clamp and a locked trimmer, ahead of the laser); the **bypass relay** that hands the laser back to ANALOG OUT1 when de-energized; a **watchdog** (a retriggerable monostable on the Red Pitaya's heartbeat that drops the relay); level shifting and isolation for LASERON and the 4 class bits; read-back of the relay and key | 53-90 h: schematic and ngspice of the output stage and clamp 15-25, layout 10-15, review 3-5, bring-up 10-20, one re-spin 15-25. **Plus the code**: 40-80 h for PyRPL's PID setup, set points per vector class from the scan PC, and the interlocks | $2,000 (T6's $1,500 + two board spins) | mode 3 is tried on FT-1 first, after mode 2 on coupons; on the full machine in phase 5 |
| **Key switch and enable relay** | **buy**: a keyed maintained switch and a relay with forcibly guided contacts on DIN rail, so the NC contact's state can be read back | wiring and a test | 4-8 h | in T6's $500 | with the box |
| **Watchdog relay** | **on the front-end board** (the monostable above) driving the bought relay. A DIN pulse-monitoring relay is the alternative if the board slips | — | in the board's hours | — | with the box |
| **Heater control** | **buy** on both machines (above); no board | a DIN panel: rail, ferrules, labels, the wiring diagram | in each machine's assembly | in the BOMs | FT-1: before first heated runs; full machine: phase 2 |
| **FT-1's relay and input boards** | **buy** an 8-channel DIN relay interface with 24 V drive and opto inputs, instead of a ULN2803A on perfboard | wiring | 4-8 h | inside `parts.csv` C3's $600-750 estimate ("relay and input boards"), though `control/README.md` says they were not priced | FT-1, before the I/O node is wired |
| **Sync breakout box** (M1-07) | **hand-built** from bought parts: Pololu 5740 isolators on a perfboard carrier in a drilled box, as planned. A carrier PCB later if it is copied | the box | 6-10 h | in M1-07 | phase 4 (monitoring) |
| **PB2's sensor breakouts** (NFC, load cell, the Pico 2's buffer) | **buy** Qwiic/STEMMA breakouts and wire them; the optional Pi HAT that gathers them only after the wiring has worked | (later) the HAT | (later) 20-30 h | (later) $0-500 | phase 3-4 |

**The design path for the front end.**

1. **Schematic in KiCad 9** (the lab has used it for the doser and PCBSchemaGen). Simulate the output stage, the clamp
   and the watchdog's timing in **ngspice** before layout: the clamp must hold the laser's input at the ceiling with
   the Red Pitaya railed high, and the relay must drop on a missing heartbeat within the time the laser needs to see
   it (set against the 50-60 µs step).
2. **A v0 on a milled board** at ECEn's Experiential Learning Center (CB 416), which charges by area and plates
   through-holes only on request (crosswalk §3.7): single- or double-sided, through-hole parts, same week. It proves the
   analog stages on the bench, wired to the Red Pitaya.
3. **The v1 at JLCPCB:** 2-layer, about 100 × 80 mm, with JLCPCB's SMT assembly for the fine-pitch parts ($5 for ten
   bare boards; assembly $9.71 an order plus parts and $0.0016 a joint, per [`electrical.md`](electrical.md) §5), 1-2
   weeks with shipping. Hand-solder the relay, connectors and trimmer (the lab's Hakko).
4. **Test with §1's kit:** current-limited first power-up on the bench supply; the transfer curve from the generator;
   the clamp at its ceiling; the relay's drop on a stopped heartbeat and on power loss; then the Red Pitaya against the
   RTC's ANALOG OUT1, the beam in the dump.
5. **Review** before ordering v1, by someone who has laid out mixed-signal boards (an ECEn student or the ELC's staff).

**Who.** A student with circuits background (EE or ECEn, or the doser board's designer). The lab has designed one
board and made none, so plan on the re-spin.

**When.** Not on FT-1's path to first coupons, which uses only bought controls. Start the design at FT-1's first
coupons (4.2-11.0 weeks) so the box can be tried on FT-1 in mode 3; it must be done before the full machine's phase 5.

## 3. Machining: in-house, BYU's shop, or vendors

**Already decided.**

- **The parts and hours** ([`machining.md`](machining.md), D7's current section): 76 machined parts, **370.0 h** with
  BYU's 4th-axis mill (389.4 h on 3 axes), of which CAM is 177.6 h, setups 128.8 h, cutting 35.2 h and deburring and
  inspection 28.0 h. (The issue's 74 parts and 359 h were before D7 added the port insert and the zero-point valve
  bracket.)
- **The routes** ([`robot-build/manufacturing-route.md`](robot-build/manufacturing-route.md),
  [`route_calcs.py`](analysis/route/route_calcs.py)): the **hybrid** makes the 12 sealing and module parts at BYU,
  buys 12 catalog swaps and sends the rest out to JLCCNC or US instant quotes. Re-evaluated on today's 76 parts (in
  memory; route_calcs' files are D7's and were not rewritten): **148 lab hours, $5,677 outside with JLCCNC or $16,456
  with US quotes, 7.0-12.0 weeks, the honing loop on the critical path.** All in house is about 335 h and 8.9-12 weeks
  (2026-12-06, 68 parts).
- **BYU's shops** ([`machining.md` § BYU's shops](machining.md#byus-shops)): the ME Prototyping Lab (EB 117; DM1 and
  VF-4 CNC mills, lathes, waterjet, plasma, CNC press brake, welding, where a lab assistant programs CNC from STEP); PF
  Manufacturing Shop (108 CTB; staff by work order: multi-axis mill, CNC lathe, wire EDM, GTAW and laser
  micro-welding); MFGEN 101 and 140 CTB; the Physics shop's Haas VF-2SS. No honing machine, CMM or roughness tester
  found.
- **FT-1** ([README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/README.md), [`fab/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/fab/README.md)):
  76 pieces, "every machined one" programmed in FreeCAD CAM and voxel-checked, the README says (`fab/`'s own reviews
  checked fewer); 165.4 h expected for the 40 pieces to FT-1 (81-248 h) in `fab/out/hours.csv`; "the shop, not the
  parts, sets FT-1's date". Most of it is CAM and setups: those 40 pieces have about 6 h of programmed cutting in
  `hours.csv` (the README says about 4 h).
- **The Carvera was considered** for autonomous CNC on a VLM tray
  ([byu-vcl PR 318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6638666913)): "the only
  tool-changer mill found that fits a tray ... Its 200 W spindle allows only light cuts in Al, and it has no automation
  interface." The twin's used-market round found no used Carvera and gives new ones "7 business days"
  ([byu-vcl #424](https://github.com/vertical-cloud-lab/byu-vcl/issues/424#issuecomment-7224771593)).
- **The lab has a manual lathe** (issue #344). The crosswalk's turning on record is charge cups on the manual lathes
  of the ME Prototyping Lab and the CTB shop.

**What's missing: whether a mill in the lab is worth it.**
[`analysis/fabgaps/desktop_cnc.py`](analysis/fabgaps/desktop_cnc.py) sorts every part and piece into what three mills
can cut: material the maker lists without limits, no lathe work, not a sealing part, and inside the travel less 10 mm
a side for clamps. It re-estimates the cutting from `dfm.json`'s removed volume at 1-3 cm³/min on a 200 W spindle and
6-12 on the MR-1, and prices what leaves the hybrid's outside list at route_calcs' JLCCNC and US prices
([`desktop_cnc.md`](analysis/out/fabgaps/desktop_cnc.md); per part in
[`desktop_cnc.csv`](analysis/out/fabgaps/desktop_cnc.csv)).

| | Makera Carvera | Makera Carvera Air | Langmuir MR-1 |
|---|---|---|---|
| Travel, spindle | 360 × 240 × 140 mm; 200 W to 15,000 rpm; 6-tool changer, probe; enclosed | 300 × 200 × 130 mm; 200 W to 13,000 rpm; manual tool change; enclosed | 579 × 554 × 152 mm (+51); 3.4 hp to 8,000 rpm, ER20; open gantry |
| Metals | "Ideal for aluminum, brass, copper"; steel "not advised for prolonged processing" | as the Carvera | "aluminum, steel, stainless, and titanium" |
| Price (makera.com, langmuirsystems.com) | $5,799 list ($5,199 on sale) | $2,699 list ($2,199) | from $5,195; the enclosure and PC package $6,765 |
| **Full machine:** parts it can make that the hybrid sends out | **33** (+3 after the manual lathe) | 33 (+3) | 35 (+9) |
| Their hours at BYU's VMC | 121.4 h | 121.4 h | 132.9 h |
| Lab hours on this mill | 122-136 h | 125-144 h | 130-135 h |
| Machine hours | 32-60 h | 32-60 h | 25-30 h |
| Drawing and receiving hours saved | 24.8 h | 24.8 h | 26.2 h |
| Vendor $ saved vs JLCCNC / vs US | **$1,223 / $5,644** | $1,223 / $5,644 | $1,968 / $7,789 |
| Net at $65/h, vs JLCCNC / vs US | −$5,995 to −$5,124 / −$1,575 to −$704 | −$6,554 to −$5,267 / −$2,134 to −$846 | −$5,074 to −$4,756 / +$746 to +$1,065 |
| **FT-1:** pieces it can make to FT-1 | **18** of 40, 80.8 h (49 %) | 18 | 23 |
| FT-1's pieces done (one person in BYU's shop, one at this mill) | **working day 10.7** (alone in the shop: 20.7; two people in the shop: 10.6) | 10.9 | 10.4 |
| FT-1T3 pieces it can make | 11 of 22 (50.2 h) | 11 | 11 |
| Machine + tooling | **$6,000-7,500** | $3,000-4,000 | $6,500-10,000 |
| Where it goes | a lab room (enclosed) | a lab room | a shop corner: chips and coolant |

**What it means.**

- **The full machine: no.** The 33 parts are small 6061 brackets, plates and blocks, which JLCCNC already makes for
  about $1,200 and US instant quotes for about $5,600. Making them here saves 25 h of drawings and receiving but costs
  122-136 h at the mill, three weeks of one person, and buys no calendar time, because the hybrid's date is set by
  the module's honing loop (32-55 working days after the PO), not by the outside parts (about 15-25). None of the 12 parts
  the hybrid keeps at BYU moves: they are sealing faces (flatness 0.025 mm, Ra 0.8 µm), 316L, or turned.
- **FT-1: too late for its own pieces, in time for FT-1T3's.** FT-1's pieces are 6061 blocks
  and plates that fit the Carvera; 18 of them (the window stack's flange, clamp ring and cover-slide holder; the
  hopper's arm, cord clamp and carriage bracket; the head plate's angle brackets and gussets; the lens collar; the
  slot nozzle and exhaust collector; the piston-stage riser and rod-end block; the collimator clamp and coaxial branch
  plate; the overflow cup and the target stand) are half of FT-1's hours. A second person at a Carvera in the lab finishes FT-1's
  pieces on working day 10.7, the same as PR 294's two people in BYU's shop (10.6), against 20.7 for one. That is
  worth about two weeks on FT-1's first coupons, **only if the mill is delivered, set up and learned before FT-1's shop
  days start**: 7 business days to ship, then an estimated 1-2 weeks to set up, learn and cut test pieces. FT-1 was
  chosen today ([`decisions.md`](decisions.md) item 1), so a Carvera ordered with FT-1's day-0 orders would be cutting
  around working day 12-17, when one person in BYU's shop is most of the way to day 20.7: a few days saved at most
  (not modeled). Waiting for it is worse than starting without it, and a second person in BYU's shop (day 10.6) is the
  faster fix. FT-1T3's 22 pieces are different: they are made while FT-1 is commissioned (FT-1 README), after FT-1's
  own pieces, and a Carvera can make 11 of them (50.2 of their expected 90 h). PR 294's shop calendar has one person
  finishing them on working day 39.7 at the expected hours and two people on day 20.1
  ([`fab/out/plan.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/fab/out/plan.md)), so they are where a mill cutting from week 3 or 4 still has work; how much it would
  move FT-1T3's first bars was not modeled. FT-1's FreeCAD programs
  were written for a VMC's tool library; they need re-posting and smaller tools (the Carvera's collets stop at 1/4 in.
  or 6 mm).
- **The tensile bars: the steady use.** Every FT-1T3 or B3 build gives three 104 × 13 × 8 mm AlSi10Mg blanks to
  machine all over to the E8 sub-size flat bar ([`tensile-bars.md`](tensile-bars.md) §1.3, §5.2), and a plate to
  re-face. Nothing in either PR says who machines them or on what. For the bars printed on Utah's Aconity MIDI in
  April, the advice was to "coordinate with machine shop to get them removed"
  ([#138](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/138#issuecomment-6353372394)). On a Carvera,
  with a two-pin fixture plate, the machining is an estimated 1-1.5 machine hours and 0.75-1 person-hour a build.
  Cutting the bars off the plate stays with a band saw or wire EDM; the 3 mm base can't be reached from above.
- **Fixtures.** [`assembly-tooling.csv`](assembly-tooling.csv) lists 21 tools and fixtures (C1-C20, with C7b), 19 of
  them to be made in the lab; should_cost.csv prices the 14 files behind C1-C9 at about 19 h, or $3,100 bought outside.
  A Carvera could cut the three module nests, the rollers' forks, the blade-cartridge bench nest (C20), the liner wand
  (C14) and pin pusher (C16) parts, and the robot's plate fingers, wing heads and module grip blocks ([`robot-tooling.csv`](robot-tooling.csv) RT2, RA4, RA13). Fixtures B and P are
  steel tube and plate, and Fixture C's 400 × 300 mm base is larger than the Carvera's travel. They are needed for the
  robots' build, after the full machine's parts.
- **The Air saves $3,000 but stands a person at every tool change.** The MR-1 is the only one that can take the
  optics bridge posts and (after turning) the stainless cam parts, and it cuts faster, but it is an open gantry with
  coolant, not a lab-bench machine, and it does not change the full machine's case.

**Cost:** $6,000-7,500 for a Carvera with collets, end mills, a vise and a fixture plate. **Time:** 7 business days
to ship and an estimated 1-2 weeks to set up and learn, then the hours in the table. **Who:** a lab student trained on
it, with CAM in Fusion or FreeCAD (the lab has the FreeCAD setup from PR 294). **When:** with FT-1's day-0 orders if it
is to make FT-1T3's pieces; otherwise at FT-1T3's first bars, for the bars.

## 4. Sheet and cut parts

**Already decided.** [`outsourcing.md`](outsourcing.md) and
[`outsourcing-quotes.csv`](outsourcing-quotes.csv) hold SendCutSend's and OSH Cut's instant prices of 2026-11-22 for
some of the full machine's sheet and plate parts (several of its "SendCutSend" rows are CNC-machining quotes);
[`analysis/out/outsourcing/should_cost.csv`](analysis/out/outsourcing/should_cost.csv) estimates the rest; FT-1's [`fab/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/fab/README.md)
plans its bent sheet for SendCutSend (not quoted), mills its plates and PEEK at BYU, and cuts its target plates in
house. The crosswalk ([§3.2](https://github.com/vertical-cloud-lab/byu-vcl/blob/dac6b5fd0c6925a5e1cbf5edb96d49489caace7e/docs/mit-htmaa/README.md#2-laser-waterjet-and-nc-knife-cutting)):
"No laser, waterjet, vinyl or plasma cut appears anywhere"; the HBLL makerspace laser (24 × 18 in. bed) and CTB 108's
staff-run waterjet were considered and turned down for the OT-2 lid. That thread
([byu-vcl PR 234](https://github.com/vertical-cloud-lab/byu-vcl/pull/234#issuecomment-5843062048)) also found a laser
with a 40 × 28 in. bed in the ME Prototyping Lab (EB 117), said CTB 108's waterjet "is staff-run and billed by quote",
and found that the HBLL makerspace bans polycarbonate.

**The list.**

| Machine | Part | Material | How it is planned | Price |
|---|---|---|---|---|
| Full | Laser guard panels (5 files) | 5052-H32, 0.063 in. | SendCutSend, cut and bent | $29-77 each, $303 together |
| Full | Sliding guard door | 5052-H32, 0.187 in. | SendCutSend | $139 |
| Full | Rack side panels (vented) | 5052, 0.080 in. | SendCutSend (no price shown) | $193 (should-cost) |
| Full | Operator panel box | 6061, a bent sheet box | SendCutSend routed the STEP to CNC; re-upload a flat pattern for a sheet price | $182 (a machining quote) |
| Full | Umbilical duct | sheet | not priced | — |
| Full | Lift-out wall liners (back, sides) | 316, 0.5 mm (20 ga quoted) | OSH Cut / SendCutSend | $23-25 each |
| Full | Radiation shields M50 (2) | 316, 0.3 mm in the model; McMaster 2317K275 is 0.13 mm | laser cut | $50 |
| Full | Reservoir M shutter | 304 | laser cut and bent | $25 |
| Full | Weldment blanks: inlet plenum + nozzle, outlet plenum, gas knife, dose chute, reservoir M hopper, upper-slot plenum | 316L / 304 sheet | cut and bent outside, TIG-welded (§5.2) | about $60 each (estimate) |
| Full | Overflow bin | 316L, 1.5 mm, welded to a 5 mm flange | bought finished (BOM M4) | in M4 |
| Full | Base plates' profiles (2) | MIC-6, 15 mm | profile outside, drilled at BYU; SendCutSend's MIC-6 stops at 0.500 in., so its $666 is for a thinner plate ($690 in 6061 at 0.625 in.) | $666 quoted; $745 scaled for the second |
| Full | AprilTag plates (2) | 6061, 0.080 in. | SendCutSend (also in hours.csv as machined) | $3.55 each |
| Full | Monitoring flats: LW clamp ring, BW clamp frame, LP blanking cap; guard bulkhead MN-28 | 6061 plate | SendCutSend quotes of 2026-11-27 | $10.26, $9.28, $7.43; $33 |
| Full | **Flat rings for the main and camera windows (phase 2) and the LW, BW and LP windows (phase 4)** | **FKM, 1.0 mm** | **not sourced; no cutting method** | — |
| Full | f-theta focus shims (85.5 × 105 rings) | 18-8 shim stock, McMaster 95055K25/K19/K13 | cut by hand (BOM F5) | in F5 |
| Full | Overflow-bin bracket shims | feeler stock 0.05-0.15 mm | cut by hand (F07) | in F07 |
| Full | Door hinge knuckle shims | shim stock | cut by hand (C09f) | — |
| Full | Recoater blade | HSS sheet | bought blade, cut to length | in the BOM |
| FT-1 | Hopper walls A and B; T3 hopper walls A and B (MK-08a/b, MK-28a/b) | 304, 0.030 in. | SendCutSend, cut and bent | in FT-1's parts.csv |
| FT-1 | Stage shields (MK-12, MK-12b) | 304, 0.036 in. | SendCutSend | in parts.csv |
| FT-1 | Lead terminal bracket (MK-17b) | 5052, 0.080 in. | SendCutSend | in parts.csv |
| FT-1 | Target plates (MK-18b) | 6061, 1/8 in., anodized black | cut in house on the bandsaw and mill (FT-1's calendar), or by SendCutSend; anodized outside | in parts.csv |
| FT-1 | Deck plate 306 × 245 (MK-01) | 6061, 1/2 in., faced to 10 mm | milled at BYU: SendCutSend's delivery would come after state S1's need date, and 10 mm isn't one of its thicknesses | in parts.csv |
| FT-1 | PEEK base plates (MK-27b/d) | PEEK, 2.0 mm | milled here: "A laser chars PEEK" | $51 sheet |
| FT-1 | Screen pack (MK-27e) | 100 mesh 304 cloth | cut by hand | in parts.csv |

**SendCutSend, BYU's laser, or BYU's waterjets.**

| | SendCutSend (or OSH Cut) | BYU's lasers: HBLL makerspace (24 × 18 in.) or EB 117 (40 × 28 in.) | Waterjet: EB 117 (ME Prototyping Lab) or MFGEN 101 / CTB 108 |
|---|---|---|---|
| Metals | 5052, 6061, 304/316 to the thicknesses above, with bending, PEM inserts, anodizing | none on record: both were looked at for acrylic; lasers of this kind are CO₂ lasers for acrylic and wood, not sheet metal (models not checked) | any metal, MIC-6 plate to 15 mm, FKM and PTFE |
| Bending | yes | — | EB 117 has a CNC press brake |
| Turnaround | 5-15 days, quoted online | by booking (not checked) | a booking (EB 117) or a fee and the TA (MFGEN 101); CTB 108's is staff-run and billed by quote |
| Price | about $1,500 for the full machine's sheet set (instant quotes for part, should-cost for the rest), plus about $1,400 for the base plates | not checked | a material and machine fee (not published) |
| Use it for | every metal sheet part | acrylic guards for the robot cell's jigs, labels, fixture templates; **not** FKM, PTFE or PVC | the base plates' 15 mm MIC-6 profiles, which SendCutSend can't cut; gaskets if many |

**Keep SendCutSend for sheet.** It has the bending, the inserts and the anodizing, it has already priced several of
these parts, and the lab has no waterjet cut on record. The exception is the two MIC-6 base plates (about $1,400
together): SendCutSend's MIC-6 stops at 0.500 in., so at 15 mm they need a waterjet (EB 117's, if a student is
trained on it, or CTB 108's by quote; neither publishes fees), another vendor, or a change to 0.625 in. 6061.

**Gaskets.** Never laser-cut FKM or PTFE: they release HF (and the crosswalk's tutorial bars chlorinated plastics).
Cut the 1.0 mm FKM rings with arch punches or a ring cutter (rings to about Ø100), or a drag-knife cutter, or have them
waterjet-cut. Give the FKM sheet a part number: [`monitoring-bom.csv`](monitoring-bom.csv) M0-06 carries it as a $20-40
estimate ("McMaster FKM sheet, not fetched"), and the audit's "part number not confirmed (seal-parts.csv)". If no
1.0 mm sheet is listed, 1/32 in. (0.8 mm) changes the squeeze, so the gland would need re-checking. Molded O-rings stay
bought (seal-parts.csv).

**Cost:** about $500 for FKM sheet and a punch set; the rest is in the BOMs. **Time:** SendCutSend's 5-15 days an
order; punching the windows' flat gaskets about 1-2 h (estimate). **Who:** whoever orders each machine's
outside parts. **When:** FT-1's sheet in its first order (the hoppers are FT-1 state); the full machine's with its PO,
with the FKM sheet, because the main and camera windows' rings are needed for phase 2's leak tests.

## 5. Vacuum fabrication and leak testing

The chamber must reach about 1-2 ppm O₂ after three vacuum-argon cycles: 1.2-2.2 ppm in theory, on a dry scroll with
no turbo ([`vacuum-and-purge.md`](vacuum-and-purge.md)). The real leaks set the floor: **the leak budget is
1e-4 mbar·L/s** for the whole 11.3 L envelope ([`seals.md`](seals.md) §5), and a single 1e-4 leak held at vacuum lets
in about 6 ppm O₂ an hour.

### 5.1 The leak test

**Already decided.**

- **Acceptance** ([`seals.md`](seals.md) §7): after ≥ 1 h at ≤ 1 mbar, close the pump valve and log the pressure for
  10 min "with a Pirani or capacitance gauge. The 0-15 psia transmitter in the BOM can't resolve this." Expected: 5e-4
  mbar/min from the leak budget plus about 3e-4 from outgassing. **Pass: under about 1e-3 mbar/min.** "A larger rise is
  a leak; find it with an argon or helium spray and a leak detector."
- [`vacuum-and-purge.md`](vacuum-and-purge.md): "A rented helium leak detector is the one place a turbo is useful: it
  has its own"; the floor joint's procedure; a helium or argon spray over the frame's walls in the first test (for
  porosity in plate), certified T651 plate and no MIC-6 in the envelope.
- **One joint has a number:** the rod end, "helium-test the welded block and accept < 1e-9 mbar·L/s before the module
  is assembled"; its seven Solid Sealing weld-ins are rated < 1e-10 atm·cc/s each ([`seals.md`](seals.md), round 6).
- **The seal inventory** ([`analysis/out/seals/seals.md`](analysis/out/seals/seals.md)) lists every seal through the
  envelope and marks nine rows CHECK: the door, the drawer, the reservoir, the overflow bin, the fiber heads, the rod
  glands, the rod end, the blower and HEPA housing (McMaster 5169K72 doesn't state gas-tightness), and the O₂
  analyzer's sample loop. Its typical leak rates for the riskiest joints: reciprocating 2-114 rod glands 1e-6 to 1e-4
  mbar·L/s (fix: an edge-welded bellows over the rod), and a gas-tight side-channel blower's shaft seal 1e-4 to 1e-3
  (fix: a hermetic, canned or magnetic-drive blower).
- **FT-1** is a flow-purged box at +5-10 mbar: 20 L/min, time to < 500 and < 100 ppm, "soap-test the seals if
  > 15 min" (FT-1 README, risk 3).
- **The lab's one welded vacuum part so far, the atomizer's collection cup**
  ([#269](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269),
  [PR #331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331), merged), has a written procedure
  ([`atomizer-collection-cup/procedure.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4289763434388e8b7f54b3bb25d35288483afa24/atomizer-collection-cup/procedure.md)
  on `main`): TIG "by a person qualified on thin stainless" in a milled V-block, back-purged; a borescope check of the
  welds' insides, pickling, dye penetrant if the shop has it; a hydro proof at 1.2 bar gauge (1.5 × MAWP); a bench
  soap test under argon at +0.3 bar; then on the machine a rate of rise against a recorded baseline and soap at
  +150 mbar. It names no welder
  either, and it has no helium step: the atomizer doesn't need 1-2 ppm.

**What's missing.**

- **A gauge that reads the test cleanly.** The BOM's gauge is a Pirani (G7: a Vacuum Research 902377 transmitter,
  1-2,000 mTorr, $455), and seals.md and vacuum-and-purge.md read the test on it. The rise to read is about 8e-3 mbar
  over 10 min from ~0.02 mbar, and the limit is only 25 % above the expected rise. A Pirani's reading depends on the
  gas (after an hour's pumping, mostly water vapor, with air from any leak) and on temperature. **A capacitance
  diaphragm gauge, 1 Torr full scale,** reads the same rise independent of gas type. The MKS 626D01TDE (1 Torr, KF-16, 0-10 V out, ±15 V supply) is $1,533 on
  mks.com; its 0-10 V output can go into the machine's analog input or a DMM, so it needs no readout. Used 626-series
  1 Torr heads are about $320-900 and a used INFICON CDG025D 1 Torr about $800 (eBay, search snippets); the CDG025D new
  needs a $1,752 controller. **$500-1,500.**
- **A helium leak detector.** The lab has none. **LACO Technologies (Salt Lake City) rents its TITAN detectors at
  $300 a day (customer pick-up and return only), $700 a week or $2,100 a month, with a spray gun and sniffer probe**
  (LACO's rental form; minimum detectable leak 5e-12 atm·cc/s). High Vac Depot rents a Leybold Phoenix Quadro Dry
  "starting at $850" (search snippet); ATEC and Edwards rent without published rates. Buying is not worth it: a used
  INFICON Protec P3000XL sniffer is about $10,000 (eBay, search snippet), a used Pfeiffer ASM 340 about €12,500, and a
  new ASM 340 $35,732 at Ideal Vacuum. **Rent from LACO for 2-3 days** at the first leak test ($600-900), or ask BYU's
  cleanroom and Physics vacuum labs to lend one (nobody asked). Detectors of this class read 1e-12 to 5e-12 mbar·L/s in
  vacuum mode (INFICON UL1000: 2 mbar inlet in FINE, 15 in GROSS), so the scroll's 0.02 mbar is enough backing. Helium
  and a gun: Edwards' ELD500 gun is $433 (search snippet) and Ideal Vacuum's spray-probe kit $489; a small helium
  cylinder is about $150 (an undated supply catalog: $87.50 for the cylinder, $48 a 20 cf fill).
- **Acceptance per joint.** Only the rod end has one. Below, from the 1e-4 budget.
- **Sniffing is not an option for the chamber.** It needs helium at a bar or more inside; the chamber, door latches and
  windows are designed for vacuum outside and +5-20 mbar inside. Test in vacuum mode, spraying from outside.

**Helium or rate of rise: both, for different jobs.** The rate of rise is the pass or fail for the whole envelope;
helium finds which joint leaks and qualifies each weldment before it is built in.

| | Rate of rise | Helium spray, vacuum mode |
|---|---|---|
| Answers | does the whole envelope pass? | which joint leaks, and by how much? |
| Reads | the envelope's total: 1e-3 mbar/min is 1.9e-4 mbar·L/s, of which outgassing is about 3e-4 mbar/min (seals.md §7). A leak rises in a straight line; outgassing curves over, so a leak much smaller than the outgassing needs a longer log or a repeat | each joint, down to about 1e-9 mbar·L/s or the detector's helium background; a fast response is a leak, a slow one is permeation through FKM |
| Needs | a gauge (G7's Pirani, or a capacitance gauge for a gas-independent reading) and the machine's own pump | a detector (LACO, $300 a day), helium and a gun |
| Takes | 1 h at ≤ 1 mbar, then 10 min | minutes a joint; 2-3 days for the machine |
| Used | after every opening of a seal and weekly, for the machine's life | the weldments on arrival; the first assembly; whenever a rate of rise fails |
| Can't | say where the leak is | reach joints the spray can't get to; too much helium raises the background and hides the next joint |

**Acceptance per joint** (helium, vacuum mode). The 1e-4 budget split: the static elastomer joints 40 %, the rod glands
20 %, the loop 20 %, and 20 % spare for threaded ports and anything missed.

| Joint | Count | Accept | Basis |
|---|---|---|---|
| Welds and weld-in feedthroughs (module body seams, rod end, KF stubs, plenums, overflow bin, AE cartridge) | 8 weldments | **< 1e-9 mbar·L/s each**, no response above background | seals.md's rod-end number; all-metal joints don't permeate, so any signal is a leak |
| Static elastomer seals: lid cord, door, drawer, windows, metering base, reservoir dock, bearing cap, spigot 2-238, gland plate, ports, plenums' 2-044, KF-25 and KF-16 clamps | about 40 | **< 1e-6 mbar·L/s each**, read as the fast response within ~10 s of a 2-3 s spray | 40 × 1e-6 = 4e-5, 40 % of the budget. FKM passes helium by permeation in tens of seconds to minutes: a slow rise is permeation, not a leak |
| Dynamic elastomer: the rod's two 2-114 glands | 1 pair | **< 1e-5 each**, at rest and after 10 strokes at 200 °C | the seal inventory's typical range is 1e-6 to 1e-4, so this can fail; if it does, its fix is an edge-welded bellows over the rod. The hot strokes are proposed here, after FT-1's piston test (ten strokes at 200 °C) |
| Magnetic-fluid feedthroughs (Ferrotec SSL-005, SFL-006) | 2 | the maker's rated leak rate (read it from Ferrotec's sheet when bought) | bought parts |
| The loop: blower, HEPA housing, hoses, O₂ sample loop | 1 sub-assembly | **< 2e-5 mbar·L/s together**, with the blower running and stopped | a shaft-sealed side-channel blower is typically 1e-4 to 1e-3, more than the whole budget, so this needs a hermetic (canned or magnetic-drive) blower. G4 isn't chosen yet (bom.csv: "the largest open purchase"), so put this number in its quote request |
| **Whole envelope, 11.3 L** | — | **rate of rise < 1e-3 mbar/min** over 10 min after ≥ 1 h at ≤ 1 mbar (seals.md §7) | 1e-3 mbar/min × 11.3 L / 60 s = 1.9e-4 mbar·L/s of leak and outgassing together |
| Atmosphere | — | ≤ 10 ppm O₂ after three cycles, held at +5-20 mbar with ≤ 46 sccm make-up; O₂ rise with no make-up ≤ 2 × the 2.17 ppm/h permeation estimate | [`seals.md`](seals.md) §5, [`vacuum-and-purge.md`](vacuum-and-purge.md) |

### 5.2 Welds on the vacuum boundary, and who makes them

**Already decided.** The design has these welds (from [`outsourcing.md`](outsourcing.md), [`seals.md`](seals.md) and
the seal inventory):

| Weldment | Material | Weld | On the boundary? |
|---|---|---|---|
| **Build module M50 body**: spigot, flange, tube, collar | 316L | 3 circumferential TIG seams, then bored and honed outside | **yes**, and on the critical path (the honing loop) |
| **Rod end**: rod into a 316L block, 7 Solid Sealing weld-ins, the Ø4 cross-drilling's two ends | 316L | TIG | **yes**; seals.md asks < 1e-9 |
| KF-25 stubs: into the 304 adapter plate, and on the 316L plenums | 304 / 316L | TIG | yes |
| Cross-flow inlet plenum + nozzle, outlet plenum, upper-slot plenum | 316L sheet | TIG ("buy them cut and bent, TIG them here, then machine the flange faces") | yes (the loop) |
| Overflow bin | 316L, 1.5 mm to a 5 mm flange | bought finished (M4) | yes, below the floor |
| AE sensor cartridge with a Solid Sealing FA40102 weld-in | 316L | TIG | yes |
| Gas knife, dose chute, reservoir M hopper | 316L / 304 sheet | TIG | inside the chamber: no leak path, but a stitch weld traps gas (a virtual leak) |
| Optics bridge posts' end caps; the bin's cam cranks; the liners' pull tabs | 6061 (AC TIG); 17-4 PH; 316L spot welds | — | no |

**What's missing.**

- **Nobody is named to weld.** outsourcing.md says "TIG them here"; [`robot-shop.md`](robot-shop.md) says a welder;
  route_calcs allows 4.0 h of welding and a 2-5 day wait for the welder; the collection cup's procedure asks for "a
  person qualified on thin stainless" without naming one. Options, from
  [machining.md's shop list](machining.md#byus-shops):
  - **LACO Technologies (Salt Lake City):** vacuum chambers, certified welders and helium leak testing in one place.
    The best fit for the module body and the rod end, because it can weld and helium-test before the module goes to
    honing. Not asked.
  - **BYU's PF Manufacturing Shop (108 CTB):** GTAW and laser micro-welding by work order; the helium test would then
    be ours (§5.1).
  - **JawsTec (Lehi):** stainless TIG on sheet, for the plenums, knife and chute.
  - **A lab member** after MFGEN's welding class (140 CTB): only for welds off the boundary.
- **What to ask the welder for** (none of it is written down yet): full-penetration welds, made from the vacuum side
  wherever it can be reached, so no crevice faces the vacuum (an air-side weld that doesn't penetrate leaves a crevice:
  the rod end's open question in seals.md); continuous welds only, no stitch or tack welds left inside; ER316L filler
  with an argon back-purge; no oil, crayon or grinding paste on the inside; and **a helium test after welding and
  again after machining and honing**, because honing can open porosity. Accept < 1e-9 mbar·L/s per weldment. The
  collection cup's procedure (above) already has the V-block, purge, borescope and pickling steps to copy.
- **The bin's grip fin** (D3's last comment on
  [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7453477419)): "6061 can't be
  welded to 316L. Either screw it on ... or make it 316L and weld it." **Make it 316L and have the bin's maker weld it
  on the outside**, so the bin arrives finished and helium-tested. Screwing it on means threads in a 1.5 mm wall or
  holes through the gas boundary. (D7 owns the model, so this is a recommendation, not a change made here.)

**Cost:** the welding is in route_calcs' 4.0 h and the module specialist's $600-1,800; the helium tests are in §5.1's
rental if done here, or a quote from LACO. **Who:** a certified welder (LACO or PF 108 CTB). **When:** before the full
machine's PO, so the weld and test go into the module's purchase order; the module body must be welded and tested
before it is honed.

### 5.3 The commissioning sequence

**Full machine** (phase 2, [README §5](README.md#5-phased-plan)). One change at a time, so a failed step points at the
joints it added. Every step logs the pump-down to 1 mbar (expected about 1.4 min with the soft-pump start,
[`vacuum-and-purge.md`](vacuum-and-purge.md)) and the base pressure (≈ 0.02 mbar).

1. **Incoming weldments:** helium-test each weldment on the detector with blank flanges: the module body (after
   welding, and again after honing), the rod end, the KF stub plates, the plenums, the bin, the AE cartridge. Accept
   < 1e-9 mbar·L/s.
2. **Sealing faces:** check flatness with the K12 test indicator and finish with the K11 roughness comparator
   ([`tooling-bom.csv`](tooling-bom.csv)) before assembly (the BOM has no surface plate; use a BYU shop's); reject
   scratches across a sealing land.
3. **The shell** (frame, floor plate, lid, door; blanks on every port): pump down; hold ≥ 1 h at ≤ 1 mbar; **rate of
   rise < 1e-3 mbar/min** over 10 min on the capacitance gauge (or G7's Pirani). Then spray helium over every joint and over the frame's
   faces (plate porosity). Accept each elastomer joint < 1e-6.
4. **The build module** on the floor (spigot 2-238, gland plate, rod glands, rod end): rate of rise, then spray; stroke
   the piston 10 times and repeat.
5. **The chamber's fittings,** one group at a time: the recoater's magnetic-fluid feedthroughs and bearing cap; the
   drawer and the window stack; the camera viewport and the monitoring ports; the metering base, the reservoir dock and
   the overflow bin. Rate of rise and spray after each group.
6. **The gas loop** (plenums, blower, HEPA housing, hoses, the O₂ sample loop): the whole 11.3 L envelope's rate of
   rise, < 1e-3 mbar/min; spray every loop joint with the blower stopped and running; the loop together < 2e-5.
7. **Atmosphere:** three vacuum-argon cycles with a hold at ≤ 1 mbar (vacuum-and-purge.md's steps); read O₂ after each
   cycle (expected 1.2-2.2 ppm after three); hold at +5-20 mbar for 2-4 h with recirculation and no make-up, then with
   46 sccm make-up, and log O₂ and dew point. Pass: ≤ 10 ppm held, and a rise with no make-up ≤ 2 × 2.17 ppm/h.
8. **Hot:** the plate at 200 °C; repeat the rate of rise and the O₂ hold. seals.md's gland checks show many 1.78 mm
   glands over 90 % full at worst tolerance when warm; this is where that would show.
9. **In service:** a rate of rise after every opening of a seal, and weekly; keep the trend.

**FT-1** (flow purge, 100-1,000 ppm): FT-1's own check stays (20 L/min, time to < 500 and < 100 ppm, soap the seals if
it takes > 15 min). Add two readings that cost almost nothing: the box's pressure decay from +10 mbar with the
outlets closed (FT-1 has only a check valve and a relief bubbler, so read it on a water manometer, 10 cm of water), and
O₂ held at a 2 L/min dwell against the CFD's 9-48 ppm estimate. FT-1V's cube, which pumps to 1 mbar, takes the full
machine's rate of rise.

**Cost, item 5 together:** LACO's detector for 2-3 days or a week $600-900, helium and a gun about $600, a
capacitance gauge $500-1,500 (G7's Pirani is already in the BOM): $1,700-3,000, **about $1,500-3,000** to the nearest
$500, plus a welding and testing quote from LACO. **Time:** the helium tests about 2-3 days with a rented
detector; the sequence 1-2 weeks of phase 2. **Who:** the full machine's lead with one student; the welder for the
weldments. **When:** the gauge with the full machine's PO; the detector booked for its first leak test, 7-12 weeks
after the PO.

## 6. 3D scanning

**Already decided.** byu-vcl's Bambu Lab S1 ($1,699) has been on an ME order since 2026-11-26
([byu-vcl#285](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7201652805)), approved on 11-28
([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/285#issuecomment-7237151711)); Sterling expects it
in January ([byu-vcl PR 441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441#issuecomment-7277590163)). Bambu's
store gives "Ship around December 21, 2026" for new orders. The vertical lab's sibling note (byu-vcl #555) plans the
same S1 for its rooms, its as-built dock and the lab's own instruments, so the two plans share one scanner and one PC. Nothing
in either PR plans a scan. FT-1 draws its bought parts from the makers' files where they exist
([`cad/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6b0224624a72948ff8afe2dd3e91acd4451666dc/desktop-lpbf/fast-track/cad/README.md)): the LINOS lens and the Saginaw box from their makers' figures and drawing, the stages
from Zaber's STEPs. What still rests on stand-ins or a measurement to come: the hurrySCAN 25, drawn as the 20/30
housing from SCANLAB's brochure, with "the unit's input turret and 45 deg mirror block drawn by eye from the listing
photos"; the used laser's collimator and beam diameter, to be read on arrival (FT-1 README); the box's door ("measure
the delivered door's return, and if it is under about 15 mm add a toggle clamp"); and the Ideal Vacuum cube's face
opening for FT-1V ("ask Ideal Vacuum for the frame's drawing").

**What the S1 can do** (Bambu's store page and MatterHackers' listing): "volumetric accuracy of 0.02 mm + 0.06 mm/m"
in blue-laser mode, 0.06 mm in IR (Bambu's own figures); point spacing 0.05-0.2 mm; one shot covers up to 491 × 367 mm
(blue) or 732 × 612 mm (IR); smallest object 5 × 5 × 5 mm; shiny, transparent and glossy black surfaces need spray.
Reviewers read a 96.9995 mm ball plate as 96.990-96.994 mm (3druck.com's summary, search snippet); no lab-grade test was
found. It needs a Windows PC with an NVIDIA GPU (at least an RTX 2060 6 GB; RTX 3060 8 GB recommended).

| Use | Good enough? | Why |
|---|---|---|
| **Envelopes and mounts of used parts before designing around them**: the laser module and its fiber head, the hurrySCAN 25 (aperture, mounting face, connectors), the LINOS lens's flange and thread envelope, the Saginaw box's door return and studs, the cube's face opening | **yes**, to about 0.05-0.1 mm | clearance holes (±0.2 mm) and envelopes; check the bolt circle with calipers too. Too late for FT-1's first pieces: MK-09a (scan-head plate) and MK-10c (lens collar) are needed by working days 4-5, before the S1 comes, so check their fits by hand on arrival and scan the parts afterward |
| **As-built parts against CAD**: brackets, plates, the frame's outside, weldment distortion before machining, a plate's warp after a build | **yes**, as a color deviation map | 0.02 + 0.06 mm/m is 0.03-0.04 mm over a 300 mm frame; machined aluminum needs spray |
| **Printed blanks and tensile-bar blanks**: warp, curl, recoater damage | **yes** | matte LPBF surfaces scan without spray |
| **Sealing-face flatness** (0.025 mm on the floor joint's faces, 0.05 mm over the lid's 312 × 222 mm face) | **no** | the scanner's own error, about 0.04 mm over 312 mm, is close to or above these tolerances, and a gauge should be several times finer than what it checks; use a surface plate and a test indicator (K12) |
| **Roughness** (Ra ≤ 0.8 µm on sealing faces) | **no** | a profilometer or a comparator |
| **H7 bores, honed bores, gland widths and depths (±0.05 mm)** | **no** | dial bore gauge (K1), telescoping gauges (K3), micrometers (K2), depth gauge |
| **Holes under ~3 mm, threads, internal passages** (the rod end's cross-drilling) | **no** | pins, thread gauges, or a borescope |

**Cost:** $0 for the scanner (bought); a PC if the lab has none that meets byu-vcl#285's minimum (Windows, an i7 7th
gen or Ryzen 7, 16 GB, an NVIDIA 2060 with 6 GB; Wi-Fi 6 or a cable), $0-2,500 (estimate); scanning spray and markers
(under $100). **Time:** 15-60 min a part to scan and 30-60 min to align and compare.
**Who:** whoever receives the S1, and FT-1's builder for the used parts. **When:** by hand as each used part arrives
(FT-1's first week); scans from January.

## 7. Not covered

- **Molding and casting** (the crosswalk's gap 4) and the **BLE, LoRa and mesh networking** half of its gap 6 have no
  use on either machine; gap 6's FPGA half is §2's closed-loop box.
- **Nothing here was quoted.** LACO, BYU's shops, the ELC and the campus vacuum labs were not contacted; scope, probe,
  mill and detector prices are list prices or search snippets read on 2026-12-09.
- **The desktop-CNC hours are estimates:** nobody has cut these parts on a 200 W spindle. The removal rates (1-3 cm³/min
  in 6061) and the finishing slowdown (2-4×) are this file's assumptions, not measurements.
- **No model file changed.** D7 owns the CAD and its outputs on PR 266; the grip fin's material (§5.2) is left to it.

## Sources

- byu-vcl issue #554's write-up and inventory, at
  [dac6b5f](https://github.com/vertical-cloud-lab/byu-vcl/tree/dac6b5fd0c6925a5e1cbf5edb96d49489caace7e/docs/mit-htmaa).
- Scopes: siglentna.com (SDS2000X HD page and datasheet EN01A-6), rigolna.com (DHO900, DHO4000), tequipment.net (SDS2354X
  HD, DHO924S, DHO4204, Pico 5444D MSO, Pico TA041, Siglent CP4070A, Tektronix 2 Series), keysight.com (DSOX3034G).
  eBay listings from search snippets only (their pages refuse automated reads).
- Probes and bench: siglentna.com (DPB1300; the DPB4080, discontinued; SPD3303X-E), rigolna.com (DP800), fluke.com (376 FC),
  kleintools.com (CL800; CL810 from distributors' snippets); Micsig DP1500 and CP2100A from search snippets.
- Mills: makera.com (Carvera, Carvera Air product pages), langmuirsystems.com (MR-1).
- Leak detection: LACO's TITAN rental form (lacotech.com), inficon.com (UL1000 Fab), Pfeiffer's ASM 340 leaflet,
  idealvac.com (ASM 340, spray-probe kit); High Vac Depot, Edwards' gun, eBay and the used ASM 340 from search snippets.
- Gauges: mks.com (626D, PDR2000AO), inficon.com (CDG025D), idealvac.com (CDG025D 10 Torr, VGC501).
- Scanner: us.store.bambulab.com (S1), matterhackers.com (S1); 3druck.com's review summary as a search snippet.
