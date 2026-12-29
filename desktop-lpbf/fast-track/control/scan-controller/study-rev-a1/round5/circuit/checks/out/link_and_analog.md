# The XY2-100 link and the 0-10 V output (item 5)

Written by `checks/link_and_analog.py`. *Calculated* from `design.py`, the data sheets and PR 556's PIO program; nothing is measured, and the head's and the laser's own inputs are not public.

33 rows, 1 outside.

## The XY2-100 link

| Quantity | Value | Against | Inside? | Basis | Note |
|---|---|---|---|---|---|
| Clock | 2.000 MHz, high 233 ns, low 267 ns | 2 MHz (SCANLAB, Novanta) | yes | calculated from PR 556's PIO |  |
| Data setup before CLK falls, at J2 | 161 ns worst (233 ns nominal) | >= 50 ns (Novanta's XY2-100 timing) | yes | calculated | skew budget 72.5 ns: isolator channels 2.5, two drivers 40, differential skew 10, slowest edge 20 |
| Data hold after CLK falls, at J2 | 194 ns worst (267 ns nominal) | >= 50 ns (Novanta) | yes | calculated |  |
| Driver differential level into the head's termination | >= 2.0 V into 100 ohm, >= 1.5 V into 54 ohm | receiver threshold +/- 0.2 V (RS-422; RAYLASE's manual gives the same for its head) | yes | data sheet | a margin of 7 or more whatever the head's termination is between 54 and 120 ohm; SCANLAB publishes neither |
| Driver edge against half a bit | 5 ns typical, 20 ns maximum = 8 % of 250 ns | <= 30 % | yes | data sheet, calculated |  |
| Toggle rate against the driver's rating | 4 Mbps equivalent (2 MHz clock) | 10 Mbps | yes | data sheet |  |
| Cable 2 m: one-way delay and the reflection's return | 10 ns, 20 ns | 10 m at most (SCANLAB hurrySCAN 10 manual); PR 506 draws 2, 3 or 5 m stock | yes | calculated (5 ns/m) | the far end is terminated by the head; the drivers are low impedance, so a reflection is absorbed at the source only partly, but it returns well inside the half bit |
| Cable 3 m: one-way delay and the reflection's return | 15 ns, 30 ns | 10 m at most (SCANLAB hurrySCAN 10 manual); PR 506 draws 2, 3 or 5 m stock | yes | calculated (5 ns/m) | the far end is terminated by the head; the drivers are low impedance, so a reflection is absorbed at the source only partly, but it returns well inside the half bit |
| Cable 5 m: one-way delay and the reflection's return | 25 ns, 50 ns | 10 m at most (SCANLAB hurrySCAN 10 manual); PR 506 draws 2, 3 or 5 m stock | yes | calculated (5 ns/m) | the far end is terminated by the head; the drivers are low impedance, so a reflection is absorbed at the source only partly, but it returns well inside the half bit |
| Cable 10 m: one-way delay and the reflection's return | 50 ns, 100 ns | 10 m at most (SCANLAB hurrySCAN 10 manual); PR 506 draws 2, 3 or 5 m stock | yes | calculated (5 ns/m) | the far end is terminated by the head; the drivers are low impedance, so a reflection is absorbed at the source only partly, but it returns well inside the half bit |
| SM712 capacitance on each pair | 75 pF per line: about 9 ns with a 120 ohm line | small against the 5 to 20 ns edge | yes | data sheet, calculated |  |
| STATUS fail-safe bias, head unplugged, +3V3_H lowest | 254 mV | > 200 mV (SP3485 threshold) | yes | calculated (1 % resistors move it by 2 %) |  |
| STATUS fail-safe bias, head unplugged, +3V3_H nominal | 268 mV | > 200 mV (SP3485 threshold) | yes | calculated (1 % resistors move it by 2 %) |  |
| Load on the head's STATUS driver | 110 ohm | >= 100 ohm (the RS-422 test load) | yes | calculated |  |
| STATUS sample point after CLK rises at the Pico | 87 ns (100 ns less the pad synchronizer's 13 ns) | - | yes | calculated from PR 556's PIO |  |
| Board's share of the STATUS round trip (U31, U33, U38, U32) | 70 / 81 / 192 ns (minimum from the older sheet / typical / maximum) | - | yes | data sheet |  |
| STATUS: distance from the sample point to the bit's edge, over head delay 0 to 100 ns, cable 2 to 5 m, board minimum to maximum | 3 ns at the least (head 0 ns, cable 2 m, board minimum); the largest is 255 ns | >= 30 ns wanted | **no** | calculated | the PIO reads the previous bit in every case, so the word is whole; the margin is thin only with a fast head, a short cable and fast parts. A sample in the cell's last cycle would have 90 ns or more on both sides in every case. Assumes the head changes STATUS on the clock's rising edge (Novanta's controller latches it on the falling edge); the head's delay and edge are not public: measure them once. |

## The DAC's serial interface

| Quantity | Value | Against | Inside? | Basis | Note |
|---|---|---|---|---|---|
| DAC8551 clock | 7.5 MHz, high and low 66.7 ns | <= 30 MHz, high and low >= 13 ns (VDD 3.6 to 5.5 V) | yes | calculated from PR 556's PIO, data sheet |  |
| DAC8551 data setup and hold around SCLK's falling edge, after U23 | 59.7 ns each | >= 5 ns and >= 4.5 ns | yes | calculated |  |
| U23's output high against the DAC's input threshold | >= VDD - 0.4 V | >= 0.7 x VDD (3.5 V at 5 V) | yes | data sheet | both run from +5V_L, so the ratio holds as the rail moves |
| Update point in each frame | 3.30 us after the frame's first cell | - | yes | calculated from PR 556's PIO | one write every 10 us frame; the laser's analog input takes 100 us |

