# Round 6 circuit, cold list (written before opening any earlier review)

Pushed 2026-12-26 at 09:21 UTC. At this point I had read `round6/design.py`, `design/spec.md`, the makers' data
sheets, and notes on PR 556's firmware and host files. I had not yet read the wiring (PR 506), safety (PR 500),
bring-up (PR 649) or purchase (PR 294) files, so items 6 and 8 of the request are only started here. (Corrected at
09:24: the first push of this file said I had read all five PRs.) I had **not** opened
`ROUNDS.md`, `review/`, `round5/`, or round 6's `adversarial/`, `checks/`, `circuit-checks/`, `part-checks/` or
`README.md`. Two things I could not avoid seeing: the PR thread's earlier comments, and the comments inside
`design.py` (which name finding B1 and the reason the isolated RESET input was dropped).

The ratings here are my own three steps, because the `ROUNDS.md` definitions are in a file I have not opened yet:
**A** = I would not order without a change, **B** = settle it (on the bench, in firmware or in a document) before
a laser is connected, **C** = worth knowing. The comparison file maps them to must-fix, should-fix and later.

**Result so far: no A.** Six B, the rest C.

How I know is one of: *measured on the files* (my scripts in `checks/`), *calculated* (same), *data sheet*,
*suspected*.

## What I checked and what it showed

| Check | Result |
|---|---|
| `checks/netcheck.py`: `design.py` against the schematic netlist and the board's pads | 229 parts, 688 pins, 130 nets: no difference. Round 4 to round 6 is the nine listed changes and nothing else. Two planted errors (U27 pins 3 and 4 swapped, U10 on a wrong rail) were caught. |
| U20 and U27 pinouts against TI's pin tables | Match (UCC5304 DWV: 1 IN, 2-3 VCCI, 4 GND, 5-6 VSS, 7 OUT, 8 VDD; UCC27517 DBV: 1 VDD, 2 GND, 3 IN+, 4 IN-, 5 OUT). |
| `checks/gate_supply.py`: the gate at 1.09 million supply points, armed and not | No point where the gate could be high without a request (finding 1). |
| `checks/limits.py`: about 55 rows of rails, levels, power, timers, fuse energy | All inside limits except the fault cases in findings 9 to 11. |
| `checks/pins.py`: every IC pin against the makers' pin tables | All 85 inputs of fitted ICs driven or biased, supply pins on the right rails, no net crossing a barrier outside an isolator; notes in finding 20. |

## The laser gate

**1. With every part good, the gate cannot come on without a request at any supply voltage. (C, good news; calculated, data sheets)**
`gate_supply.py` treats +3V3, +12V_L and +5V_L as three independent numbers from 0 V to full, so a slow rise, a
stall, a fall and each supply lost alone are all single points of the sweep. A chip outside its guaranteed range is
given the worst output. Result: 0 of 1,091,496 points. The two margins that carry it:
- U20's input while the logic is below 1.65 V and so unknown: 1.32 V at most, against 1.6 V to turn on. U20 is
  also locked out below 2.35 V of +3V3, so this margin is a second line, not the only one.
- U27's pin 3 while U20 is locked out or unpowered: 0.68 V at most (TI's "below 2.1 V", through R31/R33), against
  1.0 V. Margin 0.32 V.

It rests on five data-sheet statements, and I could not test any of them: (a) TI's 2.1 V figure is a DC test at
200 mA and says nothing about a fast edge on +12V_L; (b) U27's 1.0 V and 2.4 V input levels are tabled at 12 V and
described as independent of VDD in the text; (c) U27's output is "held low" below its lockout with no level given
(R35 and the fact that an output cannot rise above its own rail cover the rest); (d) U20's input levels are tabled
for 3.0 V and up, and I use them down to its 2.35 V lockout; (e) 74LVC logic does what its table says from 1.65 V.

