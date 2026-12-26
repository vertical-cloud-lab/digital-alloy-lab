"""Helper B's hand-entered facts: what was read from each maker's data sheet and compared with the board.

Labels used in the text: "ds" = read from the maker's data sheet (page given); "file" = measured on the board
file / board.json; "lcsc" / "easyeda" = the public record for that LCSC number fetched 2026-12-25; "calc" = my
arithmetic; "suspected" = not confirmed. Lengths in mm. Pad coordinates are in the footprint's own frame
(+x right, +y down, before rotation).

build_parts_json.py turns this into parts.json.
"""

META = {
    "helper": "B",
    "date_utc": "2026-12-25",
    "board_file": "round4/scan-controller.kicad_pcb",
    "bom": "round4/order/jlc/scan-controller-bom.csv",
    "cpl": "round4/order/jlc/scan-controller-cpl.csv",
    "labels": "ds = maker's data sheet (page given); file = measured on the board file; lcsc / easyeda = public "
              "record for the LCSC number; calc = calculated; suspected = not confirmed",
    "status": "items 1 to 8 done (diodes, LEDs, transistors, regulators, reference, analog and driver ICs, RS-422, "
              "logic, capacitor and resistor BOM lines). No class A finding. One class B finding, low on the B scale "
              "(B1: U30's output capacitor is a ceramic where the maker names a solid tantalum; it was C5 in my "
              "first pass). Class C notes C1-C4 and C6-C10 below; there is no C5 any more.",
    "sources": "LCSC product records (wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C>), JLCPCB part pages "
               "(jlcpcb.com/partdetail/<C>), and JLCPCB's library footprints and symbols from the JLCEDA/EasyEDA "
               "Official Library (https://lceda.cn/, https://easyeda.com; "
               "easyeda.com/api/products/<C>/components?version=6.4.19.5), all fetched 2026-12-25 and cached "
               "outside the repository. Data sheets are the PDFs LCSC links for each number, kept outside the "
               "repository (sha256 in each entry), plus MaxLinear's current SP3485 sheet for the package drawing.",
    "cross_checks": {
        "bom_vs_board": "85 BOM lines, 190 designators, 190 CPL rows: every BOM designator is on the board, fitted, "
                        "with the same footprint, LCSC number and value text; every CPL row is in the BOM (file; "
                        "scripts/bom_vs_board.py).",
        "my_placements": "All 166 fitted placements that carry one of my 60 LCSC numbers are on the top side, are "
                         "in the BOM with the same number and are in the CPL as 'Top'; the three unfitted ones "
                         "(D24, U2, U37) are in neither file (file).",
        "jlc_part_pages": "For all 60 LCSC numbers in my list the JLCPCB part page names the same maker, part "
                          "number and package as the LCSC record (scripts/jlc_page_parse.py); each entry carries "
                          "the page's values under 'jlc_page'.",
        "library_symbols": "For every IC, regulator and transistor in my list (Q1, Q2, U22, U30, U25, U24, U26, U27, "
                           "SP3485, and the six logic types) the pin names of JLCPCB's library symbol are the same "
                           "as the data-sheet pin map used here (easyeda), a second reading independent of mine. "
                           "For the two-pad diodes the symbols name pad 1 K (or C, or '-') and the footprints draw "
                           "'-' at pad 1, except C113958 whose symbol has only the numbers 1 and 2 (its footprint "
                           "is the same library footprint as C113957's, '-' at pad 1). The SM712 symbol is generic "
                           "(pin 3 'K', pins 1 and 2 'A1'). LEDs: see C2.",
        "cpl_landing": "Placing each JLCPCB library footprint at its CPL position and rotation puts every library "
                       "pad on the board pad of the same number: within 0.23 mm for 44 of the 51 semiconductor "
                       "placements and within 0.12 mm for all 115 fitted capacitors and resistors of my lines "
                       "(scripts/cpl_landing_b.py). The other 7 are explained: D5, D6, D9 (library pad 1 is the "
                       "anode and lands on the board's anode pad, see C2); Q2 and U25 (0.2 / 0.4 mm on one pad, "
                       "the library pads sit closer together than KiCad's; all three leads still on their own "
                       "pads); U30 (the library numbers the tab 4, KiCad numbers it 2; lead pads coincide); U22 "
                       "(the library draws lead 2 and the tab as one pad; leads coincide). The check assumes the "
                       "assembler puts the library footprint's origin at the CPL position.",
        "logic_inputs": "Every input pin of U10-U13 and U50-U57 is on a net with a driver or a pull resistor; none "
                        "floats (file; netpins).",
        "courtyard_cover": "For all 51 fitted semiconductor placements the footprint's courtyard (file) is larger "
                           "than the part's largest outline in the maker's drawing (ds: lead tip to lead tip by "
                           "body length, maxima) by 0.22 mm or more on every side (scripts/courtyard_body.py). "
                           "Smallest: SOT-23-5 / SOT-23-6, 0.22 mm along the body. Overlaps between neighboring "
                           "courtyards are a board-level check and were not done here.",
    },
}

