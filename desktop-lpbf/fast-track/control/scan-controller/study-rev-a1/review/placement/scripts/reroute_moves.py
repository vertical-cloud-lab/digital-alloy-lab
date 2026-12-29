#!/usr/bin/env python3
"""Route a hand move on a copy of a board: can the moved parts be connected again without new DRC errors?

    python3 reroute_moves.py BOARD.kicad_pcb moves.json OUT.kicad_pcb [--to C4.1=L1.2 ...] [--json log.json]
                             [--png before_after.png] [--width 0.4]

move_check.py shows that a move has free space. This takes the next step. It moves the parts in moves.json with
KiCad's own code, then:

  1. removes the copper that no longer fits: every track or via of another net closer than the clearance to a moved
     pad, and every via of the pad's own net whose hole is closer than VIA_HOLE_GAP to it;
  2. removes the pieces of a moved part's net left with no pad on them;
  3. connects each moved pad again with the maze router of the layout review (review/layout/round3-layout/r3lib.py,
     imported, never changed; A* on a 0.05 mm grid, other copper fixed, rule areas closed): a pad named in --to goes
     straight to the pad given there (C4.1=L1.2: the output capacitor to the inductor, not just to the net), a pad of
     a net that has a plane on In1.Cu gets a via to it, and any other pad a track to its net's largest piece;
  4. joins any net that steps 1 and 2 split, piece by piece, to its largest piece;
  5. trims, within PRUNE_MM of a moved part's old or new place, what the new tracks made redundant: tracks lying
     wholly on another of the same net and layer, track stubs with a free end, and vias joined on fewer than two
     layers (tracks are first split where another track ends on them, since KiCad joins a track end only to an end,
     a pad or a via), until none is left. Trimming after routing, not before, lets the router reuse old copper that
     still points the right way;
  6. refills the zones and saves OUT.

Every removed and added item is written to the log. Then run kicad-cli DRC and placement_check.py on OUT. KiCad takes
the net classes and custom rules from the .kicad_pro and .kicad_dru named like the board, so copy the source board's
two files beside OUT under OUT's name first (pcbnew writes a .kicad_pro of its own, which may differ). Needs KiCad 9's
pcbnew, numpy, scipy, matplotlib and shapely.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "layout" / "round3-layout"))

import numpy as np                       # noqa: E402
import pcbnew                            # noqa: E402
import r3lib as L                        # noqa: E402  (the layout review's router)
from shapely.geometry import LineString, Point, Polygon   # noqa: E402

MM, mm = pcbnew.FromMM, pcbnew.ToMM
CLEAR = 0.15 + 0.02          # copper to copper: round 2's default clearance plus a little
VIA_HOLE_GAP = 0.25          # a via's hole to an SMD pad (r3lib's VIA_PAD_GAP; the board's rule is 0.10)
PRUNE_MM = 6.0               # dangling stubs are removed only this close to a moved part's old or new place
REMOVED = []                 # every item taken off the board stays referenced here: if its Python wrapper were freed,
                             # SWIG would delete the C++ object while KiCad still points at it (seen: a corrupt board)


def remove(board, obj):
    REMOVED.append(obj)
    board.Remove(obj)


def pad_poly(pad, layer=pcbnew.F_Cu):
    """The pad's copper on `layer`; a through-hole pad with no copper there gives its hole (never read an empty set)."""
    ps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer, 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
    if ps.OutlineCount() == 0:
        r = max(mm(pad.GetDrillSize().x), mm(pad.GetDrillSize().y)) / 2
        return Point(*L.xy_of(pad.GetPosition())).buffer(max(r, 0.01))
    o = ps.COutline(0)
    return Polygon([(mm(o.CPoint(n).x), mm(o.CPoint(n).y)) for n in range(o.PointCount())])


def describe(board, t):
    if L.is_via(t):
        return {"kind": "via", "net": t.GetNetname(), "pos": list(L.xy_of(t.GetPosition())),
                "size": [round(mm(t.GetWidth(pcbnew.F_Cu)), 3), round(mm(t.GetDrillValue()), 3)]}
    return {"kind": "track", "net": t.GetNetname(), "layer": board.GetLayerName(t.GetLayer()),
            "start": list(L.xy_of(t.GetStart())), "end": list(L.xy_of(t.GetEnd())), "width": round(mm(t.GetWidth()), 3)}


