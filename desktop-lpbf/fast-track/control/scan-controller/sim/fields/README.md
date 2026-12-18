# Interference and shielding for the scan controller (issue 551)

Every number is labeled by where it comes from: **simulated** (a solver's output: Biot-Savart sums over FT-1's
routed cables, 2D finite-difference and FEM solves, FDTD), **model** (a formula or a lumped circuit), **estimate**,
**data sheet** or **published**. The headline numbers are in [`out/summary.json`](out/summary.json).

## Short answer

- **Put the box at P3, flat on the bench where FT-1's PC tower stood**, connector side to the back. Its center is at
  world (547, 154, −245) mm ([`out/placement.json`](out/placement.json)). It sits in 0.24 µT of 60-180 Hz field
  there, against 7.7-31 µT at the two cabinet positions (simulated). It is ≥ 0.4 m from the contactors, the SSRs and
  the five switching supplies (CAD), and it keeps the PC's cable routes: a 2.4 m XY2-100 cable and a 1.35 m laser
  cable (model).
- **With the 1590D as built and a braided XY2-100 cable bonded 360° at both ends, every critical net stays about
  32 dB or more under its threshold at P3, and the DB-25 cable 49 dB or more** (worst of magnetic and electric;
  model).
  - The tightest board net is the 0-10 V stage's input: 2.5 mV against a 0.1 V threshold in the box, 28 mV with no
    box (model). It comes from a 2 kV / 5 ns EFT-level burst on the cabinet's mains cord, 0.29 m away (a test level,
    estimate). The laser's analog input settles in 100 µs (spec.md), so a 5 ns spike never reaches it anyway.
  - **The braid is required.** Without one, the same burst puts between 46 mV and 137 V of common mode on the
    cable at the head (model; the two bounds of the lumped circuit), and the receivers take −7..+12 V. A 50 mm
    pigtail instead of a 360° bond gives 0.49 V, 23 dB of margin (model).
- **Magnetic pickup doesn't decide anything.** Every board net and cable is about 50-150 dB under its threshold at
  every position with no enclosure and no cable shield (simulated); at P3 the board nets are ≥ 88 dB under and the
  cables ≥ 62 dB under.
- **No enclosure stops 60 Hz magnetic fields; distance does.** The 1590D as built (lid on its 6 screws, Al hood,
  EMC glands) gives (model, openings included):

  | | 60 Hz | 2 MHz | 100 MHz |
  |---|---|---|---|
  | magnetic near field | 0.2 dB | 34 dB | 18 dB |
  | electric near field (0.1 m) | 142 dB | 52 dB | 18 dB |
  | plane wave | 131 dB | 52 dB | 18 dB |

  The optional conductive lid gasket adds 6 dB from ~1 MHz up (58 dB at 2 MHz, 24 dB at 100 MHz). The 1 mm steel
  box matches it from 20 kHz up and gives 9 dB at 60 Hz; the plastic housing with a steel can gives 50 dB magnetic
  at 2 MHz, but over the logic only.
- **Conductive filament is not a shield for this machine.** Proto-pasta conductive PLA printed at 30 Ω·cm
  (published) is a 100 Ω/sq wall at 3 mm: 9 dB against plane waves and 0 dB against magnetic fields at every
  frequency here (model; Meep agrees within 0.2 dB). Graphene PLA (0.6 Ω·cm, published) gives 40 dB plane wave and
  0 dB magnetic below 1 MHz; Electrifi (0.006 Ω·cm, published) gives 23 dB magnetic at 2 MHz. With the same
  openings, every printed box is held to ≤ 18 dB at 100 MHz (model).

**Routing (P3).** A 25-way cable with twisted pairs under an overall braid, clamped 360° in metal backshells at both
ends. Keep it ≥ 100 mm from mains cords and heater cables, ≥ 50 mm from the Zaber 48 V cord, and cross at 90° where
it must. The CAD's PC-era route breaks that rule in two places: 52 mm from the cabinet's mains cord for ~0.1 m and
15 mm from the well-block heater cable (H2), so move those two stretches (CAD). It may share the gantry run with the
±15 V head cable, 16-20 mm apart in the CAD: the galvo current is its largest magnetic aggressor, 63 dB under the
common-mode limit unshielded (simulated). Run the laser cable as two twisted pairs (AOUT/AGND, GATE+/GATE−) under one
shield bonded at the box's EMC gland and at the laser. Run 24 V, USB, the PE strap and the status-input cable
together through the bottom gland the PC's cord used.

**Grounding.** Bond the box's M5 stud to the cabinet's PE stud with ≤ 0.5 m of 4 mm² green/yellow. Keep the board's
ties as spec.md has them: GND_H to chassis through 1 MΩ ∥ 4.7 nF at the DB-25 (the 4.7 nF is what holds the cable's
common mode when it has no braid), GND to chassis at 0 Ω at the 24 V entry, and no chassis tie for GND_L (its shield
bonds at the gland). The on-board study (`../si`, its item 2) adds one AC tie worth fitting: 4.7 nF
(1 kV) ∥ 1 MΩ from GND_L to the chassis at J3, like C32 on the HEAD side, so that a fast step on the laser cable's
ground goes to the box instead of across the 6N137s.

**One fix outside this board.** K1's 24 V coil runs through the E-stop's contact in the station cable, 94 mm from the
box at P3 (CAD). Broken with no suppressor, it is the largest fast transient within 0.1 m of the box (~500 V /
50 ns, estimate). Fit
a TVS or varistor across K1's and K2's coils (not a plain diode, which slows their release) unless the WEG
contactors already have one. Unsuppressed, it is 14 dB under the 0-10 V stage's threshold with no box and 55 dB
under it in the 1590D (model), so this is good practice rather than a must.

![At P3, every victim's margin without and with the box and the braid](img/noise_p3.png)

![Magnetic margins at the four positions](img/interference_margins.png)

![Magnetic field in a vertical slice through the cabinet and the bench](img/field_map_x490.png)

![Transient common mode on the XY2-100 cable, 1 m side by side](img/transient_common_mode.png)

![Shielding effectiveness of the enclosure options](img/shielding_se_vs_frequency.png)

The 1920 × 1080 versions for the video (no text under 24 pt, titles 40 pt) are in [`img/video/`](img/video/).

## Setup

### Geometry: FT-1's CAD

[`geometry.py`](geometry.py) builds FT-1 from `ft_model.py` (599 parts) and records every cable's routed polyline, as
`ft_electrical.py` draws it, in [`out/ft1_layout.json`](out/ft1_layout.json). It was re-run on 2026-12-17 against the
CAD at commit 755ca3e0 (the last change to `ft_electrical.py`) and matched the committed file exactly.

- World frame: origin at the powder plane's center, +x the recoat direction, +y to the back, +z up. The bench top is
  at z = −272.6 mm; the cabinet's inside is x 437-640, y −180-430, z 140-750 mm.
- From the CAD: the XY2-100, ±15 V, laser, interlock, station, stack-light, heater (the bed harness and the
  well-block cable), fan, Zaber 48 V and Zaber AC cables, the cabinet's mains cord, every supply, the contactors, the
  laser's 6U chassis and the head.
- Estimated (not drawn in the CAD): the cabinet's internal mains and heater wiring (`MAINS_INSIDE`, `HEATER_INSIDE`
  in `interference.py`, along the ducts and rail C), the laser's mains cord, and the chiller, placed in front of the
  bench's right end where its hoses end.
