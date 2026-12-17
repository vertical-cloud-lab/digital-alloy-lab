# Scan controller board: thermal model in the Hammond 1590D (issue 551)

## Short answer

**The board runs cool enough in the 1590D at P3. Only the bounding case has no margin.** The chosen box sits on the
bench at P3, in room air under the cabinet. With 25 °C air and the typical load, the board's hottest point is
**57 °C**, and every part is at least **29 K** under its rating (simulated).

The bounding case stacks four things: 44 °C air, every load at its maximum (the optional W5500 Ethernet module too),
a bare die-cast box with emissivity 0.1, and no heat into the bench. There the board peaks at **89.5 °C**, next to the
LASER supply. Two 85 °C-rated parts then read **4 K over** their rating: the B0512S module (89.4 °C) and the gate
6N137 (88.9 °C). Without the W5500 they read **1 K over** (86.1 and 85.7 °C). For the module, 85 °C is the full-load limit of a
−40..+105 °C range with derating above it (data sheet), and it runs at under half load, so the 6N137 is the part
that really binds. The Pico 2 keeps **2.4 K** with the
W5500 and 7.6 K without it (simulated). These parts are checked against the board under them, which is hotter than the air around them. The
box's core air in that case is about 64 °C (model).

| Chosen setup: 1590D on the bench (P3) | 25 °C air, typical | 44 °C air, typical | 44 °C air, max, no W5500 | 44 °C air, max, with W5500 |
|---|---:|---:|---:|---:|
| Board dissipation (estimate) | 2.23 W | 2.23 W | 3.14 W | 4.00 W |
| Hottest point on the board (simulated) | 56.7 °C | 74.9 °C | 86.3 °C | 89.5 °C |
| B0512S (PS2), board under it vs 85 °C (simulated vs data sheet) | 56.1 °C, +28.9 K | 74.3 °C, +10.7 K | 86.1 °C, **−1.1 K** | 89.4 °C, **−4.4 K** |
| 6N137 gate opto (U20) vs 85 °C | 55.9 °C, +29.1 K | 74.1 °C, +10.9 K | 85.7 °C, **−0.7 K** | 88.9 °C, **−3.9 K** |
| Pico 2 (A1) vs 85 °C | 49.4 °C, +35.6 K | 67.9 °C, +17.1 K | 77.4 °C, +7.6 K | 82.6 °C, +2.4 K |
| Hottest junction: 78L05 (U22), TJ vs 125 °C | 61.3 °C | 79.5 °C | 92.4 °C | 95.6 °C, +29.4 K |
| C1 electrolytic: temperature, and life at a 2000 h / 105 °C rating (est.) | 47.7 °C, 106,500 h | 66.1 °C, 29,700 h | 74.8 °C, 16,000 h | 80.3 °C, 11,100 h |

- **Every junction-rated part keeps at least 29 K of margin in every case** (simulated against data-sheet TJ max):
  the LM5164 buck, the 78L05, the AMS1117, the OPA197, the UCC27517 and the SS210.
- **The tight spot is the LASER domain's supply corner.** The B0512S module, the 78L05 and the two 6N137 sit within
  about 30 mm of each other, on and just below the LOGIC-LASER barrier, with the CA-IS3742 beside them. The 78L05
  burns 0.31-0.41 W because the unregulated B0512S runs at about 12.4-12.7 V (estimate).
- **The design's power numbers are low.** The spec's §9 and the lid label give 1.5 W typical and 2.2 W max
  (estimate). This load model gives **2.23 W typical, 3.14 W max without the W5500 and 4.00 W with it**
  (estimate). At J1 the 24 V input draws 2.11, 2.92 and 3.76 W (estimate). Most of the gap is three things:
  - the three 4.7 kΩ status-input resistors burn 0.28 W at 24 V and 0.42 W at 28.8 V;
  - the 78L05 burns 0.31-0.41 W;
  - the W5500 option adds 0.86 W, counting the buck's share.
- **What would buy margin if the box ever sits in 44 °C air** (simulated, worst case, 89.5 °C baseline):
  - leave the W5500 off: 86.3 °C;
  - raise the box's emissivity: paint the outside (84.1 °C), have the inside at 0.2-0.3 (84.7-81.5 °C), or paint
    inside and out (0.9, 72.9 °C);
  - bolt the floor to a metal panel: 83.3 °C. A metal bench under the floor would also help; the model gives it no
    credit.

  On the board, a dropping resistor ahead of the 78L05, or more room between U20 and PS2/U22, would cool the corner.
  Neither was simulated.

![Board temperature, worst case](img/board_temperature_44C.png)

## Setup

**What is modeled** ([`board_thermal.py`](board_thermal.py), model; inputs labeled where they are set):

