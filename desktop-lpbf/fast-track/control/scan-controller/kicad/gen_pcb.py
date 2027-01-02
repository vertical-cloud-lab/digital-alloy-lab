"""Build the scan controller's board (issue 551) from design.py with KiCad 9's pcbnew API: outline, footprints, nets,
placement, isolation keep-outs, ground planes; then route it with Freerouting and fill the zones.

    python3 gen_pcb.py place          # scan-controller-unrouted.kicad_pcb + out/placement.json
    python3 gen_pcb.py route          # + Freerouting -> scan-controller.kicad_pcb (zones filled)
    python3 gen_pcb.py all

Board frame: mm, origin at the board's top-left, +y down; the field connector edge is y = 100.
"""
from __future__ import annotations

import json
import math
import re
import os
import pathlib
import subprocess
import sys
import time

import numpy as np
import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402

STOCK = pathlib.Path("/usr/share/kicad/footprints")
LOCAL = HERE / "lib"
OUT = HERE / "out"
UNROUTED = HERE / "scan-controller-unrouted.kicad_pcb"
ROUTED = HERE / "scan-controller.kicad_pcb"
FREEROUTING = os.environ.get("FREEROUTING_JAR", "/tmp/fr/freerouting.jar")

mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def to_mm(v):
    return pcbnew.ToMM(v)


# ------------------------------------------------------------------------------------------------
# net classes and rules (JLC 4-layer standard capability, with margin)
# ------------------------------------------------------------------------------------------------
# pin-row y of the edge connectors, from KiCad 9's own 3D models (enclosure agent, 2026-12-17): DB-25 flange face on
# the wall's inner face at y = 101 (13.1 mm in front of pin row 1); terminal blocks' mating faces at the board edge
PIN_Y = {"J2": 87.9, "J3": 92.0, "J4": 92.0, "J1": 90.0}

RULES = dict(clearance=0.15, track=0.2, via=0.6, drill=0.3, edge=0.5)
CLASSES = {
    "Default": dict(clearance=0.15, track=0.2, via=0.6, drill=0.3),
    "Power": dict(clearance=0.15, track=0.4, via=0.6, drill=0.3),
    "Ground": dict(clearance=0.15, track=0.3, via=0.6, drill=0.3),
    "Entry": dict(clearance=0.6, track=0.8, via=0.8, drill=0.4),        # 24 V before and around the buck (surge to ~94 V)
    "RS422": dict(clearance=0.2, track=0.25, via=0.6, drill=0.3, dp_gap=0.2),
}
ENTRY_NETS = {"+24V_IN", "+24V_F", "+24V", "BUCK_SW"}
GROUND_NETS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
POWER_NETS = (D.POWER_NETS - ENTRY_NETS - GROUND_NETS) | {"+3V3_AUX"}
RS422_NETS = {n for pr in D.PAIRS for n in pr}


def netclass_of(n):
    if n in ENTRY_NETS:
        return "Entry"
    if n in GROUND_NETS:
        return "Ground"
    if n in POWER_NETS:
        return "Power"
    if n in RS422_NETS:
        return "RS422"
    return "Default"


