#!/usr/bin/env python3
"""Checks of round3.kicad_pcb that do not rely on the build's own bookkeeping.

    python3 check_round3.py [--skip-drc]

Reads round3.kicad_pcb (beside this script) and round 2's board (copied to a temporary folder, never written), and
writes out/check_round3.json, out/drc_round3.json, out/drc_round2.json, out/adjacency.csv, out/new_parts.csv and
out/edits_to_round2.csv.
Needs KiCad 9's pcbnew and kicad-cli, and shapely.

 1. KiCad's DRC of round 3 and of round 2 with the same command, and the difference between the two.
 2. Netlist: every pad's net and every part's value and footprint against kicad/design.py + round3/circuit_a1.py.
    Round 2's board is compared with design.py alone first, which shows the comparison itself is sound.
 3. What changed in round 2's items, found by KiCad's item UUIDs, against the edits the build logged.
 4. Connectivity: every signal net in one piece (union-find over pads, tracks and vias); every new ground pad's via
    inside its plane's copper.
 5. Clearances, shorts and holes measured with shapely (pads, tracks, vias, zone copper), not KiCad's DRC engine.
 6. Isolation: every new item inside its own domain's area and clear of the barrier rule areas; the smallest
    copper-to-copper distance between domains, round 2 against round 3.
 7. Adjacency of channel A, channel B and +3V3 copper, with what the solder-fault study modeled for each net pair.
 8. Path lengths of the gate chain and the decoupling distances of the new ICs.
 9. BOM and placement lines of the new parts.
"""
import collections
import csv
import hashlib
import heapq
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
STUDY, SC = HERE.parents[2], HERE.parents[3]
sys.path[:0] = [str(HERE), str(SC / "kicad"), str(STUDY / "round3")]

import pcbnew                                        # noqa: E402
from shapely.geometry import LineString, Point, Polygon   # noqa: E402
from shapely.ops import nearest_points, unary_union  # noqa: E402
from shapely.prepared import prep                    # noqa: E402
from shapely.strtree import STRtree             # noqa: E402
import design as D                                   # noqa: E402

OUT = HERE / "out"
CU = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
GROUNDS = {"GND": "LOGIC", "GND_H": "HEAD", "GND_L": "LASER", "0V_F": "FIELD"}
RES = {}                    # everything that goes into out/check_round3.json
FAIL = []                   # one line per failed check


def mm(v):
    return v / 1e6


def r4(v):
    return round(v, 4)


def xy(p):
    return (r4(mm(p.x)), r4(mm(p.y)))


def snapshot():
    return {p.ref: dict(value=p.value, footprint=p.footprint, pins=dict(p.pins), dnp=bool(p.dnp), lcsc=p.lcsc or "",
                        mpn=getattr(p, "mpn", "") or "", domain=p.domain, note=getattr(p, "note", "") or "")
            for p in D.PARTS}


PARTS2 = snapshot()
import circuit_a1           # noqa: E402,F401  (edits D.PARTS in place)
PARTS3 = snapshot()


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (": " + detail if detail else ""), flush=True)
    if not ok:
        FAIL.append(name + (": " + detail if detail else ""))
    return ok


# ---------------------------------------------------------------------------------------------------- board reading
def polys(sps):
    out = []
    for i in range(sps.OutlineCount()):
        ol = sps.Outline(i)
        shell = [(mm(ol.CPoint(k).x), mm(ol.CPoint(k).y)) for k in range(ol.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            hl = sps.Hole(i, h)
            pts = [(mm(hl.CPoint(k).x), mm(hl.CPoint(k).y)) for k in range(hl.PointCount())]
            if len(pts) >= 3:
                holes.append(pts)
        if len(shell) >= 3:
            p = Polygon(shell, holes)
            out.append(p if p.is_valid else p.buffer(0))
    return out


class Item:
    __slots__ = ("kind", "net", "layers", "geom", "uuid", "label", "ref", "pad", "smd", "hole", "width", "ends", "pos")

    def __init__(self, **k):
        for s in self.__slots__:
            setattr(self, s, k.get(s))


class Board:
    def __init__(self, path):
        self.path = Path(path)
        b = self.b = pcbnew.LoadBoard(str(path))
        self.items, self.fps, self.zones, self.rule_areas, self.drawings = [], {}, [], [], {}
        lid = {n: b.GetLayerID(n) for n in CU}
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            pads = []
            for p in fp.Pads():
                layers = {n for n in CU if p.IsOnLayer(lid[n])}
                sps = pcbnew.SHAPE_POLY_SET()
                first = next((lid[n] for n in CU if n in layers), pcbnew.F_Cu)
                p.TransformShapeToPolygon(sps, first, 0, 2000, pcbnew.ERROR_INSIDE)
                g = polys(sps)
                hole = None
                if p.HasHole():
                    ds = p.GetDrillSize()
                    hole = Point(*xy(p.GetPosition())).buffer(mm(min(ds.x, ds.y)) / 2, 32)
                    if ds.x != ds.y:        # a slot: the stadium between the two end circles
                        seg = p.GetEffectiveHoleShape().GetSeg()
                        hole = LineString([xy(seg.A), xy(seg.B)]).buffer(mm(min(ds.x, ds.y)) / 2, 32)
                it = Item(kind="pad", net=p.GetNetname(), layers=layers, geom=g[0] if g else None,
                          uuid=p.m_Uuid.AsString(), label=f"{ref}.{p.GetNumber()}", ref=ref, pad=p.GetNumber(),
                          smd=p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD, hole=hole, pos=xy(p.GetPosition()))
                pads.append(it)
                if layers and it.geom is not None:
                    self.items.append(it)
            self.fps[ref] = dict(uuid=fp.m_Uuid.AsString(), ref=ref, value=fp.GetValue(),
                                 fpid=fp.GetFPID().GetUniStringLibId(), pos=xy(fp.GetPosition()),
                                 rot=r4(fp.GetOrientationDegrees()), layer=b.GetLayerName(fp.GetLayer()),
                                 attr=fp.GetAttributes(), dnp=fp.IsDNP(), locked=fp.IsLocked(), pads=pads,
                                 ref_pos=xy(fp.Reference().GetPosition()), val_pos=xy(fp.Value().GetPosition()),
                                 bbox=self.bbox(fp))
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                pos = xy(t.GetPosition())
                self.items.append(Item(kind="via", net=t.GetNetname(), layers=set(CU),
                                       geom=Point(*pos).buffer(mm(t.GetWidth(pcbnew.F_Cu)) / 2, 32),
                                       uuid=t.m_Uuid.AsString(), label=f"via {pos}", pos=pos,
                                       hole=Point(*pos).buffer(mm(t.GetDrillValue()) / 2, 32),
                                       width=mm(t.GetWidth(pcbnew.F_Cu))))
            else:
                a, e = xy(t.GetStart()), xy(t.GetEnd())
                w = mm(t.GetWidth())
                g = LineString([a, e]).buffer(w / 2, 32) if a != e else Point(*a).buffer(w / 2, 32)
                self.items.append(Item(kind="track", net=t.GetNetname(), layers={b.GetLayerName(t.GetLayer())}, geom=g,
                                       uuid=t.m_Uuid.AsString(), label=f"track {a}-{e}", ends=(a, e), width=r4(w)))
        for z in b.Zones():
            layers = [b.GetLayerName(l) for l in z.GetLayerSet().Seq()]
            rec = dict(uuid=z.m_Uuid.AsString(), name=z.GetZoneName(), net=z.GetNetname(), layers=layers,
                       outline=polys(z.Outline()), rule_area=bool(z.GetIsRuleArea()), priority=z.GetAssignedPriority(),
                       min_thickness=mm(z.GetMinThickness()),
                       flags=(z.GetDoNotAllowCopperPour(), z.GetDoNotAllowTracks(), z.GetDoNotAllowVias(),
                              z.GetDoNotAllowPads(), z.GetDoNotAllowFootprints()) if z.GetIsRuleArea() else None)
            if rec["rule_area"]:
                self.rule_areas.append(rec)
                continue
            rec["fill"] = {}
            for l in z.GetLayerSet().Seq():
                ps = polys(z.GetFilledPolysList(l))
                rec["fill"][b.GetLayerName(l)] = ps
                for k, p in enumerate(ps):
                    self.items.append(Item(kind="fill", net=z.GetNetname(), layers={b.GetLayerName(l)}, geom=p,
                                           uuid=f"{rec['uuid']}/{b.GetLayerName(l)}/{k}",
                                           label=f"{rec['name']} on {b.GetLayerName(l)}"))
            self.zones.append(rec)
        for d in b.GetDrawings():
            self.drawings[d.m_Uuid.AsString()] = (d.GetClass(), b.GetLayerName(d.GetLayer()), self.bbox(d),
                                                  d.GetText() if hasattr(d, "GetText") else "")
        self.by_uuid = {i.uuid: i for i in self.items}

    @staticmethod
    def bbox(o):
        bb = o.GetBoundingBox()
        return (r4(mm(bb.GetX())), r4(mm(bb.GetY())), r4(mm(bb.GetWidth())), r4(mm(bb.GetHeight())))

    def pad(self, name):
        ref, num = name.split(".")
        return next(p for p in self.fps[ref]["pads"] if p.pad == num)

    def on(self, layer, kinds=("pad", "track", "via", "fill")):
        return [i for i in self.items if layer in i.layers and i.kind in kinds]


def net_classes(pro):
    ns = json.loads(Path(pro).read_text())["net_settings"]
    clr = {c["name"]: c["clearance"] for c in ns["classes"]}
    pat = [(p["pattern"], p["netclass"]) for p in ns.get("netclass_patterns") or []]

    def clearance(net):
        for p, c in pat:
            if p == net or re.fullmatch(p.replace("*", ".*").replace("+", r"\+"), net or ""):
                return clr[c]
        return clr["Default"]
    return clearance


# ------------------------------------------------------------------------------------------------------- 1. DRC
def run_drc(pcb, out):
    subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "--units", "mm", "-o", str(out),
                    str(pcb)], check=False, capture_output=True)
    return json.loads(Path(out).read_text())


