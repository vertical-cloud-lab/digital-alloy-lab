#!/usr/bin/env python3
"""A round 3 board against the reference part list, part by part and pad by pad.

    python3 round3_pad_nets.py <board dump json> <round3_parts.json from round3_netlist.py> <out json>

For every part in the reference: is it on the board, with that footprint, that value and the same fitted or
not-fitted mark, and does every pad carry the net the reference gives its pin? Then the other way: parts on the board
that the reference does not have, and numbered pads the reference has no pin for.
"""
import json
import sys

board = json.load(open(sys.argv[1]))
ref = json.load(open(sys.argv[2]))
fps = {f["ref"]: f for f in board["footprints"]}
out = dict(parts_in_reference=len(ref), parts_on_board=len(fps), missing_on_board=[], extra_on_board=[],
           footprint_differs=[], value_differs=[], fitted_mark_differs=[], pad_net_differs=[], pin_without_pad=[],
           pads_without_pin=[], pins_checked=0)
for r, p in sorted(ref.items()):
    f = fps.get(r)
    if f is None:
        out["missing_on_board"].append(r)
        continue
    if f["fpid"].split(":")[-1] != p["footprint"].split(":")[-1]:
        out["footprint_differs"].append([r, p["footprint"], f["fpid"]])
    if f["value"] != p["value"]:
        out["value_differs"].append([r, p["value"], f["value"]])
    if bool(f["dnp"]) != bool(p["dnp"]):
        out["fitted_mark_differs"].append([r, "not fitted" if p["dnp"] else "fitted", "not fitted" if f["dnp"] else "fitted"])
    pads = {}
    for pad in f["pads"]:
        if pad["num"]:
            pads.setdefault(pad["num"], []).append(pad)
    for pin, net in p["pins"].items():
        if pin not in pads:
            if net:
                out["pin_without_pad"].append([r, pin, net])
            continue
        for pad in pads[pin]:
            got = "" if pad["net"].startswith("unconnected-") else pad["net"]
            out["pins_checked"] += 1
            if got != (net or ""):
                out["pad_net_differs"].append([r, pin, net, pad["net"]])
    for num, lst in pads.items():
        if num not in p["pins"]:
            nets = sorted({q["net"] for q in lst})
            if any(n and not n.startswith("unconnected-") for n in nets):
                out["pads_without_pin"].append([r, num, nets])
out["extra_on_board"] = sorted(set(fps) - set(ref))
json.dump(out, open(sys.argv[3], "w"), indent=1)
print({k: (v if isinstance(v, int) else len(v)) for k, v in out.items()})
for k in ("missing_on_board", "extra_on_board", "footprint_differs", "value_differs", "fitted_mark_differs",
          "pad_net_differs", "pin_without_pad", "pads_without_pin"):
    if out[k]:
        print(" ", k, out[k][:12])
