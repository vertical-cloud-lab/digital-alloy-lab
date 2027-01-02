# KiCad (tested with version 9)

**Checks from the command line**
- `kicad-cli pcb drc --schematic-parity --severity-error --exit-code-violations board.kicad_pcb` returns 5 if anything fails. Leave out `--severity-error` once to read the warnings. Reports stop at 199 hits per rule.
- `kicad-cli sch erc`: if it crashes writing JSON, use the text report.
- `kicad-cli pcb export gerbers|drill|pos|step`, `sch export netlist|bom`: export fresh copies rather than trusting old ones.

**Vias in pads.** KiCad allows a same-net via in a pad. Copy `scripts/no-via-in-pad.kicad_dru` to `<board>.kicad_dru` before routing. Lock thermal vias that belong in a pad: the rule and both scripts exempt locked vias.

**Python.** Use KiCad's own Python (`import pcbnew`), on Windows under `KiCad\<version>\bin\python.exe`. It ignores `PYTHONPATH` there, so add folders with `sys.path`. Keep a reference to anything you remove from a board, or it can crash. Refill zones and save before running DRC.

**Freerouting.** Export a DSN, route, import the SES. Add `(control (via_at_smd off))` to the DSN's `structure` to keep vias out of pads, then check with the rule anyway. It needs Java.

**Moving vias.** `<KiCad python> scripts/move_vias_off_pads.py in.kicad_pcb out.kicad_pcb` moves vias without moving parts, using the board's own rules (`--help` for options). Afterward rerun DRC and compare parts and pad nets with the original.

**ngspice.** On Windows, `scripts/ngspice_kicad.py deck.cir` runs a deck with the ngspice inside KiCad.
