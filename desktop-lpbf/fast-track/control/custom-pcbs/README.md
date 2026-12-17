# FT-1: which subsystems warrant a custom PCB (issue 552)

For [issue 552](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/552), 2026-12-17. The scan controller
(a Pico 2 driving the hurrySCAN 25 over XY2-100, the laser gate and its 0-10 V) has its own issues, 549 and 551. This
folder surveys everything else in FT-1's cabinet and I/O list ([`../README.md`](../README.md),
[`../io-list.csv`](../io-list.csv), `parts.csv`'s C rows, [`../../cad/ft_electrical.py`](../../cad/ft_electrical.py),
[`../../cooling/`](../../cooling/README.md), the MON rows) and says, for each candidate, custom now, custom later or
keep off-the-shelf. Nothing here has been built, ordered or reviewed. Prices are labeled: **live** (read today through
Digi-Key's or JLCPCB's API, with the time), **BOM** (`bom-full` and `budget-35k` as merged on the fast-track branch, through PRs 547 and 557) or **estimate**.

## The answer

- **One more board now: the piston and hopper board.** It rides in the same JLCPCB order as issue 551's scan
  controller. A Pico 2 runs the BYU-built screw piston's bought closed-loop driver (step and direction), reads its
  linear scale and its home and over-travel switches, measures the piston's and the recoater's 48 V supply currents
  on every stroke, and drives the hopper's vibration motor through an H-bridge that brakes it and measures its current.
  - **Why now:** without it, neither moving axis of the `now` plan has a stroke-load check. Issue 490's check reads a
    Zaber encoder's following error, but the `now` plan replaced the Zaber piston with the BYU-built one, whose CL42T
    driver gives no current or following-error readout, only an alarm output (StepperOnline's listing; to confirm in
    its manual), and the used X-LSM150A recoater has no encoder. Their supply currents, measured on this board, are the
    load signal both have left. The piston needs a small controller board anyway (the plan lists a Teensy 4.1 for it).
  - **What it replaces:** the Teensy 4.1, a perfboard of optos and level shifters, and the vibrator's changeover relay
    and its MOS output module.
  - **What it keeps bought:** the CL42T driver itself, the 12 V and 48 V supplies, and every relay at a field load.