def plane_nets(board):
    return {z.GetNetname() for z in board.Zones() if not z.GetIsRuleArea() and z.IsOnLayer(pcbnew.In1_Cu)}


def _near(it, places):
    return min(min(math.dist(it["a"], q), math.dist(it["b"], q)) for q in places) <= PRUNE_MM


def prune(board, nets, places, log, why, tol=0.005):
    """Tidy the copper of `nets` near `places` the way KiCad's DRC sees it, where a track end joins only another
    track's end, a pad or a via: split tracks where another track ends on them, remove a track lying wholly on
    another of the same net and layer, then remove, until none is left, tracks with an end that joins nothing and
    vias joined on fewer than two layers."""
    for n in nets:                                       # split at T-junctions
        changed = True
        while changed:
            changed = False
            items = [i for i in L.net_items(board, n) if i["kind"] == "track" and _near(i, places)]
            for t in items:
                seg = LineString([t["a"], t["b"]])
                for o in items:
                    if o is t or o["layers"] != t["layers"]:
                        continue
                    for e in (o["a"], o["b"]):
                        if seg.distance(Point(*e)) <= tol and min(math.dist(e, t["a"]), math.dist(e, t["b"])) > tol:
                            obj = t["obj"]
                            old_end = t["b"]
                            obj.SetEnd(L.V(*e))
                            L.new_track(board, n, t["layers"][0], e, old_end, t["w"])
                            log["split"].append({"net": n, "layer": t["layers"][0], "at": list(e)})
                            changed = True
                            break
                    if changed:
                        break
                if changed:
                    break
    for n in nets:                                       # duplicates
        items = [i for i in L.net_items(board, n) if i["kind"] == "track" and _near(i, places)]
        for ti, t in enumerate(items):
            for oi, o in enumerate(items):
                if o is t or o.get("gone") or o["layers"] != t["layers"] or o["w"] < t["w"]:
                    continue
                seg = LineString([o["a"], o["b"]])
                if seg.distance(Point(*t["a"])) > tol or seg.distance(Point(*t["b"])) > tol:
                    continue
                same = math.dist(t["a"], t["b"]) >= math.dist(o["a"], o["b"]) - tol    # the same segment twice
                if not same or o["w"] > t["w"] or oi < ti:          # keep the wider one, else the one listed first
                    log["removed"].append({**describe(board, t["obj"]), "why": "a track lying on another"})
                    remove(board, t["obj"])
                    t["gone"] = True
                    break
    while True:
        gone = 0
        for n in nets:
            items = L.net_items(board, n)
            for it in items:
                if it.get("gone"):
                    continue
                if it["kind"] == "via":
                    if min(math.dist(it["xy"], q) for q in places) > PRUNE_MM:
                        continue
                    layers = {o["layers"][0] for o in items if o["kind"] == "track" and not o.get("gone") and
                              LineString([o["a"], o["b"]]).distance(Point(*it["xy"])) <= it["r"] + tol}
                    layers |= {l for o in items if o["kind"] == "pad" and not o.get("gone")
                               for l in o["layers"] if pad_poly(o["obj"], L.LID[l]).distance(Point(*it["xy"])) <= tol}
                    if len(layers) < 2:
                        log["removed"].append({**describe(board, it["obj"]), "why": "a via joined on one layer or none"})
                        remove(board, it["obj"])
                        it["gone"] = True
                        gone += 1
                    continue
                if it["kind"] != "track" or not _near(it, places):
                    continue
                layer = it["layers"][0]
                for end in (it["a"], it["b"]):
                    ok = False
                    for o in items:
                        if o is it or o.get("gone") or layer not in o["layers"]:
                            continue
                        if o["kind"] == "pad":
                            ok = pad_poly(o["obj"], L.LID[layer]).distance(Point(*end)) <= tol
                        elif o["kind"] == "via":
                            ok = math.dist(o["xy"], end) <= o["r"] + tol
                        else:
                            ok = min(math.dist(o["a"], end), math.dist(o["b"], end)) <= tol
                        if ok:
                            break
                    if not ok:
                        log["removed"].append({**describe(board, it["obj"]), "why": why})
                        remove(board, it["obj"])
                        it["gone"] = True
                        gone += 1
                        break
        if not gone:
            return


