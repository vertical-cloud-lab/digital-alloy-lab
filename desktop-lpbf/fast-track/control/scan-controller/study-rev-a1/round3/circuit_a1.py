"""Rev A1 circuit changes, applied to design.py's part list (one place, so the schematic, board, BOM and simulations agree)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "kicad"))
import design as D
P = {p.ref: p for p in D.PARTS}
def cap(ref, dom="LOGIC", sec="PERMIT"): D.C(ref, "100nF", "+3V3", "GND", dom, sec)
# second channel into the gate driver's IN+: its own permit gates, its own GATE_REQ and ARM inputs
D.R("R70", "1k", "GATE_REQ", "GREQ_A", "LOGIC", "WD", note="channel A's GATE_REQ, so a bridge at U13 can't drive the net")
D.R("R71", "1k", "GATE_REQ", "GREQ_B", "LOGIC", "PERMIT", note="channel B's GATE_REQ")
P["U13"].pins["1"] = "GREQ_A"
D.add("U60", "74LVC1G02", "74xGxx:74LVC1G02", "Package_TO_SOT_SMD:SOT-23-5",
      {"1": "IN1", "2": "IN2", "3": "GND", "4": "P1_OK_B", "5": "+3V3"}, "LOGIC", "PERMIT", note="channel B's P1", pos=(66.0, 45.0, 0))
cap("C73")
D.add("U58", "74LVC1G11", "74xGxx:74LVC1G11", "Package_TO_SOT_SMD:SOT-23-6",
      {"1": "P1_OK_B", "2": "GND", "3": "P2_OK", "4": "PERMITS_B", "5": "+3V3", "6": "NFAULT"}, "LOGIC", "PERMIT",
      note="channel B: every permit, not through U55-U57", pos=(74.0, 45.0, 0))
cap("C74")
D.add("U59", "74LVC1G11", "74xGxx:74LVC1G11", "Package_TO_SOT_SMD:SOT-23-6",
      {"1": "GREQ_B", "2": "GND", "3": "ARM", "4": "GATE_B", "5": "+3V3", "6": "PERMIT_B"}, "LOGIC", "PERMIT",
      note="channel B's gate: GATE_REQ AND ARM AND permits, to U21 and U27's IN+", pos=(82.0, 45.0, 0))
cap("C75")
D.add("U61", "74LVC1G175", "74xGxx:74LVC1G175", "Package_TO_SOT_SMD:SOT-23-6",
      {"1": "BTN", "2": "GND", "3": "PERMITS_B", "4": "PERMIT_B", "5": "+3V3", "6": "PERMITS_B"}, "LOGIC", "PERMIT",
      note="channel B's own RESET latch", pos=(90.0, 45.0, 0))
cap("C77")
P["R13"].pins["1"] = "GATE_B"
P["R33"].value = "1k"
# the 0-10 V clamp: opens at once when channel B turns on, closes a few ms after it goes off
D.R("R72", "100k", "NARM", "CLAMP_G", "LASER", "LASER", note="clamp closes after ~5 ms, so it holds through short gate-offs")
D.C("C76", "100nF", "CLAMP_G", "GND_L", "LASER", "LASER")
D.add("D12", "B5819W", "Device:D_Schottky", "Diode_SMD:D_SOD-123", {"1": "NARM", "2": "CLAMP_G"}, "LASER", "LASER",
      lcsc="C8598", note="opens the clamp at once (cathode on NARM)")
P["Q1"].pins["1"] = "CLAMP_G"
# Pico inputs isolated from the permit lines
for i, pin in ((1, "29"), (2, "31"), (3, "32"), (4, "34")):
    D.R(f"R{72+i}", "100k", f"IN{i}", f"IN{i}_RB", "LOGIC", "PERMIT", note="read-back only: a fault at the Pico can't hold a permit")
    P["A1"].pins[pin] = f"IN{i}_RB"
# each permit gate senses O2 and the valve through its own resistors, so a bridge at one gate can't pull the shared line
for ref, u, pin, n in (("R77", "U50", "1", "IN1"), ("R78", "U50", "2", "IN2"), ("R79", "U60", "1", "IN1"), ("R80", "U60", "2", "IN2")):
    m = f"{n}_{'A' if u == 'U50' else 'B'}"
    D.R(ref, "100k", n, m, "LOGIC", "PERMIT")
    next(p for p in D.PARTS if p.ref == u).pins[pin] = m
# a weak pull-up at each gate input, so a missing shared pull-up can't float the line toward "OK"
for ref, n in (("R81", "IN1_A"), ("R82", "IN2_A"), ("R83", "IN1_B"), ("R84", "IN2_B")):
    D.R(ref, "1M", "+3V3", n, "LOGIC", "PERMIT", size="0805")
NEW_IC = {"U58": 6, "U59": 6, "U60": 5, "U61": 6}
NEW_PASSIVE = ["R70", "R71", "R72", "R73", "R74", "R75", "R76", "R77", "R78", "R79", "R80", "R81", "R82", "R83", "R84", "C73", "C74", "C75", "C76", "C77", "D12"]
