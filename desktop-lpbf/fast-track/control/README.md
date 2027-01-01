# FT-1 control: electrical I/O, interlocks, power, and the build supervisor

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), 2026-11-27. This folder is the
electrical and software side of the fast-track machine in [`../README.md`](../README.md): every signal and load, the
hard-wired safety chain, and a Python supervisor that runs a build on the real hardware or on a simulation of it.
Nothing has been bought, wired, powered, or reviewed by an electrician, BYU's Laser Safety Officer or EHS.

| File | What it is |
|---|---|
| [`io-list.csv`](io-list.csv) | 86 signals: device, signal, type, level, connector and pin, from, to, owner, status, source |
| [`power-budget.csv`](power-budget.csv) | every load with its supply, typical and maximum power, and the circuit totals |
| [`make_tables.py`](make_tables.py) | writes both CSVs from one source and checks the totals |
| [`diagrams/`](diagrams/) | `interlock-ladder`, `power-single-line`, `signal-flow` (PNG and SVG), drawn by [`draw.py`](diagrams/draw.py) with schemdraw |
| [`ftctl/`](ftctl/) | the supervisor package (below); [`ftctl/machine.py`](ftctl/machine.py) runs it on the machine (§16.4) |
| [`ports.example.toml`](ports.example.toml) | where each device is, for the commands on the machine (every one `"sim"` here) |
| [`pr505-commands.md`](pr505-commands.md) | a command for each of PR 505's 16 procedure steps |
| [`fault-campaign.md`](fault-campaign.md) | 12,000 simulated builds and 2,293 take-ups, with the lid, the E-stop, the link and K8 at random moments (§16.5) |
| [`tests/`](tests/) | pytest cases, all in simulation or against stand-ins for the hardware |
| [`out/dwell-study.csv`](out/dwell-study.csv) | layer period and argon use against the dwell band, plate-block conductance, absorptivity and block offset |
| [`img/sim-build-2mm.png`](img/sim-build-2mm.png) | one simulated 2 mm build from start-up to safe-to-open |
| [`scan-controller/`](scan-controller/) | the Pico 2 scan controller board that replaces the RTC4 and its PC (issue 551): KiCad, JLC files and prices, simulations, enclosure, video |

```bash
cd desktop-lpbf/fast-track/control
pip install -r requirements.txt
python -m ftctl simulate --layers 20          # simulated build of 20 layers of the process worker's scan program
python -m ftctl simulate --height 2           # a 2 mm build (67 layers), start-up to safe-to-open, in ~3 s
python -m ftctl simulate --layers 20 --fault o2_leak@layer5
python -m ftctl info                          # layers and planned RTC5 list times of the scan program
python -m ftctl interlock                     # contact-level check of the hard-wired chain
python -m ftctl study-dwell                   # out/dwell-study.csv
python -m ftctl plot --height 2               # img/sim-build-2mm.png
python -m ftctl envelope --signer "NAME" --actions power,speed --max-mode 2 --out env.json   # closed loop, §12
python -m ftctl simulate --layers 20 --envelope env.json   # the recipe checked against it before every layer
python -m ftctl run --ports ports.example.toml --dry-run   # §16.4: each device opened and checked, nothing switched on
python tests/fault_campaign.py --trials 2000 --seed 2 --jobs 4   # fault-campaign.md, about 5 min
python -m pytest -n 4 tests                   # about 8 min on 4 cores
python make_tables.py && python diagrams/draw.py
```

The scan program is the process worker's NPZ (`../process/out/build_first_coupons_15mm.npz`: 3 × 10 mm and 2 × 5 mm
cubes, 500 layers of 30 µm, ~514 vectors a layer, 250 W hatch at 1200 mm/s). Without it the tools use a synthetic
10 × 10 mm square.

## Short answer

- **The laser can only emit through hardware.** An Omron G9SE-201 safety relay takes the E-stop, the lid switch, the
  beam-tube switch, the key and four bimetal temperature switches on two channels, and its two outputs are the laser's
  two interlock loops. Software requests emission (EMON over RS-232, LASERON from the scan card) and can always stop
  it. A contact-level model of the chain, checked over 1,048,576 transitions (every combination of its 14 contacts,
  the two buttons, EMON and LASERON from every reachable state), never emits with a contact open, and none of 16
  single faults (a stuck contact, a welded output) leaves the beam on.
- **The supervisor runs the whole build** (purge → heat → home → arm → layer loop → cool → vent → safe to open), with
  33 fault codes, each tested to end in a safe stop or a hold, and one log on one time base (HDF5). Every device has a
  simulated backend, so the build runs on a laptop: a 2 mm build (67 layers) simulates in about 3 s, a 15 mm build
  (500 layers) in 13 s.
- **Simulated 2 mm build** ([figure](img/sim-build-2mm.png)): purge to 1000 ppm in 3.6 min, ready at 17.2 min (the
  heaters start once O₂ < 1 %), 67 layers in 34 min, cool to 60 °C in 47 min, vent to 19.5 % O₂ in 19 min:
  **1.95 h from start to safe-to-open**, 1.0 m³ of argon. The purge goes through the diffuser low on one wall with
  the nozzle off and the vent at the top open (`parts.csv` G9), as the purge CFD ran it: 3.1 min to 1000 ppm in
  the box, 3.4 min at the exhaust where the trace cell samples (`Gas.purge_mixing_factor`, fitted to it); the
  cell's 90 s of sampling sets the rest (issue 493; the study's 13-31 min came before the CFD).
- **Six findings change parts or numbers elsewhere in the study:**
  1. **The RTC5 cannot drive the 2003 hurrySCAN 25 on its own.** Its head connector speaks SL2-100 only; an XY2-100
     head needs SCANLAB's XY2-100 converter, which isn't in `parts.csv` (RTC5 manual Rev. 1.9 e, pp. 41-43).
     **Recommended: the used RTC4 PCIe ($400)**, which drives XY2-100 directly (§6). `ftctl` has backends for both.
     **Since issue 549 (2026-12-17) the main path is our own XY2-100 controller on a Raspberry Pi Pico 2, driven from
     the Pi 5, so no Windows PC.** The RTC4 card ($340) stays as returnable insurance ([`xy2-100/`](xy2-100/)).
  2. **The trace O₂ analyzer can't tell when the lid may open.** The Alpha Omega Series 3000's widest range is
     0-10,000 ppm, and its cell should not sit in air. Add a percent-range O₂ transmitter (4-20 mA = 0-25 %) on the
     exhaust and a 24 V valve that isolates the trace cell above 1.5 %. The analyzer has no pump and wants 0.1-1.5 psig;
     the box runs at 0.07-0.15 psig, so a sample pump may be needed.
  3. **The lid switch: one Omron D4NS-2CF, not two coded reed switches.** Omron's G9SE-201 documents cover
     direct-opening mechanical switches and Type 4 OSSD sensors, not reed-type coded switches. And with two lid
     switches in series, a stuck contact in either is masked every time the lid opens; with one, it is caught on the
     next opening (§2.2).
  4. **The plate's heat sets the build time.** The laser leaves ~56 W in the plate at the no-dwell rate, and the plate
     can pass only ~11 W to the block through the 0.1 mm argon gap at +5 K. The dwell then takes 80 % of every layer:
     30 s a layer, **4.2 h for 15 mm** (the study assumed 1.2-1.8 h for 10 mm). Running the well block 20 K below the
     plate during the build gives 11.8 s a layer and 1.6 h; the gap's radial clearance changes by ~9 µm (§7).
  5. **Cross-flow only when it is needed.** Dropping to a 5 L/min hold flow during dwells cuts the argon used while
     building a 15 mm part from 6.5 to 2.3 m³ (§7). It needs a second argon valve and a needle valve.
  6. **Back reflection** (Edison round 2's top risk) is STA bit 3 of the YLR status word and also pulls the laser's
     Error/Ready output low; the supervisor polls the first at 5 Hz while scanning and watches the second, and stops
     on either. Whether this unit has back-reflection protection is a question for IPG with the serial number.
- **Power:** the laser on its own 208/240 V, 15 A 2-pole circuit (label: 200-240 V, 10 A); everything else ~560 W
  typical and 15.2 A at most (peak load; only the heater supply is counted at its rated input, and the rated inputs
  sum to 24.6 A with the PC and monitor, see `pareto/controls/` and §13) on one 120 V 20 A circuit; the building-water loop's
  pump on any other receptacle with 5 A to spare, and a third circuit (C) only if Facilities refuses the loop (§3; #493). FT-1T3 (2026-12-09) put the heaters on a Mean Well HRP-600-24: the T3 bed's eight
  cartridges draw 16.7 A at 24 V, over the LRS-350-24's 14.6 A (`../analysis/out/fea/thermal_t3.md`).

![Simulated 2 mm build](img/sim-build-2mm.png)

*A simulated 2 mm build of the first-coupon program (`python -m ftctl plot`). Top: box O₂ from the percent sensor and
the trace cell, which samples only below 1.5 %. Middle: plate, block and box air. Bottom: where each layer's time
goes; the dwell is the plate shedding the laser's heat (§7).*

## 1. The supervisor (`ftctl`)

| Module | What it does |
|---|---|
| `supervisor.py` | start-up, layer loop, dwell and hold, end of build, fault checks at every poll, safe stop; the closed-loop release of each layer (§12) |
| `envelope.py` | the closed-loop envelope (signed, hashed, narrowed never widened), the planner's proposals and their check (§12) |
| `states.py` | the 19 states (HELD added for issue 490, §14.1) and the only transitions allowed between them |
| `faults.py` | the 33 fault codes with how each is detected, what the supervisor does, and what acts without it |
| `config.py` | every parameter with its source or "estimate" |
| `scanprog.py` | reads the process worker's NPZ; RTC5 list timing (10 µs clock, delays) per layer |
| `logger.py` | events as JSON lines while running; samples, layers, events, markers and the `/control` record in one HDF5 at the end |
| `clock.py` | the single time base: `RealClock` (PC monotonic) or `SimClock` |
| `interlock.py` | the contact-level model of the hard-wired chain and its exhaustive check |
| `commission.py` | first light, hot piston test, dose-and-spread test, daily chain proof test |
| `studies.py`, `plots.py` | the dwell study and the build figure |
| `hw/interfaces.py` | the small interfaces: `ScanCard`, `Laser`, `Axis`, `HeaterZone`, `IoNode`, `Camera` |
| `hw/sim.py` | the simulated machine: gas, heat, stages, safety chain, laser, scan card |
| `hw/rtc5.py` | SCANLAB RTC5 through `RTC5DLLx64.dll` with ctypes: 40 functions with argument types and units from the manual |
| `hw/rtc4.py` | SCANLAB RTC4: the same card interface with the RTC4's differences |
| `hw/xy2.py` | our Pico 2 XY2-100 controller over USB (issue 549): the same card interface, and a fake controller that runs the list rules of [`xy2-100/PROTOCOL.md`](xy2-100/PROTOCOL.md) |
| `fieldcal.py` | field correction without correXion: the calibration grid, the fit and the controller's correction table ([`xy2-100/calibration.md`](xy2-100/calibration.md)) |
| `hw/ipg.py` | IPG YLR over RS-232: EMON/EMOFF, STA decoding, configuration |
| `hw/zaber.py` | both Zaber stages through `zaber-motion` |
| `hw/pinode.py` | the Raspberry Pi 5 I/O node: gpiozero relays and inputs, MCC 134/128, SOLO PIDs over Modbus, a JSON-lines link to the PC and a 5 s watchdog |

### 1.1 The sequence

- **Start-up.** Argon on: 20 L/min through the purge diffuser low on one wall, with the nozzle off and the vent at the
  top of the door open (`parts.csv` G9; the fast-track README §3.4), until the box is under 1000 ppm; then the vent is
  closed and the nozzle's ~27 L/min takes over. How the argon is switched from the diffuser to the nozzle isn't drawn
  yet (G9 is not designed in detail). The trace cell's sample valve opens once the percent sensor reads < 1.5 %. The
  heaters start below 1 % O₂. The purge ends below 1000 ppm, but only once the cell has sampled for `trace_settle_s`
  (90 s): a cell left sealed in argon since the last vent reads low until the box's gas reaches it. A cell that opens
  on a purge from air must also have risen toward its range by then. One that never rose isn't seeing the box (its
  valve, its relay or its line): that is O2_HIGH, as a lost signal is. Plate and block must then hold 200 ± 3 °C for
  60 s.
  The stages home hot, so the piston's zero is at its working temperature. The operator closes the chain (SAFETY
  RESET) and starts the laser's supply (LASER START); the supervisor sends `EEC EMOD DGM DLE ABF` and `EMON`.
  Before any of it, the whole recipe is checked against the state's scan field (§1.5) and, if one is signed, the
  envelope (§12): a recipe outside either stops the build before anything moves, heats or flows.
