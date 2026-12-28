# The Raspberry Pi 5's ports against what the control software asks of it

Audit of December 28, 2026 (report only). Everything here was read from the files named, at these commits: the base
checkout `claude/audit-ft1-dec26-controls` at `499a3a40`, PR 506 (wiring) at `2837a3a2`, PR 510 (issue 490 control
additions) at `bda5bdc4`, PR 556 (scan controller driver) at `6b4855a3`, PR 500 (installation) at `7fdcf988`, PR 517
at `43957418` and PR 562 at `85ab4559`. All paths are under `desktop-lpbf/fast-track/`. "The Jan 4 list" is
`shop/out/jan4.csv` on the base checkout; line numbers are lines of that file.

Makers' documents used:

- Raspberry Pi, "Raspberry Pi computer hardware", <https://www.raspberrypi.com/documentation/computers/raspberry-pi.html>,
  read December 28: the sections "Typical power requirements", "Power supply warnings / Differences on Raspberry Pi
  5", "PSU_MAX_CURRENT", "Raspberry Pi 5 fans", "Real Time Clock (RTC)" and "GPIO and the 40-pin header".
- Measurement Computing, "MCC 128 electrical specifications", <https://mccdaq.github.io/daqhats/_static/esmcc128.pdf>,
  page 3 ("Interface specifications"), and "MCC 134 electrical specifications",
  <https://mccdaq.github.io/daqhats/_static/esmcc134.pdf>, page 5.
- Measurement Computing's own library, <https://github.com/mccdaq/daqhats>, `lib/mcc128.c` and `lib/util.c` at commit
  `5a2fa3e0` (the head of `master` on December 28).

## 1. In short

| Question | Answer |
|---|---|
| Enough USB ports? | **No.** The machine as it would be built in January needs six USB devices at once on four ports, and no hub is on any list (section 2). |
| Enough USB current? | Enough for the six January devices (they are small), but only because they are small. The Pi is fed from a DIN-rail supply through a plain cable, so it limits all its USB ports together to 600 mA unless one setting is changed, and no file here names that setting (section 3). |
| 40-pin header free of clashes? | **No.** The MCC 128 uses GPIO 16 and GPIO 20 for its own Reset and IRQ lines. The pin map puts LASER_EMISSION on GPIO 16 and LIMIT_OK on GPIO 20. No file here knows this (section 5.1). |
| Every header pin spoken for? | Yes: all 28 GPIOs have a claimant, so there is no spare pin. GPIO 5 and 6 belong to options that are not being bought, so they are free in practice (section 4). |
| Power-up states safe? | Seven of the nine outputs sit low while the Pi boots. GPIO 4 (LEDS) and GPIO 6 (BLOWER) are in the group that the Pi pulls up at reset; neither has a load today (section 5.4). |
| Camera, supply, storage, clock battery, cooling on a list? | Camera and its cable: later list. Supply: on the Jan 4 list, but the cable from it to the Pi is not. Storage: a 32 GB microSD card is on the Jan 4 list. Clock battery and cooling: on no list (section 6). |

## 2. USB devices against four USB-A ports

The Pi 5 has four USB-A ports (two USB 3.0, two USB 2.0). Under the $35k cap there is no PC, so the supervisor and
the I/O node both run on the Pi (PR 510 `control/README.md` lines 1289-1310), and every serial device plugs into it.

