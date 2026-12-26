#!/usr/bin/env python3
"""Write this board's placement rules: rules/scan-controller.json.

    python3 scan_rules.py            # rev A and round 2 (same circuit)

One rule (at least) for every fitted resistor, capacitor, diode, inductor and fuse: the pin or loop it serves and how
close it has to be. placement_check.py reads the result. The limits are the makers' where a data sheet gives a
number; where it says only "as close as possible" the limit is the working number in LIMITS below, and the rule's
"source" says so. Sources are spelled out in ../DATASHEETS.md.

A rule's level is the rating its miss gets in this review, as ROUNDS.md defines them, so the gate
(placement_check.py fails on must and should) fails for the reasons the review would hold up an order for:
  should  would cost a day or more on the bench, or a respin: finding No. 1 (the output capacitors and the sense
          point away from the inductor), and the generic nets that catch a part placed beside the wrong IC;
  later   everything else, including where a maker's number is missed by a little (the default): listed under
          the gate's verdict as a worklist, never failing it;
  info    measured and listed, not judged (pull-ups, LED resistors).
Nothing here is must: no placement on this board can hurt someone or damage the laser or the scan head.
"""
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "rules" / "scan-controller.json"

# Working limits where a data sheet gives no number (mm). gap = pad edge to pad edge; path = copper between the pads;
# loop = supply pin -> capacitor -> back to the ground pin.
LIMITS = dict(dec_gap=3.0, dec_path=6.0, dec_loop=15.0,          # 100 nF at a logic or analog supply pin
              iso_gap=2.0, iso_path=5.0,                         # digital isolators: 2 mm (maker's number)
              opto_path=10.0,                                    # 6N137: bypass within 10 mm of the pins
              hot_gap=3.0, hot_path=5.0, hot_loop=12.0,          # switching converter input loop
              out_gap=5.0, out_path=10.0,                        # converter output capacitor from the inductor
              node_gap=3.0, node_path=6.0,                       # parts on a high-impedance node (FB, timing, summing)
              tvs_from=20.0, tvs_stub=3.0,                       # protection: from the connector pin, and its stub
              src_path=15.0)                                     # series or isolation resistor from the pin it guards
L = LIMITS
RULES = []


def rule(id, type, level, for_, why, source="", **k):
    RULES.append(dict(id=id, type=type, level=level, **{"for": for_ if isinstance(for_, list) else [for_]}, why=why,
                      source=source, **k))


def dec(cap, pin, ret, why, level="later", gap=L["dec_gap"], path=L["dec_path"], loop=L["dec_loop"], source="", id=None,
        min_uF=None):
    """Two rules. The pin's: some fitted capacitor between its supply and its ground must be within reach (that is
    what the IC needs, whichever capacitor does it). The capacitor's: how far the one meant for this pin really is
    (level "later": if another capacitor covers the pin, a misplaced one costs nothing but its own usefulness)."""
    caps = cap if isinstance(cap, list) else [cap]
    k = dict(min_uF=min_uF) if min_uF else {}
    rule(id or f"{pin}-bypass", "decouple", level, [], why, source, pin=pin, **{"return": ret}, max_gap_mm=gap,
         max_path_mm=path, max_loop_mm=loop, **k)
    ref = pin.split(".")[0]
    for c in caps:
        rule(f"{c}-serves-{pin}", "decouple", "later", [c], f"{c} is the capacitor meant for this pin: " + why, source, pin=pin,
             **{"return": ret}, cap=[c], max_gap_mm=gap, max_path_mm=path, max_loop_mm=loop)


def near(part_pad, target, why, level="later", gap=None, path=None, source="", id=None, for_=None):
    ref = part_pad.split("@")[0].split(".")[0]
    k = {}
    if gap is not None:
        k["max_gap_mm"] = gap
    if path is not None:
        k["max_path_mm"] = path
    else:
        k["report_path"] = True
    rule(id or f"{part_pad}~{target}", "near", level, for_ or [ref], why, source, a=part_pad, b=target, **k)


def info(part_pad, target, why, for_=None):
    near(part_pad, target, why, level="info", for_=for_)


def inline(part_pad, frm, to, why, level="later", max_from=L["tvs_from"], stub=L["tvs_stub"], source="", for_=None):
    ref = part_pad.split("@")[0]
    rule(f"{part_pad}-inline", "inline", level, for_ or [ref], why, source, part=part_pad, **{"from": frm}, to=to,
         max_from_mm=max_from, max_stub_mm=stub)


