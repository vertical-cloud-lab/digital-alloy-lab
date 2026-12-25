#!/usr/bin/env python3
"""Build round 4's board: the placement review's round2b_no1 board with every agreed fix of issue 551's round 4 list.

    python3 layout/build_round4.py [--no-silk]

Reads  review/placement/out/fix_no1/round2b_no1/round2b_no1.kicad_pcb (never written), ../design.py (round 4's part
       list) and ../out/symbol_paths.json (written by ../gen_sch.py).
Writes ../scan-controller.kicad_pcb and build_log.json beside this script.
Needs KiCad 9's pcbnew module, numpy, scipy and matplotlib (the maze router is the layout review's r3lib.py).

What it does, in order (the numbers are the items of the round 4 request):
  1, 2. every footprint's value, LCSC number and maker's part number are set from design.py: U50 is C2859595, U20 and
        U21 are the 6N137S-TA1-L, Q2 is a BSS138P, R8 and R9 are 4.7 kohm. No pad, track or via moves for these.
  3.    C79, a 0603 footprint marked "do not populate", goes across GATE_OUT and GND_L 3 mm from J3 pin 1.
  5.    XY_SYNC's top-layer track dips away from MH4's pad, the four mounting pads get a 0.5 mm clearance override (so
        KiCad's own rule check holds every other net's copper that far away on every layer), and the outer layers'
        pours get a round cutout 1.0 mm outside each mounting pad.
  4.    silkscreen: silk.py (every reference at 1.0 mm by 0.15 mm where it fits, test point signal names, connector
        pin numbers and names, "5 V max", RESET), with no two texts overlapping.
  6.    if design.RESET_INPUT is true: RESET as a fifth isolated 24 V input on J4 pin 6 (reset_input.py).
  -     no solder paste on the pads of the parts that are not fitted (adversarial pass 2, finding A1).
Then the pours are refilled and the board is saved.
"""
import json
import math
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
R4 = HERE.parent
STUDY = R4.parent
sys.path[:0] = [str(HERE), str(R4), str(STUDY / "review" / "layout" / "round3-layout")]

import numpy as np          # noqa: E402
import pcbnew               # noqa: E402
import design as D          # noqa: E402
import r3lib as L           # noqa: E402
from r3lib import V, MM, mm, xy_of  # noqa: E402

START = STUDY / "review" / "placement" / "out" / "fix_no1" / "round2b_no1" / "round2b_no1.kicad_pcb"
STOCK = Path("/usr/share/kicad/footprints")
PROJECT = "scan-controller"
T0 = time.time()

# ref: (x, y, rotation). 0603: pad 1 is left at 0, right at 180, below at 90, above at -90.
PLACE = {
    # beside the top-layer GATE_OUT track that runs from J3 pin 1 up to TP44 and D11: 3 mm from pin 1's pad, between
    # R35 and TP44, clear of every courtyard. (Not between D11 and D10: TP43's name needs that spot, see silk.py.)
    "C79": (88.50, 89.90, 180),
}

MH_CLEARANCE = 0.5        # mm: clearance override on the mounting pads (all layers, every other net)
MH_POUR_GAP = 1.0         # mm: pad edge to the pour on the outer layers (a round cutout in each pour)
MH_TRACK_GAP = 1.0        # mm: pad edge to XY_SYNC's track edge at MH4, at least

LOG = {"start_board": str(START.relative_to(STUDY)), "fields_changed": [], "parts_added": [], "edits": [], "routes": [],
       "failed": [], "new_vias": [], "new_tracks": [], "mounting_pads": {}, "silkscreen": {}}