def drc_key(v):
    return (v["type"], v["severity"], tuple(sorted((i["description"], round(i["pos"]["x"], 3), round(i["pos"]["y"], 3))
                                                   for i in v.get("items", []))))


def drc_summary(d):
    c = collections.Counter((v["severity"], v["type"]) for v in d["violations"])
    return dict(errors=sum(n for (s, _), n in c.items() if s == "error"),
                warnings=sum(n for (s, _), n in c.items() if s == "warning"),
                by_type={f"{s}:{t}": n for (s, t), n in sorted(c.items())},
                unconnected=len(d.get("unconnected_items", [])), parity=len(d.get("schematic_parity", [])),
                kicad=d.get("kicad_version"), date=d.get("date"))


def check_drc(tmp2):
    d3 = run_drc(HERE / "round3.kicad_pcb", OUT / "drc_round3.json")
    d2 = run_drc(tmp2 / "round2.kicad_pcb", OUT / "drc_round2.json")
    for f in (OUT / "drc_round3.json", OUT / "drc_round2.json"):      # the temporary folder's path is of no use
        f.write_text(f.read_text().replace(str(tmp2) + "/", "study-rev-a1/round2/").replace(str(HERE) + "/", ""))
    s3, s2 = drc_summary(d3), drc_summary(d2)
    k3, k2 = collections.Counter(map(drc_key, d3["violations"])), collections.Counter(map(drc_key, d2["violations"]))
    new, gone = list((k3 - k2).elements()), list((k2 - k3).elements())
    RES["drc"] = dict(round3=s3, round2=s2,
                      only_in_round3=[dict(type=k[0], severity=k[1], items=[list(i) for i in k[2]]) for k in new],
                      only_in_round2=[dict(type=k[0], severity=k[1], items=[list(i) for i in k[2]]) for k in gone])
    check("DRC round 3: 0 errors", s3["errors"] == 0, f"{s3['errors']} errors, {s3['warnings']} warnings")
    check("DRC round 3: 0 unconnected items", s3["unconnected"] == 0, str(s3["unconnected"]))
    check("DRC round 2 (same command): 0 errors, 0 unconnected", s2["errors"] == 0 and s2["unconnected"] == 0,
          f"{s2['errors']} errors, {s2['warnings']} warnings, {s2['unconnected']} unconnected")
    print(f"      warnings only in round 3: {len(new)}; only in round 2: {len(gone)}")
    for k in new:
        print("        +", k[0], [i[0][:70] for i in k[2]])
    for k in gone:
        print("        -", k[0], [i[0][:70] for i in k[2]])


# --------------------------------------------------------------------------------------------------- 2. netlist
def check_netlist(board, parts, label):
    bad = []
    n_pads = 0
    for ref, p in parts.items():
        fp = board.fps.get(ref)
        if fp is None:
            bad.append(f"{ref}: not on the board")
            continue
        if fp["value"] != p["value"]:
            bad.append(f"{ref}: value {fp['value']!r} on the board, {p['value']!r} in the part list")
        if fp["fpid"] != p["footprint"]:
            bad.append(f"{ref}: footprint {fp['fpid']!r} on the board, {p['footprint']!r} in the part list")
        nums = {q.pad for q in fp["pads"]}
        for pin, net in p["pins"].items():
            if pin not in nums:
                bad.append(f"{ref}.{pin}: pin in the part list, no such pad")
        for q in fp["pads"]:
            n_pads += 1
            want = p["pins"].get(q.pad, "")
            got = "" if q.net.startswith("unconnected-(") else q.net      # KiCad's name for a pad with no net
            if got != want:
                bad.append(f"{ref}.{q.pad}: {q.net!r} on the board, {want!r} in the part list")
    extra = sorted(set(board.fps) - set(parts))
    nets_board = {q.net for f in board.fps.values() for q in f["pads"] if q.net and not q.net.startswith("unconnected-(")}
    nets_list = {n for p in parts.values() for n in p["pins"].values() if n}
    RES.setdefault("netlist", {})[label] = dict(parts_in_list=len(parts), footprints_on_board=len(board.fps),
                                                pads_compared=n_pads, mismatches=bad, footprints_not_in_list=extra,
                                                nets_on_board=len(nets_board), nets_in_list=len(nets_list),
                                                nets_only_on_board=sorted(nets_board - nets_list),
                                                nets_only_in_list=sorted(nets_list - nets_board))
    check(f"netlist {label}: {len(parts)} parts, {n_pads} pads, every pad's net, value and footprint as the part list",
          not bad and not extra and nets_board == nets_list, "; ".join((bad + extra)[:6]))


# ------------------------------------------------------------------------------------- 3. what changed in round 2
def track_rec(i):
    if i.kind == "via":
        return dict(kind="via", net=i.net, pos=list(i.pos))
    return dict(kind="track", net=i.net, layer=sorted(i.layers)[0], start=list(i.ends[0]), end=list(i.ends[1]),
                width=i.width)