# ---------------------------------------------------------------------------------------------- 24 V entry
near("F1@+24V_IN", "J1.1", "fuse first: everything after it is protected", path=15.0, source="practice")
info("D1@+24V_F", "F1@+24V_F", "series Schottky against reverse polarity, after the fuse")
near("D2@+24V", "D1@+24V", "TVS clamps at the entry, before the 52 mm run to the buck", gap=5.0, path=10.0,
     source="TVS as close as possible to the entry point (see DATASHEETS.md, entry)")
near("C2@+24V", "D2@+24V", "2.2 uF at the entry: damps the cable's hot-plug ring together with C1", gap=5.0, path=10.0, source="practice")
near("C1@+24V", "U1.2", "33 uF bulk and damping for the buck's input", level="later", gap=10.0, path=20.0, source="LM5164 data sheet")
info("R37", "MH3", "0 ohm from GND to the chassis hole at the 24 V entry")

# ---------------------------------------------------------------------------------------------- 5 V buck (U1 LM5164)
S = "LM5164 data sheet, Layout Guidelines"
rule("U1-CIN", "decouple", "later", ["C3"], "input capacitor (the ceramic one): the switching current loop VIN -> GND must be as small as possible",
     S, pin="U1.2", **{"return": "U1.1"}, cap=["C3"], max_gap_mm=L["hot_gap"], max_path_mm=L["hot_path"], max_loop_mm=L["hot_loop"])
near("L1@BUCK_SW", "U1.8", "inductor at the SW pin: the switch node must be short and small", gap=3.0, path=6.0, source=S)
near("C4@+5V", "L1@+5V", "output capacitor: closes the output current loop at the inductor", level="should", gap=L["out_gap"],
     path=L["out_path"], source=S, id="U1-COUT-C4")
near("C5@+5V", "L1@+5V", "output capacitor: closes the output current loop at the inductor", level="should", gap=L["out_gap"],
     path=L["out_path"], source=S, id="U1-COUT-C5")
rule("U1-COUT-return", "decouple", "should", [], "output loop: inductor -> capacitor -> back to the converter's GND pin (any capacitor of 10 uF or more)",
     S, pin="L1.2", **{"return": "U1.1"}, min_uF=10.0, max_loop_mm=30.0)
near("C6@BUCK_BST", "U1.7", "bootstrap capacitor at the BST pin", gap=3.0, path=6.0, source=S, id="U1-CBST-bst")
near("C6@BUCK_SW", "U1.8", "bootstrap capacitor at the SW pin", gap=3.0, path=6.0, source=S, id="U1-CBST-sw")
near("R1@BUCK_FB", "U1.5", "feedback divider at the FB pin: FB is the converter's most sensitive node", gap=L["node_gap"], path=L["node_path"], source=S)
near("R2@BUCK_FB", "U1.5", "feedback divider at the FB pin", gap=L["node_gap"], path=L["node_path"], source=S)
near("C8@BUCK_FB", "U1.5", "ripple-injection coupling capacitor: it is part of the FB node", gap=L["node_gap"], path=L["node_path"], source=S)
near("C8@BUCK_RR", "C7@BUCK_RR", "ripple-injection node (R6, C7, C8): high impedance, keep it small", gap=L["node_gap"], path=L["node_path"], source=S)
near("R6@BUCK_RR", "C7@BUCK_RR", "ripple-injection node (R6, C7, C8)", gap=L["node_gap"], path=L["node_path"], source=S)
near("R6@BUCK_SW", "U1.8", "ripple-injection resistor taps the switch node", level="later", gap=5.0, path=8.0, source=S)
near("C7@+5V", "C4@+5V", "ripple injection is referred to the output capacitor's voltage", gap=10.0, path=20.0, source=S, id="C7-sense")
near("R1@+5V", "C4@+5V", "feedback senses the output at its capacitor", level="should", gap=15.0, path=25.0, source=S, id="R1-sense")
near("R3@BUCK_RON", "U1.4", "RON resistor at its pin: the pin is noise-sensitive", gap=3.0, path=5.0, source=S)
near("R4@BUCK_EN", "U1.3", "enable divider", level="later", gap=6.0, path=12.0, source=S)
near("R5@BUCK_EN", "U1.3", "enable divider", level="later", gap=6.0, path=12.0, source=S)
rule("U1-thermal-vias", "vias", "later", ["U1"], "exposed pad to the ground plane through thermal vias", S, pad="U1.9", min=4)
info("R7@+5V", "L1@+5V", "PWR LED resistor: shows that the buck runs", for_=["R7", "D4"])
rule("5V-to-PS2", "path", "later", [], "5 V feed to the laser side's DC-DC module", "", **{"from": "L1.2"}, to="PS2.2", max_r_mohm=100.0, min_width_mm=0.4)
rule("5V-to-PS1", "path", "later", [], "5 V feed to the head side's DC-DC module", "", **{"from": "L1.2"}, to="PS1.2", max_r_mohm=100.0, min_width_mm=0.4)