def say(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


# ------------------------------------------------------------------------------------------------ parts and fields
def apply_fields(board):
    """Value, LCSC and MPN of every footprint from design.py; DNP and BOM flags as gen_pcb.py sets them."""
    parts = {p.ref: p for p in D.PARTS}
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        p = parts.get(ref)
        if p is None:
            raise SystemExit(f"{ref} is on the board and not in round 4's part list")
        if fp.GetValue() != p.value:
            LOG["fields_changed"].append({"ref": ref, "field": "Value", "from": fp.GetValue(), "to": p.value})
            fp.SetValue(p.value)
        for k, v in (("LCSC", p.lcsc), ("MPN", p.mpn)):
            old = fp.GetFieldByName(k).GetText() if fp.HasFieldByName(k) else ""
            if v and old != v:
                LOG["fields_changed"].append({"ref": ref, "field": k, "from": old, "to": v})
                fp.SetField(k, v)
                fp.GetFieldByName(k).SetVisible(False)
        lib, name = p.footprint.split(":", 1)
        if str(fp.GetFPID().GetLibItemName()) != name:
            raise SystemExit(f"{ref}: the board has footprint {fp.GetFPID().GetLibItemName()}, design.py asks for {name}")
        if bool(p.dnp) != fp.IsDNP():
            raise SystemExit(f"{ref}: DNP differs between the board and design.py")


def ensure_net(board, name):
    """The board's net of this name; a net that round 4 adds is created."""
    net = board.FindNet(name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        LOG.setdefault("nets_added", []).append(name)
    return net


def add_parts(board):
    sym_paths = json.loads((R4 / "out" / "symbol_paths.json").read_text())
    on_board = {fp.GetReference() for fp in board.GetFootprints()}
    for p in D.PARTS:
        if p.ref in on_board:
            continue
        if p.ref not in PLACE:
            raise SystemExit(f"no position for new part {p.ref}")
        lib, name = p.footprint.split(":", 1)
        path = R4 / "lib" / f"{lib}.pretty" if lib == "scan_controller" else STOCK / f"{lib}.pretty"
        fp = pcbnew.FootprintLoad(str(path), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(p.ref)
        sp = sym_paths[p.ref]
        fp.SetPath(pcbnew.KIID_PATH(sp["path"]))
        fp.SetSheetfile(sp["sheetfile"])
        fp.SetSheetname(sp["sheetname"])
        fp.SetValue(p.value)
        fp.Reference().SetTextSize(V(0.8, 0.8))
        fp.Reference().SetTextThickness(MM(0.12))
        fp.Value().SetVisible(False)
        for k, v in (("LCSC", p.lcsc), ("MPN", p.mpn)):
            if v:
                fp.SetField(k, v)
                fp.GetFieldByName(k).SetVisible(False)
        if p.dnp:
            fp.SetDNP(True)
            fp.SetExcludedFromPosFiles(True)
            fp.SetExcludedFromBOM(True)
        x, y, rot = PLACE[p.ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        for pad in fp.Pads():
            n = p.pins.get(pad.GetNumber())
            if n:
                pad.SetNet(ensure_net(board, n))
        LOG["parts_added"].append({"ref": p.ref, "value": p.value, "footprint": p.footprint, "x": x, "y": y, "rot": rot,
                                   "domain": p.domain, "dnp": bool(p.dnp),
                                   "pads": {pad.GetNumber(): [pad.GetNetname(), *xy_of(pad.GetPosition())] for pad in fp.Pads()}})


# ------------------------------------------------------------------------------------------------ routing
# resolve(), connect(), drop_via() and wire() are the layout review's (review/layout/round3-layout/build_round3.py),
# copied because that script cannot be imported without building round 3.
def resolve(board, spec):
    if isinstance(spec, str):
        pad = L.pad_of(board, spec)
        return {"kind": "pad", "name": spec, "xy": xy_of(pad.GetPosition()),
                "layers": [l for l in L.ALL_CU if pad.IsOnLayer(L.LID[l])], "obj": pad}
    if spec[0] == "via":
        v = L.find_via(board, spec[1], spec[2])
        return {"kind": "via", "xy": xy_of(v.GetPosition()), "layers": L.ALL_CU, "r": 0.3, "obj": v}
    if spec[0] == "pt":
        return {"kind": "pad", "name": str(spec), "xy": (spec[2], spec[3]), "layers": [spec[1]], "obj": None}
    raise SystemExit(f"bad anchor {spec}")


def connect(board, net, src, dst=None, width=0.2, layers=None, via_cost=60.0, near=4.0, margins=(2.0, 4.0, 8.0), tpl=None):
    """Route `net` from the anchor `src` to `dst` (a list of anchors), or to the net's largest other piece when dst is None."""
    layers = layers or L.LAYERS
    s_item = resolve(board, src)
    s_pts = L.anchors([s_item])
    if dst is None:
        groups = L.components(board, net)
        mine = None
        for g in groups:
            for it in g:
                if it["kind"] == s_item["kind"] and math.dist(it["xy"], s_item["xy"]) < 0.003 and \
                        (it["kind"] != "pad" or it["name"] == s_item["name"]):
                    mine = g
        if mine is None:
            raise SystemExit(f"{net}: {src} is not on this net")
        others = [g for g in groups if g is not mine]
        if not others:
            say(f"   {net}: {src} is already connected to the whole net")
            return True
        d_items = max(others, key=len)
    else:
        d_items = [resolve(board, d) for d in dst]
    d_pts = L.anchors(d_items)
    S = np.array([(p[1], p[2]) for p in s_pts])
    Dm = np.array([(p[1], p[2]) for p in d_pts])
    dd = np.sqrt(((Dm[:, None, :] - S[None, :, :]) ** 2).sum(axis=2)).min(axis=1)
    keep = dd <= dd.min() + near
    d_pts = [p for p, k in zip(d_pts, keep) if k]
    xs = [p[1] for p in s_pts + d_pts]
    ys = [p[2] for p in s_pts + d_pts]
    path = None
    for m in margins:
        grid = L.Grid(board, min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)
        s_cells = {(p[0], *grid.ij(p[1], p[2])): (p[1], p[2]) for p in s_pts}
        d_cells = {}
        for p in d_pts:
            d_cells.setdefault((p[0], *grid.ij(p[1], p[2])), (p[1], p[2]))
        path = L.astar(grid, net, list(s_cells), list(d_cells), layers=layers, width=width, via_cost=via_cost)
        if path:
            break
    if not path:
        say(f"   FAILED {net}: {src} -> {dst or 'rest of net'}")
        LOG["failed"].append({"net": net, "from": str(src), "to": str(dst or "rest of net")})
        return False
    a_xy = s_cells[path[0]]
    b_xy = d_cells[path[-1]]
    segs, vias = L.path_to_items(grid, path, a_xy, b_xy)
    length = 0.0
    for (layer, a, b) in segs:
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width})
        length += math.dist(a, b)
    for (x, y) in vias:
        L.new_via(board, net, x, y, tpl)
        LOG["new_vias"].append({"net": net, "pos": [x, y], "for": f"{src}"})
    LOG["routes"].append({"net": net, "from": str(src), "to": str(dst or "rest of net"), "length_mm": round(length, 2),
                          "vias": len(vias), "layers": sorted({s[0] for s in segs}), "width": width})
    say(f"   {net}: {src} -> {dst or 'net'}: {length:.1f} mm, {len(vias)} via(s), {sorted({s[0] for s in segs})}")
    return True


def drop_via(board, pad_name, net, tpl, width=0.3, reach=3.0):
    """A via to the plane for a ground pad: the nearest legal via site, joined to the pad by a short top-side track."""
    pad = L.pad_of(board, pad_name)
    x, y = xy_of(pad.GetPosition())
    grid = L.Grid(board, x - reach, y - reach, x + reach, y + reach)
    track_ok, via_ok, _ = grid.maps(net, width)
    cand = np.argwhere(via_ok & track_ok["F.Cu"])
    if not len(cand):
        LOG["failed"].append({"net": net, "from": pad_name, "to": "a via to the plane"})
        return False
    path = L.astar(grid, net, [("F.Cu", *grid.ij(x, y))], [("F.Cu", int(i), int(j)) for i, j in cand], layers=["F.Cu"],
                   width=width, allow_via=False, hweight=1.0)
    if not path:
        say(f"   FAILED via for {pad_name}")
        LOG["failed"].append({"net": net, "from": pad_name, "to": "a via to the plane"})
        return False
    segs, _ = L.path_to_items(grid, path, (x, y), None)
    for (layer, a, b) in segs:
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width})
    vx, vy = grid.xy(path[-1][1], path[-1][2])
    L.new_via(board, net, vx, vy, tpl)
    LOG["new_vias"].append({"net": net, "pos": [vx, vy], "for": pad_name})
    say(f"   {net}: {pad_name} -> via at ({vx}, {vy}), {sum(math.dist(a, b) for _, a, b in segs):.2f} mm")
    return True