def check_fixed(b2, b3, log):
    res = RES["fixed_items"] = {}
    # footprints
    fp_changes, new_fps = [], sorted(set(b3.fps) - set(b2.fps))
    for ref, f2 in b2.fps.items():
        f3 = b3.fps.get(ref)
        if f3 is None:
            fp_changes.append(f"{ref}: removed")
            continue
        for k in ("uuid", "value", "fpid", "pos", "rot", "layer", "attr", "dnp", "locked", "ref_pos", "val_pos", "bbox"):
            if f2[k] != f3[k]:
                fp_changes.append(f"{ref}: {k} {f2[k]!r} -> {f3[k]!r}")
        p3 = {q.uuid: q for q in f3["pads"]}
        for q in f2["pads"]:
            o = p3.get(q.uuid)
            if o is None or o.pos != q.pos or o.pad != q.pad or not o.geom.equals(q.geom):
                fp_changes.append(f"{ref}.{q.pad}: pad moved or replaced")
            elif o.net != q.net:
                fp_changes.append(f"{ref}.{q.pad}: net {q.net} -> {o.net}")
    want = sorted([f"{x['pad']}: net {x['from']} -> {x['to']}" for x in log["pads_renetted"]] +
                  [f"{x['ref']}: value {x['from']!r} -> {x['to']!r}" for x in log["values_changed"]])
    res["footprints"] = dict(round2=len(b2.fps), round3=len(b3.fps), new=new_fps, changes=sorted(fp_changes))
    check("round 2's footprints: only the logged pad nets and R33's value changed", sorted(fp_changes) == want,
          f"{len(fp_changes)} changes, {len(want)} logged")
    check("new footprints are the 25 parts circuit_a1.py adds", new_fps == sorted(set(PARTS3) - set(PARTS2)),
          f"{len(new_fps)} new")
    # tracks and vias
    t2 = {i.uuid: i for i in b2.items if i.kind in ("track", "via")}
    t3 = {i.uuid: i for i in b3.items if i.kind in ("track", "via")}
    deleted = [track_rec(i) for u, i in t2.items() if u not in t3]
    renet, moved = [], []
    for u, i in t2.items():
        o = t3.get(u)
        if o is None:
            continue
        same_geom = (i.kind == o.kind and i.layers == o.layers and i.width == o.width and
                     (i.pos == o.pos if i.kind == "via" else set(i.ends) == set(o.ends)))
        if not same_geom:
            moved.append(dict(track_rec(i), now=track_rec(o)))
        elif i.net != o.net:
            renet.append(dict(track_rec(i), to=o.net))
    new_items = [i for u, i in t3.items() if u not in t2]
    res["tracks_vias"] = dict(round2=len(t2), round3=len(t3), deleted=deleted, re_netted=renet, geometry_changed=moved,
                              new_tracks=sum(i.kind == "track" for i in new_items),
                              new_vias=sum(i.kind == "via" for i in new_items))

    def key(e):
        if e["kind"] == "via":
            return ("via", e["net"], tuple(e["pos"]))
        return ("track", e["net"], e["layer"], frozenset([tuple(e["start"]), tuple(e["end"])]))
    L = collections.defaultdict(list)
    for e in log["edits"]:
        L[e["action"]].append(e)
    ok_del = sorted(map(str, map(key, deleted))) == sorted(map(str, map(key, L["deleted"])))
    logged_renet = {str(key(e)): e["to"] for e in L["re-netted"]}
    found_renet = {str(key(e)): e["to"] for e in renet}
    # a shortened track that also changed net is logged once as shortened and once as re-netted
    for e in moved:
        if e["net"] != e["now"]["net"]:
            found_renet[str(key(dict(e["now"], net=e["net"])))] = e["now"]["net"]
    ok_ren = logged_renet == found_renet
    if not ok_ren:
        for k in sorted(set(logged_renet) ^ set(found_renet)):
            print("        differs:", "logged" if k in logged_renet else "found", k)
    ok_mov = sorted(str(key(e)) for e in moved) == sorted(str(key(e)) for e in L["shortened"])
    check("round 2's tracks and vias: deleted items are the logged ones", ok_del,
          f"{len(deleted)} deleted, {len(L['deleted'])} logged")
    check("round 2's tracks and vias: re-netted items are the logged ones", ok_ren,
          f"{len(found_renet)} re-netted, {len(logged_renet)} logged")
    check("round 2's tracks and vias: items with new end points are the logged ones", ok_mov,
          f"{len(moved)} changed, {len(L['shortened'])} logged")
    n_log_new = len(log["new_tracks"]) + len(L["split"])
    check("new tracks and vias are the ones the build logged",
          res["tracks_vias"]["new_vias"] == len(log["new_vias"]) and
          res["tracks_vias"]["new_tracks"] in (len(log["new_tracks"]), n_log_new),
          f"{res['tracks_vias']['new_tracks']} tracks, {res['tracks_vias']['new_vias']} vias on the board; "
          f"{len(log['new_tracks'])} tracks (+{len(L['split'])} split piece), {len(log['new_vias'])} vias logged")
    # zones, rule areas, drawings, rules, stackup
    def zkey(z):
        return (z["uuid"], z["name"], z["net"], tuple(z["layers"]), z["rule_area"], z["priority"], z["min_thickness"],
                z["flags"], tuple(tuple(map(tuple, p.exterior.coords)) for p in z["outline"]))
    z_same = sorted(map(zkey, b2.zones + b2.rule_areas)) == sorted(map(zkey, b3.zones + b3.rule_areas))
    check(f"zones and rule areas: all {len(b2.zones)} pours and {len(b2.rule_areas)} rule areas unchanged (outline, "
          "net, layers, flags)", z_same)
    fills = []
    for z2 in b2.zones:
        z3 = next(z for z in b3.zones if z["uuid"] == z2["uuid"])
        for l in z2["layers"]:
            a2, a3 = sum(p.area for p in z2["fill"][l]), sum(p.area for p in z3["fill"][l])
            fills.append(dict(zone=z2["name"], net=z2["net"], layer=l, round2_mm2=round(a2, 2), round3_mm2=round(a3, 2),
                              islands_round2=len(z2["fill"][l]), islands_round3=len(z3["fill"][l])))
    res["zone_fill"] = fills
    check(f"drawings (outline, silk, fab): all {len(b2.drawings)} unchanged", b2.drawings == b3.drawings)
    same_rules = all(hashlib.sha256((HERE / f"round3.{e}").read_bytes()).hexdigest() ==
                     hashlib.sha256((STUDY / "round2" / f"round2.{e}").read_bytes()).hexdigest()
                     for e in ("kicad_pro", "kicad_dru"))
    check("round3.kicad_pro and round3.kicad_dru are byte-for-byte round 2's", same_rules)

    def block(path, word):
        s = Path(path).read_text()
        i = s.index(f"\n\t({word}")
        depth, j = 0, i + 1
        while True:
            depth += {"(": 1, ")": -1}.get(s[j], 0)
            j += 1
            if depth == 0:
                return s[i:j]
    same_setup = all(block(STUDY / "round2" / "round2.kicad_pcb", w) == block(b3.path, w) for w in ("layers", "setup"))
    check("board setup and layer stack blocks of the two files are identical", same_setup)
    return new_items, t2


# ------------------------------------------------------------------------------------------------ 4. connectivity
def check_connectivity(b2, b3, new_items):
    import r3lib as L
    nets = sorted({i.net for i in b3.items if i.net and not i.net.startswith("unconnected-(")} - set(GROUNDS))
    touched = {i.net for i in new_items} | {n for x in json.loads((OUT / "build_log.json").read_text())["pads_renetted"]
                                            for n in (x["from"], x["to"])}
    pieces, same_as_round2 = {}, {}
    for net in nets:
        g = L.components(b3.b, net)
        if len(g) != 1:
            n2 = len(L.components(b2.b, net)) if b2.b.FindNet(net) else None
            if n2 == len(g) and net not in touched:
                same_as_round2[net] = len(g)        # e.g. the chassis net, joined through its mounting-hole pads
            else:
                pieces[net] = len(g)
    RES["connectivity"] = dict(nets_checked=len(nets), nets_in_more_than_one_piece=pieces,
                               in_pieces_as_in_round2_and_untouched=same_as_round2)
    check(f"all {len(nets)} signal and supply nets: one connected piece of pads, tracks and vias each (pours not counted)",
          not pieces, str(pieces))
    if same_as_round2:
        print("      in pieces exactly as in round 2, with no new or re-netted copper:", same_as_round2)
    # each new ground via lies inside its plane's copper on In1.Cu
    out = []
    for v in new_items:
        if v.kind == "via" and v.net in GROUNDS:
            frac = sum(i.geom.intersection(v.geom).area for i in b3.items
                       if i.kind == "fill" and i.net == v.net and "In1.Cu" in i.layers) / v.geom.area
            out.append(dict(net=v.net, pos=list(v.pos), share_of_pad_in_In1_plane_copper=round(frac, 3)))
    RES["connectivity"]["new_ground_vias"] = out
    low = min((o["share_of_pad_in_In1_plane_copper"] for o in out), default=1.0)
    check(f"all {len(out)} new ground vias: at least 95 % of the via's pad lies in its plane's copper on In1.Cu",
          low >= 0.95, f"smallest share {low}")


