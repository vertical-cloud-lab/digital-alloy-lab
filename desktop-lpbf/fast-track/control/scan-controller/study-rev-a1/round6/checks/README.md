# Board checks for round 6: one command, one table

`run_checks.sh` runs every board-level check the reviews wrote on one board with its schematic source, and
`make_table.py` puts three boards side by side in [`TABLE.md`](TABLE.md). The circuit simulations (the gate, power-up,
solder faults) are not part of this. This is round 4's harness (`../../round4/checks/`), copied for round 6 with its
paths and names changed; the checks themselves are the same.

## How to run

From `study-rev-a1/`:

```bash
# <label> <board.kicad_pcb> <source dir> <results dir>
bash round6/checks/run_checks.sh round6 round6/scan-controller.kicad_pcb round6 round6/checks/round6
/usr/bin/python3 round6/checks/make_table.py          # round 4's revA/ and round4/, and round6/ -> TABLE.md
```

The table's first two columns are rev A and round 4 as round 4 ran and committed them (`../../round4/checks/revA/`
and `../../round4/checks/round4/`, read only); they are not run again here, and the last column compares round 6 with
round 4. `make_table.py` takes any three results folders as arguments (`make_table.py <a> <b> <c> -o <file>`); to run
rev A or round 2 again, use the commands in `../../round4/checks/README.md` with a results dir under `round6/checks/`.

