# FT-1 controls audit, December 26: makers' data against the repository's claims

This folder checks the facts that FT-1's control software and interlock wiring take from makers' data against the
makers' own data sheets and manuals. `claims.csv` has one row for each claim: the device, the claim, where the
repository makes it, what the maker's document says, the document with its revision or date, the page, the URL, a
verdict (agree, disagree, could not find) and what it affects. This file lists only the disagreements and the unknowns
that matter.

- Repository paths are relative to `desktop-lpbf/fast-track/`. "PR 294, 499a3a4" is the main checkout. The other
  branches read were PR 556 (6b4855a), PR 653 (43c39a4), PR 506 (2837a3a), PR 500 (7fdcf98), PR 517 (4395741) and
  PR 510 (bda5bdc).
- Each quote was checked against the downloaded document, and the page given is the printed page with the PDF page
  in brackets. Where a maker's site could not be reached, the copy that was read is named.
- Ratings: **must-fix** could hurt someone, damage the laser or scan head, or stop the machine from working;
  **should-fix** would cost about a week or about $500; **later** is everything else. A claim that could not be
  checked is listed as an unknown, not as a finding.
- This audit did not open the earlier reviews (`shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`,
  `ablation/`, and `study-rev-a1/review/system/` on PR 653).
- Nothing here was tested on hardware. Several items end in a test to run when the part is on the bench.


## Summary

98 claims were checked for nine device groups: 63 agree with the maker's document, 20 disagree and 15 could not be
found in any document reached. The disagreements and unknowns that matter, by rating:

| Rating | Section | Finding | Place in the repository | Maker's document |
|---|---|---|---|---|
| must-fix (unknown) | 1.1 | A dead or disconnected oxygen cell may read as "O2 OK": the manual describes no alarm for an open or exhausted cell and says a sensor with no oxygen reads zero (to settle on the bench) | `control/scan-controller/design/spec.md:103`, `:201`; `control/ftctl/hw/pinode.py:47-52` | Series 3000 manual Rev 4.0619, printed pp. 26-27 |
| must-fix (function, not a hazard) | 7.1 | The MCC 128 uses GPIO 16 and 20 for its reset and ready lines; the pin map gives them to LASER_EMISSION and LIMIT_OK | `control/ftctl/hw/pinode.py:9-10`, `:33`; `control/io-list.csv:13`, `:52`, `:69`; PR 506 `wiring/out/wire-list.csv:144`, `:148` | MCC 128 electrical specifications Rev 1.0, p. 3, Table 8 |
| should-fix | 1.2 | The analyzer changes range by itself; the software reads 4-20 mA on one fixed 0 to 10,000 ppm scale | `control/ftctl/hw/pinode.py:37`; `control/io-list.csv:60` | Series 3000 manual, printed pp. 23-24 |
| should-fix | 1.3 | The analyzer's relay settings (fail-safe is not the default, switch 8, which contact, auto clear) are not written where the wiring is | `control/scan-controller/design/spec.md:103`; PR 506 `wiring/cores.py:249` | Series 3000 manual, printed pp. 9, 12-13, 22-23 |
| should-fix | 2.1, 8.2 | The G9SE and the OX-6 ask for a Class 2 supply and a protective device; the 10 A, 24 V rail feeds them unfused | PR 506 `wiring/out/wire-list.csv:29-34`, `wiring/cores.py:217` | Omron J198-E1-06 p. 16 items 6 and 10; Macurco OX-6 instructions p. 6 |
| should-fix | 3.1 | The laser fault mask includes status bit 6, reserved in the April 2015 guide | `control/ftctl/supervisor.py:39-43`; `control/ftctl/hw/ylr_ac.py:45` | IPG P21-010106 Rev. B, PDF p. 85, against P21-010078 Rev. A, printed p. 49 |
| should-fix | 4.1 | The ±15 V supplies are rated 120 mV peak-to-peak ripple; SCANLAB asks for 10 mV and a soft start | `parts.csv:19` | hurrySCAN 10 manual Rev. 2.6 e p. 23; Mean Well HDR-150 specification p. 2 |
| should-fix | 4.2 | The default field scale uses 0.35 rad, which is not the hurrySCAN 25's angle | `control/ftctl/config.py:254`, `:271`; PR 556 `control/xy2-100/README.md:79` | hurrySCAN data sheet p. 4; hurrySCAN 10 manual p. 8 |
| later | 6.1 | The stall test writes a non-volatile motor-current setting and can leave it reduced | `control/ftctl/hw/zaber.py:60-65` | Zaber ASCII Protocol Manual, "driver.current.run" |
| later | 7.2 | The MCC 134's over-range (-8888) and common-mode (-7777) values are read as temperatures | `control/ftctl/hw/pinode.py:141` | daqhats `mcc134.h` lines 57-61 |
| later | 8.1 | A failed OX-6 sends 24 mA, read as 25.8 % oxygen | `control/ftctl/hw/pinode.py:47-52` | Macurco OX-6 instructions p. 13 |
| later | 9.1 | The SOLO ships as Modbus ASCII, 7 bits, even parity; the node speaks RTU, 8 bits, no parity | `control/ftctl/hw/pinode.py:55-66` | SOLO manual 2nd Ed. Rev. D, p. 7-2 |
| later | 5.1, 5.2 and the "Later" lists | Stale 100 kΩ pull-down text; the Pi 5's 600 mA USB limit on a DIN-rail supply; smaller wording and settings points | see sections 1.4, 2.2, 3.2, 4.3, 5 | see each section |


## 1. Alpha Omega Instruments Series 3000 trace oxygen analyzer

Document read: *Series 3000 Trace Oxygen Analyzer User Manual*, Rev 4.0619, June 2018 (71 pages), and the
two-page data sheet (PDF dated 2014-03-17). Both are the maker's PDFs as hosted by the distributor Instrumart:
[manual](https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf),
[data sheet](https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Datasheet.pdf). The unit is used, so its
range code, options and stored settings are not known until it is on the bench.

