"""Dump refs, nets and geometry from the KiCad board (read-only) for the JLCDFM review (issue 551, 2026-12-25).

Runs under the system python3 that has KiCad 9.0.8's `pcbnew` module:
    python3 dump_pcb.py <scan-controller.kicad_pcb> <out.json>

Coordinates are written in the Gerber frame (mm, X = x, Y = -y, no offset; checked on Dec 23 in
../../2026-12-23/netlist/REPORT.md). The board file is only read, never saved.
"""
import json
import sys

import pcbnew

NM = 1e-6


def xy(v):
    return (round(v.x * NM, 6), round(-v.y * NM, 6))


def polyset_rings(ps):
    """SHAPE_POLY_SET -> list of polygons, each [outer_ring, hole_ring, ...] in the Gerber frame."""
    out = []
    for i in range(ps.OutlineCount()):
        rings = []
        ol = ps.Outline(i)
        rings.append([xy(ol.CPoint(j)) for j in range(ol.PointCount())])
        for h in range(ps.HoleCount(i)):
            hl = ps.Hole(i, h)
            rings.append([xy(hl.CPoint(j)) for j in range(hl.PointCount())])
        out.append(rings)
    return out


def shape_record(s):
    t = s.GetShapeStr() if hasattr(s, 'GetShapeStr') else str(s.GetShape())
    rec = dict(kind=t, width=round(s.GetWidth() * NM, 4), layer=b.GetLayerName(s.GetLayer()))
    ps = pcbnew.SHAPE_POLY_SET()
    s.TransformShapeToPolygon(ps, s.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
    rec['poly'] = polyset_rings(ps)
    return rec


b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings()
F, B = pcbnew.F_Cu, pcbnew.B_Cu
data = dict(design=dict(mask_margin=ds.m_SolderMaskExpansion * NM, mask_min_web=ds.m_SolderMaskMinWidth * NM,
                        paste_margin=ds.m_SolderPasteMargin * NM, paste_ratio=ds.m_SolderPasteMarginRatio),
            footprints=[], pads=[], vias=[], tracks=[], zones=[], silk=[])
for fp in b.GetFootprints():
    ref = fp.GetReference()
    attrs = fp.GetAttributes()
    data['footprints'].append(dict(
        ref=ref, value=fp.GetValue(), fpid=fp.GetFPIDAsString(), pos=xy(fp.GetPosition()),
        rot=fp.GetOrientationDegrees(), side='top' if fp.GetLayer() == F else 'bottom',
        smd=bool(attrs & pcbnew.FP_SMD), th=bool(attrs & pcbnew.FP_THROUGH_HOLE), dnp=fp.IsDNP(),
        exclude_from_pos=bool(attrs & pcbnew.FP_EXCLUDE_FROM_POS_FILES)))
    for p in fp.Pads():
        attr = {pcbnew.PAD_ATTRIB_PTH: 'pth', pcbnew.PAD_ATTRIB_SMD: 'smd', pcbnew.PAD_ATTRIB_CONN: 'conn',
                pcbnew.PAD_ATTRIB_NPTH: 'npth'}[p.GetAttribute()]
        rec = dict(ref=ref, num=p.GetNumber(), attr=attr, net=p.GetNetname(), pos=xy(p.GetPosition()),
                   size=(p.GetSize(F).x * NM, p.GetSize(F).y * NM), rot=p.GetOrientationDegrees(),
                   drill=(p.GetDrillSize().x * NM, p.GetDrillSize().y * NM),
                   layers=[b.GetLayerName(l) for l in p.GetLayerSet().Seq()])
        if p.IsOnLayer(F):
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, F, 0, 1000, pcbnew.ERROR_INSIDE)
            rec['fcu_poly'] = polyset_rings(ps)
        data['pads'].append(rec)
    for s in fp.GraphicalItems():
        if s.GetLayer() == pcbnew.F_SilkS:
            if isinstance(s, pcbnew.PCB_SHAPE):
                r = shape_record(s)
            else:  # text
                ps = pcbnew.SHAPE_POLY_SET()
                s.TransformShapeToPolygon(ps, s.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
                r = dict(kind='text', text=s.GetShownText(False) if hasattr(s, 'GetShownText') else '',
                         layer='F.Silkscreen', poly=polyset_rings(ps))
            r['ref'] = ref
            data['silk'].append(r)
    for t in (fp.Reference(), fp.Value()):
        if t.GetLayer() == pcbnew.F_SilkS and t.IsVisible():
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, t.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
            data['silk'].append(dict(kind='text', text=t.GetText(), ref=ref, layer='F.Silkscreen',
                                     poly=polyset_rings(ps)))
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS:
        if isinstance(d, pcbnew.PCB_SHAPE):
            r = shape_record(d)
        else:
            ps = pcbnew.SHAPE_POLY_SET()
            d.TransformShapeToPolygon(ps, d.GetLayer(), 0, 2000, pcbnew.ERROR_INSIDE)
            r = dict(kind='text', text=d.GetText() if hasattr(d, 'GetText') else '', layer='F.Silkscreen',
                     poly=polyset_rings(ps))
        r['ref'] = None
        data['silk'].append(r)
for t in b.GetTracks():
    if isinstance(t, pcbnew.PCB_VIA):
        data['vias'].append(dict(pos=xy(t.GetPosition()), drill=t.GetDrillValue() * NM, width=t.GetWidth(F) * NM,
                                 net=t.GetNetname(), front_tent=int(t.GetFrontTentingMode()),
                                 back_tent=int(t.GetBackTentingMode())))
    else:
        rec = dict(layer=b.GetLayerName(t.GetLayer()), start=xy(t.GetStart()), end=xy(t.GetEnd()),
                   width=t.GetWidth() * NM, net=t.GetNetname(), arc=isinstance(t, pcbnew.PCB_ARC))
        if rec['arc']:
            rec['mid'] = xy(t.GetMid())
        data['tracks'].append(rec)
for z in b.Zones():
    for lay in (F, B):
        if z.IsOnLayer(lay) and not z.GetIsRuleArea():
            data['zones'].append(dict(net=z.GetNetname(), layer=b.GetLayerName(lay),
                                      filled=polyset_rings(z.GetFilledPolysList(lay))))
json.dump(data, open(sys.argv[2], 'w'))
print({k: len(v) for k, v in data.items() if isinstance(v, list)}, data['design'])
