# Round 5, review 1 of 2: the round 4 board and its order files

**State (15:40 UTC, Dec 25): cold pass in progress. No findings are written here yet.**

A fresh review of `../../round4/` (the board, the schematic source and `order/`), asked for in
[issue 551](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-8069320254).
The reviewer had not worked on this board. The cold list (`COLD-FINDINGS.md`) is written and pushed before
`ROUNDS.md`, `review/`, `round4/adversarial/` or `round4/checks/` are opened; the comparison with them comes after.

## What is here so far

| File | What it is |
|---|---|
| `checks/extract_board.py` | reads the round 4 board with KiCad 9.0.8's own loader and a fresh schematic netlist; every part, pad, pin name and net |
| `data/parts_table.md` | that extract as a table: for each part, each pad's position, size, hole, symbol pin name and net |
| `checks/gerber.py` | a small Gerber and Excellon reader written for this review (shapely geometry) |
| `checks/fetch_jlc_footprints.py` | JLCPCB's own library footprint for each LCSC number in the BOM, fetched fresh from EasyEDA's public API |
| `checks/rebuild_from_order_files.py` | rebuilds nets and placement from only the Gerber zip, the BOM and the placement file, and compares them with the schematic |

None of these use the repository's earlier check scripts or their saved results.
