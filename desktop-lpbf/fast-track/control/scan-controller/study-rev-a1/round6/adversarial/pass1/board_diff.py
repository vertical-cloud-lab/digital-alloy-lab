#!/usr/bin/env python3
"""Adversarial pass 1 (round 6): diff two KiCad boards object by object.

Usage: python3 board_diff.py ROUND4.kicad_pcb ROUND6.kicad_pcb OUT.json
Reads only. Compares footprints (place, side, angle, pads with nets), tracks, vias, zones (outline and fill),
rule areas and drawings, and prints what differs.
"""
import json
import sys

import pcbnew

MM = 1e-6


def mm(v):
    return round(v * MM, 4)


def pt(p):
    return (mm(p.x), mm(p.y))


def load(path):
    b = pcbnew.LoadBoard(path)
    out = {"fps": {}, "tracks": [], "vias": [], "zones": [], "rule_areas": [], "drawings": []}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        pads = []
        for p in fp.Pads():
            pads.append({
                "num": p.GetNumber(), "net": p.GetNetname(), "pos": pt(p.GetPosition()),
                "size": (mm(p.GetSize(pcbnew.F_Cu).x), mm(p.GetSize(pcbnew.F_Cu).y)),
                "shape": p.GetShape(pcbnew.F_Cu), "drill": mm(p.GetDrillSize().x),
                "layers": sorted(b.GetLayerName(l) for l in p.GetLayerSet().Seq()),
                "angle": p.GetOrientationDegrees(), "attr": p.GetAttribute(),
            })
        texts = []
        for it in fp.GraphicalItems():
            texts.append((it.GetClass(), b.GetLayerName(it.GetLayer()),
                          it.GetText() if hasattr(it, "GetText") else "",
                          pt(it.GetPosition())))
        out["fps"][ref] = {
            "value": fp.GetValue(), "fpid": str(fp.GetFPID().GetUniStringLibId()), "pos": pt(fp.GetPosition()),
            "angle": fp.GetOrientationDegrees(), "side": b.GetLayerName(fp.GetLayer()),
            "pads": pads, "attrs": fp.GetAttributes(),
            "dnp": fp.IsDNP() if hasattr(fp, "IsDNP") else None,
            "bom_excl": bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM),
            "pos_excl": bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
            "ref_pos": pt(fp.Reference().GetPosition()), "ref_layer": b.GetLayerName(fp.Reference().GetLayer()),
            "ref_visible": fp.Reference().IsVisible(),
            "ref_size": (mm(fp.Reference().GetTextSize().x), mm(fp.Reference().GetTextSize().y)),
            "val_pos": pt(fp.Value().GetPosition()), "val_layer": b.GetLayerName(fp.Value().GetLayer()),
            "val_visible": fp.Value().IsVisible(),
            "graphics": sorted(map(str, texts)),
            "lcsc": fp.GetFieldText("LCSC") if fp.HasField("LCSC") else None,
        }
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            out["vias"].append((pt(t.GetPosition()), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()), t.GetNetname(),
                                b.GetLayerName(t.TopLayer()), b.GetLayerName(t.BottomLayer())))
        elif t.GetClass() == "PCB_ARC":
            out["tracks"].append(("arc", b.GetLayerName(t.GetLayer()), pt(t.GetStart()), pt(t.GetEnd()), pt(t.GetMid()),
                                  mm(t.GetWidth()), t.GetNetname()))
        else:
            out["tracks"].append(("seg", b.GetLayerName(t.GetLayer()), pt(t.GetStart()), pt(t.GetEnd()),
                                  mm(t.GetWidth()), t.GetNetname()))
    for z in b.Zones():
        outline = z.Outline()
        pts = []
        for i in range(outline.OutlineCount()):
            o = outline.Outline(i)
            pts.append([pt(o.CPoint(j)) for j in range(o.PointCount())])
        rec = {
            "name": z.GetZoneName(), "net": z.GetNetname(), "layers": sorted(b.GetLayerName(l) for l in z.GetLayerSet().Seq()),
            "outline": pts, "priority": z.GetAssignedPriority(), "is_rule": z.GetIsRuleArea(),
            "clearance": mm(z.GetLocalClearance() or 0), "min_w": mm(z.GetMinThickness()),
            "pad_conn": z.GetPadConnection(),
        }
        if z.GetIsRuleArea():
            rec.update({"no_tracks": z.GetDoNotAllowTracks(), "no_vias": z.GetDoNotAllowVias(),
                        "no_pads": z.GetDoNotAllowPads(), "no_copper": (z.GetDoNotAllowZoneFills() if hasattr(z, "GetDoNotAllowZoneFills") else z.GetDoNotAllowCopperPour()),
                        "no_fp": z.GetDoNotAllowFootprints()})
            out["rule_areas"].append(rec)
        else:
            fill = {}
            for l in z.GetLayerSet().Seq():
                poly = z.GetFilledPolysList(l)
                fill[b.GetLayerName(l)] = {"area_mm2": round(poly.Area() * 1e-12, 4), "islands": poly.OutlineCount(),
                                           "holes": sum(poly.HoleCount(i) for i in range(poly.OutlineCount()))}
            rec["fill"] = fill
            out["zones"].append(rec)
    for d in b.GetDrawings():
        cls = d.GetClass()
        rec = [cls, b.GetLayerName(d.GetLayer())]
        if hasattr(d, "GetText"):
            rec += [d.GetText(), pt(d.GetPosition())]
            if hasattr(d, "GetTextSize"):
                rec += [mm(d.GetTextSize().x), mm(d.GetTextSize().y), mm(d.GetTextThickness())]
        elif cls == "PCB_SHAPE":
            rec += [d.GetShape(), pt(d.GetStart()), pt(d.GetEnd()), mm(d.GetWidth())]
        out["drawings"].append(tuple(rec))
    return out