- The PC's own mains cord and Ethernet cable leave with the PC and are left out.

### Sources (estimates anchored to data-sheet values)

- **Magnetic** ([`interference.py`](interference.py)): every cable is a go/return pair along its routed polyline
  (exact finite-segment Biot-Savart); supplies, contactor coils, the laser's internal supply, the chiller and the
  galvos are dipoles of unknown orientation (the worst-case bound μ0m/2πr³). Strengths: the bed's 16.7 A (bounded
  by putting all of it on each heater cable), circuit B's 15.2 A, the laser's 10 A label, the head's ±15 V at up to
  6 A, the chiller's 17.4 A, K1's 0.25 A coil broken in ~1 µs, the stack light's ~0.3 A. The full list is in the
  sources table below.
- **Electric** ([`neighbors.py`](neighbors.py)): each neighbor's fastest voltage transient. Mains cords: the IEC
  61000-4-4 level-3 EFT burst (2 kV / 5 ns on both conductors), as a bound for arcs elsewhere on the circuit. The
  station cable: K1's coil broken by the E-stop (500 V / 50 ns). Relay-switched 24 V lines (stack light, laser
  interlock): 24 V / 20 ns. Heater cables: the DC SSR's 24 V in ~10 µs. The Zaber 48 V cord and the ±15 V cable are
  DC (their drives are inside the stages and the head), so they carry only ripple.
- **The cabinet wall.** Sources inside the cabinet are attenuated by its 14 ga steel when the victim is outside, and
  the other way round: a Kaden sphere of the cabinet's volume (σ 6 MS/m, μr 200, estimates) plus the door seam's
  leakage, 6.5 dB at 60 Hz and ~24.5 dB above 3 kHz (model).

### Victims and thresholds

Loop areas and exposed copper come from the routed board, `../../kicad/scan-controller.kicad_pcb` (sha256
8a6aa00f7875..., the final board with 1115 track segments and 360 vias). Every layer carries its domain's ground pour,
so a trace's loop is its routed length times 0.25 mm to the pour (7628 prepreg plus copper).

| victim | nets | threshold | basis |
|---|---|---|---|
| RS-422 pairs on the board | the longest of CLK/SYNC/X/Y/Z/ST _P/_N | 0.2 V | receiver threshold (TIA/EIA-422) |
| 0-10 V stage | AOUT, OPA_OUT, and 4 × DAC_OUT, OPA_IN, OPA_FB (gain 4) | 0.1 V | 1 % of the command (spec.md) |
| Gate, laser side | NGATE, GATE_DRV_L, GATE_OUT | 1.0 V | UCC27517 input thresholds 1.0-2.4 V (data sheet) |
| Gate, logic side | GATE_REQ, GATE_DRV, GATE_FINAL | 0.4 V | LVC at 3.3 V: 0.8 V input-low limit less 0.4 V output-low (data sheet, estimate) |
| Clock legs | XY_CLK, H_CLK | 0.4 V | as the logic-side gate |
| Watchdog RC nodes | WDH or WDS RC and C | 13 mV | a 1 % shift of the trip time (estimate) |
| Heartbeat | WD_HB | 0.4 V | Schmitt hysteresis (estimate) |
| Permit RC nodes | HBP or DW RC and C | 13 mV | as the watchdog nodes (estimate) |
| Dwell-fault filter | FAULT_RAW, FAULT_F | 1.0 V | 74LVC1G14 lowest positive threshold (data sheet, estimate); a false fault only clears the latch |
| DB-25 cable, differential | one pair at the head | 0.2 V | TIA/EIA-422 |
| DB-25 cable, common mode | the cable over the frame | 7 V | −7..+12 V common-mode range (SP3485 class) |
| Laser cable, analog pair | AOUT/AGND | 0.1 V | 1 % of the command |

### Models

- **Magnetic pickup** (simulated): a board net's EMF is its loop area times the worst-orientation peak dB/dt at the
  worst point of the box's volume; in the box, divided by the 1590D's magnetic shielding at the source's frequency.
  The cables take the worst-orientation flux through each 20 mm segment of their route: a 1.2 mm differential ribbon
  with −20 dB for twisting (estimate) and a 30 mm common-mode ribbon over the frame. A braid bonded at both ends
  helps only above its ~3 kHz cutoff (model).
- **Electric pickup on the cables** (model): [`capacitance2d.py`](capacitance2d.py) solves Laplace's equation in 2D
  at 0.125 mm for the XY2-100 cable (12 conductors on a ring, OD 8.5 mm, with or without a braid) beside an
  aggressor cable, 0-100 mm apart, lying on grounded metal or 40 mm above it (its coax check is 4.6 % low).
  `neighbors.py` interpolates those per-meter capacitances at each point's distance to each real neighbor along the
  real P3 route (40 mm case: the cables lie on the wooden bench top, ~45 mm over the bench's steel frame). The lumped
  circuit then gives the common mode at the head: without a braid, between the local divider (far from any
  termination) and the whole cable held by the 4.7 nF GND_H capacitor with the 60 pF barrier and the head's
  ~1.5 kΩ of receivers; with a braid, the shield current times the braid's transfer impedance (15 mΩ/m, 1 nH/m,
  over the whole cable) plus a 50 mm pigtail's 50 nH where there is one. 2 % pair imbalance gives the differential
  (all estimates).
- **Electric pickup on the board** (model): the aggressor's field at the box's nearest point, E = V / (r ln(2h/a))
  for a wire 50 mm over grounded metal (no image cancellation: a bound), puts a charge ε0EA on each net's exposed
  outer-layer copper (track length × (width + 0.5 mm)). Delivered over the rise time into the node's own R ∥ C
  (design.py values: 1 kΩ and ~15 pF on NGATE, 7.5 kΩ ∥ 27 pF on the 0-10 V stage's input with its gain of 4,
  1 nF and 1 µF on the timing nodes, ~50 Ω on driven logic), it gives V = (q/C)(τ/tr)(1 − e^(−tr/τ)). In the box, E
  is divided by the 1590D's electric-field shielding at 0.35/tr.
- **Shielding** ([`shielding.py`](shielding.py)): Kaden's closed spherical shell at the box's volume-equivalent
  radius for magnetic fields, Schelkunoff's exact single-sheet formula for electric fields (at 0.1 m) and plane
  waves, and each opening's leakage: Bethe small-hole polarizability 30 mm inside for magnetic fields, λ/2L for the
  rest (Ott 2009, section 6.10). Openings add in amplitude (worst case). The openings are the enclosure CAD's
  (`../../enclosure/out/enclosure.json`): the DB-25 cutout (39.5 × 11 mm, taken as open), the hood's nylon 24 V gland
  (16.3 mm), its two EMC glands with the shields clamped (4 mm effective, estimate), its gasketed rear edge, the
  micro-USB cutout (12 × 9 mm) and the lid seam. On its 6 screws (x 0 and ±89 mm, y ±55 mm) the lid's longest gap is
  an end wall's 110 mm; with the optional gasket, ~10 mm. Wall: 2.0 mm of die-cast Al at 1.4 × 10⁷ S/m (25 % IACS,
  published range 21-27 %; the drawing's walls are 1.9-4.4 mm).