# Findings: class A (would not work / assembler stops), B (works with a real risk), C (cosmetic / next revision).
FINDINGS = [
    {
        "id": "B1", "class": "B", "where": "U30 (AMS1117-3.3, C6186) with C20 (22 uF 25 V X5R ceramic, C12891) as its output capacitor",
        "what": "The AMS1117 sheet's 'Stability' paragraph (p. 4) reads: 'The circuit design used in the AMS1117 "
                "series requires the use of an output capacitor as part of the device frequency compensation. The "
                "addition of 22uF solid tantalum on the output will ensure stability for all operating "
                "conditions.' It gives no ESR range and names no other capacitor type. On +3V3_H the board has "
                "C20, a 22 uF X5R ceramic, and eight 100 nF ceramics (C23, C25-C31) and nothing else (file). A "
                "ceramic's ESR is a few milliohm to a few tens of milliohm (suspected, not read from a sheet), far "
                "below a tantalum's, so stability is not covered by the maker's statement. What could go wrong: "
                "ringing after load steps or a steady oscillation on +3V3_H, the supply of the five RS-422 "
                "transceivers and of the head side of U31 / U32 (suspected; nothing was measured). Many boards run "
                "this regulator with ceramic output capacitors without trouble; that is general experience, not "
                "evidence about this board.",
        "how_known": "ds p. 4 (AMS1117) + file (the parts on +3V3_H) + lcsc (C12891 is an X5R ceramic)",
        "second_check": "A second document, for the same regulator type from another maker: TI's LM1117 sheet "
                        "(https://www.ti.com/lit/ds/symlink/lm1117.pdf, p. 15, section 9.2.2.1.3 'Output "
                        "Capacitor') says the output capacitor 'must meet the required conditions for both minimum "
                        "amount of capacitance and equivalent series resistance (ESR)' and 'The ESR of the output "
                        "capacitor should range between 0.3 ohm to 22 ohm'. It agrees in kind: this regulator type "
                        "wants some ESR. It is not AMS's part, and AMS gives no number, so it does not prove that "
                        "the AMS1117 needs 0.3 ohm.",
        "fix": "No board change. Either order as is and look at +3V3_H (TP30) on a scope at bring-up, with the four "
               "drivers working into the terminated cable and again with the cable unplugged; if it rings or "
               "oscillates, replace C20 by hand with a 22 uF solid tantalum of 6.3 V or more in case A (EIA 3216), "
               "positive end on pad 1 (+3V3_H), which fits the 1206 pads. Or, to settle it before ordering, change "
               "C20's BOM line to such a tantalum: C20 then becomes a polarized part on an unpolarized footprint, "
               "so its direction must be checked by eye in JLCPCB's placement preview. I did not choose or check a "
               "tantalum part number.",
        "class_note": "Low on the B scale: I expect the board to work as it is. It was C5 in my first pass; raised "
                      "to B because the maker's stated stability condition is not met and TI's sheet for the same "
                      "regulator type sets an ESR floor.",
    },
    {
        "id": "C1", "class": "C", "where": "R44 / U44 / J4 pin 4 (notes on field.kicad_sch)",
        "what": "Stale notes: the sheet says 'J4: the four 24 V inputs' and 'R44 (4.7k) ... D44 lights', but the "
                "board has R44 = 470R (C114945, 1206), no D44, and another note says IN4 is a 3.3-5 V host heartbeat. "
                "24 V on J4 pin 4 would give about (24-1.2)/470 = 48 mA in U44's LED and about 1.1 W in R44 (calc; a "
                "1206 is rated 0.25 W). At 3.3-5 V it is 4.5-8 mA (calc), fine.",
        "how_known": "file (board values, nets) + schematic text; calc. The board itself is right: the silkscreen "
                     "prints '5 V max' above 'IN4' (file: text at x 132.31, y 80.39 / 82.89 on F.SilkS).",
        "fix": "Correct the two schematic notes at the next edit. Nothing to change on the board or the order.",
    },
    {
        "id": "C2", "class": "C", "where": "D5, D9 (C2286 red), D6 (C2287 yellow)",
        "what": "JLCPCB's library footprints for the red and yellow LEDs number the ANODE as pad 1 (the maker's own "
                "drawing also numbers 1 = +), while KiCad's pad 1 is the cathode. Placement is by position and "
                "rotation, and in all three library footprints the cathode is on the -x side at 0 deg, the same "
                "side as KiCad's pad 1, with CPL rotation = board rotation, so the parts land the right way round.",
        "how_known": "easyeda (pad positions and the +/- marks drawn on the library footprints); ds p. 2; file",
        "fix": "None needed; when checking JLCPCB's placement preview compare the cathode mark, not the pad number.",
    },
    {
        "id": "C3", "class": "C", "where": "D7, D60, D61, D62 (green C12624 on 3.3 V nets through 1k)",
        "what": "VF of KT-0603G is 2.5-3.0 V at 5 mA (ds p. 3), so through 1k from 3.3 V these run at 0.3-0.8 mA "
                "by that VF range (calc); VF is lower at such small currents, so the upper end is the more "
                "likely (suspected). Dim but visible: the part gives 175-360 mcd at 5 mA (ds p. 3).",
        "how_known": "ds + calc", "fix": "None needed; 470R would make them brighter.",
    },
    {
        "id": "C4", "class": "C", "where": "U22 (78L05, C347258, UMW, SOT-89): +12V_L to +5V_L",
        "what": "Load on +5V_L when armed with the gate on, from the loads' data sheets: U20 + U21 (6N137) 8.3 mA "
                "typ / 13 mA max each with the LED on (Lite-On DS70-2008-0035 Rev. D, sheet 7/19, VCC 5 V table); "
                "R31 + R32 pull-ups about 4.6 mA each (calc); U23's laser side 2.5-4.1 mA typ, 6.2 mA max up to "
                "1 Mbps (Chipanalog CA-IS374x v1.05 p. 10, IDDB); DAC, reference and D8 about 1.5 mA (calc). Total "
                "about 31 mA typ, 43 mA with every maximum (calc). In U22: (12.0 - 5) x 0.031 + 12 x 0.002 = 0.24 W "
                "typ; with +12V_L 10 % high and every maximum, 0.43 W (calc; +10 % is the top of the tolerance "
                "envelope at 10 % load in PS2's data sheet, p. 3 figure; PS2 is unregulated and not my part, and "
                "at this load it will sit lower). UMW's absolute-maximum table gives Pd = 400 mW for SOT-89 and a "
                "junction range of -20 to 120 C (ds p. 2), with no thermal resistance or mounting condition. The "
                "tab pad joins the F.Cu GND_L pour solid, without thermal spokes, and one GND_L via sits 1.2 mm "
                "from it (file), so the board cools it better than free air; I cannot put a number on the "
                "junction temperature because the sheet gives no thermal resistance. Class C because the typical "
                "figure is 60 % of the maker's limit and the tab is on copper; under the rule that the sum of all "
                "maxima must stay below the absolute maximum it would be a B.",
        "how_known": "ds (three sheets) + calc + file",
        "fix": "Nothing before ordering. At bring-up measure U22's case temperature after 10 minutes armed with the "
               "gate on. If it runs hot, R31 / R32 can go from 1k to 2.2k (6N137 pull-up range 330R to 4k, Lite-On "
               "sheet 5/19), which saves about 5 mA.",
    },
    {
        "id": "C6", "class": "C", "where": "R20 (120R 0603, C22787) across ST_P / ST_N",
        "what": "A 0603 is rated 100 mW (lcsc, JLCPCB page). R20 dissipates Vdiff^2 / 120: 33 mW at 2.0 V, 75 mW at "
                "3.0 V, 100 mW at 3.46 V (calc). The scan head's STATUS driver is not on this board and I do not "
                "know its swing (suspected: a 5 V RS-422 driver gives about 3 V into this load).",
        "how_known": "calc; the head's driver is unknown to me",
        "fix": "Nothing before ordering. If the head drives more than about 3 V differential, use an 0805 or 1206 "
               "at the next revision.",
    },
    {
        "id": "C7", "class": "C", "where": "CPL positions of U22, U30, Q2, U25 (and smaller shifts on the SOT-23 family)",
        "what": "The CPL moves these parts off the footprint origin: U22 by -0.72 mm in x, U30 by -0.18 mm, Q2 and "
                "U25 by +0.10 mm, D20-D25 by 0.06 mm, the SOT-23-5 parts by 0.03 mm (file). For U22 and U30 "
                "JLCPCB's library footprint has its origin away from the body center (by 0.62 mm and 0.10 mm, "
                "easyeda), so a shift is needed. With the shifts as they are, the library's body outline lands "
                "within 0.10 mm of the KiCad footprint's center for all 51 semiconductor placements (U22 -0.10, "
                "U30 -0.08, Q2 and U25 +0.10, the rest 0.06 or less), and for U22, U30, Q1, Q2, U25 and D20 I "
                "checked that every lead shape lands inside its pad (scripts/landing_body.py). For Q2 and U25 the "
                "0.10 mm is the shift itself: that library footprint is symmetric about its origin, so no shift "
                "was needed; it is harmless (leads stay on the pads with 0.18 mm or more to the pad end). All this "
                "holds if JLCPCB puts the library origin at the CPL position, which I cannot verify from outside.",
        "how_known": "file + easyeda (body and lead shapes of the library footprints) + calc",
        "fix": "Before confirming the order, look at U22 and U30 in JLCPCB's placement preview: body inside the "
               "outline, leads on the pads.",
    },
    {
        "id": "C8", "class": "C", "where": "C52, C60, C61, C62 (X7R timing capacitors) with U12, U51, U52; R60",
        "what": "Nexperia: tW = K x REXT x CEXT with K = 1 when CEXT > 10 nF (ds p. 10, note 3); at 10k / 0.1 uF tW "
                "is 1.0 ms typ, 1.05 ms max (ds p. 9). So U12 = 49.9k x 100 nF = 5.0 ms, U51 = 249k x 1 uF = 249 ms, "
                "U52 = 100k x 1 uF = 100 ms, or 100k x 4.3 uF = 430 ms with JP2 fitted (calc; the silkscreen says "
                "'T_MAX 430 ms'). The capacitors are X7R +/-10 % (lcsc), so each period is within about +/-10 % at "
                "room temperature and up to another +/-15 % over the X7R temperature range (dielectric class "
                "limit); they see at most 3.3 V on 50 V parts, so DC-bias loss is small (not read from a curve). "
                "R60 = 249k and C61 + C62 = 4.3 uF lie beyond the sheet's plotted curves (REXT up to 200k, CEXT up "
                "to 1 uF, Fig. 11-13); the sheet itself tests retrigger time with CEXT = 100 uF (p. 10).",
        "how_known": "ds + lcsc + calc",
        "fix": "Nothing before ordering. Measure the three periods at bring-up (TP21 DWELL_WIN, TP22 P2_OK). If "
               "T_MAX has to be tighter than about +/-15 %, trim R61 or use a film / C0G capacitor.",
    },
    {
        "id": "C9", "class": "C", "where": "BOM lines that share an LCSC number: C14663, C15850, C28323, C25804, C25803",
        "what": "Each of these numbers is on two BOM lines with different comments. In every pair the one part meets "
                "the stricter comment: C14663 is X7R 50 V ('100nF X7R'), C15850 is 25 V ('10uF 25V'), C28323 is "
                "50 V X7R ('1uF 25V'), C25804 and C25803 are +/-1 % ('10k 1%', '100k 1%') (lcsc + JLCPCB pages). "
                "How JLCPCB's BOM upload treats two lines with one number I could not check without signing in.",
        "how_known": "file + lcsc + JLCPCB part pages",
        "fix": "None needed. If the upload objects, merging each pair into one line is safe.",
    },
    {
        "id": "C10", "class": "C", "where": "R34 (100R 0603, C22775) between GATE_DRV_L and GATE_OUT",
        "what": "R34 carries the whole gate-output current. Its 100 mW rating is reached at 32 mA (calc). A short "
                "from GATE_OUT to GND_L while the gate is high puts up to 12 V across it, 1.4 W (calc), limited in "
                "practice by what PS2 can deliver (84 mA full load in the selection table of its data sheet; PS2 "
                "is not my part).",
        "how_known": "calc + PS2's data sheet p. 1",
        "fix": "Nothing before ordering. Keep the load on GATE_OUT below about 30 mA; a larger resistor size is a "
               "next-revision item.",
    },
]

NOT_CHECKED = [
    "Capacitor and resistor data sheets were not downloaded. Value, tolerance, voltage, dielectric, size and power "
    "come from the LCSC record, the JLCPCB part page and the maker's part-number code, which agree for all 35 lines. "
    "Capacitance against DC bias was not read from any curve: C34 (10 uF 25 V X5R at 12 V) and C4 / C5 / C20 (22 uF "
    "25 V X5R at 5 V / 3.3 V) will be well under their nominal values (suspected 30-70 % lower).",
    "How JLCPCB's line turns a CPL row into a placement. cpl_landing_b.py and landing_body.py assume the library "
    "footprint's origin goes to the CPL position, turned counter-clockwise by the CPL rotation.",
    "Stock: read from the public JLCPCB part pages' 'canPresaleNumber' at about 15:30 UTC on 2026-12-25 (assumed to "
    "be the quantity that can be ordered). Lowest: C2859595 501, C77273 1140, C524800 2733, C342695 3324, C705764 "
    "9528. LCSC's own record shows 0 for C23182 while JLCPCB's page shows 524484. Not checked in the order flow.",
    "LED cathode mark of the KENTO parts: one reading of one drawing (p. 2), no text. The placement direction does "
    "not rest on it (it rests on the library footprint's +/- marks and pin names), only the visual check does.",
    "UMW 78L05 pin 1 side in SOT-89: the outline drawing (p. 16) has no pin numbers. The order Output / GND / Input "
    "= 1 / 2 / 3 comes from the p. 1 sketch and block diagram and from JLCPCB's library symbol (1 OUT, 2 GND, 3 IN).",
    "SP3485 package drawing: the PDF LCSC links (Exar, 2012, 9 pages) has none. Read instead from MaxLinear's "
    "current sheet, https://www.maxlinear.com/ds/sp3485.pdf Rev. 2.0.2 p. 8 (NSOIC8, POD-00000108).",
    "Thermal resistance of U22 and U30 on this board. PS1 / PS2 are not my parts: from PS2's sheet I read only the "
    "tolerance envelope (p. 3 figure: +10 % at most at 10 % load, nominal input), which keeps +12V_L under about "
    "13.2 V, below U27's 18 V recommended maximum and D11's 15 V standoff (calc).",
    "Solder-mask webs and paste apertures of the 0.5 mm pitch parts (the board has pad_to_mask_clearance 0, file): "
    "not part of my list.",
    "Body heights: taken from the data sheets for the semiconductors (body_h_max). The tallest of my parts are C2 / "
    "C3 (2.5 mm nominal by Samsung's thickness code J in the part number, not read from a sheet) and D2 (2.50 mm "
    "max, ds). Not compared with any enclosure limit; I know of none.",
]