# ------------------------------------------------------------------------------------------------
def load_fp(spec):
    lib, name = spec.split(":", 1)
    path = LOCAL / f"{lib}.pretty" if lib == "scan_controller" else STOCK / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(path), name)
    if fp is None:
        raise SystemExit(f"footprint not found: {spec}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def pad_xy(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == num:
            return to_mm(p.GetPosition().x), to_mm(p.GetPosition().y)
    return None


def orient(fp, pos_xy, predicate):
    """Try 0/90/180/270 degrees; keep the first orientation that satisfies predicate(fp, cx, cy)."""
    for ang in (0, 90, 180, 270):
        fp.SetOrientationDegrees(ang)
        fp.SetPosition(V(*pos_xy))
        if predicate(fp, *pos_xy):
            return ang
    raise SystemExit(f"no orientation fits for {fp.GetReference()}")


def bbox_mm(fp):
    try:
        poly = fp.GetCourtyard(pcbnew.F_Cu)
        if poly.OutlineCount():
            b = poly.BBox()
            return to_mm(b.GetLeft()), to_mm(b.GetTop()), to_mm(b.GetRight()), to_mm(b.GetBottom())
    except Exception:
        pass
    b = fp.GetBoundingBox(False, False)
    return to_mm(b.GetLeft()), to_mm(b.GetTop()), to_mm(b.GetRight()), to_mm(b.GetBottom())


# ------------------------------------------------------------------------------------------------
class Occupancy:
    """A 0.25 mm bitmap of the board: where footprints (with margin) already sit."""
    RES = 0.25

    def __init__(self):
        self.g = np.zeros((int(D.BOARD_H / self.RES) + 2, int(D.BOARD_W / self.RES) + 2), dtype=bool)

    def _idx(self, x0, y0, x1, y1):
        r = self.RES
        return (max(0, int(math.floor(y0 / r))), min(self.g.shape[0], int(math.ceil(y1 / r))),
                max(0, int(math.floor(x0 / r))), min(self.g.shape[1], int(math.ceil(x1 / r))))

    def free(self, box):
        a, b, c, d = self._idx(*box)
        return not self.g[a:b, c:d].any()

    def mark(self, box):
        a, b, c, d = self._idx(*box)
        self.g[a:b, c:d] = True


GROUNDS = {"GND", "GND_H", "GND_L", "0V_F"}


def _nc_names():
    """(ref, pin) -> KiCad's name for an open pin's net ("unconnected-(U1-PGOOD-Pad6)"), from gen_sch.py's netlist."""
    f = OUT / "scan-controller.net"
    out = {}
    if f.exists():
        for name, body in re.findall(r'\(net \(code "?\d+"?\) \(name "(unconnected-[^"]*)"\)(.*?)\)\s*\)', f.read_text(), re.S):
            for ref, pin in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"', body):
                out[(ref, pin)] = name
    return out


NC_NAMES = _nc_names()
NETS = D.nets()
INDEX = {p.ref: i for i, p in enumerate(D.PARTS)}


def is_passive(ref):
    return re.match(r"^(R|C|L|D|F|TP)\d", ref) is not None


def anchor_for(p, placed):
    """Which placed part this one should sit next to, and on which nets: the most specific shared net wins, then a
    non-passive anchor, then the nearest in design order. Decoupling parts (no local net) go to the nearest preceding
    IC that shares a rail."""
    if "near" in p.fields:
        r = p.fields["near"]
        shared = [n for n in set(p.pins.values()) if n and n in D.PARTS[INDEX[r]].pins.values()]
        return r, shared
    best = None
    for n in set(p.pins.values()):
        if not n or n in GROUNDS or len(NETS[n]) > 6:
            continue
        for (r, _pin) in NETS[n]:
            if r == p.ref or r not in placed:
                continue
            key = (len(NETS[n]), is_passive(r), abs(INDEX[r] - INDEX[p.ref]))
            if best is None or key < best[0]:
                best = (key, r, n)
    if best:
        return best[1], [best[2]]
    best = None
    for n in set(p.pins.values()):
        if not n or n in GROUNDS:
            continue
        for (r, _pin) in NETS[n]:
            if r == p.ref or r not in placed or is_passive(r):
                continue
            d = INDEX[p.ref] - INDEX[r]
            key = (0 if d > 0 else 1, abs(d))
            if best is None or key < best[0]:
                best = (key, r, n)
    if best:
        return best[1], [best[2]]
    # ground-only parts (ground test points): next to the nearest placed part of the same block
    same = [q.ref for q in D.PARTS if q.block == p.block and q.ref in placed and q.ref != p.ref]
    if same:
        r = min(same, key=lambda q: (is_passive(q), abs(INDEX[q] - INDEX[p.ref])))
        return r, [n for n in set(p.pins.values()) if n]
    return None, []


def inside_any(box, rects):
    x0, y0, x1, y1 = box
    return any(x0 >= a and y0 >= b and x1 <= c and y1 <= d for (a, b, c, d) in rects)


def domain_rects(dom):
    """Where a part of this domain may sit: its domain rectangles, 0.4 mm in from the barriers, 0.6 mm from edges."""
    if dom not in D.DOMAINS:
        return [(0.6, 0.6, D.BOARD_W - 0.6, D.BOARD_H - 0.6)]
    out = []
    for (a, b, c, d) in D.DOMAINS[dom][1]:
        out.append((max(a + 0.4, 0.6), max(b + 0.4, 0.6), min(c - 0.4, D.BOARD_W - 0.6), min(d - 0.4, D.BOARD_H - 0.6)))
    return out


def pack(fp, region, occ, margin=0.35, step=0.5):
    """First fit, reading order, inside region; fp is already at its orientation."""
    fp.SetPosition(V(0, 0))
    x0, y0, x1, y1 = bbox_mm(fp)
    w, h = x1 - x0, y1 - y0
    rx0, ry0, rx1, ry1 = region
    y = ry0
    while y + h + 2 * margin <= ry1 + 1e-6:
        x = rx0
        while x + w + 2 * margin <= rx1 + 1e-6:
            box = (x, y, x + w + 2 * margin, y + h + 2 * margin)
            if occ.free(box):
                fp.SetPosition(V(x + margin - x0, y + margin - y0))
                occ.mark(box)
                return True
            x += step
        y += step
    return False


def place_near(p, fp, anchor, shared, occ, fps, window=10.0, margin=0.15):
    afp = fps[anchor]
    targets = [(to_mm(q.GetPosition().x), to_mm(q.GetPosition().y)) for q in afp.Pads()
               if q.GetNetname() in shared] or [(to_mm(afp.GetPosition().x), to_mm(afp.GetPosition().y))]
    rects = domain_rects(p.domain)
    tx = np.array([t[0] for t in targets])
    ty = np.array([t[1] for t in targets])
    for win in (window, 2.5 * window, 200.0):
        cands = []
        for ang in (0, 90, 180, 270):
            fp.SetOrientationDegrees(ang)
            fp.SetPosition(V(0, 0))
            bb = bbox_mm(fp)
            mine = [(to_mm(q.GetPosition().x), to_mm(q.GetPosition().y)) for q in fp.Pads() if q.GetNetname() in shared]
            if not mine:
                mine = [(0.0, 0.0)]
            xs = np.arange(max(0.0, tx.min() - win), min(D.BOARD_W, tx.max() + win), 0.25)
            ys = np.arange(max(0.0, ty.min() - win), min(D.BOARD_H, ty.max() + win), 0.25)
            X, Y = np.meshgrid(xs, ys)
            d = np.full(X.shape, np.inf)
            for (mx, my) in mine:
                for (a, b) in targets:
                    d = np.minimum(d, np.hypot(X + mx - a, Y + my - b))
            d = d + (0.0 if ang in (0, 180) else 0.05)
            cands.append((d.ravel(), X.ravel(), Y.ravel(), ang, bb))
        dist = np.concatenate([c[0] for c in cands])
        order = np.argsort(dist, kind="stable")
        sizes = np.cumsum([0] + [len(c[0]) for c in cands])
        for k in order[:60000]:
            ci = int(np.searchsorted(sizes, k, side="right") - 1)
            d_, X_, Y_, ang, bb = cands[ci]
            j = k - sizes[ci]
            x, y = float(X_[j]), float(Y_[j])
            box = (x + bb[0] - margin, y + bb[1] - margin, x + bb[2] + margin, y + bb[3] + margin)
            if not inside_any((box[0] + margin, box[1] + margin, box[2] - margin, box[3] - margin), rects):
                continue
            if occ.free(box):
                fp.SetOrientationDegrees(ang)
                fp.SetPosition(V(x, y))
                occ.mark(box)
                return True
    return False


def domain_poly(dom):
    """The domain's area as one polygon (LOGIC is an L: the top band plus the column right of B3)."""
    rects = D.DOMAINS[dom][1]
    if len(rects) == 1:
        x0, y0, x1, y1 = rects[0]
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = rects
    assert abs(bx1 - ax1) < 1e-6 and abs(by0 - ay1) < 1e-6
    return [(ax0, ay0), (ax1, ay0), (ax1, by1), (bx0, by1), (bx0, ay1), (ax0, ay1)]


def add_zone(board, layer, net, pts, prio=0, name=""):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.2))
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name:
        z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for (px, py) in pts:
        o.Append(mm(px), mm(py))
    board.Add(z)
    return z


