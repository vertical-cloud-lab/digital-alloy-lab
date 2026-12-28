#!/usr/bin/env python3
"""Fork B: every hole in the six box programs, read from the G-code with mill4x_parse.py, compared with the repo's
own list (shop/programs/out/box.md 'Every hole' table). Writes box-holes-table.csv and boxrot-box-cutdata.csv."""
import csv, math, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mill4x_parse import parse, strip_comments

B = '/tmp/pr504/desktop-lpbf/fast-track/shop/programs'
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
T_SHEET = 1.905
progs = ['O51001_BOX-DOOR', 'O51002_BOX-FLOOR', 'O51003_BOX-FRONT', 'O51004_BOX-BACK', 'O51005_BOX-LEFT', 'O51006_BOX-RIGHT']

# the repo's declared list
decl = []
for line in open(B + '/out/box.md'):
    m = re.match(r'\| (O5100\d) \| (.+?) \| (.+?) \| ([\d.]+) \| ([\d.]+) \| (.+?) \|', line)
    if m:
        decl.append(dict(prog=m.group(1), name=m.group(2), size=m.group(3), x=float(m.group(4)), y=float(m.group(5)),
                         src=m.group(6), used=False))

def header_tools(path):
    txt = open(path).read().upper()
    hdr = txt.split('G00 G17 G21')[0]
    hdr = re.sub(r'\)\n\(  ', ' ', hdr)
    tools = {}
    for m in re.finditer(r'\(T(\d+) = ([^)]*)\)', hdr):
        d = re.search(r' D(\d+\.\d+)', m.group(2))
        fl = re.search(r'(\d)-FLUTE', m.group(2))
        tools[int(m.group(1))] = dict(desc=m.group(2).strip(), d=float(d.group(1)) if d else None,
                                      flutes=int(fl.group(1)) if fl else None)
    g54 = re.search(r'\(G54: ([^)]*)\)', hdr)
    return tools, (g54.group(1) if g54 else '')

