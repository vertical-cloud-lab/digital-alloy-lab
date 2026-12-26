#!/usr/bin/env python3
"""Build round3.kicad_pcb: round 3's circuit (kicad/design.py + round3/circuit_a1.py) laid out on top of round 2's board.

    python3 build_round3.py [--stop-after-placement]

Reads round2/round2.kicad_pcb (never written), and writes round3.kicad_pcb, round3.kicad_pro, round3.kicad_dru and
out/build_log.json beside this script. Needs KiCad 9's pcbnew module, numpy, scipy and matplotlib.

What it does, in order:
  1. cuts and re-nets the few round 2 tracks and vias that round 3's re-netted pads would short or orphan (apply_edits below,
     each with its reason; every one is written to out/build_log.json);
  2. sets every pad's net and every part's value from the round 3 part list (9 pads and 1 value change);
  3. adds the 25 new footprints at the positions in PLACE, with the fields gen_pcb.py gives a fitted part;
  4. routes the new connections with the maze router in r3lib.py (route_all below), round 2's copper staying fixed.
     New copper of one gate channel stays 0.5 mm from the other channel's copper, channel B's gate outputs and ARM
     also from the inputs both channels share, the two ends of each new series resistor from each other, and new
     vias from other nets' test points (APART and TP_GAP in r3lib.py);
  5. gives every new GND pad a via to the In1 plane, refills the zones and saves.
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
STUDY, SC = HERE.parents[2], HERE.parents[3]
sys.path[:0] = [str(HERE), str(SC / "kicad"), str(STUDY / "round3")]

import numpy as np          # noqa: E402
import pcbnew               # noqa: E402
import design as D          # noqa: E402
import circuit_a1           # noqa: E402,F401  (edits D.PARTS in place)
import r3lib as L           # noqa: E402
from r3lib import V, MM, mm, xy_of  # noqa: E402

STOCK = Path("/usr/share/kicad/footprints")
OUT = HERE / "out"
T0 = time.time()

# ref: (x, y, rotation). 0603/0805: pad 1 is left at 0, right at 180, below at 90, above at -90.
PLACE = {
    # read-back resistors at the Pico's pins (the 10k pull-ups R51-R54 stay on the interlock side)
    "R73": (137.18, 28.60, 90), "R74": (141.20, 30.08, 0), "R75": (144.05, 28.60, 90), "R76": (134.85, 32.90, 90),
    # channel A's input resistor for IN1 (R77) at the source end of the run to U50; R78 is with channel B's parts
    "R77": (108.00, 42.90, 180),
    # 1 Mohm pull-ups of U50's inputs: on IN1_A and IN2_A at R77 and R78. There is no room at U50, and no via site north
    # of it: ETH_CS, ETH_MISO and ETH_RST on B.Cu and XY_Z and XY_STATUS on In2.Cu cross there (y = 24.6 to 29.0 mm).
    "R81": (107.175, 40.30, -90), "R82": (128.95, 38.70, 0),
    # channel B's interlock gate U60 with its input resistors and pull-ups, next to the optocouplers' outputs
    "R83": (118.23, 38.50, -90), "R79": (118.23, 41.80, 90), "U60": (121.40, 40.60, 0), "C73": (121.90, 38.00, 180),
    "R84": (125.40, 38.70, 180), "R80": (125.10, 40.60, 180), "R78": (128.90, 40.60, 0),
    # channel B's permit gate U58 and latch U61
    "U61": (104.35, 28.50, 0), "U58": (109.20, 28.50, 180), "C77": (105.20, 31.60, 180), "C74": (108.40, 31.60, 0),
    # channel B's output gate U59 with the two GATE_REQ resistors, east of TP16
    "R70": (94.30, 16.55, 90), "R71": (94.30, 19.65, -90), "U59": (97.80, 21.30, 0), "C75": (101.50, 21.30, 0),
    # the clamp's gate network on the laser island, next to Q1
    "D12": (87.20, 69.10, -90), "R72": (90.25, 70.70, -90), "C76": (90.25, 73.75, -90),
}

# The two gate channels. New copper of one stays 0.5 mm (copper to copper, same layer) from the other's, so that no new
# track or via is a neighbor of the other channel's pads or tracks.
CHANNEL_A = {"IN1_A", "IN2_A", "P1_OK", "PERMITS_OK", "PERMIT", "GREQ_A", "GATE_DRV", "DWELL_WIN", "GATE_FINAL", "OPTO_G_A",
             "NGATE"}
CHANNEL_B = {"IN1_B", "IN2_B", "P1_OK_B", "PERMITS_B", "PERMIT_B", "GREQ_B", "GATE_B", "OPTO_A_A", "NARM", "ARM_L",
             "CLAMP_G"}
L.APART.update({n: CHANNEL_A for n in CHANNEL_B})
L.APART.update({n: CHANNEL_B for n in CHANNEL_A})
SHARED = {"ARM", "BTN", "NFAULT", "P2_OK", "GATE_REQ"}          # inputs both channels read
for _n in ("GATE_B", "PERMIT_B", "PERMITS_B", "P1_OK_B"):       # channel B's gate outputs also stay clear of those
    L.APART[_n] = CHANNEL_A | SHARED
L.APART["ARM"] = CHANNEL_A | CHANNEL_B
# the two ends of each new series resistor: new copper of one end stays clear of the other end's, so that no via or
# track sits where a bridge would take the resistor out
for _a, _b in (("IN1", "IN1_RB"), ("IN2", "IN2_RB"), ("IN3", "IN3_RB"), ("IN4", "IN4_RB"), ("IN1", "IN1_A"),
               ("IN2", "IN2_A"), ("IN1", "IN1_B"), ("IN2", "IN2_B"), ("GATE_REQ", "GREQ_A"), ("GATE_REQ", "GREQ_B"),
               ("NARM", "CLAMP_G")):
    L.APART[_a] = set(L.APART.get(_a, ())) | {_b}
    L.APART[_b] = set(L.APART.get(_b, ())) | {_a}

LOG = {"edits": [], "pads_renetted": [], "values_changed": [], "parts_added": [], "routes": [], "failed": [],
       "new_vias": [], "new_tracks": []}


def say(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


# ------------------------------------------------------------------------------------------------ edits to round 2
def edit(kind, item, why, **more):
    LOG["edits"].append({"action": kind, **item, **more, "why": why})


def delete(board, t, why):
    edit("deleted", L.describe(board, t), why)
    board.RemoveNative(t)      # Remove() hands the item to Python, whose clean-up breaks BOARD.Tracks() in 9.0.8


def renet(board, t, new, why):
    edit("re-netted", L.describe(board, t), why, to=new)
    t.SetNet(board.FindNet(new))


def renet_component(board, old, pad_name, new, why):
    for it in L.component_of(L.components(board, old), obj_name=pad_name):
        if it["kind"] != "pad":
            renet(board, it["obj"], new, why)


def shorten(board, layer, a, b, keep_end, new_end, why):
    """Track a-b keeps its end `keep_end`; the other end moves to `new_end` (on the same line)."""
    t = L.find_track(board, layer, a, b)
    before = L.describe(board, t)
    if math.dist(xy_of(t.GetStart()), keep_end) < 0.003:
        t.SetEnd(V(*new_end))
    else:
        t.SetStart(V(*new_end))
    edit("shortened", before, why, now=[list(keep_end), list(new_end)])
    return t


def ensure_net(board, name):
    if board.FindNet(name) is None:
        board.Add(pcbnew.NETINFO_ITEM(board, name))
    return board.FindNet(name)


def apply_edits(board):
    """Cuts on round 2's copper. Every item touched here is listed in out/build_log.json."""
    for n in ("IN1_A", "IN2_A", "IN4_RB", "GREQ_A", "GATE_B"):
        ensure_net(board, n)
    T, VIA = (lambda layer, a, b: L.find_track(board, layer, a, b)), (lambda x, y: L.find_via(board, x, y))

    # --- IN1 at the Pico: A1.29 becomes IN1_RB, so IN1 can no longer land on that pad.
    why = "A1.29 is IN1_RB in round 3: this IN1 copper ended on the pad"
    delete(board, T("F.Cu", (135.465, 28.44), (135.465, 25.265)), why)
    delete(board, T("F.Cu", (135.465, 25.265), (135.39, 25.19)), why)
    delete(board, T("F.Cu", (135.39, 25.19), (135.39, 22.89)), why)
    delete(board, T("In2.Cu", (135.39, 25.19), (135.39, 22.89)), why + " (the stub to the via north of the pad)")
    delete(board, VIA(135.39, 22.89), why + " (0.40 mm from the pad, and no longer used)")
    # --- IN2 at the Pico
    why = "A1.31 is IN2_RB in round 3: this IN2 track ran from R52.2 onto the pad"
    delete(board, T("F.Cu", (140.545, 28.44), (140.545, 25.265)), why)
    delete(board, T("F.Cu", (140.545, 25.265), (140.47, 25.19)), why)
    # --- IN3 at the Pico
    delete(board, T("F.Cu", (143.01, 25.19), (143.01, 27.69)), "A1.32 is IN3_RB in round 3: this IN3 stub joined the pad to the IN3 via")
    # --- IN4 at the Pico: the In2 run from the IN4 junction to A1.34 becomes IN4_RB, cut 1.65 mm from the junction
    shorten(board, "In2.Cu", (134.73, 31.755), (141.8707, 24.6143), (141.8707, 24.6143), (135.9, 30.585),
            "A1.34 is IN4_RB in round 3: the run to the pad is cut from the IN4 junction and reused for IN4_RB")
    renet_component(board, "IN4", "A1.34", "IN4_RB", "copper between the cut and A1.34, reused for IN4_RB")
    # --- channel A's inputs: U50.1/U50.2 become IN1_A/IN2_A. The In2 runs from the optocouplers to U50 are kept and
    #     re-netted, and the 100k resistors R77/R78 go at their source ends (there is no room for them at U50).
    L.find_track(board, "In2.Cu", (102.8312, 45.1382), (114.7466, 45.1382))
    t = shorten(board, "In2.Cu", (102.8312, 45.1382), (114.7466, 45.1382), (102.8312, 45.1382), (107.3, 45.1382),
                "U50.1 is IN1_A in round 3: the IN1 run to U50 is split here for R77 (west part becomes IN1_A)")
    t2 = L.new_track(board, "IN1", "In2.Cu", (108.9, 45.1382), (114.7466, 45.1382), 0.2)
    edit("split", L.describe(board, t2), "east part of the split IN1 run (stays IN1)")
    renet_component(board, "IN1", "U50.1", "IN1_A", "the run from the split to U50.1, with its via and stub, reused for IN1_A")
    delete(board, T("In2.Cu", (121.9561, 47.3722), (123.73, 45.5983)),
           "U50.2 is IN2_A in round 3: this piece joined the IN2 via at U42.4 to the run to U50; R78 goes in its place")
    renet_component(board, "IN2", "U50.2", "IN2_A", "the run to U50.2, with its via and stub, reused for IN2_A")
    # --- GATE_REQ: U13.1 becomes GREQ_A behind R70
    why = "U13.1 is GREQ_A in round 3: this GATE_REQ track ran from TP16 to U13.1; R70 goes in between"
    delete(board, T("F.Cu", (92.1125, 17.3), (91.8108, 17.6017)), why)
    shorten(board, "F.Cu", (91.8108, 17.6017), (88.4585, 17.6017), (88.4585, 17.6017), (90.7, 17.6017), why)
    renet_component(board, "GATE_REQ", "U13.1", "GREQ_A", "track from U13.1 toward TP16, reused for GREQ_A")
    # --- ARM / GATE_B: R13.1 becomes GATE_B (U59's output), so the ARM branch to R13 is cut at the ARM via and reused
    why = "R13.1 is GATE_B in round 3: the ARM branch to R13 is cut from the ARM via"
    delete(board, T("In2.Cu", (86.633, 23.6961), (86.633, 23.2513)), why)
    delete(board, T("In2.Cu", (85.6444, 24.6847), (86.633, 23.6961)), why)
    shorten(board, "In2.Cu", (85.6444, 32.0574), (85.6444, 24.6847), (85.6444, 32.0574), (85.6444, 25.2),
            "the old ARM branch ended 0.34 mm from GATE_FINAL's via on In2; as GATE_B that would put channel B's output "
            "beside channel A's, so its end is pulled back 0.52 mm")
    renet_component(board, "ARM", "R13.1", "GATE_B", "the rest of the old ARM branch to R13.1, reused for GATE_B")
    # --- NARM / CLAMP_G: Q1.1 becomes CLAMP_G
    why = "Q1.1 is CLAMP_G in round 3: NARM ended on this pad (the via would be 0.105 mm from it)"
    delete(board, T("F.Cu", (92.5875, 72.685), (92.5875, 71.985)), why)
    delete(board, T("B.Cu", (92.5875, 72.685), (92.5875, 71.985)), why)
    delete(board, T("B.Cu", (91.2393, 74.0332), (92.5875, 72.685)), why)
    delete(board, VIA(92.5875, 71.985), why)