**The short answer to the question asked.** The analyzer can be set so that an unpowered analyzer reads "not OK":
fail-safe is selectable for each relay. It is not the factory setting, and the main design files do not say how to
set it. A dead cell is a different matter: the manual describes no alarm for it, and one high alarm relay cannot
show it.

### 1.1 A dead or disconnected cell would read "O2 OK" (must-fix: an unknown to settle before the laser is used on reactive powder)

- **Place:** `control/scan-controller/design/spec.md:103` and `:201` (PR 294, 499a3a4): IN1 is one alarm relay,
  "energized below the set point". `control/ftctl/hw/pinode.py:47-52` treats only a loop current under 3.6 mA as a
  fault.
- **Maker:** the fourth relay is an "Instrument Status Alarm" whose "primary function ... is to alert users when a
  sensor needs to be changed. During calibration, if the amount of gain (calibration adjustment) has exceeded a
  predetermined limit set at the factory", the status relay actuates (note on printed p. 26, PDF p. 33). The manual
  describes no alarm for an open, unplugged or exhausted cell in service, and says "When there is no oxygen present,
  the output from the sensor is zero" (section 6.1.3.2, printed p. 27, PDF p. 34).
- **What goes wrong:** a cell that gives no current looks like pure argon. Alarm 1 stays out of alarm, IN1 says OK,
  and the 4-20 mA loop sits at 4 mA, which `ftctl` reads as 0 ppm and not as a fault. The hardware permit and the
  supervisor would then both accept air as argon, on a used cell of unknown age. The sample valve's input (IN2)
  covers only a cell that is sealed off. This is not confirmed on the unit: the manual is silent, so it is an unknown.
- **Smallest fix:** (1) On arrival, with the housing closed, unplug the sensor's modular connector and note what the
  display, alarm 1 and the 4-20 mA do. (2) If the reading goes to zero, set alarm 2 as a low alarm a few ppm above
  zero, fail-safe, and wire its common and NO contact in series with alarm 1's, and the status relay's (17 and 18)
  in series too; the manual allows any oxygen alarm to be a low alarm (section 5.2.3, printed p. 22). This works
  only while the box's real floor stays well above that low set point (the repository estimates 150 ppm).
  (3) Make the supervisor ask for proof that the cell is alive on each purge: after the sample valve opens, the
  reading must be seen above the start threshold and then fall through it.

### 1.2 `ftctl` reads the 4-20 mA on one fixed scale, but a three-range analyzer changes range by itself (should-fix)

- **Place:** `control/ftctl/hw/pinode.py:37` (`"o2_ppm": (0, 0.0, 10_000.0)`) and `control/io-list.csv:60`
  (PR 294, 499a3a4). The gas-monitoring README on PR 517 (line 377) expects a three-range unit.
- **Maker:** autoranging is standard on three-range units and the factory range setting is "[Auto]". The output is
  full scale on the range in use: "simultaneous analog outputs of 12 mADC and 1 VDC when the oxygen value is 25 ppm,
  250 ppm or 2500 ppm. Without use of the TTL signals, the interface device cannot distinguish which range is in
  use" (section 5.2.6, printed p. 23, PDF p. 30). Three TTL outputs, RNG1 to RNG3, show the range. A fixed range is
  picked by pressing Alarm 1 and Alarm 3 together (section 5.2.6.1, printed p. 24, PDF p. 31).
- **What goes wrong:** on a 0-100/1,000/10,000 ppm unit left in Auto, a true 150 ppm gives 6.4 mA on the 0-1,000
  range, and `ftctl` reads it as 1,500 ppm. The reading is 10 or 100 times too high on the lower ranges, so the
  purge never passes `o2_start_ppm` unless the box is under 10 ppm. The error is on the safe side and the alarm
  relay is not affected, but no build starts.
- **Smallest fix:** read the range code on the unit's label; lock the analyzer on its top range from the front
  panel and write that step into the commissioning list; set `MA_CHANNELS` to that top range. On the 0-10,000 ppm
  range the accuracy is 1 % of full scale, about 100 ppm, which is enough for the 1,000 and 1,500 ppm thresholds
  but not for the recirculating loop's 70 to 100 ppm band; that option needs RNG1 to RNG3 on three Pi inputs.

### 1.3 The relay's settings are not written down where the wiring is (should-fix)

- **Place:** `control/scan-controller/design/spec.md:103` says "fail-safe (energized below the set point)".
  `wiring/cores.py:249` and `wiring/out/tables.md:345` (PR 506, 2837a3a) leave "fail-safe, NO or NC" open.
  `study-rev-a1/review/installed/CABLES.md:99-101` (PR 653, 43c39a4) states the requirement and a power-off test.
- **Maker:** fail-safe is switch 1 to 4 of SW6, and "The factory settings for switches #1 through #4 is 'OFF'
  (normal operation or non fail-safe)". The unit ships with switch 8 ON, and then "the analyzer will ignore the
  switch settings altogether and 'boot' up to user configured memory" (sections 3.3 and 3.3.1, printed pp. 12-13,
  PDF pp. 19-20). Table 1.0 (printed p. 9, PDF p. 16): in alarm, fail-safe ON shorts NC to common. Switch 6 picks
  manual clear (OFF) or auto clear (ON) (sections 5.2.4.1 and 5.2.4.2, printed pp. 22-23).
- **What goes wrong:** wired to the wrong pair, or left non-fail-safe, an unpowered analyzer reads "O2 OK". Left in
  manual clear, the relay stays in alarm after every purge until someone presses the button on the analyzer.
