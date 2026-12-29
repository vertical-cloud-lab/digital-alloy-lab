#!/usr/bin/env python3
"""Round 5 board review, item 4: part heights and spacing.

Heights come from the 3D model each footprint names (the largest z of the STEP file's points, plus the model's
offset) and are a model value, not a data sheet value.  Spacing is measured between the courtyard polygons in the
board file, read with pcbnew.
a. the tallest parts
b. small parts whose courtyard is within 1.5 mm of a part 6 mm tall or more (iron and tweezer access)
c. courtyard overlaps and gaps under 0.2 mm
d. courtyards within 3 mm of the board outline, and anything beyond it
usage: heights_spacing.py <board.kicad_pcb> <3dmodel dir> <project dir> <out.json>
"""
import json, os, re, sys
import pcbnew
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
MM = 1e-6

def step_zmax(path):
    try:
        txt = open(path, errors='ignore').read()
    except OSError:
        return None
    zs = [float(m.group(1)) for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*-?[\d.eE+-]+\s*,\s*-?[\d.eE+-]+\s*,\s*(-?[\d.eE+-]+)\s*\)", txt)]
    return (min(zs), max(zs)) if zs else None

def polyset(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        ext = [(o.CPoint(k).x * MM, o.CPoint(k).y * MM) for k in range(o.PointCount())]
        if len(ext) >= 3:
            out.append(Polygon(ext).buffer(0))
    return unary_union(out) if out else None

def main(board, moddir, prj, out_path):
    b = pcbnew.LoadBoard(board)
    rows = {}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        h = None
        for m in fp.Models():
            f = m.m_Filename.replace('${KICAD9_3DMODEL_DIR}', moddir).replace('${KICAD8_3DMODEL_DIR}', moddir).replace('${KIPRJMOD}', prj)
            f = re.sub(r'\.wrl$', '.step', f)
            z = step_zmax(f)
            if z:
                h = max(h or 0, z[1] * m.m_Scale.z + m.m_Offset.z)
        cy = polyset(fp.GetCourtyard(pcbnew.F_CrtYd))
        rows[ref] = dict(h=None if h is None else round(h, 2), cy=cy, fp=fp.GetFPIDAsString().split(':')[-1], dnp=fp.IsDNP())
    tall = sorted(((r['h'], k, r['fp']) for k, r in rows.items() if r['h']), reverse=True)
    print('TALLEST (model height above the board, mm):')
    for h, k, f in tall[:24]:
        print(f'   {k:5s} {h:6.2f}  {f[:70]}')
    print('NO 3D MODEL HEIGHT:', sorted(k for k, r in rows.items() if r['h'] is None and not k.startswith(('TP', 'MH'))))
    keys = [k for k, r in rows.items() if r['cy'] is not None and not r['cy'].is_empty]
    near_tall, close, overlaps = [], [], []
    for i, a in enumerate(keys):
        for c in keys[i + 1:]:
            A, C = rows[a]['cy'], rows[c]['cy']
            if A.intersection(C).area > 1e-6:
                overlaps.append((a, c, round(A.intersection(C).area, 3)))
                g = 0.0
            else:
                g = A.distance(C)
                if g < 0.2:
                    close.append((round(g, 3), a, c))
            ha, hc = rows[a]['h'] or 0, rows[c]['h'] or 0
            if g < 1.5 and max(ha, hc) >= 6 and min(ha, hc) < 3:
                t, s = (a, c) if ha > hc else (c, a)
                near_tall.append((round(g, 2), t, rows[t]['h'], s, rows[s]['h']))
    print('\nSMALL PART WITHIN 1.5 mm OF A PART 6 mm TALL OR MORE (courtyard gap, tall, its height, small, its height):')
    for r in sorted(near_tall):
        print('   ', r)
    print('\nCOURTYARD OVERLAPS:', overlaps)
    print('COURTYARD GAPS UNDER 0.2 mm:', sorted(close))
    outline = box(0, 0, 166.0, 100.0)
    edge = []
    for k in keys:
        if k.startswith('MH'):
            continue
        cy = rows[k]['cy']
        x0, y0, x1, y1 = cy.bounds
        d = min(x0, y0, 166.0 - x1, 100.0 - y1)
        if d < 3.0:
            edge.append((round(d, 2), k, rows[k]['fp'][:50]))
    print('\nCOURTYARD WITHIN 3 mm OF THE 166 x 100 mm OUTLINE (negative = beyond it):')
    for r in sorted(edge):
        print('   ', r)
    json.dump(dict(rows={k: dict(h=r['h'], fp=r['fp'], dnp=r['dnp'], cy=None if r['cy'] is None else [round(v, 3) for v in r['cy'].bounds]) for k, r in rows.items()},
                   near_tall=near_tall, close=close, overlaps=overlaps, edge=edge), open(out_path, 'w'), indent=1)

if __name__ == '__main__':
    main(*sys.argv[1:5])
