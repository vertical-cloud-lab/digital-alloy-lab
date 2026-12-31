# For each in-scope part: (1) find each KiCad pad's flash in the released F_Cu Gerber (frame X=x, Y=-y);
# (2) place JLC's EasyEDA footprint at the released CPL row (Mid X/Y, Rotation CCW) and map each JLC pad to our pad;
# (3) compare JLC's pin name (EasyEDA symbol) with the schematic pin function/net on the pad it lands on.
import json, math, csv, sys
from gerbonara import GerberFile
G = '/tmp/review/pinouts-rest/gerbers/scan-controller-F_Cu.gtl'
CPL = '/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/kicad/out/jlc/scan-controller-cpl.csv'
BOM = '/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/kicad/out/jlc/scan-controller-bom.csv'
fps = json.load(open('/tmp/review/pinouts-rest/pcb_fps.json'))
sch = json.load(open('/tmp/review/schematic.json'))['components']
refs = sys.argv[1].split(',')
g = GerberFile.open(G)
flashes = []
for o in g.objects:
    if type(o).__name__ == 'Flash':
        (x0, y0), (x1, y1) = o.bounding_box()
        flashes.append((o.x, o.y, x1 - x0, y1 - y0))
# also through-hole pads are flashes on F_Cu
cpl = {r['Designator']: r for r in csv.DictReader(open(CPL))}
lcsc = {}
for r in csv.DictReader(open(BOM)):
    for d in r['Designator'].split(','):
        lcsc[d.strip()] = r['LCSC Part #']
def easy(code):
    d = json.load(open(f'/tmp/review/easyeda/{code}.json'))['result']
    pk = d['packageDetail']['dataStr']; ox, oy = float(pk['head']['x']), float(pk['head']['y'])
    names = {}
    for sh in d['dataStr']['shape']:
        if sh.startswith('P~'):
            seg = sh.split('^^'); f0 = seg[0].split('~')
            names[f0[3]] = seg[3].split('~')[4] if len(seg) > 3 else ''
    pads = []
    for sh in pk['shape']:
        f = sh.split('~')
        if f[0] == 'PAD':
            x, y, w, h = float(f[2]), float(f[3]), float(f[4]), float(f[5])
            rot = float(f[11]) if len(f) > 11 and f[11] else 0.0
            pads.append({'num': f[8], 'x': (x - ox) * 0.254, 'y': -(y - oy) * 0.254, 'w': w * 0.254, 'h': h * 0.254, 'rot': rot})
    return pads, names, pk['head'].get('c_para', {}).get('package', '')
out = {}
for ref in refs:
    fp = fps[ref]
    res = {'ref': ref, 'lcsc': lcsc.get(ref), 'kicad_fp': fp['lib'], 'kicad_at': fp['at']}
    # (1) Gerber pads
    gp = []
    for p in fp['pads']:
        X, Y = p['board'][0], -p['board'][1]
        best = min(flashes, key=lambda f: (f[0] - X) ** 2 + (f[1] - Y) ** 2)
        d = math.hypot(best[0] - X, best[1] - Y)
        # expected bbox (pad size rotated by footprint rotation)
        a = math.radians(fp['at'][2] + p['padrot'] - fp['at'][2]) if False else math.radians(fp['at'][2])
        w, h = p['size']
        ew = abs(w * math.cos(a)) + abs(h * math.sin(a)); eh = abs(w * math.sin(a)) + abs(h * math.cos(a))
        gp.append({'pad': p['num'], 'net': p['net'], 'X': round(X, 3), 'Y': round(Y, 3), 'gerber_dist': round(d, 4), 'gerber_wh': [round(best[2], 3), round(best[3], 3)], 'expected_wh': [round(ew, 3), round(eh, 3)]})
    res['gerber_pads'] = gp
    # (2) JLC footprint landing
    if ref in cpl and res['lcsc']:
        row = cpl[ref]
        mx, my, rot = float(row['Mid X'].replace('mm', '')), float(row['Mid Y'].replace('mm', '')), float(row['Rotation'])
        res['cpl'] = [mx, my, rot]
        jp, names, pkg = easy(res['lcsc'])
        res['jlc_pkg'] = pkg
        for conv in ('ccw', 'cw'):
            th = math.radians(rot if conv == 'ccw' else -rot)
            maps = []
            worst = 0
            for q in jp:
                X = mx + q['x'] * math.cos(th) - q['y'] * math.sin(th)
                Y = my + q['x'] * math.sin(th) + q['y'] * math.cos(th)
                ours = min(gp, key=lambda o: (o['X'] - X) ** 2 + (o['Y'] - Y) ** 2)
                d = math.hypot(ours['X'] - X, ours['Y'] - Y); worst = max(worst, d)
                sp = sch.get(ref, {}).get('pins', {}).get(ours['pad'], {})
                maps.append({'jlc_pad': q['num'], 'jlc_name': names.get(q['num'], ''), 'our_pad': ours['pad'], 'our_func': sp.get('function', ''), 'net': ours['net'], 'dist': round(d, 3)})
            res['landing_' + conv] = {'worst_mm': round(worst, 3), 'map': maps}
    out[ref] = res
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for ref, r in out.items():
    gw = max(p['gerber_dist'] for p in r['gerber_pads'])
    msz = max(max(abs(a - b) for a, b in zip(p['gerber_wh'], p['expected_wh'])) for p in r['gerber_pads'])
    line = f"{ref:5} {r['lcsc'] or '-':8} gerber: worst pad offset {gw:.3f} mm, worst size diff {msz:.3f} mm"
    if 'landing_ccw' in r:
        L = r['landing_ccw']; Lc = r['landing_cw']
        line += f" | CPL {r['cpl']} JLC fp {r['jlc_pkg']}: CCW worst {L['worst_mm']:.3f} mm, CW worst {Lc['worst_mm']:.3f} mm"
        line += '\n        CCW map: ' + '; '.join(f"J{m['jlc_pad']}({m['jlc_name']})->our {m['our_pad']}({m['our_func']}|{m['net']})" for m in L['map'])
    print(line)