# ---------------------------------------------------------------------------------------------- Pico 2
near("D3@VSYS", "A1.39", "diode-OR into VSYS at the Pico's pin", level="later", gap=10.0, path=15.0, source="Pico 2 data sheet, powering through VSYS")
dec("C10", "A1.39", "A1.38", "reservoir on VSYS at the Pico's pin", level="later", gap=5.0, path=10.0, loop=25.0, source="practice")
info("R8@GATE_REQ", "A1.11", "pull-down: holds the gate request low while the Pico's pin floats (reset, no firmware)")
info("R9@WD_HB", "A1.12", "pull-down: holds the heartbeat low while the Pico's pin floats")
for i, pin in ((1, 29), (2, 31), (3, 32), (4, 34)):
    info(f"R5{i}@IN{i}", f"U4{i}.4", f"pull-up for status input {i} (optocoupler collector)")
info("R66@SERVICE", "JP1.1", "pull-up for the SERVICE jumper")
S2 = "a resistor that isolates a node protects it only up to where it sits, so it goes at the protected end"
near("R64@PERMIT", "U56.4", "read-back isolation: the long run to the Pico should be on the Pico's side of the resistor", level="later", path=L["src_path"], source=S2)
near("R65@P2_OK", "U51.5", "read-back isolation: the long run to the Pico should be on the Pico's side of the resistor", level="later", path=L["src_path"], source=S2)
near("R16@AUX1_RAW", "A1.20", "series resistor at the driving pin", level="later", path=L["src_path"], source="source termination goes at the driver")
near("R17@GATE_FINAL", "U57.4", "keeps the AUX header's stub off GATE_FINAL", level="later", path=L["src_path"], source=S2)

# ---------------------------------------------------------------------------------------------- watchdogs and gate logic
SL = "74LVC1G data sheets: 0.1 uF at VCC, as close as possible"
for u, c, vcc, gnd in (("U10", "C16", 8, 4), ("U12", "C53", 8, 4), ("U11", "C17", 5, 3), ("U13", "C54", 5, 3), ("U50", "C65", 5, 3),
                       ("U51", "C66", 8, 4), ("U52", "C67", 8, 4), ("U53", "C68", 8, 4), ("U54", "C69", 5, 3), ("U55", "C70", 5, 2),
                       ("U56", "C71", 5, 2), ("U57", "C72", 5, 2)):
    dec(c, f"{u}.{vcc}", f"{u}.{gnd}", f"supply bypass for {u}", source=SL)
ST = "74LVC1G123 data sheet: timing capacitor and resistor at the pins"
for u, r, c, pr, pc in (("U10", "R10", "C14", 7, 6), ("U12", "R38", "C52", 7, 6), ("U51", "R60", "C60", 7, 6), ("U52", "R61", "C61", 7, 6)):
    net_rc = {"U10": "WDS_RC", "U12": "WDH_RC", "U51": "HBP_RC", "U52": "DW_RC"}[u]
    net_c = {"U10": "WDS_C", "U12": "WDH_C", "U51": "HBP_C", "U52": "DW_C"}[u]
    near(f"{r}@{net_rc}", f"{u}.{pr}", f"timing resistor of {u} on its REXT/CEXT pin", gap=L["node_gap"], path=L["node_path"], source=ST)
    near(f"{c}@{net_rc}", f"{u}.{pr}", f"timing capacitor of {u}, REXT/CEXT side", gap=L["node_gap"], path=L["node_path"], source=ST, id=f"{c}-rc")
    near(f"{c}@{net_c}", f"{u}.{pc}", f"timing capacitor of {u}, CEXT side", gap=L["node_gap"], path=L["node_path"], source=ST, id=f"{c}-c")