| # | Device | Why the software needs it | Where in the code | Part on a list? | Its USB cable or adapter on a list? | When |
|---|---|---|---|---|---|---|
| 1 | Scan controller board (the Pico 2 on it) | drives the scan head and the laser's gate and power | PR 556 `control/ftctl/hw/xy2.py` lines 863 and 933 (default port `/dev/ttyACM0`) | A30, ordered, then canceled for a fix; re-order pending (`budget-35k/bought.csv`) | yes: USB A to micro-B, 2 m, in the enclosure's list (`control/scan-controller/enclosure/out/enclosure_bom.csv` line 17), which is row A31, Jan 4 line 211 | January |
| 2 | Host-beat Pico (a second, loose Pico) | makes the 50 Hz signal on the board's IN4; without it the board cuts every list | PR 556 `control/ftctl/hw/beat.py`; `control/xy2-100/host-beat/README.md` | **PR 556 only**: `control/xy2-100/bom.csv` X01 (three Pico 2 H, route "bench"); not in `budget-35k/` or on the Jan 4 list | **no** | January |
| 3 | Laser RS-232 | status word, emission on and off, guide beam | `control/ftctl/hw/ipg.py`; `config.py` (PR 510 line 225) | laser bought | Jan 4 line 205, "vendor to choose" (PR 506 W09 names an FTDI US232R-100) | January |
| 4 | RS-485 adapter for the two SOLO heater controllers | plate and block temperatures and setpoints | `hw/pinode.py` `SoloPid`, `--rs485 /dev/ttyUSB0` | SOLOs: Jan 4 list | bought Dec 18 with the 16-input board (`bought.csv` C3) | January |
| 5 | Zaber recoater stage | spreading | `hw/zaber.py` | bought (used X-LSM150A) | Zaber X-USBDC bought (`bought.csv` M1e) | January |
| 6 | Teensy 4.1 (screw piston) | step and direction for the piston | PR 510 `hw/stepdir.py`; `config.py` line 533 (default `/dev/ttyACM0`) | A11, Jan 4 line 384 | **no**: no micro-USB cable on any list | January |
| 7 | UPS (NUT over USB) | POWER_LOST | PR 510 `hw/nut.py` | later (PR 510 R490-04; PR 500 `install/bom-rows.csv` rows 22, 23 and 25) | comes with the UPS | later |
| 8 | PicoScope 4824A | the recorder | PR 510 `hw/picoscope.py` | later (B0451) | later (B0441) | later |
| 9 | 1 TB USB SSD | the recorder's data | PR 510 `control/bom-rows-490.csv` R490-17 | later | - | later |
| - | Keyboard and mouse, or a laptop on the network | someone has to type `ftctl` commands | - | on no list | - | January |

Six devices are needed at once in January, on four ports. PR 556's own note says the same: "this is the sixth USB
serial device on a Pi with four ports, so a hub as well" (`control/xy2-100/host-beat/README.md`), but that hub never
reached a parts list. I searched the Jan 4 list, `bom-full/bom-full.csv`, `budget-35k/adds.csv`, `parts.csv`, PR 506's
`wiring/out/bom-rows.csv`, PR 510's `control/bom-rows-490.csv`, PR 556's `control/xy2-100/bom.csv` and PR 500's
`install/bom-rows.csv` for "hub": no hit. The camera is not a USB device (it is on the Pi's camera connector).

**Port names.** Two devices default to the same name, `/dev/ttyACM0`: the Teensy (PR 510 `config.py` line 533) and
the scan controller (PR 556 `hw/xy2.py` lines 863, 933). The laser's default is `COM3`, a Windows name (PR 510
`config.py` line 225), and the node's RS-485 default is `/dev/ttyUSB0` while two or three adapters of the same kind
are plugged in (laser, RS-485, Zaber). Linux hands these names out in the order the devices appear, so the defaults
will point at the wrong device on some boots. PR 510's io-list row M-22 already says to name the Teensy "by
/dev/serial/by-id"; the same is needed for all six, and the beat Pico is already opened by its serial number.

## 3. USB current

What Raspberry Pi's documentation says (page above, "Typical power requirements"): with a 5 A supply that
negotiates over USB-C the Pi 5 "provides 1.6 A of power to downstream USB peripherals"; and "When connected to any
other compatible power supply, Raspberry Pi 5 restricts downstream USB devices to 600 mA of power." The limit is one
total for all four ports. The same page says the limit can be lifted with `usb_max_current_enable=1` in
`/boot/firmware/config.txt`, that the bootloader setting `PSU_MAX_CURRENT` "instructs the firmware to skip USB
power-delivery negotiation", and that "The fan connector pulls from the same current limit as USB peripherals."

How this Pi is fed: a Mean Well HDR-60-5 (5 V, 6.5 A; `bom-full.csv` B0392, Jan 4 line 150) through "a USB-C power
pigtail rated 5 A" (PR 506 `wiring/README.md` line 265; `wiring/out/wire-list.csv` line 177). A DIN-rail supply does
not negotiate, so the Pi will treat it as a 3 A supply and hold the ports to 600 mA. The base io-list still says
"5 V 5 A (27 W USB-C supply)" (`control/io-list.csv` row P-01), which is the official supply and would negotiate; the
two disagree. No file on any branch mentions `usb_max_current_enable` or `PSU_MAX_CURRENT` (searched the base
checkout and PRs 500, 506, 510, 556 and 653).

