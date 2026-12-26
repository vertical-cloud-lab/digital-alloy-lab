# Gate review: the round 3 laser-gate circuit, read as if to prove it unsafe

Asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653) (2026-12-25). Scope:
[`round3/circuit_a1.py`](../../round3/circuit_a1.py) on top of [`kicad/design.py`](../../../kicad/design.py). Nothing
outside this folder was edited, nothing was ordered, and no vendor was contacted (public data sheets were downloaded
from makers' sites and from LCSC's data sheet server). Round 3 is a circuit only: it has no layout yet.

## Short answer

- **No new single fault turns the gate on with no request.** The two that remain are GATE_REQ itself held high and
  U27's own output stuck high. A third needs worst-case parts as well: +5V_L dropping out alone (finding 6), for
  microseconds to about a millisecond. It is in rev A too. The Q2 change closes it for the idle state only: armed
  with no request it remains if U27's IN- threshold is above its IN+ threshold by about 0.1 V or more (finding 6,
  "Armed with no request").
- **Round 3 as drawn should not be laid out yet.** Six things in the circuit need fixing first (table below). All
  six fixes are small. Four are simulated, one is checked in the logic model and in SPICE, and one is calculated.
- **Round 3 is not worth it as drawn.** One added gate (U59 into U21) gives the same protection against "gate on with
  no request". The other three ICs cover three more parts of the permit path and leave the rest single. And neither
  version can be tested one channel at a time, so a channel that is stuck on stays hidden for good.
- **Two of the findings are also true of rev A, the ordered board, and of round 2:** Q2's threshold at power-up
  (finding 6) and the 100 kΩ pull-downs on GATE_REQ and WD_HB against erratum RP2350-E9 (finding 5). Both fixes are
  value changes on the same footprints. Neither covers the armed state under finding 6.
- **The fault simulation itself can hide a hazard (finding 7).** Its latch and timer models can lose their state for
  a numerical reason, which makes a fault look fail-safe. In the ordered board's own fault table, 10 of the 292
  distinct simulations lost state this way and two verdicts are too kind: U53 pins 1-2 bridged defeats T_max, and U11
  pins 1-2 bridged defeats a watchdog. Round 3's table has the same two. Two bring-up checks catch both bridges.

## What applies to the board being reordered

Round 3 is a circuit only. These apply to rev A's circuit, so to round 2 and to any board built from it. None needs
new layout.

| What | Change or check | Finding |
|---|---|---|
| Q2 | A FET with a threshold of 1.5 V or less, for example BSS138, on the same footprint | 6 |
| R8, R9 | 4.7 kΩ in place of 100 kΩ, same footprints | 5 |
| Bring-up, laser disconnected | Hold a request past T_max: the gate must come on, then drop, and PERMIT must clear. Stop the frames, then the heartbeat, one at a time: the gate must drop each time | 7 |
| Bench, once | Ramp the laser-side supply slowly up and down with a scope on GATE_OUT: the 5 V that feeds the isolated DC/DC, or +12V_L from a bench supply. Then, with +12V_L up and no request, pull +5V_L down alone. GATE_OUT must stay at 0 V throughout. This settles what the isolator outputs do below their specified supply | 6 |
| Bench, every board | The same two steps armed with no request (frames and heartbeat running, so U21 is lit): GATE_OUT must stay at 0 V. Q2 does not cover this state, and the result depends on the individual U27 | 6 |
| Start of day | Measure T_max and the host timeout through PERMIT and P2_OK: a leak at a timing node makes a timer run long | question 6 |
| The fault table | Regenerate `sim/spice/out/faults.json` with the state check: two of its verdicts are too kind | 7 |

Apart from the armed state under finding 6, which no part value on this board fixes and which the row above checks,
I found nothing else in the gate circuit that argues against ordering round 2. Its layout was not reviewed here.

**Round 4** ([`round4/design.py`](../../round4/design.py), read at commit `d8188339`) already has the first two rows:
Q2 is Nexperia's BSS138P and R8, R9 are 4.7 kΩ. It also changes U20 and U21 to Lite-On's 6N137S-TA1-L. Its order
BOM ([`scan-controller-bom.csv`](../../round4/order/jlc/scan-controller-bom.csv), commit `2f9a2604`) lists the same
parts, with R33 at 10 kΩ and R31, R32 at 1 kΩ as simulated here. Its own
part check ([`part-checks/REPORT.md`](../../round4/part-checks/REPORT.md)) reran `supply.py`'s cases for that Q2 and
worked out its off-state margin. What I add is under finding 6 ("Round 4's parts"): no supply case turns the gate
on at either end of Q2's threshold range, and the bench ramp is still needed. A diff of the two `design.py` files
shows no other circuit change but C79, a footprint that is not fitted. The logic side is the ordered board's, so
finding 7's two verdicts and the two bring-up checks apply to round 4 as they stand.

## How to read "how I know"

| Word | Meaning |
|---|---|
| simulated | ngspice, with the script named. A model result, not a measurement. |
| model | The logic-level model in `cutsets.py`: every stuck net, stuck pin and likely bridge, alone and in pairs, against every input sequence. |
| calculated | Arithmetic from data sheet values. |
| data sheet | Read from the maker's PDF. Two helper sessions read them all; I re-read the numbers this review leans on (list at the end). |
| suspected | Reasoned, not checked. |

Nothing here was measured on a board.

## Fix before round 3 is laid out

| # | Finding | Smallest fix | How I know |
|---|---|---|---|
| 1 | An open R51 (or R52) blinds both channels to O2 (or the valve) while the Pico pad pulls low | A second 10 kΩ pull-up on IN1 and on IN2 | simulated, and by hand |
| 2 | Neither channel can be tested alone, so a stuck-on channel is never found | A request pin of its own for channel B, and a read-back of the real gate | model, checked in SPICE |
| 3 | The clamp network delays or swallows the first gate pulse after a pause over about 5 ms | A FET in D12's place, driven from ARM_L | simulated, and by hand |
| 4 | The 0-10 V clamp is open for the first 2-7 ms of every power-up | C76 returned to +5V_L | simulated |
| 5 | The Pico cannot read IN1-IN4 through 100 kΩ as its pads are set after reset; R8 and R9 are too weak for RP2350-E9 | Firmware turns the pulls off; R8 and R9 become 4.7 kΩ | calculated from the data sheet |
| 6 | At power-up, or if +5V_L drops out alone, the gate's off state depends on Q2's threshold | A FET with a threshold of 1.5 V or less in Q2's place | simulated, and by hand |
| 7 | The fault simulation can drop a latch for a numerical reason, so a dangerous fault can be scored fail-safe | Check every state change against the part's pins, and repeat a failing run with finer steps | simulated |

[`fixes_a1.py`](fixes_a1.py) holds these as edits to round 3's part list, and [`check_fixes.py`](check_fixes.py) runs
round 3's own fault deck on the result: no hazard with no fault, and an open R51, R52 or either new pull-up has no
effect in any state of the Pico pad ([`out/check_fixes.json`](out/check_fixes.json)).

### 1. An open R51 or R52 blinds both channels

