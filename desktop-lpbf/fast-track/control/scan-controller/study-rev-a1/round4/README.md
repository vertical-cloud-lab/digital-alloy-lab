# Round 4 of the scan controller board

One version of the FT-1 scan controller with every fix agreed on issue 551, its order files, and every check
run on it beside rev A and round 2. Nothing is ordered. What changed, what each check found, what the
adversarial passes found and what is still open are in [`../ROUNDS.md`](../ROUNDS.md); this file says what is in
the folder and how to rebuild it.

Round 4 starts from the placement review's board
(`../review/placement/out/fix_no1/round2b_no1/round2b_no1.kicad_pcb`) and changes the schematic source and the
board together. Rev A's `kicad/` and `production/`, and `round2/` and `round3/`, are not touched.

## What is in the folder

| Path | What |
|---|---|
| `design.py` | The circuit: every part, its pins' nets, value and LCSC number. `ROUND4_CHANGES` at its end lists what differs from rev A. `RESET_INPUT` is the switch for item 6 (off; see below) |
| `gen_sch.py`, `*.kicad_sch`, `check_netlist.py` | The KiCad schematic written from `design.py`, and the check that its netlist equals `design.py` |
| `layout/build_round4.py` | Builds `scan-controller.kicad_pcb` from the start board: new values and part numbers, C79 and its two connections, XY_SYNC's new path and the pour cut-outs at the mounting pads, no paste on the pads of the parts not fitted (adversarial pass 2), then the silkscreen (`layout/silk.py`). `layout/build_log.json` is its record |
| `layout/silk_picture.py` | Draws `out/silkscreen_top.png`: the top side as JLCPCB would print it (silkscreen clipped at the mask openings, gold pads, outline), for a person's look before the order |
| `layout/reset_input.py`, `layout/placement_rules.py` | Only used with `RESET_INPUT = True`: the item 6 parts and tracks, and the placement rule file for that board |
| `scan-controller.kicad_pcb`, `.kicad_pro`, `.kicad_dru`, `lib/` | The board and its project |
| `make_order.sh`, `export.py`, `order_form.py`, `assembly_checks.py`, `jlc_footprint_check.py`, `check_cpl_*.py`, `order-overrides.json`, `jlc_bodies.json` | The order files and their gate: footprint fit against JLCPCB's library, body collisions, the Gerbers, BOM and placement file, checksums, live stock, the order-form notes |
| `order/` | What would be uploaded, with `SHA256SUMS`, `stock.csv` and `ORDER-FORM.md` |
| `part-checks/` | Why each new part was chosen: data sheet numbers, JLCPCB's library, stock (`REPORT.md`) |
| `checks/` | One script that runs every board check on any of the boards, the results for rev A, round 2, round 4 and the item 6 variant, and `TABLE.md` |
| `circuit-checks/` | The gate, power-up and solder-fault simulations rerun on round 4's circuit beside rev A, and the item 6 variant's |
| `adversarial/` | Each adversarial pass's report, what was done about every finding, and its scripts |
| `out/` | ERC report, netlist, schematic PDF, the footprint-fit and assembly-check records, and `silkscreen_top.png` |

## Rebuild

KiCad 9 (`kicad-cli`, and `pcbnew` under `/usr/bin/python3`), ngspice, gerbv and shapely. From this folder:

```bash
python3 gen_sch.py                       # schematic, ERC, netlist from design.py
/usr/bin/python3 layout/build_round4.py  # the board from the start board (about 30 s)
python3 check_netlist.py                 # board against design.py
bash make_order.sh                       # order files through the gate; --stock adds the live stock read (5 min)
cd .. && bash round4/checks/run_checks.sh round4 round4/scan-controller.kicad_pcb round4 round4/checks/round4
/usr/bin/python3 round4/checks/make_table.py
```

The build is repeatable: a rebuild from these scripts at 13:46 UTC gave the board of that time item for item (2,474
parts with their pads and nets, texts, tracks, vias and zones compared), and one at 15:21 UTC, after pass 2's paste
change, gave the committed board item for item (227 parts with their pads, paste and nets; 1,718 track segments,
354 vias, 16 zones, 15 rule areas and the drawings, compared as sets). The file's hash still differs between two
builds, because KiCad writes new item identifiers and time stamps; so do the Gerbers' date lines.

## Item 6 (not kept)

RESET as a fifth isolated 24 V input is one switch, `RESET_INPUT` in `design.py`. With it on, the same commands
build the variant: J4 a 6-pin with the new terminal on pin 6, U45 across barrier B3, C80, D45, D55 and R45, and no
J9; `/usr/bin/python3 layout/placement_rules.py` then writes the rule file the placement gate needs for it. The
variant needs no barrier change and passes every board check (`checks/README.md`). It is not kept because, with
the button held or stuck closed, a dip of the field 24 V sets the permit latch again with nobody pressing
(`circuit-checks/README.md`, `adversarial/pass1.md`). Leave the switch off unless the permit logic changes too.

## Limits

- Everything here is simulated, modeled, calculated, read from a data sheet or measured on the board files.
  Nothing was measured on a board.
- JLCDFM was run once, at 15:05 UTC (by Sterling; checks only), on the zip before pass 2's paste change. The zip
  now differs from that one only in the paste layer (`../ROUNDS.md`, "Order files"). Stock is a snapshot; JLCPCB
  reserves parts only when an order is paid.
- The bench checks that only a board can answer are listed in `../ROUNDS.md`.
