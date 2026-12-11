# Simulations of every fast-track configuration

For PR 294's decision video, 2026-12-11. One table compares the fast track's machines, its two ways of making the
parts, and 26 laser candidates, with a column for each metric. Everything here is a model result, a hand calculation
or a number already in the repo. **Nothing has been built or measured.**

Only open-source tools were used, on a four-core runner: CalculiX 2.22 and gmsh (structure), OpenFOAM v2406 (gas),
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

_Draft: the thermal, structure and gas-flow findings are added when their cases finish._

1. **Laser power above 300 W buys nothing at the design's spot.** The scan head's 1.25 m/s limit and the keyhole
   margin stop the power at 258 W in AlSi10Mg and 291 W in 316L, so every 300, 400 and 500 W laser with a 76 µm spot
   gives the same 13.7 and 9.7 cm³/h. A 200 W laser adds about an hour to a three-bar build in AlSi10Mg (4.9 h
   against 4.0 h) and over two in 316L (7.6 h against 5.4 h).
2. **A 120 V air-cooled laser removes a circuit and the chiller.** The planned laser needs a two-pole 208/240 V
   circuit, a chiller on its own 120 V circuit and the machine's outlet. A 300 W, 120 V air-cooled unit needs two
   ordinary circuits, and gives the same build rate.
3. **The Ø40 bed's hopper cannot run a build as drawn; the three-bar bed's can.** In PR 355's DEM the Ø40 hopper's
   3.0 mm slot keeps flowing after the vibrator stops and drops 90 layers' worth a stroke, so it empties in 7 strokes.
   The three-bar hopper's 1.5 mm slit drops 2.0 layers' worth.

## The table at a glance

33 rows and 181 columns in `configurations.csv`; 8,893 records in `configurations_long.csv`. The tables below carry the columns a decision is most likely to use. The CSV has the rest, and
`metrics.csv` says what each column means and where it came from.

### Machines