# ---------------------------------------------------------------------------------------------- 5. clearances
def check_clearance(b3, new_uuids, clearance, added):
    viol, tight, n_pairs, tight_added = [], [], 0, None
    for layer in CU:
        its = [i for i in b3.items if layer in i.layers]
        tree = STRtree([i.geom for i in its])
        for a_idx, a in enumerate(its):
            if a.kind == "fill":
                continue
            for b_idx in tree.query(a.geom.buffer(0.65)):
                b = its[int(b_idx)]
                if b is a or b.net == a.net or (b.kind != "fill" and b_idx < a_idx):
                    continue
                if a.kind == "pad" and b.kind == "pad" and a.ref == b.ref and not (a.net and b.net):
                    continue
                need = max(clearance(a.net), clearance(b.net))
                d = a.geom.distance(b.geom)
                n_pairs += 1
                rec = dict(layer=layer, a=a.label, net_a=a.net, b=b.label, net_b=b.net, gap_mm=round(d, 4), need_mm=need,
                           new=a.uuid in new_uuids or b.uuid in new_uuids)
                if d < need - 0.0015:
                    viol.append(rec)
                if rec["new"] and b.kind != "fill" and d < need + 0.1:
                    tight.append(rec)
                if (a.uuid in added or b.uuid in added) and b.kind != "fill" and \
                        (tight_added is None or d < tight_added["gap_mm"]):
                    tight_added = rec
    seen, uniq = set(), []
    for r in sorted(tight, key=lambda r: r["gap_mm"]):
        k = (r["layer"], frozenset([r["a"], r["b"]]))
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    v_new = [v for v in viol if v["new"]]
    RES["clearance"] = dict(pairs_measured=n_pairs, violations=viol, tightest_with_new_copper=uniq[:25],
                            tightest_with_copper_added_in_round3=tight_added,
                            smallest_gap_with_new_copper=uniq[0]["gap_mm"] if uniq else None)
    check(f"shapely clearance check, all four copper layers ({n_pairs} pairs of different nets): none below its class "
          "clearance", not viol, f"{len(viol)} below ({len(v_new)} with new copper); "
          + "; ".join(f"{v['a']} / {v['b']} {v['gap_mm']}" for v in viol[:4]))
    if uniq:
        print(f"      tightest gap that involves new or re-netted copper: {uniq[0]['gap_mm']} mm "
              f"({uniq[0]['a']} {uniq[0]['net_a']} / {uniq[0]['b']} {uniq[0]['net_b']}, {uniq[0]['layer']})")
    if tight_added:
        print(f"      tightest gap of copper added in round 3 (routed tracks, vias, new pads): {tight_added['gap_mm']} mm "
              f"({tight_added['a']} {tight_added['net_a']} / {tight_added['b']} {tight_added['net_b']}, "
              f"{tight_added['layer']})")
    # nearest pad of another part to each new part (room for placement and rework)
    pads = [i for i in b3.items if i.kind == "pad"]
    near = []
    for ref in sorted(set(PARTS3) - set(PARTS2)):
        mine = [q for q in b3.fps[ref]["pads"] if q.geom is not None]
        d, a, o = min(((q.geom.distance(o.geom), q, o) for q in mine for o in pads
                       if o.ref != ref and o.layers & q.layers), key=lambda t: t[0])
        near.append(dict(ref=ref, nearest_pad_of_another_part=o.label, pad=a.label, gap_mm=round(d, 3)))
    RES["new_part_pad_gaps"] = near
    # the fault study's own screen (sim/spice/faults_board.py): pads of different parts, different nets, under 1.0 mm
    close = []
    for ref in sorted(set(PARTS3) - set(PARTS2)):
        for q in b3.fps[ref]["pads"]:
            for o in pads:
                if o.ref == ref or not (o.layers & q.layers) or o.net == q.net or (o.ref in PARTS3 and o.ref not in PARTS2
                                                                                   and o.label < q.label):
                    continue
                d = q.geom.distance(o.geom)
                if d < 1.0:
                    close.append(dict(a=q.label, net_a=q.net, b=o.label, net_b=o.net, gap_mm=round(d, 3)))
    close.sort(key=lambda r: r["gap_mm"])
    RES["close_pad_pairs_of_new_parts_like_the_fault_study"] = dict(
        screen_mm=1.0, pairs=close, under_0p3_mm=sum(r["gap_mm"] < 0.3 for r in close))
    print(f"      pads of a new part within 1.0 mm of another part's pad on another net: {len(close)} pairs, smallest "
          f"{close[0]['gap_mm'] if close else '-'} mm; under 0.3 mm: {sum(r['gap_mm'] < 0.3 for r in close)}")
    low = min(near, key=lambda r: r["gap_mm"])
    check("every new part's pads are at least 0.5 mm from any other part's pads", low["gap_mm"] >= 0.5,
          f"smallest {low['gap_mm']} mm ({low['pad']} to {low['nearest_pad_of_another_part']})")
    # holes of the new vias
    holes = [i for i in b3.items if i.hole is not None]
    smd = [i for i in b3.items if i.kind == "pad" and i.smd]
    rows = []
    for v in [i for i in b3.items if i.kind == "via" and i.uuid in new_uuids]:
        d_smd = min(((v.hole.distance(p.geom), p.label) for p in smd), default=(99, ""))
        d_hole = min(((v.hole.distance(h.hole), h.label) for h in holes if h is not v), default=(99, ""))
        d_cu = min(((v.hole.distance(i.geom), i.label) for i in b3.items if i.net != v.net and i.kind != "fill"),
                   default=(99, ""))
        d_fill = min(((v.hole.distance(i.geom), i.label) for i in b3.items if i.net != v.net and i.kind == "fill"),
                     default=(99, ""))
        rows.append(dict(net=v.net, pos=list(v.pos), hole_to_smd_pad_mm=round(d_smd[0], 3), smd_pad=d_smd[1],
                         hole_to_hole_mm=round(d_hole[0], 3), other_hole=d_hole[1],
                         hole_to_other_net_copper_mm=round(min(d_cu[0], d_fill[0]), 3),
                         other_copper=d_cu[1] if d_cu[0] <= d_fill[0] else d_fill[1]))
    RES["new_via_holes"] = rows
    if rows:
        m1, m2, m3 = (min(r[k] for r in rows) for k in ("hole_to_smd_pad_mm", "hole_to_hole_mm",
                                                        "hole_to_other_net_copper_mm"))
        check(f"{len(rows)} new or re-netted vias: hole to nearest SMD pad >= 0.10 mm (the DRU rule; the build aims for "
              "0.25)",
              m1 >= 0.10, f"smallest {m1} mm")
        check("the same vias: hole to hole >= 0.25 mm", m2 >= 0.25, f"smallest {m2} mm")
        check("the same vias: hole to copper of another net >= 0.25 mm", m3 >= 0.25, f"smallest {m3} mm")


# ------------------------------------------------------------------------------------------------ 6. isolation
def region_of(b, geom, regions):
    hit = [d for d, r in regions.items() if r.intersects(geom)]
    return hit