def wire(board, net, layer, pts, width):
    """A hand-placed track through the points `pts`."""
    for a, b in zip(pts, pts[1:]):
        L.new_track(board, net, layer, a, b, width)
        LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a), "end": list(b), "width": width, "by": "hand"})
    LOG["routes"].append({"net": net, "from": str(pts[0]), "to": str(pts[-1]), "by": "hand", "layers": [layer], "width": width,
                          "length_mm": round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), 2), "vias": 0})


def route_c79(board, tpl):
    connect(board, "GATE_OUT", "C79.1", tpl=tpl, layers=["F.Cu"])
    drop_via(board, "C79.2", "GND_L", tpl)


# ------------------------------------------------------------------------------------------------ item 5
def mounting_pads(board):
    """XY_SYNC away from MH4, a clearance override on every mounting pad, and round cutouts in the outer pours."""
    # --- XY_SYNC: one straight top-layer track at y = 8.627 passes 0.327 mm below MH4's pad. It dips to y = 9.4.
    cx, cy, r_pad = 106.0, 5.0, 3.2
    old = L.find_track(board, "F.Cu", (65.723, 8.627), (134.647432, 8.627), net="XY_SYNC")
    a, b = xy_of(old.GetStart()), xy_of(old.GetEnd())
    if a[0] > b[0]:
        a, b = b, a
    w = round(mm(old.GetWidth()), 4)
    dip, y0 = 9.4, a[1]
    pts = [a, (102.9, y0), (102.9 + (dip - y0), dip), (109.1 - (dip - y0), dip), (109.1, y0), b]
    gap = min(L.pt_seg((cx, cy), p, q) for p, q in zip(pts, pts[1:])) - r_pad - w / 2
    if gap < MH_TRACK_GAP:
        raise SystemExit(f"XY_SYNC's new path is {gap:.3f} mm from MH4's pad")
    LOG["edits"].append({"action": "deleted", **L.describe(board, old),
                         "why": "XY_SYNC ran 0.327 mm from MH4's pad (layout review, finding 11); replaced by the path below"})
    board.RemoveNative(old)
    wire(board, "XY_SYNC", "F.Cu", pts, w)
    LOG["mounting_pads"]["XY_SYNC_to_MH4_pad_mm"] = round(gap, 3)
    say(f"   XY_SYNC: new path past MH4, {gap:.3f} mm from the pad (was 0.327)")
    # --- the pads' clearance override: KiCad's zone filler and its rule check both use it, on every layer
    holes = []
    for fp in board.GetFootprints():
        if fp.GetReference().startswith("MH"):
            for pad in fp.Pads():
                pad.SetLocalClearance(MM(MH_CLEARANCE))
            holes.append((fp.GetReference(), *xy_of(fp.GetPosition()),
                          max(mm(p.GetSize().x) for p in fp.Pads()) / 2))
    # --- outer layers: a round cutout in each pour, MH_POUR_GAP outside the pad
    cut = []
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        layers = [board.GetLayerName(l) for l in z.GetLayerSet().Seq()]
        if not set(layers) & {"F.Cu", "B.Cu"}:
            continue
        for ref, x, y, r in holes:
            R_ = r + MH_POUR_GAP
            circle = pcbnew.SHAPE_POLY_SET()
            circle.NewOutline()
            n = 96
            for k in range(n):
                # the polygon's flats touch the circle from outside, so the gap is never under MH_POUR_GAP
                rr = R_ / math.cos(math.pi / n)
                circle.Append(MM(x + rr * math.cos(2 * math.pi * k / n)), MM(y + rr * math.sin(2 * math.pi * k / n)))
            probe = pcbnew.SHAPE_POLY_SET(z.Outline())
            probe.BooleanIntersection(circle)
            if probe.Area() <= 0:
                continue
            z.Outline().BooleanSubtract(circle)
            z.SetNeedRefill(True)
            cut.append({"zone": z.GetNetname(), "layers": layers, "at": ref, "cutout_diameter_mm": round(2 * R_, 3)})
        z.HatchBorder()
    LOG["mounting_pads"].update({"clearance_override_mm": MH_CLEARANCE, "outer_pour_gap_mm": MH_POUR_GAP, "pour_cutouts": cut})
    say(f"   mounting pads: {MH_CLEARANCE} mm clearance override on {len(holes)} footprints, {len(cut)} pour cutouts")