D_SMA_PADS = "board D_SMA: pads 2.5 x 1.8 at x = -2.0 / +2.0 (each spans |x| 0.75..3.25)"
D_SOD123_PADS = "board D_SOD-123: pads 0.9 x 1.2 at x = -1.65 / +1.65 (each spans |x| 1.20..2.10)"
SOT23_PADS = ("board SOT-23: pads 1.475 x 0.6; pads 1, 2 at x = -0.94, y = -0.95 / +0.95; pad 3 at x = +0.94, y = 0 "
              "(each spans |x| 0.20..1.68)")
TWO_PAD_K = ("KiCad footprint: pad 1 = K at -x (symbol pin 1 named K; silk box closed at -x; fab diode bar at "
             "x = -0.65) (file). JLCPCB library footprint: pad 1 = K at -x (easyeda). CPL rotation = board rotation (file).")

PARTS = {
    # ---------------------------------------------------------------- 1. diodes
    "C14996": {
        "refs": "D1", "design_meant": "SS210", "same_part": True,
        "datasheet_pages": "MDD 'SS22 THRU SS2200' Rev 2024A4: p. 1 outline 'DO-214AC/SMA' and 'Mechanical Data'; p. 3 'Suggested Pad Layout'",
        "pin_map": {"1": "K (cathode band) -> +24V", "2": "A -> +24V_F (F1 pin 2)"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.5, "body_w": 2.8, "body_h_max": 2.45,
        "notes": "100 V 2 A Schottky. 'Color band denotes cathode end' (ds p. 1). Direction right: series "
                 "reverse-polarity diode, anode on the fused input, cathode on the +24V rail. " + TWO_PAD_K +
                 " Outline (ds p. 1): body 3.80-4.50 x 2.30-2.80, overall 4.70-5.30, lead width 1.30-1.70, foot "
                 "0.75-1.55, height 1.85-2.45. Maker's pads 1.52 x 1.68 at 3.93 centers (ds p. 3). " + D_SMA_PADS +
                 ": lead tip at 2.35-2.65, 0.6 mm of pad beyond it; pad 0.1 mm wider than the widest lead (calc).",
    },
    "C135085": {
        "refs": "D2", "design_meant": "SMBJ58A-13-F", "same_part": True,
        "datasheet_pages": "Diodes Inc. DS19002 Rev. 20-2: p. 1 'Marking Information'; p. 3 'Electrical Characteristics'; p. 5 'Package Outline Dimensions' + note 11; p. 6 'Suggested Pad Layout'",
        "pin_map": {"1": "K (cathode band) -> +24V", "2": "A -> GND"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.57, "body_w": 3.94, "body_h_max": 2.5,
        "notes": "UNIDIRECTIONAL: plain 'A' part ('Add C for bi-directional', ds p. 3; lcsc 'Polarity = "
                 "Unidirectional'); 'Cathode Band for Uni-Directional Device' (ds p. 1). Cathode on +24V, anode on "
                 "GND: right for a TVS across the rail (it is after D1). VRWM 58 V, VBR 64.4-74.6 V at 1 mA, VC "
                 "93.6 V at 6.4 A, uni marking NG (ds p. 3). " + TWO_PAD_K + " Outline SMB (ds p. 5): body B "
                 "4.06-4.57 x A 3.30-3.94, overall E 5.00-5.59, lead width C 1.96-2.21, foot H 0.76-1.52, height J "
                 "2.00-2.50. Maker's pads X 2.50 x Y 2.30 at C 4.30 centers (ds p. 6); board D_SMB pads 2.5 x 2.3 at "
                 "4.30 centers: identical.",
    },
    "C8598": {
        "refs": "D3", "design_meant": "B5819W", "same_part": True,
        "datasheet_pages": "JCET 'B5817W-5819W' D, Mar 2015: p. 1 marking + ratings; p. 3 'SOD-123 Package Outline Dimensions' and 'Suggested Pad Layout'",
        "pin_map": {"1": "K (marking bar) -> VSYS (Pico pin 39)", "2": "A -> +5V"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 2.8, "body_w": 1.7, "body_h_max": 1.25,
        "notes": "40 V 1 A Schottky, marking SL, VF 0.6 V max at 1 A. 'The marking bar indicates the cathode' (ds "
                 "p. 1). Direction right: conducts from +5V into the Pico's VSYS and blocks USB power from "
                 "back-feeding +5V. " + TWO_PAD_K + " (the library symbol names pad 1 '-' and pad 2 '+'). Outline "
                 "(ds p. 3): body E 2.60-2.80 x D 1.50-1.70, overall E1 3.55-3.85, lead b 0.45-0.65, foot L1 "
                 "0.25-0.45, height A 1.05-1.25. Maker's pads 0.8 x 1.0 at 3.24 centers. " + D_SOD123_PADS +
                 "; lead tip at 1.78-1.93 (calc).",
    },
    "C113957": {
        "refs": "D10", "design_meant": "SMAJ12A", "same_part": True,
        "datasheet_pages": "MDD 'SMAJ5.0(C)A THRU SMAJ440(C)A' Rev 2025A6: p. 1 outline, 'Marking Code', 'Part Number Code'; p. 2 table",
        "pin_map": {"1": "K (cathode band) -> AOUT (J3 pin 3)", "2": "A -> GND_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.5, "body_w": 2.8, "body_h_max": 2.45,
        "notes": "UNIDIRECTIONAL (no C in the part number, ds p. 1 'Part Number Code'; lcsc 'Unidirectional'), "
                 "'Cathode Band (for Uni-directional products only)'. Cathode on the 0-10 V output, anode on GND_L: "
                 "right. VRWM 12 V, VBR 13.30-14.70 V, VC 19.9 V at 20.1 A, IR 1 uA, marking BE (ds p. 2). " +
                 TWO_PAD_K + " Outline as the SS210's SMA: overall 4.70-5.30, lead width 1.30-1.70, foot 0.75-1.55. " +
                 D_SMA_PADS + ".",
    },
    "C113958": {
        "refs": "D11", "design_meant": "SMAJ15A", "same_part": True,
        "datasheet_pages": "same PDF as C113957: p. 1, p. 2",
        "pin_map": {"1": "K (cathode band) -> GATE_OUT (J3 pin 1)", "2": "A -> GND_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.5, "body_w": 2.8, "body_h_max": 2.45,
        "notes": "UNIDIRECTIONAL. Cathode on the 0-12 V gate output (U27 runs from +12V_L), anode on GND_L: right. "
                 "VRWM 15 V, VBR 16.70-18.50 V, VC 24.4 V at 16.4 A, marking BM (ds p. 2). " + TWO_PAD_K +
                 " (the library symbol names its pins only '1' and '2'; pad 1 is at -x as for C113957, same library "
                 "footprint SMA_L4.4-W2.6-LS5.0-RD). " + D_SMA_PADS + ".",
    },
    "C81598": {
        "refs": "D51, D52, D53, D54", "design_meant": "1N4148W", "same_part": True,
        "datasheet_pages": "Semtech Electronics '1N4148W' Rev. 05 (20/09/2016): p. 1 'PINNING' + 'Simplified outline SOD-123 and symbol'; p. 3 'PACKAGE OUTLINE ... SOD-123'",
        "pin_map": {"1": "Cathode (band) -> FA1 / FA2 / FA3 / FL4", "2": "Anode -> 0V_F"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 2.7, "body_w": 1.65, "body_h_max": 1.15,
        "notes": "LCSC's brand 'ST(Semtech)' is Semtech Electronics Ltd. (not STMicroelectronics). Pin 1 = Cathode, "
                 "pin 2 = Anode (ds p. 1). Direction right: anti-parallel to the indicator LED + optocoupler LED "
                 "(D51-D53) or to the optocoupler LED alone (D54), cathode on the positive end, so it conducts only "
                 "when the input is reversed. VR 75 V, IF 150 mA. " + TWO_PAD_K + " Outline (ds p. 3): D 2.6-2.7 x E "
                 "1.55-1.65, HE 3.55-3.85, bp 0.5-0.6, A 1.05-1.15; flat leads (JLCPCB's library calls the footprint "
                 "SOD-123F) with the same span as a gull-wing SOD-123. " + D_SOD123_PADS + ".",
    },
    "C32677": {
        "refs": "D20, D21, D22, D23, D25", "design_meant": "SM712 (MPN field PSM712-LF-T7)", "same_part": True,
        "datasheet_pages": "ProTek Devices 'PSM712' 05094.R8 10/12: p. 1 'PIN CONFIGURATION'; p. 2 'ELECTRICAL CHARACTERISTICS PER LINE' + note 1; p. 5 'SOT-23 PACKAGE INFORMATION'",
        "pin_map": {"1": "line (12 V positive / 7 V negative against pin 3) = A1 -> CLK_N / SYNC_N / X_N / Y_N / ST_N",
                    "2": "line (same) = A2 -> CLK_P / SYNC_P / X_P / Y_P / ST_P",
                    "3": "common = common -> GND_H"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.04, "body_w": 1.4, "body_h_max": 1.11,
        "notes": "ProTek's SM712 equivalent. Pins 1 and 2 are two identical lines, pin 3 (the lone lead) is the "
                 "common (ds p. 1, p. 5). Note 1 p. 2: 'For 7V, pin 3 is positive. For 12V, pins 1 and 2 are "
                 "positive': with pin 3 on ground each line stands off +12 V (VBR 13.3 V min, VC 19 V at 1 A) and "
                 "-7 V (VBR 7.5 V min, VC 11 V at 1 A). The asymmetry is per line against pin 3, not between pins 1 "
                 "and 2, which are interchangeable. Board: pad 3 = GND_H on all five, pads 1 / 2 = the _N / _P line "
                 "of one RS-422 pair: right. Outline (ds p. 5): A 2.80-3.04, B 1.20-1.40, span S 2.10-2.50, G "
                 "1.78-2.04, lead D 0.37-0.50, foot K 0.45-0.60, height C 0.89-1.11. " + SOT23_PADS + "; lead tips at "
                 "|x| 1.05-1.25 (calc). JLCPCB library footprint has pins 1, 2 at +x and 3 at -x at 0 deg (easyeda) = "
                 "KiCad's turned 180 deg; the CPL adds 180 deg to the board rotation (file): consistent.",
    },
    # ---------------------------------------------------------------- 2. LEDs
    "C12624": {
        "refs": "D4, D7, D8, D41, D42, D43, D60, D61, D62", "design_meant": "LED green 0603", "same_part": True,
        "datasheet_pages": "Hubei KENTO 'KT-CITAPG (0603-0.6)' A.0 2022-06-06: p. 2 'Package Profile & Soldering PAD Suggested'; p. 3 ratings",
        "pin_map": {"1 (KiCad K)": "GND (D4, D60, D61, D62) / GND_H (D7) / GND_L (D8) / FL1, FL2, FL3 = anode of U41, U42, U43 (D41-D43)",
                    "2 (KiCad A)": "LED_PWR <- R7 <- +5V; LED_HEAD <- R19 <- +3V3_H; LED_LASER <- R24 <- +5V_L; FA1-FA3 <- R41-R43 <- J4 pins 1-3; LED_P1 / LED_P2 / LED_PERMIT <- R67 / R68 / R69 <- P1_OK / P2_OK / PERMIT"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 1.7, "body_w": 0.9, "body_h_max": 0.7,
        "maker_cathode_mark": "Maker numbers terminal 1 = '+' (anode), 2 = '-' (cathode). Top: green corner mark at "
                              "the cathode (terminal 2) end. Bottom: green T / triangle whose stem points at the "
                              "cathode. (ds p. 2 drawing; one reading of the drawing, no text states it.)",
        "jlc_library_pad1": "cathode (pad 1 = K at -x, '-' drawn at pad 1; footprint LED0603-RD) (easyeda)",
        "notes": "Emerald green 525 nm, IF 20 mA max, VF 2.5-3.0 V at 5 mA, 'not designed for reverse operation' "
                 "(ds p. 3). Every instance has its cathode (pad 1) toward ground or toward the optocoupler's anode "
                 "and its anode (pad 2) toward the series resistor and the positive source: right. Cathode on -x at "
                 "0 deg in both KiCad's and JLCPCB's footprints; CPL rotation = board rotation (file). Part 1.6 x 0.8 "
                 "x 0.6 nominal, tolerance +/-0.10 (ds p. 2, note 2; body_l / body_w / body_h_max here are the "
                 "nominal plus 0.10), terminals 0.30 long; maker's pads 0.70 long with a 0.70 gap (ds p. 2). Board LED_0603: pads "
                 "0.875 x 0.95 at x = -0.79 / +0.79 (each spans |x| 0.35..1.23; gap 0.70).",
    },
    "C2286": {
        "refs": "D5, D9", "design_meant": "LED red 0603", "same_part": True,
        "datasheet_pages": "Hubei KENTO '(0603-0.6 red)' A.0 2018-12-06: p. 2 drawing; p. 3 ratings",
        "pin_map": {"1 (KiCad K)": "GND (D5) / GND_L (D9)",
                    "2 (KiCad A)": "LED_GATE <- R15 1k <- GATE_FINAL (D5); LED_GATE_L <- R36 4.7k <- GATE_DRV_L, 0-12 V (D9)"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 1.7, "body_w": 0.9, "body_h_max": 0.7,
        "maker_cathode_mark": "Same drawing as the green part: terminal 1 = '+', 2 = '-'; corner mark on top at the "
                              "cathode end; T / triangle underneath pointing at the cathode (ds p. 2).",
        "jlc_library_pad1": "ANODE (pad 1 = A at +x, pad 2 = K at -x, '-' drawn at pad 2; footprint "
                            "LED-SMD_L1.6-W0.8-R-RD) (easyeda). Cathode still on -x at 0 deg, as KiCad's.",
        "notes": "Red, IF 25 mA max, VF 1.8-2.4 V at 20 mA, VR 5 V (ds p. 3). Directions right. D9: (12-1.8)/4.7k = "
                 "2.2 mA (calc). Land pattern as C12624.",
    },
    "C2287": {
        "refs": "D6", "design_meant": "LED yellow 0603", "same_part": True,
        "datasheet_pages": "Hubei KENTO 'CITAYL (0603-0.6)' A.0 2018-12-06: p. 2 drawing; p. 3 ratings",
        "pin_map": {"1 (KiCad K)": "GND", "2 (KiCad A)": "LED_ARM <- R14 1k <- ARM (Pico GPIO14)"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 1.7, "body_w": 0.9, "body_h_max": 0.7,
        "maker_cathode_mark": "Same drawing as the green part (ds p. 2).",
        "jlc_library_pad1": "ANODE (pad 1 = A at +x, pad 2 = K at -x, '-' drawn at pad 2; footprint LED0603-R-RD) "
                            "(easyeda). Cathode still on -x at 0 deg, as KiCad's.",
        "notes": "Yellow, IF 25 mA max, VF 1.8-2.4 V at 10 mA, VR 5 V (ds p. 3). Direction right. Land pattern as C12624.",
    },
    # ---------------------------------------------------------------- 3. transistors
    "C8545": {
        "refs": "Q1", "design_meant": "2N7002", "same_part": True,
        "datasheet_pages": "JCET '2N7002' J, Sep 2016: p. 1 pin list + figure; p. 4 'SOT-23 Package Outline Dimensions' and 'Suggested Pad Layout'",
        "pin_map": {"1": "GATE = G -> NARM", "2": "SOURCE = S -> GND_L", "3": "DRAIN = D -> OPA_IN"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.0, "body_w": 1.4, "body_h_max": 1.15,
        "notes": "N-channel 60 V 115 mA, RDS(on) 7 ohm at 5 V. Outline (ds p. 4): D 2.8-3.0, E 1.2-1.4, E1 2.25-2.55, "
                 "e 0.95, b 0.30-0.50, L1 0.30-0.50, A 0.90-1.15; maker's pads 0.6 x 0.8, 1.9 pitch, 2.02 between "
                 "rows. " + SOT23_PADS + "; lead tips at 1.13-1.28 (calc).",
    },
    "C75547": {
        "refs": "Q2", "design_meant": "BSS138P (MPN field BSS138P,215)", "same_part": True,
        "datasheet_pages": "Nexperia 'BSS138P' Rev. 1, 2 November 2010: p. 2 Table 2 'Pinning'; p. 11 Fig 18 'Package outline SOT23 (TO-236AB)'",
        "pin_map": {"1": "G gate = G -> NARM", "2": "S source = S -> GND_L", "3": "D drain = D -> ARM_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.0, "body_w": 1.4, "body_h_max": 1.1,
        "notes": "N-channel 60 V 360 mA. Outline (ds p. 11): D 2.8-3.0, E 1.2-1.4, HE 2.1-2.5, e 1.9, e1 0.95, bp "
                 "0.38-0.48, Lp 0.15-0.45, A 0.9-1.1. " + SOT23_PADS + "; lead tips at 1.05-1.25 (calc).",
    },
    # ---------------------------------------------------------------- 4. regulators and reference
    "C347258": {
        "refs": "U22", "design_meant": "78L05, SOT-89", "same_part": True,
        "datasheet_pages": "UMW (UTD Semiconductor) '78Lxx' Jan. 2025: p. 1 '3. Pinning information' + '4. Block Diagram'; p. 2 ratings; p. 16 '9.1 SOT-89 Package Outline Dimensions'; p. 21 ordering",
        "pin_map": {"1": "Output = OUT -> +5V_L", "2 (and tab)": "GND = GND -> GND_L", "3": "Input = IN -> +12V_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.6, "body_w": 2.6, "body_h_max": 1.6,
        "notes": "Maker is UMW. Block diagram (ds p. 1) numbers OUTPUT 1, GND 2, INPUT 3; the SOT-89 sketch on p. 1 "
                 "labels the leads Output, GND, Input in the same order as the TO-92 sketch (1, 2, 3); read with "
                 "the leads down and the top up, Output is the left lead. The tab of a SOT-89 is the middle lead, so "
                 "tab = GND = GND_L on the board. The outline on p. 16 carries no pin numbers, so pin 1's side "
                 "rests on the p. 1 sketch plus the block diagram (two places in one document). Second source: "
                 "JLCPCB's library symbol for C347258 names pin 1 OUT, pin 2 GND, pin 3 IN (easyeda), the same "
                 "order. Outline (ds p. 16): D 4.40-4.60, E 2.30-2.60, A "
                 "1.40-1.60, lead pitch 1.5 (B 2.90-3.10), lead width 0.32-0.52 / 0.40-0.58 (center), lead length L "
                 "0.90-1.20, tab F 1.60-1.80, overall L2 4.10-4.35 (lead tips to tab tip), L1 3.90-4.30 (lead tips to the "
                 "tab's shoulder). Board SOT-89-3: pads 1, 3 = 1.3 x 0.9 at x = -1.95, y = -1.5 / +1.5 "
                 "(spanning x -2.60..-1.30); fab body 2.5 x 4.5 with its lead edge at x = -1.25, so lead tips at x = "
                 "-2.15..-2.45 (calc): on the pads. Pad 2 is one custom-shaped pad, x -2.60..+2.00, 1.73 wide in "
                 "its tab part (file); JLCPCB's library draws the middle lead and tab as x -2.45..+1.75, 1.72 wide, "
                 "once placed by the CPL (easyeda + calc): inside it (4.20 long, against the maker's 4.10-4.35). Input limit 35 V; Pd for SOT-89 400 mW; "
                 "junction range -20 to 120 C (ds p. 2: the table lists 700 / 300 / 400 / 400 mW for TO-92 / "
                 "SOT-23 / SOT-89 / SOP-8). See finding C4 for the dissipation here and C7 for the CPL shift.",
        "jlc_library_origin": "0.62 mm from the body center toward the leads; the CPL shifts U22 by -0.72 mm in x, "
                              "after which the library body lands 0.10 mm toward the leads from KiCad's center "
                              "(easyeda + file + calc).",
    },
    "C6186": {
        "refs": "U30", "design_meant": "AMS1117-3.3, SOT-223", "same_part": True,
        "datasheet_pages": "Advanced Monolithic Systems 'AMS1117': p. 1 'PIN CONNECTIONS' + 'SOT-223 Top View'; p. 2 ratings; p. 7 '3 LEAD SOT-223 PLASTIC PACKAGE'",
        "pin_map": {"1": "Ground/Adjust = GND -> GND_H", "2": "VOUT = VO -> +3V3_H",
                    "tab (pad 2, at +x)": "output -> +3V3_H", "3": "VIN = VI -> +5V_H"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 6.71, "body_w": 3.71, "body_h_max": 1.8,
        "notes": "Top view (ds p. 1): pins 1, 2, 3 left to right, tab opposite. The sheet prints 'TAB IS OUTPUT' "
                 "beside the TO-252 view; in a SOT-223 the tab is the same lead as pin 2. Footprint "
                 "SOT-223-3_TabPin2: the tab pad is numbered 2 and is on +3V3_H. Outline (ds p. 7): overall "
                 "6.71-7.29 (lead tip to tab tip), body 3.30-3.71 x 6.30-6.71, pitch 2.29, lead width 0.64-0.84, tab "
                 "2.95-3.15 wide, height 1.80 max. Board: lead pads 2.0 x 1.5 at x = -3.15, y = -2.3 / 0 / +2.3; tab "
                 "pad 2.0 x 3.8 at x = +3.15; lead tips at 3.36-3.65 from center (calc). Input limit 15 V, dropout "
                 "1.3 V max (ds p. 1-2): 5 V in, 3.3 V out.",
    },
    "C11334": {
        "refs": "U25", "design_meant": "REF3025 (MPN field REF3025AIDBZR)", "same_part": True,
        "datasheet_pages": "TI SBVS032F 'REF3012 ... REF3040' (revised August 2008): p. 1 pin drawing 'SOT23-3'; p. 2 ordering table; p. 3 characteristics",
        "pin_map": {"1": "IN = IN -> +5V_L", "2": "OUT = OUT -> VREF_2V5 (U24 VREF, C41)", "3": "GND = GND -> GND_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.04, "body_w": 1.4, "body_h_max": 1.12,
        "notes": "2.5 V, 0.2 %, 50 ppm/C; supply to 5.5 V (ds p. 3), abs max 7.0 V (ds p. 2); fed from +5V_L. "
                 "SOT-23 (DBZ). Outline (ds p. 15, 'DBZ (R-PDSO-G3)', drawing 4203227/B, a scanned page read by "
                 "eye): body 2.80-3.04 x 1.20-1.40, lead span 2.10-2.64, pitch 0.95 (1.90 between pins 1 and 2), "
                 "lead width 0.30-0.50, foot 0.20-0.60, height 0.89-1.12; pin 3 alone on one side. " + SOT23_PADS +
                 "; lead tips at 1.05-1.32 (calc). Output capacitor: 'does not require a capacitor on the output'; "
                 "with a low-ESR capacitive load the sheet asks for care and limits the 1.25 V part to 10 uF (ds "
                 "p. 8); C41 is 1 uF on the 2.5 V part.",
    },
    # ---------------------------------------------------------------- 5. analog and driver
    "C524800": {
        "refs": "U24", "design_meant": "DAC8551IADGKR", "same_part": True,
        "datasheet_pages": "TI SLAS429E 'DAC8551': p. 3 pin configuration (DGK, 8-pin VSSOP, top view) and pin table; p. 30 package drawing DGK, 8 pins (4073329/E) and p. 31 example board layout (image pages, read by eye)",
        "pin_map": {"1": "VDD -> +5V_L", "2": "VREF -> VREF_2V5 (U25 pin 2)", "3": "VFB -> DAC_OUT", "4": "VOUT -> DAC_OUT",
                    "5": "SYNC (active low) -> L_CS (U23 pin 12)", "6": "SCLK -> L_SCLK (U23 pin 14)",
                    "7": "DIN -> L_MOSI (U23 pin 13)", "8": "GND -> GND_L"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.1, "body_w": 3.1, "body_h_max": 1.1,
        "notes": "16-bit DAC, VSSOP-8 (DGK). VFB is tied to VOUT as the sheet requires for unity feedback. Outline "
                 "(ds p. 30): body 2.90-3.10 square, lead span 4.75-5.05, pitch 0.65, lead width 0.25-0.38, foot "
                 "0.40-0.70, height 1.10 max. TI's example pads 0.45 x 1.45 on 4.4 row centers (ds p. 31). Board "
                 "VSSOP-8_3x3mm_P0.65mm: pads 1.625 x 0.5 at x = -2.11 / +2.11 (each spans |x| 1.30..2.93), pitch "
                 "0.65; lead tips at 2.38-2.53 (calc). Library footprint VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL; CPL "
                 "rotation = board + 270; library pads land within 0.02 mm (easyeda + file).",
    },
    "C79274": {
        "refs": "U26", "design_meant": "OPA197IDR", "same_part": True,
        "datasheet_pages": "TI 'OPA197 / OPA2197 / OPA4197': p. 4 pin configuration (D package, 8-pin SOIC, top view) and 'Pin Functions: OPA197'; p. 43 package drawing D, 8 pins (4040047) and p. 44 example board layout (image pages, read by eye)",
        "pin_map": {"1": "NC -> not connected", "2": "-IN -> OPA_FB (R27, R28, C44)", "3": "+IN -> OPA_IN (R26, C43, Q1 drain)",
                    "4": "V- -> GND_L", "5": "NC -> not connected", "6": "OUT -> OPA_OUT", "7": "V+ -> +12V_L",
                    "8": "NC -> not connected"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 5.0, "body_w": 4.0, "body_h_max": 1.75,
        "notes": "36 V rail-to-rail op amp on a single 12 V supply (range 4.5-36 V, lcsc / JLCPCB page). Gain "
                 "1 + R27/R28 = 1 + 30.1k/10.0k = 4.01, so 2.5 V at the DAC gives 10.03 V (calc). Outline (ds "
                 "p. 43): body 4.80-5.00 x 3.80-4.00, lead span 5.80-6.20, pitch 1.27, lead width 0.31-0.51, height "
                 "1.75 max. TI's example pads 0.60 x 1.55 on 5.40 row centers (ds p. 44). Board "
                 "SOIC-8_3.9x4.9mm_P1.27mm: pads 1.95 x 0.6 at x = -2.475 / +2.475 (each spans |x| 1.50..3.45); "
                 "lead tips at 2.90-3.10 (calc). CPL rotation = board + 270; library pads land within 0.13 mm.",
    },
    "C99395": {
        "refs": "U27", "design_meant": "UCC27517DBVR", "same_part": True,
        "datasheet_pages": "TI 'UCC27516 / UCC27517': p. 4 pin configuration (DBV, 5-pin SOT-23, top view) and pin table; p. 16 'Device Logic Table'; p. 31 package outline DBV0005A (4214839/F); p. 32 example board layout",
        "pin_map": {"1": "VDD -> +12V_L", "2": "GND -> GND_L", "3": "IN+ -> ARM_L (R33 pull-up to +5V_L, Q2 drain)",
                    "4": "IN- -> NGATE (U20 pin 6, R31 pull-up to +5V_L)", "5": "OUT -> GATE_DRV_L (R34, R36)"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.05, "body_w": 1.75, "body_h_max": 1.45,
        "notes": "Single low-side driver with both inputs used: OUT is high only when IN+ is high and IN- is low "
                 "(ds p. 16, logic table: L/L, L/H and H/H give L; a floating input gives L), "
                 "that is ARM_L high (armed) and NGATE low (U20's LED lit by GATE_FINAL). Supply 4.5-18 V (lcsc / "
                 "JLCPCB page); +12V_L. SOT-23-5 (DBV), not SC-70. Outline (ds p. 31): lead span 2.6-3.0, body "
                 "2.75-3.05 x 1.45-1.75, pitch 0.95, lead width 0.3-0.5, foot 0.3-0.6, height 0.90-1.45. Board "
                 "SOT-23-5: pads 1.325 x 0.6 at x = -1.1375 / +1.1375 (each spans |x| 0.475..1.80), pitch 0.95; lead "
                 "tips at 1.30-1.50 (calc). CPL rotation = board + 180; library pads land within 0.20 mm.",
    },
    # ---------------------------------------------------------------- 6. RS-422
    "C8963": {
        "refs": "U33, U34, U35, U36, U38", "design_meant": "SP3485EN (MPN field SP3485EN-L/TR)", "same_part": True,
        "datasheet_pages": "LCSC copy: Exar 'SP3485' SP3485_100_061912: p. 4 'PIN FUNCTION'. Maker's current sheet, https://www.maxlinear.com/ds/sp3485.pdf Rev. 2.0.2 (sha256 e3f71227b89ae4ba0a925dec9138f2ea2746c5651ec593b52bce275cb67dbc70): p. 4 'Pin Functions' and 'Pinout (Top View)'; p. 8 'Mechanical Dimensions NSOIC8', drawing POD-00000108 rev. A",
        "pin_map": {"1": "RO receiver output -> not connected (U33-U36) / H_STATUS (U38)",
                    "2": "RE (active low) -> +3V3_H = receiver off (U33-U36) / GND_H = receiver on (U38)",
                    "3": "DE (active high) -> +3V3_H = driver on (U33-U36) / GND_H = driver off (U38)",
                    "4": "DI -> H_CLK / H_SYNC / H_X / H_Y (U33-U36) / GND_H (U38)",
                    "5": "GND -> GND_H",
                    "6": "A, non-inverting driver output / receiver input -> CLK_P / SYNC_P / X_P / Y_P / ST_P",
                    "7": "B, inverting driver output / receiver input -> CLK_N / SYNC_N / X_N / Y_N / ST_N",
                    "8": "VCC -> +3V3_H"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 4.9, "body_w": 3.9, "body_h_max": 1.75,
        "non_inverting_line": "A (pin 6). Both copies of the sheet say 'A - Non-Inverting Driver Output / Receiver "
                              "Input' and 'B - Inverting ...' (p. 4). Every _P net is on A and every _N net on B.",
        "notes": "3.3 V half-duplex RS-485 / RS-422 transceiver, 10 Mbps, supply 3.3 V (ds p. 1). Four are wired "
                 "as drivers only and U38 as a receiver only, by tying DE and RE. Receiver threshold -0.2 to +0.2 V "
                 "(ds p. 3); the bias network R21 / R20 / R22 (680 / 120 / 680 from +3V3_H to GND_H) holds an "
                 "undriven STATUS pair at +0.27 V (calc), above the threshold. Outline (maker's sheet p. 8, JEDEC "
                 "MS-012 AA): D 4.90, E1 3.90, E 6.00 (all BSC), e 1.27, b 0.31-0.51, L 0.40-1.27, A 1.35-1.75. Board "
                 "SOIC-8_3.9x4.9mm_P1.27mm: pads 1.95 x 0.6 at x = -2.475 / +2.475 (each spans |x| 1.50..3.45); lead "
                 "tip at 3.00 (calc). CPL rotation = board + 270; library pads land within 0.23 mm (the library's "
                 "SOIC-8_L5.0-W4.0 pad centers sit further out than KiCad's; same pads, same numbers).",
    },
    # ---------------------------------------------------------------- 7. logic
    "C77273": {
        "refs": "U10, U12, U51, U52", "design_meant": "74LVC1G123 in VSSOP-8 2.3 x 2 mm", "same_part": True,
        "datasheet_pages": "Nexperia '74LVC1G123' Rev. 8, 14 August 2023: p. 3-4 pinning (Table 3) and function table; p. 5 recommended conditions; p. 9-10 dynamic characteristics with note 3; p. 13-15 Fig. 11-16; p. 18 package outline SOT765-1 (VSSOP8)",
        "pin_map": {"1": "A (active low) -> GND (U10, U12, U52) / IN4 (U51)",
                    "2": "B -> XY_SYNC (U10) / WD_HB (U12) / +3V3 (U51) / GATE_DRV (U52)",
                    "3": "CLR (active low) -> WD_CLR (U10, U12, U51) / GATE_DRV (U52)",
                    "4": "GND -> GND",
                    "5": "Q -> SYNC_OK (U10) / HB_OK (U12) / P2_OK (U51) / DWELL_WIN (U52)",
                    "6": "CEXT -> WDS_C / WDH_C / HBP_C / DW_C (capacitor only)",
                    "7": "REXT/CEXT -> WDS_RC / WDH_RC / HBP_RC / DW_RC (capacitor and the resistor to +3V3)",
                    "8": "VCC -> +3V3"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 2.4, "body_w": 2.1, "body_h_max": 1.0,
        "maker_and_package_code": "Nexperia 74LVC1G123DC,125; 'DC' = VSSOP8, SOT765-1 (lcsc, JLCPCB page, ds p. 2 "
                                  "Table 1). Not TI's DCU, but the same 2.3 x 2.0 mm body, 0.5 mm pitch outline.",
        "notes": "Supply 1.65-5.5 V (ds p. 5); +3V3. Outline SOT765-1 (ds p. 18): D 1.9-2.1, E 2.2-2.4, HE 3.0-3.2, "
                 "e 0.5, bp 0.17-0.27, Lp 0.15-0.40, A 1.0 max. Board VSSOP-8_2.3x2mm_P0.5mm: pads 1.25 x 0.35 at "
                 "x = -1.40 / +1.40 (each spans |x| 0.775..2.025), pitch 0.5; lead tips at 1.50-1.60 (calc), 0.43 mm "
                 "or more of pad beyond them. Library footprint VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR; CPL rotation = "
                 "board + 180; library pads land within 0.15 mm (the library's pad centers are 0.15 mm further out "
                 "per side than KiCad's; same pads, same numbers). Timing parts: U10 R10 30.1k + C14 1 nF "
                 "C0G; U12 R38 49.9k + C52 100 nF X7R; U51 R60 249k + C60 1 uF X7R; U52 R61 100k + C61 1 uF X7R, "
                 "plus C62 3.3 uF X7R through JP2. Minimum REXT 1k at VCC of 3.0 V or more (ds p. 10). Periods "
                 "and tolerance: finding C8. U52 has B and CLR on one net (GATE_DRV), which starts the pulse on "
                 "the rising edge and ends it when GATE_DRV falls (function table, ds p. 4; not tested here).",
    },
    "C7666": {
        "refs": "U11, U13, U54", "design_meant": "74LVC1G08 in SOT-23-5", "same_part": True,
        "datasheet_pages": "TI SCES217Y 'SN74LVC1G08': p. 3 pin configuration and 'Pin Functions'; outline numbers from the DBV0005A drawing (4214839/F) printed in the UCC27517 sheet p. 31 and the SN74LVC1G02 sheet p. 29",
        "pin_map": {"1": "A -> SYNC_OK (U11) / GATE_REQ (U13) / GATE_DRV (U54)",
                    "2": "B -> HB_OK (U11) / ARM (U13) / NDWELL (U54)",
                    "3": "GND -> GND", "4": "Y -> ARM (U11) / GATE_DRV (U13) / FAULT_RAW (U54)", "5": "VCC -> +3V3"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.05, "body_w": 1.75, "body_h_max": 1.45,
        "notes": "TI SN74LVC1G08DBVR: DBV = SOT-23-5 (2.9 x 1.6 body, 0.95 pitch), not DCK (SC-70) or DRL (lcsc, "
                 "JLCPCB page). Supply 1.65-5.5 V; +3V3. Land pattern as C99395 (same DBV0005A outline). CPL "
                 "rotation = board + 180; library pads land within 0.20 mm.",
    },
    "C2859595": {
        "refs": "U50", "design_meant": "74LVC1G02 in SOT-23-5", "same_part": True,
        "datasheet_pages": "TI SCES213X 'SN74LVC1G02': p. 3 pin configuration and 'Pin Functions' (column DBV, DCK, DRL); p. 29 package outline DBV0005A (4214839/F)",
        "pin_map": {"1": "A -> IN1 (U41 collector, R51 pull-up)", "2": "B -> IN2 (U42 collector, R52 pull-up)",
                    "3": "GND -> GND", "4": "Y -> P1_OK (U55 pin 1, R67)", "5": "VCC -> +3V3"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.05, "body_w": 1.75, "body_h_max": 1.45,
        "maker_and_package_code": "Texas Instruments SN74LVC1G02DBVT (lcsc and JLCPCB page): the same DBV (SOT-23-5) "
                                  "part as SN74LVC1G02DBVR on a small reel ('T'). JLCPCB stock 501 on its page.",
        "notes": "2-input NOR: P1_OK is high only when IN1 and IN2 are both low, that is both optocouplers on. "
                 "Supply 1.65-5.5 V; +3V3. Land pattern as C99395. CPL rotation = board + 180; library pads land "
                 "within 0.04 mm.",
    },
    "C98856": {
        "refs": "U53", "design_meant": "74LVC3G14 in VSSOP-8 2.3 x 2 mm", "same_part": True,
        "datasheet_pages": "TI SCES367J 'SN74LVC3G14': p. 1 'DCU PACKAGE (TOP VIEW)'; p. 2 logic diagram; p. 12 package drawing DCU, 8 pins (4200503/F) and p. 13 land pattern (image pages, read by eye)",
        "pin_map": {"1": "1A -> DWELL_WIN (U52 Q)", "2": "3Y -> NFAULT (U55 pin 6)",
                    "3": "2A -> BTN_RC (R63 pull-up, C64, SW2, J9)", "4": "GND -> GND", "5": "2Y -> BTN (U56 CLK)",
                    "6": "3A -> FAULT_F (R62, C63)", "7": "1Y -> NDWELL (U54 pin 2)", "8": "VCC -> +3V3"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 2.4, "body_w": 2.1, "body_h_max": 0.9,
        "notes": "Triple Schmitt inverter; the three pairs are 1A-1Y (pins 1, 7), 2A-2Y (3, 5), 3A-3Y (6, 2), and "
                 "the board uses them as DWELL_WIN to NDWELL, BTN_RC to BTN, FAULT_F to NFAULT. Supply 1.65-5.5 V; "
                 "+3V3. TI DCU. Outline (ds p. 12): body 2.20-2.40 x 1.90-2.10, lead span 3.00-3.20, pitch 0.50, lead "
                 "width 0.17-0.25, foot 0.20-0.35, height 0.60-0.90. TI's example pads 0.3 x 0.8 on 3.1 row centers "
                 "(ds p. 13). Board VSSOP-8_2.3x2mm_P0.5mm as for C77273; lead tips at 1.50-1.60 (calc). CPL "
                 "rotation = board + 180; library pads land within 0.01 mm.",
    },
    "C22046": {
        "refs": "U55, U57", "design_meant": "74LVC1G11 in SOT-23-6", "same_part": True,
        "datasheet_pages": "TI SCES487F 'SN74LVC1G11': p. 1 'DBV PACKAGE (TOP VIEW)'; p. 2 function table; p. 3 recommended operating conditions",
        "pin_map": {"1": "A -> P1_OK (U55) / GATE_DRV (U57)", "2": "GND -> GND", "3": "B -> P2_OK (U55) / DWELL_WIN (U57)",
                    "4": "Y -> PERMITS_OK (U55) / GATE_FINAL (U57)", "5": "VCC -> +3V3", "6": "C -> NFAULT (U55) / PERMIT (U57)"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.05, "body_w": 1.75, "body_h_max": 1.45,
        "notes": "3-input AND. TI SN74LVC1G11DBVR: DBV = SOT-23-6, not DCK (SC-70-6) (lcsc, JLCPCB page). Note the "
                 "pin order: GND is pin 2 and VCC pin 5, unlike the 5-pin gates. Supply 1.65-5.5 V; +3V3. Outline as "
                 "C128412 (same DBV 6-pin package). Board SOT-23-6: pads 1.325 x 0.6 at x = -1.1375 / +1.1375, "
                 "pitch 0.95. CPL rotation = board + 180; library pads land within 0.21 mm.",
    },
    "C128412": {
        "refs": "U56", "design_meant": "74LVC1G175 in SOT-23-6", "same_part": True,
        "datasheet_pages": "TI 'SN74LVC1G175': p. 3 pin configuration and 'Pin Functions'; p. 19 package drawing DBV, 6 pins, and p. 20 land pattern (image pages, read by eye)",
        "pin_map": {"1": "CLK -> BTN (U53 pin 5)", "2": "GND -> GND", "3": "D -> PERMITS_OK (U55 Y)",
                    "4": "Q -> PERMIT (U57 pin 6, R64, R69)", "5": "VCC -> +3V3", "6": "CLR (active low) -> PERMITS_OK"},
        "pinmap_check": "ok", "pin1_or_polarity_check": "ok", "landpattern_check": "ok",
        "body_l": 3.05, "body_w": 1.75, "body_h_max": 1.45,
        "notes": "D flip-flop with asynchronous clear: PERMIT is set by a rising edge on BTN while PERMITS_OK is "
                 "high and is cleared as soon as PERMITS_OK goes low. Supply 1.65-5.5 V; +3V3. Outline (ds p. 19): "
                 "lead span 2.60-3.00, body 2.75-3.05 x 1.45-1.75, pitch 0.95, lead width 0.25-0.50, foot 0.30-0.60, "
                 "height 1.45 max. Board SOT-23-6: pads 1.325 x 0.6 at x = -1.1375 / +1.1375 (each spans |x| "
                 "0.475..1.80), pitch 0.95; lead tips at 1.30-1.50 (calc). CPL rotation = board + 180; library pads "
                 "land within 0.21 mm.",
    },
}

# ---------------------------------------------------------------- 8. capacitors and resistors, as BOM lines
# One entry per LCSC number. "is" = what the LCSC record, the JLCPCB part page and the maker's part-number code say
# (they agree for every line; no passive data sheet was downloaded). "worst_v" = the highest voltage across the
# part that I can derive from its nets (calc). Board footprint and JLCPCB library package agree for every placement
# (cpl_landing_b.py: library pads within 0.12 mm of the board pads).
PASSIVES = {
    # capacitors
    "C55151": {"refs": "C2, C3", "bom_comment": "2.2uF 100V", "footprint": "C_1210_3225Metric",
               "is": "Samsung CL32B225KCJSNNE: 2.2 uF +/-10 % 100 V X7R, 1210, 2.5 mm thick (code J)",
               "nets": "+24V to GND, after D1 and across TVS D2",
               "worst_v": "24 V in use; D2 clamps at 93.6 V at 6.4 A (D2's sheet p. 3), below the 100 V rating",
               "check": "ok"},
    "C12891": {"refs": "C4, C5, C20", "bom_comment": "22uF", "footprint": "C_1206_3216Metric",
               "is": "Samsung CL31A226KAHNNNE: 22 uF +/-10 % 25 V X5R, 1206, 1.6 mm thick (code H)",
               "nets": "C4, C5: +5V to GND (buck output); C20: +3V3_H to GND_H (U30 output)",
               "worst_v": "5 V", "check": "ok as a BOM line; C20 as U30's output capacitor: see finding B1"},
    "C1604": {"refs": "C6", "bom_comment": "2.2nF", "footprint": "C_0603_1608Metric",
              "is": "FH 0603B222K500NT: 2.2 nF +/-10 % 50 V X7R, 0603",
              "nets": "BUCK_BST to BUCK_SW (U1 bootstrap)", "worst_v": "about 5 V (suspected: the bootstrap supply of U1, not my part)",
              "check": "ok"},
    "C1613": {"refs": "C7", "bom_comment": "3.3nF", "footprint": "C_0603_1608Metric",
              "is": "Samsung CL10B332KB8NNNC: 3.3 nF +/-10 % 50 V X7R, 0603",
              "nets": "BUCK_RR to +5V (ripple injection)", "worst_v": "well under 5 V", "check": "ok"},
    "C14663": {"refs": "C8, C15, C16, C17, C22-C31, C37, C38, C39, C42, C45, C47, C48, C50, C53, C54, C64-C72 (33) and C52",
               "bom_comment": "100nF (33 parts) and 100nF X7R (C52)", "footprint": "C_0603_1608Metric",
               "is": "YAGEO CC0603KRX7R9BB104: 100 nF +/-10 % 50 V X7R, 0603",
               "nets": "decoupling on +3V3, +3V3_H, +5V_L, +12V_L (C45, C50); C8 BUCK_RR to BUCK_FB; C15 WD_CLR; C64 BTN_RC; C52 = U12's timing capacitor",
               "worst_v": "12 V (13.2 V if +12V_L runs 10 % high, the top of the envelope in PS2's sheet p. 3)",
               "check": "ok; X7R, so the one part meets both comments"},
    "C15850": {"refs": "C10, C18, C19, C33, C36 and C34", "bom_comment": "10uF (5 parts) and 10uF 25V (C34)",
               "footprint": "C_0805_2012Metric",
               "is": "Samsung CL21A106KAYNNNE: 10 uF +/-10 % 25 V X5R, 0805",
               "nets": "C10 VSYS; C18, C33 +5V; C19 +5V_H; C36 +5V_L; C34 +12V_L",
               "worst_v": "12 V on C34 (13.2 V if 10 % high, the top of the envelope in PS2's sheet p. 3); 5 V on the others",
               "check": "ok; 25 V, so the one part meets both comments. X5R, not X7R: at 12 V C34 keeps well under "
                        "10 uF (suspected, no curve read); it is a bulk capacitor, not a timing or loop part"},
    "C106246": {"refs": "C14, C43, C63", "bom_comment": "1nF C0G", "footprint": "C_0603_1608Metric",
                "is": "YAGEO CC0603JRNPO9BN102: 1 nF +/-5 % 50 V NP0 (C0G), 0603",
                "nets": "C14 = U10's timing capacitor; C43 OPA_IN to GND_L; C63 FAULT_F to GND",
                "worst_v": "3.3 V", "check": "ok"},
    "C9192": {"refs": "C32", "bom_comment": "4.7nF 1kV", "footprint": "C_1206_3216Metric",
              "is": "FH 1206B472K102NT: 4.7 nF +/-10 % 1 kV X7R, 1206",
              "nets": "GND_H to CHASSIS (DB-25 shell and MH2), in parallel with R23 1M",
              "worst_v": "whatever stands between the head-side ground and the chassis; the pair is limited by R23's "
                         "150 V rating, not by C32",
              "check": "ok for the BOM comment; an ordinary 1 kV ceramic, not a safety-rated (Y) capacitor (lcsc)"},
    "C28323": {"refs": "C35, C40, C41 and C46, C49", "bom_comment": "1uF (3 parts) and 1uF 25V (C46, C49)",
               "footprint": "C_0805_2012Metric",
               "is": "Samsung CL21B105KBFNNNE: 1 uF +/-10 % 50 V X7R, 0805",
               "nets": "C35, C46, C49 +12V_L; C40 +5V_L; C41 VREF_2V5",
               "worst_v": "12 V (13.2 V if 10 % high, the top of the envelope in PS2's sheet p. 3)",
               "check": "ok; 50 V, so the one part meets both comments"},
    "C1653": {"refs": "C44", "bom_comment": "22pF C0G", "footprint": "C_0603_1608Metric",
              "is": "Samsung CL10C220JB8NNNC: 22 pF +/-5 % 50 V C0G, 0603",
              "nets": "OPA_OUT to OPA_FB, across R27", "worst_v": "7.5 V (10.03 V out, 2.5 V at the inverting input, calc)",
              "check": "ok"},
    "C1848": {"refs": "C60, C61", "bom_comment": "1uF 50V X7R", "footprint": "C_1206_3216Metric",
              "is": "Samsung CL31B105KBHNNNE: 1 uF +/-10 % 50 V X7R, 1206",
              "nets": "timing capacitors of U51 (C60) and U52 (C61)", "worst_v": "3.3 V",
              "check": "ok; tolerance and dielectric: finding C8"},
    "C342695": {"refs": "C62", "bom_comment": "3.3uF 50V X7R", "footprint": "C_1206_3216Metric",
                "is": "TDK C3216X7R1H335KT000E: 3.3 uF +/-10 % 50 V X7R, 1206",
                "nets": "DW_C to DW_JP: in parallel with C61 when JP2 is fitted", "worst_v": "3.3 V",
                "check": "ok; tolerance and dielectric: finding C8"},
    # resistors: all 0603 parts are 100 mW / 75 V, 0805 125 mW / 150 V, 1206 250 mW / 200 V (lcsc, JLCPCB pages)
    "C25967": {"refs": "R1, R3", "bom_comment": "31.6k 1%", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF3162T5E: 31.6 k +/-1 % thick film, 0603",
               "nets": "R1 +5V to BUCK_FB; R3 BUCK_RON to GND",
               "worst_v": "R1: 3.8 V (calc: 5 V x 31.6 / 41.6); R3: the voltage of U1's RON pin, not read (U1 is not my part)",
               "check": "ok"},
    "C25804": {"refs": "R2 and R11, R33, R35, R51-R54, R63, R66", "bom_comment": "10k 1% (R2) and 10k (9 parts)",
               "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1002T5E: 10 k +/-1 % thick film, 0603",
               "nets": "R2 BUCK_FB to GND; pull-ups to +3V3 and +5V_L; R35 GATE_OUT to GND_L",
               "worst_v": "12 V on R35 = 14 mW (calc)", "check": "ok; +/-1 %, so the one part meets both comments"},
    "C25803": {"refs": "R4, R61 and R6, R30", "bom_comment": "100k 1% (R4, R61) and 100k (R6, R30)",
               "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1003T5E: 100 k +/-1 % thick film, 0603",
               "nets": "R4 +24V to BUCK_EN; R61 U52 timing; R6 BUCK_SW to BUCK_RR; R30 AOUT to GND_L",
               "worst_v": "R4: 21 V at 24 V in, 51 V at D2's 58 V standoff, 82 V during a 93.6 V clamp (calc; the "
                          "last is above the 75 V working voltage but only for the length of a surge); R6: 19 V peak "
                          "at 24 V in, 53 V at 58 V in (calc: input minus the 5 V output)",
               "check": "ok; +/-1 %, so the one part meets both comments"},
    "C2930064": {"refs": "R5", "bom_comment": "13.7k 1%", "footprint": "R_0603_1608Metric",
                 "is": "FOJAN FRC0603F1372TS: 13.7 k +/-1 % thick film, 0603",
                 "nets": "BUCK_EN to GND", "worst_v": "2.9 V at 24 V in (calc)", "check": "ok"},
    "C4190": {"refs": "R7, R24", "bom_comment": "2.2k", "footprint": "R_0603_1608Metric",
              "is": "UNI-ROYAL 0603WAF2201T5E: 2.2 k +/-1 % thick film, 0603",
              "nets": "LED series resistors from +5V (D4) and +5V_L (D8)", "worst_v": "2.5 V", "check": "ok"},
    "C23162": {"refs": "R8, R9, R36", "bom_comment": "4.7k", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF4701T5E: 4.7 k +/-1 % thick film, 0603",
               "nets": "R8, R9 pull-downs on GATE_REQ, WD_HB; R36 GATE_DRV_L to D9",
               "worst_v": "R36: about 10 V = 22 mW (calc)", "check": "ok"},
    "C137745": {"refs": "R10", "bom_comment": "30.1k 1%", "footprint": "R_0603_1608Metric",
                "is": "YAGEO RC0603FR-0730K1L: 30.1 k +/-1 % thick film, 0603",
                "nets": "+3V3 to WDS_RC (U10 timing)", "worst_v": "3.3 V", "check": "ok"},
    "C22808": {"refs": "R12, R13", "bom_comment": "150R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1500T5E: 150 R +/-1 % thick film, 0603",
               "nets": "GATE_FINAL and ARM to the LEDs of U20, U21 (6N137)",
               "worst_v": "(3.3 - 1.38) / 150 = 12.8 mA with a full 3.3 V drive and typical VF, 25 mW; (3.0 - 1.70) / 150 "
                          "= 8.7 mA with a 3.0 V drive and maximum VF (calc; VF 1.38 V typ, 1.70 V max at 10 mA, and "
                          "the sheet recommends 5 to 15 mA: Lite-On sheets 5/19 and 6/19)",
               "check": "ok"},
    "C21190": {"refs": "R14, R15, R18, R19, R31, R32, R62, R64, R65, R67, R68, R69", "bom_comment": "1k",
               "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1001T5E: 1 k +/-1 % thick film, 0603",
               "nets": "LED resistors, the 6N137 pull-ups R31 / R32 to +5V_L, R18 +5V_H to GND_H (a 5 mA load)",
               "worst_v": "5 V = 25 mW on R18, R31, R32 (calc)", "check": "ok"},
    "C23182": {"refs": "R16, R17", "bom_comment": "47R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF470JT5E: 47 R +/-1 % thick film, 0603",
               "nets": "series resistors: AUX1_RAW to AUX1, GATE_FINAL to AUX2", "worst_v": "no steady voltage in normal use (3.3 V logic)",
               "check": "ok. LCSC's own record shows stock 0; JLCPCB's part page shows 524484"},
    "C22787": {"refs": "R20", "bom_comment": "120R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1200T5E: 120 R +/-1 % thick film, 0603",
               "nets": "ST_P to ST_N (termination of the STATUS pair)", "worst_v": "see finding C6", "check": "ok; power margin: finding C6"},
    "C23228": {"refs": "R21, R22", "bom_comment": "680R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF6800T5E: 680 R +/-1 % thick film, 0603",
               "nets": "+3V3_H to ST_P and ST_N to GND_H (idle bias)", "worst_v": "1.5 V, 3.4 mW idle (calc)", "check": "ok"},
    "C17514": {"refs": "R23", "bom_comment": "1M", "footprint": "R_0805_2012Metric",
               "is": "UNI-ROYAL 0805W8F1004T5E: 1 M +/-1 % thick film, 0805, 150 V",
               "nets": "GND_H to CHASSIS, in parallel with C32", "worst_v": "rated 150 V; see C9192", "check": "ok"},
    "C110776": {"refs": "R26", "bom_comment": "1.00k 0.1%", "footprint": "R_0603_1608Metric",
                "is": "YAGEO RT0603BRD071KL: 1 k +/-0.1 % 25 ppm/C thin film, 0603",
                "nets": "DAC_OUT to OPA_IN", "worst_v": "2.5 V when Q1 clamps OPA_IN (6 mW, calc)", "check": "ok"},
    "C705764": {"refs": "R27", "bom_comment": "30.1k 0.1%", "footprint": "R_0603_1608Metric",
                "is": "YAGEO RT0603BRD0730K1L: 30.1 k +/-0.1 % 25 ppm/C thin film, 0603",
                "nets": "OPA_OUT to OPA_FB (feedback)", "worst_v": "7.5 V", "check": "ok; gain 1 + 30.1/10.0 = 4.01 (calc)"},
    "C95204": {"refs": "R28", "bom_comment": "10.0k 0.1%", "footprint": "R_0603_1608Metric",
               "is": "YAGEO RT0603BRD0710KL: 10 k +/-0.1 % 25 ppm/C thin film, 0603",
               "nets": "OPA_FB to GND_L", "worst_v": "2.5 V", "check": "ok"},
    "C23185": {"refs": "R29", "bom_comment": "49.9R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF499JT5E: 49.9 R +/-1 % thick film, 0603",
               "nets": "OPA_OUT to AOUT", "worst_v": "normal use: microwatts into a 10 k load. A shorted AOUT at 10 V would be 2 W if U26 could supply it; with the 65 mA output current the JLCPCB page lists for U26 it is about 0.2 W (calc)",
               "check": "ok in normal use; a lasting short on AOUT overloads it (calc)"},
    "C22775": {"refs": "R34", "bom_comment": "100R", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF1000T5E: 100 R +/-1 % thick film, 0603",
               "nets": "GATE_DRV_L to GATE_OUT", "worst_v": "see finding C10", "check": "ok in normal use: finding C10"},
    "C17477": {"refs": "R37", "bom_comment": "0R", "footprint": "R_0805_2012Metric",
               "is": "UNI-ROYAL 0805W8F0000T5E: 0 R jumper, 0805",
               "nets": "GND to CHASSIS_E (MH3)", "worst_v": "0 V", "check": "ok"},
    "C23184": {"refs": "R38", "bom_comment": "49.9k 1%", "footprint": "R_0603_1608Metric",
               "is": "UNI-ROYAL 0603WAF4992T5E: 49.9 k +/-1 % thick film, 0603",
               "nets": "+3V3 to WDH_RC (U12 timing)", "worst_v": "3.3 V", "check": "ok"},
    "C17936": {"refs": "R41, R42, R43", "bom_comment": "4.7k", "footprint": "R_1206_3216Metric",
               "is": "UNI-ROYAL 1206W4F4701T5E: 4.7 k +/-1 % thick film, 1206, 250 mW, 200 V",
               "nets": "J4 pins 1-3 to the green LED and optocoupler of each 24 V input",
               "worst_v": "24 V in: (24 - 2.75 - 1.2) / 4.7k = 4.3 mA, 86 mW; 30 V in: 5.5 mA, 145 mW (calc)", "check": "ok"},
    "C114945": {"refs": "R44", "bom_comment": "470R", "footprint": "R_1206_3216Metric",
                "is": "YAGEO RC1206FR-07470RL: 470 R +/-1 % thick film, 1206, 250 mW",
                "nets": "J4 pin 4 to U44's LED (no indicator LED in this channel)",
                "worst_v": "5 V in: 8 mA, 31 mW; 24 V in by mistake: 48 mA, 1.1 W (calc)",
                "check": "ok for the 5 V the silkscreen allows; see finding C1"},
    "C2933177": {"refs": "R60", "bom_comment": "249k 1%", "footprint": "R_0603_1608Metric",
                 "is": "FOJAN FRC0603F2493TS: 249 k +/-1 % thick film, 0603",
                 "nets": "+3V3 to HBP_RC (U51 timing)", "worst_v": "3.3 V", "check": "ok; see finding C8"},
}