near("C62@DW_C", "U52.6", "second timing capacitor of U52 (in with JP2)", level="later", gap=6.0, path=12.0, source=ST)
info("R11@WD_CLR", "U10.3", "power-on clear: pull-up")
near("C15@WD_CLR", "U10.3", "power-on clear capacitor, shared by U10, U12 and U51", level="later", gap=5.0, path=25.0, source="practice", id="C15-U10")
rule("WD_CLR-U12", "path", "info", [], "power-on clear to U12", "", **{"from": "C15@WD_CLR"}, to="U12.3")
rule("WD_CLR-U51", "path", "info", [], "power-on clear to U51", "", **{"from": "C15@WD_CLR"}, to="U51.3")
info("R12@OPTO_G_A", "U20.2", "gate optocoupler LED resistor")
info("R13@OPTO_A_A", "U21.2", "arm optocoupler LED resistor")
info("R14@ARM", "U11.4", "ARMED LED resistor", for_=["R14", "D6"])
info("R15@GATE_FINAL", "U57.4", "GATE LED resistor", for_=["R15", "D5"])

# ---------------------------------------------------------------------------------------------- gate permit
near("C63@FAULT_F", "U53.6", "1 us filter capacitor at the Schmitt input it filters", level="later", gap=4.0, path=8.0, source="practice")
info("R62@FAULT_RAW", "U54.4", "1 us filter resistor")
near("C64@BTN_RC", "U53.3", "debounce capacitor: also what keeps noise on the panel-button wire off the latch clock", level="later",
     path=40.0, source="practice")
near("C64@BTN_RC", "J9.1", "debounce capacitor at the panel-button header, where the wire's noise comes in", level="later", gap=10.0,
     source="practice", id="C64-J9")
info("R63@BTN_RC", "SW2.1", "RESET pull-up")
for r, d, net, u in (("R67", "D60", "P1_OK", "U50.4"), ("R68", "D61", "P2_OK", "U51.5"), ("R69", "D62", "PERMIT", "U56.4")):
    info(f"{r}@{net}", u, "status LED resistor", for_=[r, d])

# ---------------------------------------------------------------------------------------------- head side
SI = "CA-IS37xx data sheet: 0.1 uF within 2 mm of each supply pin"
dec("C22", "U31.1", "U31.2", "isolator U31 logic-side supply", gap=L["iso_gap"], path=L["iso_path"], source=SI)
dec("C23", "U31.16", "U31.15", "isolator U31 head-side supply", gap=L["iso_gap"], path=L["iso_path"], source=SI)
dec("C24", "U32.1", "U32.4", "isolator U32 logic-side supply", gap=L["iso_gap"], path=L["iso_path"], source=SI)
dec("C25", "U32.8", "U32.5", "isolator U32 head-side supply", gap=L["iso_gap"], path=L["iso_path"], source=SI)
SP = "SP3485 data sheet and RS-485 layout notes: 0.1 uF at VCC (pin 8)"
for u, c in (("U33", "C26"), ("U34", "C27"), ("U35", "C28"), ("U36", "C29"), ("U38", "C31")):
    dec(c, f"{u}.8", f"{u}.5", f"RS-422 transceiver {u} supply (VCC is pin 8)", source=SP)
info("C30@+3V3_H", "U37.8", "bypass for U37, which is not fitted")
dec("C19", "PS1.4", "PS1.3", "DC-DC module PS1 output capacitor", level="later", gap=5.0, path=10.0, loop=25.0, source="B05xxS-1WR3 data sheet")
dec("C18", "PS1.2", "PS1.1", "DC-DC module PS1 input capacitor", level="later", gap=5.0, path=10.0, loop=25.0, source="B05xxS-1WR3 data sheet")
rule("U30-CIN", "decouple", "later", ["C19"], "AMS1117 input capacitor: C19, PS1's output capacitor, is the only one on +5V_H, so it serves both", "AMS1117 data sheet", pin="U30.3", **{"return": "U30.1"},
     max_gap_mm=5.0, max_path_mm=10.0, max_loop_mm=25.0)
