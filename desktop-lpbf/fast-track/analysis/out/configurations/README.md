# Simulations of every fast-track configuration

For PR 294's decision video, 2026-12-11. One table compares the fast track's machines, its two ways of making the
parts, and 26 laser candidates, with a column for each metric. Everything here is a model result, a hand calculation
or a number already in the repo. **Nothing has been built or measured.**

Only open-source tools were used, on a four-core runner: CalculiX 2.21 and gmsh (structure), OpenFOAM v2406 (gas),
the repo's own thermal finite-element code checked against CalculiX, the Eagar–Tsai melt-pool model in `process/`,
and the DEM results of PR 355. No university cluster was used.

## Files

| File | What it is |
|---|---|
| [`configurations.csv`](configurations.csv) | **the table**: one row per configuration, one column per headline metric, with the unit in the column name |
| [`metrics.csv`](metrics.csv) | one line per column: unit, which rows it applies to, status, source script, what it means, how many rows are filled |
| [`configurations_long.csv`](configurations_long.csv) | every number from every area, one line each, with its own status, source and note |
| [`lasers.csv`](lasers.csv) | the 26 laser candidates: power, beam quality, spot at the f = 254.4 mm lens, cooling, supply, price |
| `process/`, `thermal/`, `gas/`, `struct/`, `powder/`, `power/`, `machines/` | each area's `results.json`, its own tables and its README |
| [`plots/`](plots/) | plots at 1920 × 1080 px with 34 pt titles and 26 pt labels, one message each, for the video to use as they are |

The scripts are in [`analysis/configurations/`](../../configurations/). `build_table.py` assembles the three CSV files
from the areas' `results.json`.

## The rows

| Kind | Rows | What each stands for |
|---|---|---|
| Machine | `FT-0`, `FT-1-d40`, `FT-1T3`, `FT-1V`, `PR266` | the single-track bench; FT-1 with the Ø40 bed; FT-1 with the 112 × 51 mm three-bar bed; the Ø40 bed in the 12 in. vacuum cube; PR 266's full machine, for reference |
| Made parts | `FT-1-machined`, `FT-1-flat` | FT-1's made parts milled and turned in the BYU shop (`fab/`), against the laser-cut flat redesign (`flat/`) |
| Laser | `L1`, `L1b`, `L1c`–`L1j`, `L1p1`–`L1p8`, `L1v1`–`L1v9` | the planned used 400 W IPG; the 200 W backup; eight used 400–500 W units (PR 375); eight PRC-made units (PR 374); eight units that run on 120 V (PR 376; there is no `L1v7`). The ids are `parts.csv`'s |

A laser row puts that laser on FT-1. Where a machine-level result depends on the laser (plate drift, head load,
circuits), the laser row reads it at that laser's own power, load or supply. Each column's line in `metrics.csv` says
which rule it uses.

## Status of each number

Every record carries one of these:

| Status | Meaning |
|---|---|
| `simulated` | run for this comparison with one of the tools above |
| `hand calculation` | arithmetic on numbers from the repo, with the inputs in the record's note |
| `estimate` | a model outside its calibrated range, or a design assumption |
| `from repo` | copied from a file another analysis in the repo wrote, with the file named |
| `not modeled` | nothing in hand covers it |

## What changes the decision

1. **The laser's rating hardly matters above 300 W; what it plugs into does.** At the design's 76 µm spot the scan
   head's speed limit and the keyhole margin stop the power at 258 W in AlSi10Mg, so every 300, 400 and 500 W laser
   gives the same 13.7 cm³/h (section 1). Then the plate's cooling takes over: to hold the plate within 10 K of
   200 °C, the three-bar build takes 5.5 to 6.2 h with any laser, the 200 W backup included (section 2). An
   air-cooled 300 W laser on 120 V gives that build time from two ordinary circuits with no chiller, where the
   planned 400 W laser needs a two-pole 208/240 V circuit and, since it is most likely water-cooled, a chiller on a
   third circuit (section 6). The costs of the smaller laser: it runs at 86 % of its rating, so it loses 6 to 7 % of the build rate if the powder absorbs
   20 % less than fitted, and it cannot use a larger spot and thicker layers the way a 400 or 500 W laser could
   (+89 % and +146 %).
2. **Build time is set by how fast the plate sheds heat, not by the scan.** The three-bar plate runs 10 K hot at
   45.5 W of absorbed laser heat, and the Ø40 plate at 14.5 W. With no dwell between layers the plates end 19 to
   61 K and 40 to 107 K over the set point. Holding 10 K makes the three-bar build 5.6 to 11.2 h and the Ø40 bed's
   first coupons 1.4 to 2.9 h, depending on how much of the laser's energy the plate absorbs (30 to 60 %). A better
   heat path out of the plate would buy more build time than any laser on the list: holding the block 20 K cooler
   than the plate, for one, about doubles the heat the plate can shed and roughly halves the dwell (section 2).
3. **The frame is under its 60 Hz minimum, and the flat redesign is not the reason.** The flat-stacked head mount is
   as stiff as the machined one (48.6 against 48.7 Hz), and PR 364's gusset fix costs nothing, so the flat route's
   saving of about 90 shop hours comes at no cost in stiffness. But with bolted joints the frame as drawn sits at 43.7
   to 54.7 Hz. Two more diagonals and stiff feet reach 62.0 Hz with the scan head and lens alone, and 55.4 Hz with
   everything the mount really carries (10.37 kg). With the full head, the one bolted frame over 60 Hz (61.5 Hz)
   is that stiffer frame with its feet held as if fixed to a rigid bench (section 4).
4. **Each bed has one open risk, and the cube adds one.** The Ø40 bed's hopper cannot run a build as drawn: in PR
   355's DEM its 3.0 mm slot keeps flowing after the vibrator stops and drops 90 layers' worth a stroke, where the
   three-bar hopper's 1.5 mm slit drops 2.0 (section 5). The three-bar bed's gas flow is the one that may lift
   powder: its peak shear is 0.106 to 0.142 Pa, depending on the mesh, against 0.118 Pa at the top of the range
   where loose powder can start to lift, and it has not settled with the mesh (section 3).
   The vacuum cube's gas sheet is within 3 % of the box's, but its window sits about 100 mm higher, so window
   heating moves the focus 3.3 times as far (section 2), and its pump needs a fourth circuit (section 6).

Every number above is a model result or a hand calculation. Nothing has been built or measured. In the gas flow the
sheet speeds are good to about 2 % on the Ø40 bed and 5 % on the three-bar bed; the peak shear is good to about
10 % on the Ø40 bed and is not settled on the three-bar bed (section 3). 316L is an estimate throughout.

## The table at a glance

33 rows and 182 columns in `configurations.csv`; 10,022 records in `configurations_long.csv`. The tables below carry the columns a decision is most likely to use. The CSV has the rest, and
`metrics.csv` says what each column means and where it came from.

### Machines

