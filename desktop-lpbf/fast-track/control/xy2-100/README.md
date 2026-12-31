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
   - **Recommended `now`:** $527.

     | Item | Cost |
     |---|---|
     | Controller prototype (isolated, a spare of every chip) and tools | $186.56 |
     | RTC4 card | $340.00 |
     | **Total** | **$526.56** |

     Rev A boards come later, if the PCB plan says to build them.
   - **`later`:** $0-415 for a PC, only if the fallback is used.
   - **Net change to the $35,000 `now` list:** −$313, from $32,161 to $31,848. Headroom goes from $2,839 to $3,152.
5. **Schedule.**
   - **Bench time:** about 20-40 h to first guide-beam traces, and another 20-40 h to match the RTC4 (delays,
     sky-writing, field correction, watchdog tests).
   - **Coupons:** with the RTC4 in hand, first coupons stay at about Jan 26-27 either way.
   - **Option (b):** the controller alone would put them at risk of a 1-2 week slip.
6. **The firmware is written, but nothing has run on hardware yet.** It is built for the RP2350 and tested on the
   host against the Python reference, and its PIO programs are simulated cycle by cycle (§5).
   - **Issue 550's requirements:** 13 of the 15 are done in code and 2 are partial. Every row's bench test is still
     to run.
   - **The committed program fails its checks:** they refuse it at 216 of its 500 layers until the program is fixed
     (§5.3).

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
| **(a)** RTC4 + PC now, controller later | **$754.99** | controller $187 + rev A boards (§2.3) |
| **(b)** controller now | **$186.56** (prototype + tools; §2.2), + rev A boards | fallback only if it fails: an RTC4 then costs **about $740** (L5c, from Shenzhen; L5d at about $1,150 doesn't ship to the US), + a PC $415 |
| **(c)** RTC4 card now as insurance + controller in parallel (**recommended**, led by the controller) | **$526.56** ($340 + $186.56), + rev A boards if built | a PC only if the fallback is used: **$0** (CAEDM's or a lab PC) **to $414.99** (+ tax) |

**Effect on the budget** (`../../budget-35k/`), for (c):
- The OptiPlex (A20, $445.91 with tax) moves to `later`.
- The controller's prototype and tools come in at $186.56.
- **Net: `now` falls by $313 with shipping and tax.** That is $32,161 → $31,848 against the $35,000 cap, and the
  card's newer price is part of it. `later` rises by the $415 PC, bought only if the fallback is used. §9 has the
  pipeline's totals.

If the controller works by Jan 12, the card can go back for about $325 after return shipping. It is better kept as
the spare and the reference.

**Sterling's estimates, checked:**
- **Today's path:** $755-935 is right. The low end is the $415 refurbished PC, as in the plan.
- **Controller path:** $70-270 holds. One isolated set is $100: about $42 of chips and modules, $29 for the DIN-rail
  board and housing, and the rest connectors and passives. With a spare of every chip and the bench tools (logic
  analyzer, debug probe) it is $187. A custom board adds §2.3.
- **Computer:** none is needed, since the Pi 5 (C2) already runs `ftctl`.

### 2.2 Bill of materials, priced live

Full list with URLs, Digi-Key part numbers, stock and read times: [`bom.csv`](bom.csv).

**The Digi-Key API works once a hidden character is stripped.** `scripts/vendor_api.py` got "401 Invalid clientId"
because both stored Digi-Key secrets (`DIGIKEY_*`) begin with an invisible byte-order mark (U+FEFF). With the mark
stripped, every Digi-Key line below was read through the API at 08:37-08:38 UTC on 2026-12-17. To fix it for good,
re-save the two secrets without the mark, or strip it where `vendor_api.py` reads them
(`.strip().lstrip("\ufeff")`; the script is on `main`, not on this branch).

**The build: one Digi-Key order, with the head and the laser each isolated from the Pico.** The circuit is the
custom board's (§2.3) in through-hole parts on DIN-rail perfboard, so the prototype proves the board.

| | Item | Qty | Each | Total |
|---|---|---|---|---|
| X01 | Raspberry Pi Pico 2 H (one in use, two spares) | 3 | $6.00 | $18.00 |
| X02 | ISO7761 isolator: CLOCK, SYNC, X and Y out, STATUS back | 2 | $4.25 | $8.50 |
| X03 | ISO7740 isolator: the gate and the DAC's three lines | 2 | $3.56 | $7.12 |
| X04 | SOIC-16 to DIP adapters, 3-pack (Adafruit 1207) | 1 | $3.95 | $3.95 |
| X05 | AM26C31 RS-422 quad driver (head side) | 2 | $2.23 | $4.46 |
| X06 | AM26C32 RS-422 quad receiver (STATUS) | 2 | $2.77 | $5.54 |
| X07 | Murata NME0505SC isolated 5 V, 1 W (head side) | 2 | $5.43 | $10.86 |
| X08 | Murata NMA2415SC isolated ±15 V from 24 V, 1 W (laser side) | 2 | $5.76 | $11.52 |
| X09 | L78L05 5 V regulator (laser side) | 2 | $0.31 | $0.62 |
| X10 | MCP4921 12-bit SPI DAC (power command) | 2 | $2.81 | $5.62 |
| X11 | LM4040 4.096 V reference | 2 | $0.80 | $1.60 |
| X12 | NE5532 op-amp on ±15 V: 0-4.096 V to 0-10 V | 2 | $0.81 | $1.62 |
| X13 | CD74HC123 dual one-shot (the gate watchdog) | 2 | $0.99 | $1.98 |
| X14 | SN74HC10 triple 3-input NAND (the Pico side of the gate) | 2 | $0.89 | $1.78 |
| X15 | SN74AC14 Schmitt inverter (the laser side of the gate; drives the BNC) | 2 | $0.78 | $1.56 |
| X16 | PC817 optocouplers (SAFETY_OK, AUX, 24 V present) | 4 | $0.33 | $1.32 |
| X17 | RECOM R-78E5.0 24 V to 5 V regulator (runs the Pico with USB off) | 2 | $3.76 | $7.52 |
| X18 | DB-25 female, solder cup (the head cable, L7) | 1 | $2.86 | $2.86 |
| X19 | BNC jack, PCB (the gate, and one spare output) | 2 | $2.62 | $5.24 |
| X20 | Terminal block, 2 positions | 3 | $0.58 | $1.74 |
| X21 | Bud DMB-4774-CB DIN-rail perfboard, 156 × 87 mm | 1 | $18.40 | $18.40 |
| X22 | Bud DMB-4774 DIN-rail housing | 1 | $10.80 | $10.80 |
| X23 | Sockets, headers, passives, 24 V input protection, wire (estimate) | 1 | $15.00 | $15.00 |
| | **Controller prototype, with a spare of every chip** | | | **$147.61** |
| X24 | Raspberry Pi Debug Probe | 1 | $12.00 | $12.00 |
| X25 | 24 MHz 8-channel USB logic analyzer (SparkFun TOL-18627; sigrok) | 1 | $26.95 | $26.95 |
| | **Prototype + tools** | | | **$186.56** |

One set without the spares is $100.46. Every Digi-Key line was in stock at quantity 1; the DIN-rail perfboard had
27.

**How it is wired:**
- **Three grounds.**
  - The **Pico side** runs on USB from the Pi, or on the cabinet's 24 V through X17.
  - The **head side** runs on X07 and takes its 0 V from the head through the cable.
  - The **laser side** runs on X08.

  The three are isolated from each other, so the Pi, the scan head's ±15 V supply and the laser share no ground
  through the controller.
- **The gate.**
  - The Pico side forms GATE_N = NOT(GATE_REQ AND frames alive AND heartbeat alive) with the one-shots and the NAND.
  - GATE_N crosses the isolator, and the laser side inverts it back to drive the BNC.
  - Why inverted: TI's in-stock isolators drive their outputs *high* whenever their input side has no power, and the
    default-low F versions had none in stock. Sent inverted, a Pico side that is dead, unplugged or in reset reads
    as gate off.
  - A pull-down at the BNC holds the gate off if the laser side has no power.
- **STATUS.** The isolator's high default and the RS-422 receiver's fail-safe both read high with the head unplugged.
  So the firmware and `xy2.py` treat a STATUS frame of all ones, or all zeros, as a stuck line, never "head OK".

**Other routes, priced the same morning:**
- **Breakouts on a carrier:** about $248 with one Pico, from five vendors: SparkFun RS-485 boards, Mikroe isolator and
  DAC boards, and a DIN-rail DB-25 breakout. It is quicker to wire but bigger, and the Mikroe isolator boards had 6 in
  stock.
- **Non-isolated perfboard**, the first version of this list: $105.60, or $144.55 with the tools. Its TME and Newark
  parts were read through Findchips at 07:43-07:58 UTC. It works on the bench, but the Pi, the head and the laser
  share grounds through it.
- **Parts that don't work here:**
  - MAX490 or MAX485 transceivers: rated 2.5 Mbps, out of spec for a 2 MHz clock. The 10 Mbps part is the MAX3490.
  - Auto-direction RS-485 modules: they can't drive a continuous clock.
  - I2C DACs such as the GP8403: a write takes about 90 µs, against 10 µs frames.

What the issue asked about, line by line:
- **The MCU:** the Pico 2 (§3).
- **The RS-422 transceivers:** AM26C31 and AM26C32 (10 Mbps class), behind an ISO7761 isolator. OPAL uses the
  SN75174, and KU Leuven's controller the LTC487.
- **The board or a breakout:** DIN-rail perfboard for the prototype; breakouts on a carrier cost about $248; a custom
  board is §2.3.
- **The DB-25 connector and cable:** a solder-cup DB-25 on the board. The cable is already `L7`: DB-25 to DB-25, shielded twisted
  pairs, the same as the RTC4 would use.
- **The laser's power command:** an isolated 12-bit DAC and op-amp to 0-10 V, giving 0.1 W steps at 400 W (the RTC4's
  10-bit output gives 0.4 W). The YLR-400-SM-EOS also has RS-232 (`SDC`, 57,600 8N1; `../README.md` §5, already in
  `hw/ylr_ac.py`). That port sets the power between layers but is too slow within a layer. The unit's panel (the L1
  listing photos) shows RS-232 (DE-9) and ANALOG CONTROL (DA-15), and no Ethernet jack.
