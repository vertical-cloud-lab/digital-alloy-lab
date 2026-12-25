"""Round 4, item 6: RESET as a fifth isolated 24 V input (whole-machine review, S4; review/system/7-changes.md).

Used by build_round4.py when design.RESET_INPUT is true. Nothing here moves an isolation barrier: the new
optocoupler U45 sits across barrier B3 (FIELD | LOGIC) the way U41 to U44 sit across the horizontal one, with its
LED pads 0.4 mm inside the FIELD island and its transistor pads 0.4 mm inside LOGIC, 4.3 mm apart.

  swap_parts()   before the part list is checked against the board:
                 J4 becomes the 6-pin header, centered on the island where the 5-pin one was (pin 1 moves 1.905 mm
                 left, so its pads stay inside the island; with pin 1 kept, pin 6's pad would reach into B3);
                 R41 to R44, their vias and the lower ends of their inner-layer tracks move with their pins;
                 J9 (the header for a panel button, in parallel with SW2) and its stub are removed.
  PLACE          where the five new parts go: R45 above J4 pin 6, and C80, D55, D45 and U45 up the free right side
                 of the island.
  route()        the new FIELD copper (all on the top layer), U45's ground via, and BTN_RC from U45's collector to
                 the node SW2, R63 and C64 already share.
"""
import json
import math
from pathlib import Path

import pcbnew
import r3lib as L
from r3lib import V, MM, mm, xy_of

HERE = Path(__file__).resolve().parent
R4 = HERE.parent
STOCK = Path("/usr/share/kicad/footprints")

J4_SHIFT = -1.905          # mm: half a pitch, so six pins are centered where five were
J4_Y = 92.0
X6 = 120.88 + J4_SHIFT + 5 * 3.81      # 138.025: J4 pin 6, and R45 above it
B3_MID = 142.25

# ref: (x, y, rotation)
PLACE = {
    "R45": (X6, 86.75, 90),            # like R41 to R44: pad 1 (FIN5) toward the connector
    "C80": (135.20, 75.00, 180),       # pad 1 (FA5) toward the trunk at x = 138.025
    "D55": (135.20, 72.20, 180),       # cathode (pad 1, FA5) toward the trunk
    "D45": (137.20, 67.60, -90),       # cathode (pad 1, FL5) up, toward U45 pin 1
    "U45": (B3_MID, 63.00, 0),         # pins 1 and 2 (LED) in FIELD, pins 3 and 4 in LOGIC
}


def _pad(board, name):
    return xy_of(L.pad_of(board, name).GetPosition())


