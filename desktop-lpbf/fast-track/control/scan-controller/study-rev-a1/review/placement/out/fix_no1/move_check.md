# Corrected placement, checked against round2.kicad_pcb

Each row is a part moved with KiCad's own code and read back. "Free" means: its courtyard overlaps no other part's, its pads touch no other part's pad or hole, it is clear of every keep-out area and at least 0.3 mm inside the board edge. The last column lists nets whose present tracks or vias pass under the new pads: that copper has to be routed again, which any move needs anyway.

| Part | Value | From x, y, rot | To x, y, rot | Free | Nearest courtyard | Edge, mm | Copper to reroute under its pads |
|---|---|---|---|---|---|---|---|
| C4 | 22uF | 22.60, 24.30, 180 | **161.25, 42.50, 180** | yes | C5 at 0.21 mm | 2.51 | GND, VSYS |
| C5 | 22uF | 26.85, 28.55, -90 | **161.00, 45.00, 180** | yes | C10 at 0.16 mm | 2.76 | +5V |
| D3 | B5819W | 160.79, 44.19, -90 | **161.50, 47.50, 0** | yes | C10 at 0.18 mm | 2.21 | none |
| C10 | 10uF | 163.54, 43.44, -90 | **158.00, 48.00, 270** | yes | C5 at 0.16 mm | 7.08 | none |
