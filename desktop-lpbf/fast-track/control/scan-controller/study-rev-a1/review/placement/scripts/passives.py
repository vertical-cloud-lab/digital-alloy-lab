#!/usr/bin/env python3
"""Every resistor, capacitor, diode, inductor and fuse: the pin or loop it serves, and whether it is physically there.

    python3 passives.py BOARD.kicad_pcb [--md ../PASSIVES.md] [--json ../out/passives_round2.json]

One line per fitted part, from this board's rules file (../rules/scan-controller.json, written by scan_rules.py,
where every such part is named by at least one rule that says what it is for). For each part the line gives its
rules' worst result: the copper path to the pin it serves against the limit, as "x limit" (measured / limit, so 1.0
is at the limit and 27 is 27 times over). Parts whose position does not matter (pull-ups, LED resistors, bias
resistors) have rules at level "info": measured and listed, never judged. The line also gives the anchor that
gen_pcb.py's placer chose for the part (out/placer_trace.json), which is how each misplaced part got where it is.

Ratings follow ROUNDS.md (must: the board could fail; should: a day or more on the bench or a respin; later: the
rest). They are assigned here, by part, in RATING; a part not named is "later" when it misses and "-" when it passes.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kicad_board import Board  # noqa: E402
from placement_check import Checker, _natural  # noqa: E402

ROOT = os.path.dirname(HERE)
RULES = os.path.join(ROOT, "rules", "scan-controller.json")
TRACE = os.path.join(ROOT, "out", "placer_trace.json")

RATING = {
    "C4": ("should", "finding No. 1"),
    "C5": ("should", "finding No. 1"),
    "C33": ("-", "the first capacitor on +5V after L1: it is where it belongs (PS2's input), it only shows how far the output loop reaches"),
    "L1": ("should", "the other end of finding No. 1: L1 is at U1, where it belongs; its output pad has no capacitor"),
    "C7": ("-", "goes with finding No. 1: C7 taps +5V near L1, which is right once C4 and C5 move there"),
    "R1": ("-", "goes with finding No. 1: R1 taps +5V near L1, which is right once C4 and C5 move there"),
}
AUTO_WHY = {"inductor_has_capacitor": "a converter's output capacitor at the inductor's output pad (generic rule)",
            "capacitor_serves_something": "a supply capacitor within reach of a fitted part on its rail (generic rule)",
            "supply_pin_decoupling": "a capacitor at each IC supply pin (generic rule)",
            "protection_at_connector": "a TVS between its connector and the ICs (generic rule)"}


def run(board_path):
    rules = json.load(open(RULES))
    b = Board.load(board_path, planes=rules.get("planes"))
    res = Checker(b, rules).run()
    trace = {r["ref"]: r for r in json.load(open(TRACE))} if os.path.exists(TRACE) else {}
    rows = []
    for part in sorted(b.parts.values(), key=lambda p: _natural(p.ref)):
        if part.dnp or part.prefix not in ("R", "C", "D", "L", "F"):
            continue
        mine = [r for r in res if part.ref in r["parts"] or r["id"].startswith(f"auto:serves:{part.ref}")
                or r["id"].startswith(f"auto:inductor:{part.ref}:")]
        judged = [r for r in mine if r["status"] in ("PASS", "FAIL")]
        worst = max(judged, key=lambda r: r["ratio"]) if judged else (mine[0] if mine else None)
        status = "FAIL" if any(r["status"] == "FAIL" for r in judged) else ("PASS" if judged else "INFO")
        t = trace.get(part.ref, {})
        anchor = ""
        if t.get("anchor"):
            anchor = f"{t['anchor']}{' (not fitted)' if t.get('anchor_dnp') else ''}, step {t['step'].split()[0]}"
        elif t:
            anchor = f"block region, step {t['step'].split()[0]}"
        else:
            anchor = "placed by hand in design.py"
        rating, why = RATING.get(part.ref, ("later" if status == "FAIL" else "-", ""))
        rows.append(dict(ref=part.ref, value=part.value, status=status, ratio=worst["ratio"] if worst else 0.0,
                         serves=((worst["why"] or AUTO_WHY.get(worst["type"], worst["type"])) if worst else "no rule"), measured=(worst["text"] if worst else ""),
                         level=worst["level"] if worst else "", rule=worst["id"] if worst else "", anchor=anchor,
                         rating=rating, rating_why=why, n_rules=len(mine), xy=[round(part.x, 2), round(part.y, 2)]))
    return rows


def to_md(rows, board):
    order = {"FAIL": 0, "PASS": 1, "INFO": 2}
    rows = sorted(rows, key=lambda r: (order[r["status"]], -r["ratio"], _natural(r["ref"])))
    n = {s: sum(1 for r in rows if r["status"] == s) for s in order}
    out = [f"# Every passive: what it serves, and whether it is there ({board})", "",
           "Written by `scripts/passives.py` from this board's rules file; edit `scan_rules.py`, not this.", "",
           f"{len(rows)} fitted resistors, capacitors, diodes, inductors and fuses. {n['FAIL']} sit farther from what they "
           f"serve than their limit, {n['PASS']} are within it, and for {n['INFO']} the position doesn't matter (pull-ups, LED "
           "and bias resistors, indicator LEDs): those are measured and listed, not judged.", "",
           "Sorted by how far each is off: \"x limit\" is the measured copper path (or gap) over its limit. The limits are the "
           "makers' where they give a number, otherwise working numbers (see `scan_rules.py`, LIMITS).", "",
           "| Part | Value | Serves (pin or loop) | Measured | x limit | Rating | Placed beside (gen_pcb.py) |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        x = f"{r['ratio']:.1f}" if r["status"] != "INFO" else "-"
        rating = r["rating"] + (f": {r['rating_why']}" if r["rating_why"] else "")
        out.append(f"| {r['ref']} | {r['value']} | {r['serves']} | {r['measured']} | {x} | {rating} | {r['anchor']} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    rows = run(a.board)
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(to_md(rows, os.path.basename(a.board)))
    bad = sorted([r for r in rows if r["status"] == "FAIL"], key=lambda r: -r["ratio"])
    print(f"{len(rows)} passives: {len(bad)} off, " + ", ".join(f"{r['ref']} {r['ratio']:.1f}" for r in bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
