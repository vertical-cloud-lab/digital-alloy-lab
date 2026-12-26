"""Copper geometry of a KiCad board as shapely shapes (read-only). Needs KiCad's pcbnew and shapely."""
import collections

import pcbnew
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

mm = pcbnew.ToMM
CU = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}


def poly_set(sps):
    """SHAPE_POLY_SET -> list of shapely polygons (with holes)."""
    out = []
    for i in range(sps.OutlineCount()):
        o = sps.Outline(i)
        ext = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            ho = sps.Hole(i, h)
            holes.append([(mm(ho.CPoint(k).x), mm(ho.CPoint(k).y)) for k in range(ho.PointCount())])
        if len(ext) >= 3:
            p = Polygon(ext, [h for h in holes if len(h) >= 3])
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                out.append(p)
    return out


class Board:
    def __init__(self, path):
        self.b = b = pcbnew.LoadBoard(path)
        self.pads, self.vias, self.tracks = [], [], []
        self.zones = collections.defaultdict(list)      # layer -> [(net, polygon)]
        self.fp = {}
        for f in b.GetFootprints():
            ref = f.GetReference()
            self.fp[ref] = f
            for p in f.Pads():
                shapes = {}
                for name, lid in CU.items():
                    if p.IsOnLayer(lid):
                        sp = pcbnew.SHAPE_POLY_SET()
                        p.TransformShapeToPolygon(sp, lid, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
                        ps = poly_set(sp)
                        if ps:
                            shapes[name] = unary_union(ps)
                d = p.GetDrillSize()
                self.pads.append(dict(ref=ref, num=p.GetNumber(), net=p.GetNetname(), x=mm(p.GetPosition().x), y=mm(p.GetPosition().y),
                                      smd=p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD, tht=p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH,
                                      npth=p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH, drill=(mm(d.x), mm(d.y)), shapes=shapes,
                                      paste=p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste), dnp=f.IsDNP(),
                                      sx=mm(p.GetSize(pcbnew.F_Cu).x), sy=mm(p.GetSize(pcbnew.F_Cu).y)))
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
                self.vias.append(dict(x=x, y=y, d=mm(t.GetWidth(pcbnew.F_Cu)), drill=mm(t.GetDrillValue()), net=t.GetNetname(), locked=t.IsLocked(),
                                      hole=Point(x, y).buffer(mm(t.GetDrillValue()) / 2, 32), ring=Point(x, y).buffer(mm(t.GetWidth(pcbnew.F_Cu)) / 2, 32)))
            else:
                a, e = t.GetStart(), t.GetEnd()
                ls = LineString([(mm(a.x), mm(a.y)), (mm(e.x), mm(e.y))])
                self.tracks.append(dict(net=t.GetNetname(), layer=b.GetLayerName(t.GetLayer()), w=mm(t.GetWidth()), line=ls,
                                        shape=ls.buffer(mm(t.GetWidth()) / 2, 8), len=ls.length))
        self.keepouts = []
        for z in b.Zones():
            if z.GetIsRuleArea():
                bb = z.GetBoundingBox()
                self.keepouts.append(dict(layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()], poly=unary_union(poly_set(z.Outline())),
                                          bbox=(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))))
                continue
            for name, lid in CU.items():
                if z.IsOnLayer(lid):
                    for p in poly_set(z.GetFilledPolysList(lid)):
                        self.zones[name].append((z.GetNetname(), p))
        e = pcbnew.SHAPE_POLY_SET()
        b.GetBoardPolygonOutlines(e)
        self.outline = unary_union(poly_set(e))

    def zone_union(self, layer, nets=None):
        return unary_union([p for n, p in self.zones[layer] if nets is None or n in nets])

    def copper(self, layer, with_zones=True):
        """[(net, kind, shape)] of every copper item on a layer."""
        out = []
        for p in self.pads:
            if layer in p["shapes"]:
                out.append((p["net"], f"pad {p['ref']}:{p['num']}", p["shapes"][layer]))
        for v in self.vias:
            out.append((v["net"], "via", v["ring"]))
        for t in self.tracks:
            if t["layer"] == layer:
                out.append((t["net"], "track", t["shape"]))
        if with_zones:
            for n, p in self.zones[layer]:
                out.append((n, "zone", p))
        return out