- **Solver checks.** GetDP + Gmsh ([`getdp_check.py`](getdp_check.py), 2D magnetodynamics): a circular shell of Al,
  steel or Electrifi matches Kaden's cylinder formula within 0.37 dB in 9 cases from 60 Hz to 2 MHz; the 1590D's
  long section matches the equal-area cylinder within −1.9 dB (field along it) to +9.9 dB (field across it), so the
  equivalent-radius model is up to ~2 dB optimistic in the worst direction (simulated). Meep
  ([`meep_check.py`](meep_check.py), 1D FDTD, 100 MHz-1 GHz): within 0.19 dB of the sheet formula for Proto-pasta
  and 0.71 dB for graphene PLA (simulated).

## Results

### Position

| | position | B 60-180 Hz | B 1-20 kHz edges | worst board margin, no box (magnetic) | XY2-100 CM margin, unshielded (magnetic) |
|---|---|---|---|---|---|
| P1 | cabinet, rail B beside the Pi | 31 µT | 7.9 µT | 68 dB | 52 dB |
| P2 | cabinet, back panel by rail D | 7.7 µT | 24 µT | 70 dB | 62 dB |
| **P3** | **bench, the PC's place** | **0.24 µT** | **1.8 µT** | **88 dB** | **63 dB** |
| P4 | gantry, by the head | 0.15 µT | 0.34 µT | 103 dB | 97 dB |

All simulated. The ranking is P3 > P1 > P4 > P2, and it rests on the field each position sits in and on its
exposure to fast transients, since the magnetic margins are large everywhere:

- **P3**: 30-130 × less 60-180 Hz field than the cabinet positions, outside the cabinet's steel, ≥ 0.4 m from the
  contactors, SSRs and switching supplies, and on the PC's existing cable routes. The bed heater harness passes
  103 mm from the box's left end and the station cable 94 mm from it (CAD): keep both there or farther.
- **P1**, on rail B beside the Pi, is the fallback: short USB and 24 V runs, but ~60 mm from the three HDR supplies
  (CAD), ~50 mm from the right-hand mains duct and ~90 mm above the heater wiring on rail C (those two routes
  estimated).
- **P4**, on the gantry, is magnetically the quietest and has the shortest DB-25 cable (0.43 m), but it puts the box
  beside the build chamber's powder and heat and stretches USB, 24 V and the status wiring 2-3 m.
- **P2** sits on the heater's 16.7 A DC loop, and the free space by rail D is smaller than the box.

### Induced noise at P3

The full table is below ("At P3: worst induced noise"). In short (model; magnetic parts simulated):

- **Board nets, no box:** worst margins 11 dB (0-10 V stage input, 28 mV), 35 dB (heartbeat), 38 dB (logic-side
  gate), 40 dB (laser-side gate), 44 dB (watchdog RC); the rest ≥ 62 dB. All set by the electric field of the EFT
  bound on the cabinet's mains cord; the magnetic pickup is ≥ 88 dB under.
- **Board nets, in the 1590D:** ≥ 32 dB (0-10 V stage input, 2.5 mV); every other net ≥ 55 dB.
- **DB-25 cable, unshielded:** magnetic 5.1 mV common mode and 21 µV differential (galvo current in the ±15 V cable,
  simulated); electric, from the EFT bound on the mains cord 45 mm away, 46 mV to 137 V common mode and 0.9 mV to
  2.7 V differential (model). The high ends exceed the −7..+12 V range and the 200 mV threshold.
- **DB-25 cable, braid bonded 360°:** 24 mV common mode (49 dB under 7 V) and 0.5 mV differential (52 dB under
  200 mV) (model). With a 50 mm pigtail: 0.49 V common mode (23 dB).
- **Laser cable:** 29 µV on the AOUT/AGND pair unshielded, 6.1 µV shielded (simulated; the laser supply's
  switching), 71 dB under 0.1 V. Electrically, the laser interlock cable 12 mm away gives ≤ 6.1 V of local common mode
  unshielded and 60 µV shielded (model); after the gate input's 20 µs response, ~3 µV (model).

### Enclosure options

Shielding with every opening (model). H: magnetic near field; E: electric near field at 0.1 m; plane: plane wave.

| option | 60 Hz H / E / plane, dB | 2 MHz H / E / plane, dB | 100 MHz H / E / plane, dB |
|---|---|---|---|
| 1a′. Hammond 1590D + hood as built, lid on its 6 screws (**chosen**) | 0.2 / 142 / 131 | 34 / 52 / 52 | 18 / 18 / 18 |
| 1a. The same with a conductive lid gasket | 0.2 / 148 / 133 | 34 / 58 / 58 | 24 / 24 / 24 |
| 1b. Steel DIN-rail box, 1 mm | 8.9 / 148 / 121 | 34 / 58 / 58 | 24 / 24 / 24 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 4.9 / 142 / 109 | 50 / 52 / 52 | 18 / 18 / 18 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 0 / 137 / 9.2 | 0 / 46 / 9.1 | 0 / 13 / 6.4 |
| 3b. Graphene PLA print, 3 mm | 0 / 142 / 40 | 0 / 52 / 38 | 13 / 18 / 17 |
| 3c. Electrifi print, 3 mm | 0 / 142 / 80 | 23 / 52 / 51 | 18 / 18 / 18 |
| 3d. ESD-safe PETG print, 3 mm | 0 / 24 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

- From 20 kHz to a few MHz the 1590D gives 32-34 dB against magnetic fields, falling to 27 dB at 30 MHz as built
  (32 dB with the lid gasket). The DB-25 cutout and the glands set that, since the wall alone gives 73 dB at
  100 kHz (model).
- The plastic housing with a can can't span the four isolated domains without bridging them, and the connector
  edge and the cables stay outside it.
- Printed boxes at best stop static and electric fields; they do nothing against the 60 Hz-100 kHz magnetic fields
  here.

### Conductive filament

| material | resistivity, Ω·cm (published) | 3 mm wall, Ω/sq | wall alone, plane wave at 100 MHz | wall alone, magnetic at 100 kHz |
|---|---|---|---|---|
| Proto-pasta conductive PLA | 30 printed along layers (15 molded, 115 across layers) | 100 | 9.2 dB | 0 dB |
| Black Magic 3D graphene PLA | 0.6 (launch sheet: 1) | 2 | 40 dB | 0 dB |
| Multi3D Electrifi | 0.006 (0.001-0.1 with print settings) | 0.02 | 120 dB | 2.8 dB |
| 3DXTech ESD-safe PETG | ~3 × 10⁷ (10⁷-10⁹ Ω surface) | 10⁸ | 0 dB | 0 dB |
| die-cast Al, for scale | 7.1 × 10⁻⁶ (25 % IACS) | 3.6 × 10⁻⁵ | > 120 dB | 73 dB |