- **Board.** A 2D finite-volume conduction field on a 0.5 mm grid over the routed 166 × 100 mm outline, with the
  front notch removed. Each cell's sheet conductance is the FR-4 plus the copper of all four layers: 35 µm outer,
  15.2 µm inner (JLC04161H-7628, data sheet).
  - Each layer's copper fraction comes from the routed board. [`copper_raster.py`](copper_raster.py) runs
    [`../si/extract_board.py`](../si/extract_board.py)'s extraction on `scan-controller.kicad_pcb`, which covers
    zones, tracks, pads and vias. It stores the board file's hash and its track and via counts. The model refuses a
    raster that matches neither and falls back to a flagged estimate.
  - The board has 1115 tracks, 343 vias and 16 filled zone layers (pcbnew). Its mean copper fractions are F 0.84,
    In1 0.90, In2 0.82 and B 0.87.
  - The 3.5 mm isolation barriers carry no copper, so only FR-4 conducts across them.
  - Through-thickness gradients are ignored (est. ~2 % of the surface resistance).
- **Parts.** Each part's loss is spread over its courtyard, at the positions in
  [`../../design/board_spec.json`](../../design/board_spec.json). All 226 footprints match the routed board to
  within 0.05 mm (checked with pcbnew).
  - Parts that straddle a barrier (the DC-DC modules, isolators and optos) put their heat into their pads on each
    side, never into the barrier.
  - A junction is the board under the part plus P × ψJB (data sheet where published, else an estimate).
  - A part rated by ambient temperature is checked against the board under it. The board is hotter than the air
    beside the part, so this check is conservative.
- **Losses** ([`power_model.py`](power_model.py), estimate from data-sheet typical values):
  - *typical*: 24 V in, three 24 V status inputs on, a 3.3 V heartbeat, the gate on half the time, the DAC at
    mid-scale, 120 Ω head terminations, no W5500;
  - *max*: 28.8 V on the status inputs, a 5 V heartbeat, the gate always on, the DAC at full scale, 100 Ω
    terminations, the modules at their low efficiency (0.68), and the W5500 module fitted;
  - *max_noeth*: the same as *max* without the W5500, which is the default build (J6 not fitted).

  Small loads are lumped at the nearest modeled part: the status LEDs, the 6N137s' 1 kΩ pull-ups and the GATE_L
  LED. The loss model's energy balance closes within 0.03 W: J1 input plus the status inputs, less what leaves for
  the head, the laser and the 0-10 V load, against the board's dissipation (estimate).
- **Box** (Hammond 1590D, [`../../enclosure/out/enclosure.json`](../../enclosure/out/enclosure.json), drawing):
  187.75 × 119.5 × 56 mm outside. The board stands on four brass M3 × 8 standoffs, with 39.9 mm of air above it to
  the lid and 8.0 mm below it to the floor.
  - Inside, the air above the board is a horizontal layer heated from below (Hollands et al. 1975, published). The
    layer below is stable (Nu = 1). The board (solder mask, emissivity 0.9, published) radiates to walls of
    emissivity 0.1 (natural die-cast, est., the low end).
  - Each standoff conducts 0.06 W/K to the floor (est.).
  - The walls are one node (die-cast aluminum, k 96 W/m·K, est.).
  - Outside, each face convects naturally (Churchill-Chu and Lloyd-Moran, published) and radiates (emissivity 0.1).
    The air is at 85.5 kPa (Provo, est.).
- **Setups compared.** The 1590D on the bench at P3 is the chosen one: lid up, floor on the bench and modeled as
  insulated. The others are:
  - the same box painted outside;
  - the 1590D bolted by its floor to the cabinet's steel back panel (P1, 0.5 W/K contact, est.);
  - a plastic DIN housing of the same size;
  - the bare board on standoffs.

  The hood and glands are left out. Their small extra area would cool the box slightly.
- **Air around the box: 25, 35 and 44 °C.**
  - 44 °C is the upper bound from the
    [back-reflection study](../../../../../analysis/optics/back-reflection/README.md): box air up to 44 °C with the
    fan. It is also FT-1's cabinet with every heater on, +20.4 K over a 23.6 °C room
    ([`electrical.json`](../../../../cad/out/electrical.json), estimate).
  - 35 °C is about the cabinet with the heaters holding: +11.6 K, from the same file (estimate).
  - P3 is outside the cabinet ([`../fields/out/placement.json`](../fields/out/placement.json)), so its air is the
    room's. 44 °C is a bound there, not an expectation.

## Results

**The chosen setup across air temperature and load** (simulated). The worst part is the one with the smallest margin;
it is the B0512S in every row. Ratings are from data sheets.