# Custom DRC rules (KiCad reads <project>.kicad_dru next to the .kicad_pro). KiCad allows a same-net via inside a pad
# by default, so the released board (294 of 343 vias in SMD pads) passed DRC with 0 errors and JLCPCB paused its
# assembly on Dec 24 (issue 551). A hole inside a pad reports 0 mm, so the minimum has to be above zero. It is 0.10 mm,
# JLC's minimum solder-mask web (published, jlcpcb.com/capabilities/pcb-capabilities): a hole closer to a pad than
# that has no mask between them that JLC can make, so it is open to the pad's solder too. Sterling's first draft used
# 0.01 mm; the step to 0.10 mm adds one via on this board, the GND via whose hole is 0.036 mm from D5's pad 1 (JLCDFM's
# "via to pad, 0.03 mm"). The one exception is U1's four locked thermal vias (the LM5164's exposed pad, which its
# data sheet asks for).
# `kicad-cli pcb drc --severity-error --exit-code-violations` turns it into a gate; the DRC report stops at 199 hits,
# so assembly_checks.py gives the full count.
DRU = """(version 1)
(rule "no via in SMD pad"
  (severity error)
  (constraint physical_hole_clearance (min 0.1mm))
  (condition "A.Type == 'Via' && B.Pad_Type == 'SMD' && !(A.Locked && B.memberOfFootprint('U1'))"))
"""


