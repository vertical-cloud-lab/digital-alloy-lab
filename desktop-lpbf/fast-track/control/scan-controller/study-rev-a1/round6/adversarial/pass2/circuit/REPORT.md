# Round 6, adversarial pass 2: the circuit and the bench gate

Fresh reviewer, Dec 26, branch `study/scan-controller-rev-a1` at `e56c5468`.

(The reviewer could not write this file itself: the harness does not let a helper write report files. The parent session saved the report text from its final message, unchanged apart from this note. Line numbers refer to `ROUNDS.md` at `e56c5468`; C2-L5 and C2-L6 had already been fixed in `c6e258ac`, from pass 2's board review, before this report arrived.)

**Read:**
- the round 6 section of `ROUNDS.md`, `part-checks/REPORT.md`, `circuit-checks/README.md` and its `out/` files, `design.py`, `checks/TABLE.md`, and pass 1's circuit report;
- PR 649's `CHECKLIST.md`, `README.md`, `bringup.py` and `pico/main.py`;
- PR 556's `xy2-100/firmware/core/xy2_core.c` and `pico/main.c`;
- TI SLUSDV5B (UCC5304), TI SLUSAY4D (UCC27517) and the Pico 2 data sheet.

Line numbers are `ROUNDS.md` at `e56c5468` unless a file is named. I reran no ngspice deck, and nothing was measured on a board.

**Verdict: no must-fix and no should-fix.** No supply state the data sheets allow turns the gate on without a request. I found no single solder fault that passes every bench step and still matters with a laser connected. There are ten later items:
- most are bench text asking for states the named firmware can't hold;
- three are number slips;
- one is a double fault the fault list lacks, which the GATE_L rule catches.

## Findings

| Id | Rating (confidence) | Finding | Evidence | Suggested fix |
|---|---|---|---|---|
| C2-L1 | later (high) | **Steps 2 to 8 treat the two firmwares as interchangeable, but each can hold only some of the states the steps name.** The kit's `main.py` starts nothing until HELLO, and stops everything 0.5 s after the laptop's last line. So with USB unplugged (3b) it never arms. After each of 3a's 20 replugs it stays unarmed until `bringup.py` is restarted (a lost link ends it). Step 2's "plain 5 V USB supply" can't arm it at all. PR 556 runs frames and heartbeat whenever the chip runs, so the board's ARM comes up with no host. It holds GATE_REQ (GP8) low at the pad unless armed, and I found no command that stops the frames. So it can't do the "frames stopped" runs of steps 2 and 3b, 7b's timed stops, or step 8. 3b's "the firmware arms only where the RP2350 runs" is true only of PR 556. Line 300's "Bench step 3b records it" claims too much: neither firmware raises GATE_REQ in 3b. No bad board passes, because the GATE_L rule checks U20 in every run. The cost is bench time, and runs that test less than they say. | lines 261, 273, 275, 276, 300; `main.py` 12, 16, 314; `bringup.py` 41-61, 336, 344-347; PR 556 `pico/main.c` 5-7, 68, 246; `xy2_core.c` 930-1098 | Name the firmware for each step, and say how to hold each state. Use the kit for step 2, both lockout runs, 7b and 8: start `bringup.py`, skip its step 1, and leave the 24 V off when it says to switch it on. Waiting at its step 2 holds the board unarmed with a session; waiting at its step 3 holds it armed. Use PR 556 for 3a's replugs and 3b's armed stops. Drop the plain USB supply option. Line 300 could read: "3a and 3b pass through the brownout; neither firmware requests during it." |
| C2-L2 | later (high) | **Step 4's "PR 556's firmware then reports `XY2_F_HW`" (and lines 185 and 231) holds only while that firmware is armed or running a list.** Otherwise `xy2_poll()` returns before checking. Arming needs the safety input, the permit, a good head on J2, valid limits, `hw_arm` and LASER_PG, and step 4 sets up none of these. A technician reading "Expected" as a check would chase a fault that isn't there. The safety argument still stands: ARM is refused while LASER_PG is low (`NAK_HW`). | `xy2_core.c` 856, 1066-1072; lines 185, 231, 278 | Step 4: measure LASER_PG at U23's pin 6 for both firmwares. Lines 185 and 231: "refuses ARM, and aborts if armed, while LASER_PG is low". |
| C2-L3 | later (medium) | **Three pass-rule limits sit right on data sheet limits, with nothing left for the scope's error.** Step 2's lockout run fails GATE_L above 0.8 V "whenever `+12V_L` is below 4.7 V", which is U20's minimum VVDD_OFF: margin 0 V. 3b's 2.35 V is U20's minimum VVCCI_OFF: margin 0 V. The NARM rule's edges (2.8, 3.5, 4.6 V) are 0.1 V inside Lite-On's (2.7, 3.6, 4.5 V). A bench scope's DC error of about ±3 % of full scale is ±0.48 V at 2 V/div, ±0.12 V at 0.5 V/div and ±0.24 V at 1 V/div (calculated). Read off a ramp, a good U20 near its lowest threshold, or a good U21 just outside its range, can fail. | lines 267, 273, 276; `calc_out.txt` | Judge the lockout runs with a meter at the 4.5 V and 2.2 V stops. On the ramps, record where GATE_L drops, and fail only below those stops. Read `+5V_L` with a meter at the NARM rule's stops. |
| C2-L4 | later (medium) | **Step 4's preset loads may never reach the 3.6 to 4.5 V band of `+5V_L` that its 4.0 V hold is for** (Lite-On specifies nothing there). 30 Ω and 18 Ω give about 4.0 and 2.5 V only if U22 limits at about 150 to 160 mA, with about 20 mA of board load (estimate). At a 100 mA limit they give 2.4 and 1.4 V. At 200 mA they give 5.0 V (U22 still regulating) and 3.2 V (calculated). Round 4 called the presets starting points; round 6 dropped that. | line 278 (round 4: line 120); `calc_out.txt` lines 6-9 | Record TP41 at each hold. If the first hold isn't 3.6 to 4.5 V, change the load and repeat. |
| C2-L5 | later (high) | **7b says "`GATE_IN` then reads 2.5 V or more … (calculated down to 3.135 V of `+3V3`)". At 3.135 V it is 2.47 to 2.50 V** (2.60 to 2.63 V at 3.3 V; calculated with 1 % parts and U20's 200 kΩ from 0.7 times its value to open). That is still above U20's 2.0 V maximum, so the test holds; only the number is wrong. Step 2 repeats it. Pass 1's C-L4 proposed this wording although its own figure was 2.48 V. | lines 273, 283; `calc_out.txt` lines 4-5 | "about 2.6 V at 3.3 V, and 2.47 V or more down to 3.135 V" |
| C2-L6 | later (high) | **In "Latent 88 to 100", the "Seven" are eight fault-list rows:** R33 open at either pad, R32 open at either pad, R31 bridged, R12 bridged, and C47 and C48 shorted. With seven, the text's own sum is 99. Diffing the round 4 and round 6 fault lists gives 17 new latent rows and 5 gone, which does make 100. | line 225; `faults_compare_round4.csv`, `faults_compare_round6.csv` | "Eight where …" |
| C2-L7 | later (medium) | **U20's pins 5 and 6 both open is a dangerous double fault that only the GATE_L rule finds.** The fault list treats the two VSS pins as joined inside the package, so a single open does nothing. With both open, the output die's supply current (1.0 mA typical, 1.8 mA max, data sheet) can return only through OUT, R31 and R33. VSS then rises until the die nears its own lockout, and GATE_L sits at about 1.4 to 2.1 V (estimate). That is inside U27's 1.0 to 2.4 V undefined band, so an armed board could gate with no request. Step 0's new meter line passes it: GATE_L to TP45 reads about 4.6 kΩ (calculated), inside 3.1 to 4.7 kΩ. Step 1's "GATE_L under 0.8 V" fails it. Both pads share one F.Cu track and a thermal-relief pour, so it takes two bad joints. | `u20_vss.py`; `calc_out.txt` lines 15-17; SLUSDV5B Electrical Characteristics (IVDD) | Add it to the fault list as a reasoned row. Note that GATE_L, not GATE_OUT, is what finds it, so keep the 0.8 V limit. |
| C2-L8 | later (medium) | **3b turns a bench supply by hand on the Pico's 3V3 rail, and IOVDD's absolute maximum is 3.63 V, 0.33 V above the top of the ramp.** Overshooting with the knob can damage the RP2350. | line 276; round 5 `circuit/datasheets/LIMITS-logic-gate.md` 659 | Set the supply's voltage limit or OVP to about 3.45 V before ramping. |
| C2-L9 | later (medium) | **No step runs the bring-up list's C1 to C4.** Step 8 runs "steps 5 to 11", and 7a cites C3, which no step schedules. This has two effects. First, step 5 becomes the board's first power-up on 24 V, and it names no current limit. C1 is the kit's careful first power-up: Pico in BOOTSEL, 0.3 A limit, "D5 lit or 0.3 A: switch off at once". Second, C2 closes S1 to S3 and starts the host beat, and C4's RESET latches PERMIT. Started at C5 with the switches still open, a good board shows no pulses. `bringup.py`'s step 5 only says "press RESET if D62 is dark", and the list's failure rule then sets the board aside. The faults C1 to C4 look for are also found by steps 2, 7a and 8, so no bad board passes. | lines 279, 282, 284; `CHECKLIST.md` 3-4, 42-55; `bringup.py` 339, 365 | Run C1 to C4 before step 5, with C1's 0.3 A limit. Or make step 8 "section C in full". |
| C2-L10 | later (low) | **No step checks the GND to `GND_L` barrier.** The shared scope ground the gate allows, and C's setup uses, would hide a short across it. `design.py` has no part between GND and `GND_L` (R37 ties GND to CHASSIS_E, R23 ties GND_H to CHASSIS), so a meter should read open. A short there doesn't turn the gate on. | line 260; `CHECKLIST.md` 48; `design.py` 149, 282 | In step 0, before any shared ground: TP3 to TP45 open (meter, over 10 MΩ). |

## Checked and found sound

- **The circuit claim holds.**
  - U20 holds its output low below either lockout and with either side unpowered (SLUSDV5B Tables 1 and 2), and pulls its own input low. U27 holds its output low while locked out.
  - GATE_L is 0.309 to 0.324 of U20's output, and GATE_IN is 0.806 to 0.823 of GATE_FINAL (calculated).
  - The bench windows keep the margins (calculated):
    - GATE_L window, 0.27 to 0.36: 2.97 V at 11.0 V is above U27's 2.4 V, and 0.756 V from U20's 2.1 V worst case is under U27's 1.0 V.
    - GATE_IN window, 0.74 to 0.88: at least 2.29 V for a request at 3.135 V is above U20's 2.0 V, and 1.45 V from a 1.65 V rail is under U20's 1.6 V.
- **"Later" for losing the forced-off state with `+5V_L` missing is right.** In addition, the DAC is then unpowered, so AOUT sits near 0 V (estimate).
- **Numbers match the files.**
  - Supply study: 0 of 10,218 runs with no request, 22,188 runs in all. Group U: 280 of 648 runs, 1.15 µs, at least 0.75 V/µs needed for the threshold cases.
  - Round 4 under round 6's assumptions: 723 of 1,642 runs, 1.66 s, 12.18 V.
  - Fault classes: 435 in round 6 (52/28/30/100/82/143), 423 in rev A, 426 in round 4.
  - Delays: 119.4/120.6 ns typical, 144.9/146.2 ns at the slowest corner; arm path 195 to 241 ns (simulated).
  - The `TABLE.md` rows I checked all match, including placement's 47 later items.
- **Pass 1's fixes are in.**
  - C-S1 is valid: the DC averages of one pulse train give the divider's ratio.
  - C-S2's README row is right.
  - C-L2, C-L3, C-L5, C-L6, C-L7 and C-L9 are in.
  - The special-run rules (7b and the lockout runs in steps 2 and 3b) don't conflict with the general rules.
- **Probe points exist where the steps say** (measured on the board file). Every pad named sits on its stated net, and U23 pin 6 is LASER_PG. Only TP40 has another net within 0.5 mm on F.Cu: the NARM via, 0.15 mm away, which step 1 already handles.
- **Faults against the bench:**
  - Every listed gate-path latent fault is caught by 7b's ratio, step 8's ratio or the NARM rule.
  - U20 pins 1-2 bridged is caught by 7a.
  - U27 pins 3-4 bridged is fail-safe (reasoning).
  - U27's GND pin open lifts GATE_OUT, so the GATE_OUT rule catches it (reasoning).
  - Q1 pins 1-3 bridged is caught by both the AOUT and NARM rules.
  - A 470 Ω left on the board is caught by 7a or by 7b's final check.
- **No damage found in steps 1 to 4.** The feeds stay within ratings. In step 4's direct short, the REF3025 is also fed from `+5V_L`, so only C41's 2.5 µC (calculated) can lift VREF_2V5 above the DAC's collapsed supply, briefly and harmlessly, as in round 4.

## Not checked

- How the RT6150 behaves with its output fed and EN low (I found no data sheet text on it), so whether 3b's VSYS watch trips on a good board.
- U22's (C347258) real current limit (see C2-L4).
- B0512S-1WR3's output at round 6's lighter `+12V_L` load, about 20 mA against 28 mA in round 4 (estimate), checked against C1's 12 to 13.5 V window.
- The UCC5304 output die's current with both VSS pins open, so C2-L7's numbers are estimates.
- The supply study itself: no ngspice rerun, only spot checks of its JSON.