def check_isolation(b2, b3, new_items):
    regions = {}
    for z in b3.zones:
        d = GROUNDS[z["net"]]
        regions[d] = unary_union([regions[d]] + z["outline"]) if d in regions else unary_union(z["outline"])
    new_by_ref = sorted(set(PARTS3) - set(PARTS2))
    rows, bad = [], []
    for ref in new_by_ref:
        for q in b3.fps[ref]["pads"]:
            hit = [d for d, r in regions.items() if r.intersects(q.geom)]
            inside = [d for d, r in regions.items() if r.contains(q.geom)]
            rows.append(dict(item=q.label, net=q.net, want=PARTS3[ref]["domain"], inside=inside))
            if inside != [PARTS3[ref]["domain"]] or len(hit) != 1:
                bad.append(q.label)
    laser_nets = {n for ref in new_by_ref if PARTS3[ref]["domain"] == "LASER" for n in PARTS3[ref]["pins"].values()}
    for i in new_items:
        want = "LASER" if i.net in laser_nets else "LOGIC"
        inside = [d for d, r in regions.items() if r.contains(i.geom)]
        hit = [d for d, r in regions.items() if r.intersects(i.geom)]
        rows.append(dict(item=i.label, net=i.net, want=want, inside=inside))
        if inside != [want] or len(hit) != 1:
            bad.append(f"{i.label} {i.net}")
    barrier = unary_union([p for z in b3.rule_areas for p in z["outline"]])
    geoms = [i.geom for i in new_items] + [q.geom for ref in new_by_ref for q in b3.fps[ref]["pads"]]
    d_bar = min(g.distance(barrier) for g in geoms)
    crossing = [r for r in geoms if r.intersects(barrier)]
    # smallest copper distance between two domains (ground pours, tracks, vias and pads placed by where they are)
    def by_region(b):
        acc = {d: [] for d in regions}
        for i in b.items:
            c = i.geom.representative_point()
            for d, r in regions.items():
                if r.contains(c):
                    acc[d].append(i.geom)
                    break
        return {d: unary_union(g) for d, g in acc.items()}
    u2, u3 = by_region(b2), by_region(b3)
    doms = sorted(regions)
    cross = {}
    for x in range(len(doms)):
        for y in range(x + 1, len(doms)):
            a, c = doms[x], doms[y]
            cross[f"{a}-{c}"] = dict(round2_mm=round(u2[a].distance(u2[c]), 3), round3_mm=round(u3[a].distance(u3[c]), 3))
    # new copper against every other domain's copper
    new_union = {d: unary_union([i.geom for i in new_items if (("LASER" if i.net in laser_nets else "LOGIC") == d)] +
                                [q.geom for ref in new_by_ref if PARTS3[ref]["domain"] == d
                                 for q in b3.fps[ref]["pads"]]) for d in ("LOGIC", "LASER")}
    new_to_other = {d: round(min(new_union[d].distance(u3[o]) for o in doms if o != d), 3) for d in new_union
                    if not new_union[d].is_empty}
    RES["isolation"] = dict(new_items_checked=len(rows), outside_own_domain=bad,
                            new_copper_to_nearest_rule_area_mm=round(d_bar, 3), new_items_touching_a_rule_area=len(crossing),
                            smallest_copper_distance_between_domains=cross,
                            new_copper_to_another_domains_copper_mm=new_to_other,
                            rule_areas=len(b3.rule_areas))
    check(f"isolation: all {len(rows)} new pads, tracks and vias lie wholly inside their own domain's pour outline",
          not bad, "; ".join(bad[:5]))
    check("isolation: no new copper touches a barrier or edge rule area", not crossing,
          f"nearest is {round(d_bar, 3)} mm away")
    check("isolation: the smallest copper distance between every pair of domains is the same as in round 2",
          all(abs(v["round2_mm"] - v["round3_mm"]) < 0.002 for v in cross.values()),
          ", ".join(f"{k} {v['round2_mm']}/{v['round3_mm']}" for k, v in cross.items()))
    print("      new copper to the nearest copper of another domain:", new_to_other)


# ------------------------------------------------------------------------------------------------- 7. adjacency
CH_A_PARTS = ["U50", "U55", "U56", "U57", "U13"]
CH_B_PARTS = ["U60", "U58", "U61", "U59"]
CH_A_MORE = {"OPTO_G_A", "NGATE"}                               # U57 -> R12 -> U20's LED -> U20's output to U27 IN-
CH_B_MORE = {"OPTO_A_A", "NARM", "ARM_L", "CLAMP_G"}             # U59 -> R13 -> U21's LED -> U21's output -> Q2, clamp
SUPPLY = {"+3V3"}
SHARED_MORE = {"IN1", "IN2", "GATE_REQ"}                         # read by both channels through their own resistors
# a permit line shorted to ground reads "OK": the study rates IN1-GND and IN2-GND dangerous (both channels fooled);
# behind the 100 k resistors the same bridge fools one channel only
PERMIT_LINES = {"IN1": "both channels", "IN2": "both channels", "IN1_A": "channel A", "IN2_A": "channel A",
                "IN1_B": "channel B", "IN2_B": "channel B"}


def channel_nets():
    na = {n for r in CH_A_PARTS for n in PARTS3[r]["pins"].values() if n}
    nb = {n for r in CH_B_PARTS for n in PARTS3[r]["pins"].values() if n}
    shared = ((na & nb) - {"GND", "+3V3"}) | SHARED_MORE
    a = (na - nb - {"GND", "+3V3"}) | CH_A_MORE
    b = (nb - na - {"GND", "+3V3"}) | CH_B_MORE
    return a, b, shared


def fault_study_pairs():
    """net pair -> the bridges of that pair the round 3 fault study simulated, with its verdict."""
    out = collections.defaultdict(list)
    f = STUDY / "round3" / "faults.jsonl"
    if not f.exists():
        return out
    for line in f.read_text().splitlines():
        r = json.loads(line)
        m = re.fullmatch(r"short_([A-Za-z0-9]+)-([A-Za-z0-9]+)_([A-Za-z0-9]+)-([A-Za-z0-9]+)", r["id"])
        if not m:
            continue
        r1, p1, r2, p2 = m.groups()
        try:
            n1, n2 = PARTS3[r1]["pins"][p1], PARTS3[r2]["pins"][p2]
        except KeyError:
            continue
        out[frozenset([n1, n2])].append(dict(bridge=f"{r1}.{p1}-{r2}.{p2}", verdict=r.get("worst") or r.get("cls")))
    return out


