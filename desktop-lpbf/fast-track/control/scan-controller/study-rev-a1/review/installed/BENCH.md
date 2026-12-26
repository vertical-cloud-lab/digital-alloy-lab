# Bench list for the installed scan board

One page. Each line is something this review could only model. Do them in order: the bare board,
the box, the laser with its beam in the dump, then the machine. "Model" is what the
[installed review](README.md) predicts; a result outside the pass limit means the model is wrong
there, so stop and look. Items 5, 6 and 8 decide the questions this review could not close.

| # | Measure | With | Pass limit (model) |
|---|---|---|---|
| | **Bare board, powered from a lab supply** | | |
| 1 | Resistance and capacitance from `GND_L` (TP45) to MH2, MH3 and `GND` | Multimeter with a capacitance range | Rev A as ordered: open, above 20 MΩ, about 24 pF. With the tie fitted: 1 MΩ ± 5 %, 4 to 6 nF |
| 2 | Gate LED current: voltage across U20's and U21's series resistors, gate on | Multimeter | 7 to 12 mA (model 7.3 to 11.8) |
| 3 | Temperature of PS2, U20, U22 and C1 after 2 h at typical load, in the closed box, with the air 50 mm from the box | Four fine type K thermocouples taped on, one in the air | Rise over the air: PS2 31 K, U20 31 K, U22 36 K, C1 23 K, each within +5 K. Wall 7.5 K ± 2 K |
| | **In the box, before the laser** | | |
| 4 | Bonds: lid to body, DB-25 shell to wall, MH3 to wall, PE stud to the cabinet's PE bar | Multimeter, leads zeroed | Each under 0.1 Ω |
| 5 | Common-mode step on the laser side. **Fit the tie first** (4.7 nF 1 kV and 1 MΩ from J3 pin 2 to the hood's ground stud); without it the model says a discharge onto J3 can flash over the barrier. Board armed, gate off, J3 loaded with 4.7 kΩ. Discharge a piezo gas igniter (or an ESD gun at 4 kV) to the box, then to J3 pin 2, 20 times each | Igniter; 100 MHz scope on `GATE_OUT`, referenced to `GND_L`, floating or through a differential probe; single shot, trigger at 2 V | No pulse above 2 V lasting more than 0.5 µs, and the gate returns to 0 V. Then `GND_L` to `GND` still reads 1 MΩ |
| 6 | The same discharges to the lid, the hood, a gland nut and the USB plug's shell, with a spare host running | Igniter; the host's log | Permit latch stays set; the USB link may drop but must come back without a power cycle |
| 7 | DB-25 cable ring-out | Multimeter | Pins 1 to 6 and 14 to 19 one to one; no pin to shell; shell to shell under 1 Ω |
| | **With the laser, beam in the dump** | | |
| 8 | Shortest gate pulse that gives light. Drive the laser's gate input directly with single pulses of 1, 2, 5, 10, 20 and 50 µs at 5 V and at 12 V | Function generator; photodiode on the scope | **No light at 5 µs or less at 12 V** (model: about 5.4 µs). The longest upset from one standard pulse is 2.3 µs with no tie and none with the tie and a rated part. If light appears at 2 µs, boards without the tie must not drive this laser |
| 9 | Pulse train. Same input: 200 ns pulses at 2 MHz, 12 V, for 1 ms; then at 1 MHz | Function generator; photodiode | Record whether light appears. Model: 4.7 V mean at 2 MHz, just under the 5 V threshold; 1.3 V at 1 MHz |
| 10 | Laser connectors, before J3 is plugged: BNC shell to chassis, BNC center to shell, DA-15 analog common to chassis | Multimeter | Record all three. Center to shell above 500 Ω (IPG: 6 mA at 5 to 24 V). About 50 Ω means stop |
| 11 | Voltage from `GND_L` and from `GND_H` to the box, everything connected and on | Multimeter, AC and DC | Under 1 V. About 17 V AC on `GND_H` means the head's 0 V is earthed nowhere |
| 12 | The head, unpowered: its supply 0 V pins to its housing; its DIGITAL IN shell to its housing | Multimeter | Record. It decides where the ±15 V midpoint is bonded |
| | **In the machine** | | |
| 13 | Switching test. Laser key off, board armed, gate off. Switch each contactor, each valve, the heater relays and the chiller's pump relay 20 times | Scope on `GATE_OUT` as in item 5; the host's log | No trigger at 2 V. No permit drop. No USB reconnect |
| 14 | Vibration on the box lid with the chiller, pump, hopper motor and recoater running | A phone's accelerometer app is enough | Under 0.1 g. No strong line between 75 and 105 Hz |
| 15 | Current in the PE strap and in the USB cable | DC clamp meter with 10 mA resolution | Strap about 0.1 A (model 0.09 to 0.14 A with R37 at 0 Ω). USB under 20 mA |
| 16 | 24 V at TP1 while the heaters switch, on the supply that stands in | Scope, AC and DC | Between 20 and 28 V; ripple under 0.5 V peak to peak |
| 17 | Air temperature beside the box over a full build, chiller running | A logging thermometer | 35 °C or less (30 °C with the W5500 fitted or the lid covered) |
| 18 | Dust, after the first month | White swab across the box's floor | Clean. Gray means fit the lid gasket and re-check the openings |

**Before any of this, on the box that arrives:** measure the connector wall's thickness (expect 2.2
to 2.3 mm, not the box model's 3.4 mm) and the width between the middle bosses at the board's height,
before drilling anything ([fit report](fit/FIT.md)).

**Not on this list because the board's own bring-up checklist has them:** rail voltages, the gate
chain's timing, the watchdogs and the permit logic (`bring-up/CHECKLIST.md`).