# ------------------------------------------------------------------------------------------------ pass 2, A1
def no_paste_on_unfitted(board):
    """No solder paste on the pads of the parts that are not fitted (adversarial pass 2, finding A1).

    JLCPCB cuts its stencil from the paste layer whatever the BOM says, so an empty footprint's pads reflow into solder
    bumps; at C79 a smeared print could join GATE_OUT to GND_L beside J3 pin 1. Copper and mask stay as they are, so a
    part can still be fitted by hand later."""
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        if not fp.IsDNP():
            continue
        n = 0
        for pad in fp.Pads():
            ls = pad.GetLayerSet()
            if ls.Contains(pcbnew.F_Paste) or ls.Contains(pcbnew.B_Paste):
                ls.RemoveLayer(pcbnew.F_Paste)
                ls.RemoveLayer(pcbnew.B_Paste)
                pad.SetLayerSet(ls)
                n += 1
        if n:
            LOG.setdefault("paste_removed", []).append({"ref": fp.GetReference(), "pads": n})


# ------------------------------------------------------------------------------------------------ main
def main():
    work = Path(tempfile.mkdtemp(prefix="r4build_"))
    shutil.copy(START, work / f"{PROJECT}.kicad_pcb")
    for ext in ("kicad_pro", "kicad_dru"):
        shutil.copy(R4 / f"{PROJECT}.{ext}", work / f"{PROJECT}.{ext}")
    board = pcbnew.LoadBoard(str(work / f"{PROJECT}.kicad_pcb"))
    tpl = next(t for t in board.GetTracks() if L.is_via(t) and not t.IsLocked() and abs(mm(t.GetWidth(pcbnew.F_Cu)) - 0.6) < 1e-6
               and abs(mm(t.GetDrillValue()) - 0.3) < 1e-6)
    reset = bool(getattr(D, "RESET_INPUT", False))
    LOG["reset_input"] = reset
    if reset:
        import reset_input
        say("item 6: J4 with six pins, R41 to R44 with their pins, J9 removed")
        reset_input.swap_parts(board, LOG, say, tpl, ensure_net, {p.ref: p for p in D.PARTS})
        PLACE.update(reset_input.PLACE)
    say("items 1 and 2: values and part numbers")
    apply_fields(board)
    say("item 3: C79" + (", and item 6's new parts" if reset else ""))
    add_parts(board)
    route_c79(board, tpl)
    say("item 5: mounting pads")
    mounting_pads(board)
    say("pass 2, A1: no paste on the pads of unfitted parts")
    no_paste_on_unfitted(board)
    if reset:
        say("item 6: RESET as a fifth isolated input")
        reset_input.route(board, LOG, say, tpl, connect, drop_via, wire)
    for net in sorted({r["net"] for r in LOG["routes"]}):
        if net not in ("GND", "GND_L", "GND_H", "0V_F"):
            n = len(L.components(board, net))
            if n != 1:
                say(f"   NOT CONNECTED: {net} is in {n} pieces")
                LOG["failed"].append({"net": net, "pieces": n})
    say("zone fill")
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    if "--no-silk" not in sys.argv:
        import silk
        say("item 4: silkscreen")
        LOG["silkscreen"] = silk.apply(board, say)
    pcbnew.SaveBoard(str(R4 / f"{PROJECT}.kicad_pcb"), board)
    for junk in R4.glob(f"{PROJECT}.kicad_prl"):
        junk.unlink()
    (HERE / "build_log.json").write_text(json.dumps(LOG, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    say(f"saved: {len(LOG['fields_changed'])} field changes, {len(LOG['parts_added'])} part(s) added, "
        f"{len(LOG['new_tracks'])} new track segments, {len(LOG['new_vias'])} new vias, {len(LOG['failed'])} failed route(s)")
    for f in LOG["failed"]:
        say("   FAILED:", f)
    return 1 if LOG["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