- **Where:** R51 and R52 (10 kΩ pull-ups on IN1 and IN2), with R73 and R74 (100 kΩ to the Pico) and R81-R84 (1 MΩ).
- **What goes wrong:** with R51 open, only the two 1 MΩ pull-ups hold IN1 up. The Pico pad's pull-down wins through
  R73. It is on after reset (36-113 kΩ, data sheet), and the SDK's `gpio_init()` leaves it on. U50 and U60 then both
  see about 1.0 V and read "O2 OK" for as long as O2 is lost. Nothing shows the fault beforehand.
- **How I know:** simulated ([`r51.py`](r51.py), [`out/r51.json`](out/r51.json)). With the pad pulling down or driven
  low, the gate stays on for the whole O2 loss on both channels. By hand: 0.76 V on IN1 and 0.99 V at the gate inputs.
  With the pad pull off, the same fault only delays the trip: by 3-8 µs in the deck. On the board it will be
  longer, because the optocoupler then turns off into about 0.5 MΩ in place of 10 kΩ, and the deck's optocoupler
  delay does not grow with its load. The EL357N's typical turn-off time is about 0.09 ms at 10 kΩ and 0.4 ms at
  100 kΩ, where its curve ends (data sheet, Fig. 8, at 16 mA). Carried on to 0.5 MΩ that is about a millisecond.
  Extrapolated, not simulated.
- **Smallest fix:** a second 10 kΩ pull-up on IN1 and on IN2. Simulated: an open R51 or R52 then has no effect in any
  pad state. The optocouplers still pull 5 kΩ low: 0.66 mA against about 4.2 mA in their LEDs, so a transfer ratio
  of 16 % is enough (calculated; the EL357N(A) is rated at 80 % minimum, unsaturated, data sheet).
- **Also tried:** having the Pico read P1_OK and P1_OK_B in place of IN1 and IN2. That removes the static fault but
  leaves the line on 1 MΩ, so I would not rely on it alone.

### 2. Neither channel can be tested alone

- **Where:** GATE_REQ feeds both channels through R70 and R71. ARM, the permits and RESET are shared too.
- **What goes wrong:** no input can switch one channel on and the other off. A channel that is stuck on changes
  nothing that can be seen, in use or in any test.

  | Circuit | Read-backs | Single faults that change nothing in normal use | of those, no test can show | Two-fault combinations that turn the gate on with no request | of those, no test can show either fault |
  |---|---|---:|---:|---:|---:|
  | Rev A (round 2) | planned | 15 | 12 | 3 | 1 |
  | One added gate | planned | 26 | 18 | 48 | 16 |
  | Round 3 as drawn | planned | 53 | 33 | 48 | 16 |
  | Round 3 as drawn | fuller | 53 | 16 | 48 | 10 |
  | One added gate, own request pin | fuller | 28 | 6 | 63 | 0 |
  | Round 3, own request pin | fuller | 55 | 9 | 63 | 0 |

  "Planned" read-backs are PERMIT, P2_OK, ARM, IN1, IN2 and GATE_FINAL. "Fuller" adds PERMIT_B, GATE_B, P1_OK,
  P1_OK_B and the real gate. Read-backs alone are not enough (fourth row): the request pins have to be separate.
  With separate pins there are more gate-on pairs (63) because GATE_REQ stuck high no longer does it alone. The 6
  and 9 faults that stay invisible in the last two rows are redundant inputs, which matter only after a second
  fault: U52's two trigger pins, the latches' D pins (the same net as their clear pins), U57's pins 1 and 3, and
  bridges between two inputs of one gate. The counts depend on how faults are listed (a net stuck high and each pin
  on it are counted separately), so compare rows, not absolute numbers. The lists are in
  [`out/cutsets.json`](out/cutsets.json).
- **A related trap for the layout:** a solder bridge between the same net of the two channels (NGATE to NARM,
  GATE_FINAL to GATE_B, PERMIT to PERMIT_B and so on) merges the channels at that point. In round 3 as drawn, all 14
  such bridges tried are invisible to every test ([`bridges.py`](bridges.py)). Keep the two channels' parts and
  tracks apart on the board.
- **How I know:** model ([`cutsets.py`](cutsets.py)), checked against SPICE two ways in [`pairs.py`](pairs.py):
  - its verdicts on 27 single faults match round 3's own [`faults.jsonl`](../../round3/faults.jsonl), 27 of 27;
  - seven two-fault combinations run through round 3's deck all came out as the model said. U57 pins 4-5 with U59
    pins 4-5 bridged, or U20 pins 5-6 with U21 pins 5-6, leaves the gate on with no request, no permits, no frames
    and no RESET. In rev A the worst single bridge still needed ARM.
- **Smallest fix:** a request pin of its own for channel B (a second Pico pin to GREQ_B in place of R71, not next to
  pin 11), and a read-back of both channel outputs and of the real gate. GATE_OUT needs an optocoupler back to the
  logic side; D9, the red "GATE OUT" LED, does the same job for a person. A start-of-day test then asks for A alone,
  B alone and both, and the gate must come on only for both. Every GPIO is in use, so one signal has to give up its
  pin. The system review ([`7-changes.md`](../system/7-changes.md)) notes that five are held for the Ethernet header
  J6, which is not fitted. `fixes_a1.py` leaves this off until a pin is named.

### 3. The clamp network delays the first pulse

- **Where:** R72 (100 kΩ), C76 (100 nF) and D12 on NARM, which now carries channel B's gate.
- **What goes wrong:** C76 charges to 5 V in a pause. U21 then has to drain it through D12 before NARM can fall, and a
  6N137 output is a limited current sink.

  | After a 100 ms pause | U21 sinks 50 mA (typical, data sheet Fig. 3) | 25 mA | 13 mA (the guaranteed figure) |
  |---|---:|---:|---:|
  | Gate turns on late by | 4.2-7.6 µs | 8.5-15.5 µs | 16.7-32.2 µs |
  | A 10 µs pulse | cut to 2.6-6.0 µs | lost | lost |
  | A 20 µs pulse | cut to 12.6-16.0 µs | cut to 8.7 µs | lost |

  After pauses of 5 ms or less the delay is 0.1 µs. At 10 ms it is 4.3 µs and at 30 ms 11.2 µs (25 mA). This is a
  function problem, not a safety one, and rev A did not have it. In ordinary scanning it costs the first few µs of the
  first vector after each long pause.
- **How I know:** simulated ([`clamp.py`](clamp.py), [`out/clamp.json`](out/clamp.json)). By hand: 0.5 µC at 20-45 mA
  is 11-25 µs. The ranges come from Q1's and Q2's thresholds (1.0-2.5 V). The deck's U27 model is of the kind
  finding 7 is about, so each run is checked the same way: no state change without a cause in any of the 69 runs.
  In 51 of them a comparator switches ahead of its input, by 0.25 µs at most and by under 0.02 µs in the rows with
  delays near 0.1 µs. A delay in the table can be short by that much.
- **Smallest fix:** a FET in D12's place (gate ARM_L, drain CLAMP_G, source GND_L). Simulated with a 2N7002: gate
  delay 0.12-0.14 µs, AOUT at 90 % after 3.1-3.3 µs, and the hold after gate-off stays at 2.8-7.8 ms. It also removes
  D12's leakage, which shortens the hold when warm: 4.7 ms at 1 µA, 3.3 ms at 20 µA, 1.4 ms at 100 µA (simulated;
  the B5819W data sheet shows about 65 µA typical at 75 °C and 5 V).
- **What the FET costs:** one failure the diode does not have. Shorted drain to source, it holds the clamp open, and
  nothing shows it. The gate is not affected. A shorted D12 closed the clamp, which is the safe side.
