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
RULES = dict(clearance=0.2, track=0.2, via=0.6, drill=0.3, edge=0.5)
CLASSES = {
    "Default": dict(clearance=0.2, track=0.2, via=0.6, drill=0.3),
    "Power": dict(clearance=0.25, track=0.5, via=0.8, drill=0.4),
    "Entry": dict(clearance=0.5, track=0.8, via=0.8, drill=0.4),        # 24 V before the buck (surge to ~94 V)
    "RS422": dict(clearance=0.2, track=0.25, via=0.6, drill=0.3, dp_gap=0.2),
}
ENTRY_NETS = {"+24V_IN", "+24V_F", "+24V", "BUCK_SW"}
POWER_NETS = (D.POWER_NETS - ENTRY_NETS) | {"+3V3_AUX"}
RS422_NETS = {n for pr in D.PAIRS for n in pr}


def netclass_of(n):
    if n in ENTRY_NETS:
        return "Entry"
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


def pack(fp, region, occ, margin=0.35, step=0.5):
    """First fit, reading order, inside region; fp is already at orientation 0 at (0, 0)."""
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
    for p in D.PARTS:
        fp = load_fp(p.footprint)
        fp.SetReference(p.ref)
        fp.SetValue(p.value)
        fp.Reference().SetTextSize(V(0.8, 0.8))
        fp.Reference().SetTextThickness(mm(0.12))
        fp.Value().SetVisible(False)
        if p.lcsc:
            fp.SetField("LCSC", p.lcsc)
        if p.mpn:
            fp.SetField("MPN", p.mpn)
        if p.ref.startswith(("TP", "MH")):
            fp.SetExcludedFromBOM(True)
            fp.SetExcludedFromPosFiles(True)
            fp.SetBoardOnly(True)
        if p.dnp:
            fp.SetDNP(True)
            fp.SetExcludedFromPosFiles(True)
        for pad in fp.Pads():
            n = p.pins.get(pad.GetNumber())
            if n:
                pad.SetNet(netinfo[n])
        board.Add(fp)
        fps[p.ref] = fp
        if p.pos is None:
            deferred.append(p)
            continue
        x, y, how = p.pos
        if how == "edge":                         # DB-25: x = shell center, y = board edge
            fp.SetOrientationDegrees(0)
            fp.SetPosition(V(x + 16.62, y - 9.90))
        elif how == "usb+x":
            def pred(f, cx, cy):
                b = bbox_mm(f)
                return abs(b[2] - cx - 27.3) < 0.6        # the USB end (27.3 from the center) points to +x
            orient(fp, (x, y), pred)
        elif how == "side1_up":
            n_side2 = {"SOIC-16W": "9", "SOIC-8": "5", "SMDIP-8": "5"}
            key = next(k for k in n_side2 if k in p.footprint)
            orient(fp, (x, y), lambda f, cx, cy: pad_xy(f, "1")[1] < cy - 1 and pad_xy(f, n_side2[key])[1] > cy + 1)
        elif how == "pins_down":
            orient(fp, (x, y), lambda f, cx, cy: pad_xy(f, "1")[1] < pad_xy(f, "4")[1] - 7)
        elif how == "led_down":
            orient(fp, (x, y), lambda f, cx, cy: pad_xy(f, "1")[1] > cy + 1 and pad_xy(f, "4")[1] < cy - 1)
        elif p.ref in ("J1", "J3", "J4"):        # pluggable headers: x = center, opening flush with the edge
            n = len([k for k in p.pins])
            pitch = 5.08 if p.ref == "J1" else 3.81
            fp.SetOrientationDegrees(0)
            fp.SetPosition(V(0, 0))
            bot = bbox_mm(fp)[3]
            fp.SetPosition(V(x - (n - 1) * pitch / 2, D.BOARD_H + 0.05 - bot))
        else:
            fp.SetOrientationDegrees(how)
            fp.SetPosition(V(x, y))
        b = bbox_mm(fp)
        occ.mark((b[0] - 0.3, b[1] - 0.3, b[2] + 0.3, b[3] + 0.3))
        placed.append(p.ref)

    misses = []
    for p in deferred:
        fp = fps[p.ref]
        fp.SetOrientationDegrees(0)
        if not pack(fp, D.REGIONS[p.block], occ):
            if not pack(fp, D.REGIONS[p.block], occ, margin=0.15, step=0.25):
                misses.append(p.ref)
    if misses:
        print("NOT PLACED (region full):", misses)

    # ground planes on In1 per domain, and pours on F/In2/B (lower priority) after routing
    def rect_zone(layer, net, rects, prio=0, name=""):
        for (x0, y0, x1, y1) in rects:
            z = pcbnew.ZONE(board)
            z.SetLayer(layer)
            z.SetNet(netinfo[net])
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
            for (px, py) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                o.Append(mm(px), mm(py))
            board.Add(z)
    for dom, (gnd, rects) in D.DOMAINS.items():
        rect_zone(pcbnew.In1_Cu, gnd, rects, prio=1, name=f"{dom} plane")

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
    mods = sorted(to_mm(fps[r].GetPosition().x) for r in ("PS1", "PS2"))
    xs = [0.0]
    for mx in mods:
        xs += [mx - 1.9, mx + 1.9]
    xs.append(D.BAR_X["B3"] + hw)
    for i in range(0, len(xs), 2):
        keepout(xs[i], D.BAR_H - hw, xs[i + 1], D.BAR_H + hw, f"Isolation barrier H{i // 2}")
    for mx in mods:
        keepout(mx - 1.9, D.BAR_H - 0.22, mx + 1.9, D.BAR_H + 0.22, "Isolation barrier, between module pins")
    for k, x in D.BAR_X.items():
        keepout(x - hw, D.BAR_H - hw, x + hw, H, f"Isolation barrier {k}")

    silkscreen(board)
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