| Load | Air | Board max | Board mean | Box wall | Box core air (est.) | Worst margin |
|---|---:|---:|---:|---:|---:|---:|
| typical, 2.23 W | 25 °C | 56.7 °C | 43.1 °C | 32.5 °C | 37.8 °C | +28.9 K |
| typical | 35 °C | 66.3 °C | 52.9 °C | 42.5 °C | 47.7 °C | +19.3 K |
| typical | 44 °C | 74.9 °C | 61.6 °C | 51.4 °C | 56.5 °C | +10.7 K |
| max, 4.00 W | 25 °C | 71.7 °C | 54.5 °C | 37.1 °C | 45.8 °C | +13.4 K |
| max | 35 °C | 81.1 °C | 64.1 °C | 47.1 °C | 55.6 °C | +4.0 K |
| max | 44 °C | 89.5 °C | 72.7 °C | 56.0 °C | 64.4 °C | −4.4 K |

**Each part against its rating, chosen setup, 44 °C air** (temperatures simulated, °C). Ratings are from data
sheets, or data-sheet class where marked. The TJ rows add P × ψJB to the board under the part.

| Part | Check | Typical | Max | Rating | Margin at max |
|---|---|---:|---:|---:|---:|
| PS2 B0512S-1WR3 (LASER 12 V) | board under it | 74.3 | 89.4 | 85 °C at full load; −40 to +105 °C, derated (data sheet) | −4.4 K |
| U20 6N137 (gate opto) | board under it | 74.1 | 88.9 | 85 °C (data sheet) | −3.9 K |
| A1 Pico 2 (RP2350) | board + 20 °C/W × P (est.) | 67.9 | 82.6 | 85 °C incl. self-heating (data sheet) | +2.4 K |
| PS1 B0505S-1WR3 (HEAD 5 V) | board under it | 66.5 | 77.5 | 85 °C at full load (data sheet) | +7.5 K |
| U33 SP3485EN (driver) | board under it | 65.0 | 75.1 | 85 °C, EN grade (data sheet) | +9.9 K |
| J6 W5500 module (option) | board under it | n/a | 71.5 | 85 °C (data sheet) | +13.5 K |
| U24 DAC8551 | board under it | 71.2 | 84.1 | 105 °C (data sheet) | +20.9 K |
| U22 78L05 SOT-89 (LASER 5 V) | TJ, ψJB 15 °C/W (est.) | 79.5 | 95.6 | TJ 125 °C (data-sheet class) | +29.4 K |
| U41 EL357N (status in) | board under it | 67.9 | 80.4 | 110 °C (data sheet) | +29.6 K |
| U26 OPA197 | TJ, ψJB 60 °C/W (est.) | 72.9 | 86.0 | 125 °C (data sheet) | +39.0 K |
| U23 CA-IS3742 | board under it | 71.7 | 85.1 | 125 °C (data sheet) | +39.9 K |
| U30 AMS1117-3.3 (HEAD) | TJ, θJC 15 °C/W | 69.7 | 81.1 | TJ 125 °C (data sheet) | +43.9 K |
| L1 33 µH | board under it | 65.8 | 80.6 | 125 °C incl. self-heating (data-sheet class) | +44.4 K |
| D1 SS210 | TJ, 20 °C/W (est.) | 61.0 | 71.6 | TJ 125 °C (data-sheet class) | +53.4 K |
| U27 UCC27517 | TJ, ψJB 50 °C/W (est.) | 70.2 | 83.0 | TJ 140 °C (data sheet) | +57.0 K |
| U1 LM5164 | TJ, ψJB 16.3 °C/W (data sheet) | 71.2 | 91.4 | TJ 150 °C (data sheet) | +58.6 K |

- **The status-input resistors** (R41-R43, 4.7 kΩ 1206) burn 0.14 W each at 28.8 V. That is 67 % of a 1206's rating
  derated to the 85 °C board, with a hot spot near 115 °C (estimate, 220 °C/W). At 24 V they burn 0.09 W, 37 %.
- **C1** (33 µF 100 V electrolytic, 105 °C) runs at 47.7 °C in 25 °C air with the typical load, 66.1 °C in 44 °C
  air, and 80.3 °C in the worst case (simulated, plus 1 K of ripple heating, est.).
  - Its life rating wasn't found. At 2000 h at 105 °C (est.), doubling per 10 K gives 106,500 h, 29,700 h and
    11,100 h; a 1000 h rating halves them.
  - A 5000-10,000 h part would remove the question.
- **The B0512S runs at 54 % of its 1 W at the typical load and 75 % at max** (estimate). Above 85 °C its data sheet
  derates the load. The worst case's 89 °C is the board under it, not the air: it is at the edge of the rating.

