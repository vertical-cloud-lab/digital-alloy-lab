#!/usr/bin/env python3
"""Parts list and placement from the BOM and placement file alone (round 6 order-file review, task 4), plus the
schematic netlist against design.py.

    python3 bom_cpl_check.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv --lib ... --lib ... \
        [--board-file X.kicad_pcb] [--design design.py] --out bom_cpl.json
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import importlib.util
import json
import math
from collections import Counter, defaultdict

import numpy as np
from shapely.ops import unary_union
from shapely.strtree import STRtree

import netlist_check as N
import orderlib as O


def design_vs_schematic(path, comps, nets):
    spec = importlib.util.spec_from_file_location("r6_design", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r6_design"] = mod            # dataclasses looks the module up while the class is being built
    spec.loader.exec_module(mod)
    parts = {p.ref: p for p in mod.PARTS}
    out = dict(parts_design=len(parts), parts_schematic=len(comps), only_in_design=sorted(set(parts) - set(comps)),
               only_in_schematic=sorted(set(comps) - set(parts)), differences=[])
    dn = defaultdict(set)
    for ref, p in parts.items():
        c = comps.get(ref)
        if not c:
            continue
        if p.value != c["value"]:
            out["differences"].append(dict(ref=ref, what="value", design=p.value, schematic=c["value"]))
        if p.footprint != c["footprint"]:
            out["differences"].append(dict(ref=ref, what="footprint", design=p.footprint, schematic=c["footprint"]))
        if bool(p.dnp) != bool(c["dnp"]):
            out["differences"].append(dict(ref=ref, what="dnp", design=p.dnp, schematic=c["dnp"]))
        if (p.lcsc or "") != (c["lcsc"] or ""):
            out["differences"].append(dict(ref=ref, what="lcsc", design=p.lcsc, schematic=c["lcsc"]))
        for pin, net in p.pins.items():
            if net:
                dn[net].add((ref, str(pin)))
            if str(pin) not in c["pins"]:
                out["differences"].append(dict(ref=ref, what="pin in design.py but not in the schematic", pin=pin))
        for pin in c["pins"]:
            if pin not in {str(k) for k in p.pins}:
                out["differences"].append(dict(ref=ref, what="pin in the schematic but not in design.py", pin=pin))
    sn = {name: set(nodes) for name, nodes in nets.items() if len(nodes) > 1 or not name.startswith("unconnected-")}
    d_sets = {frozenset(v): k for k, v in dn.items()}
    s_sets = {frozenset(v): k for k, v in sn.items()}
    out["nets_design"] = len(d_sets)
    out["nets_schematic_connected"] = len(s_sets)
    out["nets_only_in_design"] = sorted(d_sets[k] for k in set(d_sets) - set(s_sets))
    out["nets_only_in_schematic"] = sorted(s_sets[k] for k in set(s_sets) - set(d_sets))
    out["net_name_differences"] = sorted((d_sets[k], s_sets[k]) for k in set(d_sets) & set(s_sets)
                                         if d_sets[k] != s_sets[k].split("/")[-1])[:20]
    # pins left open in design.py must be alone on their schematic net
    bad = []
    for ref, p in parts.items():
        for pin, net in p.pins.items():
            if not net and ref in comps:
                sname = comps[ref]["pins"].get(str(pin))
                if sname is not None and len(nets[sname]) != 1:
                    bad.append(f"{ref}.{pin} -> {sname}")
    out["open_in_design_but_connected_in_schematic"] = bad
    return out


def main():
    ap = N.parser()
    ap.add_argument("--design", default=None)
    args = ap.parse_args()
    out, ctx = N.run(args)
    comps, nets, fl, chosen = ctx["comps"], ctx["nets"], ctx["fl"], ctx["chosen"]
    bom = O.load_bom(args.bom)
    cpl = O.load_cpl(args.cpl)
    res = {}

    # ---------------- designators
    bom_refs = [r for row in bom for r in row["refs"]]
    cpl_refs = [r["ref"] for r in cpl]
    fitted = sorted(r for r, c in comps.items() if not c["dnp"] and not c["exclude_from_bom"])
    dnp = sorted(r for r, c in comps.items() if c["dnp"])
    not_in_order = sorted(set(comps) - set(bom_refs) - set(cpl_refs))
    res["designators"] = dict(
        bom_lines=len(bom), bom_designators=len(bom_refs), cpl_rows=len(cpl_refs), schematic_parts=len(comps),
        schematic_fitted=len(fitted), schematic_dnp=dnp,
        bom_duplicates=sorted(k for k, v in Counter(bom_refs).items() if v > 1),
        cpl_duplicates=sorted(k for k, v in Counter(cpl_refs).items() if v > 1),
        in_bom_not_cpl=sorted(set(bom_refs) - set(cpl_refs)), in_cpl_not_bom=sorted(set(cpl_refs) - set(bom_refs)),
        in_bom_not_schematic=sorted(set(bom_refs) - set(comps)),
        fitted_in_schematic_not_in_bom=sorted(set(fitted) - set(bom_refs)),
        in_bom_but_dnp_or_excluded=sorted(r for r in bom_refs if r in comps and (comps[r]["dnp"] or comps[r]["exclude_from_bom"])),
        not_in_order=[dict(ref=r, value=comps[r]["value"], footprint=comps[r]["footprint"].split(":")[-1],
                           dnp=comps[r]["dnp"], exclude_from_bom=comps[r]["exclude_from_bom"]) for r in not_in_order])
    # ---------------- BOM text against the schematic
    diffs = []
    lcsc_lines = defaultdict(list)
    for row in bom:
        lcsc_lines[row["lcsc"]].append(row["comment"])
        if not row["lcsc"]:
            diffs.append(dict(line=row["comment"], what="no LCSC number"))
        for r in row["refs"]:
            c = comps.get(r)
            if not c:
                continue
            if c["value"] != row["comment"]:
                diffs.append(dict(ref=r, what="comment", bom=row["comment"], schematic=c["value"]))
            if c["footprint"].split(":")[-1] != row["footprint"]:
                diffs.append(dict(ref=r, what="footprint", bom=row["footprint"], schematic=c["footprint"]))
            if (c["lcsc"] or "") != row["lcsc"]:
                diffs.append(dict(ref=r, what="lcsc", bom=row["lcsc"], schematic=c["lcsc"]))
    res["bom_vs_schematic"] = dict(differences=diffs,
                                   same_lcsc_on_several_lines={k: v for k, v in lcsc_lines.items() if len(v) > 1})
    grp = defaultdict(set)
    for row in bom:
        grp[(row["comment"], row["footprint"])].add(row["lcsc"])
    res["bom_vs_schematic"]["same_comment_footprint_different_lcsc"] = {f"{k[0]} | {k[1]}": sorted(v)
                                                                       for k, v in grp.items() if len(v) > 1}

    # ---------------- paste, mask and holes per placement row
    b = O.load_board(args.gerbers, want=("L1", "L2", "L3", "L4", "all"))
    paste = [o for o in b.layers["paste_top"].objs if o.dark]
    paste_b = [o for o in b.layers.get("paste_bot").objs] if b.layers.get("paste_bot") else []
    cu = ctx["b"].layers["L1"].objs
    pad_geoms = np.array([cu[f["i"]].geom for f in fl], dtype=object)
    ptree = STRtree(pad_geoms)
    owner = {}
    padnum = {}
    for ref, (pose, m) in chosen.items():
        for pin, fis in m.items():
            for fi in fis:
                owner[fi] = ref
                padnum[fi] = pin
    paste_of = defaultdict(list)
    pads_with_paste = set()
    stray = []
    for k, o in enumerate(paste):
        hit = ptree.query(o.geom, predicate="intersects").tolist()
        hit = [h for h in hit if pad_geoms[h].intersection(o.geom).area > 1e-6]
        if not hit:
            stray.append(dict(x=round(o.x, 3), y=round(o.y, 3)))
            continue
        refs = {owner.get(h) for h in hit}
        for h in hit:
            pads_with_paste.add(h)
        for r in refs:
            paste_of[r].append(k)
        outside = o.geom.difference(unary_union([pad_geoms[h] for h in hit])).area
        if outside > 1e-4 * max(o.geom.area, 1e-9) and outside > 1e-5:
            res.setdefault("paste_beyond_copper", []).append(dict(x=round(o.x, 3), y=round(o.y, 3),
                                                                  refs=sorted(str(r) for r in refs),
                                                                  mm2_outside=round(outside, 4)))
    placed = {r["ref"]: r for r in cpl}
    pth_pts = {O._key(h.x, h.y): h for h in ctx["b"].pth}
    rows = []
    fpcache = {}
    for r in cpl:
        ref = r["ref"]
        if ref not in chosen:
            rows.append(dict(ref=ref, problem="not fitted"))
            continue
        pose, m = chosen[ref]
        fis = sorted({fi for v in m.values() for fi in v})
        fpath = O.find_footprint(comps[ref]["footprint"], args.lib)
        fp = fpcache.get(fpath) or fpcache.setdefault(fpath, O.load_footprint(fpath))
        th = [p for p in fp["pads"] if p["type"] == "thru_hole"]
        smd = [p for p in fp["pads"] if p["type"] == "smd" and p["f_cu"]]
        ent = dict(ref=ref, footprint=comps[ref]["footprint"].split(":")[-1], x=r["x"], y=r["y"], rot=r["rot"],
                   kicad_rot=pose["rot"], delta_rot=(r["rot"] - pose["rot"]) % 360, pads=len(fis),
                   th_pads=len(th), smd_pads=len(smd))
        ks = paste_of.get(ref, [])
        ent["paste_openings"] = len(ks)
        if ks:
            u = unary_union([paste[k].geom for k in ks])
            c = u.centroid
            x0, y0, x1, y1 = u.bounds
            ent["paste_centroid_offset"] = round(math.hypot(c.x - r["x"], c.y - r["y"]), 4)
            ent["paste_box_center_offset"] = round(math.hypot((x0 + x1) / 2 - r["x"], (y0 + y1) / 2 - r["y"]), 4)
        xs = [fl[fi]["x"] for fi in fis]
        ys = [fl[fi]["y"] for fi in fis]
        ent["pad_box_center_offset"] = round(math.hypot((min(xs) + max(xs)) / 2 - r["x"],
                                                        (min(ys) + max(ys)) / 2 - r["y"]), 4)
        ent["anchor_offset"] = round(math.hypot(pose["ox"] - r["x"], pose["oy"] - r["y"]), 4)
        ent["best_offset"] = min(v for k, v in ent.items() if k.endswith("_offset"))
        ent["smd_pads_without_paste"] = sorted(padnum[fi] for fi in fis if fi not in pads_with_paste
                                               and fl[fi]["func"].startswith(("SMDPad", "HeatsinkPad")))
        if th:
            holes = []
            for k, p in enumerate(fp["pads"]):
                if p["type"] != "thru_hole" or k not in pose["assign"]:
                    continue
                f = fl[pose["assign"][k]]
                h = None
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        kx, ky = O._key(f["x"], f["y"])
                        h = h or pth_pts.get((kx + dx, ky + dy))
                holes.append(dict(pad=p["num"], hole=h.d if h else None, library_drill=p["drill"][0] if p["drill"] else None))
            ent["holes"] = holes
            ent["holes_missing"] = [h["pad"] for h in holes if h["hole"] is None]
            ent["hole_differs_from_library"] = sorted({(h["library_drill"], h["hole"]) for h in holes
                                                       if h["hole"] is not None and h["library_drill"] is not None
                                                       and abs(h["hole"] - h["library_drill"]) > 1e-6})
        # two-pad parts: the axis of the pads against the row's rotation (0/180 = along X in JLCPCB's convention)
        if len(fis) == 2:
            a, c_ = fl[fis[0]], fl[fis[1]]
            axis = "x" if abs(a["x"] - c_["x"]) > abs(a["y"] - c_["y"]) else "y"
            want = "x" if r["rot"] % 180 == 0 else "y"
            ent["two_pad_axis"] = axis
            ent["two_pad_axis_ok"] = axis == want
            # which way pad 1 points from the part's center, as an angle; (angle - rot) must be the same for all
            # parts of one kind if the rotations are consistent
            p1 = m.get("1")
            if p1:
                f1 = fl[p1[0]]
                cxm, cym = (a["x"] + c_["x"]) / 2, (a["y"] + c_["y"]) / 2
                ang = math.degrees(math.atan2(f1["y"] - cym, f1["x"] - cxm)) % 360
                ent["pad1_direction_minus_rot"] = round((ang - r["rot"]) % 360) % 360
        rows.append(ent)
    res["rows"] = rows
    okrows = [e for e in rows if "problem" not in e]
    res["placement_summary"] = dict(
        rows=len(rows), not_fitted=[e["ref"] for e in rows if "problem" in e],
        worst_best_offset=sorted(((e["best_offset"], e["ref"], e["footprint"]) for e in okrows), reverse=True)[:12],
        rows_with_offset_over_0p01=len([e for e in okrows if e["best_offset"] > 0.01]),
        worst_paste_centroid_offset=sorted(((e["paste_centroid_offset"], e["ref"], e["footprint"]) for e in okrows
                                            if "paste_centroid_offset" in e), reverse=True)[:12],
        smd_rows_without_any_paste=[e["ref"] for e in okrows if e["smd_pads"] and not e["paste_openings"]],
        smd_pads_without_paste={e["ref"]: e["smd_pads_without_paste"] for e in okrows if e["smd_pads_without_paste"]},
        th_rows=[dict(ref=e["ref"], footprint=e["footprint"], pads=e["th_pads"], holes_missing=e["holes_missing"],
                      hole_differs_from_library=e["hole_differs_from_library"], anchor_offset=e["anchor_offset"],
                      pad_box_center_offset=e["pad_box_center_offset"]) for e in okrows if e["th_pads"]],
        two_pad_rows=len([e for e in okrows if "two_pad_axis_ok" in e]),
        two_pad_axis_wrong=[e["ref"] for e in okrows if e.get("two_pad_axis_ok") is False])
    # rotation offsets (placement rotation minus the footprint's KiCad rotation), by footprint and LCSC number
    lc = {r: row["lcsc"] for row in bom for r in row["refs"]}
    by = defaultdict(lambda: defaultdict(list))
    for e in okrows:
        by[(e["footprint"], lc.get(e["ref"], ""))][e["delta_rot"]].append(e["ref"])
    res["rotation_delta_by_footprint_and_part"] = [
        dict(footprint=k[0], lcsc=k[1], deltas={str(int(d)): v for d, v in sorted(dd.items())}, consistent=len(dd) == 1)
        for k, dd in sorted(by.items())]
    byfp = defaultdict(lambda: defaultdict(list))
    for e in okrows:
        byfp[e["footprint"]][e["delta_rot"]].append(e["ref"])
    res["rotation_delta_by_footprint"] = {k: {str(int(d)): len(v) for d, v in sorted(dd.items())} for k, dd in sorted(byfp.items())}
    res["rotation_inconsistent_groups"] = [g for g in res["rotation_delta_by_footprint_and_part"] if not g["consistent"]]
    p1 = defaultdict(lambda: defaultdict(list))
    for e in okrows:
        if "pad1_direction_minus_rot" in e:
            p1[(e["footprint"], lc.get(e["ref"], ""))][e["pad1_direction_minus_rot"]].append(e["ref"])
    res["two_pad_pad1_direction_minus_rot"] = [dict(footprint=k[0], lcsc=k[1], values={str(d): len(v) for d, v in dd.items()})
                                               for k, dd in sorted(p1.items())]
    # ---------------- paste that belongs to nobody, or to a part that is not placed
    not_placed_with_paste = {r: len(v) for r, v in paste_of.items() if r not in placed}
    res["paste"] = dict(openings_top=len(paste), openings_bottom=len(paste_b), not_over_any_pad=stray,
                        over_parts_not_in_placement_file={str(k): v for k, v in not_placed_with_paste.items()},
                        dnp_parts_with_paste=sorted(str(r) for r in not_placed_with_paste if r in comps and comps[r]["dnp"]))
    # paste openings over through-hole pads or holes
    hole_geoms = [h.geom for h in ctx["b"].pth]
    htree = STRtree(np.array(hole_geoms, dtype=object))
    res["paste"]["openings_touching_a_plated_hole"] = int(sum(1 for o in paste if len(htree.query(o.geom, predicate="intersects"))))
    if args.design:
        res["design_py_vs_schematic"] = design_vs_schematic(args.design, comps, nets)
    js = json.dumps(res, indent=1)
    if args.out:
        open(args.out, "w").write(js)
    brief = {k: v for k, v in res.items() if k not in ("rows",)}
    print(json.dumps(brief, indent=1)[:12000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
