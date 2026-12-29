#!/usr/bin/env python3
"""Netlist of the order's copper against the schematic netlist (round 6 order-file review, task 2).

    python3 netlist_check.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv \
        --lib /usr/share/kicad/footprints --lib ROUND6/lib [--board-file scan-controller.kicad_pcb] --out result.json

* Copper nets: every dark object of the four copper Gerbers as a polygon; objects that intersect on a layer are
  joined; a plated drill hit joins everything it touches on all four layers. No net name is read from anywhere.
* Pad names: the Gerbers carry no object attributes (TO.P), so each part's KiCad footprint (the stock library, or
  the project's lib/) is fitted onto the copper pad flashes near the part's placement row: four rotations, and the
  placement point taken either as the footprint anchor or as the center of its pads. The placement file's rotation
  is not used (it is in JLCPCB's convention).
* Parts with no placement row (do-not-populate parts, test points, mounting holes): the board file is opened for
  one thing only, the reference, footprint name, position and rotation of those parts. Their pads must then be
  found in the copper like the others.
* Where several fits put the same pads under different pin numbers (two-pad parts, symmetric packages), the copper
  cannot tell them apart; the fit that agrees with the schematic is taken, and such parts are counted.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:                       # lets `python3 -I` find numpy and shapely in the user site
    site.addsitedir(site.getusersitepackages())

import argparse
import json
import math
from collections import Counter, defaultdict

import orderlib as O


def board_file_poses(path, refs):
    """reference, footprint name, position, rotation and side of the named parts, and nothing else."""
    root = O.sx_parse(open(path, encoding="utf-8").read())
    out = {}
    for fp in O.sx_find(root, "footprint"):
        ref = None
        for p in O.sx_find(fp, "property"):
            if p[1] == "Reference":
                ref = p[2]
        if ref not in refs:
            continue
        at = O.sx_get(fp, "at")
        out[ref] = dict(fpid=fp[1], x=float(at[1]), y=-float(at[2]), rot=float(at[3]) if len(at) > 3 else 0.0,
                        side=O.sx_get(fp, "layer")[1])
    return out


def label_pads(b, comps, cpl, libdirs, board_poses=None, swap_cpl=None, log=print):
    """-> labels {(ref, pin): [flash index on L1]}, info per part, list of problems."""
    fl = O.pad_flashes(b, "L1")
    pidx = O.PadIndex(fl)
    cplmap = {}
    problems = []
    for r in cpl:
        if r["ref"] in cplmap:
            problems.append(dict(kind="cpl-duplicate", ref=r["ref"]))
        cplmap[r["ref"]] = r
    board_poses = board_poses or {}
    fpcache = {}
    info = {}
    cands = {}
    claimed = defaultdict(list)
    for ref, c in sorted(comps.items()):
        fpid = c["footprint"]
        path = O.find_footprint(fpid, libdirs)
        if not path:
            problems.append(dict(kind="footprint-not-in-library", ref=ref, footprint=fpid))
            continue
        fp = fpcache.get(path) or fpcache.setdefault(path, O.load_footprint(path))
        row = cplmap.get(ref)
        src = None
        if row is not None:
            if row["side"].lower() not in ("top", "t", "f.cu"):
                problems.append(dict(kind="bottom-side-row-not-handled", ref=ref))
                continue
            poses = O.fit_part(fp, pidx, row["x"], row["y"])
            src = "placement file"
            px, py = row["x"], row["y"]
        elif ref in board_poses:
            bp = board_poses[ref]
            px, py = bp["x"], bp["y"]
            poses = O.fit_part(fp, pidx, px, py, search=1.0 + max(
                [math.hypot(p["x"], p["y"]) for p in fp["pads"]] or [0]))
            poses = [p for p in poses if p["d"]["anchor"] < 0.01]     # the board file gives the anchor itself
            src = "board file (position only)"
        else:
            problems.append(dict(kind="no-position", ref=ref, footprint=fpid))
            continue
        ncu = sum(1 for p in fp["pads"] if p["f_cu"])
        relaxed = False
        if not poses and ncu:
            poses = O.fit_part(fp, pidx, px, py, strict=False)
            relaxed = bool(poses)
        if not poses:
            if ncu == 0:
                info[ref] = dict(src=src, fit="footprint has no copper pads", footprint=fpid, n_pads=0)
            else:
                problems.append(dict(kind="no-fit", ref=ref, footprint=fpid, at=[px, py], src=src))
            continue
        best = min(p["dmin"] for p in poses)
        group = [p for p in poses if p["dmin"] <= best + 1e-6]
        # poses of one physical location share the same flashes
        key0 = frozenset(group[0]["assign"].values())
        group = [p for p in group if frozenset(p["assign"].values()) == key0]
        maps = []
        for p in group:
            m = O.pin_map(fp, p)
            if not any(m == q[1] for q in maps):
                maps.append((p, m))
        conv = min(group[0]["d"], key=group[0]["d"].get)
        info[ref] = dict(src=src, footprint=fpid, n_pads=ncu, offset_mm=round(best, 4), convention=conv,
                         offsets={k: round(v, 4) for k, v in group[0]["d"].items()},
                         rots=[p["rot"] for p, _ in maps], n_poses_all=len(poses), anchor=[round(group[0]["ox"], 4),
                                                                                         round(group[0]["oy"], 4)],
                         center=[round(v, 4) for v in group[0]["centers"]["copper_box"]],
                         given=[px, py], given_rot=(row["rot"] if row is not None else board_poses[ref]["rot"]))
        if relaxed:
            g0 = group[0]
            info[ref]["differs_from_library"] = dict(pads_found=g0["n"], pads_in_library=ncu,
                                                     library_pads_without_copper=g0["missing"],
                                                     size_differences=g0["size_diffs"])
            problems.append(dict(kind="footprint-differs-from-library", ref=ref, footprint=fpid,
                                 pads_found=g0["n"], pads_in_library=ncu,
                                 library_pads_without_copper=g0["missing"],
                                 size_differences=g0["size_diffs"][:3], n_size_differences=len(g0["size_diffs"])))
        cands[ref] = (fp, maps)
        for fi in key0:
            claimed[fi].append(ref)
    return fl, cands, info, problems, claimed


def resolve(b, comps, fl, cands, forced=None):
    """Pick, for parts with more than one pin assignment, the one that agrees with the schematic."""
    def cnet(fi):
        return O.net_of(b, "L1", fl[fi]["i"])

    chosen = {}
    est = {}

    def establish(ref, m):
        for pin, fis in m.items():
            sn = comps[ref]["pins"].get(pin)
            if sn is not None and sn not in est:
                est[sn] = cnet(fis[0])

    pending = {}
    for ref, (fp, maps) in cands.items():
        if forced and ref in forced:
            chosen[ref] = maps[forced[ref] % len(maps)]
            establish(ref, chosen[ref][1])
        elif len(maps) == 1:
            chosen[ref] = maps[0]
            establish(ref, maps[0][1])
        else:
            pending[ref] = maps
    resolved_by_schematic = {}

    def score(ref, m):
        agree = dis = 0
        for pin, fis in m.items():
            sn = comps[ref]["pins"].get(pin)
            if sn is None or sn not in est:
                continue
            if {cnet(f) for f in fis} == {est[sn]}:
                agree += 1
            else:
                dis += 1
        return dis, -agree

    while pending:
        progress = False
        for ref in sorted(pending):
            maps = pending[ref]
            sc = sorted(((score(ref, m), k) for k, (p, m) in enumerate(maps)))
            if sc[0][0] != sc[1][0]:
                k = sc[0][1]
                chosen[ref] = maps[k]
                establish(ref, maps[k][1])
                resolved_by_schematic[ref] = dict(candidates=len(maps), picked_rot=maps[k][0]["rot"],
                                                  scores=[(list(s), kk) for s, kk in sc])
                del pending[ref]
                progress = True
        if not progress:
            ref = sorted(pending)[0]
            maps = pending.pop(ref)
            chosen[ref] = maps[0]
            establish(ref, maps[0][1])
            resolved_by_schematic[ref] = dict(candidates=len(maps), picked_rot=maps[0][0]["rot"], tie=True)
    return chosen, resolved_by_schematic


def compare(b, comps, nets, fl, chosen, info, extra_swap=None, cnet=None):
    """cnet: flash index -> copper net id. The default is the polygon netlist; raster_check.py passes its own."""
    if cnet is None:
        def cnet(fi):
            return O.net_of(b, "L1", fl[fi]["i"])

    pin_flash = {}
    for ref, (pose, m) in chosen.items():
        for pin, fis in m.items():
            pin_flash[(ref, pin)] = list(fis)
    if extra_swap:                       # planted fault: exchange the flashes of two pins
        a, c = extra_swap
        pin_flash[a], pin_flash[c] = pin_flash[c], pin_flash[a]
    res = dict(opens=[], shorts=[], missing_pins=[], extra_pads=[], split_pins=[], unnumbered_pads=[])
    pin_cnet = {}
    for key, fis in pin_flash.items():
        cs = sorted({cnet(f) for f in fis})
        pin_cnet[key] = cs
        if len(cs) > 1 and key[1] != "":
            res["split_pins"].append(dict(pin=f"{key[0]}.{key[1]}", copper_nets=len(cs)))
    sch_pins = set()
    net_groups = {}
    cnet_sch = defaultdict(lambda: defaultdict(list))
    for name, nodes in nets.items():
        groups = defaultdict(list)
        for ref, pin in nodes:
            sch_pins.add((ref, pin))
            if (ref, pin) not in pin_cnet:
                res["missing_pins"].append(dict(pin=f"{ref}.{pin}", net=name,
                                                why="part not fitted to copper" if ref not in chosen
                                                else "no pad with this number in the footprint"))
                continue
            for cn in pin_cnet[(ref, pin)]:
                groups[cn].append(f"{ref}.{pin}")
                cnet_sch[cn][name].append(f"{ref}.{pin}")
        net_groups[name] = groups
        if len(groups) > 1:
            parts = sorted(groups.values(), key=len, reverse=True)
            res["opens"].append(dict(net=name, pieces=len(parts), pins_per_piece=[len(p) for p in parts],
                                     smaller_pieces=[p[:12] for p in parts[1:]]))
    for cn, d in cnet_sch.items():
        if len(d) > 1:
            res["shorts"].append(dict(nets=sorted(d), pins={k: v[:6] for k, v in d.items()}))
    for (ref, pin), cs in pin_cnet.items():
        if (ref, pin) in sch_pins:
            continue
        others = sorted({n for cn in cs for n in cnet_sch.get(cn, {})})
        ent = dict(pad=f"{ref}.{pin}" if pin else f"{ref}.(no number)", joined_to=others,
                   pads=len(pin_flash[(ref, pin)]))
        (res["extra_pads"] if pin else res["unnumbered_pads"]).append(ent)
    res["n_sch_nets"] = len(nets)
    res["n_sch_pins"] = len(sch_pins)
    res["n_named_pads"] = sum(len(v) for v in pin_flash.values())
    res["n_copper_nets_with_pins"] = len(cnet_sch)
    res["single_pin_sch_nets"] = sum(1 for n in nets.values() if len(n) == 1)
    res["net_to_copper"] = {name: sorted(g) for name, g in net_groups.items()}
    return res, pin_flash, pin_cnet, cnet_sch


def run(args, log=print, forced=None, extra_swap=None, cpl_rows=None):
    b = O.load_board(args.gerbers)
    O.build_nets(b)
    comps, nets = O.load_netlist(args.netlist)
    cpl = cpl_rows if cpl_rows is not None else O.load_cpl(args.cpl)
    placed = {r["ref"] for r in cpl}
    unplaced = sorted(set(comps) - placed)
    bposes = board_file_poses(args.board_file, set(unplaced)) if args.board_file else {}
    fl, cands, info, problems, claimed = label_pads(b, comps, cpl, args.lib, bposes)
    chosen, by_sch = resolve(b, comps, fl, cands, forced)
    res, pin_flash, pin_cnet, cnet_sch = compare(b, comps, nets, fl, chosen, info, extra_swap)
    # alternatives that would also satisfy the schematic (the wiring itself is symmetric)
    alt_ok = []
    for ref, (fp, maps) in cands.items():
        if len(maps) < 2:
            continue
        want = {pin: comps[ref]["pins"].get(pin) for pin in maps[0][1]}
        n_ok = 0
        for p, m in maps:
            ok = True
            for pin, fis in m.items():
                sn = want.get(pin)
                if sn is None:
                    continue
                target = res["net_to_copper"].get(sn, [])
                if len(target) != 1 or {O.net_of(b, "L1", fl[f]["i"]) for f in fis} != {target[0]}:
                    ok = False
            n_ok += ok
        if n_ok > 1:
            alt_ok.append(ref)
    # flashes nobody claimed, and flashes claimed twice
    unclaimed = [dict(x=f["x"], y=f["y"], w=round(f["w"], 3), h=round(f["h"], 3), func=f["func"])
                 for k, f in enumerate(fl) if k not in claimed]
    double = [dict(x=fl[k]["x"], y=fl[k]["y"], refs=v) for k, v in claimed.items() if len(v) > 1]
    # copper with no named pad on it
    groups = defaultdict(list)
    for n in range(b.n_obj):
        groups[b.uf.find(n)].append(n)
    named = set(cnet_sch)
    orphan = []
    for root, members in groups.items():
        if root in named:
            continue
        kinds = Counter(b.cu_objs[m][2].kind + ":" + b.cu_objs[m][2].func for m in members)
        L, i, o = b.cu_objs[members[0]]
        area = sum(b.cu_objs[m][2].geom.area for m in members)
        orphan.append(dict(objects=len(members), kinds=dict(kinds), first=dict(layer=L, x=round(o.x, 3),
                                                                                 y=round(o.y, 3)),
                           area_mm2=round(area, 3)))
    out = dict(
        counts=dict(schematic_parts=len(comps), placement_rows=len(cpl), parts_without_row=len(unplaced),
                    parts_fitted=len(chosen), pad_flashes_top=len(fl), copper_objects=b.n_obj,
                    plated_hits=len(b.pth), copper_groups=len(groups)),
        problems=problems, opens=res["opens"], shorts=res["shorts"], missing_pins=res["missing_pins"],
        extra_pads=res["extra_pads"], unnumbered_pads=res["unnumbered_pads"], split_pins=res["split_pins"],
        unclaimed_pad_flashes=unclaimed, pad_flashes_claimed_twice=double, copper_without_named_pad=orphan,
        resolved_by_schematic=by_sch, wiring_symmetric=sorted(alt_ok),
        summary=dict(n_sch_nets=res["n_sch_nets"], n_sch_pins=res["n_sch_pins"], n_named_pads=res["n_named_pads"],
                     copper_nets_with_pins=res["n_copper_nets_with_pins"],
                     single_pin_sch_nets=res["single_pin_sch_nets"]),
        fit=info)
    return out, dict(b=b, comps=comps, nets=nets, fl=fl, cands=cands, chosen=chosen, pin_flash=pin_flash,
                     pin_cnet=pin_cnet, cnet_sch=cnet_sch, net_to_copper=res["net_to_copper"], cpl=cpl)


def verdict(out):
    return dict(opens=len(out["opens"]), shorts=len(out["shorts"]), missing_pins=len(out["missing_pins"]),
                extra_pads=len(out["extra_pads"]), split_pins=len(out["split_pins"]),
                problems=len(out["problems"]), unclaimed_pad_flashes=len(out["unclaimed_pad_flashes"]),
                claimed_twice=len(out["pad_flashes_claimed_twice"]))


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gerbers", required=True)
    ap.add_argument("--netlist", required=True)
    ap.add_argument("--cpl", required=True)
    ap.add_argument("--bom", required=True)
    ap.add_argument("--lib", action="append", required=True)
    ap.add_argument("--board-file", default=None, help="read only for the position of parts with no placement row")
    ap.add_argument("--out", default=None)
    return ap


def main():
    args = parser().parse_args()
    out, ctx = run(args)
    v = verdict(out)
    print(json.dumps(dict(counts=out["counts"], summary=out["summary"], verdict=v), indent=1))
    for k in ("problems", "opens", "shorts", "missing_pins", "extra_pads", "split_pins"):
        for e in out[k][:40]:
            print(k, json.dumps(e))
    print("unnumbered pads:", len(out["unnumbered_pads"]), "unclaimed flashes:", len(out["unclaimed_pad_flashes"]),
          "copper groups without a named pad:", len(out["copper_without_named_pad"]))
    print("resolved with the schematic:", len(out["resolved_by_schematic"]), "wiring symmetric:",
          len(out["wiring_symmetric"]))
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(out, fh, indent=1)
    hard = [p for p in out["problems"] if p["kind"] != "footprint-differs-from-library"]     # that kind is a note
    return 0 if not any(v[k] for k in ("opens", "shorts", "missing_pins", "split_pins")) and not hard else 1


if __name__ == "__main__":
    sys.exit(main())
