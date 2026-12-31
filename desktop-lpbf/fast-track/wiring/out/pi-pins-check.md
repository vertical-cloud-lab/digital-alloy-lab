# The Pi's pins: wire list, io-list and `pinode.py` compared

Written by [`../check_pi_pins.py`](../check_pi_pins.py) from [`wire-list.csv`](wire-list.csv), [`../../control/io-list.csv`](../../control/io-list.csv) and [`../../control/ftctl/hw/pinode.py`](../../control/ftctl/hw/pinode.py).

**Result: all three agree.**

| Signal | Kind | GPIO in `pinode.py` | Header pin in the wire list | Wire | Pull-up | Wire list against `pinode.py` |
|---|---|---:|---|---|---|---|
| ARGON | out | 17 | X5:11 | 501-1 |  | same |
| ARGON_LOW | out | 27 | X5:13 | 502-1 |  | same |
| VENT | out | 22 | X5:15 | 503-1 |  | same |
| TRACE_SAMPLE | out | 23 | X5:16 | 504-1 |  | same |
| VIBRATOR | out | 24 | X5:18 | 505-1 |  | same |
| HEAT_EN | out | 25 | X5:22 | 506-1 |  | same |
| LEDS | out | 4 | X5:7 | 507-1 |  | same |
| BEACON | out | 18 | X5:12 | 508-1 |  | same |
| SAFETY_OK | in | 14 | X5:8 | 621-1 | 10 kOhm on X5 | same |
| LASER_PS_ACTIVE | in | 15 | X5:10 | 622-1 | 10 kOhm on X5 | same |
| LASER_EMISSION | in | 5 | X5:29 | 623-1 | 10 kOhm on X5 | same |
| LASER_READY | in | 19 | X5:35 | 624-1 | 10 kOhm on X5 | same |
| LIMIT_OK | in | 6 | X5:31 | 625-1 | 10 kOhm on X5 | same |
| ROOM_O2_OK | in | 21 | X5:40 | 626-1 | 10 kOhm on X5 | same |
| WATER_OK | in | 2 | X5:3 | 627-1 | the Pi's 1.8 kOhm | same |
| LID_CLOSED | in | 3 | X5:5 | 628-1 | the Pi's 1.8 kOhm | same |
| K1_ON | in | 7 | X5:26 | 629-1 | 10 kOhm on X5 | same |

io-list rows P-03 (outputs) and P-04 (inputs) list the same names on the same GPIOs in the same order, and P-06 names the LEDs' GPIO.

Pins the HATs own (no wire on any): GPIO 0, 1, 8, 9, 10, 11, 12, 13, 16, 20, 26. X5:36 and X5:38 (GPIO 16 and 20, the MCC 128's reset and interrupt) are empty.

| HAT | Channel | `pinode.py` | io-list row | Wire | Note |
|---|---:|---|---|---|---|
| MCC 128 | 0 | o2_ppm | G-05 | 701-1 |  |
| MCC 128 | 1 | o2_pct | G-06 | 702-1 |  |
| MCC 128 | 2 | room_o2_pct | G-07 | 703-1 |  |
| MCC 128 | 3 | LOOP_FLOW_OK | G-11 | - | an option (issue 426): not wired in this list |
| MCC 128 | 4 | BOX_P_OK | G-12 | - | an option (issue 426): not wired in this list |
| MCC 128 | 5 | h2o_fp_C | G-13 | - | an option (issue 426): not wired in this list |
| MCC 128 | 6 | spare | - | 610-1 | the optional lit sign: pinode.py reads it only once "SIGN_LIT": 6 is added to DI_CHANNELS |
| MCC 128 | 7 | spare | - | - |  |
| MCC 134 | 0 | window | P-02 | TC0-1, TC0-2 |  |
| MCC 134 | 1 | beam_tube | P-02 | TC1-1, TC1-2 |  |
| MCC 134 | 2 | box_air | P-02 | TC2-1, TC2-2 |  |
| MCC 134 | 3 | stage | P-02 | TC3-1, TC3-2 |  |
