#!/usr/bin/env python3
"""Independent checker for the posted Haas mill programs (shop/programs/haas/*.nc, PR 504 cf54bf0).

Own parser (no repo code imported). For each program it reports: safe-start words, tool changes and the
G43 H that follows, spindle speeds against the VF-4 (8,100) and DM-1 (10,000) limits, surface speed and
chip load per cutting tool (from the header's D and the flute count in the tool name), canned cycles
(R plane, depth, peck), extents, the program end, and G00 moves that end inside stock that no earlier feed
move has cut (a coarse 2.5D height map of the header's stock box; side setups start from the full box, so
those flags need a look and are not proof).

usage: haas_audit.py <dir with .nc> <out.csv> <out.json>
"""
import sys, re, os, math, json, csv
import numpy as np

WORD = re.compile(r'([A-Z])\s*([-+]?\d*\.?\d+)')
HDR_TOOL = re.compile(r'^\(T(\d+) = LIBRARY T(\d+) (.*)$')

def strip_comments(line):
    out, depth = [], 0
    for ch in line:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return ''.join(out).strip()

def flutes_of(name):
    m = re.search(r'(\d)-FLUTE', name)
    if m: return int(m.group(1))
    m = re.search(r'(\d) INSERTS', name)
    if m: return int(m.group(1))
    return None

def parse_header(lines):
    """tools {haasT: dict}, stock box, G54 shift, hold, stock text"""
    hdr = []
    for ln in lines:
        s = ln.strip()
        if s.startswith('(') or s.startswith('%') or s.startswith('O'):
            hdr.append(s)
        else:
            break
    # join continuation lines "(  ...)"
    joined = []
    for s in hdr:
        if s.startswith('(  ') and joined:
            joined[-1] = joined[-1].rstrip(')') + ' ' + s[1:].strip()
        else:
            joined.append(s)
    tools, stock, shift, hold, stocktxt, setup = {}, None, None, '', '', ''
    for s in joined:
        m = HDR_TOOL.match(s)
        if m:
            name = m.group(3)
            d = re.search(r'\bD(\d+\.\d+)', name)
            so = re.search(r'STICK-OUT (\d+\.?\d*)', name)
            fl = re.search(r'FLUTES (\d+\.?\d*)\)?$', name.strip())
            fl2 = re.search(r'FLUTES (\d+\.?\d*)', name[name.find('STICK-OUT'):]) if 'STICK-OUT' in name else None
            tools[int(m.group(1))] = dict(lib=int(m.group(2)), name=name.rstrip(')'), d=float(d.group(1)) if d else None,
                                         stickout=float(so.group(1)) if so else None,
                                         flute_len=float(fl2.group(1)) if fl2 else None,
                                         nflutes=flutes_of(name),
                                         kind=('drill' if ' DRILL' in name and 'SPOT' not in name else
                                               'spot' if 'SPOT' in name else 'facemill' if 'FACE MILL' in name else 'endmill'))
        m = re.match(r'^\(STOCK BOX IN THIS SETUP: ([\d.]+) X ([\d.]+) X ([\d.]+)', s)
        if m: stock = tuple(float(m.group(i)) for i in (1, 2, 3))
        m = re.match(r'^\(G54 = .*SHIFTED BY X([-\d.]+) Y([-\d.]+) Z([-\d.]+)', s)
        if m: shift = tuple(float(m.group(i)) for i in (1, 2, 3))
        if s.startswith('(HOLD:'): hold = s[1:-1]
        if s.startswith('(STOCK:'): stocktxt = s[1:-1]
        if s.startswith('(SETUP:'): setup = s[1:-1]
    return dict(tools=tools, stock=stock, shift=shift, hold=hold, stocktxt=stocktxt, setup=setup, header=joined)