- **The laser gate and interlock wiring:** the gate is a 5 V CMOS inverter on the laser side, to the BNC MODULATION
  INPUT, after the hardware AND with the watchdog. The interlock chain stays exactly as drawn (G9SE-201, `../README.md` §2): the controller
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
| Brown-out | PC: a reboot loses the build | RP2350: power-on reset and a brown-out detector | gate pull-downs; the AND gate needs live frames, so a resetting chip can't hold the gate on; the gate crosses the isolator inverted, so a dead Pico side reads as gate off |
| EMI from the laser supply, steppers, SSR-switched heaters | RS-422 to the head; the card is in a PC | the same RS-422 and cable; the board's ground is a new risk | shielded twisted-pair cable (`L7`), drivers at the board edge, the head and laser sides isolated from the Pico (§2.2), ferrites on USB |
| Ground loops (head's ±15 V 0 V, Pi, laser, 24 V) | the PC's ground through PCIe | the same question, smaller | one star point at the ±15 V supply's 0 V; the head side and the laser side each have their own isolated supply and isolator (§2.2), so the Pi, the head and the laser share no ground through the controller |
| Connector wear | DB-25 at the card | DB-25 on the board; Pico headers | screw-locked DB-25; Pico soldered or socketed with strain relief; DIN-rail mounting |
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

**Written, built for the RP2350 and tested on the host. Not yet run on hardware: issue 551's board isn't built.**
The PIO programs are checked in simulation, so all fifteen rows of issue 550's
[`firmware-requirements.md`](../custom-control/firmware-requirements.md) have firmware behind them. Every row's bench
test is still to run (§5.3).

### 5.1 What's where

| Piece | What it does | Checked by |
|---|---|---|
| [`PROTOCOL.md`](PROTOCOL.md) (v2) | The link: packets, two lists of up to 16,384 records, the checks at LIST_END (refuse, never clamp), the limits block in flash, STATUS and REPORT | The two implementations below, held to each other |
| [`firmware/core/`](firmware/core/) | Everything with a rule in it, in C: packets, the LIST_END walk, the executor (integer DDA, the gate in 0.5 µs cells, MARK_RAMP), field correction, faults, the 1 ms poll | Built for the host; `tests/test_xy2_firmware.py` holds it to the Python reference rule by rule and frame by frame (90 tests) |
| [`firmware/pico/`](firmware/pico/) | The Pico 2 on issue 551's pin map: two PIO programs, DMA, USB CDC, the limits sector in flash, the GP9 heartbeat, the RP2350 watchdog | Builds with the Pico SDK 2.3.1 (firmware 2.0.8 with arm-none-eabi-gcc 14.2.1, 2026-12-25: 49 KB of flash, about 459 KB of the 520 KB of RAM, no warnings). The PIO programs run in rp2040-pio-emulator: `tests/test_xy2_pio.py` (6 tests, simulated) |
| [`../ftctl/hw/xy2.py`](../ftctl/hw/xy2.py) | The driver (same interface as `hw/rtc4.py`), the Python reference (`check_list`, `render`) and a fake controller | `tests/test_xy2.py` (60 tests) |
| [`../ftctl/scanctl.py`](../ftctl/scanctl.py) | What the supervisor does with a controller that has permits and latched faults of its own: the board's RESET, old faults, the end-of-list report, the list rules before the purge (§5.4). Each step is one call in the supervisor, and does nothing for an RTC card | `tests/test_xy2_review.py` (214 tests, on the fake and the C core, with the board's permit latch as logic in `tests/xy2rig.py`) |
| [`host-beat/`](host-beat/README.md), [`../ftctl/hw/beat.py`](../ftctl/hw/beat.py) | The beat for the board's IN4: a spare Pico's program, and the feeder that leases it only while the supervisor's loop checks in | `tests/test_host_beat.py` (27 tests, simulated clock); not run on a Pico |