## The 0-10 V output

| Quantity | Value | Against | Inside? | Basis | Note |
|---|---|---|---|---|---|
| Full scale at OPA_OUT, nominal | 10.0248 V (gain 4.010) | 10 V = 100 % (IPG guide) | yes | calculated |  |
| Full scale at J3 into 10 kohm | 9.970 V (-0.30 % of 10 V) | within 1 % at 10 kohm; the other two loads are for information | yes | calculated | IPG's guide value is 1 mA at 10 V, which is 10 kohm; the 2015 unit's own input is unknown, and one calibration point at bring-up absorbs a lower one |
| Full scale at J3 into 5 kohm | 9.921 V (-0.79 % of 10 V) | within 1 % at 10 kohm; the other two loads are for information | yes | calculated | IPG's guide value is 1 mA at 10 V, which is 10 kohm; the 2015 unit's own input is unknown, and one calibration point at bring-up absorbs a lower one |
| Full scale at J3 into 2 kohm | 9.776 V (-2.24 % of 10 V) | within 1 % at 10 kohm; the other two loads are for information | yes | calculated | IPG's guide value is 1 mA at 10 V, which is 10 kohm; the 2015 unit's own input is unknown, and one calibration point at bring-up absorbs a lower one |
| Full-scale error, parts at their data sheet limits | +/- 1.04 % summed, +/- 0.59 % root-sum-square | <= 2 % (no requirement is written; 1 % of 400 W is 4 W) | yes | calculated | reference 0.2 % and 0.18 % drift over 35 K, DAC 0.5 %, gain resistors 0.15 %, amplifier 0.010 %. One calibration point at bring-up removes all but the drift. |
| Lowest output with the DAC at code 0 | up to 48 mV from the DAC's zero error, plus 5 to 25 mV of amplifier swing | < 1 V (10 % on IPG's scale; what the laser does below 1 V is unknown) | yes | data sheet, calculated |  |
| Disarmed, DAC at full scale: residue at OPA_OUT, Q1 on at 2.0 ohm (typical) | 20 mV | < 1 V | yes | calculated (2N7002 on resistance at 4.5 to 5 V of gate drive: data sheet; hot value x 1.8) |  |
| Disarmed, DAC at full scale: residue at OPA_OUT, Q1 on at 13.5 ohm (maximum, hot) | 134 mV | < 1 V | yes | calculated (2N7002 on resistance at 4.5 to 5 V of gate drive: data sheet; hot value x 1.8) |  |
| Amplifier headroom at full scale, +12V_L at its lowest | 0.99 V | >= 0.33 V | yes | calculated (+12V_L from limits_and_timing.py) |  |
| Highest output with R28 open or the amplifier's loop broken | up to 13.4 V | D10 starts at 13.3 V; the laser's absolute maximum is not public | yes | calculated | there is no ceiling below full scale in hardware: the firmware's power_max is the only one |
| Step response, 0 to full scale | 10 to 90 % in about 2.6 us after the DAC's own 1.4 us slew; within 1 % after about 6 us | the laser's analog input: 100 us typical (IPG guide) | yes | calculated | input filter 1.00 us, feedback 0.66 us; the DAC's settling to 0.003 % is 8 to 10 us |
| R29 with 5 m of cable and D10 | 100 ns | - | yes | estimate | R29 is outside the feedback loop, so the cable cannot make the amplifier ring; TI's table asks for 24 to 100 ohm in series with 1 nF |

## STATUS sampling cases

| Head delay | Cable | Board | New bit arrives | Margin now | Margin if sampled in the last cycle |
|---|---|---|---|---|---|
| 0 ns | 2 m | minimum | 90 ns | 3 ns | 90 ns |
| 0 ns | 2 m | typical | 101 ns | 14 ns | 101 ns |
| 0 ns | 2 m | maximum | 212 ns | 125 ns | 212 ns |
| 0 ns | 5 m | minimum | 120 ns | 33 ns | 120 ns |
| 0 ns | 5 m | typical | 131 ns | 44 ns | 131 ns |
| 0 ns | 5 m | maximum | 242 ns | 155 ns | 242 ns |
| 20 ns | 2 m | minimum | 110 ns | 23 ns | 110 ns |
| 20 ns | 2 m | typical | 121 ns | 34 ns | 121 ns |
| 20 ns | 2 m | maximum | 232 ns | 145 ns | 232 ns |
| 20 ns | 5 m | minimum | 140 ns | 53 ns | 140 ns |
| 20 ns | 5 m | typical | 151 ns | 64 ns | 151 ns |
| 20 ns | 5 m | maximum | 262 ns | 175 ns | 238 ns |
| 50 ns | 2 m | minimum | 140 ns | 53 ns | 140 ns |
| 50 ns | 2 m | typical | 151 ns | 64 ns | 151 ns |
| 50 ns | 2 m | maximum | 262 ns | 175 ns | 238 ns |
| 50 ns | 5 m | minimum | 170 ns | 83 ns | 170 ns |
| 50 ns | 5 m | typical | 181 ns | 94 ns | 181 ns |
| 50 ns | 5 m | maximum | 292 ns | 205 ns | 208 ns |
| 100 ns | 2 m | minimum | 190 ns | 103 ns | 190 ns |
| 100 ns | 2 m | typical | 201 ns | 114 ns | 201 ns |
| 100 ns | 2 m | maximum | 312 ns | 225 ns | 188 ns |
| 100 ns | 5 m | minimum | 220 ns | 133 ns | 220 ns |
| 100 ns | 5 m | typical | 231 ns | 144 ns | 231 ns |
| 100 ns | 5 m | maximum | 342 ns | 255 ns | 158 ns |
