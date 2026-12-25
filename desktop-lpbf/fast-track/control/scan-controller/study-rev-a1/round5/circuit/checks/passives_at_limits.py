"""Every fitted capacitor's rated voltage and every fitted resistor's rated power against the nets it sits on.

Item 1 of the review ("every part at its limits") for the passives, which limits_and_timing.py covers only where a
part is stressed by a fault. Three inputs, compared with each other:

  1. the exported netlist of round 4 (which nets each part joins, its value and footprint);
  2. the order's own part list, round4/order/stock.csv (which LCSC number and maker part number each designator gets);
  3. LCSC's part record for each capacitor line, read on 2026-12-25 (rated voltage, dielectric), copied into
     LCSC_RECORD below, and checked against a decode of the maker's part number, which is a second source.

The voltage a net can reach is in NET_V: (lowest, highest in normal use, highest in a named fault), in volts against
the net's own domain ground. The rail figures are those of limits_and_timing.py. For a resistor the bound is the
largest difference its two nets allow, which overstates the real figure wherever a diode or an LED sits in series.

A resistor whose bound passes its rating must have a line in EXPLAINED, or the script fails. A capacitor above 80 %
of its rating in normal use fails the script.

Run: python passives_at_limits.py      (writes out/passives_at_limits.md and .json)
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R4 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4"))
NETLIST = os.path.join(R4, "out", "scan-controller.net")
STOCK = os.path.join(R4, "order", "stock.csv")

# LCSC part records, read 2026-12-25 from https://www.lcsc.com/product-detail/<number>.html (the "Voltage Rating" and
# "Temperature Coefficient" fields). Volts.
LCSC_RECORD = {
    "C45162": (100, "aluminum electrolytic, 105 C"), "C55151": (100, "X7R"), "C12891": (25, "X5R"),
    "C1604": (50, "X7R"), "C1613": (50, "X7R"), "C14663": (50, "X7R"), "C15850": (25, "X5R"),
    "C106246": (50, "C0G"), "C9192": (1000, "X7R"), "C28323": (50, "X7R"), "C1653": (50, "C0G"),
    "C1848": (50, "X7R"), "C342695": (50, "X7R"),
}

EIA = {"0J": 6.3, "1A": 10, "1C": 16, "1E": 25, "1V": 35, "1H": 50, "2A": 100}
SAMSUNG = {"R": 4, "Q": 6.3, "P": 10, "O": 16, "A": 25, "L": 35, "B": 50, "C": 100, "D": 200, "E": 250, "G": 500,
           "H": 630, "I": 1000}
YAGEO = {"5": 6.3, "6": 10, "7": 16, "8": 25, "9": 50, "0": 100}


def volts_from_mpn(mpn):
    """Rated voltage decoded from the maker's part number: a second source, independent of the distributor."""
    m = re.match(r"CL\d\d[A-Z]\d{3}[A-Z]([A-Z])", mpn)                 # Samsung CL series
    if m:
        return SAMSUNG[m.group(1)]
    m = re.match(r"CC\d{4}[A-Z]R(?:X7R|X5R|NPO)(\w)", mpn)             # Yageo CC series
    if m:
        return YAGEO[m.group(1)]
    m = re.match(r"\d{4}[A-Z]+\d{3}[A-Z](\d)(\d)(\d)NT", mpn)          # Fenghua: two digits and an exponent
    if m:
        return int(m.group(1) + m.group(2)) * 10 ** int(m.group(3))
    m = re.match(r"C\d{4}(?:X7R|X5R|C0G)(\d[A-Z])", mpn)               # TDK C series, EIA code
    if m:
        return EIA[m.group(1)]
    m = re.match(r"RVT(\d[A-Z])", mpn)                                 # Honor RVT, EIA code
    if m:
        return EIA[m.group(1)]
    raise ValueError(mpn)


GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
V33 = 3.465        # the Pico's 3.3 V at +5 %
V5L = 5.40         # +5V_L, the bench gate's upper pass limit
V12L = 13.48       # +12V_L, lightest load and highest input (limits_and_timing.py)
V5H = 5.69         # +5V_H, the same
V24 = 28.8         # supply at +20 %
# net: (lowest, highest in normal use, highest in a named fault, what the fault is)
NET_V = {
    "+24V": (0, V24, 93.6, "D2 clamping a surge at its 6.4 A test current (data sheet)"),
    "+5V": (0, 5.14, 5.14, ""), "VSYS": (0, 5.14, 5.14, ""), "LED_PWR": (0, 5.14, 5.14, ""),
    "+3V3": (0, V33, V33, ""),
    "BUCK_SW": (-0.7, V24 + 0.7, 93.6, "the same surge"), "BUCK_EN": (0, V24 * 13.7 / 113.7, 93.6 * 13.7 / 113.7, ""),
    "BUCK_FB": (1.2, 1.2, 1.2, ""), "BUCK_RON": (0, 1.3, 1.3, ""),
    "BUCK_RR": (4.7, 5.3, 5.3, ""),                       # the ripple node rides on +5V
    "+5V_H": (0, V5H, 6.5, "PS1 under its minimum load (estimate)"), "+3V3_H": (0, 3.40, 3.40, ""),
    "ST_P": (-0.5, 5.25, 5.25, ""), "ST_N": (-0.5, 5.25, 5.25, ""),   # a 5 V RS-422 driver in the head (assumed)
    "+12V_L": (0, V12L, V12L, ""), "+5V_L": (0, V5L, V12L, "U22 failing shorted (ROUNDS.md No. 19)"),
    "VREF_2V5": (0, 2.5, 2.5, ""), "DAC_OUT": (0, 2.5, 2.5, ""), "OPA_IN": (0, 2.5, 2.5, ""),
    "OPA_FB": (0, 2.5, 3.36, "the amplifier at its rail"),
    "OPA_OUT": (0, 10.03, V12L, "the amplifier at its rail"), "AOUT": (0, 10.03, V12L, "the same"),
    "GATE_DRV_L": (0, V12L, V12L, ""), "GATE_OUT": (0, V12L, V12L, ""),
    "FIN1": (0, V24, V24, ""), "FIN2": (0, V24, V24, ""), "FIN3": (0, V24, V24, ""),
    "FIN4": (0, 5.25, V24, "24 V landed on IN4 (C6)"),
    "FA1": (3.8, 4.3, 4.3, ""), "FA2": (3.8, 4.3, 4.3, ""), "FA3": (3.8, 4.3, 4.3, ""),   # green LED plus the optocoupler's
    "FL4": (1.0, 1.4, 1.4, ""),
}
for n in ("NGATE", "NARM", "ARM_L", "LED_LASER"):
    NET_V[n] = (0, V5L, V5L, "")
NET_V["LED_GATE_L"] = (0, V12L, V12L, "")
NET_V["LED_HEAD"] = (0, 3.40, 3.40, "")
LOGIC_SIGNALS = """WD_CLR WDS_C WDS_RC WDH_C WDH_RC HBP_C HBP_RC DW_C DW_RC DW_JP FAULT_F FAULT_RAW BTN_RC GATE_REQ
WD_HB GATE_FINAL ARM AUX1 AUX1_RAW AUX2 IN1 IN2 IN3 IN4 P1_OK P2_OK PERMIT PERMIT_RB HOST_RB SERVICE LED_ARM LED_GATE
LED_P1 LED_P2 LED_PERMIT OPTO_G_A OPTO_A_A""".split()
for n in LOGIC_SIGNALS:
    NET_V[n] = (0, V33, V33, "")
for g in GROUNDS:
    NET_V[g] = (0, 0, 0, "")

# Parts whose two nets move together, so the difference of the nets' ranges would mislead: (normal, fault, why)
PAIR_V = {
    "C6": (5.5, 5.5, "the buck's bootstrap capacitor: BUCK_BST rides on BUCK_SW; 5.5 V is the pair's absolute "
                     "maximum in the LM5164 data sheet, about 5 V in use"),
}

R_WATTS = {"0603": 0.100, "0805": 0.125, "1206": 0.250}      # the makers' ratings at 70 C (UNI-ROYAL, YAGEO, FOJAN)

# Resistors whose bound passes the rating, each with what really limits it. Anything else that passes fails the run.
EXPLAINED = {
    "R29": ("fault", "AOUT shorted: the amplifier limits at about 65 mA, so 0.21 W, not the bound (C22)"),
    "R34": ("fault", "GATE_OUT shorted with the gate high: 1.2 to 1.8 W; into the laser's input it carries milliamps (C5)"),
    "R44": ("fault", "24 V landed on IN4: 1.1 W (C6); 59 mW or less at 5 V"),
    "R20": ("normal", "the head's STATUS driver across the termination: 33 mW at 2.0 V, 80 mW at 3.1 V, 108 mW at "
                      "3.6 V. The bound assumes one line at 5.25 V and the other below ground, which no driver does"),
    "R17": ("fault", "AUX2 shorted to GND with the gate high: U57 gives about 46 mA, 0.10 W in R17 (estimate), and "
                     "GATE_FINAL sags, which turns the gate off"),
    "R16": ("fault", "AUX1 shorted against its driver: as R17"),
    "R31": ("fault", "U22 failing shorted (ROUNDS.md No. 19) puts +12V_L on this pull-up: 0.18 W while the "
                     "optocoupler's output is on. In normal use 29 mW at most"),
    "R32": ("fault", "as R31"),
}


