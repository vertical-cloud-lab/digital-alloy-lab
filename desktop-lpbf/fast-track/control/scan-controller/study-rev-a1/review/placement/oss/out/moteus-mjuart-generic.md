# Placement check: mjbots mjuart

`hw/mjuart/mjuart.kicad_pcb` from https://github.com/mjbots/moteus at `5d9c6693123a68a71894b2b1acdaa12868313307`

Rules: `generic-only.json`. 5 checks: 3 pass, 2 fail, 0 listed for information, 0 skipped (part not fitted, or needs routed copper), 0 rule errors.

**Gate (must, should): FAILED, 2 findings**

The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then the rest; each group is sorted by how far it is over its limit (measured / limit).

| Result | Level | Rule | Measured | Limit | x limit | Why |
|---|---|---|---|---|---|---|
| FAIL | should | `auto:decoupling:U1:+3V:20` | U1 (FT231XQ) pin 20 on +3V: nearest capacitor C6 (100nF) at 7.9 mm, 10.3 mm of copper | gap mm 5; copper mm 12 | 1.6 |  |
| FAIL | should | `auto:decoupling:U1:+5V:12` | U1 (FT231XQ) pin 12 on +5V: nearest capacitor C2 (100nF) at 6.3 mm, 13.3 mm of copper | gap mm 5; copper mm 12 | 1.3 |  |
| PASS | must | `auto:serves:C6` | C6 (100nF) on +3V: nearest fitted user is U1.11 at 3.8 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C3` | C3 (4.7uF) on +5V: nearest fitted user is FB1.2 at 3.6 mm | gap mm 20 | 0.2 |  |
| PASS | must | `auto:serves:C2` | C2 (100nF) on +5V: nearest fitted user is FB1.2 at 2.1 mm | gap mm 20 | 0.1 |  |
