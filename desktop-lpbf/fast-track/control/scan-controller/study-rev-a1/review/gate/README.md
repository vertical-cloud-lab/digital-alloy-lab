# Round 3 laser-gate circuit: review (trying to prove it unsafe)

Asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653). Work in progress: this file
is rewritten as the review goes on. Nothing in `round2/`, `round3/` or the ordered board's files is changed; fixes are
proposed here only.

"Simulated" below means ngspice with behavioral models (the repo's `faults_models.py`, or the models in the script
named). Nothing here is measured on a board.

## Early findings (2026-12-25, first two hours)

| # | Where | What goes wrong | How sure | Smallest fix |
|---|---|---|---|---|
| 1 | D12, C76 on NARM (`circuit_a1.py` lines 29-33) | After a pause longer than about 5 ms, C76 (100 nF at 5 V) has to be emptied through D12 into U21's open-collector output before NARM can fall. Channel B, and so the gate, turns on late: 11 µs with a 25 mA output, 17-32 µs at the 13 mA the 6N137 guarantees. A 10 µs pulse after a long pause is lost. Rev A has no such delay (0.1 µs) | Simulated (`clamp.py`, `out/clamp.json`); the 6N137's real sink current is the unknown | Put a 2N7002 in D12's place: gate on ARM_L, drain on CLAMP_G, source on GND_L. Delay back to 0.1 µs, U21 at 9-12 mA (simulated) |
| 2 | C76 to GND_L | At power-up of the laser side the clamp is open for 2-7 ms while the DAC is already powered (rev A closes it at once). AOUT stays at 0 V only because the DAC starts at zero scale | Simulated | Return C76 to +5V_L instead of GND_L: the clamp is closed from the first instant (simulated) |
| 3 | R51, R52 with R73, R74 | With R51 open, IN1 is held only by 1.1 MΩ twice. The Pico pad behind R73 (100 kΩ) has its pull-down on in reset and until firmware turns it off; that pull-down, or a pad stuck low, makes **both** channels read "O2 OK" with the analyzer in alarm: the gate stayed on for the whole O2 loss | Simulated (`r51.py`, `out/r51.json`) | A second 10 kΩ pull-up on IN1 and on IN2 (2 parts). With it an open R51 or R52 has no effect in any pad state (simulated) |
| 4 | U27 pins 4-5 bridged | Not "gate on with no request": with channel B off the output is 0 V. With channel B on, U27 oscillates at 20-35 MHz and GATE_OUT sits near 4.6 V whatever channel A says, so channel A is lost. U20's output pin sees 11.6 V | Simulated (`u27_bridge.py`) and by hand (period = 2 × 13 ns delay) | None on the board; a start-of-day test that asks for the gate with channel A held off would show it |

More to come: data sheets, common-cause faults, double faults, supply faults, and the answer to "is round 3 worth it".

## Files

| File | What it does |
|---|---|
| `spice.py` | runs an ngspice deck and reads the result |
| `scratch.py` | lays round 3's simulation out in a scratch folder as `study-rev-a1/README.md` describes, and imports it |
| `clamp.py` → `out/clamp.json` | the 0-10 V clamp delay: pauses, short pulses, corners, power-up, fix candidates |
| `u27_bridge.py` → `out/u27_bridge.json` | U27 pins 4 and 5 bridged |
| `r51.py` → `out/r51.json` | open R51 or R52 with the Pico's pad pulled down, up, low or not at all, and fix candidates |