dec("C20", "U30.2", "U30.1", "AMS1117 output capacitor (needed for stability)", gap=5.0, path=10.0, loop=25.0, source="AMS1117 data sheet", id="U30-COUT")
info("R18@+5V_H", "PS1.4", "minimum load for the unregulated DC-DC module")
info("R19@+3V3_H", "U30.2", "HEAD LED resistor", for_=["R19", "D7"])
near("R20@ST_P", "U38.6", "termination at the receiver's pins, the end of the line", gap=5.0, path=8.0, source="RS-485 layout notes", id="R20-A")
near("R20@ST_N", "U38.7", "termination at the receiver's pins, the end of the line", gap=5.0, path=8.0, source="RS-485 layout notes", id="R20-B")
info("R21@ST_P", "U38.6", "fail-safe bias")
info("R22@ST_N", "U38.7", "fail-safe bias")
ST2 = "TVS layout notes: at the connector, in line, no stub"
for d, pair, u in (("D20", "CLK", "U33"), ("D21", "SYNC", "U34"), ("D22", "X", "U35"), ("D23", "Y", "U36")):
    jp, jn = {"CLK": (14, 1), "SYNC": (15, 2), "X": (16, 3), "Y": (17, 4)}[pair]
    inline(f"{d}@{pair}_P", f"J2.{jp}", f"{u}.6", f"TVS on {pair}+ between the DB-25 pin and the driver", source=ST2)
    inline(f"{d}@{pair}_N", f"J2.{jn}", f"{u}.7", f"TVS on {pair}- between the DB-25 pin and the driver", source=ST2)
inline("D25@ST_P", "J2.19", "U38.6", "TVS on STATUS+ between the DB-25 pin and the receiver", source=ST2)
inline("D25@ST_N", "J2.6", "U38.7", "TVS on STATUS- between the DB-25 pin and the receiver", source=ST2)
near("C32@CHASSIS", "J2@CHASSIS", "GND_H to chassis capacitor at the DB-25 shell, where cable-shield current lands", level="later", gap=15.0, source="practice")
info("R23@CHASSIS", "J2@CHASSIS", "GND_H bleed to chassis")

# ---------------------------------------------------------------------------------------------- laser side
dec("C33", "PS2.2", "PS2.1", "DC-DC module PS2 input capacitor", level="later", gap=5.0, path=10.0, loop=25.0, source="B05xxS-1WR3 data sheet")
dec("C34", "PS2.4", "PS2.3", "DC-DC module PS2 output capacitor", level="later", gap=5.0, path=10.0, loop=25.0, source="B05xxS-1WR3 data sheet")
dec("C35", "U22.3", "U22.2", "78L05 input capacitor", gap=5.0, path=10.0, loop=25.0, source="78L05 data sheet")
dec("C36", "U22.1", "U22.2", "78L05 output capacitor", gap=5.0, path=10.0, loop=25.0, source="78L05 data sheet")
info("R24@+5V_L", "U22.1", "LASER LED resistor", for_=["R24", "D8"])
dec("C37", "U23.1", "U23.2", "isolator U23 logic-side supply (VDD1 is pin 1)", gap=L["iso_gap"], path=L["iso_path"], source=SI)
dec("C38", "U23.16", "U23.15", "isolator U23 laser-side supply (VDD2 is pin 16)", gap=L["iso_gap"], path=L["iso_path"], source=SI)
dec(["C39", "C40"], "U24.1", "U24.8", "DAC supply bypass", source="DAC8551 data sheet", id="U24-VDD")
dec("C41", "U24.2", "U24.8", "DAC reference input bypass", gap=5.0, path=10.0, loop=25.0, source="DAC8551 data sheet", id="U24-VREF")
dec("C42", "U25.1", "U25.3", "reference input bypass", source="REF3025 data sheet")
near("C41@VREF_2V5", "U25.2", "reference output capacitor", level="later", gap=5.0, path=10.0, source="REF3025 data sheet", id="C41-U25")
near("R26@OPA_IN", "U26.3", "output filter resistor into the amplifier's input", level="later", gap=5.0, path=10.0, source="OPA197 data sheet, layout")
near("C43@OPA_IN", "U26.3", "filter capacitor at the amplifier's input", gap=4.0, path=8.0, source="OPA197 data sheet, layout")
info("Q1@OPA_IN", "U26.3", "analog clamp")
SO = "OPA197 data sheet, layout: feedback parts close to the inverting input"
near("R27@OPA_FB", "U26.2", "feedback resistor at the inverting input", gap=4.0, path=8.0, source=SO)
near("R28@OPA_FB", "U26.2", "gain resistor at the inverting input", gap=4.0, path=8.0, source=SO)
near("C44@OPA_FB", "U26.2", "feedback capacitor at the inverting input", gap=4.0, path=8.0, source=SO)
dec(["C45", "C46"], "U26.7", "U26.4", "amplifier supply bypass", source="OPA197 data sheet, layout", id="U26-V+")
near("R29@OPA_OUT", "U26.6", "isolation resistor at the amplifier's output, before the cable's capacitance", gap=4.0, path=6.0, source="OPA197 data sheet")
inline("D10@AOUT", "J3.3", "R29@AOUT", "TVS on the 0-10 V output between the terminal and the amplifier", max_from=10.0, source=ST2)
info("R30@AOUT", "J3.3", "100k to ground on the 0-10 V output")
dec("C47", "U20.8", "U20.5", "gate optocoupler bypass between pins 8 and 5", gap=5.0, path=L["opto_path"], loop=20.0,
    source="6N137 data sheet: 0.1 uF between pins 8 and 5")