- **Smallest fix:** close PR 506's open item with these values: alarm 1 as a high alarm at the 1,500 ppm trip,
  fail-safe ON (SW6 switch 1), auto clear (switch 6 ON), contact pair 26 (common) and 27 (NO). To make the analyzer
  read the switches, set switch 8 OFF and power-cycle it, then check the alarm values again, because it then boots
  from the switches and not from the stored settings. Keep PR 653's test: pull the analyzer's power and see IN1 drop.

### 1.4 Later

- `control/ftctl/config.py:37` opens the sample valve below 1.5 % O2, which is above the top range. The maker
  calls anything "beyond the highest range of the analyzer" excessive for the cell, and its own isolation option
  closes at 20 % of the top range (appendix, PDF p. 61). PR 517's README already asks for 10,000 ppm at most.
- `control/ftctl/config.py:35` says the response time is "not in the Series 3000 sheet". It is: "90% of full
  scale response in less than 10 seconds (typical)" (section 1.5, printed p. 4; data sheet p. 2). The 30 s used is
  slower, so only the comment is wrong.

### 1.5 Unknowns

- What the 4-20 mA output does at "OL" (over range), on a sensor fault and during the first 5 s after power-up, and
  what the relays do during those 5 s: the manual does not say. Test on the bench.
- The relays' minimum switching load (the board draws about 4 mA) and the loop output's maximum load: not stated.
- The unit's range code, sensor type, power option and stored configuration: read from the unit.


## 2. Omron G9SE-201 safety relay

Documents read: Omron's *G9SE Series Safety Relay Unit* data sheet, Cat. No. J198-E1-06 (back cover 0524; the first
page still reads J198-E1-04), from
[files.omron.eu](https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf),
and the instruction sheet 4022078-4 E from
[files.omron.eu](https://files.omron.eu/downloads/latest/manual/en/4022078_g9se-201_g9se-221-t_instruction_sheet_en.pdf).

**What agrees.** The 15 ms response time (data sheet p. 9), the terminals as used (T11-T12, T21-T22, T31-T32 with
T33 to +24 V for manual reset, 13-14, 23-24), the reset pulse of at least 250 ms, the contact ratings, and X1 as a
PNP output of 100 mA that is not a safety output (p. 9 and p. 16).

**The load on X1.** At 24 V: the Pi's opto input 4.9 mA (LTV-847 through 4.7 kΩ, PR 506's figure), K3 9 mA
(Phoenix 2966171), the scan controller's IN3 4.2 mA ((24 − 3.1 − 1.2) V / 4.7 kΩ). That is **18.1 mA**. With K5
it is **27.1 mA** (a second 2966171) or **31.6 mA** (an Omron G2RV-ST at 13.5 mA). X1's limit is 100 mA, so the
claim "well under 100 mA" (`control/io-list.csv:34`) holds with at least 65 mA to spare. The two coil currents were
read only as search extracts, because Phoenix Contact's and Omron's sites refuse the runner.

### 2.1 The 24 V feed to the relay has no protective device and is not a Class 2 source (should-fix)

- **Place:** `wiring/out/wire-list.csv:29-34` (PR 506, 2837a3a): the SDR-240-24 (24 V, 10 A) feeds A1 through the
  bridged terminals X2:1-4. The only fuse in the wire list is F1, for the heater.
- **Maker:** "DC supply satisfies the requirement for class 2 circuits stated in UL 508" and "(10) Use protective
  device (Fuse etc.) for short-circuit protection and ground fault protection, otherwise a fire may occur or the
  G9SE may malfunction" (data sheet p. 16, items 6 and 10).
- **What goes wrong:** a short on a field run (the chain goes out to the lid, the tube, the key and the door)
  is fed by 10 A or more with nothing to clear it but the supply's own limit.
- **Smallest fix:** a fused terminal (2 A class) or an electronic circuit protector on the branch that feeds the
  G9SE and the field circuits.

### 2.2 Later

