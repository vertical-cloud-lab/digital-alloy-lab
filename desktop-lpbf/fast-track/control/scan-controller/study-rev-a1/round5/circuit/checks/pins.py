"""Item 2 of the review: every IC pin.

For every pin of every IC in round4/design.py this lists what the pin is (from the maker's pin table, typed in below
and checked against the data sheet notes in ../datasheets/), what else is on its net, and then asks four questions:

  1. Is any input left without a driver and without a pull? (floating)
  2. Do two push-pull outputs share a net? (contention)
  3. Is any input driven from a chip on a different supply rail, so that it can be driven while its own chip is
     unpowered, or left undriven while its own chip is powered?
  4. Does each driver's worst output level meet each receiver's worst input threshold?

The pin roles are typed in here, not taken from the repo's symbols, so a wrong symbol would show up as a difference.

Run: python pins.py      (writes out/pins.md and out/pins.json; exit code 1 if question 1, 2 or 4 fails)
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R4 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round4"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("r4design", os.path.join(R4, "design.py"))
D = importlib.util.module_from_spec(spec)
sys.modules["r4design"] = D
spec.loader.exec_module(D)
PARTS = [p for p in D.PARTS]
BYREF = {p.ref: p for p in PARTS}

# ------------------------------------------------------------------ pin roles, from the makers' pin tables
# in = logic input, out = push-pull output, od = open collector or open drain, pwr / gnd, an = analog, nc = no
# connection inside, pas = passive (timing node, bootstrap, switch node, bus line)
ROLES = {
    "LM5164DDAR": {"1": ("GND", "gnd"), "2": ("VIN", "pwr"), "3": ("EN/UVLO", "an"), "4": ("RON", "pas"), "5": ("FB", "an"),
                   "6": ("PGOOD", "od"), "7": ("BST", "pas"), "8": ("SW", "pas"), "9": ("pad", "gnd")},
    "74LVC1G123": {"1": ("/A", "in"), "2": ("B", "in"), "3": ("/CLR", "in"), "4": ("GND", "gnd"), "5": ("Q", "out"),
                   "6": ("Cext", "pas"), "7": ("Rext/Cext", "pas"), "8": ("VCC", "pwr")},
    "74LVC1G08": {"1": ("A", "in"), "2": ("B", "in"), "3": ("GND", "gnd"), "4": ("Y", "out"), "5": ("VCC", "pwr")},
    "74LVC1G02": {"1": ("A", "in"), "2": ("B", "in"), "3": ("GND", "gnd"), "4": ("Y", "out"), "5": ("VCC", "pwr")},
    "74LVC1G11": {"1": ("A", "in"), "2": ("GND", "gnd"), "3": ("B", "in"), "4": ("Y", "out"), "5": ("VCC", "pwr"), "6": ("C", "in")},
    "74LVC1G175": {"1": ("CP", "in"), "2": ("GND", "gnd"), "3": ("D", "in"), "4": ("Q", "out"), "5": ("VCC", "pwr"), "6": ("/MR", "in")},
    "74LVC3G14": {"1": ("1A", "in"), "2": ("3Y", "out"), "3": ("2A", "in"), "4": ("GND", "gnd"), "5": ("2Y", "out"),
                  "6": ("3A", "in"), "7": ("1Y", "out"), "8": ("VCC", "pwr")},
    "CA-IS3740HW": {"1": ("VDDA", "pwr"), "2": ("GNDA", "gnd"), "3": ("VI1", "in"), "4": ("VI2", "in"), "5": ("VI3", "in"),
                    "6": ("VI4", "in"), "7": ("NC", "nc"), "8": ("GNDA", "gnd"), "9": ("GNDB", "gnd"), "10": ("ENB", "in"),
                    "11": ("VO4", "out"), "12": ("VO3", "out"), "13": ("VO2", "out"), "14": ("VO1", "out"), "15": ("GNDB", "gnd"),
                    "16": ("VDDB", "pwr")},
    "CA-IS3722HS": {"1": ("VDDA", "pwr"), "2": ("VO1", "out"), "3": ("VI2", "in"), "4": ("GNDA", "gnd"), "5": ("GNDB", "gnd"),
                    "6": ("VO2", "out"), "7": ("VI1", "in"), "8": ("VDDB", "pwr")},
    "CA-IS3741LW": {"1": ("VDDA", "pwr"), "2": ("GNDA", "gnd"), "3": ("VI1", "in"), "4": ("VI2", "in"), "5": ("VI3", "in"),
                    "6": ("VO4", "out"), "7": ("ENA", "in"), "8": ("GNDA", "gnd"), "9": ("GNDB", "gnd"), "10": ("ENB", "in"),
                    "11": ("VI4", "in"), "12": ("VO3", "out"), "13": ("VO2", "out"), "14": ("VO1", "out"), "15": ("GNDB", "gnd"),
                    "16": ("VDDB", "pwr")},
    "SP3485EN": {"1": ("RO", "out3"), "2": ("/RE", "in"), "3": ("DE", "in"), "4": ("DI", "in"), "5": ("GND", "gnd"),
                 "6": ("A", "pas"), "7": ("B", "pas"), "8": ("VCC", "pwr")},
    "AMS1117-3.3": {"1": ("GND", "gnd"), "2": ("VOUT", "pwr"), "3": ("VIN", "pwr")},
    "78L05": {"1": ("OUT", "pwr"), "2": ("GND", "gnd"), "3": ("IN", "pwr")},
    "B0505S-1WR3": {"1": ("-Vin", "gnd"), "2": ("+Vin", "pwr"), "3": ("0V", "gnd"), "4": ("+Vo", "pwr")},
    "B0512S-1WR3": {"1": ("-Vin", "gnd"), "2": ("+Vin", "pwr"), "3": ("0V", "gnd"), "4": ("+Vo", "pwr")},
    "DAC8551IADGKR": {"1": ("VDD", "pwr"), "2": ("VREF", "an"), "3": ("VFB", "an"), "4": ("VOUT", "an"), "5": ("/SYNC", "in"),
                      "6": ("SCLK", "in"), "7": ("DIN", "in"), "8": ("GND", "gnd")},
    "REF3025": {"1": ("IN", "pwr"), "2": ("OUT", "an"), "3": ("GND", "gnd")},
    "OPA197IDR": {"1": ("NC", "nc"), "2": ("-IN", "an"), "3": ("+IN", "an"), "4": ("V-", "gnd"), "5": ("NC", "nc"),
                  "6": ("OUT", "an"), "7": ("V+", "pwr"), "8": ("NC", "nc")},
    "6N137S-TA1-L": {"1": ("NC", "nc"), "2": ("anode", "led"), "3": ("cathode", "led"), "4": ("NC", "nc"), "5": ("GND", "gnd"),
                     "6": ("VO", "od"), "7": ("VE", "in"), "8": ("VCC", "pwr")},
    "UCC27517DBVR": {"1": ("VDD", "pwr"), "2": ("GND", "gnd"), "3": ("IN+", "in"), "4": ("IN-", "in"), "5": ("OUT", "out")},
    "EL357N(A)": {"1": ("anode", "led"), "2": ("cathode", "led"), "3": ("emitter", "gnd"), "4": ("collector", "od")},
    "2N7002": {"1": ("gate", "in"), "2": ("source", "gnd"), "3": ("drain", "od")},
    "BSS138P": {"1": ("gate", "in"), "2": ("source", "gnd"), "3": ("drain", "od")},
}
# The Pico's pins as PR 556's firmware sets them (pins_init and the PIO programs), and their state in reset
PICO_GP = {"1": 0, "2": 1, "4": 2, "5": 3, "6": 4, "7": 5, "9": 6, "10": 7, "11": 8, "12": 9, "14": 10, "15": 11, "16": 12,
           "17": 13, "19": 14, "20": 15, "21": 16, "22": 17, "24": 18, "25": 19, "26": 20, "27": 21, "29": 22, "31": 26,
           "32": 27, "34": 28}
# outputs: XY_CLK, XY_SYNC, XY_X, XY_Y, XY_Z (xy2_100.pio sets pin directions for SYNC, X, Y, Z and GATE_REQ), GATE_REQ,
# WD_HB, DAC_SCLK, DAC_MOSI, DAC_CS
PICO_OUT = {2, 3, 4, 5, 6, 8, 9, 10, 11, 13}
PICO_OTHER = {"3": "gnd", "8": "gnd", "13": "gnd", "18": "gnd", "23": "gnd", "28": "gnd", "33": "gnd", "38": "gnd",
              "30": "RUN (pull-up on the module)", "35": "ADC_VREF", "36": "pwr", "37": "3V3_EN (pull-up on the module)",
              "39": "pwr", "40": "VBUS"}

# supply rail of each IC's logic pins (the rail its input thresholds and output levels follow)
def rail_of(part, pin):
    v = part.value
    if v.startswith("CA-IS37"):
        a_side = {"CA-IS3740HW": set("12345678"), "CA-IS3722HS": set("1234"), "CA-IS3741LW": set("12345678")}[v]
        return part.pins["1"] if pin in a_side else part.pins["16" if v != "CA-IS3722HS" else "8"]
    for k, (name, role) in ROLES.get(v, {}).items():
        if role == "pwr" and name in ("VCC", "VDD", "VDDA", "V+", "VIN", "IN"):
            return part.pins[k]
    if part.ref == "A1":
        return "+3V3"
    if v in ("2N7002", "BSS138P"):
        return None
    return None

# logic levels: (VIH min, VIL max) as a fraction of the rail or volts; (VOH min, VOL max) at the load here
def thresholds(part, pin, vrail):
    v = part.value
    if v.startswith("74LVC3G14") or (v == "74LVC1G123"):
        return (1.9 if vrail < 4 else 3.4, 0.7 if vrail < 4 else 1.2, "Schmitt: VT+ max, VT- min")      # Nexperia, 3.0 V rows
    if v.startswith("74LVC"):
        return (2.0, 0.8, "VIH 2.0 V, VIL 0.8 V at 2.7 to 3.6 V")
    if v.startswith("CA-IS37"):
        return (0.7 * vrail, 0.3 * vrail, "0.7 x VDD, 0.3 x VDD")
    if v == "SP3485EN":
        return (2.0, 0.8, "VIH 2.0 V, VIL 0.8 V")
    if v == "DAC8551IADGKR":
        return (0.7 * vrail, 0.3 * vrail, "0.7 x VDD, 0.3 x VDD at 5 V")
    if v == "UCC27517DBVR":
        return (2.4, 1.0, "VIH 2.4 V max, VIL 1.0 V min, independent of VDD")
    if v == "6N137S-TA1-L":
        return (2.0, 0.8, "VEH 2.0 V, VEL 0.8 V")
    if part.ref == "A1":
        return (2.0, 0.8, "RP2350 at 3.3 V: VIH 2.0 V, VIL 0.8 V")
    if v == "2N7002":
        return (2.5, 1.0, "VGS(th) 1.0 to 2.5 V")
    if v == "BSS138P":
        return (1.5, 0.9, "VGS(th) 0.9 to 1.5 V")
    return (None, None, "")

RAIL_V = {"+3V3": (3.2, 3.4), "+3V3_H": (3.2, 3.4), "+5V_L": (4.75, 5.25), "+12V_L": (11.0, 13.5), "+5V": (4.84, 5.14),
          "+5V_H": (4.5, 5.7), "+24V": (11.6, 28.8)}

def out_levels(part, vrail_lo):
    v = part.value
    if v.startswith("74LVC"):
        return (vrail_lo - 0.2, 0.2, "LVC at 100 uA to 4 mA: VCC - 0.2 V / 0.2 V (0.55 V at 24 mA)")
    if v.startswith("CA-IS37"):
        return (vrail_lo - 0.4, 0.4, "VDD - 0.4 V / 0.4 V at 4 mA")
    if v == "SP3485EN":
        return (vrail_lo - 0.4, 0.4, "RO: VCC - 0.4 V / 0.4 V")
    if part.ref == "A1":
        return (2.62, 0.5, "RP2350 at 4 mA drive: VOH 2.62 V, VOL 0.5 V")
    return (None, None, "")

# ------------------------------------------------------------------ nets
net_pins = defaultdict(list)                     # net -> [(ref, pin)]
for p in PARTS:
    for pin, net in p.pins.items():
        if net:
            net_pins[net].append((p.ref, pin))

def two_pin_other(ref, net):
    p = BYREF[ref]
    others = [n for n in p.pins.values() if n and n != net]
    return others[0] if others else None

def is_rail(net):
    return net in D.POWER_NETS or net.startswith("+") or net.startswith("GND") or net in ("0V_F", "CHASSIS", "CHASSIS_E")

def role(ref, pin):
    p = BYREF[ref]
    if ref == "A1":
        if pin in PICO_GP:
            return (f"GP{PICO_GP[pin]}", "out" if PICO_GP[pin] in PICO_OUT else "in")
        return (PICO_OTHER[pin], "gnd" if PICO_OTHER[pin] == "gnd" else "pwr" if PICO_OTHER[pin] == "pwr" else "nc")
    return ROLES.get(p.value, {}).get(pin, ("?", "?"))

ICS = [p for p in PARTS if re.match(r"^(U|A|PS|Q)\d", p.ref)]
missing = sorted({p.value for p in ICS if p.ref != "A1" and p.value not in ROLES})
assert not missing, missing

def describe_net(net, me):
    """Who drives the net, what pulls it, and what else hangs on it."""
    drivers, ods, inputs, pulls, series, others = [], [], [], [], [], []
    for ref, pin in net_pins[net]:
        if (ref, pin) == me:
            continue
        p = BYREF[ref]
        if p.dnp:
            others.append(f"{ref} (not fitted)")
            continue
        if re.match(r"^(U|A|PS|Q)\d", ref):
            name, r = role(ref, pin)
            {"out": drivers, "out3": drivers, "od": ods, "in": inputs}.get(r, others).append(f"{ref}.{name}")
        elif ref.startswith("R") and len(p.pins) == 2:
            o = two_pin_other(ref, net)
            (pulls if o and is_rail(o) else series).append(f"{ref} {p.value.split()[0]} to {o}")
        else:
            others.append(ref)
    return drivers, ods, inputs, pulls, series, others

rows, flags = [], []
for p in ICS:
    for pin, net in p.pins.items():
        name, r = role(p.ref, pin)
        rec = dict(ref=p.ref, value=p.value, fitted=not p.dnp, pin=pin, name=name, role=r, net=net or "(none)")
        if not net:
            rec["verdict"] = "open"
            if r in ("in",) and not p.dnp:
                rec["verdict"] = "FLOATING INPUT"
                flags.append(("floating", p.ref, pin, name, "no net"))
            rows.append(rec)
            continue
        drivers, ods, inputs, pulls, series, others = describe_net(net, (p.ref, pin))
        rec.update(drivers=drivers, open_drain=ods, inputs=inputs, pulls=pulls, series=series, others=others)
        if p.dnp:
            rec["verdict"] = "not fitted"
            rows.append(rec)
            continue
        if r == "in":
            # follow one series resistor to find a driver behind it
            behind = []
            for s in series:
                rref = s.split()[0]
                o = two_pin_other(rref, net)
                d2 = describe_net(o, (rref, [k for k, v in BYREF[rref].pins.items() if v == o][0]))
                behind += [f"{x} through {rref}" for x in d2[0] + d2[1]]
            tied = is_rail(net)
            src = drivers + ods + behind
            if tied:
                rec["verdict"] = f"tied to {net}"
            elif not src and not pulls and p.ref == "A1":
                rec["verdict"] = "Pico pin the firmware does not use: rests on the pad's own pull-down (36 to 113 kohm)"
            elif not src and not pulls:
                rec["verdict"] = "FLOATING INPUT"
                flags.append(("floating", p.ref, pin, name, net))
            elif not src and pulls:
                rec["verdict"] = "pulled only: " + "; ".join(pulls)
            else:
                # supply of each driver against this pin's supply
                my_rail = rail_of(p, pin)
                cross = []
                for dsc in src:
                    dref, dname = dsc.split(" ")[0].split(".")
                    dp = BYREF[dref]
                    dpin = [k for k in dp.pins if role(dref, k)[0] == dname and dp.pins[k] in (net, *[two_pin_other(s.split()[0], net) for s in series])][0]
                    d_rail = rail_of(dp, dpin)
                    if d_rail and my_rail and d_rail != my_rail:
                        cross.append(f"{dref} on {d_rail}")
                    # level check for push-pull drivers on a direct net
                    if dsc in drivers and my_rail in RAIL_V and d_rail in RAIL_V:
                        voh, vol, _ = out_levels(dp, RAIL_V[d_rail][0])
                        vih, vil, how = thresholds(p, pin, RAIL_V[my_rail][1])
                        if voh is not None and vih is not None:
                            rec.setdefault("levels", []).append(
                                dict(driver=dref, voh_min=round(voh, 2), vih_min=round(vih, 2), vol_max=vol, vil_max=round(vil, 2),
                                     ok=bool(voh >= vih and vol <= vil), how=how))
                            if not (voh >= vih and vol <= vil):
                                flags.append(("levels", p.ref, pin, name, f"{dref} VOH {voh:.2f} V against VIH {vih:.2f} V"))
                rec["verdict"] = "driven" + (" (no pull: follows the driver's reset state)" if not pulls and any(d.startswith("A1.") for d in src) else "")
                if cross:
                    rec["cross_rail"] = cross
        elif r in ("out", "out3"):
            if len([d for d in drivers if not d.endswith(".RO")]) > 0 and r == "out":
                rec["verdict"] = "CONTENTION with " + ", ".join(drivers)
                flags.append(("contention", p.ref, pin, name, net))
            else:
                rec["verdict"] = "drives " + (", ".join(inputs + [s for s in series]) or "nothing (test point or open)")
        elif r == "od":
            rec["verdict"] = ("pull-up " + "; ".join(pulls)) if pulls else ("open" if not (inputs or series) else "NO PULL-UP")
            if not pulls and (inputs or series) and name != "drain":
                flags.append(("no pull-up", p.ref, pin, name, net))
        else:
            rec["verdict"] = r
        rows.append(rec)

# ------------------------------------------------------------------ report
cross_rows = [r for r in rows if r.get("cross_rail")]
level_rows = [(r, l) for r in rows for l in r.get("levels", [])]
pico_no_pull = [r for r in rows if r["verdict"].startswith("driven (no pull")]
md = ["# Every IC pin of round 4, from `round4/design.py`", "",
      f"{len(ICS)} ICs, modules and transistors, {len(rows)} pins. Roles are the makers' pin tables as typed into `pins.py`.", "",
      "## Answers", "",
      f"1. Inputs with no driver and no pull: **{sum(f[0] == 'floating' for f in flags)}**" +
      "".join(f"\n   - {f[1]} pin {f[2]} ({f[3]}), net {f[4]}" for f in flags if f[0] == "floating"),
      f"2. Nets with two push-pull outputs: **{sum(f[0] == 'contention' for f in flags)}**",
      f"3. Open-collector outputs with a load and no pull-up: **{sum(f[0] == 'no pull-up' for f in flags)}**",
      f"4. Driver and receiver level pairs checked: **{len(level_rows)}**, failing: **{sum(not l['ok'] for _, l in level_rows)}**" +
      "".join(f"\n   - {r['ref']} pin {r['pin']} ({r['name']}): {l['driver']} gives {l['voh_min']} V, needs {l['vih_min']} V" for r, l in level_rows if not l["ok"]),
      f"5. Inputs driven from a chip on another supply rail: **{len(cross_rows)}** (listed below; each is looked at in the supply-order table)",
      f"6. Inputs driven only by a Pico pin, with no resistor to hold them while the Pico is in reset: **{len(pico_no_pull)}**" +
      "".join(f"\n   - {r['ref']} pin {r['pin']} ({r['name']}), net {r['net']}" for r in pico_no_pull), "",
      "## Inputs driven across supply rails", "", "| Pin | Net | Its rail | Driven from |", "|---|---|---|---|"]
for r in cross_rows:
    md.append(f"| {r['ref']} pin {r['pin']} ({r['name']}) | {r['net']} | {rail_of(BYREF[r['ref']], r['pin'])} | {', '.join(r['cross_rail'])} |")
md += ["", "## Level pairs", "", "| Receiver | Driver | Driver's lowest high | Receiver needs | Driver's highest low | Receiver allows | OK |", "|---|---|---|---|---|---|---|"]
for r, l in level_rows:
    md.append(f"| {r['ref']} pin {r['pin']} ({r['name']}) | {l['driver']} | {l['voh_min']} V | {l['vih_min']} V | {l['vol_max']} V | {l['vil_max']} V | {'yes' if l['ok'] else '**no**'} |")
md += ["", "## All pins", "", "| Part | Pin | Name | Net | Verdict | Driven by | Pulls | Series | Loads |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['ref']}{'' if r['fitted'] else ' (not fitted)'} {r['value']} | {r['pin']} | {r['name']} | {r['net']} | {r['verdict']} | "
              f"{', '.join(r.get('drivers', []) + r.get('open_drain', []))} | {'; '.join(r.get('pulls', []))} | {'; '.join(r.get('series', []))} | {', '.join(r.get('inputs', []))} |")
md += ["", "## Connector pins", "", "| Connector | Pin | Net | What is on the net |", "|---|---|---|---|"]
conn_rows = []
for p in PARTS:
    if re.match(r"^J\d", p.ref):
        for pin, net in p.pins.items():
            if not net:
                md.append(f"| {p.ref} {p.value} | {pin} | (none) | |")
                continue
            drivers, ods, inputs, pulls, series, others = describe_net(net, (p.ref, pin))
            what = ", ".join(drivers + ods + inputs + pulls + series + [o for o in others if not o.startswith("TP")])
            conn_rows.append(dict(ref=p.ref, pin=pin, net=net, what=what))
            md.append(f"| {p.ref} {p.value}{'' if not p.dnp else ' (not fitted)'} | {pin} | {net} | {what} |")
open(os.path.join(OUT, "pins.md"), "w").write("\n".join(md) + "\n")
json.dump(dict(rows=rows, flags=flags), open(os.path.join(OUT, "pins.json"), "w"), indent=1)

print(f"{len(ICS)} ICs, {len(rows)} pins")
for f in flags:
    print("FLAG", f)
print("cross-rail inputs:", len(cross_rows))
for r in cross_rows:
    print("  ", r["ref"], r["pin"], r["name"], r["net"], "<-", r["cross_rail"])
print("level pairs:", len(level_rows), "failing:", sum(not l["ok"] for _, l in level_rows))
for r, l in level_rows:
    if not l["ok"]:
        print("  ", r["ref"], r["pin"], r["name"], l)
print("Pico-driven inputs with no pull:", [(r["ref"], r["name"], r["net"]) for r in pico_no_pull])
print("open pins:", [(r["ref"], r["pin"], r["name"]) for r in rows if r["verdict"] == "open" and r["fitted"]])
print("pulled only:", [(r["ref"], r["name"], r["net"], r["verdict"]) for r in rows if r["verdict"].startswith("pulled only")])
sys.exit(1 if any(f[0] in ("floating", "contention", "levels") for f in flags) else 0)
