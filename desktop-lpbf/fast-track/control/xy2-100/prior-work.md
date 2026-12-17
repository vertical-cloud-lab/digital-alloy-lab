# Open XY2-100 code: what exists (issue 549)

**Short answer:** the Raspberry Pi RP2040/RP2350 with PIO is the best open starting point, and an open LPBF machine
already drives its scan head from an RP2350. No open microcontroller project has RTC-class features: a correction
table, the full set of delays and status decoding together. That layer is ours to write, and `PROTOCOL.md`,
`firmware/` and `../ftctl/hw/xy2.py` are the first version of it.

Surveyed 2026-12-17 from the projects' own repositories. "Last commit" and stars are as read that day. "—" means the
project has no STATUS read, delays, sky-writing, laser output or watchdog.

## 1. Projects

| Project | License | Target | How the stream is made | STATUS, delays, laser, safe state | Input | Last commit, stars | Notes |
|---|---|---|---|---|---|---|---|
| [OPAL](https://github.com/opengalvo/OPAL) | LICENSE file GPL-2.0; file headers GPL-3+ | Teensy 4.0 | QuadTimer1 compare interrupt at about 4 MHz (two per bit) writing GPIO6_DR directly ([L63](https://github.com/opengalvo/OPAL/blob/master/lib/XY2_100/XY2_100.cpp#L63), [L96](https://github.com/opengalvo/OPAL/blob/master/lib/XY2_100/XY2_100.cpp#L96)); no DMA | 12-bit PWM (Synrad 48) and SSRs only | G-code | 2024-11-02, 115 | "PRE ALPHA"; [copied](https://github.com/NOBIC-NTU/MiniGalvoControl/blob/master/Mini-XY2-100/XY2_100.cpp) by NOBIC-NTU |
| [Tuet/XY2_100](https://github.com/Tuet/XY2_100) | MIT | Teensy 3.2/LC | FTM2 timer triggers DMA into GPIOD at 4 MHz, ping-pong buffers | — | `setXY()` | 2019-02-09, 34 | |
| [DTU firmware](https://github.com/DTUOpenAM/Open-Controller-Firmware) | MIT | Teensy 3.6 (its Teensy 4 path is marked "Doesn't work", [L118](https://github.com/DTUOpenAM/Open-Controller-Firmware/blob/main/src/XY2_100.cpp#L118)) | FTM1 → DMA → GPIOD, from Tuet | Reads two head status lines as levels; sends SCANLAB command frames that select what the status line returns ([L235](https://github.com/DTUOpenAM/Open-Controller-Firmware/blob/main/include/Commands.h#L235)); sky-writing; a laser-on timeout ([L106](https://github.com/DTUOpenAM/Open-Controller-Firmware/blob/main/include/Commands.h#L106)) | G-code | 2024-10-10, 2 | "Discontinued" |
| [Laseroids](https://github.com/Megatokio/Laseroids) | BSD | RP2040 | PIO at 8 MHz: CLK+SYNC, X and Y state machines, parity worked out in program flow; a fourth machine shifts 10 laser bits per frame, so the gate has 1 µs resolution ([.pio](https://github.com/Megatokio/Laseroids/blob/main/XY2-100.pio)) | If the FIFO empties it repeats the last position and forces the laser off ([L95](https://github.com/Megatokio/Laseroids/blob/main/XY2-100.pio#L95)) | a built-in game | 2021-04-14, 9 | "Work in progress" |
| [XY2Galvo](https://github.com/earlynerd/XY2Galvo) | BSD-3 | RP2040 | Laseroids' .pio file unchanged; core 1 does the drawing | Start, polygon-corner and end delays, plus a 14-frame laser delay line ([L69](https://github.com/earlynerd/XY2Galvo/blob/main/src/XY2Galvo.h#L69)); `requestAbort()` | C++ API, SVG paths | 2025-11-30, 2 | |
| [OISK Metal 3D Printer, CPU-C](https://github.com/Open-Industrial-Starter-Kit/metal-3d-printer/tree/main/firmware/CPU-C) | design files CERN-OHL-S-2.0; **no license stated for the code** | RP2350B | PIO master (X+CLK) and slave (Y+SYNC); 319 cycles at 32 MHz = 100.3 kHz; repeats the last frame if the FIFO empties | Jump, mark and laser-on delays ([L879](https://github.com/Open-Industrial-Starter-Kit/metal-3d-printer/blob/main/firmware/CPU-C/README.md?plain=1#L879)); 0-10 V via PWM and an LM358; a MOD gate; gate off on abort; no STATUS input | JSON commands, G-code layers held in PSRAM | 2026-12-16, 12 | "rest in preparation" |
| [klipper-laser](https://github.com/rolyautomation/klipper-laser) | GPL-3 in file headers | RP2040 under a Klipper host | PIO clock machine; X and Y machines wait on it | Fiber-laser latch, MO and EE lines; no delays found | Klipper G-code | 2025-08-24, 8 | engraver |
| STM32: [F429](https://github.com/makaixindalao/stm32f429_xy2-100_demo), [H743](https://github.com/belikoff16/XY2-100-), [QSPI](https://github.com/hyperchao0/qspi4xy2-100) ([Rust port](https://github.com/phycrax/qspi4xy2-100-embassy)), [Luos](https://github.com/Luos-io/luos_engine/blob/main/examples/projects/product/laser/lib/Galvo/xy2-100.c) | none, none, GPL-3.0, MIT | F429, H743, any part with QUADSPI, L4 | In order: TIM4 clock with TIM8-triggered DMA into GPIO; two SPIs with 20-bit frames and DMA; QSPI at 10 bytes a frame with a blocking write; TIM6 → DMA → GPIO ring buffer | — (Luos interpolates a sample stream) | APIs | 2026-03-13, 2025-03-24, 2024-09-16, 2024-03-22 | demos |
| ESP32/Arduino: [txpzyr](https://github.com/txpzyr/xy2_100), [georgemihaila](https://github.com/georgemihaila/xy2-100) + [galvo-controller](https://github.com/georgemihaila/galvo-controller) | GPL-3.0 | ESP32, any Arduino | Software bit-bang; asked whether it runs at 2 MHz, the georgemihaila README says "Most likely not" | PWM laser (galvo-controller) | demo; G-code | 2020-12-28, 2025-09-19 | |
| [LinuxCNC xy2mod](https://github.com/LinuxCNC/linuxcnc/blob/master/src/hal/drivers/mesa-hostmot2/xy2mod.c) ([VHDL](https://github.com/sensille/litehm2/blob/master/hostmot2/xy2mod.vhd)) | VHDL GPL-2+ or BSD-3 | Mesa FPGA cards | 2 MHz shift registers; 100k positions/s interpolated from position, velocity and acceleration; 16/18-bit and command modes | A filtered 20-bit status register; the hostmot2 watchdog (5 ms) turns the pins into inputs ([man page](https://github.com/LinuxCNC/linuxcnc/blob/master/docs/src/man/man9/hostmot2.9.adoc)); no laser timing | HAL | 2026-08-10 | custom bitfiles only |
| BJJCZ LMC board + [balor](https://gitlab.com/bryce15/balor), [meerk40t](https://github.com/meerk40t/meerk40t/tree/main/meerk40t/balormk), [galvoplotter](https://github.com/meerk40t/galvoplotter) | host code GPL-3.0+, MIT, MIT; the board's firmware is closed (Altera FPGA and Cypress 8051, [Hackaday](https://hackaday.com/2022/01/16/open-source-replacement-for-ezcad)) | USB board | done on the board | Laser on/off, polygon, jump and fly delays; `.cor` correction tables ([controller.py](https://github.com/meerk40t/meerk40t/blob/main/meerk40t/balormk/controller.py)) | runs on Linux through pyusb | 2022-11-06, 2026-09-25, 2023-10-27 | LightBurn supports these boards |

**Also found:**
- A [devlog for an ESP32-S3 board](https://forum.lightburnsoftware.com/t/personal-hackathon-devlog/185882) that
  presents itself as an LMCv2 board over USB so that LightBurn connects. No code is published.
- [GalvOS](https://github.com/Andre1Becker/GalvOS) drives analog galvos, not XY2-100.
- [Siemens TM FAST](https://github.com/siemens/simatic-s7-1500-tm-fast-vhdl-application-examples/tree/main/Laser%20Application)
  is MIT-licensed VHDL with 10 µs frames, for Siemens' own FPGA module.
- [galvoCtrl_ethercat](https://github.com/ZhangR0228/galvoCtrl_ethercat) is an STM32F407 with an EtherCAT chip and a
  busy-wait bit-bang.

**Gaps:**
- No working Teensy 4 FlexIO or DMA code, and no iCE40 or ECP5 core.
- Mesa has no stock XY2-100 bitfile: Mesa said so on the LinuxCNC forum in
  [2020](https://www.forum.linuxcnc.org/27-driver-boards/39850-linuxcnc-support-for-xy2-100-interface-using-xy2mod-and-hostmot2-firmware?start=0)
  and built a custom one for the
  [7I95T in Jan 2026](https://www.forum.linuxcnc.org/27-driver-boards/56411-using-mesa-7i95t-for-laser-galvo-xy2-100-control?start=10).
- LightBurn supports EZCAD2, EZCAD3 and BSL galvo controllers, plus "a limited number of GCode-based" galvos
  ([docs](https://docs.lightburnsoftware.com/2.1/Explainers/LaserTypes/)). No open firmware was found that is
  confirmed to work with it.

## 2. Encoding, parity and STATUS

**Positions are offset binary:** 0x0000 at one end, 0x8000 at the center, 0xFFFF at the other end.
- Newson's XY2-100 datasheet: "D15-D0, offset binary" and "P, even parity"
  ([copy](https://github.com/georgemihaila/xy2-100/blob/main/docs/Documents_TD_XY2-100_R0703.pdf)).
- Pangolin/ScannerMAX: `DATA_MIDPOINT 32768 // Center value`
  ([L11](https://github.com/SCANNERMAX/MACH-DSP-SDK/blob/main/Arduino/xy2-100-16bits/xy2-100-16bits.ino#L11)).
- Mesa adds 131072 to the signed 18-bit position, "offset 1/2 way up"
  ([L252](https://github.com/sensille/litehm2/blob/master/hostmot2/xy2mod.vhd#L252)).
- DTU centers at full scale / 2
  ([L205](https://github.com/DTUOpenAM/Open-Controller-Firmware/blob/main/include/GalvoControl.h#L205)) and drove a
  SCANLAB intelliSCAN III 20
  ([thesis](https://github.com/s173940/lpbf-scanner-control/blob/main/Chapters/Introduction.tex#L74)).
- sigrok's decoder prints positions as signed
  ([L166](https://github.com/sigrokproject/libsigrokdecode/blob/master/decoders/xy2-100/pd.py#L166)), so its readout
  shows the center as −32768. That is a display choice, not the wire format.
- No public SCANLAB document found states the wire encoding. The bench check against the RTC4's capture settles it
  (`PROTOCOL.md` §6).

**Parity comes out opposite depending on which bits are counted:**
- **All 19 bits before it (the `001` header and the data):** sigrok
  ([L104](https://github.com/sigrokproject/libsigrokdecode/blob/master/decoders/xy2-100/pd.py#L104)), Tuet, Laseroids,
  Mesa, the QSPI library, OISK, and the firmware of Ben Krasnow's two-photon mesoscope, which labels this choice the
  "LasIA standard" and the other "some DIY libraries"
  ([L74](https://github.com/benkrasnow/Two_photon_mesoscope/blob/main/TwoPhotonFirmware/TwoPhotonFirmware.ino#L74)).
- **The 16 data bits only:** OPAL
  ([L165](https://github.com/opengalvo/OPAL/blob/master/lib/XY2_100/XY2_100.cpp#L165)), georgemihaila, klipper-laser
  and Luos.
- Since the header `001` has one set bit, the two conventions give opposite parity bits. Our firmware defaults to
  the 19-bit rule and has a CONFIG flag for the other (`PROTOCOL.md` §2). The RTC4 capture decides.
- **A likely Mesa bug:** the copies of Mesa's `xy2mod.vhd` checked compute the 16-bit Y parity from the X position
  ([L279](https://github.com/sensille/litehm2/blob/master/hostmot2/xy2mod.vhd#L279)). It looks like a typo; Mesa's
  current source wasn't checked.

**SCANLAB STATUS:**
- `get_head_status` (RTC4 manual, [p. 82](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=82))
  returns a 16-bit word where 1 = OK: bit 15 PowerOK, 14 TempOK, 12 PosAckY, 11 PosAckX, bit 9 = 0, bit 8 = 1, and
  the low byte repeats the high byte. The manualslib text is garbled, so this is a reading, to confirm on the bench.
- On intelliSCAN heads, control commands switch the status line to return set or actual position, position error,
  current or temperature ([p. 77](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=77)). The
  hurrySCAN 25 has the plain status word.
- The hurrySCAN 20/25/30 brings out one STATUS± pair on DB-25 pins 19/6
  ([SCANLAB pin-out](https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf)).

## 3. Open LPBF builds and their controllers

- **OISK Metal 3D Printer:** an RP2350B drives an innoSCAN II-20 over XY2-100 and a 200 W Raycus laser at 0-10 V.
  Its README says the fiber-laser configuration builds (Dec 2026); the diode-laser version is validated on 316L
  ([README](https://github.com/Open-Industrial-Starter-Kit/metal-3d-printer)).
- **Metal Matters:** printed metal with OPAL ([OPAL README](https://github.com/opengalvo/OPAL),
  [video](https://www.youtube.com/watch?v=_SwsatEJn9k)).
- **DTU bachelor project (2022):** ran DTU's Teensy firmware on a SCANLAB intelliSCAN III 20
  ([repo](https://github.com/s173940/lpbf-scanner-control)). So a SCANLAB head does accept XY2-100 from a
  microcontroller.
- **Planned only:** a 500 W metal printer using LinuxCNC xy2mod
  ([forum, Jan 2026](https://forum.linuxcnc.org/additive-manufacturing/58213-galvo-head-protocol-xy2-100)).
- **Controller not stated:** a 500 W DIY SLM printer on
  [Hackaday](https://hackaday.com/2026/01/03/printing-in-metal-with-diy-slm).

## 4. What we take from it

1. **PIO on the RP2350.** Laseroids' BSD-licensed PIO code, reused unchanged by XY2Galvo, makes CLOCK, SYNC, X and Y
   plus a frame-locked laser gate, and turns the laser off when data stops. Our `firmware/src/xy2_100.pio` is written
   fresh for one state machine with side-set (clock and SYNC can't skew), but follows the same idea.
2. **OISK proves the RP2350 path on an LPBF head** at 100.3 kHz with jump, mark and laser-on delays and 0-10 V power.
   Its galvo code has no stated license, so we read it but don't copy it; ask its authors before reusing any.
3. **DTU's Teensy 3.6 code** has sky-writing and SCANLAB status commands, worth reading for the head's command
   frames. It only runs on the older Teensy 3 chips.
4. **Mesa xy2mod** is the most complete (interpolation, status, watchdog), but needs LinuxCNC and a custom bitfile,
   and its laser gate isn't synced to the frames.
5. **The RTC-class layer is ours:** the correction table, the polygon, sky-writing and laser delays, two lists, and
   status decoding. We set the parity rule and offset binary on purpose and check the output with sigrok's decoder
   and against the RTC4's own frames.
