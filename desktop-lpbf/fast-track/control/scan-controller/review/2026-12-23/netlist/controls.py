"""Negative controls for connectivity.py, and one-to-one accounting of every copper flash.

Usage: python -I controls.py <work_dir> <schematic.json> <scratch_dir>
 A. drop every via from the drill list        -> the checker must report opens
 B. drop one THT hole (J1 pad 1, +24V_IN)      -> exactly that net must open
 C. bridge two adjacent pads (C31 pads 1-2)    -> the checker must report a short
 D. every flash on every copper layer is claimed by exactly one board pad or via
"""
import json
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).parent


def run(work, sch, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, '-I', str(HERE / 'connectivity.py'), str(work), sch, str(outdir)],
                   check=True, capture_output=True)
    return json.load(open(outdir / 'connectivity.json'))


def main():
    work = Path(sys.argv[1]); sch = sys.argv[2]; scratch = Path(sys.argv[3])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    pads = json.load(open(work / 'pads.json'))
    res = {}
    # A
    wa = scratch / 'A'; wa.mkdir(parents=True, exist_ok=True)
    LA = dict(L); LA['pth'] = [h for h in L['pth'] if 'Via' not in h[3]]
    pickle.dump(LA, open(wa / 'layers.pkl', 'wb')); (wa / 'pads.json').write_text(json.dumps(pads))
    r = run(wa, sch, wa)
    res['A_no_vias'] = dict(opens=len(r['opens']), shorts=len(r['shorts']))
    # B
    wb = scratch / 'B'; wb.mkdir(parents=True, exist_ok=True)
    j1 = [p for p in pads['pads'] if p['ref'] == 'J1' and p['pad'] == '1'][0]
    LB = dict(L); LB['pth'] = [h for h in L['pth'] if not (abs(h[0] - j1['x']) < 1e-3 and abs(h[1] + j1['y']) < 1e-3)]
    pickle.dump(LB, open(wb / 'layers.pkl', 'wb')); (wb / 'pads.json').write_text(json.dumps(pads))
    r = run(wb, sch, wb)
    res['B_drop_J1_pad1_hole'] = dict(holes=len(LB['pth']), opens=sorted(r['opens']), shorts=len(r['shorts']),
                                      pad_checks=len(r['pad_checks']))
    # C
    wc = scratch / 'C'; wc.mkdir(parents=True, exist_ok=True)
    c31 = [p for p in pads['pads'] if p['ref'] == 'C31']
    xs = [p['x'] for p in c31]; y = -c31[0]['y']
    LC = {k: v for k, v in L.items()}
    LC['layers'] = dict(L['layers'])
    fc = dict(L['layers']['F_Cu'])
    fc['union'] = unary_union([fc['union'], box(min(xs), y - 0.1, max(xs), y + 0.1)])
    LC['layers']['F_Cu'] = fc
    pickle.dump(LC, open(wc / 'layers.pkl', 'wb')); (wc / 'pads.json').write_text(json.dumps(pads))
    r = run(wc, sch, wc)
    res['C_bridge_C31'] = dict(opens=len(r['opens']), shorts=[sorted(v) for v in r['shorts'].values()])
    # D: owners of every flash = SMD pads (F_Cu, shape offset applied) and plated holes (THT pads and vias)
    import math
    claims = {}
    for ln in ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']:
        fl = L['layers'][ln]['flashes']
        t = cKDTree(np.array([(f[0], f[1]) for f in fl]))
        owners = {}
        if ln == 'F_Cu':
            for p in pads['pads']:
                if p['type'] != 'smd' or 'F.Cu' not in p['layers']:
                    continue
                X, Y = p['x'], -p['y']
                dr = p.get('drill')
                if isinstance(dr, list) and dr and dr[0] == 'offset':
                    a = math.radians(p['rot'])
                    ox, oy = dr[2], -dr[3]
                    X, Y = X + ox * math.cos(a) - oy * math.sin(a), Y + ox * math.sin(a) + oy * math.cos(a)
                for c in t.query_ball_point((X, Y), 0.002):
                    owners.setdefault(c, []).append('pad')
        for h in L['pth']:
            for c in t.query_ball_point((h[0], h[1]), 0.002):
                owners.setdefault(c, []).append('hole')
        claims[ln] = dict(flashes=len(fl), without_owner=len(fl) - len(owners),
                          owned_by_two_pads=sum(1 for v in owners.values() if v.count('pad') > 1),
                          owned_by_two_holes=sum(1 for v in owners.values() if v.count('hole') > 1))
    res['D_flash_accounting'] = claims
    json.dump(res, open(HERE / 'controls.json', 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