def audit(path):
    raw = open(path).read().splitlines()
    H = parse_header(raw)
    res = dict(file=os.path.basename(path), issues=[], tools={}, cycles=[], hold=H['hold'], stock=H['stock'],
               shift=H['shift'], stocktxt=H['stocktxt'], setup=H['setup'])
    iss = res['issues']
    # stock box in G54: G54 origin = stock top front-left corner shifted by (sx, sy, sz)
    if H['stock'] and H['shift']:
        (bx, by, bz), (sx, sy, sz) = H['stock'], H['shift']
        x0, x1 = -sx, bx - sx
        y0, y1 = -sy, by - sy
        ztop, zbot = -sz, -sz - bz
    else:
        x0 = x1 = y0 = y1 = ztop = zbot = None
        iss.append(('header', 0, 'no stock box or G54 shift in header'))
    res['stock_g54'] = dict(x0=x0, x1=x1, y0=y0, y1=y1, ztop=ztop, zbot=zbot)
    # height map
    hm = None
    if x0 is not None:
        cell = max(0.5, max(x1 - x0, y1 - y0) / 500.0)
        pad = 40.0
        nx = int(math.ceil((x1 - x0 + 2 * pad) / cell)) + 1
        ny = int(math.ceil((y1 - y0 + 2 * pad) / cell)) + 1
        hm = np.full((nx, ny), -1e9)       # outside stock: nothing there
        ix0, ix1 = int(round(pad / cell)), int(round((pad + x1 - x0) / cell))
        iy0, iy1 = int(round(pad / cell)), int(round((pad + y1 - y0) / cell))
        hm[ix0:ix1 + 1, iy0:iy1 + 1] = ztop
        ox, oy = x0 - pad, y0 - pad
    def stamp(x, y, z, r, test=False):
        """cut (or test) a flat-ended disc of radius r at x, y down to z. test: return the highest stock under it"""
        if hm is None: return None
        i0, i1 = int((x - r - ox) / cell), int((x + r - ox) / cell) + 1
        j0, j1 = int((y - r - oy) / cell), int((y + r - oy) / cell) + 1
        i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(i1, hm.shape[0] - 1), min(j1, hm.shape[1] - 1)
        if i1 < i0 or j1 < j0: return -1e9
        ii = np.arange(i0, i1 + 1)[:, None] * cell + ox - x
        jj = np.arange(j0, j1 + 1)[None, :] * cell + oy - y
        rr = r - (0.71 * cell if test else 0.0)          # test with a slightly smaller disc: no grid false alarms
        mask = ii * ii + jj * jj <= rr * rr
        sub = hm[i0:i1 + 1, j0:j1 + 1]
        if test:
            return float(sub[mask].max()) if mask.any() else -1e9
        np.minimum(sub, np.where(mask, z, 1e9), out=sub)
        return None

    st = dict(x=None, y=None, z=None, motion=None, cyc=None, T=None, H=None, S=None, F=None, wcs=None, R=None, Q=None,
              spindle=False, coolant=False, abs=True)
    safe = None
    pending_T = None        # tool changed, no G43 yet
    used = {}
    xmin = ymin = zmin = 1e9; xmax = ymax = zmax = -1e9
    ended = dict(M30=False, M05=False, M09=False, G53Z=False)
    n_g0_into = 0
    for ln_no, ln in enumerate(raw, 1):
        code = strip_comments(ln)
        if not code or code == '%' or code.startswith('O'):
            continue
        words = [(a, float(b)) for a, b in WORD.findall(code)]
        if not words: continue
        gs = [int(round(v * 10)) / 10 for a, v in words if a == 'G']
        ms = [int(v) for a, v in words if a == 'M']
        d = {a: v for a, v in words if a not in 'GMN'}
        if safe is None:
            safe = set(gs)
            need = {17.0, 21.0, 40.0, 49.0, 80.0, 90.0}
            if not need <= safe:
                iss.append(('safe-start', ln_no, 'first block lacks %s: %s' % (sorted(need - safe), code)))
        if 20.0 in gs: iss.append(('units', ln_no, 'G20 in a mm program'))
        if 91.0 in gs and 28.0 not in gs: iss.append(('G91', ln_no, code))
        if 41.0 in gs or 42.0 in gs: iss.append(('cutter-comp', ln_no, code))
        for g in gs:
            if 54.0 <= g <= 59.0: st['wcs'] = g
        if 'T' in d and 6 in ms:
            st['T'] = int(d['T']); pending_T = st['T']
            st['spindle'] = False
            if st['T'] not in H['tools']: iss.append(('tool-not-in-header', ln_no, code))
            used.setdefault(st['T'], dict(S=set(), feeds=set(), zmin=1e9, plunge=set(), lines=0, cyc=[], zmin_feed_xy=1e9))
        elif 'T' in d and 6 not in ms:
            iss.append(('T-without-M06', ln_no, code))
        if 'S' in d:
            st['S'] = d['S']
            if st['T'] in used: used[st['T']]['S'].add(d['S'])
            if d['S'] > 8100: iss.append(('rpm>VF-4', ln_no, 'S%g' % d['S']))
            if d['S'] > 10000: iss.append(('rpm>DM-1', ln_no, 'S%g' % d['S']))
        if 3 in ms: st['spindle'] = True
        if 4 in ms: iss.append(('M04', ln_no, code))
        if 5 in ms: st['spindle'] = False; ended['M05'] = True
        if 8 in ms: st['coolant'] = True
        if 9 in ms: st['coolant'] = False; ended['M09'] = True
        if 30 in ms: ended['M30'] = True
        if 53.0 in gs:
            if 'Z' in d: ended['G53Z'] = True; st['z'] = 1e6     # machine-coordinate retract: far above
            continue
        if 43.0 in gs:
            st['H'] = int(d.get('H', -1))
            if st['H'] != st['T']: iss.append(('H!=T', ln_no, code))
            pending_T = None
        # motion mode
        for g in gs:
            if g in (0.0, 1.0, 2.0, 3.0): st['motion'] = g; st['cyc'] = None
            if g in (81.0, 82.0, 83.0, 84.0, 73.0, 85.0, 86.0): st['cyc'] = g
            if g == 80.0: st['cyc'] = None
        if 'F' in d: st['F'] = d['F']
        has_xyz = any(k in d for k in 'XYZ')
        if not has_xyz: continue
        if pending_T is not None and 'Z' in d and st['cyc'] is None:
            iss.append(('Z-move-before-G43', ln_no, code))
        nx_, ny_, nz_ = d.get('X', st['x']), d.get('Y', st['y']), d.get('Z', st['z'])
        tool = H['tools'].get(st['T'], {})
        r = (tool.get('d') or 0.0) / 2.0
        u = used.get(st['T'])
        if st['cyc'] is not None:
            # canned cycle: X Y = hole, Z = bottom, R = plane
            if 'R' in d: st['R'] = d['R']
            if 'Q' in d: st['Q'] = d['Q']
            zb = d.get('Z', st.get('cz'))
            st['cz'] = zb
            hx, hy = d.get('X', st['x']), d.get('Y', st['y'])
            cy = dict(line=ln_no, g=st['cyc'], x=hx, y=hy, z=zb, r=st['R'], q=st['Q'] if st['cyc'] == 83.0 else None,
                      f=st['F'], s=st['S'], T=st['T'], d=tool.get('d'))
            res['cycles'].append(cy)
            if not st['spindle']: iss.append(('cycle-spindle-off', ln_no, code))
            if ztop is not None and st['R'] is not None and st['R'] < ztop + 0.99:
                # R plane under 1 mm above the stock top: check what is really under the drill
                top = stamp(hx, hy, 0, max(r, 0.6), test=True) if hm is not None else None
                if top is not None and st['R'] < top + 0.99:
                    iss.append(('R-plane-low', ln_no, 'R%g, material top under the drill at Z%.2f: %s' % (st['R'], top, code)))
            if u is not None:
                u['zmin'] = min(u['zmin'], zb); u['feeds'].add(st['F']); u['cyc'].append(cy)
            if hm is not None and zb is not None: stamp(hx, hy, zb, r)
            st['x'], st['y'] = hx, hy
            st['z'] = st['R'] if st['R'] is not None else st['z']
            xmin, xmax = min(xmin, hx), max(xmax, hx); ymin, ymax = min(ymin, hy), max(ymax, hy); zmin = min(zmin, zb)
            continue
        if st['x'] is None or st['y'] is None:
            # first XY move
            st['x'], st['y'] = nx_ if nx_ is not None else 0.0, ny_ if ny_ is not None else 0.0
            if nz_ is not None: st['z'] = nz_
            continue
        if st['z'] is None:
            st['z'] = nz_ if nz_ is not None else 1e6
            continue
        px, py, pz = st['x'], st['y'], st['z']
        if nz_ is None: nz_ = pz
        dist = math.hypot(nx_ - px, ny_ - py)
        if st['motion'] == 0.0:
            # rapid: test the end point and the path against the stock as cut so far
            if hm is not None and nz_ < 1e5:
                n = max(1, int(dist / max(cell, r if r > 0 else cell)))
                worst = -1e9
                for k in range(0, n + 1):
                    t = k / n
                    zz = (pz if pz < 1e5 else nz_) + ((nz_ - pz) * t if pz < 1e5 else 0.0)
                    top = stamp(px + (nx_ - px) * t, py + (ny_ - py) * t, 0, max(r, 0.6), test=True)
                    worst = max(worst, top - zz)
                if worst > 0.05:
                    n_g0_into += 1
                    if n_g0_into <= 12:
                        iss.append(('G00-into-stock', ln_no, 'rapid ends %.2f mm inside uncut stock (tool T%s, D%s): %s'
                                    % (worst, st['T'], tool.get('d'), code)))
        else:
            if not st['spindle']: iss.append(('feed-spindle-off', ln_no, code))
            if st['F'] is None or st['F'] <= 0: iss.append(('no-feed', ln_no, code))
            if st['motion'] in (2.0, 3.0):
                i_, j_ = d.get('I', 0.0), d.get('J', 0.0)
                cx, cy_ = px + i_, py + j_
                r0, r1 = math.hypot(px - cx, py - cy_), math.hypot(nx_ - cx, ny_ - cy_)
                if abs(r0 - r1) > 0.02: iss.append(('arc-radius-mismatch', ln_no, '%.3f vs %.3f: %s' % (r0, r1, code)))
                a0, a1 = math.atan2(py - cy_, px - cx), math.atan2(ny_ - cy_, nx_ - cx)
                if st['motion'] == 2.0:
                    sweep = (a0 - a1) % (2 * math.pi)
                else:
                    sweep = (a1 - a0) % (2 * math.pi)
                if sweep < 1e-9: sweep = 2 * math.pi
                n = max(2, int(r0 * sweep / max(cell, 0.5)))
                for k in range(1, n + 1):
                    t = k / n
                    a = a0 + (-sweep if st['motion'] == 2.0 else sweep) * t
                    if hm is not None: stamp(cx + r0 * math.cos(a), cy_ + r0 * math.sin(a), pz + (nz_ - pz) * t, r)
                res.setdefault('arcs', []).append(dict(line=ln_no, cx=round(cx, 3), cy=round(cy_, 3), r=round(r0, 4),
                                                       z=nz_, T=st['T'], d=tool.get('d')))
            else:
                n = max(1, int(dist / max(cell, 0.5)))
                if hm is not None and pz < 1e5:
                    for k in range(0, n + 1):
                        t = k / n
                        stamp(px + (nx_ - px) * t, py + (ny_ - py) * t, pz + (nz_ - pz) * t, r)
            if u is not None and st['F'] is not None and st['F'] < 4999:
                u['feeds'].add(st['F'])
                if dist < 1e-6 and nz_ < pz: u['plunge'].add(st['F'])
                u['zmin'] = min(u['zmin'], nz_)
                if dist > 1e-6: u['zmin_feed_xy'] = min(u['zmin_feed_xy'], nz_)
        st['x'], st['y'], st['z'] = nx_, ny_, nz_
        if nz_ < 1e5:
            xmin, xmax = min(xmin, nx_), max(xmax, nx_); ymin, ymax = min(ymin, ny_), max(ymax, ny_)
            zmin, zmax = min(zmin, nz_), max(zmax, nz_)
    if n_g0_into > 12: iss.append(('G00-into-stock', 0, '%d more' % (n_g0_into - 12)))
    for k, v in ended.items():
        if not v: iss.append(('program-end', 0, 'no %s' % k))
    res['extents'] = dict(xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax, zmin=zmin, zmax=zmax)
    res['wcs'] = st['wcs']
    # per-tool cutting data
    for t, u in used.items():
        tool = H['tools'].get(t, {})
        dia, nf = tool.get('d'), tool.get('nflutes')
        row = dict(T=t, lib=tool.get('lib'), name=tool.get('name', '?')[:70], d=dia, kind=tool.get('kind'),
                   S=sorted(u['S']), fmin=min(u['feeds']) if u['feeds'] else None, fmax=max(u['feeds']) if u['feeds'] else None,
                   zmin=u['zmin'] if u['zmin'] < 1e8 else None, stickout=tool.get('stickout'), flute_len=tool.get('flute_len'))
        if dia and u['S']:
            s = max(u['S'])
            row['vc_m_min'] = round(math.pi * dia * s / 1000.0, 1)
            if u['feeds']:
                if tool.get('kind') in ('drill', 'spot'):
                    row['mm_rev_max'] = round(max(u['feeds']) / s, 4)
                elif nf:
                    row['fz_max_mm'] = round(max(u['feeds']) / (s * nf), 4)
        if ztop is not None and row['zmin'] is not None:
            depth = ztop - row['zmin']
            row['depth_below_stock_top'] = round(depth, 2)
            if tool.get('stickout') and depth > tool['stickout'] - 2.0:
                iss.append(('depth>stick-out', 0, 'T%d %s: %.1f mm below the stock top, stick-out %.0f' % (t, row['name'][:30], depth, tool['stickout'])))
            if tool.get('kind') == 'endmill' and tool.get('flute_len') and u['zmin_feed_xy'] < 1e8:
                dxy = ztop - u['zmin_feed_xy']
                row['side_depth'] = round(dxy, 2)
                if dxy > tool['flute_len'] + 0.01:
                    iss.append(('depth>flute-length', 0, 'T%d D%.2f: side cutting %.1f mm below the stock top, flutes %.1f'
                                % (t, dia, dxy, tool['flute_len'])))
        res['tools'][t] = row
    return res

def main():
    d, out_csv, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
    files = sorted(f for f in os.listdir(d) if f.endswith('.nc'))
    allres = []
    for f in files:
        r = audit(os.path.join(d, f))
        allres.append(r)
    with open(out_csv, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['file', 'kind', 'line', 'detail'])
        for r in allres:
            for k, ln, det in r['issues']:
                w.writerow([r['file'], k, ln, det])
    slim = []
    for r in allres:
        slim.append(dict(file=r['file'], hold=r['hold'], stock=r['stock'], shift=r['shift'], stock_g54=r['stock_g54'],
                         wcs=r['wcs'], extents=r['extents'], tools=r['tools'], n_cycles=len(r['cycles']),
                         cycles=r['cycles'][:400], n_issues=len(r['issues'])))
    json.dump(slim, open(out_json, 'w'), indent=0, default=lambda o: sorted(o) if isinstance(o, set) else str(o))
    from collections import Counter
    c = Counter(k for r in allres for k, _, _ in r['issues'])
    print(len(files), 'programs;', sum(len(r['issues']) for r in allres), 'issue rows')
    for k, n in c.most_common(): print('  %-22s %d' % (k, n))

if __name__ == '__main__':
    main()
