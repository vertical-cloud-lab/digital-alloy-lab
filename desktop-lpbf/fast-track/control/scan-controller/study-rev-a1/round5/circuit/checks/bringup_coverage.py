"""Item 7: which protective functions does a bench step prove before a laser is connected?

A mechanical second look at my own reading of the three bench lists. For each protective function it searches

  - bring-up/CHECKLIST.md                      (the inspection and bench list)
  - study-rev-a1/ROUNDS.md                     ("Before a laser is connected" and the bench paragraph after it)
  - study-rev-a1/review/installed/BENCH.md     (the installed review's eighteen measurements)

for the test points, nets and words a step for that function would have to name, and prints every line that matches.
A function with no matching line has no step. A match is only a candidate: whether the line really proves the
function is judged by hand in the README's table (this script cannot tell a mention from a test).

Run: python bringup_coverage.py     (writes out/bringup_coverage.json and out/bringup_coverage.md)
"""
from __future__ import annotations

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
DOCS = {
    "CHECKLIST": os.path.join(SC, "bring-up", "CHECKLIST.md"),
    "ROUNDS": os.path.join(SC, "study-rev-a1", "ROUNDS.md"),
    "BENCH": os.path.join(SC, "study-rev-a1", "review", "installed", "BENCH.md"),
}


def lines_of(name):
    text = open(DOCS[name], encoding="utf-8").read().splitlines()
    if name == "ROUNDS":                       # only the bench parts of ROUNDS.md
        # the bench gate itself, and the bench list that closes "Still open after round 4". The bullets between
        # the two are open findings and other reviews' summaries (one of them quotes this review), not bench steps.
        a = next(i for i, l in enumerate(text) if l.startswith("### Before a laser is connected"))
        a2 = next(i for i, l in enumerate(text) if i > a and l.startswith("### "))
        c = next(i for i, l in enumerate(text) if i > a2 and l.startswith("On the bench, on the first round 4 board"))
        b = next(i for i, l in enumerate(text) if l.startswith("## Open findings"))
        return [(i + 1, l) for i, l in enumerate(text) if a <= i < a2 or c <= i < b]
    return [(i + 1, l) for i, l in enumerate(text)]


FUNCTIONS = [
    ("Gate stays off with no request", r"GATE_REQ low|no request"),
    ("Frames stop: gate off (frame watchdog, U10)", r"stop the frames|frames stopped|SYNC_OK"),
    ("Firmware heartbeat stops: gate off (U12)", r"WD_HB"),
    ("O2 or valve permit drops: gate off, latched (P1)", r"FIN1|FIN2|D60"),
    ("Host beat stops: gate off, latched (P2)", r"host beat|D61"),
    ("Latch needs RESET to come back", r"until RESET|press RESET"),
    ("Maximum gate time (T_max, U52)", r"T_max|75-134|JP2"),
    ("T_max under a train of gate pulses", r"train of gates|dwell timer under"),
    ("Pico in reset or BOOTSEL: gate off", r"in reset|BOOTSEL"),
    ("Gate off while the laser side powers up or loses +5V_L", r"\+5V_L lost|ramped slowly|power cycles|NGATE"),
    ("PERMIT stays clear through power-up with the permits already true", r"D62.{0,60}(power|cycle)|(power|cycle).{0,80}D62|permits? (true|closed).{0,60}(power|cycle)"),
    ("The arm path into U27's IN+ alone (Q2, U21, R33)", r"IN\+|ARM_L|Q2"),
    ("0-10 V output: zero and clamped when disarmed (Q1)", r"TP43|AOUT|TP42|DAC"),
    ("0-10 V output: full scale and gain", r"TP43|AOUT|10\.0[0-9]? V|full scale"),
    ("LASER_PG: the firmware knows the laser side is unpowered", r"LASER_PG|GP12"),
    ("Head link: drivers at J2, STATUS back, fail-safe when unplugged", r"J2|STATUS|DB-25|XY2"),
    ("24 V entry: reverse polarity (D1)", r"revers|polarity|D1\b"),
    ("24 V entry: fuse F1 and surge diode D2", r"\bF1\b|\bD2\b|fuse|TVS|surge"),
    ("24 V entry: buck turn-on and turn-off thresholds", r"12\.4|11\.6|UVLO|buck's start"),
    ("Rail voltages (+5V, +3V3, +3V3_H, +12V_L, +5V_L)", r"TP2\b|TP18|TP30|TP40|TP41|rail voltage"),
    ("Isolation between the four grounds", r"GND_L.{0,40}(MH|GND)|GND_H|0V_F|TP31|TP45.{0,30}MH|isolation"),
    ("Status inputs: threshold and off-state", r"threshold|leak|IN3|FIN3"),
    ("IN4 limited to 5 V", r"5 V max|IN4|J4-4"),
    ("Temperatures in the closed box (PS2, U22, U20)", r"[Tt]emperature|thermocouple"),
]

out, md = [], ["| Function | Lines that name it (candidates) |", "|---|---|"]
for name, pat in FUNCTIONS:
    rx = re.compile(pat)
    hits = []
    for doc in DOCS:
        for n, l in lines_of(doc):
            if rx.search(l):
                hits.append(dict(doc=doc, line=n, text=l.strip()[:150]))
    out.append(dict(function=name, pattern=pat, hits=hits))
    where = "; ".join(f"{d} {','.join(str(h['line']) for h in hits if h['doc'] == d)}" for d in DOCS if any(h["doc"] == d for h in hits))
    md.append(f"| {name} | {where or '**none**'} |")
    print(f"{name:66s} {where or 'NONE'}")
json.dump(out, open(os.path.join(HERE, "out", "bringup_coverage.json"), "w"), indent=1)
open(os.path.join(HERE, "out", "bringup_coverage.md"), "w").write("\n".join(md) + "\n")