How the Pico runs frames:
- **Core 1 makes the frames.** It fills blocks of 16 frames (160 µs), up to four ahead. A DMA interrupt hands each
  block to two state machines the moment the last one ends:
  - **XY2-100:** CLK, SYNC, X, Y, Z and GATE_REQ, 5 words a frame;
  - **DAC:** the DAC8551's word and the AUX1 marker, written at each frame's SYNC edge, so power changes on the frame
    it belongs to.
- **Core 0 handles the rest:** USB, the checks and the 1 ms poll. It feeds the heartbeat and the watchdog only while
  core 1's frames advance.
- **Simulated timing:**
  - 10.000 µs frames with no jitter, from an integer clock divider;
  - CLK high for 233 ns, with the data set up 233 ns before the falling edge the head samples on;
  - the DAC updates 3.33 µs into every frame.
- **If the blocks run out:** the PIO program drops GATE_REQ within one 0.5 µs cell and stalls with SYNC low, so the
  board's one-shot opens the gate in 30 µs. A gap inside a list ends it with fault UNDERRUN. The block made before
  the gap is thrown away, never replayed.

Build and test:

```bash
cd firmware/pico && cmake -S . -B build -DPICO_BOARD=pico2 -DPICO_SDK_PATH=/path/to/pico-sdk && cmake --build build
cd ../../.. && pip install rp2040-pio-emulator
python -m pytest tests/test_xy2.py tests/test_xy2_firmware.py tests/test_xy2_pio.py
```

### 5.2 Issue 550's requirements against the firmware

"Done" means done in the code and tested on the host or in simulation, as the last column says. The bench test in
`firmware-requirements.md` is still to run for every row.

| Id | Requirement | Status | How the firmware does it | Tested |
|---|---|---|---|---|
| FW-1 | Gate off by default; power 0 V | **Partial** | GP8 is forced low at the pad before the PIO owns it, at boot and on every fault, and the board's pull-down holds it through reset. On a gate-off the queued DAC codes are cleared, so the output is 0 V within about 50 µs. **Gap:** through a reset of the MCU alone, the DAC keeps its last code for the few ms until the first frames, with the gate low throughout | Gate path on the host; the DAC clearing in code only |
| FW-2 | Underrun | Done | The PIO drops GATE_REQ within a cell and stalls with SYNC low (then the board's 30 µs one-shot); the list ends with fault UNDERRUN, latched, and the core disarms | PIO simulated; the core's path on the host |
| FW-3 | Host watchdog | Done | `host_timeout_ms` (250 ms) while armed or busy; CONFIG is refused while armed | Host |
| FW-4 | MCU watchdog | Done | RP2350 watchdog at 100 ms. It and the GP9 heartbeat are fed only while core 1's frames advance | Code only (needs the chip) |
| FW-5 | Speed floor at LIST_END | Done | `SPEED_FLOOR` (MARK_SPEED), `MARK_SHORT` (zero length included) and `RUN_SLOW`: a run's travel over its gate-on time, laser and polygon delays included | Host: the same rule and record as Python on 1,000 program lists and 2,500 fuzzed ones |
| FW-6 | Power ceiling | Done | `POWER` refuses any code over `power_max`, a MARK_RAMP end included; no clamping. The analog clamp is the board's | Host |
| FW-7 | Field box | Done | `BOX` for every point at LIST_END, and for GOTO; `CORR` at CORR_END refuses entries over `corr_max` | Host |
| FW-8 | Limits block | Done | 128 bytes in flash, loaded at boot, hash in PONG, STATUS and REPORT. Written only with the SERVICE jumper fitted and disarmed, with a write count. It carries the installed board's own gate-on time limit (`board_gate_max`). The firmware takes no list for a bed whose longest gate-on time is not below it (rule 18), and the block `xy2.default_limits(board_dwell_s=...)` makes gives each bed at most 0.9 of it (the system review's B1; the 0.9 is that function's, not a rule of the firmware) | Host |
| FW-9 | Head status into the gate | Done | A frame is "head OK" only with the status word's fixed bits and its two equal bytes, whatever the masks are, so a missing or unpowered head (all ones) refuses ARM and stops a list with no mask set (the system review's S2). On top of that the mask is CONFIG's OR the limits block's floor; the driver sends PowerOK and TempOK by default. The word's place in the frame (`status_shift`) and its bits are confirmed on the bench (PROTOCOL §6) | Host; the STATUS sampling simulated |
| FW-10 | The chain as an input | Done | SAFETY_OK (IN3) low stops the list (INTERLOCK) and refuses ARM | Host |
| FW-11 | One choke point, fixed timing | Done | Frames come from PIO and DMA; gate and position in the same frame, and power at a fixed point in it. One call (in EXECUTE, after its checks) lets the gate through | Simulated; the bench's logic analyzer is next |
| FW-12 | Report what ran | **Partial** | REPORT: frames, gate frames and cells, the longest gate-on stretch, the highest power code, underruns, the fault, the permit that dropped, the limits hash. **Gap:** the optional per-frame (x, y, power, gate) trace back to the Pi | Host |
| FW-13 | Versions on record | Done | PONG carries the firmware version, build id and limits hash; `connect()` now writes them, with the limits block, into the build file | Host |
| FW-14 | Delays bounded | Done | `ON_DELAY` (both bounds), `OFF_DELAY`, `POLY_DELAY`, `MARK_DELAY`, and `GATE_LONG` per bed; `GATE_BOARD` refuses a bed whose limit is not under the board's own time limit; `STALL` bounds runs of records that take no frames | Host |
| FW-15 | Nothing moves while armed | Done | CONFIG, CORR_* and LIMITS_WRITE are refused while armed or busy, and DISARM while a list runs. There is no polarity setting: the board fixes it | Host |

