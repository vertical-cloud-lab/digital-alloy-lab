"""Layout checks on a routed KiCad board, each one a rule from the review checklist (read-only).

    python3 check_layout.py board.kicad_pcb out.json

Checks: decoupling distance, reference copper under every track, isolation barriers, power track widths,
protection order at connectors, mounting-hole keep-clear, silkscreen text sizes, through-hole fits, test points.
Needs KiCad's pcbnew and shapely. Distances in mm.
"""
import collections
import json
import math
import sys

import pcbnew
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

from geom import Board, mm

B = Board(sys.argv[1])
OUT = {}
PADS = collections.defaultdict(list)
for p in B.pads:
    PADS[p["ref"]].append(p)
GROUNDS = {"GND", "GND_H", "GND_L", "0V_F"}
RAILS = {"+24V_IN", "+24V_F", "+24V", "+5V", "VSYS", "+3V3", "+3V3_AUX", "+5V_H", "+3V3_H", "+12V_L", "+5V_L"}


def pad_center_dist(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def pad_edge_dist(a, b, layer="F.Cu"):
    if layer in a["shapes"] and layer in b["shapes"]:
        return a["shapes"][layer].distance(b["shapes"][layer])
    return pad_center_dist(a, b)


# ---------------------------------------------------------------------------------------------------------------
# 1. Decoupling: every IC supply pin has a capacitor on the same rail close by, and that capacitor's other pad is
#    on the IC's own ground.
caps = [r for r in PADS if r.startswith("C") and not PADS[r][0]["dnp"]]
ics = [r for r in PADS if (r.startswith("U") or r.startswith("PS") or r == "A1") and not PADS[r][0]["dnp"]]
dec = []
for r in sorted(ics):
    gnds = {p["net"] for p in PADS[r] if p["net"] in GROUNDS}
    for p in PADS[r]:
        if p["net"] not in RAILS:
            continue
        best = None
        for c in caps:
            cp = PADS[c]
            if len(cp) != 2:
                continue
            for k in (0, 1):
                if cp[k]["net"] == p["net"] and cp[1 - k]["net"] in GROUNDS:
                    d = pad_edge_dist(p, cp[k])
                    if best is None or d < best["edge_mm"]:
                        best = dict(cap=c, edge_mm=round(d, 2), center_mm=round(pad_center_dist(p, cp[k]), 2), cap_gnd=cp[1 - k]["net"],
                                    cap_value=B.fp[c].GetValue())
        dec.append(dict(ref=r, pin=p["num"], net=p["net"], ic_grounds=sorted(gnds), **(best or dict(cap=None, edge_mm=None))))
OUT["decoupling"] = dec

# ---------------------------------------------------------------------------------------------------------------
# 2. Reference copper: under (or over) every track, is there ground copper on the nearest other layer?
#    JLC04161H-7628: F.Cu-In1.Cu 0.21 mm, In1.Cu-In2.Cu 1.065 mm, In2.Cu-B.Cu 0.21 mm, so the reference of F.Cu is
#    In1.Cu, of In2.Cu is B.Cu and of B.Cu is In2.Cu.
REF = {"F.Cu": "In1.Cu", "In2.Cu": "B.Cu", "B.Cu": "In2.Cu", "In1.Cu": "F.Cu"}
ref_union = {l: B.zone_union(l, GROUNDS) for l in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")}
per_net = collections.defaultdict(lambda: dict(length=0.0, uncovered=0.0, by_layer=collections.Counter(), gaps=[]))
for t in B.tracks:
    ref = ref_union[REF[t["layer"]]]
    miss = t["line"].difference(ref)
    n = per_net[t["net"]]
    n["length"] += t["len"]
    n["by_layer"][t["layer"]] += t["len"]
    if not miss.is_empty and miss.length > 0.05:
        n["uncovered"] += miss.length
        c = miss.centroid
        n["gaps"].append(dict(layer=t["layer"], mm=round(miss.length, 2), at=[round(c.x, 2), round(c.y, 2)]))
OUT["reference"] = {k: dict(length=round(v["length"], 1), uncovered=round(v["uncovered"], 2), by_layer={a: round(b, 1) for a, b in v["by_layer"].items()},
                            gaps=sorted(v["gaps"], key=lambda g: -g["mm"])[:6]) for k, v in per_net.items()}

# ---------------------------------------------------------------------------------------------------------------
# 3. Isolation barriers: copper inside the keep-out bands, and the smallest gap between copper of two domains.
dom_of_ground = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}
bar = dict(keepouts=len(B.keepouts), copper_in_keepout=[])
ko = unary_union([k["poly"] for k in B.keepouts]) if B.keepouts else None
for layer in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    for net, kind, shp in B.copper(layer):
        if ko is not None and shp.intersects(ko):
            a = shp.intersection(ko).area
            if a > 1e-4:
                bar["copper_in_keepout"].append(dict(layer=layer, net=net, kind=kind, mm2=round(a, 4)))
OUT["barrier_keepout"] = dict(keepouts=bar["keepouts"], hits=len(bar["copper_in_keepout"]),
                              by_kind=dict(collections.Counter(h["kind"].split()[0] + ("" if not h["kind"].startswith("pad") else " " + h["kind"].split()[1].split(":")[0]) for h in bar["copper_in_keepout"])))
# plane overlap between layers: does one domain's copper lie over another domain's copper on a different layer?
zone_dom = {l: {d: B.zone_union(l, {g}) for g, d in dom_of_ground.items()} for l in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")}
overlap = []
gaps = {}
for la in zone_dom:
    for lb in zone_dom:
        for da in dom_of_ground.values():
            for db in dom_of_ground.values():
                if da < db:
                    a, b = zone_dom[la][da], zone_dom[lb][db]
                    if a.is_empty or b.is_empty:
                        continue
                    inter = a.intersection(b).area
                    if inter > 1e-3:
                        overlap.append(dict(layers=[la, lb], domains=[da, db], mm2=round(inter, 3)))
                    key = f"{da}-{db}"
                    d = a.distance(b)
                    if key not in gaps or d < gaps[key]["mm"]:
                        gaps[key] = dict(mm=round(d, 3), layers=[la, lb])
OUT["barrier_planes"] = dict(overlaps=overlap, smallest_gap_between_ground_pours=gaps)

# ---------------------------------------------------------------------------------------------------------------
# 4. Power tracks: the narrowest track on each rail, per layer, with the IPC-2221 10 K current for that width.
def ipc2221(width_mm, layer, dt=10.0):
    oz = 1.0 if layer in ("F.Cu", "B.Cu") else 0.5
    area_mil2 = (width_mm / 0.0254) * (oz * 1.378)
    return (0.048 if layer in ("F.Cu", "B.Cu") else 0.024) * dt ** 0.44 * area_mil2 ** 0.725


pw = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.Counter()))
for t in B.tracks:
    if t["net"] in RAILS or t["net"] in {"BUCK_SW", "AOUT", "GATE_OUT", "GATE_DRV_L"}:
        pw[t["net"]][t["layer"]][round(t["w"], 2)] += t["len"]