Does it matter? For January, not much: two Picos, a Teensy and three USB-serial adapters draw well under 600 mA
together (my estimate, about 0.3 A; I did not read each maker's figure). It matters as soon as the recorder comes:
a PicoScope 4824A and a USB SSD are both bus-powered and each can draw most of an amp (estimate). The smallest fix
covers both cases: a mains-powered USB hub (seven ports) on the Jan 4 list, and one line in the Pi's setup notes
(`usb_max_current_enable=1`, which is safe here because the HDR-60-5 can give 6.5 A).

## 4. The 40-pin header, pin by pin

"Claimed by" gives the name in `control/ftctl/hw/pinode.py` (the same pin map on the base checkout line 31-34, PR 556
line 31-34 and PR 510 line 42-53), the row in `control/io-list.csv`, and PR 506's wire number in
`wiring/out/wire-list.csv`. Inputs are active low: a 24 V signal turns an opto on, and the opto pulls the pin to
ground. Outputs are active high into Weidmuller MOS modules, which drive the 24 V relays.

| Pin | Name | Claimed by | Also used by | Remarks |
|---|---|---|---|---|
| 1 | 3.3 V | pull-ups on the input board (PR 506 PU-1 to PU-8) | HATs | |
| 2 | 5 V | HATs; 5 V side of the MOS modules comes from the HDR-60-5, not this pin | | |
| 3 | GPIO 2 (SDA) | WATER_OK in (io-list H-03, wire 627) | PR 510: SHT45 room sensor on I2C (later) | fixed 1.8 kohm pull-up on the Pi; see 5.5 |
| 4 | 5 V | | | |
| 5 | GPIO 3 (SCL) | LID_CLOSED in (S-09, wire 628) | PR 510: SHT45 (later) | fixed 1.8 kohm pull-up |
| 6 | GND | | | |
| 7 | GPIO 4 | LEDS out (P-06, wire 507) | | pulled up at reset; see 5.4 |
| 8 | GPIO 14 (TXD) | SAFETY_OK in (S-07, wire 621) | the Pi's serial port, if switched on | see 5.3 |
| 9 | GND | | | |
| 10 | GPIO 15 (RXD) | LASER_PS_ACTIVE in (L-11, wire 622) | the Pi's serial port, if switched on | see 5.3 |
| 11 | GPIO 17 | ARGON out (G-01, wire 501) | | |
| 12 | GPIO 18 | BEACON out (S-15, wire 508) | | |
| 13 | GPIO 27 | ARGON_LOW out (G-02, wire 502) | | |
| 14 | GND | | | |
| 15 | GPIO 22 | VENT out (G-03, wire 503) | | |
| 16 | GPIO 23 | TRACE_SAMPLE out (G-04, wire 504) | | |
| 17 | 3.3 V | | | |
| 18 | GPIO 24 | VIBRATOR out (G-09, wire 505) | | |
| 19 | GPIO 10 (MOSI) | MCC 128 and MCC 134 (SPI) | | |
| 20 | GND | | | |
| 21 | GPIO 9 (MISO) | MCC 128 and MCC 134 (SPI) | | |
| 22 | GPIO 25 | HEAT_EN out (T-07, wire 506) | | |
| 23 | GPIO 11 (SCLK) | MCC 128 and MCC 134 (SPI) | | |
| 24 | GPIO 8 (CE0) | MCC 128 and MCC 134 (chip select; the address pins pick the board) | | |
| 25 | GND | | | |
| 26 | GPIO 7 (CE1) | K1_ON in (T-07, wire 629) | SPI0's second chip select | needs `dtoverlay=spi0-1cs`; see 5.2 |
| 27 | GPIO 0 (ID_SD) | HAT ID EEPROMs | | reserved; nothing else is on it (fine) |
| 28 | GPIO 1 (ID_SC) | HAT ID EEPROMs | | reserved; nothing else is on it (fine) |
| 29 | GPIO 5 | SIGN_LIT in (S-17, wire 630) | | the door sign is an option at quantity 0: free in practice |
| 30 | GND | | | |
| 31 | GPIO 6 | BLOWER out (G-10) | | the loop is an option at quantity 0: free in practice; pulled up at reset |
| 32 | GPIO 12 | MCC HAT address bit 0 | | |
| 33 | GPIO 13 | MCC HAT address bit 1 | | |
| 34 | GND | | | |
| 35 | GPIO 19 | LASER_READY in (L-10, wire 624) | | |
| 36 | **GPIO 16** | LASER_EMISSION in (L-12, wire 623, pull-up PU-3) | **MCC 128 Reset** | **clash; see 5.1** |
| 37 | GPIO 26 | MCC HAT address bit 2 | | |
| 38 | **GPIO 20** | LIMIT_OK in (T-08, wire 625, pull-up PU-5) | **MCC 128 IRQ** | **clash; see 5.1** |
| 39 | GND | | | |
| 40 | GPIO 21 | ROOM_O2_OK in (G-08, wire 626) | | MCC's library reads GPIO 21 as the interrupt line of its digital-I/O HAT (`lib/util.c` line 64); neither HAT here uses it |

PR 506's wire list ends with six reserved monitor inputs and the remark that "no GPIO is left" (`wire-list.csv` lines
187-192). That is right: nothing can be added to this header without taking a pin from GPIO 5 or 6.

