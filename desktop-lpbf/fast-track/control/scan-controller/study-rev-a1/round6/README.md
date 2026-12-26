# Round 6 of the scan controller board

Round 4's board with one chip changed: the laser gate's isolator U20 is an isolated gate driver (TI UCC5304DWVR)
instead of a 6N137S optocoupler, so that the gate's off state is on a data sheet at every supply voltage (open
finding No. 13, "B1"). Nothing is ordered. What changed and why, what each check found beside round 4, the bench
test, what the adversarial passes found and what is still open are in [`../ROUNDS.md`](../ROUNDS.md), "Round 6";
this file says what is in the folder and how to rebuild it.

Round 6 starts from round 4's final board (`../round4/scan-controller.kicad_pcb`, sha256 `bd74dd59…`) and changes
the schematic source and the board together. `../round4/` is not touched: it is the fallback order. Rev A's
`kicad/` and `production/`, and `round1/` to `round5/`, are not touched either.

## What is in the folder

| Path | What |
|---|---|
| `design.py` | The circuit: every part, its pins' nets, value and LCSC number. `ROUND6_CHANGES` at its end lists what differs from round 4 (nine entries: U20, R12, R39, R31, R33, C81, C82, Q2, U27) |
| `gen_sch.py`, `*.kicad_sch`, `check_netlist.py` | The KiCad schematic written from `design.py`, and the check that the board's nets equal `design.py`'s |
| `layout/build_round6.py` | Builds `scan-controller.kicad_pcb` from round 4's board: U20's new footprint, Q2 and its tracks removed, C81, C82 and R39 placed, R12 moved 0.25 mm, the new nets routed, the pours refilled, and the five new or moved reference texts placed with `layout/silk.py`'s tests. Round 4's silkscreen is otherwise kept item for item. `layout/build_log.json` is its record |
| `layout/placement_rules.py`, `placement-rules.json` | The placement review's 198 rules with the six that name a removed net written again for round 6's nets (same kind, level and limits) and three added for C47, C81 and R39: 201 rules. The placement gate reads this file |
| `layout/silk_picture.py` | Draws `out/silkscreen_top.png`: the top side as JLCPCB would print it |
| `scan-controller.kicad_pcb`, `.kicad_pro`, `.kicad_dru`, `lib/` | The board and its project. `lib/` has the new symbol for U20 |
| `make_order.sh`, `export.py`, `order_form.py`, `assembly_checks.py`, `jlc_footprint_check.py`, `check_cpl_*.py`, `order-overrides.json`, `jlc_bodies.json` | The order files and their gate, as in round 4: footprint fit against JLCPCB's library, body collisions, the Gerbers, BOM and placement file, checksums, live stock, the order-form notes |
| `order/` | What would be uploaded, with `SHA256SUMS`, `stock.csv` and `ORDER-FORM.md` |
| `part-checks/` | `REPORT.md`: why U20 is the UCC5304DWVR, with the data sheet's own words for every supply state, the four other parts compared in full and the rest in brief, the two dividers, stock and cost. `stock_read.py` reads live stock for every BOM line |
| `checks/` | Round 4's board-check harness run on round 6, `TABLE.md` (rev A, round 4 and round 6 side by side), and the three points where round 6's harness differs (`checks/README.md`) |
| `circuit-checks/` | The gate's supply study with worst-case assumptions, gate timing, and the solder-fault list on round 6's circuit beside round 4's |
| `adversarial/` | Each adversarial pass's report, what was done about every finding, and its scripts |
| `out/` | ERC report, netlist, schematic PDF, the footprint-fit and assembly-check records, and `silkscreen_top.png` |

## Rebuild

KiCad 9 (`kicad-cli`, and `pcbnew` under `/usr/bin/python3`), ngspice, gerbv and shapely. From this folder:

```bash
python3 gen_sch.py                           # schematic, ERC, netlist from design.py
/usr/bin/python3 layout/build_round6.py      # the board from round 4's board (about 5 s)
python3 check_netlist.py                     # board against design.py
/usr/bin/python3 layout/placement_rules.py   # placement-rules.json
bash make_order.sh                           # order files through the gate; --stock adds the live stock read (5 min)
cd .. && bash round6/checks/run_checks.sh round6 round6/scan-controller.kicad_pcb round6 round6/checks/round6
/usr/bin/python3 round6/checks/tools/si_gate_l.py   # the crosstalk model again with GATE_L's own drive
/usr/bin/python3 round6/checks/make_table.py
```

`python3 export.py` with no step, or with `spec`, writes rev A's `design/board_spec.json` outside this folder: use
`make_order.sh`, which never calls it that way. The harness keys its results to `design.py`, the board, the
schematic, the rule file and `export.py`: after a change to any of them, run all of it again, not one step.

`build_round6.py` stops if round 4's board is not the one it was laid out on, and before saving if the board's
parts, footprints or any pad's net differ from `design.py`. KiCad writes new item identifiers and time stamps, so
two builds give files with different hashes; so do the Gerbers' date lines.

## Limits

- Everything here is simulated, modeled, calculated, read from a data sheet or measured on the board files.
  Nothing was measured on a board. In particular, what U20 does below its lockouts is TI's data sheet, not a
  measurement, and the bench test in `../ROUNDS.md` still runs on every board before a laser is connected.
- U21 (the ARM optocoupler) is still a 6N137S with the same unspecified supply ranges. Round 6 makes them unable
  to turn the gate on; they can still lift the clamp on the 0-10 V output, as in round 4 (`../ROUNDS.md`).
- JLCDFM has not seen round 6's files: it needs a sign-in, which this round was not allowed. Round 4's run does
  not cover U20's new footprint. Stock is a snapshot; JLCPCB reserves parts only when an order is paid.
- The thermal model's power list is round 4's, with U20 entered as an optocoupler at 65 to 108 mW. The UCC5304
  takes 29 mW at most at rest (its data sheet's largest supply currents; calculated), so the thermal rows are an
  upper bound.
- The firmware (PR 556) and the bring-up kit (PR 649) are written for rev A's circuit. What each would need for a
  round 6 board is in `../ROUNDS.md`.
