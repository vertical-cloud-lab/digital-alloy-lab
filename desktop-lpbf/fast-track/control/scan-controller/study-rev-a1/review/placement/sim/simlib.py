#!/usr/bin/env python3
"""Shared pieces for the "board as routed" simulations: boards, nets as ideal wires or as extracted copper, the rail
models (sources, capacitors, loads), and an ngspice runner.

Copper: ../scripts/extract.py (every track and via as series R-L, capacitance to the plane, pads as terminals), with
the return plane taken as In1.Cu only (as sim_buck_ngspice.py does), so tracks on In2.Cu and B.Cu get their height to
In1.Cu: an upper bound on their inductance. `PLANES_ALL` (all four layers count as return planes) is the lower bound.

Grounds: every domain has a solid plane on In1.Cu (one island per domain) and pours on the other three layers, so a
ground net is one ideal node. The strip inductance of a supply track already is the loop inductance with its return
in the plane right under it. What that leaves out is each IC's own ground pad, its neck into the pour and its via:
`GND_PIN` (0.3 nH, 1 mohm, estimate: a 0.21 mm F.Cu-In1.Cu via is 0.09 nH by the same formula, plus the pad's neck)
is put in series with the ground of each switching load in the routed case only.

Capacitors (typical MLCC values; C at the DC bias of their rail, ESL includes the via to the plane, as in
sim_buck.py): 100 nF 0603 X7R 90 nF / 20 mohm / 0.7 nH; 1 uF 0805 25 V X7R 0.85 uF at 5 V, 0.6 uF at 12 V /
10 mohm / 0.8 nH; 10 uF 0805 7 uF at 3.3 V, 6 uF at 5 V, 4 uF at 12 V / 5 mohm / 1.0 nH; 22 uF 1206 15 uF at
3.3 V / 4 mohm / 1.2 nH; 1 nF and 22 pF C0G as drawn, 50 mohm / 0.6 nH. The "ideal" case keeps every part's own ESR
and ESL and removes only the copper.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from extract import extract, to_spice  # noqa: E402
from kicad_board import Board  # noqa: E402

SC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))          # .../scan-controller
BOARDS = {"round2": os.path.join(SC, "study-rev-a1", "round2", "round2.kicad_pcb"),
          "revA": os.path.join(SC, "kicad", "scan-controller.kicad_pcb")}
OUT = os.path.abspath(os.path.join(HERE, "..", "out"))
PLANES = ("In1.Cu",)
PLANES_ALL = ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")
GND_PIN = dict(l=0.3e-9, r=1e-3)

_boards = {}


def board(name, planes=PLANES):
    key = (name, tuple(planes))
    if key not in _boards:
        _boards[key] = Board.load(BOARDS[name], planes=list(planes))
    return _boards[key]


def tag_of(net):
    return "n_" + "".join(ch if ch.isalnum() else "_" for ch in net).strip("_").lower()


class CuNet:
    """One net in a deck. case "ideal": every pad is the same node. Otherwise the net's routed copper as a
    subcircuit, whose terminals are the pads. node("U27.1") gives the deck node of a pad."""

    def __init__(self, b, net, case):
        self.net, self.case, self.tag = net, case, tag_of(net)
        self.text = ""
        if case == "ideal":
            self.map = None
            self.pads = sorted(f"{q.ref}.{q.num}" for q in b.pads_of_net(net))
        else:
            ex = extract(b, net)
            self.ex = ex
            txt, ports = to_spice(ex, "cu_" + self.tag)
            self.map = ex["pads"]
            self.pads = sorted(ex["pads"])
            self.text = txt + f"Xcu_{self.tag} " + " ".join(f"{self.tag}_{p}" for p in ports) + f" 0 cu_{self.tag}\n"
            self.r_total = sum(x["r_ohm"] for x in ex["branches"])
            self.l_total = sum(x["l_h"] for x in ex["branches"])
            self.c_total = sum(x["c_f"] for x in ex["branches"])
            self.len_total = ex["total_len_mm"]

    def node(self, pad):
        if self.map is None:
            return self.tag
        if pad not in self.map:
            raise KeyError(f"{pad} is not a pad of {self.net}")
        return f"{self.tag}_{self.map[pad]}"


def gnd_node(case, name):
    """An IC's own ground node: 0 for ideal wires, else 0.3 nH + 1 mohm to the plane (GND_PIN). Returns
    (node, deck lines)."""
    if case == "ideal":
        return "0", ""
    n = f"g_{name}"
    return n, f"Lg_{name} {n} g_{name}_m {GND_PIN['l']:g}\nRg_{name} g_{name}_m 0 {GND_PIN['r']:g}\n"


# capacitor kinds at the bias of their rail: (C, ESR, ESL incl. its via)
CAPS = {
    ("100n", 3.3): (90e-9, 0.020, 0.7e-9), ("100n", 5.0): (90e-9, 0.020, 0.7e-9), ("100n", 12.0): (90e-9, 0.020, 0.7e-9),
    ("1u", 5.0): (0.85e-6, 0.010, 0.8e-9), ("1u", 12.0): (0.6e-6, 0.010, 0.8e-9),
    ("10u", 3.3): (7e-6, 0.005, 1.0e-9), ("10u", 5.0): (6e-6, 0.005, 1.0e-9), ("10u", 12.0): (4e-6, 0.005, 1.0e-9),
    ("22u", 3.3): (15e-6, 0.004, 1.2e-9), ("22u", 5.0): (13e-6, 0.004, 1.2e-9),
}


def cap(name, node, c, esr, esl, gnd="0"):
    return f"Lc{name} {node} c{name}_a {esl:g}\nRc{name} c{name}_a c{name}_b {esr:g}\nCc{name} c{name}_b {gnd} {c:g}\n"


def cap_kind(value):
    v = value.split()[0].lower()
    return {"100nf": "100n", "1uf": "1u", "10uf": "10u", "22uf": "22u"}.get(v)


# ------------------------------------------------------------------------------------------------ rails
# source: the pad the rail starts at and its model (all estimates, the same in both cases):
#   Pico 2's 3V3 pin: its buck-boost behind 20 mohm + 0.5 uH of loop, with 22 uF on the module and 2 nH + 10 mohm
#   of module copper to the castellation; AMS1117 and 78L05: 50 / 200 mohm behind 2 / 5 uH (slow loops; above a few
#   kHz the output capacitor holds the rail); B0505S / B0512S: unregulated, 2.8 / 11 ohm (their data sheets' load
#   regulation, 10 % / 7 % from 10 % to full load), no internal capacitance counted.
# Pins tied to a rail that are inputs, not supplies, and so carry no load here: U31.10 (CA-IS3740 ENB), U23.7 / U23.10
# (CA-IS3741 ENA / ENB) and U23.11 (its reverse channel's input, tied high). Each isolator's side current is at its VDD
# pin (U31.16, U23.16).
RAILS = {
    "+3V3": dict(v=3.3, src="A1.36", supply=["A1.36", "U10.8", "U11.5", "U12.8", "U13.5", "U23.1", "U31.1", "U32.1",
                                              "U50.5", "U51.8", "U52.8", "U53.8", "U54.5", "U55.5", "U56.5", "U57.5"], src_model=dict(r=0.02, l=0.5e-6, cmod=(22e-6, 0.005, 1e-9), lpin=2e-9, rpin=0.01),
                 gnd="GND",
                 loads={"U31.1": 5e-3, "U32.1": 2e-3, "U23.1": 3e-3, "U57.5": 11.4e-3, "U11.5": 11.4e-3,
                        "U55.5": 0.2e-3, "U51.8": 0.2e-3, "U56.5": 0.2e-3, "R51.1": 0.33e-3, "R52.1": 0.33e-3,
                        "R54.1": 0.33e-3, "U10.8": 0.05e-3, "U12.8": 0.05e-3, "U13.5": 0.05e-3, "U50.5": 0.05e-3,
                        "U52.8": 0.05e-3, "U53.8": 0.05e-3, "U54.5": 0.05e-3}),
    "+3V3_H": dict(v=3.3, src="U30.2", supply=["U30.2", "U31.16", "U32.8", "U33.8", "U34.8", "U35.8", "U36.8",
                                                "U38.8"], src_model=dict(r=0.05, l=2e-6), gnd="GND_H",
                   loads={"U33.8": 20.6e-3, "U34.8": 20.6e-3, "U35.8": 20.6e-3, "U36.8": 20.6e-3, "U38.8": 1e-3,
                          "R21.1": 2.2e-3, "U31.16": 4e-3, "U32.8": 2e-3, "R19.1": 0.5e-3}),
    "+5V_H": dict(v=5.3, src="PS1.4", supply=["PS1.4", "U30.3"], src_model=dict(r=2.8, l=0.0), gnd="GND_H",
                  loads={"U30.3": 0.110, "R18.1": 5.0e-3}),
    "+5V_L": dict(v=5.0, src="U22.1", supply=["U22.1", "U20.8", "U21.8", "U23.16", "U24.1", "U25.1"], src_model=dict(r=0.2, l=5e-6), gnd="GND_L",
                  loads={"U20.8": 9e-3, "U21.8": 9e-3, "R31.1": 5e-3, "R32.1": 5e-3, "R24.1": 0.9e-3, "U23.16": 3e-3,
                         "U24.1": 0.2e-3, "U25.1": 0.05e-3}),
    "+12V_L": dict(v=13.0, src="PS2.4", supply=["PS2.4", "U22.3", "U26.7", "U27.1"], src_model=dict(r=11.0, l=0.0), gnd="GND_L",
                   loads={"U22.3": 35e-3, "U26.7": 2.2e-3, "U27.1": 9.4e-3}),
}
# Loads (estimates from the data sheets, as sim/spice/isosupply.py): +3V3: isolator side 1 (CA-IS3740 5 mA at 2 MHz,
# CA-IS3722 2 mA, CA-IS3741 3 mA), U57 and U11 each driving a 6N137 LED through 150 ohm (10 mA) and an indicator LED
# through 1 k (1.4 mA), the permit LEDs (0.2 mA each), the IN pull-ups (0.33 mA each with the opto lit), logic
# quiescent. +3V3_H: four SP3485 drivers into 120 ohm through 2 x 20 ohm (20.6 mA each), the receiver and its
# fail-safe bias, isolator side 2. +5V_H: U30's input (its load + 5 mA quiescent) and the 1 k bleeder. +5V_L: 6N137
# output sides 9 mA each, their 1 k pull-ups 5 mA each (armed, gate on), CA-IS3741 side 2, DAC, REF, LED.
# +12V_L: 78L05 input (its load + 3 mA), OPA197 1 mA + 1.1 mA out, UCC27517 driving the gate (laser input 6 mA,
# R35, D9) 9.4 mA. Every load is a current source from its pad to ground.


def rail_text(rname, case, cu, probe_ac=None, gnd_for=None, extra_loads=True):
    """Deck lines for one rail: copper (cu: CuNet), source at its pad, every capacitor on its own pad, DC loads.
    probe_ac: a pad that gets 1 A AC (the source's V is then AC ground). gnd_for: {pad: ground node} for loads that
    have their own ground node (switching ICs)."""
    R = RAILS[rname]
    s = cu.text
    sm = R["src_model"]
    sn = cu.node(R["src"])
    t = tag_of(rname)
    if "cmod" in sm:
        s += f"Vsrc_{t} vs_{t} 0 {R['v']:g}\nRsrc_{t} vs_{t} vs1_{t} {sm['r']:g}\nLsrc_{t} vs1_{t} vm_{t} {sm['l']:g}\n"
        s += cap(f"mod_{t}", f"vm_{t}", *sm["cmod"])
        s += f"Lpin_{t} vm_{t} vp_{t} {sm['lpin']:g}\nRpin_{t} vp_{t} {sn} {sm['rpin']:g}\n"
    else:
        if sm["l"] > 0:
            s += f"Vsrc_{t} vs_{t} 0 {R['v']:g}\nRsrc_{t} vs_{t} vs1_{t} {sm['r']:g}\nLsrc_{t} vs1_{t} {sn} {sm['l']:g}\n"
        else:
            s += f"Vsrc_{t} vs_{t} 0 {R['v']:g}\nRsrc_{t} vs_{t} {sn} {sm['r']:g}\n"
    b = None
    for pad in cu.pads:
        ref, num = pad.split(".")
        if ref.startswith("C") and not ref.startswith("CH"):
            kind = cap_kind(VALUES[ref])
            vbias = 12.0 if R["v"] > 6 else (5.0 if R["v"] > 4 else 3.3)
            if kind and (kind, vbias) in CAPS:
                s += cap(f"{ref}", cu.node(pad), *CAPS[(kind, vbias)])
    if extra_loads:
        for pad, i in R["loads"].items():
            g = (gnd_for or {}).get(pad, "0")
            s += f"Iload_{pad.replace('.', '_')} {cu.node(pad)} {g} {i:g}\n"
    if probe_ac:
        s += f"Iac {0} {cu.node(probe_ac)} AC 1\n"
    return s


def _values():
    """Part values, from the board (the same parts on both boards)."""
    b = board("round2")
    return {r: p.value for r, p in b.parts.items()}


VALUES = {}


def init():
    if not VALUES:
        VALUES.update(_values())


# ------------------------------------------------------------------------------------------------ ngspice
def run(text, psa=False, timeout=1200, keep=None):
    """Run a deck in batch mode in a fresh temporary directory; return {name: value} from every `meas` line (and
    `print` lines of the form `name = value`). psa: PSpice compatibility (for TI's model). keep: path to save the
    deck to (for rerunning by hand)."""
    if keep:
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        open(keep, "w").write(text)
    with tempfile.TemporaryDirectory() as d:
        if psa:
            open(os.path.join(d, ".spiceinit"), "w").write("set ngbehavior=psa\n")
        f = os.path.join(d, "deck.cir")
        open(f, "w").write(text)
        r = subprocess.run(["ngspice", "-b", "deck.cir"], cwd=d, capture_output=True, text=True, timeout=timeout)
        files = {}
        for fn in os.listdir(d):
            if fn.endswith(".dat"):
                files[fn] = open(os.path.join(d, fn)).read()
    out = {}
    for m in re.finditer(r"^\s*([A-Za-z_][\w]*)\s*=\s*([-+0-9.eE]+)", r.stdout, re.M):
        try:
            out[m.group(1).lower()] = float(m.group(2))
        except ValueError:
            pass
    if not out and not files:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
    out["_files"] = files
    out["_log"] = r.stdout[-4000:] + r.stderr[-2000:]
    return out


def read_dat(txt):
    """wrdata text (wr_singlescale, wr_vecnames) -> dict of lists."""
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    head = lines[0].split()
    seen = {}
    for i, h in enumerate(head):                 # two pads on one node write the same name twice: keep both
        if h in seen:
            head[i] = f"{h}#{i}"
        seen[head[i]] = 1
    cols = {h: [] for h in head}
    for ln in lines[1:]:
        for h, v in zip(head, ln.split()):
            cols[h].append(float(v))
    return cols


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    json.dump(obj, open(p, "w"), indent=1, default=float)
    return p


def eng(x, unit=""):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    a = abs(x)
    for f, p in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "u"), (1e-9, "n"), (1e-12, "p")):
        if a >= f:
            return f"{x / f:.3g} {p}{unit}"
    return f"{x:.3g} {unit}"
