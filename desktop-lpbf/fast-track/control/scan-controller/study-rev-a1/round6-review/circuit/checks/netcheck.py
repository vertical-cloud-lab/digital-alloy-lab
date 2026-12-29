"""Three readings of round 6's circuit, compared pin by pin:
  (1) round6/design.py                      the source (the part list this review reads)
  (2) round6/out/scan-controller.net        KiCad's netlist export from the schematic sheets
  (3) round6/scan-controller.kicad_pcb      the net on every pad of the board that would be ordered
and round 4's design.py against round 6's (what changed in the circuit).

Run from anywhere:  python3 netcheck.py [--json out.json]
Exit status 1 if any pin differs between the three readings.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

from sexp import find, first, parse

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parents[2]          # study-rev-a1/
R6, R4 = STUDY / "round6", STUDY / "round4"


def load_design(path):
    spec = importlib.util.spec_from_file_location("design_" + path.parent.name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def design_pins(mod):
    pins = {}
    for p in mod.PARTS:
        for pin, net in p.pins.items():
            pins[(p.ref, pin)] = net
    return pins


def netlist_pins(path):
    root = parse(path.read_text())
    pins = {}
    for net in find(first(root, "nets"), "net"):
        name = first(net, "name")[1]
        for node in find(net, "node"):
            ref, pin = first(node, "ref")[1], first(node, "pin")[1]
            pins[(ref, pin)] = name.lstrip("/")
    comps = {}
    for c in find(first(root, "components"), "comp"):
        ref = first(c, "ref")[1]
        comps[ref] = dict(value=first(c, "value")[1], footprint=(first(c, "footprint") or ["", ""])[1])
    return pins, comps


def board_pins(path):
    root = parse(path.read_text())
    pins, comps = {}, {}
    for fp in find(root, "footprint"):
        props = {p[1]: p[2] for p in find(fp, "property")}
        ref = props.get("Reference", "?")
        attrs = [a for at in find(fp, "attr") for a in at[1:]]
        comps[ref] = dict(value=props.get("Value", ""), footprint=fp[1], dnp="dnp" in attrs,
                          lcsc=props.get("LCSC", props.get("LCSC Part #", "")))
        for pad in find(fp, "pad"):
            num = pad[1]
            net = first(pad, "net")
            name = net[2] if net else ""
            key = (ref, num)
            # a footprint can have several pads with one number (thermal pad pieces, shell pins): keep all
            pins.setdefault(key, set()).add(name.lstrip("/"))
    return pins, comps


def norm(net):
    """KiCad names an unconnected pin's net 'unconnected-(REF-name-PadN)' or leaves it empty"""
    return "" if (not net or net.startswith("unconnected-")) else net


def main():
    d6, d4 = load_design(R6 / "design.py"), load_design(R4 / "design.py")
    src = design_pins(d6)
    net, net_comps = netlist_pins(R6 / "out" / "scan-controller.net")
    brd, brd_comps = board_pins(R6 / "scan-controller.kicad_pcb")
    res = dict(parts=len(d6.PARTS), pins_in_source=len(src), diffs_source_vs_netlist=[], diffs_source_vs_board=[],
               only_in_source=[], only_on_board=[])

    for key, want in sorted(src.items()):
        got = net.get(key)
        if got is None:
            if want:
                res["diffs_source_vs_netlist"].append([key[0], key[1], want, "(pin not in netlist)"])
        elif norm(got) != want:
            res["diffs_source_vs_netlist"].append([key[0], key[1], want, got])
        b = brd.get(key)
        if b is None:
            # mounting-hole and test-point pads and the DB-25 shell ("0") are numbered differently on the board
            res["only_in_source"].append([key[0], key[1], want])
        else:
            b = {norm(x) for x in b}
            if b != {want}:
                res["diffs_source_vs_board"].append([key[0], key[1], want, sorted(b)])
    for key, names in sorted(brd.items()):
        if key not in src and any(norm(x) for x in names) and key[1] != "":
            res["only_on_board"].append([key[0], key[1], sorted(names)])

    refs_src = {p.ref for p in d6.PARTS}
    res["refs_only_in_source"] = sorted(refs_src - set(brd_comps))
    res["refs_only_on_board"] = sorted(set(brd_comps) - refs_src)
    res["dnp_mismatch"] = sorted(p.ref for p in d6.PARTS
                                 if p.ref in brd_comps and bool(p.dnp) != bool(brd_comps[p.ref]["dnp"])
                                 and not p.ref.startswith(("TP", "MH")))
    res["value_mismatch"] = sorted([p.ref, p.value, brd_comps[p.ref]["value"]] for p in d6.PARTS
                                   if p.ref in brd_comps and brd_comps[p.ref]["value"] != p.value)

    # round 4 -> round 6, from the two sources
    p4 = {p.ref: p for p in d4.PARTS}
    p6 = {p.ref: p for p in d6.PARTS}
    chg = []
    for ref in sorted(set(p4) | set(p6)):
        a, b = p4.get(ref), p6.get(ref)
        if a is None:
            chg.append([ref, "new", f"{b.value} {b.pins}"])
        elif b is None:
            chg.append([ref, "removed", f"{a.value} {a.pins}"])
        else:
            what = []
            if a.value != b.value:
                what.append(f"value {a.value} -> {b.value}")
            if a.pins != b.pins:
                what.append("pins " + ", ".join(f"{k}: {a.pins.get(k)} -> {b.pins.get(k)}" for k in
                                                sorted(set(a.pins) | set(b.pins)) if a.pins.get(k) != b.pins.get(k)))
            if a.lcsc != b.lcsc:
                what.append(f"lcsc {a.lcsc} -> {b.lcsc}")
            if a.footprint != b.footprint:
                what.append(f"footprint {a.footprint} -> {b.footprint}")
            if a.dnp != b.dnp:
                what.append(f"dnp {a.dnp} -> {b.dnp}")
            if what:
                chg.append([ref, "changed", "; ".join(what)])
    res["round4_to_round6"] = chg
    listed = set(d6.ROUND6_CHANGES)
    res["changed_but_not_in_ROUND6_CHANGES"] = sorted({c[0] for c in chg} - listed)
    res["in_ROUND6_CHANGES_but_unchanged"] = sorted(listed - {c[0] for c in chg})

    # nets with one pin (floating stubs) and pins with no net, from the source
    nets = {}
    for (ref, pin), n in src.items():
        if n:
            nets.setdefault(n, []).append(f"{ref}.{pin}")
    res["single_pin_nets"] = {n: v for n, v in sorted(nets.items()) if len(v) == 1}
    res["unconnected_pins"] = sorted(f"{r}.{p}" for (r, p), n in src.items() if not n)
    res["net_count"] = len(nets)

    if "--json" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        if isinstance(v, (int, str)):
            print(f"{k}: {v}")
        else:
            print(f"{k}: {len(v)}")
            for row in (v.items() if isinstance(v, dict) else v):
                print("   ", row)
    bad = res["diffs_source_vs_netlist"] or res["diffs_source_vs_board"] or res["only_on_board"]
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
