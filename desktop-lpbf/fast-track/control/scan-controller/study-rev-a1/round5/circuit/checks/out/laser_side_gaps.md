# Time in the optocouplers' unspecified supply bands, per power cycle (bound on B1)

Written by `checks/laser_side_gaps.py`. *Simulated* with a time-stepped model; PS2's start-up and output resistance are *estimates*, so read these as orders of magnitude.

Capacitors read from `design.py`: +12V_L 13.2 uF (C34, C35, C45, C46, C49, C50), +5V_L 11.5 uF (C36, C38, C39, C40, C42, C47, C48).

| Direction | Band of +5V_L, with U27 out of lockout | Shortest | Longest |
|---|---|---|---|
| power-up | below 2.7 V | 0.00 ms | 0.39 ms |
| power-up | below 2.7 V and IN+ reading high (the part that can gate) | 0.00 ms | 0.39 ms |
| power-up | 3.6 to 4.5 V | 0.13 ms | 0.35 ms |
| power-down | below 2.7 V | 0.00 ms | 0.28 ms |
| power-down | below 2.7 V and IN+ reading high (the part that can gate) | 0.00 ms | 0.28 ms |
| power-down | 3.6 to 4.5 V | 0.26 ms | 0.37 ms |

144 corners: soft start 1.75 / 3 / 4.75 ms, dropout 1.7 / 2.0 V, U27's lockout at its three data sheet values, loads at typical and maximum, IN+ thresholds 1.6 / 2.2 / 2.4 V rising and 1.0 / 1.2 V falling.

What it means: in a normal power cycle the open question lasts well under a millisecond per band on the way up and about a millisecond or less on the way down. A dark output that conducted there would make one gate pulse of that length, at 4 to 6.5 V on the way up (with the DAC at zero) and at up to +12V_L on the way down (with the last set point still on the output). A supply that stalls in a band is a different case; the earlier reviews' model covers it (up to 12.4 V for 4.8 ms with +5V_L lost alone).