- **Tried and dropped:** R72 1 MΩ with C76 10 nF cuts the delay to 1.3-2.6 µs, but with 20 µA of diode leakage the
  hold falls to 0.8 ms. A resistor in series with D12 moves the delay from the gate to the 0-10 V output (by hand:
  100 Ω gives about 10 µs), which is no better.

### 4. The clamp is open at power-up

- **Where:** C76 returns to GND_L, so Q1's gate starts at 0 V and rises with a 10 ms time constant.
- **What goes wrong:** the clamp is open for 2.2-6.8 ms with the DAC already powered (by hand, 10 ms × ln(5 / (5 -
  threshold)): 2.2-6.9 ms). Nothing follows from that while
  the DAC8551 powers up at zero scale: AOUT stays at 0.0 V and the gate at 0.0 V (simulated). It matters only if the
  DAC ever wakes at a non-zero code.
- **Smallest fix:** return C76 to +5V_L. Simulated: open for 0.0 ms. If the DAC did wake at full scale, AOUT would
  still reach 2.5-4.1 V while the rails rise, against 9.95 V as drawn.
- **After any stop** the 0-10 V output stays live for the hold time, 2.4-7.3 ms as drawn (down to 1.0 ms after a
  10 µs pulse, which does not empty C76), where rev A clamped at once when ARM dropped. The gate itself goes off at
  once.
- **If the laser side loses its supply with the gate on** ([`stop.py`](stop.py), simulated, logic side still asking):
  the gate stays on until +5V_L has fallen too far for the isolators, 3.3 ms with no hold-up at all and 10.4 ms when
  the supply drains over 20 ms. By hand: about 20 mA out of the 12 µF on +12V_L is 1.7 V/ms, and the isolators'
  supply reaches the model's 4 V limit 6 V down, so about 3.5 ms. AOUT follows 2.4-5.8 ms later. Neither overshoots
  or comes back. Cutting the board's 24 V is therefore not a fast way to stop the laser, which fits the E-stop
  being separate from this board.

### 5. Pico pads against 100 kΩ

- **Where:** R73-R76 (100 kΩ in series with the Pico's IN1-IN4 inputs), and R8, R9 (100 kΩ pull-downs on GATE_REQ and
  WD_HB, on rev A too).
- **What goes wrong:**
  - With the pad's pull-down on, a high arrives at 0.8-1.7 V, which is not a valid level (calculated).
  - Erratum RP2350-E9 (A2 chips): a pad with its input enabled and its voltage in the undefined region sources about
    120 µA and sits near 2.2 V, and needs 8.2 kΩ or less to pull it low (data sheet, appendix D.5.1). Through 100 kΩ a
    low then reads as high.
  - The same erratum on GATE_REQ: if firmware ever leaves GP8 as an enabled input after driving it high, the pad can
    stay near 2.2 V, above the 2.0 V that U13 and U59 take as high. Both channels then see a request. R8 at 100 kΩ
    cannot pull it down. A reset is safe: the data sheet says the pull-down works normally then, because the input
    buffer starts disabled.
- **How I know:** calculated from the data sheet. Not tested, and I don't know which chip revision JLCPCB's Pico 2
  stock carries. The best-practices review on this PR reached the same reading of E9 for R73-R76.
- **Smallest fix:** firmware turns the pulls off on GP22 and GP26-28 and never leaves GP8 or GP9 as inputs; R8 and R9
  become 4.7 kΩ. With finding 1 fixed, the pad state can no longer blind a channel either way.

### 6. Q2's threshold at power-up and when +5V_L drops out

- **Where:** Q2 (2N7002, threshold 1.0-2.5 V, data sheet) and U27. Until +5V_L is up, U27's IN- is low, which is its
  "go" state, and nothing but Q2 holds IN+ low. U27 starts working at 3.7-4.65 V on +12V_L, when +5V_L is still at
  2-3 V. The same is true of rev A.
- **What goes wrong:** with typical parts, nothing: no gate in any of the 6,210 runs with a Q2 threshold of 2.0 V or
  less. With Q2 at 2.5 V (above U27's input threshold, 2.2 V typical) and U27's IN- threshold above its IN+
  threshold (by 40 mV or more at power-up, 100 mV or more on a dropout, of the steps tried):
  - during power-up the gate comes on with no request at about 4 V (4.3 V at most), for microseconds up to as long
    as the rail stalls near 4 V (20 ms in the longest run);
  - if +5V_L collapses while +12V_L stays up (the 78L05 shuts down, or the rail is shorted) the gate comes on at the
    full 12 V, for microseconds up to 1.5 ms (table below);
  - R33 at 1 kΩ makes it more frequent than rev A's 10 kΩ: 145 of 4,140 runs against 58 of 4,140.
- **How I know:** simulated ([`supply.py`](supply.py), [`out/supply.json`](out/supply.json)): 8,280 ramps, dips,
  stalls and +5V_L dropouts over the data sheet ranges, mechanism checked by hand. U27 here is a threshold model built
  from its data sheet, not TI's own model, and the data sheet does not say how far apart the two input thresholds can
  be. Supply ramps down and dips from 12 V never turned the gate on. Each run is checked as in finding 7, with a
  comparator that switches within 5 mV of its threshold let through: of the 13,620 runs in the file, 3 needed finer
  steps, none is left with a state change that has no cause, and every count is the same as before the check was
  added.
- **The exact condition** (simulated, [`q2_margin.py`](q2_margin.py), +5V_L collapsing with a 0.5 ms time constant):
  Q2's threshold has to be above U27's IN+ threshold, and U27's IN- threshold above its IN+ threshold.

  | IN- threshold above IN+ by | R33 1 kΩ (round 3) | R33 10 kΩ (rev A) |
  |---|---|---|
  | 50 mV | no gate | no gate |
  | 100 mV | gate on for 14-20 µs once Q2's threshold is above IN+'s | about 1.5 µs, and only at the lowest IN+ threshold tried (2.0 V) |
  | 200 mV | 48-66 µs | 36-47 µs once Q2's threshold is 0.1 V above IN+'s; none at the highest IN+ threshold tried (2.4 V) |

  U27's own input pulls tilt it the safe way (230 kΩ down on IN+, 200 kΩ up to +12V_L on IN-, data sheet). By hand:
  about 60 mV with R33 at 1 kΩ and 110 mV at 10 kΩ when +5V_L drops out, and about 20 mV and 100 mV at power-up,
  when +12V_L is still low. Round 3's change of R33 from 10 kΩ to 1 kΩ gave up most of that margin. The part on the
  BOM (Changjing 2N7002) has a threshold of 1.0 V minimum, 1.6 V typical and 2.5 V maximum (data sheet), against
  2.2 V typical for U27's inputs: a typical pair has 0.6 V in hand, and the data sheet limits overlap.
- **Smallest fix:** a FET with a guaranteed threshold of 1.5 V or less in Q2's place, for example BSS138 (0.8-1.5 V,
  same pins and footprint; onsemi data sheet): 0 of 2,070 worst-case runs. A PNP stage in Q2's place gives the same
  (0 of 2,070), and an open at Q2 or R32 then fails safe where today it leaves channel B stuck on. I have not
  simulated the PNP stage's switching times.
