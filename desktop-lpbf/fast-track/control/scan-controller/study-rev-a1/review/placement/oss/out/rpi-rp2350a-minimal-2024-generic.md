# Placement check: Raspberry Pi RP2350A minimal (2024)

`RP2350A/RP2350_60QFN_minimal.kicad_pcb` from https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip at `zip sha256 a72b03e753b83c49e5cf5edb9e1a5f7b31b2b2ea10433833a3bb8ba9e3d546cf`

Rules: `generic-only.json`. 35 checks: 35 pass, 0 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): passed**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| PASS | should | `auto:crystal:Y1:1` | Y1.1 to U1.21: 8.8 mm apart, 10.5 mm of copper; load capacitor C3 at 3.3 mm | gap mm 10; copper mm 20; load cap mm 10 | 0.9 |  |
| PASS | should | `auto:decoupling:U1:+3V3:53` | U1 (RP2350_60QFN) pin 53 on +3V3: nearest capacitor C12 (100n) at 3.3 mm, 3.9 mm of copper | gap mm 5; copper mm 12 | 0.7 |  |
| PASS | should | `auto:decoupling:U1:+3V3:54` | U1 (RP2350_60QFN) pin 54 on +3V3: nearest capacitor C12 (100n) at 3.1 mm, 4.2 mm of copper | gap mm 5; copper mm 12 | 0.6 |  |
| PASS | should | `auto:decoupling:U1:+3V3:38` | U1 (RP2350_60QFN) pin 38 on +3V3: nearest capacitor C14 (100n) at 2.5 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+1V1:39` | U1 (RP2350_60QFN) pin 39 on +1V1: nearest capacitor C11 (100n) at 2.4 mm, 3.0 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+1V1:23` | U1 (RP2350_60QFN) pin 23 on +1V1: nearest capacitor C10 (4.7u) at 2.3 mm, 3.3 mm of copper | gap mm 5; copper mm 12 | 0.5 |  |
| PASS | should | `auto:decoupling:U1:+3V3:30` | U1 (RP2350_60QFN) pin 30 on +3V3: nearest capacitor C16 (100n) at 2.0 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U3:+3V3:8` | U3 (W25Q128JVS) pin 8 on +3V3: nearest capacitor C2 (100n) at 1.9 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:1` | U1 (RP2350_60QFN) pin 1 on +3V3: nearest capacitor C13 (100n) at 1.9 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:44` | U1 (RP2350_60QFN) pin 44 on +3V3: nearest capacitor C17 (100n) at 1.9 mm, 2.8 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+1V1:6` | U1 (RP2350_60QFN) pin 6 on +1V1: nearest capacitor C8 (100n) at 1.8 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:11` | U1 (RP2350_60QFN) pin 11 on +3V3: nearest capacitor C15 (100n) at 1.8 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:+3V3:45` | U1 (RP2350_60QFN) pin 45 on +3V3: nearest capacitor C17 (100n) at 1.8 mm, 2.6 mm of copper | gap mm 5; copper mm 12 | 0.4 |  |
| PASS | should | `auto:decoupling:U1:/VREG_AVDD:46` | U1 (RP2350_60QFN) pin 46 on /VREG_AVDD: nearest capacitor C9 (4.7u) at 1.8 mm, 2.5 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U2:VBUS:3` | U2 (NCP1117-3.3_SOT223) pin 3 on VBUS: nearest capacitor C1 (10u) at 1.5 mm, 3.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | should | `auto:decoupling:U1:+3V3:20` | U1 (RP2350_60QFN) pin 20 on +3V3: nearest capacitor C18 (100n) at 1.5 mm, 2.4 mm of copper | gap mm 5; copper mm 12 | 0.3 |  |
| PASS | must | `auto:serves:C19` | C19 (10u) on +3V3: nearest fitted user is J2.2 at 5.4 mm | gap mm 20 | 0.3 |  |
| PASS | must | `auto:serves:C12` | C12 (100n) on +3V3: nearest fitted user is U1.54 at 3.1 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C14` | C14 (100n) on +3V3: nearest fitted user is U1.38 at 2.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C10` | C10 (4.7u) on +1V1: nearest fitted user is U1.23 at 2.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C11` | C11 (100n) on +1V1: nearest fitted user is U1.39 at 2.4 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:inductor:L1:+1V1` | L1.1 (3.3u) on +1V1: nearest capacitor to ground is C7 (4.7u) at 0.5 mm, 1.7 mm of copper | gap mm 6; copper mm 15 | 0.1 |  |
| PASS | must | `auto:serves:C2` | C2 (100n) on +3V3: nearest fitted user is U3.8 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C16` | C16 (100n) on +3V3: nearest fitted user is U1.30 at 2.0 mm | gap mm 20 | 0.1 |  |
| PASS | should | `auto:decoupling:U1:+3V3:49` | U1 (RP2350_60QFN) pin 49 on +3V3: nearest capacitor C6 (4.7u) at 0.5 mm, 1.2 mm of copper | gap mm 5; copper mm 12 | 0.1 |  |
| PASS | must | `auto:serves:C15` | C15 (100n) on +3V3: nearest fitted user is U1.11 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C13` | C13 (100n) on +3V3: nearest fitted user is U1.1 at 1.9 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C17` | C17 (100n) on +3V3: nearest fitted user is U1.45 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C9` | C9 (4.7u) on /VREG_AVDD: nearest fitted user is U1.46 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C8` | C8 (100n) on +1V1: nearest fitted user is U1.6 at 1.8 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C1` | C1 (10u) on VBUS: nearest fitted user is U2.3 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C18` | C18 (100n) on +3V3: nearest fitted user is U1.20 at 1.5 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C5` | C5 (10u) on +3V3: nearest fitted user is U2.2 at 1.3 mm | gap mm 20 | 0.1 |  |
| PASS | must | `auto:serves:C7` | C7 (4.7u) on +1V1: nearest fitted user is L1.1 at 0.5 mm | gap mm 20 | 0.0 |  |
| PASS | must | `auto:serves:C6` | C6 (4.7u) on +3V3: nearest fitted user is U1.49 at 0.5 mm | gap mm 20 | 0.0 |  |
