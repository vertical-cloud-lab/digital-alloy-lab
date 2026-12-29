# Order files for the placement review's candidate (round 2b with C4, C5, D3 and C10 at L1)

Written on 2026-12-25 at 11:28 UTC by the repository's own `kicad/export.py`, through its order gate, in a scratch
copy: `bash ../../../fixes/make_order_files.sh <the candidate board> <work dir> <cache of JLC library records>`.
The board is `review/placement/out/fix_no1/round2b_no1/round2b_no1.kicad_pcb` (sha256 `8958a8df72b7…`, the
placement review's commit `a47ff270`). Nothing in that folder or in `kicad/` was changed.

| File | sha256 | What it is |
|---|---|---|
| `scan-controller-gerbers.zip` | `bfd4fcc0fd09…` | Gerbers and drill files, plotted with the export's options |
| `jlc/scan-controller-bom.csv` | `01e9e5adcba7…` | The released BOM with U50's line at C2859595 (the same file as for round 2 with patch 01) |
| `jlc/scan-controller-cpl.csv` | `99b759acd196…` | The placement file. Five rows differ from the released one: C4 and C10 moved; C5 moved and turned (270 → 180); D3 moved and turned (270 → 0); U50 shifted 0.04 mm, from JLC's narrower land pattern for the new number |
| `jlc/ORDER-CHECKS.md`, `jlc/order-checks.json` | | The gate's record: passed, with the one override of patch 02 (the Pico's two bare test pads) |

Checked here, apart from the gate ([`checks/`](checks/)):

- every placement point of a two-pad part lies at the middle of its two paste openings (138 parts, none off by more
  than 0.02 mm; C4, C5, C10 and D3 are among them);
- the netlist rebuilt from the zip alone, by vector geometry and from gerbv bitmaps at 20 µm per pixel, has the
  schematic's 164 nets and 683 pins with no short and no open.

Not done: JLCDFM (a vendor tool, not run in this review), and a look at D3's and C5's turn in JLC's placement
preview. This board is the first step of the round log's round 4 (the capacitors at L1), not the whole of it: the
silkscreen, the chassis tie and the part changes are not in it.