- **The lower threshold still switches off (calculated, not simulated):** U21 pulls NARM to 0.6 V at most (data sheet,
  at 13 mA; here it sinks 5 mA), against a minimum threshold of 0.8 V at 1 mA. The current that is left in Q2 that
  far below threshold is tens of µA, which R33 turns into a few tenths of a volt even at rev A's 10 kΩ, so ARM_L
  still reaches a valid high. Round 4's part check works this out from the BSS138P's own curves: 3.6 µA at 25 °C
  and 47 µA at 70 °C for the weakest part the data sheet allows, which leaves ARM_L at 4.1 V against the 2.4 V it
  needs.
- **Round 4's parts** (`round4/design.py` keeps rev A's gate circuit, with R33 at 10 kΩ):
  - Q2: round 4 first named onsemi's BSS138LT1G and now has Nexperia's BSS138P (0.9-1.5 V at 250 µA, from its part
    check; I did not re-read that sheet). The BSS138LT1G sheet, which I read, gives 0.85-1.5 V at 1 mA and pins
    1 gate, 2 source, 3 drain, which is what the footprint's nets need. Simulated at 0.85 and 1.5 V, which bracket
    both parts, over the same ramps, dips and stalls and with +5V_L dropping out alone: no gate in any of 1,800
    and 270 runs ([`opto_window.py`](opto_window.py), [`out/opto_window.json`](out/opto_window.json)). Round 4's part check
    reaches the same with its own rerun. It also covers the other limit: the minimum threshold has to stay above
    the 0.6 V that U21 guarantees when low, or Q2 never switches fully off (the safe direction, but the gate would
    not come on). That margin is thin when hot, and the part check names the bring-up measurement that settles it.
  - U20 and U21, Lite-On 6N137S-TA1-L (data sheet read): specified at 2.7-3.6 V and at 4.5-5.5 V, low output 0.6 V
    maximum at 13 mA, threshold current 5 mA maximum, pull-up 330 Ω to 4 kΩ (the board's 1 kΩ is inside). The pins
    and the logic are the same.
- **Armed with no request, Q2 does not help** (found at the end of the review; simulated,
  [`armed_supply.py`](armed_supply.py), [`out/armed_supply.json`](out/armed_supply.json), and by hand). Everything
  above has both isolators dark. With ARM on, U21 holds NARM low, so Q2 is off by intent and IN+ rides +5V_L through
  R33. Only IN- (NGATE, pulled up to the same rail) holds the gate off, and the race between U27's two input
  thresholds is open whatever Q2 is. By hand, with R33 at 10 kΩ: IN+ sits at 0.958 × +5V_L and IN- about 0.06 V
  above +5V_L, so the gate can come on only if the IN- threshold is above the IN+ threshold by about 0.1 V or more.
  On round 4's circuit, over the same waveforms and ranges, with U21 conducting whatever its supply:
  - thresholds matched, IN- above IN+ by 40 or 100 mV, or IN- below IN+: no gate in 1,440 ramps, dips and stalls and
    216 dropouts of +5V_L alone;
  - IN- above IN+ by 0.4 V (2.4 against 2.0 V): the gate comes on in 62 of 360 ramps, dips and stalls, all of them
    on the way up, at 4.3 V at most and for as long as the rail stalls there (20 ms); and in 54 of 54 dropouts of
    +5V_L alone, at the full 12 V, for 13.5 µs, 128 µs and 1.28 ms with +5V_L falling at time constants of 0.05,
    0.5 and 5 ms (by hand: 0.25 time constants, so 13 µs, 127 µs and 1.27 ms);
  - if U21's output opens once +5V_L is below 2.7 V, Q2 pulls IN+ low before the thresholds are reached: 0 of 1,800
    and 0 of 270, for every threshold pair.

  Between those steps, with +5V_L falling at a 0.5 ms time constant (seven single runs, stored with the hand
  formula beside each; they agree within 1 µs): at 100 mV apart, 1.4 µs with IN+ at 2.0 V and none with IN+ at
  2.2 V; at 150 mV, 17-24 µs; at 200 mV, 36-47 µs, which is what `q2_margin.py` found for the same race; at 300 mV,
  88 µs. So 0.1 V is the edge. The data sheet does not limit the difference between the two thresholds. I expect two
  inputs of one chip to match far better than 0.1 V, but that is my expectation and not a number I can point to.
  It takes that mismatch and a laser-side supply event while armed, so the exposure is small; but a
  build spends most of its non-firing time armed with no request, and the Q2 change does nothing for this state.
  On round 2 or round 4: run the bench check's two steps armed as well, on every board that will drive a laser,
  since the result depends on the individual U27. For the next layout (an idea, not simulated): a voltage detector
  on +5V_L with an open-drain output on ARM_L holds IN+ low whenever +5V_L is below its threshold, which would close
  this, the idle case and the isolator question below together, if it responds faster than the rail falls.
- **One thing the data sheets cannot answer:** what a 6N137 output does with its LED dark and its supply below 4.5 V.
  If both outputs conduct there, the gate comes on at every power-up (simulated as a what-if, with both conducting
  below 4 V: 1,080 of 1,200 runs). A bench check on the ordered board settles this and finding 6 together: ramp the
  laser-side supply slowly, both ways, with a scope on GATE_OUT (the 5 V that feeds the isolated DC/DC, or +12V_L
  from a bench supply). Round 4's Lite-On part moves the question down to 2.7 V and does not remove it. The same
  what-if on round 4's circuit: with both outputs conducting below 4 V the gate comes on in 1,590 of 1,800 runs
  (5.8 V at most); below 2.7 V, in 960 of 1,800 (4.65 V at most, for as long as the rail stalls there, and on the
  way down as well as up). The worse case is +5V_L dropping out alone with +12V_L still up: the gate then comes on
  at 11.5 V in 270 of 270 runs, for up to 4.8 ms (6.7 ms with the limit at 4 V). A what-if, not a prediction: with
  outputs that stay off, 0 of 1,800 and 0 of 270. So the bench check has a second part: with the board idle and
  +12V_L up, pull +5V_L down alone and watch GATE_OUT. The ordered board carries Everlight's part, so its result
  does not carry over to round 4's Lite-On part: repeat both parts on the first round 4 board, with the laser
  disconnected.

### 7. The fault simulation can lose a latch's state

This is about [`sim/spice/faults.py`](../../../sim/spice/faults.py) and its models, so it applies to the ordered
board's fault table as well as to round 3's.

- **Where:** the part models in [`faults_models.py`](../../../sim/spice/faults_models.py). The latch (`sm`), the
  Schmitt inputs (`hm`), the one-shots (`am`, `bm`, `qm`) and the gate driver's hysteresis hold their state in a
  comparison that reads its own output back through a 0.1 to 1 ns RC. ngspice takes steps of up to 200 ns. Across a
  switching edge the solver can then land on the other state with nothing at the part's pins to cause it: the small
  capacitor carries no memory over a step that long.
- **What goes wrong:** a latch or timer that drops out this way turns the gate off, so the run is scored fail-safe.
- **How I checked:** [`numerics.py`](numerics.py) runs the study's decks unchanged and, at every accepted time point,
  tests each state change against the part's own pins. A run with an unexplained change is repeated with 1 ns steps
  forced around that instant, with no model changed, until none is left. A change that comes up to 1 µs early (a
  Schmitt input switching inside its hysteresis band on a slow edge) is counted and let through, because it moves
  an edge and loses no state.
- **Results** ([`out/numerics_rev_a.json`](out/numerics_rev_a.json), [`out/numerics.json`](out/numerics.json)):

  | Single-fault decks | Ordered board (rev A) | Round 3 |
  |---|---:|---:|
  | Checked | 292 | 369 |
  | With a state change that nothing at the part's pins explains | 10 | 12 |
  | Verdict changed once the state was kept | 3 | 2 |

  Both no-fault decks pass. U27 pins 4-5 bridged is left out of both counts: it oscillates at tens of MHz and does
  not finish, in the study's run and in mine (question 3 covers it). Round 3's file lists it as its one error, so
  it holds 370 decks.

  | Fault | In the fault tables | With the state kept |
  |---|---|---|
  | U53 pins 1-2 bridged (DWELL_WIN to NFAULT, pads 0.15 mm apart) | indeterminate, worst case fail-safe | worst case dangerous: T_max not enforced and no RESET needed (c, e) |
  | U11 pins 1-2 bridged (SYNC_OK to HB_OK, 0.35 mm) | indeterminate, worst case latent | worst case degraded: gate on with frames stopped (d) |
  | Pico pins 34-35 bridged (IN4 to ADC_VREF, 0.94 mm; ordered board only) | indeterminate, worst case latent | worst case fail-safe |

  The first two are in both tables, and they are the ones that matter: a hazard scored as safe. In both, two outputs
  fight and the node sits at 1.25 V. The worst case is the one where the inputs on that node read 1.25 V as a high,
  which the data sheet allows (0.8 to 2.0 V). For U53 pins 1-2 both latches cleared at the instant T_max ended, with
  PERMITS_OK still at 3.3 V, over one 131 ns step. With the latches kept, the gate stays on past T_max until the
  request ends. With typical or high thresholds the same bridge blocks the permit, which is fail-safe. For U11 pins
  1-2 it was the T_max timer that ended with no cause, in the step where the frame watchdog expired. The gate went
  off for that reason, which hid the watchdog that was defeated. The third went the other way: the host timer was
  restarted by an input that never crossed its threshold, which made a fault that stops the gate look hidden.

  In the other decks the lost state was a timer or a Schmitt input in a run whose verdict came out the same either
  way. On the ordered board: the bridges U10, U12, U51 and U52 pins 5-6 and U54 pins 1-2, and the opens C60 pin 2 and
  U13 pin 4. Round 3 adds the opens U10 pin 7, U51 pin 7 and U52 pin 7.
- **Checked a third way** ([`fine_steps.py`](fine_steps.py), [`out/fine_steps.json`](out/fine_steps.json)): the
  ordered board's deck and the study's own scoring, with one change only, the largest time step, over the whole run.
  No detector and no step windows are involved.

  | Fault, low input thresholds | 200 ns (the study) | 20 ns | 5 ns |
  |---|---|---|---|
  | U53 pins 1-2 bridged | fail-safe | dangerous (c 80 µs, e 25.5 µs) | dangerous (the same) |
  | U11 pins 1-2 bridged | fail-safe | degraded (d 111.7 µs) | degraded (the same) |

- **One flag that finer steps do not clear:** U54 pins 1-2 bridged (GATE_DRV to NDWELL, 0.35 mm). With a request, the
  T_max timer and U53 form a loop through the bridge. In the model it oscillates at about 50 MHz for about 1.3 µs,
  then one restart of the timer fails, and from there the fault path holds the gate off. The flag is that failed
  restart. It is a limit of the timer model, not of the time step: what a real 74LVC1G123 does in a 50 MHz loop is
  not in the model. So the table's verdict (worst case fail-safe) is the model's and is not settled. If the loop
  keeps running, GATE_FINAL is a pulse train (about 21 % high in the model) and T_max is restarted over and over,
  so what matters is how much light the isolator's LED then gets. A hand model of the LED with its capacitance
  ([`led_chop.py`](led_chop.py), [`out/led_chop.json`](out/led_chop.json), diode parameters assumed) gives under
  0.03 mA on average at the model's 53 MHz and 21 %, far below the isolators' thresholds (2.5 mA typical for
  Everlight's part, 1.35 mA for Lite-On's). The answer moves with the loop's real frequency and duty, which the
  model cannot give: 0.05-1.0 mA at 25 MHz, and 2.1-3.5 mA at 50 % duty, which would turn the gate on with T_max
  defeated. So I expect the gate to stay off. Suspected, not shown. A bench check settles it: bridge the two pins
  on a spare board, hold a request and scope GATE_OUT. The first bring-up check below also covers it (reasoned):
  with this bridge the gate either does not come on as it should or does not drop at T_max. Round 3's run of all
  decks was made before the test for missed trigger edges was added; rerun alone with it, round 3's U54 deck keeps
  the same flag and the same verdict.
- **What to do on the board:** two bring-up checks catch both bridges on an assembled board wherever they do harm,
  with the laser disconnected. Hold a request past T_max: the gate must come on, then drop, and PERMIT must clear
  (U53 pins 1-2). Stop the frames with the heartbeat running, then the heartbeat with the frames running: the gate
  must drop each time (U11 pins 1-2). The checks are the hazards themselves (c and d in the runs above), so they
  fail exactly on a board whose inputs read the fighting level as a high. On a board that reads it as a low, the
  U53 bridge blocks the permit, which shows as a gate that never comes on, and the U11 bridge passes the check and
  does no harm: either watchdog still drops ARM. The ordered board's fault table should be regenerated with the
  check: one more dangerous row, one more degraded.
- **Rows that differ for another reason:** ten rows of round 3's `faults.jsonl` do not match a rerun of the circuit
  as committed, with no numerical event involved. The study's README gives the reason: the table predates R81-R84.
  With those pull-ups an open R77-R80 is fail-safe (the table says latent), and an open R51 is still dangerous (b).
  Three rows of the ordered board's table differ because the study rates them from a second input sequence
  (`faults_supplement.json`), which this rerun does not include: U13 pins 1-2, U13 pin 1 open and Pico pins 10-11.
  All three are rated dangerous there already.
- **Smallest fix:** keep the models and add this check to `faults.py` (`numerics.attach(faults)` does it). A sturdier
  one, which I did not build: hold each state as charge on a capacitor (set and reset currents into a clamped
  node), which a long step cannot flip.

## The seven questions

### 1. Data sheets, and the 100 kΩ and 1 MΩ levels

No pin map is wrong: U58-U61, and U27, U20, U21, Q1, Q2, D12 (cathode on NARM, as intended), the 78L05 and the EL357.

| Limit | Data sheet | In round 3 | Consequence |
|---|---|---|---|
| Input edge rate, U50 and U60 (not Schmitt-trigger parts) | 10 ns/V at 3.3 V | 200-800 ns/V through 100 kΩ, slower on optocoupler edges | Output chatter on each change. It clears the latch, which is the safe direction: nuisance trips at worst. Rev A already breaks this at U50. |
| High level from a 1 MΩ pull-up | input leakage up to ±5 µA (±1 µA on the 1G175) | 5 µA × 1 MΩ = 5 V | Not guaranteed at the data sheet limit. Typical leakage is far lower, so it works on the bench. Only matters with R77-R80 open. |
| Low level through 100 kΩ against 1 MΩ | 0.8 V maximum | up to 0.94 V at 5 µA | Same: fine at typical leakage, not guaranteed. |
| UMW SN74LVC1G02 candidate for U50 | high above 0.7 × V_CC (2.31 V), low below 0.3 × V_CC (0.99 V) | same network | Same pins as TI's (A and B names swapped, no effect on a NOR). Less margin on the high side. |
| 74LVC1G175 power-up | no power-on reset | U56, U61 | Fine: WD_CLR holds U51 in reset for the first milliseconds, so P2_OK is low and both latches are cleared. |
| 74LVC1G123 edge rate | 1 ms/V | WD_CLR: 0.5-0.7 ms/V | Inside the limit with little margin. |

- **A value change that meets every limit (calculated, not simulated):** 22 kΩ and 220 kΩ in place of 100 kΩ and
  1 MΩ, with finding 1's second pull-up. Low level 0.58 V at 5 µA, high level 2.2 V with a series resistor open, and
  a stuck-low gate input still leaves the other channel at 2.7 V.
- **Noise (calculated):** with its optocoupler on, a U50 or U60 input sits at about 0.44 V (0.15 V at the
  optocoupler plus the 100 kΩ / 1 MΩ divider), 0.36 V under the 0.8 V limit, on a 91 kΩ node of about 5 pF (my
  estimate). Roughly 0.6 pF of coupling from a 3.3 V edge would cross the limit for under a microsecond. That reads
  as "O2 lost" and clears the latch, which is the safe direction, so the cost is nuisance trips. In the other state
  the margin is 1.3 V, and a glitch there cannot set the latch without a RESET edge. Keep those four nets short and
  away from clocks.
- **Leaks, simulated ([`leaks.py`](leaks.py)):** the U50 and U60 inputs still read right with 100 kΩ of leakage to
  ground on one input, or on the same input of both channels, at the deck's 1.5 V threshold (the level is then about
  1.7 V, below the data sheet's 2.0 V). At 47 kΩ on both, both channels are blind.
- **Spec correction:** `design/spec.md` gives the 6N137 "5 kV/µs minimum (data sheet)" of common-mode immunity. In
  Everlight's table that row is the EL2601; the 6N137 row is blank. Both channels cross the barrier through the same
  part in the same polarity, so a fast common-mode step is a common cause for both. The installed review covers that
  case; I did not repeat it.

### 2. What still defeats both channels at once

Single faults that are dangerous alone: 26 in round 3, 42 in rev A (model). By what they do:

| What is lost | Single faults left in round 3 | Shared part |
|---|---|---|
| Gate on with no request | GATE_REQ held high; U27's output stuck high | The one Pico pin; U27 |
| O2, valve or host ignored | IN1 or IN2 stuck low (U41 or U42 shorted, the two bridged, or a leak of 4.7 kΩ or less); P2_OK stuck high | The optocouplers and R51, R52; U51 |
| T_max lost | DWELL_WIN stuck high; the timer never ending; U53 pins 1-2 bridged (finding 7) | U52, and JP2 on its timing node; U53 |
| Frames or heartbeat ignored | SYNC_OK, HB_OK or ARM stuck high; U11's inputs; U11 pins 1-2 bridged (finding 7) | U10, U11, U12 |
| RESET not needed | Nine faults around U53 and U54, and a RESET edge that arrives on its own (below) | U53 makes BTN, NDWELL and NFAULT for both channels |

- **The Pico, pins 10-11 bridged (XY_STATUS onto GATE_REQ).** Simulated in `pairs.py`. Round 3's run holds the status
  line high, where the bridge looks harmless. With it toggling, as with a head connected, the Pico pad fights the
  status driver both ways: holding the request low against a high, and high against a low. What matters is the
  level it reaches (calculated for a 50 Ω driver; a valid low is 0.8 V or less and a valid high 2.0 V or more):

  | Pico pad (low / high side) | Request when it should be low | Request when it should be high | In the deck, whose gates switch at 1.5 V |
  |---|---:|---:|---|
  | 4 mA setting, data sheet limit (125 / 155 Ω) | 2.4 V | 0.8 V | the gate follows the status line with no request, and T_max never trips because the request is chopped (a, c, e) |
  | 4 mA setting, typical (30 / 45 Ω) | 1.2 V | 1.7 V | hidden |
  | 12 mA setting, data sheet limit (42 / 57 Ω) | 1.5 V | 1.5 V | on the threshold: below |
  | 12 mA setting, typical (16 / 22 Ω) | 0.8 V | 2.3 V | hidden |

  So the proposed 12 mA setting helps and does not cure it: only its typical case has two valid levels, the low
  with no margin (0.80 V), and against a 25 Ω driver that low is 1.3 V. In the third row both levels sit on the
  deck's threshold, and the run there is not reliable: the on-time changes with the solver's steps (0.03 of the
  requested gate in one run, 0.24 in another), and the timer model still loses state with 1 ns steps. With the
  deck's thresholds moved off the level ([`pico_corner.py`](pico_corner.py),
  [`out/pico_corner.json`](out/pico_corner.json); state check on, no flag) both sides are bad. Inputs that switch
  at 0.81 V give the gate with no request whenever the status line is high (a). Inputs that switch at 1.99 V give
  no gate without a request, but a real request is chopped, so T_max never trips (c, e) and about half of the
  requested gate is delivered. Both thresholds are inside the data sheet's range. A separate, non-adjacent request
  pin per channel covers this and pins 11-12: one bridge then reaches one channel only.
