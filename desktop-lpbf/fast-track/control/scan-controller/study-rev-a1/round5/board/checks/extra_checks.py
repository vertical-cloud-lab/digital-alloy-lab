#!/usr/bin/env python3
"""Round 5 board review: five small checks that the other scripts do not make.

A. solder mask: every pad of every footprint (fitted or not, test points and mounting pads too) has a
   mask opening over it on each side where it has copper.  Pads come from the board file, the openings
   from the order Gerbers.
B. mounting holes: what stands within reach of a screw head and a nut driver.
C. placement file against the one JLCPCB accepted for the Dec 23 order (kicad/out/jlc): for every part
   whose footprint and LCSC number are the same in both, the rotation written in the CPL minus the
   footprint's rotation on the board must be the same, and so must the CPL point in the part's own frame.
   A difference means the two exports treat the part differently.
D. BOM against the one JLCPCB accepted: lines added, removed or changed.
E. drill files against the accepted ones: tools, counts, plated or not.

usage: extra_checks.py <round4 board> <round4 zipdir> <round4 bom> <round4 cpl>
                       <released board> <released zip> <released bom> <released cpl> <out.json>
"""
import collections, csv, io, json, math, os, sys, zipfile, tempfile
import pcbnew
from shapely import STRtree
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber

MM = pcbnew.ToMM