rows, cut = [], []
for pn in progs:
    path = '%s/box/%s.nc' % (B, pn)
    P = parse(path)
    tools, g54 = header_tools(path)
    face = pn.split('-')[1].lower()
    onum = P['onum']
    raw = open(path).read().splitlines()
    # drilled holes: group cycles by XY
    byxy = {}
    for h in P['holes']:
        byxy.setdefault((round(h['X'], 3), round(h['Y'], 3)), []).append(h)
    n = 0
    for (x, y), hs in byxy.items():
        drill = [h for h in hs if tools[h['T']]['desc'].find('SPOT') < 0]
        spot = [h for h in hs if tools[h['T']]['desc'].find('SPOT') >= 0]
        note = []
        if not spot: note.append('no spot')
        if len(drill) != 1: note.append('%d drill cycles at this XY' % len(drill))
        h = drill[0] if drill else hs[0]
        t = tools[h['T']]
        d = t['d']
        tip = d / 2 / math.tan(math.radians(135 / 2))
        full_below = -h['Z'] - tip - T_SHEET
        note.append('135 deg tip %.2f long; full diameter %.2f mm below the sheet; R plane Z%.1f; return %s to Z%s' % (
            tip, full_below, h['R'], h['ret'], h['initZ']))
        rows.append(dict(program=onum, face=face, x=x, y=y, dia=round(d, 3), path_r='', tool_r=round(d / 2, 4),
                         method='spot (T%d, Z%.1f) then G81 drill' % (spot[0]['T'], spot[0]['Z']) if spot else 'G81 drill',
                         tool='T%d %s' % (h['T'], t['desc'][:60]), S=h['S'], F=h['F'], final_z=h['Z'], line=h['line'],
                         notes=note, shape='round'))
    # interpolated: sequences on the end mill between a preceding comment and the retract
    em = [t for t, v in tools.items() if 'END MILL' in v['desc']][0]
    cur = None
    com_at = {}
    for ln, line in enumerate(raw, 1):
        code, com = strip_comments(line.upper())
        if com and not code: com_at[ln] = com[0]
    feats = []
    mv = [m for m in P['moves'] if m['T'] == em]
    grp = []
    for m in mv:
        if m['mode'] == 0 and m['p1'][2] is not None and m['p1'][2] >= 25 and grp:
            feats.append(grp); grp = []
        else:
            grp.append(m)
    if grp: feats.append(grp)
    for g in feats:
        arcs = [m for m in g if m['mode'] in (2, 3)]
        lines_ = [m for m in g if m['mode'] == 1 and (m['p0'][0] != m['p1'][0] or m['p0'][1] != m['p1'][1])]
        if not arcs: continue
        l0 = g[0]['line']
        label = ''
        for k in range(l0, l0 - 6, -1):
            if k in com_at: 
                label = com_at[k] + (' ' + com_at[k + 1].strip() if (k + 1) in com_at and k + 1 < l0 else ''); break
        zmin = min(m['p1'][2] for m in g if m['p1'][2] is not None)
        S = arcs[0]['S']; Fs = sorted(set(m['F'] for m in g if m['mode'] in (1, 2, 3)))
        full = [a for a in arcs if abs(a['p0'][2] - a['p1'][2]) < 1e-6 and abs(a['p0'][0] - a['p1'][0]) < 1e-6 and abs(a['p0'][1] - a['p1'][1]) < 1e-6]
        helix = [a for a in arcs if abs(a['p0'][2] - a['p1'][2]) > 1e-6]
        pitch = max(abs(a['p0'][2] - a['p1'][2]) for a in helix) if helix else 0
        dirs = set(a['mode'] for a in arcs)
        if lines_ and len(set(round(a['radius'], 3) for a in arcs)) > 1:
            xs = [m['p1'][0] for m in g] ; ys = [m['p1'][1] for m in g]
            # square cutout: outline extents from the non-helix moves
            ox = [m['p1'][0] for m in g if m['line'] > helix[-1]['line']]; oy = [m['p1'][1] for m in g if m['line'] > helix[-1]['line']]
            w = max(ox) - min(ox) + tools[em]['d']; hgt = max(oy) - min(oy) + tools[em]['d']
            rc = min(a['radius'] for a in arcs if a not in helix) + tools[em]['d'] / 2
            cx, cy = (max(ox) + min(ox)) / 2, (max(oy) + min(oy)) / 2
            rows.append(dict(program=onum, face=face, x=round(cx, 3), y=round(cy, 3), dia='%.2f x %.2f sq, corner R%.2f' % (w, hgt, rc),
                             path_r='corner path R%.3f; entry helix R%.3f' % (min(a['radius'] for a in arcs if a not in helix), helix[0]['radius']),
                             tool_r=tools[em]['d'] / 2, method='helical entry (%.1f mm/turn, G0%d) then outline, one pass at Z%.3f' % (pitch, list(dirs)[0], zmin),
                             tool='T%d %s' % (em, tools[em]['desc'][:60]), S=S, F='/'.join('%g' % f for f in Fs), final_z=zmin, line=l0,
                             notes=['slug about %.1f x %.1f mm drops free at the end of the outline' % (w - 2 * tools[em]['d'], hgt - 2 * tools[em]['d'])],
                             shape='square', label=label))
        else:
            r = arcs[0]['radius']; cx, cy = arcs[0]['center']
            d = 2 * (r + tools[em]['d'] / 2)
            fz_c = Fs[-1] / (S * tools[em]['flutes'])
            fz_edge = fz_c * (d / 2) / r
            slug = 2 * (r - tools[em]['d'] / 2)
            nt = ['helix %d turns at %.1f mm/turn + %d full turn(s) at Z%.3f (%.2f mm below a %.3f sheet)' % (len(helix), pitch, len(full), zmin, -zmin - T_SHEET, T_SHEET),
                  'chip load %.4f mm/tooth at the tool center, %.4f at the hole wall' % (fz_c, fz_edge),
                  ('slug D%.1f mm is cut free' % slug) if slug > 0.5 else 'no slug (hole under 2 tool diameters)']
            rows.append(dict(program=onum, face=face, x=round(cx, 3), y=round(cy, 3), dia=round(d, 3), path_r=round(r, 4),
                             tool_r=tools[em]['d'] / 2, method='helical interpolation G0%d (climb with M03)' % list(dirs)[0],
                             tool='T%d %s' % (em, tools[em]['desc'][:60]), S=S, F='/'.join('%g' % f for f in Fs), final_z=zmin, line=l0,
                             notes=nt, shape='round', label=label))
    # cutting data per tool
    for t, v in P['tools'].items():
        d = tools[t]['d']; fl = tools[t]['flutes']
        for S in v['S']:
            vc = math.pi * d * S / 1000
            for F in v['F']:
                cut.append(dict(program=onum, T=t, tool=tools[t]['desc'][:70], d=d, S=S, F=F, vc_m_min=round(vc, 1), sfm=round(vc * 3.2808, 0),
                                mm_rev=round(F / S, 4), mm_tooth=round(F / S / fl, 4) if fl else ''))
    P_issues = [i for i in P['issues'] if 'tool change with spindle' not in i[1]]
    print(onum, 'holes', len([r for r in rows if r['program'] == onum]), 'issues', P_issues, 'G54:', g54[:80])
    for r in rows:
        if r['program'] == onum: r['g54'] = g54