- **Omron's own conditions for PL e.** The data sheet (p. 18, items 6 and 7) says "it is mandatory to use G9SE only
  together with contactors or relays with forcibly guided contacts" and asks for their NC contacts in the feedback
  loop. FT-1 wires 13-14 and 23-24 straight into the laser's loops, and the feedback loop holds only the reset button
  (`control/io-list.csv:31`; `wiring/out/wire-list.csv:80`, PR 506). `install/safety-pl.md:260` (PR 500) still counts
  the relay as PL e. Say in that file that conditions 6 and 7 are not met as written, and why that is accepted (the
  laser's own two loops are the final element, and the claim is limited to PL d by them).
- **Wording.** `study-rev-a1/round6/design.py:408` (PR 653) calls X1 an "auxiliary contact"; it is a PNP transistor
  output. `control/README.md:374` and `control/io-list.csv:31` name T31-T32 only; the T33 link to +24 V that selects
  manual reset is only in PR 506's wire list (wire 200-3).
- **K5 is named two ways:** an Omron G2RV-ST700 class relay (`control/io-list.csv:43`) and a Phoenix 2966171
  (`parts.csv:111`). Either fits X1.

### 2.3 Unknowns

- X1's short-circuit protection, voltage drop and inductive clamp: not stated by Omron. Two runs leave the cabinet
  on X1 (K5's pair and IN3's cable). A short would put SAFETY_OK low, which is the safe side.
- The coil currents of K3 and K5 on the parts as bought: read them from the relays' own sheets on arrival.


## 3. IPG YLR fiber laser (the unit is a 2015 YLR-400-SM-EOS)

Documents read: IPG's *YLR-Series User Guide*, P21-010078 Rev. A, 02/07/2012 (the guide the repository cites), and the
later *YLR-Series User Guide (SLED 3.0)*, P21-010106 Rev. B, April 2015. IPG's site does not carry either, so both
were read as copies on a manual archive
([2012](https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai),
[2015](https://manualedistruzioni.it/ipg-photonics/measuring-instrument/ylr-series/user-manual/1n0q2)). Also IPG's
current [YLR-Series data sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf)
and the 2007 YLR-SM sheet. **No document for the EOS variant was found**, and both guides describe the 24-pin
connector that this unit does not have. The repository says the same in `control/ftctl/hw/ipg.py:9-13`.

**What agrees with the 2012 guide** (Table 4, printed p. 30, PDF p. 44; Table 7, printed p. 42): the two interlock
loops and their "< 500ms" response (up to 1,000 ms with one channel failed); the gate input (CMOS to 24 VDC, 6 mA
sink, 20 µs); the analog input (1-10 V = 10-100 %, 1 mA sink); the three status outputs (24 VDC source, 100 mA,
Error/Ready low on an error); RS-232 at 57,600 baud, 8N1, CR-terminated; the meaning of the set-up commands; and
every status bit the driver names.

### 3.1 The fault mask includes STA bit 6, which the April 2015 guide marks reserved (should-fix)

- **Place:** `control/ftctl/supervisor.py:39-43` (`STA_FAULT_BITS`), `control/ftctl/hw/ylr_ac.py:45`
  (`FAULT_BITS`), `control/ftctl/hw/ipg.py:20-27` (PR 294, 499a3a4).
- **Maker:** the 2012 guide gives bit 6 as "Module Disconnected" (printed p. 49, PDF p. 63). The 2015 guide's
  Table 3-4 gives "Bit 6 - Reserved" (printed p. 3-9, PDF p. 85), adds bit 0 "Command Buffer Overload", and marks
  bit 31 "QCW Models only". The 2012 guide says reserved bits "can be in any state and should be ignored".
- **What goes wrong:** the unit was built in 2015. If its firmware follows the later table and bit 6 is set in normal
  running, every status poll raises `LASER_FAULT` and no build runs. The error is on the safe side.
- **Smallest fix:** on arrival, read `STA` with the laser idle, armed and emitting into the dump, compare with both
  tables, and take out of the mask any bit that is set while the laser is healthy.

### 3.2 Later

- `control/io-list.csv:5` cites the guide's p. 44 for "up to 50 kHz". That page gives no modulation rate. IPG's
  current data sheet gives 0-50 kHz; the 2007 YLR-SM sheet gave 0-50 kHz up to 200 W and 0-5 kHz for the 500 W and
  1 kW models. No rise or fall time is given anywhere.
- A used unit's baud rate may have been changed with `SBAUD` (2012 guide, printed p. 47). Try the other rates
  before deciding the port is dead.
- The status outputs have a typical response time of 120 ms (Table 4). A time measured on PS Active
  (`control/README.md:513`) includes it.

### 3.3 Unknowns

- Everything about the EOS unit itself: the INTERLOCK connector's pinout and response time, the modulation input's
  rate and edges, the analog range, the serial port and the command set. The repository's arrival checks
  (`control/README.md:495-513`) cover them; none could be checked against a maker's document.
- What the laser does with the analog input open or under 1 V: not stated in either guide.


## 4. SCANLAB hurrySCAN 25 (XY2-100, a 2003 unit) and its ±15 V supply

Documents read: SCANLAB's pin-out sheet for the hurrySCAN 20, 25 and 30
([scanlab.de](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf), © 2021); SCANLAB's
hurrySCAN data sheet, as a distributor's copy
([Laser 2000](https://photonics.laser2000.co.uk/wp-content/uploads/2021/08/06_hurrySCAN_scan-head-series.pdf));
the *RTC 4 Installation and Operation* manual, Rev. 1.3 e, p. 82, and the *hurrySCAN 10 Installation and Operation*
manual, Doc. Rev. 2.6 e, pp. 8, 23 and 28, both as ManualsLib's page text
([RTC 4](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=82),
[hurrySCAN 10](https://www.manualslib.com/manual/2601211/Scanlab-Hurryscan-10.html)); and Mean Well's
[HDR-150 specification](https://www.meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF) of 2026-10-09.
**The 2003 hurrySCAN 25's own manual was not found.** The hurrySCAN 10 manual is the same first-generation XY2-100
family but a smaller head, so what is taken from it is a guide, not this head's data.

**What agrees.** The status word: PowerOK on bit 7, TempOK on bit 6, PosAck Y on bit 4 and X on bit 3, with a
fixed 0 and 1 on bits 1 and 0, all repeated in the high byte (RTC 4 manual p. 82). The firmware's fixed-bit check
in `firmware/core/xy2_core.c:805-812` (PR 556) tests exactly that. Both connectors' pin-outs agree with SCANLAB's
sheet. The supply figure agrees: ±(15 + 1.5) V and at most 6 A per rail for the 20 to 30 mm heads (data sheet
p. 4). Each HDR-150-15 gives 8.55 A at 115 VAC (Mean Well p. 2), so 6 A peaks leave 30 %, as `parts.csv:19` says.
Water, air and operating temperature agree with the data sheet.

### 4.1 The supply's ripple is rated at up to 12 times what SCANLAB asks for (should-fix)

- **Place:** `parts.csv:19` (PR 294, 499a3a4) picks 2 × HDR-150-15. No ripple figure appears in `parts.csv`,
  `control/README.md` or PR 506's `wiring/README.md`.
- **Maker:** SCANLAB: "The residual ripple of the power source should not exceed 10 mV pp" and "Only use a power
  supply with soft start" (hurrySCAN 10 manual p. 23). Mean Well: HDR-150-15 "RIPPLE & NOISE (max.)" 120 mVp-p at
  20 MHz bandwidth (p. 2).
- **What goes wrong:** supply noise reaches the galvo drivers and shows as position noise in the tracks. Nothing
  is damaged.
- **Smallest fix:** scope both rails at the head's POWER IN under load at the first power-up, with the rise at
  switch-on. If the ripple is over 10 mV, fit an LC filter on each rail or change to a low-noise supply.

### 4.2 The default field scale uses 0.35 rad, which is not the hurrySCAN 25's angle (should-fix)

- **Place:** `control/ftctl/config.py:254` and `:271` (PR 294, 499a3a4): `field_angle_rad = 0.35`, "hurrySCAN
  20/25/30 typical scan angle", and K = 2^20 / (2 f θ). `control/xy2-100/README.md:79` (PR 556): "GOTO ±1000 bits
  should move the spot about ±2.7 mm at f = 254 mm".
- **Maker:** the data sheet (p. 4) gives the hurrySCAN 25 ±0.26 rad on scanner 1 and ±0.40 rad on scanner 2; ±0.35
  rad is the 20 and the 30. A typical scan angle is also not the calibration: the family manual (p. 8) calibrates
  0.408 rad to 32768 ± 31457 bits, which at f = 254 mm is 3.3 mm for 1,000 bits, not 2.7 mm.
- **What goes wrong:** until K is measured, every length and the software's bed limits computed from the default
  may be about 20 % off on the powder, and the two axes of this head do not have the same range.
- **Smallest fix:** measure K with the guide beam (the GOTO step is already in the plan) before any powered beam,
  and do not compute the bed limits from the default K.

### 4.3 Later

- **The head supply's 0 V is not bonded to PE** in PR 506's wiring (`wiring/README.md:136-142`). SCANLAB asks for
  the supply's GND and the controller's ground on PE, with no more than ±5 V between them (hurrySCAN 10 manual
  p. 23).
- **`parts.csv:19` says the HDR-150 "limits current on overload instead of hiccuping".** Mean Well: constant
  current limiting, and "Hiccup mode when output voltage <50%" (p. 2).
- **Set each supply with the head unplugged:** the trimmer reaches 18 V and the head's limit is 16.5 V.
- **Series operation** is not mentioned in Mean Well's specification. A reverse diode across each output is the
  usual precaution.
- **SCANLAB's switch-on order** (controller running, then ±15 V, then the laser; the reverse to shut down; manual
  p. 28) was not found in PR 556's README or PROTOCOL.
- **Channel names:** the family manual has X on CHAN2 and Y on CHAN1 (p. 8); `control/xy2-100/README.md:68-69`
  has the opposite. The bench step that sets `swap_xy` covers it.

### 4.4 Unknowns

- Where the 16-bit word sits in the 20-bit STATUS frame and when it is sampled, and the value of the reserved bits
  (the repository expects `0xFDFD`): not in the pages read. The firmware refuses to arm until it finds the fixed
  bits, so this stops the machine at the bench and does not pass a bad head.
- What the mirrors do when the frames or the clock stop: not stated. The design drops the gate and does not rely on it.
- Typical supply current, the head's heat load, and any water temperature or dew-point limit: not published.
- Not checked in this audit: the manual's pages on the frame format (p. 7), the status signals' behavior
  (pp. 9-11) and the cables and ferrite (p. 24).


## 5. Raspberry Pi Pico 2 / RP2350 and Raspberry Pi 5

Documents read: the [RP2350 datasheet](https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf) (PDF dated
2026-11-19), Appendix D.5.1 "RP2350-E9" and section 14.9.1; Raspberry Pi's
[PCN 32](https://pip-assets.raspberrypi.com/categories/1262-pcn/documents/RP-008978-PC-1-Pico%202%20Products%20Moving%20to%20RP2350%20A4%20Silicon%20Stepping.pdf)
(1 July 2025); the [Pico 2 datasheet](https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf); pico-sdk 2.3.1's
`stdio_usb.c`; and the Raspberry Pi documentation's power-supply and GPIO pages.

**Erratum E9, pin by pin, on the round 6 board (PR 653).** E9 affects RP2350 A2 only and is fixed from A3. With a
pad's input on and its output off, the pad can source about 120 µA and sit near 2.2 V; an external pull-down of
8.2 kΩ or less overcomes it, and pull-ups are not affected (datasheet PDF pp. 1359-1360).

| Pin | Held by | Can E9 affect it? |
|---|---|---|
| GP8 GATE_REQ | R8, 4.7 kΩ to ground (`round6/design.py:169`); driven by the PIO when running | No: 4.7 kΩ is inside the 8.2 kΩ limit |
| GP9 WD_HB | R9, 4.7 kΩ to ground (`round6/design.py:170`) | No |
| GP22, GP26, GP27, GP28 (IN1 to IN4) | 10 kΩ pull-ups to 3.3 V, optocoupler collectors pull low (`round6/design.py:227`); the firmware disables internal pulls (`main.c:238-243`, PR 556) | No: the leakage only sources current, so it cannot fake a low ("OK") input |
| GP1 SERVICE | 10 kΩ pull-up (`round6/design.py:507`) | No |
| GP14 ARM | a 74LVC1G08 output (`round6/design.py:190`) | No |
| GP0, GP7, GP12, GP20 | not traced to their drivers in this audit | Not if they are logic outputs, as the netlist suggests |

**What agrees.** The firmware stops a list when no valid packet arrives for 250 ms and does not rely on seeing the
USB link drop, which is right: the SDK's connection test only reads DTR (`stdio_usb.c` lines 295-300). The pin
voltage limits (IOVDD + 0.5 V; 5.5 V on a fault-tolerant pad only while IOVDD is present) are respected by logic
that runs from the Pico's own 3V3 pin.

### 5.1 Two files still describe 100 kΩ pull-downs (later)

- **Place:** `control/scan-controller/design/spec.md:57-58` (PR 653) and the comment at
  `control/xy2-100/firmware/pico/main.c:244` (PR 556).
- **Maker:** 100 kΩ cannot overcome E9's 120 µA on A2 silicon; the datasheet asks for 8.2 kΩ or less.
- **What goes wrong:** nothing on the round 6 board, which fits 4.7 kΩ. On a board built to the older values with
  an A2 chip, a gate-request pad released from high could sit near 2.2 V, which the AND gate reads as high. The
  frame and heartbeat watchdogs would still have to be alive for the gate to open.
- **Smallest fix:** correct the two texts, and fit 4.7 kΩ on any bench board. Raspberry Pi's PCN 32 says Pico 2
  boards moved to A4 silicon from July 2025 with old stock still in the channel, so read the chip's marking.

### 5.2 The Pi 5 will limit its USB ports to 600 mA on the DIN-rail supply (later)

- **Place:** `wiring/README.md:265` (PR 506): the HDR-60-5 feeds the Pi through a USB-C pigtail.
  `control/io-list.csv:69` still says "27 W USB-C supply".
- **Maker:** "When connected to any other compatible power supply, Raspberry Pi 5 restricts downstream USB devices
  to 600 mA of power." `PSU_MAX_CURRENT` makes the firmware "skip USB power-delivery negotiation and assume that it
  is connected to a power supply with the given current rating".
- **What goes wrong:** the supply cannot negotiate USB PD, so the Pi's four USB ports share 600 mA. As drawn, only
  the USB-RS485 adapter for the two PID controllers is on the Pi (the camera is on CSI; the laser's and the stages'
  adapters are on the PC), so the limit does not bite today. It would if a USB drive, camera or hub were added.
- **Smallest fix:** set `PSU_MAX_CURRENT=5000` in the bootloader configuration, write it in the Pi's set-up notes,
  and confirm with `vcgencmd get_config usb_max_current_enable` (the documentation's own check).

### 5.3 Unknowns

- The total load on the Pico 2's 3V3 pin against the datasheet's 300 mA recommendation was not added up.


## 6. Zaber stages (X-LSM150B-E03 recoater, X-VSR20A-E01 piston) and the X-USBDC

Documents read, all on zaber.com on 2026-12-28: the specification pages of the
[X-LSM150B-E03](https://www.zaber.com/products/linear-stages/X-LSM-E/details/X-LSM150B-E03) and the
[X-VSR20A-E01](https://www.zaber.com/products/vertical-stages/X-VSR-E/details/X-VSR20A-E01), the
[X-LSM-E manual](https://www.zaber.com/manuals/X-LSM-E) and the X-VSR-E manual (web pages with no revision number),
the [ASCII Protocol Manual](https://www.zaber.com/protocol-manual) for firmware 7, and the pages of the
[X-USBDC](https://www.zaber.com/products/accessories/X-USBDC) and the
[PS14S-48V37](https://www.zaber.com/products/accessories/PS14S-48V37) supply. The audit brief named the X-LSM150A;
the repository's recoater has been the X-LSM150B-E03 since 2026-12-09 (`control/ftctl/hw/zaber.py:1-4`), so that is
the stage checked.

**What agrees.** Travel, top speed, continuous thrust and maximum current of both stages; the 0 to 50 °C rating that
the supervisor's 45 °C hold and 50 °C fault are built on; the M8 pin-out with 4 A on pin 1; 115,200 baud, 8 bits, no
parity, Zaber ASCII; one 48 V 3.75 A isolated supply for the chain; the X-USBDC as a 2 m M8 to USB-A cable; and the
rule that every warning flag starting with F is a fault. The settings the driver reads and writes
(`driver.current.run`, `system.voltage`, `system.temperature`) exist with the meaning the code gives them.

### 6.1 The stall test can leave the piston's motor current reduced for good (later)

- **Place:** `control/ftctl/hw/zaber.py:60-65` and `control/ftctl/commission.py:70-78` (PR 294, 499a3a4).
- **Maker:** `driver.current.run` is stored in non-volatile memory (ASCII Protocol Manual, section
  "driver.current.run": "Persistence: Non-volatile").
- **What goes wrong:** the test writes a lower run current and restores it at the end, but the restore is not in a
  `finally` block and only a stage fault is caught. If the test stops in between for any other reason (a serial
  error, Ctrl-C, a power cut), the stage keeps the low value through a power cycle, and the next session takes that
  value as its 100 %. The piston then has less thrust than the stall margin assumed.
- **Smallest fix:** take the baseline from the factory default, as PR 510's `zaber.py:79-84` already does, and
  merge that before the test is first run.

### 6.2 Unknowns

- Zaber gives no ingress rating for the X-LSM-E, and its manual says to avoid "dust and other contaminants". The
  recoater stage sits in the powder chamber "under a sheet shield" (`README.md:615`). Whether the shield keeps
  powder off the lead screw and guide was not checked in this piece (later).
- The docstring calls FD "driver disabled", its name up to firmware 7.10. From 7.11 that flag is "Driver
  Temperature/Current Error" and "Driver Disabled" is FO. Both still start with F, so the fault logic is unaffected.
  FO and FV can show briefly at power-up, so the first read after power-up should not be treated as a fault.
- `control/io-list.csv:54` still names the X-LSM100B-E03 as FT-1's recoater.


## 7. MCC 134 and MCC 128 HATs on the Raspberry Pi 5

Documents read: Measurement Computing's
[Electrical Specification MCC 134](https://mccdaq.github.io/daqhats/_static/esmcc134.pdf) (Revision 2.0, January
2026), [Electrical Specifications MCC 128](https://mccdaq.github.io/daqhats/_static/esmcc128.pdf) (Revision 1.0,
12/10/20), the two data sheets (DS-MCC-134 and DS-MCC-128, Digilent's copies), and the maker's own library source
([`lib/mcc128.c`](https://github.com/mccdaq/daqhats/blob/master/lib/mcc128.c),
[`include/mcc134.h`](https://github.com/mccdaq/daqhats/blob/master/include/mcc134.h), master branch on 2026-12-28).

**What agrees.** The MCC 134's inputs are isolated from the Pi (500 V peak, functional), it reads type K, and it
returns -9999.0 for an open thermocouple. The MCC 128 has a ±10 V single-ended range with more than 1 GΩ input
impedance, so 250 Ω shunts (1 to 5 V) and the 33k/10k dividers (5.6 V) are inside its range and its ±30 V limit.

### 7.1 The MCC 128 uses GPIO 16 and GPIO 20, which the pin map gives to two inputs (must-fix: the I/O node cannot work as pinned; not a hazard)

- **Place:** `control/ftctl/hw/pinode.py:9-10` ("the HATs use GPIO 8-11, 12, 13 and 26 (MCC electrical specs),
  which the pin map below avoids") and `:33` (`"LASER_EMISSION": 16`, `"LIMIT_OK": 20`); `control/io-list.csv:13`,
  `:52`, `:69` (PR 294, 499a3a4). The same pins are in PR 510's `pinode.py:44` and in PR 506's wire list
  (`wiring/out/wire-list.csv:144`, `:148`, with 10 kΩ pull-ups at `:161` and `:163`).
- **Maker:** MCC 128 electrical specifications, p. 3, Table 8: "GPIO 8, 9, 10, 11 (SPI interface); ID_SD, ID_SC
  (ID EEPROM); GPIO 12, 13, 26 (Board address); GPIO 16, 20 (Reset, IRQ)". The data sheet says the same on p. 4.
  The library defines `RESET_GPIO 16` and `IRQ_GPIO 20` and, each time it opens the board, drives GPIO 16 as an
  output and pulses it until GPIO 20 reads low (`lib/mcc128.c` lines 108-109 and 2686-2695). Only the MCC 134 is
  limited to the pins the repository lists.
- **What goes wrong:** GPIO 16 is the analog HAT's reset line and GPIO 20 is its ready line. The node claims both as
  inputs with pull-ups and wires the laser's "emission on" signal and the heater-limit contactor's contact to them.
  The two uses collide: either the library cannot take the pins and the MCC 128 does not open, or the field signals
  hold the HAT in reset or are overridden by it. The MCC 128 carries every oxygen reading, so no build could start,
  and the two status inputs would read wrong. This has not been tried on hardware; the conflict itself is in the
  maker's table.
- **Smallest fix:** move LASER_EMISSION and LIMIT_OK off the header. All 26 header pins are assigned
  (`pinode.py:32`: "GPIO 6, the last free pin"), so the simplest home is the MCC 128's two unused channels (6 and
  7) through the same 33k/10k dividers already used for the loop's two switches (`pinode.py:40-43`). Then correct
  the sentence at `pinode.py:9`, `io-list.csv:13`, `:52` and `:69`, and the four wire-list rows on PR 506, before
  the cabinet is wired.

### 7.2 Two of the MCC 134's three error values are read as temperatures (later)

- **Place:** `control/ftctl/hw/pinode.py:44` and `:141`; `control/ftctl/supervisor.py:295-310` (PR 294, 499a3a4).
- **Maker:** `mcc134.h` lines 57-61 define `OPEN_TC_VALUE (-9999.0)`, `OVERRANGE_TC_VALUE (-8888.0)` and
  `COMMON_MODE_TC_VALUE (-7777.0)`; the last one "occurs when thermocouples attached to the board are at different
  voltages" (more than 0.8 V apart, electrical specification p. 1).
- **What goes wrong:** the node turns only -9999 into "not a number". An over-range or common-mode error arrives as
  -8888 °C or -7777 °C, and the supervisor only tests whether a reading is above a limit. The window-ring,
  beam-tube, box-air or stage channel would then be blind without a fault. The stray-beam thermal switches in the
  safety chain do not depend on these channels.
- **Smallest fix:** treat any reading at or below -7777 (or simply below -300 °C) as a failed channel.

### 7.3 Smaller points

- The MCC 134 updates once a second at most and needs 2 s to report an open thermocouple (electrical specification
  p. 1). The MCC 128's inputs tolerate ±30 V powered but ±20 V unpowered (p. 1).
- MCC's library (version 1.5.0.2) names the Raspberry Pi 5 in its
  [README](https://github.com/mccdaq/daqhats/blob/master/README.md), so the HATs can be read on the Pi 5.


## 8. Macurco OX-6 (room monitor and exhaust transmitter)

Document read: Macurco OX-6 User Instructions, Rev 02.13.2015, 20 pages, in a distributor's copy of the maker's PDF
([gasdetectorsusa.com](https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf)).

**What agrees.** 4-20 mA is 0 to 25 % O₂ (4 mA at 0 %, 17.4 mA in air, 20 mA at 25 %; pp. 5 and 7); 12 to 32 VDC,
3 W; alarm relay 0.5 A with 19.5 % as its default; a 1-minute power-up test that trips the alarm relay for 10 s
(p. 10), which PR 506's bench test already allows for. The current loop is **off by default** (p. 5), so it has to
be turned on in the menu of both units.

### 8.1 A failed OX-6 sends 24 mA, which the node reads as 25.8 % oxygen (later)

- **Place:** `control/ftctl/hw/pinode.py:47-52` (`min(ma, 20.5)`), used at `control/ftctl/supervisor.py:286-290`
  and `:891-894` (PR 294, 499a3a4).
- **Maker:** p. 13: in a trouble condition "the Alarm relay will be activated, the 4-20 mA current loop will go to
  24 mA"; "24 mA indicates a Trouble condition" (also p. 16).
- **What goes wrong:** the node treats under 3.6 mA as a fault but clamps anything over 20.5 mA and scales it, so a
  failed unit reads as 25.8 % O₂. For the room unit the alarm relay still drops K4 and closes the argon valves. The
  exhaust unit has no relay path: the supervisor would see "O₂ ≥ 19.5 %" and show SAFE_TO_OPEN on a failed
  transmitter. PR 506's bench test (`wiring/BENCH-TESTS.md:102-104`) already says a reading over 20 mA is a fault.
- **Smallest fix:** return "not a number" above about 21 mA in `ma_to_value`.

### 8.2 The OX-6 asks for a Class 2 supply (should-fix, with section 2.1)

- **Place:** PR 506 `wiring/cores.py:217` feeds the monitor from the cabinet's 24 V rail (X3:34), which is the
  10 A SDR-240-24 (`wiring/README.md:141`).
- **Maker:** p. 6, item 2: "Connect the OX-6 to Class 2 power supply only."
- **Smallest fix:** the same as for the G9SE in section 2.1: a Class 2 supply for the safety devices, or a small
  fuse on each feed and a note that the maker's condition is met that way.

### 8.3 Unknown

- The manual does not say whether the alarm relay's contact is open or closed with the unit unpowered (p. 5: "selectable
  N.O. (default) or N.C."). PR 506's bench test 4 (`wiring/BENCH-TESTS.md:94-108`) checks this before use, which is the
  right answer. The manual gives no response time and does not state the loop current during the power-up minute.

## 9. AutomationDirect SOLO SL4848-VR-D and Omega CN708

Documents read: the [SOLO user manual](https://cdn.automationdirect.com/static/manuals/solocontrolm/solocontrolm.pdf)
(2nd Edition Rev. D, 04/18), the [SL4848 specification sheet](https://cdn.automationdirect.com/static/specs/solosl4848.pdf)
and Omega's [CN700 instructions](https://assets.omega.com/manuals/M4628.pdf) (M-4628/0208, Rev. 4).

**What agrees.** SOLO: 24 VDC, 5 VA, voltage-pulse output; process value at register 1000H with error codes 8002H,
8003H, 8004H, 8006H and 8007H; set point at 1001H in 0.1 °C; writes only with P3-12 set to ON, which is OFF from
the factory (manual pp. 7-2, 7-3). CN708: 24 VAC/VDC, 4 VA, SPDT 16 A relay, latching with `r3 = hoL`, "ooo" for an
open probe, ungrounded thermocouples only on the 24 V model (instructions pp. 1-2).

### 9.1 The SOLO ships set to Modbus ASCII, 7 bits, even parity; the node speaks RTU, 8 bits, no parity (later)

- **Place:** `control/ftctl/hw/pinode.py:55-66` (minimalmodbus with only the baud rate set); `control/io-list.csv:48`
  (PR 294, 499a3a4).
- **Maker:** manual p. 7-2 (PDF p. 75): the defaults, printed in bold italics, are Modbus ASCII, address 1,
  9600 bps, 7 bits, even parity, 1 stop bit; parameters P3-13 to P3-18 on pp. 3-22 and 3-23.
- **What goes wrong:** neither controller answers until its keypad is set. This costs an hour at commissioning, not
  more, if it is written down.
- **Smallest fix:** add to the setup sheet, for each controller: P3-12 = ON, P3-13 = RTU, P3-14 = 1 (plate) or 2
  (block), P3-15 = 9600, P3-16 = 8, P3-17 = None, P3-18 = 1.

### 9.2 CN708 settings to write down

- The limit's fail-safe behavior rests on three parameters (instructions p. 2): `r3 = hoL` (latching), `c3 = No`
  (relay de-energized in alarm, and so on power loss) and `c2` set so that a probe error turns the output off.
  `control/io-list.csv:50` names the first and the third; `c3` should be named too.


## 10. What was not done or not reached

All nine device groups in the brief were looked at. The gaps are these.

- **IPG:** no document for the YLR-400-SM-EOS itself (an OEM version) was found. The generic YLR-Series user guides
  of 2012 (P21-010078 Rev. A) and April 2015 (P21-010106 Rev. B) were read from an online manual archive, not from
  IPG. They differ in the status word, so the unit's own guide, or the unit's answers on the bench, should settle
  bits 0, 6, 25, 30 and 31.
- **SCANLAB:** the 2003 hurrySCAN 25's own manual and the RTC 5 manual were not found. The hurrySCAN 10 manual
  (Rev. 2.6 e) and the RTC 4 manual (Rev. 1.3 e) were read page by page on ManualsLib, only the pages cited
  (RTC 4 p. 82; hurrySCAN 10 pp. 8, 23, 28). The status frame's layout and timing, the value of its reserved bits
  and what the mirrors do when frames stop are not in anything read.
- **Alpha Omega, Macurco:** distributors' copies of the makers' PDFs were read (Instrumart and Gas Detectors USA).
  The analyzer's current output during over-range, a fault or start-up, its relay state in the first seconds and its
  minimum contact load are not in the manual.
- **Interface relays:** Phoenix Contact's page for the 2966171 and Omron's catalog for the G2RV-ST returned errors
  to the runner, so their coil currents (9 mA and 13.5 mA) come from search extracts only.
- **Zaber:** the pages have no revision numbers; the date read is given. The X-VSR-E manual was read only for its
  connector table and defaults. The brief's "X-LSM150A" was replaced by the stage the repository uses.
- **Raspberry Pi:** the total load on the Pico 2's 3V3 pin and on the Pi 5's GPIO bank was not added up.
- **SOLO and CN708:** only the registers, error codes, communication defaults and the limit's relay parameters
  were checked, not the full parameter lists or the control tuning.
- **Nothing was tested on hardware,** nobody was contacted and no site was signed in to. The settings stored in the
  units that were bought used (analyzer, laser, scan head) are unknown until they are on the bench.