def check_adjacency(b3, new_uuids, new_refs, renetted_pads):
    A, B, S = channel_nets()
    study = fault_study_pairs()
    FAMILY = {"GREQ_A": "GATE_REQ", "GREQ_B": "GATE_REQ"}
    danger = {k for k, v in study.items() if any(x["verdict"] in ("dangerous", "indeterminate") for x in v)}
    danger = {frozenset(FAMILY.get(n, n) for n in k) for k in danger if "GND" not in k or not (k & set(PERMIT_LINES))}

    # the two ends of each new series part: a bridge between them takes the part out (R81-R84 are in the +3V3 rows)
    across = {frozenset(PARTS3[r]["pins"].values()) for r in new_refs
              if len(PARTS3[r]["pins"]) == 2 and not ({"+3V3", "GND", "GND_L"} & set(PARTS3[r]["pins"].values()))}

    def where(g1, g2):
        p, q = nearest_points(g1, g2)
        return round((p.x + q.x) / 2, 2), round((p.y + q.y) / 2, 2)

    def cls(n):
        return "A" if n in A else "B" if n in B else "+3V3" if n in SUPPLY else "shared" if n in S else None

    def cat(n1, n2):
        c = {cls(n1), cls(n2)}
        if c == {"A", "B"}:
            return "A-B"
        if c == {"A", "+3V3"}:
            return "A-+3V3"
        if c == {"B", "+3V3"}:
            return "B-+3V3"
        if c in ({"A", "shared"}, {"B", "shared"}):
            return "channel-shared"
        if (n1 in PERMIT_LINES and n2 == "GND") or (n2 in PERMIT_LINES and n1 == "GND"):
            return "permit-GND"
        if frozenset([FAMILY.get(n1, n1), FAMILY.get(n2, n2)]) in danger:
            return "study-dangerous"
        if frozenset([n1, n2]) in across:
            return "across-new-resistor"
        return None

    def modeled(n1, n2):
        m = study.get(frozenset([n1, n2]), [])
        return "; ".join(f"{x['bridge']}: {x['verdict']}" for x in m[:3]) + (f" (+{len(m) - 3})" if len(m) > 3 else "")

    rows = []
    pads = [i for i in b3.items if i.kind == "pad" and i.net]
    for layer in ("F.Cu", "B.Cu"):
        lp = [p for p in pads if layer in p.layers]
        tree = STRtree([p.geom for p in lp])
        others = [i for i in b3.items if layer in i.layers and i.kind in ("track", "via") and i.net]
        otree = STRtree([i.geom for i in others])
        for ai, a in enumerate(lp):
            # pad to pad: the fault study's own screen is 1.0 mm between pads of different parts
            for bi in tree.query(a.geom.buffer(1.0)):
                bi = int(bi)
                b = lp[bi]
                if bi <= ai or b.net == a.net:
                    continue
                c = cat(a.net, b.net)
                g = a.geom.distance(b.geom)
                if c is None or g >= 1.0:
                    continue
                wx, wy = where(a.geom, b.geom)
                rows.append(dict(category=c, what="pad-pad", same_part=a.ref == b.ref, layer=layer, a=a.label,
                                 net_a=a.net, b=b.label, net_b=b.net, gap_mm=round(g, 3), parallel_mm="", x=wx, y=wy,
                                 new=a.ref in new_refs or b.ref in new_refs or a.label in renetted_pads
                                 or b.label in renetted_pads, fault_study=modeled(a.net, b.net)))
            # pad to a track or via of another net (under solder mask; vias are tented)
            for oi in otree.query(a.geom.buffer(0.3)):
                o = others[int(oi)]
                c = cat(a.net, o.net)
                if o.net == a.net or c is None:
                    continue
                g = a.geom.distance(o.geom)
                if g >= 0.3:
                    continue
                wx, wy = where(a.geom, o.geom)
                rows.append(dict(category=c, what=f"pad-{o.kind}", same_part=False, layer=layer, a=a.label, net_a=a.net,
                                 b=o.label, net_b=o.net, gap_mm=round(g, 3), parallel_mm="", x=wx,
                                 y=wy, new=a.ref in new_refs or o.uuid in new_uuids
                                 or a.label in renetted_pads, fault_study=modeled(a.net, o.net)))
    # track beside track (and via), any copper layer: gap under 0.3 mm
    runs = collections.defaultdict(lambda: dict(length=0.0, gap=9.9, new=False, pts=[]))
    for layer in ("F.Cu", "In2.Cu", "B.Cu"):
        tv = [i for i in b3.items if layer in i.layers and i.kind in ("track", "via") and i.net]
        tree = STRtree([i.geom for i in tv])
        for ai, a in enumerate(tv):
            for bi in tree.query(a.geom.buffer(0.3)):
                bi = int(bi)
                b = tv[bi]
                if bi <= ai or a.net == b.net:
                    continue
                c = cat(a.net, b.net)
                g = a.geom.distance(b.geom)
                if c is None or g >= 0.3:
                    continue
                ln = 0.0
                if a.kind == "track" and b.kind == "track":
                    ln = LineString(a.ends).intersection(b.geom.buffer(0.3 + a.width / 2)).length
                k = (c, layer, *sorted([a.net, b.net]))
                r = runs[k]
                r["length"] += ln
                r["gap"] = min(r["gap"], g)
                r["new"] = r["new"] or a.uuid in new_uuids or b.uuid in new_uuids
                r["pts"].append(Point(*where(a.geom, b.geom)))
    for (c, layer, n1, n2), r in sorted(runs.items()):
        xs, ys = [p.x for p in r["pts"]], [p.y for p in r["pts"]]
        rows.append(dict(category=c, what="track-track", same_part=False, layer=layer, a="tracks", net_a=n1, b="tracks",
                         net_b=n2, gap_mm=round(r["gap"], 3), parallel_mm=round(r["length"], 2),
                         x=f"{min(xs):.1f}..{max(xs):.1f}", y=f"{min(ys):.1f}..{max(ys):.1f}", new=r["new"],
                         fault_study=modeled(n1, n2)))
    closest = {}
    for layer in CU:
        ia = [i for i in b3.items if layer in i.layers and i.net in A and i.kind != "fill"]
        ib = [i for i in b3.items if layer in i.layers and i.net in B and i.kind != "fill"]
        best = None
        if ia and ib:
            tb = STRtree([i.geom for i in ib])
            for a in ia:
                j = int(tb.nearest(a.geom))
                g = a.geom.distance(ib[j].geom)
                if best is None or g < best[0]:
                    best = (g, a, ib[j])
        if best:
            wx, wy = where(best[1].geom, best[2].geom)
            closest[layer] = dict(gap_mm=round(best[0], 3), a=best[1].label, net_a=best[1].net, b=best[2].label,
                                  net_b=best[2].net, x=wx, y=wy,
                                  involves_new_copper=best[1].uuid in new_uuids or best[2].uuid in new_uuids)
    order = {"A-B": 0, "A-+3V3": 1, "B-+3V3": 2, "permit-GND": 3, "study-dangerous": 4, "channel-shared": 5,
             "across-new-resistor": 6}
    rows.sort(key=lambda r: (order[r["category"]], r["what"], r["gap_mm"]))
    with (OUT / "adjacency.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    summ = collections.Counter((r["category"], r["what"], "same part" if r["same_part"] else "different parts",
                                "modeled" if r["fault_study"] else "not modeled") for r in rows)
    RES["adjacency"] = dict(channel_a_nets=sorted(A), channel_b_nets=sorted(B), shared_nets=sorted(S),
                            thresholds_mm={"pad-pad": 1.0, "pad-track or via": 0.3, "track-track": 0.3},
                            closest_channel_a_to_channel_b_copper=closest,
                            counts=[dict(category=k[0], what=k[1], parts=k[2], fault_study=k[3], n=n)
                                    for k, n in sorted(summ.items())],
                            rows=[r for r in rows if r["category"] in ("A-B", "A-+3V3", "B-+3V3", "permit-GND")],
                            more_rows_in_adjacency_csv=sum(r["category"] not in ("A-B", "A-+3V3", "B-+3V3", "permit-GND")
                                                           for r in rows))
    print(f"      adjacency: channel A nets {sorted(A)}")
    print(f"                 channel B nets {sorted(B)}")
    print(f"                 shared {sorted(S)}")
    for layer, c in closest.items():
        print(f"      closest channel A to channel B copper on {layer}: {c['gap_mm']} mm, {c['a']} {c['net_a']} / {c['b']} "
              f"{c['net_b']} at ({c['x']}, {c['y']}){', new copper' if c['involves_new_copper'] else ', round 2 copper'}")
    for k, n in sorted(summ.items()):
        print("        ", n, *k)
    return rows


