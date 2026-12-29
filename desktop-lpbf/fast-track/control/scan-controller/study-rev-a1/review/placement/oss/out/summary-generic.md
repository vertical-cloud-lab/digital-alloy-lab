# Placement check on open-source boards: `generic-only.json`

| Board | Repository | Commit | Layers | Checks | Pass | Fail | Info | Gate |
|---|---|---|---|---|---|---|---|---|
| Libre Solar BMS C1 | https://github.com/LibreSolar/bms-c1 | `7c2dcc1c4f26` | 4 | 25 | 24 | 0 | 1 | passed |
| SparkFun XRP Controller | https://github.com/sparkfun/SparkFun_XRP_Controller | `86c4cd7fbc40` | 6 | 65 | 63 | 0 | 2 | passed |
| Great Scott Gadgets HackRF One | https://github.com/greatscottgadgets/hackrf | `6166455ade26` | 4 | 179 | 179 | 0 | 0 | passed |
| Great Scott Gadgets Cynthion | https://github.com/greatscottgadgets/cynthion-hardware | `40cbd9df5fc5` | 6 | 118 | 118 | 0 | 0 | passed |
| Glasgow Interface Explorer revC3 | https://github.com/GlasgowEmbedded/glasgow | `dea426cd629d` | 4 | 150 | 150 | 0 | 0 | passed |
| Glasgow Interface Explorer revD1 | https://github.com/GlasgowEmbedded/glasgow | `dea426cd629d` |  | | | | | not loadable: file format 20260206 (KiCad 10): KiCad 9's pcbnew cannot read it |
| mjbots moteus x1 | https://github.com/mjbots/moteus | `5d9c6693123a` | 6 | 86 | 85 | 0 | 1 | passed |
| mjbots moteus (hw/r5) | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 55 | 53 | 1 | 1 | failed |
| mjbots moteus c1 | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 50 | 48 | 0 | 2 | passed |
| mjbots mjuart | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 5 | 3 | 2 | 0 | failed |
| mjbots aux2 hall sample | https://github.com/mjbots/moteus | `5d9c6693123a` | 2 | | | | | left out: not routed |
| Antmicro Jetson Nano Baseboard | https://github.com/antmicro/jetson-nano-baseboard | `d8d0b2d71ab4` | 8 | 102 | 96 | 3 | 3 | failed |
| Bitaxe Gamma | https://github.com/bitaxeorg/bitaxeGamma | `f04c421e28d2` | 4 | 62 | 54 | 8 | 0 | failed |
| Opulo LumenPnP motherboard | https://github.com/opulo-inc/lumenpnp | `64cf68d5b798` | 4 | 124 | 111 | 10 | 3 | failed |
| Olimex ESP32-PoE rev M2 | https://github.com/OLIMEX/ESP32-POE | `a48aefca610e` | 4 | 28 | 26 | 2 | 0 | failed |
| Olimex ESP32-PoE-ISO rev O | https://github.com/OLIMEX/ESP32-POE-ISO | `c19307ecd8a9` | 4 | 30 | 27 | 3 | 0 | failed |
| Olimex ESP32-EVB rev L | https://github.com/OLIMEX/ESP32-EVB | `a3ec2f448109` | 2 | 37 | 34 | 2 | 1 | failed |
| Raspberry Pi RP2350A minimal (2024) | https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip | `zip sha256 a72b03e753b8...` | 2 | 35 | 35 | 0 | 0 | passed |
| Raspberry Pi RP2350B minimal (2024) | https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip | `zip sha256 a72b03e753b8...` | 2 | 41 | 41 | 0 | 0 | passed |
| Raspberry Pi RP2350A minimal R4-S1 | https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip | `zip sha256 c0b858d78f56...` |  | | | | | not loadable: file format 20260206 (KiCad 10): KiCad 9's pcbnew cannot read it |
| SparkFun IoT RedBoard ESP32-P4 PoE | https://github.com/sparkfun/SparkFun_IoT_RedBoard-ESP32-P4 | `16d98a8af84d` |  | | | | | not loadable: file format 20260206 (KiCad 10): KiCad 9's pcbnew cannot read it |
| Prusa MINI Buddy board 1.0.0 | https://github.com/prusa3d/Buddy-board-MINI-PCB | `0741ba414d7a` |  | | | | | left out: KiCad 5 or older file format (20171130): outside the brief (KiCad 6 and later) |
| Libre Solar MPPT 2420 HC | https://github.com/LibreSolar/mppt-2420-hc | `b1c11fee826d` |  | | | | | left out: KiCad 5 or older file format (20171130): outside the brief (KiCad 6 and later) |
