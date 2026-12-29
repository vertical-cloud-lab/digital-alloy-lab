"""Every IC pin in round6/design.py against the maker's pin table (typed in here from the data sheets).

For each pin: is it on the rail or ground its side of the part needs, is every input driven or biased, are two
push-pull outputs tied together, and does any net touch two isolation domains without going through a part that
is allowed to bridge them.

    python3 pins.py [--md FILE]      exit 1 on a finding rated "bad"
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parents[2]
spec = importlib.util.spec_from_file_location("design_r6", STUDY / "round6" / "design.py")
D = importlib.util.module_from_spec(spec)
sys.modules["design_r6"] = D
spec.loader.exec_module(D)
P = {p.ref: p for p in D.PARTS}

# pin types: P = supply in, G = ground, I = logic or analog input (needs a defined level), O = push-pull output,
# OD = open collector / open drain output, A = analog / timing / passive pin, X = no connection needed,
# PO = a regulator's or module's output (sources a rail). "@name" = the rail or ground group the pin belongs to.
T123 = {"1": "I", "2": "I", "3": "I", "4": "G", "5": "O", "6": "A", "7": "A", "8": "P"}      # Nexperia 74LVC1G123 rev. 8 p. 3
T08 = {"1": "I", "2": "I", "3": "G", "4": "O", "5": "P"}                                      # SN74LVC1G08 / 1G02 DBV
T11 = {"1": "I", "2": "G", "3": "I", "4": "O", "5": "P", "6": "I"}                            # SN74LVC1G11 DBV
SP = {"1": "O", "2": "I", "3": "I", "4": "I", "5": "G", "6": "A", "7": "A", "8": "P"}         # SP3485: RO, /RE, DE, DI, GND, A, B, VCC
PINS = {
    "U1": {"1": "G", "2": "P", "3": "I", "4": "A", "5": "I", "6": "X", "7": "A", "8": "O", "9": "G"},      # LM5164 DDA (PGOOD open)
    "U10": T123, "U12": T123, "U51": T123, "U52": T123,
    "U11": T08, "U13": T08, "U54": T08, "U50": T08,
    "U55": T11, "U57": T11,
    "U56": {"1": "I", "2": "G", "3": "I", "4": "O", "5": "P", "6": "I"},                      # SN74LVC1G175: CLK, GND, D, Q, VCC, /CLR
    "U53": {"1": "I", "2": "O", "3": "I", "4": "G", "5": "O", "6": "I", "7": "O", "8": "P"},  # SN74LVC3G14: 1A 3Y 2A GND 2Y 3A 1Y VCC
    "U20": {"1": "I", "2": "P", "3": "P", "4": "G", "5": "G", "6": "G", "7": "O", "8": "P"},  # UCC5304 DWV (SLUSDV5B p. 3)
    "U21": {"1": "X", "2": "A", "3": "A", "4": "X", "5": "G", "6": "OD", "7": "I", "8": "P"}, # 6N137S: A, K, GND, VO, VE, VCC
    "U27": {"1": "P", "2": "G", "3": "I", "4": "I", "5": "O"},                                # UCC27517 DBV (SLUSAY4D p. 4)
    "U22": {"3": "P", "2": "G", "1": "PO"}, "U30": {"3": "P", "2": "PO", "1": "G"},
    "U2": {"3": "P", "2": "PO", "1": "G"},
    "U23": {"1": "P", "2": "G", "3": "I", "4": "I", "5": "I", "6": "O", "7": "I", "8": "G", "9": "G", "10": "I", "11": "I",
            "12": "O", "13": "O", "14": "O", "15": "G", "16": "P"},                            # CA-IS3741: ENA pin 7, ENB pin 10
    "U31": {"1": "P", "2": "G", "3": "I", "4": "I", "5": "I", "6": "I", "7": "X", "8": "G", "9": "G", "10": "I", "11": "O",
            "12": "O", "13": "O", "14": "O", "15": "G", "16": "P"},                            # CA-IS3740: pin 7 NC, ENB pin 10
    "U32": {"1": "P", "2": "O", "3": "I", "4": "G", "5": "G", "6": "O", "7": "I", "8": "P"},  # CA-IS3722
    "U33": SP, "U34": SP, "U35": SP, "U36": SP, "U37": SP, "U38": SP,
    "U24": {"1": "P", "2": "I", "3": "I", "4": "O", "5": "I", "6": "I", "7": "I", "8": "G"},  # DAC8551: VDD VREF VFB VOUT /SYNC SCLK DIN GND
    "U25": {"1": "P", "2": "PO", "3": "G"},                                                    # REF3025: IN OUT GND
    "U26": {"1": "X", "2": "I", "3": "I", "4": "G", "5": "X", "6": "O", "7": "P", "8": "X"},  # OPA197 D
    "U41": {"1": "A", "2": "A", "3": "G", "4": "OD"}, "U42": {"1": "A", "2": "A", "3": "G", "4": "OD"},
    "U43": {"1": "A", "2": "A", "3": "G", "4": "OD"}, "U44": {"1": "A", "2": "A", "3": "G", "4": "OD"},
    "PS1": {"1": "G", "2": "P", "3": "G", "4": "PO"}, "PS2": {"1": "G", "2": "P", "3": "G", "4": "PO"},
    "Q1": {"1": "I", "2": "G", "3": "A"},
}
# the Pico 2: direction of each used GPIO as the board's spec (design/spec.md section 2) gives it
PICO_OUT = {"4", "5", "6", "7", "9", "11", "12", "14", "15", "17", "20", "22", "24", "25", "27"}
PICO_IN = {"1", "2", "10", "16", "19", "21", "26", "29", "31", "32", "34"}
PINS["A1"] = {}
for pin, net in P["A1"].pins.items():
    PINS["A1"][pin] = ("G" if net == "GND" else "PO" if pin == "36" else "P" if pin == "39" else
                       "O" if pin in PICO_OUT else "I" if pin in PICO_IN else "X")

# which supply and ground each IC side must sit on: ref -> {pin: net}
RAIL = {
    "U20": {"2": "+3V3", "3": "+3V3", "4": "GND", "5": "GND_L", "6": "GND_L", "8": "+12V_L"},
    "U21": {"5": "GND_L", "8": "+5V_L", "7": "+5V_L", "3": "GND"},
    "U27": {"1": "+12V_L", "2": "GND_L"},
    "U23": {"1": "+3V3", "2": "GND", "8": "GND", "7": "+3V3", "9": "GND_L", "15": "GND_L", "16": "+5V_L", "10": "+5V_L"},
    "U31": {"1": "+3V3", "2": "GND", "8": "GND", "9": "GND_H", "15": "GND_H", "16": "+3V3_H", "10": "+3V3_H"},
    "U32": {"1": "+3V3", "4": "GND", "5": "GND_H", "8": "+3V3_H"},
    "U24": {"1": "+5V_L", "8": "GND_L"}, "U25": {"1": "+5V_L", "3": "GND_L"}, "U26": {"7": "+12V_L", "4": "GND_L"},
    "U22": {"3": "+12V_L", "2": "GND_L", "1": "+5V_L"}, "U30": {"3": "+5V_H", "1": "GND_H", "2": "+3V3_H"},
    "PS1": {"1": "GND", "2": "+5V", "3": "GND_H", "4": "+5V_H"}, "PS2": {"1": "GND", "2": "+5V", "3": "GND_L", "4": "+12V_L"},
    "U1": {"1": "GND", "9": "GND", "2": "+24V"},
}
for r in ("U10", "U12", "U51", "U52", "U53"):
    RAIL[r] = {"8": "+3V3", "4": "GND"}
for r in ("U11", "U13", "U54", "U50"):
    RAIL[r] = {"5": "+3V3", "3": "GND"}
for r in ("U55", "U56", "U57"):
    RAIL[r] = {"5": "+3V3", "2": "GND"}
for r in ("U33", "U34", "U35", "U36", "U37", "U38"):
    RAIL[r] = {"8": "+3V3_H", "5": "GND_H"}

BRIDGES = {"U20", "U21", "U23", "U31", "U32", "U41", "U42", "U43", "U44", "PS1", "PS2", "R23", "C32", "R37", "C51",
           "J2", "MH1", "MH2", "MH3", "MH4"}      # parts allowed to touch two domains (isolators, modules, chassis ties)
GROUND_OF = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}
SUPPLIES = set(D.POWER_NETS)

nets = {}
for p in D.PARTS:
    for pin, n in p.pins.items():
        if n:
            nets.setdefault(n, []).append((p.ref, pin))

findings = []          # (level, text)


def typ(ref, pin):
    return PINS.get(ref, {}).get(pin)


# 1. supply and ground pins
for ref, want in RAIL.items():
    for pin, net in want.items():
        got = P[ref].pins.get(pin, "")
        if got != net:
            findings.append(("bad", f"{ref} pin {pin} is on {got or 'nothing'}, the data sheet's pin needs {net}"))
for ref, table in PINS.items():
    if ref not in P:
        continue
    for pin, t in table.items():
        net = P[ref].pins.get(pin, "")
        if t in ("P", "G", "I", "O", "OD", "PO") and not net and not (ref == "A1"):
            if not P[ref].dnp:
                findings.append(("bad" if t != "O" else "note", f"{ref} pin {pin} ({t}) has no net"))
    missing = set(P[ref].pins) - set(table)
    if missing:
        findings.append(("bad", f"{ref}: pins {sorted(missing)} are not in my pin table"))


# 2. inputs: driven or biased?
def passive_neighbors(net, seen=None):
    """nets reachable from net through one resistor (not capacitors: a capacitor gives no DC level)"""
    out = set()
    for ref, pin in nets.get(net, []):
        if ref.startswith("R") and not P[ref].dnp:
            other = [n for k, n in P[ref].pins.items() if k != pin]
            out.update(n for n in other if n)
    return out


def drivers(net):
    return [(r, p) for r, p in nets.get(net, []) if typ(r, p) in ("O", "OD", "PO") and not P[r].dnp]


def has_level(net):
    if net in SUPPLIES or drivers(net):
        return True
    return any(n in SUPPLIES or drivers(n) for n in passive_neighbors(net))


rows = []
for ref, table in sorted(PINS.items()):
    if ref not in P or P[ref].dnp:
        continue
    for pin, t in sorted(table.items(), key=lambda kv: int(kv[0])):
        net = P[ref].pins.get(pin, "")
        if t == "I":
            drv = drivers(net)
            push = [d for d in drv if typ(*d) == "O"]
            bias = sorted(n for n in passive_neighbors(net) if n in SUPPLIES)
            state = ("driven by " + ", ".join(f"{r}.{p}" for r, p in drv)) if drv else ""
            if net in SUPPLIES:
                state = "tied to " + net
            if bias:
                state += (" + " if state else "") + "resistor to " + ", ".join(bias)
            via = sorted(n for n in passive_neighbors(net) if n not in SUPPLIES and drivers(n))
            if via:
                state += (" + " if state else "") + "through a resistor from " + ", ".join(
                    f"{n} ({', '.join(f'{r}.{q}' for r, q in drivers(n))})" for n in via)
            if not has_level(net):
                only_dnp = all(P[r].dnp for r, q in nets.get(net, []) if (r, q) != (ref, pin))
                findings.append(("note" if only_dnp else "bad",
                                 f"{ref} pin {pin} (input) on {net}: no driver and no resistor to a rail"
                                 + (" (everything else on this net is not fitted)" if only_dnp else "")))
                state = "FLOATING" + (" (option not fitted)" if only_dnp else "")
            rows.append((ref, pin, net, state))
        if t == "O":
            others = [d for d in drivers(net) if d != (ref, pin) and typ(*d) == "O"]
            if others:
                lvl = "note" if {ref} | {o[0] for o in others} >= {"A1"} else "bad"
                findings.append((lvl, f"two push-pull outputs on {net}: {ref}.{pin} and " + ", ".join(f"{r}.{p}" for r, p in others)))

# 3. the Pico's pins that sit on a logic output with no series resistor (firmware could fight the gate)
for pin in sorted(PICO_IN, key=int):
    net = P["A1"].pins[pin]
    push = [d for d in drivers(net) if typ(*d) == "O" and d[0] != "A1"]
    if push:
        findings.append(("note", f"Pico pin {pin} ({net}) sits directly on the output of " + ", ".join(f"{r}.{p}" for r, p in push)
                         + ": if firmware ever made it an output the two would fight"))

# 4. nets that touch two domains
for net, pins in sorted(nets.items()):
    doms = {P[r].domain for r, _ in pins if r not in BRIDGES and P[r].domain != "CHASSIS"}
    if len(doms) > 1 and net not in ("CHASSIS", "CHASSIS_E"):
        findings.append(("bad", f"net {net} has parts of {sorted(doms)} on it: " + ", ".join(f"{r}.{p}" for r, p in pins)))

out = ["| Part | Pin | Net | How it gets its level |", "|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]
text = (f"{len(rows)} input pins on fitted ICs checked; {sum(1 for f in findings if f[0] == 'bad')} bad, "
        f"{sum(1 for f in findings if f[0] == 'note')} notes.\n\n"
        + "\n".join(f"- **{lvl}**: {t}" for lvl, t in findings) + "\n\n" + "\n".join(out) + "\n")
print(text)
if "--md" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--md") + 1]).write_text("<!-- written by checks/pins.py -->\n" + text)
sys.exit(1 if any(f[0] == "bad" for f in findings) else 0)
