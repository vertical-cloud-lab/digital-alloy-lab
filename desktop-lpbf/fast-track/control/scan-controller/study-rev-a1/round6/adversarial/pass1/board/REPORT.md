# Round 6, adversarial pass 1: board and order files

0 must-fix, 0 should-fix, 7 later.

A fresh reviewer who did not build the board, 07:00 to 07:25 UTC, Dec 26. Board `round6/scan-controller.kicad_pcb` (sha256 `462ec171…`) against round 4's (`bd74dd59…`), with the order files in `round6/order/`. The circuit and the bench test are covered by the second reviewer. Paths are relative to `round6/` unless they start with `S/` (the study folder). Scripts are in this folder and run with `/usr/bin/python3` (KiCad 9.0.8 `pcbnew`); their outputs are in `results/`. Where the earlier, cut-off helper's results (`../results/`) are used, it says so, and I checked them against my own runs first.

(The reviewer could not write this file itself: the harness does not let a helper write report files. The parent session saved the report text from its final message, unchanged apart from this note.)

Nothing found would make the board fail, hurt someone, damage the laser or scan head, or get it refused by JLCPCB. Two of the later items (L1, L2) come from round 6 reversing the gate polarity. A short to a supply rail on `GATE_IN`, `GATE_ISO_OUT` or `GATE_L` now holds that channel on, where on round 4's `NGATE` it held it off.

## Findings

### L1. Two adjacent-pin bridges at U20 hold the gate channel on (later)
- **Where:** U20 pins 1 and 2 (`GATE_IN` at (103.805, 44.675), `+3V3` at (102.535, 44.675)), and pins 7 and 8 (`GATE_ISO_OUT` at (102.535, 55.325), `+12V_L` at (103.805, 55.325)).
- **What goes wrong:** a solder bridge on either pair drives U20's output high or holds it there, so `GATE_L` reads "on" at U27 pin 3 whatever `GATE_FINAL` does. The gate then depends on `NARM` (U21) alone.
  - This comes with TI's pinout: IN sits beside VCCI, and OUT beside VDD.
  - Round 4's 6N137 had one such pair, pins 5–6 (`GND_L`/`NGATE`), at 2.54 mm pitch. Round 6 has two, at 1.27 mm pitch.
- **How checked:** `u20_area.py` gives a 0.67 mm gap for both pairs. `pad_to_mask_clearance` is 0, so the mask web is 0.67 mm too, and JLCPCB's optical inspection covers it. The nets are from the board file and agree with `design.py`.
- **How sure:** the geometry is verified. The effect is from reading the nets: U27 is on only with IN+ high and IN- low.
- **Smallest fix:** none on the board. Before a laser is connected:
  - The bench test should show `GATE_ISO_OUT` (R31 pad 2) and `GATE_L` (R31 pad 1) low with `GATE_FINAL` low and both rails up.
  - Inspect U20 pins 1–2 and 7–8 under magnification.
  - None of the three new gate nets has a test point; R31's pads are the places to probe.

### L2. `GATE_L` now 0.26 mm from a `+5V_L` track (later)
- **Where:** R31 pad 1 (`GATE_L`, at (100.13, 59.09)) and the `+5V_L` track (99.391, 59.950)–(101.018, 59.950), 0.4 mm wide, on F.Cu. Also the new `GATE_L` via (98.95, 58.25), 0.397 mm from C47 pad 1 (`+5V_L`).
- **What goes wrong:** in round 4 this pad was itself `+5V_L` (R31 was the pull-up). Now a short holds U27 IN+ at 5 V, so the gate channel stays on (U27 needs only 2.4 V).
- **How checked:** `gate_rail_gaps.py` on both boards (`results/gate_rail_round*.txt`). The earlier helper's `proximity.json` gives the same 0.26 mm. The track is under mask, and DRC passes (0.15 mm minimum).
- **How sure:** the geometry is verified; the chance of a bridge is low, since it needs a mask defect as well.
- **Smallest fix:** none needed. If the area is touched again, move that `+5V_L` segment about 0.2 mm down, off R31's pad.

### L3. Copper under U20, against TI's layout guideline (later)
- **Where:** under U20's body:
  - the LOGIC pour, the `+5V` track at y 47.852 on F.Cu, and the GND via (100.2, 46.2);
  - the LASER pour and the `GND_L` via (100.63, 53.55).
