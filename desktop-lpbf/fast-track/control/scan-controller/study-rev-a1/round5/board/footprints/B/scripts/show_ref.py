#!/usr/bin/env python3
"""Print the board's pads, pin names and nets for given designators, from the extracted board.json.

Usage: python3 show_ref.py <board.json> D1 D2 ... [--short]
"""
import json
import sys


def main():
    b = json.load(open(sys.argv[1]))
    short = "--short" in sys.argv
    for ref in [a for a in sys.argv[2:] if not a.startswith("--")]:
        p = b["parts"].get(ref)
        if not p:
            print("== %s: not on the board" % ref)
            continue
        f = p["fields"]
        print("== %s  value=%r LCSC=%s MPN=%r fp=%s layer=%s courtyard=%s" % (
            ref, f.get("Value"), f.get("LCSC"), f.get("MPN"), p["fpid"], p["layer"], p.get("courtyard")))
        if not short:
            print("   position/rotation keys:", {k: p[k] for k in p if k in ("x", "y", "rot", "pos", "at", "rotation")})
        names = {n: nm for n, nm, _t in p.get("libpins", [])}
        for pad in p["pads"]:
            if not pad["num"]:
                continue
            print("   pad %-3s l=(%+.3f,%+.3f) size=%.3fx%.3f %s rot=%s  pin=%-10s net=%s%s" % (
                pad["num"], pad["lx"], pad["ly"], pad["sx"], pad["sy"], pad["shape"], pad.get("pad_rot"),
                names.get(pad["num"], pad.get("function", "")), pad["net"],
                "" if pad.get("sch_net") in (None, pad["net"]) else "  (SCH NET %s)" % pad.get("sch_net")))


if __name__ == "__main__":
    main()
