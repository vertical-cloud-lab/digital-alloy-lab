# Board checks: Rev A, Round 2, Round 4

Written by `make_table.py` from each board's `summary.json` (`run_checks.sh`). Rows, sources and directions: `README.md`.
The last column compares Round 4 with round 2: **worse than round 2**, better, NOT RUN (a check could not run), or n/a
(nothing to judge on one of the two boards); empty where the two are equal or the row is only for reference.

| | Rev A | Round 2 | Round 4 |
|---|---|---|---|
| Board file | `scan-controller.kicad_pcb` (sha256 `b0b17a3a06551484…`) | `round2.kicad_pcb` (sha256 `5eb25e9adbaefc90…`) | `scan-controller.kicad_pcb` (sha256 `dee7a5f9a176583c…`) |
| Rule file | `scan-controller.kicad_dru` | `round2.kicad_dru` | `scan-controller.kicad_dru` |
| `design.py` of the source dir | sha256 `cbbd122350e91ebb…` | sha256 `cbbd122350e91ebb…` | sha256 `5555eeec9cfdd2ec…` |
| Parts and nets in the schematic netlist | 226 parts, 164 nets | 226 parts, 164 nets | 227 parts, 164 nets |
| Checks that did not run (first key of each block in `summary.json`) | none | none | none |
| Rows that do not apply | none | none | order_filed_passed: the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/); cpl_filed_two_pad_parts_checked: the source folder files no out/jlc/ placement file |
| Time for all steps | 420 s | 427 s | 253 s |


## 1. KiCad DRC with schematic parity (`kicad-cli pcb drc --schematic-parity --all-track-errors --severity-all`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Errors | 199 (199 hole_clearance) | 0 | 0 |  |
| Unconnected items | 0 | 0 | 0 |  |
| Schematic parity differences | 0 | 0 | 0 |  |
| Warnings | 93 (81 silk_over_copper, 12 silk_edge_clearance) | 100 (85 silk_over_copper, 12 silk_edge_clearance, 2 copper_sliver, 1 track_dangling) | 22 (11 silk_edge_clearance, 8 silk_over_copper, 2 copper_sliver, 1 track_dangling) | better |

## 2. Netlist rebuilt from freshly plotted Gerbers, against a netlist exported from the schematic

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Nets in the schematic netlist | 164 | 164 | 164 |  |
| Pins in the schematic netlist | 683 | 683 | 685 |  |
| Vector way (`gerber_netlist.py`): shorts | 0 | 0 | 0 |  |
| Vector way: opens | 0 | 0 | 0 |  |
| Vector way: pins missing, board net against copper, plated holes on no copper | 0 | 0 | 0 |  |
| Bitmap way (`raster_netlist.py`, gerbv at 20 µm): shorts | 0 | 0 | 0 |  |
| Bitmap way: opens | 0 | 0 | 0 |  |
| Bitmap way: pins not found, pads with no copper | 0 | 0 | 0 |  |