- **What goes wrong:** SLUSDV5B section 11.1.3 says to keep copper out from under the driver. Here the isolation at U20 is the 3.5 mm band, not the package's 8.5 mm. Round 4 did the same under its 6N137. This matters only if someone relies on U20's 5 kV rating.
- **How checked:** `gap_under_u20.py` on the strip x 98.7–105.1. The smallest LOGIC-to-LASER gap by layer:
  - F.Cu: 3.698 mm
  - In1.Cu: 3.500 mm
  - In2.Cu: 3.929 mm
  - B.Cu: 3.500 mm

  U20's pad rows are 8.85 mm apart.
- **How sure:** verified.
- **Smallest fix:** none for the board's 3.5 mm design. For more, pull both pours back from under the body.

### L4. D5's reference text moved and now sits nearer two other parts (later)
- **Where:** the D5 reference text moved from (101.86, 43.18) at 0.8 mm high to (99.15, 40.06) at 1.0 mm high. It is the only board difference that `ROUND6_CHANGES` does not list. The order form ("prints five references again") and `layout/build_log.json` mention it.
- **What goes wrong:** the text is 0.575 mm from D5 but 0.351 mm from R15 and 0.476 mm from C72. The build log notes this too.
  - Also, the C82 and PS2 reference text boxes now overlap, though their strokes don't touch. This is the only new overlapping pair (`textbox.py`), and it is the table's "worse than round 4" text-box row.
- **How checked:** the earlier helper's `silk_probe_r6.json` (`nearer_to_another_part` is true), a drawing of the order Gerbers (`results/u20_top.png` via `render.sh`), and `textbox.py`.
- **How sure:** verified; it only affects reading the board.
- **Smallest fix:** move the D5 text about 0.3 mm toward D5, or leave it.

### L5. Round 4 and round 6 carry the same marking (later)
- **Where:** the board texts "FT-1 SCAN CONTROLLER   rev A1" and "issue 551   BYU Vertical Cloud Lab   2026-12" are identical on both boards. Their gate circuits and bench procedures differ.
- **What goes wrong:** a bare board doesn't say which round it is. Assembled, only U20's package and the empty Q2 site tell them apart. This matters only if both rounds are ever built.
- **How checked:** `grep '(gr_text'` on both boards.
- **Smallest fix:** add a short suffix such as "r6" to the rev text, or accept it if only one round is ordered.

### L6. `NARM` via 0.154 mm from TP40, the +12V_L bench feed point (later; unchanged since round 4)
- **Where:** the `NARM` via at (82.694, 74.740) and TP40's pad (`+12V_L`), on F.Cu. The via is within 0.35 mm of a pad opening, so it gets mask only.
- **What goes wrong:** round 4's bring-up solders a +12V_L feed wire to TP40. A bridge to this via puts 12 V on `NARM`.
  - For the gate that is the safe direction (disarmed).
  - It does put 12 V on U21's output. That is above the 6N137's 7 V absolute maximum as I recall it; I did not re-read the data sheet.
  - It also puts 12 V on U27's IN-. In round 6 `NARM` goes straight to U27 IN-; in round 4 it drove Q2's gate.
- **How checked:** `gate_rail_gaps.py <board> NARM +12V_L` gives 0.154 mm on both boards.
- **How sure:** the geometry is verified; the rating is from memory.
- **Smallest fix:** a note in the bench text to solder at TP40's far side. Move the via in a later round.

### L7. The order form's assembly table doesn't name U20 (later)
- **Where:** `order/ORDER-FORM.md`, the "Placement preview" and "Confirm Parts Placement" rows. They name D3, C5, C1, D5, D6 and D9, but not U20, the one new footprint. U20 appears only in the "Not on the form" JLCDFM bullet.
- **Smallest fix:** add to the "Placement preview" row: "U20: pin 1 at the top right, under the triangle; JLCPCB's footprint at 180°".

## Checked and found fine

### 1. The board differs from round 4 only where intended
- **Footprints:**
  - Q2 is gone; C81, C82 and R39 are new.
  - R12, R31 and R33 changed value, LCSC number and pad nets; R12 also moved 0.25 mm in y.
  - U20 has its new footprint at the same position.
  - U27 changed pad nets only; D5 changed only its reference text (L4).
  - Sources: the earlier helper's `board_diff.json`, checked against my `u20_area.py` and `track_diff.py`.