## 5. Clashes and conditions

### 5.1 GPIO 16 and 20 belong to the MCC 128 (not known to any file here)

Measurement Computing's MCC 128 specification, page 3, lists the "Raspberry Pi GPIO pins used": "GPIO 8, 9, 10, 11
(SPI interface); ID_SD, ID_SC (ID EEPROM); GPIO 12, 13, 26 (Board address); GPIO 16, 20 (Reset, IRQ)". The MCC 134
specification, page 5, lists only the first three groups. MCC's library agrees: `lib/mcc128.c` line 108
`#define RESET_GPIO 16` and line 109 `#define IRQ_GPIO 20`; its firmware-update routine (lines 2686-2695) drives
GPIO 16 high for 1 ms to reset the board's microcontroller and reads GPIO 20 to see when it is ready.

The repository's statement is "the HATs use GPIO 8-11, 12, 13 and 26 (MCC electrical specs), which the pin map
below avoids" (`control/ftctl/hw/pinode.py` line 9 on the base checkout, PR 510 and PR 556; `control/io-list.csv`
row P-01). That is true of the MCC 134 and incomplete for the MCC 128. The pin map then puts LASER_EMISSION on
GPIO 16 and LIMIT_OK on GPIO 20 (`pinode.py` line 33 on the base checkout, line 44 on PR 510), and PR 506 wires an
opto collector and a 10 kohm pull-up to 3.3 V to each (`wiring/out/wire-list.csv` lines 144 and 148, and PU-3 and
PU-5 on lines 161 and 163).

What I expect to happen (inferred from the library; not tested on a board, and MCC does not publish the HAT's
schematic): the library resets the board by driving GPIO 16 high, so a pull-up that holds GPIO 16 high whenever the
laser is not emitting would hold the MCC 128's microcontroller in reset. The node would then fail to open the
MCC 128 or read nothing from it, which takes away the trace O2, percent O2 and room O2 readings. On GPIO 20 the HAT
drives its IRQ line while the opto pulls the same wire, so LIMIT_OK could read wrong either way. Neither failure is
unsafe (the supervisor faults on a lost O2 signal, and K2 itself cuts the heaters), but the machine would not run.

Smallest fix: move the two inputs to GPIO 5 and GPIO 6 (the door sign and the loop blower are not being bought),
change the two numbers in `IN_PINS`, the io-list row P-04 and wires 623 and 625, and correct the sentence on line 9.
Do it before the input board is built.

### 5.2 GPIO 7 is SPI0's second chip select