# match to the declared list
for r in rows:
    best = None
    for d in decl:
        if d['prog'] == r['program'] and not d['used'] and abs(d['x'] - r['x']) < 0.02 and abs(d['y'] - r['y']) < 0.02:
            best = d; break
    if best:
        best['used'] = True
        r['purpose'] = best['name']; r['declared'] = best['size']; r['source'] = best['src']
        ds = re.search(r'([\d.]+)', best['size'])
        if r['shape'] == 'round' and abs(float(ds.group(1)) - float(r['dia'])) > 0.011:
            r['notes'].append('DIAMETER DISAGREES with out/box.md (%s)' % best['size'])
    else:
        r['purpose'] = r.get('label', '?'); r['declared'] = 'NOT IN out/box.md at this XY'; r['source'] = ''
        r['notes'].append('no row in out/box.md within 0.02 mm')
missing = [d for d in decl if not d['used']]
rows.sort(key=lambda r: (r['program'], r['line']))
k = {}
with open(OUT + '/box-holes-table.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['program', 'face', 'hole_id', 'purpose', 'x_mm_g54', 'y_mm_g54', 'g54_definition_from_header', 'finished_dia_mm',
                'toolpath_radius_mm', 'tool_radius_mm', 'method', 'tool', 'S_rpm', 'F_mm_min', 'final_z_mm', 'sheet_thickness_assumed_mm',
                'program_line', 'repo_declared_size', 'repo_source', 'notes'])
    for r in rows:
        k[r['program']] = k.get(r['program'], 0) + 1
        w.writerow([r['program'], r['face'], '%s-%s%02d' % (r['program'][-1], r['face'][0].upper(), k[r['program']]), r['purpose'], '%.3f' % r['x'], '%.3f' % r['y'],
                    r['g54'], r['dia'], r['path_r'], r['tool_r'], r['method'], r['tool'], '%g' % r['S'], r['F'], '%.4f' % r['final_z'], T_SHEET,
                    r['line'], r['declared'], r['source'], '; '.join(r['notes'])])
with open(OUT + '/boxrot-box-cutdata.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(cut[0].keys())); w.writeheader(); w.writerows(cut)
print('total features', len(rows), 'per program', k, 'declared', len(decl), 'declared but not found in G-code', missing)