Shielding values are the wall alone (model); the boxes with their openings are in the table above. Proto-pasta's
30 Ω·cm is about 4 million times aluminum's resistivity.

## Conclusion

The board's position matters more than its box, and its cable matters more than either. At P3 the magnetic field is
30-130 times weaker than in the cabinet, and every net clears its threshold by ≥ 88 dB magnetically even with no box.
The real exposure is electric and fast: a contact arc or EFT on a nearby mains or control line. The 1590D as built
takes the board nets to ≥ 32 dB under their thresholds, and a braided XY2-100 cable bonded 360° at both ends takes the
head's receivers to ≥ 49 dB under; without the braid the cable's common mode can exceed the receivers' range. So:
P3, the 1590D grounded to PE, a braided cable with metal backshells, the two re-routed stretches, and suppressors on
K1 and K2's coils. A printed box would add nothing a metal one doesn't do better.

## What the models leave out

- **Source strengths, transients and the cabinet's internal routes are estimates.** The EFT burst is a test level,
  not a measurement. A clamp-on current probe and near-field probe survey of the running cabinet would pin them down;
  the magnetic ranking is robust to factors of ~10 (margins ≥ 50 dB), the electric margins at P3 to factors of ~30.
- **The cable transients are 2D cross-sections with a lumped circuit, not a transmission-line solution.** The two
  unshielded columns bracket the answer. An IEC 61000-4-4 test on the assembled machine (1 kV on the XY2-100 cable's
  clamp, 2 kV on the mains) is the real proof.
- **Conductors through the box (24 V, USB, the status inputs) bypass its shielding.** Their common mode is set by
  the entry bonds (GND to chassis at the 24 V entry, the PE strap run beside them), not by the walls; that isn't
  modeled.
- **Openings are open slots and add in amplitude, so the 1590D's high-frequency numbers are a floor.**
- **The filament resistivities are vendor and press figures.** Printed parts are often several times worse across
  layers (Proto-pasta quotes 115 Ω·cm across).

## How to rerun

From this folder. `geometry.py` needs CadQuery (with shapely and ezdxf); the rest need numpy, scipy and matplotlib,
plus the Gmsh Python API with the `getdp` binary, and Meep, for the two checks.

```bash
nice -n 10 python geometry.py                         # ~2 min: out/ft1_layout.json
python3 shielding.py                                  # out/shielding.json, out/shielding_sweep.json
OMP_NUM_THREADS=2 nice -n 10 python3 getdp_check.py   # ~1 min: out/getdp_check.json
OMP_NUM_THREADS=1 nice -n 10 python3 meep_check.py    # ~30 s: out/meep_check.json
python3 shielding.py                                  # again, to fold the checks into shielding.json
python3 interference.py                               # ~5 s: out/interference.json, out/placement.json
OMP_NUM_THREADS=2 nice -n 10 python3 capacitance2d.py # ~1.5 min: out/capacitance2d.json
python3 neighbors.py                                  # out/neighbors.json
python3 summary.py                                    # out/summary.json
python3 plots.py                                      # img/*.png and img/video/*.png
python3 tables.py                                     # out/tables.md and the tables below
```

`interference.py` and `neighbors.py` read the routed board's nets whenever `../../kicad/scan-controller.kicad_pcb`
exists; without it, `interference.py` falls back to the pre-layout estimates.

## Files

| file | what |
|---|---|
| `geometry.py` → `out/ft1_layout.json` | FT-1's cable routes, constants and part boxes from the CAD |
| `interference.py` → `out/interference.json`, `out/placement.json` | magnetic near field, pickup on board nets and cables, ranking, routing and grounding rules |
| `capacitance2d.py` → `out/capacitance2d.json` | 2D electrostatics and the lumped transient circuit |
| `neighbors.py` → `out/neighbors.json` | electric coupling from each real neighbor at P3, on the board nets and along the real cable routes |
| `shielding.py` → `out/shielding.json`, `out/shielding_sweep.json` | shielding of the enclosure options |
| `getdp_check.py` → `out/getdp_check.json` | FEM check of the magnetic shielding formula |
| `meep_check.py` → `out/meep_check.json` | FDTD check of the prints' plane-wave shielding |
| `summary.py` → `out/summary.json` | the headline numbers |
| `plots.py` → `img/`, `img/video/` | five figures, two variants each |
| `tables.py` → `out/tables.md` | the tables below |

## Sources

- Hammond Manufacturing, 1590D drawing (data sheet), via the enclosure CAD in `../../enclosure/`.
- Proto-pasta conductive PLA: 15 Ω·cm molded, 30 Ω·cm printed along layers, 115 Ω·cm across (vendor data, as
  listed by MatterHackers and Adafruit).