- **T_max only limits a steady request.** The timer restarts on every rising edge, so a request that is chopped by a
  fault is never limited (seen in the pins 10-11 run).
- **The RESET button.** One push-pull edge clocks both latches. A static leak on the RESET input did nothing unsafe
  down to 10 kΩ (simulated); below that the gate is lost. A RESET edge that arrives on its own (a chattering panel
  wire on J9) re-arms both channels after a permit has dropped and come back (model). J9's wiring reaches U53 pin 3
  with no series resistor, and U53 also makes NDWELL and NFAULT. Suspected, not simulated: 1 kΩ in series at J9 and a
  longer debounce would harden it.
- **Supply.** Finding 6. On the 3.3 V side I found nothing that turns the gate on, by reasoning only: both isolator
  LEDs need a logic high; U51 is held in reset by WD_CLR for the first milliseconds, so both latches are cleared
  before the host timer can run; and the RESET network gives no rising edge after that. A partial brownout that
  corrupts a latch cannot be ruled out from the data sheets.
- **Ground.** Each IC has its own ground pin, so one open pin reaches one channel, except at U53 (shared), U27 and
  the GND_L return. The fault studies only estimate open ground pins (a logic part's ground then sits a diode drop
  above its lowest input; U27's is rated "indeterminate"). I did not go beyond those estimates. Whether the two
  channels share a ground via or track is a layout question, and round 3 has no layout.
- **Same package, same weakness.** U55-U59 and U61 are SOT-23-6 parts with the output 0.35 mm from the supply pin. The
  bridge that defeats channel A (U57 pins 4-5) has a twin on channel B (U59 pins 4-5).
- **Bridges in the model.** The model has no drive strengths, so it tries each bridge as "low wins" and as "high
  wins". That is right for two outputs of equal strength fighting (U53 pins 1-2, U11 pins 1-2). Where one side is fed
  through a resistor the stronger side wins both ways, and the model is then stricter than SPICE: it calls U53 pins
  6-7 and U13 pins 1-2 dangerous where round 3's SPICE run shows them fail-safe. An earlier version of the model
  started each time step from scratch and so missed bridges that close a loop; fixed, with both starting states now
  tried. Two verdicts changed (U53 pins 1-2 and 6-7) and no other.

### 3. U27 pins 4 and 5 bridged: settled

Simulated ([`u27_bridge.py`](u27_bridge.py), [`out/u27_bridge.json`](out/u27_bridge.json)).

- It does not turn the gate on with no request. With channel B off the output is 0 V whatever channel A does.
- With channel B on, U27 oscillates at about 35 MHz (21 MHz at its slowest delay), the gate terminal averages 4.6 V in
  place of 11.6 V, and channel A no longer matters. By hand: one period is twice the 13 ns delay plus edges, about
  36 MHz. Whether the laser takes 4.6 V as "on" is not in its documents, so assume it does.
- U20's output pin sees 11.7 V against a 7 V maximum.
- The fault shows: the gate level is wrong and D9 is dim. U27 will run hot and +12V_L will sag; my supply current
  figure depends on an assumed overlap in the output stage, so I give no number.
- The original run did not finish because of the MHz oscillation over a 2.5 ms run.
- Pins 4 and 5 of a SOT-23-5 are 1.3 mm apart, so this bridge is unlikely.

### 4. An open R51 or R52

Finding 1: a second 10 kΩ pull-up on each line.

### 5. The clamp delay

Findings 3 and 4. Short pulses, long pauses, power-up and loss of supply are all simulated.

### 6. Faults not covered before

| Case | Result | Where |
|---|---|---|
| Two faults at once | 8,128 pairs tried for round 3; 319 dangerous (48 gate on with no request), against 9 for rev A (3 gate on with no request), because every hidden fault in one channel pairs with every fault in the other. Seven confirmed in SPICE. | `cutsets.py`, `pairs.py` |
| Laser-side power-up, power-down, brownout, +5V_L lost, idle and armed | Finding 6 | `supply.py`, `armed_supply.py` |
| Laser-side supply lost with the gate on | Clean turn-off, no overshoot | `stop.py` |
| 3.3 V side | Nothing found, by reasoning only | question 2 |
| Leaky or damaged inputs | Below | `leaks.py` |

The timers fail long, which is the unsafe way, and both channels share them. A leak to ground at the timing node
(flux, moisture, a damaged pin; pins 6 and 7 of each 74LVC1G123 are 0.15 mm apart) makes the timer run long, and
below a limit it never ends:

| Timer | Its resistor | Simulated: runs long from | Simulated: outlasts the test window from | By hand: never ends at or below |
|---|---|---|---|---|
| Host heartbeat (U51) | R60, 249 kΩ | 1 MΩ | 470 kΩ | 430 kΩ |
| T_max (U52, node on jumper JP2) | R61, 100 kΩ | 220 kΩ | 220 kΩ | 170 kΩ |
| Firmware watchdog (U12) | R38, 49.9 kΩ | 220 kΩ | 100 kΩ | 86 kΩ |
| Frame watchdog (U10) | R10, 30.1 kΩ | 100 kΩ | 47 kΩ | 57 kΩ |

By hand: the node can charge only to R_leak / (R + R_leak) of the supply, and the model's timer ends at 0.63 of it.
So a timer never ends with a leak of 1.7 times its resistor or less, runs about twice as long at 2 times, and 25 %
long at 4 times. The leaks tried in the simulation (1 MΩ, 470 kΩ, 220 kΩ, 100 kΩ, 47 kΩ) agree with that at every
node.

This is true of rev A too. What I would do: have the start-of-day test measure T_max and the host timeout through the
read-backs that already exist (PERMIT and P2_OK), and keep JP2's node away from fingers.

### 7. Is round 3 worth it over round 2 plus a start-of-day test?

**Not as drawn.**

- **The part of round 3 that stops "gate on with no request" is one gate.** U59 taking PERMIT from U56 and driving
  U21 leaves the same single faults for that hazard as all of round 3 (model). In SPICE, on round 3's own deck
  ([`one_gate.py`](one_gate.py)):

  | Fault | Round 3 | One added gate |
  |---|---|---|
  | U57 pins 4-5, U59 pins 4-5, U20 pins 5-6 or U21 pins 5-6, each alone | hidden | hidden |
  | U57 pins 4-5 with U59 pins 4-5 | gate on with nothing asked | the same |
  | U50, U55 or U56 output bridged to +3V3 | hidden | permits ignored |
  | U41 shorted; host timer or T_max timer never ending | dangerous | dangerous |

- **What U58, U60, U61 and R77-R84 buy:** three more parts of the permit path (U50, U55, U56) stop being single
  points. In the model that is 8 "permit ignored" faults off the single-fault list (12 down to 4). The 4 left are the
  likelier ones (the optocoupler outputs and the host timer), and T_max, the watchdogs and the RESET path are still
  single. Those parts also bring the 1 MΩ nodes, finding 1, and most of the new hidden faults (53 against 26).
- **What round 2 plus a test already does:** rev A's gate-on faults show the first time the board is powered. The gate
  comes on with ARM and no request, so a bring-up test with the laser disconnected finds every solder fault of that
  kind, and a start-of-day test finds one that develops later, at the next test. What it cannot do is stop the gate
  in the hours between a part failing and that test.
- **What a second channel adds, and what it needs:** it covers those hours, but only if each channel can be tested.
  Without a request pin per channel and a gate read-back, the first hidden fault turns two channels back into one and
  nobody knows.

**My recommendation:** for a reorder now, round 2 with Q2's part and R8, R9's values changed (findings 6 and 5:
same footprints), and a start-of-day test. If a second channel is wanted, build the one-gate version with its own
request pin and a gate read-back, and fixes 3, 4 and 6. Add round 3's extra permit gates only together with fix 1,
and knowing that they cover U50, U55 and U56 and nothing else.

## Checked and found fine

- Round 3's own simulation reproduces here: no violation with no fault.
- Pin maps of every new part and of the laser-side parts, against the makers' data sheets.
- With channel B off the gate is off in every case simulated, including U27 pins 4-5 bridged.
- An unbridged U27 gives the right output for all four channel combinations.
- Power-up with no request and typical parts: gate 0.0 V. Supply ramps down and dips: gate never on.
- Gate delay after pauses of 5 ms or less: 0.1 µs.
- GATE_DRV stuck high (U13 pins 4-5) is caught by the T_max fault path and fails safe in SPICE, in round 3 and in
  the ordered board's table alike. The logic model rates it dangerous in rev A and not in round 3; the model has
  no durations, so I take SPICE's verdict for a bridge that is there from power-up.
- A request held high by a leak is caught by T_max the same way (`leaks.py`).
- Loss of the laser-side supply with the gate on: clean turn-off.
- The fixes themselves: round 3's deck on the fixed part list shows no hazard and no new one. That deck leaves out
  the analog side, so the clamp changes are checked in `clamp.py` and the Q2 change in `supply.py`.
- My own SPICE results under finding 7's check. `clamp.py` (69 runs), `stop.py` (12), `u27_bridge.py` (18) and
  `supply.py` (13,620) lose no state. The scripts that run round 3's deck were rerun with the check on
  (`GATE_CHECK=1`): `leaks.py`, `one_gate.py`, `check_fixes.py` and `r51.py` had no flag and wrote the same output.
  `pairs.py` had one, in the Pico pins 10-11 corner described under question 2, which `pico_corner.py` then
  settles from both sides. A known case run through the same path, in a worker process, was caught and corrected,
  so a clean rerun means what it says.

## What this review did not do

- No bench measurement. Every number is a simulation, a model or arithmetic.
- No review of round 2's layout. Of the ordered board's files only the fault simulation was rerun (finding 7), from
  a scratch copy; none was edited, and its fault table is as it was.
- Round 3's recheck of all decks (`out/numerics.json`) was made before the test for missed trigger edges was added.
  The ordered board's recheck has it.
- Finding 7's check covers the fault simulation's part models. It does not make them right: U54 pins 1-2 is a case
  where the timer model itself is the limit.
- The Edison answers in `../../edison/` were not read.
- The 3.3 V side under brownout is reasoned, not simulated: the deck's logic models have fixed thresholds.
- The PNP stage and the 22 kΩ / 220 kΩ values are not simulated in the gate deck.
- Stock for the BSS138 or any other part was not checked.
- The armed state (finding 6) was simulated on round 4's circuit only, late in the review, and nobody has checked
  it but me. For round 3's R33 of 1 kΩ the by-hand margins are the smaller ones given there (about 20 mV at
  power-up, 60 mV on a dropout).
