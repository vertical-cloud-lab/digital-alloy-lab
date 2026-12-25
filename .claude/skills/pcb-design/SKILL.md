---
name: pcb-design
description: Design, review, fix or order a printed circuit board, especially with KiCad and JLCPCB assembly. Use whenever the task touches a schematic, PCB layout or routing, DRC, Gerbers, BOM or CPL files, a board order or an assembler's hold email, JLCDFM, via-in-pad, footprints or part rotations, board simulations (ngspice, signal integrity, thermal), or bringing up a new board, even if the user only asks "is this board ready to order?" or "why did JLCPCB pause my order?"
---

# PCB design

A passing DRC means the copper matches the rules it was given. It doesn't mean the board can be assembled. The lessons here come from a board that passed DRC and a six-part review and was still held twice by JLCPCB: once for parts colliding, once for 294 vias in solder pads. Both could have been caught in minutes before ordering.

## Before layout

- Write down what must stay safe when something fails (firmware hang, broken wire, lost supply), and do it in hardware. Note which pins would be dangerous if shorted to a neighbor, and don't place them side by side.
- Choose the assembler first. Use parts it stocks in the quantity needed, and take footprints and body sizes from the part it will actually place, not a generic one.
- Put manufacturing rules in the project before routing: copy `scripts/no-via-in-pad.kicad_dru` to `<board>.kicad_dru`. KiCad allows a same-net via in a pad by default, and autorouters use that freely. In Freerouting, also try `(control (via_at_smd off))` in the DSN. Lock thermal vias that belong in a pad, because the rule exempts locked vias.

## Before an order: all of these, on the exact files to be uploaded

Start with `scripts/order_files_check.py board.kicad_pcb gerbers.zip cpl.csv` (KiCad's Python, a few seconds). It finds a shifted placement file, rotations nobody corrected, and every via in a pad, and lists hole sizes for step 3. Then:

1. **DRC as a gate**, with schematic parity: `kicad-cli pcb drc --schematic-parity --severity-error --exit-code-violations` (exit 5 = fail). Run it on a copy with `scripts/no-via-in-pad.kicad_dru` added. Reports stop at 199 hits per rule. Read the warnings once too, by leaving out `--severity-error`. If `kicad-cli sch erc` crashes writing JSON, use its text report.
2. **Copper against schematic**, from a freshly exported netlist, plus isolation gaps on every layer.
3. **Pinouts and values** against the data sheets of the parts the assembler will place, including substitutes. Check that one-way protection diodes face the right way, and compare each through-hole part's hole with the size its maker recommends.
4. **Placement file.** Lay the assembler's own footprints on the pads using the CPL. JLCPCB's come from EasyEDA/LCSC part records. If those are blocked, use the placement preview in JLCDFM, or say this check wasn't done. Common errors: rotations off by 90° or 180° (a SOT-23 can look fine at 180°), Y with the wrong sign or offset, a connector placed by pin 1 instead of its center, and pin 1 numbered differently (some JLCPCB LEDs call the anode pad 1).
5. **Body collisions**, using the real part bodies rather than the courtyards. For custom footprints, compare the distance from pins to body with the data sheet: the footprint and its 3D model can share the same mistake, and then the render looks fine.
6. **"What would the assembler reject?"** Ask this separately. A review of correctness alone won't raise solderability: vias in pads, paste, thin solder mask, parts near the edge, through-hole parts near small ones.
7. **The assembler's own checker.** For JLCPCB that's [JLCDFM](https://jlcdfm.com/), below.

Record the files' hashes with the results. If a check fails and the user still wants to order, record which check and why.

**Tell the user about every open finding before they pay**, in the message itself, with what it could cost. "Inspect later" in a report or a PR isn't telling them.

### JLCDFM

It needs the Gerber zip, BOM and CPL. Uploading sends the design to JLCPCB, so make sure the user is fine with that. If a terms prompt appears, leave it to them.

- **PCB DFM tab:** upload the zip, then "DFM check".
- **SMT DFM tab:** "BOM match" opens a new window. If a browser tool can't follow it, open `https://jlcdfm.com/bomMatch?pcbUploadFileId=<id from the viewer URL>`. Upload both files, Process, Next, look over the placement, Save & Close, reload the viewer, then "DFM check". It offers to "re-analyze" even the first time: Confirm.
- Lists show at most 50 results per layer or item, so read the total in the note. Open the details before believing a color.
- **Usually serious:** "Via placed within a pad", "Lead to hole distance" at 0 mm, collision warnings.
- **Often harmless, but look:** vias in mounting-hole rings, a via close to its *own* pad, square pins measured corner to corner (compare with the maker's recommended hole before dismissing it), thermal pads compared with one of several paste openings, castellated modules, connectors that overhang the edge on purpose, silkscreen over pads.

## Vias already in pads

Options, cheapest in time first: accept the risk and inspect; pay for filled *and capped* vias (check current price and availability; "plugged" or "tented" isn't enough); move the vias.

`scripts/move_vias_off_pads.py` moves them without moving parts (run it with KiCad's Python; about 30 s for 290 vias on a 166 × 100 mm board). Afterward rerun DRC and `order_files_check.py`, compare parts and pad nets with the original, run JLCDFM, and rerun the layout-dependent simulations. Keep an experiment in its own folder and mark its silkscreen "DO NOT ORDER".

## Simulations

- **Circuit (ngspice)** depends on the netlist, not the layout. Rerunning it after a layout-only change just confirms the setup.
- **Signal, crosstalk and thermal** depend on the copper. Rerun these after rerouting, and first reproduce the original board's numbers so differences mean something.
- **Solder faults:** for anything that can hurt someone, simulate bridges and opens at the pins that matter, not only normal operation.
- On Windows, `scripts/ngspice_kicad.py` runs decks with the ngspice inside KiCad. Say "simulated" for simulated numbers.

## When boards arrive

Inspect at 10× or better, starting with the dangerous pins. Test each board's fail-safe chain on a bench with a harmless load, one input at a time, before connecting the real one. If one fails, it doesn't get used.

## What stays with the user

Paying, approving, replying to the assembler, accepting its terms, and any choice to build with a known defect. Draft the reply and give a recommendation. Never edit released order files in place: make a new revision.