# ------------------------------------------------------------------------------------------- 8. lengths, decoupling
def net_graph(b3, net):
    """Nodes are track ends (layer, x, y), ("via", x, y) and ("pad", name); edges carry millimeters and half a via.
    A track end, via center or pad center lying inside another track's copper joins that track at its foot point,
    which is how KiCad's connectivity sees it too."""
    its = [i for i in b3.items if i.net == net and i.kind in ("track", "via", "pad")]
    tracks = [i for i in its if i.kind == "track"]
    G = collections.defaultdict(dict)

    def edge(u, v, w, via=0.0):
        if u != v and (v not in G[u] or G[u][v][0] > w):
            G[u][v] = (w, via)
            G[v][u] = (w, via)
    anchors = []
    for t in tracks:
        for p in t.ends:
            anchors.append((t.layers, p, (sorted(t.layers)[0], *p)))
    for i in its:
        if i.kind == "via":
            anchors.append((i.layers, i.pos, ("via", *i.pos)))
        elif i.kind == "pad":
            anchors.append((i.layers, i.pos, ("pad", i.label)))
    for t in tracks:
        layer = sorted(t.layers)[0]
        a, e = t.ends
        if a == e:
            continue
        line = LineString([a, e])
        cuts = [(0.0, (layer, *a)), (line.length, (layer, *e))]
        for ls, p, node in anchors:
            if layer not in ls or node in ((layer, *a), (layer, *e)):
                continue
            P = Point(*p)
            if line.distance(P) <= t.width / 2 + 1e-6:
                q = line.interpolate(line.project(P))
                cn = (layer, r4(q.x), r4(q.y))
                cuts.append((line.project(P), cn))
                edge(node, cn, math.dist(p, (q.x, q.y)), 0.5 if node[0] == "via" else 0.0)
        cuts.sort()
        for (s1, u), (s2, v) in zip(cuts, cuts[1:]):
            edge(u, v, s2 - s1)
    ends = [n for ls, p, n in anchors if n[0] in CU]
    for i in its:
        if i.kind == "via":
            for n in ends:
                if math.dist(n[1:], i.pos) < i.width / 2:
                    edge(("via", *i.pos), n, math.dist(n[1:], i.pos), 0.5)
            for p in its:
                if p.kind == "pad" and p.geom.buffer(0.01).contains(Point(*i.pos)):
                    edge(("via", *i.pos), ("pad", p.label), math.dist(i.pos, p.pos), 0.5)
        elif i.kind == "pad":
            for n in ends:
                if n[0] in i.layers and i.geom.buffer(0.01).contains(Point(n[1], n[2])):
                    edge(("pad", i.label), n, math.dist(n[1:], i.pos))
    return G


def shortest(G, src, dst=None, stop=None):
    dist, vias, pq = {src: 0.0}, {src: 0.0}, [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9):
            continue
        if u == dst or (stop and u != src and stop(u)):
            return round(d, 2), math.ceil(vias[u] - 1e-9), u
        for v, (w, via) in G[u].items():
            if d + w < dist.get(v, 1e9) - 1e-9:
                dist[v], vias[v] = d + w, vias[u] + via
                heapq.heappush(pq, (d + w, v))
    return None, None, None


def check_paths(b3, new_uuids):
    legs = [  # (net, from pad, to pad)
        ("IN1", "R79.1", "R77.1"), ("IN1_A", "R77.2", "U50.1"), ("IN1_A", "R81.2", "U50.1"),
        ("IN2", "R80.1", "R78.1"), ("IN2_A", "R78.2", "U50.2"), ("IN2_A", "R82.2", "U50.2"),
        ("IN1_B", "R79.2", "U60.1"), ("IN1_B", "R83.2", "U60.1"), ("IN2_B", "R80.2", "U60.2"), ("IN2_B", "R84.2", "U60.2"),
        ("P1_OK_B", "U60.4", "U58.1"), ("P2_OK", "U51.5", "U58.3"), ("P2_OK", "U51.5", "U55.3"),
        ("NFAULT", "U53.2", "U58.6"), ("NFAULT", "U53.2", "U55.6"),
        ("PERMITS_B", "U58.4", "U61.3"), ("PERMITS_B", "U58.4", "U61.6"), ("BTN", "U53.5", "U61.1"),
        ("BTN", "U53.5", "U56.1"), ("PERMIT_B", "U61.4", "U59.6"),
        ("GATE_REQ", "R70.1", "R71.1"), ("GREQ_A", "R70.2", "U13.1"), ("GREQ_B", "R71.2", "U59.1"),
        ("ARM", "U13.2", "U59.3"), ("GATE_B", "U59.4", "R13.1"), ("GATE_FINAL", "U57.4", "R12.1"),
        ("NARM", "U21.6", "D12.1"), ("NARM", "U21.6", "R72.1"), ("NARM", "U21.6", "Q2.1"),
        ("CLAMP_G", "R72.2", "Q1.1"), ("CLAMP_G", "D12.2", "Q1.1"), ("CLAMP_G", "C76.1", "Q1.1"),
        ("IN1_RB", "R73.2", "A1.29"), ("IN2_RB", "R74.2", "A1.31"), ("IN3_RB", "R75.2", "A1.32"),
        ("IN4_RB", "R76.2", "A1.34"),
    ]
    graphs, rows = {}, []
    for net, a, c in legs:
        try:
            pa, pc = b3.pad(a), b3.pad(c)
        except (KeyError, StopIteration):
            rows.append(dict(net=net, start=a, end=c, length_mm=None, vias=None, note="pad not found"))
            continue
        if pa.net != net or pc.net != net:
            rows.append(dict(net=net, start=a, end=c, length_mm=None, vias=None,
                             note=f"pads are on {pa.net} and {pc.net}"))
            continue
        G = graphs.setdefault(net, net_graph(b3, net))
        d, nv, _ = shortest(G, ("pad", a), ("pad", c))
        rows.append(dict(net=net, start=a, end=c, length_mm=d, vias=nv,
                         straight_mm=round(math.dist(pa.pos, pc.pos), 2)))
    stats = {}
    for net in sorted({r["net"] for r in rows} | {"IN1_A", "IN2_A"}):
        tr = [i for i in b3.items if i.net == net and i.kind == "track"]
        stats[net] = dict(track_mm=round(sum(math.dist(*i.ends) for i in tr), 1),
                          new_track_mm=round(sum(math.dist(*i.ends) for i in tr if i.uuid in new_uuids), 1),
                          by_layer={l: round(sum(math.dist(*i.ends) for i in tr if l in i.layers), 1) for l in CU
                                    if any(l in i.layers for i in tr)},
                          vias=sum(1 for i in b3.items if i.net == net and i.kind == "via"),
                          new_vias=sum(1 for i in b3.items if i.net == net and i.kind == "via" and i.uuid in new_uuids))
    RES["paths"] = dict(legs=rows, nets=stats)
    missing = [r for r in rows if r["length_mm"] is None]
    check(f"path lengths: all {len(rows)} pin-to-pin legs of the two channels found along the copper", not missing,
          "; ".join(f"{r['net']} {r['start']}-{r['end']} {r.get('note', 'no path')}" for r in missing[:5]))
    # decoupling of the four new ICs
    dec = []
    gv = [i for i in b3.items if i.kind == "via" and i.net == "GND"]
    G33 = net_graph(b3, "+3V3")
    Gg = net_graph(b3, "GND")
    for ic, vcc, gnd, cap in (("U60", "5", "3", "C73"), ("U58", "5", "2", "C74"), ("U61", "5", "2", "C77"),
                              ("U59", "5", "2", "C75")):
        d, _, _ = shortest(G33, ("pad", f"{ic}.{vcc}"), ("pad", f"{cap}.1"))
        row = dict(ic=ic, capacitor=cap, vcc_pin_to_capacitor_track_mm=d)
        for name, pad in (("ic_gnd_pin", f"{ic}.{gnd}"), ("capacitor_gnd_pad", f"{cap}.2")):
            dd, _, node = shortest(Gg, ("pad", pad), stop=lambda u: u[0] == "via")
            row[f"{name}_to_via_track_mm"] = dd
            row[f"{name}_via"] = list(node[1:]) if node else None
            if node:
                v = next(i for i in gv if i.pos == tuple(node[1:]))
                row[f"{name}_via_is_new"] = v.uuid in new_uuids
        a, c = row.get("ic_gnd_pin_via"), row.get("capacitor_gnd_pad_via")
        row["distance_between_the_two_ground_vias_mm"] = round(math.dist(a, c), 2) if a and c else None
        dec.append(row)
    RES["decoupling"] = dec
    check("decoupling: each new IC's supply pin has a track to its own capacitor, and both ground pads reach a via",
          all(r["vcc_pin_to_capacitor_track_mm"] is not None and r["ic_gnd_pin_to_via_track_mm"] is not None and
              r["capacitor_gnd_pad_to_via_track_mm"] is not None for r in dec))
    for r in dec:
        print(f"        {r['ic']}/{r['capacitor']}: supply pin to capacitor {r['vcc_pin_to_capacitor_track_mm']} mm, "
              f"IC ground pin to via {r['ic_gnd_pin_to_via_track_mm']} mm, capacitor ground to via "
              f"{r['capacitor_gnd_pad_to_via_track_mm']} mm")


