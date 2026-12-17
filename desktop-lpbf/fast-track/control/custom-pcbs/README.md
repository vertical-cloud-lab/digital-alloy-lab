# FT-1: which subsystems warrant a custom PCB (issue 552)

For [issue 552](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/552), 2026-12-17. The scan controller
(a Pico 2 driving the hurrySCAN 25 over XY2-100, the laser gate and its 0-10 V) has its own issues, 549 and 551. This
folder surveys everything else in FT-1's cabinet and I/O list ([`../README.md`](../README.md),
[`../io-list.csv`](../io-list.csv), `parts.csv`'s C rows, [`../../cad/ft_electrical.py`](../../cad/ft_electrical.py),
[`../../cooling/`](../../cooling/README.md), the MON rows) and says, for each candidate, custom now, custom later or
keep off-the-shelf. Nothing here has been built, ordered or reviewed. Prices are labeled: **live** (read today through
Digi-Key's or JLCPCB's API, with the time), **BOM** (`bom-full` and `budget-35k` as merged in PR 547) or **estimate**.

## The answer

- **One more board now: the piston and hopper board.** It rides in the same JLCPCB order as issue 551's scan
  controller. A Pico 2 runs the BYU-built screw piston's bought closed-loop driver (step and direction), reads its
  linear scale and its home and over-travel switches, measures the driver's supply current on every stroke, and
  drives the hopper's vibration motor through an H-bridge that brakes it and measures its current.
  - **Why now:** without it, the BYU-built piston has no stroke-load check. Issue 490's check reads a Zaber
    encoder's following error, and the `now` plan replaced the Zaber piston with the BYU-built one, whose CL42T driver
    gives no current or following-error readout, only an alarm output (StepperOnline's listing; to confirm in its
    manual). The piston needs a small controller board anyway (the plan lists a Teensy 4.1 for it).
  - **What it replaces:** the Teensy 4.1, a perfboard of optos and level shifters, and the vibrator's changeover relay
    and its MOS output module.
  - **What it keeps bought:** the CL42T driver itself, the 12 V and 48 V supplies, and every relay at a field load.