def ohms(value):
    m = re.match(r"([\d.]+)\s*([kMR]?)", value)
    return float(m.group(1)) * {"k": 1e3, "M": 1e6, "R": 1.0, "": 1.0}[m.group(2)]


def read_netlist():
    t = open(NETLIST, encoding="utf-8").read()
    comps = {}
    for m in re.finditer(r'\(comp \(ref "?([^")\s]+)"?\)\s*\(value "?([^")]*)"?\)(.*?)(?=\(comp \(ref|\(libparts)', t, re.S):
        fp = re.search(r'\(footprint "?([^")]*)"?\)', m.group(3))
        comps[m.group(1)] = dict(value=m.group(2), fp=fp.group(1) if fp else "", dnp="dnp" in m.group(3).lower(), nets={})
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "?([^")]+)"?\)(.*?)(?=\(net \(code|\Z)', t, re.S):
        for ref, pin in re.findall(r'\(node \(ref "?([A-Za-z0-9_]+)"?\) \(pin "?([^")\s]+)"?\)', m.group(2)):
            comps[ref]["nets"][pin] = m.group(1)
    return comps


def read_stock():
    by_ref = {}
    for row in csv.DictReader(open(STOCK, encoding="utf-8")):
        for ref in row["designators"].split(","):
            by_ref[ref.strip()] = (row["lcsc"], row["mpn_jlc"], row["maker"])
    return by_ref


def span(n1, n2, col):
    """Largest voltage the two nets allow across a part; col 1 is normal use, col 2 a named fault."""
    a, b = NET_V[n1], NET_V[n2]
    return max(abs(a[col] - b[0]), abs(b[col] - a[0]))