# ------------------------------------------------------------------------------------------------ parts and nets
def apply_netlist(board):
    parts = {p.ref: p for p in D.PARTS}
    for n in sorted(D.nets()):
        ensure_net(board, n)
    on_board = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for ref, fp in sorted(on_board.items()):
        p = parts.get(ref)
        if p is None:
            raise SystemExit(f"{ref} is on the board and not in the round 3 part list")
        if fp.GetValue() != p.value:
            LOG["values_changed"].append({"ref": ref, "from": fp.GetValue(), "to": p.value})
            fp.SetValue(p.value)
        for pad in fp.Pads():
            n = p.pins.get(pad.GetNumber())
            if n and pad.GetNetname() != n:
                LOG["pads_renetted"].append({"pad": f"{ref}.{pad.GetNumber()}", "from": pad.GetNetname(), "to": n})
                pad.SetNet(board.FindNet(n))
    for p in D.PARTS:
        if p.ref in on_board:
            continue
        if p.ref not in PLACE:
            raise SystemExit(f"no position for new part {p.ref}")
        lib, name = p.footprint.split(":", 1)
        fp = pcbnew.FootprintLoad(str(STOCK / f"{lib}.pretty"), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(p.ref)
        fp.SetValue(p.value)
        fp.Reference().SetTextSize(V(0.8, 0.8))
        fp.Reference().SetTextThickness(MM(0.12))
        fp.Value().SetVisible(False)
        for k, v in (("LCSC", p.lcsc), ("MPN", p.mpn)):
            if v:
                fp.SetField(k, v)
                fp.GetFieldByName(k).SetVisible(False)
        x, y, rot = PLACE[p.ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        for pad in fp.Pads():
            n = p.pins.get(pad.GetNumber())
            if n:
                pad.SetNet(board.FindNet(n))
        LOG["parts_added"].append({"ref": p.ref, "value": p.value, "footprint": p.footprint, "x": x, "y": y, "rot": rot,
                                   "domain": p.domain, "lcsc": p.lcsc,
                                   "pads": {pad.GetNumber(): [pad.GetNetname(), *xy_of(pad.GetPosition())] for pad in fp.Pads()}})


# ------------------------------------------------------------------------------------------------ routing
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
        d_items = max(others, key=len)          # the main body of the net, not another pad still waiting for it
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


def via_at(board, net, x, y, tpl, why):
    L.new_via(board, net, x, y, tpl)
    LOG["new_vias"].append({"net": net, "pos": [x, y], "for": why, "by": "hand"})
    return ("via", x, y)


def route_all(board, tpl):
    c = lambda net, src, dst=None, **k: connect(board, net, src, dst, tpl=tpl, **k)   # noqa: E731
    P = lambda layer, x, y: ("pt", layer, x, y)                                         # noqa: E731
    say("Pico end")
    c("IN1_RB", "R73.2", ["A1.29"])
    c("IN1", "R51.2", [P("In2.Cu", 135.39, 25.19)])
    c("IN1", "R73.1", ["R51.2"])
    c("IN2", "R74.1", ["R52.2"])
    c("IN2_RB", "R74.2", ["A1.31"])
    c("IN3", "R75.1", [("via", 143.01, 27.69)])
    c("IN3_RB", "R75.2", ["A1.32"])
    c("IN4", "R76.1", ["R54.2"])
    c("IN4_RB", "R76.2", [P("In2.Cu", 135.9, 30.585)])
    say("laser island")
    c("CLAMP_G", "C76.1", ["Q1.1"])
    c("CLAMP_G", "R72.2", ["C76.1"])
    vn = via_at(board, "NARM", 91.60, 71.40, tpl, "NARM comes up from the bottom layer here, clear of Q1's gate pad and "
                "0.57 mm from R72's CLAMP_G pad")
    wire(board, "NARM", "B.Cu", [(91.2393, 74.0332), (91.60, 73.6725), (91.60, 71.40)], 0.2)
    c("NARM", "R72.1", [vn], layers=["F.Cu"])
    c("CLAMP_G", "D12.2", ["R72.2"])
    c("NARM", "D12.1", ["R72.1"])
    c("GND_L", "C76.2", ["Q1.2"], width=0.3)
    say("R77, R81 and channel B's input gate")
    c("IN1_A", "R77.2", [P("In2.Cu", 107.3, 45.1382)])
    c("IN1", "R77.1", [P("In2.Cu", 108.9, 45.1382)])
    c("IN1_A", "R81.2", ["R77.2"])
    c("+3V3", "R81.1", width=0.4)
    c("IN1", "R79.1")
    c("IN1_B", "R79.2", ["R83.2"])
    c("IN1_B", "U60.1", ["R79.2"])
    c("IN2_B", "U60.2", ["R80.2"])
    c("IN2_B", "R84.2", ["R80.2"])
    c("+3V3", "U60.5", ["C73.1"], width=0.4)
    c("+3V3", "C73.1", width=0.4)
    c("+3V3", "R83.1", width=0.4)
    c("+3V3", "R84.1", width=0.4)
    c("+3V3", "R82.1", ["R84.1"], width=0.4, layers=["F.Cu"])
    c("IN2", "R80.1", ["R78.1"], layers=["F.Cu"])
    c("IN2_A", "R82.2", ["R78.2"], layers=["F.Cu"])
    c("IN2", "R78.1")
    c("IN2_A", "R78.2", [P("In2.Cu", 121.9561, 47.3722)])
    c("P1_OK_B", "U60.4", ["U58.1"])
    say("channel B's permit gate and latch")
    c("PERMITS_B", "U58.4", ["U61.6"])
    c("PERMITS_B", "U61.3", ["U61.6"])
    # +3V3 by hand: one spur from the 0.4 mm track at y = 36.99 up between the two parts, the capacitors on it
    xs = 106.775
    wire(board, "+3V3", "F.Cu", [(105.4875, 28.5), (xs, 28.5)], 0.4)
    wire(board, "+3V3", "F.Cu", [(108.0625, 28.5), (xs, 28.5)], 0.4)
    wire(board, "+3V3", "F.Cu", [(xs, 28.5), (xs, 31.6)], 0.4)
    wire(board, "+3V3", "F.Cu", [(105.975, 31.6), (xs, 31.6)], 0.4)
    wire(board, "+3V3", "F.Cu", [(107.625, 31.6), (xs, 31.6)], 0.4)
    wire(board, "+3V3", "F.Cu", [(xs, 31.6), (xs, 36.9876)], 0.4)
    # U59's +3V3 from C68 (U53's capacitor), east below C62 and north to C75, before the signals that must cross it
    c("+3V3", "U59.5", ["C75.1"], width=0.4)
    c("+3V3", "C75.1", [P("F.Cu", 100.725, 28.6)], width=0.4, layers=["F.Cu"])
    c("+3V3", P("F.Cu", 100.725, 28.6), ["C68.1"], width=0.4, layers=["F.Cu"])
    c("P2_OK", "U58.3")
    c("NFAULT", "U58.6")
    c("BTN", "U61.1")
    say("channel B's output gate")
    c("GATE_REQ", "R70.1", ["TP16.1"])
    c("GATE_REQ", "R71.1", ["R70.1"])
    c("GREQ_A", "R70.2", [P("F.Cu", 90.7, 17.6017)])
    c("GREQ_B", "R71.2", ["U59.1"])
    c("GATE_B", "U59.4", [P("In2.Cu", 85.6444, 25.2)])
    c("ARM", "U59.3")
    c("PERMIT_B", "U61.4", ["U59.6"])
    say("ground vias")
    for pad in ("C73.2", "U60.3", "C74.2", "U58.2", "C77.2", "U61.2", "C75.2", "U59.2"):
        drop_via(board, pad, "GND", tpl)


def place_references(board):
    """Move each new part's reference text to a spot on the silkscreen where no pad opening clips it."""
    def box(bb, m=0.0):
        return (mm(bb.GetLeft()) - m, mm(bb.GetTop()) - m, mm(bb.GetRight()) + m, mm(bb.GetBottom()) + m)

    def hit(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    new = {p["ref"] for p in LOG["parts_added"]}
    pads, bodies, texts = [], {}, {}
    for fp in board.GetFootprints():
        pads += [box(pad.GetBoundingBox(), 0.12) for pad in fp.Pads() if pad.IsOnLayer(fp.GetLayer())]
        cy = fp.GetCourtyard(fp.GetLayer()).BBox()
        if cy.GetWidth() > 0 and fp.GetLayer() == pcbnew.F_Cu:
            bodies[fp.GetReference()] = box(cy)
        if fp.GetLayer() == pcbnew.F_Cu and fp.Reference().IsVisible() and fp.GetReference() not in new:
            texts[fp.GetReference()] = box(fp.Reference().GetBoundingBox(), 0.05)
    for t in board.GetTracks():
        if L.is_via(t) and not t.IsTented(pcbnew.F_Mask):
            x, y = xy_of(t.GetPosition())
            pads.append((x - 0.42, y - 0.42, x + 0.42, y + 0.42))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            texts[f"drawing {len(texts)}"] = box(d.GetBoundingBox(), 0.05)
    moved, kept = [], []
    for ref in sorted(new):
        fp = board.FindFootprintByReference(ref)
        txt = fp.Reference()
        x0, y0, x1, y1 = bodies[ref]
        cx, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        found = None
        tries = [(0.8, e) for e in (0.0, 0.3, 0.6, 1.0, 1.5, 2.0, 2.6)] + [(0.6, e) for e in (0.0, 0.3, 0.6, 1.0, 1.5, 2.0, 2.6, 3.2, 4.0)]
        for size, extra in tries:
            txt.SetTextSize(V(size, size))
            txt.SetTextThickness(MM(0.12 if size == 0.8 else 0.1))
            for (dx, dy, ang) in ((0, -1, 0), (0, 1, 0), (-1, 0, 90), (1, 0, 90), (-1, 0, 0), (1, 0, 0), (0, -1, 90), (0, 1, 90),
                                  (-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, 1, 0)):
                txt.SetTextAngleDegrees(ang)
                txt.SetPosition(V(cx, cy_))
                bb = box(txt.GetBoundingBox())
                w, h = bb[2] - bb[0], bb[3] - bb[1]
                px = cx + dx * ((x1 - x0) / 2 + w / 2 + 0.05 + extra)
                py = cy_ + dy * ((y1 - y0) / 2 + h / 2 + 0.05 + extra)
                txt.SetPosition(V(px, py))
                bb = box(txt.GetBoundingBox(), 0.03)
                if any(hit(bb, q) for q in pads) or any(hit(bb, q) for r, q in bodies.items() if r != ref) or \
                        any(hit(bb, q) for q in texts.values()):
                    continue
                found = (round(px, 3), round(py, 3), ang)
                break
            if found:
                break
        if found:
            texts[ref] = box(txt.GetBoundingBox(), 0.05)
            moved.append(ref)
        else:
            txt.SetTextSize(V(0.8, 0.8))
            txt.SetTextThickness(MM(0.12))
            txt.SetTextAngleDegrees(fp.GetOrientationDegrees() % 180)
            txt.SetPosition(V(cx, y0 - 0.7))
            kept.append(ref)
    LOG["reference_texts"] = {"placed_clear_of_pads": moved, "no_clear_spot_found": kept}
    say(f"   reference texts: {len(moved)} placed clear of pads and parts, {len(kept)} without a clear spot: {kept}")


def main():
    work = Path(tempfile.mkdtemp(prefix="r3build_"))
    for ext in ("kicad_pcb", "kicad_pro", "kicad_dru"):
        shutil.copy(STUDY / "round2" / f"round2.{ext}", work / f"round3.{ext}")
    board = pcbnew.LoadBoard(str(work / "round3.kicad_pcb"))
    tpl = next(t for t in board.GetTracks() if L.is_via(t) and not t.IsLocked() and abs(mm(t.GetWidth(pcbnew.F_Cu)) - 0.6) < 1e-6
               and abs(mm(t.GetDrillValue()) - 0.3) < 1e-6)
    say("edits to round 2's copper")
    apply_edits(board)
    say("netlist")
    apply_netlist(board)
    say(f"   {len(LOG['pads_renetted'])} pads re-netted, {len(LOG['values_changed'])} value(s) changed, {len(LOG['parts_added'])} parts added")
    if "--stop-after-placement" not in sys.argv:
        route_all(board, tpl)
    for net in sorted({r["net"] for r in LOG["routes"]} | {e["to"] for e in LOG["edits"] if "to" in e}):
        if net not in ("GND", "GND_L"):
            n = len(L.components(board, net))
            if n != 1:
                say(f"   NOT CONNECTED: {net} is in {n} pieces")
                LOG["failed"].append({"net": net, "pieces": n})
    say("reference texts")
    place_references(board)
    say("zone fill")
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    OUT.mkdir(exist_ok=True)
    pcbnew.SaveBoard(str(HERE / "round3.kicad_pcb"), board)
    for ext in ("kicad_pro", "kicad_dru"):
        shutil.copy(STUDY / "round2" / f"round2.{ext}", HERE / f"round3.{ext}")
    for junk in HERE.glob("round3.kicad_prl"):
        junk.unlink()
    (OUT / "build_log.json").write_text(json.dumps(LOG, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    say(f"saved: {len(LOG['edits'])} edits to round 2 items, {len(LOG['new_tracks'])} new track segments, "
        f"{len(LOG['new_vias'])} new vias, {len(LOG['failed'])} failed route(s)")
    for f in LOG["failed"]:
        say("   FAILED:", f)


if __name__ == "__main__":
    main()