- **Tracks and vias:** 42 items exist only in round 4 (35 tracks, 7 vias) and 59 only in round 6 (51 tracks, 8 vias). All are on gate-chain or local supply nets, and none lies outside the U20 area or the route to U27 (`track_diff.py`).
- **Everything else on the board:**
  - Zones: only the fills changed.
  - Unchanged: the 144 drawings, the 15 rule areas, the `.kicad_pro` board section and the `.kicad_dru`.
  - The drill files differ by exactly the via list.
- **Gerbers:** the earlier helper's pixel diff puts the changes in the same areas. There are also scattered 1–3 pixel (25 µm) specks on F.Cu that I did not trace one by one; I suspect zone-refill round-off.
- **Placement file:** every row except Q2, C81, C82, R39 and R12 is byte-identical to round 4's, U20's included.
- **Round 4's folder:** no change since `83a799c9` (`git diff --stat`), and the working tree is clean.

### 2. U20's footprint against the data sheet
- **Data sheet:** SLUSDV5B (Rev. B, April 2020) downloaded and read with `pdftotext`.
- **Footprint:** KiCad's stock `SOIC-8_7.5x5.85mm_P1.27mm`, unmodified. Pads are 1.8 × 0.6 mm at x ±5.325 and y ±0.635 / ±1.905.
- **Against TI's land pattern** (same pads, 10.9 mm row pitch, 9.1 mm between rows):
  - KiCad's pads sit 0.125 mm further in on each side: 10.65 mm pitch, 8.85 mm between rows.
  - Against the 11.5 ± 0.25 mm lead span and 0.5–1.0 mm foot, that leaves at least 0.35 mm of toe and 0.2 mm of heel, which is acceptable.
- **Orientation and pins:** at -90°, pin 1 is at the top right, with pins 1–4 (IN, VCCI, VCCI, GND) facing LOGIC.
  - Pad nets: 1 `GATE_IN`, 2–3 `+3V3`, 4 `GND`, 5–6 `GND_L`, 7 `GATE_ISO_OUT`, 8 `+12V_L`.
  - These match the data sheet's pin table, `design.py`, and the custom symbol's pin names.
- **Silkscreen:** the pin-1 triangle is printed beside pad 1 (`results/u20_top.png`).

### 3. U20's placement row
- The row reads (101.900, -50.000), Top, 180, at the footprint origin.
- JLCPCB's footprint `SOIC-8_L7.5-W5.9-P1.27-LS11.5-BL-1` has pin 1 bottom left at 0°, which equals KiCad's at +90°. So 270 − 90 = 180, the same −90° correction as every other SOIC and the SMDIP on the board.
- `out/jlc_footprint_check/` fits it by pin number: residual 0.125 mm (the pitch difference), offset 0, next rotation 7.9 mm worse, and all 8 pin names agree.
- I did not fetch JLCPCB's footprint again.

### 4. Isolation
- **Domains** (`domain_regions.py`): no net has pads in two domains, and no round 6 copper lies outside its domain's region. The 18 pieces that stick out (PS1, PS2 and U32 pads, and the `+5V` tracks at PS1 and PS2) are identical on both boards.
- **Barrier band:** y 48.25–51.75 is empty on all four layers across U20's span (`u20_area.py`).
- **Gaps under U20:** as in L3. The earlier helper's `iso_r6.json` and the table's §5 agree.

### 5. New and moved parts (`u20_area.py`, `tracks_near.py`)
- **C81:** 5.0 mm of 0.3 mm track to pin 3 (6.3 mm to pin 2), and its ground 2.2 mm from pin 4. That is adequate for an input side drawing a few mA.
- **C82:** placed between PS2's `+12V_L` pin and U20, with 3.2 mm of 0.4 mm track to pin 8. Its return goes through vias (107.0, 55.36) and (100.63, 53.55).
- **Gaps:**
  - Pads at least 0.65 mm apart within a part and at least 0.725 mm between parts.
  - Copper of another net at least 0.26 mm from the changed parts.
  - Apart from L1 and L2, gate-net copper stays at least 0.40 mm from supply-rail copper (`GATE_IN` to the `+3V3` tracks, both under mask).
