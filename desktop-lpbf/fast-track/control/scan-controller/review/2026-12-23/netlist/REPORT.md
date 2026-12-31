# Netlist: the released Gerbers' copper and drill against the schematic

**No stop-ship problem.** The released copper matches the schematic exactly: 164 nets, 683 schematic pins, **0 opens,
0 shorts, 0 missing pins**. The biggest risk found is assembly yield from vias inside SMD pads. That is fixed by
inspecting and touching up joints on the finished boards.

All numbers are measured from the released files unless marked otherwise. Coordinates are mm in the Gerber frame
(Y up).

## Method

- **Input:** the released zip, re-hashed (`5414f062…8828`) and unzipped into a fresh `/tmp` folder.
- **What came from the KiCad board:** pad geometry and reference names only, no net names. The Gerbers carry no net
  attributes.
- **Copper:**
  - gerbonara expands every flash, macro and region into shapely polygons. All four layers are dark polarity only.
  - Islands per layer: F_Cu 313, In1_Cu 252, In2_Cu 170, B_Cu 230.
- **Cross-check:** gerbv rendered each layer at 20 µm per pixel, and scipy labeled the islands. The island counts
  are identical, the copper area agrees within 0.07 %, and the islands map one to one.
- **Holes:**
  - 445 plated holes: 343 vias and 102 component holes. No non-plated holes.
  - Each hole joins whatever copper its disk overlaps on each layer.
  - No hole touches two islands on one layer, and none breaks out of its copper.
- **Pads:** 733 copper pads, 631 SMD and 102 through-hole. The 47 paste-only pads are left out.
- **Transform:** X = x, Y = −y, with no offset.
  - All 631 SMD pads land on an F_Cu flash. The largest offset is 2e-13 mm, after A1 D1/D3's 0.8 mm shape offset.
  - In all 824 comparisons, the flash's size, rotation and corner radius match the pad's.
  - Through-hole pads and vias land on drill hits within 0.7 µm.
  - Every flash on every layer belongs to a pad or a via.
- **Negative controls:** each deliberate fault is caught.
  - Dropping all vias gives 82 opens.
  - Dropping J1 pad 1's hole flags J1:1 as missing.
  - Bridging C31's pads gives a `+3V3_H`/`GND_H` short.

## Stop-ship

None.

## Fix by hand (on the finished board)

- **Vias in SMD pads.** 294 of the 343 vias sit inside SMD pads, on 159 parts.
  - 287 of them are under the paste layer. All are open on the top, tented on the bottom, and unfilled.
  - JLC's capabilities page says via-in-pad filling is the default only for 6 layers and up
    (https://jlcpcb.com/capabilities/pcb-capabilities).
  - Solder can wick into the 0.3 mm barrels, so this is a yield risk (estimate), not a certain fault.
  - **Inspect and touch up, worst first:**
    - the 0.5 mm-pitch VSSOP-8s U10, U12, U51, U52 and U53, where 55-68 % of the hole lies inside a pad at the lead's toe;
    - then U23 and U31 (11 each), U32, U33-U38, and A1 (32).
  - The full list is in `via_in_pad.json`. The lead reviewer's zoom is `../summary/via_in_pad_zoom.png`.

## Next revision

1. **Move vias off SMD pads,** or order JLC's "Epoxy Filled & Capped" via-in-pad option.
2. **CHASSIS doesn't keep the 3.5 mm rule.**
   - It comes within 0.30 mm of `GND_H` on all four layers: at MH2 (6.32, −89.49), at J2's shell holes and at
     R23/C32.
   - Its 0.3 mm track on B_Cu runs at Y = −89.32 (X 15.75 to 58.25), between the DB-25's pin rows, 0.47 mm from all
     12 RS-422 pins.
   - That track overlaps `GND_H` copper by 12.5, 12.75 and 11.1 mm² on F_Cu, In1_Cu and In2_Cu: about 2 pF
     (estimate).
   - R37 (0 Ω, fitted) ties `GND` to the metal box. So once mounted, the board's effective HEAD-to-GND spacing is
     0.30-0.47 mm.
   - That is fine for SELV use but won't support a hipot test of the HEAD domain.
3. **MH1 and MH4 are floating pads.**
   - They sit 0.30 mm from the `GND` pour. At MH4, `XY_SYNC` (F_Cu) passes 3.5 mm from the hole's center.
   - The spec says all four mounting holes are CHASSIS. These two get there only through the screws.

## Checked OK

- **Netlist:**
  - All 164 nets map to 164 separate copper components.
  - The 34 `unconnected-*` nets and the 13 unnetted pads in A1's footprint each sit alone.
  - No copper floats.
  - Parts that aren't fitted are included.
- **Barriers on the same layer** (minimum over the four layers):

| Domain pair | Minimum gap |
|---|---|
| HEAD-LOGIC | 0.94 mm at PS1 pins 2-3 (63.0, −49.5/−50.5); 3.50 mm everywhere else |
| LASER-LOGIC | 0.94 mm at PS2 pins 2-3 (110.7, −49.5/−50.5); 3.50 mm everywhere else |
| HEAD-LASER | 3.50 mm (71.25 → 74.75) |
| FIELD-LASER | 3.50 mm (113.0 → 116.5) |
| FIELD-LOGIC | 3.50 mm (140.5 → 144.0) |
| FIELD-HEAD | 45.25 mm |

  Inside U32's pin zone, the gap is 3.0 mm on F_Cu (its own SOIC-8 pad rows) and 3.39 mm on In2_Cu (47.66,
  −48.39/−51.78).
- **Barriers between layers** (all six layer pairs):
  - No LOGIC, HEAD, LASER or FIELD copper overlaps another domain's copper on any other layer.
  - The smallest XY distance is 3.50 mm, except 0.94 mm at the PS1/PS2 through-hole pins.
  - So the unspecified stackup doesn't affect these four barriers. It only matters for the CHASSIS overlaps above.
- **Manufacturing against JLC's 4-layer limits** (page read on 2026-12-23):

| Item | Measured | JLC limit |
|---|---|---|
| Minimum trace | 0.20 mm | 0.09 mm |
| Minimum gap between different nets | 0.150 mm on F_Cu (L_CS/L_SCLK at (94.8, −64.65)); 0.152 mm on In2_Cu and B_Cu | 0.09 mm |
| Thin copper | none narrower than 0.15 mm | |
| Smallest via | 0.30 mm hole, 0.60 mm pad | 0.15 mm / 0.25 mm |
| Annular ring | 0.15 mm on vias; ≥ 0.30 mm on component holes | |
| Via-to-via hole gap | 0.264 mm | 0.2 mm |
| Pad-to-pad hole gap | 0.55 mm | 0.45 mm |
| Hole edge to other copper | 0.284 mm | 0.2 mm |
| Copper to board edge | 0.65 mm | 0.2 mm |

  A same-net `GND` sliver of 0.134 mm at (90.48, −32.24) is cosmetic.

## Files

- `run_all.sh` reruns every step.
- `parse_gerbers.py`, `parse_pcb.py`, `connectivity.py`, `barrier.py`, `mfg.py`, `via_in_pad.py`, `controls.py`,
  `raster_crosscheck.py`, `plot.py`.
- `connectivity.json`, `barrier.json` (full tables for each layer pair), `mfg.json`, `via_in_pad.json`,
  `raster_crosscheck.json`, `controls.json`.
- `netlist_summary.png`: the four layers colored by domain, with the minimum gaps marked.