## 3. Order gate (`export.py`, `assembly_checks.py` from the board's source folder, on a scratch copy)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| The BOM and placement file filed in the source folder's `out/jlc/`, against this board (`export.py check`): gate passed | yes | yes (scratch copy patched with 01-u50-part-number.patch, 02-order-gate-bare-test-pads.patch; refused on paste with the source folder's overrides as they are) | n/a: the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/) | n/a |
| ... checks failing with no override | 0 | 0 | n/a: the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/) | n/a |
| ... checks failing, overridden | 1 (via_in_smd_pad (count 291, at most 291)) | 1 (paste (count 2, at most 2)) | n/a: the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/) | n/a |
| ... checks that warn (count of items in brackets) | 7 (cpl_landing (0), jlc_body_collision (0), paste (0), tht_smd_spacing (19), board_edge (0), fiducials (1), silk_on_pads (120)) | 6 (cpl_landing (0), jlc_body_collision (0), tht_smd_spacing (19), board_edge (0), fiducials (1), silk_on_pads (127)) | n/a: the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/) |  |
| This board's own order files (`export.py gerbers jlc`: the record in the source folder's `order/`, else exported in scratch): gate passed | yes (exported in scratch by this run (export.py gerbers jlc --dest)) | yes (exported in scratch by this run (export.py gerbers jlc --dest); scratch copy patched with 01-u50-part-number.patch, 02-order-gate-bare-test-pads.patch; refused on paste with the source folder's overrides as they are) | yes (the source folder's order/jlc/ record, written 2026-12-25T13:27:13Z by export.py (not exported again)) |  |
| ... checks failing with no override | 0 | 0 | 0 |  |
| ... checks failing, overridden | 1 (via_in_smd_pad (count 291, at most 291)) | 1 (paste (count 2, at most 2)) | 1 (paste (count 2, at most 2)) |  |
| ... checks that warn (count of items in brackets) | 7 (cpl_landing (0), jlc_body_collision (0), paste (0), tht_smd_spacing (19), board_edge (0), fiducials (1), silk_on_pads (120)) | 6 (cpl_landing (0), jlc_body_collision (0), tht_smd_spacing (19), board_edge (0), fiducials (1), silk_on_pads (127)) | 6 (cpl_landing (0), jlc_body_collision (0), tht_smd_spacing (19), board_edge (0), fiducials (1), silk_on_pads (39)) |  |
| The order's Gerber zip against a fresh plot of this board (`zip_vs_fresh_plot.sh`): differing lines | 0 (14 files compared; the test does not plot: scan-controller-NPTH-drl_map.gbr, scan-controller-PTH-drl_map.gbr) | 0 (14 files compared; the test does not plot: scan-controller-NPTH-drl_map.gbr, scan-controller-PTH-drl_map.gbr) | 0 (14 files compared; the test does not plot: scan-controller-NPTH-drl_map.gbr, scan-controller-PTH-drl_map.gbr) |  |

## 4. Placement gate (`placement_check.py` with `rules/scan-controller.json`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Exit code (0 passes, 1 fails, 2 a rule could not be evaluated) | 1 | 1 | 0 | better |
| Failing checks rated must | 0 | 0 | 0 |  |
| Failing checks rated should | 7 (U1-COUT-C4, U1-COUT-C5, U1-COUT-return, R1-sense, auto:serves:C4, auto:serves:C5, auto:inductor:L1:+5V) | 7 (U1-COUT-C4, U1-COUT-C5, U1-COUT-return, R1-sense, auto:serves:C4, auto:serves:C5, auto:inductor:L1:+5V) | 0 | better |
| Failing checks rated later (never fail the gate) | 49 | 50 | 50 |  |
| Rules that could not be evaluated | 0 | 0 | 0 |  |
| With round 2's report as baseline: exit code | 1 | 1 | 0 | better |
| With the baseline: checks raised to should | 0 | 0 | 0 |  |

