# Chamber options through the safety gate

Written by [`../sim/safety_check.py`](../sim/safety_check.py) with `gate.py` 1.14 from `claude/pareto-safety-20261212` at `646344bde308`. Each option is the gate's passing baseline (FT-1 at 300 W with the gate's fixes) with this area's changes: enclosure type, walls, panels, switches, windows and gas volume. A pass here covers the enclosure; the gate's other areas stay as the baseline has them.

Every option is first checked with a stalled beam landing on its own walls (LAS-13, screened at 300 W since gate 1.7). Where those walls don't hold it, the option is checked again with SAF-BEAMCATCH, the safety area's 1/4 in. 6061 plate, re-sized for that box. The safety run's own reading of these rows is its [`siblings.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-safety-20261212/desktop-lpbf/pareto/safety/siblings.py).

| Option | Enclosure as described to the gate | Pass | Stalled beam lands on | Failed rules |
|---|---|---|---|---|
| CH-01 | FT-1 as drawn: Saginaw 16x12x8, lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-02 | as CH-01, braced gantry | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-03 | as CH-01, welded gantry | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-04 | Wiegmann 16x12x8, lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-05 | Wiegmann 20x16x8, lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-06 | Saginaw 16x14x8 (16 ga), lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-07 | 12 in. aluminum cube, front door switched, riser bolted | yes | its own walls |  |
| CH-08 | Ideal welded 304 chamber, front door switched, riser bolted | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-09 | Lesker BX1616S, front door switched, riser bolted | yes | its own walls |  |
| CH-10 | LACO pot, clamped lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-11 | acrylic glovebox | no | SAF-BEAMCATCH (1/4 in. 6061) | LAS-01: enclosure type 'polymer_glovebox' is not an opaque laser enclosure |
| CH-12 | MTI VGB-1 stainless glovebox: viewing window under a switched steel cover, glove ports capped and switched, antechamber door switched, fixed beam tube | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-13 | 80/20 panel box: front door switched, panels and fixed tube bolted | yes | its own walls |  |
| CH-14 | bent 304 tub, flat 6061 lid on clamps + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-15 | welded 304 box, front door switched, riser bolted | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-16 | Wiegmann 16x12x8 under a bolted portal with 3/8 in. aluminum walls: lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-17 | stock 20x16x10 box standing upright: front door switched, riser bolted | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
| CH-18 | Wiegmann 16x12x8 under a bolted portal with steel walls: lid + split tube switched | yes | SAF-BEAMCATCH (1/4 in. 6061) |  |
