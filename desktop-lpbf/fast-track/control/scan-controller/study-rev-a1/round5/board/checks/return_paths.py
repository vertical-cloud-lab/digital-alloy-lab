#!/usr/bin/env python3
"""Round 5 board review, item 3: return paths, through-hole thermal relief and close holes, read from the
board file with pcbnew (the filled zones are the ones stored in the file; nothing is refilled).

a. every track of the fast nets: which copper lies on the neighboring layer under it, sampled every 0.25 mm
   (F.Cu over In1.Cu, B.Cu over In2.Cu, In2.Cu between In1.Cu and B.Cu), and where that copper changes net or stops
b. every through-hole pad on a net that has a pour: how the pad is tied to the pour on each layer
   (copper share of a 0.15 mm ring just outside the pad: about 1.0 solid, 0.15 to 0.5 spokes, 0 none)
c. hole walls closer than 0.5 mm to each other, with their nets
usage: return_paths.py <board.kicad_pcb> <out.json>
"""
import collections, json, math, sys
import pcbnew
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from shapely import STRtree

MM = 1e-6
FAST = ['XY_CLK', 'XY_SYNC', 'XY_X', 'XY_Y', 'XY_Z', 'XY_STATUS', 'H_CLK', 'H_SYNC', 'H_X', 'H_Y', 'H_STATUS', 'CLK_P', 'CLK_N',
        'SYNC_P', 'SYNC_N', 'X_P', 'X_N', 'Y_P', 'Y_N', 'ST_P', 'ST_N', 'DAC_SCLK', 'DAC_MOSI', 'DAC_CS', 'L_SCLK', 'L_MOSI', 'L_CS',
        'GATE_REQ', 'GATE_DRV', 'GATE_FINAL', 'GATE_DRV_L', 'GATE_OUT', 'WD_HB', 'BUCK_SW', 'AOUT', 'OPA_OUT', 'DAC_OUT']

