# FT-1's scan path without Windows: an XY2-100 controller on a Raspberry Pi Pico 2 (issue 549)

## The answer

1. **Yes, the hurrySCAN 25 takes standard XY2-100.** The listing's head has `DIGITAL_IN` (DB-25 female) and
   `POWER IN` (DE-9 male), so it is SCANLAB's XY2-100 version. On SCANLAB's pin-out sheet that version has CLOCK, SYNC,
   CHAN1 (X), CHAN2 (Y) and STATUS as RS-422 pairs on pins 1-6 (−) and 14-19 (+). The format is the standard one: a
   2 MHz clock, 20-bit frames at 100 kHz, `001` control bits, 16 data bits MSB first, and even parity. The pins are
   the same as on the RTC4's head connector, so one cable fits either controller.
2. **Windows is not a must. Build our own controller as the main path: a plain Pico 2 (RP2350, $5.75), not the
   Pico 2 W, driven from the Pi 5 that is already in the plan.** C firmware on the Pico SDK, with PIO generating the
   frames. Wi-Fi stays off the board. A hardware one-shot drops the laser gate whenever the frames or the firmware's
   heartbeat stop.
3. **Recommendation: (c), led by the controller.** Buy the RTC4 card now as insurance: it is $340, the cheapest RTC4
   on the market, and returnable for 30 days. Don't buy the Windows PC. Test the card once inside its return window,
   in a borrowed Windows PC (CAEDM's, or any lab tower with a PCIe slot). In the same session, capture its XY2-100
   output with the logic analyzer as the reference for our frames. Buy a PC only if the controller misses its bench
   gate on **Jan 12**.
4. **Costs.**
   - **Today's path:** $754.99 ($340 card + $414.99 OptiPlex) before tax.
   - **Recommended `now`:** $485.

     | Item | Cost |
     |---|---|
     | Controller prototype and tools | $144.55 |
     | RTC4 card | $340.00 |
     | **Total** | **$484.55** |

     Rev A boards come later, if the PCB plan says to build them.
   - **`later`:** $0-415 for a PC, only if the fallback is used.
   - **Net change to the $35,000 `now` list:** −$345, from $32,161 to $31,816. Headroom goes from $2,839 to $3,184.
5. **Schedule.**
   - **Bench time:** about 20-40 h to first guide-beam traces, and another 20-40 h to match the RTC4 (delays,
     sky-writing, field correction, watchdog tests).
   - **Coupons:** with the RTC4 in hand, first coupons stay at about Jan 26-27 either way.
   - **Option (b):** the controller alone would put them at risk of a 1-2 week slip.

## 1. Does the hurrySCAN 25 take standard XY2-100?

Yes. Sources:
- SCANLAB, ["hurrySCAN 20, 25, 30: Standard Connector Positions and Pin-Outs"](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf)
  (2021). The sheet shows three versions of the head:

  | Version | Signal connector | Power connector |
  |---|---|---|
  | XY2-100 | 25-pin female D-SUB `DIGITAL IN` | 9-pin male D-SUB `POWER IN` |
  | SL2-100 | 9-pin female | 3-pin FM3W3P |
  | Analog | 25-pin female `ANALOG IN` | — |

- The [listing's photos](https://www.ebay.com/itm/358291508540) (`parts.csv` L3) and `cad/vendor/laser-optics/FIDELITY.md`
  show `DIGITAL_IN` (DB-25 female) and `POWER IN` (DE-9 male): the XY2-100 version.
- The RTC4 manual (Rev. 1.3 e, p. 54): "The 25-pin D-SUB connector for the scan head is compatible with most scan
  heads which use the XY2-100 standard"; its + pins are 14-19, as below.
- The frame format follows sigrok's XY2-100 decoder
  ([libsigrokdecode `decoders/xy2-100`](https://github.com/sigrokproject/libsigrokdecode/tree/master/decoders/xy2-100)),
  which PulseView runs on the logic analyzer in the BOM.

| DB-25 pin (−/+) | Signal | Direction | Notes |
|---|---|---|---|
| 1 / 14 | CLOCK | to head | 2 MHz. Data changes on the rising edge and the head samples it on the falling edge |
| 2 / 15 | SYNC | to head | high for bits 0-18, low for bit 19: marks the frame |
| 3 / 16 | CHAN1 (X) | to head | 20-bit frame: `001`, D15..D0 MSB first, even parity over bits 0-18 |
| 4 / 17 | CHAN2 (Y) | to head | as X |
| 5 / 18 | CHAN3 (Z) | to head | only with the optional z-out connector; otherwise DO NOT CONNECT. FT-1 doesn't drive it |
| 6 / 19 | STATUS | from head | a 20-bit status word each frame, sampled on the rising edge |
| 7-13, 20-25 | — | — | DO NOT CONNECT on the head. The RTC4 has GND on 23 and 24; the head's 0 V comes through POWER IN, so the controller's 0 V ties to the ±15 V supply's 0 V (L6) |

**POWER IN** (DE-9 male): −15 V on 1, 2, 6; GND on 3, 7, 8; +15 V on 4, 5, 9. This is unchanged from the plan (`L6`,
two HDR-150-15 in series).

**Checked on the bench, not on paper** (`PROTOCOL.md`, "Bench items"):
- **Position encoding.** The controller defaults to offset binary (0 to 65535, center 32768) and can switch to two's
  complement with one CONFIG field. GOTO ±1000 bits should move the spot about ±2.7 mm at f = 254 mm.
- **The status bits.** `rtc5.py` decodes SCANLAB's convention: PosAck X/Y on bits 3/4, TempOK on 6, PowerOK on 7.
  The controller reports the raw 20-bit word, and the host decodes it.
- **Head age.** The head is from 2003 and the sheet is current production, so check POWER IN by continuity first, as
  `../README.md` §5 already says.
- **The fastest check of all three:** capture the RTC4's own output with the logic analyzer while it jumps to
  (±1000, 0), and compare it bit for bit.

## 2. Costs

### 2.1 The three options

Prices are before tax unless marked. The RTC4 listing is eBay 366737163447: **$340 with free FedEx Ground, Dec 21-29
delivery, 30-day returns with the buyer paying return shipping** (read 2026-12-17). The budget still counts $400 +
$8.80 from Dec 11.

| | `now` (under the $35,000 cap) | `later` |
|---|---|---|
| **Today's plan (PR 547)** | RTC4 $340 + refurbished OptiPlex 7060 (A20) $414.99 = **$754.99** (about $811 with Utah's 7.45 %) | the controller, if ever |
| **(a)** RTC4 + PC now, controller later | **$754.99** | controller $145 + rev A boards (§2.3) |
| **(b)** controller now | **$144.55** (prototype + tools; §2.2), + rev A boards | fallback only if it fails: an RTC4 then costs **about $740** (L5c, from Shenzhen; L5d at about $1,150 doesn't ship to the US), + a PC $415 |
| **(c)** RTC4 card now as insurance + controller in parallel (**recommended**, led by the controller) | **$484.55** ($340 + $144.55), + rev A boards if built | a PC only if the fallback is used: **$0** (CAEDM's or a lab PC) **to $414.99** (+ tax) |

**Effect on the budget** (`../../budget-35k/`), for (c):
- The OptiPlex (A20, $445.91 with tax) moves to `later`.
- The controller's prototype and tools come in at $144.55.
- **Net: `now` falls by $345 with shipping and tax.** That is $32,161 → $31,816 against the $35,000 cap, and the
  card's newer price is part of it. `later` rises by the $415 PC, bought only if the fallback is used. §9 has the
  pipeline's totals.

If the controller works by Jan 12, the card can go back for about $325 after return shipping. It is better kept as
the spare and the reference.

**Sterling's estimates, checked:**
- **Today's path:** $755-935 is right. The low end is the $415 refurbished PC, as in the plan.
- **Controller path:** $70-270. The controller's parts alone are $60-70. With the tools (logic analyzer, debug
  probe), a DB-25 breakout and an enclosure they come to $145. A custom board adds §2.3.
- **Computer:** none is needed, since the Pi 5 (C2) already runs `ftctl`.

### 2.2 Bill of materials, priced live

Full list with URLs and read times: [`bom.csv`](bom.csv).

**The Digi-Key API refused this run.** `scripts/vendor_api.py` got "401 Invalid clientId" from Digi-Key's OAuth
endpoint, on both production and sandbox, so the `DIGIKEY_*` secrets need checking. Digi-Key's pages also return 403
to the runner. So the ICs were read from Findchips's authorized-distributor listings (TME, Newark), and the boards
from SparkFun, Adafruit and Bipom. One Digi-Key or Mouser order carries the same TI and Microchip parts at about these
prices.

| | Item | Qty | Each | Total |
|---|---|---|---|---|
| X01 | Raspberry Pi Pico 2 (SparkFun DEV-26124; one in use, two spares) | 3 | $5.75 | $17.25 |
| X02 | AM26LS31CN RS-422 quad driver (CLOCK, SYNC, X, Y) | 2 | $1.94 | $3.88 |
| X03 | AM26LS32ACN RS-422 quad receiver (STATUS) | 2 | $1.90 | $3.80 |
| X04 | MCP4921-E/P 12-bit SPI DAC (power) | 2 | $2.64 | $5.28 |
| X05 | LM4040 4.096 V reference | 2 | $0.63 | $1.26 |
| X06 | LM358N op-amp (0-4.096 V to 0-10 V on 24 V) | 2 | $0.28 | $0.56 |
| X07 | SN74AHCT125N (3.3 V gate to the laser's 5-24 V input) | 2 | $0.95 | $1.90 |
| X08 | CD74HC123E dual one-shot (the gate watchdog) | 2 | $0.94 | $1.88 |
| X09 | SN74HC11N triple AND (gate = request AND frames AND heartbeat) | 2 | $0.86 | $1.72 |
| X10 | LTV-817 optocouplers (SAFETY_OK, AUX inputs) | 4 | $0.20 | $0.79 |
| X11 | Bipom BRK25F-R-DIN DB-25 female breakout on DIN rail | 1 | $22.00 | $22.00 |
| X12 | Amphenol 031-5539 BNC jack (gate to MODULATION INPUT) | 1 | $5.28 | $5.28 |
| X13 | Perfboard, sockets, headers, terminals, passives, wire (estimate) | 1 | $25.00 | $25.00 |
| X14 | DIN carrier or small enclosure (estimate) | 1 | $15.00 | $15.00 |
| | **Controller prototype** | | | **$105.60** |
| X15 | Raspberry Pi Debug Probe (Adafruit 5699) | 1 | $12.00 | $12.00 |
| X16 | 24 MHz 8-channel USB logic analyzer (SparkFun TOL-18627; sigrok) | 1 | $26.95 | $26.95 |
| | **Prototype + tools** | | | **$144.55** |

What the issue asked about, line by line:
- **The MCU:** the Pico 2 (§3).
- **The RS-422 transceivers:** AM26LS31/32 for the prototype, a common RS-422 pair. OPAL uses the SN75174, and KU
  Leuven's controller the LTC487. The board option in §2.3 uses isolated ones.
- **The board or a breakout:** perfboard for the prototype; a custom board is §2.3.
- **The DB-25 connector and cable:** the breakout above. The cable is already `L7`: DB-25 to DB-25, shielded twisted
  pairs, the same as the RTC4 would use.
- **The laser's power command:** an isolated 12-bit DAC and op-amp to 0-10 V, giving 0.1 W steps at 400 W (the RTC4's
  10-bit output gives 0.4 W). The YLR-400-SM-EOS also has RS-232 (`SDC`, 57,600 8N1; `../README.md` §5, already in
  `hw/ylr_ac.py`). That port sets the power between layers but is too slow within a layer. The unit's panel (the L1
  listing photos) shows RS-232 (DE-9) and ANALOG CONTROL (DA-15), and no Ethernet jack.
- **The laser gate and interlock wiring:** the gate is a 5 V CMOS buffer to the BNC MODULATION INPUT, ANDed in
  hardware with the watchdog. The interlock chain stays exactly as drawn (G9SE-201, `../README.md` §2): the controller
  only *reads* SAFETY_OK through an optocoupler and never sits in the chain.
- **Any computer:** none. The Pi 5 (C2) runs `ftctl`, and talks to the Pico over USB.

### 2.3 A custom board (follow-up 3)

The PCB plan is in [`pcb/`](pcb/) (in progress in this run). It covers:
- three options compared: perfboard, breakouts on a carrier, and a custom board;
- a schematic;
- JLCPCB's price for five boards, assembled against bare;
- the lead time, counting the holiday closures and BYU's ordering lag.

The recommendation and its price will be folded in here.

## 3. Which microcontroller (follow-ups 1-3)

| | Teensy 4.1 | **Pico 2 (RP2350)** | Pico 2 W | STM32 (NUCLEO-G474RE) | FPGA (iCE40UP5K) | PLC |
|---|---|---|---|---|---|---|
| Price (live, 2026-12-17) | $31.50 (SparkFun) | **$5.75 (SparkFun)** | $7.70 (SparkFun, out of stock) | $24.26 (Newark) | $93.10 eval board (Newark) | $300-1,500 with I/O (estimate) |
| XY2-100 frame timing | timer + DMA or FlexIO: deterministic once DMA-driven; OPAL's code is the start | **PIO: cycle-exact. The clock and data come from one state machine at 30 MHz, 15 cycles a bit = 2.000 MHz, with no CPU in the loop** | same PIO, but the radio's driver takes a PIO state machine, a DMA channel and interrupts | timer-triggered DMA into a GPIO port: deterministic | cycle-exact | cannot: scan cycles of 1-10 ms, against a frame every 10 µs |
| Points and buffering | 1 MB RAM: whole layers | 520 KB SRAM: two 16,384-record lists (12 bytes each, 192 KB each), refilled from USB while the other runs | same, less the radio stack's RAM | 128 KB: about 4,000 records a list | needs a host MCU or a soft core | — |
| Watchdog that drops the gate | external one-shots + the chip's watchdog | **external one-shots + the RP2350 watchdog + an underrun stall that stops SYNC** | same | external + IWDG | logic in the fabric | safety PLCs do this for slow signals only |
| DAC for power | none; external SPI DAC | none; external SPI DAC clocked by the same PIO, so power changes on the frame | same | two 12-bit on chip (0-3.3 V; still needs the op-amp) | none | analog output card |
| Open XY2-100 code | OPAL (GPL-2.0, pre-alpha), Tuet XY2_100 (Teensy 3.x, MIT), DTU OpenAM (Teensy 3.6) | none mature found (survey in §5); the PIO program is about 10 lines | same | a few hobby projects | LinuxCNC hostmot2 `xy2mod` (Mesa), NIST AMMT and KU Leuven (research) | none |
| Students | Arduino-style, easy | **C with the Pico SDK; the lab already knows the Pico** | same, more to know | CubeIDE/HAL, medium | Verilog, hard | ladder logic, easy, but not for this |
| Temperature | chip 0-95 °C junction (consumer grade MIMXRT1062DVJ6B; estimate from the part code) | **−20 to +85 °C, including self-heating (Pico 2 datasheet)** | −20 to **+70 °C** (Pico 2 W datasheet) | −40 to +85 °C (suffix 6) | −40 to +100 °C junction (industrial SG48I) | 0-55 °C typical |

**Pick: the plain Pico 2.**
- **PIO makes the frames exact without any CPU timing.** The clock, SYNC, X and Y come out of one state machine, so
  they can't skew. The DAC's SPI bits ride in the same stream, so a power change lands on a known frame.
- **Two cores.** One feeds the DMA and runs the list (moves, delays, correction). The other runs USB, packet checks
  and the host watchdog.
- **520 KB of RAM** holds two full lists. The RTC4 holds 2 × 4,000 commands, and a layer here needs up to about
  2,250.
- **$5.75, with spares in a drawer,** and the lab already has Pico experience.
- **Why not the others:**
  - Teensy 4.1: OPAL's code is the only real head start, and it is GPL-2.0, pre-alpha, and warns that "The FW might
    crash at any time leaving your galvo and laser in an unknown state!"
  - STM32: workable but harder for students to maintain.
  - FPGA: a Verilog skill the lab would have to keep.
  - PLC: can't do 100 kHz at all.

### 3.1 Pico 2 or Pico 2 W

**The plain Pico 2.** Wi-Fi isn't needed, and it costs four things:
1. **The radio takes chip resources.** On the Pico 2 W, the CYW43439 hangs off GPIO 23, 24, 25 and 29. The SDK
   drives its SPI link with a PIO state machine and DMA, and services it with interrupts and the lwIP stack. Those
   would share a chip with the 100 kHz path.
2. **Temperature.** The W is rated to 70 °C, not 85 °C.
3. **Review.** A radio in a laser's control path is another way in and another failure mode. The laser safety
   officer and EHS would ask how it is locked out. With no radio on the board, the question doesn't come up.
4. **Price and stock.** $7.70 and out of stock, against $5.75 in stock.

Monitoring over the network already comes from the Pi 5, which is on the tailnet. The controller talks only over
USB, or later wired Ethernet through a W5500 (`PROTOCOL.md`, port 5100).

### 3.2 MicroPython?

Only for a first bench test: MicroPython can load a PIO program (`rp2.asm_pio`) and step the head with GOTOs in an
afternoon. The list runner, delays, correction, DMA refills and watchdogs must be C. A garbage-collection pause in
MicroPython can last milliseconds, and the frames are 10 µs apart.

## 4. Reliability, and where a PLC fits (follow-up 2)

### 4.1 Failure modes and their guards

| Failure | Used RTC4 + Windows PC | Pico 2 controller | Guard on the controller |
|---|---|---|---|
| Comms loss to the host (USB unplug, hub reset by EMI, `ftctl` crash) | the card finishes its list on its own; the PC can reboot under it (forced updates) | the list in RAM keeps running until the host watchdog (250 ms, CONFIG) stops it | STOP within one frame: gate off, power 0, position held. `ftctl` sees a fault and resumes or skips the layer |
| Firmware hang | card firmware: rare, but no one can fix it | possible, especially early on | 1. the RP2350 watchdog (100 ms); 2. underrun: DMA runs dry, PIO stalls, SYNC stops, and **the SYNC one-shot drops the gate in 30 µs in hardware**; 3. a heartbeat one-shot (5 ms) |
| Corrupted stream | PCI bus: very rare | USB CRC per packet, plus **CRC-32 on each packet and on each whole list** (`PROTOCOL.md`) | a list with a bad CRC is never armed (NAK `LIST_CRC`) |
| Brown-out | PC: a reboot loses the build | RP2350: power-on reset and a brown-out detector | gate pull-downs; the AND gate needs live frames, so a resetting chip can't hold the gate on |
| EMI from the laser supply, steppers, SSR-switched heaters | RS-422 to the head; the card is in a PC | the same RS-422 and cable; the board's ground is a new risk | shielded twisted-pair cable (`L7`), drivers at the board edge, opto-isolated gate and analog on the board option (§2.3), ferrites on USB |
| Ground loops (head's ±15 V 0 V, Pi, laser, 24 V) | the PC's ground through PCIe | the same question, smaller | one star point at the ±15 V supply's 0 V; isolated gate and analog outputs; a USB isolator ($15-30, estimate) if the scope shows hum |
| Connector wear | DB-25 at the card | DB-25 on the breakout; Pico headers | screw-locked DB-25; Pico soldered or socketed with strain relief; DIN-rail mounting |
| Spares | the next RTC4 costs about $740 (L5c) | $5.75 a Pico; two spares in the BOM | flash a spare in two minutes from a tagged release |
| Lifetime | a 2000s card, used; SCANLAB still posts an RTC4 software package (2023) | Pico 2: Raspberry Pi states production until at least January 2040 (to confirm on its product page) | — |
| Temperature (cabinet up to about 40 °C) | PC: 10-35 °C typical | −20 to +85 °C | — |

**Sources and estimates:** the temperatures are from the datasheets named in §3. The lifetime statement is Raspberry
Pi's, to confirm on their product page. The failure rates are judgment, not data. Neither SCANLAB nor Raspberry Pi
publishes MTBF for these parts.

### 4.2 What runs where: the safety chain, sequencing, and the galvo stream

**(a) The safety chain stays hardware.** It is the G9SE-201 safety relay, the door and lid switches, the laser's two
interlock loops, and the key, as in `../README.md` §2. No software, PLC or Pico sits in it. The controller only reads
SAFETY_OK, so it can refuse to ARM and can report why.

**(b) Sequencing: no PLC now.** This means purge, O₂ permissives, heaters, chiller and door logic.
- **Today:** the Pi with DIN-rail relays and the SOLO controllers, behind hardware cutoffs (K4, CN708, the G9SE, the
  Pi's watchdog).
- **What reviewers expect:** that the *safety* functions are hardware or a certified safety relay. That is already
  true. A PLC for non-safety sequencing is a reliability choice, not a review requirement.
- **`later`:** if a reviewer asks, or the Pi proves flaky, a small PLC such as AutomationDirect's CLICK PLUS (about
  $300-600 with I/O; estimate) takes over sequencing, with the Pi as supervisor. A safety PLC (about $1,000-2,500;
  estimate) only makes sense if the chain grows past what one G9SE handles.

**(c) The galvo stream: neither a PLC nor the Pi.** XY2-100 wants a frame every 10 µs, so it is the Pico's job, with
the Pi sending it lists.

**Cost under the cap:** $0 now for (a) and (b). The controller is §2.

## 5. Firmware, `ftctl` and prior work

In progress in this run (the sections land as they're done):
- [`PROTOCOL.md`](PROTOCOL.md): the host-to-controller protocol (v1), written first so the firmware and the `ftctl`
  driver match.
- [`firmware/`](firmware/): the Pico SDK sketch:
  - PIO frames at 100 kHz;
  - jump and mark speeds;
  - laser on and off delays, and mark, jump and polygon delays;
  - sky-writing through run-in and run-out moves;
  - two lists streamed from `ftctl`;
  - the watchdogs.
- `../ftctl/hw/xy2.py`: the `ftctl` driver beside `hw/rtc4.py`, with the same interface, tested against a fake device.
- The survey of open XY2-100 code.

## 6. Field correction without correXion

Full plan: [`calibration.md`](calibration.md). Code: `../ftctl/fieldcal.py`, tested in `../tests/test_fieldcal.py`.

- **The step:** the plan's S2 grid burn, unchanged: through the window and cover slide, onto MK-18b. Only correXion
  is replaced.
- **The grid:** crosses at a 5 mm pitch inside S2's Ø62.1 field and the 80 mm target, **113 points**. The minimum is
  10 mm, 29 points.
- **The fit** gives K, where the lens axis really is, and a fourth-order polynomial. The polynomial becomes a
  65 × 65 table, the RTC4's size, which the controller applies to every 10 µs point.
- **Expected residual:** about **9 µm RMS and 21 µm at worst**, from about 320 µm RMS uncorrected. This is
  simulated, with the crosses measured to ±15 µm an axis on a flatbed scanner against a glass reference grid. With
  29 points it is 13 µm RMS.
- **Acceptance:** a check burn half a pitch off reads ≤ 30 µm RMS and ≤ 75 µm at any point inside the bed.
- **What sets the residual:** the measurement, not the controller. correXion would meet the same limit.
- **Not in the table:** the 2003 galvos' drift. The warm-up and the plan's reference cross watch it.

## 7. Schedule and risk

**Hours to first marks on the bench with the guide beam** (estimates, one student who knows the Pico):

| Step | Hours |
|---|---|
| Flash the sketch; check frames, parity and SYNC on the logic analyzer with sigrok's decoder | 4-8 |
| Build the perfboard (drivers, DAC, one-shots, opto inputs) | 6-10 |
| Head on its ±15 V supply: GOTO moves, then confirm the encoding and status bits against the RTC4 capture | 4-8 |
| `ftctl` lists to the controller: guide-beam squares and the calibration grid traced on the target | 6-12 |
| **First guide-beam marks** | **20-40** |
| Delays tuned, sky-writing, correction table, watchdog tests (pull USB, pull power, stall the firmware) | 20-40 |
| **Matching the RTC4** | **40-80** |

**Calendar.**
- **Parts:** order Dec 17-18, arrival about Dec 22-30, with the holidays and BYU's ordering lag.
- **Bench work:** about Jan 5-12.
- **The RTC4 test:** it arrives Dec 21-29, so its return window closes about Jan 20-28.
- **The laser's 30-day check:** it doesn't wait on either scan path. `../README.md` §5 steps 1-4 cover the
  interlocks, RS-232, and power into the dump with the head parked. The gate comes from a function generator or the
  controller's gate output.

**The gate, Jan 12.** The controller has to:
1. reproduce the RTC4's frames bit for bit;
2. trace the calibration grid with the guide beam;
3. drop the gate on each of the three watchdog tests.

If it does, it runs S2 and the coupons, and the RTC4 is the spare. If not, put the RTC4 into a Windows PC:
- CAEDM's, with the exceptions in §8;
- or the $414.99 OptiPlex, 3-7 days.

That keeps first coupons at about Jan 26-27, and `rtc4.py` is already written and tested.

**If done instead of the RTC4 (option b):** a slip past Jan 12 moves the coupons day for day. A failed controller
then needs an RTC4 bought at about $740 from Shenzhen, plus a PC: about 2 weeks.

**Failure modes of the controller path:**
- The head expects two's complement, or a different status mapping (a config bit; caught by the RTC4 capture).
- Ground noise on the RS-422 lines (the cable shield and the isolated board).
- The laser's MODULATION INPUT threshold or impedance differs from the guide (measured in `../README.md` §5).
- Students' time over the holidays: the real cost, and outside the cap.

## 8. If a Windows PC stays (the fallback): is CAEDM's PC workable?

Yes, for the fallback, if CAEDM grants these:
- **Local admin**, to install SCANLAB's RTC4 kernel driver and DLL. SCANLAB's 2023 RTC4 package lists Windows 10, 8
  and 7, not 11, so ask for Windows 10 or test the driver on their image first.
- **A full-height PCIe slot** for the card.
- **Updates paused or deferred** while a build runs. A forced reboot kills a 10-20 h build.
- **A second network port**, or a USB Ethernet adapter, on a private cable to the Pi. That is `ftctl`'s link, off
  CAEDM's network.
- **USB-serial drivers**, if the PC talks to the laser's RS-232.

**What we'd lose:**
- the tailnet: no remote access from CI or from home;
- control of the OS image: CAEDM can re-image it;
- quick installs.

If CAEDM won't grant local admin and paused updates, use the $414.99 OptiPlex instead. With the controller none of
this applies, because the Pi 5 runs `ftctl` on Linux, on the tailnet.

## 9. What changes in the plan

Only the recommended option, rerun through the pipeline:
1. `bom-full/bom_full.py`
2. `orders.py`
3. `budget-35k/budget.py --mark`
4. `bom-full/check.py`

The cap check **passes**.

| | Before (PR 547) | After | Change |
|---|---:|---:|---:|
| `now` hardware | $31,179.84 | $30,849.40 | −$330.44 |
| `now` known shipping | $410.16 | $431.36 | +$21.20 |
| `now` tax (card and eBay buys) | $570.77 | $535.38 | −$35.39 |
| **`now` total, against $35,000** | **$32,160.77** | **$31,816.14** | **−$344.63** (headroom $2,839 → $3,184) |
| `later` hardware | $27,283.30 | $27,698.29 | +$414.99 (the PC, only if the fallback is used) |
| Full machine | $58,463.14 | $58,548.14 | +$85.00 |

What changed:

**`../../parts.csv`**
- **New row L5p:** this controller, `now`, $105.60 for the controller or $144.55 with the bench tools.
- **L5b:** the RTC4 card stays `now`, at $340 with free FedEx Ground. That is the Dec 17 03:15 UTC read through the
  lab Pi, in `shop/out/live-reads-2026-12-17-pi.csv`, down from $400 + $8.80. Its notes now call it the fallback.
- **C1:** the Windows PC is now `later`, "only if the XY2-100 controller misses its Jan 12 bench gate."

**`../../bom-full/`**
- **Lines:** `lines/electrical.csv` has 16 fixed lines for the controller, under a new subassembly, "XY2-100 scan
  controller."
- **Ids:** that subassembly comes last in `lines.py`, so every earlier row keeps its `bom_id`. The new rows are
  B0579-B0594.
- **The RTC4's line:** $340.

**`../../budget-35k/`**
- **`decisions.csv`:**
  - C1 is now `later`.
  - A new `later_usd` column puts the later buy at the refurbished tower's $414.99, not the new Dell's $1,010.
- **`adds.csv`:** loses A20, the OptiPlex.
- **`reads-2026-12-17.csv`:** carries the RTC4 at $340.
- **`budget.py`:**
  - shipping: the RTC4's is now $0, and the controller's four small orders are $30 (estimate);
  - `later_usd`;
  - parts.csv rows that are on FT-1's order rows but not on the Dec 16 order list, such as L5p, are marked `now`.
- **The README's answer** says the same.

Not changed:
- **No rev A boards.** They wait for the PCB plan (§2.3).
- **The laser and its interface rows,** and the safety chain.