def write_rules(pcb_path):
    """Write the custom DRC rules next to the board, so a rebuild keeps them."""
    dru = pathlib.Path(pcb_path).with_suffix(".kicad_dru")
    dru.write_text(DRU)
    return dru


def write_project(pcb_path):
    """Merge the net classes and the board's design rules into the board's .kicad_pro (KiCad 9 keeps them there,
    not in the .kicad_pcb). Other keys (the schematic's) are left as they are. Also writes the .kicad_dru."""
    write_rules(pcb_path)
    pro = pathlib.Path(pcb_path).with_suffix(".kicad_pro")
    d = json.loads(pro.read_text()) if pro.exists() else {"meta": {"filename": pro.name, "version": 3}}
    classes = []
    for name, c in CLASSES.items():
        classes.append({"name": name, "clearance": c["clearance"], "track_width": c["track"], "via_diameter": c["via"],
                        "via_drill": c["drill"], "diff_pair_width": c["track"], "diff_pair_gap": c.get("dp_gap", 0.25),
                        "diff_pair_via_gap": 0.25, "microvia_diameter": 0.3, "microvia_drill": 0.1, "bus_width": 12,
                        "wire_width": 6, "line_style": 0, "priority": 2147483647 if name == "Default" else len(classes),
                        "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"})
    patterns = [{"netclass": netclass_of(n), "pattern": n} for n in sorted(D.nets()) if netclass_of(n) != "Default"]
    d["net_settings"] = {"classes": classes, "meta": {"version": 4}, "net_colors": None, "netclass_assignments": None,
                         "netclass_patterns": patterns}
    board = d.setdefault("board", {})
    ds = board.setdefault("design_settings", {})
    rules = ds.setdefault("rules", {})
    rules.update({"min_clearance": RULES["clearance"], "min_track_width": 0.15, "min_via_diameter": 0.5,
                  "min_via_annular_width": 0.1, "min_through_hole_diameter": 0.3, "min_hole_clearance": 0.25,
                  "min_hole_to_hole": 0.25, "min_copper_edge_clearance": RULES["edge"], "min_silk_clearance": 0.0,
                  "min_text_height": 0.6, "min_text_thickness": 0.1, "allow_blind_buried_vias": False,
                  "allow_microvias": False, "min_resolved_spokes": 1})
    ds.setdefault("track_widths", [0.0, 0.2, 0.25, 0.5, 0.8])
    ds.setdefault("via_dimensions", [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3},
                                     {"diameter": 0.8, "drill": 0.4}])
    # silkscreen-only DRC findings are cosmetic here; keep them as warnings, not errors
    sev = ds.setdefault("rule_severities", {})
    sev.update({"silk_overlap": "ignore", "silk_over_copper": "warning", "silk_edge_clearance": "warning",
                "lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore"})
    pro.write_text(json.dumps(d, indent=2) + "\n")
    return pro