dec("C48", "U21.8", "U21.5", "arm optocoupler bypass between pins 8 and 5", gap=5.0, path=L["opto_path"], loop=20.0,
    source="6N137 data sheet: 0.1 uF between pins 8 and 5")
info("R31@NGATE", "U20.6", "gate optocoupler pull-up")
rule("NGATE-run", "path", "info", [], "optocoupler output to the gate driver's IN-", "", **{"from": "U20.6"}, to="U27.4")
info("R32@NARM", "U21.6", "arm optocoupler pull-up")
info("R33@ARM_L", "U27.3", "ARM_L pull-up", for_=["R33"])
dec(["C50", "C49"], "U27.1", "U27.2", "gate driver bypass: it supplies the output edge's current", gap=3.0, path=5.0, loop=12.0,
    source="UCC27517 data sheet, layout", id="U27-VDD")
near("R34@GATE_DRV_L", "U27.5", "series resistor at the driver's output", gap=4.0, path=6.0, source="source termination goes at the driver")
inline("D11@GATE_OUT", "J3.1", "R34@GATE_OUT", "TVS on the laser gate output between the terminal and the driver", max_from=10.0, source=ST2)
info("R35@GATE_OUT", "J3.1", "gate output pull-down")
info("R36@GATE_DRV_L", "U27.5", "GATE OUT LED resistor", for_=["R36", "D9"])

# ---------------------------------------------------------------------------------------------- field inputs
for i in range(1, 5):
    near(f"R4{i}@FIN{i}", f"J4.{i}", f"series resistor at the terminal: the run to the optocoupler carries limited current", path=10.0,
         source="practice")
    opto = f"U4{i}.1"
    if i < 4:
        near(f"D4{i}@FL{i}", opto, f"input {i} LED, in series with the optocoupler", level="later", gap=6.0, path=10.0, source="practice")
        near(f"D5{i}@FA{i}", f"D4{i}@FA{i}", f"reverse-protection diode across input {i}'s LEDs", level="later", gap=6.0, path=10.0, source="practice")
    else:
        near("D54@FL4", opto, "reverse-protection diode across the optocoupler LED", level="later", gap=6.0, path=10.0, source="practice")

GENERIC = {
    "capacitor_serves_something": {"max_gap_mm": 20.0, "level": "should",
                                   # C30 is U37's bypass capacitor: U37 and its TVS D24 are not fitted, C30 is
                                   # (design.py:241). Harmless, so later: fit it with U37 or leave it off with it
                                   "placed_for_level": "later"},
    "inductor_has_capacitor": {"max_gap_mm": 6.0, "max_path_mm": 15.0, "level": "should"},
    "supply_pin_decoupling": {"max_gap_mm": 5.0, "max_path_mm": 12.0, "level": "should", "prefixes": ["U"]},
    "protection_at_connector": {"max_path_mm": 20.0, "level": "should"},
}

if __name__ == "__main__":
    doc = {
        "board": "FT-1 scan controller, rev A and rev A1 round 2 (issue 551)",
        "notes": "Written by scripts/scan_rules.py; edit that, not this. Limits and sources: ../DATASHEETS.md.",
        "ground_nets": ["GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"],
        "planes": ["In1.Cu"],
        "generic": GENERIC,
        "coverage": {"prefixes": ["C", "R", "D", "L", "F"], "level": "should"},
        "rules": RULES,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"{len(RULES)} rules -> {OUT}")