def silkscreen(board):
    hw = D.BAR_HW
    def line(a, b, layer=pcbnew.F_SilkS, w=0.15):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(layer)
        s.SetWidth(mm(w))
        s.SetStart(V(*a))
        s.SetEnd(V(*b))
        board.Add(s)
    # dashed barrier lines on the silkscreen
    def dashed(a, b):
        L = math.dist(a, b)
        n = int(L / 2.0)
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1.0, (i + 1) / n)
            line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1))
    dashed((0.5, D.BAR_H), (D.BAR_X["B3"], D.BAR_H))
    for x in D.BAR_X.values():
        dashed((x, D.BAR_H), (x, 94.0 if x == D.BAR_X["B1"] else 99.5))
    text(board, "FT-1 SCAN CONTROLLER  rev A (draft)", 56.0, 2.6, 1.5, bold=True)
    text(board, "issue 551  BYU Vertical Cloud Lab  2026-12", 56.0, 5.0, 1.0)
    text(board, "LOGIC", 35.0, 46.8, 1.3, bold=True)
    text(board, "ISOLATION BARRIER", 60.0, D.BAR_H, 0.9)
    text(board, "HEAD (isolated)", 41.0, 53.3, 1.2, bold=True)
    text(board, "LASER (isolated)", 99.0, 89.0, 1.0, bold=True)
    text(board, "FIELD 24V IN", 128.5, 88.0, 1.0, bold=True)
    text(board, "XY2-100 to hurrySCAN 25", 37.0, 84.2, 1.0)
    text(board, "GATE GND AOUT GND", 99.0, 90.6, 0.8)
    text(board, "IN1 IN2 IN3 IN4 0V", 128.5, 89.6, 0.8)
    text(board, "24V + -", 154.3, 87.6, 1.0, bold=True)
    text(board, "USB", 162.5, 30.0, 1.0, angle=90)


def check_domains(board):
    """No net may have pads in two ground domains, except across the isolators/optos/modules by design."""
    dom = D.domain_of_net()
    bad = {n: d for n, d in dom.items() if len(d - {"CHASSIS"}) > 1}
    return bad


def place():
    board, fps, misses = build()
    pcbnew.SaveBoard(str(UNROUTED), board, True)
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
    # copper pours on the outer layers and In2, one per domain, under the In1 planes' priority
    netinfo = {n.GetNetname(): n for n in board.GetNetsByName().values()} if hasattr(board, "GetNetsByName") else {}
    for dom, (gnd, rects) in D.DOMAINS.items():
        ni = board.FindNet(gnd)
        for layer in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            for (x0, y0, x1, y1) in rects:
                z = pcbnew.ZONE(board)
                z.SetLayer(layer)
                z.SetNet(ni)
                z.SetAssignedPriority(0)
                z.SetLocalClearance(mm(0.3))
                z.SetMinThickness(mm(0.2))
                z.SetThermalReliefGap(mm(0.3))
                z.SetThermalReliefSpokeWidth(mm(0.4))
                z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
                z.SetZoneName(f"{dom} pour")
                o = z.Outline()
                o.NewOutline()
                for (px, py) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                    o.Append(mm(px), mm(py))
                board.Add(z)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pcbnew.SaveBoard(str(ROUTED), board, True)
    print("saved", ROUTED.name)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("place", "all"):
        place()
    if what in ("route", "all"):
        b = route(int(os.environ.get("FR_PASSES", "60")), int(os.environ.get("FR_MINUTES", "25")))
        finish(b)