def polyset(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        ext = [(o.CPoint(k).x * MM, o.CPoint(k).y * MM) for k in range(o.PointCount())]
        holes = []
        for j in range(ps.HoleCount(i)):
            h = ps.Hole(i, j)
            holes.append([(h.CPoint(k).x * MM, h.CPoint(k).y * MM) for k in range(h.PointCount())])
        if len(ext) >= 3:
            p = Polygon(ext, holes)
            out.append(p if p.is_valid else p.buffer(0))
    return out

def main(path, out_path):
    b = pcbnew.LoadBoard(path)
    layers = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'B.Cu': pcbnew.B_Cu}
    lname = {v: k for k, v in layers.items()}
    # copper per layer per net: zones + tracks + pads
    cu = {k: collections.defaultdict(list) for k in layers}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for ln, lid in layers.items():
            if z.IsOnLayer(lid):
                cu[ln][z.GetNetname()] += polyset(z.GetFilledPolysList(lid))
    tracks = []
    vias = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            vias.append((t.GetPosition().x * MM, t.GetPosition().y * MM, t.GetDrillValue() * MM, t.GetNetname()))
            continue
        s, e = t.GetStart(), t.GetEnd()
        ln = lname[t.GetLayer()]
        ls = LineString([(s.x * MM, s.y * MM), (e.x * MM, e.y * MM)])
        tracks.append((t.GetNetname(), ln, ls, t.GetWidth() * MM))
        cu[ln][t.GetNetname()].append(ls.buffer(t.GetWidth() * MM / 2))
    merged = {ln: {n: unary_union(g) for n, g in d.items()} for ln, d in cu.items()}
    under = {'F.Cu': ['In1.Cu'], 'B.Cu': ['In2.Cu'], 'In2.Cu': ['In1.Cu', 'B.Cu'], 'In1.Cu': ['F.Cu', 'In2.Cu']}
    planes = ('GND', 'GND_H', 'GND_L', '0V_F', '+3V3', '+5V', '+3V3_H', '+5V_L', '+12V_L', '+5V_H', '+24V', '+24V_F', 'CHASSIS', 'CHASSIS_E')
    res = {}
    for net in FAST:
        segs = [t for t in tracks if t[0] == net]
        if not segs:
            continue
        tot = sum(t[2].length for t in segs)
        by_layer = collections.Counter()
        ref = collections.Counter()
        gaps = []
        for n, ln, ls, w in segs:
            by_layer[ln] += ls.length
            npts = max(2, int(ls.length / 0.25) + 1)
            for k in range(npts):
                p = ls.interpolate(k / (npts - 1), normalized=True)
                hit = []
                for ul in under[ln]:
                    found = None
                    for pn in planes:
                        g = merged[ul].get(pn)
                        if g is not None and g.contains(p):
                            found = pn
                            break
                    hit.append(f'{ul}:{found}')
                    if found is None and ul == under[ln][0]:
                        gaps.append((ln, round(p.x, 2), round(p.y, 2)))
                ref[' / '.join(hit)] += ls.length / npts
        res[net] = dict(length=round(tot, 1), layers={k: round(v, 1) for k, v in by_layer.items()},
                        over={k: round(v, 1) for k, v in ref.most_common()}, no_copper_under=gaps[:40], n_gap=len(gaps))
    # b. through-hole pads
    tht = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
                continue
            net = pad.GetNetname()
            x, y = pad.GetPosition().x * MM, pad.GetPosition().y * MM
            sx, sy = pad.GetSize().x * MM, pad.GetSize().y * MM
            row = dict(ref=fp.GetReference(), num=pad.GetNumber(), net=net, x=round(x, 2), y=round(y, 2), size=[sx, sy], drill=pad.GetDrillSize().x * MM, tie={})
            pshape = polyset(pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE))
            if not pshape:
                continue
            pp = unary_union(pshape)
            ring = pp.buffer(0.20).difference(pp.buffer(0.05))
            for ln in layers:
                g = merged[ln].get(net)
                zone_only = unary_union(cu[ln][net]) if cu[ln].get(net) else None
                if g is None:
                    row['tie'][ln] = None
                    continue
                row['tie'][ln] = round(g.intersection(ring).area / ring.area, 2)
            tht.append(row)
    # c. close holes
    holes = [(x, y, d, n, 'via') for x, y, d, n in vias]
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetDrillSize().x > 0:
                holes.append((pad.GetPosition().x * MM, pad.GetPosition().y * MM, pad.GetDrillSize().x * MM, pad.GetNetname(), fp.GetReference() + ':' + pad.GetNumber()))
    close = []
    for i in range(len(holes)):
        for j in range(i + 1, len(holes)):
            dd = math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - (holes[i][2] + holes[j][2]) / 2
            if dd < 0.5:
                close.append((round(dd, 3), holes[i][3], holes[i][4], [round(holes[i][0], 2), round(holes[i][1], 2)], holes[j][3], holes[j][4], [round(holes[j][0], 2), round(holes[j][1], 2)]))
    close.sort()
    json.dump(dict(fast=res, tht=tht, close_holes=close), open(out_path, 'w'), indent=1)
    print('FAST NETS: length, layers, what lies under (mm of track)')
    for n, r in res.items():
        print(f"  {n:11s} {r['length']:6.1f} mm  {r['layers']}\n      under: {r['over']}" + (f"\n      NO COPPER UNDER at {r['n_gap']} sample points, e.g. {r['no_copper_under'][:6]}" if r['n_gap'] else ''))
    print('\nTHROUGH-HOLE PADS on nets with copper around them (ring share per layer):')
    for r in tht:
        if any(v for v in r['tie'].values()):
            print(f"  {r['ref']:5s} {r['num']:>3s} {r['net']:10s} pad {r['size'][0]:.1f}x{r['size'][1]:.1f} drill {r['drill']:.1f}  " + '  '.join(f"{k.split('.')[0]}:{v}" for k, v in r['tie'].items()))
    print('\nHOLE WALLS UNDER 0.5 mm APART:')
    for c in close:
        print('  ', c)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