**Cost, schedule and build** (from the fast track's own cost and schedule files; nothing simulated here)

| Machine | What it builds | Cost with the planned laser | Weeks to first tracks | Weeks to first coupons | Weeks to first bars | Shop hours, expected | O₂ expected, ppm | Argon, L/min | Argon a build, m³ | Build time, h |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `FT-0` | single tracks and one-layer pads on a Ø40 mm plate, spread by hand | $29,000 to $46,500 | 2.6 to 7.1 | – | – | 138 | 100-1000 | 27 | – | – |
| `FT-1-d40` | Ø30 mm × 15 mm (density cubes) | $37,500 to $57,000 | 3.4 to 9.3 | 4.4 to 11.3 | – | 172 | 100-1000 | 27 | 2.83-3.88 | 0.8-1.6 |
| `FT-1T3` | 112 × 51 mm plate: three tensile-bar blanks, 11 mm tall | $42,500 to $67,500 | 3.4 to 9.3 | 4.4 to 11.3 | 4.8 to 12.3 | 262 | 100-1000 | 86 | 14.9-15.3 | 4.1-6.2 |
| `FT-1V` | Ø30 mm × 15 mm, in a vacuum cube | $49,000 to $71,500 | 4.4 to 12.2 | 5.4 to 14.2 | – | 235 | under 100 | 27 | 2.83-3.88 | 0.8-1.6 |
| `PR266` | Ø25 to Ø75 mm × 40 mm, Ø50 × 110 mm, and three bars | $123,500 to $196,000 | – | 8.0 to 14.0 | – | 359 | under 100, ideally about 10 | 240 | recirculated; about 42 m3 only if run once-through | about 2.9 (three bars) |

**Thermal, gas, structure, powder and power**

| Machine | Heater power to hold 200 °C, W | Warm-up, min | Plate drift over the reference build, no dwell, K (30 % / 60 % absorbed) | Gas sheet over the bed, m/s | Peak shear at the powder, Pa | Peak shear, % of the lift range's top | AlSi10Mg spatter back on the build area, % (gas on / still argon) | Fume caught at the outlet, % | First mode, bolted joints, Hz (frame as drawn / stiffer frame) | Spot shift under gravity, µm | Dose a stroke, layers (pulsed) | Machine's own 120 V branch, A peak | Circuits with the planned laser | Typical draw, W |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `FT-0` | 57 | – | – | 2.63 | 0.064 | 55 | 3.3 / 52.2 | 100 | 48.7 / 62.0 | 9.1 | – | 12.3 | 3 | 2,070 |
| `FT-1-d40` | 57 | 9.5 | 40.4 / 107.0 | 2.63 | 0.064 | 55 | 3.3 / 52.2 | 100 | 48.7 / 62.0 | 9.1 | 90.3 | 13.0 | 3 | 2,090 |
| `FT-1T3` | 108 | 15.1 | 18.6 / 60.6 | 2.85 | 0.106 | 90 | 5.9 / 58.9 | 93 | 48.7 / 62.0 | 9.1 | 2.0 | 14.0 | 3 | 2,150 |
| `FT-1V` | 58 | 9.5 | 40.4 / 107.0 | 2.56 | 0.067 | 57 | 2.6 / 52.2 | 98 | 48.7 / – | 9.1 | 90.3 | 13.0 | 4 | 2,090 |
| `PR266` | – | – | – | – | – | – | – | – | – | – | – | – | 1 | 1,519 |

The first-mode, spot-shift and powder columns repeat across machines that share the part in question: every FT-1
machine has the same gantry and head, and `FT-1V` uses the Ø40 bed's hopper.

### Made parts: machined against flat

| Made parts | Pieces | Shop hours: low / expected / high | Weeks to first coupons, one person (early / late start) | Two people | Made parts, expected cost | First mode, bolted joints, Hz | Flat minus machined, Hz | Lens sag under gravity, µm | Spot shift under gravity, µm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FT-1-machined` | 62 kinds of piece in the flat study (40 to the first coupons, 22 for the three-bar bed); 79 in fab/out/hours.json today with FT-1V's | 81 / 165 / 248 | 5.5 / 6.9 | 3.5 / 6.6 | $11,000 | 48.7 | – | 10.5 | 9.1 |
| `FT-1-flat` | 25 flat, 7 with some shop work left, 7 already sheet, 3 bought, 20 stay machined (of 62) | 61 / 76 / 111 | 3.4 / 6.6 | 2.8 / 6.6 | $7,500 | 48.6 | -0.1 | 10.5 | 9.9 |

### Lasers

Each laser row is that laser on FT-1.

**Supply, cooling and price** (prices to the nearest $500)

| Laser | Unit | Group | W | Spot, µm | Price | Supply | Current, A | Breaker | Chiller | Circuits in all | Typical draw with FT-1T3, W |
|---|---|---|---:|---:|---:|---|---:|---|---|---:|---:|
| `L1` | IPG YLR-400-SM-EOS | planned | 400 | 76 | $2,000 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | probably | 3 | 2,150 |
| `L1b` | IPG YLR-200-SM-EOS (Houston) | backup | 200 | 76 | $2,500 | 120 V | 7.0 | 20 A at 120 V | probably | 3 | 1,870 |
| `L1c` | IPG YLR-500-AC-Y11 | used 400-500 W | 500 | 76 | $14,000 | 208/240 V (120 V if its label reads 100-240 V) | 8.1 | two-pole 15 A at 208/240 V | no | 2 | 1,400 |
| `L1d` | IPG YLR-400-SM-EOS | used 400-500 W | 400 | 76 | $4,000 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,150 |
| `L1j` | SPI redPOWER R4 400 W | used 400-500 W | 400 | 76 | $32,500 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,150 |
| `L1e` | IPG YLR-500-AC | used 400-500 W | 500 | 76 | $7,000 | 208/240 V (120 V if its label reads 100-240 V) | 8.1 | two-pole 15 A at 208/240 V | no | 2 | 1,400 |
| `L1g` | IPG YLR-500-WC | used 400-500 W | 500 | 76 | $1,500 | 208/240 V | 10.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,170 |
| `L1f` | SPI SP-400C-W redPOWER HS | used 400-500 W | 400 | 76 | $20,000 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,150 |
| `L1h` | IPG YLR-400-WC | used 400-500 W | 400 | 76 | $4,500 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,150 |
| `L1i` | IPG YLR-400-WC-Y14 + IPG collimator, new (Maverick) | used 400-500 W | 400 | 76 | $21,000 | 208/240 V | 8.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,150 |
| `L1p1` | Maxphotonics Elite MFSC 500 | PRC-made | 500 | 62 | by quote | 208/240 V | 7.6 | two-pole 15 A at 208/240 V | yes | 3 | 1,730 |
| `L1p8` | Raycus RFL-C500AM | PRC-made | 500 | 70 | by quote | 208/240 V | 8.6 | two-pole 15 A at 208/240 V | yes | 3 | 1,920 |
| `L1p7` | Huaray YFCW500 | PRC-made | 500 | 70 | by quote | 208/240 V | 8.6 | two-pole 15 A at 208/240 V | yes | 3 | 1,920 |
| `L1p2` | BWT Ventus BFL-ACW500-1 | PRC-made | 500 | 76 | by quote | 208/240 V | 9.1 | two-pole 15 A at 208/240 V | no | 2 | 1,500 |
| `L1p3` | Raycus RFL-C500 | PRC-made | 500 | 103 | $5,000 | 208/240 V | 10.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,730 |
| `L1p4` | GW Laser YLLS-500-F | PRC-made | 500 | 89 | by quote | 208/240 V | 9.1 | two-pole 15 A at 208/240 V | no | 2 | 1,730 |
| `L1p5` | GW Laser YLLS-500-W | PRC-made | 500 | 89 | by quote | 208/240 V | 7.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,030 |
| `L1p6` | JPT YDFLC-500-L2-W (Alibaba) | PRC-made | 500 | 105 | $4,000 | 208/240 V | 9.1 | two-pole 15 A at 208/240 V | yes | 3 | 2,590 |
| `L1v1` | IPG YLR-300-AC, new | 120 V | 300 | 76 | by quote | 120 V | 8.8 | 20 A at 120 V | no | 2 | 1,380 |
| `L1v2` | IPG YLR-300-AC, used | 120 V | 300 | 76 | $4,500 | 120 V | 8.8 | 20 A at 120 V | no | 2 | 1,380 |
| `L1v3` | IPG YLR-200-AC, used | 120 V | 200 | 76 | $2,500 | 120 V | 6.1 | 20 A at 120 V | no | 2 | 1,200 |
| `L1v4` | SPI redPOWER QUBE AC 300 (TruFiber 300 P compact) | 120 V | 300 | 77 | by quote | 120 V | 10.0 | 20 A at 120 V | no | 2 | 1,510 |
| `L1v6` | IPG YLM-400-AC + 48 V supply | 120 V | 400 | 73 | by quote | 120 V | 11.4 | 20 A at 120 V | no | 2 | 1,340 |
| `L1v8` | JPT CW-300 single-mode + 48 V supply | 120 V | 300 | 76 | by quote | 120 V | 11.4 | 20 A at 120 V | no | 2 | 1,640 |
| `L1v9` | Raycus RFL-C330-LM + 48 V supply | 120 V | 350 | 91 | $3,000 | 120 V | 13.7 | 20 A at 120 V | yes | 3 | 2,570 |
| `L1v5` | SPI redPOWER QUBE AC 500 (TruFiber 500 P compact) | 120 V | 500 | 77 | by quote | 120 V | 16.7 | 30 A at 120 V | no | 2 | 1,560 |

**Process, thermal and structure** (AlSi10Mg simulated; 316L an estimate)

| Laser | W | Spot, µm | AlSi10Mg: power used, W | Hatch, µm | Build rate, cm³/h | 316L: build rate, cm³/h | Three bars, no dwell, h (AlSi10Mg / 316L) | Three bars with the dwell that holds 10 K, h (AlSi10Mg) | Ø40 plate rise over a build, no dwell, K | Heat into the box, W | Focus shift, mm (Ø40 / three-bar) | Added head mass, kg | Spot shift from fiber pull, µm | First mode with this fiber end, Hz (frame as drawn / stiffer frame) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1b` | 200 | 76 | 200 | 79 | 10.7 | 6.5 | 4.9 / 7.6 | 5.5 | 34.3 | 71 | 0.09 / 0.05 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1c` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1d` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1j` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1e` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1g` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1f` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1h` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1i` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1p1` | 500 | 62 | 190 | 75 | 10.1 | 6.6 | 5.2 / 7.5 | 5.6 | 33.2 | 70 | 0.09 / 0.05 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p8` | 500 | 70 | 227 | 90 | 12.2 | 8.5 | 4.4 / 6.0 | 5.5 | 37.3 | 76 | 0.11 / 0.05 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p7` | 500 | 70 | 227 | 90 | 12.2 | 8.5 | 4.4 / 6.0 | 5.5 | 37.3 | 76 | 0.11 / 0.05 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p2` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.6 | 81 | 0.12 / 0.06 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p3` | 500 | 103 | 408 | 145 | 19.5 | 14.3 | 3.0 / 3.9 | 6.2 | 55.1 | 104 | 0.19 / 0.09 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p4` | 500 | 89 | 327 | 123 | 16.6 | 12.0 | 3.4 / 4.5 | 5.8 | 47.5 | 92 | 0.15 / 0.07 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p5` | 500 | 89 | 326 | 122 | 16.5 | 11.9 | 3.5 / 4.5 | 5.8 | 47.4 | 92 | 0.15 / 0.07 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1p6` | 500 | 105 | 417 | 147 | 19.8 | 14.5 | 3.0 / 3.8 | 6.2 | 55.9 | 105 | 0.19 / 0.10 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1v1` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1v2` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1v3` | 200 | 76 | 200 | 79 | 10.7 | 6.5 | 4.9 / 7.6 | 5.5 | 34.3 | 71 | 0.09 / 0.05 | 0.64 | 1.4 | 47.5 / 60.6 |
| `L1v4` | 300 | 77 | 262 | 102 | 13.8 | 9.8 | 4.0 / 5.3 | 5.6 | 41.0 | 82 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1v6` | 400 | 73 | 241 | 95 | 12.8 | 9.0 | 4.2 / 5.7 | 5.5 | 38.8 | 78 | 0.11 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |
| `L1v8` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 5.6 | 40.6 | 81 | 0.12 / 0.06 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1v9` | 350 | 91 | 337 | 126 | 17.0 | 11.5 | 3.4 / 4.6 | 5.9 | 48.5 | 94 | 0.16 / 0.08 | 2.00 | 7.1 | 45.2 / 57.9 |
| `L1v5` | 500 | 77 | 262 | 102 | 13.8 | 9.8 | 4.0 / 5.3 | 5.6 | 41.0 | 82 | 0.12 / 0.06 | 1.00 | 3.6 | 46.9 / 59.9 |

## 1. Process window for each laser

Scripts: `process_model.py`, `process_window.py`, `process_stages.py`, `process_plots.py`. Data: [`process/`](process/). Status: AlSi10Mg
`simulated`, 316L `estimate`.

**What was computed.** For each of the 26 lasers and for AlSi10Mg and 316L: the melt pool's width and depth, the power
above which the pool keyholes, the power below which layers stop fusing, the window between the two, and the fastest
parameter set inside that window with a margin on both sides. From that set come the build rate and the time of two
reference builds: the Ø40 bed's first coupons (333 layers) and the three-bar build (366 layers).

**What it shows.**

- **At the design's 76 µm spot, a laser above 300 W buys no build rate.** The scan head tops out at 1.25 m/s, and at
  that speed the keyhole margin stops the power at 258 W in AlSi10Mg (hatch 101 µm, 13.7 cm³/h) and 291 W in 316L
  (9.7 cm³/h). Every 300, 400 and 500 W laser with that spot lands on the same set.
- **A 200 W laser is slower but inside the window for AlSi10Mg:** 10.7 cm³/h, which makes the three-bar build 4.9 h
  instead of 4.0 h. In 316L it gives 6.5 cm³/h at 0.9 m/s, and the three-bar build takes 7.6 h instead of 5.4 h.
- **The spot matters more than the rating.** With a 103 µm spot, `L1p3` (500 W) reaches 19.5 cm³/h in AlSi10Mg and
  14.3 cm³/h in 316L, and the three-bar build drops to 3.0 h and 3.9 h. With a 62 µm spot, `L1p1` (also 500 W) gets
  only 10.1 and 6.6 cm³/h, less than the 200 W backup's rate in AlSi10Mg. For the lasers that end in a QBH connector the spot is set by the collimator bought with
  them, so it is a choice and not a property of the laser.
- **Where 200 and 300 W stop** (widest hatch the rule allows at 1.25 m/s and the 76 µm spot; under 50 µm counts as
  too fine to use):

  | Alloy | Layer | 150 W | 200 W | 250 W | 300 W and up |
  |---|---|---:|---:|---:|---:|
  | AlSi10Mg | 30 µm | 53 µm | 79 µm | 98 µm | 101 µm |
  | AlSi10Mg | 40 µm | closed | 54 µm | 81 µm | 84 µm |
  | AlSi10Mg | 50 µm | closed | closed | 49 µm | 55 µm |
  | 316L | 30 µm | closed | 43 µm | 61 µm | 72 µm |
  | 316L | 40 µm | closed | closed | closed | 38 µm |

![Build rate by laser power](plots/process-build-rate-by-laser-power.png)

**More power pays only with a larger spot and thicker layers** (`process/process_gain_by_laser.csv`,
`process_classes.csv`). Defocusing the beam and thickening the layer, inside the same margin rule:

| Laser | In focus, 30 µm layers | Best spot and layer | Build rate | Gain | Three bars, no dwell |
|---|---:|---|---:|---:|---:|
| 200 W (`L1b`) | 10.7 cm³/h | 110 µm spot, 30 µm layers | 10.8 cm³/h | +1 % | 4.9 h |
| 300 W (`L1v1`) | 13.7 cm³/h | 150 µm spot, 40 µm layers | 18.1 cm³/h | +33 % | 3.0 h |
| 400 W (`L1`) | 13.7 cm³/h | 110 µm spot, 50 µm layers | 25.8 cm³/h | +89 % | 2.2 h |
| 500 W (`L1c`) | 13.7 cm³/h | 125 µm spot, 60 µm layers | 33.6 cm³/h | +146 % | 1.7 h |

These are AlSi10Mg numbers. They need the beam 4 to 7 mm out of focus, which the design does not plan, and layers
of 40 to 60 µm (the fast track's spreading DEM is for a 40 µm gap only). The plate's cooling still limits the build
time (section 2).

**Sensitivity** (`process/process_sensitivity.csv`: each laser's set re-run and re-optimized with one input changed).

| Change | 200 W | 300 W | 400 and 500 W |
|---|---:|---:|---:|
| Absorptivity 20 % lower (AlSi10Mg) | −25 % | −6 to −7 % | no change |
| Absorptivity 20 % higher (AlSi10Mg) | +20 % | no change | no change |
| Spot 10 % smaller / larger (AlSi10Mg) | no change | −14 % / +12 to +13 % | −14 % / +13 % |
| Plate at 25 °C instead of 200 °C (AlSi10Mg) | −45 % | −33 % | −33 % |
| Plate at 25 °C (316L) | −14 % | −13 % | −13 % |

A 300 W laser runs the AlSi10Mg set at 86 % of its rating, so it has little in hand: if the powder absorbs 20 % less
than fitted, the set needs 322 W and the 300 W laser loses 6 to 7 % of the build rate, while a 400 W laser loses
nothing. The heated plate is worth a third of the AlSi10Mg build rate. The AlSi10Mg set stays inside the published
bounds (King 30, Tang 1) in every variant. The 316L set sits at the keyhole bound with no margin, so it leaves the
bound when the absorptivity is 20 % higher or the spot 10 % smaller.

**How the numbers are made.** The Eagar–Tsai model in `process/meltpool.py`, unchanged: a Gaussian surface source on
a half-space with constant properties and no latent heat. Keyholing is judged with King's normalized enthalpy
([doi:10.1016/j.jmatprotec.2014.06.005](https://doi.org/10.1016/j.jmatprotec.2014.06.005)), and lack of fusion with
Tang's rule (H/W)² + (t/D)² ≤ 1 ([doi:10.1016/j.addma.2016.12.001](https://doi.org/10.1016/j.addma.2016.12.001)).
The parameter set has to keep a margin: King's number at most 22.5 and Tang's sum at most 0.45 for AlSi10Mg, 30 and
0.75 for 316L, and a hatch of at least 50 µm. Layers are 30 µm, the plate is at 200 °C, speeds run from 0.3 to
1.25 m/s in steps of 0.05 m/s, and the laser's rating is the ceiling with no optics loss. The model has no mesh and
no random numbers, so there is no seed and no mesh check for this area.

**Limits.**

- AlSi10Mg's absorptivity (0.20) is fitted to 15 published track widths, with an rms error of 0.17 in log width,
  about 20 % either way. 316L's (0.32) is fitted to the 14 tracks of Kamath 2014
  ([doi:10.1007/s00170-014-5954-9](https://doi.org/10.1007/s00170-014-5954-9)) on a 54 µm spot, and its other
  properties are rounded handbook values, so every 316L number is an estimate.
- The model has no keyhole physics. It says where keyholing starts by a published threshold, not how deep a keyhole
  goes, and it ignores spatter and denudation.
- The plateau above 300 W is a consequence of the speed limit and the spot. A faster scan head, thicker layers or a
  larger spot would use more power, as the table above shows.
- No optics loss is taken off the laser's rating. A few percent lost in the head, lens and window comes off the
  300 W laser's 14 % of headroom first.
- The spot is computed from the laser's M², the beam diameter at the scan head and the f = 254.4 mm lens. M² is a
  maker's figure for most units and an assumption for some (`laser_M2_basis`).

## 2. Thermal: heaters, plate drift over a build, heat into the box and the window

Scripts: `thermal_fe.py`, `thermal_window.py`, `thermal_table.py`, `thermal_plots.py`. Data and the full write-up:
[`thermal/README.md`](thermal/README.md). Status: `simulated` for the finite-element cases run today,
`hand calculation` for the per-laser scaling and the window, `from repo` where a case has not been re-run.

**What was computed.** The heated bed of each machine in the repo's thermal finite-element code: the heater power
that holds 200 °C, the warm-up, and how far the plate runs above 200 °C for a given laser heat. From that, for each
laser at its own process point: the plate's rise over a build with no pause between layers, the pause (dwell) that
keeps it within 10 K, and the build time with that dwell. Separately: the laser light the bed does not absorb, which
heats the box, and the heating of the window and cover slide, which moves the focus.

**What it shows.**

- **The heaters have power to spare.** Holding 200 °C takes 57 W on the Ø40 bed (58 W in the vacuum cube, and 57 to
  62 W on `FT-0`'s bench, in 39 °C box air and in 25 °C room air) and 108 W on the three-bar bed, against 300 W and
  400 W of cartridges. From 20 °C the Ø40 plate reaches 199 °C in 6.4 min and its block in 9.5 min; the three-bar
  plate takes 8.9 min and its block 15.1 min. The Ø25 sleeve in the Ø40 well holds 200 °C with 58 W and warms up in
  8.4 min (block 11.4 min).
- **The box fan is needed, not optional.** With it on, the recoater stage's hottest point is 39 °C in the box and
  36 °C in the cube, under the stage's 50 °C rating. With it off the model gives 71 °C and 61 °C.
- **The plate's cooling, not the laser, sets the build time.** The Ø40 plate runs 10 K hot at 14.5 W of absorbed
  laser heat, and the three-bar plate at 45.5 W. A build with no dwell puts in more, 35 to 69 W on the Ø40 bed and
  63 to 125 W on the three-bar bed (30 to 60 % of the laser energy absorbed), so the Ø40 plate ends 40 to 107 K hot
  and the three-bar plate 19 to 61 K hot.
- **Layer-by-layer runs agree with those steady values and show how fast the plate gets there.** At 30 % absorbed
  the plate is 40.6 K hot after 110 layers on the Ø40 bed (steady: 40.4 K) and 18.9 K hot after 24 layers on the
  three-bar bed (steady: 18.6 K). At 60 % it is 96 K and 53 K hot at the end of those runs and still rising toward
  107 K and 61 K. In all four runs the plate passes +10 K within the first three layers.
- **With the dwell that holds 10 K, every laser gives about the same build time:** 5.5 to 6.2 h for the three bars
  in AlSi10Mg at 30 % absorbed, against 3.0 to 5.2 h with no dwell, and 1.4 to 1.6 h for the Ø40 bed's first
  coupons, against 0.5 to 0.7 h. A stronger laser shortens the scan and lengthens the dwell by the same amount. At
  60 % absorbed the times double.
- **A cooler block lets the plate shed about twice the heat.** With the block held 20 K below the plate and the
  plate's own heater off during the build, the laser heat that keeps the plate within 10 K rises from 14.5 to
  26.6 W on the Ø40 bed and from 45.5 to 81.7 W on the three-bar bed, which roughly halves the dwell. Both numbers
  hold within 0.3 % on a finer mesh. These two cases are in [`thermal/README.md`](thermal/README.md), not in the
  table.
- **Heat into the box:** the heaters put 52 to 56 W into the box air. The laser light the bed does not absorb adds 70
  to 105 W on the Ø40 bed and 114 to 220 W on the three-bar bed, averaged over a layer with no dwell.
- **A clean window moves the focus by under 1 mm at any power,** against a Rayleigh range of 3.9 mm: 0.09 to
  0.23 mm in the box, 0.05 to 0.11 mm on the three-bar bed and 0.30 to 0.75 mm in the vacuum cube, from 200 to
  500 W.
- **The vacuum cube is the weak point for the optics.** Its window sits about 100 mm higher, so the same heating
  moves the focus 3.3 times as far. With a coating at the bound for "clean" (0.1 % absorbed a face) the focus moves
  3.65 mm at 500 W, where the spot would be about 40 % wider.

![Three-bar build time by laser](plots/thermal-t3-build-time-by-laser.png)

**How the numbers are made.** Steady and transient heat conduction on linear tetrahedra, each body meshed from the
CAD, heaters under their control loops, argon and box air as heat-transfer coefficients, radiation to the box, and
the laser as a uniform flux over the scanned area. Mesh sizes, node counts and time steps are in the area's README.
The numbers agree with the repo's earlier thermal results to within 4 %. The set points, laser sweeps, warm-ups,
layer-by-layer runs, cooler-block cases and the Ø25 sleeve each have a mesh check, and the warm-ups a time-step check
(section 8). Powers, times and plate rises change by 1.3 % or less. Small quantities change more: the warm-up's
overshoot (1.2 to 1.4 K) by up to 5 %, the swing within a layer on the Ø40 bed by 3.6 %, and one plate rise of
0.05 K (the cooler block at 20 W) by 0.02 K.

**Limits.**

- The share of the laser energy the plate absorbs is a range (30 to 60 %), not a measurement, and every drift and
  dwell number scales with it. It is a different quantity from the melt-pool model's absorptivity (0.20 for
  AlSi10Mg), which describes the track and not the whole plate.
- 10 K is the band chosen here. A lab that accepts a hotter plate needs less dwell.
- The melt pool is not resolved, so the swing within a layer (11 to 22 K on the bare Ø40 substrate in the repo's
  earlier runs) is not in the drift numbers, which are layer means.
- The window numbers depend on a coating absorption that has not been measured.
- `FT-0` has a heater set point only: it has no recoater or piston stage in the model and no build cycle, so no
  drift numbers. `FT-1V` uses the Ø40 bed's warm-up and drift, since it carries the same cassette. `PR266` has no
  thermal number in the repo.

## 3. Gas flow: the argon sheet, shear at the powder, and spatter

Scripts: `gas_cases.py`, `gas_run_case.sh`, `gas_post.py`, `gas_spatter.py`, `gas_plots.py`. Data and the full
write-up: [`gas/README.md`](gas/README.md). Status: `simulated` for the Ø40 bed in the box and in the cube, the
three-bar bed on today's CAD and all spatter; `from repo` for the three-bar bed's headline flow numbers and their
mesh study.

**What was computed.** The argon cross-flow over the bed in OpenFOAM, on today's CAD: the Ø40 bed in the purge box
and in the vacuum cube (four meshes each), the three-bar bed (three meshes), and the cube once more at 120 % flow.
From each flow field: the speed of the gas sheet 3 mm over the build area, the shear at the powder against the
range where loose powder starts to lift, the share of fume that reaches the collector, and where spatter droplets of
10 to 150 µm land.

**What it shows.**

- **The cube's gas sheet is about 3 % slower than the box's.** Over the Ø40 bed the sheet runs at 2.63 m/s in the
  box and 2.56 m/s in the cube on their fine meshes, and at 2.65 and 2.58 m/s on the finest ones, so the gap holds
  as the meshes are refined. Both averages are over the 2.5 m/s target, but the sheet is at the target or faster
  over 84 % of the build area in the box and over 65 % in the cube. Going by the 120 % case below, about 1 L/min
  more argon would close the gap (an estimate; that case was not run), so the gas flow is not a reason to pick one
  enclosure over the other.
- **The three-bar bed runs faster,** 2.85 to 3.02 m/s over the blanks at its 86 L/min.
- **The shear at the powder is inside the range where loose 63 µm powder can start to lift on the Ø40 bed, and
  reaches the top of it on the three-bar bed.** That range runs from 0.053 to 0.118 Pa. On the Ø40 bed the peak is
  0.064 to 0.067 Pa in the box and 0.067 to 0.076 Pa in the cube (the fine and the finest mesh of each), 55 to 64 %
  of the top. On the three-bar bed the peak is 0.106 Pa on the repo's fine mesh of the same nozzle fix, and 0.122,
  0.109 and 0.142 Pa on the coarse, medium and fine meshes of today's CAD. It has not settled with the mesh, and
  two of those three values are over the top. On the fine mesh 2.3 % of the blanks' area is over the top; the
  average over the blanks is 0.060 to 0.068 Pa, a little over the bottom. The three-bar bed's flow is the one that
  may lift powder.
- **The gas cuts the spatter that falls back on the part by a factor of 6 to 20.** On the Ø40 bed about 3 % of the
  droplets of either alloy land back on the build area (2.6 to 3.3 % across the box, the cube and their two finest
  meshes), against 52 % of AlSi10Mg and 37 % of 316L in still argon. On the three-bar bed 5.7 to 5.9 % of
  AlSi10Mg and 6.2 to 6.5 % of 316L land back (fine and medium mesh), against 59 % and 42 %.
- **Large droplets are the ones that escape the sheet.** Droplets of 60 µm and less are almost all carried off. Of
  the 100 and 150 µm droplets about a third fly up out of the sheet to the walls and roof, and 9 % (AlSi10Mg) to
  19 % (316L) reach the cover slide.
- **Fume reaches the collector on the first pass:** 99 to 100 % in the box, 98 to 99 % in the cube and 90 to 96 %
  on the three-bar bed.
- **More flow buys little spatter and costs margin.** At 120 % flow in the cube (32.4 L/min, medium mesh) the sheet
  speeds up by 19 %, to 2.96 m/s, and all of the build area is over the target. The peak shear rises by 31 %, to
  0.092 Pa, 78 % of the lift range's top. Spatter back on the build area falls only from 2.8 to 2.2 % (AlSi10Mg).

![Where AlSi10Mg spatter lands on the Ø40 bed](plots/gas-spatter-alsi10mg-d40.png)

**How the numbers are made.** Steady `simpleFoam` with the k-ω SST model, argon at 27 L/min on the Ø40 bed and
86 L/min on the three-bar bed. Spatter droplets are tracked through the finished flow field with drag and gravity:
launch speeds of 1, 3 and 10 m/s at 30, 60 and 90° from random points of the build area, seed 20261211.

**Limits.**

- **The sheet speed over the Ø40 bed is settled, in the box and in the cube, and each needed a fourth mesh to show
  it.** Over the three refinements it rose 4.8 %, 5.3 % and 0.7 % in the box, to 2.65 m/s on 899,285 cells, and
  6.3 %, 3.1 % and 0.5 % in the cube, to 2.58 m/s on 852,078 cells. The table quotes the fine meshes (2.63 and
  2.56 m/s). With the expected order of 2 the estimated error is 1.4 % in the box (2.61 to 2.69 m/s) and 1.0 % in
  the cube (2.55 to 2.61 m/s). The likely reason both cases converge slowly is the sheet itself: it is 4 mm tall and
  has only 5, 8 and 10 cells across its height on the coarse, medium and fine meshes.
- **The peak shear on the Ø40 bed is not settled to better than about 10 %.** It goes back and forth with the mesh:
  0.070, 0.064 and 0.067 Pa on the box's three finest meshes, and 0.070, 0.067 and 0.076 Pa on the cube's. The last
  step is +3.7 % in the box and +11 % in the cube, which is why the peak is given as a range above. Between the two
  finest meshes the mean shear on the build area moves by 4 to 7 % and the speed 1 mm over the bed by 5 to 7 %: the
  layer nearest the powder is the least resolved part of these flows. The share of spatter that lands back on the
  build area moves by 0.2 points or less in the box and by 0.5 to 0.7 points in the cube.
- **The three-bar bed's peak shear is not settled.** Today's CAD was run on three meshes (227,542, 804,594 and
  1,548,028 cells). The peak shear over the blanks goes 0.122, 0.109 and 0.142 Pa: down 12 %, then up 23 %. At the
  last step the mean shear rises 12 % and the sheet speed 2.7 % (2.91, 2.93 and 3.02 m/s), more than at the step
  before, so no error estimate can be made from these three. The fine case is also the least settled run: it was
  cut to 650 iterations to fit the session, its fields are averaged over iterations 500 to 650 where the other two
  use 500 to 800 (on the medium case that shorter window moves the probes' means by under 0.4 %), its speed probes
  still drift by 1 to 3 % over the last 130 iterations, and its mesh has 241 wrongly oriented face pyramids where
  the medium mesh has none. The table's headline
  flow numbers stay the repo's fine mesh of the same nozzle fix on the earlier CAD (0.106 Pa), whose own three-mesh
  study settles within 2 % for speed and 5 % for shear. Read the three-bar bed's peak shear as 0.106 to 0.142 Pa:
  at the top of the lift range, and possibly over it.
- The lift range is one published correlation for 63 µm powder. Finer powder, 316L and a real spread layer's
  cohesion are not covered.
- Spatter has no bounce, break-up or cooling in flight, and the launch speeds and angles have equal weights instead
  of a measured distribution.
- `FT-0` uses the Ø40 box's flow. `PR266`'s flow was not modeled here.

## 4. Structure: gantry and head mount

Scripts: `struct_cfg.py`, `struct_report.py`. Data and the full write-up: [`struct/README.md`](struct/README.md).
Status: `simulated` (CalculiX), with each laser's fiber pull and added mass as `estimate`.

**What was computed.** The gantry frame with the scan head and lens (7.14 kg) on its mount, in CalculiX: the first
three natural frequencies, the lens's drop and the spot's shift at the bed under gravity, and the spot's shift for a
pull on the fiber. The cases cover the head mount machined and flat-stacked, with and without PR 364's gusset fix,
the range of bolted-joint stiffness, a stiffer frame, and the mass and fiber pull each laser adds at the head.

**What it shows.**

- **The flat-stacked head mount is as stiff as the machined one:** 48.6 Hz against 48.7 Hz for the first natural
  frequency on the frame as drawn, and 61.9 Hz against 62.0 Hz on the stiffer frame.
- **PR 364's gusset fix costs nothing measurable:** cutting two gussets back to clear the input stack changes the
  first natural frequency by +0.1 to +0.2 Hz against three full gussets.
- **The frame, not the mount, is the soft part, and as drawn it is under the 60 Hz minimum.** With bolted joints
  the first natural frequency is 43.7 to 54.7 Hz, depending on how stiff the joints turn out, and 48.7 Hz in the
  middle. Only rigid joints (64.5 Hz) or two more diagonals with stiff feet (62.0 Hz) clear 60 Hz.
- **With everything the mount really carries, the stiffer frame also needs rigidly held feet to reach 60 Hz.** The
  cases above carry the scan head and lens, 7.14 kg, as the repo's earlier analysis did. With all of the head's
  parts (10.37 kg) the first natural frequency is 43.1 Hz on the frame as drawn and 55.4 Hz on the stiffer frame
  (43.0 and 55.3 Hz with the flat-stacked mount). The one bolted frame over 60 Hz with the full head is the stiffer
  frame with its feet held as if fixed to a rigid bench: 61.5 Hz. With every joint at the stiff end of the bolted
  range instead, it is just under the line (59.96 Hz). Rigid joints would give 74.7 Hz, and 57.7 Hz on the frame as drawn.
- **The slot-and-nut joints inside the flat-stacked mount do not matter for the first mode.** With the mount's
  pieces meshed apart and joined at each slot by springs, going from rigid to loose slots changes the first natural
  frequency by 0.003 Hz and the lens's drop by 0.08 µm.
- **Gravity** drops the lens 10.5 µm and moves the spot 9.1 µm at the bed. Both are fixed offsets that focusing and
  the scan calibration remove.
- **The fiber's pull is what moves the spot during a build:** 0.71 µm for each newton in the worst direction. With
  the pull assumed for each kind of fiber end, that is 1.4 µm for a laser with an affixed collimator (2 N), 3.6 µm
  for a medium one (5 N) and 7.1 µm for a QBH collimator on an armored cable (10 N), against a 76 µm spot.
- **A heavier collimator lowers the frequency a little:** 47.5 Hz with 0.64 kg added, 46.9 Hz with 1 kg and 45.2 Hz
  with 2 kg, from 48.7 Hz. On the stiffer frame the same masses give 60.6, 59.9 and 57.9 Hz, so only a laser with a
  light fiber end keeps it over 60 Hz.

![First natural frequency over the joint stiffness range](plots/struct-f1-joint-range.png)

**How the numbers are made.** The frame and mount from the CAD as second-order tetrahedra at 12 mm, the head and
lens as one rigid body with its rotary inertia, the bolted joints as springs (3 kN m/rad and 20 kN/mm for the middle
case, with a soft and a stiff end), and the feet fixed. The results match the repo's earlier ones, from before PR
364, within 0.4 Hz.

**Limits.**

- The joint stiffness is the largest unknown. It is a range from handbook values for single brackets, not a
  measurement, and it moves the answer by 11 Hz.
- The fiber pull and added mass for each laser are estimates by kind of fiber end (`laser_head_load`), not maker's
  figures.
- Every FT-1 machine has the same gantry, so the machine rows repeat these numbers. `FT-1V`'s cube and `PR266`'s
  frame were not modeled.
- The first natural frequency carries about 1 Hz from how the model ties the mount to the cross-beams. The joint
  model puts one set of springs at the center of each pair of touching parts. The split flat-stacked mount touches
  the beams through more pairs than the same mount fused into one piece, and reads 49.6 Hz against 48.6 Hz for that
  reason alone. The machined-against-flat comparison uses fused mounts on both sides.
- The 9 mm mesh finds one more touching pair of parts than the 12 mm mesh (a knee brace against a side plate), which
  alone moves the first natural frequency by 1.9 %. With that pair left out on every mesh, the frame as drawn gives
  48.63, 48.74, 48.74 and 48.56 Hz at 16, 12, 9 and 7 mm, and the stiffer frame 62.31, 62.01 and 61.87 Hz at 16, 12
  and 9 mm (section 8). Whether those two parts touch is worth a check in the CAD.
- The flat mount's 0.1 Hz deficit is the same on every mesh (0.096, 0.098 and 0.103 Hz at 16, 12 and 9 mm). The
  full-head frame that clears 60 Hz gives 61.43, 61.49 and 61.47 Hz at 16, 12 and 9 mm, so it stays about 1.4 Hz
  over the line. Every other case in the table has at least a 16 against 12 mm check, with the first natural
  frequency within 0.5 %. The static results move more: up to 5 % for the spot shift under gravity.
- The fully bonded frame did not mesh, so the rigid-joint case stands in as the upper bound.

## 5. Powder: hopper dose and layer quality

Scripts: `powder_table.py`, `powder_plots.py`. Data: [`powder/`](powder/). Status: `from repo` and `hand calculation`;
**no new DEM run was finished.**

**What was computed.** Nothing new was simulated. The table collects PR 355's DEM results (hopper discharge and blade
spreading, LAMMPS) for each bed, and scales them by hand to the cases PR 355 did not run: 316L, and the strokes and
layers a build needs.

**What it shows.**

- **The three-bar bed's hopper doses about right, and the Ø40 bed's hopper does not.** With the vibrator braked
  0.15 s after it starts, the three-bar hopper (1.5 mm slit) drops 0.60 g a stroke, 2.0 times a 40 µm layer, and a
  full hopper lasts 292 strokes. The Ø40 hopper (3.0 mm slot) keeps running after the brake: 6.0 g a stroke, 90 times
  a layer, so a full hopper lasts 7 strokes and the overflow fills in 3 layers. A build on the Ø40 bed needs 250 to
  333 layers. The Ø40 hopper needs a slot near 1.5 mm or a shutter before it can run a build
  (`powder_what_changes`).
- **The three-bar build nearly empties its hopper.** It needs 164 g of AlSi10Mg, 94 % of the hopper's 175 g, and 367
  layers at 30 µm against 292 strokes a full hopper. One refill, or a larger hopper, is part of that build.
- **The spread layer is thin and patchy in the model:** packing 0.22 and 44 % coverage for a 40 µm gap with the cord
  held still, and worse (0.12, 26 %) if the vibrator shakes the cord all stroke. The first few layers build up to a
  full layer; this is the DEM's single-layer result, not a steady state.
- **316L was not simulated.** By density the dose per stroke is 2.9 times heavier (22.6 g against 7.7 g as drawn on
  the three-bar hopper) for the same sheet thickness, and the powder is less cohesive for its weight (Bond number 21
  against 63), so it should flow more freely and may not arch at the 1.5 mm slit the way AlSi10Mg does.

![Powder load and dose by bed](plots/powder-load-and-dose-by-bed.png)

**Seeds and particles.** PR 355's fixed seeds, unchanged (hopper: diameters 21, packing 4, refill 1000 plus the chunk
number, refill diameters 91; spread: diameters 17, packing 8, floor bumps 1). The hopper run is a 1 mm slice with
about 1,900 coarse grains (grain scale 6), topped up as it drains; the spread strip has about 12,900 grains at real
size. Solver: LAMMPS 20251210, JKR contact with rolling and twisting resistance, one core.

**Limits.**

- Coarse grains and softened contacts: read the absolute numbers as estimates, and the mechanisms and trends as the
  result. PR 355 checked two things: grain scale 6 against 4 changes the discharge rate by 2 % and the sheet's mass
  by 8 %, and a contact modulus of 5 MPa against 1 MPa leaves the layer's coverage at 44 %.
- The lot and the day's humidity move the dose by up to a factor of two (23 to 40 mg/mm/s across the lots tried).
- `FT-0` has no hopper to simulate: a hand-pushed bar is not the DEM's steady 40 mm/s blade.
- `PR266`'s roller dose is not modeled, because the roller's flutes are not drawn.
- The 316L DEM re-run (`powder_rerun_dem.py`) was started by the first run and not saved.

## 6. Power and cooling

Scripts: `power_table.py`, `power_plots.py`. Data and the full write-up: [`power/README.md`](power/README.md).
Status: `hand calculation`, with the chiller class and the typical draw as `estimate`.

**What was computed.** For each machine: the current on its own 120 V branch, at the peak and while holding
temperature. For each laser: its supply voltage, current, breaker, whether it needs a chiller and of what size, how
many circuits the room has to provide, and the typical and largest draw of machine, laser and chiller together.

**What it shows.**

- **Every machine's own branch fits one ordinary 15 A, 120 V outlet:** 12.3 A at the peak for `FT-0`, 13.0 A for
  `FT-1-d40` and `FT-1V`, 14.0 A for `FT-1T3`, and 8.0 to 10.8 A while holding. The peak is above the 12 A
  continuous limit of a 15 A circuit, but it lasts only for the warm-up.
- **The laser decides how many circuits the room needs.** The planned laser (`L1`, 200–240 V) needs three: a
  two-pole 208/240 V, 15 A circuit for the laser (8.1 A, 68 % of the limit), a 120 V circuit for its chiller, and the
  machine's outlet. An air-cooled 120 V laser (`L1v1`, `L1v2`: 300 W, 8.8 A) needs two ordinary circuits and no
  chiller.
- **Every 120 V laser up to 400 W fits a 20 A circuit of its own** (6.1 to 13.7 A against the 16 A continuous
  limit). The 500 W unit (`L1v5`, 16.7 A) needs a 30 A circuit. None can share the machine's outlet.
- **Typical draw while building is 1.2 to 2.7 kW** across all lasers on `FT-1T3`, and 2.2 kW with the planned
  laser. A chiller adds about 0.6 kW. All of it ends up as heat in the room.
- **`FT-1V`'s vacuum pump adds 9.8 A** (a 1/2 hp motor's table value), which is a circuit of its own while it runs.

![Circuits by laser](plots/power-circuits-by-laser.png)

**Limits.** These are label and table values, not measurements. The planned laser's cooling is "probably water":
the listing's photos do not show which. Two used 500 W units (`L1c`, `L1e`) are listed as 100–240 V by a
distributor while IPG's own sheet says 200–240 V from 400 W up; at 120 V they would draw 14.0 A. The room's panel
voltage and spare circuits have not been checked on site. No mesh or seed applies.

## 7. Cost, schedule and shop hours

Script: `machines_ref.py`. Data and the full write-up: [`machines/README.md`](machines/README.md). Status:
`from repo` and `hand calculation`. Nothing here is a simulation: these columns are in the table so that the video
can show cost and time next to the physics.

**What it shows.** The fast-track machines cost $29,000 to $71,500 with the planned laser and reach their first
tracks in 2.6 to 12.2 weeks. PR 266's machine costs $123,500 to $196,000 and reaches its first prints 8 to 14 weeks
after its design freeze. The flat redesign cuts FT-1's shop hours from 165 to 76 and its made-parts cost from
$11,000 to $7,500.

**Files that disagree.** The machines area found 13 places where two files in the repo give different numbers for the
same thing. They are listed, with the one used here, in [`machines/disagreements.csv`](machines/disagreements.csv).
The largest is PR 266's cost:

| Where | PR 266's cost |
|---|---|
| `desktop-lpbf/bom.csv` on this branch (64 lines, last changed 2026-11-25), quantity × unit price summed | $76,500 to $161,000 |
| The fast track's `README.md`, Short answer | $70,500 to $154,000 |
| `bom.csv` on PR 266's own branch (71 lines, 2026-12-09), and its README | $123,500 to $196,000 all new; $90,000 to $152,000 with used parts |

The fast-track branch carries an older copy of PR 266's `bom.csv`, seven lines shorter than the one on PR 266's
branch. **The table uses PR 266's branch,** because it is the newer file and it is the one its own README quotes. A comparison made from
the fast-track branch's copy would make PR 266's machine look $35,000 to $47,000 cheaper than its own documents
say. Merging PR 266's branch into the fast track's, or deleting the stale copy, would remove the mismatch.

## 8. Convergence checks, meshes and seeds

The request asks for a convergence check on every finite-element and CFD case reported. Each line below compares one
quantity on two meshes of the same case (or, where marked, at two time steps on one mesh); the change is the finer
one's value against the coarser one's.

| Area | Case | Quantity | Mesh size, mm | Nodes or cells | Value | Change | Note |
|---|---|---|---:|---:|---:|---:|---|
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | f1 Hz | 16 → 12 | 69,759 → 97,742 | 48.63 → 48.74 | +0.2 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 12 → 9 | 97,742 → 162,269 | 48.74 → 49.68 | +1.9 % | CalculiX 2.21, C3D10 |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,742 | 48.63 → 48.74 | +0.2 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 12 → 9 | 97,742 → 162,269 | 48.74 → 48.74 | 0.0 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 9 → 7 | 162,269 → 264,007 | 48.74 → 48.56 | -0.4 % | CalculiX 2.21, C3D10 |
|  | flat-stacked mount, g3 bolted (middle), touches under 10 nodes left out | f1 Hz | 16 → 12 | 68,684 → 96,715 | 48.53 → 48.65 | +0.2 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 12 → 9 | 96,715 → 159,524 | 48.65 → 48.64 | 0.0 % | CalculiX 2.21, C3D10 |
|  | g4b bolted (stiff brace ends, thick foot plates), touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 62.31 → 62.01 | -0.5 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 12 → 9 | 111,097 → 179,504 | 62.01 → 61.87 | -0.2 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), full head 10.37 kg, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 42.95 → 43.12 | +0.4 % | CalculiX 2.21, C3D10 |
|  | g4b bolted (stiff brace ends, thick foot plates), full head 10.37 kg, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 55.61 → 55.43 | -0.3 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), three full gussets (before the fix), touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,966 → 98,137 | 48.49 → 48.63 | +0.3 % | CalculiX 2.21, C3D10 |
|  | g4b, brace ends stiffened, feet fixed, full head 10.37 kg, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 61.43 → 61.49 | +0.1 % | CalculiX 2.21, C3D10 |
|  |  | f1 Hz | 12 → 9 | 111,097 → 179,504 | 61.49 → 61.47 | 0.0 % | CalculiX 2.21, C3D10 |
|  | g4b, every joint at the stiff end, feet fixed, full head 10.37 kg, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 59.85 → 59.96 | +0.2 % | CalculiX 2.21, C3D10 |
|  | g3 as drawn, soft joints, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 43.61 → 43.67 | +0.1 % | CalculiX 2.21, C3D10 |
|  | g3 as drawn, stiff-end joints, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 54.52 → 54.74 | +0.4 % | CalculiX 2.21, C3D10 |
|  | g3 as drawn, rigid joints, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 64.28 → 64.53 | +0.4 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), collimator 0.5 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 47.66 → 47.81 | +0.3 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), collimator 1 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 46.74 → 46.89 | +0.3 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), collimator 2 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 69,759 → 97,834 | 45.02 → 45.19 | +0.4 % | CalculiX 2.21, C3D10 |
|  | g4b bolted (stiff brace ends, thick foot plates), collimator 0.5 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 61.22 → 60.94 | -0.5 % | CalculiX 2.21, C3D10 |
|  | g4b bolted (stiff brace ends, thick foot plates), collimator 1 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 60.17 → 59.9 | -0.4 % | CalculiX 2.21, C3D10 |
|  | g4b bolted (stiff brace ends, thick foot plates), collimator 2 kg added, touches under 10 nodes left out | f1 Hz | 16 → 12 | 83,022 → 111,097 | 58.13 → 57.92 | -0.4 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), flat MK-09 split, slot joints rigid, every touch tied | f1 Hz | 16 → 12 | 68,827 → 95,854 | 49.54 → 49.65 | +0.2 % | CalculiX 2.21, C3D10 |
|  | g3 bolted (middle), flat MK-09 split, slot joints loose, every touch tied | f1 Hz | 16 → 12 | 68,827 → 95,854 | 49.54 → 49.64 | +0.2 % | CalculiX 2.21, C3D10 |
|  | flat-stacked minus machined mount, g3 bolted (middle) | f1 flat minus machined Hz | 16 → 12 | 68,684 → 96,715 | -0.096 → -0.098 | -2.1 % | difference of mode 1, flat-stacked less machined MK-09, both on g3 bolted (middle) with small touches left out |
|  |  | f1 flat minus machined Hz | 12 → 9 | 96,715 → 159,524 | -0.098 → -0.103 | -5.1 % | difference of mode 1, flat-stacked less machined MK-09, both on g3 bolted (middle) with small touches left out |
| Thermal (finite elements) | steady_d40 | heater power total W | 2.6 → 2 | 36,748 → 56,120 | 56.8 → 56.73 | -0.1 % | conv_steady_d40_1.3 against steady_d40 |
|  |  | heater power total W | 2 → 1.4 | 56,120 → 114,090 | 56.73 → 56.66 | -0.1 % | steady_d40 against conv_steady_d40_0.7 |
|  | steady_t3 | heater power total W | 3.25 → 2.5 | 51,842 → 78,897 | 107.8 → 107.8 | -0.1 % | conv_steady_t3_1.3 against steady_t3 |
|  |  | heater power total W | 2.5 → 2 | 78,897 → 125,337 | 107.8 → 106.9 | -0.8 % | steady_t3 against conv_steady_t3_0.8 |
|  | warmup_d40 | warmup substrate 199C min | 2.6 → 2 | 36,748 → 56,120 | 6.4 → 6.4 | 0.0 % | warmup_d40 against conv_warmup_d40_1.0 |
|  |  | warmup block 199C min | 2.6 → 2 | 36,748 → 56,120 | 9.533 → 9.533 | 0.0 % | warmup_d40 against conv_warmup_d40_1.0 |
|  |  | warmup substrate overshoot K | 2.6 → 2 | 36,748 → 56,120 | 1.4 → 1.38 | -1.4 % | warmup_d40 against conv_warmup_d40_1.0 |
|  |  | warmup substrate 199C min | 2 → 1.6 | 56,120 → 86,604 | 6.4 → 6.4 | 0.0 % | conv_warmup_d40_1.0 against conv_warmup_d40_0.8 |
|  |  | warmup block 199C min | 2 → 1.6 | 56,120 → 86,604 | 9.533 → 9.533 | 0.0 % | conv_warmup_d40_1.0 against conv_warmup_d40_0.8 |
|  |  | warmup substrate overshoot K | 2 → 1.6 | 56,120 → 86,604 | 1.38 → 1.42 | +2.9 % | conv_warmup_d40_1.0 against conv_warmup_d40_0.8 |
|  |  | warmup substrate 199C min | 2.6 (time step 2 → 1 s) | 36,748 → 36,748 | 6.4 → 6.383 | -0.3 % | warmup_d40 against conv_warmup_d40_dt1 |
|  |  | warmup block 199C min | 2.6 (time step 2 → 1 s) | 36,748 → 36,748 | 9.533 → 9.517 | -0.2 % | warmup_d40 against conv_warmup_d40_dt1 |
|  |  | warmup substrate overshoot K | 2.6 (time step 2 → 1 s) | 36,748 → 36,748 | 1.4 → 1.43 | +2.1 % | warmup_d40 against conv_warmup_d40_dt1 |
|  | warmup_t3 | warmup substrate 199C min | 3.25 → 2.5 | 51,842 → 78,897 | 8.867 → 8.833 | -0.4 % | warmup_t3 against conv_warmup_t3_1.0 |
|  |  | warmup block 199C min | 3.25 → 2.5 | 51,842 → 78,897 | 15.1 → 14.93 | -1.1 % | warmup_t3 against conv_warmup_t3_1.0 |
|  |  | warmup substrate overshoot K | 3.25 → 2.5 | 51,842 → 78,897 | 1.22 → 1.28 | +4.9 % | warmup_t3 against conv_warmup_t3_1.0 |
|  |  | warmup substrate 199C min | 2.5 → 2.12 | 78,897 → 111,862 | 8.833 → 8.833 | 0.0 % | conv_warmup_t3_1.0 against conv_warmup_t3_0.85 |
|  |  | warmup block 199C min | 2.5 → 2.12 | 78,897 → 111,862 | 14.93 → 14.8 | -0.9 % | conv_warmup_t3_1.0 against conv_warmup_t3_0.85 |
|  |  | warmup substrate overshoot K | 2.5 → 2.12 | 78,897 → 111,862 | 1.28 → 1.25 | -2.3 % | conv_warmup_t3_1.0 against conv_warmup_t3_0.85 |
|  |  | warmup substrate 199C min | 3.25 (time step 2 → 1 s) | 51,842 → 51,842 | 8.867 → 8.85 | -0.2 % | warmup_t3 against conv_warmup_t3_dt1 |
|  |  | warmup block 199C min | 3.25 (time step 2 → 1 s) | 51,842 → 51,842 | 15.1 → 15.03 | -0.4 % | warmup_t3 against conv_warmup_t3_dt1 |
|  |  | warmup substrate overshoot K | 3.25 (time step 2 → 1 s) | 51,842 → 51,842 | 1.22 → 1.26 | +3.3 % | warmup_t3 against conv_warmup_t3_dt1 |
|  | laser_d40 | plate rise at 14W K | 2.6 → 2 | 36,748 → 56,120 | 9.27 → 9.2 | -0.8 % | laser_d40 against conv_laser_d40_1.0 |
|  |  | plate rise at 34.6W K | 2.6 → 2 | 36,748 → 56,120 | 40.3 → 40.14 | -0.4 % | laser_d40 against conv_laser_d40_1.0 |
|  |  | plate rise at 69.3W K | 2.6 → 2 | 36,748 → 56,120 | 107 → 106.8 | -0.1 % | laser_d40 against conv_laser_d40_1.0 |
|  |  | laser heat for plus10K W | 2.6 → 2 | 36,748 → 56,120 | 14.48 → 14.53 | +0.3 % | laser_d40 against conv_laser_d40_1.0; +10 K power interpolated on the shared powers 14, 34.6, 69.3 W only |
|  | laser_t3 | plate rise at 46W K | 3.25 → 2.5 | 51,842 → 78,897 | 10.27 → 10.27 | 0.0 % | laser_t3 against conv_laser_t3_1.0 |
|  |  | plate rise at 62.6W K | 3.25 → 2.5 | 51,842 → 78,897 | 18.59 → 18.63 | +0.2 % | laser_t3 against conv_laser_t3_1.0 |
|  |  | plate rise at 125.2W K | 3.25 → 2.5 | 51,842 → 78,897 | 60.71 → 60.88 | +0.3 % | laser_t3 against conv_laser_t3_1.0 |
|  |  | laser heat for plus10K W | 3.25 → 2.5 | 51,842 → 78,897 | 44.78 → 44.78 | 0.0 % | laser_t3 against conv_laser_t3_1.0; +10 K power interpolated on the shared powers 46, 62.6, 125.2 W only |
|  | lasertr_d40 | set A0.6 drift end of build K | 2.6 → 2 | 36,748 → 56,120 | 96.09 → 95.8 | -0.3 % | lasertr_d40 against conv_lasertr_d40_1.0 |
|  | lasertr_t3 | set A0.6 drift end of build K | 3.25 → 2.5 | 51,842 → 78,897 | 52.86 → 53.01 | +0.3 % | lasertr_t3 against conv_lasertr_t3_1.0 |
|  | lever_d40 | plate rise at 27.5W K | 2.6 → 1.6 | 36,748 → 86,604 | 11.38 → 11.39 | +0.1 % | lever_d40 against conv_lever_d40_0.8 |
|  |  | laser heat for plus10K W | 2.6 → 1.6 | 36,748 → 86,604 | 26.59 → 26.58 | 0.0 % | lever_d40 against conv_lever_d40_0.8; +10 K power interpolated on the shared powers 20, 27.5 W only |
|  | lever_t3 | plate rise at 75W K | 3.25 → 2 | 51,842 → 125,337 | 6.65 → 6.73 | +1.2 % | lever_t3 against conv_lever_t3_0.8 |
|  |  | plate rise at 90W K | 3.25 → 2 | 51,842 → 125,337 | 14.18 → 14.3 | +0.8 % | lever_t3 against conv_lever_t3_0.8 |
|  |  | laser heat for plus10K W | 3.25 → 2 | 51,842 → 125,337 | 81.67 → 81.48 | -0.2 % | lever_t3 against conv_lever_t3_0.8; +10 K power interpolated on the shared powers 75, 90 W only |
|  | steady_d25 | heater power total W | 1.6 → 1.28 | 60,767 → 95,046 | 57.84 → 57.75 | -0.1 % | steady_d25 against conv_steady_d25_0.8 |
|  | warmup_d25 | warmup substrate 199C min | 2.08 (time step 2 → 1 s) | 39,199 → 39,199 | 8.433 → 8.433 | 0.0 % | warmup_d25 against conv_warmup_d25_dt1 |
|  |  | warmup block 199C min | 2.08 (time step 2 → 1 s) | 39,199 → 39,199 | 11.37 → 11.38 | +0.1 % | warmup_d25 against conv_warmup_d25_dt1 |
|  |  | warmup substrate overshoot K | 2.08 (time step 2 → 1 s) | 39,199 → 39,199 | 1.38 → 1.41 | +2.2 % | warmup_d25 against conv_warmup_d25_dt1 |
| Gas (OpenFOAM) | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | sheet speed 3mm mean (m/s) | 11.7 → 7.28 | 74,331 → 256,478 | 2.372 → 2.491 | +4.8 % | re-run today |
|  |  | bed shear max (Pa) | 11.7 → 7.28 | 74,331 → 256,478 | 0.07545 → 0.07046 | -7.1 % | re-run today |
|  |  | fume caught (%) | 11.7 → 7.28 | 74,331 → 256,478 | 87.91 → 94.36 | +6.8 % | re-run today |
|  | FT-1-d40: spatter through the coarse and the medium flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 1.811 → 3.289 | +44.9 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 2.222 → 3.233 | +31.3 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (medium to fine) | sheet speed 3mm mean (m/s) | 7.28 → 5.83 | 256,478 → 475,156 | 2.491 → 2.629 | +5.2 % | re-run today |
|  |  | bed shear max (Pa) | 7.28 → 5.83 | 256,478 → 475,156 | 0.07046 → 0.06441 | -9.4 % | re-run today |
|  |  | fume caught (%) | 7.28 → 5.83 | 256,478 → 475,156 | 94.36 → 100 | +5.6 % | re-run today |
|  | FT-1-d40: spatter through the medium and the fine flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 7.28 → 5.83 | 256,478 → 475,156 | 3.289 → 3.256 | -1.0 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 7.28 → 5.83 | 256,478 → 475,156 | 3.233 → 2.989 | -8.2 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (fine to xfine) | sheet speed 3mm mean (m/s) | 5.83 → 4.66 | 475,156 → 899,285 | 2.629 → 2.648 | +0.7 % | re-run today |
|  |  | bed shear max (Pa) | 5.83 → 4.66 | 475,156 → 899,285 | 0.06441 → 0.06691 | +3.7 % | re-run today |
|  |  | fume caught (%) | 5.83 → 4.66 | 475,156 → 899,285 | 100 → 98.68 | -1.3 % | re-run today |
|  | FT-1-d40: spatter through the fine and the xfine flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 5.83 → 4.66 | 475,156 → 899,285 | 3.256 → 3.033 | -7.3 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 5.83 → 4.66 | 475,156 → 899,285 | 2.989 → 3 | +0.4 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | sheet speed 3mm mean (m/s) | 11.6 → 7.31 | 69,056 → 237,119 | 2.329 → 2.486 | +6.3 % | re-run today |
|  |  | bed shear max (Pa) | 11.6 → 7.31 | 69,056 → 237,119 | 0.06585 → 0.07011 | +6.1 % | re-run today |
|  |  | fume caught (%) | 11.6 → 7.31 | 69,056 → 237,119 | 96.04 → 96.15 | +0.1 % | re-run today |
|  | FT-1V: spatter through the coarse and the medium flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 2.744 → 2.756 | +0.4 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 2.778 → 2.856 | +2.7 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (medium to fine) | sheet speed 3mm mean (m/s) | 7.31 → 5.85 | 237,119 → 446,655 | 2.486 → 2.565 | +3.1 % | re-run today |
|  |  | bed shear max (Pa) | 7.31 → 5.85 | 237,119 → 446,655 | 0.07011 → 0.06739 | -4.0 % | re-run today |
|  |  | fume caught (%) | 7.31 → 5.85 | 237,119 → 446,655 | 96.15 → 97.98 | +1.9 % | re-run today |
|  | FT-1V: spatter through the medium and the fine flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 7.31 → 5.85 | 237,119 → 446,655 | 2.756 → 2.611 | -5.5 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 7.31 → 5.85 | 237,119 → 446,655 | 2.856 → 2.711 | -5.3 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (fine to xfine) | sheet speed 3mm mean (m/s) | 5.85 → 4.63 | 446,655 → 852,078 | 2.565 → 2.578 | +0.5 % | re-run today |
|  |  | bed shear max (Pa) | 5.85 → 4.63 | 446,655 → 852,078 | 0.06739 → 0.07583 | +11.1 % | re-run today |
|  |  | fume caught (%) | 5.85 → 4.63 | 446,655 → 852,078 | 97.98 → 99.23 | +1.3 % | re-run today |
|  | FT-1V: spatter through the fine and the xfine flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 5.85 → 4.63 | 446,655 → 852,078 | 2.611 → 3.278 | +20.3 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 5.85 → 4.63 | 446,655 → 852,078 | 2.711 → 3.244 | +16.4 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min, current CAD (coarse to medium) | sheet speed 3mm mean (m/s) | 11.7 → 7.28 | 227,542 → 804,594 | 2.907 → 2.934 | +0.9 % | re-run today |
|  |  | bed shear max (Pa) | 11.7 → 7.28 | 227,542 → 804,594 | 0.1222 → 0.1089 | -12.2 % | re-run today |
|  |  | fume caught (%) | 11.7 → 7.28 | 227,542 → 804,594 | 86.12 → 89.57 | +3.9 % | re-run today |
|  | FT-1T3: spatter through the coarse and the medium flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 11.7 → 7.28 | 227,542 → 804,594 | 6.189 → 5.944 | -4.1 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 11.7 → 7.28 | 227,542 → 804,594 | 5.989 → 6.478 | +7.5 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min, current CAD (medium to fine) | sheet speed 3mm mean (m/s) | 7.28 → 5.83 | 804,594 → 1,548,028 | 2.934 → 3.017 | +2.7 % | re-run today |
|  |  | bed shear max (Pa) | 7.28 → 5.83 | 804,594 → 1,548,028 | 0.1089 → 0.1419 | +23.3 % | re-run today |
|  |  | fume caught (%) | 7.28 → 5.83 | 804,594 → 1,548,028 | 89.57 → 95.82 | +6.5 % | re-run today |
|  | FT-1T3: spatter through the medium and the fine flow | spatter back on build area, AlSi10Mg, mean of 10-150 um (%) | 7.28 → 5.83 | 804,594 → 1,548,028 | 5.944 → 5.667 | -4.9 % | same 18000 launches on both fields (seed 20261211) |
|  |  | spatter back on build area, 316L, mean of 10-150 um (%) | 7.28 → 5.83 | 804,594 → 1,548,028 | 6.478 → 6.233 | -3.9 % | same 18000 launches on both fields (seed 20261211) |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | sheet speed 3mm mean (m/s) | 11.6 → 7.27 | 218,598 → 769,507 | 2.864 → 2.861 | -0.1 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |
|  |  | bed shear max (Pa) | 11.6 → 7.27 | 218,598 → 769,507 | 0.1042 → 0.1035 | -0.8 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |
|  |  | fume caught (%) | 11.6 → 7.27 | 218,598 → 769,507 | 83.95 → 89.73 | +6.5 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | sheet speed 3mm mean (m/s) | 7.27 → 5.81 | 769,507 → 1,484,313 | 2.861 → 2.849 | -0.4 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |
|  |  | bed shear max (Pa) | 7.27 → 5.81 | 769,507 → 1,484,313 | 0.1035 → 0.1059 | +2.3 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |
|  |  | fume caught (%) | 7.27 → 5.81 | 769,507 → 1,484,313 | 89.73 → 93.12 | +3.6 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today |

115 of the 328 checked quantities are shown. The rest, with the full notes, are in [`struct/convergence.csv`](struct/convergence.csv), [`thermal/convergence.csv`](thermal/convergence.csv) and [`gas/convergence.csv`](gas/convergence.csv).

For the structure cases the table shows the first natural frequency. The lens's drop changes by up to 3 % between
meshes and the spot shift under gravity by up to 5 %; those rows are in `struct/convergence.csv`.

In the thermal rows, the laser heat for +10 K is interpolated between the powers that both meshes ran. That is why
the three-bar bed's row reads 44.8 W where the full sweep, with more powers, gives the 45.5 W quoted in section 2.

**Meshes.**

- **Structure:** second-order tetrahedra (C3D10) from gmsh with one largest element size across the frame: 12 mm for
  the reported values, and 16, 9 and 7 mm for the checks above. CalculiX's direct solver, and ARPACK for the modes. The joints are
  springs, so the mesh does not set their stiffness.
- **Thermal:** the repo's own finite-element code (`analysis/fea/ft_thermal.py`) on linear tetrahedra from gmsh. Each
  body is meshed on its own and the bodies are joined by surface couplings. The mesh scale is 1.3 for the transient
  cases and 1.0 for the steady ones, with 0.7 to 0.85 for the checks. Node counts and time steps are in
  [`thermal/README.md`](thermal/README.md).
- **Gas:** OpenFOAM v2406, steady `simpleFoam` with the k-ω SST model. One factor scales the cell size at every
  refinement level: coarse 1.6, medium 1.0 (the mesh of the repo's earlier cases), fine 0.8 and, for the Ø40 bed in the box and in
  the cube, extra fine 0.63. Cell counts and the Richardson estimate for each case are in [`gas/README.md`](gas/README.md).

**Seeds.**

| Where | Seed |
|---|---|
| Spatter tracking in the gas flow (`gas_spatter.py`): launch points on the build area | 20261211 |
| Powder DEM (PR 355's runs, copied): hopper diameters 21, packing 4, refill 1000 plus the chunk number, refill diameters 91; spread diameters 17, packing 8, floor bumps 1 | unchanged |
| Process window, power, thermal finite elements, structure | none: these are deterministic |

Mesh generation (gmsh, snappyHexMesh) is deterministic for a given input and thread count; the structure and thermal
runs used one thread each.

## Not done

State at the end of the run, 01:00 UTC on 2026-12-12. Nothing is still running.

| Area | Not done | Why it matters |
|---|---|---|
| Gas | A mesh fine enough near the powder to settle the peak shear on the Ø40 bed. It still moves 4 % (box) and 11 % (cube) between the two finest meshes. | Sheet speeds are settled to 1.0 to 1.4 %. The peak shear is given as a range: 0.064 to 0.067 Pa in the box, 0.067 to 0.076 Pa in the cube. |
| Gas | A mesh study that settles the three-bar bed's peak shear on today's CAD. Three meshes give 0.122, 0.109 and 0.142 Pa, and the fine case ran 650 iterations where the others ran 800. | The table quotes the repo's fine mesh of the same nozzle fix (0.106 Pa). The peak is at the top of the lift range (0.118 Pa) and possibly over it. |
| Gas | `PR266`'s flow; 316L's lift range; flow rates other than the design's (one case at 120 % in the cube). | |
| Thermal | Layer-by-layer runs for each class of laser (the per-laser drift comes from the steady sweeps), and a build taller than 10 mm on the Ø40 bed (the 15 mm case did not finish). `FT-1V`'s and `FT-0`'s set points rest on the Ø40 bed's mesh check. | |
| Thermal | `FT-0` beyond its heater set point: it has no recoater, piston stage or build cycle in the model. | |
| Structure | Mesh checks of 36 probe and variant cases, which ran at 12 mm only ([`struct/README.md`](struct/README.md) lists them). The fully bonded frame did not mesh. | Every case in the table has a mesh check; the probes differ from checked cases only in a spring stiffness or a point mass. |
| Structure | `FT-1V`'s cube and `PR266`'s frame. | |
| Powder | Any new DEM run: 316L, the Ø40 hopper with a 1.5 mm slot or a shutter, layers of 30 µm or of 50 µm and more. | The powder columns are PR 355's AlSi10Mg results and hand scaling. |
| Process | 316L beyond an estimate; optics losses; a keyhole or spatter model. | |
| `PR266` | Thermal, gas and structure numbers. Its row has only what its own branch reports: cost, schedule, shop hours, power. | The reference machine is compared on cost and time, not on physics. |

pycalphad, which the request allowed, was not used: no column depends on phase equilibria.

## Running it again

Python 3.12 with numpy, scipy, matplotlib, gmsh, cadquery and meshio; CalculiX (`ccx`) on the path; Docker with the
image `opencfd/openfoam-run:2406`. From `desktop-lpbf/fast-track/analysis/configurations/`:

```bash
python lasers.py                      # lasers.csv
python machines_ref.py                # machines/ and its three plots
python process_window.py && python process_plots.py
python powder_table.py && python powder_plots.py
python power_table.py && python power_plots.py

# thermal: finite-element cases by name or by group (stage1 is about an hour on one core)
python thermal_fe.py list
python thermal_fe.py run stage1 && python thermal_fe.py run stage2 && python thermal_fe.py run conv
python thermal_window.py && python thermal_table.py && python thermal_plots.py

# structure: CalculiX cases, minutes each at 12 mm; the conv* stages are the mesh checks
python struct_cfg.py baseline flat gusset loads tnut fullhead conv conv16x conv9x conv_fh conv16y conv16s
python struct_report.py all

# gas: one OpenFOAM case at a time (box, cube or t3; coarse, medium, fine or xfine), solved in Docker
python gas_table.py                                    # the cases already in the repo
python gas_cases.py case box fine                      # writes /tmp/cfg-gas/box-fine
./gas_run_case.sh /tmp/cfg-gas/box-fine mesh solve
python gas_post.py case /tmp/cfg-gas/box-fine          # needs pyvista on PYTHONPATH
python gas_spatter.py --help                           # spatter through a solved case
python gas_post.py study && python gas_plots.py        # mesh study, results.json, plots

python build_table.py                 # configurations.csv, configurations_long.csv, metrics.csv
python readme_build.py                # this file
```

The finite-element and CFD scripts keep their scratch files under `/tmp` (`/tmp/cfg-struct`, `/tmp/cfg-thermal`,
`/tmp/cfg-gas`) and copy each finished case's numbers into this folder, so a run that is cut short keeps what it
finished.

## Plots

All are 1920 × 1080 px, with the message in the title.

| Plot | What it shows |
|---|---|
| [`gas-bed-shear-vs-pickup.png`](plots/gas-bed-shear-vs-pickup.png) | gas shear on the powder for each bed against the band where powder starts to lift |
| [`gas-mesh-check-sheet-speed.png`](plots/gas-mesh-check-sheet-speed.png) | gas speed over the bed on each mesh |
| [`gas-spatter-316l-d40.png`](plots/gas-spatter-316l-d40.png) | where 316L spatter lands on the Ø40 bed, by droplet size, with the gas off and on |
| [`gas-spatter-alsi10mg-d40.png`](plots/gas-spatter-alsi10mg-d40.png) | where AlSi10Mg spatter lands on the Ø40 bed, by droplet size, with the gas off and on |
| [`gas-spatter-alsi10mg-t3.png`](plots/gas-spatter-alsi10mg-t3.png) | where AlSi10Mg spatter lands on the three-bar bed, by droplet size, with the gas off and on |
| [`machines-cost-range.png`](plots/machines-cost-range.png) | what each machine costs with the planned laser, low to high |
| [`machines-shop-hours.png`](plots/machines-shop-hours.png) | shop hours for each machine's made parts |
| [`machines-weeks-to-first-coupons.png`](plots/machines-weeks-to-first-coupons.png) | weeks to first tracks, coupons and bars |
| [`powder-deposit-evenness.png`](plots/powder-deposit-evenness.png) | powder out of the hopper against time after a pulse: the three-bar bed's 1.5 mm slit stops at 2.0 layers' worth, the Ø40's 3.0 mm slot is at 22 and still pouring at 0.4 s (90 over a stroke) |
| [`powder-layer-quality-by-spreader.png`](plots/powder-layer-quality-by-spreader.png) | share of the plate covered after one pass at a 40 µm gap, with packing, by spreader |
| [`powder-load-and-dose-by-bed.png`](plots/powder-load-and-dose-by-bed.png) | smallest powder load and dose per stroke for each bed |
| [`power-120v-laser-current.png`](plots/power-120v-laser-current.png) | current of each 120 V laser against the 20 A and 30 A circuits' limits |
| [`power-circuits-by-laser.png`](plots/power-circuits-by-laser.png) | which circuits the room has to provide for seven representative lasers |
| [`power-typical-draw-by-laser.png`](plots/power-typical-draw-by-laser.png) | typical draw while building, by laser, with the chiller's share |
| [`process-build-rate-by-laser-power.png`](plots/process-build-rate-by-laser-power.png) | build rate against rated power for every laser: the plateau above 300 W |
| [`process-three-bar-build-time-by-laser.png`](plots/process-three-bar-build-time-by-laser.png) | hours for the three-bar build with a 200, 300, 400 and 500 W laser |
| [`process-where-200-and-300-W-stop.png`](plots/process-where-200-and-300-W-stop.png) | the widest hatch each power allows at full scan speed, by layer thickness |
| [`struct-convergence.png`](plots/struct-convergence.png) | mesh check of the first natural frequency and the spot shift, for six cases |
| [`struct-f1-joint-range.png`](plots/struct-f1-joint-range.png) | first natural frequency over the range of bolted-joint stiffness |
| [`struct-f1-machined-vs-flat.png`](plots/struct-f1-machined-vs-flat.png) | first natural frequency with the machined and the flat-cut head mount |
| [`struct-f1-vs-head-load.png`](plots/struct-f1-vs-head-load.png) | first natural frequency against the mass each laser adds at the head, with the scan head and lens alone and with all of the head's parts |
| [`struct-gusset-fix.png`](plots/struct-gusset-fix.png) | what PR 364's gusset fix changes on the head mount |
| [`struct-spot-shift-vs-fiber-pull.png`](plots/struct-spot-shift-vs-fiber-pull.png) | spot shift at the bed against the pull of the fiber |
| [`struct-tnut-joint-range.png`](plots/struct-tnut-joint-range.png) | first natural frequency and lens drop with the flat-stacked mount's slot-and-nut joints from loose to rigid |
| [`thermal-heater-power-by-bed.png`](plots/thermal-heater-power-by-bed.png) | heater power to hold 200 °C against the heaters' rating, for both beds and the Ø25 sleeve |
| [`thermal-plate-over-build.png`](plots/thermal-plate-over-build.png) | plate temperature layer by layer with no dwell, on both beds, at 30 and 60 % absorbed |
| [`thermal-plate-rise-vs-laser-heat.png`](plots/thermal-plate-rise-vs-laser-heat.png) | how hot the plate runs against the laser heat it absorbs, for each bed |
| [`thermal-t3-build-time-by-laser.png`](plots/thermal-t3-build-time-by-laser.png) | three-bar build time by laser, with and without the dwell that holds the plate within 10 K |
| [`thermal-window-focus-shift.png`](plots/thermal-window-focus-shift.png) | focus shift from window heating against laser power, for the box, the cube and the three-bar bed |