## 5. Isolation distances (`through_board.py`, `creepage.py`, `copper_checks.py`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Copper of one domain over another's, seen through the board | 0 mm² | 0 mm² | 0 mm² |  |
| Smallest gap, any copper with pads, per domain pair (from the Gerbers) | 0.94 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 0.94; LASER-LOGIC 0.94) | 0.94 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 0.94; LASER-LOGIC 0.94) | 0.94 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 0.94; LASER-LOGIC 0.94) |  |
| Smallest gap, tracks, vias and pours without pads, per domain pair (board file, any two layers) | 2.827 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 2.827; LASER-LOGIC 2.827) | 2.827 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 2.827; LASER-LOGIC 2.827) | 2.827 mm (FIELD-HEAD 45.25; FIELD-LASER 3.5; FIELD-LOGIC 3.5; HEAD-LASER 3.5; HEAD-LOGIC 2.827; LASER-LOGIC 2.827) |  |
| Exceptions: parts whose own pads bridge a barrier at under 3.5 mm | 3 (PS1 0.94, PS2 0.94, U32 3.0) | 3 (PS1 0.94, PS2 0.94, U32 3.0) | 3 (PS1 0.94, PS2 0.94, U32 3.0) |  |
| Exceptions: runs of track, via or pour in a barrier band outside any pad | 1 (+5V track on In2.Cu, x 47.4 to 52.4: 0.14 mm into the band (LOGIC \| HEAD, LASER, FIELD), 0.39 mm2 outside pads, 3.36 mm from the other domain's tracks, vias and pours) | 1 (+5V track on In2.Cu, x 47.4 to 52.4: 0.14 mm into the band (LOGIC \| HEAD, LASER, FIELD), 0.39 mm2 outside pads, 3.36 mm from the other domain's tracks, vias and pours) | 1 (+5V track on In2.Cu, x 47.4 to 52.4: 0.14 mm into the band (LOGIC \| HEAD, LASER, FIELD), 0.39 mm2 outside pads, 3.36 mm from the other domain's tracks, vias and pours) |  |
| Close spots under 3.49 mm between two domains' tracks, vias and pours (all at the exceptions above) | 18 (12 GND_H pour \| +5V track, 4 GND_L pour \| +5V track, 2 H_STATUS track \| +5V track) | 18 (12 GND_H pour \| +5V track, 4 GND_L pour \| +5V track, 2 H_STATUS track \| +5V track) | 18 (12 GND_H pour \| +5V track, 4 GND_L pour \| +5V track, 2 H_STATUS track \| +5V track) |  |
| Nets with pads in two domains | 0 | 0 | 0 |  |
| Other parts across a barrier, pad gap (their own package) | 4.3 mm (U41 4.3, U42 4.3, U43 4.3, U44 4.3, U23 7.25, U31 7.25, U20 7.53, U21 7.53) | 4.3 mm (U41 4.3, U42 4.3, U43 4.3, U44 4.3, U23 7.25, U31 7.25, U20 7.53, U21 7.53) | 4.3 mm (U41 4.3, U42 4.3, U43 4.3, U44 4.3, U23 7.25, U31 7.25, U20 7.53, U21 7.53) |  |
| Parts from a domain to chassis, pad gap | 0.8 mm (R23 0.8, R37 0.8, C51 0.9, C32 1.8, J2 4.161) | 0.8 mm (R23 0.8, R37 0.8, C51 0.9, C32 1.8, J2 4.161) | 0.8 mm (R23 0.8, R37 0.8, C51 0.9, C32 1.8, J2 4.161) |  |

## 6. Buck converter as routed (`sim_buck.py`; the layout review's ngspice rail model with this board's copper; `rail_path.py`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| `sim_buck.py`: ripple at L1 | 52.2 mV | 49.2 mV | 7.4 mV | better |
| `sim_buck.py`: at L1 with the switching edges | 590 mV | 543 mV | 118 mV | better |
| `sim_buck.py`: ripple at PS1 | 5.2 mV | 5.2 mV | 0.8 mV | better |
| `sim_buck.py`: ripple at PS2 | 7.3 mV | 7.3 mV | 1 mV | better |
| `sim_buck.py`: ripple on VSYS | 5.5 mV | 5.4 mV | 1.1 mV | better |
| `sim_buck.py`: stable as routed (no short or long period, jitter under 1 %) | yes (423.0 kHz, jitter 0.02 %; all six cases stable: yes) | yes (423.0 kHz, jitter 0.02 %; all six cases stable: yes) | yes (419.0 kHz, jitter 0.02 %; all six cases stable: yes) |  |
| ngspice rail model: ripple at L1 | 32.8 mV (C4 and C5 beyond C33 and C18: ladder L1 - C33 - C18 - C4/C5) | 32.3 mV (C4 and C5 beyond C33 and C18: ladder L1 - C33 - C18 - C4/C5) | 4.3 mV (C4 and C5 between L1 and C33: L1 - C4 - C5 - D3, then the ladder to C33 and C18) | better |
| ngspice rail model: ripple at PS1's node | 8.2 mV | 8.3 mV | 1.9 mV | better |
| ngspice rail model: ripple at PS2's node | 10.3 mV | 10.3 mV | 1.9 mV | better |
| ngspice rail model: ripple on VSYS | 5.4 mV | 5.4 mV | 1.5 mV | better |
| ngspice rail model: period jitter | 0.08 % (419.7 kHz) | 0.1 % (419.6 kHz) | 0.09 % (415.7 kHz) | better |
| Copper from L1 to C4 | 170.9 mm | 172.9 mm | 3.9 mm | better |
| Copper from L1 to C5 | 176.3 mm | 178.3 mm | 6.1 mm | better |
| First capacitor of 1 µF or more along the rail from L1 | C33 (10uF) at 62.4 mm | C33 (10uF) at 62.4 mm | C4 (22uF) at 3.9 mm |  |

## 7. Crosstalk, ringing and the barrier (the repo's `sim/si/` model in a scratch copy)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Worst pair, share of its limit | 46.7 % (ETH_RST onto IN4) | 46.7 % (ETH_RST onto IN4) | 46.7 % (ETH_RST onto IN4) |  |
| Largest rise of any pair against rev A | reference | 2.3 points: GATE_REQ onto DAC_CS 5.5 → 7.8 %; DAC_CS onto GATE_REQ 5.5 → 7.8 %; H_Y onto H_X 0.4 → 2.6 %. Largest falls: DAC_SCLK onto IN1 3.7 → 0.0 %; DAC_MOSI onto DAC_SCLK 19.1 → 16.1 %. Pairs new 8, gone 14 | 2.3 points: GATE_REQ onto DAC_CS 5.5 → 7.8 %; DAC_CS onto GATE_REQ 5.5 → 7.8 %; H_Y onto H_X 0.4 → 2.6 %. Largest falls: DAC_SCLK onto IN1 3.7 → 0.0 %; DAC_MOSI onto DAC_SCLK 19.1 → 16.1 %. Pairs new 8, gone 14 |  |
| Largest rise of any pair against round 2 |  | reference | 0.0 points |  |
| Net pairs in the model | 154 | 148 | 148 |  |
| Ringing: largest overshoot at the default drive | 0.055 V (XY_SYNC) | 0.056 V (XY_SYNC) | 0.057 V (XY_SYNC) | **worse than round 2** |
| Ringing: largest overshoot at the strongest drive | 1.115 V (XY_Y) | 1.132 V (XY_CLK) | 1.132 V (XY_CLK) |  |
| Ringing: a line comes back across the input threshold | no | no | no |  |
| Longest of the modeled logic lines | 141.6 mm | 147.6 mm | 147.6 mm |  |
| Barrier model: copper in the bands other than pads | 0 | 0 | 0 |  |
| RS-422 pairs: largest skew | 67.1 ps | 84.2 ps | 84.2 ps |  |

## 8. Temperatures (the repo's `sim/thermal/` model in a scratch copy, part positions from this board)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Hottest point, typical load, die-cast box on a shelf, 25 °C air | 56.7 °C | 56.8 °C | 56.8 °C |  |
| Hottest point, typical load, 44 °C air | 74.9 °C | 74.9 °C | 75 °C | **worse than round 2** |
| Hottest point over all cases | 89.9 °C (1590D_shelf / max / 44C) | 90 °C (1590D_shelf / max / 44C) | 90.1 °C (1590D_shelf / max / 44C) | **worse than round 2** |
| Smallest part margin over all cases | -4.9 K (PS2 in 1590D_shelf / max / 44C) | -5 K (PS2 in 1590D_shelf / max / 44C) | -5.1 K (PS2 in 1590D_shelf / max / 44C) | **worse than round 2** |
| Largest difference from rev A over the cases | reference | 0.06 °C (+0.06 in 1590D_panel / max / 25C; 30 cases) | 0.18 °C (+0.18 in 1590D_painted_shelf / max / 25C; 30 cases) | **worse than round 2** |

## 9. Vias, JLCPCB's limits, corners, pours (the rest of `check_board.sh`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Vias | 343 | 351 | 354 |  |
| Via holes in or touching a pad (U1's thermal vias apart) | 289 | 0 | 0 |  |
| Via holes under printed paste | 287 (32 A1, 11 U23, 11 U31, 7 U32, 6 U37, 5 U1, 5 U57, 4 U11 and 144 more kinds) | 4 (4 U1) | 4 (4 U1) |  |
| Via holes under 0.20 mm from a pad | 308 (under 0.15: 297; under 0.10: 290) | 18 (under 0.15: 7; under 0.10: 0) | 0 (under 0.15: 0; under 0.10: 0) | better |
| Closest via hole to a pad | 0 mm (C32.1) | 0.102 mm (U41.4) | 0.232 mm (U53.2) | better |
| Vias with the ring within 0.20 mm of another net's pad (pads as boxes) | 28 | 47 | 31 | better |
| The same within 0.30 mm | 32 | 57 | 43 | better |
| Pairs of other-net vias with rings within 0.30 mm | 4 | 12 | 12 |  |
| Vias between a two-pad part's pads | 0 | 25 | 11 | better |
| Of them within 0.3 mm of the other net's pad | 0 | 11 (C10, C12, C18, C41, R11, R13, R16, R2, R5, R52, R63) | 1 (C12) | better |
| JLCPCB's table measured (`jlc_table.py`): rows under the limit | 0 | 0 | 0 |  |
| JLCPCB's table measured: rows under a recommended value | 1 (pth_annular_ring) | 1 (pth_annular_ring) | 1 (pth_annular_ring) |  |
| JLCPCB's limits as KiCad rules (`jlc_drc.py`): copper and drill hits | 0 | 0 | 0 |  |
| Vias within 0.35 mm of a pad opening (rules out "Plugged") | 329 | 285 | 284 | better |
| Sharp track corners no via or pad covers (`sharp_corners.py`) | 4 (3 F.Cu, 1 In2.Cu) | 67 (52 In2.Cu, 12 B.Cu, 3 F.Cu) | 72 (56 In2.Cu, 13 B.Cu, 3 F.Cu) | **worse than round 2** |
| Track pieces lying on top of another | 0 | 16 | 14 | better |
| KiCad's own track-angle rule: hits (each pair twice) | 12 | 146 | 164 | **worse than round 2** |
| Largest change in a pour's area when KiCad refills it (`refill_check.py`) | 0 mm² (0 of 16 pours change in area) | 0 mm² (0 of 16 pours change in area) | 0 mm² (0 of 16 pours change in area) |  |
| Pours with any vertex different after a refill (varies by one from run to run) | 0 (of 16) | 2 (of 16) | 0 (of 16) |  |

## 10. Mounting holes MH1 to MH4: from the 6.4 mm pad to copper of another net (`tools/mh_distance.py`; `mounting_holes.py`)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Nearest track, any hole, any layer | 0.327 mm (MH1 none within 3 mm; MH2 none within 3 mm; MH3 none within 3 mm; MH4 0.327 (F.Cu, XY_SYNC)) | 0.327 mm (MH1 none within 3 mm; MH2 2.080 (F.Cu, GND_H); MH3 2.311 (F.Cu, GND); MH4 0.327 (F.Cu, XY_SYNC)) | 0.596 mm (MH1 none within 3 mm; MH2 2.080 (F.Cu, GND_H); MH3 2.311 (F.Cu, GND); MH4 0.596 (In2.Cu, XY_Y)) | better |
| Nearest via, any hole, any layer | 1.951 mm (MH1 none within 3 mm; MH2 1.951 (B.Cu, GND_H); MH3 2.161 (B.Cu, GND); MH4 none within 3 mm) | 1.955 mm (MH1 none within 3 mm; MH2 1.955 (B.Cu, GND_H); MH3 2.515 (B.Cu, GND); MH4 2.673 (B.Cu, AUX1_RAW)) | 1.955 mm (MH1 none within 3 mm; MH2 1.955 (B.Cu, GND_H); MH3 2.515 (B.Cu, GND); MH4 2.673 (B.Cu, AUX1_RAW)) |  |
| Nearest pour, any hole, any layer | 0.3 mm (on F.Cu / In1.Cu / In2.Cu / B.Cu: MH1 0.300 / 0.300 / 0.300 / 0.300; MH2 0.300 / 0.300 / 0.300 / 0.300; MH3 0.300 / 0.300 / 0.300 / 0.300; MH4 0.300 / 0.300 / 0.300 / 0.300) | 0.3 mm (on F.Cu / In1.Cu / In2.Cu / B.Cu: MH1 0.300 / 0.300 / 0.300 / 0.300; MH2 0.300 / 0.300 / 0.300 / 0.300; MH3 0.300 / 0.300 / 0.300 / 0.300; MH4 0.300 / 0.300 / 0.300 / 0.300) | 0.5 mm (on F.Cu / In1.Cu / In2.Cu / B.Cu: MH1 1.000 / 0.500 / 0.500 / 1.000; MH2 1.000 / 0.500 / 0.500 / 1.000; MH3 1.000 / 0.500 / 0.500 / 1.000; MH4 1.000 / 0.500 / 0.500 / 1.000) | better |
| Tracks, vias and other parts' pads closer than 0.5 mm | 1 | 1 | 0 | better |
| Pours closer than 0.5 mm (4 holes × 4 layers) | 16 | 16 | 0 | better |
| Tracks, pads or vias under a 7 mm washer with 0.2 mm of play (`mounting_holes.py`) | 1 | 1 | 0 | better |

## 11. Silkscreen (`tools/silk_checks.py`, exact counts; KiCad's own tests and `test_repair.py` as second ways)

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Texts on the silkscreen | 248 (226 reference, 22 board text) | 248 (226 reference, 22 board text) | 297 (227 reference, 70 board text) |  |
| Texts under 1.0 mm high (JLCPCB's minimum) | 232 (smallest 0.8 mm) | 232 (smallest 0.8 mm) | 29 (smallest 0.7 mm) | better |
| Texts with a stroke under 0.15 mm (JLCPCB's minimum) | 232 (thinnest 0.12 mm) | 232 (thinnest 0.12 mm) | 0 (thinnest 0.15 mm) | better |
| KiCad's rule engine with `silkscreen-text.kicad_dru`: height hits, stroke hits (199 = 199 or more) | 398 (199, 199) | 398 (199, 199) | 29 (29, 0) | better |
| Texts whose box overlaps another text's box | 62 (reference texts among themselves: 48 (`test_repair.py`: 48)) | 62 (reference texts among themselves: 48 (`test_repair.py`: 48)) | 94 (reference texts among themselves: 35 (`test_repair.py`: 35)) | **worse than round 2** |
| Texts whose strokes touch another text's strokes | 37 (reference texts among themselves: 28 (KiCad: 28)) | 37 (reference texts among themselves: 28 (KiCad: 28)) | 0 (reference texts among themselves: 0 (KiCad: 0)) | better |
| Texts whose strokes cross a silkscreen outline | 55 (72 text and outline pairs) | 55 (72 text and outline pairs) | 0 (0 text and outline pairs) | better |
| KiCad's silkscreen-overlap test switched on: hits | 119 (73 outline or other shape against reference text, 27 outline or other shape against outline or other shape, 14 reference text against reference text, 5 other text against reference text) | 119 (73 outline or other shape against reference text, 27 outline or other shape against outline or other shape, 14 reference text against reference text, 5 other text against reference text) | 27 (27 outline or other shape against outline or other shape) | better |
| Texts partly in a solder-mask opening (clipped in the plot) | 77 (more than 15 % of the text clipped: 13; more than half: 0) | 77 (more than 15 % of the text clipped: 13; more than half: 0) | 0 (more than 15 % of the text clipped: 0; more than half: 0) | better |
| Silkscreen strokes (outlines, marks) clipped by a solder-mask opening | 4 (6.908 mm² of silkscreen clipped in all) | 8 (6.93 mm² of silkscreen clipped in all) | 8 (2.466 mm² of silkscreen clipped in all) |  |
| Texts and strokes clipped, together | 81 (KiCad's own list (silk_over_copper): 81; the same items: yes) | 85 (KiCad's own list (silk_over_copper): 85; the same items: yes) | 8 (KiCad's own list (silk_over_copper): 8; the same items: yes) | better |
| Silkscreen items within 0.15 mm of a pad opening or hole (`assembly_checks.py`) | 120 (texts within 0.15 mm: 89; strokes: 36 (`tools/silk_checks.py`)) | 127 (texts within 0.15 mm: 89; strokes: 43 (`tools/silk_checks.py`)) | 39 (texts within 0.15 mm: 0; strokes: 43 (`tools/silk_checks.py`)) | better |
| Reference texts with 15 to 50 % of their box within 0.15 mm of pads (`test_repair.py`) | 57 (more than half: 0) | 57 (more than half: 0) | 0 (more than half: 0) | better |
| Reference texts more than a fifth inside another part's courtyard (`test_repair.py`) | 91 | 91 | 9 | better |
| Part references printed more than 1.0 mm from their own part (strokes to pads and fab outline; test points apart) | 0 (of 202 printed; nearer to another part: 0; farthest 0.926 mm) | 0 (of 202 printed; nearer to another part: 0; farthest 0.926 mm) | 0 (of 203 printed; nearer to another part: 0; farthest 0.937 mm) |  |
| Test points with any label in a 4 by 3 mm window around them (`test_repair.py`; it does not read the label) | 0 (of 24) | 0 (of 24) | 22 (of 24) | better |
| Test points with their own name beside them: within 2 mm of the pad, no other label nearer, no other test point nearer to the label (`tools/silk_checks.py`) | 0 (of 24; no label with its name: TP1 +24V, TP2 +5V, TP3 GND, TP10 XY_CLK and 20 more) | 0 (of 24; no label with its name: TP1 +24V, TP2 +5V, TP3 GND, TP10 XY_CLK and 20 more) | 24 (of 24) | better |
| Test points with another label beside them, nearer than their own name | 2 (TP30 +3V3_H: "XY2-100 to the hurrySCAN 25" at 1.00 mm (its own name nowhere), TP44 GATE_OUT: "GATE DRIVER" at 1.67 mm (its own name nowhere)) | 2 (TP30 +3V3_H: "XY2-100 to the hurrySCAN 25" at 1.00 mm (its own name nowhere), TP44 GATE_OUT: "GATE DRIVER" at 1.67 mm (its own name nowhere)) | 1 (TP43 AOUT: "2" at 0.68 mm (its own name at 0.69 mm)) | better |

## 12. Courtyards, capacitor ratings, placement file against paste

| Check | Rev A | Round 2 | Round 4 | Round 4 against round 2 |
|---|---|---|---|---|
| Courtyards that overlap (`courtyards.py`) | 0 | 0 | 0 |  |
| Footprints with no courtyard | 0 | 0 | 0 |  |
| Fitted capacitors rated under twice their voltage (`cap_ratings.py`) | 0 (of 61; lowest 2.08) | 0 (of 61; lowest 2.08) | 0 (of 61; lowest 2.08) |  |
| Fitted capacitors with no rating found | 0 | 0 | 0 |  |
| Fitted capacitors the stock table does not describe (value or part number changed) | 0 | 0 | 0 |  |
| Two-pad parts whose placement point is off the middle of their paste openings (`cpl_vs_paste.py`), the placement file filed in `out/jlc/` | 0 (of 138 checked) | 0 (of 138 checked) | n/a: the source folder files no out/jlc/ placement file | n/a |
| The same, this board's own placement file | 0 (of 138 checked) | 0 (of 138 checked) | 0 (of 138 checked) |  |

## Rows where Round 4 is worse than round 2

- Ringing: largest overshoot at the default drive
- Hottest point, typical load, 44 °C air
- Hottest point over all cases
- Smallest part margin over all cases
- Largest difference from rev A over the cases
- Sharp track corners no via or pad covers (`sharp_corners.py`)
- KiCad's own track-angle rule: hits (each pair twice)
- Texts whose box overlaps another text's box

43 rows better than round 2, 8 worse, 0 with a check that did not run.