**Cost, schedule and build** (from the fast track's own cost and schedule files; nothing simulated here)

| Machine | What it builds | Cost with the planned laser | Weeks to first tracks | Weeks to first coupons | Weeks to first bars | Shop hours, expected | O₂ expected, ppm | Argon, L/min | Argon a build, m³ | Build time, h |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `FT-0` | single tracks and one-layer pads on a Ø40 mm plate, spread by hand | $29,000 to $46,500 | 2.6 to 7.1 | – | – | 138 | 100-1000 | 27 | – | – |
| `FT-1-d40` | Ø30 mm × 15 mm (density cubes) | $37,500 to $57,000 | 3.4 to 9.3 | 4.4 to 11.3 | – | 172 | 100-1000 | 27 | 2.83-3.88 | 0.8-1.6 |
| `FT-1T3` | 112 × 51 mm plate: three tensile-bar blanks, 11 mm tall | $42,500 to $67,500 | 3.2 to 8.9 | 4.4 to 11.3 | 4.8 to 12.3 | 262 | 100-1000 | 86 | 14.9-15.3 | 4.1-6.2 |
| `FT-1V` | Ø30 mm × 15 mm, in a vacuum cube | $49,000 to $71,500 | 4.4 to 12.2 | 5.4 to 14.2 | – | 235 | under 100 | 27 | 2.83-3.88 | 0.8-1.6 |
| `PR266` | Ø25 to Ø75 mm × 40 mm, Ø50 × 110 mm, and three bars | $123,500 to $196,000 | – | 8.0 to 14.0 | – | 359 | under 100, ideally about 10 | 240 | recirculated; about 42 m3 only if run once-through | about 2.9 (three bars) |

**Thermal, gas, structure, powder and power**

| Machine | Heater power to hold 200 °C, W | Warm-up, min | Plate drift over the reference build, no dwell, K (30 % / 60 % absorbed) | Gas sheet over the bed, m/s | Peak shear at the powder, Pa | Fume caught at the outlet, % | First mode, bolted joints, Hz | Spot shift under gravity, µm | Dose a stroke, layers (pulsed) | Machine's own 120 V branch, A peak | Circuits with the planned laser | Typical draw, W |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `FT-0` | – | – | – | 2.49 | 0.070 | 94 | 48.7 | 9.1 | – | 12.3 | 3 | 2,070 |
| `FT-1-d40` | 57 | 10 | 40.4 / 107.0 | 2.49 | 0.070 | 94 | 48.7 | 9.1 | 90.3 | 13.0 | 3 | 2,090 |
| `FT-1T3` | 108 | 15 | 18.6 / 60.6 | 2.85 | 0.106 | 93 | 48.7 | 9.1 | 2.0 | 14.0 | 3 | 2,150 |
| `FT-1V` | 58 | 10 | 40.4 / 107.0 | 2.49 | 0.070 | 96 | 48.7 | 9.1 | 90.3 | 13.0 | 4 | 2,090 |
| `PR266` | – | – | – | – | – | – | – | – | – | – | 1 | 1,519 |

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

| Laser | W | Spot, µm | AlSi10Mg: power used, W | Hatch, µm | Build rate, cm³/h | 316L: build rate, cm³/h | Three bars, h (AlSi10Mg / 316L) | Ø40 plate rise over a build, no dwell, K | Heat into the box, W | Focus shift, mm (Ø40 / three-bar) | Added head mass, kg | Spot shift from fiber pull, µm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `L1` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 |
| `L1b` | 200 | 76 | 200 | 79 | 10.7 | 6.5 | 4.9 / 7.6 | 34.3 | 71 | 0.09 / 0.05 | 0.64 | 1.4 |
| `L1c` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1d` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 |
| `L1j` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 |
| `L1e` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1g` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1f` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1h` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1i` | 400 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1p1` | 500 | 62 | 190 | 75 | 10.1 | 6.6 | 5.2 / 7.5 | 33.2 | 70 | 0.09 / 0.05 | 2.00 | 7.1 |
| `L1p8` | 500 | 70 | 227 | 90 | 12.2 | 8.5 | 4.4 / 6.0 | 37.3 | 76 | 0.11 / 0.05 | 2.00 | 7.1 |
| `L1p7` | 500 | 70 | 227 | 90 | 12.2 | 8.5 | 4.4 / 6.0 | 37.3 | 76 | 0.11 / 0.05 | 2.00 | 7.1 |
| `L1p2` | 500 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.6 | 81 | 0.12 / 0.06 | 2.00 | 7.1 |
| `L1p3` | 500 | 103 | 408 | 145 | 19.5 | 14.3 | 3.0 / 3.9 | 55.1 | 104 | 0.19 / 0.09 | 2.00 | 7.1 |
| `L1p4` | 500 | 89 | 327 | 123 | 16.6 | 12.0 | 3.4 / 4.5 | 47.5 | 92 | 0.15 / 0.07 | 2.00 | 7.1 |
| `L1p5` | 500 | 89 | 326 | 122 | 16.5 | 11.9 | 3.5 / 4.5 | 47.4 | 92 | 0.15 / 0.07 | 2.00 | 7.1 |
| `L1p6` | 500 | 105 | 417 | 147 | 19.8 | 14.5 | 3.0 / 3.8 | 55.9 | 105 | 0.19 / 0.10 | 2.00 | 7.1 |
| `L1v1` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 |
| `L1v2` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.5 | 81 | 0.12 / 0.06 | 0.64 | 1.4 |
| `L1v3` | 200 | 76 | 200 | 79 | 10.7 | 6.5 | 4.9 / 7.6 | 34.3 | 71 | 0.09 / 0.05 | 0.64 | 1.4 |
| `L1v4` | 300 | 77 | 262 | 102 | 13.8 | 9.8 | 4.0 / 5.3 | 41.0 | 82 | 0.12 / 0.06 | 1.00 | 3.6 |
| `L1v6` | 400 | 73 | 241 | 95 | 12.8 | 9.0 | 4.2 / 5.7 | 38.8 | 78 | 0.11 / 0.06 | 1.00 | 3.6 |
| `L1v8` | 300 | 76 | 258 | 101 | 13.7 | 9.7 | 4.0 / 5.4 | 40.6 | 81 | 0.12 / 0.06 | 2.00 | 7.1 |
| `L1v9` | 350 | 91 | 337 | 126 | 17.0 | 11.5 | 3.4 / 4.6 | 48.5 | 94 | 0.16 / 0.08 | 2.00 | 7.1 |
| `L1v5` | 500 | 77 | 262 | 102 | 13.8 | 9.8 | 4.0 / 5.3 | 41.0 | 82 | 0.12 / 0.06 | 1.00 | 3.6 |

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

## thermal

_This section is being written: the cases are running. See the area folder for what has finished._

## gas

_This section is being written: the cases are running. See the area folder for what has finished._

## struct

_This section is being written: the cases are running. See the area folder for what has finished._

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
quantity on two meshes of the same case; the change is the finer mesh's value against the coarser one's.

| Area | Case | Quantity | Mesh size, mm | Nodes or cells | Value | Change | Note |
|---|---|---|---:|---:|---:|---:|---|
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | f1_Hz | 16 → 12 | 69,759 → 97,742 | 48.63 → 48.74 | +0.2 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 1 |
|  | g3 as drawn, bolted joints (middle) | f2_Hz | 16 → 12 | 69,759 → 97,742 | 68.86 → 69.01 | +0.2 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 2 |
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | f3_Hz | 16 → 12 | 69,759 → 97,742 | 128.1 → 128.7 | +0.5 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 3 |
|  | g3 as drawn, bolted joints (middle) | lens_sag_um | 16 → 12 | 69,759 → 97,742 | 10.67 → 10.53 | -1.3 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens drop under gravity |
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | spot_gravity_um | 16 → 12 | 69,759 → 97,742 | 9.392 → 9.06 | -3.5 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; spot shift at the bed under gravity |
|  | g3 as drawn, bolted joints (middle) | lens_tilt_urad | 16 → 12 | 69,759 → 97,742 | 24.31 → 23.57 | -3.0 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens tilt under gravity |
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | f1_Hz | 12 → 9 | 97,742 → 162,269 | 48.74 → 49.68 | +1.9 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 1 |
|  | g3 as drawn, bolted joints (middle) | f2_Hz | 12 → 9 | 97,742 → 162,269 | 69.01 → 69.66 | +0.9 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 2 |
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | f3_Hz | 12 → 9 | 97,742 → 162,269 | 128.7 → 128.9 | +0.2 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 3 |
|  | g3 as drawn, bolted joints (middle) | lens_sag_um | 12 → 9 | 97,742 → 162,269 | 10.53 → 10.18 | -3.3 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens drop under gravity |
| Structure (CalculiX) | g3 as drawn, bolted joints (middle) | spot_gravity_um | 12 → 9 | 97,742 → 162,269 | 9.06 → 9.769 | +7.8 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; spot shift at the bed under gravity |
|  | g3 as drawn, bolted joints (middle) | lens_tilt_urad | 12 → 9 | 97,742 → 162,269 | 23.57 → 24.76 | +5.0 % | CalculiX 2.21, C3D10; frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens tilt under gravity |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 16 → 12 | 69,759 → 97,742 | 48.63 → 48.74 | +0.2 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 1 |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | f2_Hz | 16 → 12 | 69,759 → 97,742 | 68.86 → 69.01 | +0.2 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 2 |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | f3_Hz | 16 → 12 | 69,759 → 97,742 | 128.1 → 128.7 | +0.5 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 3 |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 16 → 12 | 69,759 → 97,742 | 10.67 → 10.53 | -1.3 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens drop under gravity |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 16 → 12 | 69,759 → 97,742 | 9.392 → 9.06 | -3.5 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; spot shift at the bed under gravity |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_tilt_urad | 16 → 12 | 69,759 → 97,742 | 24.31 → 23.57 | -3.0 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens tilt under gravity |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | f1_Hz | 12 → 9 | 97,742 → 162,269 | 48.74 → 48.74 | -0.0 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 1 |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | f2_Hz | 12 → 9 | 97,742 → 162,269 | 69.01 → 69.23 | +0.3 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 2 |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | f3_Hz | 12 → 9 | 97,742 → 162,269 | 128.7 → 128.4 | -0.2 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; mode 3 |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_sag_um | 12 → 9 | 97,742 → 162,269 | 10.53 → 10.55 | +0.2 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens drop under gravity |
| Structure (CalculiX) | g3 as drawn, bolted (middle), touches under 10 nodes left out | spot_gravity_um | 12 → 9 | 97,742 → 162,269 | 9.06 → 9.306 | +2.7 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; spot shift at the bed under gravity |
|  | g3 as drawn, bolted (middle), touches under 10 nodes left out | lens_tilt_urad | 12 → 9 | 97,742 → 162,269 | 23.57 → 24.06 | +2.1 % | CalculiX 2.21, C3D10; touch joints with fewer than 10 nodes a side left out (the 9 mm mesh finds a 3-node touch of knee brace 5 on the far-side plate); frame g3 as drawn, machined MK-09 with PR 364's gusset fix; every reported case uses h 12 mm; lens tilt under gravity |
| Thermal (finite elements) | steady_d40 | heater_power_total_W | 2.6 → 2 | 36,748 → 56,120 | 56.8 → 56.73 | -0.1 % | conv_steady_d40_1.3 against steady_d40; h is the substrate's element size |
|  | steady_d40 | heater_power_plate_W | 2.6 → 2 | 36,748 → 56,120 | 10.79 → 10.78 | -0.1 % | conv_steady_d40_1.3 against steady_d40; h is the substrate's element size |
| Thermal (finite elements) | steady_d40 | heater_power_block_W | 2.6 → 2 | 36,748 → 56,120 | 46.01 → 45.96 | -0.1 % | conv_steady_d40_1.3 against steady_d40; h is the substrate's element size |
|  | steady_d40 | plate_tc_reading_C | 2.6 → 2 | 36,748 → 56,120 | 201.7 → 201.7 | +0.0 % | conv_steady_d40_1.3 against steady_d40; h is the substrate's element size |
| Thermal (finite elements) | steady_d40 | block_mean_C | 2.6 → 2 | 36,748 → 56,120 | 197.8 → 197.7 | -0.0 % | conv_steady_d40_1.3 against steady_d40; h is the substrate's element size |
|  | steady_t3 | heater_power_total_W | 3.25 → 2.5 | 51,842 → 78,897 | 107.8 → 107.8 | -0.1 % | conv_steady_t3_1.3 against steady_t3; h is the substrate's element size |
| Thermal (finite elements) | steady_t3 | heater_power_plate_W | 3.25 → 2.5 | 51,842 → 78,897 | 30.48 → 30.57 | +0.3 % | conv_steady_t3_1.3 against steady_t3; h is the substrate's element size |
|  | steady_t3 | heater_power_block_W | 3.25 → 2.5 | 51,842 → 78,897 | 77.36 → 77.22 | -0.2 % | conv_steady_t3_1.3 against steady_t3; h is the substrate's element size |
| Thermal (finite elements) | steady_t3 | plate_tc_reading_C | 3.25 → 2.5 | 51,842 → 78,897 | 201.6 → 201.6 | +0.0 % | conv_steady_t3_1.3 against steady_t3; h is the substrate's element size |
|  | steady_t3 | block_mean_C | 3.25 → 2.5 | 51,842 → 78,897 | 199.1 → 199 | -0.1 % | conv_steady_t3_1.3 against steady_t3; h is the substrate's element size |
| Gas (OpenFOAM) | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | sheet_speed_3mm_mean (m/s) | 11.7 → 7.28 | 74,331 → 256,478 | 2.372 → 2.491 | +4.8 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | sheet_speed_3mm_min (m/s) | 11.7 → 7.28 | 74,331 → 256,478 | 2.195 → 2.277 | +3.6 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | sheet_speed_1mm_mean (m/s) | 11.7 → 7.28 | 74,331 → 256,478 | 1.663 → 1.685 | +1.3 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | bed_shear_max (Pa) | 11.7 → 7.28 | 74,331 → 256,478 | 0.07545 → 0.07046 | -7.1 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | bed_shear_mean (Pa) | 11.7 → 7.28 | 74,331 → 256,478 | 0.05231 → 0.05501 | +4.9 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | fume_caught (%) | 11.7 → 7.28 | 74,331 → 256,478 | 87.91 → 94.36 | +6.8 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1-d40: Ø40 bed in the Saginaw box, 27 L/min, current CAD (coarse to medium) | box_pressure (Pa) | 11.7 → 7.28 | 74,331 → 256,478 | 115.5 → 88.74 | -30.2 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1-d40: spatter through the coarse and the medium flow | spatter_into_collector, AlSi10Mg, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 32.18 → 34.93 | +7.9 % | same 18000 launches on both fields (seed 20261211); change in points +2.76 |
| Gas (OpenFOAM) | FT-1-d40: spatter through the coarse and the medium flow | spatter_carried_off, AlSi10Mg, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 75.8 → 72.17 | -5.0 % | same 18000 launches on both fields (seed 20261211); change in points -3.63 |
|  | FT-1-d40: spatter through the coarse and the medium flow | spatter_back_on_build_area, AlSi10Mg, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 1.811 → 3.289 | +44.9 % | same 18000 launches on both fields (seed 20261211); change in points +1.48 |
| Gas (OpenFOAM) | FT-1-d40: spatter through the coarse and the medium flow | spatter_into_collector, 316L, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 22.34 → 25.11 | +11.0 % | same 18000 launches on both fields (seed 20261211); change in points +2.77 |
|  | FT-1-d40: spatter through the coarse and the medium flow | spatter_carried_off, 316L, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 59.82 → 57.39 | -4.2 % | same 18000 launches on both fields (seed 20261211); change in points -2.43 |
| Gas (OpenFOAM) | FT-1-d40: spatter through the coarse and the medium flow | spatter_back_on_build_area, 316L, mean of 10-150 um (%) | 11.7 → 7.28 | 74,331 → 256,478 | 2.222 → 3.233 | +31.3 % | same 18000 launches on both fields (seed 20261211); change in points +1.01 |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | sheet_speed_3mm_mean (m/s) | 11.6 → 7.31 | 69,056 → 237,119 | 2.329 → 2.486 | +6.3 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | sheet_speed_3mm_min (m/s) | 11.6 → 7.31 | 69,056 → 237,119 | 2.169 → 2.265 | +4.3 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | sheet_speed_1mm_mean (m/s) | 11.6 → 7.31 | 69,056 → 237,119 | 1.644 → 1.671 | +1.6 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | bed_shear_max (Pa) | 11.6 → 7.31 | 69,056 → 237,119 | 0.06585 → 0.07011 | +6.1 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | bed_shear_mean (Pa) | 11.6 → 7.31 | 69,056 → 237,119 | 0.04954 → 0.05501 | +9.9 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | fume_caught (%) | 11.6 → 7.31 | 69,056 → 237,119 | 96.04 → 96.15 | +0.1 % | re-run today; nodes = cells; h = geometric mean of the background cell |
|  | FT-1V: Ø40 bed in the 12 in. cube, 27 L/min, current CAD (coarse to medium) | box_pressure (Pa) | 11.6 → 7.31 | 69,056 → 237,119 | 87.61 → 84.79 | -3.3 % | re-run today; nodes = cells; h = geometric mean of the background cell |
| Gas (OpenFOAM) | FT-1V: spatter through the coarse and the medium flow | spatter_into_collector, AlSi10Mg, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 34.94 → 35.13 | +0.5 % | same 18000 launches on both fields (seed 20261211); change in points +0.19 |
|  | FT-1V: spatter through the coarse and the medium flow | spatter_carried_off, AlSi10Mg, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 74.49 → 72.82 | -2.3 % | same 18000 launches on both fields (seed 20261211); change in points -1.67 |
| Gas (OpenFOAM) | FT-1V: spatter through the coarse and the medium flow | spatter_back_on_build_area, AlSi10Mg, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 2.744 → 2.756 | +0.4 % | same 18000 launches on both fields (seed 20261211); change in points +0.01 |
|  | FT-1V: spatter through the coarse and the medium flow | spatter_into_collector, 316L, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 25.39 → 24.56 | -3.4 % | same 18000 launches on both fields (seed 20261211); change in points -0.83 |
| Gas (OpenFOAM) | FT-1V: spatter through the coarse and the medium flow | spatter_carried_off, 316L, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 59.28 → 58.06 | -2.1 % | same 18000 launches on both fields (seed 20261211); change in points -1.22 |
|  | FT-1V: spatter through the coarse and the medium flow | spatter_back_on_build_area, 316L, mean of 10-150 um (%) | 11.6 → 7.31 | 69,056 → 237,119 | 2.778 → 2.856 | +2.7 % | same 18000 launches on both fields (seed 20261211); change in points +0.08 |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | sheet_speed_3mm_mean (m/s) | 11.6 → 7.27 | 218,598 → 769,507 | 2.864 → 2.861 | -0.1 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | sheet_speed_3mm_min (m/s) | 11.6 → 7.27 | 218,598 → 769,507 | 2.217 → 2.273 | +2.5 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | sheet_speed_1mm_mean (m/s) | 11.6 → 7.27 | 218,598 → 769,507 | 2.057 → 1.972 | -4.3 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | bed_shear_max (Pa) | 11.6 → 7.27 | 218,598 → 769,507 | 0.1042 → 0.1035 | -0.8 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | bed_shear_mean (Pa) | 11.6 → 7.27 | 218,598 → 769,507 | 0.06382 → 0.0605 | -5.5 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | fume_caught (%) | 11.6 → 7.27 | 218,598 → 769,507 | 83.95 → 89.73 | +6.5 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (coarse to medium) | box_pressure (Pa) | 11.6 → 7.27 | 218,598 → 769,507 | 276.9 → 240.7 | -15.1 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | sheet_speed_3mm_mean (m/s) | 7.27 → 5.81 | 769,507 → 1,484,313 | 2.861 → 2.849 | -0.4 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | sheet_speed_3mm_min (m/s) | 7.27 → 5.81 | 769,507 → 1,484,313 | 2.273 → 2.11 | -7.8 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | sheet_speed_1mm_mean (m/s) | 7.27 → 5.81 | 769,507 → 1,484,313 | 1.972 → 2.007 | +1.8 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | bed_shear_max (Pa) | 7.27 → 5.81 | 769,507 → 1,484,313 | 0.1035 → 0.1059 | +2.3 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | bed_shear_mean (Pa) | 7.27 → 5.81 | 769,507 → 1,484,313 | 0.0605 → 0.06391 | +5.3 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
| Gas (OpenFOAM) | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | fume_caught (%) | 7.27 → 5.81 | 769,507 → 1,484,313 | 89.73 → 93.12 | +3.6 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |
|  | FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min (medium to fine) | box_pressure (Pa) | 7.27 → 5.81 | 769,507 → 1,484,313 | 240.7 → 244.7 | +1.6 % | copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations |

**Meshes.**

- **Structure:** second-order tetrahedra (C3D10) from gmsh with one largest element size across the frame: 12 mm for
  the reported values, finer for the checks above. CalculiX's direct solver, and ARPACK for the modes. The joints are
  springs, so the mesh does not set their stiffness.
- **Thermal:** the repo's own finite-element code (`analysis/fea/ft_thermal.py`) on linear tetrahedra from gmsh. Each
  body is meshed on its own and the bodies are joined by surface couplings. The mesh scale is 1.3 for the transient
  cases and 1.0 for the steady ones, with 0.7 to 0.85 for the checks. Node counts and time steps are in
  [`thermal/README.md`](thermal/README.md).
- **Gas:** OpenFOAM v2406, steady `simpleFoam` with the k-ω SST model. One factor scales the cell size at every
  refinement level: coarse 1.6, mid 1.26, medium 1.0 (the mesh of the repo's earlier cases) and fine 0.8. Cell counts
  are in [`gas/README.md`](gas/README.md).

**Seeds.**

| Where | Seed |
|---|---|
| Spatter tracking in the gas flow (`gas_spatter.py`): launch points on the build area | 20261211 |
| Powder DEM (PR 355's runs, copied): hopper diameters 21, packing 4, refill 1000 plus the chunk number, refill diameters 91; spread diameters 17, packing 8, floor bumps 1 | unchanged |
| Process window, power, thermal finite elements, structure | none: these are deterministic |

Mesh generation (gmsh, snappyHexMesh) is deterministic for a given input and thread count; the structure and thermal
runs used one thread each.

## Not done

_Draft._

## Running it again

Python 3.12 with numpy, scipy, matplotlib, gmsh, cadquery and meshio; CalculiX (`ccx`) on the path; Docker with the
image `opencfd/openfoam-run:2406`. From `desktop-lpbf/fast-track/analysis/configurations/`:

```bash
python lasers.py                      # lasers.csv
python machines_ref.py                # machines/
python process_window.py && python process_plots.py
python powder_table.py && python powder_plots.py
python power_table.py && python power_plots.py
python thermal_fe.py run stage1       # finite-element cases, about an hour on one core; then stage2, conv, xcheck
python thermal_window.py && python thermal_table.py && python thermal_plots.py
python struct_cfg.py baseline flat gusset loads tnut conv   # CalculiX cases, minutes each at 12 mm
python struct_report.py
python gas_cases.py --help            # builds an OpenFOAM case; gas_run_case.sh runs it in Docker
python gas_table.py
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
| [`gas-bed-shear-vs-pickup.png`](plots/gas-bed-shear-vs-pickup.png) |  |
| [`gas-mesh-check-sheet-speed.png`](plots/gas-mesh-check-sheet-speed.png) |  |
| [`gas-spatter-316l-d40.png`](plots/gas-spatter-316l-d40.png) |  |
| [`gas-spatter-alsi10mg-d40.png`](plots/gas-spatter-alsi10mg-d40.png) |  |
| [`machines-cost-range.png`](plots/machines-cost-range.png) | what each machine costs with the planned laser, low to high |
| [`machines-shop-hours.png`](plots/machines-shop-hours.png) | shop hours for each machine's made parts |
| [`machines-weeks-to-first-coupons.png`](plots/machines-weeks-to-first-coupons.png) | weeks to first tracks, coupons and bars |
| [`powder-deposit-evenness.png`](plots/powder-deposit-evenness.png) | how even the hopper's deposit is along the stroke |
| [`powder-layer-quality-by-spreader.png`](plots/powder-layer-quality-by-spreader.png) | layer packing and coverage by spreader |
| [`powder-load-and-dose-by-bed.png`](plots/powder-load-and-dose-by-bed.png) | smallest powder load and dose per stroke for each bed |
| [`power-120v-laser-current.png`](plots/power-120v-laser-current.png) | current of each 120 V laser against the 20 A and 30 A circuits' limits |
| [`power-circuits-by-laser.png`](plots/power-circuits-by-laser.png) | which circuits the room has to provide for seven representative lasers |
| [`power-typical-draw-by-laser.png`](plots/power-typical-draw-by-laser.png) | typical draw while building, by laser, with the chiller's share |
| [`process-build-rate-by-laser-power.png`](plots/process-build-rate-by-laser-power.png) | build rate against rated power for every laser: the plateau above 300 W |
| [`process-three-bar-build-time-by-laser.png`](plots/process-three-bar-build-time-by-laser.png) | hours for the three-bar build with a 200, 300, 400 and 500 W laser |
| [`process-where-200-and-300-W-stop.png`](plots/process-where-200-and-300-W-stop.png) | the widest hatch each power allows at full scan speed, by layer thickness |
| [`struct-convergence.png`](plots/struct-convergence.png) |  |
| [`struct-f1-joint-range.png`](plots/struct-f1-joint-range.png) |  |
| [`struct-f1-machined-vs-flat.png`](plots/struct-f1-machined-vs-flat.png) |  |
| [`struct-f1-vs-head-load.png`](plots/struct-f1-vs-head-load.png) |  |
| [`struct-gusset-fix.png`](plots/struct-gusset-fix.png) |  |
| [`struct-spot-shift-vs-fiber-pull.png`](plots/struct-spot-shift-vs-fiber-pull.png) |  |
| [`thermal-heater-power-by-bed.png`](plots/thermal-heater-power-by-bed.png) |  |
| [`thermal-plate-rise-vs-laser-heat.png`](plots/thermal-plate-rise-vs-laser-heat.png) |  |
| [`thermal-t3-build-time-by-laser.png`](plots/thermal-t3-build-time-by-laser.png) |  |
| [`thermal-window-focus-shift.png`](plots/thermal-window-focus-shift.png) |  |