### 5.3 Not done yet

- **Anything on hardware:** the board doesn't exist yet. The first bench session settles the items in PROTOCOL §6:
  - offset binary and parity, against the RTC4's captured frames;
  - the STATUS bits and their sampling point;
  - the DAC's scale;
  - the limits to write.
  It then runs every row's bench test.
- **Timing on the chip:** core 1's time per block hasn't been measured. Its slack is 640 µs, and the `STALL` rule
  bounds the records that make no frames.
- **FW-1's reset gap and FW-12's per-frame trace** (above).
- **The program fails FW-5.** With the default limits, LIST_END refuses `build_first_coupons_15mm` at 216 of its 500
  layers (`RUN_SLOW`): marks of about 20 µm, each lit for about 270 µs with the RTC-style delays. With sky-writing on,
  8 layers are still refused, each for a zero-length mark. The program needs fixing before first light on this path.
  The RTC4 path would run it as it is. As the supervisor hands the layers to the card (hatch turned toward the lens
  axis), the whole-machine review counted 298 of 500, and 242 of the T3 program's 366. The supervisor now stops such
  a program at the recipe check, before the purge (§5.4, S12).
- **The T3 bed waits for a measurement.** Its 292.7 ms contours are refused until the board's own gate-on time limit
  is measured with JP2 fitted and the limits block is written from it (§5.4, B1; PROTOCOL §6).
- **The prior-work survey** is in [`prior-work.md`](prior-work.md).

### 5.4 With the supervisor: what the whole-machine review changed

The review of issue 551's board (`scan-controller/study-rev-a1/review/system/` on the branch
`study/scan-controller-rev-a1`) ran this supervisor and the firmware's C core together, in simulation. Each row below
has tests that failed before its fix: `tests/test_xy2_review.py`, `tests/test_host_beat.py` and
`tests/test_xy2_pr510.py`, on the Python fake and on the C core.

**None of this is a safety function.** The board's permits and these checks protect the laser, the optics and the
build. People are protected by the interlock chain, which doesn't pass through the scan board or this code. Nothing
here has run on hardware.

| Finding | What happens now |
|---|---|
| S2: a dead or unplugged head read as healthy | FW-9 above: the status word's fixed bits and its two equal bytes are always required |
| S3: the laser's mode was not confirmed | `arm()` checks the scan head first. After `configure()` it reads the laser's status and enables emission only if modulation, and analog control where the power is analog, read on. The same bits are checked at every status read while armed. `connect()` sends EMOFF, so a run started after a crash doesn't purge and heat with emission still enabled |
| S4: nothing asked for the board's RESET | `arm()` names any input the latch is waiting for (the O₂ relay, the sample valve, the host beat), asks for the press ("press PERMIT RESET at the station (on the bench: SW2 on the scan controller board)") and waits up to 600 s for the inputs and then up to 600 s for the PERMIT flag, all with the laser still off. A permit lost in the pause between layers is named with its cause and asked for again at the next layer |
| S5: a fault left by the last run ended the next one | A fault the controller holds from before the run is logged at `connect()` (`SCAN_OLD_FAULT`). The driver clears it there if its cause is gone; if it isn't, `arm()` clears it once it is, or names it before emission. The controller is disarmed at the end of a run, before the vent shuts the sample valve, and in `safe_stop()`. Two builds in a row are tested |
| S11: a layer the controller cut short was logged complete | After every list the supervisor reads the controller's report. A layer is complete only if the report says END with every planned frame and no fault of its own; otherwise the build stops with the controller's own name for the fault and its cause. The layer table has three more columns: `scan_end`, `scan_frames`, `scan_frames_planned`. A fault latched after a list's last frame belongs to the pause: it is logged, and the next layer's start deals with it |
| S12: layers were refused after the purge | `check_recipe()` runs every layer through the controller's list rules, against the limits it reported, before anything is purged or heated. The fault gives the count, the first layer, the rule and the record |
| S1: nothing made the host beat for IN4 | [`host-beat/`](host-beat/README.md): the beat runs only while the supervisor's loop checks in. If the loop hangs, the board's latch clears in under 3 s and the controller cuts the list. A beat on IN4 that the program isn't sending stops the run at the start |
| B1: gate-on limits above the board's own timer | The limits block records the installed board's own time limit (`board_gate_max`), a bed whose limit isn't below it takes no list (`GATE_BOARD`), and the block `default_limits()` makes gives each bed at most 0.9 of it. Until the board is measured with JP2 fitted, the T3 bed's contours are refused |
| S13: hold, resume and take-up with PR 510 | Tested on a joined copy made in a temporary folder (below). PR 510 is not merged here |
| F23, the review's note on the S2 fix: one bad status frame ends a build, and nothing said how often a frame fails | Firmware 2.0.4 counts every status frame it reads from the head and every one that fails the check, and STATUS reports both counts with the last frame that failed (PROTOCOL §2.1, §4). The supervisor logs a rise in the count after each layer and at the end of a run (`SCAN_HEAD_FRAMES`), and a HEAD_STATUS fault's message names the frame that failed even when the next one is healthy. The controller still stops on the first bad frame its poll sees (see "Still open") |
| F24, the review's note on the S4 fix: a permit that dropped in the pause and was set again before the program asked for a press went by with a log line saying "the board's RESET is needed again" and no prompt | At the next layer's start the program says so, in the log (`SCAN_PERMIT`) and to the operator (prompt `scan_permit_no_press`): "the scan board's permit came back with no RESET press asked for; if nobody pressed PERMIT RESET, its button or wire is stuck on", with what the permit was lost to. Then it clears the controller's fault, arms it and goes on, as before: it can't tell a press nobody asked for from a latch that set itself, so it doesn't stop the build on one |