- **Nothing in the safety chain goes on a custom board.** The G9SE-201 safety relay, the E-stop, the lid, beam-tube
  and key switches, the four bimetal switches, the relays K1-K7 (heater contactors, the RTC's /STOP relay, the
  room-O₂ argon cut, the door sign's and the cooling string's force-guided relays, the pump contactor), the CN708
  over-temperature limit and the room O₂ monitor's alarm relay all stay bought parts from their makers. No custom
  board powers, switches, taps or bridges any of them (see [below](#the-safety-chain-stays-off-custom-boards)).
- **Custom later, in a second JLC order after first coupons:**
  - one Pi I/O HAT, once the I/O list stops moving: isolated inputs and outputs, 4-20 mA, thermocouples, RS-485 and a
    hardware watchdog. At $208-263 a board it replaces the MCC HATs, the opto board, the RS-485 adapter, issue 490's
    input module and the MOS modules, about $690 of bought boards a machine, but it is on the critical path from the
    first purge;
  - one photodiode front end: MON4's buffered split, the return-ring photodiodes and MON10's front end, $125-132 for
    a box with one return channel. All of their optics are deferred until after first coupons. An ngspice check with
    TI's amplifier model is [below](#for-later-the-photodiode-front-end).
- **Keep off-the-shelf:**
  - heater control (SOLO PIDs, SSRs, the CN708 limit and K1/K2);
  - the LED driver (BuckPuck);
  - power distribution, with per-branch fuses added on the 24 V bus, which has none today;
  - the read-only interlock monitor (issue 490's input module);
  - the laser interface breakout and the ±15 V head supply.
<!-- BEGIN cap-answer -->
- **Cost, and the cap is now tight.** PR 557 (merged into the fast-track branch this morning) put the T3 bed in the
  `now` list: budget-35k's `budget.py` now gives **$34,746, $254 under the cap**. So the board goes
  in lean: 5 PCBs with 2 assembled (one for FT-1, one spare), **$161-232** (all 5 assembled would be $269-366).
  - The board alone, less what it replaces (the Teensy 4.1, the VIBRATOR relay and its MOS module): **$34,894, PASS**
    ($106 under).
  - With the 24 V branch fuses as well: **$34,963, PASS** ($37 under).
  - Room has to come from somewhere for 551's board in any case (see [below](#cost-under-the-35000-cap)): issue 549's
    PR 556 moves the Windows PC to `later`, which frees about $345 by its own run.
<!-- END cap-answer -->

<!-- BEGIN verdicts -->
| # | Candidate | What it replaces | Cost: bought vs custom | Reliability (connectors, isolation, noise, certification) | LSO and EHS | Schedule vs first coupons (Jan 26-27) | Student effort | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **Piston and hopper board** (screw-piston controller, linear-scale reader, stroke currents of the piston and the recoater; hopper H-bridge with current sense) | Teensy 4.1 (A11, $31.50 BOM); a perfboard of optos and level shifters (~$30, estimate); the VIBRATOR relay and its MOS module ($16.61 + $35.79, live) | bought route about $115 for one machine, with no current sensing; custom $161-232 for the lean order the cap check prices (5 PCBs, 2 assembled), $269-366 with all 5 assembled, with the Pico 2s, the plugs and the duty (parts live, JLC's fees and the duty estimates; [below](#jlc-estimate)) | pluggable terminals, not jumper wires beside a stepper driver; every field signal crosses an isolation barrier (ISO1212, CA-IS3741, three ACS724 Hall sensors, an isolated DC-DC, the CL42T's own optos); a hardware watchdog stops the step pulses and brakes the vibrator; TVS and fuses on each supply. The CL42T stays bought | not a safety function. Over-travel is machine protection (the CL42T also alarms at a stall) | the piston's parts arrive about Jan 7; the board rides with 551's order (order by about Dec 22, here about Jan 5-9, estimate). The firmware runs on a bare Pico 2 too, so a breadboard version runs first coupons if the board is late | 25-40 h: schematic from 551's blocks, layout, firmware, `ftctl` backend (the firmware and backend are needed for the BYU piston either way) | **custom now** |
| 2 | **Hopper vibration-motor driver with current sensing** | as row 1 (it is on the same board) | $52.40 bought (relay + MOS, live); custom about $3 of parts on board 1 (a DRV8876 $0.62 and an ACS724 $2.37 at JLC, live) | an H-bridge brakes the motor as the relay's NC contact does; its current shows a stalled motor, an open lead or a stuck shutter solenoid; the MCU times the pulse to about 1 ms, not the Pi's poll | not safety | as row 1 | +5-10 h on row 1 | **custom now, on board 1** |
| 3 | **Pi I/O HAT**: isolated DI and DO, 4-20 mA, thermocouples | MCC 134 ($153), MCC 128 ($199), 8 Weidmüller MOS ($286 live), opto board and carrier ($40), USB-RS485 ($13), 490's Modbus input module (~$35, estimate): about $725 (BOM, live) | custom $208-263 a board (parts live, the rest estimated; [below](#for-later-the-pi-io-hat)), against about $690 once board 1 takes the vibrator's MOS module; the PLC-RSC relays ($16.61 each, live) stay either way | today: three stacked HATs, a ribbon and many short jumpers, and MOS inputs that float at boot (C3's note). A HAT gives defined boot states, a hardware watchdog and TVS on every field input, but its first boards carry the layout risk (isolation, ADC noise next to 24 V switching) | none of it is safety: heaters and gas have hardware cut-offs without the Pi (K1, K2, CN708, K4). The MCC, opto and Waveshare boards aren't listed either, so a HAT loses no listing; the listed relays stay at the loads | on the critical path from the first purge (O₂, valves, heaters). Bought: in stock now. Custom: design, JLC and bring-up end in late January at best | 60-100 h plus new drivers in `ftctl` (`pinode.py` uses MCC's `daqhats` today) | **keep off-the-shelf now; custom later** |
| 3a | – SSR drivers for the heaters | nothing: the SOLOs' 14 V pulse drives the Crydom D1D20s directly | – | the standalone SOLOs keep control running without the PC, by design | the CN708 and K2 limit is a hardware layer for the hot plate | – | – | **keep off-the-shelf** |
| 3b | – the chiller and flow relays | K5/K6 (force-guided, the cooling string into both G9SE channels) and K7 (the pump's contactor) | – | listed force-guided relays and a contactor | **in or beside the safety chain** | – | – | **keep off-the-shelf; never custom** |
| 4 | **Photodiode front end** (MON4's coaxial channel, the return-ring photodiodes of issue 451, the buffered split) | PDA36A2 ($400.01 BOM) and its supply per channel; the return photodiode (about $1,000, estimate); the split that MON10's front end needs anyway | bought ~$400-500 a channel; custom $125-132 for a box with the split and one return channel, $54 for each more (parts live, the rest estimated; [below](#for-later-the-photodiode-front-end)) | the PDA36A2's gain, bandwidth and NEP are published and calibrated, which papers need. A custom TIA beside a 400 W laser's supply and stepper drivers lives or dies by its layout and shielding | a monitoring signal, not safety; a return-photodiode trip on the gate would be machine protection | MON4, MON8 and MON10 are deferred until after first coupons (budget-35k cuts 1 and 3): nothing to amplify before then | 30-60 h with the noise debugging | **custom later** (split, return ring, MON10 front end); the PDA36A2 stays for the coaxial channel |
| 5 | **LED driver** for the build-plate lights | two LEDSupply BuckPuck 3021 (budget-35k's BYU-built lights, $153-193 for the set, BOM) | custom saves about $40 (estimate) | the BuckPuck is potted and proven, with a dimming input for the Pi | not safety | the lights and camera are deferred (MON1, MON2) | 5-10 h | **keep off-the-shelf** |
| 6 | **Interlock and status monitor** (read-only) | 490's Waveshare 8-input Modbus module (P-10) and the opto board's SAFETY_OK and laser-status inputs | ~$35 bought; custom ~$30-60 (estimate) | a custom one could time-stamp every contact to about 10 µs and show which opened first; the module polls at the bus rate | reviewers will ask whether the monitor can touch the chain. With each device's own spare contact (490's S-18 to S-21) through opto inputs it can't, and a bought module is easier to show | not needed for first coupons | 20-30 h | **keep off-the-shelf**; first-out time stamps later, on the HAT. **Never part of the chain** |
| 7 | **Power distribution and fusing** | Q1-Q4 breakers (AC), F1 15 A (heater bus), F2 1 A (door sign); the 24 V control bus (SDR-240-24, 10 A) has **no branch fuses** | fuse terminals $9.39 each (Phoenix UT 4-HESI, live): $68.85 for six branches with ten fuses and an end cover (live); a 4-channel electronic breaker with a status contact $116.29 (Phoenix CBMC E4, 2906032, live); custom eFuse board ~$40-80 (estimate) | listed fuse terminals and breakers are what an electrician expects in the cabinet | the hardest board to defend: power at 10 A, where reviewers want listed parts | fuse terminals are in stock and go in with the cabinet | 2-4 h | **keep off-the-shelf; add branch fuses** |
| 8 | **Heater control** (2 SOLO, 2 SSR, CN708, K1, K2) | – | $926 bought (BOM) | standalone and listed; sensor-break action | the CN708 and K2 are the plate's hardware over-temperature layer | – | – | **keep off-the-shelf** |
| 9 | **Laser interface breakout** (the EOS unit's INTERLOCK, MODULATION and RESET connectors; its status outputs) | – | a DIN D-sub-to-terminal module (estimate ~$40-60) | the connectors are unknown until the arrival checks (`../README.md` §5) | the interlock pins carry the safety chain: bought terminals only | after the laser arrives | – | **keep off-the-shelf**; the gate and 0-10 V are 551's |
| 10 | **Scan head ±15 V** (2 × HDR-150-15) | – | – | fuse each rail (io-list H-01) with the same fuse terminals as row 7 | – | – | – | **keep off-the-shelf** |
| 11 | **MON10's front end** (closed loop, option at 0) | Finder 40.52 enable relay, the 0-10 V stage, the clamp and the watchdog | already planned as our own board (about $1,500 for the box, estimate, parts.csv MON10) | reuse 551's isolated 0-10 V stage | the enable relay is a process interlock, not the laser's safety chain | after first coupons, and after export control's answer | with row 4 | **custom later**, with row 4 |
| 12 | **Gate-permit board** (issue 550, merged in PR 553: the O₂, host-heartbeat, dwell and motion permits ANDed into the laser's gate) | nothing bought today: a hardware layer between the scan controller's gate output and the laser's modulation input | 550's estimates; about $15-30 less as a section of 551's board than in its own box (550, estimate) | fail-safe by construction (no power, no gate); latches off and resets only from its button | **not the safety chain**: 550 keeps it out of the G9SE chain and the performance-level count. It protects the laser, the optics and the bed from software, not people | with 551's board, if 551 takes its stage 1 as a section; the motion permit (stage 2) later | 550's and 551's runs | **custom, on 551's board** (550's concept); outside the chain |
<!-- END verdicts -->

## The piston and hopper board

![The piston and hopper board's block diagram: the logic domain on the Pi's ground, the isolation barrier, the 24, 12 and 48 V domains, and the bought parts off the board](img/phb-block.png)

[SVG](img/phb-block.svg). `python draw_phb.py` redraws it from [`img/phb-block.dot`](img/phb-block.dot).

### What it does

- **Runs the screw piston.** A PIO state machine on the Pico 2 makes the step pulses (counted, with ramps), and an
  SN74ACT126 buffer drives them into the CL42T's opto inputs (PUL, DIR, ENA), single-ended at 5 V with each input's
  minus side on the logic ground. The CL42T closes its own loop on
  the motor's 1000-line encoder. Its ALM and BRK outputs come back to the Pico (BRK shows the drive is enabled), and its
  S3 switch is set to 5 V inputs (24 V is its default).
- **Reads the linear scale.** The AS5311 adapter board (A16) gives 12-bit SSI positions within each 2 mm pole pair
  of the 1 mm magnetic strip (0.488 µm counts). The Pico reads it at a few kHz and counts pole pairs from home, so
  every layer's step is checked against the scale: the step-to-step check A16 was bought for.
- **Reads the home and over-travel switches** (A12, 24 V) through two ISO1212 isolated inputs. The PIO program checks
  the over-travel input of the direction it is moving before each pulse, so it stops without the CPU.
- **Measures the piston's and the recoater's stroke currents.** Both 48 V feeds from the PS14S-48V37 pass through the
  board, each through an ACS724 Hall sensor's primary. The Pico samples them through every stroke and sends `ftctl`
  the trace. At constant speed the supply current rises with the load, so a jam, a powder bind or a dragging blade
  shows as a rise over the stroke's own baseline. This is the BYU piston's and the X-LSM150A's version of issue 490's
  stroke-load check, which needs an encoder neither of them has. Whether the rise clears the sensor's noise at these
  loads is the first bench test (open check 5).
- **Drives the hopper's vibration motor.** A DRV8876 H-bridge on the 12 V pulses the motor, then brakes it (both
  low-side switches on), as the changeover relay's NC contact does today. The Pico times the pulse to about 1 ms
  rather than the Pi's poll, and a third ACS724 measures the motor's current: a stalled motor, an open lead or a
  stuck M3s shutter solenoid shows on the first pulse.
- **Talks to `ftctl`** over USB (CDC serial): moves, homing, pulses, readings and a heartbeat.

### Isolation

Four domains on one board, with no copper between the logic ground and any field ground:

- **Logic:** the Pico 2, the watchdog, the step buffer and the SSI and ALM buffers, on the Pi's ground through USB.
  It is powered from the 24 V through a URB2405S-6WR3 isolated DC-DC (regulated, 9-36 V in, 5 V out, 6 W), so it
  runs with USB unplugged and its watchdog still works, and its 5 V holds wherever the 24 V supply is set (24-28 V).
- **24 V:** the switches' supply and the ISO1212s' field side (which the inputs power themselves).
- **12 V:** the DRV8876, and an HT7533 LDO for the isolator's far side.
- **48 V:** two pass-through feeds, each with a 3 A fuse and a 58 V TVS after it (reverse polarity blows the fuse).
- **What crosses:**
  - the URB2405S (power);
  - the ISO1212s (the switches);
  - the CA-IS3741HW (the H-bridge's IN1, IN2 and nSLEEP out, nFAULT back). It is Chipanalog's pin-compatible version
    of TI's ISO7741, and the isolator issue 551's board uses;
  - the three ACS724s (currents);
  - the CL42T's own optocouplers (PUL, DIR and ENA in; ALM and BRK out).

The AS5311 board runs from the logic domain's 5 V at the end of about 2 m of shielded cable. Mount it on insulating
standoffs, so the logic ground meets the frame only through the Pi.

### Safe states and watchdogs

- **Every output is off until the firmware turns it on.** OUT_EN (GP15) drives the SN74ACT126's three enables
  (active high), with a 4.7 kΩ pull-down, so while the Pico is in reset, unprogrammed or booting, the outputs are
  high-Z and the CL42T sees no pulses. The pull-down is external and 8.2 kΩ or less because of the RP2350's erratum E9: with its input enabled, a
  pin's leakage of about 120 µA holds it near 2.2 V against the internal pull-down (A2 silicon; the resistor costs
  nothing on later steppings).
- **With its inputs high-Z, the CL42T holds position** (an unpowered ENA opto means enabled on drivers of this kind;
  to confirm in its manual). Holding is the safer state for a vertical piston on a ball screw, which can back-drive.
- **The vibrator brakes if the logic side dies.** The CA-IS3741HW's outputs go high when its logic side loses power, and
  IN1 = IN2 = high is the DRV8876's brake.
- **A TPS3823 resets the Pico** if the firmware stops toggling GP22 for 0.9-2.5 s (1.6 s typical). Every output then
  falls back to its resistor: the step outputs off, the vibrator braked. R33 (1 kΩ) holds GP22 low whenever it is an
  input (in reset, while booting, in the USB bootloader), as TI recommends: a floating WDI switches the TPS3823's
  watchdog off, so without R33 a Pico stuck in its boot would never be reset. The RP2350's own watchdog and `ftctl`'s
  heartbeat sit inside that: if the Pi goes quiet for 0.5 s during a move, the firmware stops the piston and brakes
  the vibrator.
- **JP1 switches the hardware watchdog off.** R33 sits on the Pico's side of JP1, so with JP1's shunt off WDI floats
  and the Pico can sit in its USB bootloader to be flashed; with the shunt on, it is reset every 1.6 s there. Fit the
  shunt for service.
- **USB alone doesn't power the 5 V side.** With the 24 V off and USB in (flashing on the bench), the Pico runs but
  the isolated 5 V is off. 1 kΩ in series with STEP, DIR and ENA limits what a pin driven high could push through the
  SN74ACT126's input clamps into the 5 V rail, the SN74AHCT126's inputs have no clamp to their supply, and the
  firmware keeps GP2, GP3, GP10-12 and GP15 as inputs while PWR_OK (GP13) is low.
- **None of this is a safety function.** If EHS wants the piston to stop when the lid opens, that is done with
  listed parts in the CL42T's supply ([below](#the-safety-chain-stays-off-custom-boards)), not on this board.

### Pin map (Pico 2)

| Pico 2 pin | Net | Goes to |
|---|---|---|
| GP0, GP1 | UART TX, RX | debug header |
| GP2, GP3 | SSI_CSn, SSI_CLK | SN74AHCT126 (5 V out) to the AS5311; 10 kΩ pull-ups to 3.3 V, so both idle high while the Pico boots |
| GP14 | SSI_DO | LVC2G17 (5 V-tolerant in) from the AS5311 |
| GP4, GP5 | I2C SDA, SCL | spare header (a later sensor) |
| GP6-GP9 | HOME, OT_LOW, OT_HIGH, IN_SPARE | ISO1212 outputs |
| GP10, GP11, GP12 | STEP, DIR, ENA | SN74ACT126 inputs, through 1 kΩ each (its fourth channel is unused: input and enable tied low) |
| GP13 | PWR_OK | the isolated 5 V through a 10k/20k divider: the firmware enables no output while it is low, since USB alone can power the Pico |
| GP15 | OUT_EN | the SN74ACT126's three enables (active high), 4.7 kΩ pull-down |
| GP16, GP17, GP18 | VIB_IN1, VIB_IN2, VIB_nSLEEP | CA-IS3741 to the DRV8876 |
| GP19 | VIB_nFAULT | CA-IS3741 back from the DRV8876 |
| GP20, GP21 | ALM, BRK | LVC2G17 from the CL42T's opto outputs (common COM-), pull-ups to 3.3 V |
| GP22 | WDI | TPS3823, through JP1 (shunt off: watchdog off, for flashing); 1 kΩ pull-down (R33) on the Pico's side |
| GP26 (ADC0), GP27 (ADC1), GP28 (ADC2) | I_VIB, I_PISTON, I_RECOATER | the ACS724s, through 10k/20k dividers and RC filters |
| RUN | nRESET | TPS3823 |
| GP25 | LED | the Pico's own LED (heartbeat) |

### Schematic (draft)

[`phb_netlist.py`](phb_netlist.py) holds the whole board as data: every part, every pin by name (and number where
the package is fixed) and the net it goes to, in four domains. It writes [`out/phb-netlist.csv`](out/phb-netlist.csv) for
the layout run and checks the design ([`out/phb-erc.txt`](out/phb-erc.txt)): no net touches two domains, every net
has at least two pins, every IC's supply has a capacitor to its own domain's ground, OUT_EN has its 4.7 kΩ pull-down,
WDI its 1 kΩ pull-down, and the vibrator's inputs default to brake. `python draw_phb.py` draws the sheets from the same data, so the drawing
and the netlist can't disagree. It is a net-label schematic: pins with the same label are connected, colored by
domain.

<!-- BEGIN phb-erc -->
```text
piston and hopper board netlist: 112 parts, 398 pins, 94 nets (18 pins left unconnected on purpose)

L: 52 nets
F24: 18 nets
F12: 17 nets
F48: 7 nets

checks:
  ok: OUT_EN pull-down: R7 4.7 kΩ (8.2 kOhm or less, for the RP2350's erratum E9)
  ok: VIB_IN1_L pull-up: R25
  ok: VIB_IN2_L pull-up: R26
  ok: VIB_NSLEEP_L pull-up: R27
  ok: WDI pull-down: R33 1 kΩ (1 kOhm or less, so a floating GP22 doesn't disable the watchdog)

result: PASS: no net crosses the isolation barrier, every net has two or more pins
```
<!-- END phb-erc -->

- [Sheet 1: power entry, the isolated 5 V and the 48 V pass-through with its Hall sensors](img/phb-schematic-1.png)
  ([SVG](img/phb-schematic-1.svg))
- [Sheet 2: the logic domain: the Pico 2, its watchdog, the CL42T and AS5311 interfaces, the ADC inputs](img/phb-schematic-2.png)
  ([SVG](img/phb-schematic-2.svg))
- [Sheet 3: across the barrier: the switches' isolated inputs, the vibrator's H-bridge and its Hall sensor](img/phb-schematic-3.png)
  ([SVG](img/phb-schematic-3.svg))

![Sheet 3 of the draft schematic: the ISO1212 inputs, the CA-IS3741, the DRV8876 and the vibrator's ACS724](img/phb-schematic-3.png)

### Parts, read live

<!-- BEGIN phb-parts -->
| Ref | What it does | Part | Qty | Placed | JLCPCB: LCSC, stock, price at 10 | Digi-Key: stock, price at 1 |
|---|---|---|---:|---|---|---|
| U1 | Raspberry Pi Pico 2 (RP2350), socketed: a field-replaceable module, as issue 551's board | SC1631 | 1 | loose | not stocked (the search returns an unrelated part) | [SC1631](https://www.digikey.com/en/products/detail/raspberry-pi/SC1631/24627136): 34,329, $6.12 |
| J1,J2 | 1 x 20 female headers, 2.54 mm, for the Pico 2 | PZ254-1-20-Z-8.5 | 2 | BYU | C2894943 (extended), 591, $0.25 | [PPTC201LFBN-RC](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPTC201LFBN-RC/810158): 20,346, $1.14 |
| U2 | quad buffer, 3-state, 5 V CMOS: PUL, DIR and ENA into the CL42T's 5 V opto inputs, single-ended; one spare | SN74ACT126BQAR | 1 | JLC | C52940836 (extended), 100, $0.56 | SN74ACT126BQAR: not read yet (the API's daily limit was used up; run --live after 00:00 UTC) |
| U3 | quad buffer, TTL in, 5 V out: the AS5311's CSn and CLK | SN74AHCT126PWR | 1 | JLC | C155177 (extended), 813, $0.45 | SN74AHCT126PWR: not read yet (the API's daily limit was used up; run --live after 00:00 UTC) |
| U4,U5 | dual Schmitt buffer, 3.3 V, 5 V-tolerant in: the AS5311's DO, the CL42T's ALM and BRK | SN74LVC2G17DBVR | 2 | JLC | C10429 (extended), 71,764, $0.18 | [SN74LVC2G17DBVR](https://www.digikey.com/en/products/detail/texas-instruments/SN74LVC2G17DBVR/479735): 824,139, $0.24 |
| U10 | supervisor with a 1.6 s watchdog: resets the Pico if the firmware stops kicking it | TPS3823-33DBVR | 1 | JLC | C7719 (extended), 61,867, $0.36 | [TPS3823-33DBVR](https://www.digikey.com/en/products/detail/texas-instruments/TPS3823-33DBVR/277000): 72,172, $1.65 |
| U11 | isolated DC-DC, regulated, 9-36 V in, 5 V 1.2 A out: the logic domain's power, from 24 V CTRL | URB2405S-6WR3 | 1 | BYU | C3031185 (extended), 6,145, $4.16 | URB2405S-6WR3: not read yet (the API's daily limit was used up; run --live after 00:00 UTC) |
| U6,U7 | dual isolated 24 V digital input (IEC 61131-2): home, two over-travel, one spare | ISO1212DBQR | 2 | JLC | C2859667 (extended), 4,135, $0.79 | [ISO1212DBQR](https://www.digikey.com/en/products/detail/texas-instruments/ISO1212DBQR/7931888): 0, $1.33 |
| U9 | 4-channel digital isolator, 3 forward and 1 back: the H-bridge's IN1, IN2, nSLEEP and nFAULT | CA-IS3741HW | 1 | JLC | C428890 (extended), 7,781, $0.92 | [ISO7741DWR](https://www.digikey.com/en/products/detail/texas-instruments/ISO7741DWR/6165181): 0, $3.56 |
| U12,U13,U15 | Hall current sensor, +/-5 A, 400 mV/A, isolated: the vibrator's current, the CL42T's 48 V feed (the piston's stroke current) and the recoater's 48 V feed (the X-LSM150A has no encoder) | ACS724LLCTR-05AB-T | 3 | JLC | C459328 (extended), 384, $2.37 | [ACS724LLCTR-05AB-T](https://www.digikey.com/en/products/detail/allegro-microsystems/ACS724LLCTR-05AB-T/5400755): 0, $4.27 |
| U8 | brushed-DC H-bridge, 37 V, 3.5 A: the hopper's vibration motor (and the M3s shutter's solenoid) | DRV8876PWPR | 1 | JLC | C575551 (extended), 18,162, $0.62 | [DRV8876PWPR](https://www.digikey.com/en/products/detail/texas-instruments/DRV8876PWPR/10270191): 0, $1.95 |
| U14 | LDO 3.3 V from 12 V: the isolator's field side and the H-bridge's logic | HT7533-1 | 1 | JLC | C14289 (basic), 235,779, $0.13 | [HT7533-1](https://www.digikey.com/en/products/detail/umw/HT7533-1/17635239): 9,576, $0.25 |
| D1 | Schottky, 3 A: 24 V reverse-polarity protection | SS34 | 1 | JLC | C8678 (basic), 1,289,253, $0.03 | [SS34-E3/57T](https://www.digikey.com/en/products/detail/vishay-general-semiconductor-diodes-division/SS34-E3-57T/1091554): 35,970, $1.02 |
| D2 | Schottky: the isolated 5 V into the Pico's VSYS beside USB | B5819W SL | 1 | JLC | C8598 (basic), 1,615,430, $0.02 | [B5819W-TP](https://www.digikey.com/en/products/detail/mcc-micro-commercial-components/B5819W-TP/3774959): 382,360, $0.28 |
| D3 | TVS 33 V: 24 V input | SMBJ33A | 1 | JLC | C10219 (extended), 10,449, $0.09 | [SMBJ33A-13-F](https://www.digikey.com/en/products/detail/diodes-incorporated/SMBJ33A-13-F/775754): 0, $0.63 |
| D4 | TVS 15 V: 12 V input | SMBJ15A | 1 | JLC | C83846 (extended), 43,373, $0.13 | [SMBJ15A-13-F](https://www.digikey.com/en/products/detail/diodes-incorporated/SMBJ15A-13-F/814781): 856,876, $0.63 |
| D5,D6 | TVS 58 V: each 48 V feed, after its fuse | SMBJ58A-13-F | 2 | JLC | C135085 (extended), 30,596, $0.29 | [SMBJ58A-13-F](https://www.digikey.com/en/products/detail/diodes-incorporated/SMBJ58A-13-F/814635): 151,798, $0.59 |
| F1 | fuse 500 mA: 24 V input | 0451.500MRL | 1 | JLC | C142836 (extended), 5,192, $0.22 | [0451.500MRL](https://www.digikey.com/en/products/detail/littelfuse-inc/0451-500MRL/700814): 524, $2.47 |
| F2,F5 | fuses 3 A: the 48 V feeds through to the CL42T and to the recoater | 0451003.MRL | 2 | JLC | C13982 (extended), 15,228, $0.22 | [0451003.MRL](https://www.digikey.com/en/products/detail/littelfuse-inc/0451003-MRL/700824): 30,384, $2.47 |
| F3 | PTC 1.1 A hold, 33 V: the 12 V vibrator input (motor 0.45 A, shutter 0.3 A) | mSMD110-33V | 1 | JLC | C70119 (extended), 64,598, $0.07 | [1812L110/33MR](https://www.digikey.com/en/products/detail/littelfuse-inc/1812L110-33MR/2023966): 283,494, $0.74 |
| F4 | PTC 0.2 A hold: the prox switches' 24 V | mSMD020-60V | 1 | JLC | C70108 (extended), 46,516, $0.05 | 1812L020/60MR: no exact match |
| J3-J7,J13 | pluggable headers, 5.08 mm, 2-way: 24 V, 12 V and 48 V in, the two 48 V outputs, the vibrator | KF2EDGR-5.08-2P | 6 | BYU | C441204 (extended), 21,574, $0.05 | [1757242](https://www.digikey.com/en/products/detail/phoenix-contact/1757242/260474): 48,390, $0.56 |
| J9 | pluggable header, 3.81 mm, 3-way: the CL42T's ALM, BRK and COM- | KF2EDGR-3.81-3P | 1 | BYU | C441183 (extended), 30,457, $0.07 | [1803280](https://www.digikey.com/en/products/detail/phoenix-contact/1803280/260575): 14,195, $1.11 |
| J8,J10 | pluggable headers, 3.81 mm, 6-way: the CL42T's PUL, DIR and ENA; the AS5311 | KF2EDGR-3.81-6P | 2 | BYU | C441186 (extended), 12,141, $0.15 | [1803316](https://www.digikey.com/en/products/detail/phoenix-contact/1803316/260578): 4,169, $2.24 |
| J11 | pluggable header, 3.81 mm, 8-way: the prox switches | KF2EDGR-3.81-8P | 1 | BYU | C441188 (extended), 3,788, $0.19 | [1803332](https://www.digikey.com/en/products/detail/phoenix-contact/1803332/260580): 6,796, $2.95 |
| P3-P7,P13 | their plugs, 5.08 mm, 2-way | KF2EDGK-5.08-2P | 6 | loose | KF2EDGK-5.08-2P-AA: C440880 (extended), 50,829, $0.15 | [1757019](https://www.digikey.com/en/products/detail/phoenix-contact/1757019/260379): 58,347, $1.81 |
| P9 | its plug, 3.81 mm, 3-way | KF2EDGK-3.81-3P | 1 | loose | C440859 (extended), 28,974, $0.22 | [1803578](https://www.digikey.com/en/products/detail/phoenix-contact/1803578/260529): 22,182, $2.11 |
| P8,P10 | their plugs, 3.81 mm, 6-way | KF2EDGK-3.81-6P | 2 | loose | C440862 (extended), 3,896, $0.37 | 1803607: no exact match |
| P11 | its plug, 3.81 mm, 8-way | KF2EDGK-3.81-8P | 1 | loose | C440864 (extended), 6,459, $0.49 | 1803623: no exact match |

Read live through Digi-Key's API (v4) and JLCPCB's parts library, 2026-12-17T08:53Z to 2026-12-17T10:03Z UTC.
<!-- END phb-parts -->

<!-- BEGIN phb-stock -->
**Thin at JLC and LCSC:** SN74ACT126BQAR (100 in stock against 1 a board; Digi-Key not read yet); SN74AHCT126PWR (813 in stock against 1 a board; Digi-Key not read yet); ACS724LLCTR-05AB-T (384 in stock against 3 a board; Digi-Key has none, 40-week lead). Order before JLC's stock runs out, or buy them ahead into a JLC parts inventory.

**None at Digi-Key today, plenty at JLC:** ISO1212DBQR (4,135), CA-IS3741HW (7,781), DRV8876PWPR (18,162), SMBJ33A (10,449). Buy these through JLC, not as spares from Digi-Key.
<!-- END phb-stock -->

Passives (about 60 resistors and capacitors, JLC basic parts) are in the estimate below as a lump. The schematic
names each one.

### JLC estimate

<!-- BEGIN phb-estimate -->
| 5 PCBs, of which | 5 assembled | 2 assembled |
|---|---:|---:|
| PCB, 4-layer, about 100 x 72 mm (estimate) | $8-25 | $8-25 |
| Assembly setup, stencil and 15 extended-part fees ($3 each) | $54.50 | $54.50 |
| SMT joints (estimate: 400 a board; the through-hole parts are soldered at BYU) | $3.40 | $1.36 |
| Parts JLC places, at its live prices with 10 % attrition | $75.37 | $30.15 |
| Basic passives and LEDs (estimate) | $10-20 | $4-8 |
| **JLC goods** | **$151-178** | **$98-119** |
| US duty and fees (25-55 %, estimate) | $38-98 | $25-65 |
| Half of one DHL shipment with issue 551's board (estimate) | $10-20 | $10-20 |
| Bought loose: one Pico 2 per board (Digi-Key, live); the through-hole parts and plugs (LCSC, shipped with the JLC order; live) | $70.03 | $28.01 |
| Off the board: a 3D-printed DIN-rail carrier (PETG, printed at BYU; a Phoenix UM 72 like the opto board's is $20) | $0.00 | $0.00 |
| **Total** | **$269-366** | **$161-232** |
| An assembled board | $54-73 | $80-116 |

Extended parts (JLC charges a loading fee for each): 0451.500MRL, 0451003.MRL, ACS724LLCTR-05AB-T, CA-IS3741HW, DRV8876PWPR, ISO1212DBQR, SMBJ15A, SMBJ33A, SMBJ58A-13-F, SN74ACT126BQAR, SN74AHCT126PWR, SN74LVC2G17DBVR, TPS3823-33DBVR, mSMD020-60V, mSMD110-33V.
<!-- END phb-estimate -->

The cap check prices the lean order: 5 PCBs with 2 assembled (one for FT-1, one spare), on a DIN carrier printed at
BYU. The other 3 PCBs can be assembled in a later JLC order or by hand. Most of the cost is JLC's fixed fees, so all 5
assembled costs only about $100-125 more.

### Review fixes

An independent review (a separate agent, checking `phb_netlist.py` against the makers' datasheets on 2026-12-17)
found no blockers: every pin number and connection matched. It found seven things to fix. All seven are now in the
netlist, the parts list and the drawings:

| # | Found | Fixed |
|---|---|---|
| 1 | The first draft's B2405S-2WR3 is unregulated (15 % worst-case load regulation) and specified for 21.6-26.4 V in, while the SDR-240-24 can be set as high as 28 V. Its 5 V could pass the 5.5 V the ACS724s and the buffers allow | URB2405S-6WR3: regulated, 9-36 V in; 100 µF across its input (C27) |
| 2 | The CL42T's 5 V inputs want 3.5-5 V at 7-16 mA. The AM26C31 guarantees only 2.4 V at 20 mA (3.4 V typical) | SN74ACT126: 3.7 V at 24 mA, at least. It drives single-ended, with each minus pin on the logic ground, and its outputs are 3-state, so OUT_EN still holds them off |
| 3 | IMODE's 20 kΩ picks cycle-by-cycle chopping, which stops a held pulse at its first trip until the next input edge | IMODE to ground: fixed off-time chopping, automatic retry, and nFAULT only on overcurrent (TI's Table 6) |
| 4 | ADC3 reads VSYS, which sits a Schottky drop below the isolated 5 V, or follows USB's 5 V when that is higher, so it can't correct the ACS724s | the regulated 5 V, with each channel zeroed before every stroke |
| 5 | A floating WDI switches the TPS3823's watchdog off, and GP22 floats in reset, while booting and in the bootloader | R33, 1 kΩ to ground on the Pico's side of JP1, as TI recommends |
| 6 | With USB in and the 24 V off, logic pins driven high back-power the 5 V rail through the buffers' clamp diodes | 1 kΩ in series with STEP, DIR and ENA; the SN74AHCT126 for the SSI lines (its inputs take 7 V and have no clamp to the supply); a firmware rule on PWR_OK |
| 7 | Normally open over-travel switches read "clear" with a cut cable | normally closed DW-AS-624-M8-001s for over-travel (budget-35k's A12 has to change: open check 3) |

The same review's smaller fixes are also in:
- C2 is rated 16 V;
- LED4 sits behind its fuse;
- 10 kΩ pull-ups make the SSI's CSn and CLK idle high while the Pico boots.

The TPS3823A, which ignores WDI during reset, isn't stocked at JLC (none today). The plain part is fine here: its own
reset holds the only thing driving WDI, the Pico, in reset.

### Open design checks

The pin tables in `phb_netlist.py` were checked against each maker's datasheet today (sources in its `PIN_SOURCES`).
What is still open:

1. **The CL42T on the bench.** Its manual (Rev. 4.1, read from a LinuxCNC forum copy: StepperOnline's site showed a
   bot check) answers most of it: the inputs default to 24 V and switch S3 selects 5 V, which this board needs (at
   5 V each input wants 3.5-5 V at 7-16 mA, and the SN74ACT126 gives 3.7 V at 24 mA, at least); ALM sinks or sources
   100 mA at 5-24 V and shares COM- with BRK; there is no PEND. It doesn't say what energizing ENA
   does: by convention it disables the drive, so the board leaves it unpowered (enabled, holding) until that is
   checked.
2. **Where the CL42T's power comes from.** The plan doesn't say. Here it shares the PS14S-48V37 with the recoater
   (3.75 A for both); the other choice is a fused 24 V branch, at a lower top speed. The recoater's feed passes
   through the board on bought barrel-jack pigtails, so no Zaber cable is cut.
3. **The prox switches.** Home is a normally open DW-AS-623-M8-001 (24 V PNP); each over-travel switch should be the
   normally closed DW-AS-624-M8-001 (about $20, from AutomationDirect's archived 2025 price sheet: confirm when
   ordering), so a cut cable or an unplugged J11 reads as tripped. budget-35k's A12 buys two DW-AS-623s (normally
   open): change one to a DW-AS-624 before ordering, and add a second one if the piston gets over-travel switches at
   both ends (the board reads both, and the firmware ignores an input that isn't fitted). Their inputs are IEC
   61131-2 Type 3 (R_THR 1 kΩ, R_SENSE 562 Ω, 2.25 mA); TI suggests a 0.25 W MELF for R_THR and a
   500 pF, 2 kV capacitor from the field ground to PE for surge, which needs a PE point the board doesn't have yet.
4. **The AS5311** is discontinued at Digi-Key (6,322 chips in stock there today): buy a spare adapter board (about
   $17) once the cap allows. Its SSI is 5 V single-ended over about 2 m, and CLK must idle high (CSn falls with CLK
   high). Clock it at 250 kHz or less and simulate the cable in the layout run. The adapter can also run at 3.3 V,
   which would drop the level shifters but halve the noise margin.
5. **The stroke-current signal.** Allegro gives the ACS724-05AB's noise as 25 mA rms at 18 kHz (4.7 nF on FILTER).
   The stroke channels use 47 nF (about 1.9 kHz), roughly 8 mA rms by the square root of the bandwidth (estimate),
   and the firmware averages over each stroke. A 1 W change in load at 48 V is about 21 mA. The CL42T's closed loop
   trims its phase current to the load, which helps; the X-LSM150A's open loop does not. Bench test with a $10
   ACS724 carrier on the piston kit when it arrives (about Jan 7); if the noise hides the load, an AMC3301 and a shunt
   per feed is the precise option.
6. **The DRV8876's current limit:** VREF 3.0 V (allowed 0-3.6 V) over R_IPROPI 2.49 kΩ at 1000 µA/A trips at 1.2 A,
   about 2.5 times the motor's 0.45 A. IMODE tied to ground picks fixed off-time chopping with automatic retry, and
   nFAULT flags only a real overcurrent (TI's Table 6). Cycle-by-cycle chopping (20 kΩ, the first draft) would stop
   a held pulse at the first trip until the next input edge. The firmware reads a stall from the vibrator's ACS724
   instead. Check the motor's start current against ITRIP and F3's trip.
7. **The isolated 5 V.** The URB2405S-6WR3 is regulated (5 V ±1.5 % from 5 to 100 % load, 9-36 V in), so the 5 V
   holds wherever the 24 V supply is set; the first draft's B2405S was unregulated (15 % worst-case load
   regulation) and specified only for 21.6-26.4 V. The board draws about 150-200 mA of its 1.2 A (estimate). C27
   (100 µF) on its input follows Mornsun's application circuit. The ACS724s are ratiometric to this 5 V, and the
   firmware zeroes each channel with no current flowing before every stroke, so slow drift drops out. JLC has 6,145
   in stock (live); Digi-Key wasn't read (its API's daily limit was used up).
8. **The RP2350's erratum E9:** external pull-downs of 8.2 kΩ or less on every enable (4.7 kΩ here); no internal
   pull-downs.
9. **Plugs that can't be swapped:** every power connector (24, 12 and 48 V in, the 48 V outputs, the vibrator) is
   5.08 mm, and every signal connector 3.81 mm with its own way count, so no power plug fits a signal header. The
   5.08 mm plugs can still be swapped with each other; each input's TVS and fuse catch that, but don't prevent it.
10. **Heat:** the board's dissipation is about 1 W; check the warmest corner of the cabinet in the layout run.
11. **For the layout run, from the review:** a small copper island (about 2 x 2 mm) under each ISO1212's SUB pins,
    tied to nothing; J10's cable shield grounded at the board end only; the SN74ACT126 (WQFN, 100 at JLC today)
    has a TSSOP version with the same pins if JLC's stock runs out (SN74ACT126PWR, a different footprint). The review
    couldn't check what the CL42T's ENA does or whether its COM- is isolated from its motor supply, the AS5311
    adapter board's manual, ground paths through the Pi's HDMI or Ethernet, or the vibration motor's start current:
    each is a bench check when the parts arrive.

### Firmware and `ftctl`

- The firmware uses the same toolchain as 551's board, and two PIO programs: the step generator (with the
  over-travel check) and the SSI reader (18 bits: 12 of position, then the AS5311's status and parity bits).
- Rules the board relies on: GP2, GP3, GP10-12 and GP15 stay inputs while PWR_OK (GP13) is low; the digital input
  buffers on GP26-28 are off while they read analog (erratum E9); GP23 is high while sampling (the Pico's regulator
  in PWM mode, for less ripple on the ADC); each ACS724 channel is zeroed before every stroke; pull-ups on GP1, GP4
  and GP5 while J12 is empty; and an over-travel input that isn't fitted is ignored by configuration, not by a
  jumper.
- An `ftctl` backend for the BYU piston (move, home, position, the stroke-current trace) with the Zaber piston's
  interface. Issue 490's `stroke.py` then gets a second load source, the supply-current traces, for both the piston
  and the recoater.
- None of it waits on the board: it runs on a bare Pico 2 with a breadboard driver stage from the day the piston's
  parts arrive.

## For later: the Pi I/O HAT

![The Pi I/O HAT's block diagram: the Pi's side, the isolation barriers, the 24 V field side and the isolated 4-20 mA side, with the bought parts off the board and the safety chain read, never driven](img/hat-block.png)

[SVG](img/hat-block.svg). `python draw_later.py` redraws both later boards' diagrams, and `python later_parts.py
--live` re-reads their parts.

A concept for the second JLC order, after first coupons. One board on the Pi 5's 40-pin header would take over the
field I/O that two stacked MCC HATs, the opto board, the DIN output modules and a USB adapter share today
(io-list P-01 to P-04):

- **16 isolated 24 V inputs** (two ISO1228s on SPI0): the opto board's ten, the loop-flow switch (on an MCC 128
  channel through a divider today, because no GPIO is left, G-11) and five spares. Each reads a device's own contact,
  never a tap on the chain.
- **8 isolated high-side outputs** (an ISO8200BQ, fed by a 74HC595): the seven relays left once the vibrator moves
  to the piston and hopper board, and BLOWER. Its OUT_EN is pulled low and needs both a GPIO and the watchdog, so
  the outputs stay off while the Pi boots, which fixes the floating MOS inputs C3's note describes.
- **8 isolated 4-20 mA inputs** (two ADS1115s behind an ISO1540 and an isolated 5 V), across 249 Ω shunts with a PTC
  and a TVS on each: box O₂ ppm and %, room O₂, frost point, and spares for pressure transducers. The room O₂
  monitor's alarm relay stays wired into K4's coil; the HAT only logs its 4-20 mA.
- **6 thermocouples** (MAX31856s, with open-thermocouple detection): the MCC 134's four and back-reflection rank
  10's two. They are not isolated from the Pi, so the thermocouples stay ungrounded, as T-05 already specifies.
- **Isolated RS-485** (an ADM2587E, with its own isolated supply) for the SOLO PIDs, in place of the USB adapter.
- **A hardware watchdog** (TPS3823): if `ftctl` stops kicking it, the outputs drop.

<!-- BEGIN hat-parts -->
| What it does | Part | Qty | Digi-Key: stock, price at 1 | Extended |
|---|---|---:|---|---:|
| 16 isolated 24 V inputs (IEC 61131-2), 8 a chip, read over SPI: the opto board's ten (SAFETY_OK, the laser's READY, PS_ACTIVE and EMISSION, LIMIT_OK, ROOM_O2_OK, WATER_OK, LID_CLOSED, K1_ON, SIGN_LIT), LOOP_FLOW_OK and five spare | ISO1228DFBR | 2 | [ISO1228DFBR](https://www.digikey.com/en/products/detail/texas-instruments/ISO1228DFBR/22474916): 0, $4.52, none in stock (26-week lead) | $9.04 |
| 8 isolated high-side outputs, 0.7 A each, with current limit and thermal shutdown, in place of the Weidmüller MOS modules: ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, HEAT_EN, LEDS, BEACON and BLOWER (VIBRATOR moves to the piston and hopper board). Parallel inputs; OUT_EN pulled low, so the outputs stay off until the Pi has written a state and the watchdog runs | ISO8200BQTR | 1 | [ISO8200BQTR](https://www.digikey.com/en/products/detail/stmicroelectronics/ISO8200BQTR/9916197): 4,906, $7.55 | $7.55 |
| shift register: SPI0 to the ISO8200BQ's eight parallel inputs (the Pi has too few spare GPIOs) | 74HC595PW,118 | 1 | [74HC595PW,118](https://www.digikey.com/en/products/detail/nexperia-usa-inc/74HC595PW-118/946653): 457,926, $0.26 | $0.26 |
| 4-20 mA inputs, 16-bit, 4 a chip, across 249 Ω shunts: box O₂ ppm, box O₂ %, room O₂ (read only: its alarm relay stays in K4's coil), frost point, and four spare for pressure transducers | ADS1115IDGSR | 2 | [ADS1115IDGSR](https://www.digikey.com/en/products/detail/texas-instruments/ADS1115IDGSR/2231567): 72,100, $5.59 | $11.18 |
| isolated I²C for the 4-20 mA ADC | ISO1540DR | 1 | [ISO1540DR](https://www.digikey.com/en/products/detail/texas-instruments/ISO1540DR/3587222): 0, $4.68, none in stock (26-week lead) | $4.68 |
| isolated 5 V for the 4-20 mA side | R1SX-0505/H-R | 1 | [R1SX-0505/H-R](https://www.digikey.com/en/products/detail/recom-power/R1SX-0505-H-R/6708869): 7,902, $5.38 | $5.38 |
| type K thermocouples with cold-junction compensation and open-thermocouple detection: the MCC 134's four and back-reflection rank 10's two | MAX31856MUD+T | 6 | [MAX31856MUD+T](https://www.digikey.com/en/products/detail/analog-devices-inc-maxim-integrated/MAX31856MUD-T/5050206): 62,236, $14.26 | $85.56 |
| isolated RS-485 with its own supply: the SOLO PIDs and any Modbus device | ADM2587EBRWZ | 1 | [ADM2587EBRWZ](https://www.digikey.com/en/products/detail/analog-devices-inc/ADM2587EBRWZ/2261070): 0, $17.36, none in stock (52-week lead) | $17.36 |
| watchdog: the outputs' enable drops if ftctl stops kicking it | TPS3823-33DBVR | 1 | [TPS3823-33DBVR](https://www.digikey.com/en/products/detail/texas-instruments/TPS3823-33DBVR/277000): 72,172, $1.65 | $1.65 |
| the HAT's ID EEPROM (the Pi's ID_SD and ID_SC) | 24LC32AT-I/OT | 1 | [24LC32AT-I/OT](https://www.digikey.com/en/products/detail/microchip-technology/24LC32AT-I-OT/2059640): 10,706, $0.44 | $0.44 |
| Pluggable terminals, TVS and fuses on every field line, passives (estimate) | – | – | – | $25-40 |
| The PCB and JLC's assembly, a share of an order (estimate) | – | – | – | $40-80 |
| **A board** | | | | **$208-263** |

The parts read live come to $143.10 a board. Read live through Digi-Key's API (v4), 2026-12-17T09:22Z to 2026-12-17T09:23Z UTC.
<!-- END hat-parts -->

**Against what it replaces:** about $690 of bought boards a machine (BOM, live): the MCC 134 ($153) and MCC 128
($199), seven Weidmüller MOS modules once the piston and hopper board takes the vibrator's ($35.79 each, live), the
opto board and its carrier ($40), the USB-RS485 adapter ($13) and issue 490's input module (about $35, estimate). The
PLC-RSC relays stay at the loads either way.

**Why later, not now:**
- It sits on the critical path from the first purge (O₂, valves, heaters), and the bought stack is in stock today.
- Its first spin carries the layout risk (isolation, ADC noise beside 24 V switching), and `ftctl` needs new drivers
  (`pinode.py` uses MCC's `daqhats` today).
- It pays off on a second machine and a tidier cabinet, once the I/O list stops moving. Three of its isolators
  (ISO1228, ISO1540, ADM2587E) have none in stock at Digi-Key today, with 26- to 52-week leads, so check JLC's
  stock or pick second sources when the time comes.

## For later: the photodiode front end

![The photodiode front end's block diagram: the PDA36A2 stays, the box splits its output and amplifies the return photodiodes, with the trip going out through an optocoupler to the gate permit](img/pd-block.png)

[SVG](img/pd-block.svg).

A concept for the second order. **The PDA36A2 stays for the coaxial channel:** its gain, bandwidth and NEP are
published and calibrated, which papers need. One board in a cast box would:

- **split** the PDA36A2's 0-10 V into two buffered copies (an OPA2810 on ±12 V), one to the PicoScope and one to
  MON10's front end, so neither loads the other;
- **amplify each return photodiode** (issue 451's return ring, or the MON4 branch's 1070 nm pick-off): an InGaAs
  photodiode into an OPA380 transimpedance amplifier with four gains, picked by a DIP switch like the PDA36A2's knob,
  then scaled to 0-10 V for the PicoScope. Silicon's response falls steeply past 1000 nm, hence InGaAs at 1070 nm;
- **trip** a latch when the return passes a threshold set at commissioning, and send it through an optocoupler to
  the gate-permit input. That is machine protection, not the safety chain. The Pi reads and resets the latch.

<!-- BEGIN pd-parts -->
| What it does | Part | Qty | Digi-Key: stock, price at 1 | Extended |
|---|---|---:|---|---:|
| *The split:* dual op amp on ±12 V, high-impedance input: the PDA36A2's 0-10 V split into two copies, one to the PicoScope and one to MON10's front end | OPA2810IDR | 1 | [OPA2810IDR](https://www.digikey.com/en/products/detail/texas-instruments/OPA2810IDR/10715569): 3,890, $6.40 | $6.40 |
| *The split:* SMA jacks: the PDA36A2 in, two copies out | 132134 | 3 | [132134](https://www.digikey.com/en/products/detail/amphenol-rf/132134/1011907): 17,597, $7.30 | $21.90 |
| *Each return channel:* InGaAs photodiode, 1 mm, 800-1750 nm, lens-top TO-46: a return photodiode at 1070 nm (the MON4 branch's pick-off, or one on issue 451's return ring); a Si diode's response falls steeply past 1000 nm | MTPD1346D-100 | 1 | [MTPD1346D-100](https://www.digikey.com/en/products/detail/marktech-optoelectronics/MTPD1346D-100/5866635): 591, $17.63 | $17.63 |
| *Each return channel:* transimpedance amplifier, 90 MHz gain-bandwidth, 50 pA bias at most, for photodiodes | OPA380AIDGKR | 1 | [OPA380AIDGKR](https://www.digikey.com/en/products/detail/texas-instruments/OPA380AIDGKR/1572636): 10,988, $6.71 | $6.71 |
| *Each return channel:* 4:1 switch, 20 pA off-leakage at most, on the ±12 V: four feedback resistors, 10 kΩ to 10 MΩ, picked by a DIP switch like the PDA36A2's gain knob | TMUX6104PWR | 1 | [TMUX6104PWR](https://www.digikey.com/en/products/detail/texas-instruments/TMUX6104PWR/9608032): 14,630, $7.21 | $7.21 |
| *Each return channel:* low-noise 5 V for the TIA, from the +12 V (the OPA380 runs on 2.7-5.5 V) | ADP7118ARDZ-5.0-R7 | 1 | [ADP7118ARDZ-5.0-R7](https://www.digikey.com/en/products/detail/analog-devices-inc/ADP7118ARDZ-5-0-R7/5011958): 6,398, $2.83 | $2.83 |
| *Each return channel:* dual op amp on ±12 V: the TIA's 0-4.4 V scaled to 0-10 V for the PicoScope, and a copy for the trip | OPA2810IDR | 1 | [OPA2810IDR](https://www.digikey.com/en/products/detail/texas-instruments/OPA2810IDR/10715569): 3,890, $6.40 | $6.40 |
| *Each return channel:* SMA jack: the return signal out to the PicoScope | 132134 | 1 | [132134](https://www.digikey.com/en/products/detail/amphenol-rf/132134/1011907): 17,597, $7.30 | $7.30 |
| *Each return channel:* fast comparator: the trip, against a threshold set at commissioning | TLV3501AIDBVR | 1 | [TLV3501AIDBVR](https://www.digikey.com/en/products/detail/texas-instruments/TLV3501AIDBVR/1669420): 30,746, $4.64 | $4.64 |
| *Each return channel:* latch: holds the trip until the Pi resets it | SN74LVC1G74DCUR | 1 | [SN74LVC1G74DCUR](https://www.digikey.com/en/products/detail/texas-instruments/SN74LVC1G74DCUR/2195376): 0, $0.60, none in stock (26-week lead) | $0.60 |
| *Each return channel:* optocouplers: the trip out to the gate-permit input (machine protection, not the safety chain), and the Pi's reset in | TLP291(GB-TP,SE | 2 | [TLP291(GB-TP,SE](https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TLP291-GB-TP-SE/4562874): 1,245,466, $0.56 | $1.12 |
| *The box:* isolated ±12 V, 3 W, from the 24 V | RS3-2412D | 1 | [RS3-2412D](https://www.digikey.com/en/products/detail/recom-power/RS3-2412D/2321446): 4,550, $19.94 | $19.94 |
| *The box:* cast aluminum box, the shield | 1590BBK | 1 | [1590BBK](https://www.digikey.com/en/products/detail/hammond-manufacturing/1590BBK/460330): 848, $14.71 | $14.71 |
| *Option:* Si PIN photodiode, 7 mm², 420-1120 nm, 72 pF at 0 V: the same TIA with this diode would make a coaxial channel in place of a PDA36A2 on a later machine | BPW 34 S-Z | 1 | [BPW 34 S-Z](https://www.digikey.com/en/products/detail/ams-osram-ag/BPW-34-S-Z/1893856): 333,816, $1.20 | $1.20 |
| Precision feedback resistors, C0G capacitors, other passives (estimate) | – | – | – | $3-5 |
| The PCB, a share of an order (estimate) | – | – | – | $5-10 |
| **A box: the split and one return channel** | | | | **$125-132** |
| **Each more return channel** | | | | **$54** |

A Si coaxial channel on the same board, in place of a PDA36A2 ($400.01, BOM), would add about $32 in parts. Read live through Digi-Key's API (v4), 2026-12-17T09:22Z to 2026-12-17T09:23Z UTC.
<!-- END pd-parts -->

**The transimpedance stage's bandwidth at each gain,** from the OPA380 datasheet's equations (SBOS291: the feedback
capacitor for a Butterworth response, and f₋₃dB = √(GBW / (2π R<sub>F</sub> C<sub>TOT</sub>))), with each diode's
capacitance at 0 V. Bold is under bom-full's 100 kHz target for the PDA36A2:

<!-- BEGIN pd-tia -->
| Gain (feedback resistor) | BPW34 S (coaxial): C<sub>F</sub>, bandwidth | MTPD1346D-100 (return): C<sub>F</sub>, bandwidth |
|---|---|---|
| 10 kV/A | 5.0 pF, 4.3 MHz | 4.6 pF, 4.7 MHz |
| 100 kV/A | 1.4 pF, 1.4 MHz | 1.3 pF, 1.5 MHz |
| 1 MV/A | 0.3 pF, 434 kHz | 0.3 pF, 473 kHz |
| 10 MV/A | none (its stray 0.2 pF), **80 kHz** | none (its stray 0.2 pF), **80 kHz** |
<!-- END pd-tia -->

**An ngspice check** (`python pd_sim.py`) runs the stage with TI's own OPA380 model, which the script downloads from
ti.com and checks against its sha256 (it is TI's, so it isn't committed here). Each gain has its feedback capacitor
from equation 1, the gain switch's on-resistance and capacitances, and each diode's capacitance and shunt resistance
from its datasheet. Bandwidth and noise are taken at mid-scale, as TI's own curves are; the step starts from dark:

<!-- BEGIN pd-sim -->
| Diode | Gain | C<sub>F</sub> | Bandwidth: equation 2, ngspice (peaking) | 10-90 % rise, overshoot | From dark with the first draft's 0.1 V reference | Output noise to 20 MHz | Input noise at 10 kHz (NEP) | Full scale |
|---|---|---:|---|---|---|---:|---|---:|
| MTPD1346D-100 | 10 kV/A | 4.76 pF | 4.73 MHz, 4.68 MHz (0.0 dB) | 75 ns, 4 % | 2.29 MHz (4.4 dB) | 0.25 mV rms | 7.56 pA/√Hz (17.99 pW/√Hz at 1070 nm) | 928.6 µW at 1070 nm |
| MTPD1346D-100 | 100 kV/A | 1.51 pF | 1.49 MHz, 1.38 MHz (0.0 dB) | 252 ns, 2 % | 741 kHz (4.2 dB) | 0.45 mV rms | 0.98 pA/√Hz (2.33 pW/√Hz at 1070 nm) | 92.9 µW at 1070 nm |
| MTPD1346D-100 | 1 MV/A | 0.48 pF | 473 kHz, 372 kHz (0.0 dB) | 909 ns, 0 % | 219 kHz (1.9 dB) | 0.84 mV rms | 0.36 pA/√Hz (0.86 pW/√Hz at 1070 nm) | 9.3 µW at 1070 nm |
| MTPD1346D-100 | 10 MV/A | 0.20 pF | 80 kHz, **59 kHz** (0.0 dB) | 6.06 µs, 0 % | 35 kHz (0.0 dB) | 1.78 mV rms | 0.31 pA/√Hz (0.75 pW/√Hz at 1070 nm) | 0.9 µW at 1070 nm |
| BPW 34 S | 10 kV/A | 5.19 pF | 4.34 MHz, 4.37 MHz (0.0 dB) | 78 ns, 4 % | 2.14 MHz (4.5 dB) | 0.26 mV rms | 7.52 pA/√Hz (12.13 pW/√Hz at 850 nm) | 629.0 µW at 850 nm |
| BPW 34 S | 100 kV/A | 1.64 pF | 1.37 MHz, 1.29 MHz (0.0 dB) | 273 ns, 2 % | 692 kHz (4.2 dB) | 0.47 mV rms | 0.96 pA/√Hz (1.55 pW/√Hz at 850 nm) | 62.9 µW at 850 nm |
| BPW 34 S | 1 MV/A | 0.52 pF | 434 kHz, 347 kHz (0.0 dB) | 989 ns, 0 % | 200 kHz (1.9 dB) | 0.89 mV rms | 0.38 pA/√Hz (0.61 pW/√Hz at 850 nm) | 6.3 µW at 850 nm |
| BPW 34 S | 10 MV/A | 0.20 pF | 80 kHz, **60 kHz** (0.0 dB) | 6.06 µs, 0 % | 33 kHz (0.0 dB) | 2.02 mV rms | 0.34 pA/√Hz (0.55 pW/√Hz at 850 nm) | 0.6 µW at 850 nm |

Simulated 2026-12-17 in ngspice with TI's OPA380 model (SBOC035 rev. B). Bold is under bom-full's 100 kHz target.

Sources of the diode figures: MTPD1346D-100: Marktech's datasheet (2024-12-03): 60 pF at 0 V, a shunt resistance of 2 MΩ (typical, at 10 mV), and 0.42 A/W at 1070 nm from its quantum-efficiency curve (about 49 %); BPW 34 S: ams OSRAM's datasheet: 72 pF at 0 V and 0.62 A/W at 850 nm; a shunt resistance of 1 GΩ (estimate, from its 2 nA dark current at 10 V).
<!-- END pd-sim -->

What it shows:

- **Equation 1's capacitors give a flat response,** and TI's model lands 1-26 % below equation 2's bandwidth, the
  gap growing with gain. **The top gain, 10 MV/A, misses the 100 kHz target** (about 60 kHz). 1 MV/A, at about
  370 kHz, is the highest gain that meets it. A 3 MΩ fourth resistor would (182 kHz in the same model, with 0.27 pF
  and no peaking), unless a slow, sensitive range is wanted.
- **The reference moved from 0.1 V to 0.5 V.** With the anode and the non-inverting input at 0.1 V, the output
  idles just above the OPA380's swing limit, and near dark the loop slows and peaks: at 100 kV/A the bandwidth
  halves to about 740 kHz, with 4 dB of peaking. From 0.25 V up the response is the same from dark to full scale.
  The cost is a tenth of the output range (0.5-4.4 V), which the scaling stage takes back.
- **Noise:** at 10 kHz the OPA380's own voltage noise (67 nV/√Hz there, from its auto-zero design) sets the input
  noise at the low gains, 7.6 pA/√Hz at 10 kV/A. At the high gains the feedback resistor and the InGaAs diode's low
  2 MΩ shunt resistance set it, about 0.3 pA/√Hz. The output noise up to the PicoScope's 20 MHz leaves 66-84 dB
  between it and full scale; a filter at each gain's bandwidth would gain more.
- **Not checked here:** the OPA2810 scaling stage, the trip comparator, the layout's parasitics, and interference
  from the laser's supply and the stepper drives. Those are the third drafted ping's work ([`pings.md`](pings.md)).

**Why later:** MON4, MON8 and MON10 are deferred until after first coupons (budget-35k cuts 1 and 3), so there is
nothing to amplify before then. And a transimpedance amplifier beside a 400 W laser's supply and stepper drivers
lives or dies by its layout and shielding, which is easier to get right once the cabinet is built and its noise can
be measured.

## The safety chain stays off custom boards

**Nothing in the safety chain goes on a custom board.** That covers:
- the Omron G9SE-201 safety relay and its two outputs into the laser's interlock loops;
- the E-stop, the lid switch (D4NS-2CF), the beam-tube switch, the key switch and the SAFETY RESET and LASER START
  buttons;
- the four bimetal switches (67L075) on the beam tube and window ring;
- K3 (the scan controller's /STOP from the chain), K4 (the room O₂ monitor's argon cut), K5 (the door sign), K6 (the
  cooling string's force-guided relay) and K7 (the loop pump's contactor);
- K1 and K2 (the heater contactors), the CN708 limit and its thermocouple;
- the room O₂ monitor's alarm relay, and the box pressure switch in the loop blower's coil (option).

A custom board may **read** the chain, and only through a contact of its own: issue 490's monitor inputs use each
device's spare contact (the E-stop's fourth block, the lid switch's NO, the key's fourth block), never a tap on the
chain's wiring, because a tap shorted to 24 V would bridge every contact upstream of it. The inputs are opto-isolated,
the board takes no power from the chain, and the chain works with the board unplugged. That holds for issue 551's
board too: its interlock inputs are read-only, and its watchdog dropping the gate is a process function on top of the
G9SE's outputs, not instead of them. Issue 550's gate-permit board (row 12) follows the same rule: it ANDs permits into
the laser's modulation input to protect the laser, the optics and the bed from software, and its own design note keeps
it out of the chain and out of the performance-level count.

If EHS asks for the piston or the recoater to stop when the lid opens, that becomes a safety function: do it with
listed parts (a third safety output, or a listed relay in the drives' supply), not on the piston and hopper board.

## One JLC order with issue 551

- **Order 1, now:** 551's scan controller and the piston and hopper board, as two designs in one JLCPCB order, one DHL
  shipment and one customs entry. The cap check prices this board's share lean: 5 PCBs with 2 assembled, the
  through-hole parts (headers, the Pico's sockets, the isolated DC-DC) bought from LCSC to ship with the order and
  soldered at BYU.
- **Shared with 551's draft** (PR 555's `kicad/design.py`, read at 08:35 UTC): the Pico 2, the CA-IS3741HW isolator,
  the SMBJ58A TVS, the 5.08 mm 2-way header for power and the B5819W Schottky. Each layout run should take the other's
  sheets where they match: the USB and status-LED blocks and the 24 V input protection. The topologies differ: 551 runs
  its logic from the 24 V through a non-isolated buck and isolates three sides from it (the galvo head, the laser
  and four opto-coupled field inputs); this board isolates the logic from every field supply instead, because it
  takes three of them (24, 12 and 48 V) and its Pico shares the Pi's ground over USB.
- **Order 2, after first coupons:** the Pi I/O HAT and the photodiode front end (with MON10's), if they are still
  wanted then.

Timing (estimates): an order placed by about Dec 22 is built in 5-7 days and ships by DHL in 3-5, so it lands in
the first week of January, after BYU's winter closure. One placed after about Jan 10 arrives too late to bring up
before first coupons, and Chinese New Year (Feb 6, 2027) slows JLC from late January.

## Cost under the $35,000 cap

`python cap_check.py` copies budget-35k into a temporary folder and runs budget-35k's own `budget.py` three times:
as merged, with the board's rows from [`out/budget-adds.csv`](out/budget-adds.csv) and
[`out/budget-decisions.csv`](out/budget-decisions.csv), and with the fuses too
([`out/cap-check.txt`](out/cap-check.txt)):

<!-- BEGIN cap-table -->
| | `now` total | Against the cap |
|---|---:|---|
| budget-35k as merged (with PR 557's T3 bed) | $34,746 | PASS, $254 under |
| + A23, the piston and hopper board: 5 PCBs, 2 assembled, with 2 Pico 2s, plugs, duty and half the DHL shipment (upper end of $161-232, parts live 10:03 UTC on 2026-12-17); less A11, the Teensy 4.1 ($31.50), and one PLC-RSC relay and one MOS module (B0397, B0398 trimmed by one each) | $34,894 | PASS, $106 under |
| + A24, six 24 V branch fuse terminals with fuses and an end cover ($68.85, live) | $34,963 | PASS, $37 under |
<!-- END cap-table -->

Three things to know:

- **The headroom is nearly gone.** PR 557 put the T3 bed in the `now` list this morning, leaving $254. The board fits
  only in its lean form (2 of its 5 PCBs assembled, on a printed DIN carrier), and with the fuses $37 is left.
- **budget-35k may be under-priced by about $140.** bom-full prices the Weidmüller MOS output module (B0398) at
  $15.84. Digi-Key's API reads $35.79 today (08:39 UTC, 287 in stock, $31.87 at 10), and parts.csv C3 has $26.83 from
  Standard Electric Supply (Dec 10). At Digi-Key's price the 7 modules left after the trim add about $140, which
  is more than the headroom. Re-read it before ordering.
- **Issue 551's board needs room too.** Issue 549's PR 556 moves the Windows PC to `later`, which its own run puts at
  about $345 off (from $32,161 to $31,816 on the base before PR 557). 551's board has to fit in that, less whatever
  the MOS price takes.

To make the rows real, copy them into budget-35k's `adds.csv` and `decisions.csv` (numbered after 551's rows) and run
`budget.py` there.

## Follow-up pings

[`pings.md`](pings.md) has three drafts, modeled on issue 551, for Sterling to post as new issues:

1. **Now:** the piston and hopper board's KiCad layout, ngspice and interference simulations, firmware, housing and
   a narrated layout video, in one JLC order with 551's board. Post it soon enough for its run to finish before
   about Dec 22.
2. **After first coupons:** the Pi I/O HAT.
3. **After first coupons:** the photodiode front end (MON4's split, issue 451's return ring, MON10's front end).

## Not done yet

- **No KiCad project, layout or Gerbers.** The schematic is a drafted netlist in Python (`phb_netlist.py`), checked
  for isolation and drawn as three net-label sheets. The footprints, the layout and its DRC, the ngspice and
  interference checks, the firmware, the housing and the video are the first drafted ping's work.
- **Bench checks that only the parts can settle** are listed under [Open design checks](#open-design-checks): what
  the CL42T's ENA does, the stroke-current noise on the piston kit, the prox switches and the AS5311's cable.
- **The over-travel switches in budget-35k:** A12 still buys two normally open DW-AS-623s. The normally closed
  DW-AS-624 that open check 3 asks for is priced from an archived sheet ($20), not read live: AutomationDirect's page
  needs the lab's Pi rig.
- **Digi-Key wasn't read for the three parts the review changed** (SN74ACT126BQAR, SN74AHCT126PWR, URB2405S-6WR3):
  this run used up the API's 1,000 calls for the day. JLC was read live for them, and it is JLC's price the estimate
  uses. `python phb_parts.py --live` after 00:00 UTC fills in Digi-Key.
- **The budget rows are proposed, not merged.** A23, A24 and the two trims are in `out/budget-adds.csv` and
  `out/budget-decisions.csv`. `cap_check.py` applies them to copies of budget-35k, and the fast-track branch's BOM is
  unchanged, so this survey's rows, 549's and 551's are merged once, in one place, by whoever settles the cap.
- **The Weidmüller MOS module's price** is flagged, not settled: $15.84 in bom-full against $35.79 on Digi-Key today.
- **The boards for later** (the Pi I/O HAT, the photodiode front end) have block diagrams, key parts read live and
  costs, but no schematics or simulations. Their pings wait until after first coupons.