# ------------------------------------------------------------------------------------------------
def build():
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.m_MinClearance = mm(RULES["clearance"])
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3) if hasattr(ds, "m_MinThroughDrill") else None
    ds.m_CopperEdgeClearance = mm(RULES["edge"])
    ds.m_HoleClearance = mm(0.25)
    # inner layers: In1 = ground planes (power type), In2 = signal
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    board.SetLayerName(pcbnew.In1_Cu, "In1.Cu")
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_SIGNAL)

    # net classes
    ns = ds.m_NetSettings
    for name, c in CLASSES.items():
        nc = ns.GetDefaultNetclass() if name == "Default" else pcbnew.NETCLASS(name)
        nc.SetClearance(mm(c["clearance"]))
        nc.SetTrackWidth(mm(c["track"]))
        nc.SetViaDiameter(mm(c["via"]))
        nc.SetViaDrill(mm(c["drill"]))
        if "dp_gap" in c:
            nc.SetDiffPairWidth(mm(c["track"]))
            nc.SetDiffPairGap(mm(c["dp_gap"]))
        if name != "Default":
            ns.SetNetclass(name, nc)

    # nets
    netinfo = {}
    for n in sorted(D.nets()):
        ni = pcbnew.NETINFO_ITEM(board, n)
        board.Add(ni)
        netinfo[n] = ni
        if netclass_of(n) != "Default":
            ns.SetNetclassPatternAssignment(f"^{n.replace('+', '[+]')}$", netclass_of(n))

    # outline with the boss notch
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        s.SetStart(V(*a))
        s.SetEnd(V(*b))
        board.Add(s)
    W, H = D.BOARD_W, D.BOARD_H
    nx, ny, nr = D.NOTCH["cx"], D.NOTCH["cy"], D.NOTCH["r"]
    dx = math.sqrt(nr * nr - (ny - H) ** 2)
    seg((0, 0), (W, 0))
    seg((W, 0), (W, H))
    seg((W, H), (nx + dx, H))
    arc = pcbnew.PCB_SHAPE(board)
    arc.SetShape(pcbnew.SHAPE_T_ARC)
    arc.SetLayer(pcbnew.Edge_Cuts)
    arc.SetWidth(mm(0.1))
    arc.SetArcGeometry(V(nx + dx, H), V(nx, ny - nr), V(nx - dx, H))
    board.Add(arc)
    seg((nx - dx, H), (0, H))
    seg((0, H), (0, 0))

    occ = Occupancy()
    # keep the barrier bands and the notch out of the packer's reach
    hw = D.BAR_HW
    occ.mark((0, D.BAR_H - hw, D.BAR_X["B3"] + hw, D.BAR_H + hw))
    for x in D.BAR_X.values():
        occ.mark((x - hw, D.BAR_H - hw, x + hw, H))
    occ.mark((nx - nr - 0.5, ny - nr - 0.5, nx + nr + 0.5, H))

    fps = {}
    placed = []
    deferred = []
    sym_paths = json.loads((OUT / "symbol_paths.json").read_text()) if (OUT / "symbol_paths.json").exists() else {}
    for p in D.PARTS:
        fp = load_fp(p.footprint)
        fp.SetReference(p.ref)
        sp = sym_paths.get(p.ref)
        if sp:      # link the footprint to its schematic symbol (gen_sch.py), so DRC can check parity
            fp.SetPath(pcbnew.KIID_PATH(sp["path"]))
            fp.SetSheetfile(sp["sheetfile"])
            fp.SetSheetname(sp["sheetname"])
        fp.SetValue(p.value)
        fp.Reference().SetTextSize(V(0.8, 0.8))
        fp.Reference().SetTextThickness(mm(0.12))
        fp.Value().SetVisible(False)
        for k, v in (("LCSC", p.lcsc), ("MPN", p.mpn)):
            if v:
                fp.SetField(k, v)
                fp.GetFieldByName(k).SetVisible(False)
        if p.ref.startswith(("TP", "MH")):
            fp.SetExcludedFromBOM(True)
            fp.SetExcludedFromPosFiles(True)
        if p.dnp:
            fp.SetDNP(True)
            fp.SetExcludedFromPosFiles(True)
            fp.SetExcludedFromBOM(True)
        for pad in fp.Pads():
            n = p.pins.get(pad.GetNumber())
            if n:
                pad.SetNet(netinfo[n])
            elif n == "":       # a symbol pin left open: KiCad's netlist names it, so the board must too
                nc = NC_NAMES.get((p.ref, pad.GetNumber()), f"unconnected-({p.ref}-Pad{pad.GetNumber()})")
                if nc not in netinfo:
                    netinfo[nc] = pcbnew.NETINFO_ITEM(board, nc)
                    board.Add(netinfo[nc])
                pad.SetNet(netinfo[nc])
        board.Add(fp)
        fps[p.ref] = fp
        if p.pos is None:
            deferred.append(p)
            continue
        x, y, how = p.pos
        if how == "edge":                         # DB-25: x = shell center, y = board edge
            fp.SetOrientationDegrees(0)
            fp.SetPosition(V(x + 16.62, PIN_Y["J2"]))     # flange face on the box wall's inner face (y = 101)
        elif how == "usb+x":
            def pred(f, cx, cy):
                b = bbox_mm(f)
                return abs(b[2] - cx - 27.3) < 0.6        # the USB end (27.3 from the center) points to +x
            orient(fp, (x, y), pred)
        elif how == "side1_up":
            npads = {"SOIC-16W": 16, "SOIC-8": 8, "SMDIP-8": 8, "VSSOP-8": 8}
            n = next(v for k, v in npads.items() if k in p.footprint)
            orient(fp, (x, y), lambda f, cx, cy: all(pad_xy(f, str(i))[1] < cy - 1 for i in range(1, n // 2 + 1))
                   and all(pad_xy(f, str(i))[1] > cy + 1 for i in range(n // 2 + 1, n + 1)))
        elif how == "pins_down":
            orient(fp, (x, y), lambda f, cx, cy: pad_xy(f, "1")[1] < pad_xy(f, "4")[1] - 7)
        elif how == "led_down":
            orient(fp, (x, y), lambda f, cx, cy: all(pad_xy(f, i)[1] > cy + 1 for i in "12")
                   and all(pad_xy(f, i)[1] < cy - 1 for i in "34"))
        elif p.ref in ("J1", "J3", "J4"):        # pluggable headers: x = center, opening flush with the edge
            n = len([k for k in p.pins])
            pitch = 5.08 if p.ref == "J1" else 3.81
            fp.SetOrientationDegrees(0)
            fp.SetPosition(V(x - (n - 1) * pitch / 2, PIN_Y[p.ref]))    # mating face at the board edge
        else:
            fp.SetOrientationDegrees(how)
            fp.SetPosition(V(x, y))
        b = bbox_mm(fp)
        occ.mark((b[0] - 0.3, b[1] - 0.3, b[2] + 0.3, b[3] + 0.3))
        placed.append(p.ref)

    misses = []
    placed_set = set(placed)
    # non-passives first (transistors, headers), then the passives in design order
    for p in sorted(deferred, key=lambda q: (is_passive(q.ref), INDEX[q.ref])):
        fp = fps[p.ref]
        anchor, shared = anchor_for(p, placed_set)
        ok = False
        if anchor:
            ok = place_near(p, fp, anchor, shared, occ, fps)
        if not ok:
            fp.SetOrientationDegrees(0)
            ok = pack(fp, D.REGIONS[p.block], occ) or pack(fp, D.REGIONS[p.block], occ, margin=0.15, step=0.25)
        if ok:
            placed_set.add(p.ref)
        else:
            misses.append(p.ref)
    if misses:
        print("NOT PLACED:", misses)

    # ground planes on In1 per domain, and pours on F/In2/B (lower priority) after routing
    # thermal vias in the buck's exposed pad (0.3 mm drills: JLC's standard), locked so the router keeps clear of them
    u1 = fps["U1"]
    ep = next(q for q in u1.Pads() if q.GetNumber() == "9" and q.GetSize().x > mm(2))
    c = ep.GetPosition()
    ang = math.radians(u1.GetOrientationDegrees())
    for dx, dy in ((-0.6, -0.85), (0.6, -0.85), (-0.6, 0.85), (0.6, 0.85)):
        rx = dx * math.cos(ang) + dy * math.sin(ang)
        ry = -dx * math.sin(ang) + dy * math.cos(ang)
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(c.x + mm(rx), c.y + mm(ry)))
        v.SetWidth(mm(0.6))
        v.SetDrill(mm(0.3))
        v.SetNet(netinfo["GND"])
        v.SetLocked(True)
        board.Add(v)

    for dom, (gnd, _r) in D.DOMAINS.items():
        add_zone(board, pcbnew.In1_Cu, netinfo[gnd], domain_poly(dom), prio=1, name=f"{dom} plane")

    # isolation keep-outs on every copper layer (no tracks, vias or pours), with slivers between the DC-DC
    # modules' pins 2 and 3 where the band has to open for them
    def keepout(x0, y0, x1, y1, name):
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(pcbnew.LSET.AllCuMask(4))
        z.SetZoneName(name)
        o = z.Outline()
        o.NewOutline()
        for (px, py) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(mm(px), mm(py))
        board.Add(z)
    # where a straddling part's pads come closer to y = BAR_H than the band allows, open the band to a sliver
    # between its pad rows (0.2 mm from each pad): the narrow-body isolator U32 and the SIP DC-DC modules
    cuts = []
    for p in D.PARTS:
        if not p.pos or p.pos[2] not in ("side1_up", "pins_down", "led_down"):
            continue
        fp = fps[p.ref]
        inner, xlo, xhi = 99.0, 1e9, -1e9
        for q in fp.Pads():
            bb = q.GetBoundingBox()
            y0, y1 = to_mm(bb.GetTop()), to_mm(bb.GetBottom())
            e = (D.BAR_H - y1) if y1 <= D.BAR_H else (y0 - D.BAR_H)
            if e < hw + 0.2:
                inner = min(inner, e)
                xlo, xhi = min(xlo, to_mm(bb.GetLeft())), max(xhi, to_mm(bb.GetRight()))
        if inner < 99.0:
            cuts.append((xlo - 0.6, xhi + 0.6, max(0.1, inner - 0.2), p.ref))
    cuts.sort()
    x = 0.0
    for (a, b, half, ref) in cuts:
        keepout(x, D.BAR_H - hw, a, D.BAR_H + hw, "Isolation barrier")
        keepout(a, D.BAR_H - half, b, D.BAR_H + half, f"Isolation barrier under {ref}")
        x = b
    keepout(x, D.BAR_H - hw, D.BAR_X["B3"] + hw, D.BAR_H + hw, "Isolation barrier")
    print("barrier slivers:", [(r, round(a, 2), round(b, 2), round(h, 2)) for (a, b, h, r) in cuts])
    for k, x in D.BAR_X.items():
        keepout(x - hw, D.BAR_H + hw, x + hw, H, f"Isolation barrier {k}")
    # board-edge keep-outs for the router (it ignores the 0.5 mm edge clearance otherwise), and the boss notch
    e = RULES["edge"] + 0.15
    keepout(0, 0, W, e, "Edge")
    keepout(0, H - e, W, H, "Edge")
    keepout(0, 0, e, H, "Edge")
    keepout(W - e, 0, W, H, "Edge")
    keepout(nx - nr - e, ny - nr - e, nx + nr + e, H, "Notch")

    silkscreen(board, occ, fps)
    return board, fps, misses


def text(board, s, x, y, size=1.2, layer=pcbnew.F_SilkS, angle=0, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(angle)
    board.Add(t)


def silkscreen(board, occ, fps):
    """Barrier lines, domain and block names, connector pin names: each label goes in the free spot nearest where it
    reads best (labels never sit on a part, so nothing is hidden under a body)."""
    def line(a, b, layer=pcbnew.F_SilkS, w=0.15):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(layer)
        s.SetWidth(mm(w))
        s.SetStart(V(*a))
        s.SetEnd(V(*b))
        board.Add(s)

    def dashed(a, b):
        L = math.dist(a, b)
        n = int(L / 2.0)
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1.0, (i + 1) / n)
            line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                 (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1))

    dashed((30.0, D.BAR_H), (D.BAR_X["B3"], D.BAR_H))
    for x in D.BAR_X.values():
        dashed((x, D.BAR_H), (x, 99.5))
    text(board, "ISOLATION BARRIER  3.5 mm", 14.0, D.BAR_H, 0.9)
    text(board, "USB", 163.0, 31.0, 1.0, angle=90)

    def center(refs):
        xs = [to_mm(fps[r].GetPosition().x) for r in refs]
        ys = [to_mm(fps[r].GetPosition().y) for r in refs]
        return sum(xs) / len(xs), sum(ys) / len(ys)

    def label(s, pref, size=1.0, bold=False, dom=None, reach=14.0):
        w = len(s) * size * 0.78 + 0.6
        h = size * 1.5 + 0.4
        rects = domain_rects(dom) if dom else [(0.6, 0.6, D.BOARD_W - 0.6, D.BOARD_H - 0.6)]
        best = None
        for dy in np.arange(-reach, reach + 0.01, 0.5):
            for dx in np.arange(-reach, reach + 0.01, 0.5):
                cx, cy = pref[0] + dx, pref[1] + dy
                box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                if not inside_any(box, rects) or not occ.free(box):
                    continue
                d = math.hypot(dx, 1.6 * dy)
                if best is None or d < best[0]:
                    best = (d, cx, cy, box)
        if best is None:
            print("label skipped (no room):", s)
            return
        _, cx, cy, box = best
        occ.mark(box)
        text(board, s, float(cx), float(cy), size, bold=bold)

    label("FT-1 SCAN CONTROLLER   rev A", (50.0, 3.2), 1.5, bold=True, dom="LOGIC")
    label("issue 551   BYU Vertical Cloud Lab   2026-12", (50.0, 6.2), 1.0, dom="LOGIC")
    label("LOGIC", (12.0, 46.0), 1.3, bold=True, dom="LOGIC")
    label("HEAD (isolated)", (13.0, 54.5), 1.2, bold=True, dom="HEAD")
    label("LASER (isolated)", (95.0, 88.0), 1.1, bold=True, dom="LASER")
    label("FIELD (isolated)", (128.5, 86.5), 1.1, bold=True, dom="FIELD")
    label("XY2-100 to the hurrySCAN 25", (35.0, 83.5), 1.0, dom="HEAD")
    label("24 V IN", (150.5, 85.0), 1.1, bold=True, dom="LOGIC")
    label("24 V to 5 V buck", center(["U1", "L1"]), 1.0, dom="LOGIC")
    label("Pico 2", (139.2, 28.5), 1.1, bold=True, dom="LOGIC")
    label("WATCHDOG AND GATE LOGIC", center(["U10", "U12", "U11", "U13"]), 1.0, dom="LOGIC")
    label("W5500 (option)", center(["J6", "U2"]), 1.0, dom="LOGIC")
    label("RS-422 DRIVERS", center(["U33", "U34", "U35", "U36", "U37", "U38"]), 1.0, dom="HEAD")
    label("0-10 V DAC", center(["U24", "U26"]), 1.0, dom="LASER")
    label("GATE DRIVER", center(["U27"]), 0.9, dom="LASER")
    label("STATUS INPUTS", center(["U41", "U42", "U43", "U44"]), 0.9, dom="FIELD")
    # the gate-permit section gets a frame of its own: it is logic only, and the RP2350 can only read it
    refs = [p.ref for p in D.PARTS if p.block == "PERMIT" and not p.ref.startswith(("TP", "JP", "J9"))]
    ics = [r for r in refs if r.startswith(("U", "SW"))]
    bx = [bbox_mm(fps[r]) for r in ics]
    x0, y0 = min(b[0] for b in bx) - 3.0, min(b[1] for b in bx) - 3.2
    x1, y1 = max(b[2] for b in bx) + 3.0, max(b[3] for b in bx) + 2.2
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        line(a, b, w=0.2)
    label("GATE PERMIT  (logic only, no code)", ((x0 + x1) / 2, y0 - 1.3), 1.0, bold=True, dom="LOGIC", reach=8.0)
    for ref, names in (("J3", "GATE GND AOUT GND"), ("J4", "IN1 IN2 IN3 IN4 0V"), ("J1", "+24V  GND")):
        x, y = center([ref])
        label(names, (x + {"J3": 5.7, "J4": 7.6, "J1": 2.5}[ref], y - 3.6), 0.8,
              dom={"J3": "LASER", "J4": "FIELD", "J1": "LOGIC"}[ref], reach=5.0)


def check_domains(board):
    """No net may have pads in two ground domains, except across the isolators/optos/modules by design."""
    dom = D.domain_of_net()
    bad = {n: d for n, d in dom.items() if len(d - {"CHASSIS"}) > 1}
    return bad


def place():
    board, fps, misses = build()
    pcbnew.SaveBoard(str(UNROUTED), board, True)
    write_project(UNROUTED)
    OUT.mkdir(exist_ok=True)
    parts = []
    for p in D.PARTS:
        fp = fps[p.ref]
        b = bbox_mm(fp)
        parts.append(dict(ref=p.ref, value=p.value, domain=p.domain, block=p.block, x=round(to_mm(fp.GetPosition().x), 3),
                          y=round(to_mm(fp.GetPosition().y), 3), rot=fp.GetOrientationDegrees(),
                          bbox=[round(v, 2) for v in b], dnp=p.dnp))
    json.dump(dict(board=[D.BOARD_W, D.BOARD_H], parts=parts, misses=misses), open(OUT / "placement.json", "w"), indent=1)
    print(f"placed {len(parts)} parts; misses: {misses}; saved {UNROUTED.name}")
    return board


def route(passes=60, minutes=25):
    board = pcbnew.LoadBoard(str(UNROUTED))
    dsn = OUT / "scan-controller.dsn"
    ses = OUT / "scan-controller.ses"
    ok = pcbnew.ExportSpecctraDSN(board, str(dsn))
    print("DSN export:", ok, dsn.stat().st_size if dsn.exists() else 0)
    if ses.exists():
        ses.unlink()
    cmd = ["java", "-Xmx3g", "-jar", FREEROUTING, "-de", str(dsn), "-do", str(ses), "-mp", str(passes), "-mt", "2",
           "--gui.enabled=false", "--usage_and_diagnostic_data.disable_analytics=true"]
    t0 = time.time()
    with open(OUT / "freerouting.log", "w") as log:
        subprocess.run(["nice", "-n", "5"] + cmd, stdout=log, stderr=subprocess.STDOUT, timeout=minutes * 60)
    print(f"Freerouting: {time.time() - t0:.0f} s; SES {'written' if ses.exists() else 'MISSING'}")
    if not ses.exists():
        raise SystemExit("no SES")
    ok = pcbnew.ImportSpecctraSES(board, str(ses))
    print("SES import:", ok)
    return board


def finish(board):
    # copper pours on F.Cu, In2.Cu and B.Cu, one per domain, below the In1 planes' priority
    for dom, (gnd, _r) in D.DOMAINS.items():
        for layer in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            add_zone(board, layer, board.FindNet(gnd), domain_poly(dom), prio=0, name=f"{dom} pour")
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(ROUTED), board, True)
    write_project(ROUTED)
    print("saved", ROUTED.name)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("place", "all"):
        place()
    if what in ("route", "all"):
        b = route(int(os.environ.get("FR_PASSES", "60")), int(os.environ.get("FR_MINUTES", "25")))
        finish(b)