**What the fresh reviews of these fixes found.** After the nine fixes, two fresh reviewers read the changed code and
probed it. Their first pass was not clean. What it found is fixed, each with a test that fails on the code before:

| Found | What happens now |
|---|---|
| A fault raised while the operator is asked for the board's RESET (the room's O₂ alarm, an operator's stop) was renamed `RTC_ERROR`, and the room alarm then left the argon request on | It keeps its own code and actions. The prompt that names a missing latch input now reaches the operator as well as the log |
| A list loaded after one that was cut short could mark from where the mirrors had stopped to its first vector's end | The first record that moves is always a jump, and `load_layer()` plans from the position the controller reports |
| A fault latched between a list's load and its start lost its code | `scanctl.refused()` takes the latched fault's code when the refusal has no name of its own |
| A layer of more records than a list holds (16,384) passed the check before the purge | `layer_check()` refuses it (`TOO_LONG`) |
| A pulled USB cable ended the build as `INTERNAL_ERROR`, and killed the driver's STATUS thread | The links turn the port's error into the driver's own (`RTC_ERROR`, naming the port) |
| `safe_stop()` disarmed the controller before it stopped the stages, so a dead link's retries delayed them | It disarms last, after the stages, the heaters and the argon |
| 2 of 8 cut layers had no report in their row | `safe_stop()` reads the report of a list that a fault cut (`scanctl.cut_report`). A list that was loaded and never started reports `NONE` with no frames |
| The gate-on limit was checked for each run, not for the time the gate stays on: six 61 ms marks in a row were accepted and held the gate 368 ms | Rule 13 limits the gate-on stretch, in C and in Python (firmware 2.0.5; PROTOCOL §3.2) |
| A list whose first move is a mark was checked on a length it does not have: the check walks every list from (0, 0), and the executor starts where the mirrors are. After a GOTO to one side of the bed, a first-move mark to the other side passed and held the gate 79.22 ms against the bed's 67.77 ms (found while the rule above was fixed) | Rule 19, `FIRST_MARK` (firmware 2.0.6): a mark before the list's first JUMP_ABS or MOVE_ABS is refused, and that first move needs its speed set. The driver's lists always start with a jump |
| A board time typed in the wrong unit (430 for 430 ms) left rule 18 nothing to refuse | `default_limits(board_dwell_s=)` takes only 0.05 to 1.0 s, and a block's `board_gate_max` is at most 1 s |
| The controller's host watchdog tripping in the pause between two layers ended the build | Logged, cleared and re-armed at the next layer (the table below) |
| The host beat's counts and worst gaps were written to the build file at `connect()`, before the first feed | Written again when the controller is disarmed, and logged (`HOST_BEAT`) |
| No limits block, or no host beat, was named only at `arm()`, after the purge and the heating | Both stop the build before the purge (`scanctl.check_controller`) |
| A list refused at a layer was `RTC_ERROR`, and the same refusal before the purge `FIELD_LIMIT` | `FIELD_LIMIT` in both places |
| Firmware older than the driver can read gave a bare `ValueError` | `open()` refuses it by name (2.0.3 is the oldest), and the fake reports the version it stands for |
| The beat Pico's `Timer` was not kept in a name (MicroPython can collect it and stop the wave); an over-long line's tail was read as a command; the feeder never opened its port again after the Pico re-enumerated | Fixed in `host-beat/main.py` and `hw/beat.py`. Not run on a Pico: [`host-beat/README.md`](host-beat/README.md) gives the bench checks |
| Three tests did not test what they said (an HDF5 check that never ran, an arming-order check that passed with the order wrong, two paths with no test) | Rewritten, and checked by breaking the code they guard |
| Four test workers on a fresh checkout each built the C core at once, and some loaded a half-written library (7 of 100 loads) | The host build takes a lock |

Not changed: a laser that refuses EMOFF at `connect()` still ends the run as `INTERNAL_ERROR`, as every error of the
laser's driver does in this supervisor.

**The second pass**, by two new reviewers on the result, was not clean either. It found nothing that must be fixed and
the points below, which are fixed, each with a test that fails on the code before:

| Found | What happens now |
|---|---|
| `connect()` opened the scan controller before the laser. A controller that did not open (a dead port, an old firmware, a host beat that is not this program's) skipped the EMOFF, and the stop sequence's own EMOFF met a laser port that was never opened: a run started after a crash ended "stopped" with emission still enabled | The laser is opened, and EMOFF sent, before the scan controller is opened |
| A list that never started was logged as run to its END. The controller's report names a list by number and CRC, and the same layer run before (a bench test repeated) has both | The driver never loads a list under a number whose report already names it; it uses the other number. A report that names the list then means this load ran |
| A resent EXECUTE ran a list twice: with the ACK lost and a list shorter than the reply timeout, the resend found the list ended and started it again (older than these fixes) | EXECUTE goes out one try at a time. With no reply, the driver asks STATUS (is the list running?) and REPORT (did it run and end?) before it sends another (PROTOCOL §1) |
| A fault from the last run that the driver cleared at `connect()` left no trace (HEAD_STATUS, UNDERRUN, WATCHDOG_RESET, HW) | Logged at `connect()` as `SCAN_OLD_FAULT`, cleared or not |
| With a controller that had stopped answering, the stop sequence sent STOP with all of the driver's retries (1.0 s) before EMOFF and the stages | STOP is sent once there. If that try is not answered, STOP is sent again with every retry after the other steps, before the cut layer's report is read and before the controller is disarmed (the second half is the third pass's correction, below) |
| The arming prompt called the last run's permit loss a loss "since the last layer". A refusal ended "Nothing was purged, heated or marked" wherever the check ran | The first is said only between layers. The second now reads "This run purged, heated and marked nothing", and is left out once the run has started up |
| With a limits block that allows a negative laser-on delay, the first mark's gate window could open during the list's first jump, which runs from wherever the mirrors are: from the power-on point (0, 0), outside the d40 bed's box, an accepted list sent 124 frames with the gate on outside the box (the default block allows no negative laser-on delay) | Rule 19, `FIRST_MARK`, also refuses a gate window that opens before the list's first JUMP_ABS or MOVE_ABS has ended its motion, in C and in Python (firmware 2.0.7; PROTOCOL §3.2) |
| A limits block could allow a laser-off delay of up to 17.6 ms. With 3 ms or more, a list of runs a frame long passed LIST_END and was ended by the executor with fault `LIST_ERROR`: more gate edges were waiting beyond its frame ring than it holds | A block is well formed only if `on_delay_max + off_minus_on_max`, the latest laser-off delay a list can set, is at most 5000 (2.5 ms), in C and in Python (firmware 2.0.7; PROTOCOL §2.2). The default block has 2000 |
| The Python model of the controller that the tests use answered malformed packets differently from the C core (a wrong-length payload raised an error where the core answers NAK `BAD_ARG`; three more cases) | The model answers as the core does, and a test sends the same packets to both |
| The host beat took any `stale_s`, so `inf` gave a feeder that never withholds. No test failed with the checks removed that keep a port from being opened again after `stop()`, or that keep a new start from feeding on the last run's check-in | `stale_s` must be longer than the feed period and at most 10 s. Tests for each (`tests/test_host_beat.py`, 27 tests) |
| Lines that no test guarded: the reviewer removed each and the tests still passed (each of the three terms that make a layer complete after its list, the refusal to load onto a controller that is still running a list, and five more) | `tests/test_xy2_guards.py` (10 tests) and two more in `tests/test_xy2_review.py`, each shown to fail with its line removed |

**Fault codes.** No code was added. The controller's faults come up under the supervisor's existing ones, with the
controller's own name and cause in the message:

| The controller says | The supervisor's code |
|---|---|
| INTERLOCK (its IN3), or ARM refused for it | `INTERLOCK_OPEN`. If the supervisor's own SAFETY_OK input reads closed, the message points at the wire to IN3 |
| HEAD_STATUS, or ARM refused for the head | `SCANNER_FAULT`, with the raw status frame and what is wrong with it |
| PERMIT lost because the O₂ relay opened | `O2_HIGH` |
| The latch's inputs never come true at `arm()`, with the O₂ relay open | `O2_TIMEOUT` |
| Layers the list rules refuse, or with more records than a list holds: at the recipe check, and again when a list is loaded | `FIELD_LIMIT` |
| A fault latched between a list's load and its start | The latched fault's own code, as in the rows above |
| HOST_TIMEOUT latched in the pause between two layers (this program stalled with no list running) | No fault: logged (`SCAN_HOST_TIMEOUT`), cleared, and the controller armed again. In a list it cuts the layer and ends the build |
| No valid limits block, or no host beat on IN4 a few seconds after `connect()` | `RTC_ERROR`, before the purge |
| Anything else: PERMIT for another cause, HOST_TIMEOUT in a list, UNDERRUN, STOPPED, a refused command, a dead or unplugged USB link, the beat Pico missing or wrong, RESET never pressed | `RTC_ERROR` |

**What PR 510 needs** (its supervisor has hold, resume and the take-up of an ended build; this branch has neither).
[`tests/pr510_join.py`](../tests/pr510_join.py) joins the two in a temporary folder with a three-way merge of each
file, and [`tests/test_xy2_pr510.py`](../tests/test_xy2_pr510.py) runs the review's cases on the result: a layer cut
by the lid, by the O₂ relay, by the board's gate-on time limit and by a lost reply is held once and redone; a hold a
person asked for; the host beat through a 200 s hold; an ended build taken up on the same board and on a spare one.
All pass but one, and PR 510's own 301 tests pass on the joined copy (300 passed, 1 skipped). **The one that fails is
the layer cut by the lid** (`1a hold, lid`, on the fake and on the C core: 2 failed of 642, with 639 passed and 1
skipped, Dec 31). It fails on purpose. Since the Dec 26 audit's C-38 fix an open lid is a fault before the laser is
armed too, so on the joined code a lid opened mid-layer ends the build (`INTERLOCK_OPEN`, heaters off) where PR 510's
hold would wait for SAFETY RESET and redo the layer. Which one the machine does is **decision 20, open and Sterling's**
(row 20 of `audit-dec26/fixes/decisions.md` on PR 294's branch; option (c), the hold with the heaters off until
SAFETY RESET, is recommended and measured there). The two cases print that label when they fail. Don't mark them
xfail or change what they expect before the decision. For the rest, PR 510 needs:

1. Five conflicts settled when the branches meet (`RESOLVE` in `pr510_join.py`): both branches' imports in
   `hw/sim.py`; both sets of new columns in `logger.py`'s `LAYER_FIELDS`; in `supervisor.arm()`, PR 510's dew-point
   and pump steps first and its `_chain_watch` line kept; and in `_layer()`, where PR 510 moved the layer loop's
   body, this branch's three calls: `scanctl.load_list`, `scanctl.start_list` and `scanctl.after_list`.
2. One change to its own code (`EXTRA`): its layer loop turns any exception from a device into `INTERNAL_ERROR`. A
   refusal by the scan card (`ScanCardError`) should keep its own name there, through `scanctl.refused`.
3. Its hold prompt and its recovery notes should say that the resume's `arm()` asks for the board's PERMIT RESET
   again when the latch has cleared, and whatever shows prompts to the operator has to show `scan_reset`,
   `scan_permit_inputs` and `scan_permit_no_press` (the last one asks for nothing: it says the permit came back
   with no press asked for).
4. Its fault table and layer-table columns need the rows above.
5. The hold's loop polls once a second, against the beat feeder's 2 s limit. If PR 510 lengthens that poll, the
   board's latch clears in every hold.
6. Its `safe_stop()` inserts the recorder's stop at place 5 of the stop sequence's steps. This branch keeps the
   first five steps as they were and disarms the controller after all of them, so the two merge without a conflict.
   Inserting by the step's name would not depend on that.

The joined test also found a fault in this branch, now fixed: after a list that was cut short, the driver planned
the next list's first jump from the park point, so the redo of a held layer came out a few frames off its plan and
was held again. `load_layer()` now plans from the position the controller reports.

**What other documents need.** They are not changed here.

| Document | What it needs |
|---|---|
| The wiring plan (PR 506) | A source for wire 851 (the beat Pico's GP15) and its return to J4-5. A PERMIT RESET button at the station, wired to the board's J9, since the prompt now asks for it and the board's own SW2 is inside its box |
| The purchase list (PR 294) | One more Pico and a USB lead for the beat; a USB hub (the beat is the sixth USB serial device on four ports); the station's RESET button and its contact block |
| The board's bring-up list (PR 649) | Step 8 with JP2 fitted as well as open, and both times written on the board's sheet, since the limits block is now made from the measured time. "JP2 fitted? measured time?" on the spare-board list. A label on the kit's bench beat Pico. A limits block written on the bench has to keep the latest laser-off delay (`on_delay_max + off_minus_on_max`) at or under 2.5 ms, or firmware 2.0.7 does not take it |
| The operating procedures (PR 505) | The RESET press now comes before EMON, with the laser off. The T3 changeover needs JP2 fitted, the board's time measured and the limits block written again. A list written by hand (the gate-low test of the laser) has to set its jump speed before its first jump, and its first move has to be a jump or a move (firmware 2.0.6). What to do when the screen says the permit came back with no RESET press asked for |
| The safety documents | Nothing from these changes. None of them is a safety function |

**Still open from the review's later notes** (written while these fixes went in; not done here):
- One bad status frame from the head, at one 1 ms poll, still ends a build (its F23). The count the review asked
  for first is in (the table above). Its second step, a fault only on three bad polls running, is not: it changes
  how fast a dead head stops a list (1 ms now, 3 ms then), and the review makes it depend on what the count reads
  on the bench (PROTOCOL §6). Two things to know for whoever adds it: `xy2_poll()` also runs on every packet, so
  the rule has to count 1 ms ticks, not calls; and the supervisor's own check reads one frame every 0.2 s while a
  list runs (`scanctl.require_head`), so it needs the same patience or it becomes the path that ends the build.
- A read of the laser's output power after EMON with the gate low (F19). The driver takes `ROP`'s reply format
  from IPG's guide, but what this unit answers with emission on and the gate low ("Low", or a small number) is not
  confirmed, so the limit would be a guess. The review rates it "later": procedure A2 is the same test by a person.
- At `connect()`, refuse to go on if the board reports the sample valve open (F16), and open the controller's
  port by its USB serial number, as the beat's already is (F10).
- How long a gate-off has to be before the board's own gate-on timer starts again (the review's B-6). Rule 13 ends
  a gate-on stretch at any gate-off of one 0.5 µs cell or more. If the board's timer needs a longer gap to reset,
  the rule needs a least gap in the limits block, and its value is a bench measurement (bring-up step 8).
- PosAck in the status mask (F9). It needs F23's second step first: the controller acts on a single frame, so with
  PosAck in the mask a build would end at its first long jump (the review's `checks/posack_ignored.py`).

**The third pass**, by two more new reviewers on that result, was not clean either: again nothing that must be
fixed, and five points that should be. One was a fault in the second pass's own fix. What was done about each
(the fixes each have a test that fails on the code before):

| Found | What happens now |
|---|---|
| The one-try STOP of the second pass was never followed by another when it got no reply: the stop sequence asked STATUS first, and that raised. STOP went out once where it had gone out four times, and a controller that missed that one packet was left running its list, armed, at the end of the run (emission off) | An unanswered STOP is owed, and sent with every retry after the other steps |
| With the driver's real 20 Hz STATUS thread, that one-try STOP still waited 0.3 to 1.2 s on a silent controller: the thread held the link's lock through its own four tries | The thread's STATUS is one try, so the STOP waits at most one reply timeout behind it (0.25 s), then its own |
| `SCAN_OLD_FAULT` called this program's own STOP a fault from before the run: after every run that ended in the stop sequence, and for a controller found armed | The log gives the fault the controller held as it was found. STOPPED is not logged as one, and a controller found armed or running a list is logged as that (`SCAN_FOUND_ARMED`) |
| A correction table loaded under the old limits block stayed in force after a LIMITS_WRITE whose `corr_max` forbids it (in the firmware since before these fixes) | Firmware 2.0.8: an accepted LIMITS_WRITE unloads and disables the table, as it invalidates the lists. The driver loads its own table again after a write, so the controller checks it against the new block. Refused, the block is written all the same and neither side has a table |
| Smaller: the row of a cut layer could record a list still running; a driver that was never opened raised an AttributeError; the prompt for a permit that came back said the fault "is cleared" before it was; a guard test used a report value the driver never gives | Fixed |

**The fourth pass**, by two more new reviewers on the third pass's fixes only (the changes after `c029c66c`), was
not clean either: nothing that must be fixed, four points that should be and three smaller ones, all in those last
fixes. Its differential fuzz of the correction-table and limits packets (about 52,000 short sequences on the C core
and the Python model) found no difference between the two. These are fixed. Each fix has a test that fails on the
code before, except the two tests of the owed STOP: they hold calls that were already there, and each fails with
its call removed:

| Found | What happens now |
|---|---|
| When the ACK to LIMITS_WRITE was lost, the resend was refused for its stale count of writes, and `write_limits()` raised that before it loaded the driver's table again: the block was written, the controller had no table, and the driver still modeled one | The block read back says whether the refusal was one or a lost ACK, and the driver models no table from the write until its own is loaded again |
| `write_limits()` loaded the table again with enable on, so a table loaded switched off was switched on by a limits write | The driver's `correction` is the table in force. A table loaded switched off is not modeled and not loaded again |
| `SCAN_FOUND_ARMED` said the controller was found armed "as a program that ended without its stop sequence leaves it". That is so only within the host watchdog's 250 ms: left alone for longer it is found disarmed, with HOST_TIMEOUT | The text says that something sent it a packet within that time: another program that has its port, or one that ended a moment before |
| The third pass's tests passed with either of the two calls that send the owed STOP removed, since the other sent it | A test for each: STOP goes out again before the cut layer's report is read, and when no layer is open |
| Smaller: `open()` cleared an old fault and could then fail (its table, its park move) before `connect()` logged that fault; `PROTOCOL.md` said the UNDERRUN case sets in "in tens of frames or in hundreds", which the core does not bear out, and gave one case a repeat count no list can hold | Logged all the same, and a failed `open()` leaves no record from the one before; the paragraph now gives the cases as measured |

**The fifth pass**, by two more new reviewers on the fourth pass's fixes only (`7a28119c`), was not clean either:
again nothing that must be fixed. It found a fault in the fourth pass's own fix: `write_limits()` dropped the
driver's table as soon as the block was written, so a write whose read back then got no reply left the driver with
no table, and the next `open()` would have loaded none. The driver now drops its table only when the controller
refuses it for the new block, with a test that fails on the code before. It also found that `PROTOCOL.md` still
tied the UNDERRUN case to a list's average, where a stretch after the first 256 frames decides it (the paragraph
now says so, with the cases as measured), and that the sentence about the fourth pass's tests was too broad
(corrected above). Its two smaller points are in the list below, not fixed. **These last changes have had no fresh
review.**

**Known, and not changed** (from the second to the fifth pass; read or measured in simulation, none tried on hardware):
- A list with a long enough stretch of more than 24 records a frame, after its first 256 frames, passes LIST_END
  and is ended by the executor with fault UNDERRUN, gate off (the third pass's case: after a WAIT 300, 60 NOPs and a
  one-frame WAIT, 250 times, cut at frame 465 of 550 on the core built for the host). Rule 17 bounds only such
  records in a row. The Python model has no lead to use up and runs these lists to their end, so the two differ
  here. No program the planner makes comes near it. It needs a rule of its own.
- A correction table whose load is refused or cut off part way leaves the controller with no table in force, while
  the driver keeps its last one until the next load or `open()`. If the reply to a load's last packet is lost, the
  controller has the table and the driver does not. A controller found armed is not logged as that if `open()`
  fails between its STOP and its record of what it found. (The fifth pass's smaller points.)
- The Python model's STATUS gives the list's end position while a list runs, where the C core gives the position
  as it moves. The first move's tick count is cut to 32 bits, which matters only at jump speeds of one or two
  counts. If the laser's port does not open, the scan controller is left as it was found.
- A reply lost while the controller is armed costs the driver its reply timeout, 0.25 s, and the controller's host
  watchdog trips after 250 ms without a packet. So one lost reply during a list cuts the list. It is reported as
  cut, with the watchdog's name, and never as complete.
- The beat's feeder looks for its Pico by port name once a second while the Pico is away. If the two Picos' names
  swapped after both re-enumerated, it would write its three-byte query to the scan controller's port and read
  there. The fix is the review's F10: open both ports by USB serial number.
- The review's own gate-low test list (`checks/commissioning_lists.py`, its last case) jumps to (0, 0) with no jump
  speed set. Firmware 2.0.6 and later refuse that list (`NO_SPEED` at the jump): run from the park point it would
  have stepped the mirrors there in no frames. With a JUMP_SPEED record before the jump it is accepted and runs as
  the review meant: 101,500 frames, the gate never on, the asked power code for 1.0 s.

## 6. Field correction without correXion

Full plan: [`calibration.md`](calibration.md). Code: `../ftctl/fieldcal.py`, tested in `../tests/test_fieldcal.py`.

- **The step:** the plan's S2 grid burn, unchanged: through the window and cover slide, onto MK-18b. Only correXion
  is replaced.
- **The grid:** crosses at a 5 mm pitch inside S2's Ø62.1 field and the 80 mm target, and none within the 15 mm
  back-reflection keep-out about the lens axis: **101 points**. The minimum is 10 mm, 25 points.
- **The fit** gives K, where the lens axis really is, and a fourth-order polynomial. The polynomial becomes a
  65 × 65 table, the RTC4's size, which the controller applies to every 10 µs point.
- **Expected residual:** about **8 µm RMS and 13 µm at worst**, from about 310 µm RMS uncorrected. This is
  simulated, with the crosses measured to ±15 µm an axis on a flatbed scanner against a glass reference grid. With
  25 points it is 17 µm RMS.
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
| `now` hardware | $31,179.84 | $30,891.41 | −$288.43 |
| `now` known shipping | $410.16 | $421.36 | +$11.20 |
| `now` tax (card and eBay buys) | $570.77 | $535.38 | −$35.39 |
| **`now` total, against $35,000** | **$32,160.77** | **$31,848.15** | **−$312.62** (headroom $2,839 → $3,152) |
| `later` hardware | $27,283.30 | $27,698.29 | +$414.99 (the PC, only if the fallback is used) |
| Full machine | $58,463.14 | $58,589.70 | +$126.56 |

What changed:

**`../../parts.csv`**
- **New row L5p:** the bench kit, `now`: three bare Pico 2 boards, a debug probe and a logic analyzer, $56.95.
  The controller itself is issue 551's JLC-assembled board (budget A30, $552.69 for 5, and its box A31, $97.93).
  The perfboard build this row first carried ($147.61 with a spare of every chip, $186.56 with the bench tools) was
  dropped at the Dec 17 23:20 UTC merge: the board carries the same circuit, and the two together put `now` $84 over
  the cap.
- **L5b:** the RTC4 card stays `now`, at $340 with free FedEx Ground. That is the Dec 17 03:15 UTC read through the
  lab Pi, in `shop/out/live-reads-2026-12-17-pi.csv`, down from $400 + $8.80. Its notes now call it the fallback.
- **C1:** the Windows PC is now `later`, "only if the XY2-100 controller misses its Jan 12 bench gate."

**`../../bom-full/`**
- **Lines:** `lines/electrical.csv` has 3 fixed lines for the bench kit (`bom.csv` routes `bench` and `tools`), under
  a new subassembly, "XY2-100 scan controller."
- **Ids:** that subassembly comes last in `lines.py`, so every earlier row keeps its `bom_id`. The new rows are
  B0579-B0581.
- **The RTC4's line:** $340.

**`../../budget-35k/`**
- **`decisions.csv`:**
  - C1 is now `later`.
  - A new `later_usd` column puts the later buy at the refurbished tower's $414.99, not the new Dell's $1,010.
- **`adds.csv`:** loses A20, the OptiPlex.
- **`reads-2026-12-17.csv`:** carries the RTC4 at $340.
- **`budget.py`:**
  - shipping: the RTC4's is now $0, and the controller's Digi-Key and SparkFun orders are $20 (estimate);
  - `later_usd`;
  - parts.csv rows that are on FT-1's order rows but not on the Dec 16 order list, such as L5p, are marked `now`.
- **The README's answer** says the same.

Not changed:
- **No rev A boards.** They wait for the PCB plan (§2.3).
- **The laser and its interface rows,** and the safety chain.