"""More checklist checks on a routed board (read-only): stale zone fills, via tenting, connector pin use, protection
order along the copper, mounting-hole keep-clear, how through-hole pads join the pours, outline corners.

    python3 check_more.py board.kicad_pcb out.json
"""
import collections, json, math, sys
import pcbnew
from shapely.geometry import Point
from shapely.ops import unary_union
from geom import Board, mm, poly_set, CU
import power_net

path = sys.argv[1]
B = Board(path); b = B.b; OUT = {}

# 1. are the saved zone fills current? refill in memory and compare the filled area of every zone and layer
before = {}
for i, z in enumerate(b.Zones()):
    if z.GetIsRuleArea(): continue
    for name, lid in CU.items():
        if z.IsOnLayer(lid):
            before[(i, name)] = z.GetFilledPolysList(lid).Area() / 1e12
b2 = pcbnew.LoadBoard(path)
pcbnew.ZONE_FILLER(b2).Fill(b2.Zones())
diffs = []
for i, z in enumerate(b2.Zones()):
    if z.GetIsRuleArea(): continue
    for name, lid in CU.items():
        if z.IsOnLayer(lid):
            a = z.GetFilledPolysList(lid).Area() / 1e12
            if abs(a - before[(i, name)]) > 0.01:
                diffs.append(dict(zone=z.GetNetname(), layer=name, saved_mm2=round(before[(i, name)], 3), refilled_mm2=round(a, 3)))
OUT["zone_fill_current"] = dict(zones_layers=len(before), changed_by_refill=diffs)

# 2. via tenting: any via with a mask opening on either side
ds = b.GetDesignSettings()
tent = collections.Counter()
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        tent[(t.IsOnLayer(pcbnew.F_Mask), t.IsOnLayer(pcbnew.B_Mask))] += 1
OUT["via_mask_openings_front_back"] = {str(k): v for k, v in tent.items()}

# 3. connector pins: net of every pad of J2 (DB-25) and the others
OUT["connector_pins"] = {r: {p["num"]: p["net"] for p in B.pads if p["ref"] == r} for r in ("J1", "J2", "J3", "J4", "J9", "J7", "JP1", "JP2", "J6")}

# 4. protection order: copper path length from the connector pin to the clamp and to the first other part
def paths(net, src):
    n = power_net.extract(B, net)
    res = {}
    for p in n["pads"]:
        if p != src:
            r = power_net.path(n, src, p)
            res[p] = r["mm"] if r else None
    return res
prot = {}
for net, src in (("CLK_P", "J2.14"), ("CLK_N", "J2.1"), ("SYNC_P", "J2.15"), ("SYNC_N", "J2.2"), ("X_P", "J2.16"), ("X_N", "J2.3"), ("Y_P", "J2.17"), ("Y_N", "J2.4"),
                 ("ST_P", "J2.19"), ("ST_N", "J2.6"), ("GATE_OUT", "J3.1"), ("AOUT", "J3.3"), ("+24V_IN", "J1.1"), ("+24V", "D1.1"),
                 ("FIN1", "J4.1"), ("FIN4", "J4.4"), ("BTN_RC", "J9.1")):
    try:
        prot[f"{net} from {src}"] = dict(sorted(paths(net, src).items(), key=lambda kv: (kv[1] is None, kv[1])))
    except Exception as e:
        prot[f"{net} from {src}"] = f"failed: {e}"
OUT["copper_path_from_connector_mm"] = prot

# 5. mounting holes: what lies within the screw head / standoff circle (3.5 mm radius) on each side, other than the hole's own pad
mh = []
for ref, f in B.fp.items():
    if not ref.startswith("MH"): continue
    c = Point(mm(f.GetPosition().x), mm(f.GetPosition().y))
    own = {p["net"] for p in B.pads if p["ref"] == ref}
    row = dict(ref=ref, at=[c.x, c.y], net=sorted(own), to_edge_mm=round(B.outline.exterior.distance(c), 2))
    for layer in ("F.Cu", "B.Cu"):
        near = []
        for net, kind, shp in B.copper(layer, with_zones=False):
            if kind.startswith(f"pad {ref}:"): continue
            d = shp.distance(c)
            if d < 4.5: near.append((round(d, 2), kind, net))
        row[layer + "_tracks_pads_vias_within_4.5mm"] = sorted(near)[:5]
        row[layer + "_pour_mm"] = round(min((shp.distance(c) for n, shp in B.zones[layer]), default=99), 2)
    crt = []
    for r2, f2 in B.fp.items():
        if r2 == ref: continue
        cy = f2.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount():
            d = unary_union(poly_set(cy)).distance(c)
            if d < 6: crt.append((round(d, 2), r2))
    row["courtyards_within_6mm"] = sorted(crt)
    mh.append(row)
OUT["mounting_holes"] = sorted(mh, key=lambda r: r["ref"])

# 6. through-hole pads on a pour or plane: spokes or solid? (zone setting, and any per-pad override)
zc = collections.Counter()
for z in b.Zones():
    if not z.GetIsRuleArea():
        zc[(z.GetNetname(), z.GetPadConnection(), round(mm(z.GetThermalReliefSpokeWidth()), 2), round(mm(z.GetThermalReliefGap()), 2))] += 1
over = collections.Counter()
for f in b.GetFootprints():
    for p in f.Pads():
        over[(p.GetLocalZoneConnection(), p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)] += 1
OUT["zone_pad_connection"] = dict(zones={str(k): v for k, v in zc.items()}, pad_overrides={str(k): v for k, v in over.items()},
                                  legend="ZONE_CONNECTION: -1 inherited, 0 none, 1 thermal spokes, 2 solid, 3 spokes for through-hole only")

# 7. outline: every Edge.Cuts item
edges = []
for g in b.GetDrawings():
    if b.GetLayerName(g.GetLayer()) == "Edge.Cuts":
        d = dict(shape=g.ShowShape(), start=[round(mm(g.GetStart().x), 3), round(mm(g.GetStart().y), 3)], end=[round(mm(g.GetEnd().x), 3), round(mm(g.GetEnd().y), 3)], w=mm(g.GetWidth()))
        if g.ShowShape() == "Arc": d["radius"] = round(mm(g.GetRadius()), 3)
        edges.append(d)
OUT["outline"] = edges
json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
for k in ("zone_fill_current", "via_mask_openings_front_back", "zone_pad_connection", "outline"): print(k, json.dumps(OUT[k], default=str)[:900])
print("J2:", {k: v for k, v in sorted(OUT["connector_pins"]["J2"].items(), key=lambda kv: (len(kv[0]), kv[0]))})
for k, v in OUT["copper_path_from_connector_mm"].items(): print(k, v)
for m in OUT["mounting_holes"]: print(m)
