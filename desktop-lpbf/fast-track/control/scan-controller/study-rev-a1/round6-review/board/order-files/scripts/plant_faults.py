#!/usr/bin/env python3
"""Plant faults in scratch copies of the order files and show that the netlist comparison reports them.

    python3 plant_faults.py --gerbers DIR --netlist schematic.net --cpl cpl.csv --bom bom.csv --lib ... --lib ... \
        [--board-file X.kicad_pcb] --scratch /tmp/dir --out planted.json [--no-raster]

File-level cases (the edited copy goes through the whole chain again, and through the gerbv raster method too):
  open-track-*   one track draw turned into a move (the copper segment is gone)
  open-via       one plated hit removed from the drill file (its pads stay)
  short-draw-*   one 0.2 mm draw added between two neighboring pads or vias of different nets
  short-hit      one plated hit added where an outer-layer track of one net lies over inner copper of another
  swap-rows      the placement points of two parts with the same footprint exchanged
  swap-pins      two pin names of one part exchanged
  swap-footprint two pad numbers exchanged in a scratch copy of a library footprint
  turn-180       a part whose pads fit both ways round, forced the other way round
Sweep (in memory, polygon method): every track draw and every via hit removed one at a time.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import copy
import json
import shutil
from collections import defaultdict

import gerberlib as G
import netlist_check as N
import orderlib as O


def fmt(v):
    return str(int(round(v * 1e6)))


def copy_dir(src, dst):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst


def layer_file(gdir, L):
    for f in os.listdir(gdir):
        p = os.path.join(gdir, f)
        if f.endswith(".drl") or f.endswith(".gbrjob"):
            continue
        if f"TF.FileFunction,Copper,{L}," in open(p, encoding="latin-1").read(600):
            return p
    raise KeyError(L)


def pth_file(gdir):
    for f in os.listdir(gdir):
        p = os.path.join(gdir, f)
        if f.endswith(".drl") and "NonPlated" not in open(p, encoding="latin-1").read(600):
            return p
    raise KeyError("PTH")


def drop_draw(gdir, L, line):
    p = layer_file(gdir, L)
    lines = open(p, encoding="latin-1").read().split("\n")
    assert lines[line - 1].endswith("D01*"), lines[line - 1]
    lines[line - 1] = lines[line - 1][:-4] + "D02*"
    open(p, "w", encoding="latin-1").write("\n".join(lines))


def add_draw(gdir, L, ap, p0, p1):
    p = layer_file(gdir, L)
    s = open(p, encoding="latin-1").read()
    k = s.rindex("M02*")
    ins = f"D{ap}*\nX{fmt(p0[0])}Y{fmt(p0[1])}D02*\nX{fmt(p1[0])}Y{fmt(p1[1])}D01*\n"
    open(p, "w", encoding="latin-1").write(s[:k] + ins + s[k:])


def drop_hit(gdir, line):
    p = pth_file(gdir)
    lines = open(p, encoding="latin-1").read().split("\n")
    del lines[line - 1]
    open(p, "w", encoding="latin-1").write("\n".join(lines))


def add_hit(gdir, x, y):
    p = pth_file(gdir)
    lines = open(p, encoding="latin-1").read().split("\n")
    k = lines.index("T1")
    lines.insert(k + 1, f"X{x:.3f}Y{y:.3f}")
    open(p, "w", encoding="latin-1").write("\n".join(lines))


def summarize(out):
    return dict(opens=[dict(net=o["net"], pieces=o["pieces"], smaller=o["smaller_pieces"][0][:4]) for o in out["opens"]][:6],
                n_opens=len(out["opens"]),
                shorts=[s["nets"] for s in out["shorts"]][:6], n_shorts=len(out["shorts"]),
                missing_pins=len(out["missing_pins"]),
                problems=[f'{p["kind"]}:{p.get("ref", "")}' for p in out.get("problems", [])][:6])


def net_name_of_node(ctx, node):
    b = ctx["b"]
    d = ctx["cnet_sch"].get(b.uf.find(node))
    return sorted(d)[0] if d else None


def sweep(ctx):
    """Remove every track draw and every via hit one at a time (in memory) and see whether its net falls apart."""
    b = ctx["b"]
    fl = ctx["fl"]
    n_obj = b.n_obj
    links_by_root = defaultdict(list)
    for a, c in b.links:
        links_by_root[b.uf.find(a)].append((a, c))
    for k, touched in enumerate(b.hit_layers):
        hn = n_obj + k
        for L, idx in touched.items():
            for i in idx:
                links_by_root[b.uf.find(hn)].append((hn, b.node_of[(L, i)]))
    pins_by_root = defaultdict(list)
    for (ref, pin), fis in ctx["pin_flash"].items():
        if (ref, pin) not in ctx["sch_pins"]:
            continue
        for fi in fis:
            node = b.node_of[("L1", fl[fi]["i"])]
            pins_by_root[b.uf.find(node)].append(node)

    def falls_apart(root, removed):
        idx = {}
        uf = G.UnionFind()
        def nid(v):
            if v not in idx:
                idx[v] = uf.add()
            return idx[v]
        for a, c in links_by_root[root]:
            if a == removed or c == removed:
                continue
            uf.union(nid(a), nid(c))
        pins = [p for p in pins_by_root[root] if p != removed]
        roots = {uf.find(nid(p)) for p in pins}
        return len(roots) > 1

    res = dict(track_draws=0, track_draws_open=0, via_hits=0, via_hits_open=0, examples_open=[], examples_no_open=[],
               per_layer={})
    picks = {}
    for node in range(n_obj):
        L, i, o = b.cu_objs[node]
        if o.kind not in ("draw", "arc"):
            continue
        root = b.uf.find(node)
        if root not in pins_by_root:
            continue
        res["track_draws"] += 1
        pl = res["per_layer"].setdefault(L, dict(draws=0, open=0))
        pl["draws"] += 1
        if falls_apart(root, node):
            res["track_draws_open"] += 1
            pl["open"] += 1
            picks.setdefault(("draw", L), []).append(node)
        elif len(res["examples_no_open"]) < 5:
            res["examples_no_open"].append(dict(layer=L, line=o.line, net=net_name_of_node(ctx, node),
                                                at=[round(o.x, 3), round(o.y, 3)]))
    for k, h in enumerate(b.pth):
        if "ViaDrill" not in h.func:
            continue
        hn = n_obj + k
        root = b.uf.find(hn)
        if root not in pins_by_root:
            continue
        res["via_hits"] += 1
        if falls_apart(root, hn):
            res["via_hits_open"] += 1
            picks.setdefault(("via", ""), []).append(k)
    return res, picks


def main():
    ap = N.parser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--no-raster", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.scratch, exist_ok=True)
    base_out, ctx = N.run(args)
    assert not base_out["opens"] and not base_out["shorts"], "baseline is not clean"
    ctx["sch_pins"] = {(r, p) for nodes in ctx["nets"].values() for r, p in nodes}
    b, fl, comps, nets = ctx["b"], ctx["fl"], ctx["comps"], ctx["nets"]
    if not args.no_raster:
        import raster_check as RC
    results = []

    def case(name, what, expect, gdir=None, raster=True, **kw):
        a = copy.copy(args)
        if gdir:
            a.gerbers = gdir
        if "lib" in kw:
            a.lib = kw.pop("lib")
        out, c2 = N.run(a, **kw)
        ent = dict(case=name, planted=what, expect=expect, polygon=summarize(out))
        if raster and not args.no_raster:
            sc = os.path.join(args.scratch, "raster-" + name)
            os.makedirs(sc, exist_ok=True)
            r = RC.run(a, sc, extra_swap=kw.get("extra_swap"), ctx=c2)
            ent["raster"] = summarize(r)
            ent["raster"]["same_groups_as_polygon"] = r["same_pad_groups_as_polygon_method"]
            shutil.rmtree(sc, ignore_errors=True)
        pol = ent["polygon"]
        txt = json.dumps(pol)
        ent["caught"] = all(e in txt for e in expect) and (pol["n_opens"] + pol["n_shorts"] + pol["missing_pins"] > 0)
        if "raster" in ent:
            ent["caught_raster"] = all(e in json.dumps(ent["raster"]) for e in expect)
        results.append(ent)
        print(json.dumps(ent))
        return ent

    sw, picks = sweep(ctx)
    print("sweep", json.dumps(sw))

    # ---- opens: one track per layer that has tracks, and one via
    n = 0
    for (kind, L), nodes in sorted(picks.items()):
        if kind != "draw":
            continue
        node = nodes[len(nodes) // 2]
        _, i, o = b.cu_objs[node]
        net = net_name_of_node(ctx, node)
        d = copy_dir(args.gerbers, os.path.join(args.scratch, f"open-track-{L}"))
        drop_draw(d, L, o.line)
        case(f"open-track-{L}", f"{L}: draw at file line {o.line}, ({o.pts[0][0]:.3f}, {o.pts[0][1]:.3f}) to "
             f"({o.pts[1][0]:.3f}, {o.pts[1][1]:.3f}), net {net}, turned into a move", [f'"net": "{net}"'], d)
        n += 1
    vias = picks.get(("via", ""), [])
    if vias:
        k = vias[len(vias) // 2]
        h = b.pth[k]
        net = net_name_of_node(ctx, b.n_obj + k)
        d = copy_dir(args.gerbers, os.path.join(args.scratch, "open-via"))
        drop_hit(d, h.line)
        case("open-via", f"plated hit at ({h.x:.3f}, {h.y:.3f}) d {h.d} removed from the drill file (pads stay), "
             f"net {net}", [f'"net": "{net}"'], d)

    # ---- shorts
    def pick_neighbors(prefix, min_pins=8):
        for ref in sorted(ctx["chosen"]):
            if not ref.startswith(prefix):
                continue
            pose, m = ctx["chosen"][ref]
            pins = sorted((p for p in m if p.isdigit()), key=int)
            if len(pins) < min_pins:
                continue
            for p, q in zip(pins, pins[1:]):
                n1, n2 = comps[ref]["pins"].get(p), comps[ref]["pins"].get(q)
                f1, f2 = fl[m[p][0]], fl[m[q][0]]
                if n1 and n2 and n1 != n2 and abs(f1["x"] - f2["x"]) + abs(f1["y"] - f2["y"]) < 1.4 \
                        and len(nets[n1]) > 1 and len(nets[n2]) > 1:
                    return ref, p, q, n1, n2, f1, f2
        return None

    circ = {L: min((a for a in b.layers[L].apertures.values() if a.is_circle and a.func == "Conductor"),
                   key=lambda a: abs(a.params[0] - 0.2)) for L in O.CU_ORDER
            if any(a.is_circle and a.func == "Conductor" for a in b.layers[L].apertures.values())}
    pk = pick_neighbors("U")
    if pk:
        ref, p, q, n1, n2, f1, f2 = pk
        d = copy_dir(args.gerbers, os.path.join(args.scratch, "short-draw-L1"))
        add_draw(d, "L1", circ["L1"].code, (f1["x"], f1["y"]), (f2["x"], f2["y"]))
        case("short-draw-L1", f"L1: {circ['L1'].params[0]} mm draw added from {ref}.{p} ({n1}) to {ref}.{q} ({n2})",
             [n1, n2], d)
    # inner or bottom layer: bridge two vias of different nets that are close together
    done = False
    for L in ("L3", "L4", "L2"):
        if done or L not in circ:
            continue
        vs = [(i, o) for i, o in enumerate(b.layers[L].objs) if o.kind == "flash" and o.func == "ViaPad"]
        best = None
        for a_i, (i, o) in enumerate(vs):
            for j, o2 in vs[a_i + 1:]:
                dd = abs(o.x - o2.x) + abs(o.y - o2.y)
                if dd < 2.5 and O.net_of(b, L, i) != O.net_of(b, L, j):
                    na = net_name_of_node(ctx, b.node_of[(L, i)])
                    nb = net_name_of_node(ctx, b.node_of[(L, j)])
                    if na and nb and (best is None or dd < best[0]):
                        best = (dd, o, o2, na, nb)
        if best:
            _, o, o2, na, nb = best
            d = copy_dir(args.gerbers, os.path.join(args.scratch, f"short-draw-{L}"))
            add_draw(d, L, circ[L].code, (o.x, o.y), (o2.x, o2.y))
            case(f"short-draw-{L}", f"{L}: {circ[L].params[0]} mm draw added between the vias at ({o.x:.3f}, {o.y:.3f}) "
                 f"({na}) and ({o2.x:.3f}, {o2.y:.3f}) ({nb})", [na, nb], d)
            done = True
    # a plated hit through an L1 track and a different net's copper on L2
    from shapely.geometry import Point
    done = False
    for i, o in enumerate(b.layers["L1"].objs):
        if o.kind != "draw" or done:
            continue
        mx, my = (o.pts[0][0] + o.pts[1][0]) / 2, (o.pts[0][1] + o.pts[1][1]) / 2
        hole = G.circle(mx, my, 0.3)
        n1 = O.net_of(b, "L1", i)
        under = {}
        clean = True
        for L in O.CU_ORDER:
            for j in b.trees[L].query(hole.buffer(0.3), predicate="intersects").tolist():
                under.setdefault(O.net_of(b, L, j), set()).add(L)
        if len(under) == 2 and n1 in under:
            other = [k for k in under if k != n1][0]
            if under[n1] == {"L1"} and "L2" in under[other]:
                na, nb = net_name_of_node(ctx, b.node_of[("L1", i)]), None
                d_ = ctx["cnet_sch"].get(other)
                nb = sorted(d_)[0] if d_ else None
                if na and nb:
                    d = copy_dir(args.gerbers, os.path.join(args.scratch, "short-hit"))
                    add_hit(d, mx, my)
                    case("short-hit", f"0.3 mm plated hit added at ({mx:.3f}, {my:.3f}), through an L1 track of {na} "
                         f"and inner copper of {nb}", [na, nb], d)
                    done = True

    # ---- wrong names
    rows = O.load_cpl(args.cpl)
    byref = {r["ref"]: r for r in rows}
    r_refs = [r for r in sorted(byref) if r.startswith("R") and comps[r]["footprint"].endswith("R_0603_1608Metric")]
    pair = None
    for a_ in r_refs:
        for c_ in r_refs:
            if a_ < c_ and not (set(comps[a_]["pins"].values()) & set(comps[c_]["pins"].values())):
                pair = (a_, c_)
                break
        if pair:
            break
    if pair:
        rows2 = copy.deepcopy(rows)
        m2 = {r["ref"]: r for r in rows2}
        for k in ("x", "y", "rot"):
            m2[pair[0]][k], m2[pair[1]][k] = m2[pair[1]][k], m2[pair[0]][k]
        case("swap-rows", f"placement points of {pair[0]} and {pair[1]} exchanged", [], None, raster=False,
             cpl_rows=rows2)
    pk = pick_neighbors("U", 5)
    if pk:
        ref, p, q, n1, n2, f1, f2 = pk
        case("swap-pins", f"pin names {ref}.{p} ({n1}) and {ref}.{q} ({n2}) exchanged", [n1, n2], None, raster=True,
             extra_swap=((ref, p), (ref, q)))
    # swap two pad numbers in a scratch copy of one library footprint
    target = "Package_TO_SOT_SMD:SOT-23-5"
    src = O.find_footprint(target, args.lib)
    if src:
        libdir = os.path.join(args.scratch, "lib-swapped")
        dst = os.path.join(libdir, "Package_TO_SOT_SMD.pretty")
        os.makedirs(dst, exist_ok=True)
        s = open(src, encoding="utf-8").read()
        s = s.replace('(pad "1" ', '(pad "@" ').replace('(pad "3" ', '(pad "1" ').replace('(pad "@" ', '(pad "3" ')
        open(os.path.join(dst, "SOT-23-5.kicad_mod"), "w", encoding="utf-8").write(s)
        users = [r for r, c in comps.items() if c["footprint"] == target]
        case("swap-footprint", f"pads 1 and 3 renumbered in a scratch copy of {target} (used by {', '.join(sorted(users))})",
             [], None, raster=False, lib=[libdir] + list(args.lib))
    # a symmetric package forced the other way round
    sym = [r for r in sorted(ctx["cands"]) if len(ctx["cands"][r][1]) > 1 and len(ctx["cands"][r][1][0][1]) >= 8]
    if sym:
        ref = sym[0]
        maps = ctx["cands"][ref][1]
        cur = [k for k, (p, m) in enumerate(maps) if m == ctx["chosen"][ref][1]][0]
        case("turn-180", f"{ref} ({comps[ref]['footprint']}) forced to its other fit (turned 180 degrees)", [], None,
             raster=False, forced={ref: cur + 1})
    out = dict(sweep=sw, cases=results, all_caught=all(r["caught"] for r in results),
               all_caught_raster=all(r.get("caught_raster", True) for r in results))
    print("ALL CAUGHT (polygon):", out["all_caught"], " (raster):", out["all_caught_raster"])
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(out, fh, indent=1)
    return 0 if out["all_caught"] and out["all_caught_raster"] else 1


if __name__ == "__main__":
    sys.exit(main())