- Black Magic 3D graphene PLA: 0.6 Ω·cm (company figure in press coverage; the launch sheet says 1 Ω·cm).
- Multi3D Electrifi: 0.006 Ω·cm (retailer spec sheet); 0.001-0.1 Ω·cm depending on print settings (Filament2Print).
- 3DXTech 3DXSTAT ESD-safe PETG: 10⁷-10⁹ Ω surface resistance (vendor).
- Texas Instruments UCC27517 and Nexperia 74LVC1G14 / 74LVC1G123 data sheets (input thresholds).
- H. Kaden, *Wirbelströme und Schirmung in der Nachrichtentechnik*, Springer, 1959.
- S. A. Schelkunoff, "The impedance concept and its application to problems of reflection, refraction, shielding and
  power absorption," *Bell System Technical Journal* 17, 17-48 (1938),
  [doi:10.1002/j.1538-7305.1938.tb00774.x](https://doi.org/10.1002/j.1538-7305.1938.tb00774.x).
- H. A. Bethe, "Theory of diffraction by small holes," *Physical Review* 66, 163 (1944),
  [doi:10.1103/PhysRev.66.163](https://doi.org/10.1103/PhysRev.66.163).
- H. W. Ott, *Electromagnetic Compatibility Engineering*, Wiley, 2009, section 6.10 (apertures).
- TIA/EIA-422-B (receiver threshold); IEC 61000-4-4 (electrical fast transient/burst immunity).
- C. Geuzaine and J.-F. Remacle, "Gmsh," *Int. J. Numer. Meth. Eng.* 79, 1309 (2009),
  [doi:10.1002/nme.2579](https://doi.org/10.1002/nme.2579); GetDP, [getdp.info](https://getdp.info).
- A. F. Oskooi et al., "Meep," *Comput. Phys. Commun.* 181, 687 (2010),
  [doi:10.1016/j.cpc.2009.11.008](https://doi.org/10.1016/j.cpc.2009.11.008).

## Full results

Regenerated by `tables.py` from `out/*.json`.

<!-- BEGIN tables.py -->
#### Candidate positions (simulated)

|  | position | B 60-180 Hz, µT | B 1-20 kHz edges, µT | B ≥ 20 kHz, µT | worst board margin, dB (no enclosure) | XY2-100 pair margin, dB | XY2-100 CM margin, dB | laser AOUT pickup | XY2-100 cable, m | laser cable, m |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | in the cabinet, rail B's free right end (beside the Pi node) | 31 | 7.9 | 0.87 | 68.2 (Permit one-shot RC nodes) | 69.4 | 52.3 | 325 uV | 2.44 | 1.7 |
| P2 | in the cabinet, back panel low right (by the mains terminals, rail D) | 7.7 | 24 | 0.26 | 70.1 (Permit one-shot RC nodes) | 78.7 | 61.6 | 75.9 uV | 2.26 | 1.53 |
| P3 | on the bench where the PC tower stood (under the cabinet, outside it) | 0.24 | 1.8 | 0.035 | 88.3 (Permit one-shot RC nodes) | 79.8 | 62.7 | 28.5 uV | 2.42 | 1.35 |
| P4 | on the gantry's back cross-beam, by the scan head (shortest DB-25) | 0.15 | 0.34 | 0.0088 | 102.9 (Permit one-shot RC nodes) | 113.8 | 96.7 | 16.6 uV | 0.43 | 0.83 |

#### Board nets (loop areas from the routed board, model)

| net | loop, mm2 | threshold, V | threshold basis | margin at P1, dB (no box) | margin at P3, dB (no box) | margin at P3, dB (in the 1590D) |
|---|---|---|---|---|---|---|
| RS-422 pair on the board (driver to DB-25) | 7.69 | 0.2 | RS-422 receiver threshold +-200 mV (TIA/EIA-422) | 94.2 | 114.3 | 141.7 |
| 0-10 V output (op-amp to J3) | 46.16 | 0.1 | 0.1 V = 1 % of the 0-10 V command (the laser reads 1-10 V as 10-100 %, spec.md) | 72.6 | 92.7 | 120.1 |
| Gate, laser side (6N137 out NGATE, UCC27517 out, GATE_OUT to J3) | 17.32 | 1.0 | the UCC27517's input thresholds (1.0-2.4 V, data sheet) against the 6N137's 0.4 V low level; the laser's own gate input is 5-24 V CMOS (spec.md); 1.0 V used (estimate) | 101.1 | 121.2 | 148.6 |
| Gate, logic side (GATE_REQ, GATE_DRV, GATE_FINAL) | 34.56 | 0.4 | LVC logic at 3.3 V: 0.8 V input-low limit less a 0.4 V output-low level (data sheet; estimate) | 87.1 | 107.3 | 134.6 |
| XY2-100 clock, single-ended legs (XY_CLK Pico to U31, H_CLK U31 to U33) | 42.74 | 0.4 | as the logic-side gate: 0.4 V (data sheet; estimate) | 85.3 | 105.4 | 132.8 |
| Watchdog RC timing nodes (74LVC1G123: U10 frame, U12 firmware) | 2.26 | 0.013 | a 1 % shift of the trip time: ~13 mV on the RC ramp (tw 30 us and 5 ms, spec.md section 3; estimate) | 81.1 | 101.2 | 128.6 |
| Heartbeat line WD_HB (Pico to U12's B input) | 21.15 | 0.4 | Schmitt-input hysteresis, ~0.4 V at 3.3 V (estimate) | 91.4 | 111.5 | 138.9 |
| Permit one-shot RC nodes (U51 host 250 ms, U52 dwell 100 ms) | 10.0 | 0.013 | as the watchdog nodes: ~13 mV, a 1 % shift of the trip time (estimate) | 68.2 | 88.3 | 115.7 |
| Dwell-fault filter node FAULT_F (R62 1 k, C63 1 nF) | 3.53 | 1.0 | the 74LVC1G14's lowest positive-going threshold, ~1 V at 3.3 V (data sheet; estimate); a false fault only clears the permit latch (fail-safe) | 114.9 | 135.0 | 162.4 |

#### Sources (estimates unless the basis says otherwise)

| source | model | components (peak) | basis |
|---|---|---|---|
| Cabinet mains wiring, gland up the ducts to Q1 (inside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | 15.2 A, circuit B's peak load (control README), taken as rms; 3rd harmonic 50 % (estimate: the HDR-150s have no PFC); internal route estimated (not drawn in the CAD) |
| Cabinet mains cord, gland to the outlet (outside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | as above; SJOOW 14 AWG cord, conductors ~4 mm apart (estimate) |
| Heater 24 V DC loop in the cabinet (HRP-600-24, K1/K2, SSRs) | pair | SSR edges (~100 us) 3200 Hz, 16.7 A; HRP-600 output ripple 100000 Hz, 0.05 A | 16.7 A, the T3 bed's 8 cartridges at 24 V (control README); SSR switching time ~100 us and ripple 0.1 A p-p (estimates) |
| Heater cables: the bed harness and the well-block cable (H2), as the CAD routes them | pair | SSR edges (~100 us) 3200 Hz, 16.7 A; HRP-600 output ripple 100000 Hz, 0.05 A | the full 16.7 A on each cable (bound: the CAD doesn't say which zone draws what); pairs not twisted, 5 mm apart in the sleeve (estimate) |
| +-15 V cable to the scan head (galvo current) | pair | galvo current steps (~100 us) 3200 Hz, 6 A | +-(15 + 1.5) V at up to 6 A peak (hurrySCAN 20/30 data sheet, ft_electrical.py); 100 us rise (estimate) |
| Zaber 48 V cord (stepper chopping ripple) | pair | chopper ripple 30000 Hz, 0.5 A | PS14S-48V37; 1 A p-p ripple at ~30 kHz on the supply cord (estimate; the drives are inside the stages) |
| Interlock-station cable (K1's 24 V coil through the E-stop's NC contact) | pair | K1 coil interrupted by the E-stop (~1 us arc) 160000 Hz, 0.25 A | K1's coil 24 VDC ~6 W, 0.25 A (ft_electrical.py, WEG CWBS12 est.); the contact breaks it in ~1 us if the coil has no suppressor (estimate) |
| Stack-light cable (relay-switched 24 V lamps and buzzer) | pair | relay contact edge (~1 us) 160000 Hz, 0.3 A | three LED lamps and a buzzer at 24 V, ~0.3 A together (estimate); relay edge ~1 us (estimate) |
| Zaber PS14S-48V37 AC cord | pair | 60 Hz 60 Hz, 2.12132 A; 180 Hz (rectifier harmonics) 180 Hz, 1.06066 A | ~150 W supply at 120 V: 1.5 A rms (estimate); 3rd harmonic 50 % (estimate) |
| Laser mains cord (240 V, 10 A label) | pair | 60 Hz 60 Hz, 14.1421 A; 180 Hz (rectifier harmonics) 180 Hz, 7.07107 A | IPG label 200-240 V 10 A (control README); cord route estimated |
| Chiller mains cord (17.4 A max) | pair | 60 Hz 60 Hz, 24.6073 A; 180 Hz (rectifier harmonics) 180 Hz, 4.92146 A | TEYU CW-6000DN on circuit C, 17.4 A max (control README); position assumed (the CAD has no chiller; its hoses end in front of the bench's right end) |
| HRP-600-24 heater supply (stray field) | dipole | switching 100000 Hz, 0.005 A m2 | dipole sized for ~1 uT at 0.1 m at 100 kHz (estimate) |
| SDR-240-24 control supply | dipole | switching 100000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (+15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (-15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-60-5 (Pi supply) | dipole | switching 70000 Hz, 0.001 A m2 | estimate |
| K1/K2 contactor coils (switching) | dipole | coil turn-off (~5 ms) 30 Hz, 0.01 A m2 | leakage moment 0.01 A m^2 (estimate) |
| Laser's internal supply (outside its chassis) | dipole | switching 100000 Hz, 0.01 A m2; 60 Hz 60 Hz, 0.02 A m2 | ~1.4 kW in a steel 6U chassis; 0.01-0.02 A m^2 outside it (estimate) |
| Chiller compressor and fan (assumed position) | dipole | 60 Hz 60 Hz, 0.05 A m2 | 0.05 A m^2 (estimate); position assumed |
| Scan head's galvo motors and drivers | dipole | galvo steps 3200 Hz, 0.005 A m2 | estimate |

#### At P3: worst induced noise against each threshold (magnetic simulated, electric model)

Board nets: no box, then in the 1590D as built. The DB-25 cable: unshielded, then braided with 360-degree bonds.

| victim | threshold, V | magnetic, no box / unshielded | magnetic, in box / braid | electric, no box / unshielded | electric, in box / braid | worst margin, dB (without / with) | worst sources (magnetic; electric) |
|---|---|---|---|---|---|---|---|
| RS-422 pair on the board (driver to DB-25) | 0.2 | 0.386 uV | 0.0165 uV | 151 uV | 13.8 uV | 62.4 / 83.2 | heater_harness; mains_cab |
| 0-10 V output (op-amp to J3) | 0.1 | 2.32 uV | 0.0989 uV | 27.8 mV | 2.54 mV | 11.1 / 31.9 | heater_harness; mains_cab |
| Gate, laser side (6N137 out NGATE, UCC27517 out, GATE_OUT to J3) | 1.0 | 0.87 uV | 0.0371 uV | 9.89 mV | 904 uV | 40.1 / 60.9 | heater_harness; mains_cab |
| Gate, logic side (GATE_REQ, GATE_DRV, GATE_FINAL) | 0.4 | 1.74 uV | 0.0741 uV | 5.07 mV | 464 uV | 37.9 / 58.7 | heater_harness; mains_cab |
| XY2-100 clock, single-ended legs (XY_CLK Pico to U31, H_CLK U31 to U33) | 0.4 | 2.15 uV | 0.0916 uV | 303 uV | 27.7 uV | 62.4 / 83.2 | heater_harness; mains_cab |
| Watchdog RC timing nodes (74LVC1G123: U10 frame, U12 firmware) | 0.013 | 0.114 uV | 0.00484 uV | 78.5 uV | 7.18 uV | 44.4 / 65.2 | heater_harness; mains_cab |
| Heartbeat line WD_HB (Pico to U12's B input) | 0.4 | 1.06 uV | 0.0453 uV | 7.34 mV | 671 uV | 34.7 / 55.5 | heater_harness; mains_cab |
| Permit one-shot RC nodes (U51 host 250 ms, U52 dwell 100 ms) | 0.013 | 0.502 uV | 0.0214 uV | 0.252 uV | 0.0231 uV | 88.3 / 115.0 | heater_harness; mains_cab |
| Dwell-fault filter node FAULT_F (R62 1 k, C63 1 nF) | 1.0 | 0.177 uV | 0.00756 uV | 122 uV | 11.2 uV | 78.3 / 99.0 | heater_harness; mains_cab |
| DB-25 cable at the head, differential | 0.2 | 20.5 uV | 10.3 uV | 915 uV to 2.74 V | 486 uV | -22.7 / 52.3 | pm15; mains_cab |
| DB-25 cable at the head, common mode | 7.0 | 5.12 mV | 2.58 mV | 45.7 mV to 137 V | 24.3 mV | -25.8 / 49.2 | pm15; mains_cab |

#### Neighbors at P3: distances from FT-1's CAD (axis to axis)

| cable | route | length, m | to the box, mm | to the XY2-100 cable, mm | XY2-100 run within 100 mm, m | to the laser cable, mm | laser run within 100 mm, m |
|---|---|---|---|---|---|---|---|
| xy2 | CAD | 2.27 | 113.0 | 0.0 | 2.4 | 25.0 | 0.38 |
| pm15 | CAD | 1.93 | 271.0 | 15.0 | 1.58 | 235.0 | 0.0 |
| hose #2 | CAD | 1.61 | 395.0 | 105.0 | 0.0 | 546.0 | 0.0 |
| hose #3 | CAD | 1.57 | 398.0 | 105.0 | 0.0 | 550.0 | 0.0 |
| hose #4 | CAD | 1.63 | 402.0 | 94.0 | 0.01 | 555.0 | 0.0 |
| laser | CAD | 1.19 | 108.0 | 25.0 | 0.33 | 0.0 | 1.32 |
| mains_pc | CAD | 0.4 | 98.0 | 41.0 | 0.29 | 28.0 | 0.38 |
| mains_cab | CAD | 0.7 | 288.0 | 52.0 | 0.12 | 134.0 | 0.0 |
| eth | CAD | 0.25 | 147.0 | 79.0 | 0.19 | 63.0 | 0.15 |
| station | CAD | 1.38 | 94.0 | 153.0 | 0.0 | 152.0 | 0.0 |
| stack | CAD | 1.1 | 125.0 | 56.0 | 0.96 | 76.0 | 0.12 |
| interlock | CAD | 1.24 | 184.0 | 80.0 | 0.12 | 20.0 | 0.24 |
| heater #12 | CAD | 1.34 | 103.0 | 75.0 | 0.26 | 114.0 | 0.0 |
| heater #13 | CAD | 0.73 | 268.0 | 15.0 | 0.26 | 179.0 | 0.0 |
| fan | CAD | 0.63 | 269.0 | 25.0 | 0.27 | 182.0 | 0.0 |
| zaber48 | CAD | 1.23 | 493.0 | 405.0 | 0.0 | 122.0 | 0.0 |
| zaber_ac | CAD | 0.24 | 908.0 | 833.0 | 0.0 | 619.0 | 0.0 |
| tc_ext #17 | CAD | 0.46 | 318.0 | 215.0 | 0.0 | 397.0 | 0.0 |
| tc_ext #18 | CAD | 0.46 | 312.0 | 190.0 | 0.0 | 383.0 | 0.0 |
| mains_inside | estimate | 1.26 | 371.0 | 110.0 | 0.0 | 252.0 | 0.0 |
| heater_inside | estimate | 0.89 | 371.0 | 133.0 | 0.0 | 274.0 | 0.0 |
| laser_mains | estimate | 0.26 | 1099.0 | 867.0 | 0.0 | 382.0 | 0.0 |
| chiller_cord | estimate | 0.58 | 695.0 | 835.0 | 0.0 | 835.0 | 0.0 |

#### Electric coupling from each neighbor at P3 (model; transients are estimates)

| aggressor | transient | to the box, mm | E at the box, V/m | gap to the XY2-100 cable, mm | C to the cable, pF | XY2-100 CM, no braid | braid, pigtail | braid, 360 degrees | transient basis |
|---|---|---|---|---|---|---|---|---|---|
| Cabinet mains cord (CAD) | 2000 V / 5 ns | 288.0 | 1399.1 | 45.3 | 0.1101 | 45.7 mV to 137 V | 491 mV | 24.3 mV | IEC 61000-4-4 level 3 EFT burst, 2 kV / 5 ns, as the bound for contact arcs elsewhere on the circuit (test level, not a measurement) |
| Interlock-station cable (CAD): K1's coil through the E-stop | 500 V / 50 ns | 94.0 | 1072.0 | 145.2 | 0.0031 | 323 uV to 445 mV | 35.7 uV | 2.79 uV | K1's 24 VDC coil broken by the E-stop's contact with no suppressor: a showering arc, ~500 V / 50 ns (estimate) |
| Stack-light cable (CAD) | 24 V / 20 ns | 125.0 | 38.8 | 48.3 | 0.6634 | 3.3 mV to 958 mV | 2.24 mV | 133 uV | relay contact closing on the 24 V lamps: 24 V / 20 ns (estimate) |
| Laser interlock cable (CAD): the G9SE's outputs | 24 V / 20 ns | 184.0 | 26.3 | 72.0 | 0.0897 | 447 uV to 382 mV | 303 uV | 17.9 uV | safety-relay contact edge, 24 V / 20 ns (estimate; it switches rarely) |
| Bed heater harness (CAD) | 24 V / 10000 ns | 103.0 | 47.0 | 67.0 | 0.101 | 272 uV to 464 mV | 0.0107 uV | 0.00937 uV | the D1D20 DC SSR switching 24 V in ~10 us (estimate) |
| Well-block heater cable, H2 (CAD) | 24 V / 10000 ns | 268.0 | 18.0 | 7.0 | 0.6135 | 1.66 mV to 8.7 V | 0.0698 uV | 0.0614 uV | as the bed harness |
| Zaber 48 V cord (CAD) | 1 V / 1000 ns | 493.0 | 0.4 | 397.5 | 0.0 | 3.09e-05 uV to 0.0409 uV | 1.47e-08 uV | 6.42e-09 uV | DC; the stepper drives are inside the stages, so the cord carries only ~1 V of ripple edges (estimate) |
| +-15 V head cable (CAD) | 0.5 V / 1000 ns | 271.0 | 0.4 | 7.0 | 9.1734 | 890 uV to 181 mV | 0.472 uV | 0.206 uV | DC from the HDR-150-15s; ~0.5 V of load steps when the galvos accelerate (estimate) |
| Zaber AC cord (CAD) | 2000 V / 5 ns | 908.0 | 444.1 | 825.6 | 0.0 | 3.35e-09 uV to 5.6e-06 uV | 3.51e-08 uV | 1.73e-09 uV | EFT bound as the cabinet's cord |
| Laser mains cord (route estimated) | 2000 V / 5 ns | 1099.0 | 366.8 | 859.1 | 0.0 | 1.12e-09 uV to 1.48e-06 uV | 1.17e-08 uV | 5.79e-10 uV | EFT bound as the cabinet's cord |
| Chiller mains cord (position estimated) | 2000 V / 5 ns | 695.0 | 579.7 | 828.9 | 0.0 | 7.6e-10 uV to 4.91e-06 uV | 7.95e-09 uV | 3.93e-10 uV | EFT bound; the compressor's own relay is the likeliest real source |

#### Shielding effectiveness, magnetic near field, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Hammond 1590D die-cast Al + Al hood, EMC glands, conductive lid gasket (option) | 0.2 | 13.7 | 31.8 | 34.4 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 1a'. Hammond 1590D + hood as built, lid on its 6 screws | 0.2 | 13.7 | 31.8 | 34.4 | 33.8 | 32.5 | 26.9 | 17.7 | 8.1 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 8.9 | 16.3 | 34.5 | 34.6 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 4.9 | 5.1 | 20.6 | 44.7 | 50 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3b. Graphene PLA print, 3 mm | 0 | 0 | 0 | 0 | 0 | 1 | 8.5 | 12.6 | 7.4 |
| 3c. Electrifi print, 3 mm | 0 | 0 | 0 | 2.6 | 22.9 | 28.5 | 26.8 | 17.7 | 8.1 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### Shielding effectiveness, electric near field, 0.1 m, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Hammond 1590D die-cast Al + Al hood, EMC glands, conductive lid gasket (option) | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Hammond 1590D + hood as built, lid on its 6 screws | 142.1 | 117.7 | 91.7 | 77.7 | 51.7 | 42.1 | 28.1 | 17.7 | 8.1 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 142.2 | 117.7 | 91.7 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 136.8 | 112.3 | 86.3 | 72.3 | 46.3 | 36.8 | 22.9 | 12.7 | 3.8 |
| 3b. Graphene PLA print, 3 mm | 142 | 117.5 | 91.5 | 77.5 | 51.5 | 42 | 28 | 17.5 | 8 |
| 3c. Electrifi print, 3 mm | 142.1 | 117.7 | 91.7 | 77.7 | 51.7 | 42.1 | 28.1 | 17.7 | 8.1 |
| 3d. ESD-safe PETG print, 3 mm | 24.1 | 5.6 | 0.4 | 0.1 | 0 | 0 | 0 | 0 | 0 |

#### Shielding effectiveness, plane wave, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Hammond 1590D die-cast Al + Al hood, EMC glands, conductive lid gasket (option) | 132.8 | 121.6 | 97.8 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Hammond 1590D + hood as built, lid on its 6 screws | 131.4 | 116.5 | 91.6 | 77.7 | 51.7 | 42.1 | 28.1 | 17.7 | 8.1 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 120.7 | 118 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 108.8 | 106.3 | 91 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 9.2 | 9.2 | 9.2 | 9.2 | 9.1 | 9 | 8.3 | 6.4 | 2.6 |
| 3b. Graphene PLA print, 3 mm | 39.6 | 39.6 | 39.5 | 39.5 | 37.6 | 34.7 | 26.1 | 17 | 7.9 |
| 3c. Electrifi print, 3 mm | 79.5 | 79.4 | 77.6 | 72.5 | 51.3 | 42 | 28.1 | 17.7 | 8.1 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### Wall materials (published resistivity; SE is the wall alone, model)

| material | rho, ohm cm | R_s (3 mm or wall), ohm/sq | skin depth at 100 MHz, mm | plane wave at 100 MHz, dB | magnetic at 100 kHz, dB | magnetic at 60 Hz, dB | source |
|---|---|---|---|---|---|---|---|
| Conductive PLA (Proto-pasta), 3 mm print | 30 | 100 | 27.5664 | 9.2 | 0.0 | 0.0 | Proto-pasta: 15 ohm cm molded, 30 ohm cm printed along layers, 115 ohm cm across layers (vendor data, MatterHackers/Adafruit listings); 30 ohm cm used |
| Graphene PLA (Black Magic 3D), 3 mm print | 0.6 | 2 | 3.8985 | 39.6 | 0.0 | 0.0 | 0.6 ohm cm (company figure in press coverage; launch sheet 1 ohm cm); printed parts are usually worse than the filament (published studies) |
| Electrifi (copper-polyester), 3 mm print | 0.006 | 0.02 | 0.3898 | 119.6 | 2.8 | 0.0 | 0.006 ohm cm (retailer spec sheet); 0.001-0.1 ohm cm (Multi3D's own copy via Filament2Print), depending on print settings |
| ESD-safe PETG (3DXSTAT), 3 mm print | 3e+07 | 1e+08 | 27566.4448 | 0.0 | -0.0 | 0.0 | 3DXTech: 1e7-1e9 ohm surface resistance (vendor); 1e8 used. Static-dissipative, not a shield |
| Die-cast aluminum (Hammond 1590), 2.0 mm | 7.14e-06 | 3.57e-05 | 0.0135 | 300.0 | 72.6 | 0.41 | t: Hammond 1590 data sheet, wall ~0.08 in. (2 mm), 2.25-2.5 mm on some drawings (data sheet); sigma: 21-27 % IACS for A380/ADC12-type die-casting alloys (published range; Hammond names no grade), 25 % used (estimate) |

#### GetDP check: 2D magnetodynamic FEM vs Kaden's cylinder formula

| section | wall | f, Hz | skin depth, mm | FEM, dB (simulated) | formula, dB (model) | FEM - formula, dB | elements |
|---|---|---|---|---|---|---|---|
| ring | al_diecast | 60 | 17.3652 | 0.82 | 0.86 | -0.03 | 21128 |
| ring | al_diecast | 1000 | 4.2536 | 17.72 | 17.89 | -0.18 | 21128 |
| ring | al_diecast | 20000 | 0.9511 | 46.4 | 46.63 | -0.23 | 22920 |
| ring | al_diecast | 100000 | 0.4254 | 75.77 | 76.07 | -0.3 | 27016 |
| ring | steel_din | 60 | 1.8757 | 7.75 | 7.83 | -0.08 | 21118 |
| ring | steel_din | 1000 | 0.4594 | 17.35 | 17.52 | -0.17 | 23166 |
| ring | steel_din | 20000 | 0.1027 | 88.22 | 88.59 | -0.37 | 286970 |
| ring | electrifi | 100000 | 12.3281 | 4.56 | 4.72 | -0.16 | 21380 |
| ring | electrifi | 2e+06 | 2.7566 | 28.96 | 29.21 | -0.26 | 21380 |
| rect (x) | al_diecast | 60 | 17.3652 | 0.35 | 0.57 | -0.22 | 15970 |
| rect (x) | al_diecast | 1000 | 4.2536 | 14.28 | 16.03 | -1.75 | 15970 |
| rect (x) | al_diecast | 20000 | 0.9511 | 42.91 | 44.71 | -1.81 | 18640 |
| rect (x) | al_diecast | 100000 | 0.4254 | 72.25 | 74.13 | -1.89 | 29926 |
| rect_y (y) | al_diecast | 60 | 17.3652 | 1.49 | 0.57 | 0.92 | 15970 |
| rect_y (y) | al_diecast | 1000 | 4.2536 | 25.08 | 16.03 | 9.05 | 15970 |
| rect_y (y) | al_diecast | 20000 | 0.9511 | 54.49 | 44.71 | 9.77 | 18640 |
| rect_y (y) | al_diecast | 100000 | 0.4254 | 83.99 | 74.13 | 9.86 | 29926 |

#### Meep check: 1D FDTD plane wave through a 3 mm print

| material | f | FDTD, dB (simulated) | sheet formula, dB (model) |
|---|---|---|---|
| pla_protopasta | 100 MHz | 9.35 | 9.2 |
| pla_protopasta | 550 MHz | 9.39 | 9.2 |
| pla_protopasta | 1000 MHz | 9.39 | 9.21 |
| pla_graphene | 100 MHz | 39.82 | 39.64 |
| pla_graphene | 550 MHz | 41.85 | 41.36 |
| pla_graphene | 1000 MHz | 44.78 | 44.07 |

#### Transient common mode on the XY2-100 cable, 1 m side by side (2D solve + lumped model)

| aggressor | cables | gap, mm | C to the live wire, pF/m | no braid, bound | no braid, short cable | braid, 50 mm pigtail | braid, 360 degrees | differential, 360 degrees (2 % imbalance) |
|---|---|---|---|---|---|---|---|---|
| EFT burst on a mains or relay line | on the frame | 0 | 21.181 | 483 V | 10.6 V | 149 V | 3.14 V | 62.9 mV |
| EFT burst on a mains or relay line | on the frame | 20 | 0.698 | 23.7 V | 439 mV | 4.91 V | 103 mV | 2.07 mV |
| EFT burst on a mains or relay line | on the frame | 50 | 0.051 | 1.82 V | 33.6 mV | 374 mV | 7.9 mV | 160 uV |
| EFT burst on a mains or relay line | on the frame | 100 | 0.001 | 35 mV | 600 uV | 7 mV | 200 uV | < 0.1 mV |
| EFT burst on a mains or relay line | 40 mm above | 0 | 26.934 | 1.38e+03 V | 14.7 V | 189 V | 3.98 V | 79.7 mV |
| EFT burst on a mains or relay line | 40 mm above | 20 | 3.232 | 413 V | 2.07 V | 21.5 V | 454 mV | 9.07 mV |
| EFT burst on a mains or relay line | 40 mm above | 50 | 0.869 | 119 V | 566 mV | 5.86 V | 123 mV | 2.47 mV |
| EFT burst on a mains or relay line | 40 mm above | 100 | 0.12 | 16.5 V | 78 mV | 808 mV | 17 mV | 340 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 0 | 21.181 | 99.3 V | 2.17 V | 316 mV | 10.7 mV | 210 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 20 | 0.698 | 3.89 V | 71.8 mV | 8 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 50 | 0.051 | 287 mV | 5.3 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | on the frame | 100 | 0.001 | 5 mV | 100 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 0 | 26.934 | 262 V | 2.79 V | 371 mV | 12.5 mV | 250 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 20 | 3.232 | 67.4 V | 337 mV | 36 mV | 1.2 mV | 20 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 50 | 0.869 | 19.1 V | 90.6 mV | 10 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 100 | 0.12 | 2.65 V | 12.5 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 0 | 21.181 | 9.53 V | 209 mV | 188 mV | 4.8 mV | 100 uV |
| Motor lead, PWM edge | on the frame | 20 | 0.698 | 373 mV | 6.9 mV | 5 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 50 | 0.051 | 28 mV | 500 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 100 | 0.001 | 1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 0 | 26.934 | 25.2 V | 268 mV | 221 mV | 5.6 mV | 110 uV |
| Motor lead, PWM edge | 40 mm above | 20 | 3.232 | 6.47 V | 32.4 mV | 21 mV | 500 uV | 10 uV |
| Motor lead, PWM edge | 40 mm above | 50 | 0.869 | 1.84 V | 8.7 mV | 6 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 100 | 0.12 | 254 mV | 1.2 mV | 1 mV | < 0.1 mV | < 0.1 mV |

<!-- END tables.py -->
