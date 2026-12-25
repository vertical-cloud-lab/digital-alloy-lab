import sys, math
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
fp = b.FindFootprintByReference("U22")
print("U22 at", pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y), "rot", fp.GetOrientationDegrees())
tab = None
for p in fp.Pads():
    bb = p.GetBoundingBox()
    print("  pad", p.GetNumber(), p.GetNetname(), "center (%.3f, %.3f) size %.2f x %.2f" % (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)),
          "zone connection:", p.GetLocalZoneConnection())
    if p.GetNumber() == "2" and (tab is None or p.GetSize().x * p.GetSize().y > tab.GetSize().x * tab.GetSize().y):
        tab = p
tx, ty = tab.GetPosition().x, tab.GetPosition().y
print("tab pad:", pcbnew.ToMM(tx), pcbnew.ToMM(ty))
for z in b.Zones():
    if z.GetNetname() == "GND_L":
        bb = z.GetBoundingBox()
        print("zone GND_L layers", [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], "pad connection:", z.GetPadConnection(),
              "thermal gap %.2f spoke %.2f" % (pcbnew.ToMM(z.GetThermalReliefGap()), pcbnew.ToMM(z.GetThermalReliefSpokeWidth())),
              "bbox x %.1f..%.1f y %.1f..%.1f" % (pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())),
              "filled area mm2: %.0f" % (z.GetFilledArea() / 1e12) if hasattr(z, "GetFilledArea") else "")
print("ZONE_CONNECTION enum: INHERITED=%d NONE=%d THERMAL=%d FULL=%d" % (pcbnew.ZONE_CONNECTION_INHERITED, pcbnew.ZONE_CONNECTION_NONE, pcbnew.ZONE_CONNECTION_THERMAL, pcbnew.ZONE_CONNECTION_FULL))
n = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND_L":
        d = math.hypot(t.GetPosition().x - tx, t.GetPosition().y - ty) / 1e6
        if d < 8:
            n += 1
            print("  GND_L via at (%.2f, %.2f) d=%.2f mm drill %.2f" % (pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y), d, pcbnew.ToMM(t.GetDrillValue())))
print("GND_L vias within 8 mm of the tab:", n)
