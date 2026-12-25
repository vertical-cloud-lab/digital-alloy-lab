# Round 5, review 1 of 2: the round 4 board and its order files

**State (16:17 UTC, Dec 25): the cold list, parts 1 and 2, is in [`COLD-FINDINGS.md`](COLD-FINDINGS.md). Nothing
in it stops the order.** The comparison with the earlier rounds follows; none of them is opened yet.

A fresh review of `../../round4/` (the board, the schematic source and `order/`), asked for in
[issue 551](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551#issuecomment-8069320254).
The reviewer had not worked on this board. The cold list is written and pushed before `ROUNDS.md`, `review/`,
`round4/adversarial/` or `round4/checks/` are opened; the comparison with them comes after.

## What is here so far

| File | What it is |
|---|---|
| [`COLD-FINDINGS.md`](COLD-FINDINGS.md) | the cold list: findings, and what was checked and found right |
| `checks/extract_board.py` | reads the round 4 board with KiCad 9.0.8's own loader and a fresh schematic netlist; every part, pad, pin name and net |
| `data/parts_table.md` | that extract as a table: for each part, each pad's position, size, hole, symbol pin name and net |
| `checks/gerber.py` | a small Gerber and Excellon reader written for this review (shapely geometry) |
| `checks/fetch_jlc_footprints.py` | JLCPCB's own library footprint for each LCSC number in the BOM, fetched fresh from EasyEDA's public API |
| `checks/rebuild_from_order_files.py` | rebuilds nets and placement from only the Gerber zip, the BOM and the placement file, and compares them with the schematic |
| `checks/jlc_bodies.py` | JLCPCB's library body for each part at its placement row: collisions between bodies, and bodies over pads |
| `checks/assembly_geom.py` | paste, mask webs, via covering, through-hole pads and hole spacing, measured on the Gerbers |
| `checks/hole_copper.py` | smallest hole-to-copper, copper-to-copper and copper-to-edge distances on the Gerbers, for JLCPCB's limits |
| `checks/barriers.py` | isolation distances between the islands, per layer and between neighboring layers, on the Gerbers |
| `checks/return_paths.py` | what lies under every fast net, thermal relief at each through-hole pad, close holes (board file) |
| `checks/decoupling.py` | the nearest decoupling capacitor to each supply pin (board file) |
| `checks/layout_checks.py` | zones, track widths, vias and silkscreen text sizes (board file) |
| `checks/heights_spacing.py` | part heights from the 3D models, courtyard gaps, parts at the board edge (board file) |
| `checks/draw_board.py` | draws both sides from the order Gerbers, for the look at reading size |
| `checks/extra_checks.py` | mask opening over every pad; mounting-hole surroundings; the placement file, BOM and drill files against the ones JLCPCB accepted for the Dec 23 order |
| `footprints/A/` | the first helper's record: 18 part numbers against their makers' drawings (`REPORT.md`, `parts.json`, its scripts) |
| `footprints/B/` | the second helper's record: 60 part numbers (every diode, LED, transistor, regulator, analog, RS-422 and logic part, and the capacitor and resistor lines) against data sheets and the BOM (`REPORT.md`, written by `make_report.py` from its `parts.json`; its scripts) |

None of these use the repository's earlier check scripts or their saved results. No maker's data sheet is committed:
each is named by its URL and page. JLCPCB's library footprints are read from EasyEDA's public API and are not
committed either (source: JLCEDA/EasyEDA Official Library, https://easyeda.com, https://lceda.cn/).
