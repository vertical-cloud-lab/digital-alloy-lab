#!/usr/bin/env python3
"""Fork B: port-block programs: per tool, Z levels, direction of travel about the flange center (sign of the cutting
torque on the SM1 thread), radial range, A indexes and the Z they happen at."""
import glob, math, os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mill4x_parse import parse
B = '/tmp/pr504/desktop-lpbf/fast-track/shop/programs'
out = {}
for path in sorted(glob.glob(B + '/ports/*OP*.nc')):
    P = parse(path); name = os.path.basename(path)
    hdr = ' '.join(P['header'])
    m = re.search(r'CENTER AT X(-?\d+\.?\d*) Y(-?\d+\.\d+)', hdr)
    cx, cy = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
    res = dict(center=(cx, cy), tools={}, a_events=[e[2] for e in P['events'] if e[1] == 'A'])
    for t in P['tools']:
        mv = [x for x in P['moves'] if x['T'] == t and x['mode'] in (1, 2, 3) and None not in x['p0'] and None not in x['p1']]
        ang = 0.0; length = 0.0; zl = {}
        rmin, rmax = 1e9, 0
        for x in mv:
            (x0, y0, z0), (x1, y1, z1) = x['p0'], x['p1']
            a0 = math.atan2(y0 - cy, x0 - cx); a1 = math.atan2(y1 - cy, x1 - cx)
            d = a1 - a0
            while d > math.pi: d -= 2 * math.pi
            while d < -math.pi: d += 2 * math.pi
            r = math.hypot(x1 - cx, y1 - cy)
            if abs(z1 - z0) < 1e-6 and r > 1.0:
                ang += d
            seg = math.hypot(x1 - x0, y1 - y0)
            length += seg
            zl[round(z1, 3)] = zl.get(round(z1, 3), 0) + seg
            rmin = min(rmin, r); rmax = max(rmax, r)
        levels = sorted(zl.items(), reverse=True)
        res['tools'][t] = dict(turns_ccw=round(ang / 2 / math.pi, 2), feed_len=round(length, 1), n_levels=len(levels),
                               z_levels_top=[l for l in levels[:6]], z_levels_bot=[l for l in levels[-4:]], r_range=(round(rmin, 2), round(rmax, 2)),
                               cycles=[(h['cyc'], round(h['X'], 3), round(h['Y'], 3), h['Z'], h['R'], h['Q'], h['A']) for h in P['holes'] if h['T'] == t])
    out[name] = res
    print('==', name, 'center', res['center'])
    print('  A moves:', [(e['a0'], e['a1'], 'Z%s' % e['Z'], 'T%s' % e['T']) for e in res['a_events']])
    for t, v in res['tools'].items():
        print('  T%-2d turns_ccw %-7s len %-8s levels %-3d r %s top %s bot %s' % (t, v['turns_ccw'], v['feed_len'], v['n_levels'], v['r_range'], v['z_levels_top'][:4], v['z_levels_bot'][-2:]))
        if v['cycles']: print('     cycles', v['cycles'])
json.dump(out, open((sys.argv[1] if len(sys.argv) > 1 else '.') + '/boxrot-ports.json', 'w'), indent=1, default=str)