- **Nothing in the safety chain goes on a custom board.** The G9SE-201 safety relay, the E-stop, the lid, beam-tube
  and key switches, the four bimetal switches, the relays K1-K7 (heater contactors, the RTC's /STOP relay, the
  room-O₂ argon cut, the door sign's and the cooling string's force-guided relays, the pump contactor), the CN708
  over-temperature limit and the room O₂ monitor's alarm relay all stay bought parts from their makers. No custom board powers,
  switches, taps or bridges any of them (see [below](#the-safety-chain-stays-off-custom-boards)).
- **Custom later, in a second JLC order after first coupons:**
  - one Pi I/O HAT, once the I/O list stops moving: isolated inputs and outputs, 4-20 mA, thermocouples, RS-485 and a
    hardware watchdog. It replaces the MCC HATs, the opto board, the RS-485 adapter, issue 490's input module and the
    MOS modules, about $700 of bought boards a machine, but it is on the critical path from the first purge;
  - one photodiode front end: MON4's buffered split, the return-ring photodiodes and MON10's front end. All of their
    optics are deferred until after first coupons.
- **Keep off-the-shelf:**
  - heater control (SOLO PIDs, SSRs, the CN708 limit and K1/K2);
  - the LED driver (BuckPuck);
  - power distribution, with per-branch fuses added on the 24 V bus, which has none today;
  - the read-only interlock monitor (issue 490's input module);
  - the laser interface breakout and the ±15 V head supply.
- **Cost:** about **$150-300 more** in the `now` list for the piston and hopper board (5 boards from JLC, its
  off-board parts and the duty, minus the parts it replaces), plus **about $60-120** for 24 V branch fuses. Both fit
  under the cap's $2,839 headroom, beside 551's board ([below](#cost-under-the-35000-cap)).

<!-- BEGIN verdicts -->
| # | Candidate | What it replaces | Cost: bought vs custom | Reliability (connectors, isolation, noise, certification) | LSO and EHS | Schedule vs first coupons (Jan 26-27) | Student effort | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | **Piston and hopper board** (screw-piston controller, linear-scale reader, stroke current; hopper H-bridge with current sense) | Teensy 4.1 (A11, $31.50 BOM); a perfboard of optos and level shifters (~$30, estimate); the VIBRATOR relay and its MOS module ($16.61 + $35.79, live) | bought route ~$80-110; custom ~$40-60 a board at 5 from JLC (estimate; parts live below) | pluggable terminals, not jumper wires beside a stepper driver; opto-isolated 24 V inputs; a hardware watchdog stops the step pulses and the vibrator; 24 V TVS and reverse-polarity protection. The CL42T stays bought | not a safety function. Over-travel is machine protection (the CL42T also alarms at a stall) | the piston's parts arrive about Jan 7; the board rides with 551's order (order by about Dec 22, here about Jan 5-9, estimate). The firmware runs on a bare Pico 2 too, so a breadboard version runs first coupons if the board is late | 25-40 h: schematic from 551's blocks, layout, firmware, `ftctl` backend (the firmware and backend are needed for the BYU piston either way) | **custom now** |
| 2 | **Hopper vibration-motor driver with current sensing** | as row 1 (it is on the same board) | $52.40 bought (relay + MOS, live); custom about $3 of parts on board 1 (DRV8876 $0.73 at JLC, live) | an H-bridge brakes the motor as the relay's NC contact does; its current shows a stalled motor, an open lead or a stuck shutter solenoid; the MCU times the pulse to about 1 ms, not the Pi's poll | not safety | as row 1 | +5-10 h on row 1 | **custom now, on board 1** |
| 3 | **Pi I/O HAT**: isolated DI and DO, 4-20 mA, thermocouples | MCC 134 ($153), MCC 128 ($199), 8 Weidmüller MOS ($286 live), opto board and carrier ($40), USB-RS485 ($13), 490's Modbus input module (~$35, estimate): about $725 (BOM, live) | custom about $150-250 a board (estimate); the 8 PLC-RSC relays ($16.61 each, live) stay either way | today: three stacked HATs, a ribbon and many short jumpers, and MOS inputs that float at boot (C3's note). A HAT gives defined boot states, a hardware watchdog and TVS on every field input, but its first boards carry the layout risk (isolation, ADC noise next to 24 V switching) | none of it is safety: heaters and gas have hardware cut-offs without the Pi (K1, K2, CN708, K4). The MCC, opto and Waveshare boards aren't listed either, so a HAT loses no listing; the listed relays stay at the loads | on the critical path from the first purge (O₂, valves, heaters). Bought: in stock now. Custom: design, JLC and bring-up end in late January at best | 60-100 h plus new drivers in `ftctl` (`pinode.py` uses MCC's `daqhats` today) | **keep off-the-shelf now; custom later** |
| 3a | – SSR drivers for the heaters | nothing: the SOLOs' 14 V pulse drives the Crydom D1D20s directly | – | the standalone SOLOs keep control running without the PC, by design | the CN708 and K2 limit is a hardware layer for the hot plate | – | – | **keep off-the-shelf** |
| 3b | – the chiller and flow relays | K5/K6 (force-guided, the cooling string into both G9SE channels) and K7 (the pump's contactor) | – | listed force-guided relays and a contactor | **in or beside the safety chain** | – | – | **keep off-the-shelf; never custom** |
| 4 | **Photodiode front end** (MON4's coaxial channel, the return-ring photodiodes of issue 451, the buffered split) | PDA36A2 ($400.01 BOM) and its supply per channel; the return photodiode (about $1,000, estimate); the split that MON10's front end needs anyway | bought ~$400-500 a channel; custom ~$30-60 a channel in parts (estimate) | the PDA36A2's gain, bandwidth and NEP are published and calibrated, which papers need. A custom TIA beside a 400 W laser's supply and stepper drivers lives or dies by its layout and shielding | a monitoring signal, not safety; a return-photodiode trip on the gate would be machine protection | MON4, MON8 and MON10 are deferred until after first coupons (budget-35k cuts 1 and 3): nothing to amplify before then | 30-60 h with the noise debugging | **custom later** (split, return ring, MON10 front end); the PDA36A2 stays for the coaxial channel |
| 5 | **LED driver** for the build-plate lights | two LEDSupply BuckPuck 3021 (budget-35k's BYU-built lights, $153-193 for the set, BOM) | custom saves about $40 (estimate) | the BuckPuck is potted and proven, with a dimming input for the Pi | not safety | the lights and camera are deferred (MON1, MON2) | 5-10 h | **keep off-the-shelf** |
| 6 | **Interlock and status monitor** (read-only) | 490's Waveshare 8-input Modbus module (P-10) and the opto board's SAFETY_OK and laser-status inputs | ~$35 bought; custom ~$30-60 (estimate) | a custom one could time-stamp every contact to about 10 µs and show which opened first; the module polls at the bus rate | reviewers will ask whether the monitor can touch the chain. With each device's own spare contact (490's S-18 to S-21) through opto inputs it can't, and a bought module is easier to show | not needed for first coupons | 20-30 h | **keep off-the-shelf**; first-out time stamps later, on the HAT. **Never part of the chain** |
| 7 | **Power distribution and fusing** | Q1-Q4 breakers (AC), F1 15 A (heater bus), F2 1 A (door sign); the 24 V control bus (SDR-240-24, 10 A) has **no branch fuses** | fuse terminals $9.39 each (Phoenix UT 4-HESI, live), about $60-120 for six branches; a 4-channel electronic breaker with a status contact $116.29 (Phoenix CBMC E4, 2906032, live); custom eFuse board ~$40-80 (estimate) | listed fuse terminals and breakers are what an electrician expects in the cabinet | the hardest board to defend: power at 10 A, where reviewers want listed parts | fuse terminals are in stock and go in with the cabinet | 2-4 h | **keep off-the-shelf; add branch fuses** |
| 8 | **Heater control** (2 SOLO, 2 SSR, CN708, K1, K2) | – | $926 bought (BOM) | standalone and listed; sensor-break action | the CN708 and K2 are the plate's hardware over-temperature layer | – | – | **keep off-the-shelf** |
| 9 | **Laser interface breakout** (the EOS unit's INTERLOCK, MODULATION and RESET connectors; its status outputs) | – | a DIN D-sub-to-terminal module (estimate ~$40-60) | the connectors are unknown until the arrival checks (`../README.md` §5) | the interlock pins carry the safety chain: bought terminals only | after the laser arrives | – | **keep off-the-shelf**; the gate and 0-10 V are 551's |
| 10 | **Scan head ±15 V** (2 × HDR-150-15) | – | – | fuse each rail (io-list H-01) with the same fuse terminals as row 7 | – | – | – | **keep off-the-shelf** |
| 11 | **MON10's front end** (closed loop, option at 0) | Finder 40.52 enable relay, the 0-10 V stage, the clamp and the watchdog | already planned as our own board (about $1,500 for the box, estimate, parts.csv MON10) | reuse 551's isolated 0-10 V stage | the enable relay is a process interlock, not the laser's safety chain | after first coupons, and after export control's answer | with row 4 | **custom later**, with row 4 |
<!-- END verdicts -->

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
G9SE's outputs, not instead of them.

If EHS asks for the piston or the recoater to stop when the lid opens, that becomes a safety function: do it with
listed parts (a third safety output, or a listed relay in the drives' supply), not on the piston and hopper board.

## One JLC order with issue 551

- **Order 1, now:** 551's scan controller and the piston and hopper board, as two designs in one JLCPCB order
  (5 of each, assembled), one DHL shipment and one customs entry. Both use the Pico 2, the same 24 V input protection
  and the same USB and status-LED blocks, so the second board copies the first's schematic sheets.
- **Order 2, after first coupons:** the Pi I/O HAT and the photodiode front end (with MON10's), if they are still
  wanted then.

Timing (estimates): an order placed by about Dec 22 is built in 5-7 days and ships by DHL in 3-5, so it lands in
the first week of January, after BYU's winter closure. One placed after about Jan 10 arrives too late to bring up
before first coupons, and Chinese New Year (Feb 6, 2027) slows JLC from late January.

## Cost under the $35,000 cap

budget-35k (PR 547) puts the `now` list at **$32,161**, $2,839 under the cap. This survey adds (estimates until the
next section's live reads):

| | Now | Note |
|---|---:|---|
| Piston and hopper board: 5 assembled from JLC, its off-board parts and the duty | +$200-350 | shares 551's shipping |
| Less what it replaces: the Teensy 4.1 (A11), one PLC-RSC relay and one MOS module | −$84 | live and BOM |
| 24 V branch fuses: six Phoenix UT 4-HESI terminals and fuses | +$60-120 | live |
| **Net** | **+$180-390** | |

That leaves about $2,450-2,650 under the cap before 551's board, whose own run prices it.

## Not done yet

This is the first push. Still to come in this run: the piston and hopper board's block diagram, its parts with live
Digi-Key and JLC reads, the JLC estimate, a schematic, and the drafted follow-up ping for its layout, simulation and
video.