def main():
    comps, stock = read_netlist(), read_stock()
    assert len(comps) == 227, len(comps)
    caps, ress, problems = [], [], []
    for ref in sorted(comps, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))):
        c = comps[ref]
        if not re.fullmatch(r"[RC]\d+", ref) or c["dnp"]:
            continue
        n1, n2 = c["nets"]["1"], c["nets"]["2"]
        for n in (n1, n2):
            assert ref in PAIR_V or n in NET_V, f"{ref}: no voltage entered for net {n}"
        lcsc, mpn, maker = stock[ref]
        if ref[0] == "C":
            rated, diel = LCSC_RECORD[lcsc]
            assert volts_from_mpn(mpn) == rated, (ref, mpn, volts_from_mpn(mpn), rated)
            cross = {n1, n2} <= GROUNDS                      # C32: between two grounds, across an isolation barrier
            if ref in PAIR_V:
                vn, vf, note = PAIR_V[ref]
            elif cross:
                vn, vf, note = 0.0, 1000.0, "between GND_H and CHASSIS: 0 V in use; PS1's barrier is rated 1000 VDC"
            else:
                vn, vf, note = span(n1, n2, 1), span(n1, n2, 2), (NET_V[n1][3] or NET_V[n2][3])
            caps.append(dict(ref=ref, value=c["value"], lcsc=lcsc, mpn=mpn, dielectric=diel, nets=f"{n1} / {n2}",
                             v_normal=round(vn, 2), v_fault=round(vf, 2), rated=rated,
                             pct_normal=round(100 * vn / rated, 1), pct_fault=round(100 * vf / rated, 1), note=note))
            if vn > 0.8 * rated:
                problems.append(f"{ref}: {vn:.1f} V in normal use on a {rated} V part")
            if vf > rated:
                problems.append(f"{ref}: {vf:.1f} V in a fault on a {rated} V part")
        else:
            size = re.search(r"_(\d{4})_", c["fp"]).group(1)
            r = ohms(c["value"])
            if r == 0:                                       # R37, the 0 ohm bond: rated by current, see j1_reversed.py
                ress.append(dict(ref=ref, value=c["value"], size=size, nets=f"{n1} / {n2}", v_bound=0.0,
                                 p_bound_mw=0.0, rated_mw=1000 * R_WATTS[size], pct=0.0,
                                 note="0 ohm bond: no voltage across it in use; a swapped J1 puts 7 to 15 A through it (C1)"))
                continue
            cross = {n1, n2} <= GROUNDS                      # R23, across the head's isolation
            v = 0.0 if cross else span(n1, n2, 2)
            p = v * v / r
            pct = 100 * p / R_WATTS[size]
            note = "between GND_H and CHASSIS: 0 V in use" if cross else ""
            if pct > 100:
                if ref not in EXPLAINED:
                    problems.append(f"{ref}: bound {1000 * p:.0f} mW on a {1000 * R_WATTS[size]:.0f} mW part, not explained")
                else:
                    note = f"{EXPLAINED[ref][0]}: {EXPLAINED[ref][1]}"
            ress.append(dict(ref=ref, value=c["value"], size=size, nets=f"{n1} / {n2}", v_bound=round(v, 2),
                             p_bound_mw=round(1000 * p, 1), rated_mw=1000 * R_WATTS[size], pct=round(pct, 1), note=note))
    over = sorted(r["ref"] for r in ress if r["pct"] > 100)
    stale = sorted(set(EXPLAINED) - set(over))
    if stale:
        problems.append(f"explained but not over the bound: {stale}")

    worst_cap = max(caps, key=lambda c: c["pct_normal"])
    worst_fault = max((c for c in caps if c["ref"] != "C32"), key=lambda c: c["pct_fault"])
    lines = ["# Capacitors and resistors against the nets they sit on", "",
             f"{len(caps)} fitted capacitors and {len(ress)} fitted resistors, from the round 4 netlist, the order's "
             "part list and LCSC's part records. Voltages are *calculated* bounds; ratings are *data sheet* (the part "
             "record, checked against a decode of the maker's part number).", "",
             f"- **Capacitors:** the highest in normal use is {worst_cap['ref']} at {worst_cap['v_normal']} V on a "
             f"{worst_cap['rated']} V part ({worst_cap['pct_normal']} %). The highest in a fault is "
             f"{worst_fault['ref']} at {worst_fault['v_fault']} V on a {worst_fault['rated']} V part "
             f"({worst_fault['pct_fault']} %): {worst_fault['note']}.",
             f"- **Resistors over their rating by the bound:** {', '.join(over)}. Each is explained below; "
             "R20 is the only one that is near its rating in normal use; the others pass it only in the fault named.",
             "- **X5R parts** (rated to 85 C): " + ", ".join(c["ref"] for c in caps if c["dielectric"] == "X5R") +
             ". C34 sits on +12V_L beside PS2, the hottest corner in the installed review's thermal model, and loses "
             "about half its capacitance at 12 V (*estimate*: typical for a 10 uF 25 V 0805; not read from Samsung's curve).", "",
             "## Capacitors", "",
             "| Part | Value | Maker part | Dielectric | Nets | Normal, V | Fault, V | Rated, V | Normal % | Fault % | Note |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in caps:
        lines.append(f"| {c['ref']} | {c['value']} | {c['mpn']} | {c['dielectric']} | {c['nets']} | {c['v_normal']} | "
                     f"{c['v_fault']} | {c['rated']} | {c['pct_normal']} | {c['pct_fault']} | {c['note']} |")
    lines += ["", "## Resistors", "",
              "| Part | Value | Size | Nets | Bound, V | Bound, mW | Rated, mW | % | Note |", "|---|---|---|---|---|---|---|---|---|"]
    for r in ress:
        lines.append(f"| {r['ref']} | {r['value']} | {r['size']} | {r['nets']} | {r['v_bound']} | {r['p_bound_mw']} | "
                     f"{r['rated_mw']:.0f} | {r['pct']} | {r['note']} |")
    lines += ["", "## Result", "", "PASS" if not problems else "FAIL: " + "; ".join(problems), ""]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    open(os.path.join(HERE, "out", "passives_at_limits.md"), "w", encoding="utf-8").write("\n".join(lines))
    json.dump(dict(capacitors=caps, resistors=ress, over_bound=over, problems=problems),
              open(os.path.join(HERE, "out", "passives_at_limits.json"), "w", encoding="utf-8"), indent=1)
    print("\n".join(lines[:9]))
    print("over the bound:", over)
    print("PASS" if not problems else "FAIL: " + "; ".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