# ------------------------------------------------------------------------------------------------ 9. BOM and CPL
def check_bom(b2, b3):
    picks, src = {}, "kicad/jlc_parts.py PICKS"
    try:
        import jlc_parts
        picks = dict(jlc_parts.PICKS)
    except Exception as e:      # the module needs nothing on line, but do not depend on it
        src = f"not available ({type(e).__name__})"
    resolved = {}
    jp = SC / "kicad" / "out" / "jlc_parts.json"
    if jp.exists():
        resolved = {k: v.get("lcsc", "") for k, v in json.loads(jp.read_text()).get("refs", {}).items()
                    if isinstance(v, dict)}
    rows = []
    for ref in sorted(set(PARTS3) - set(PARTS2), key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r)))):
        p, fp = PARTS3[ref], b3.fps[ref]
        name = p["footprint"].split(":")[1]
        lcsc, how = p["lcsc"], "design.py" if p["lcsc"] else ""
        if not lcsc and (p["value"], name) in picks:
            lcsc, how = picks[(p["value"], name)][0], src
        twins = sorted(r for r, q in PARTS2.items() if q["value"] == p["value"] and q["footprint"] == p["footprint"]
                       and not q["dnp"])
        twin_lcsc = sorted({PARTS2[r]["lcsc"] or resolved.get(r, "") for r in twins} - {""})
        rows.append(dict(ref=ref, value=p["value"], footprint=p["footprint"], side="top" if fp["layer"] == "F.Cu" else
                         "bottom", x_mm=fp["pos"][0], y_mm=fp["pos"][1], rotation_deg=fp["rot"], domain=p["domain"],
                         lcsc=lcsc, lcsc_from=how, same_part_already_on_round2=" ".join(twins[:4]) +
                         (f" (+{len(twins) - 4})" if len(twins) > 4 else ""),
                         lcsc_of_those=" ".join(twin_lcsc), dnp=p["dnp"]))
    with (OUT / "new_parts.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    no_lcsc = [r["ref"] for r in rows if not r["lcsc"]]
    differ = [r["ref"] for r in rows if r["lcsc_of_those"] and r["lcsc"] not in r["lcsc_of_those"].split()]
    no_twin = [r["ref"] for r in rows if not r["same_part_already_on_round2"]]
    RES["bom_cpl"] = dict(new_parts=len(rows), without_lcsc_number=no_lcsc,
                          lcsc_differs_from_the_same_part_on_round2=differ,
                          value_and_footprint_not_on_round2=no_twin,
                          from_design_py=[r["ref"] for r in rows if r["lcsc_from"] == "design.py"])
    check(f"BOM: an LCSC number for each of the {len(rows)} new parts (design.py, else jlc_parts.py's table)",
          not no_lcsc, " ".join(no_lcsc))
    check("BOM: where round 2 already fits the same value and footprint, the LCSC number is the same", not differ,
          " ".join(differ))
    print("      new parts whose value and footprint round 2 does not already fit:", " ".join(no_twin) or "none")


# ------------------------------------------------------------------------------------- the list of edits, as a table
def write_edits(log):
    """out/edits_to_round2.csv: every round 2 item the build changed, from its log (checked against the boards above).
    Coordinates are round 2's, in mm. A shortened track that also changed net has two rows: "shortened" with its
    round 2 ends, and "re-netted" with its new ones."""
    rows = []
    for k, e in enumerate(log["edits"], 1):
        if e["action"] == "re-netted":
            now = f"net {e['to']}, copper unmoved"
        elif e["action"] == "shortened":
            now = f"ends at ({e['now'][1][0]}, {e['now'][1][1]}); the end at ({e['now'][0][0]}, {e['now'][0][1]}) stays"
        elif e["action"] == "split":
            now = "new piece of the split track"
        else:
            now = "removed"
        via = e["kind"] == "via"
        rows.append(dict(n=k, change=e["action"], item=e["kind"], layer="" if via else e["layer"],
                         start_or_position="{} {}".format(*(e["pos"] if via else e["start"])),
                         end="" if via else "{} {}".format(*e["end"]), width_mm="" if via else e["width"],
                         net_in_round2=e["net"], now=now, why=e["why"]))
    for x in log["pads_renetted"]:
        rows.append(dict(n=len(rows) + 1, change="pad net", item="pad " + x["pad"], layer="", start_or_position="", end="",
                         width_mm="", net_in_round2=x["from"], now="net " + x["to"],
                         why="round 3's part list (circuit_a1.py)"))
    for x in log["values_changed"]:
        rows.append(dict(n=len(rows) + 1, change="value", item=x["ref"], layer="", start_or_position="", end="",
                         width_mm="", net_in_round2="", now=f"{x['from']} -> {x['to']}",
                         why="round 3's part list (circuit_a1.py)"))
    with (OUT / "edits_to_round2.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------------------------------------------------ main
def main():
    OUT.mkdir(exist_ok=True)
    log = json.loads((OUT / "build_log.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        tmp2 = Path(td)
        for e in ("kicad_pcb", "kicad_pro", "kicad_dru"):
            shutil.copy(STUDY / "round2" / f"round2.{e}", tmp2 / f"round2.{e}")
        if "--skip-drc" not in sys.argv:
            check_drc(tmp2)
        b2, b3 = Board(tmp2 / "round2.kicad_pcb"), Board(HERE / "round3.kicad_pcb")
    clearance = net_classes(HERE / "round3.kicad_pro")
    check_netlist(b2, PARTS2, "round 2 board against design.py")
    check_netlist(b3, PARTS3, "round 3 board against design.py + circuit_a1.py")
    new_items, t2 = check_fixed(b2, b3, log)
    new_refs = set(PARTS3) - set(PARTS2)
    renetted_pads = {x["pad"] for x in log["pads_renetted"]}
    changed = {u for u, i in t2.items() if u in b3.by_uuid and b3.by_uuid[u].net != i.net}
    new_uuids = ({i.uuid for i in new_items} | changed | {q.uuid for r in new_refs for q in b3.fps[r]["pads"]} |
                 {b3.pad(p).uuid for p in renetted_pads})
    check_connectivity(b2, b3, new_items)
    split = {(e["layer"], frozenset([tuple(e["start"]), tuple(e["end"])])) for e in log["edits"] if e["action"] == "split"}
    added = {i.uuid for i in new_items if not (i.kind == "track" and (sorted(i.layers)[0], frozenset(i.ends)) in split)}
    check_clearance(b3, new_uuids, clearance, added | {q.uuid for r in new_refs for q in b3.fps[r]["pads"]})
    check_isolation(b2, b3, new_items)
    check_adjacency(b3, new_uuids, new_refs, renetted_pads)
    check_paths(b3, {i.uuid for i in new_items})
    check_bom(b2, b3)
    write_edits(log)
    RES["failed_checks"] = FAIL
    (OUT / "check_round3.json").write_text(json.dumps(RES, indent=1))
    print(f"\n{len(FAIL)} failed check(s)" + ("" if not FAIL else ":\n  " + "\n  ".join(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