- Round 4's board was not reviewed. I read the gate-side part changes in its `design.py` (Q2, R8, R9, U20, U21) and
  nothing else of it.

## Data sheet numbers I re-read myself

| Part | What | Value |
|---|---|---|
| RP2350 (data sheet, appendix D.5.1) | E9: leakage, level, pull needed, reset behavior | about 120 µA, about 2.2 V, 8.2 kΩ or less, unaffected after reset |
| SN74LVC1G02 (TI) | V_IH, V_IL at 3-3.6 V; edge rate; input leakage | 2.0 V, 0.8 V; 10 ns/V; ±5 µA |
| SN74LVC1G175 (TI) | input leakage | ±1 µA |
| 74LVC1G123 (Nexperia) | edge rate; power-on reset | 1 ms/V; "power-on-reset on outputs" |
| 6N137 (Everlight) | maximum V_O, V_CC, I_O; V_OL; sink current; common-mode rows | 7 V, 7 V, 50 mA; 0.6 V at 13 mA; 48-50 mA typical at 25 °C (Fig. 3); 6N137 row blank |
| UCC27517 (TI) | start threshold; input thresholds; IN- pulled to VDD | 3.70 / 4.20 / 4.65 V; 2.2 V typical, 2.4 V maximum high, 1.0 V minimum, 1.2 V typical low; yes |
| BSS138 (onsemi) | threshold; pins | 0.8 / 1.3 / 1.5 V at 1 mA; 1 gate, 2 source, 3 drain |
| BSS138LT1G (onsemi, BSS138LT1/D rev. 15) | threshold; pins | 0.85 V minimum, 1.5 V maximum at 1 mA; 1 gate, 2 source, 3 drain |
| EL357N (Everlight) | typical turn-off time against load (Fig. 8, at 16 mA and 5 V) | about 30 µs at 1 kΩ, 0.09 ms at 10 kΩ, 0.4 ms at 100 kΩ |
| 6N137S-TA1-L (Lite-On, DS70-2008-0035 rev. D) | supply; low output; threshold current; pull-up | 2.7-3.6 V and 4.5-5.5 V; 0.6 V maximum at 13 mA; 5 mA maximum; 330 Ω to 4 kΩ |