OUT["power_tracks"] = {n: {l: dict(narrowest_mm=min(c), length_at_narrowest_mm=round(c[min(c)], 1), ipc2221_10K_A=round(ipc2221(min(c), l), 2),
                                   widths={str(w): round(x, 1) for w, x in sorted(c.items())}) for l, c in ls.items()} for n, ls in pw.items()}

# ---------------------------------------------------------------------------------------------------------------
# 5. Protection order: from each connector pin, the clamp should be nearer than what it protects.
prot = []
CONN = [r for r in PADS if r.startswith("J") and not PADS[r][0]["dnp"]]
by_net = collections.defaultdict(list)
for p in B.pads:
    if p["net"]:
        by_net[p["net"]].append(p)
for j in sorted(CONN):
    for p in PADS[j]:
        if not p["net"] or p["net"] in GROUNDS or p["net"].startswith("CHASSIS"):
            continue
        others = [q for q in by_net[p["net"]] if q["ref"] != j and not q["dnp"]]
        row = dict(conn=j, pin=p["num"], net=p["net"], parts=sorted((round(pad_center_dist(p, q), 1), q["ref"]) for q in others))
        prot.append(row)
OUT["connector_first_parts"] = prot

# ---------------------------------------------------------------------------------------------------------------
# 6. Mounting holes: nearest copper of another net and nearest part body (courtyard) to each hole's center.
mh = []
court = {}
for ref, f in B.fp.items():
    for lid in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = f.GetCourtyard(lid)
        if c.OutlineCount():
            from geom import poly_set
            court[ref] = unary_union(poly_set(c))