**The source dir** is what the board is checked against: `scan-controller.kicad_sch` with its sheets, the project file,
`design.py`, `lib/`, the library tables, `export.py` and `assembly_checks.py` with their data files, and, if they are
there, `order/` (the order files with `export.py`'s own record), `out/jlc/` (a filed BOM and placement file),
`out/jlc_parts.json` and `out/jlc_footprint_check/result.json`. Nothing is taken from rev A's part list or rev A's
`out/`: the netlist is exported fresh from that schematic, and the domains, parts and nets come from that `design.py`.
The rule file is the one beside the board with the board's name, else the source dir's.

**What it writes** in the results dir: `summary.json` (one key per number in the table), `raw/` (each check's own JSON
and Markdown, with scratch paths taken out; the 5 MB board dump is left out) and `timings.tsv`. Everything runs in
a scratch folder per label (`$R6_SCRATCH/<label>/`; the default is `r6checks` in the system's temp folder): prep copies the board, the rule file, the schematic with its project file and
libraries, and the source dir's scripts and data files there once, and every step reads that copy, so a board that is
edited during a run cannot give mixed results. The one exception is `order_gate`: it reads the source dir's `out/`,
`order/` and the gate's own scripts and data files when it runs (see below), with `design.py`, `export.py`, the board
and the schematic still from prep's copy. No file outside the results dir and the scratch dir is written; the reviews'
scripts are called in place.

**A check that cannot run is never a pass.** If a step fails, or its result cannot be read, each of its keys in
`summary.json` holds `"NOT RUN: <reason>"`, `not_run` lists them, and the table shows the reason in the cell and
NOT RUN in the last column. A row that has nothing to judge on a board (no filed `out/jlc/` files in round 6's
folder, say) holds `"N/A: <reason>"` and shows as n/a.

**The order gate is not exported again for round 6.** If the source dir has `order/jlc/order-checks.json` (what
`export.py gerbers jlc --dest order` writes), the step takes that record, the BOM, the placement file and the Gerber
zip beside it, and exports nothing. The record counts only if its `board_sha256` is the board under test and the
files beside it have the hashes it names; otherwise the rows read NOT RUN with the reason ("export again"). The step
reads `order/` when it runs, so after an export `ONLY=order_gate` fills the rows in a few seconds without repeating
the other steps. Without a record the step exports in scratch, and only if the source dir has its own
`out/jlc_parts.json` and `out/jlc_footprint_check/result.json` (rev A's folder has; nothing is borrowed from it for
another board). No step goes online: `export.py`'s gate runs `assembly_checks.py` offline. Round 6's folder has no
`order/` until `bash make_order.sh` has run there, so until then the six order-gate rows read NOT RUN.

**Options** (environment): `ONLY="silk mounting_holes"` reruns only those steps and keeps the others' results if
the board, the rule file, the schematic, the project file, `design.py`, `export.py`, `lib/` and the library tables are
byte for byte what the last run saw (otherwise the others are dropped and read NOT RUN; the source dir's other files,
`out/` and `order/` are read only by `order_gate`, when it runs); `SKIP="thermal buck_sim"` leaves steps out;
`JOBS=4`; `ORDER_PATCHES` (above);
`PLACEMENT_RULES`, `PLACEMENT_BASELINE`, `STOCK_CSV`. Step names: `prep drc gerber_netlist raster_netlist order_gate
placement_gate isolation buck_sim buck_rail si thermal vias jlc refill mounting_holes silk courtyards cap_ratings`.

**Time**, 4 cores: 4 to 5 minutes for one board alone (round 2: 246 s, round 4: 296 s; round 6's unchanged board:
384 s with other jobs on the machine), 6 to 8 minutes each when two
or three run at once or other jobs load the machine (the times in `TABLE.md` are from such runs). Two steps are
single-threaded and set the total: `buck_sim` (about 4 min) and `thermal` (about 3.5 min). The rest:
`si` 50 to 80 s, `order_gate` 30 s, `silk`, `isolation`, `jlc`, `buck_rail`, `placement_gate` and `raster_netlist`
10 to 25 s each, the others under 10 s. `SKIP="buck_sim thermal"` gives everything else in about 90 s.

## The table: what each row is, and which way is better

The last column compares the third board with the second (round 6 with round 4, unless other folders are named). The
direction of each row is set in `ROWS` in `make_table.py`:
fewer is better for every count, larger is better for every distance and margin, and rows that only describe the
board (vias, nets, texts) are never flagged. All `review/...` scripts below are in `study-rev-a1/`.

| Rows | What it is | Script |
|---|---|---|
| 1. DRC | KiCad's DRC with schematic parity, on the board copied beside the source dir's schematic under the schematic's name, with the board's own rule file. KiCad stops listing each kind at 199, so 199 means 199 or more | `kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all` |
| 2. Netlist from the Gerbers | Gerbers and drill files plotted fresh with `export.py`'s options, the netlist rebuilt from them and compared with a netlist exported from the source dir's schematic. Vector: copper shapes joined geometrically. Bitmap: gerbv renders at 20 µm and the pixels are joined | `review/layout/scripts/gerber_netlist.py`, `raster_netlist.py` |
| 3. Order gate | Two questions. "Filed in `out/jlc/`": `export.py check`, in a scratch copy of the source dir, on the BOM and placement file found in its `out/jlc/`, against this board (n/a if there are none). "This board's own order files": `export.py gerbers jlc`, which writes BOM, placement file and Gerber zip from this board and lets them through only if the gate passes: the record in the source dir's `order/` if there is one, else an export in scratch (see above). A check that fails with no override refuses the order. `ORDER_PATCHES` are applied to the scratch copy first and named in the row; the row also says if the gate would be refused with the source dir's own override file. The zip row compares every file of the order's Gerber zip with a fresh plot of this board, line by line; the two drill-map drawings `export.py` adds are not plotted by that test and are named, not counted | `export.py`, `assembly_checks.py` of the source dir; `tools/order_gate_record.py`; `review/layout/scripts/zip_vs_fresh_plot.sh` |
| 4. Placement gate | The placement review's gate with this board's rules file, alone and with round 2's report as baseline (a check rated "later" that got more than twice as bad is raised to "should"). Exit 0 passes, 1 fails, 2 means a rule could not be evaluated | `review/placement/scripts/placement_check.py`, `review/placement/rules/scan-controller.json`, `review/placement/out/round2.json` |
| 5. Isolation | Domains from the source dir's `design.py`. Overlap of two domains' copper seen through the board; the smallest gap per domain pair, once for all copper with pads (from the Gerbers) and once for tracks, vias and pours only (any two layers); the parts whose own pads bridge a barrier at under 3.5 mm (PS1, PS2, U32: their packages); track, via or pour inside a barrier band outside any pad (the +5V track under U32), with its distance to the other domain; nets with pads in two domains; parts to chassis | `review/layout/scripts/through_board.py`, `creepage.py`, `copper_checks.py` |
| 6. Buck | The placement review's time-domain model with the +5V copper extracted from this board: ripple at L1 (20 MHz bandwidth, and with the switching edges), at PS1, PS2 and on VSYS; stable means no short or long period and under 1 % jitter. The layout review's ngspice rail model, fed with this board's measured copper lengths: as a ladder L1, C33, C18, C4/C5 when C4 is beyond C33 (rev A, round 2), and with C4 and C5 at L1 and the measured track put back when they are not (as `buck_layout_model_fix.py` does). Path lengths along the +5V copper from L1 | `review/placement/scripts/sim_buck.py`; `tools/buck_rail_routed.py` with `review/layout/buck/buck_rail.py`; `review/layout/scripts/rail_path.py` |
| 7. Crosstalk, ringing, barrier | The repo's signal-integrity model, run in a scratch copy on this board with the source dir's `design.py`: the worst pair as a share of its limit, ringing overshoot per line, copper in the barrier bands, RS-422 skew. The two "largest rise" rows compare the boards pair by pair (`raw/crosstalk_pairs.json`) | `sim/si/` (`extract_board.py` to `barrier.py`), `review/layout/scripts/crosstalk_compare.py`, `si_compare.py`; `make_table.py` |
| 8. Temperatures | The repo's thermal model in a scratch copy: part positions exported from this board with the source dir's `export.py spec`, copper rastered from this board. 30 cases (enclosure, load, air temperature). "Largest difference from rev A" compares case by case (`raw/thermal_inputs.json`) | `sim/thermal/` (`copper_raster.py`, `power_model.py`, `board_thermal.py`), `review/layout/scripts/thermal_compare.py`; `make_table.py` |
| 9. Vias, JLCPCB limits, corners, pours | Distance from each via hole to the nearest pad it does not belong in (U1's thermal vias apart); holes under printed paste; vias whose ring is within 0.20 and 0.30 mm of another net's pad; vias between the pads of a two-pad part; JLCPCB's published limits measured row by row, and as KiCad rules; sharp track corners; pours a refill would change | `review/layout/scripts/via_pad_distance.py`, `via_under_paste.py`, `via_other_net.py`, `vias_between_pads.py`, `jlc_table.py`, `jlc_drc.py` with `jlc_limits.kicad_dru` and `track_angle.kicad_dru`, `sharp_corners.py`, `refill_check.py` |
| 10. Mounting holes | From the 6.4 mm pad of MH1 to MH4, taken as a true circle, to the nearest copper of another net: per hole, per layer, separately for tracks, vias, pours and other parts' pads. `mh_track_min_mm`, `mh_via_min_mm` and `mh_pour_min_mm` in `summary.json` are the smallest over all holes and layers; `mh_pour_per_hole_per_layer` has all sixteen. The counts are of items closer than 0.5 mm. The washer row is the layout review's own test | `tools/mh_distance.py` (pcbnew and shapely); `review/layout/scripts/mounting_holes.py` |
| 11. Silkscreen | Exact counts from the board file (KiCad's DRC list stops at 199): texts under 1.0 mm high and under 0.15 mm stroke; texts whose boxes overlap or whose drawn strokes touch another text; texts crossing an outline; texts and outline strokes that lie partly in a solder-mask opening, which the plot clips. "Texts and strokes clipped, together" is checked item by item against KiCad's own list (`silk_over_copper`, "silkscreen clipped by solder mask"), reference texts by name. Second ways beside it: KiCad's overlap test and text rules, the layout review's `test_repair.py`, and the order gate's `silk_on_pads`. Test points, two counts: `test_repair.py` takes any label in a 4 by 3 mm window around the test point, whatever it says; `tools/silk_checks.py` asks whether the label beside it is its own name (its net or value): a label with that name within 2 mm of the pad's copper, no other label nearer to the pad, and no other test point nearer to that label. The last row lists test points with another label within 2 mm that is nearer than their own name | `tools/silk_checks.py`; `review/layout/scripts/silk_overlap_kicad.py`, `jlc_drc.py` with `review/best-practices/fixes/silkscreen-text.kicad_dru`, `test_repair.py` |
| 12. Courtyards, capacitors, placement file | Courtyard overlaps; fitted capacitors rated under twice their working voltage, from the layout review's stock table, with a row for capacitors whose value or part number in the source dir's `design.py` is not the one in that table; each two-pad part's placement point against the middle of its paste openings, for both placement files of row 3. The refill row compares pour areas before and after KiCad refills them; the count of pours with any vertex changed is shown but not compared, because KiCad's filler does not return the same vertices every time (round 2: one pour in most runs, two in some, areas equal to 0.0001 mm²) | `review/layout/scripts/courtyards.py`, `cap_ratings.py`, `tools/cap_ratings_parts.py`, `cpl_vs_paste.py` |

## Round 6's three own points

- **The placement gate reads `../placement-rules.json`,** written by `../layout/placement_rules.py`, not the placement
  review's rule file. Six of that file's rules name round 4's gate nets or U20's old pins (`OPTO_G_A`, `NGATE`, `ARM_L`,
  C47 at U20 pin 8), so the gate could not evaluate them, and it had no rule for C81, C82 and R39. The copy writes those
  six again for round 6's nets with their kind, level and limits unchanged, and adds three. With the placement
  review's own file the gate exits with 2 (4 rules not evaluated, 3 parts without a rule); with the copy it passes.
  `run_checks.sh` takes `<source dir>/placement-rules.json` when that file is there.
- **The crosstalk rows "largest rise" show 33.4 % for `GATE_L` onto `DAC_OUT`,** where round 4 had 8.3 % for `NGATE`
  on the same copper. The model gives a net it has no entry for the drive of any laser-side logic output, 5 V in
  2.5 ns; `NGATE` was in its table at 5 V in 10 ns. `GATE_L` is 3.9 V from 3.2 kΩ into about 10 pF, an edge of about
  70 ns. `tools/si_gate_l.py` enters that in a scratch copy of the model and runs it again on the same geometry:
  `GATE_L` onto `DAC_OUT` is then 0.9 % of its limit, and `GATE_OUT` onto `GATE_L`, with `GATE_L`'s 3.2 kΩ as the
  victim's source, 4.6 % (`round6/raw/crosstalk_gate_l_drive.json`). The table keeps the model's own number.
- **`tools/cap_ratings_new_parts.py` differs from round 4's copy** in how it reads the stock table when one part
  number has two lines (its header says how). Without that, C81 and C82 showed as "no rating found".

## What these checks cannot see

- The buck models (`sim_buck.py`, `buck_rail.py`), the thermal power figures, the signal-integrity drive data and the
  placement rules are the reviews' and the repo's own files, written for rev A's circuit. They read this board's
  copper and positions, and the source dir's `design.py` for nets, domains and parts, but a part value changed in round
  4 or round 6 does not change their circuit values.
- The thermal model's heat path through each mounting hole is a constant (`G_HOLE` in `sim/thermal/board_thermal.py`,
  0.06 W/K, estimated for a 0.3 mm gap between the mounting pad and the planes). A board with a wider gap there reaches
  the model only as less copper in the raster around the holes, not as a weaker path.
- `through_board.py` has the barrier band positions typed in; `cap_ratings.py` reads ratings from the stock table of
  rev A's BOM (hence the row for capacitors the table does not describe) and judges fitted capacitors only.
- KiCad's DRC list stops at 199 per kind (rev A's 199 `hole_clearance` errors are 199 or more).
- The source dir's project must be named `scan-controller` and hold `export.py` (the thermal step runs
  `export.py spec` in scratch for the part positions; round 4's copy and this one write the spec one folder higher than rev A's,
  and the step takes it from either place).
- Not run here: `compare_boards.py` (a diff of two boards, not a check), the Gerber image diff (it needs two plots to
  compare), and the circuit simulations.

## Files

- `run_checks.sh`: the command. `tools/summarize.py` writes `summary.json` and `raw/`. (The folder is `tools/`
  because the repo's `.gitignore` ignores every `lib/`.)
- `tools/mh_distance.py`, `tools/silk_checks.py`: the two measurements written here (mounting pads, silkscreen).
- `tools/buck_rail_routed.py`, `tools/order_gate_record.py`, `tools/cap_ratings_parts.py`: glue around the reviews' scripts.
- `tools/cap_ratings_new_parts.py`: completes `cap_ratings.py`'s result for a capacitor a later round adds. The stock
  table lists ratings by rev A's designators, so a new capacitor gets its rating from the table's line for the same
  part number, and a FIELD-domain capacitor between two signal nets is held against the 24 V field supply instead of
  5 V. Each row it touches says so (`completed`). With no such capacitor on the board it changes nothing.
- `tools/si_gate_l.py`: the crosstalk model once more with `GATE_L`'s own drive (see "Round 6's three own points").
- `make_table.py`: `TABLE.md` from three `summary.json` files.
- `round6/`: results (`summary.json`, `raw/`, `timings.tsv`). Rev A's, round 2's and round 4's are in
  `../../round4/checks/`, with round 4's item 6 variant (built, checked, not kept; described in its README).