def swap_parts(board, LOG, say, tpl, ensure_net, parts):
    sym_paths = json.loads((R4 / "out" / "symbol_paths.json").read_text())
    # ---- J4: 5 pins -> 6 pins
    old = board.FindFootprintByReference("J4")
    p1 = xy_of(next(p for p in old.Pads() if p.GetNumber() == "1").GetPosition())
    if abs(p1[0] - 120.88) > 0.002 or abs(p1[1] - J4_Y) > 0.002:
        raise SystemExit(f"J4 pin 1 is at {p1}, not where this script expects it")
    like = {p.GetNumber(): (p.GetSize(), p.GetDrillSize()) for p in old.Pads()}
    lib, name = "Connector_Phoenix_MC", "PhoenixContact_MC_1,5_6-G-3.81_1x06_P3.81mm_Horizontal"
    new = pcbnew.FootprintLoad(str(STOCK / f"{lib}.pretty"), name)
    new.SetFPID(pcbnew.LIB_ID(lib, name))
    new.SetReference("J4")
    new.SetValue(old.GetValue())
    sp = sym_paths["J4"]
    new.SetPath(pcbnew.KIID_PATH(sp["path"]))
    new.SetSheetfile(sp["sheetfile"])
    new.SetSheetname(sp["sheetname"])
    new.Value().SetVisible(False)
    new.SetPosition(V(p1[0] + J4_SHIFT, J4_Y))
    new.SetOrientationDegrees(0)
    for pad in new.Pads():                       # round 2's pad and hole size (KEFA's drawing asks for 1.4 mm holes)
        size, drill = like["1" if pad.GetNumber() == "1" else "2"]
        pad.SetSize(size)
        pad.SetDrillSize(drill)
    board.RemoveNative(old)
    board.Add(new)
    for pad in new.Pads():
        pad.SetNet(ensure_net(board, parts["J4"].pins[pad.GetNumber()]))
    LOG["edits"].append({"action": "replaced", "ref": "J4", "from": "5-pin header, pin 1 at (120.88, 92.0)",
                         "to": f"6-pin header, pin 1 at ({p1[0] + J4_SHIFT:.3f}, {J4_Y})",
                         "why": "item 6: one more terminal, pin 6; centered so every pad stays inside the FIELD island"})
    say(f"   J4: 6-pin header, pins at x = {p1[0] + J4_SHIFT:.3f} to {p1[0] + J4_SHIFT + 19.05:.3f}")
    # ---- R41..R44 and the copper at them move with their pins
    for n in range(1, 5):
        ref = f"R4{n}"
        fp = board.FindFootprintByReference(ref)
        x0, y0 = xy_of(fp.GetPosition())
        if abs(x0 - (120.88 + 3.81 * (n - 1))) > 0.002:
            raise SystemExit(f"{ref} is at x = {x0}, not above J4 pin {n}")
        x1 = round(x0 + J4_SHIFT, 4)
        fp.SetPosition(V(x1, y0))
        top_net = next(p for p in fp.Pads() if p.GetNumber() == "2").GetNetname()
        moved, long_track = [], None
        for t in list(board.GetTracks()):
            if t.GetNetname() not in (f"FIN{n}", top_net):
                continue
            if L.is_via(t):
                vx, vy = xy_of(t.GetPosition())
                if abs(vx - x0) < 0.003 and vy > 84.0:
                    moved.append(("via", t.GetNetname(), None, (vx, vy), None, None))
                    board.RemoveNative(t)
                continue
            a, b = xy_of(t.GetStart()), xy_of(t.GetEnd())
            layer = board.GetLayerName(t.GetLayer())
            at_r = [abs(p[0] - x0) < 0.003 and p[1] > 84.0 for p in (a, b)]
            if all(at_r):                                    # a stub wholly at the resistor
                moved.append(("track", t.GetNetname(), layer, a, b, round(mm(t.GetWidth()), 4)))
                board.RemoveNative(t)
            elif any(at_r) and layer == "In2.Cu":            # the inner-layer run up the island: its lower end
                long_track = (t, a if at_r[1] else b, b if at_r[1] else a)
        via_at = None
        for kind, net, layer, a, b, w in moved:
            if kind == "via":
                via_at = (round(a[0] + J4_SHIFT, 4), a[1])
                L.new_via(board, net, via_at[0], via_at[1], tpl)
                LOG["new_vias"].append({"net": net, "pos": list(via_at), "for": f"{ref}, moved with J4 pin {n}"})
            elif layer == "F.Cu":
                a2, b2 = (round(a[0] + J4_SHIFT, 4), a[1]), (round(b[0] + J4_SHIFT, 4), b[1])
                L.new_track(board, net, layer, a2, b2, w)
                LOG["new_tracks"].append({"net": net, "layer": layer, "start": list(a2), "end": list(b2), "width": w,
                                          "by": "moved with its resistor"})
            # an inner-layer stub under the pad is not put back: the via is the start of the inner run now
        if via_at is None or long_track is None:
            raise SystemExit(f"{ref}: did not find its via and inner-layer track")
        t, far, near = long_track                            # near = the end at the resistor
        w = round(mm(t.GetWidth()), 4)
        net = t.GetNetname()
        if abs(far[0] - near[0]) < 0.003:                    # a vertical run: keep it, shortened, and add a 45 degree jog
            join = (near[0], round(via_at[1] - abs(J4_SHIFT), 4))
            pts = [via_at, join, far]
        else:                                                # R44's run starts with a diagonal to x = 134.73: lengthen it
            upper = next(u for u in board.GetTracks() if not L.is_via(u) and u.GetNetname() == net
                         and board.GetLayerName(u.GetLayer()) == "In2.Cu" and u is not t
                         and min(math.dist(xy_of(u.GetStart()), far), math.dist(xy_of(u.GetEnd()), far)) < 0.003
                         and abs(xy_of(u.GetStart())[0] - xy_of(u.GetEnd())[0]) < 0.003)
            ua, ub = xy_of(upper.GetStart()), xy_of(upper.GetEnd())
            top = ua if ua[1] < ub[1] else ub
            join = (far[0], round(via_at[1] - (far[0] - via_at[0]), 4))
            LOG["edits"].append({"action": "deleted", **L.describe(board, upper), "why": f"{ref} moved with J4 pin {n}"})
            board.RemoveNative(upper)
            pts = [via_at, join, top]
        LOG["edits"].append({"action": "deleted", **L.describe(board, t), "why": f"{ref} moved with J4 pin {n}"})
        board.RemoveNative(t)
        for a, b in zip(pts, pts[1:]):
            L.new_track(board, net, "In2.Cu", a, b, w)
            LOG["new_tracks"].append({"net": net, "layer": "In2.Cu", "start": list(a), "end": list(b), "width": w,
                                      "by": "moved with its resistor"})
        LOG["edits"].append({"action": "moved", "ref": ref, "from": [x0, y0], "to": [x1, y0],
                             "why": "stays in line above its pin of J4"})
    say("   R41 to R44, their vias and inner-layer tracks moved 1.905 mm left with J4's pins")
    # ---- J9 and the stub to it
    j9 = board.FindFootprintByReference("J9")
    ends = [xy_of(p.GetPosition()) for p in j9.Pads()]
    for t in list(board.GetTracks()):
        if L.is_via(t):
            continue
        a, b = xy_of(t.GetStart()), xy_of(t.GetEnd())
        if any(math.dist(p, e) < 0.003 for p in (a, b) for e in ends):
            LOG["edits"].append({"action": "deleted", **L.describe(board, t), "why": "the stub to J9, which is removed"})
            board.RemoveNative(t)
    board.RemoveNative(j9)
    LOG["edits"].append({"action": "removed", "ref": "J9", "why": "item 6: the station's button comes in on J4 pin 6; "
                         "an empty J9 could take JP1's or JP2's shunt, which would hold RESET pressed"})
    say("   J9 and its stub removed")