def route(board, net, s_items, d_items, width, tpl, log, near=4.0, margins=(2.0, 4.0, 8.0, 16.0)):
    """The layout review's connect(), reduced: from any anchor of s_items to the nearest anchors of d_items."""
    s_pts, d_pts = L.anchors(s_items), L.anchors(d_items)
    S = np.array([(p[1], p[2]) for p in s_pts])
    D = np.array([(p[1], p[2]) for p in d_pts])
    dd = np.sqrt(((D[:, None, :] - S[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    d_pts = [p for p, k in zip(d_pts, dd <= dd.min() + near) if k]
    xs = [p[1] for p in s_pts + d_pts]
    ys = [p[2] for p in s_pts + d_pts]
    for m in margins:
        grid = L.Grid(board, min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)
        s_cells = {(p[0], *grid.ij(p[1], p[2])): (p[1], p[2]) for p in s_pts}
        d_cells = {}
        for p in d_pts:
            d_cells.setdefault((p[0], *grid.ij(p[1], p[2])), (p[1], p[2]))
        path = L.astar(grid, net, list(s_cells), list(d_cells), width=width)
        if path:
            break
    else:
        log["failed"].append({"net": net, "from": [i.get("name", i["kind"]) for i in s_items][:3]})
        return False
    segs, vias = L.path_to_items(grid, path, s_cells[path[0]], d_cells[path[-1]])
    for layer, a, b in segs:
        log["added"].append(describe(board, L.new_track(board, net, layer, a, b, width)))
    for x, y in vias:
        log["added"].append(describe(board, L.new_via(board, net, x, y, tpl)))
    log["routes"].append({"net": net, "from": [i.get("name", i["kind"]) for i in s_items][:3],
                          "length_mm": round(sum(math.dist(a, b) for _, a, b in segs), 2), "vias": len(vias),
                          "layers": sorted({s[0] for s in segs}), "margin_mm": m})
    return True


def drop_via(board, pad, net, tpl, log, width=0.4, reach=3.0):
    """A via to the plane for a pad: the nearest legal via site, joined to the pad by a short top-side track."""
    x, y = L.xy_of(pad.GetPosition())
    grid = L.Grid(board, x - reach, y - reach, x + reach, y + reach)
    track_ok, via_ok, _ = grid.maps(net, width)
    cand = np.argwhere(via_ok & track_ok["F.Cu"])
    name = f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
    path = None
    if len(cand):
        path = L.astar(grid, net, [("F.Cu", *grid.ij(x, y))], [("F.Cu", int(i), int(j)) for i, j in cand],
                       layers=["F.Cu"], width=width, allow_via=False, hweight=1.0)
    if not path:
        log["failed"].append({"net": net, "from": name, "to": "a via to the plane"})
        return False
    segs, _ = L.path_to_items(grid, path, (x, y), None)
    for layer, a, b in segs:
        log["added"].append(describe(board, L.new_track(board, net, layer, a, b, width)))
    vx, vy = grid.xy(path[-1][1], path[-1][2])
    log["added"].append(describe(board, L.new_via(board, net, vx, vy, tpl)))
    log["routes"].append({"net": net, "from": name, "to": "via to the plane", "via": [vx, vy],
                          "length_mm": round(sum(math.dist(a, b) for _, a, b in segs), 2)})
    return True


def snapshot(board, places, pad=4.0):
    xs, ys = [q[0] for q in places], [q[1] for q in places]
    box = (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    inside = lambda x, y: box[0] - 2 <= x <= box[2] + 2 and box[1] - 2 <= y <= box[3] + 2   # noqa: E731
    pads, tracks, vias = [], [], []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            x, y = L.xy_of(p.GetPosition())
            if inside(x, y) and p.IsOnLayer(pcbnew.F_Cu):
                pads.append((f"{fp.GetReference()}.{p.GetNumber()}", p.GetNetname(), list(pad_poly(p).exterior.coords)))
    for t in board.GetTracks():
        if L.is_via(t):
            x, y = L.xy_of(t.GetPosition())
            if inside(x, y):
                vias.append((t.GetNetname(), x, y))
        else:
            a, b = L.xy_of(t.GetStart()), L.xy_of(t.GetEnd())
            if inside(*a) or inside(*b):
                tracks.append((t.GetNetname(), board.GetLayerName(t.GetLayer()), a, b, mm(t.GetWidth())))
    return {"box": box, "pads": pads, "tracks": tracks, "vias": vias}


def draw(before, after, nets, path, log):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as Patch
    colors = {"GND": "#3b6fb6", "BUCK_SW": "#8e44ad"}
    palette = ["#c0392b", "#e67e22", "#16a085", "#7f6000"]
    for k, n in enumerate(nets):
        colors[n] = palette[k % len(palette)]
    style = {"F.Cu": "-", "In2.Cu": "--", "B.Cu": ":", "In1.Cu": "-."}
    box = [min(before["box"][0], after["box"][0]), min(before["box"][1], after["box"][1]),
           max(before["box"][2], after["box"][2]), max(before["box"][3], after["box"][3])]
    fig, axs = plt.subplots(1, 2, figsize=(12, 6.4), sharex=True, sharey=True)
    for ax, snap, title in ((axs[0], before, "before: " + log["board"]), (axs[1], after, "after the move, rerouted")):
        for name, net, pts in snap["pads"]:
            ax.add_patch(Patch(pts, closed=True, fc=colors.get(net, "#bbbbbb"), ec="black", lw=0.4, alpha=0.55))
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if net in colors:
                ax.text(cx, cy, name, fontsize=6, ha="center", va="center", clip_on=True)
        for net, layer, a, b, w in snap["tracks"]:
            ax.plot([a[0], b[0]], [a[1], b[1]], style.get(layer, "-"), color=colors.get(net, "#999999"),
                    lw=max(0.6, w * 4), alpha=0.9 if net in colors else 0.35, solid_capstyle="round")
        for net, x, y in snap["vias"]:
            ax.plot(x, y, "o", ms=4, mfc="white", mec=colors.get(net, "#999999"), mew=1.2)
        ax.set_title(title, fontsize=10)
        ax.set_xlim(box[0], box[2])
        ax.set_ylim(box[3], box[1])
        ax.set_aspect("equal")
        ax.set_xlabel("x, mm")
    axs[0].set_ylabel("y, mm")
    handles = [plt.Line2D([], [], color=c, lw=2, label=n) for n, c in colors.items()]
    handles += [plt.Line2D([], [], color="black", ls=st, lw=1, label=l) for l, st in style.items() if l != "In1.Cu"]
    fig.legend(handles=handles, loc="lower center", ncol=len(handles), fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=150)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("board")
    ap.add_argument("moves")
    ap.add_argument("out")
    ap.add_argument("--json")
    ap.add_argument("--to", action="append", default=[], metavar="PAD=PAD",
                    help="route this moved pad straight to that pad, e.g. C4.1=L1.2 (repeatable)")
    ap.add_argument("--png", help="draw the copper around the moved parts, before and after")
    ap.add_argument("--width", type=float, default=0.4, help="width of new tracks of signal and supply nets, mm")
    a = ap.parse_args()
    board = pcbnew.LoadBoard(a.board)
    moves = json.load(open(a.moves))
    to = dict(t.split("=", 1) for t in a.to)
    places = []
    for r, m in moves.items():
        places += [L.xy_of(board.FindFootprintByReference(r).GetPosition()), (float(m["x"]), float(m["y"]))]
    new_xy = [(float(m["x"]), float(m["y"])) for m in moves.values()]
    view = [q for q in places if min(math.dist(q, n) for n in new_xy) < 15.0]    # the picture: where the parts went
    view += [L.xy_of(L.pad_of(board, t).GetPosition()) for t in to.values()]     # and what they must be near
    before = snapshot(board, view) if a.png else None
    log = {"board": Path(a.board).name, "moves": moves, "to": to, "split": [], "removed": [], "added": [], "routes": [], "failed": [],
           "pieces_before": {}, "pieces_after": {}}
    tpl = next(t for t in board.GetTracks() if L.is_via(t) and round(mm(t.GetWidth(pcbnew.F_Cu)), 2) == 0.6
               and round(mm(t.GetDrillValue()), 2) == 0.3)
    planes = plane_nets(board)

    # pieces of each net touched by the move, before it (pads joined by tracks; pours not counted)
    nets = sorted({p.GetNetname() for r in moves for p in board.FindFootprintByReference(r).Pads()} - planes)
    orphans_before = set()
    for n in nets:
        groups = L.components(board, n)
        log["pieces_before"][n] = len([g for g in groups if any(i["kind"] == "pad" for i in g)])
        orphans_before |= {json.dumps(describe(board, i["obj"])) for g in groups
                           if not any(i["kind"] == "pad" for i in g) for i in g}

    for ref, m in moves.items():
        fp = board.FindFootprintByReference(ref)
        fp.SetOrientationDegrees(float(m["rot"]))
        fp.SetPosition(pcbnew.VECTOR2I(MM(float(m["x"])), MM(float(m["y"]))))
    moved = [(p, pad_poly(p)) for r in moves for p in board.FindFootprintByReference(r).Pads()]

    # 1. copper that no longer fits
    drop = []
    for t in list(board.GetTracks()):
        if L.is_via(t):
            c = Point(*L.xy_of(t.GetPosition()))
            r, hole = mm(t.GetWidth(pcbnew.F_Cu)) / 2, mm(t.GetDrillValue()) / 2
            for p, poly in moved:
                d = c.distance(poly)
                if (t.GetNetname() != p.GetNetname() and d < r + CLEAR) or d < hole + VIA_HOLE_GAP:
                    drop.append((t, f"via {'of another net ' if t.GetNetname() != p.GetNetname() else ''}"
                                    f"{d:.2f} mm from {p.GetParentFootprint().GetReference()}.{p.GetNumber()}"))
                    break
        elif t.GetLayer() == pcbnew.F_Cu:
            line = LineString([L.xy_of(t.GetStart()), L.xy_of(t.GetEnd())])
            w = mm(t.GetWidth()) / 2
            for p, poly in moved:
                if t.GetNetname() != p.GetNetname() and line.distance(poly) < w + CLEAR:
                    drop.append((t, f"track of another net {line.distance(poly) - w:.2f} mm from "
                                    f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}"))
                    break
    for t, why in drop:
        log["removed"].append({**describe(board, t), "why": why})
        remove(board, t)

    # 2. copper of the touched nets that connects nothing any more (and did before the move)
    for n in nets:
        for g in L.components(board, n):
            if not any(i["kind"] == "pad" for i in g):
                for i in g:
                    if json.dumps(describe(board, i["obj"])) in orphans_before:
                        continue
                    log["removed"].append({**describe(board, i["obj"]), "why": "left connecting no pad"})
                    remove(board, i["obj"])

    # 3. each moved pad: a via to its plane, or a track to its net's largest piece
    for p, _ in moved:
        n = p.GetNetname()
        if n in planes:
            drop_via(board, p, n, tpl, log, width=max(0.4, a.width))
            continue
        name = f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}"
        groups = L.components(board, n)
        mine = L.component_of(groups, obj_name=name)
        if name in to:
            if not any(i["kind"] == "pad" and i["name"] == to[name] for i in mine):
                target = [i for g in groups for i in g if i["kind"] == "pad" and i["name"] == to[name]]
                route(board, n, mine, target, a.width, tpl, log)
            continue
        others = [g for g in groups if g is not mine]
        if others:
            route(board, n, mine, max(others, key=len), a.width, tpl, log)

    # 4. any net still in more pieces than before
    for n in nets:
        for _ in range(10):
            groups = [g for g in L.components(board, n) if any(i["kind"] == "pad" for i in g)]
            if len(groups) <= log["pieces_before"][n]:
                break
            groups.sort(key=len)
            if not route(board, n, groups[0], groups[-1], a.width, tpl, log):
                break
        log["pieces_after"][n] = len([g for g in L.components(board, n) if any(i["kind"] == "pad" for i in g)])

    prune(board, nets, places, log, "a stub left with a free end")
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(a.out, board)
    if a.png:
        draw(before, snapshot(board, view), nets, a.png, log)
    log["summary"] = {"removed": len(log["removed"]), "added": len(log["added"]), "failed": len(log["failed"]),
                      "new_track_mm": round(sum(math.dist(i["start"], i["end"]) for i in log["added"]
                                                if i["kind"] == "track"), 2),
                      "new_vias": sum(i["kind"] == "via" for i in log["added"])}
    if a.json:
        Path(a.json).write_text(json.dumps(log, indent=1))
    print(json.dumps(log["summary"]), json.dumps(log["pieces_before"]), json.dumps(log["pieces_after"]))
    for r in log["routes"]:
        print("  route", r)
    for f in log["failed"]:
        print("  FAILED", f)
    return 1 if log["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
