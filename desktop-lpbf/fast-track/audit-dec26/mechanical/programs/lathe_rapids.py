#!/usr/bin/env python3
"""List every rapid (G00) in the ST-25Y programs that ends below the finished front face (Z < 0) with a turning tool,
and every move of any kind that goes behind the jaw face stated in the header. Audit Dec 26-28 (fork L).
Usage: python lathe_rapids.py <st25y dir> <out dir>  -> lathe-rapids.csv, lathe-jaw-clearance.csv
The jaw face Z (G54) is worked out from the header's own words:
  'PART Z a TO b' for the grip with 'PART Z = c + Z' or 'PART Z = -Z', or 'n MM OUT' measured from the raw end
  (the raw end lies between the first facing pass and 1.5 mm above it; both bounds are written).
'deepest' looks only at turning tools at X > 30 mm (where the jaws are); live tools are left out."""
import csv, glob, os, re, sys
WORD = re.compile(r'([A-Z])\s*(-?\d*\.?\d+)')
src, out = sys.argv[1], sys.argv[2]
rap, jaw = [], []
for p in sorted(glob.glob(os.path.join(src, '*.nc'))):
    name = os.path.basename(p)
    lines = open(p).read().splitlines()
    head = ' '.join(l.strip('()') for l in lines[:40] if l.startswith('('))
    head = re.sub(r'\s+', ' ', head)
    hold = re.search(r'HOLD: (.*?) G54:', head).group(1)
    m = re.search(r'PART Z = ([-0-9.]+) \+ Z', head)
    neg = 'PART Z = -Z' in head
    zj = None
    g = re.search(r'\[PART Z ([-0-9.]+)[ -]+(?:TO )?([-0-9.]+)\]', hold)
    if g:
        a, b = float(g.group(1)), float(g.group(2))
        if m: zj = max(a, b) - float(m.group(1))        # jaws below the part: their top face
        elif neg: zj = -min(a, b)                         # part upside down: jaws start at the smaller part z
    mo = re.search(r'(\d+) MM OUT', hold)
    raw_top = None
    X = Z = None; mot = 0; T = None; live = False; zmin = (1e9, 0, '')
    for i, l in enumerate(lines, 1):
        s = re.sub(r'\([^)]*\)', '', l).strip()
        if not s or s[0] in '%O': continue
        w = WORD.findall(s)
        gs = [float(v) for k, v in w if k == 'G']; ms = [int(float(v)) for k, v in w if k == 'M']
        d = {k: float(v) for k, v in w if k not in 'GMN'}
        if 'T' in d and not gs: T = int(d['T']) // 100; continue
        if 133 in ms: live = True
        if 135 in ms: live = False
        if 53 in gs:
            X = Z = None            # home move: the old position no longer holds
            continue
        if 50 in gs or 76 in gs or 71 in gs or 70 in gs: continue
        for gg in gs:
            if gg in (0, 1): mot = int(gg)
        cyc = any(gg in (81, 83, 95, 195, 241, 243) for gg in gs)
        nx, nz = d.get('X', X), d.get('Z', Z)
        if raw_top is None and mot == 1 and 'X' in d and Z is not None and not live:
            raw_top = Z                                                 # Z of the first facing pass
        if ('X' in d or 'Z' in d) and nz is not None and nx is not None and not cyc:
            if nz < zmin[0] and not live and nx > 30: zmin = (nz, i, s, T, nx)
            if mot == 0 and nz < -1e-6 and not live:
                rap.append(dict(file=name, line=i, tool=T, X=nx, Z=nz, fromX=X, fromZ=Z, raw=s))
        X, Z = nx, nz
    zj2 = zj
    if zj is None and mo and raw_top is not None:
        # 'n MM OUT' is measured from the sawn end, which lies between the first facing pass and 1.5 mm above it
        # (the generator's largest roughing depth; st25y.py faces the port blocks from Z+2.0 with a first pass at Z0.5)
        zj, zj2 = raw_top - float(mo.group(1)), raw_top + 1.5 - float(mo.group(1))
    jaw.append(dict(file=name, hold=hold[:90], raw_top_z=raw_top, jaw_face_z=zj, jaw_face_z_if_first_pass_takes_1p5=zj2, deepest_od_tool_z=zmin[0] if zmin[0] < 1e8 else '',
                    at_line=zmin[1], tool=zmin[3] if len(zmin) > 3 else '', at_X=zmin[4] if len(zmin) > 4 else '',
                    clearance_mm=(round(zmin[0] - zj, 3) if (zj is not None and zmin[0] < 1e8) else ''),
                    clearance_mm_worst=(round(zmin[0] - zj2, 3) if (zj2 is not None and zmin[0] < 1e8) else '')))
for fn, data in (('lathe-rapids.csv', rap), ('lathe-jaw-clearance.csv', jaw)):
    with open(os.path.join(out, fn), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(data[0].keys())); wr.writeheader(); wr.writerows(data)
for j in jaw:
    print('%-22s first face pass %5s jaw face %8s..%8s deepest %8s (T%s line %s X%s) clearance %6s..%6s | %s' % (j['file'][:22], j['raw_top_z'], j['jaw_face_z'], j['jaw_face_z_if_first_pass_takes_1p5'], j['deepest_od_tool_z'], j['tool'], j['at_line'], j['at_X'], j['clearance_mm'], j['clearance_mm_worst'], j['hold'][:60]))
print(len(rap), 'rapids ending below Z0 with a turning tool')
