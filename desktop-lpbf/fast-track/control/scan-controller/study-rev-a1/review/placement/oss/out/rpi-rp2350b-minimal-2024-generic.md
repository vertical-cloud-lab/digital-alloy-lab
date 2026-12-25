# Placement check: Raspberry Pi RP2350B minimal (2024)

`RP2350B/RP2350_80QFN_minimal.kicad_pcb` from https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip at `zip sha256 a72b03e753b83c49e5cf5edb9e1a5f7b31b2b2ea10433833a3bb8ba9e3d546cf`

Rules: `generic-only.json`. 41 checks: 41 pass, 0 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U1.30: 9.0 mm apart, 11.0 mm of copper; load capacitor C3 at 3.5 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.9 |  |
| PASS | should | `auto:decoupling:U1:+3V3:76` | U1 (RP2350_80QFN) pin 76 on +3V3: nearest capacitor C14 (100n) at 3.8 mm, 4.9 mm of copper | gap mm 5; copper mm 12 | 0.8 |  |
| PASS | should | `auto:decoupling:U1:+3V3:68` | U1 (RP2350_80QFN) pin 68 on +3V3: nearest capacitor C12 (100n) at 3.2 mm, 4.3 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U1:+3V3:69` | U1 (RP2350_80QFN) pin 69 on +3V3: nearest capacitor C12 (100n) at 3.1 mm, 4.1 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U4:+3V3:8` | U4 (DNF) pin 8 on +3V3: nearest capacitor C22 (DNF) at 2.6 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+3V3:29` | U1 (RP2350_80QFN) pin 29 on +3V3: nearest capacitor C13 (100n) at 2.3 mm, 3.2 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+1V1:32` | U1 (RP2350_80QFN) pin 32 on +1V1: nearest capacitor C10 (4.7u) at 2.3 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+3V3:5` | U1 (RP2350_80QFN) pin 5 on +3V3: nearest capacitor C15 (100n) at 2.0 mm, 2.9 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+1V1:10` | U1 (RP2350_80QFN) pin 10 on +1V1: nearest capacitor C8 (100n) at 2.0 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:15` | U1 (RP2350_80QFN) pin 15 on +3V3: nearest capacitor C17 (100n) at 2.0 mm, 2.8 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:50` | U1 (RP2350_80QFN) pin 50 on +3V3: nearest capacitor C16 (100n) at 2.0 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+1V1:51` | U1 (RP2350_80QFN) pin 51 on +1V1: nearest capacitor C11 (100n) at 2.0 mm, 2.3 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U3:+3V3:8` | U3 (W25Q128JVS) pin 8 on +3V3: nearest capacitor C2 (100n) at 1.9 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:/VREG_AVDD:61` | U1 (RP2350_80QFN) pin 61 on /VREG_AVDD: nearest capacitor C9 (4.7u) at 1.8 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:24` | U1 (RP2350_80QFN) pin 24 on +3V3: nearest capacitor C21 (100n) at 1.7 mm, 2.7 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U1:+3V3:59` | U1 (RP2350_80QFN) pin 59 on +3V3: nearest capacitor C20 (100n) at 1.6 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U1:+3V3:41` | U1 (RP2350_80QFN) pin 41 on +3V3: nearest capacitor C18 (100n) at 1.5 mm, 1.9 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U1:+3V3:60` | U1 (RP2350_80QFN) pin 60 on +3V3: nearest capacitor C20 (100n) at 1.5 mm, 2.2 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C19` | C19 (10u) on +3V3: nearest fitted user is J2.2 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | should | `auto:decoupling:U2:VBUS:3` | U2 (NCP1117-3.3_SOT223) pin 3 on VBUS: nearest capacitor C1 (10u) at 1.3 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C14` | C14 (100n) on +3V3: nearest fitted user is U1.76 at 3.8 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C12` | C12 (100n) on +3V3: nearest fitted user is U1.76 at 2.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C22` | C22 (DNF) on +3V3: nearest fitted user is U4.8 at 2.6 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (4.7u) on +1V1: nearest fitted user is U1.32 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C13` | C13 (100n) on +3V3: nearest fitted user is U1.29 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:inductor:L1:+1V1` | L1.1 (3.3u) on +1V1: nearest capacitor to ground is C7 (4.7u) at 0.5 mm, 1.7 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (100n) on +3V3: nearest fitted user is U1.15 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C16` | C16 (100n) on +3V3: nearest fitted user is U1.50 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (100n) on +3V3: nearest fitted user is U1.5 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C8` | C8 (100n) on +1V1: nearest fitted user is U1.10 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C11` | C11 (100n) on +1V1: nearest fitted user is U1.51 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:+3V3:64` | U1 (RP2350_80QFN) pin 64 on +3V3: nearest capacitor C6 (4.7u) at 0.5 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C5` | C5 (10u) on +3V3: nearest fitted user is U2.2 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (100n) on +3V3: nearest fitted user is U3.8 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C9` | C9 (4.7u) on /VREG_AVDD: nearest fitted user is U1.61 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C21` | C21 (100n) on +3V3: nearest fitted user is U1.24 at 1.7 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (100n) on +3V3: nearest fitted user is U1.41 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (10u) on VBUS: nearest fitted user is U2.3 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C20` | C20 (100n) on +3V3: nearest fitted user is U1.60 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C7` | C7 (4.7u) on +1V1: nearest fitted user is L1.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (4.7u) on +3V3: nearest fitted user is U1.64 at 0.5 mm | gap mm 20 | 0.0 |  |
