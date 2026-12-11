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