- **Each layer** (the study's order, §3.3):
  - preflight: O₂ < 1000 ppm and box air < 45 °C, else HOLD;
  - return the hopper-blade over the scanned layer (vibrator off), step the plate down 30 µm, spread forward with the
    vibrator pulsed: on at the left park, braked `dose_s` later (0.15 s on the T3), so the cord crosses the plate
    with the hopper quiet (§1.5). On the Ø40 and Ø25 beds the hopper doses parked (#413): the pulse (0.11 s on the
    Ø40) with the stage at the left park, the brake, `choke_s` (0.24 s) more while the heap under the slit chokes
    it, then the stroke with the vibrator off;
  - camera ('powder');
  - dwell if the plate is above 205 °C;
  - the list as released, checked against the scan field again just before it is loaded;
  - the layer's RTC5 list; O₂, the laser's STA word and the head status are polled while it runs;
  - camera ('scanned'), log the layer, dwell again if needed.
- **End of a build.** EMOFF, heaters off, argon at the hold flow until the plate is < 60 °C. Then argon off, trace cell
  isolated, air in through the inlet filter at ~10 L/min until the percent sensor reads ≥ 19.5 % (NIST AMMT's rule),
  then SAFE TO OPEN.
- **Without the percent sensor** (`Gas.pct_fitted` False, `--no-pct`; issue 544). The $35,000 plan defers the
  percent sensor (G6) until after the first coupons, so FT-1 as bought runs this way:
  - its open 4-20 mA channel isn't a lost signal;
  - the trace cell opens 103 s into the purge, when even the diffuser's displacement purge leaves the box at the top
    of the cell's range, and it must then read at least 2,000 ppm or the run stops with O2_HIGH (a working cell
    sealed in argon reads about 5,600 ppm);
  - the heaters and the tall module's flush wait for the cell's settled, in-range reading;
  - the vent runs a fixed 28 min (`Gas.timed_vent_s`) and then gives SAFE TO OPEN.

  The cost: on a purge that mixes rather than displaces, the cell may see 5-13 % for a few minutes (about 6 min
  above 2 % on the recirculating loop's simulated purge, so fit G6 with the loop)
  ([`build-modules/README.md`](../build-modules/README.md#ftctl-changes-for-a-swap-done-tested)). Tests:
  `tests/test_no_pct.py`.
- **Safe stop**, on any fault, in this order: `stop_execution`, EMOFF, both stages stopped where they are (a person may
  be at the lid), vibrator off, heaters off (K1 dropped), argon kept flowing unless the room's O₂ is low. The layer in
  progress is logged incomplete.
- **The lid and the E-stop count before the laser is armed too** (the Dec 26 controls audit, C-38). An open lid is a
  fault from the purge to the end of the build, and in any stage move outside a build (`Supervisor.move` asks before
  it commands the stage, and stops it if the lid opens on the way). The log names the lid. An E-stop has no input of
  its own on this I/O list: it shows as the heater contactor off while heat is commanded, or, in a stage move begun
  with the safety chain closed, as the chain opening (the E-stop is in the chain and the G9SE holds it open). **With
  the heaters off and the laser not armed, an E-stop is seen only if it is pressed while a stage is on its way in a
  move begun with the chain closed.** Pressed with the chain already open (never reset, or the key off), or while
  the stages rest between two strokes (a person weighing the cup in `dose_spread_test`: the next strokes run), it is
  not seen until `ESTOP_OK` is wired (PR 510; the check reads it when it is there) or the stages' 48 V goes through
  the E-stop (decision 15). In the cooldown and the vent the heaters are off and no stage is commanded, so an open
  lid is logged as a warning and the gas sequence runs on. `commission.chain_proof_test` opens both on purpose and is
  exempt; it switches the heaters off first.
- **Wherever the fault is caught** (Dec 30 recheck of C-38, `audit-dec26/recheck/c38-recheck.md` on PR 294's branch):
  the lid and E-stop check stops both stages, the vibrator and the heaters before it raises, so a person's own
  `Supervisor.move` from a shell stops them too. Each `commission.py` routine runs `safe_stop` on any fault or
  exception before passing it on, as `run()` does, and the hot piston test counts only a STAGE_FAULT as a stall (it
  used to take a lid fault for one, report a margin and leave the heaters on).
- **Three more, from the Dec 31 check** (`audit-dec26/recheck/c38-fable-check.md` on PR 669's branch):
  `heaters(False)` drops `HEAT_EN` first and then tells each controller on its own (with the plate's SOLO not
  answering, a lid fault used to leave `HEAT_EN` on and both loops running); an open lid stops any stage that is
  moving, whoever started it (a cold homing sent straight to the axes used to run on with a warning); and the proof
  test switches the heaters off before the lid is opened in it.

### 1.2 Faults (each has a test in `tests/test_faults.py`, the loop's in `tests/test_loop.py`)

| Code | Detected by | The hardware acts on its own |
|---|---|---|
| INTERLOCK_OPEN | while armed: G9SE status output low. Armed or not, from the purge to the end of the build and in any stage move: the lid's own input low (LID_CLOSED), or the heater contactor off with heat commanded (K1_ON: the E-stop's third contact); and in a stage move begun with the chain closed, the chain opening. Tests in `tests/test_unarmed_stops.py` | the G9SE opens both laser loops; K3 pulls the RTC5's /STOP low. Nothing in hardware stops the stages: neither the lid nor the E-stop removes their 48 V |
| LASER_FAULT | Error/Ready low; STA bits 1, 6, 19, 24, 25, 29, 30, 31; supply dropped with the chain closed | the laser's own protection |
| BACK_REFLECTION | STA bit 3, polled at 5 Hz while scanning, and read once before arming: the supervisor won't arm on a standing alarm (issue 451) | the laser, if it has the protection |
| SCANNER_FAULT | head PowerOK or TempOK lost (`get_head_status`); or the Pico 2 controller's HEAD_STATUS fault or HEAD refusal | RTC5: `set_laser_control` bits 16, 17, 19, 20, 28 suppress LASERON and stop the list |
| COOLING_FAULT | scan head water flow switch open | - |
| DOOR_SIGN_DARK | only with the optional lit door sign fitted (`Config.door_sign = True`): its interlock relay (SIGN_LIT) open while SAFETY_OK is high: refuses to arm, or stops the build (#412) | - (the sign warns; the chain doesn't depend on it) |
| RTC_ERROR | `get_last_error` ≠ 0, or a list running > 1 s past its plan; or a refusal or latched fault of the Pico 2 controller with no code of its own, named in the message (`xy2-100/README.md` §5.4) | - |
| O2_HIGH | O₂ > 1500 ppm during a scan, or with the loop's blower on after the purge (#426), or a box O₂ signal lost (4-20 mA < 3.6 mA), or a trace cell that never rose after its valve opened in the purge (§1.1) | - |
| O2_TIMEOUT | the purge, or a hold, does not get under 1000 ppm in time | - |
| ROOM_O2_LOW | the room monitor's relay, its 4-20 mA below 19.5 %, or that signal lost | the OX-6 relay drops K4, which closes both argon valves (and stops the loop's blower, if fitted) |
| STAGE_FAULT | Zaber flags F* (FS stalled, FD, FE, FT, FQ, FM, FV, FF ...), a move overrunning its plan, or a position error > 0.05 mm | - |
| TC_OPEN | any thermocouple open (SOLO 0x8002-0x8007, MCC 134 -9999) | the SOLO's sensor-break action turns its SSR off |
| PLATE_OVERTEMP | plate or block > 225 °C | the CN708 opens K2 at 240 °C (latching) |
| LIMIT_TRIPPED | K2 open | K2 is already open |
| HEAT_TIMEOUT, DWELL_TIMEOUT | not at temperature in 45 min; plate above the band for 10 min | - |
| WINDOW_HOT | window ring > 65 °C, warning at 55 °C (a fouled cover slide, Edison round 2) | bimetal switches at 75 °C open the chain |
| STRAY_BEAM | beam tube > 60 °C | the same switches |
| BOX_AIR_HOT | box air > 50 °C (the stages' rating); hold above 45 °C | - |
| IO_LINK_LOST | the Pi doesn't answer for 2 s | the Pi's watchdog drops HEAT_EN, the vibrator, the LEDs and the loop's blower after 5 s |
| OPERATOR_STOP, INTERNAL_ERROR | stop request; an exception in a driver | - |
| ENVELOPE | the recipe, or a layer's list with the accepted closed-loop changes, outside the signed envelope (§12; tested in `tests/test_envelope.py`) | the enable relay's NC contacts give the laser the recipe; the power ceiling clamp |
| GAS_FLOW_LOST | the loop only (§1.6): the nozzle's flow switch (LOOP_FLOW_OK) or the box pressure switch (BOX_P_OK, +2 mbar) open for 1 s while armed, or for 60 s in the purge (the blower feeds the trace O₂ sample, and it can't start until the argon has the box over +2 mbar), from 5 s after the blower starts; a warning otherwise | BOX_P_OK and K4 are in the blower relay's coil: a box that can't hold +2 mbar, or a room O₂ alarm, stops the blower |
| FIELD_LIMIT | a vector of the recipe (before the purge), or of a layer's list as released (before it is loaded), outside the state's scan field or its bed (§1.5; tested in `tests/test_dose_field.py`); or a layer whose list the Pico 2 controller's rules refuse | a beam on an aperture's edge heats the window ring or the beam tube: WINDOW_HOT, STRAY_BEAM and the 75 °C switches |
| BR_RULE | a vector of the recipe (before the purge), or of a layer as released, breaking a back-reflection rule: within 15 mm of the lens axis, or marked slower than 100 mm/s (a parked beam); outward hatch too, if `BackReflection.direction` is `"enforce"` (with the default `"inward"` the supervisor turns the hatch first) (§1.5; tested in `tests/test_backref.py`) | the laser's back-reflection protection, if it has it |
| DEW_POINT | at arming and on resume: the room's dew point (SHT45 on the Pi, io-list W-03) within 2 K of the cooling water's supply, or the SHT45 silent; a warning while armed (§14.6) | - (the loop SOLO's low alarm opens K6 if the supply itself falls; the TEYU chiller has its own alarms) |
| STROKE_LOAD | a stroke's load over its stop limit: the stage's following error (Zaber `encoder.pos.error`), or the screw piston's encoder alarm or scale error; a warning at the lower limit or on a jump over the build's baseline (§14.3) | the stage's own stall detection (STAGE_FAULT), or the closed-loop driver's position-error alarm |
| SPREAD_CHECK | the layer camera's frame of a fresh spread shows bumps or bare patches over the limits after one re-spread; only with the camera fitted (a `later` item under the $35,000 cap, §14.4) | - |
| POWER_LOST | the UPS's on-battery signal (NUT's OB flag, or the relay card's contact, io-list U-01): mains is gone (§14.2) | the laser, the pump and the heater supply are off the UPS, so emission and heating stop |
| HOLD_TIMEOUT | a held build not resumed within 10 h (§14.1) | - |
| OPERATOR_HOLD | a person asks for a hold between layers, for an argon cylinder change or a look at the bed (§14.1) | - |
| MODULE_MISMATCH | before the purge (issue 544, `ftctl/modules.py`): the build module's ID resistor (MCC 128 channel 7) names another module than the recipe's bed, reads open or no known value, or reads nothing on the BYU screw drive; or the recipe is taller than the module builds (tested in `tests/test_modules.py`) | each plate's own stroke: driven past it, the plate lands on its port plate and the closed-loop driver's position alarm stops the motor |

The simulation caught one design error: the window ring's software fault was first set at 80 °C, above the 70 °C of its
bimetal switch, so the hardware tripped first. Now software warns at 55 °C and stops at 65 °C, and the switches open at
75 °C as the backstop.

### 1.3 Backends and what checks them

| Device | Simulated | Real backend | Checked against |
|---|---|---|---|
| Scan card | list runs for its planned time; layer markers | `Rtc5Scan` / `Rtc4Scan` (ctypes); `Xy2Scan` (pyserial, issue 549) | a fake DLL that records every call: call order, units (scanner delays in 10 µs, laser delays in 0.5 µs or 1 µs plus the converter's 10 µs, speeds in bits/ms), every coordinate inside ±524,287 (RTC5) or ±32,767 (RTC4), power 250 W → 2559 (12-bit) or 639 (10-bit) |
| Laser | supply, EMON, STA bits, injected faults | `IpgYlr` (pyserial) | a fake port answering as the guide's examples (`STA: 4100` → emission on, modulation enabled) |
| Stages | trapezoidal moves, stall when thrust × current < load | `ZaberAxis` (zaber-motion 10.3.1) | a fake axis; units and flags checked against zaber-motion's own enums (its mock connection cannot move devices) |
| PID zones | PI control on lagged thermocouples, sensor-break action | `SoloPid` (minimalmodbus) | a fake instrument: PV 0x1000, SV 0x1001 in 0.1 °C, error codes |
| Pi I/O node | outputs, inputs, temperatures, analog | `PiIoNode` + `RemoteIoNode` over TCP | gpiozero's `MockFactory` pins, a real TCP link on localhost, the watchdog dropping HEAT_EN |

`Xy2Scan` is checked against `FakeXy2Device`, which speaks the controller's protocol byte for byte (COBS, CRC-32,
two lists, the host watchdog) and runs each list frame by frame, with the same coordinates as `Rtc4Scan`
(`tests/test_xy2.py`).

Not run against real hardware or real DLLs: the RTC DLLs are Windows-only and not on this runner, the XY2-100
controller's firmware has not run on a Pico, and nothing has been bought.

### 1.4 One time base

![Signal flow](diagrams/signal-flow.png)

- **The supervisor** stamps every record with the PC's monotonic clock (t = 0 at start).
- **The scan card** raises DIGITAL OUT1 (LASER pin 12) for the length of each layer's list and records LASERON, X, Y
  and ANALOG OUT1 every 10 µs with `set_trigger4` (up to 2¹⁹ samples a channel: 5.2 s, against ~3.2 s lists).
- **The recorder** (PicoScope 4824A, 8 channels on one sample clock) records the photodiode, the AE sensor, LASERON,
  the layer marker and the laser's power monitor. The marker's rising edge ties each recording to a layer, and the
  LASERON edges tie it to each vector of the card's own trace.
- **Slow signals** are read from the Pi at 20 Hz and stamped on the PC when they arrive.
- The supervisor's acquisition code for the PicoScope is written (`hw/picoscope.py`, §14.5) but has not run on a scope.

**Edison's "position-synchronous output" is not what the RTC5 offers.** The RTC5's *output synchronization* (manual
p. 149) locks the galvo motion to the pulses of a free-running *pulsed* laser on DIGITAL IN1 (50 kHz-6.4 MHz), which a
CW YLR doesn't have. Position-dependent laser control (p. 140) exists, but nothing here needs it: the marker and
LASERON give the time base.

### 1.5 The scan field and the hopper's pulse (#363)

**The scan field.** #357 found that each state's apertures pass a different field, so the card gets a limit per
state and bed (`config.ScanField`, `config.FIELDS`, checked in `field.py`). Two limits, both on every vector's ends:
the largest round field, centred on the bed's field, that every aperture passes over the process worker's range of
pivot heights (`cad/ft_checks.py` `field_limits()` on #363's merged model), and the bed itself, so a recipe for a
bigger bed is refused.

| State, bed | Round field | Set by | Bed |
|---|---|---|---|
| S2 | Ø62.1 about (0, 0) | S2's calibration grid. It was sized for the EKSMA dump's Ø66.3 mouth; that dump was not bought, and the Kentek's lens takes only a circle of 1 mm or less on its center, which is the power check's own limit to set (audit 1 C-08c) | none |
| FT-0, Ø40 | Ø106 about (0, 0) | the cover-slide holder, Ø92 | Ø39.8 |
| FT-1, T3 | Ø120.3 about (0, 8.5) | the cover-slide holder, Ø92 | the three blanks: x −52..52, y −14..31 |
| FT-1, Ø40 | Ø106 about (0, 0) | the cover-slide holder, Ø92 | Ø39.8 |
| FT-1, Ø25 | Ø106 about (0, 0) | the cover-slide holder, Ø92 | Ø24.8 |
| FT-1V, Ø40 | Ø49 about (0, 0) | the cover-slide holder, Ø44 | Ø39.8 |

The limits are in the scan program's frame: `cad/ft_model.py`'s machine frame at the bed's top face (origin at the
substrate's top centre, +X recoat, +Y back). The card's field coordinates differ by `Scan`'s offsets (field y =
machine y + 30 mm, the lens axis sitting 30 mm toward −Y), which the check doesn't apply: the limits were computed in
the machine frame with the lens axis where the CAD puts it. At the CAD's pivot alone the fields are a little larger
(S2 62.2, FT-0 and the Ø40/Ø25 108.3, T3 125.3, FT-1V 54.6). Every field passes its bed. S1 has no field: nothing
there is meant to be marked. `python -m ftctl simulate --state FT-1 --bed t3` runs a state's field, parks and pulse.

**Back-reflection rules (issue 451).** The second back-reflection study
([`../../analysis/optics/back-reflection/README.md`](../../analysis/optics/back-reflection/README.md) §10) put numbers on
what a recipe can do to the fiber, and `backref.py` checks the recipe for them next to the field check: on the whole
recipe before the purge, and on each layer as released. The lens axis is where `Scan`'s offsets put it, (0, −30).

| Rule (`config.BackReflection`) | Default | Why (watts into the fiber at 400 W, from the study) |
|---|---|---|
| keep-out about the lens axis, along each vector's whole length | `r_min_mm` 15 | near the axis the plate and the melt pool face the lens: 276 W from a polished plate on the axis, up to 167 W from a smooth melt pool, 11–57 W from the pool at 0–12 mm even with the hatch rule. The T3 blanks start at 16 mm and the Ø40's Ø30 build area at 15 mm, so neither loses anything |
| no parked beam: marks slower than this are refused | `min_speed_mm_s` 100 | a still beam digs a symmetric keyhole, an ideal cat's eye that returns 40–150 W; a keyhole leaning 5° or more returns 0.02–0.55 W. The floor is an estimate |
| hatch scanned toward the lens axis: at least 90° from straight outward | `direction` "inward" | a melt pool's front wall leans its normal back against the scan; scanning outward, it can face the lens. Over the T3 blanks that is up to 29 W into the core, 32 W into the cladding and 212 W onto the collimator's housing; at 90° or more from outward, 4.1 W, 16 W and 58 W for a smooth pool (uncoated slide). A rippled pool gives the same core return within the noise and up to 20 W into the cladding (issue 451, back reflection §10.4). "inward" (the default) turns the recipe's hatch toward the axis as it is loaded (`backref.inward_program`: each hatch vector reversed, or split at the point nearest the axis; the melted area is the same, only the jumps change) and logs how many vectors it turned. It then refuses anything that still breaks the rule. "enforce" refuses outward hatch without changing it, "warn" only logs it, and "off" skips the check. Contours are exempt (a closed loop points outward somewhere). Every committed build program passes once turned; without the turn, every layer of them breaks the rule |
| power cap on the bare-plate layers | `bare_max_W` None (off) | every return scales with the power; the commissioning ramp starts at 50 W (§8) |

`commission.focus_ladder` now marks its lines toward the axis's side (from x0 + 5 back to x0), and `arm()` reads STA
once before EMON and refuses to arm with bit 3 set.

**The hopper's pulse.** #355's DEM found the hopper lays ~25× a layer with the vibrator on for the whole stroke
([`powder-deposit.md`](../../powder-deposit.md) section 8). The supervisor now switches it on at the left park,
starts the stage `dose_lead_s` (0.05 s) later, and switches it off `dose_s` after it went on, as a one-shot inside the
move's wait (`Supervisor.spread`, `after`); the wait wakes for it, so the brake isn't rounded up to the 50 ms poll.
`dose_s` is per bed (`config.DOSE_S`): 0.15 s on the T3 (0.60 g a stroke, 2.0× a layer; ~0.25 s for a plate well
filled with parts). `dose_s = None` keeps the vibrator on for the stroke (bench check 2). Each layer's on-time is
logged (`vibrator_s`).

**Parked dosing on the Ø40 and Ø25 (#413).** Until #413 the Ø40's hopper (MK-08) had a 3.0 mm slot, which kept
leaking at 78 mg/mm/s after the brake: ~6 g a stroke, ~120 layers' worth at 30 µm. MK-08 is now re-cut to the T3's
outlet, a 1.5 mm slit with its lips 1.0 mm up. With the hopper parked, the slit lets out 1.4 mg per mm of slit in a
0.06 s pulse, 2.0 in 0.11 s and 3.0 in 0.3 s, and then the heap under it chokes it (issue 388's DEM). Moving off with
the vibrator on would drag a sheet out of the slit instead. So `config.CHOKE_S` sets, per bed, how long the stage waits
at the park after the brake: with it set, `Supervisor.spread` switches the vibrator on at the left park, brakes it
`dose_s` later, waits `choke_s` more, and only then starts the stroke, with the vibrator off. The supervisor checks the
vibrator is off before the hopper leaves the park and faults if it isn't. In the DEM of the whole parked sequence
(#413), the Ø40's 0.11 s gives the base AlSi10Mg lot «AL_BASE_G» g a stroke, «AL_BASE_LAYERS» layers' worth at 30 µm,
and three AlSi10Mg lots «AL_LAYERS» between them; the Ø25's outlet is 30 mm behind its inserts, so 0.06 s gives it
«AL_D25_LAYERS» layers' worth (an estimate from the same run). 316L runs free through the slit (below). The T3 keeps
the moving pulse (`choke_s` None). The runs are in
[`../analysis/out/configurations/README.md`](../analysis/out/configurations/README.md) (§5, powder).

**Set the pulse per lot on the bench** (§8): `commission.dose_calibration` weighs the dose at several pulse lengths
(0, 0.03, 0.06, 0.11, 0.16 and 0.25 s, three strokes each) with the plate level with the well top, so the whole dose
reaches the overflow cup. The pulse for the target, 2 layers' worth by default (`commission.layer_mass_g`: 0.050 g a
30 µm layer on the Ø40 in AlSi10Mg, 0.147 g in 316L), is interpolated between the two pulses whose doses bracket it,
because the dose flattens as the pulse grows. By the DEM, the base AlSi10Mg lot needs about 0.11 s. The strokes
with no pulse measure what the lot lets out on its own: more than half a layer's worth means the lot runs free through
the slit, and the pulse can't set its dose. By the DEM 316L does: with the vibrator off it pours through the 1.5 mm
slit until its own heap chokes it, and the stroke drags out more, about 4.5 layers' worth a stroke whatever the pulse.
Then fit the shutter (`parts.csv` M3s). Put the pulse in `DOSE_S`, then confirm it with bench check 3
(`commission.dose_spread_test`, 20 strokes, CV < 15 %).

**The brake is wiring.** Put the motor between the VIBRATOR relay's common contact and 0 V, with +12 V on the
normally-open contact and 0 V on the normally-closed one. Energized, the motor runs; released, the NC contact shorts it,
and its own back-EMF stops it in 0.09 s instead of the 0.46 s it takes to coast. That needs a changeover (SPDT) relay
on GPIO 24 (`io-list.csv` G-09, P-03); an H-bridge in brake mode does the same.

### 1.6 The recirculating loop, and low flow between scans (#426)

Both are off by default. FT-1 is drawn once-through and the first print runs that way. The sizing, the CFD, the
prices and the option table are in [`../analysis/argon/`](../analysis/argon/README.md).

**Low flow between scans, once-through** (`Config.argon_low_between_scans`). Today the main flow runs through every
recoat, and the supervisor drops to ARGON_LOW only in a thermal dwell. `fast_track.py`'s argon count assumes the flow
is low whenever the laser is off. With the switch on, the main flow stays on `scan_hold_s` (0.3 s) after each scan for
the plume. It drops to ARGON_LOW through the recoat and is back `layer_settle_s` (0.5 s) before the next scan. At
110 L/min on the T3 that is about 3 std m³ a build less (20.2-20.7 against 23.3-23.8, row H of the option table). The
0.3 and 0.5 s are estimates, so turn it on only after a bench test (an anemometer at the bed while the supervisor
switches) shows the sheet is back within `layer_settle_s`. If O₂ passes the start threshold between scans, the hold
turns the main flow back on: on the low flow alone, a leaky box may never get back under it.

**The loop** (`Config().with_loop()`, which sets `Gas.loop` and adds the loop's 6.7 L to the purged volume). A blower
moves the gas round: box, collector, settling trap, HEPA, vent tee, cooler, blower, check valve, dryer, guard filter,
nozzle. The vent's
check valve after the HEPA (+5 mbar to the hood) sets the loop's pressure. The blower's inlet sits at about +4.6 mbar
and the box at +13 mbar, so every joint leaks argon out, not air in. The two argon valves change jobs:

- **ARGON**, with its flowmeter at the purge flow, does the purge (the blower runs from the start, to stir the loop's
  gas in), then works as the boost. After the purge the supervisor opens it when O₂ passes `boost_on_ppm` (100) and
  shuts it below `boost_off_ppm` (70). It only does this while the trace cell samples. Each state holds at least
  `boost_min_s` (30 s), so a lagging or noisy reading can't make it chatter. If the boost runs past `boost_warn_s`
  (300 s), the supervisor logs BOOST_LONG, which points to a leak or a failing cell. The purge's own flow, carried on
  down to 70 ppm, gets as long again as the purge took. These came from Edison's review of the loop
  (`analysis/argon/README.md` §3.6). It is a warning only: the O₂ interlock doesn't change.
- **ARGON_LOW**'s needle valve is the bleed. Set at `bleed_Lpm` (2 L/min), it runs all the time after the purge. It
  holds 9-48 ppm O₂ (a tight box to the worst gap in `loop.py`'s leak budget). On its own it would leave the powder's
  water at 32-117 ppm, a −42 to −53 °C frost point. The dryer, a 3A molecular-sieve column on the blower's outlet,
  takes that to 2-3 ppm. A dew-point transmitter on the sample line shows it (io-list G-13, MCC 128 ch 5,
  `h2o_fp_C` in the log). While armed, a frost point over `h2o_warn_fp_C` (−62 °C, about 10 ppm) logs H2O_HIGH. It
  is a warning, not an interlock, until A/B builds set a limit. The O₂ start (1000 ppm) and trip (1500 ppm)
  thresholds don't change.
- **BLOWER** is a ninth relay output (`io-list.csv` G-10). The Pi has no pin left for it since GPIO 6 took LIMIT_OK
  (the pin map in §4), so fitting the loop needs a relay output from elsewhere first. Its coil is fed through K4's
  NO1, like the argon valves, and through the box pressure switch (G-12). So the room O₂ alarm stops it, and so does a
  box that can't hold +2 mbar (a hose off, the lid open), without the Pi. With no GPIO left, the two switches reach
  spare MCC 128 channels through 33k/10k dividers: LOOP_FLOW_OK (G-11, the nozzle's differential pressure) on
  channel 3, and BOX_P_OK on channel 4, tapped after K4 and the switch.

**What fails safe.** GAS_FLOW_LOST (§1.2) stops the laser if the flow or the box pressure is lost while armed.
The trace O₂ sample is taken from the blower's outlet and returned to its inlet, so the cell sees the box only while
the blower runs. A blower that won't run in the purge is therefore GAS_FLOW_LOST too, after `purge_flow_wait_s`
(60 s), since the purge could never be confirmed; the wait covers the blower starting only once the argon has the
box over +2 mbar. With the laser off after the purge (heating, homing, the cool-down), a lost flow is a LOOP_FLOW
warning. The cell's reading is then frozen, so the make-up shuts the boost and rests on the bleed until the flow
is back. After the purge, O₂ over the 1500 ppm trip with the blower on is O2_HIGH whether or
not the laser is scanning. That catches a hose off on the blower's suction side: the box stays above +2 mbar and the
nozzle's flow holds, so neither switch sees it, while the blower pumps room air over the bed.

The safe stop turns the blower and the make-up control off. After the purge it also shuts the boost and leaves the
bleed on, so the box rests under argon at the vent's +5 mbar: no flow over the bed, but nothing hot is in air. Before
the purge and during the vent, it leaves the valves as they are, as once-through does. The make-up's flag is cleared
only after the valves are written, so if a write fails, the safe stop still shuts the boost. The loop ends in the
same rest when a build stops without the vent, and the Pi's watchdog drops the blower along with HEAT_EN. The blower
and the make-up run through the cool-down, so O₂ is still measured and held until the vent. The vent stops the
blower first, so the room's damp air isn't pumped through the dryer. A room O₂ alarm stops the blower and both argon
valves in hardware, as before. The passive relief, the room monitor and the O₂ thresholds and trip are unchanged.
The purge gained only checks that the trace cell is seeing the box (§1.1).

The sim checks each case in `tests/test_loop.py`:
- a blower that dies mid-build, in the purge or before arming, one that starts late in the purge, a blocked loop,
  and a hose off (which stops the blower before the supervisor acts);
- air drawn in on the blower's suction side (`--fault suction`);
- the room alarm;
- a fault before the purge, a failed write at the vent, and one as the loop goes to rest;
- the cool-down, and the loop's flow lost in it;
- the bleed-only and boost behavior, and the boost's hold and warning;
- a spent dryer (H2O_HIGH);
- in both modes: a trace cell sealed in argon since the last vent, one whose valve sticks shut, and the settle
  against a box just over the start threshold;
- once-through, a hold on low flow.

The once-through rows of the option table remain the fallback. The purge's argon doesn't need the blower, but its
end does, since the blower feeds the trace O₂ sample.

## 2. Interlocks

![24 V control ladder](diagrams/interlock-ladder.png)

### 2.1 The chain

- **G9SE-201** (24 VDC, 3 W):
  - inputs: T11-T12 and T21-T22, one per channel, each a series of E-stop, lid, beam tube, key and two temperature
    switches;
  - manual reset: T31-T32 through the SAFETY RESET button;
  - outputs: 13-14 and 23-24 (30 VDC, 5 A) into the laser's loops, pins 1-4 and 2-3 in IPG's 24-pin guide;
  - X1 (PNP, 100 mA) to the Pi's SAFETY_OK input and to relay K3, whose NC contact pulls the RTC5's /STOP low when
    the chain opens.

  Outputs drop within 15 ms; the laser removes diode power within 500 ms (IPG guide). A mismatch between the channels
  latches until both open (Omron instruction sheet).
- **Heaters:** K1 (E-stop third contact + the Pi's HEAT_EN relay) and K2 (the CN708's latching relay) in series in
  the 24 V heater bus, ahead of the two SOLO-driven SSRs.
- **Gas:** the room monitor's alarm relay holds K4, and K4 feeds both argon valves, so a room O₂ alarm closes the
  argon with no software involved.
- **Lit door sign (#412; optional since 2026-12-13):** a Thorlabs LSS10 lightbox with a Class 4 DANGER sign lettered
  "LASER IN USE – DO NOT ENTER", outside CB 154's strip doors (`../day0/safety-equipment.md` §4). The machine is
  Class 1 in operation, so the sign is the LSO's option (parts.csv S7, S8, at zero quantity); the default kit has the
  NOTICE sign S10 at the doors instead. If it is fitted, wire it as below and set `Config.door_sign = True`; without
  it, K5 and SIGN_LIT are left out and the supervisor doesn't read SIGN_LIT (`tests/test_faults.py`,
  `test_no_door_sign_fitted`).
  - K5, a 24 V slim relay in a small box by the door, switches the sign's 120 V. K5's coil hangs on the G9SE's X1 with
    K3 and the Pi's SAFETY_OK, so the sign is lit whenever the safety outputs are closed, which emission needs: from
    RESET with the key on until the chain opens.
  - The same X1 edge drops K3, so the RTC's list stops and the gate closes as the sign goes dark (the laser's diode
    supply follows within 500 ms). If X1 fails low, the sign is dark and the list is stopped together.
  - The sign's own interlock relay (closed while it is powered and switched on) goes to a spare opto input,
    SIGN_LIT (GPIO 5). The supervisor refuses to arm, or stops the build, while SAFETY_OK is high and SIGN_LIT is
    low (`ftctl` fault DOOR_SIGN_DARK with `Config.door_sign = True`, tested in `tests/test_faults.py`).
  - The sign is a warning, not a safeguard: nothing in the chain depends on it, so the contact-level check below is
    unchanged.

### 2.2 The contact-level check (`python -m ftctl interlock`)

| Check | Result |
|---|---|
| Transitions checked (4 reachable states × 2¹⁴ states of the 14 contacts × RESET, START, EMON, LASERON) | 1,048,576 |
| Emission with any contact open | 0 |
| Safety outputs closed without a RESET pulse | 0 |
| Single faults (14 contacts stuck closed, 2 outputs welded) that leave the beam on at any of 127 demands | 0 of 16 |
| Stuck contact caught when its own device is operated alone | 14 of 14 |
| Caught when the lid is opened, with **two** lid switches in series | 0 of 14 |
| Caught when the lid is opened, with **one** lid switch | yes, for the lid switch's own contacts |
| Welded G9SE output | caught every time: the laser's own channel monitoring refuses to restart |

What that means:
- **Fit one lid switch in the chain.** Buy an **Omron D4NS-2CF**: a tongue-operated safety-door switch, slow-action
  2 NC + 1 NO, G1/2 conduit entry, IP67 ([Omron D4NS catalogue](https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf);
  Digi-Key Z4035-ND, 552 in stock at $79.27 in a search snapshot of 2026-11-27). Fit it with a D4DS-K operation key on
  the lid. Its two NC contacts go to the two channels and its NO to the Pi's LID_CLOSED input. If a second switch is
  wanted on the lid, wire it to the Pi only.
- **A short proof test before each day's work** (`commission.chain_proof_test`): with the laser off, open the E-stop,
  the key, the lid and the beam tube one at a time and check that the chain opens and re-arms. Run it cold, before
  the purge: it switches the heaters off if they are on, and they stay off. In a series chain this
  is the only way a stuck contact in another device shows up. The lid's row also says whether LID_CLOSED read open
  (`lid_input`; a LID_INPUT warning if not): an input stuck closed would leave an open lid stopping nothing before
  arming, and the chain's own test can't show it.
- Reed-type coded switches (Schmersal BNS 260, IDEC HS7A-DMC) are specified with their makers' own relays. Pilz's
  PSEN 1.1p lists criteria for third-party relays, and the G9SE probably meets them (estimate). The D4NS is the
  documented match.

## 3. Power

![Power single-line](diagrams/power-single-line.png)

| Circuit | Loads | Typical | Max |
|---|---|---:|---:|
| A: 208 or 240 V 1-phase, 2-pole 15 A | IPG YLR-400-SM-EOS (label 200-240 V 10 A) | ~1.4 kW (estimate) | 10 A |
| B: 120 V 20 A | PC; ±15 V head supplies; HRP-600-24 heater supply; 24 V control supply; Zaber 48 V; Pi; instrument adapters | ~560 W | 15.2 A (peak load, with the heater supply at its rated 7.6 A; 16 A continuous allowed). The rated inputs sum to 24.6 A with the PC and monitor (the cabinet alone 20.1 A), over 16 A; right-sized supplies bring the cabinet alone to 12.9 A (§13) |
| C: 120 V 20 A, dedicated (only if Facilities refuses the building-water loop; #493) | chiller TEYU CW-6000DN, 3.14 kW cooling (L10, at 0) | ~0.8 kW (estimate) | 17.4 A |
| D: any 120 V receptacle by the strip doors (#412; only with the optional lit sign) | the lit door sign, through K5 | 12 W | 0.13 A |
| F: any 120 V receptacle with 5 A to spare, not B (#493) | the building-water loop's pump (L10w; Procon 803, 1/4 hp) | ~325 W (estimate) | 5.0 A |
| Loop option (§1.6), not fitted | the Becker VASF 2.50/2-1.AC115 on its own 120 V 15 A receptacle (at its 600 W inverter rating it would take circuit B to 20 A); or the canned 24 V blower on circuit B through its own 150 W supply | ~150 W; ~40 W | 10 A (Becker's input rating); 1.4 A |

**What the room must provide:**
- circuit A, dedicated, with a lockable disconnect within reach of the laser: IPG's guide asks for a breaker of no
  more than 20 A, marked as the laser's disconnect;
- circuit B;
- a receptacle with 5 A to spare for the loop's pump, not on circuit B (F);
- circuit C, a dedicated 120 V 20 A circuit, only if Facilities refuses the building-water loop (#493).

The E-stop does not cut mains, so the PC, the Pi, the O₂ monitors and the argon keep running. Not computed: inrush
coordination (the HRP-600-24 draws 35 A on a cold start at 115 V; the laser's inrush is not published), earth leakage, and the
available fault current.

## 4. The I/O list in short

| Owner | Rows | What |
|---|---:|---|
| SAFETY | 26 | the chain, its outputs into the laser, K3/K4, buttons, lamps, the room-O₂ cut-off, the door sign's relay K5, the loop's box pressure switch (option), the cooling loop's K6 and K7 and the head's flow switch in K6's string (§14.7) |
| PI | 31 | 8 relays (9 with the loop), 8 opto inputs, 4 thermocouples (MCC 134), 3 × 4-20 mA (MCC 128, 4 with the loop), camera, LEDs, the lit door sign, the loop's blower, flow switch and dew-point transmitter (option, §1.6); the RS-485 input module and the contacts it reads, the SHT45, the loop SOLO, the UPS (§14) |
| RTC | 8 | scan head link, LASERON, ANALOG OUT1, layer marker, /STOP, head status |
| STANDALONE | 8 | two SOLO PIDs, two SSRs, the CN708, K2, heaters |
| REC | 5 | photodiode, AE, laser power monitor, BUSY, the recorder |
| PC | 12 | laser RS-232, Zaber chain, back-reflection status, the spare laser inputs handled over RS-232; under the $35,000 cap, the screw piston's Teensy, CL42T, switches and scale and the used X-LSM150A (M-21 to M-28, §15). Under the cap there is no PC: these go to the Pi 5, which runs `ftctl` (§15) |
| POWER | 5 | laser mains, scan head ±15 V, Zaber supply, the screw piston's CL42T (M-20, §15) |
| CL | 8 | reserved for closed-loop control (§12): the terminal block, the enable relay, its key and watchdog, the RTC4's class bits and branch input, the photodiode's buffered split |

**Pi 5 pin map** (BCM; the MCC HATs use GPIO 8-11, 12, 13 and 26, and the MCC 128 also 16 and 20, its reset and its
interrupt in MCC's library, `lib/mcc128.c`; `pinode.HAT_PINS` lists them and a test keeps every signal off them):
- outputs, through a ULN2803A into 24 V DIN relays: ARGON 17, ARGON_LOW 27, VENT 22, TRACE_SAMPLE 23, VIBRATOR 24
  (a changeover relay: its NC contact brakes the motor, §1.5), HEAT_EN 25, LEDS 4, BEACON 18;
- opto-isolated 24 V inputs: SAFETY_OK 14, LASER_PS_ACTIVE 15, LASER_EMISSION 5, LASER_READY 19, LIMIT_OK 6,
  ROOM_O2_OK 21, WATER_OK 2, LID_CLOSED 3, K1_ON 7 (with `dtoverlay=spi0-1cs`); one 16-channel opto board.
  These are PR 675's wire list's pins (the joined program, request 1). WATER_OK and LID_CLOSED stay on GPIO 2
  and 3 with or without PR 510's RS-485 input module (§14.8), which keeps the other contact monitors; so the
  room's SHT45 has no I2C1 (it is a later line, `Cooling.room_sensor` False);
  LASER_EMISSION and LIMIT_OK were on GPIO 16 and 20 until the Dec 26 audits (audit 7 C-14, audit 6 E2): a field
  input pulled high on GPIO 16 can hold the MCC 128 in reset;
- no pin is left for the two options FT-1 was not bought with. The lit door sign's SIGN_LIT (#412, was GPIO 5) reads
  False; to fit the sign, bring its relay contact to a spare MCC 128 channel through a 33k/10k divider, add
  `"SIGN_LIT": 6` to `pinode.DI_CHANNELS` and set `Config.door_sign = True`. The loop's BLOWER (§1.6, was GPIO 6) can
  only be switched off from this node, and needs a relay output from elsewhere before the loop is fitted;
- the build module's ID resistor (issue 544, PR 562) on the MCC 128's channel 7 (io-list M-29): channel 6 is the lit
  sign's (PR 675's wire 610-1);
- with the loop, two contacts on spare MCC 128 channels through 33k/10k dividers: LOOP_FLOW_OK ch 3, BOX_P_OK ch 4;
  and the dew-point transmitter's 4-20 mA on ch 5.

The camera is the Pi HQ camera, which has no external trigger input (the Global Shutter camera has one). Layer images
are taken in software after each spread and scan, when the bed is still.

**Kept free for closed-loop control** (§12; rows CL-01 to CL-08 in `io-list.csv`):
- ANALOG OUT1 and the gate (LASERON) run through a terminal block on their way to the laser. The MON10 box and its
  enable relay go in at that block, without re-cabling.
- 4 bits of the RTC4's 8-bit output port are reserved for vector-class bits, and 1 digital input for a list branch.
- The coaxial photodiode's output (MON4) is split through a buffer, to the box as well as the PicoScope 4824A. A
  plain BNC tee could put the PDA36A2's 10 V into the Red Pitaya's LV input (6 V absolute maximum) and joins the
  two instruments' grounds; the numbers and the stages are in
  [`cad/vendor/monitoring/extensions.md`](../cad/vendor/monitoring/extensions.md#e6-the-buffered-split-of-mon4s-output).

## 5. Arrival checks for the laser interface

IPG's public YLR-series user guide ([24-pin generation](https://manualedistruzioni.it/ipg/measuring-instrument/ylr-series/user-manual/20cai),
pp. 43-45, 56-64) is the best public description. This unit is a 2015 EOS OEM laser whose panel shows INTERLOCK,
MODULATION INPUT and RESET connectors instead, so the guide gives the functions to look for, not the pins.

| Function | The guide says (known) | Measure on this unit |
|---|---|---|
| Interlock | two loops (pins 1-4, 2-3), potential-free contacts rated > 1 A / 24 VDC, < 500 ms response, Cat 3 PL d; one loop open: both must open before a restart | which INTERLOCK pins pair up (continuity, unpowered); each pair's open-circuit voltage and closed-loop current (powered, key off); that the two loops share no conductor; isolation to chassis |
| Gate (modulation) | 5-24 V CMOS, 6 mA sink, 20 µs, ≤ 50 kHz | connector type (likely BNC), input impedance, the threshold with a 0-5 V square wave from a function generator, the response at 1, 10 and 50 kHz with the beam in the dump (S2); the response to duty-cycle steps (§12) |
| Analog power | 1-10 V = 10-100 %, 1 mA, 100 µs; needs EEC | whether this unit has an analog input at all, or takes its power only over RS-232; its pins; power against voltage with the calorimetric check; the 10-90 % step response, timed with a fast photodiode into the dump (NIST measured 50-60 µs on a YLR-1000-SM; the 2007 YLR-SM sheet lists the YLR-500-SM at only 0-5 kHz modulation) |
| Serial | RS-232, 57,600 8N1, CR-terminated (EMON, EMOFF, STA, RERR ...) | the port and baud rate (try 57,600, then 9600-115,200); `RFV`, `RSN`, `RET` (hours), `RMEC`, `STA`, decoded |
| Status outputs | Error/Ready, PS Active, Emission ON: 24 V, 100 mA source | which exist; their voltage, to size the opto inputs and lamps |
| Back reflection | STA bit 3, emission stops | the bit on the first `STA`; whether protection is fitted: ask IPG with the serial number |
| Mains | 200-240 V 1-phase (label: 10 A) | inlet type; inrush at first power-up with a peak-hold clamp meter |
| Cooling | YLR 400 W comes air- or water-cooled (datasheet rev 2/26) | fans and vents, or water fittings (the listing photos show water fittings, #348); if water, the building-water loop L10w, or a chiller and circuit C if Facilities refuses the loop |

**For closed-loop control** (§12): if this unit has no analog power input, the in-layer mode acts on the gate instead,
by duty-cycle modulation at up to the guide's 50 kHz, as Politecnico di Milano did per vector. Power over RS-232 states
no latency and is too slow for in-layer control. Both step responses are measured inside the return window.

**Order of work:**
1. Unpowered continuity and isolation.
2. Powered, key off: voltages on the interlock and the outputs.
3. RS-232 read-out.
4. Close the loops through the G9SE with the lid and beam tube closed, and the beam into the water-cooled dump. With a
   scope on PS Active, open each device in turn and time the drop (< 500 ms). Time the lid and the beam tube with the
   laser's supply started (LASER START, PS Active high) and emission off (EMOFF), so it can't emit: not `arm()`,
   which sends EMON (2026-12-13: nothing fires above the guide laser with a guard open,
   `../day0/safety-equipment.md` §2). PS Active is a separate output from Emission ON, so confirm at the no-emission
   check that it drops with the chain; if it doesn't, time the G9SE-201's outputs on the scope instead.
5. Connect the RTC5's LASERON and ANALOG OUT1 and run a test list with the key off; scope both to check levels and the
   laser delays.
6. First light (`commission.focus_ladder`): 50 W, 5 mm lines 8 mm off the field centre on an anodised or bead-blasted
   plate, one line per plate height (Edison round 2), still in the closed box. The heights run from -8 mm to +8 mm
   about the powder plane in 1 mm steps, as far as the piston reaches (+4 mm with the build start at 15.5 mm): the
   beam's Rayleigh range is 3.9 mm, so the old -1 to +1 mm ladder could not show where the focus is (audit 3 F3,
   Dec 26). Read each line's width under a microscope and give them to `commission.fit_focus`: it passes when the
   focus is within 1 mm of the powder plane, and otherwise says which way to move the head. Run it cold, and again
   straight after five minutes of hatching, with the window and the cover slide in.

**Scan head on arrival:**
- check the POWER IN pins against SCANLAB's sheet by continuity first: -15 V on 1, 2, 6; GND on 3, 7, 8; +15 V on
  4, 5, 9 (the sheet is current production, the head is from 2003);
- power it from a ±15 V bench supply limited to 0.5 A, then raise the limit;
- read PowerOK and TempOK through the card (`get_head_status`) before any beam.

## 6. Scan card for this head: RTC4 PCIe, RTC5 + converter, or a Teensy

**Update, issue 549 (2026-12-17): the main path is now our own controller, on a Raspberry Pi Pico 2 rather than a
Teensy, driven from the Pi 5.** The RTC4 card (now $340) is bought as returnable insurance, and a Windows PC only if
the controller misses its Jan 12 bench gate. The comparison, costs, firmware, driver and calibration are in
[`xy2-100/README.md`](xy2-100/README.md). The table below is the earlier comparison, with the last column updated.

| | RTC4 PCIe (eBay, $400, returns accepted) | RTC5 PCIe ($1,499.99) + SCANLAB XY2-100 converter | Our XY2-100 controller (Pico 2; was Teensy) |
|---|---|---|---|
| Drives the hurrySCAN 25 | directly: 25-pin XY2-100 (RTC4 manual Rev. 1.3 e, p. 54) | only with the converter (RTC5 manual pp. 41-43); none found on eBay; SCANLAB quote | yes |
| Field resolution | 16-bit (all an XY2-100 head takes) | 20-bit in the card, 16-bit after the converter | 16-bit |
| Laser power output | 10-bit, OUT1 jumpered to 0-10 V (0.4 W steps at 400 W) | 12-bit | 12-bit DAC to 0-10 V (0.1 W steps), changed on a frame |
| List memory | 2 × 4,000 commands; a layer here needs up to ~2,250 (estimate) | 2²⁰ positions | 2 × 16,384 records in the Pico's RAM |
| Head-error laser suppression in hardware | no (the supervisor checks the head at 5 Hz) | yes (`set_laser_control`) | in firmware, from the STATUS word every frame; a hardware one-shot drops the gate when the frames or the heartbeat stop |
| Software | `RTC4DLLx64.DLL` for 64-bit Windows: SCANLAB's own loader (`RTC4expl.cpp`, 2013) loads it under `_WIN64`; SCANLAB's download page still carries an RTC4 package (2023.11.02, per SpiralLab's x64 SDK) | 64-bit DLL, current | C on the Pico SDK ([`xy2-100/firmware/`](xy2-100/firmware/)), driven from Linux; about 40-80 h of bench work to match the RTC4 (estimate) |
| In `ftctl` | `hw/rtc4.py`: tested against a fake DLL; every prototype checked against SCANLAB's `RTC4expl.h` (round 3) | `hw/rtc5.py`: 40 functions from the manual | `hw/xy2.py`: tested against a fake controller (issue 549) |

**Recommendation: buy the RTC4 PCIe now.** It is cheaper, returnable, and drives the head without a part nobody has
priced. Before paying, ask the seller whether the card's DLL/driver package comes with it; SCANLAB's current RTC4
package has the 64-bit DLL (below). Buy the RTC5
only if its seller includes a converter. The Teensy is the fallback if both fail.

Evidence for the RTC4:
- XY2-100 on the head connector: the RTC4 manual, p. 54. The RTC5 manual's notes for RTC4 users (pp. 31-34) list
  exactly what changed: the RTC4 had no `init_rtc5_dll`, used 16-bit coordinates, 10-bit analog outputs and 1 µs
  laser delays, and loaded `.ctb` correction files with its own arguments.
- **The 64-bit RTC4 DLL exists (round 3, 2026-11-28).** SCANLAB's own explicit-linking loader and header
  (`RTC4expl.cpp` / `RTC4expl.h`, (c) SCANLAB AG, v1.0 of 24 Jul 2013), published in the public repo
  [always-walking/rtctestcase](https://github.com/always-walking/rtctestcase/tree/master/src/include), load
  `RTC4DLLx64.DLL` when built for 64-bit Windows (`#if defined(_WIN64) || defined(WIN64)`); that repo's `bin/` carries
  `RTC4DLLx64.dll` beside `RTC4DLL.dll` and the RTC4D2/RTC4D3 program files. SpiralLab's commercial Sirius2 SDK,
  which targets Windows x64 only, lists "SCANLAB RTC4 2023.11.02" from
  [SCANLAB's download page](https://www.scanlab.de/en/products/software/rtc-software/download) as a dependency
  ([labspiral/sirius2](https://github.com/labspiral/sirius2)), and ships `RTC4DLLx64.dll` in its x64 folder (seen in
  a project that bundles it, [gyn7972/SLD200_MSL](https://github.com/gyn7972/SLD200_MSL)).
- `rtc4.py`'s three open items are closed against that header: the DLL name above; `load_correction_file(filename,
  short cortable, kx, ky, phi, xoffset, yoffset)` returning `short`; and `enable_laser()`/`disable_laser()`, which exist
  on the RTC4. Two prototypes were wrong and are fixed: `select_rtc` returns `void` on the RTC4 (not the card number),
  and `load_program_file`/`load_correction_file` return a signed `short`. All 54 tests pass.

## 7. Heat and argon: the dwell study (`out/dwell-study.csv`)

The plate (Ø39.8 × 28 mm + its substrate, ~105 J/K) takes the laser's heat: 0.45 × ~720 J a layer for the first-coupon
program. Its only good path out is the 0.1 mm argon gap to the block: argon at ~0.025 W/(m·K) over 3,510 mm², about
0.9 W/K (estimate; an FEA of the plate and block should replace it). The rod is a thermal break by design.

| Dwell band | Plate-block (W/K) | Absorptivity | Block offset | s a layer | Dwell share | 15 mm build | Argon while building 15 mm |
|---:|---:|---:|---:|---:|---:|---:|---:|
| +5 K | 0.9 | 0.45 | 0 | 30.0 | 81 % | 4.17 h | 2.26 m³ (6.47 m³ with full flow in dwells) |
| +3 K | 0.9 | 0.45 | 0 | 36.1 | 84 % | 5.01 h | 2.51 m³ |
| +10 K | 0.9 | 0.45 | 0 | 21.2 | 73 % | 2.95 h | 1.90 m³ |
| +20 K | 0.9 | 0.45 | 0 | 13.4 | 57 % | 1.87 h | 1.58 m³ |
| +5 K | 2.0 | 0.45 | 0 | 19.1 | 70 % | 2.65 h | 1.82 m³ |
| +5 K | 5.0 | 0.45 | 0 | 10.2 | 43 % | 1.41 h | 1.63 m³ |
| +5 K | 0.9 | 0.30 | 0 | 20.7 | 72 % | 2.88 h | 1.88 m³ |
| +5 K | 0.9 | 0.60 | 0 | 38.6 | 85 % | 5.36 h | 2.61 m³ |
| +5 K | 0.9 | 0.45 | -10 K | 16.6 | 65 % | 2.31 h | 1.76 m³ |
| **+5 K** | **0.9** | **0.45** | **-20 K** | **11.8** | **51 %** | **1.63 h** | **1.67 m³** |
| +10 K | 0.9 | 0.45 | -20 K | 10.0 | 42 % | 1.39 h | 1.65 m³ |
| +20 K | 2.0 | 0.45 | 0 | 7.4 | 21 % | 1.03 h | 1.40 m³ |

Without any dwell a layer is 5.8 s (2.6 s recoat, 3.2 s scan): the plate would settle ~50-60 K above the block. Each
run simulates 67 layers and takes the second half as steady.

**Recommendations:**
- Run the block 10-20 K below the plate during the build (`Thermal.block_offset_K`). 6061 expands 23.6 × 10⁻⁶/K, so
  20 K on Ø40 mm moves the 0.1 mm radial gap by ~9 µm.
- Keep the low argon flow in dwells (on by default).
- Measure the plate-block conductance on the machine before trusting any row above. With the block held at 200 °C,
  step the plate 20 K above it and fit the decay: τ = 105 J/K / (G_gap + ~0.03 W/K).

## 8. Commissioning (Edison round 2, in `commission.py`)

| Test | How | Pass (estimate unless noted) |
|---|---|---|
| First light | focus ladder: 50 W, 500 mm/s, 5 mm lines at x = 8 mm marked toward x = 0 (issue 451), plate at -1 … +1 mm | lines on anodized Al; no back-reflection bit; the narrowest line gives the focus |
| Hot piston | 10 full strokes at 200 °C, then the stroke repeated at falling motor current until it stalls (Zaber FS); both directions, because the stage must pull the rod down against the O-rings each layer | in simulation, a 23 N drag (estimate) moves at 25 % current: a 4× margin on the X-VSR20A's 100 N. The FEA worker estimates 8-25 N running and up to 42 N at breakout for the two greased O-rings |
| Dose calibration (#413) | `dose_calibration`: with the lot to be used, 3 parked doses at each of 0, 0.03, 0.06, 0.11, 0.16 and 0.25 s of pulse, the plate level with the well top, each dose weighed in the overflow cup; repeat for each lot and each bed | the pulse for 2 layers' worth goes in `config.DOSE_S`; the strokes with no pulse let out under half a layer's worth (else fit the shutter, `parts.csv` M3s) |
| Dose and spread | 20 cycles with the real powder, each dose weighed, at the calibrated pulse | coefficient of variation < 15 % (Edison) |
| Window ring | thermocouple on the ring, logged with every build | warning 55 °C, stop 65 °C |
| Trace O₂ | sample from the exhaust, isolation valve, percent sensor beside it | the purge reaches < 1000 ppm; the cell never sees air (the simulated build logs 0 s in air) |
| Interlock proof test | each device alone opens the chain; the lid's own input (LID_CLOSED) reads it open | daily |

The hopper's vibrator runs only for `dose_s` at the start of the spread stroke (§1.5), never while a list runs. That
matters because the FEA worker puts the scan-head plate's first modes at 13-30 Hz as drawn.

## 9. What is unknown, and what resolves it

| Unknown | Resolved by |
|---|---|
| the EOS laser's connectors, pins and levels | the measurements in §5 |
| back-reflection protection in this unit | IPG, with the serial number |
| air- or water-cooled | inspection on arrival (if water, as the listing photos show: the building-water loop L10w, or a chiller and circuit C) |
| power against the set point | the calorimetric check (water-cooled dump, flow, two thermocouples) |
| that the card's driver package comes with it (SCANLAB's current RTC4 package has the 64-bit DLL) | the seller, before paying |
| plate-block conductance and absorptivity | the decay test in §7, the first builds' plate log, and an FEA |
| hot O-ring drag on the piston | the hot piston test |
| the trace cell's response time and the sample flow at +5-10 mbar | a step from argon to a calibration gas; a flowmeter on the sample line |
| the McMaster 8077K237 valve's coil power (behind McMaster's login) | its label (ASCO's equivalent: 10.6 W) |
| inrush of the laser and the supplies together | a peak-hold clamp meter at first power-up |
| the analog input's and the gate's step responses (closed-loop mode 3) | a fast photodiode into the dump, in the return window (§5) |
| whether FT-1 with closed-loop software falls under ECCN 2B910 | BYU's export control office: PR 266's question 8 ([`export-control-closed-loop.md`](../../drafts/export-control-closed-loop.md)), before MON10 is ordered |

## 10. Parts this adds or changes (for `parts.csv`)

Prices as read on 2026-11-27 (by the lead or by the research for this folder); "estimate" where none was read.

| Change | Part | Price | Why |
|---|---|---:|---|
| add (or replaces L5) | SCANLAB RTC4 PCIe, used (eBay 366737163447) | $400.00 | drives the XY2-100 head; the RTC5 would need a converter (quote) |
| add | Omron D4NS-2CF lid switch (Digi-Key Z4035-ND) + D4DS-K operation key | $79.27 + ~$15 (estimate) | documented G9SE input; one switch in the chain |
| add | beam-tube switch, D4NS class | ~$80 (estimate) | 2 NC, direct opening |
| add | 4 bimetal NC temperature switches, 75 °C: Sensata-Airpax **67L075** (normally closed; the 67F075 is normally open) | 4 × $8.11, 1,368 in stock (Digi-Key, 2026-11-28) | stray-beam backstop, one per channel per location |
| add | percent O₂ transmitter on the exhaust (second Macurco OX-6, 4-20 mA on) | $553.50-663.00 | the trace analyzer stops at 10,000 ppm |
| add | 3 × 24 VDC NC solenoid valves (argon low flow, vent, trace-cell isolation; ASCO 8262 class) + a needle valve | 3 × $159 + ~$50 (estimate) | hold flow in dwells, slow vent, keep the trace cell out of air |
| maybe | Alpha Omega PMP-24 sample pump | $791 | the analyzer wants 0.1-1.5 psig; the box gives 0.07-0.15 |
| choose (H2) | 2 × AutomationDirect SOLO SL4848-VR-D (24 VDC, voltage-pulse output, RS-485 Modbus) | 2 × $143.00 | the "PID (not chosen)" of H2; one zone each for plate and block |
| add | 2 × Crydom D1D20 (one SSR a zone) + heat sinks | $93.36 each | H2 lists one |
| add | K3, K4: 24 VDC signal relays | ~$40 (estimate) | RTC5 /STOP from the chain; argon cut by the room monitor |
| add | MCC 134 + MCC 128 HATs, ULN2803A relay interface, 8 DIN relays, 16-ch opto input board, USB-RS485 | ~$700 (estimate) | the Pi I/O node |
| add | Zaber PS14S-48V37 (48 V 3.75 A) | $112 | one supply for the chain |
| add | 24 V 10 A control supply (SDR-240-24) | $209 (Antaira's, Digi-Key Marketplace, 2026-11-28; Digi-Key doesn't sell Mean Well's) or ~$100 elsewhere (estimate) | G9SE, PIDs, CN708, coils, valves, analyzers |
| add | water flow switch for the scan head | ~$60 (estimate) | COOLING_FAULT |
| monitoring | PicoScope 4824A | US$2,999 (US$3,135 with four probes), in stock, ships from Texas (picotech.com, 2026-11-28) | 8 channels on one clock: photodiode, AE, LASERON, marker, power monitor |
| monitoring | MISTRAS R15I-AST + Vallen DCPL2 class (by quote); listed instead: PXR15 $270.82 + PAC 1220A preamp $169 + $14.96 (eBay, 2026-11-28), or a used PAC R15α $899 | ~$505-1,183 with a 28 V supply and decoupler (parts.csv MON5) | AE sensor with its 28 V phantom-power decoupler |

## 11. Not done

- Nothing ran against real hardware or the SCANLAB DLLs. The backends are tested against stand-ins: a fake DLL, a fake
  serial port, a fake Zaber axis, gpiozero's mock pins and fake HAT readers.
- An operator UI is not written (prompts are console messages). The PicoScope acquisition and the camera capture on
  the Pi (`picamera2`) are written and tested against stand-ins (§14), not on hardware.
- No Performance Level calculation (no B10d or MTTFd values collected), no electrician's review, no LSO or EHS review,
  no inrush, earth-leakage or fault-current calculation.
- The thermal and gas models are lumped. Their parameters are in `config.py` with sources, and most are estimates; the
  dwell numbers scale with them.
- Part numbers marked "part to choose" in `io-list.csv` (E-stop, key switch, temperature switches, relay and input
  boards) were not priced.
- The hopper's pulse (§1.5): `dose_s` and `choke_s` are the DEM's, not measured. Set the pulse per bed and per lot
  with `dose_calibration` and confirm it with bench check 3 (`desktop-lpbf/powder-deposit.md` section 10). The
  Ø40's hopper is re-cut to a 1.5 mm slit and doses parked (#413). The shutter (`parts.csv` M3s) is drawn as the
  backup for a lot that runs free through the slit: spring-closed, opened by a 12 V pull solenoid wired across the
  vibrator motor, so it opens and closes with the motor and needs no ninth Pi output (`cad/README.md`). It is not
  in the first order; fit it if the calibration's strokes with no pulse let out more than half a layer's worth.
- The scan fields (§1.5) are the CAD's. Recompute them with `cad/ft_checks.py` (`field_limits`) whenever an aperture,
  the lens or the pivot moves, and after the first burned grid sets the lens axis's real offset.
- Closed loop (§12): the envelope check, the release gate and the `/control` record are written and tested in
  simulation. Three pieces are not written:
  - the planner that turns MON1 and MON4 data into proposals, and a link to it that the supervisor reads without
    waiting (the planner is a callback, called in line);
  - an HMI for a person's mode-1 answers (`decide` is a callback);
  - a real signature: the envelope's sha256 catches accidental edits, and a deliberate one only when the run is given
    the signer's recorded hash (`--envelope-sha256`). A key per signer (for example Ed25519) is not written;
  - MON10's in-layer firmware (mode 3).

## 12. Closed-loop capability (2026-12-09)

Sterling reversed PR 266's decision against closed-loop control on 2026-12-09: once the right sensors are in, the
software is to be able to change the laser power, the scan path or the settings during a build in response to them.
PR 266's [`closed-loop.md`](../../monitoring/closed-loop.md) is the plan; its §7 says what applies to FT-1. FT-1 is where
the modes are tried first: it is cheaper, and the laser is the used one.

**The modes** (closed-loop.md §1). Open-loop stays the default.

| Mode | What it may change | When | Who decides |
|---|---|---|---|
| 0. Open-loop | nothing: it logs, flags, holds or stops | n/a | a person, after any hold |
| 1. Supervised | proposes the next layer's power or speed in a region, a re-melt, a longer dwell, a second spread, skipping a coupon | at a layer boundary, with the build held | a person accepts or rejects each |
| 2. Layer to layer | the same, applied without asking when inside the envelope; outside it, a mode-1 proposal and a hold | each layer boundary | the envelope a person signed before the build |
| 3. Within a layer | laser power along the path, a bounded correction to the recipe's; optionally a planned list branch (skip or repeat a vector) | while lasing | the envelope and the enable key |

**The interlocks a person controls** (closed-loop.md §4.3):
- **The laser safety chain, unchanged** (§2). No closed-loop part can close, bypass or reset it.
- **The closed-loop enable key switch.** The laser's power input is wired to the RTC4's ANALOG OUT1 through the
  normally closed contacts of the enable relay (a Finder 40.52, 24 V coil, on MON10's front-end board). The box's
  output is connected only while the key is in, the watchdog is healthy and the supervisor has enabled mode 3. With
  the relay unpowered, the recipe goes to the laser: open-loop is the fail-safe.
- **A hardware power ceiling:** an analog clamp on the box's output, set with a locked trimmer.
- **The watchdog:** the box's heartbeat. If it stops, or the correction sits at its limit too long, the relay drops
  to the recipe path and the supervisor holds at the next layer. A process function, not a safety function.
- **The envelope**, signed before the build and checked by the Pi supervisor (a different computer from the one that
  proposes). It can be narrowed or dropped to open-loop during a build, never widened.

**What FT-1 needs for each mode:**
- **Modes 1 and 2: no new hardware.** `ftctl` already writes each layer's list. Before it releases one, it now checks
  the planner's proposals and the list against the signed envelope, and logs each step in the build file's `/control`
  group (`ftctl/envelope.py`, the supervisor's `release`; issue 353, written 2026-12-10):
  - **The envelope** (closed-loop.md §4.2) holds, per region (a part of the scan program, hatch or contour), a power
    band in watts and a speed band. It also sets the most re-melts per layer and per part, the longest extra dwell, the
    actions a planner may propose (power, speed, re-melt, dwell, a second spread, skipping a part), the sensors each
    action needs, and the highest mode allowed. It is saved with its sha256 and the signer's name. A file without a
    hash, or whose hash doesn't match, is refused, and so is any number in it that isn't finite. The stored hash only
    catches an accidental edit, since anyone who can write the file can recompute it. To catch a deliberate one, the
    signer records the hash somewhere else (the build ticket), and the run is given it: `--envelope-sha256`.
    `python -m ftctl envelope` drafts one from the recipe, ±10 %, for a person to edit and sign.
  - **Narrowed, never widened.** During the build the supervisor takes only an envelope inside the current one. The
    new one is chained to the old by its hash, and if the new one allows a lower mode, the mode drops. A wider one
    raises `EnvelopeError`, and so does a mode outside 0 to the envelope's maximum. "Wider" is judged per part and
    kind as the checks look them up, so a `*` key can't widen a part that had a tighter key of its own.
  - **Before anything moves,** the whole recipe is checked against the envelope, before the purge, the heaters and
    arming, and the check goes to `/control`. A recipe outside it stops the build with fault ENVELOPE.
  - **At each layer**, after the spread, the planner's proposals are checked in order, with the per-layer totals
    counted as they pass:
    - **mode 0:** each is logged and none is applied;
    - **mode 1:** each one inside the envelope is put to a person (`decide`) with the build held. The supervisor
      keeps polling (O2, the interlocks, temperatures) while it waits, so `decide` must not block: it returns True,
      False, or None for no answer yet. Anything but True is a rejection, and so is no answer in `decide_timeout_s`
      (600 s). After the hold, what was accepted is checked again as things stand then. If the person dropped the
      mode to 0, narrowed the envelope, or a sensor stopped meanwhile, what no longer passes isn't applied.
    - **mode 2:** each one inside the envelope is applied without asking. If any is outside, none for that layer is
      applied: the build holds `closed_loop_hold_s` (30 s) and prompts, then runs the layer on the recipe unless a
      person stops it. Nothing outside the envelope is applied in any mode.
    - **What is checked is what is released.** The planner gets a copy of the layer, and the supervisor keeps frozen
      copies of the proposals (a planner can send them as JSON dicts), with each value as a plain number. It keeps its
      own copy of the envelope too. A proposal for another layer, a kind other than hatch or contour, or a value that
      isn't a finite number is refused and logged. A planner that sends more than 64 for one layer has none
      considered.
    - **The planner is called in line,** so it must return promptly; the supervisor polls just before and just after
      it. The real planner runs on the scan PC, and its proposals will arrive as JSON for the supervisor to read
      without waiting.
    - **The laser's floor.** `Laser.setpoint_pct` never goes below its 10 % minimum, which is 40 W. So a power
      between 0 and 40 W is checked as 40 W, since that is what the laser gives. A calibration that doesn't rise in
      both columns is refused when the supervisor starts, since `setpoint_pct` assumes it.
    - **The O2 start gate is checked again just before each scan,** since a hold or a dwell can be long.
    - **A sensor an action depends on that stops reporting** refuses that action.
    - **The list is then checked again,** recipe and changes together. If any vector is outside its band, is neither
      hatch nor contour, or has a power or speed that isn't a finite number, the list is not released (fault
      ENVELOPE). `Laser.analog_V` also refuses a NaN power, which it used to turn into full power.
  - **What's still missing:**
    - the planner itself (the analysis that turns MON1 and MON4 data into proposals);
    - the HMI for a person's answers, which are a callback for now;
    - mode 3's in-layer box (MON10).

  `tests/test_envelope.py` covers this in 30 cases: the hash, narrowing, the checks, each mode, a second spread with a
  re-melt and a dwell, a recipe outside the envelope, and the `/control` group. Three reviews on 2026-12-10 found ways
  around the rules, and each one now has a test that fails on the code before its fix:
  - **the first review** (seven new tests, and stricter versions of four): a missing hash, a `*` key that widened a
    part, NaN powers and dwells, a proposal changed after its check, a negative mode, a mode-1 wait that stopped
    polling, a mode-2 hold of 0 s, and a recipe check after the purge;
  - **the second, of the fixed code** (seven tests): a mode drop or a narrowing during a mode-1 hold that didn't stop
    the rest, the laser's 40 W floor under a 30 W band, no O2 gate after a long hold, a SystemExit that skipped the
    safe stop, malformed values and floods that stopped the build, an envelope the caller could still edit, a value
    whose `int()` lied, and fractional kinds;
  - **the third, of those fixes** (five tests): a `str` subclass checked as one action and applied as another, a laser
    calibration that doesn't rise (now refused when the supervisor starts), a flood that skipped mode 2's hold, a
    person asked again after dropping the mode, a note that broke the build file, an int too long to print, and an
    envelope whose copy hashed differently (`30` and `30.0`).
- **Mode 3: a small FPGA box** between the RTC4's ANALOG OUT1 and the laser's power input. The RTC4 can't do it alone:
  10-bit outputs, no automatic laser control, no analog input. It can branch its list on digital inputs
  (`list_jump_cond`), which the box can use to skip or repeat a vector. The box is MON10 in the CAD
  ([`cad/vendor/monitoring/`](../cad/vendor/monitoring/), issue 353): a Red Pitaya STEMlab 125-14 Gen 2 (route A in
  closed-loop.md §3.3), our front-end board with the 0-10 V stage, the clamp, the watchdog and the enable relay, and
  the key switch, in a Hammond 1590E on the PicoScope. About $1,000 for the board and its stage plus about $500 of
  enable hardware (estimates; parts.csv MON10, an option at qty 0, as PR 266's T6).
- **Its inputs:** MON4's coaxial photodiode for mode 3 (through the buffered split, §4) and the layer camera (MON1) for
  mode 2. A second photodiode band (two-color) needs a dichroic in MON4's SM1 tube; optional.
- **If the laser has no analog input** (§5), the box acts on the gate by duty-cycle modulation instead.

**Order of work** (closed-loop.md §4.4): replay on recorded builds, offline; mode 1 on development builds; mode 2 with
a narrow envelope on coupons; mode 3 into the beam dump on a power meter, then single tracks, then coupons. A person
turns on each step after reading the logs of the one before.

**Export control:** FT-1 has a laser (ECCN 2B910.a) and an argon purge (b). Its coaxial photodiode may count under c.3
as a "radiometer"; the office decides. With closed-loop software (d), FT-1 would meet 2B910 too. Send PR 266's
question 8 ([`export-control-closed-loop.md`](../../drafts/export-control-closed-loop.md); closed-loop.md §6) before
MON10 is ordered. Nobody has been contacted.

## 13. Other lasers, the YLR-300-AC driver and the bought chain (Pareto controls run, 2026-12-12)

Issue #392 (the Pareto study's controls run, `desktop-lpbf/pareto/controls/`) added three modules. Nothing
existing changed apart from two new subcommands and a `--laser` option. There are now 125 tests, 27 of them new.

| Module | What it does | Command |
|---|---|---|
| [`ftctl/hw/ylr_ac.py`](ftctl/hw/ylr_ac.py) | `IpgYlrAc`: the 120 V YLR-300-AC (and the YLR-200/500-AC) over RS-232 (57,600 8N1) or Ethernet (TCP 10001). Power comes from the scan card's analog output, as drawn, or from a serial setpoint (`SDC`, for cards without an analog output). It refuses setpoints below the unit's `RNC` floor, and checks that `EMON` really started emission. `YlrAcSim` and `SimServer` are a simulated unit with the key switch, the interlock, the 3 s start-up and the unit's error replies | `tests/test_ylr_ac.py` |
| [`ftctl/lasers.py`](ftctl/lasers.py) | A `config.Laser` preset for each laser option (YLR-400-SM-EOS, YLR-300/200/500-AC, YLM-AC, SPI QUBE AC, JPT CW, Raycus C), with what ftctl needs to drive each, and a check of the scan program's highest power against the laser's | `python -m ftctl lasers`; `python -m ftctl simulate --laser ylr-300-ac` (exits 2 if the program needs more power than the laser has: `--laser ylr-200-ac` does) |
| [`ftctl/interlock_bought.py`](ftctl/interlock_bought.py) | §2.2's exhaustive check for each bought safety relay (G9SE-201, PNOZ s4, LG5924, LG5925, SC10-2roe) with each kind of laser interlock (2 loops; 1 loop with K5 and feedback; 1 loop; 2 or 1 loops plus two contactors K5 and K6 in the laser's supply on a third safety output, with their mirror contacts in the feedback loop), plus single faults; `GLOVEBOX_DEVICES` adds the chamber run's glovebox switches (10 devices); `reachability_inputs` and `single_faults_inputs` check a controller with one two-channel input per group of devices (the SC10-2roe), the fix ISO/TR 24119 points to for series fault masking | `python -m ftctl interlock --bought` |

**Results** (`desktop-lpbf/pareto/controls/out/`):
- With a two-loop laser, the G9SE-201, PNOZ s4, LG5925 and SC10-2roe each pass all 1,048,576 transitions, and all
  16 single faults are safe and detected. The LG5924 is a one-channel E-stop module with no cross-monitoring between
  the two channels, so its stuck contacts go undetected: it's not for the lid.
- A one-loop laser needs K5 with feedback and a proof test (a welded first output goes undetected); without K5 it
  fails.
- The as-drawn program's highest power, 255 W, is 85 % of a YLR-300-AC.
- The process run's fastest AlSi10Mg set (issue #390) needs 297 W at the laser, 99 % of a YLR-300-AC, with the
  optics as drawn. The power check passes it with a warning. It checks against the lower of the rating and the
  top of the calibration table: once the arrival measurement goes into `config.Laser.calibration`, a unit that
  gives 285 W at 100 % refuses a 297 W program instead of running it at 285 W, which `setpoint_pct` would do
  without saying so (`tests/test_ylr_ac.py`).

**Power at 120 V** (`desktop-lpbf/pareto/controls/out/power-budget.md`): the YLR-300-AC draws about 8.8 A, so the
laser and circuit B need two 20 A circuits. By rated inputs, circuit B is 24.6 A as drawn: 20.1 A for the cabinet
and 4.5 A for the PC and monitor (1.5 A is Dell's rating for a common 24 in. monitor). Right-sized supplies bring the
cabinet to 12.9 A, but 17.4 A with the PC and monitor, which is over 16 A, so they move to the laser's circuit (13.3 A
there).

**Arrival checks for a YLR-300-AC**, in addition to §5's (IPG's data sheet, rev 2/26, gives no pinout or protocol):
- the serial port or IP address;
- which key-switch position allows `EMON` over RS-232 or Ethernet (the 24-pin guide and a public mock disagree): try
  it at S2, with the G9SE-201 chain wired and the beam into the dump in the closed box, never with the interlock
  loops jumpered;
- the analog input's range (the preset assumes 1-10 V = 10-100 %);
- the interlock pinout and loop count;
- which `STA` bit shows an open interlock (the simulated unit uses bit 11, power supply off);
- the `RNC` floor (the mock gives 12 %). The driver reads it on `open()` and refuses setpoints below it, so copy it
  into the preset's `min_setpoint_pct` (`tests/test_ylr_ac.py` shows how).

## 14. Hold and resume, stroke load, spread check, recorder, dew point, cooling relays, contact inputs (issue 490, 2026-12-17)

Chapters 5, 7 and 8 of the every-step video ([YouTube](https://youtu.be/fHOmK-BAYaE);
[`../video/every-step/GAPS.md`](../video/every-step/GAPS.md), rows 5.0051, 5.0056, 7.0026, 7.0044, 7.0054, 8.0011-8.0084)
list what `ftctl` didn't do yet. This section is what issue 490 added. Everything runs in simulation or against stand-ins:
a fake ps4000a driver, a fake `upsd`, gpiozero's mock pins and fake Modbus and I2C devices. Nothing has run on the
machine. On this branch the suite has 306 tests (305 pass and 1 is skipped, 2026-12-31), 128 of them new (`tests/test_hold.py`,
`test_heaters_off_first.py`, the Dec 31 heater fixes carried from PR 556's C-38 check,
`test_features_490.py`, `test_units_490.py`, `test_monthly.py`, `test_ups_resume.py`, §15's `test_now_set_544.py`,
`test_review_490.py`, one test for each fix from an independent review on 2026-12-18, and `test_upload_490.py`,
the build data's upload to the cloud, [`recovery.md`](recovery.md) §7.3). Six fault codes are added at the end of `faults.py`: DEW_POINT, STROKE_LOAD, SPREAD_CHECK,
POWER_LOST, HOLD_TIMEOUT and OPERATOR_HOLD.

| Module | What it does |
|---|---|
| `supervisor.py` (changed) | hold and resume; the stroke, spread, dew-point, contact and UPS checks; the state file and the run lock |
| [`stroke.py`](ftctl/stroke.py) | each stroke's load from the stage's following error (§14.3) |
| [`spread.py`](ftctl/spread.py) | bumps and bare patches in the layer camera's frame of each fresh spread, numpy only (§14.4) |
| [`contacts.py`](ftctl/contacts.py) | which contact is open, from the monitor inputs; what stopped the cooling (§14.7, §14.8) |
| [`runlock.py`](ftctl/runlock.py) | an OS lock held for the life of a run, so `resume` can tell a live supervisor from a dead one (§14.1) |
| [`hw/sht45.py`](ftctl/hw/sht45.py) | the room's SHT45 on the Pi's I2C1: temperature, humidity and dew point (§14.6) |
| [`hw/picoscope.py`](ftctl/hw/picoscope.py) | the PicoScope 4824A, streamed for each layer into `<name>-scope.h5` (§14.5) |
| [`hw/nut.py`](ftctl/hw/nut.py) | the UPS over NUT, from its USB port on the Pi (§14.2) |
| `hw/pinode.py`, `hw/zaber.py`, `hw/sim.py` (changed) | the RS-485 input module, the SHT45, the loop SOLO, the camera capture and the UPS on the Pi; the stages' following error; all of it simulated |
| `commission.py` (new section at the end) | the monthly checks (§14.9) |

```bash
python -m ftctl simulate --layers 8 --hold --resume-after 300 --fault lid_open@layer3     # held 300 s, resumed
python -m ftctl simulate --layers 8 --hold --ups --resume-after 300 --fault power_cut@layer3
python -m ftctl simulate --layers 8 --fault piston_jam@layer3      # STROKE_LOAD (also piston_drag, blade_hit)
python -m ftctl simulate --layers 8 --fault spread_bump@layer3     # SPREAD_CHECK (also spread_bare)
python -m ftctl simulate --layers 4 --fault humid@0                # DEW_POINT: arming refused
python -m ftctl simulate --layers 8 --fault tube_off@layer3        # INTERLOCK_OPEN, naming the beam tube
python -m ftctl simulate --layers 4 --recorder                     # a stand-in recorder: <name>-scope.h5
python -m ftctl resume --out <log dir> --name <build>              # §14.1
```

### 14.1 Hold and resume

Until now every fault went SAFE_STOP → STOPPED: beam off, heaters off, the build over. With `Config.hold.enabled`, a
fault in `Hold.codes` during the layer loop holds the build instead. Holds are **off by default** until the first
builds, and until the LSO and EHS have reviewed them. Until then, every fault ends the build as before.

- **Holdable:** INTERLOCK_OPEN, COOLING_FAULT, DEW_POINT, LASER_FAULT, SCANNER_FAULT, RTC_ERROR, O2_HIGH, O2_TIMEOUT,
  IO_LINK_LOST, INTERNAL_ERROR, POWER_LOST, STROKE_LOAD, SPREAD_CHECK, OPERATOR_HOLD and GAS_FLOW_LOST. Every other
  code still ends the build: room O₂, overtemperature, stray beam, back reflection, a stage fault (a stalled stage
  should be looked at before it moves again), and the recipe checks.
- **The hold:**
  - the list stops, EMOFF;
  - the stages and the vibrator stop;
  - the argon drops to the idle flow (with the loop fitted, the loop goes to rest);
  - the PicoScope's stream stops;
  - the heaters stay on while the box is under 1 % O₂ (the rule for starting them), except in a hold begun by the
    lid, the E-stop, K1 dropping or a lost link, or one in which any of these happens: then they are off until the
    resume's SAFETY RESET (decision 20 (c), §16.1);
  - the partial layer is logged with `held = 1`;
  - the state goes to HELD and `<name>-state.json` says `held`, with the layer to redo;
  - a request file left from before the hold is deleted, so it can't resume this one;
  - the operator is prompted.

  An EMOFF the laser doesn't take ends the build instead of holding it.

  HELD is not the existing HOLD state. HOLD is the preflight wait inside a layer (O₂ or box air too high). HELD is
  the build stopped and waiting for a person.
- **A person** clears the cause, looks at the last frame, and runs `python -m ftctl resume --name <build>`, which
  writes `resume` to `<name>-request`. A stop in the hold ends the build.
- **At the machine, before anything moves** (added after an independent review, 2026-12-18): a request alone moves,
  heats and fires nothing. The person turns the key off and on, which drops the chain and the laser's supply; this
  step is skipped when the chain is already open, as after the lid or the E-stop. If K7 dropped, they press the
  loop pump's START, then SAFETY RESET. All of it must happen within `Hold.gate_timeout_s` (900 s, an estimate), or the
  request lapses with a warning (RESUME_GATE) and the build stays held. A request made while the Pi isn't answering
  waits for it.
- **The resume:** purge back under the start O₂, heat, home the recoater hot, and move the piston to that layer's
  height (never above it, because a part is on the plate). A piston that still has its reference is not homed again;
  one that lost it (the E-stop takes K8) is homed with the scale's zero kept (§17.1, PR 689). Without the percent O₂ sensor, if the trace cell was shut
  (the lid open over 2 min in the hold, or any take-up), the box is first vented under 60 °C so that the purge
  starts from air (§16.3). The screw piston's latched flags (its alarm, the
  over-travel switch, the watchdog, a home not found) are cleared first, with a warning (STAGE_LATCH_CLEARED). In the
  hold they only warn (STAGE_LATCHED). The chain must stay closed until the laser is armed: opening it holds the build
  again. Then LASER START by hand, since the key's turn dropped the laser's supply.
- **What is redone:** the interrupted layer is spread again at the same height, and only what its list hadn't
  melted is marked (PR 683, Dec 31). The XY2-100 controller's report of the frames it sent says where the beam
  stopped (`Xy2Scan.cut_point`, the beam a timelag behind the commands). The layer is picked up from that point on
  that vector (`scanprog.remainder`; a last piece under the 60 um floor is left to the melt pool), and the log says
  where (hold CUT, hold PICKUP). The state file carries it, so a take-up picks up the same way. If the card can't
  tell where it stopped, or the layer as released isn't the one that was cut, the whole layer is marked again, and
  a warning PICKUP says what is melted twice. There are two exceptions:
  - a fault in the dwell after a layer's scan goes on with the next layer, since that layer was scanned whole;
  - a hold asked for (`request_hold`, OPERATOR_HOLD) waits for the scan under way to end, and holds before the next
    layer.

  The new row has `redo = 1`, and the summary lists each hold's code, layer, next layer, length and resume time.
- **Limits:**
  - 10 h in one hold (HOLD_TIMEOUT): AlSi10Mg paused 1-10 h kept its tensile properties, 16 h did not (Moser et al.
    2024, in [`../../reliability/maintenance-plan.md`](../../reliability/maintenance-plan.md));
  - a third hold on the same layer;
  - the Pi silent for 5 min in a hold (estimate);
  - any fault during the hold itself.

  Each of these ends the build. Keep held builds out of fatigue tests unless the mark at that layer is machined away
  (the maintenance plan's rule).
- **In simulation** (model): a lid was opened on layer 3, and the resume was asked for 300 s later. The hold lasted
  303 s, the last 3 s for SAFETY RESET, and the resume took 9 s, because the box was still inert and hot. All 8
  layers were finished. After a 300 s power cut on the UPS, the resume took 263 s, because the heaters had been off.
- **A supervisor that died** (a crash, or a power cut that took its computer down: under the cap the Pi, §15):
  - The state file is rewritten at the start (`starting`), after every layer (`running`), in a hold (`held`), and at
    a safe stop mid-build (`ended`) or the end (`done`).
  - Each run also holds an OS lock on `<name>.lock` (`fcntl.flock` on Linux, `msvcrt.locking` on the Windows PC), and
    the kernel drops the lock when the process dies.
  - `resume` therefore sends the request file only to a supervisor that is still running. A `running`, `held` or
    `starting` file with nobody holding the lock is taken up like an `ended` one: a new run, `<name>-r1`, starting at
    the layer that was in progress (`Supervisor.run(layers, resume_layer=k)`). The take-up waits for the same key
    turn and SAFETY RESET before it purges, heats or moves anything.
  - A build is taken up once. Under the build's lock, `resume` marks its state file `taken_up_by`, and a second
    `resume` refuses.
  - A HOLD_TIMEOUT end is never taken up. A BACK_REFLECTION end (faults.py: inspect the plate and the layer first)
    and a layer that reached the hold limit are taken up only with `--inspected`.
  - A second run of a build that is still running is refused before anything moves.
  - The state and request files are written to a temporary file, fsync'd and renamed (`runlock.write_durably`), so a
    power cut leaves the old file or the new one, never a torn one.
  - Keep the log directory on a local drive that keeps its writes. A lock on a network share may not hold, and on the
    Pi's read-only root the state file would be in RAM and gone after a power cut. Under the cap that drive is a USB
    drive of its own on the Pi ([`recovery.md`](recovery.md) §3.1).

### 14.2 What hold and resume needs from a UPS

Chapter 8 (8.0084) asks for a UPS on the controls. Hold and resume needs five things from it.

1. **The right loads on it.** The UPS should carry:
   - the Pi, which runs `ftctl` under the cap (§15); on the fallback route, the PC and its monitor as well;
   - the 24 V control supply: the G9SE, the K1-K7 coils, the valves, both box O₂ instruments, the room O₂ monitor, the
     SOLOs and the CN708;
   - the stages' 48 V supply.

   Leave off the laser (circuit A), the heater supply, the scan head's ±15 V, the chiller, the loop's pump and the
   lit door sign. From the power budget's rows, that is about 300 W typical and 640 W at most (estimate: the rows'
   own estimates).
   **The argon valves and the room O₂ monitor must be on the same backed-up supply.** In a cut the argon keeps
   flowing from the cylinder through the 24 V valves, and K4, held by the room monitor's relay, is what closes it if
   the room's O₂ falls. A building-wide cut may stop the room's ventilation too.
2. **A runtime long enough to end cleanly.** The Eaton 5PX1500RTG2 drawn for PR 266's machine
   ([`../../electrical-bom.csv`](../../electrical-bom.csv) E9-12; about $1,000 at CDW on 2026-11-22) is rated for
   5 min at full load (1,440 W) and 15 min at half load (Eaton's and Tripp Lite's listings, read 2026-12-17; Eaton
   says ±15 %). A power law through those two points gives about 18 min at 640 W and about 60 min at 300 W (model;
   the light-load end is the least certain). `Ups.shutdown_after_s` is 600 s (estimate). After that long on battery,
   or at once when the UPS reports low battery, the hold ends the build with the state file `ended`, and the computer
   can shut down cleanly.
3. **A signal that the mains are off.** By default this comes from the UPS's USB port into the Pi, read by NUT, for
   nothing:
   - `apt install nut`, then `usbhid-ups` and `upsd` ([`recovery.md`](recovery.md) §7.1);
   - start the Pi node with `--ups-nut eaton@127.0.0.1`;
   - it gives ON_BATTERY, LOW_BATTERY and UPS_OK.

   NUT's `usbhid-ups` covers Eaton's USB models and has a device report for the 5PX. Check the G2 with `upsc eaton`
   when it arrives. The alternative is Eaton's Industrial Relay Card-MS in the UPS's slot, with its K2 contact into
   the input module's input 8. It costs about $760-1,200 (US retailers, search 2026-12-17) and gives no low-battery
   input (`Config.ups.signal = "relay"`). A UPS that stops answering is a warning (UPS_LINK), not a hold.
4. **What the supervisor does on battery.**
   - POWER_LOST holds the build (with holds off, it ends it). The laser and the heater supply are already dark, and
     the plate cools.
   - When the mains come back (MAINS_BACK), the hold turns the heaters on again while O₂ < 1 %, and waits for a
     person.
   - `--ups` in `simulate` models it, with `power_cut@...` as the fault.
5. **Nothing restarts on its own.** That stays as it is: the G9SE needs SAFETY RESET, the laser LASER START, and the
   loop's pump START (K7 is sealed in). The resume asks for each. If the chain stayed closed through the cut, it
   also asks for a turn of the key first, so that SAFETY RESET and LASER START are always pressed by hand (§14.1).

**Without a UPS** (the machine under the cap: the UPS is a `later` line), the Pi dies with the build, and `ftctl` with
it:
- the argon valves close (they are normally closed), so the box sits sealed while air leaks in at its leak rate;
- the plate cools;
- the state file still says `running`, so `resume` takes the build up from the layer that was in progress. The
  file is on a partition of the Pi's card that the read-only root leaves writable ([`recovery.md`](recovery.md)
  §3.1), so it outlives the cut.

How long the cut lasted is up to a person to judge, from the state file's UTC time: the 10 h limit isn't counted with
no process running. The 5PX is line-interactive. It switches to battery in a few ms, which the hold-up times of the
Pi's 5 V supply (or the fallback PC's) and the 24 V supply should cover (estimate: check both data sheets).

### 14.3 Stroke load, per stroke and per layer (causes P1, R2)

Firmware 7 Zaber controllers can't read their motor current ("No firmware 7.xx controllers support reading the current
draw", Zaber's ASCII protocol manual). Both stages have encoders, though, and `encoder.pos.error` (pos − encoder.pos)
is the stepper's load angle. Under a load F the rotor lags by asin(F / F_pullout) of a quarter electrical cycle,
which is one full step at pull-out, so load = sin(error / full step × 90°) (`stroke.py`).

- **Full steps:**
  - the piston's X-VSR20A-E01: 6.096 µm, with 0.61 µm encoder counts;
  - the recoater's X-LSM150B-E03: 12.192 µm, with 3.048 µm counts.

  Both are Zaber's default 64 microsteps (`hw/zaber.py`).
- **The checks:**
  - a warning at 50 % of pull-out, and STROKE_LOAD at 85 % (estimates);
  - the recoater stops at 50 %, because a blade at half the stage's force has hit something (a curled edge, a part
    standing proud);
  - a warning when the piston's median over its last 5 strokes is 0.2 over its first 5 (fines in the 0.1 mm gap:
    vacuum it);
  - the start-up's up-stroke to the build start runs at 50 % current and must not stall, which means a drag under
    about 50 of the stage's 100 N.
- **The log:** each layer's row has `piston_err_um`, `piston_load`, `spread_err_um`, `spread_load`, `return_err_um` and
  `return_load`, and the summary has each axis's median, maximum and baseline.
- **In simulation** (model): a 70 N drag on the piston gives 4 warnings at 71 % over 8 layers, a 95 N jam stops it
  at 95 %, and a 12 N blade hit stops the recoater at 71 %.
- **To check on the machine:** one recoater count reads 38 %, two read 71 % and three read 92 %. The recoater's stop
  is therefore two counts. Set `warn_load` and `stop_load` from the first 100 empty strokes at the build speed, and if
  those read two counts, lean on the stall flag (FS) instead.

### 14.4 The camera frame of each spread (cause R2, short feeds)

- **The capture:** the HQ camera on the Pi (Picamera2, RGB). The frame is binned 6× on the Pi, sent to the PC
  compressed (op `capture`), and saved as `frames/<layer>-<tag>.npy`.
- **The check** (`spread.check`):
  1. take the bed (the scan field's outline less 1 mm) and flatten the lighting with a robust quadratic fit;
  2. **bare patches:** local texture under 0.45 × the powder's, which is smooth metal showing;
  3. **bumps:** the 3 × 3-smoothed frame off its median by 6 robust sigmas, away from the bare patches.

  The pass marks are 0.3 mm² of bumps and 1.5 mm² bare (estimates: set them from the first builds' frames, with
  `px_mm` and `center_px` from a frame of the bare plate).
- **Bumps** raise SPREAD_CHECK at once: no re-spread, because the blade would hit them. **Bare** gets one re-spread,
  then SPREAD_CHECK. The row has `spread_bump_mm2`, `spread_bare_mm2` and `respreads`.
- **On synthetic frames** of the Ø40, Ø25 and T3 beds (model): clean frames read 0 and 0, a bump reads about
  2.1 mm², a bare patch about 3.9 mm², and a frame takes 17-100 ms on the runner. No real frame has been checked.

### 14.5 PicoScope acquisition

- **The driver:** `hw/picoscope.py` drives the 4824A through picosdk's `ps4000a`: OpenUnit, SetChannel, SetDataBuffer,
  RunStreaming, then GetStreamingLatestValues in a thread, then Stop.
- **What it records:** each layer's list from 50 ms before it to 50 ms after, at 1 MS/s on six channels. A is the
  photodiode, B the AE sensor, C LASERON, D the layer marker, E the laser's power monitor and F BUSY. That is inside
  the 4824A's 20 MS/s of shared streaming (io-list P-09). Under the cap, issue 551's scan controller brings LASERON
  and the layer marker out on its J7 header for C and D (AUX2 and AUX1, its `design/spec.md`).
- **The file:** `<name>-scope.h5`, with one group a layer (`layer_00005`, plus `_redo1` for a redone layer). Each group
  holds 16-bit counts with LZF and the attributes `t0` (the supervisor's clock), `dt` and `volts_per_count`.
- **Size:** about 40 MB a layer before compression for a 3.2 s list, so about 20 GB for 500 layers (model). Give the
  computer that records a data disk. Under the cap that is the Pi, with no PC beside it, and the PicoScope is a
  `later` line (MON8): before buying, check that Pico's Linux packages have a `ps4000a` build for the Pi's 64-bit OS.
- **Tested** against a fake `ps4000a` that checks the calls, their order and the units. `--recorder` in `simulate`
  writes a 1 kHz stand-in.

### 14.6 Dew point at arming (SHT45)

- **The sensor:** an SHT45 (Adafruit 5665, `parts-loop.csv` W29) on the Pi's I2C1 (GPIO 2 and 3, address 0x44), read
  with smbus2. It takes a high-repeatability measurement (0xFD), checks the CRC-8, and reads NaN after two failed
  reads, so a lost sensor never reads as dry. The dew point is the Magnus formula with Sonntag's constants
  (17.62, 243.12 °C).
- **The supply** is the loop SOLO's PV (Modbus address 4). Without it, the check takes the low trip, 20.5 °C: the
  coldest the supply can be while K6 holds.
- **The checks:** arming is refused (DEW_POINT) when the dew point is within 2 K of the loop's supply
  ([`../cooling/README.md`](../cooling/README.md) §2.4) or the sensor reads nothing. While armed, it's a warning
  inside the margin and DEW_POINT once the dew point reaches the supply.
- **In simulation:** at 22 °C and 95 % RH (dew point 21.2 °C) with the supply at 20.6 °C, arming is refused, with the
  numbers in the message.

### 14.7 The cooling loop's relays: K6 and K7

`io-list.csv` already uses K5 for the door sign's relay (S-16), so the cooling string's relay is **K6** (W-01): the
force-guided Omron G7SA-3A1B (3 NO + 1 NC) of [`../cooling/README.md`](../cooling/README.md) §2.5 and `parts-loop.csv`
W28, which called it K5 until issue 490.

- **K6's coil** is held through flow switch 1 (laser branch), flow switch 2 (head), the tank's low-level switch, the
  loop SOLO's two alarms and the leak detector's first contact.
- **NO1 and NO2** sit in the G9SE's two channels, so a cooling trip opens the laser's loops in hardware.
- **NO3 is WATER_OK and the NC is K6_RELEASED.** The two read the same level only with a welded contact, a broken wire
  or no relay in the socket, which is COOLING_FAULT and refuses arming. WATER_OK reads high when the loop is good, as
  it always has in `ftctl` (§2.5 used to put K5's NC on WATER_OK, which read high when the loop had *failed*).
- **K7**, the pump's contactor (W-02), is sealed in by START and dropped by STOP, by the leak detector's second contact
  or by a power cut. Its aux contact is PUMP_ON. Arming with the pump off asks for START.
- **COOLING_FAULT names the cause**, checked in this order:
  1. the input module not answering;
  2. K6 disagreeing with itself;
  3. the pump off;
  4. the supply outside 20.5-25.5 °C (the SOLO's alarms);
  5. otherwise, a flow switch, the tank's level or the leak detector.

### 14.8 An input per safety contact

The chain is one series string, so SAFETY_OK going low said only that *some* contact opened. Now each device's own
spare contact goes to an 8-input RS-485 module on the SOLOs' bus (Waveshare Modbus RTU IO 8CH, address 3; io-list
P-10). It reads:
- the E-stop's fourth block (NC);
- the lid switch's NO (moved from GPIO 3);
- the beam-tube switch's NO (the third contact of its D4NS-2CF: `parts.csv` S5 buys two, the lid's and the tube's);
- the key's fourth block;
- K6 (WATER_OK and K6_RELEASED) and K7 (PUMP_ON);
- the UPS's relay card, if it is fitted.

The rows are S-18 to S-21, W-01, W-02 and U-01.

- **Never a tap on the chain.** A tap wire shorted to 24 V would bridge every contact upstream of it.
- **The temperature switches:** the four 75 °C switches have no spare contact, so their parts' thermocouples name
  them once they read within 10 K of 75 °C.
- **INTERLOCK_OPEN names the open device**, for example "safety relay open: the beam tube is off". When the chain is
  open but every monitor reads closed and both parts are cool, the message lists what is left: a temperature switch
  that failed open, a channel mismatch latched in the G9SE (open the lid, close it, SAFETY RESET), or the wiring.
- **GPIO 2 and 3** carry I2C1 for the SHT45 now, so WATER_OK and LID_CLOSED moved to the module, and the opto board
  (P-04) has 8 channels in use.
- **A module that doesn't answer** reads DI_OK False with every input open, which is never a good reading. That gives
  the DI_LINK warning, and COOLING_FAULT if armed.
- **Setup:** the module ships as address 1, which is the plate SOLO's. Set it to 3 alone on the bus first
  ([`recovery.md`](recovery.md) §7.2).

### 14.9 The monthly checks (`commission.monthly_checks`)

The maintenance plan's monthly list (cause X3), scripted. Each check is a function that takes the instrument as a
callback, and `monthly_checks` writes `monthly-<date>.json` with a ready `downtime-log.csv` row:

| Check | How | Pass (estimate unless noted) |
|---|---|---|
| Laser power | 100, 200 and 350 W into the calorimetric dump (parts.csv L9), 30 s each | within 10 % of the set point and 5 % of last month's reading |
| Focus ladder and scanner grid | the first-light ladder (§8); the grid is read off the witness plate | by eye, as in §8 |
| Room O₂ monitor | bump test with its kit (parts.csv S23): its relay and its 4-20 mA both go low | within 120 s |
| Interlocks | each device alone (E-stop, key, lid, beam tube, water), laser disarmed: the chain opens, the device's own monitor input names it, and RESET closes the chain again | all |
| Leak | +10 mbar, closed, 10 min, read every 10 s | decay ≤ 5 mbar, and ≤ 1.5 × the first month's |
| Thermocouples | each against a reference thermometer | IEC 60584-1 class 2 (± the larger of 2.5 °C and 0.75 % of t, a standard) plus 0.5 °C for the reference |
| Heater leads | by eye: each lead's strain relief and insulation; the person's finding goes in the record (`heater_leads=dict(ok=..., note=...)`) | no cracked insulation, no strain on a terminal; not recorded is listed as skipped |

### 14.10 Not done

- **Nothing ran on the machine.** That covers the input module, the SHT45, NUT on the 5PX G2, the PicoScope's
  driver, the Pi camera, the stages' following error, the screw piston's firmware and the X-LSM150A's drift check
  (§15).
- **Pass marks are estimates:** the spread check's, the stroke loads, and the monthly checks' tolerances. Set them from
  the first builds.
- **Not in `parts.csv`:** the UPS (it is in PR 266's machine, `bom.csv` D2), the input module and the relay card. Under
  the $35,000 cap they are `later`, with the SHT45 and the PicoScope; [`bom-rows-490.csv`](bom-rows-490.csv) lists
  them with their phase (§15.6).
- **No operator UI:** prompts are console messages and log events.
- **The resume's steps at the machine aren't in the written procedures yet.** That is the key turned off and on, the
  pump's START, and SAFETY RESET within 15 min (§14.1). PR 505 (procedures, open on 2026-12-18) should add them, with
  [`recovery.md`](recovery.md)'s start-of-day checks: `findmnt /srv/ft1` and the last upload's time.
- **No command runs a build on the machine yet.** `simulate` builds the supervisor from the simulated backends; a `run`
  command that builds it from the real ones (the Pi node, the stages, the laser, and under the cap PR 556's `Xy2Scan`)
  is still to write. [`recovery.md`](recovery.md)'s `--out /srv/ft1/builds` is meant for it.
- **Recovery:** imaging the Pi's SD card (and the fallback PC's disk), a read-only root on the Pi, the build data on a
  partition of the card that stays writable and copied to the cloud every 5 min, the node as a service, the Pi's
  hardware watchdog and the spares are in [`recovery.md`](recovery.md).

## 15. FT-1 under the $35,000 cap (issue 544): the screw piston, the used X-LSM150A, and what waits (2026-12-17)

FT-1 is now bought under a $35,000 hardware cap ([`../budget-35k/README.md`](../budget-35k/README.md)). Two of its
stages change and several of §14's devices become `later` lines. `Config().now_set()` is that machine, and
`python -m ftctl simulate --now` runs it; the default `Config()` is still the Zaber pair, the upgrade. The tests are
in `tests/test_now_set_544.py` (20).

| Under the cap | `now_set()` | What ftctl does |
|---|---|---|
| no PC (C1: later); issue 551's scan controller (add A30) drives the head | nothing yet: the scan card is PR 556's `Xy2Scan` (§15.3) | runs on the Pi 5 beside its I/O node (127.0.0.1:5055), with its logs and state files on a writable partition of its card, copied to the cloud every 5 min ([`recovery.md`](recovery.md) §3.1) |
| the BYU-built screw piston (adds A07-A16) in place of the X-VSR20A-E01 | `stages.piston = "screw"` | drives it through its Teensy (§15.1) |
| the used X-LSM150A (add A17) in place of the X-LSM150B-E03 | `stages.recoater = "X-LSM150A"`, `spread_speed` 26 mm/s | caps it and checks its drift on the home sensor (§15.2) |
| no layer camera or its lights (MON1, MON2: later) | `camera = False`, `spread.enabled = False` | no frames and no spread check: spreading is judged by eye through the door on the test layers |
| no PicoScope (MON8: later) | `recorder.fitted = False` | no per-layer traces; the interlock drop-timing check borrows a department scope (budget cut 1) |
| the TEYU CW-6000DN chiller (add A06) in place of the loop (L10w: later) | `cooling.water_loop = False`, `chiller = True` | WATER_OK is the head's flow switch (L11); K6, K7 and the loop SOLO are the loop's |
| no SHT45 (B0334, bought with the loop) | `cooling.room_sensor = False` | the dew point isn't checked: DEW_POINT_UNCHECKED, a warning at arming. With an SHT45 fitted it is checked against the chiller's set point, `chiller_C` (22 °C) |
| no input module for the monitor inputs (io-list P-10) | `contacts.monitored = False` | a trip says the chain is open, not which contact; WATER_OK and LID_CLOSED stay on GPIO 2 and 3, as before issue 490 (`pinode --no-di --no-sht45`) |
| no UPS | `ups.fitted = False` | a power cut takes the Pi, and `ftctl` with it, down; `python -m ftctl resume` takes the build up from its state file (§14.1) |

### 15.1 The screw piston: `hw/stepdir.py` and `firmware/steppiston/`

The piston is issue 435's screw stage: an SFU1204 C7 ball screw (4 mm lead), a closed-loop NEMA 17 on a StepperOnline
CL42T V4.1, inductive home (bottom) and over-travel (top) switches, and an AS5311 scale on the platen (`Config.screw`;
io-list M-20 to M-27, M-30 and M-31). A Teensy 4.1 makes the pulses ([`steppiston.ino`](firmware/steppiston/steppiston.ino); it
compiles with teensy:avr 1.62.0 but hasn't run on hardware). `ftctl` speaks a line protocol to it over USB serial
(`StepDirAxis`, the same `Axis` as the Zaber stages; the protocol is in the module's docstring). `FakeController`
models the firmware for the tests and the simulation.

- **Pulses:** 4000 a turn, so 1 µm a pulse at the platen; up to 10 mm/s; a trapezoid in a 10 µs timer.
- **Home:** down at 2 mm/s to the switch, up 1 mm, down at 0.2 mm/s, then zero the pulses and the scale. The switch
  repeats to 0.10 mm (spec sheet, `Config.screw.home_repeat_um`). That is enough for one home, because each layer is
  a move relative to the build start and the scale checks each step. It is not enough for a second home in the same
  build: 0.10 mm is over three layers. So a home in the middle of a build (`H <fast> <slow> <backoff> 1`) zeroes the
  pulses but keeps the scale's zero, and reports how far the switch tripped from it (§17.1).
- **Stops in the firmware, within a pulse:**
  - the CL42T's ALM (a position error its loop can't correct): flag FA;
  - the over-travel switch on an upward move: flag FE;
  - 2 s without a request during a move: flag FW.

  The scale's status bits give FQ. Each flag is a STAGE_FAULT, named in the driver's words.
- **The stroke check reads the scale, not a load angle.** The scale is on the platen, so pulses less scale is the
  drive's lag: the coupler and the nut under load.
  - At about 20 N/µm (an estimate), the O-rings' 23 N hot drag is about 1.2 µm.
  - `Config.screw.warn_um` (4 µm, about 80 N) is a warning. `stop_um` (10 µm, about 200 N, two thirds of the
    usable 294 N) is STROKE_LOAD, which holds the build.
  - `stroke.py` judges it in µm (`limits_um`), and its load column is the share of the stop limit.
  - Both limits are estimates. Set them from the drive's measured stiffness: weights on the platen, the lag read
    at rest.
- **No reduced-current margin stroke:** `ftctl` can't set the CL42T's current. The ALM covers a stall.
- **Commissioning checks, before the first move with the screw coupled:**
  - the CL42T's input-level switch on 5 V for the 74AHCT125 buffer (S3, 24 V from the factory, as PR 554 reads its
    manual; the manual's download was behind a bot check for this run). Its inputs take 7-16 mA and pulses of
    2.5 µs or more (StepperOnline's kit page, read through the Pi rig on 2026-12-17); the firmware's pulses are 10 µs;
  - ENA's and ALM's polarity, and the driver's position-error alarm limit (StepperOnline's tuning software);
  - `DIR_SIGN` and `SCALE_SIGN`;
  - the switch levels at the Teensy (24 V through 24k / 3.0k: about 2.7 V) and STAGES_ON's (5.1k / 620R: about
    2.6 V). Each has 10k in series with its pin. The values keep the pins at or under 3.3 V with the 24 V supply
    anywhere in its 24-28 V adjustment, and read high at 24 V
    ([`tests/test_input_dividers.py`](tests/test_input_dividers.py)). The first values (22k / 3.3k and
    4.7k / 680R) gave 3.65 V and 3.54 V at 28 V;
  - the T3 bed's 85 mm stroke in `Config.screw.travel_mm` and `Motion.piston_travel_mm`.

- **PR 554's board** ([issue 552](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/552), merged on
  2026-12-17; [`custom-pcbs/`](custom-pcbs/README.md)) is a custom piston and hopper board: a Pico 2 in place of this
  Teensy and its perfboard, which also measures the piston's and the recoater's supply currents through each stroke.
  Its README says issue 490's stroke check reads only a Zaber encoder; this section's scale check covers the screw
  piston, and §15.2's drift check the X-LSM150A. The board isn't on budget-35k's `now` list, which still has the
  Teensy (A11): issue 551's scan controller left $49 of headroom. If the board is built, `hw/stepdir.py` needs no
  change as long as its firmware speaks the same line protocol over USB serial, and its current traces become a
  second load source for `stroke.py`. Until then the Teensy route uses only bought parts.

### 15.2 The used X-LSM150A: drift check, capped current, 26 mm/s

The X-LSM150A has no encoder, so a lost step isn't seen when it happens and there is no stall flag (`Config.rehome`).

- **Its stroke check is a drift check.** It runs every `every_layers` (5) layers, after the return stroke, and before
  a resume's home:
  1. ftctl sends `tools gotolimit home neg 1 0`. The stage retracts to its Hall sensor's edge without updating its
     position (Zaber ASCII protocol manual, firmware 7.07 and later).
  2. It reads `pos` less `limit.home.preset`: the steps the stage lost since its last home.
  3. Then it homes.

  Over `stop_um` (50 µm, the stage's unidirectional accuracy) the drift is STROKE_LOAD, which holds the build: the
  blade slipped on something. Over `warn_um` (6.1 µm, an estimate) it is a warning. A slip loses whole electrical
  cycles, so at least 12.2 µm (four full steps of 3.048 µm), and the sensor repeats to under 3 µm (zaber.com): 6.1 µm
  sits between the two. Each reading goes in the layer's row (`recoater_drift_um`) and the summary. A resume logs the
  reading without judging it (the hold already has its cause).
- **So it is homed at every start, every 5 layers and after every fault:** a held fault's resume homes it, and a fault
  that ends the build leaves it to the next start's home.
- **Capped:** at connect, `driver.current.run` is set to 60 % of the stage's own (`run_current`, an estimate), and
  `maxspeed` to 26 mm/s. A blade that meets a curled part then slips instead of pushing it over, and the drift check
  finds the slip. Set the cap at commissioning: the lowest current at which 50 spread strokes lose nothing, plus
  margin.
- **26 mm/s, not 40:** `now_set()` spreads at the stage's top speed, and `Supervisor.move` plans every move at the
  speed the stage will run. The powder studies spread at 40 mm/s, so the dose and the layer's quality need checking
  again at 26 mm/s on the first test layers.
- **Check on arrival:**
  - the firmware (`/get version`): with older firmware the controller refuses `tools gotolimit`, and ftctl re-homes
    without a reading (REHOME_NO_DRIFT);
  - whether `tools gotolimit` travels past `limit.min` when the stage has gained steps (a negative drift).

### 15.3 Issue 549's XY2-100 controller

[Issue 549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549) takes out the RTC4 and its Windows
PC: a Raspberry Pi Pico 2 speaks XY2-100 to the head, driven from Linux. budget-35k (merged) now buys it as issue
551's scan controller board (add A30; [PR 555](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/555),
merged on 2026-12-17; [`scan-controller/`](scan-controller/README.md)), moves the PC (C1) to `later`, and keeps the
RTC4 card as the fallback. So under the cap `ftctl` runs on the Pi 5. Issue 549's run writes the driver
([PR 556](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/556)'s `hw/xy2.py`, `Xy2Scan`, still open on
2026-12-18). This branch doesn't, and keeps `hw/rtc4.py` working. What this section's features need from it:

- **The interface:** `Xy2Scan` is a `ScanCard`, as `hw/rtc4.py` is (`hw/interfaces.py`: `open`, `load_layer`,
  `start`, `busy`, `stop`, `head_status`, `last_error`), so holds, resumes and the checks need no change for it.
- **Holds:** a hold, a safe stop and a power cut all stop the list through `ScanCard.stop()`, so its `stop()` must
  drop the laser gate at once. PR 556's controller also runs a heartbeat watchdog, which covers a supervisor that
  dies.
- **The recorder:** the PicoScope (later) records LASERON and the layer marker on channels C and D. Issue 551's board
  brings out both on J7 (AUX2 and AUX1), so `Xy2Scan` should hold AUX1 high around each layer's list, as the RTC
  holds its DIGITAL OUT1 (io-list R-02).
- **No overlap:** the piston's Teensy is a board of its own and shares nothing with an XY2-100 controller but the
  Pi's USB ports and the spares shelf. Both enumerate as USB serial ports, so name them by their USB serial numbers
  (`/dev/serial/by-id/...`) rather than `/dev/ttyACM0` and `/dev/ttyACM1`, whose order can swap at a boot.

### 15.4 Hold and resume on these stages

A hold stops both stages where they are. A resume homes the X-LSM150A hot, after its drift reading (§14.1). The
screw piston is left where it is if it kept its reference, and is homed with the scale's zero kept if it lost it
(§17.1). The redone layer starts with the recoater homed, so it gets no drift check of its own. The recovery
procedure is in [`recovery.md`](recovery.md).

### 15.5 Fault codes

None added: the drift check and the scale's lag are STROKE_LOAD, the driver's flags STAGE_FAULT. Still 32.

### 15.6 What the issue 490 features need that the cap doesn't buy now

[`bom-rows-490.csv`](bom-rows-490.csv) lists the parts each issue 490 feature needs: 23 rows, each with its phase,
and with `already_in` naming any row of `bom-full` or `parts.csv` that has it already, so `new_usd` counts nothing
twice.

- **Now: about $7** (a Mouser API read, a page price and an estimate): the screw piston's interface on a perfboard,
  with a 74AHCT125 buffer for STEP, DIR and ENA, and the two switches' 24k / 3.0k dividers (R490-01 to R490-03). They
  aren't in
  [`../budget-35k/adds.csv`](../budget-35k/adds.csv) yet. They fit in its $49 of headroom, and belong with A11 (the
  Teensy) the next time `budget.py` runs. The beam-tube switch's NO needs nothing new: S5 buys two D4NS-2CF. The
  build data and the card's images need no drive of their own: the data sit on a partition of the Pi's card, and
  both go up to the lab's cloud storage ([`recovery.md`](recovery.md) §1, §3.1).
- **Later: about $2,000 of new rows ($1,756),** $1,138 of it the UPS. The input module (R490-06, $24) and the two
  contact blocks are the cheapest to bring forward: with them a trip names the open contact. The layer camera, the
  PicoScope, the SHT45, K6 and the bump-test kit are already `later` rows in `bom-full` or `parts.csv`.
- **`bom-full/check.py --cap` still passes:** $34,951 against $35,000, as on the base branch after issue 551's board
  (2026-12-18). The $7 above would make it about $34,958.

## 16. One program for the real machine (PR 683, 2026-12-31)

Request 1 of the December audit's fixes ([`../audit-dec26/fixes/requests/1-real-machine.md`](../audit-dec26/fixes/requests/1-real-machine.md)),
with Sterling's updates of Dec 31: join the versions of the control program into one that can run the machine.
This branch starts from PR 674 (PR 556 with both audit patches) and joins:

- **PR 510 through PR 676:** hold and resume, the screw piston's Teensy, the monthly `interlock_monitor_check`, and
  the heater fixes;
- **PR 562 through PR 677:** the build modules, `--no-pct`, the BYU screw drive, and the heater fixes;
- **PR 669's `control/` diff** (merged on `claude/desktop-lpbf-fast-track`): C-38's lid and E-stop checks;
- **PR 675's wire list:** the Pi's pins and the relays' names. The stages' 48 V contactor is K8.

Every test from the four sources is kept, `test_unarmed_stops.py` and PR 510's monthly `interlock_monitor_check`
among them. PR 556's `tests/pr510_join.py` settled the merge's conflicts and is retired.

**One conflict is left for the machine to settle:** PR 510's screw piston firmware homes down, PR 562's BYU screw
drive homes up. The joined code keeps both in simulation, and `make_machine` refuses the BYU drive on real ports
until one firmware is chosen.

### 16.1 Decision 20 (c): the lid or the E-stop in the middle of a print

Sterling chose (c) on Dec 31. In a hold, the lid open, the E-stop pressed or K1 off with heat commanded switches
the heaters off until the resume's SAFETY RESET. After that the build can be finished (§14.1). Following
[`c38-fable-check.md`](../audit-dec26/recheck/c38-fable-check.md) §4:

- **A hold begun by one of them starts cold.** HEAT_EN is never written on in it: no one-second blip.
- **K1's pickup time** (`K1_PICKUP_S`, 1 s) is used in the hold's check, as in the main one.
- **The argon:** once the lid has been open 2 min in a hold (`Hold.lid_gas_s`, all its openings together), both
  argon valves and the trace sample shut until it is closed. The same now holds in the cool-down (§16.5). With the
  program cut off or gone, the Pi node does it itself (`hw/pinode.py`, `WATCHDOG_GAS`).
- **A lost link** switches the heaters off at the start of its hold (Sterling's setting), and so does a write the
  Pi doesn't answer.
- The two "1a hold, lid" cases (`tests/test_xy2_pr510.py`, fake and core), which failed on the joined code until
  the decision, pass on this behavior with what they expected unchanged. They also check that nothing heated in the
  hold.

Holds are still **off by default** (PR 510: until the first builds and the LSO's and EHS's review). Without `--hold`,
a lid or an E-stop ends the build with the heaters off, and `python -m ftctl run --resume` (or `resume`) takes it up
from its state file.

### 16.2 K8: the E-stop takes the stages' power away

K8's coil is fed through the E-stop's third contact and seals in after STAGES ON, so the E-stop, or the loss of its
24 V, takes the power from both stages until STAGES ON is pressed with the E-stop turned out. The program notices it
three ways: a Zaber stops answering, the screw piston's Teensy reports STAGES_ON low (`FP`, from K8's aux contact on
pin 8), and a Zaber wakes with no reference (`WR`). Then it marks both positions unknown and refuses every move until
both are homed again. At power-up the start-up asks for STAGES ON first. In a hold, the resume's gate asks for it
before SAFETY RESET. K8 lost without the E-stop ends the build with STAGE_FAULT, naming K8 (a stage fault isn't a
hold code). The cases are in `tests/test_k8_stages_power.py`.

### 16.3 C-01, and decisions 5 and 22 both ways

- **`--absent-tc stage`** (`Thermal.absent_tcs`): a monitoring thermocouple with no probe yet reads open, and
  the program doesn't count it as a fault. `simulate --now --no-pct --absent-tc stage` runs from the purge to the vent.
- **Decision 5 is still open,** so both cases run: `--no-pct` (no percent O₂ sensor, a timed vent) and the default
  (the sensor fitted). The defaults are unchanged.
- **A cost of the no-sensor case, for decision 5.** Without the sensor, the trace cell can't tell an inert box from a
  cell that isn't sampling. Its check holds only for a purge that starts from air. So a resume or a take-up whose
  cell was shut (a hold with the lid open over 2 min, or any take-up) first lets the plate cool under 60 °C on the
  idle flow, vents the box 7 min, and then purges (`Supervisor._air_first`). In the simulation that adds 52 min to a
  take-up straight after a fault, 45 of them the plate cooling from 200 °C, and 7 min once the plate is cold. With
  the sensor fitted, the purge starts at once. The fault campaign found this (`fault-campaign.md`, finding 7).
- **Decision 22** is the same: `--no-di` runs without the input module, and the default has it.

### 16.4 The commands for the machine (`ftctl/machine.py`)

A ports file says where each device is ([`ports.example.toml`](ports.example.toml): every device `"sim"`, or none of
them). `make_machine(ports)` opens the Pi node, the host beat, the XY2-100 board, the laser, the Zaber chain and the
screw piston. If one doesn't answer, it closes the rest and names it. Every command takes the one machine lock.
The host beat's Pico is required: without `[beat] port`, the machine is refused unless `driven_by` says what else
holds the board's IN4 (§17.3).

| Command | What it does |
|---|---|
| `run --ports P --dry-run` | opens each device and checks it as the start would; switches nothing on. Exit 1 names a missing device or a failed check |
| `run --ports P --program part.npz` | a build. `--resume` takes up an ended build from its state file (PR 510's resume) |
| `stop [--abort]` | ends the running build after the layer under way, or now |
| `jog piston\|recoater --to/--by/--home/--dose` | one move through the supervisor's checks (C-38, K8, travel). `--to` takes a position or a name: `left`, `right`, `bottom`, `level`, `top` |
| `valve ARGON ... --for S` | opens gas valves for a time, then shuts them; HEAT_EN isn't a valve |
| `vent` | the cool-down and the vent after a safe stop |
| `guide on\|off` | the guide beam, with the laser's emission off |
| `lists square\|grid [--show]` | A4's guide-beam square and 5 × 5 grid, checked as lists. `--show` steps the guide beam over the points |
| `commission <routine>` | a commissioning routine, answering its prompts at the console |
| `limits read`, `limits write --board-dwell S` | the scan board's limits block. Writing needs the SERVICE jumper, then reads the block back (tested on the firmware core) |

[`pr505-commands.md`](pr505-commands.md) gives a command for each of PR 505's 16 procedure steps. Five of them
(07a, 07c, 07d twice, 07e) move a stage with the lid open and hands out of the box, which C-38 forbids. `jog
--lid-open` allows it only from IDLE, cold, unarmed and with no emission, at 2 mm/s at most, and with a confirmation.
That file asks whether Sterling wants that exception.

### 16.5 The fault campaign

[`fault-campaign.md`](fault-campaign.md) covers 12,000 simulated builds in two runs, with the lid, the E-stop, the
link and K8 dropped at random moments, in five variants, and the take-ups of the builds that ended. Nothing moved, heated or
fired when it shouldn't have. The campaign found nine other things, and all nine are fixed:

1. a list could start up to 0.5 s after K8 dropped;
2. the argon ran with the lid open in the cool-down;
3. with the link down, the argon ran into an open box (the Pi node now shuts it);
4. a lost link at a write was named INTERNAL_ERROR;
5. K8 lost in the drag check was named STROKE_LOAD;
6. a lapsed resume was never asked for again, a fault of the simulated person;
7. without the percent sensor, a take-up or a late resume from an inert box ended on a false O2_HIGH (it now vents
   first, §16.3);
8. without it, a resume after the O2_HIGH for a cell that isn't sampling skipped the cell's check and printed (the
   verdict now shuts the cell, so each resume checks it again);
9. the argon ran 123 s against the 2-min rule, a poll's lag in the cool-down (the count now starts a poll early).

`tests/test_fault_campaign.py` runs 100 trials of the campaign, and has a case for each finding.

The final check (§17, PR 689) added three rules to it, 14 deliberate bugs that it must catch
([`tests/mutants.py`](tests/mutants.py)), and a rerun of 2,000 builds on the coupons and 500 on T3
([`fault-campaign.md`](fault-campaign.md) §6).

### 16.6 What only the machine can test

- the real devices' timing: K1's pickup, the Zaber's timeout with K8 out, and the Pi node's watchdog;
- the Teensy's STAGES_ON input and the firmware that reads it;
- the board's measured gate time, for `limits write`;
- the laser's guide-beam command and its status bits;
- which piston firmware homes which way;
- whether an X-LSM150A refuses a move with no reference (the program refuses it anyway);
- §17.6's list from the final check: the home switch's measured repeatability, the kept scale zero on the real
  Teensy, the galvo's tracking error, and the host beat's Pico in place.

## 17. The final check (PR 689, 2026-12-31)

Sterling's request on PR 687: fix five loose ends, then try to break the joined program, and fix what breaks. This
section is what the second part found. All of it is in simulation and on the XY2-100 controller's C core. Nothing
has run on the machine. The Teensy's firmware hasn't been built with Teensyduino since its change; the tests
compile it with g++ and run it against a model of its pins (§17.5).

| # | Found | Fix | Test |
|---|---|---|---|
| 1 | Every resume homed the screw piston again, on a switch that repeats to 0.10 mm, and its firmware zeroed the scale at each home. After any hold the plate could come back up to 0.1 mm high or low: over three layers | A piston with its reference isn't homed; one without is homed with the scale's zero kept (§17.1) | `test_rehome.py` |
| 2 | With the layer camera fitted, the spread check would have ended a build after a hold in the middle of a scan: the melted part stays bare after the second spread | The check leaves out what the cut layer had melted (§17.2) | `test_pickup_spread.py` |
| 3 | The ports file let the machine start without the host beat's Pico. A frozen program's list then ran to its end | The machine is refused without it (§17.3) | `test_machine.py` |
| 4 | A home cut short when the stages' power dropped left the stage idle, and idle was taken for homed | Each homed stage must say it has its reference (§17.4) | `test_rehome.py` |
| 5 | An E-stop pressed and cleared inside a lid hold, with STAGES ON pressed before the resume, went unseen on a machine with no E-stop input: the resume would have taken the piston as still referenced | The stage's own "no reference" flag makes the resume home it (§17.4) | `test_rehome.py` |
| 6 | The simulation hid 1 and 2: its piston homed to ±1 µm, and its camera always saw a clean bed | The model homes within the switch's band; the simulated camera shows the melted part bare (§17.5) | the same two files |
| 7 | The piston's firmware took the first sight of its home switch on the slow approach as the switch's edge. A platen that began over 1 mm below the edge (it can sink onto the bottom stop unpowered) was "homed" where it stood after one backoff: from 2.5 mm below, 1.5 mm low, and the whole build with it. A switch stuck on "homed" anywhere, and one 20 µs spike on the home input in the slow approach ended the home there, 0.93 mm above the edge in the test. Found by running the firmware's own source on a PC | The home backs off until the switch lets go (five times at most, then "home not found"), and the input must read on for five timer ticks in a row (50 µs). In a build, the driver refuses a home whose switch reads on with the scale well above zero, before anything moves (§17.1) | `test_steppiston_host.py`, `test_rehome.py` |
| 8 | A take-up on a Teensy that had lost its scale zero, and a piston whose latched fault a resume had cleared, both came out of finding 1's fix: the first is now a named fault with a test, the second is homed with the zero kept | `home_stages`, `_clear_latches` | `test_review_490.py`, `test_rehome.py` |

### 17.1 A home in the middle of a build

The plate's height is the layer. A home puts the plate back only as well as its switch repeats.

- **A piston that still has its reference is not homed** on a resume (`PISTON_KEPT` in the log). A lid hold leaves K8
  in, so this is the usual case. The plate stays at the height the layers were spread at, and the bed isn't run down
  its stroke and back. The recoater is still homed: its place doesn't set a layer's height.
- **A piston that lost its reference** (the E-stop takes K8, or a new run takes the build up) is homed with
  `H <fast> <slow> <backoff> 1`. The firmware zeroes the pulses at the switch but keeps the scale's zero from the
  build's first home, and reports `kept` and the home's `shift` against it. The AS5311 is on the Teensy's own 3.3 V,
  so it reads through a K8 drop. The driver adds the shift to every move, and the program logs it
  (`PISTON_REHOMED`). On the firmware's model, 400 such homes over 40 seeds put the plate back within 0.7 µm; a plain
  home after them left it 65 µm off.
- **A shift over 0.3 mm** (`shift_max_um`) ends the build with a STAGE_FAULT: the switch has moved or the scale
  slipped a pole.
- **If the scale's zero is gone** (the Teensy was reset or lost its USB power, the scale was unreadable for over
  20 ms, or the firmware is an older one), the build ends with a STAGE_FAULT that says so. It would go on with a
  warning only if the switch were measured to repeat within 10 µm (`home_repeat_um` at or under `rehome_blind_um`).
- **The Zabers** are homed as before when they have lost their reference. A Zaber piston that kept it isn't homed
  either.
- **The home must find the switch's edge.** The firmware's slow approach now starts only once the switch has let
  go: it backs off 1 mm at a time, five times at most, and a switch still on after that is "home not found" (FH),
  not a home. With a part on the platen even one backoff on a stuck switch would lift it into the recoater's path,
  so before a home in a build the driver reads the scale: the switch on with the platen over 1 mm above the build's
  zero is refused, and nothing moves. The home input is also debounced (five ticks, 50 µs), so a spike on its wire
  isn't taken for the switch.
- **Why the first home matters as much.** `layer_z` counts from `piston_build_start_mm`, a fixed distance above the
  home. A first home that ends 1 mm high starts the build with the plate 1 mm into the blade's path; one that ends
  low starts it under a thick first layer. The same goes, on a smaller scale, for the switch's own 0.10 mm band: the
  first layer's thickness varies by that much from build to build, unless the start height is set by touch each
  time (§17.6).

### 17.2 A layer cut by a hold: three ways to go on

Sterling asked whether spreading again puts the next layer on too thick, whether the recoater can hit a raised
edge, and how this compares with the alternatives. With a 30 µm layer and powder packed to about 55 %, the blade
leaves 54.5 µm of powder over the last solid, and the melted surface ends up about 24.5 µm under the blade's plane.

| | Spread again, mark the rest (kept) | Redo the whole layer | Mark the rest without spreading |
|---|---|---|---|
| Next layer over the melted part | The usual 54.5 µm: the blade's plane sets the top, and the second spread can add at most the 24.5 µm the first left room for | the same | the same |
| Next layer over the rest | the usual | the usual | Too thick wherever the hold disturbed the powder: up to 85 µm where it is gone |
| The blade and the fresh solid | One more pass at the usual clearance, pushing powder. Every layer's return stroke passes the fresh solid at this height already | the same | no extra pass |
| Melted twice | nothing over 1 µm (the campaign's PICKUP rule) | The whole first part, at full power with almost no powder on it. In the coupons that changes what the study measures | nothing |
| A bed disturbed in the hold (the lid open, the purge, a stage homed) | repaired | repaired | not repaired |
| Checked before the beam | the spread check, where the camera is fitted | the same | nothing looks at the bed |

**Kept: spread again and mark the rest.** The next layer is not too thick over the melted part, and the blade (a
silicone cord) passes a raised edge the way it does on every return stroke. What made it unsafe was the plate's
height after the resume's home (§17.1). Two things only the machine can show: how much powder the second spread
leaves on the melted part (it is melted into the next layer, so the first layer over a cut may be denser or rougher
there), and the mark at the pick-up point. Keep held coupons out of fatigue tests, as §14.1 says.

The spread check on that second spread masks what the cut layer had melted, grown by 0.5 mm
(`SpreadCheck.melted_mm`, an estimate), and judges the rest as usual. If the whole part was melted, the check
passes with nothing to judge.

### 17.3 The laser's off path

The laser emits only with all of these: its key and supply on, the safety chain closed (the laser's own interlock
loops), EMON sent over RS-232 after the laser's control mode has been read back, and the XY2-100 board's gate high,
which needs a running list, the board armed and its permits (the chain on IN3, the host beat on IN4).

| What fails | What turns the laser off | Within | Tested |
|---|---|---|---|
| The lid or the E-stop | The chain: the safety relay opens the laser's interlock loops, and the board's IN3 drops its gate. Hardware | the relay's and the laser's times | wiring; `test_xy2_firmware.py` for the board |
| The PC, the program's process or the board's USB dies | The board's host watchdog: no request for 250 ms aborts the list and drops the gate | 250 ms | on the C core |
| The program freezes but its process lives | The host beat: the loop's check-ins stop, the Pico's lease runs out, and the board's permit latch drops the gate. The host watchdog doesn't see this, because the driver's own 20 Hz thread keeps feeding it | under 3 s | on the C core (`test_host_beat.py`) |
| The Pi stops answering | The program: a read fails after the socket's 1 s timeout, the list is stopped and EMOFF sent (IO_LINK_LOST). The lid, the E-stop and the valves reach the laser and the board by wire, not through the Pi | about 1 s plus a poll | in simulation, with an instant failure (§17.5) |
| The board loses its power or resets | Its gate output is low unpowered and at reset | at once | the board's design, PR 551 |
| Between lists | EMON stays set with the gate low until the build ends or holds | | by design: the gate is the switch |

- **What changed:** `[beat] port` used to default to `"none"`, and the board then needs something else on IN4. With
  a signal generator there, a frozen program's list ran to its end, up to a whole layer. `make_machine`
  now refuses real ports without the beat's Pico, unless `[beat] driven_by` names what holds IN4.
- **Not a safety function.** The host beat and the host watchdog tell the board the program is alive. What
  protects a person is the chain.
- **Still open:** with the program frozen, EMON stays set (the gate is low, so no light) until a person turns the
  key or opens the chain. The laser's own RS-232 has no watchdog that this program uses.

### 17.4 After an E-stop: press, release, STAGES ON, homing

| Step | Wiring (PR 675, §3.10) | Firmware | Program |
|---|---|---|---|
| Press | NC1 and NC2 open the safety relay: the laser's loops and K1 drop. NC3 drops K8, which takes the stages' 48 V and the driver's 24 V | The Teensy sees STAGES_ON low: stops its pulses, clears `homed`, refuses moves and homes | The chain's fault holds the build (decision 20 (c)) with the heaters off, or ends it without `--hold`. Both stages' positions are marked lost |
| Release | Nothing comes back: the relay waits for SAFETY RESET, K8 for STAGES ON | still refuses | the hold waits for a person |
| STAGES ON | K8 pulls in and seals through its own pole | STAGES_ON high; `homed` stays clear (flag WR) | the resume's gate asks for STAGES ON, then SAFETY RESET |
| Homing | | A home with `keep` zeroes the pulses and keeps the scale's zero | Homes both before any move; then each stage must report its reference (no WR); the piston's shift is judged (§17.1) |

Two gaps, both fixed:

- **A home cut short.** If K8 drops during the home, the Teensy drops the home and answers "not busy". The program
  took idle for homed. Now a stage that is idle with no reference is a STAGE_FAULT that names K8, the switch and
  the cable.
- **An E-stop inside a lid hold.** FT-1 as bought (`now_set`) doesn't have the input module that reads the E-stop
  (decision 22), so an E-stop pressed and turned out while the lid is open, with STAGES ON pressed before the
  resume, shows the program nothing. The Teensy's WR flag
  survives it, and the resume now reads that flag before it decides not to home the piston.

The wiring's text for this case (`wiring/README.md` §3.10) says a build stopped by the E-stop is lost. With holds
on, it is held and resumed as above.

### 17.5 Where the simulation shares an assumption with the program

| Shared assumption | Could both be wrong together? | Now |
|---|---|---|
| A home repeats to ±1 µm (the firmware's model) | Yes: it hid finding 1 | The model homes anywhere in the switch's 0.10 mm band |
| The piston's firmware is `FakeController`, a model of it written by hand | Yes: no test compiled or ran the sketch, and the model's home always found the switch's edge (finding 7) | `steppiston.ino` itself is compiled for the PC and driven by `StepDirAxis` ([`tests/test_steppiston_host.py`](tests/test_steppiston_host.py), 28 cases): the kept zero, a home from below the edge, on a stuck switch and through a spike, K8 in a move and in a home, the watchdog, and the model beside it step by step |
| The camera sees a clean bed after every spread | Yes: it hid finding 2 | The simulated camera shows what the layer's lists melted |
| Where a cut list stopped: the campaign's simulated card and its checker both use `scanprog.locate` | Yes. The campaign checks the program's bookkeeping, not the controller's report | The controller's own report is checked in `test_pickup.py` and `program_runs.py`, which work out what was melted from the frames the controller sent (`tests/drawn.py`) |
| The galvo follows 0.50 ms behind its command, critically damped | Yes: the scan programs' timelag and the end checker (`sky_ends`) use the same model | Only the delay test pattern on the machine can tell. A wrong value moves every vector's ends by the speed times the error: 0.1 ms at 1250 mm/s is 125 µm |
| The laser's light follows its gate at once | Yes | Measure the rise time with the photodiode |
| A dead Pi fails at once | The real socket waits 1 s, and each stage check waits out a Zaber's timeout | Measure on the machine (§16.6) |
| The simulated card has no host watchdog | The 250 ms watchdog and a slow layer upload aren't exercised in the campaign | On the C core in `test_xy2_firmware.py` and `test_host_beat.py` |

**The mirror timing's units and signs** were checked against the controller's code, not the simulation
([`tests/test_mirror_timing.py`](tests/test_mirror_timing.py)). One-vector layers at 800 and 1250 mm/s, in five
directions, go through `Xy2Scan` into the C core, and the test reads only the frames the core would send to the
head: the gate opens with the command the speed times the timelag past the vector's start, and closes that far past
its end; the gate's length is the vector's length over the speed; the run-in is before the start and the run-out
after the end; the delays go out as cells of 0.5 µs, a positive number meaning later. All of it agrees. This checks
the arithmetic. It can't check that 0.50 ms is this galvo's tracking error.

### 17.6 What needs the machine or a decision

- **Measure the home switch's repeatability** against the scale (home ten times, read the shift). If it is within
  10 µm, set `Config.screw.home_repeat_um`, and a home without the kept zero no longer ends a build.
- **Decide how the first layer's height is set.** Today it is a fixed distance above the home
  (`piston_build_start_mm`), so it moves with the switch's band: up to ±50 µm on a 30 µm layer. Setting it by touch
  before each build (PR 505's step 07d jogs to `level` and then by 0.05 mm) needs the run to take that height as
  the start, which it doesn't yet.
- **Compile and flash the Teensy's firmware** (Teensyduino hasn't built it since the change; g++ has, in the
  tests), then check on the bench: `SCALE_SIGN`; a home with keep after pulling K8 gives `kept 1` and a small shift;
  the scale reads through a K8 drop; a home from the bottom stop ends at the switch's edge; a home with the switch's
  input held high ends with "home not found".
- **Where the bottom stop is** against the home switch's edge. Five backoffs cover 5 mm; more than that below the
  edge needs `HOME_BACK_TRIES` raised.
- **Fit the host beat's Pico** and name it in the ports file. The machine won't open without it.
- **The delay test pattern** for the galvo's tracking error, and the laser's rise time.
- **The spread check's mask** (`melted_mm`) and thresholds, from real frames of a cut layer.
- **The dividers** at the Teensy's pins, with the 24 V supply at both ends of its trim.
- **Decide:** whether a held build's coupons count in the study (their first layer over the cut differs).
- **Decide:** what a lid or an E-stop in the dwell after the last layer should do. Today the run ends there as a
  fault, with the part whole and the log saying so (`PART_WHOLE`), and the cool-down and vent are a command. The
  T3 rerun of the fault campaign met this six times in 500 builds ([`fault-campaign.md`](fault-campaign.md) §6).
  Holding and then cooling down by itself needs a new path out of HELD.
- **Not settled here:** the BYU screw drive's home direction (§16), decisions 5 and 16, and the keep-out distance.
