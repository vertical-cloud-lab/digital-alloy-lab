#!/usr/bin/env python3
"""Rotation and pin 1 of placement rows against JLCPCB's own library footprints, for the part numbers whose
EasyEDA record could be downloaded (fetch_easyeda.py; public endpoint
https://easyeda.com/api/products/<LCSC>/components).

    python3 easyeda_check.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv --lib ... \
        [--board-file X.kicad_pcb] --easyeda DIR_WITH_<LCSC>.json --out easyeda.json

JLCPCB places a part as its library footprint is drawn, turned counterclockwise (seen from the top) by the row's
rotation, with the footprint's origin on the row's point. So the library footprint is put at the row's point with
the row's rotation (drawing origin, and center of pads as a second convention), and each of its pads must then lie
on the copper pad that carries the same pin number (the copper pad's number comes from netlist_check.py: KiCad
footprint fitted on the Gerber copper, symmetric fits settled by the schematic). The same test is repeated with the
row turned by 90, 180 and 270 degrees: for a part whose orientation matters only the ordered rotation may pass,
which is the proof that the test can fail. The symbol's pin names are listed next to the schematic's pin functions,
because "pad 1" only means the same terminal in both libraries if the names agree (diodes, LEDs, polarized
capacitors). Where the library numbers a two-pin diode the other way round (1 = A, 2 = K) the pads are compared by
pin name; a library pad whose number the KiCad footprint does not use (a tab, a shell) is matched by position and
listed. The "+" sign drawn in a two-pad library footprint is located as well, and the pin it stands next to is
reported with the net on the copper pad under it. Records are data only: nothing in them is executed.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import json
import math
import re
from collections import defaultdict

import netlist_check as N
import orderlib as O

MIL10 = 0.254        # EasyEDA units (10 mil) to mm


def load_record(path):
    d = json.load(open(path, encoding="utf-8"))
    r = d["result"]
    pds = r["packageDetail"]["dataStr"]
    ox, oy = float(pds["head"]["x"]), float(pds["head"]["y"])
    pads = []
    for s in pds["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            pads.append(dict(num=f[8], x=(float(f[2]) - ox) * MIL10, y=-(float(f[3]) - oy) * MIL10,
                             w=float(f[4]) * MIL10, h=float(f[5]) * MIL10, shape=f[1],
                             hole=float(f[9] or 0) * 2 * MIL10 if len(f) > 9 else 0.0))
    bars = []
    for s in pds["shape"]:
        f = s.split("~")
        if f[0] == "SOLIDREGION" and f[1] in ("3", "12"):
            v = [float(t) for t in re.findall(r"-?\d+\.?\d*", f[3])]
            bx = [(t - ox) * MIL10 for t in v[0::2]]
            by = [-(t - oy) * MIL10 for t in v[1::2]]
            if bx and by:
                bars.append((f[1], min(bx), min(by), max(bx), max(by)))
    plus = []
    for la, ax0, ay0, ax1, ay1 in bars:            # a "+" is a flat bar crossed by an upright bar of the same layer
        if not (ax1 - ax0) > 2.5 * (ay1 - ay0):
            continue
        for lb, bx0, by0, bx1, by1 in bars:
            if lb == la and (by1 - by0) > 2.5 * (bx1 - bx0) and ax0 < bx0 and bx1 < ax1 and by0 < ay0 and ay1 < by1:
                plus.append(((bx0 + bx1) / 2, (ay0 + ay1) / 2))
    plus_pad = None
    if plus and len(pads) == 2:
        near = {min(pads, key=lambda p: math.hypot(p["x"] - x, p["y"] - y))["num"] for x, y in plus}
        plus_pad = near.pop() if len(near) == 1 else "ambiguous"
    pins = {}
    for s in r.get("dataStr", {}).get("shape", []):
        if not s.startswith("P~"):
            continue
        seg = s.split("^^")
        head = seg[0].split("~")
        try:
            name = seg[3].split("~")[4]
            num = seg[4].split("~")[4]
        except IndexError:
            continue
        pins[num or head[3]] = name
    return dict(title=r.get("title"), package=r["packageDetail"].get("title"), pads=pads, pins=pins, plus_pad=plus_pad)


ALIASES = {"+": "A", "-": "K", "C": "K", "ANODE": "A", "CATHODE": "K"}


def number_map(rec, sch_func, mine):
    """Library pad number -> copper pad number (None: to be matched by position), and notes on what was mapped."""
    lib = rec["pins"]
    sn = {n: norm(v) for n, v in sch_func.items()}
    ln = {n: norm(v) for n, v in lib.items()}
    mp, notes = {}, []
    if len(sn) == 2 and set(sn.values()) == {"A", "K"}:
        ln2 = {n: ALIASES.get(v, v) for n, v in ln.items()}
        if len(ln2) == 2 and set(ln2.values()) == {"A", "K"}:
            byname = {v: n for n, v in sn.items()}
            mp = {n: byname[v] for n, v in ln2.items()}
            pairs = ", ".join(f"{n} = {lib[n]}" for n in sorted(lib))
            if any(n != m for n, m in mp.items()):
                notes.append(f"library numbers the pads the other way round ({pairs}); compared by pin name")
            elif ln2 != ln:
                notes.append(f"library names the pins {pairs}; taken as cathode (-) and anode (+)")
    for p in rec["pads"]:
        n = p["num"]
        if n in mp:
            continue
        if n in mine:
            mp[n] = n
            continue
        twins = [m for m, v in ln.items() if m != n and v and v == ln.get(n) and m in mine]
        if len(twins) == 1:
            mp[n] = twins[0]
            note = f"library pad {n} ({lib.get(n)}) is the same pin as pad {twins[0]}"
        else:
            mp[n] = None
            note = f"library pad {n} has no copper pad of that number; matched by position"
        if note not in notes:
            notes.append(note)
    return mp, notes


def norm(s):
    return re.sub(r"[^A-Z0-9+\-]", "", (s or "").upper())


def place(rec, row, rot, center):
    a = math.radians(rot)
    out = []
    for p in rec["pads"]:
        x, y = p["x"] - center[0], p["y"] - center[1]
        out.append((p["num"], row["x"] + x * math.cos(a) - y * math.sin(a), row["y"] + x * math.sin(a) + y * math.cos(a)))
    return out


def judge(placed, mine, boxes, mp, lib_nums):
    """placed: [(num, X, Y)] library pads on the board, mine: number -> [(x, y)], boxes: number -> boxes of the
    copper pads, mp: library number -> copper number (None = by position, onto a number the library does not use)."""
    wrong, off, worst = [], [], 0.0
    for lnum, X, Y in placed:
        d, near = min((math.hypot(X - px, Y - py), n) for n, pts in mine.items() for px, py in pts)
        num = mp.get(lnum)
        if num is None:
            hit = [n for n, bs in boxes.items() if n not in lib_nums
                   and any(x0 - 0.05 <= X <= x1 + 0.05 and y0 - 0.05 <= Y <= y1 + 0.05 for x0, y0, x1, y1 in bs)]
            if not hit:
                wrong.append(f"library pad {lnum}: no copper pad with that number (nearest is {near}, {d:.2f} mm away)")
            continue
        same = [math.hypot(X - px, Y - py) for px, py in mine.get(num, [])]
        if not same:
            wrong.append(f"library pad {lnum}: no copper pad {num} (nearest is {near}, {d:.2f} mm away)")
            continue
        worst = max(worst, min(same))
        inside = any(x0 - 0.05 <= X <= x1 + 0.05 and y0 - 0.05 <= Y <= y1 + 0.05 for x0, y0, x1, y1 in boxes[num])
        if near != num and not inside:
            wrong.append(f"library pad {lnum} (copper pad {num}) lands on copper pad {near}")
        elif not inside:
            off.append(f"library pad {lnum} center is {min(same):.2f} mm from copper pad {num}, outside it")
    return wrong, off, worst


def main():
    ap = N.parser()
    ap.add_argument("--easyeda", required=True)
    args = ap.parse_args()
    out, ctx = N.run(args)
    fl = ctx["fl"]
    bom = O.load_bom(args.bom)
    lcsc = {r: row["lcsc"] for row in bom for r in row["refs"]}
    fpname = {r: row["footprint"] for row in bom for r in row["refs"]}
    have = {f[:-5] for f in os.listdir(args.easyeda) if f.endswith(".json")}
    wanted = sorted({row["lcsc"] for row in bom})
    func = defaultdict(dict)
    for m in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "([^"]*)"\))?', open(args.netlist, encoding="utf-8").read()):
        func[m.group(1)][m.group(2)] = m.group(3) or ""
    res = dict(part_numbers_in_bom=len(wanted), records_available=sorted(have & set(wanted)),
               part_numbers_without_record=sorted(set(wanted) - have), rows=[], pin_names={})
    recs = {}
    for row in ctx["cpl"]:
        ref = row["ref"]
        pn = lcsc.get(ref)
        if pn not in have or ref not in ctx["chosen"]:
            continue
        if pn not in recs:
            try:
                recs[pn] = load_record(os.path.join(args.easyeda, pn + ".json"))
            except Exception as e:
                recs[pn] = None
                res.setdefault("unreadable_records", []).append(f"{pn}: {type(e).__name__}")
        rec = recs[pn]
        if not rec or not rec["pads"]:
            continue
        pose, m = ctx["chosen"][ref]
        mine = {pin: [(fl[fi]["cx"], fl[fi]["cy"]) for fi in fis] for pin, fis in m.items() if pin}
        boxes = {pin: [(fl[fi]["cx"] - fl[fi]["w"] / 2, fl[fi]["cy"] - fl[fi]["h"] / 2, fl[fi]["cx"] + fl[fi]["w"] / 2,
                        fl[fi]["cy"] + fl[fi]["h"] / 2) for fi in fis] for pin, fis in m.items() if pin}
        xs = [p["x"] for p in rec["pads"]]
        ys = [p["y"] for p in rec["pads"]]
        convs = (("drawing origin", (0.0, 0.0)), ("center of pads", ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)))
        lib_nums = sorted({p["num"] for p in rec["pads"]})
        mp, notes = number_map(rec, func[ref], mine)
        best = None
        for conv, c in convs:
            wrong, off, worst = judge(place(rec, row, row["rot"], c), mine, boxes, mp, lib_nums)
            cand = dict(convention=conv, worst_pad_center_offset=round(worst, 4), wrong=wrong, off_pad=off)
            if best is None or (len(wrong), len(off), worst) < (len(best["wrong"]), len(best["off_pad"]), best["worst_pad_center_offset"]):
                best = cand
        c = dict(convs)[best["convention"]]
        passing = []
        for turn in (0, 90, 180, 270):
            w, o, _ = judge(place(rec, row, row["rot"] + turn, c), mine, boxes, mp, lib_nums)
            if not w and not o:
                passing.append(turn)
        plus = None
        if rec["plus_pad"] in mp and mp[rec["plus_pad"]]:
            cu = mp[rec["plus_pad"]]
            plus = dict(library_pad=rec["plus_pad"], copper_pad=cu, schematic_pin_function=func[ref].get(cu, ""),
                        net=ctx["comps"][ref]["pins"].get(cu, ""),
                        copper_pad_at=[round(v, 3) for v in mine[cu][0]])
        res["rows"].append(dict(ref=ref, lcsc=pn, footprint=fpname.get(ref), library_title=rec["title"],
                                library_package=rec["package"], row=[row["x"], row["y"], row["rot"]],
                                library_pads=len(rec["pads"]), copper_pads=sum(len(v) for v in mine.values()),
                                copper_numbers_not_in_library=sorted(set(mine) - set(lib_nums)),
                                extra_turns_that_also_pass=[t for t in passing if t], passes_as_ordered=0 in passing,
                                notes=notes, plus_sign_in_library_footprint=plus, **best))
        if pn not in res["pin_names"]:
            names = {n: dict(schematic=func[ref].get(n, ""), library=rec["pins"].get(n, "")) for n in sorted(set(func[ref]) | set(rec["pins"]))}
            differ = [n for n, v in names.items() if norm(v["schematic"]) != norm(v["library"])]
            res["pin_names"][pn] = dict(ref=ref, library_title=rec["title"], names=names, numbers_where_names_differ=differ)
    res["rows_checked"] = len(res["rows"])
    res["rows_that_pass_as_ordered"] = sum(1 for r in res["rows"] if r["passes_as_ordered"])
    res["rows_that_do_not_pass"] = [r["ref"] for r in res["rows"] if not r["passes_as_ordered"]]
    res["turned_variants_tried"] = 3 * len(res["rows"])
    res["turned_variants_that_pass"] = sum(len(r["extra_turns_that_also_pass"]) for r in res["rows"])
    res["rows_compared_with_a_note"] = {r["ref"]: r["notes"] for r in res["rows"] if r["notes"]}
    res["plus_signs"] = {r["ref"]: r["plus_sign_in_library_footprint"] for r in res["rows"] if r["plus_sign_in_library_footprint"]}
    res["rows_with_a_pad_on_the_wrong_number"] = [r["ref"] for r in res["rows"] if r["wrong"]]
    res["rows_where_another_turn_also_passes"] = {r["ref"]: r["extra_turns_that_also_pass"] for r in res["rows"] if r["extra_turns_that_also_pass"]}
    rows_in_cpl = {r["ref"] for r in ctx["cpl"]}
    res["rows_without_record"] = sorted(r for r in rows_in_cpl if lcsc.get(r) not in have)
    summary = {k: v for k, v in res.items() if k not in ("rows", "pin_names")}
    print(json.dumps(summary, indent=1)[:6000])
    if args.out:
        json.dump(res, open(args.out, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