The kernel's SPI driver claims GPIO 7 and 8 as chip selects unless told otherwise, so K1_ON on GPIO 7 needs
`dtoverlay=spi0-1cs` in `/boot/firmware/config.txt`. The code and the README say so (`pinode.py` comment;
`control/README.md` line 470 on the base checkout), which is fine. There is no setup script or checklist for the Pi
on any branch that applies it, so it rests on whoever images the card. K1_ON is only logged, so a miss here is a
nuisance, not a hazard; but an unclaimed pin error from gpiozero would stop the node at start.

### 5.3 GPIO 14 and 15 are the header's serial port

Raspberry Pi's pinout gives pin 8 as GPIO 14 (TXD) and pin 10 as GPIO 15 (RXD). SAFETY_OK and LASER_PS_ACTIVE are
on them. If the serial port is switched on (the serial option in `raspi-config`, or `enable_uart=1`), GPIO 14 becomes
an output that idles high and the opto would fight it. No file on any branch says to leave the serial port off; the
only boot setting named anywhere is `dtoverlay=spi0-1cs`. Smallest fix: one line in the Pi's setup notes, and a
check of `pinctrl get 14,15` in PR 506's bench tests.

### 5.4 Outputs while the Pi boots, and after the node stops

Raspberry Pi's documentation: "Following a power-on reset, GPIO pins are generally configured as inputs" and "Most
GPIOs have a default pull applied". The page does not list the pulls. On earlier models GPIO 0 to 8 are pulled up
and GPIO 9 to 27 pulled down; I believe the Pi 5 is the same but did not confirm it from a Raspberry Pi document, so
it should be measured (`pinctrl` on the bare Pi) before the relays are connected.

