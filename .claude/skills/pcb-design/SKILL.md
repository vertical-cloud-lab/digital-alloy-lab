---
name: pcb-design
description: Design, review, fix, order or bring up any printed circuit board, from first requirements to a tested board, in KiCad or another tool and with any board house. Use whenever the task touches a schematic, part choice, PCB layout or routing, stackup or impedance, DRC or ERC, Gerbers, BOM or placement files, assembly quotes, orders or hold emails (JLCPCB, PCBWay, OSH Park, in-house), via-in-pad, footprints, board simulations, or debugging a new board, even if the user only asks "is this board ready to order?" or "can you make me a small board for this sensor?"
---

# PCB design

Scale the work to the board. A two-layer sensor breakout needs steps 1 to 6 in an hour; a board that switches mains, drives a laser or moves something heavy needs all of it, with a second look at the safety parts. Say which steps you skipped and why.

A passing DRC only means the copper matches the rules it was given. It says nothing about whether the circuit is right or whether the board can be assembled, so check those separately.

## 1. Requirements

Get these before drawing anything, and write them down: what the board connects to (voltages, currents, connectors, pinouts), size and mounting, environment, how many boards, budget and date, who assembles it, and what must stay safe when something fails (firmware hang, broken wire, lost supply). Safety that matters belongs in hardware, not firmware. Ask only about what changes the design; pick sensible defaults for the rest and list them.

## 2. Parts

- Choose the board house and assembler first. Prefer parts they stock in the quantity needed, with a second source for anything unusual.
- Read the data sheet for each part's pinout, absolute maximums, recommended circuit and recommended footprint. Check the exact order code: package variants of one part often have different pinouts.
- Derate: capacitors lose value under DC bias, regulators and resistors heat up, connectors have a current rating per pin.

## 3. Schematic

- Every IC gets its decoupling, defined levels on unused and reset pins, and protection where a cable leaves the board. Add test points for each supply and key signal, and a way to program and debug.
- Note pins that would be dangerous if shorted to a neighbor or left open, and arrange the circuit so one solder fault can't cause harm.
- Run ERC and explain or fix each item. Have the schematic read by someone (or an agent) that didn't draw it, against the data sheets.

## 4. Layout and routing

- Enter the board house's limits (track, gap, hole, ring, edge, mask web) as design rules before routing, with margin. Include manufacturing rules the tool leaves off, such as no vias in solder pads.
- Place connectors and mechanical parts first, then switching supplies in tight loops, then decoupling next to pins, then the rest by signal flow. Good placement matters more than the router.
- Keep an unbroken ground plane under fast signals. Match pair lengths and set impedance only where the signal needs it. Size power tracks for current and heat. Keep isolation gaps clear on every layer.
- Autorouters are fine for ordinary signals, but check what they do to pads, planes and safety nets.
- Label connectors, polarity, pin 1, test points and the revision on the silkscreen.

## 5. Before an order: check the exact files to be uploaded

1. **DRC with schematic parity**, as a pass/fail gate, with manufacturing rules included. Read the warnings once too.
2. **Files against the board:** `scripts/order_files_check.py` (KiCad boards) finds a shifted placement file, uncorrected rotations, BOM and placement mismatches, and vias in pads, and lists hole sizes to compare with data sheets.
3. **Footprints against the real parts:** pin 1, pad numbering, pin spacing, hole size, body size and polarity, for the parts that will be placed, including substitutes. A footprint and its 3D model can share the same mistake, so compare with the data sheet, not the render.
4. **Bodies:** nothing collides, and connectors, tall parts and the enclosure fit.
5. **"What would the assembler reject?"** Ask this separately: vias in pads, missing paste, thin solder mask between pads, parts near the edge, through-hole parts close to small ones, one-sided heat on small parts.
6. **The board house's own checker** and placement preview, if it has one.

Record the files' hashes with the results. **Tell the user about every open finding before they pay**, in the message itself, with what it could cost. A line in a report isn't telling them.

## 6. Improving a board

Work in rounds: list what the checks found, fix the most serious, rerun **all** checks (a fix often breaks something else), and stop when a round finds nothing worth changing. Keep a short log of each round. Never edit released order files in place; make a new revision, mark experiments "DO NOT ORDER" on the silkscreen, and compare parts and nets with the previous revision so only intended things changed.

To fix vias in pads without rerouting, use `scripts/move_vias_off_pads.py` (KiCad boards). Alternatives: filled *and capped* vias, or accepting the risk and inspecting. Plugged or tented vias don't solve it.

## 7. Simulation

Simulate what you can't judge by reading: power-up, filters, protection, timing chains, long or fast lines, hot parts. For anything that can hurt someone, also simulate solder bridges and open joints at the pins that matter. Circuit results don't change after a layout-only edit; signal, crosstalk and thermal results do. Reproduce a known result first so differences mean something, and label simulated numbers as simulated.

**Check the board where it will live, not on an open bench:** heat inside its closed box at the hottest air it will see, nearby motors, contactors, switching supplies and radios, static at the connectors, how cable shields and grounds are tied, and dust, moisture and vibration. Check that it fits with cables on and can still be probed and reset. Do this before ordering, since some fixes need a board change, and repeat it if the box or location changes.

## 8. When boards arrive

Inspect at 10× or better, dangerous pins first. Check for shorts between supplies and ground before applying power, then power up with a current limit, then test one block at a time with harmless loads. Test every fail-safe on every board before connecting the real load. A board that fails a safety test doesn't get used.

## What stays with the user

Paying, approving, answering the board house, accepting its terms, and any choice to build with a known defect. Uploading a design to an outside checker shares it, so make sure that's fine. Draft replies and give a recommendation.

## References

- `references/kicad.md`: command-line gates, Python tips, Freerouting, ngspice. Read it when the board is in KiCad.
- `references/jlcpcb.md`: JLCPCB files, its checker, common false alarms and hold emails. Read it when ordering from JLCPCB.
