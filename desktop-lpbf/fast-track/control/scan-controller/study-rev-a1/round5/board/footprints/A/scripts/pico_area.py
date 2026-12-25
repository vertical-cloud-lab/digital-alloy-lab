#!/usr/bin/env python3
"""Round-4 board, area under the Pico 2 (A1): paste aperture centers, what copper lies under the unused test point TP7,
vias and other parts' pads under the module, and the USB end against the board edge. Read-only."""
import pcbnew, math
BOARD = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/round4/scan-controller.kicad_pcb"
b = pcbnew.LoadBoard(BOARD)
mm = pcbnew.ToMM
fp = b.FindFootprintByReference("A1")
print("A1 at", mm(fp.GetPosition().x), mm(fp.GetPosition().y), "rot", fp.GetOrientationDegrees())
# 1. paste-only pads: shape center = position + rotated offset
n = 0
for pad in fp.Pads():
    lays = [b.GetLayerName(l) for l in pad.GetLayerSet().Seq()]
    if lays == ["F.Paste"]:
        pos = pad.GetPosition(); c = pad.ShapePos(pcbnew.F_Paste) if hasattr(pad, "ShapePos") else None
        off = pad.GetOffset(pcbnew.F_Paste) if True else None
        bb = pad.GetBoundingBox()
        if n < 3 or n in (20, 21, 22, 23):
            print(f"  paste pad pos ({mm(pos.x):.3f},{mm(pos.y):.3f}) offset ({mm(off.x):.2f},{mm(off.y):.2f}) shape center ({mm(c.x):.3f},{mm(c.y):.3f}) bbox x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")
        n += 1
print("  paste-only pads:", n)
p1 = [p for p in fp.Pads() if p.GetNumber() == "1"][0]
bb = p1.GetBoundingBox()
print(f"  copper pad 1 bbox x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")
p2 = [p for p in fp.Pads() if p.GetNumber() == "2"][0]
bb = p2.GetBoundingBox()
print(f"  copper pad 2 bbox x {mm(bb.GetLeft()):.3f}..{mm(bb.GetRight()):.3f} y {mm(bb.GetTop()):.3f}..{mm(bb.GetBottom()):.3f}")

# 2. module body rectangle on the board and TP7
x0, x1, y0, y1 = 113.7, 164.7, 5.0, 26.0
tp7 = (139.2 + 5.0, 15.5 + 1.0)   # footprint (1.0,-5.0) -> board (x = 139.2 - ly, y = 15.5 + lx)
print("TP7 (no pad in the footprint) would sit at board", tp7)
def near(pt, q, r): return math.hypot(pt[0]-q[0], pt[1]-q[1]) <= r
print("vias under the module body:")
nv = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); x, y = mm(p.x), mm(p.y)
        if x0 <= x <= x1 and y0 <= y <= y1:
            nv += 1
            try:
                tent = (t.IsTented(pcbnew.F_Mask), t.IsTented(pcbnew.B_Mask))
            except Exception as e:
                tent = "?"
            d = math.hypot(x - tp7[0], y - tp7[1])
            print(f"  via ({x:.3f},{y:.3f}) dia {mm(t.GetWidth(pcbnew.F_Cu)):.2f} drill {mm(t.GetDrillValue()):.2f} net {t.GetNetname()} tented(F,B)={tent} dist to TP7 {d:.2f}")
print("  count", nv)
print("F.Cu track segments within 1.2 mm of TP7 center:")
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetLayerName() == "F.Cu":
        s, e = t.GetStart(), t.GetEnd()
        ax, ay, bx, by = mm(s.x), mm(s.y), mm(e.x), mm(e.y)
        # distance point-segment
        px, py = tp7; dx, dy = bx-ax, by-ay
        L2 = dx*dx + dy*dy
        u = 0 if L2 == 0 else max(0, min(1, ((px-ax)*dx + (py-ay)*dy)/L2))
        d = math.hypot(px-(ax+u*dx), py-(ay+u*dy))
        if d <= 1.2:
            print(f"  track ({ax:.2f},{ay:.2f})-({bx:.2f},{by:.2f}) w {mm(t.GetWidth()):.2f} net {t.GetNetname()} dist {d:.2f}")
print("zones on F.Cu covering TP7:")
for z in b.Zones():
    if z.IsOnLayer(pcbnew.F_Cu):
        try:
            hit = z.HitTestFilledArea(pcbnew.F_Cu, pcbnew.VECTOR2I(pcbnew.FromMM(tp7[0]), pcbnew.FromMM(tp7[1])))
        except Exception as ex:
            hit = "?" + repr(ex)[:60]
        print(f"  zone net {z.GetNetname()} name '{z.GetZoneName()}' keepout={z.GetIsRuleArea()} filled-at-TP7={hit}")
print("other footprints with pads or courtyard inside the module body rectangle (F side):")
for f in b.GetFootprints():
    if f.GetReference() == "A1": continue
    for pad in f.Pads():
        p = pad.GetPosition(); x, y = mm(p.x), mm(p.y)
        if x0 <= x <= x1 and y0 <= y <= y1:
            print(f"  {f.GetReference()} pad {pad.GetNumber()} at ({x:.2f},{y:.2f}) layers {[b.GetLayerName(l) for l in pad.GetLayerSet().Seq() if not b.GetLayerName(l).startswith('In')]}")
# 3. board outline bbox
bb = b.GetBoardEdgesBoundingBox()
print("board edges bbox x", mm(bb.GetLeft()), mm(bb.GetRight()), "y", mm(bb.GetTop()), mm(bb.GetBottom()))