If that holds: ARGON (17), ARGON_LOW (27), VENT (22), TRACE_SAMPLE (23), VIBRATOR (24), HEAT_EN (25) and BEACON (18)
are pulled down and their relays stay off until the node drives them, which is what the io-list asks ("all
de-energized = safe", row P-03). LEDS (GPIO 4) and BLOWER (GPIO 6) are pulled up through about 50 kohm. Whether that
is enough to switch a Weidmuller MOS module on is not known: `parts.csv` row C3 says the modules "switch on at about
2 V with under 0.1 mA in" and "The data sheet doesn't say what a floating input does, so fit pull-downs or check the
outputs at the Pi's boot." No pull-down resistors are on any list and PR 506's wire list has pull-ups for the inputs
only. Today LEDS has no load (the lights are deferred) and BLOWER has no module, so nothing moves; the point is that
the two pins should not be reused for anything that matters without a pull-down.

The io-list row P-03 and the comment at `pinode.py` line 29 still say the outputs go through a ULN2803A. The parts
bought are eight Weidmuller MOS modules (B0398) into Phoenix relays (B0397), and PR 506 wires those. A ULN2803A
needs about 1 mA from the pin and stays off on a 50 kohm pull-up; a MOS module may not. The text should follow the
parts.

### 5.5 GPIO 2 and 3 have fixed 1.8 kohm pull-ups

Raspberry Pi's documentation: "GP2 (SDA) and GP3 (SCL) have fixed 1.8 kohm resistors". An opto on either pin has to
sink 3.3 V / 1.8 kohm = 1.8 mA. PR 506 says its LTV-847 "sinks 2.4 mA at its 50% minimum CTR with 4.9 mA in ... far
more than either pull-up needs" (`wiring/README.md` lines 157-160). For GPIO 2 and 3 the margin is 2.4 / 1.8 = 1.3,
and the 50 % figure is for a transistor that is not saturated, so the low level on these two pins is not assured.
PR 506's io-list row P-04 does say "check on the bench". These are WATER_OK and LID_CLOSED. Moving them off GPIO 2
and 3 is not possible (no pins left once 5.1 takes GPIO 5 and 6), so the fix is a lower input resistor on those two
channels (for example 2.2 kohm, 10 mA) and the bench check PR 506 already lists.

PR 510 puts the SHT45 room sensor on the same two pins (I2C) and moves WATER_OK and LID_CLOSED to an RS-485 input
module; both parts are on the later list, and under the cap the node runs with `--no-di --no-sht45`
(PR 510 `control/README.md` line 1182), which keeps the two inputs on GPIO 2 and 3. That is consistent.

### 5.6 What was checked and is fine

- GPIO 0 and 1 (HAT ID) carry nothing else.
- GPIO 8 to 11 and 12, 13, 26 carry nothing but the HATs.
- The two HATs get different addresses (MCC 134 at 0, MCC 128 at 1: `pinode.py`), set by jumpers on the boards.
- All inputs are active low with a pull-up, so a pulled ribbon or a dead input board reads "not OK" on every input.
- The MCC 128 has eight single-ended channels; the node uses 0, 1, 2 (O2 loops), 3, 4 (loop option) and 5 (dew
  point, loop option). Channels 6 and 7 are free on the base checkout, PR 510 and PR 556.

## 6. The Pi's other connectors

| Item | What the files say | On a list? |
|---|---|---|
| Camera | Raspberry Pi HQ camera on CAM0 (io-list P-05; PR 510 `pinode.py` `PiCamera`). The Pi 5's camera connectors are the small 22-pin kind; the row for the cable is the right one ("standard (15-pin) to mini (22-pin), 500 mm", B0442). | later (B0443 camera, B0442 cable, B0463 lens). PR 510's `now_set()` sets `camera = False`. Fine. |
| Power supply | HDR-60-5, 5 V 6.5 A (B0392). | Jan 4 line 150. **The USB-C pigtail from it to the Pi is on no list** (PR 506 `wire-list.csv` line 177 names it without a part). The supply's output should be set to 5.1 V at the Pi (the official supply is 5.1 V); no file says so. |
| Storage | 32 GB microSD (B0360). | Jan 4 line 148. Enough for the operating system and build logs; the recorder's data goes to a 1 TB SSD that is on the later list (PR 510 R490-17). |
| Clock battery | The Pi 5 keeps time through a power cut only with a battery on its J5 (BAT) connector (Raspberry Pi documentation, "Real Time Clock"). | **on no list.** Without it, and without a network time server, the build logs carry wrong dates after every power-off. |
| Cooling | Nothing. The Pi sits under two stacked HATs in a closed cabinet. | **on no list.** Raspberry Pi's active cooler does not fit under a HAT without taller standoffs; a heatsink case or a small fan on the cabinet would do. The load is light, so this is a later item. |
| Network | One Cat 6 cable, "the PC to the Pi node" (B0356, Jan 4 line 182). | on the Jan 4 list, though there is no PC under the cap. PR 506 moves the PC link to later (W31). It is still useful as the way an operator's laptop reaches the Pi; no file says how the operator types commands. |
| HAT stack and header access | Two HATs on the header, plus PR 506's input board on "a 2 x 20 header and ribbon to the Pi" (W28). | The MCC HATs come with stacking headers; how the ribbon reaches the header with two HATs on it is not drawn. Could not check. |

## 7. Where the branches disagree (step 5)

| # | Subject | Base checkout (`499a3a40`) | Other branches | Why it matters |
|---|---|---|---|---|
| 1 | The digital input hardware | io-list P-04: "Opto input board (16-ch, 24 V -> 3.3 V, PC817 class)", "part to choose". The lists buy, and `bought.csv` row C3 records as bought on Dec 18, an eletechsup 24DIA16, which is an RS-485 Modbus module (B0369). `pinode.py` reads Pi pins. | PR 506 (io-list at `8363c172`): "Opto input board, BYU-built: 12 channels ... 3 x Lite-On LTV-847", W28, and says the eletechsup board "put the inputs on a bus, not on Pi pins". PR 510: a Waveshare 8-input Modbus module at address 3 for the monitor inputs (P-10, R490-06, later). | No code on any branch reads the 24DIA16. The board the code needs (W28) is on PR 506's list only. Jan 4 line 210 wires the dump's flow switch "to a spare input of C3's 16-input board". |
| 2 | The output interface | io-list P-03 and `pinode.py` line 29: ULN2803A. | PR 506 wires eight MOS modules (wires 501-508); `bom-full.csv` B0398 buys them. | Text only, but see 5.4. |
| 3 | K4's contacts | io-list G-08 wants two NO contacts (argon permit, and ROOM_O2_OK). | The relay bought has one changeover contact (B0397). PR 506 wire 230-3 (`wire-list.csv` line 99) feeds the ROOM_O2_OK opto from the argon-permit node instead. | Works as PR 506 draws it; the base io-list is stale. |
| 4 | UPS signals | not present. | PR 510: NUT over USB on the Pi (`hw/nut.py`), or a relay card on input 8 (io-list U-01, R490-05 at quantity 0). PR 500 (`install/bom-rows.csv` at `2bbe3844`, rows 22, 23 and 25; `install/ups.md` lines 146-147): the 5PX's built-in relay to "Pi input module IN8" and "5PX USB - PC". | Both later. One of the two has to give way: there is no PC, and the input module is itself later. |
| 5 | MCC 128 channel 6 | free. | PR 517 (`e8d7b53e`): box pressure on channel 6, and channel 7 for the gate-permit board. PR 562 (`7400c247`): the build-module ID resistor on channel 6. | Two later features claim one channel. |
| 6 | io-list row ids | - | PR 562's io-list has two rows with the id M-01. | A lookup by id returns the wrong row. |
| 7 | The piston's controller | Zaber X-VSR20A on the Zaber chain. | PR 510: a Teensy 4.1 (`firmware/steppiston/steppiston.ino`, marked "NOT YET RUN ON HARDWARE"), over USB. The Jan 4 list follows PR 510 (A09, A11-A16). | The Teensy's level-shifter, dividers and perfboard (R490-01 to 03, "now" on PR 510) are not in `budget-35k/adds.csv` or on the Jan 4 list. |
| 8 | The scan controller's port | RTC4 or RTC5 in a PC (later). | PR 556: USB, default `/dev/ttyACM0`; PR 510: the Teensy, default `/dev/ttyACM0`. | The two PRs have not met; see section 2. |
| 9 | The host beat's source | - | PR 506 wire 851 comes from "(USB GPIO adapter, issue 549)" and is "open" (`wire-list.csv` line 184; `wiring/README.md` section 3.8). PR 556 uses a spare Pico's GP15 at 3.3 V and warns "Never connect J4-4 to 24 V". | PR 506's terminal X4:30 sits in a row of 24 V signals. See board-connections.md. |
| 10 | "The PC" | io-list P-01 "Ethernet to the PC", L-07 "PC COM (USB-RS232)", P-09 "PC USB 3". | PR 506 `wiring/README.md` lines 234-236 still runs the laser's serial link "from the PC"; its row W09 says "the Pi takes the PC's place". | Text; the Pi is the only computer under the cap. |
| 11 | The Pi's supply | io-list P-01: "5 V 5 A (27 W USB-C supply)". | `bom-full.csv` B0392 and PR 506: HDR-60-5 through a pigtail. | Decides the USB current limit (section 3). |
| 12 | The laser's control connector | io-list L-10 to L-12: pins 19, 23 and 24 of a 24-pin connector. | Jan 4 line 4 and line 263: "the laser has a DA-15 (ANALOG CONTROL) and a BNC (MODULATION)"; line 221: M12 plugs for INTERLOCK and RESET, "after the rear-panel photos". | LASER_READY, LASER_PS_ACTIVE and LASER_EMISSION have no confirmed pin on the laser that was bought. |
| 13 | Budget row ids A40 and A41 | `budget-35k/adds.csv` (last changed `c1cb8fcd`): A40 is the Gems flow switch, A41 the booster and series-loop fittings. | PR 506 `budget-35k/adds.csv` (last changed `a500af62`): A40 is the 18-core control cable (W01), A41 the 12-core shielded cable (W02), and A42 to A66 are the rest of the wiring rows. | The two files give the same id to different parts, so PR 506 cannot merge as it is, and its 27 rows are not in the base budget. |
| 14 | PR 506's wiring rows on the Jan 4 list | The Jan 4 list is built from the base lists. | PR 506 `wiring/out/bom-rows.csv` has 31 rows marked "now". 7 are on the Jan 4 list under the same part number; 24 (about $1,000 at PR 506's prices) are not. Some have a base-list equivalent under another number (DIN rail, terminal blocks, door switches), some do not (W28 the Pi input board, W01 and W03 cables, W06 the X4 terminals that the scan controller lands on, W16 and W17 the station). | Not reconciled row by row in this audit. One count differs outright: the base list buys two door switches (D4NS-2CF, Jan 4 line 249) and PR 506 wants three (D4NS-4CF, W21). |