![Parts against ratings](img/parts_vs_ratings_44C.png)

**Housings, hottest point on the board at 44 °C air** (simulated). A bare aluminum box is a poor radiator, so the
plastic DIN housing (emissivity 0.9) runs cooler than the unpainted 1590D. The 1590D is chosen for shielding
([`../../enclosure/README.md`](../../enclosure/README.md)), not for cooling.

| Housing | Typical | Max |
|---|---:|---:|
| 1590D on the bench (P3), chosen | 74.9 °C | 89.5 °C |
| 1590D painted outside, on the bench | 71.3 °C | 84.1 °C |
| 1590D bolted to the cabinet's back panel (P1) | 70.9 °C | 83.3 °C |
| Plastic DIN housing | 63.4 °C | 72.5 °C |
| Open board on standoffs | 59.5 °C | 66.0 °C |

![Housings](img/housings_44C.png)

**Sensitivity** (simulated, chosen setup, 44 °C air, max load; baseline board max 89.5 °C):

| Change | Board max |
|---|---:|
| Convection × 0.7 / × 1.3 | 96.1 / 84.8 °C |
| No standoff path / twice the standoff conductance | 94.4 / 88.7 °C |
| Walls at emissivity 0.2 / 0.3 | 84.7 / 81.5 °C |
| Painted inside and out (emissivity 0.9) | 72.9 °C |

The standoffs carry 0.8-1.5 W, about a third of the heat (simulated). The box's emissivity is the biggest unknown.
0.1 is the low end (est.), so the tables above lean hot.

**Checks** ([`out/validation.json`](out/validation.json), [`out/thermal.json`](out/thermal.json)):

- **Solver.** A 1 W disk on an infinite two-sided fin matches the analytic Bessel solution within 0.5 % near the
  source and 1.7 % at 80 mm, where the finite plate's edge shows (simulated vs analytic).
- **Grid.** The 1 mm grid reads 1.6-1.9 K under the 0.5 mm grid at the hot spot (simulated), so the 0.5 mm peaks may
  still read 1-2 K low.
- **Energy.** Every case balances to better than 1e-11.
- **Geometry.** The part positions match the routed board (226 of 226 footprints), and the copper raster comes from
  the same board file (sha256 match).

## Conclusion

The 1590D is a fine thermal home for this board where it is meant to go. On the bench at P3, in room air, every part
keeps 29 K or more of margin (simulated). Even 44 °C air at the typical load leaves 11 K on the tightest part.

The only case without margin is the deliberate stack of upper bounds: 44 °C air, every load at max, and a bare box
at the low end of its emissivity. There the B0512S and the gate 6N137 read 1 K over their 85 °C rating without the
Ethernet module, and 4 K over with it, measured on the board under them. If the box ever moves into the cabinet's
44 °C air, leave the W5500 off and paint the box: −5 K painted outside only, −17 K inside and out (simulated).

Two notes for the design:

- Correct the spec's §9 power table and the lid's "2.2 W max" to about 2.2 W typical and 3.1 W max, or 4.0 W with
  Ethernet (estimate).
- Move heat out of the LASER corner: put a dropping resistor ahead of the 78L05, or move the 6N137s apart from
  PS2/U22.

## Files and how to run

| File | What |
|---|---|
| [`power_model.py`](power_model.py) → [`out/power.json`](out/power.json) | per-part losses, typical / max / max without W5500 (estimate) |
| [`copper_raster.py`](copper_raster.py) → [`out/copper_raster.npz`](out/copper_raster.npz) | the routed board's copper on the 0.5 mm grid, with the board's hash (system python, pcbnew) |
| [`board_thermal.py`](board_thermal.py) → [`out/thermal.json`](out/thermal.json), [`out/fields_44C.npz`](out/fields_44C.npz) | the board and box model: five setups × three air temperatures × two loads, sensitivities, grid check |
| `board_thermal.py validate` → [`out/validation.json`](out/validation.json) | the solver against the analytic disk-on-a-fin solution |
| [`plots.py`](plots.py) → `img/*.png`, `img/video/*.png` | the three figures (README) and their 1920 × 1080 video versions |
| [`summary.py`](summary.py) → [`out/summary.json`](out/summary.json) | the headline numbers |

```bash
python3 copper_raster.py                     # system python with pcbnew, ~2 s
python3 power_model.py && python3 board_thermal.py && python3 plots.py && python3 summary.py   # numpy, scipy, matplotlib; ~6 min
```

The model reads `../../kicad/design.py` for the outline and the barriers. Re-run `copper_raster.py` after any change to
the board's copper. A save that only touches silkscreen keeps the track and via counts, and the old raster is still
accepted.