- **Routing:**
  - No acute angles at the new junctions.
  - No via in or touching a pad (`via_pad.py`).
  - DRC flags no new copper slivers: its two In2.Cu `copper_sliver` warnings have round 4's count and text (KiCad gives no position).
- **Crosstalk:**
  - `GATE_ISO_OUT` (3.8 mm long) has no signal net within 1 mm. `GATE_L` runs 0.36 mm from `DAC_OUT` on In2.
  - The table's 33.4 % "worse" row uses the model's default 2.5 ns edge. With `GATE_L`'s real 70 ns edge it is 0.9 % (`checks/README.md`; the earlier helper's rerun agrees).

### 6. DRC with schematic parity
- Command: `kicad-cli pcb drc --schematic-parity --severity-all`.
- Results: 0 errors, 0 unconnected items, 0 parity issues.
- 22 warnings: 11 silk_edge_clearance, 8 silk_over_copper, 2 copper_sliver, 1 track_dangling. They match round 4's by type and position (`results/drc_r4_vs_r6.json`).
- Courtyard overlap is switched on in the rule set.

### 7. Netlist rebuilt from the order zip's own Gerbers and drill files
- Against the schematic netlist, `S/review/layout/scripts/gerber_netlist.py` reports 0 shorts, 0 opens, 0 missing pins and 0 net disagreements.
- The 13 pads not in the schematic are the Pico's unnumbered pads, as before (`results/gerber_netlist_order_zip.json`).

### 8. Order zip
- Against a fresh plot (`S/review/layout/scripts/zip_vs_fresh_plot.sh`): 14 files with 0 differing lines. The script's total of 2 counts the two drill maps, which it does not plot.
- The zip's 16 files are byte-identical to `order/gerbers/`.
- `sha256sum -c SHA256SUMS`: 21 OK. The five hashes the form quotes (zip, BOM, placement file, board, `stock.csv`) match the files.

### 9. BOM and placement file (`order_vs_board.py`)
- **Counts:** 85 BOM rows, 192 placement rows and 192 BOM designators, each listed once.
- **Same set:** BOM, placement file and fitted board parts agree. U20, C81, C82 and R39 are present; Q2 is absent.
- **Part numbers:** every LCSC number equals `design.py`'s. There are 78 part numbers, and 13 rows share 6 of them.
- **Positions:** they equal the board's except 22 parts placed at JLCPCB's footprint origin. Nine of those are offset more than 0.2 mm, as listed in `out/jlc_footprint_check/SUMMARY.md`; all 22 are unchanged from round 4. All rows are Top.
- **Rotations:** the changed 0603 parts use a 0° correction.
- **Not fitted:** the DNP list (C12, C13, C51, C79, D24, J6, J7, U2, U37) matches the form, and none of these parts has paste.

### 10. The order form's statements
- **Vias:** 355 (351 of 0.3 mm, 4 of 0.4 mm). 280 are within 0.35 mm of a pad opening; `via_pad.py` reproduces both 280 and round 4's 284.
- **Counts:** 192 placement rows, all Top; 85 BOM rows.
- **Edge rails:** the board outline and edge parts are unchanged, so the rail sentence still holds.
- **Remark:** "No other via is in a surface-mount pad" holds (U1's thermal vias apart).
- **"Every setting is the same":** holds. Against round 4's form, only the counts, hashes, dates, the stock section, the JLCDFM bullet and the silkscreen sentence differ.
- **`stock.csv`:** 85 lines that match the BOM line for line.
  - U20 (C2878299): 130 in stock against a need of 5, flagged "under 200 pieces".
  - L1 (C83451): flagged as in round 4.

### 11. JLCPCB fit
- `result.json` shows no body collisions, near misses or bodies over pads, and U20's JLCPCB body sits inside its KiCad courtyard.
- The order checks match round 4's: one overridden fail (the Pico's TP2 and TP3, bare on purpose) and the same 6 warnings.

## Not done
- I did not fetch JLCPCB's or EasyEDA's footprint for C2878299 again, to avoid contacting a vendor. I relied on the cached fit and checked its rotation logic by hand.
- I did not rerun the raster (bitmap) netlist; the vector netlist ran on the order zip itself.
- I did not judge the circuit (dividers, lockout, bench gate); the second reviewer covers it.
