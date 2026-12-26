# PR 556's firmware pins against the round 4 netlist

Firmware at `25dec3e0`; *measured on the files*.

| Firmware name | GPIO | Net on the board | Expected | Firmware uses it as | |
|---|---|---|---|---|---|
| `PIN_PERMIT` | GP0 | `PERMIT_RB` | `PERMIT_RB` | in | match |
| `PIN_SERVICE` | GP1 | `SERVICE` | `SERVICE` | in | match |
| `PIN_CLK` | GP2 | `XY_CLK` | `XY_CLK` | out | match |
| `PIN_SYNC` | GP3 | `XY_SYNC` | `XY_SYNC` | out | match |
| `PIN_STATUS` | GP7 | `XY_STATUS` | `XY_STATUS` | in | match |
| `PIN_GATE` | GP8 | `GATE_REQ` | `GATE_REQ` | out | match |
| `PIN_HB` | GP9 | `WD_HB` | `WD_HB` | out | match |
| `PIN_DAC_SCK` | GP10 | `DAC_SCLK` | `DAC_SCLK` | out | match |
| `PIN_DAC_DIN` | GP11 | `DAC_MOSI` | `DAC_MOSI` | out | match |
| `PIN_LASER_PG` | GP12 | `LASER_PG` | `LASER_PG` | in | match |
| `PIN_DAC_SYNC` | GP13 | `DAC_CS` | `DAC_CS` | out | match |
| `PIN_ARM` | GP14 | `ARM` | `ARM` | in | match |
| `PIN_AUX1` | GP15 | `AUX1_RAW` | `AUX1_RAW` | out | match |
| `PIN_HOST_OK` | GP20 | `HOST_RB` | `HOST_RB` | in | match |
| `PIN_IN1` | GP22 | `IN1` | `IN1` | in | match |
| `PIN_IN2` | GP26 | `IN2` | `IN2` | in | match |
| `PIN_IN3` | GP27 | `IN3` | `IN3` | in | match |

**The XY2-100 program's `out` group** (6 pins from `PIN_SYNC`): GP3 `XY_SYNC`, GP4 `XY_X`, GP5 `XY_Y`, GP6 `XY_Z`, GP7 `XY_STATUS`, GP8 `GATE_REQ`. It sets the first 4 and GP8 as outputs; GP7 `XY_STATUS` stays an input, so the bit written to it has no effect.

**The DAC program's `set` group** (3 pins from `PIN_DAC_SYNC`): GP13 `DAC_CS`, GP14 `ARM`, GP15 `AUX1_RAW`. The pins it takes over are `sclk_pin, din_pin, nsync_pin, marker_pin`, so GP14 `ARM`, which lies inside the group, is not driven.

**Board nets on Pico pins the firmware never names:** GP16 ETH_MISO, GP17 ETH_CS, GP18 ETH_SCK, GP19 ETH_MOSI, GP21 ETH_RST, GP28 IN4.

## Result

PASS