## Files

| File | What it does | Output |
|---|---|---|
| [`cutsets.py`](cutsets.py) | Logic model: every single fault and pair, five circuit variants (8 min) | [`out/cutsets.json`](out/cutsets.json) |
| [`bridges.py`](bridges.py) | Bridges between the two channels, in the model | [`out/cross_channel_bridges.json`](out/cross_channel_bridges.json) |
| [`pairs.py`](pairs.py) | Model against round 3's SPICE results; seven pairs; Pico pins 10-11 | [`out/pairs.json`](out/pairs.json) |
| [`pico_corner.py`](pico_corner.py) | Pico pins 10-11 with the pad at its 12 mA limits, with the deck's thresholds on either side of the level (1 min) | [`out/pico_corner.json`](out/pico_corner.json) |
| [`one_gate.py`](one_gate.py) | Round 3 and the one-gate circuit side by side in SPICE | [`out/one_gate.json`](out/one_gate.json) |
| [`r51.py`](r51.py) | Open R51 or R52 against the Pico pad's state, and the fixes (15 min) | [`out/r51.json`](out/r51.json) |
| [`leaks.py`](leaks.py) | Leaky inputs and timing nodes | [`out/leaks.json`](out/leaks.json) |
| [`clamp.py`](clamp.py) | Clamp delay: pauses, short pulses, power-up, fixes | [`out/clamp.json`](out/clamp.json) |
| [`stop.py`](stop.py) | Laser-side supply lost with the gate on | [`out/stop.json`](out/stop.json) |
| [`supply.py`](supply.py) | Laser-side ramps, dips, stalls and +5V_L dropouts (8 min) | [`out/supply.json`](out/supply.json) |
| [`u27_bridge.py`](u27_bridge.py) | U27 pins 4-5 bridged | [`out/u27_bridge.json`](out/u27_bridge.json) |
| [`fixes_a1.py`](fixes_a1.py), [`check_fixes.py`](check_fixes.py) | The fixes as part-list edits, and round 3's deck run on them (7 min) | [`out/check_fixes.json`](out/check_fixes.json) |
| [`q2_margin.py`](q2_margin.py) | Finding 6's exact condition: Q2's threshold against U27's input thresholds (3 min) | [`out/q2_margin.json`](out/q2_margin.json) |
| [`opto_window.py`](opto_window.py) | Round 4's Q2 and isolators over the same supply cases and a +5V_L dropout, and the what-if on the isolators' outputs below their specified supply (5 min) | [`out/opto_window.json`](out/opto_window.json) |
| [`armed_supply.py`](armed_supply.py) | The same supply cases and +5V_L dropout on round 4's circuit, armed with no request (3 min) | [`out/armed_supply.json`](out/armed_supply.json) |
| [`led_chop.py`](led_chop.py) | U54 pins 1-2: the light the gate isolator's LED gets from a chopped drive, by a hand model (seconds) | [`out/led_chop.json`](out/led_chop.json) |
| [`numerics.py`](numerics.py) | The fault decks rerun unchanged, with every latch, Schmitt and timer state change checked against the part's pins. `python3 numerics.py` for round 3 (60 min), `python3 numerics.py rev-a` for the ordered board (50 min) | [`out/numerics.json`](out/numerics.json), [`out/numerics_rev_a.json`](out/numerics_rev_a.json) |
| [`fine_steps.py`](fine_steps.py) | The two changed verdicts again, with only the largest time step changed (12 min) | [`out/fine_steps.json`](out/fine_steps.json) |
| [`spice.py`](spice.py), [`scratch.py`](scratch.py) | ngspice helper; builds the scratch copy that round 3's scripts need | |

To rerun: ngspice 45 and numpy, then `python3 <script>` in this folder. The scripts that use round 3's deck copy
`kicad/`, `sim/` and `round3/` into a scratch folder under the system's temporary directory.