def main():
    a = load(sys.argv[1])
    b = load(sys.argv[2])
    res = {}
    ra, rb = set(a["fps"]), set(b["fps"])
    res["footprints_only_in_first"] = sorted(ra - rb)
    res["footprints_only_in_second"] = sorted(rb - ra)
    res["counts"] = {"first": len(ra), "second": len(rb)}
    changed = {}
    for r in sorted(ra & rb):
        fa, fb = a["fps"][r], b["fps"][r]
        d = {}
        for k in fa:
            if k == "pads":
                pa = {(p["num"], tuple(p["pos"])): p for p in fa["pads"]}
                pb = {(p["num"], tuple(p["pos"])): p for p in fb["pads"]}
                if pa != pb:
                    d["pads"] = {"first": [(p["num"], p["net"], p["pos"], p["size"]) for p in fa["pads"]],
                                 "second": [(p["num"], p["net"], p["pos"], p["size"]) for p in fb["pads"]]}
            elif fa[k] != fb[k]:
                d[k] = {"first": fa[k], "second": fb[k]}
        if d:
            changed[r] = d
    res["footprints_changed"] = changed
    for kind in ("tracks", "vias", "drawings"):
        sa, sb = set(map(lambda x: json.dumps(x), a[kind])), set(map(lambda x: json.dumps(x), b[kind]))
        res[kind] = {"first": len(a[kind]), "second": len(b[kind]),
                     "only_first": sorted(json.loads(x) for x in sa - sb),
                     "only_second": sorted(json.loads(x) for x in sb - sa)}
    res["rule_areas_equal"] = (sorted(json.dumps(r, sort_keys=True) for r in a["rule_areas"])
                               == sorted(json.dumps(r, sort_keys=True) for r in b["rule_areas"]))
    res["rule_area_count"] = (len(a["rule_areas"]), len(b["rule_areas"]))
    za = {(z["name"], z["net"], tuple(z["layers"]), json.dumps(z["outline"])): z for z in a["zones"]}
    zb = {(z["name"], z["net"], tuple(z["layers"]), json.dumps(z["outline"])): z for z in b["zones"]}
    res["zones_only_first"] = [(k[0], k[1], k[2]) for k in za if k not in zb]
    res["zones_only_second"] = [(k[0], k[1], k[2]) for k in zb if k not in za]
    zdiff = []
    for k in za:
        if k in zb:
            x, y = za[k], zb[k]
            for kk in x:
                if x[kk] != y[kk]:
                    zdiff.append({"zone": (k[0], k[1], k[2]), "field": kk, "first": x[kk], "second": y[kk]})
    res["zones_changed"] = zdiff
    json.dump(res, open(sys.argv[3], "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("tracks", "vias", "drawings", "footprints_changed", "zones_changed")}, indent=1))
    print("changed footprints:", sorted(changed))
    for kind in ("tracks", "vias", "drawings"):
        print(kind, res[kind]["first"], res[kind]["second"], "only_first", len(res[kind]["only_first"]),
              "only_second", len(res[kind]["only_second"]))


if __name__ == "__main__":
    main()
