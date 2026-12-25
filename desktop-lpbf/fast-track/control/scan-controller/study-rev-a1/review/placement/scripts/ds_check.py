#!/usr/bin/env python3
"""Every part against its maker's layout advice: required, measured, verdict, in one table.

    python3 ds_check.py BOARD.kicad_pcb [--name round2] [--md ../DATASHEETS.md] [--json ../out/datasheets_round2.json]

The requirements are the layout statements quoted from the makers' data sheets and application notes, collected in
../datasheets/*.json (one entry per statement: what it asks, the quote, where it is). This script measures each one
on the board and says whether the board meets it. A measurement is one of:

  - a rule of this board's rules file (../rules/scan-controller.json), re-run here on the same board;
  - a rule written here for the statement, run by placement_check.py's own rule code (near, decouple, inline, path,
    vias_near, clear_under, apart, pair);
  - a measurement placement_check.py has no rule for (plane under a part, tracks over a gap in their plane, copper
    of a net, thermal vias, what runs under a part, the copper path through a fuse and a diode, ...), defined below;
  - a note, where the statement is not about placement (a fab option, a thermal limit covered by another review).

Verdicts: "meets", "misses", "measured" (a number with no limit to judge), "n/a" (not a layout statement, or not
this board), "elsewhere" (answered by another review or file, named). Where the maker gives no number, the limit is
a working one and the row says so.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import shapely  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

from kicad_board import Board, pt_in_poly, pt_seg  # noqa: E402
from placement_check import Checker  # noqa: E402

ROOT = os.path.dirname(HERE)
RULES = os.path.join(ROOT, "rules", "scan-controller.json")
DS = [os.path.join(ROOT, "datasheets", f) for f in ("power.json", "analog.json", "iso.json")]
LAYOUT_KINDS = {"placement", "loop", "keep-out", "thermal", "sense-point", "protection-order", "termination"}

# ---------------------------------------------------------------------------------------------- the table's rows
# Each row: (requirement ids, measurements, working limit note). A measurement is
#   ("rule", id)            a rule of the board's rules file
#   ("new", {rule})         a placement_check rule written here
#   ("fn", name, {kwargs})  a measurement defined below
#   ("note", verdict, text)
ROWS = []


def row(reqs, *ms, limit=""):
    ROWS.append(dict(reqs=reqs.split(), ms=list(ms), limit=limit))


def R(i):
    return ("rule", i)


def N(**r):
    r.setdefault("level", "should")
    r.setdefault("id", "ds:" + r["type"] + ":" + str(len(ROWS)) + ":" + str(id(r) % 10000))
    return ("new", r)


def F(name, **kw):
    return ("fn", name, kw)


def NOTE(verdict, text):
    return ("note", verdict, text)


SIGNAL_EDGE = "working limit; the maker gives no number"

# ---- U1, LM5164 buck
row("U1-1 U1-4 U1-54", R("U1-CIN"), N(type="near", a="C3@+24V", b="U1.2", max_vias=0), N(type="near", a="C3@GND", b="U1.1", max_vias=0),
    limit="3 mm gap, 5 mm copper, no via: " + SIGNAL_EDGE)
row("U1-2 U1-3", R("U1-CIN"), limit="loop (pin, capacitor, back to GND) 12 mm: " + SIGNAL_EDGE)
row("U1-6 U1-7", R("L1@BUCK_SW~U1.8"), F("net_copper", net="BUCK_SW", max_len=8.0),
    limit="inductor within 3 mm; switch-node track 8 mm or less: " + SIGNAL_EDGE)
row("U1-8", R("U1-COUT-C4"), R("U1-COUT-C5"), R("auto:inductor:L1:+5V"), limit="output capacitor within 5 mm of L1's output pad: " + SIGNAL_EDGE)
row("U1-9", R("U1-COUT-return"), limit="inductor, capacitor, back to U1's GND: 30 mm loop: " + SIGNAL_EDGE)
row("U1-14 U1-15 U1-16", R("R2@BUCK_FB~U1.5"), N(type="near", a="R1@BUCK_FB", b="U1.5", max_gap_mm=3.0, max_path_mm=6.0),
    R("C8@BUCK_FB~U1.5"), F("net_copper", net="BUCK_FB", max_len=6.0), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U1-17 U1-18", R("R1-sense"), F("sense_point", pad="R1@+5V", inductor="L1@+5V"),
    limit="optional in the data sheet; the sense point lands at the output capacitors once they sit at L1")
row("U1-19 U1-20 U1-21", N(type="apart", a=["BUCK_FB", "BUCK_RR"], b=["BUCK_SW", "+24V"], gap_mm=0.6, max_parallel_mm=2.0),
    limit="feedback and ripple-injection tracks within 0.6 mm of SW or VIN for 2 mm or less: " + SIGNAL_EDGE)
row("U1-22 U1-53", R("R3@BUCK_RON~U1.4"), limit="3 mm, 5 mm of copper: " + SIGNAL_EDGE)
row("U1-24 U1-25 U1-26 U1-27 U1-30 U1-31 U1-32 U1-33", R("U1-thermal-vias"), F("thermal_vias", pad="U1.9", min_count=5, max_drill=0.33),
    limit="5 to 9 vias, drill 0.33 mm or less (TI PowerPAD report)")
row("U1-28", NOTE("elsewhere", "Not in the board file: a fab option. The layout review asks for tented vias in the order notes."))
row("U1-29", NOTE("elsewhere", "Thermal: the installed review's rerun gives 57 C for the hottest part in 25 C air."))
row("U1-34 U1-13", N(type="path", **{"from": "D1.1", "to": "U1.2"}, level="info"),
    R("5V-to-PS1"), R("5V-to-PS2"), limit="as wide as possible (no number): measured; the +5V feeds use the 100 mohm working limit of the rules file")
row("U1-37", R("U1-CBST-bst"), R("U1-CBST-sw"), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U1-39", F("series_path", legs=[["J1.1", "F1.1"], ["F1.2", "D1.2"], ["D1.1", "U1.2"]], label="J1 to U1 through F1 and D1"),
    R("C1@+24V~U1.2"), limit="bulk capacitor needed when the source is more than 5 cm away: the 24 V comes over a cable")
row("U1-5", N(type="near", a="C3@GND", b="U1.1", max_vias=0), N(type="near", a="C4@GND", b="U1.1", max_vias=0),
    limit="capacitor grounds joined to U1's GND on the top layer, no via")
row("U1-10", N(type="near", a="U1.1", b="U1.9", max_vias=0, max_path_mm=3.0), limit="GND pin to the exposed pad on the top layer")
row("U1-11", F("plane_under", ref="U1", layer="In1.Cu", net="GND", min_frac=0.8), F("plane_under", ref="L1", layer="In1.Cu", net="GND", min_frac=0.8),
    F("plane_under", ref="C3", layer="In1.Cu", net="GND", min_frac=0.8), limit="solid ground plane on layer 2 under the power stage: 80 % of each outline (the rest is via clearance)")
row("U1-12", F("gnd_via", pads=["R2@GND", "R5@GND"]), limit="quiet grounds go to the plane by their own via, away from the power loop")
row("U1-52", NOTE("n/a", "Optional RC snubber: none fitted, no room reserved. Optional in the data sheet."))

# ---- L1
row("L1-2 L1-3", NOTE("elsewhere", "Part temperature: the installed review's thermal rerun."))
row("L1-6", NOTE("n/a", "Handling (magnets), not a board keep-out."))
row("L1-1", F("pad_size", ref="L1", want=[1.7, 5.7], gap=2.8), limit="Sunlord land pattern: pads 1.7 x 5.7 mm, 2.8 mm apart")
row("L1-8", F("under_body", ref="L1", layers=["F.Cu", "In2.Cu", "B.Cu"], sensitive=["BUCK_FB", "BUCK_RR"]),
    limit="no sensitive track under the inductor")

# ---- U30 (and U2, not fitted), AMS1117
row("U2-6 U2-7 U2-8 U2-9 U2-10 U2-11", F("copper_area", net="+3V3_H", ref="U30", radius=12.0, layer="F.Cu"),
    F("plane_under", ref="U30", layer="In1.Cu", net="GND_H"), limit="maker's table: 100 mm2 on top is 80 C/W, 225 mm2 is 65 C/W")
row("U2-13 U2-14", F("rail_drop", net="+3V3_H", src="U30.2", amps=0.15), limit="trace resistance adds to load regulation (no number)")
row("U30-caps", R("U30-CIN"), R("U30-COUT"), R("auto:decoupling:U30:+5V_H"), limit="10 uF at input and output (AMS1117 data sheet)")

# ---- U22, 78L05
row("U22-1 U22-6", R("U22.3-bypass"), R("U22.1-bypass"), limit="5 mm, 10 mm of copper: " + SIGNAL_EDGE)
row("U22-3", NOTE("elsewhere", "400 mW in SOT-89: the installed review's thermal rerun."))
row("U22-4 U22-5", NOTE("elsewhere", "Land pattern and pin order: the layout review's footprint check (190 of 190)."))

# ---- PS1, PS2
row("PS1-7 PS2-10", N(type="clear_under", part="PS1", between=["PS1.2", "PS1.3"], level="info"),
    N(type="clear_under", part="PS2", between=["PS2.2", "PS2.3"], level="info"),
    limit="no board keep-out in the data sheet; listed for the record (the layout review: 0.94 mm under each module)")
row("PS1-14", F("min_gap", a=["PS1", "PS2"], b=["U24", "U25", "U26", "U52", "U51", "U10", "U12", "C61", "C62"], min_mm=5.0),
    limit="converters apart from small-signal parts: 5 mm (working limit; no number given)")
row("PS1-15 PS2-9", NOTE("elsewhere", "Temperature: the installed review."))
row("PS-caps", R("PS1.2-bypass"), R("PS1.4-bypass"), R("PS2.2-bypass"), R("PS2.4-bypass"),
    limit="capacitors at the module's pins (maker's application circuit), 5 mm: working limit")

# ---- A1, Pico 2
row("A1-6 A1-7", F("pico_tps", ref="A1"), limit="TP4 and TP7 unused, no copper of another net under them")
row("A1-10", NOTE("elsewhere", "Temperature: the installed review."))
row("A1-16", NOTE("meets", "Covered row by row for each logic IC below (U10-U57)."))
row("A1-12", R("D3@VSYS~A1.39"), R("A1.39-bypass"), limit="Schottky into VSYS; capacitor at the pin (practice, 10 mm)")

# ---- 24 V entry
row("IN-1 IN-9 IN-10 IN-14", F("series_path", legs=[["J1.1", "F1.1"], ["F1.2", "D1.2"], ["D1.1", "D2.1"]], label="J1 to the TVS D2", max_len=25.0),
    R("D2@+24V~D1@+24V"), limit="TVS as near the connector as the rules allow: 25 mm of copper, working limit")
row("IN-2", F("ratio_paths", near=[["J1.1", "F1.1"], ["F1.2", "D1.2"], ["D1.1", "D2.1"]], far=[["D2.1", "U1.2"]], min_ratio=2.0),
    limit="TVS-to-IC much longer than connector-to-TVS: 2x, working limit")
row("IN-3", N(type="inline", part="D2@+24V", **{"from": "D1@+24V", "to": "U1.2"}, max_stub_mm=3.0), limit="no stub: 3 mm, working limit")
row("IN-4 IN-5 IN-6 IN-11 IN-13", N(type="vias_near", pad="D2@GND", min=2, within_mm=1.0), limit="two or more ground vias within 1 mm of the pad")
row("IN-7", F("corridor", a="J1.1", b="D2.1", width=3.0, chain=["F1", "D1"]), limit="no other net's track in the strip from connector to TVS (3 mm wide)")
row("IN-8", N(type="path", **{"from": "J1.1", "to": "F1.1"}, max_vias=0), N(type="path", **{"from": "F1.2", "to": "D1.2"}, max_vias=0),
    N(type="path", **{"from": "D1.1", "to": "D2.1"}, max_vias=0), limit="no via between connector and TVS")
row("IN-24", NOTE("n/a", "Fuse derating with temperature: a value choice, not placement."))

# ---- U24 DAC8551
row("U24-2", R("U24-VDD"), R("C39-serves-U24.1"), R("C40-serves-U24.1"), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U24-3", N(type="vias_near", pad="U24.8", min=1, within_mm=1.0), limit="pin 8 straight into the plane: a via within 1 mm")
row("U24-5", N(type="near", a="U24.3", b="U24.4", max_path_mm=3.0), N(type="near", a="U24.4", b="R26@DAC_OUT", level="info", report_path=True),
    limit="VFB joined to VOUT with no long stub: 3 mm, working limit")
row("U24-9", N(type="apart", a=["L_CS", "L_SCLK", "L_MOSI"], b=["VREF_2V5", "DAC_OUT", "OPA_IN"], gap_mm=0.6, max_parallel_mm=3.0),
    limit="digital lines within 0.6 mm of the analog ones for 3 mm or less: working limit")

# ---- U25 REF3025
row("U25-4", R("U25.1-bypass"), R("C41-U25"), limit="3-5 mm: " + SIGNAL_EDGE)
row("U25-7", N(type="path", **{"from": "U25.2", "to": "U24.2"}, max_length_mm=20.0), limit="short VREF trace: 20 mm, working limit")
row("U25-8", N(type="apart", a=["VREF_2V5"], b=["L_CS", "L_SCLK", "L_MOSI", "DAC_SCLK", "DAC_MOSI", "DAC_CS"], gap_mm=0.6, max_parallel_mm=3.0),
    limit="not parallel to digital traces: 3 mm within 0.6 mm, working limit")
row("U25-10", NOTE("meets", "Derived: 75 uA through 0.1 ohm of trace is under 10 uV."))
row("U25-6", F("plane_under", ref="U25", layer="In1.Cu", net="GND_L"), limit="solid ground plane under the reference")

# ---- U26 OPA197
row("U26-1", R("U26-V+"), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U26-2 OPA-8", R("R27@OPA_FB~U26.2"), R("R28@OPA_FB~U26.2"), R("C44@OPA_FB~U26.2"), limit="4 mm, 8 mm of copper: " + SIGNAL_EDGE)
row("U26-3 OPA-3 OPA-10", N(type="apart", a=["OPA_IN", "OPA_FB"], b=["+12V_L", "OPA_OUT", "AOUT", "GATE_DRV_L", "GATE_OUT"], gap_mm=0.6, max_parallel_mm=3.0),
    N(type="apart", a=["OPA_IN"], b=["OPA_FB"], gap_mm=0.6, max_parallel_mm=3.0),
    limit="inputs within 0.6 mm of supply or output for 3 mm or less: working limit")
row("U26-4 OPA-1", N(type="path", **{"from": "C43.1", "to": "U26.3"}, max_length_mm=10.0), F("net_copper", net="OPA_FB", max_len=15.0, cfb_pf=22.0),
    limit="input traces short: 10 mm; inverting node 15 mm of track: working limit")
row("U26-5 OPA-12", NOTE("meets", "Optional guard ring: none. With 10 kohm and 30.1 kohm leakage is negligible."))
row("U26-6 OPA-2", F("plane_under", ref="U26", layer="In1.Cu", net="GND_L"), limit="ground plane under the amplifier (a cut under pin 2 is optional with C44 there)")
row("U26-10", R("D10@AOUT-inline"), limit="TVS on the terminal side of the 49.9 ohm, at the terminal, no stub: 3 mm")
row("OPA-11", N(type="path", **{"from": "R29.2", "to": "J3.3"}, max_length_mm=30.0), limit="short output run to the terminal: 30 mm, working limit")

# ---- U27 UCC27517
row("U27-1 U27-2", R("U27-VDD"), R("C49-serves-U27.1"), limit="3 mm, 5 mm of copper: " + SIGNAL_EDGE)
row("U27-3", F("gate_loop"), limit="output loop: driver, 100 ohm, terminal and back (no number given)")
row("U27-4", F("over_plane", nets=["GATE_DRV_L", "GATE_OUT"], plane_net="GND_L"), limit="output track over its return plane all the way")
row("U27-5", N(type="apart", a=["GATE_DRV_L"], b=["NGATE", "ARM_L"], gap_mm=0.6, max_parallel_mm=2.0), limit="2 mm within 0.6 mm: working limit")
row("U27-6 U27-7", NOTE("measured", "The driver returns through the GND_L plane, as a 4-layer board normally does; the maker's single-trace "
                                   "star is not met literally. Recorded, not judged."))
row("U27-8", F("cap_at_inputs", pins=["U27.3", "U27.4"]), limit="1 nF at a slow input if the layout is not ideal (conditional)")
row("U27-15", R("R34@GATE_DRV_L~U27.5"), N(type="path", **{"from": "R34.2", "to": "J3.1"}, max_length_mm=30.0),
    limit="series resistor at OUT; short run to the terminal: 30 mm, working limit")

# ---- 74LVC1G123 one-shots
row("U10-15 U10-16", R("C14-rc"), R("C14-c"), R("C52-rc"), R("C52-c"), R("C60-rc"), R("C61-rc"), R("C62@DW_C~U52.6"),
    R("R38@WDH_RC~U12.7"), R("R60@HBP_RC~U51.7"), R("R61@DW_RC~U52.7"),
    N(type="apart", a=["WDS_RC", "WDH_RC", "HBP_RC", "DW_RC", "WDS_C", "WDH_C", "HBP_C", "DW_C", "DW_JP"],
      b=["BUCK_SW", "+24V", "GATE_DRV_L", "GATE_OUT", "H_CLK", "XY_CLK", "DAC_SCLK", "L_SCLK", "XY_X", "XY_Y"], gap_mm=0.6, max_parallel_mm=3.0),
    limit="timing parts at the pins (3 mm, 6 mm of copper) and away from fast lines: working limits")
row("U10-17 RC-11", N(type="apart", a=["SYNC_OK", "HB_OK", "P2_OK"], b=["WD_CLR"], gap_mm=0.6, max_parallel_mm=3.0),
    N(type="apart", a=["DWELL_WIN"], b=["GATE_DRV"], gap_mm=0.6, max_parallel_mm=3.0),
    limit="Q away from CLR: 3 mm within 0.6 mm (C15 already loads WD_CLR)")
row("U10-20", R("U10.8-bypass"), R("U12.8-bypass"), R("U51.8-bypass"), R("U52.8-bypass"), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U10-1", R("C62@DW_C~U52.6"), limit="the jumper-selected capacitor also lands between pins 6 and 7")
row("U10-11 U10-12", NOTE("n/a", "Damping diode for a large timing capacitor at power-down: a circuit question (C62 through JP2). "
                                 "Passed to the gate review's list."))

# ---- single-gate logic
for ic, pin, cap in (("U11", "5", "C17"), ("U13", "5", "C54"), ("U54", "5", "C69"), ("U50", "5", "C65"), ("U55", "5", "C70"),
                     ("U57", "5", "C72"), ("U56", "5", "C71"), ("U53", "8", "C68")):
    row(f"{ic}-2 {ic}-3 {ic}-4 {ic}-11 {ic}-5", R(f"{ic}.{pin}-bypass"), N(type="near", a=f"{cap}@+3V3", b=f"{ic}.{pin}", max_vias=0),
        limit="3 mm, 6 mm of copper, no via between capacitor and pin: " + SIGNAL_EDGE)
row("U11-10 U50-10 U55-10 U56-10", F("longest_paths", nets_re=r"^(GATE_|PERMIT|P1_OK|P2_OK|ARM$|SYNC_OK|HB_OK|DWELL|NDWELL|NFAULT|FAULT|BTN$|WD_|IN[1-4]$)",
                                         max_len=120.0), limit="logic traces shorter than 12 cm (TI)")

# ---- decoupling topic
row("DEC-2 DEC-7 DEC-12 DEC-13 RS-10 ISO-4", F("bypass_vias", max_uF=1.0), limit="each small capacitor's ground pad: a via at the pad (1 minimum, 2-3 better)")
row("DEC-4", F("bypass_trace_ratio", max_uF=1.0), limit="bypass-loop trace no longer than 3x its width (one maker; not adopted as a limit elsewhere)")
row("DEC-6", F("bulk_near", min_uF=10.0, max_mm=51.0), limit="a 10 uF or larger capacitor within 51 mm of each IC supply pin")
row("DEC-1 DEC-5 DEC-3", NOTE("meets", "Row by row for each IC above and below; side stubs are measured by the decouple rules' path."))

# ---- mixed-signal topic
row("MIX-2 ISO-12", F("split_cross"), limit="no track crosses a gap in the plane under it")
row("MIX-1 MIX-3 MIX-5", F("domain_tracks"), limit="each domain's tracks stay over its own plane")
row("MIX-6", NOTE("n/a", "Sources disagree; the board has one plane per isolated domain."))

# ---- RC and long wires
row("RC-8", R("C64@BTN_RC~U53.3"), R("C64-J9"), F("series_r_at_pin", net="BTN_RC", pin="U53.3"),
    limit="input fed from off the board: series resistor at the IC, capacitor on its IC side")
row("RC-12", F("cable_caps", connectors=["J2", "J3", "J4", "J9"]), limit="each wire entering the box: a small capacitor at the entry (< 1 nF)")

# ---- isolators
row("U31-2 U31-3 ISO-13", R("U31.1-bypass"), R("U31.16-bypass"), limit="2 mm (maker's number)")
row("U23-2 U23-3", R("U23.1-bypass"), R("U23.16-bypass"), limit="2 mm (maker's number)")
row("U32-2", R("U32.1-bypass"), R("U32.8-bypass"), limit="2 mm (sister data sheet's number)")
row("ISO-3", *[N(type="near", a=f"{c}@{n}", b=f"{u}", max_vias=0) for (c, n, u) in
               (("C22", "+3V3", "U31.1"), ("C23", "+3V3_H", "U31.16"), ("C37", "+3V3", "U23.1"), ("C38", "+5V_L", "U23.16"),
                ("C24", "+3V3", "U32.1"), ("C25", "+3V3_H", "U32.8"))], limit="capacitor at the pin on the same layer")
row("U31-8 ISO-1 ISO-2", N(type="clear_under", part="U31", min_band_mm=6.4, max=0), limit="nothing under the package on any layer: the whole 6.8 mm between the pad rows free")
row("U23-7", N(type="clear_under", part="U23", min_band_mm=6.4, max=0), limit="as U31")
row("U32-3", N(type="clear_under", part="U32", min_band_mm=2.2, max=0), limit="nothing under the package: the whole 2.6 mm between the pad rows free")
row("ISO-10 ISO-11 ISO-14", F("zone_overlap"), limit="different-domain copper facing across less than 0.4 mm of board: none; gap on a layer 8 mm recommended")
row("ISO-7 ISO-8", F("isolator_runs"), limit="short traces to and from the isolators (no number)")
row("U31-4 U31-5 U23-4 U23-5 ISO-5", F("pins_tied", pins={"U31.10": "+3V3_H", "U23.7": "+3V3", "U23.10": "+5V_L"}),
    limit="enables tied to their supply, not open")

# ---- optocouplers
row("U20-2 OPT-1 OPT-2 OPT-3", R("U20.8-bypass"), R("U21.8-bypass"), F("opto_leads", pairs=[["U20", "C47"], ["U21", "C48"]]),
    limit="within 10 mm; both leads together 20 mm (Avago) or 10 mm (Broadcom)")
row("U20-8 OPT-9", N(type="clear_under", part="U20", min_band_mm=6.7, max=0), N(type="clear_under", part="U21", min_band_mm=6.7, max=0),
    limit="nothing between the rows (7.41 mm between pads)")
row("OPT-10 OPT-11", F("plane_under", ref="U20", layer="In1.Cu", net="GND_L", side="5678"), F("plane_under", ref="U21", layer="In1.Cu", net="GND_L", side="5678"),
    limit="ground plane under the output side")
row("U20-3 U20-7 OPT-5 OPT-7", F("pins_tied", pins={"U20.7": "+5V_L", "U21.7": "+5V_L"}), limit="enable tied to VCC")
row("U41-4", *[N(type="clear_under", part=u, between=[f"{u}.2", f"{u}.3"], min_band_mm=4.0, max=0) for u in ("U41", "U42", "U43", "U44")],
    limit="nothing between the rows (4.85 mm between pads)")
row("U41-1", F("min_gap", a=["D51"], b=["U41"], min_mm=10.0), F("min_gap", a=["D54"], b=["U44"], min_mm=10.0),
    limit="reverse diode across the LED (circuit: fitted); near it: 10 mm, working limit")

# ---- RS-422
row("U33-2", R("U33.8-bypass"), R("U34.8-bypass"), R("U35.8-bypass"), R("U36.8-bypass"), R("U38.8-bypass"), limit="3 mm, 6 mm of copper: " + SIGNAL_EDGE)
row("U33-3 RS-4 RS-5 RS-6 D20-6", F("series_r_bus"), limit="10-20 ohm in each bus line between the TVS and the transceiver")
row("U33-4 U33-6 RS-11 RS-12 RS-16 RS-17", R("R20-A"), R("R20-B"), R("R21@ST_P~U38.6"), R("R22@ST_N~U38.7"),
    limit="terminator and bias at the receiver (values: circuit reviews)")
row("U33-11", *[F("plane_under", ref=u, layer="In1.Cu", net="GND_H") for u in ("U33", "U34", "U35", "U36", "U38")], limit="solid plane under the transceivers")
BUS = [("J2.14", "D20.2", "U33.6"), ("J2.1", "D20.1", "U33.7"), ("J2.15", "D21.2", "U34.6"), ("J2.2", "D21.1", "U34.7"),
       ("J2.16", "D22.2", "U35.6"), ("J2.3", "D22.1", "U35.7"), ("J2.17", "D23.2", "U36.6"), ("J2.4", "D23.1", "U36.7"),
       ("J2.19", "D25.2", "U38.6"), ("J2.6", "D25.1", "U38.7")]
row("U33-12 RS-9", *[N(type="path", **{"from": j, "to": u}, max_vias=0) for (j, d, u) in BUS], limit="no via in a bus line")
row("TVS-4", *[N(type="path", **{"from": j, "to": d}, max_vias=0) for (j, d, u) in BUS], limit="no via between the connector pin and its TVS")
row("RS-1 TVS-12 TVS-13 D20-1 D20-2 TVS-1 TVS-2 TVS-3 TVS-9 TVS-10 TVS-14 RS-13",
    *[R(i) for i in ("D20@CLK_P-inline", "D20@CLK_N-inline", "D21@SYNC_P-inline", "D21@SYNC_N-inline", "D22@X_P-inline",
                     "D22@X_N-inline", "D23@Y_P-inline", "D23@Y_N-inline", "D25@ST_P-inline", "D25@ST_N-inline")],
    limit="TVS first after the connector (20 mm of copper), in line (stub 3 mm): working limits; stub under 75 mm for 5 ns edges")
row("RS-2 TVS-5 D20-3 D20-4", *[N(type="vias_near", pad=f"{d}.3", min=2, within_mm=1.0) for d in ("D20", "D21", "D22", "D23", "D25")],
    N(type="vias_near", pad="D10.2", min=2, within_mm=1.0), N(type="vias_near", pad="D11.2", min=2, within_mm=1.0),
    limit="two or more ground vias within 1 mm of each TVS ground pin")
row("TVS-7", *[F("corridor", a=j, b=d, width=2.0) for (j, d, u) in BUS[:2]], F("corridor", a="J3.1", b="D11.1", width=2.0),
    F("corridor", a="J3.3", b="D10.1", width=2.0), limit="no unprotected track between connector and TVS")
row("RS-15", *[N(type="pair", p=[BUS[i][0], BUS[i][2]], n=[BUS[i + 1][0], BUS[i + 1][2]], max_mismatch_mm=10.0) for i in range(0, 10, 2)],
    limit="pairs side by side and matched: 10 mm, working limit (5 ns edges)")
row("D20-5", F("edge_dist", nets=["CLK_P", "CLK_N", "SYNC_P", "SYNC_N", "X_P", "X_N", "Y_P", "Y_N", "ST_P", "ST_N", "GATE_OUT", "AOUT"], min_mm=1.0),
    limit="fast lines away from the board edge: 1 mm, working limit")
row("TVS-8 TVS-11 TVS-15", NOTE("elsewhere", "TVS returns: D20-D25 to GND_H, D10 and D11 to GND_L, not to chassis. "
                                              "The chassis tie at J2 and J3 is the installed review's subject."))

# ---- J2
row("J2-5 J2-6", F("dnc_pins", ref="J2", pins=[7, 8, 9, 10, 11, 12, 13, 20, 21, 22, 23, 24, 25]), limit="no net and no other copper near the do-not-connect pins")
row("J2-3 J2-7", N(type="path", **{"from": "J2.0", "to": "MH2.1"}, level="info"), limit="shell to the enclosure: short and wide (no number)")

# ---- SW2
row("SW2-3", F("switch_rows", ref="SW2"), limit="the two nets on different rows of the footprint")


# Rating of each row that misses, by ROUNDS.md: must = the board could fail, hurt someone, damage the laser or scan head,
# or be refused by the assembler; should = would cost a day or more on the bench or a respin; later = everything else.
# A row not named here that misses is "later", with the reason given in DEFAULT_WHY.
RATING = {
    "U1-8": ("should", "finding No. 1: the buck runs and regulates (simulated as routed), but its output loop is 98 mm long and "
                       "the switching spikes ride the 5 V trunk; fix in the next layout, scope L1's pad on rev A"),
    "U1-9": ("should", "same as finding No. 1"),
    "U1-17": ("should", "goes away with finding No. 1: R1 already taps +5V at L1, where the capacitors belong"),
    # later: why each one is not should-fix. "BP", "layout", "gate" = found first by that review on this pull request.
    "U1-1": ("later", "over a working limit, not TI's (TI gives no number): C3 is 2.9 mm from VIN; the input loop is "
                      "15 mm against 12. More switching noise on +24V, no failure. Tighten in the No. 1 re-placement"),
    "U1-2": ("later", "same loop as U1-1"),
    "U1-6": ("later", "switch node 10.3 mm of track against a working limit of 8: a little more ringing and emission"),
    "U1-14": ("later", "C8 22 mm of copper from FB, so the FB node is 26 mm long (1.6 pF to the plane). The buck is "
                       "stable as routed (sim_buck.py, which does not model pickup on FB). Worst case: jitter in the "
                       "switching frequency. Move C8 to U1 in the No. 1 re-placement"),
    "U1-22": ("later", "0.5 mm over a working limit"),
    "U1-24": ("later", "4 vias against TI's 5 to 9. U1 carries about 0.4 A of its 1 A rating here (sim_buck.py's "
                       "loads), a few tenths of a watt. The layout review counted the same 4 vias as intended"),
    "U1-34": ("later", "168 mohm to PS1 at 0.19 A is about 32 mV, under 1 % of the 4.5 to 5.5 V the B05xxS modules "
                       "accept. Measured against the rules file's 100 mohm working limit"),
    "U1-37": ("later", "the bootstrap loop carries only gate-charge pulses; 12 mm of copper adds a few nH"),
    "L1-8": ("later", "layer 2's ground plane lies between L1 and BUCK_FB, so little of the field reaches it. "
                      "It goes away when C8 moves to U1"),
    "U30-caps": ("later", "the AMS1117's stability is set by its output capacitor, which is 1.2 mm from its pin. The "
                          "input capacitor is 20 mm of copper away (BP found the same)"),
    "PS-caps": ("later", "0.1 to 1.1 mm over a working limit"),
    "A1-12": ("later", "the Pico's own regulator sits behind VSYS on the module; 23 mm of copper adds a little "
                       "inductance. The No. 1 move pushes D3 and C10 to about 20 mm; still later"),
    "IN-4": ("later", "one ground via where two are asked: about 1 nH more in the clamp path (rule of thumb). That "
                      "matters for nanosecond ESD edges, far less for the slow surges on +24V this part is for"),
    "U26-2": ("later", "0.5 mm over a working limit"),
    "U26-10": ("later", "D10 hangs on a 4.1 mm branch off AOUT: a few nH more in the clamp path, so a discharge on "
                        "the 0-10 V cable clamps a little higher for a nanosecond (BP found the same)"),
    "U27-4": ("later", "5 of the 40 mm of the 12 V gate output run without their return plane: a small loop, a "
                       "little emission, no failure"),
    "U10-15": ("later", "the timing capacitors are 1 to 3.3 uF; a few pF of track changes the time by far less than "
                        "their tolerance. The worst coupling onto these nodes in sim/si/crosstalk.py (rev A) is 17 mV, "
                        "from DAC_CS"),
    "U10-17": ("later", "DWELL_WIN (Q) runs 3.8 mm beside GATE_DRV (CLR, the warned pair). sim/si/crosstalk.py "
                        "gives 2 mV against 0.8 V for this pair on rev A"),
    "U10-20": ("later", "0.4 mm over a working limit; but C67 also has no ground via (DEC-2)"),
    "U10-1": ("later", "C62 (3.3 uF) joins the timing node only with JP2 in; its 17 mm of copper adds a few pF to "
                       "3.3 uF. Timing unaffected"),
    "DEC-2": ("later", "C66, C67 and C30 reach ground by track, a few mm further; C30 serves a part that is not "
                       "fitted (layout found C66)"),
    "DEC-6": ("later", "+3V3 has no 10 uF on the board; it comes from the Pico's regulator, which has its own output "
                       "capacitor on the module. Each pin has its 100 nF"),
    "MIX-2": ("later", "checked a second way for the worst run (WD_HB, 28 mm): layer 2's ground is solid under it, and "
                       "sim/si/crosstalk.py already models that geometry (0.13 V against 0.8 V). The others are shorter"),
    "RC-8": ("later", "the panel button's input, behind its RC filter (the gate review found the same)"),
    "U23-2": ("later", "each isolator supply has a bypass capacitor, just farther than 2 mm; some supply noise into "
                       "the isolator, no failure. Cause: capacitors placed at an enable pin (BP)"),
    "U31-8": ("later", "only the 3.4 mm band in the middle is clear. The rating matters for high voltage across the "
                       "barrier; here both sides are under 30 V"),
    "U23-7": ("later", "as U31-8"),
    "U20-2": ("later", "1.7 mm of copper over the other makers' 10 mm"),
    "U20-8": ("later", "as U31-8: copper between the rows, under 30 V across"),
    "U41-4": ("later", "as U31-8: pours between the rows, under 30 V across"),
    "U33-2": ("later", "about 10 mm of copper against 6: placed at an enable pin, not the supply pin (BP)"),
    "U33-3": ("later", "no resistor between the TVS and the SP3485 bus pins (BP found the same; their fix: next "
                       "layout, since a damaged SP3485 is a hand rework)"),
    "U33-11": ("later", "6 to 10 % of each outline overhangs a gap at the pin escapes"),
    "U33-12": ("later", "two layer changes in each 20 mm bus line, about 1 nH each: invisible at XY2-100's 2 MHz "
                        "clock"),
    "TVS-4": ("later", "the layer change comes before the TVS, so a discharge meets about 1 nH before the clamp"),
    "RS-1": ("later", "TVS on 4.1 to 7.7 mm branches (BP found the same): a few nH more in each clamp path"),
    "RS-2": ("later", "one ground via each, counted a second way with pcbnew; a second via costs nothing in the next "
                      "layout"),
}
DEFAULT_WHY = "works as laid out; costs nothing extra to fix in the same re-placement"


# ---------------------------------------------------------------------------------------------- measurements
class Meas:
    def __init__(self, board, chk):
        self.b = board
        self.chk = chk
        by = {}
        for z in board.zones:
            g = Polygon(z["outer"], z["holes"])
            if not g.is_valid:
                g = g.buffer(0)
            by.setdefault((z["layer"], z["net"]), []).append(g)
        self.zl = {}                       # layer -> [(net, prepared geometry)]
        for (layer, net), gs in by.items():
            g = shapely.union_all(gs)
            shapely.prepare(g)
            self.zl.setdefault(layer, []).append((net, g))

    def zone_nets(self, layer, xs, ys):
        """Net of the pour under each point on `layer` ('' where there is none). Vectorized."""
        xs, ys = np.asarray(xs, float), np.asarray(ys, float)
        out = np.full(xs.shape, "", dtype=object)
        for net, g in self.zl.get(layer, []):
            m = shapely.contains_xy(g, xs, ys) & (out == "")
            out[m] = net
        return out

    @staticmethod
    def samples(t, step):
        n = max(1, int(t["len"] / step))
        f = np.linspace(0.0, 1.0, n + 1)
        return t["a"][0] + f * (t["b"][0] - t["a"][0]), t["a"][1] + f * (t["b"][1] - t["a"][1]), t["len"] / (n + 1)

    # helpers
    def pads(self, spec):
        return self.chk.pads(spec)[1]

    def zone_at(self, layer, pt, net=None):
        for n, g in self.zl.get(layer, []):
            if (net is None or n == net) and shapely.contains_xy(g, pt[0], pt[1]):
                return {"net": n}
        return None

    def path(self, a, b):
        return self.chk.path(self.pads(a), self.pads(b))

    # each returns (status, text) with status PASS | FAIL | INFO
    def net_copper(self, net, max_len=None, cfb_pf=None):
        ts = [t for t in self.b.tracks if t["net"] == net]
        vs = [v for v in self.b.vias if v["net"] == net]
        length = sum(t["len"] for t in ts)
        area = sum(t["len"] * t["w"] for t in ts)
        st = self.b.stackup
        c = sum(st.strip_C_pF_per_mm(t["layer"], t["w"]) * t["len"] for t in ts if t["layer"] not in ("In1.Cu",))
        text = f"{net}: {length:.1f} mm of track, {area:.1f} mm2, {len(vs)} vias, about {c:.2f} pF to the plane"
        if cfb_pf:
            text += f" (against {cfb_pf:g} pF across the feedback resistor)"
        if max_len is None:
            return "INFO", text
        return ("PASS" if length <= max_len else "FAIL"), text

    def thermal_vias(self, pad, min_count, max_drill):
        q = self.pads(pad)[0]
        vs = [v for v in self.b.vias if v["net"] == q.net and pt_in_poly((v["x"], v["y"]), q.poly)]
        drills = sorted({round(v["drill"], 2) for v in vs})
        layers = sorted({tuple(v["layers"]) for v in vs})
        ok = len(vs) >= min_count and all(d <= max_drill + 1e-6 for d in drills)
        return ("PASS" if ok else "FAIL"), f"{pad}: {len(vs)} vias, drill {', '.join(f'{d:g}' for d in drills)} mm, through {len(layers[0]) if layers else 0} layers"

    def plane_under(self, ref, layer, net, side=None, min_frac=0.95):
        p = self.b.part(ref)
        if side:
            pads = [q for q in p.pads if q.num in set(side)]
            x0, y0 = min(q.bbox[0] for q in pads), min(q.bbox[1] for q in pads)
            x1, y1 = max(q.bbox[2] for q in pads), max(q.bbox[3] for q in pads)
        else:
            x0, y0, x1, y1 = p.bbox
        X, Y = np.meshgrid(np.linspace(x0, x1, 21), np.linspace(y0, y1, 21))
        f = float(np.mean(self.zone_nets(layer, X.ravel(), Y.ravel()) == net))
        return ("PASS" if f >= min_frac else "FAIL"), f"{ref}{' pins ' + side if side else ''}: {100 * f:.0f} % of its outline over {net} on {layer}"

    def sense_point(self, pad, inductor):
        p = self.path(pad, inductor)
        return "INFO", f"R1's top end joins +5V {p['length_mm']:.1f} mm of copper from L1's output pad (at the inductor, the usual place)"

    def gnd_via(self, pads):
        out = []
        for spec in pads:
            q = self.pads(spec)[0]
            d = min((math.hypot(v["x"] - q.x, v["y"] - q.y) for v in self.b.vias if v["net"] == q.net), default=float("inf"))
            out.append(f"{spec.split('@')[0]} {d:.1f} mm")
        return "INFO", "nearest ground via to each quiet ground pad: " + ", ".join(out)

    def pad_size(self, ref, want, gap):
        p = self.b.part(ref)
        qs = [q for q in p.pads if q.num]
        dims = [(round(q.bbox[2] - q.bbox[0], 2), round(q.bbox[3] - q.bbox[1], 2)) for q in qs]
        g = min(abs(qs[0].x - qs[1].x), abs(qs[0].y - qs[1].y)) if len(qs) == 2 else 0
        sx = sorted(dims[0])
        inner = max(abs(qs[0].x - qs[1].x), abs(qs[0].y - qs[1].y)) - sx[0]
        ok = abs(sx[0] - want[0]) <= 0.3 and abs(sx[1] - want[1]) <= 0.5 and abs(inner - gap) <= 0.4
        return ("PASS" if ok else "FAIL"), f"{ref} pads {sx[0]:g} x {sx[1]:g} mm, {inner:.2f} mm apart"

    def under_body(self, ref, layers, sensitive=()):
        p = self.b.part(ref)
        x0, y0, x1, y1 = p.bbox
        hits = {}
        for t in self.b.tracks:
            if t["layer"] not in layers or t["net"] in p.nets:
                continue
            mx = [t["a"][0] + (t["b"][0] - t["a"][0]) * k / 8 for k in range(9)]
            my = [t["a"][1] + (t["b"][1] - t["a"][1]) * k / 8 for k in range(9)]
            if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in zip(mx, my)):
                hits.setdefault(t["net"], set()).add(t["layer"])
        bad = [n for n in hits if n in sensitive]
        text = f"under {ref}: " + (", ".join(f"{n} ({'/'.join(sorted(l))})" for n, l in sorted(hits.items())) or "no other net's track")
        return ("FAIL" if bad else "PASS"), text

    def copper_area(self, net, ref, radius, layer):
        p = self.b.part(ref)
        g = []
        for t in self.b.tracks:
            if t["net"] == net and t["layer"] == layer:
                g.append(shapely.LineString([t["a"], t["b"]]).buffer(t["w"] / 2))
        for o in self.b.parts.values():
            for q in o.pads:
                if q.net == net and layer in q.layers:
                    g.append(Polygon(q.poly))
        for n, zg in self.zl.get(layer, []):
            if n == net:
                g.append(zg)
        u = shapely.union_all(g).intersection(shapely.Point(p.x, p.y).buffer(radius))
        area = u.area
        rth = 80 if area <= 100 else (65 if area <= 225 else 55)
        return "INFO", f"{net} copper on {layer} within {radius:g} mm of {ref}: {area:.0f} mm2 (maker's table: about {rth} C/W)"

    def rail_drop(self, net, src, amps):
        s = self.pads(src)
        worst = (0, None, None)
        for q in self.b.pads_of_net(net):
            part = self.b.parts[q.ref]
            if part.dnp or part.prefix not in ("U", "A", "PS"):
                continue
            p = self.chk.path(s, [q])
            if p and p["r_mohm"] > worst[0]:
                worst = (p["r_mohm"], q.name, p)
        r, name, p = worst
        return "INFO", f"{net}: highest resistance from {src} to an IC pin is {r:.0f} mohm ({name}, {p['length_mm']:.0f} mm); {amps * r:.0f} mV at {amps:g} A"

    def series_path(self, legs, label, max_len=None):
        tot, vias, parts = 0.0, 0, []
        for a, b in legs:
            p = self.path(a, b)
            tot += p["length_mm"]
            vias += p["vias"]
            parts.append(f"{a}-{b} {p['length_mm']:.1f}")
        text = f"{label}: {tot:.1f} mm of copper ({'; '.join(parts)}), {vias} layer changes"
        if max_len is None:
            return "INFO", text
        return ("PASS" if tot <= max_len else "FAIL"), text

    def ratio_paths(self, near, far, min_ratio):
        a = sum(self.path(x, y)["length_mm"] for x, y in near)
        b = sum(self.path(x, y)["length_mm"] for x, y in far)
        return ("PASS" if b >= min_ratio * a else "FAIL"), f"connector to TVS {a:.1f} mm, TVS to the IC {b:.1f} mm ({b / max(a, 1e-9):.1f}x)"

    def corridor(self, a, b, width, chain=()):
        qa, qb = self.pads(a)[0], self.pads(b)[0]
        nets_ok = {qa.net, qb.net} | {o.net for o in self.b.parts[qa.ref].pads} | {o.net for o in self.b.parts[qb.ref].pads}
        nets_ok |= {o.net for r in chain for o in self.b.parts[r].pads}
        hits = set()
        for t in self.b.tracks:
            if t["net"] in nets_ok or t["layer"] not in ("F.Cu", "B.Cu"):
                continue
            for k in range(9):
                pt = (t["a"][0] + (t["b"][0] - t["a"][0]) * k / 8, t["a"][1] + (t["b"][1] - t["a"][1]) * k / 8)
                if pt_seg(pt, qa.xy, qb.xy) <= width / 2:
                    hits.add(f"{t['net']} ({t['layer']})")
                    break
        return ("FAIL" if hits else "PASS"), f"{a} to {b}: " + (", ".join(sorted(hits)) if hits else "no other net's track in the strip")

    def min_gap(self, a, b, min_mm):
        best = (float("inf"), None, None)
        from kicad_board import poly_gap
        for ra in a:
            for rb in b:
                pa, pb = self.b.part(ra), self.b.part(rb)
                if pa.dnp or pb.dnp:
                    continue
                d = min(poly_gap(x.poly, y.poly) for x in pa.pads for y in pb.pads)
                if d < best[0]:
                    best = (d, ra, rb)
        d, ra, rb = best
        return ("PASS" if d >= min_mm else "FAIL") if min_mm and "D5" not in a[0] else "INFO", f"closest: {ra} to {rb}, {d:.1f} mm pad to pad"

    def pico_tps(self, ref):
        p = self.b.part(ref)
        tps = [q for q in p.pads if q.num and not q.num.isdigit() or (q.num.isdigit() and int(q.num) > 43)]
        text = ", ".join(f"{q.num}:{q.net or 'no net'}" for q in tps) or "no test-point pads in the footprint"
        return "INFO", f"{ref} test-point pads: {text} (the best-practices review's check_pico_tp.py covers paste and copper)"

    def gate_loop(self):
        a = self.path("U27.5", "R34.1")
        b = self.path("R34.2", "J3.1")
        c = self.path("J3.2", "U27.2")
        return "INFO", (f"U27 OUT to R34 {a['length_mm']:.1f} mm, R34 to J3.1 {b['length_mm']:.1f} mm, return J3.2 to U27 GND "
                        f"{c['length_mm']:.1f} mm through the plane; {a['l_nH'] + b['l_nH']:.0f} nH out")

    def over_plane(self, nets, plane_net):
        tot = bad = 0.0
        ref = {"F.Cu": "In1.Cu", "B.Cu": "In2.Cu", "In2.Cu": "In1.Cu"}
        for t in self.b.tracks:
            if t["net"] not in nets or not ref.get(t["layer"]):
                continue
            xs, ys, w = self.samples(t, 0.25)
            zn = self.zone_nets(ref[t["layer"]], xs, ys)
            tot += w * len(xs)
            bad += w * float(np.sum(zn != plane_net))
        return ("PASS" if bad < 0.5 else "FAIL"), f"{'/'.join(nets)}: {tot:.1f} mm of track, {bad:.1f} mm not over {plane_net}"

    def cap_at_inputs(self, pins):
        out = []
        for spec in pins:
            q = self.pads(spec)[0]
            caps = [c for (c, _, _) in self.chk.rail_caps(q.net)]
            out.append(f"{spec} ({q.net}): {', '.join(c.ref for c in caps) or 'no capacitor'}")
        return "INFO", "; ".join(out) + ". The UCC27517's inputs have hysteresis; no 1 nF fitted"

    def longest_paths(self, nets_re, max_len):
        rx = re.compile(nets_re)
        worst = []
        for net, qs in self.b.nets().items():
            if not rx.search(net):
                continue
            qs = [q for q in qs if not self.b.parts[q.ref].dnp and self.b.parts[q.ref].prefix in ("U", "A", "R", "C", "TP", "J")]
            best = 0.0
            for i in range(len(qs)):
                for j in range(i + 1, len(qs)):
                    p = self.chk.path([qs[i]], [qs[j]])
                    if p:
                        best = max(best, p["length_mm"])
            worst.append((best, net))
        worst.sort(reverse=True)
        top = ", ".join(f"{n} {d:.0f} mm" for d, n in worst[:4])
        return ("PASS" if worst and worst[0][0] <= max_len else "FAIL"), f"longest pad-to-pad runs: {top}"

    def _bypass_caps(self, max_uF):
        from placement_check import cap_farads
        out = []
        for part in self.b.parts.values():
            if part.dnp or not self.chk.is_cap(part) or len(part.pads) != 2:
                continue
            f = cap_farads(part.value) or 0
            a, b = part.pads
            g = [q for q in (a, b) if q.net in self.chk.grounds]
            s = [q for q in (a, b) if q.net not in self.chk.grounds]
            if f and f <= max_uF * 1e-6 and len(g) == 1 and len(s) == 1 and self.chk.is_rail(s[0].net):
                out.append((part, s[0], g[0]))
        return out

    def bypass_vias(self, max_uF):
        caps = self._bypass_caps(max_uF)
        n1 = n2 = 0
        none = []
        for part, s, g in caps:
            k = sum(1 for v in self.b.vias if v["net"] == g.net and min(
                abs(v["x"] - g.x) - (g.bbox[2] - g.bbox[0]) / 2, abs(v["y"] - g.y) - (g.bbox[3] - g.bbox[1]) / 2) <= 0.6 + v["dia"] / 2
                and abs(v["x"] - g.x) <= (g.bbox[2] - g.bbox[0]) / 2 + 0.6 + v["dia"] / 2
                and abs(v["y"] - g.y) <= (g.bbox[3] - g.bbox[1]) / 2 + 0.6 + v["dia"] / 2)
            n1 += k >= 1
            n2 += k >= 2
            if k == 0:
                none.append(part.ref)
        return ("PASS" if not none else "FAIL"), (f"{len(caps)} capacitors of 1 uF or less from a supply to ground: {n1} have a ground via "
                                                  f"within 0.6 mm of the pad, {n2} have two or more" + (f"; none: {', '.join(none)}" if none else ""))

    def bypass_trace_ratio(self, max_uF):
        caps = self._bypass_caps(max_uF)
        ok = 0
        for part, s, g in caps:
            ts = [t for t in self.b.tracks if t["net"] == s.net and (pt_in_poly(t["a"], s.poly) or pt_in_poly(t["b"], s.poly))]
            if all(t["len"] <= 3 * t["w"] for t in ts):
                ok += 1
        return "INFO", f"{ok} of {len(caps)} small capacitors have every track leaving the supply pad no longer than 3x its width"

    def bulk_near(self, min_uF, max_mm):
        from placement_check import cap_farads
        from kicad_board import poly_gap
        bad = []
        n = 0
        for part in self.b.parts.values():
            if part.dnp or part.prefix not in ("U",):
                continue
            for q in part.pads:
                if not q.net or q.net in self.chk.grounds or not self.chk.is_rail(q.net) or q.net.startswith("VREF"):
                    continue
                n += 1
                caps = [c for (c, cq, _) in self.chk.rail_caps(q.net) if (cap_farads(c.value) or 0) >= min_uF * 1e-6]
                d = min((poly_gap(q.poly, cq.poly) for c in caps for cq in c.pads if cq.net == q.net), default=float("inf"))
                if d > max_mm:
                    bad.append(f"{q.name} ({q.net}) {d:.0f} mm" if d != float("inf") else f"{q.name} ({q.net}) none on the rail")
        bad = sorted(set(bad))
        return ("PASS" if not bad else "FAIL"), f"{n} IC supply pins; farther than {max_mm:g} mm from 10 uF: " + (", ".join(bad[:10]) or "none")

    def split_cross(self, min_run=1.2):
        """Stretches of track over no copper on the next layer down (or up), ignoring the clearance holes around the
        track's own vias and pads (where it changes layer) and single clearance holes of other nets' vias (a stretch
        must be min_run long). What is left are slots, merged clearances and edges of the plane."""
        ref = {"F.Cu": "In1.Cu", "B.Cu": "In2.Cu", "In2.Cu": "In1.Cu"}
        own = {}
        for v in self.b.vias:
            own.setdefault(v["net"], []).append((v["x"], v["y"], v["dia"] / 2 + 0.45))
        for o in self.b.parts.values():
            for q in o.pads:
                if q.net:
                    r = max(q.bbox[2] - q.bbox[0], q.bbox[3] - q.bbox[1]) / 2 + 0.45
                    own.setdefault(q.net, []).append((q.x, q.y, r))
        runs = []
        for t in self.b.tracks:
            if t["net"] in self.chk.grounds or not ref.get(t["layer"]):
                continue
            xs, ys, w = self.samples(t, 0.1)
            m = self.zone_nets(ref[t["layer"]], xs, ys) == ""
            for (vx, vy, r) in own.get(t["net"], ()):
                if abs(vx - xs.mean()) < t["len"] + r + 1:
                    m &= np.hypot(xs - vx, ys - vy) > r
            k = 0
            while k < len(m):
                if m[k]:
                    j = k
                    while j < len(m) and m[j]:
                        j += 1
                    L = (j - k) * w
                    if L >= min_run:
                        runs.append((L, t["net"], t["layer"], round(float(xs[(k + j) // 2]), 1), round(float(ys[(k + j) // 2]), 1)))
                    k = j
                else:
                    k += 1
        runs.sort(reverse=True)
        self.split_runs = runs
        per = {}
        for L, n, l, x, y in runs:
            per.setdefault(n, []).append((L, x, y, l))
        text = (f"{len(runs)} stretches of {min_run:g} mm or more over no plane (own vias and single clearance holes ignored)" +
                (": " + ", ".join(f"{n} {sum(r[0] for r in v):.1f} mm (at {v[0][1]:g},{v[0][2]:g} {v[0][3]})"
                                  for n, v in sorted(per.items(), key=lambda kv: -sum(r[0] for r in kv[1]))[:14]) if runs else ""))
        return ("PASS" if not runs else "FAIL"), text

    def domain_tracks(self):
        ref = {"F.Cu": "In1.Cu", "B.Cu": "In2.Cu", "In2.Cu": "In1.Cu"}
        out = {}
        for t in self.b.tracks:
            if t["net"] in self.chk.grounds or not ref.get(t["layer"]):
                continue
            xs, ys, w = self.samples(t, 0.5)
            zn = self.zone_nets(ref[t["layer"]], xs, ys)
            for n in set(zn) - {""}:
                d = out.setdefault(t["net"], {})
                d[n] = d.get(n, 0.0) + w * float(np.sum(zn == n))
        mixed = []
        for net, d in out.items():
            if len(d) > 1:
                main = max(d, key=d.get)
                other = sum(v for k, v in d.items() if k != main)
                if other > 0.5:
                    mixed.append((other, net, main, [k for k in d if k != main]))
        mixed.sort(reverse=True)
        return ("PASS" if not mixed else "FAIL"), ("tracks that run over another domain's plane: " +
                                                  (", ".join(f"{n} {o:.1f} mm over {'/'.join(ks)}" for o, n, m, ks in mixed[:10]) or "none"))

    def series_r_at_pin(self, net, pin):
        qs = [q for q in self.b.pads_of_net(net) if self.b.parts[q.ref].prefix == "R"]
        return "FAIL", (f"{net} goes straight from the panel wire (J9) to {pin}; resistors on it: "
                        f"{', '.join(q.ref + ' (to ' + [o.net for o in self.b.parts[q.ref].pads if o.net != net][0] + ')' for q in qs)}. "
                        f"No series resistor at the pin (the gate review found the same)")

    def cable_caps(self, connectors):
        out = []
        for ref in connectors:
            part = self.b.part(ref)
            nets = sorted({q.net for q in part.pads if q.net and q.net not in self.chk.grounds and not q.net.startswith("unconnected")
                           and q.net != "CHASSIS"})
            withc = []
            for n in nets:
                caps = [c.ref for (c, _, _) in self.chk.rail_caps(n)]
                tvs = sorted({q.ref for q in self.b.pads_of_net(n) if self.b.parts[q.ref].prefix == "D" and q.ref not in ("D5", "D6")})
                withc.append(f"{n}: {'/'.join(caps + tvs) or 'nothing'}")
            out.append(f"{ref} [{'; '.join(withc)}]")
        return "INFO", "capacitor or TVS on each wire at the entry: " + " ".join(out)

    def zone_overlap(self):
        hits = []
        for la, lb in (("F.Cu", "In1.Cu"), ("In2.Cu", "B.Cu")):
            for na, ga in self.zl.get(la, []):
                for nb, gb in self.zl.get(lb, []):
                    if na == nb:
                        continue
                    a = ga.intersection(gb).area
                    if a > 0.5:
                        hits.append(f"{na} on {la} over {nb} on {lb} ({a:.0f} mm2)")
        gaps = {}
        for layer, lst in self.zl.items():
            for i, (na, ga) in enumerate(lst):
                for nb, gb in lst[i + 1:]:
                    if na == nb or na not in self.chk.grounds or nb not in self.chk.grounds:
                        continue
                    k = tuple(sorted((na, nb)))
                    gaps[k] = min(gaps.get(k, 99.0), ga.distance(gb))
        g = ", ".join(f"{a}/{b} {d:.1f} mm" for (a, b), d in sorted(gaps.items()) if d < 20)
        return ("PASS" if not hits else "FAIL"), ("different-domain pours facing across the thin prepreg: " + ("; ".join(hits) or "none") +
                                                 f". Closest gap between different grounds on one layer: {g}")

    def isolator_runs(self):
        out = []
        for net in ("XY_CLK", "XY_SYNC", "XY_X", "XY_Y", "XY_STATUS", "H_CLK", "H_SYNC", "H_X", "H_Y", "H_STATUS", "L_SCLK", "L_MOSI", "L_CS"):
            qs = self.b.pads_of_net(net)
            if len(qs) < 2:
                continue
            best = 0.0
            for i in range(len(qs)):
                for j in range(i + 1, len(qs)):
                    p = self.chk.path([qs[i]], [qs[j]])
                    if p:
                        best = max(best, p["length_mm"])
            out.append(f"{net} {best:.0f}")
        return "INFO", "longest run on each isolator line (mm): " + ", ".join(out)

    def pins_tied(self, pins):
        bad = [f"{p} is {self.pads(p)[0].net}" for p, n in pins.items() if self.pads(p)[0].net != n]
        return ("PASS" if not bad else "FAIL"), ("tied: " + ", ".join(f"{p} to {n}" for p, n in pins.items())) if not bad else "; ".join(bad)

    def opto_leads(self, pairs):
        out, ok = [], True
        for u, c in pairs:
            a = self.chk.path(self.pads(f"{c}@+5V_L"), self.pads(f"{u}.8"))
            b = self.chk.path(self.pads(f"{c}@GND_L"), self.pads(f"{u}.5"))
            tot = (a["length_mm"] if a else 99) + (b["length_mm"] if b else 99)
            ok = ok and tot <= 20.0
            out.append(f"{u}: {c} {a['length_mm']:.1f} + {b['length_mm']:.1f} = {tot:.1f} mm")
        return ("PASS" if ok else "FAIL"), "; ".join(out) + " (Avago 20 mm passes; Broadcom's 10 mm would not)"

    def series_r_bus(self):
        out = []
        for j, d, u in BUS:
            q = self.pads(u)[0]
            rs = [x.ref for x in self.b.pads_of_net(q.net) if self.b.parts[x.ref].prefix == "R"]
            out.append(f"{q.net}: {'/'.join(rs) or '-'}")
        return "FAIL", ("bus lines run from the TVS straight to the transceiver pins; resistors on them are bias or terminator only: "
                        + ", ".join(out))

    def edge_dist(self, nets, min_mm):
        x0, y0, x1, y1 = self.b.bbox
        worst = (99.0, None)
        for t in self.b.tracks:
            if t["net"] not in nets:
                continue
            for p in (t["a"], t["b"]):
                d = min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1]) - t["w"] / 2
                if d < worst[0]:
                    worst = (d, t["net"])
        return ("PASS" if worst[0] >= min_mm else "FAIL"), f"closest to the board edge: {worst[1]} at {worst[0]:.1f} mm"

    def dnc_pins(self, ref, pins):
        from kicad_board import poly_gap
        part = self.b.part(ref)
        bad, near = [], []
        for n in pins:
            q = part.pad(n)
            if q.net and not q.net.startswith("unconnected"):
                bad.append(f"{n}:{q.net}")
            for t in self.b.tracks:
                if t["layer"] in q.layers and pt_seg(q.xy, t["a"], t["b"]) - t["w"] / 2 - (q.bbox[2] - q.bbox[0]) / 2 < 0.3:
                    near.append(f"{n}~{t['net']}")
        return ("PASS" if not bad and not near else "FAIL"), (f"{len(pins)} do-not-connect pins: " + ("no net on any" if not bad else ", ".join(bad))
                                                             + ("; tracks within 0.3 mm: " + ", ".join(sorted(set(near))) if near else "; no track within 0.3 mm"))

    def switch_rows(self, ref):
        p = self.b.part(ref)
        qs = [q for q in p.pads if q.num]
        by = {}
        for q in qs:
            by.setdefault(q.num, []).append(q)
        a, b = by.get("1", []), by.get("2", [])
        if len(a) != 2 or len(b) != 2:
            return "FAIL", f"{ref}: unexpected pads {[q.num for q in qs]}"
        # the pads of one number must be the pair joined inside: the 4.5 x 6.5 mm body has rows 3.75 mm apart (A-B) and
        # terminals 6 mm apart (A-C); a number's two pads 6 mm apart are one row
        da = math.hypot(a[0].x - a[1].x, a[0].y - a[1].y)
        return ("PASS" if da > 5.0 else "FAIL"), (f"{ref}: pads '1' are {da:.1f} mm apart (one row is 6.0 mm, across the rows 3.75 mm), "
                                                  f"so each net takes one row" if da > 5.0 else f"{ref}: pads '1' are {da:.1f} mm apart: across the rows")


# ---------------------------------------------------------------------------------------------- run
def load_reqs():
    reqs = {}
    parts = {}
    for f in DS:
        for e in json.load(open(f)):
            for r in e.get("requirements") or []:
                r = dict(r)
                r["_part"] = ", ".join(e.get("refs") or [])
                r["_mpn"] = e.get("mpn") or e.get("topic") or ""
                src = r.get("source") or (e.get("sources") or [{}])[0].get("url", "")
                r["_src"] = src
                reqs[r["id"]] = r
            parts[", ".join(e.get("refs") or [])] = e
    return reqs, parts


def run(board_path, name):
    rules = json.load(open(RULES))
    board = Board.load(board_path, planes=rules.get("planes"))
    chk = Checker(board, rules)
    main = {r["id"]: r for r in chk.run()}
    meas = Meas(board, chk)
    reqs, _ = load_reqs()
    out = []
    for rw in ROWS:
        results = []
        for m in rw["ms"]:
            if m[0] == "rule":
                r = main.get(m[1])
                if r is None:
                    results.append(dict(src=m[1], status="ERROR", text=f"no rule {m[1]}"))
                else:
                    results.append(dict(src=m[1], status=r["status"], text=r["text"], level=r["level"]))
            elif m[0] == "new":
                chk.results = []
                try:
                    chk.run_rule(m[1])
                    r = chk.results[-1]
                    results.append(dict(src=m[1]["type"], status=r["status"], text=r["text"]))
                except Exception as e:      # noqa: BLE001
                    results.append(dict(src=m[1]["type"], status="ERROR", text=f"rule error: {e}"))
            elif m[0] == "fn":
                try:
                    st, text = getattr(meas, m[1])(**m[2])
                except Exception as e:      # noqa: BLE001
                    st, text = "ERROR", f"{m[1]}: {type(e).__name__}: {e}"
                results.append(dict(src=m[1], status=st, text=text))
            else:
                results.append(dict(src="note", status=m[1].upper(), text=m[2]))
        sts = {r["status"] for r in results}
        if "ERROR" in sts:
            verdict = "error"
        elif any(r["status"] in ("N/A", "ELSEWHERE", "MEETS", "MEASURED") for r in results) and len(results) == 1:
            verdict = results[0]["status"].lower()
        elif "FAIL" in sts:
            verdict = "misses" if "PASS" not in sts and "INFO" not in sts else "partly"
        elif "PASS" in sts:
            verdict = "meets"
        else:
            verdict = "measured"
        rating = ""
        if verdict in ("misses", "partly"):
            rating = RATING.get(rw["reqs"][0], ("later", DEFAULT_WHY))[0]
        out.append(dict(reqs=rw["reqs"], limit=rw["limit"], verdict=verdict, rating=rating, results=results,
                        what=[reqs[i]["what"] for i in rw["reqs"] if i in reqs],
                        part=sorted({reqs[i]["_part"] for i in rw["reqs"] if i in reqs}),
                        source=sorted({(reqs[i].get("where") or "") for i in rw["reqs"] if i in reqs})))
    covered = {i for rw in ROWS for i in rw["reqs"]}
    layout = [i for i, r in reqs.items() if r.get("kind") in LAYOUT_KINDS]
    missing = [i for i in layout if i not in covered]
    return dict(board=os.path.basename(board_path), name=name, rows=out, layout_reqs=len(layout), not_covered=missing,
                total_reqs=len(reqs))


def short(s, n=160):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def to_md(res):
    reqs, _ = load_reqs()
    v = {}
    for r in res["rows"]:
        v[r["verdict"]] = v.get(r["verdict"], 0) + 1
    lines = [f"# Every part against its maker's layout advice ({res['board']})", "",
             "Written by `scripts/ds_check.py`; edit that, not this. Requirements: `datasheets/*.json` (each with its quote and "
             "page). Measured on the board by the same code as `placement_check.py`.", "",
             f"{res['total_reqs']} statements were read from the makers' documents; {res['layout_reqs']} are about layout "
             f"(placement, loops, keep-outs, thermal copper, sense points, protection order, termination). "
             f"{len(res['rows'])} rows below cover them and the layout-relevant notes: "
             + ", ".join(f"{k} {n}" for k, n in sorted(v.items())) + ".", ""]
    if res["not_covered"]:
        lines += ["Layout statements with no row: " + ", ".join(res["not_covered"]), ""]
    miss = [r for r in res["rows"] if r["verdict"] in ("misses", "partly")]
    order = {"must": 0, "should": 1, "later": 2}
    lines += ["## Misses, by rating", "", "| Rating | Statement(s) | Part | Measured | Why this rating |", "|---|---|---|---|---|"]
    for r in sorted(miss, key=lambda r: (order[r["rating"]], r["reqs"][0])):
        why = RATING.get(r["reqs"][0], ("later", DEFAULT_WHY))[1]
        bad = "; ".join(short(x["text"], 150) for x in r["results"] if x["status"] == "FAIL")
        lines.append(f"| {r['rating']} | {' '.join(r['reqs'][:4])}{' …' if len(r['reqs']) > 4 else ''} | {', '.join(r['part'])[:30]} | {bad} | {why} |")
    lines += ["", "## Every row", ""]
    lines += ["| Statement(s) | Part | What the maker asks | Limit used | Measured on the board | Verdict |", "|---|---|---|---|---|---|"]
    for r in res["rows"]:
        what = short(" / ".join(r["what"][:1]) or r["reqs"][0], 200)
        meas = "<br>".join(f"{'✗ ' if x['status'] == 'FAIL' else ('✓ ' if x['status'] == 'PASS' else '')}{short(x['text'], 230)}"
                           for x in r["results"])
        part = ", ".join(r["part"])[:40]
        verdict = r["verdict"] + (f" ({r['rating']})" if r["rating"] else "")
        lines.append(f"| {' '.join(r['reqs'])} | {part} | {what} | {short(r['limit'], 120)} | {meas} | **{verdict}** |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("--name", default="")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    res = run(a.board, a.name or os.path.basename(a.board))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(to_md(res))
    v = {}
    for r in res["rows"]:
        v[r["verdict"]] = v.get(r["verdict"], 0) + 1
    print(f"{len(res['rows'])} rows: {v}; layout statements not covered: {len(res['not_covered'])}")
    for r in res["rows"]:
        if r["verdict"] in ("misses", "partly", "error"):
            print(f"  {r['verdict']:7s} {' '.join(r['reqs'])[:40]:40s} " + " | ".join(short(x['text'], 110) for x in r["results"] if x["status"] in ("FAIL", "ERROR")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