for ref in sorted(r for r in PADS if r.startswith("MH")):
    p = PADS[ref][0]
    c = Point(p["x"], p["y"])
    near_part = min(((court[r].distance(c), r) for r in court if r != ref), default=(None, None))
    near_cu = {}
    for layer in ("F.Cu", "B.Cu"):
        best = (99, None)
        for net, kind, shp in B.copper(layer, with_zones=False):
            if kind.startswith(f"pad {ref}:") or net == p["net"] and net:
                continue
            d = shp.distance(c)
            if d < best[0]:
                best = (d, f"{kind} {net}")
        zd = min((shp.distance(c), n) for n, shp in B.zones[layer]) if B.zones[layer] else (None, None)
        near_cu[layer] = dict(track_pad_via_mm=round(best[0], 2), what=best[1], pour_mm=round(zd[0], 2), pour_net=zd[1])
    pad_r = max(p["sx"], p["sy"]) / 2
    mh.append(dict(ref=ref, net=p["net"], at=[p["x"], p["y"]], drill=p["drill"][0], pad_d=round(2 * pad_r, 2), nearest_courtyard_mm=round(near_part[0], 2),
                   nearest_part=near_part[1], copper=near_cu, to_edge_mm=round(B.outline.exterior.distance(c), 2)))
OUT["mounting_holes"] = mh

# ---------------------------------------------------------------------------------------------------------------
# 7. Silkscreen text: height and stroke of every text item on the silkscreen layers (board text and footprint fields).
silk = []
b = B.b
for g in b.GetDrawings():
    if g.GetClass() == "PCB_TEXT" and b.GetLayerName(g.GetLayer()) in ("F.Silkscreen", "B.Silkscreen"):
        silk.append(dict(text=g.GetText(), h=mm(g.GetTextHeight()), w=mm(g.GetTextWidth()), stroke=mm(g.GetTextThickness()), owner="board",
                         at=[round(mm(g.GetPosition().x), 1), round(mm(g.GetPosition().y), 1)]))
for ref, f in B.fp.items():
    for fld in list(f.GetFields()):
        if fld.IsVisible() and b.GetLayerName(fld.GetLayer()) in ("F.Silkscreen", "B.Silkscreen"):
            silk.append(dict(text=fld.GetText(), h=mm(fld.GetTextHeight()), w=mm(fld.GetTextWidth()), stroke=mm(fld.GetTextThickness()), owner=ref))
    for g in f.GraphicalItems():
        if g.GetClass() == "PCB_TEXT" and b.GetLayerName(g.GetLayer()) in ("F.Silkscreen", "B.Silkscreen"):
            silk.append(dict(text=g.GetText(), h=mm(g.GetTextHeight()), w=mm(g.GetTextWidth()), stroke=mm(g.GetTextThickness()), owner=ref))
OUT["silk_text"] = dict(count=len(silk), heights=dict(collections.Counter(round(s["h"], 2) for s in silk)), strokes=dict(collections.Counter(round(s["stroke"], 3) for s in silk)),
                        board_text=[s for s in silk if s["owner"] == "board"],
                        refs_hidden=sorted(r for r, f in B.fp.items() if not f.Reference().IsVisible() or b.GetLayerName(f.Reference().GetLayer()) not in ("F.Silkscreen", "B.Silkscreen")))

# ---------------------------------------------------------------------------------------------------------------
# 8. Through-hole pads: hole, ring and how they join the planes.
tht = collections.defaultdict(list)
for p in B.pads:
    if p["tht"]:
        ring = (min(p["sx"], p["sy"]) - max(p["drill"])) / 2
        tht[p["ref"]].append(dict(pin=p["num"], net=p["net"], drill=p["drill"][0], pad=[p["sx"], p["sy"]], ring_min=round(ring, 3)))
OUT["tht"] = {r: dict(pins=len(v), drill=sorted({x["drill"] for x in v}), ring_min=min(x["ring_min"] for x in v), fp=B.fp[r].GetFPIDAsString(), dnp=B.fp[r].IsDNP()) for r, v in tht.items()}

# ---------------------------------------------------------------------------------------------------------------
# 9. Test points: which nets have one, and which rails and grounds do not.
tps = {p["net"]: p["ref"] for p in B.pads if p["ref"].startswith("TP")}
OUT["test_points"] = dict(nets=tps, rails_without=sorted(n for n in RAILS if n not in tps and n in by_net), grounds_without=sorted(g for g in GROUNDS if g not in tps))

json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
print("written", sys.argv[2])