def pad_poly(pad, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [(MM(o.CPoint(k).x), -MM(o.CPoint(k).y)) for k in range(o.PointCount())]
        if len(pts) >= 3:
            out.append(Polygon(pts).buffer(0))
    return unary_union(out) if out else None

def mask_openings(path):
    g = gerber.Gerber(path)
    return [geom for dk, kind, geom, code, pos in g.objs if dk]

def check_mask(board, zipdir):
    res = dict(pads=0, sides=0, uncovered=[], partly=[])
    for side, fname, cu in (('F', 'F_Mask.gts', pcbnew.F_Cu), ('B', 'B_Mask.gbs', pcbnew.B_Cu)):
        op = mask_openings(os.path.join(zipdir, 'scan-controller-' + fname))
        tree = STRtree(op)
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if not pad.IsOnLayer(cu):
                    continue
                poly = pad_poly(pad, cu)
                if poly is None or poly.area < 1e-4:
                    continue
                res['sides'] += 1
                ks = [int(k) for k in tree.query(poly, predicate='intersects')]
                cov = unary_union([op[k] for k in ks]).intersection(poly).area / poly.area if ks else 0.0
                row = dict(ref=fp.GetReference(), pad=pad.GetNumber(), side=side, net=pad.GetNetname(), cover=round(cov, 3),
                           at=[round(MM(pad.GetPosition().x), 2), round(MM(pad.GetPosition().y), 2)])
                if cov < 0.05:
                    res['uncovered'].append(row)
                elif cov < 0.98:
                    res['partly'].append(row)
    res['pads'] = sum(len(list(fp.Pads())) for fp in board.GetFootprints())
    return res

def courtyard(fp):
    out = []
    for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        ps = fp.GetCourtyard(lay)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [(MM(o.CPoint(k).x), MM(o.CPoint(k).y)) for k in range(o.PointCount())]
            if len(pts) >= 3:
                out.append(Polygon(pts).buffer(0))
    return unary_union(out) if out else None

def check_mounting(board):
    rows = []
    fps = list(board.GetFootprints())
    for mh in fps:
        if not mh.GetReference().startswith('MH'):
            continue
        c = Point(MM(mh.GetPosition().x), MM(mh.GetPosition().y))
        pad = list(mh.Pads())[0]
        near = []
        for fp in fps:
            if fp is mh:
                continue
            cy = courtyard(fp)
            dpad = min((c.distance(Point(MM(p.GetPosition().x), MM(p.GetPosition().y))) - max(MM(p.GetSize().x), MM(p.GetSize().y)) / 2) for p in fp.Pads())
            d = cy.distance(c) if cy is not None else dpad
            if d < 6.0:
                near.append((round(d, 2), fp.GetReference(), fp.GetValue()))
        near.sort()
        rows.append(dict(ref=mh.GetReference(), at=[c.x, c.y], net=pad.GetNetname(), pad_d=MM(pad.GetSize().x), drill=MM(pad.GetDrillSize().x),
                         nearest=near[:6]))
    return rows

def read_cpl(path):
    rows = {}
    for r in csv.DictReader(open(path, newline='')):
        rows[r['Designator']] = (float(r['Mid X'].replace('mm', '')), float(r['Mid Y'].replace('mm', '')), float(r['Rotation']) % 360, r['Layer'])
    return rows

def fp_info(board):
    d = {}
    for fp in board.GetFootprints():
        try:
            lcsc = fp.GetFieldByName('LCSC').GetText()
        except Exception:
            lcsc = ''
        d[fp.GetReference()] = dict(fpid=str(fp.GetFPID().GetUniStringLibId()), lcsc=lcsc, x=MM(fp.GetPosition().x), y=MM(fp.GetPosition().y),
                                    rot=fp.GetOrientationDegrees() % 360, value=fp.GetValue())
    return d

def cpl_offsets(board, cpl, bom):
    info = fp_info(board)
    for ref in info:                                            # the LCSC number that is ordered is the BOM's
        info[ref]['lcsc'] = bom.get(ref, ('', '', ''))[2]
    out = {}
    for ref, (x, y, rot, layer) in cpl.items():
        f = info[ref]
        dx, dy = x - f['x'], (-y) - f['y']                      # KiCad frame, +y down
        a = math.radians(f['rot'])                              # into the footprint's own frame
        lx = dx * math.cos(a) - dy * math.sin(a)
        ly = dx * math.sin(a) + dy * math.cos(a)
        out[ref] = dict(drot=round((rot - f['rot']) % 360, 2), lx=round(lx, 3), ly=round(ly, 3), fpid=f['fpid'], lcsc=f['lcsc'], value=f['value'])
    return out

def check_cpl(b4, cpl4, bom4, b0, cpl0, bom0):
    o4, o0 = cpl_offsets(b4, cpl4, bom4), cpl_offsets(b0, cpl0, bom0)
    same, diff, changed, only4, only0 = 0, [], [], [], []
    for ref in sorted(set(o4) | set(o0)):
        if ref not in o0:
            only4.append(ref); continue
        if ref not in o4:
            only0.append(ref); continue
        a, b = o4[ref], o0[ref]
        if (a['fpid'], a['lcsc']) != (b['fpid'], b['lcsc']):
            changed.append(dict(ref=ref, round4=a, released=b)); continue
        if a['drot'] == b['drot'] and abs(a['lx'] - b['lx']) < 0.011 and abs(a['ly'] - b['ly']) < 0.011:
            same += 1
        else:
            diff.append(dict(ref=ref, round4=a, released=b))
    # within round 4: parts with one footprint and one LCSC number must share one offset
    groups = collections.defaultdict(set)
    for ref, a in o4.items():
        groups[(a['fpid'], a['lcsc'])].add((a['drot'], round(a['lx'], 2), round(a['ly'], 2)))
    mixed = {f'{k[0]} {k[1]}': sorted(v) for k, v in groups.items() if len(v) > 1}
    return dict(same=same, different=diff, part_changed=changed, only_round4=only4, only_released=only0, mixed_within_round4=mixed)

def read_bom(path):
    rows = {}
    for r in csv.DictReader(open(path, newline='')):
        for ref in r['Designator'].replace(' ', '').split(','):
            rows[ref] = (r['Comment'], r['Footprint'], r.get('LCSC') or r.get('LCSC Part #') or r.get('JLCPCB Part #') or '')
    return rows

def check_bom(p4, p0):
    a, b = read_bom(p4), read_bom(p0)
    return dict(only_round4={r: a[r] for r in sorted(set(a) - set(b))}, only_released={r: b[r] for r in sorted(set(b) - set(a))},
                changed={r: dict(round4=a[r], released=b[r]) for r in sorted(set(a) & set(b)) if a[r] != b[r]},
                refs_round4=len(a), refs_released=len(b))

def drill_table(zipdir):
    out = {}
    for kind in ('PTH', 'NPTH'):
        hits, _ = gerber.read_excellon(os.path.join(zipdir, f'scan-controller-{kind}.drl'))
        c = collections.Counter(round(h[2], 3) for h in hits)
        out[kind] = {str(k): v for k, v in sorted(c.items())}
        slots = [h for h in hits if len(h) > 3 and h[3]]
        out[kind + '_slots'] = len(slots)
    return out

def main(pcb4, zip4, bom4, cpl4, pcb0, zip0, bom0, cpl0, out_path):
    b4, b0 = pcbnew.LoadBoard(pcb4), pcbnew.LoadBoard(pcb0)
    out = {}
    out['A_mask'] = check_mask(b4, zip4)
    out['B_mounting'] = check_mounting(b4)
    out['C_cpl'] = check_cpl(b4, read_cpl(cpl4), read_bom(bom4), b0, read_cpl(cpl0), read_bom(bom0))
    out['D_bom'] = check_bom(bom4, bom0)
    tmp = tempfile.mkdtemp(prefix='r5_released_zip_')
    with zipfile.ZipFile(zip0) as z:
        for n in z.namelist():
            if os.path.basename(n) == n and not n.startswith('.'):
                open(os.path.join(tmp, n), 'wb').write(z.read(n))
    out['E_drill'] = dict(round4=drill_table(zip4), released=drill_table(tmp),
                          files_round4=sorted(os.listdir(zip4)), files_released=sorted(os.listdir(tmp)))
    json.dump(out, open(out_path, 'w'), indent=1)

    m = out['A_mask']
    print(f"A. mask: {m['pads']} pads, {m['sides']} pad faces checked; no opening over {len(m['uncovered'])}; partly covered {len(m['partly'])}")
    for r in m['uncovered'] + m['partly']:
        print('    ', r)
    print('B. mounting holes:')
    for r in out['B_mounting']:
        print(f"    {r['ref']} at ({r['at'][0]:.1f}, {r['at'][1]:.1f}) net '{r['net']}' pad {r['pad_d']} hole {r['drill']}: courtyards within 6 mm of the center: {r['nearest']}")
    c = out['C_cpl']
    print(f"C. placement file against the accepted one: {c['same']} parts with the same footprint and LCSC number have the same rotation offset and origin;"
          f" different: {len(c['different'])}; footprint or part changed: {len(c['part_changed'])}; only in round 4: {c['only_round4']}; only in the accepted file: {c['only_released']}")
    for r in c['different']:
        print('     different', r)
    for r in c['part_changed']:
        print('     changed  ', r['ref'], 'round4', r['round4'], '| released', r['released'])
    print('   one footprint + one LCSC number, more than one offset within round 4:', c['mixed_within_round4'])
    d = out['D_bom']
    print(f"D. BOM: {d['refs_round4']} designators in round 4, {d['refs_released']} in the accepted BOM")
    print('   only in round 4:', d['only_round4'])
    print('   only in the accepted BOM:', d['only_released'])
    for r, v in d['changed'].items():
        print('   changed', r, v)
    e = out['E_drill']
    print('E. drill, round 4:', e['round4'])
    print('   drill, accepted:', e['released'])
    print('   same file names in both zips:', e['files_round4'] == e['files_released'], e['files_round4'])

if __name__ == '__main__':
    main(*sys.argv[1:10])