**2. Round 6 gives up one thing: with +5V_L missing or low and +12V_L still up, the arm line no longer blocks U27, and the 0-10 V clamp lets go. (B; calculated, data sheets)**
NARM is pulled up to +5V_L. U27 runs from +12V_L. If +5V_L is below about 2.4 V (U22 dead, shut down hot, or its
output shorted) NARM is low, which U27 reads as "armed"; between 3.6 and 4.5 V the arm optocoupler's output is not
specified at all. Q1's gate is the same node, so the clamp on the set point opens too. The gate itself still
follows GATE_FINAL through U20, which already contains ARM, so this is the loss of the second channel only, and
LASER_PG goes low so the firmware stops within its 1 ms poll. In round 4 the same condition forced the gate off
(U27's pin 3 came from a pull-up to +5V_L). Smallest fix I can see, for a later round: feed NARM's pull-up from
+12V_L through a divider (for example 15 k to +12V_L and 10 k to GND_L in place of R32), so NARM is high whenever
U27 is alive. For this order: a bench test (finding 22, test 6) and a line in the write-up.

**3. Three faults take away the paper margins without showing in normal use. (C; calculated)**
R31 shorted or R33 open (pin 3 of U27 then sees U20's output undivided: 2.1 V on paper, though nothing on the
board can push current into U20's output, so a meter would still read near 0 V); U21's output stuck low (U27
always sees "armed"); R12 shorted or R39 open (no effect while U20's own lockout works). GATE_IN, GATE_ISO_OUT,
GATE_L and NARM have no test points; the levels are measurable only on 0603 pads.

**4. R32 open puts U27's own pull-up on U21's output. (C; data sheets)** U27's pin 4 has about 200 k to +12V_L
inside. With R32 open, NARM rises toward +12V_L (up to 13.6 V, about 60 uA) against the 6N137S output's 7 V
absolute maximum. It reads "not armed", the safe way. New in round 6, because NARM now meets U27 directly.

**5. In a brownout a real gate can be cut short, never added. (C; calculated)** The gate is promised only with
+3V3 at 2.85 V or more and +12V_L at 7.9 V or more. Between U20's lockout (5.9 V at most) and 7.9 V of +12V_L,
pin 3 of U27 sits between its two thresholds.

**6. U52's trigger with B and CLR tied together is not a row of the data sheet's function table. (C; data sheet)**
Nexperia lists "B rising with CLR high" and "CLR rising with B high". Both rising in the same instant is neither.
If it did not trigger there would be no gate at all and a dwell fault at the first request, so it shows at once.
Also not stated: how long GATE_DRV must stay low before the next window is a full one (finding 14).

## Supplies, limits, startup and shutdown

**7. PS1 and PS2 are not Mornsun parts. (C; data sheets)** LCSC C512048 is an RLT B0505S-1WR3 and C7465188 an EVISUN
B0512S-1WR3. RLT rates PS1's barrier at 1000 VDC for a minute (the note in `design.py` says 1.5 kVDC), asks for a
10 % minimum load (20 mA), and says its output "has no protection against overload". With the head unplugged I estimate
about 20 to 27 mA on PS1 from the parts' supply currents, so it sits at the edge of its specified range; with the head
on, about 110 mA of 200 if the head terminates each pair in 120 ohm.
PS2 carries 17 to 48 mA of 84 (above its 8.4 mA minimum), giving +12V_L 11.0 to 13.6 V: inside every part's range.

**8. U22 (78L05, SOT-89) has no thermal margin at the worst corner in a warm box. (B; calculated, data sheet)**
178 mW typical, 307 mW with every current and +12V_L at maximum. UMW's sheet gives 400 mW for the SOT-89 and a 120 C
junction limit, which derates to about 300 mW at 50 C inside the box; it lists thermal overload protection without
a temperature. If it shuts down, +5V_L drops alone: that is finding 2's condition, plus an abort on LASER_PG. Measure U22's case temperature
with the box closed, armed, gate on. Round 6 is cooler here than round 4 (one optocoupler and 5 mA fewer).

**9. A shorted gate or set-point lead overheats its series resistor. (C; calculated)** GATE_OUT to GND_L with the
gate on: R34 (0603, 0.1 W) takes 0.7 to 1.8 W. AOUT to GND_L at a high set point: R29 takes 0.21 W. Both fail toward
"no gate" or "no power", and PS2 is overloaded for as long as it lasts.

**10. A shorted DB-25 cable overloads PS1. (C; data sheets)** Four SP3485 drivers can each ask for 250 mA of a
200 mA module that says it has no overload protection; U30 limits far above that.

**11. 24 V on J4 pin 4 (the 3.3 V heartbeat input) burns R44. (C; calculated)** 48 mA in the optocoupler's LED
(50 mA absolute maximum) and 1.1 W in a 0.25 W resistor. Pin 4 sits beside three 24 V pins.

**12. LASER_PG is not a power-good. (B, firmware and write-up; data sheet)** It is U23's laser-side input tied to
+5V_L, so it reads 1 from about 2 V of +5V_L upward and says nothing about +12V_L. A sagging +12V_L (7 to 11 V)
clips the 0-10 V output below the set point with LASER_PG still high. Nothing unsafe: less power, not more.

**13. Supply orders. (C; reasoned from the data sheets, not simulated)**

| Condition | Gate at J3 | 0-10 V at J3 | Scan-head lines | What the firmware sees |
|---|---|---|---|---|
| USB only (no 24 V) | off: U20 and U27 unpowered | 0 V | not driven: head side unpowered | LASER_PG 0, status all ones, ARM refused |
| 24 V only | follows the logic | follows the DAC | frames from boot | normal |
| PS2 dead or +12V_L lost | off | 0 V | frames | LASER_PG 0: abort |
| +5V_L lost alone (U22) | follows GATE_FINAL; second channel gone (finding 2) | near 0 V: the DAC and its reference are off | frames | LASER_PG 0: abort within 1 ms |
| PS1 dead or +3V3_H lost | follows the logic: **the board cannot see that the head gets no frames** | follows the DAC | none | status all ones: the firmware stops at its next 1 ms poll |
| +3V3 lost with +5V up (Pico regulator) | off: U20 locked out | holds its last code (the DAC is not reset; U23's outputs go low) while NARM goes high, so the clamp pulls it to 0 V | U31's outputs default high: static, no clock | nothing: the MCU is off |
| 24 V dip, USB plugged in | may drop below 7.9 V of +12V_L, is off below 4.7 V | clipped, then 0 V | stop when +3V3_H falls | LASER_PG 0, status all ones |
| +3V3 between 0.8 and 1.65 V (dip) | off (U20 locked out) | as above | unknown | the permit latch's state after the dip is not defined by its data sheet; the firmware reboots disarmed |

The row I would underline is PS1: the frame watchdog watches the Pico's SYNC pin, not the cable, so a dead head
supply or an unplugged J2 leaves ARM true. Only the firmware's status check stops the gate then.

## The timing chain

**14. The windows, at my corners, against what the firmware does. (B for the heartbeat; calculated, firmware read)**

| Timer | Shortest / nominal / longest | Fed every | Margin at the short corner |
|---|---|---|---|
| Frame watchdog U10 | 28.2 / 33.1 / 41.6 us | 10 us (SYNC rising edge) | 2.8 x |
| Heartbeat watchdog U12 | 3.6 / 5.0 / 6.7 ms | 2 ms nominal | 1.8 x nominal; **none if the firmware's tick is late** |
| Host heartbeat U51 | 179 / 249 / 334 ms | 20 ms (50 Hz beat) | 9 x |
| T_max, JP2 open | 71.9 / 100 / 134 ms | firmware limit 67.77 ms | 6 % |
| T_max, JP2 fitted | 309 / 430 / 577 ms | programs need 292.72 ms, firmware plans 300 ms | 3 to 6 % |

- Heartbeat: the firmware toggles WD_HB once per 1 ms tick, and its own notes say the tick waits up to 2 ms on a
  USB reply the host does not read and up to 1.3 ms in EXECUTE. Two late toggles put rising edges 4 to 5.3 ms
  apart, past a short-corner board's 3.6 ms. The result is a chopped gate and a HW fault, not a hazard, but it
  would look like a random abort. No measured worst-case gap exists in the firmware's files.
- T_max: my short corner is lower than the firmware's 75.3 ms because I let the X7R timing capacitor move over
  its full temperature band as well as its 10 % tolerance. The plan to measure each board and set the limit from
  it is right; measure it warm, and leave room for the capacitor's aging.
- T_max bounds one continuous gate only. Any gate-off, even one 0.5 us cell, starts a new window on the board as
  well as in the firmware's own count. The data sheet does not say whether the window after a very short gap is a
  full one (the 1 uF capacitor has to be discharged again first). A bench item: gate on 60 ms, off 0.5 us, on
  60 ms, and watch DWELL_WIN.
- There is no run-time gate timer in the firmware (it checks lists before they run), so U52 is the only thing that
  ends a stuck gate while frames and the heartbeat keep going.

**15. The permit latch can be set by a fault on the RESET cable. (C; reasoned)** J9 puts BTN_RC, a 3.3 V logic node,
on a cable to the station's button with no series resistor and no clamp. A short to ground anywhere on that cable is
a press. An 8 kV, 150 pF discharge into C64 (100 nF) is 12 V on a pin rated 6.5 V. The latch still needs every
permit true, and the firmware its own ARM.

## The scan-head link and the 0-10 V output

**16. The gate level against this laser is not known. (B; suspected, documents)** J3 gives 11 to 13.6 V through
100 ohm. `spec.md` takes "5-24 V" from IPG's 24-pin interface table. The laser in the plan is a 2015
YLR-400-SM-EOS whose panel has a BNC MODULATION INPUT, and no file in the repo gives that input's level,
threshold or impedance (the firmware's own README lists it as to be measured). If it is a 5 V logic input, 12 V
through 100 ohm pushes about 65 mA into its protection. If it is terminated in 50 ohm, R34 takes 0.64 W and PS2 is
overloaded. Measure the input before J3 is ever connected: its open-circuit voltage, its resistance, and its
current at 5 V and at 12 V through 1 k.

**17. The DB-25 carries no ground. (C; calculated)** J2's pins 11, 23 and 24 are open (SCANLAB says do not connect
on the head), so GND_H meets the head's 0 V only through the STATUS pair's bias resistors, the receivers' input
resistances and R23/C32 to the shell. For a 26LS32-class receiver I get a standing offset inside 0.4 V, well
inside the -7 to +12 V range. For this 2003 head it is a bench measurement: TP31 to the head's 0 V, DC and on a
scope, with the head powered.

**18. STATUS termination. (C; calculated)** R20 (120 ohm, 0603) takes 33 mW at 2.0 V and 80 to 114 mW from a
strong 5 V driver, against 100 mW. The idle bias is 254 to 268 mV against a 200 mV threshold: enough with the cable
unplugged, not promised if an unpowered head loads the pair.

**19. Levels, speed, cable. (C; data sheets)** SP3485 at 3.3 V gives 2 V or more into 100 ohm against a receiver's
0.2 V; 2 MHz is far inside its 10 Mbps. Data changes on CLK's rising edge and is sampled on the falling edge,
233 ns later: the isolator and driver skew (tens of ns) fit. Nothing found.

**20. Set point accuracy. (C; calculated)** Full scale 10.03 V nominal, 1.0 V of headroom at the lowest +12V_L.
R29 outside the loop costs 0.5 % into 10 k and 4.8 % into 1 k (the laser's input resistance is not in the repo).
The floor is up to about 75 mV. Settling is microseconds against the laser's 100 us.

## Pins

**21. Notes from the pin audit. (C; measured on the files, firmware read)** GP16 (ETH_MISO) floats with the
Ethernet module not fitted, and GP28 (IN4) is never configured by the firmware, so its reset pull-down stays on
IN4 against R54: the high level becomes about 2.75 V, still a valid high for U51. GP7, GP12 and GP14 sit directly
on push-pull outputs; the firmware keeps all three as inputs.

## Bring-up

**22. What a bench supply, a meter and a scope can and cannot prove. (B; reasoned, to be held against PR 649)**

| # | Protective function | Provable without a laser? |
|---|---|---|
| 1 | Frame and heartbeat watchdogs drop ARM | Yes, at TP15, but only with a source of frames and heartbeat edges that can be stopped one at a time: the firmware, or a second Pico. A meter and a scope alone cannot make them. |
| 2 | T_max ends a stuck gate and opens the latch | Only with a way to hold GATE_REQ high past T_max. The firmware refuses such a list, so it needs a test build or a wire on TP16. |
| 3 | Permit latch: sets only on RESET with all permits, clears on any drop | Yes: 24 V on IN1 and IN2, a 3.3 V square wave on IN4, SW2. |
| 4 | U20 holds the gate off below its +3V3 lockout | Only by driving the +3V3 rail from the bench supply with the Pico's regulator disabled (3V3_EN is the Pico's own pad 37; it has no test point or jumper). |
| 5 | U20 and U27 hold the gate off as +12V_L rises and falls | Yes: feed +5V (TP2) or +12V_L (TP40) from the bench supply and sweep it. |
| 6 | The arm line blocks U27 on its own | **Not from the connectors**: GATE_FINAL cannot be high with ARM low. It needs U21's LED shorted (R13's pad to GND) while a gate is requested. No test point on NARM or GATE_L. |
| 7 | The clamp holds the set point at 0 V unless armed | Only if the firmware will put out a non-zero code while disarmed; it sends 0 outside a list. Needs a test build. |
| 8 | The isolation barriers | Not with these tools. PS1 is rated 1000 VDC, so keep any test at or below that. |
| 9 | Fuse and surge parts | Presence only. |

## What I could not check

- Any fast edge: TI's lockout and pull-down figures are DC. I ran no transient simulation of the new gate parts
  (no vendor models here), so the sub-microsecond behavior on a supply edge rests on TI's text.
- The laser's inputs and the head's receivers: no public document for this laser's BNC input or the 2003 head's
  receiver circuit was found in the repo.
- Temperature beyond the calculations above. Nothing here was measured on hardware.

## Notes added later (the list above is as pushed at 09:21 UTC, apart from the 09:24 correction it names)

- **2026-12-26, 11:14 UTC, finding 8 and the supply figures.** I took 3.5 mA for U22's own current, where UMW's
  sheet gives 2 mA typical and 5.5 mA at most. With 2 mA, U22's typical dissipation is 160 mW, not 178 mW, and
  PS2's least load is 16 mA, not 17 mA. The worst corner (307 mW) and the finding do not change. UMW's 400 mW has
  no ambient temperature beside it; 25 °C is my assumption. `checks/limits.py` had 40 rows at this point, not "about 55".
- **The comparison** with the earlier reviews, and the other things in this list that turned out wrong or already
  known, are in [`README.md`](README.md), section 4.