def route(board, LOG, say, tpl, connect, drop_via, wire):
    w = 0.2
    x6 = X6
    # ---- FIELD side, top layer only
    wire(board, "FIN5", "F.Cu", [_pad(board, "J4.6"), _pad(board, "R45.1")], w)
    r45, d45a, d45k = _pad(board, "R45.2"), _pad(board, "D45.2"), _pad(board, "D45.1")
    c80, d55k, u1 = _pad(board, "C80.1"), _pad(board, "D55.1"), _pad(board, "U45.1")
    jog = x6 - d45a[0]
    # R45 up the island's right side to D45, with a node where the filter capacitor and the reverse diode branch off
    trunk = [r45, (x6, c80[1]), (x6, d55k[1]), (x6, round(d45a[1] + 0.4 + jog, 4)), (d45a[0], round(d45a[1] + 0.4, 4)), d45a]
    wire(board, "FA5", "F.Cu", trunk, w)
    wire(board, "FA5", "F.Cu", [(x6, c80[1]), c80], w)
    wire(board, "FA5", "F.Cu", [(x6, d55k[1]), d55k], w)
    wire(board, "FL5", "F.Cu", [d45k, (d45k[0], u1[1]), u1], w)            # LED to U45 pin 1, past pin 2's pad
    for pad in ("U45.2", "D55.2", "C80.2"):
        drop_via(board, pad, "0V_F", tpl)
    # ---- LOGIC side
    drop_via(board, "U45.3", "GND", tpl)
    # BTN_RC from U45's collector to the node at U53 pin 3. The straight run is hand-placed on the bottom layer at
    # y = 41.4, the one line between x = 90 and x = 145 that no bottom-layer track runs beside (it only crosses the
    # inner layer's tracks); the two ends are short. Every hand-placed segment is checked against the router's own
    # clearance map before it is added.
    u4 = _pad(board, "U45.4")
    via = (145.2, round(u4[1] - 1.23, 4))          # 0.6 mm (the 24 V class's clearance) from the +24V track on In2
    top = [u4, (u4[0], round(via[1] + (u4[0] - via[0]), 4)), via]
    y_run, x_up, x_west = 41.4, 145.6, 90.0
    bottom = [via, (x_up, round(via[1] - (x_up - via[0]), 4)), (x_up, round(y_run + (x_up - 144.9), 4)), (144.9, y_run),
              (x_west, y_run)]
    grid = L.Grid(board, x_west - 2, y_run - 2, 149.0, u4[1] + 2)
    track_ok, via_ok, _ = grid.maps("BTN_RC", w)
    for layer, pts in (("F.Cu", top), ("B.Cu", bottom)):
        for a_, b_ in zip(pts, pts[1:]):
            n = max(2, int(math.dist(a_, b_) / 0.05) + 1)
            for k in range(n + 1):
                x = a_[0] + (b_[0] - a_[0]) * k / n
                y = a_[1] + (b_[1] - a_[1]) * k / n
                if not track_ok[layer][grid.ij(x, y)]:
                    raise SystemExit(f"BTN_RC: the hand-placed {layer} path is not clear at ({x:.2f}, {y:.2f})")
    if not via_ok[grid.ij(*via)]:
        raise SystemExit(f"BTN_RC: no legal via at {via}")
    wire(board, "BTN_RC", "F.Cu", top, w)
    L.new_via(board, "BTN_RC", via[0], via[1], tpl)
    LOG["new_vias"].append({"net": "BTN_RC", "pos": list(via), "for": "U45.4"})
    wire(board, "BTN_RC", "B.Cu", bottom, w)
    # the last 10 mm, through the permit block to U53 pin 3 (bottom-layer tracks lie across the way, so the router
    # changes layer)
    ok = connect(board, "BTN_RC", ("pt", "B.Cu", x_west, y_run),
                 dst=["U53.3", ("via", 89.136, 31.625), ("pt", "B.Cu", 88.042, 32.718)], tpl=tpl,
                 layers=["F.Cu", "In2.Cu", "B.Cu"], near=30.0)
    return ok
