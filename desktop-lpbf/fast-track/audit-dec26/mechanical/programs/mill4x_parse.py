#!/usr/bin/env python3
"""Independent Haas NGC mill parser for the FT-1 audit (fork B). Not derived from the repo's mill4.py.
Usage: mill4x_parse.py <file.nc> ...   -> prints a JSON summary per program; importable (parse()).
Handles: comments, N words, G00/G01/G02/G03 (incremental IJ, helical Z), G81/G83/G84 with R/Q, G80, G98/G99,
G54-G59, G43 H, G49, G53, T..M06, S/M03/M04/M05, M08/M09, M10/M11, A axis, M30.
"""
import json, math, re, sys

WORD = re.compile(r'([A-Z])\s*([-+]?\d*\.?\d+)')

def strip_comments(line):
    out, depth, com, cur = [], 0, [], []
    for ch in line:
        if ch == '(':
            depth += 1; cur = []
        elif ch == ')':
            depth -= 1; com.append(''.join(cur))
        elif depth > 0:
            cur.append(ch)
        else:
            out.append(ch)
    return ''.join(out).strip(), com

def parse(path):
    P = dict(path=path, onum=None, lines=0, events=[], issues=[], tools={}, header=[], moves=[], holes=[],
             safe_start=None, ended=dict(m30=False, m05=False, m09=False, g53z=False, g53y=False, g49=False))
    st = dict(X=None, Y=None, Z=None, A=0.0, F=None, S=None, T=None, H=None, wcs=None, mode=None, plane='G17',
              units=None, absmode=None, ret='G98', R=None, Q=None, cycZ=None, spindle=False, coolant=False,
              brake=True, g43=False, initZ=None, tool_fresh=False, z_since_tc=False)
    cur_tool = None
    first_code = True
    with open(path) as fh:
        raw = fh.read().splitlines()
    P['lines'] = len(raw)
    for ln, line in enumerate(raw, 1):
        code, com = strip_comments(line.upper())
        if cur_tool is None:
            P['header'] += com
        if not code or code == '%':
            continue
        if code.startswith('O') and P['onum'] is None and re.match(r'O\d+', code):
            P['onum'] = re.match(r'O\d+', code).group(0); continue
        words = [(m.group(1), m.group(2)) for m in WORD.finditer(code)]
        if not words:
            continue
        G = [float(v) for k, v in words if k == 'G']
        M = [int(float(v)) for k, v in words if k == 'M']
        W = {k: float(v) for k, v in words if k not in 'GMN'}
        if first_code:
            first_code = False
            P['safe_start'] = dict(line=ln, text=code, ok=all(g in G for g in (17, 21, 40, 49, 80, 90)))
        if 21 in G: st['units'] = 'mm'
        if 20 in G: st['units'] = 'inch'; P['issues'].append((ln, 'G20 inch'))
        if 90 in G: st['absmode'] = 'G90'
        if 91 in G: st['absmode'] = 'G91'; P['issues'].append((ln, 'G91 incremental'))
        for g in (54, 55, 56, 57, 58, 59):
            if g in G: st['wcs'] = 'G%d' % g
        if 98 in G: st['ret'] = 'G98'
        if 99 in G: st['ret'] = 'G99'
        if 41 in G or 42 in G: P['issues'].append((ln, 'cutter comp used'))
        g53 = 53 in G
        if 'T' in W and 6 in M:
            cur_tool = int(W['T'])
            st['T'] = cur_tool; st['g43'] = False; st['H'] = None; st['z_since_tc'] = False
            if st['spindle']:
                P['issues'].append((ln, 'tool change with spindle not stopped by M05 (Haas M06 stops it; note)'))
            st['spindle'] = False
            P['tools'].setdefault(cur_tool, dict(T=cur_tool, line=ln, S=set(), F=set(), ops=[], zmin=1e9, zmax=-1e9,
                                                 n_g1=0, n_g0=0, n_arc=0, n_cyc=0, H=None, desc=' '.join(com)))
            P['events'].append((ln, 'TC', cur_tool))
        if 'S' in W:
            st['S'] = W['S']
            if cur_tool is not None: P['tools'][cur_tool]['S'].add(W['S'])
        if 3 in M: st['spindle'] = True; st['dir'] = 'M03'
        if 4 in M: st['spindle'] = True; st['dir'] = 'M04'; P['issues'].append((ln, 'M04'))
        if 5 in M: st['spindle'] = False; P['ended']['m05'] = True
        if 8 in M: st['coolant'] = True
        if 9 in M: st['coolant'] = False; P['ended']['m09'] = True
        if 11 in M: st['brake'] = False
        if 10 in M: st['brake'] = True
        if 30 in M: P['ended']['m30'] = True
        if 49 in G: st['g43'] = False; P['ended']['g49'] = True if g53 else P['ended']['g49']
        if 43 in G:
            st['g43'] = True; st['H'] = int(W.get('H', -1))
            if cur_tool is not None:
                P['tools'][cur_tool]['H'] = st['H']
                if st['H'] != cur_tool:
                    P['issues'].append((ln, 'G43 H%s does not match T%s' % (st['H'], cur_tool)))
        if g53:
            if 'Z' in W: P['ended']['g53z'] = True; st['Z'] = None
            if 'Y' in W: P['ended']['g53y'] = True; st['Y'] = None
            if 'X' in W: st['X'] = None
            P['events'].append((ln, 'G53', dict(W)))
            continue
        # motion mode
        for g in G:
            if g in (0, 1, 2, 3, 81, 82, 83, 84, 73, 85, 86):
                st['mode'] = int(g)
                if g >= 73:
                    st['initZ'] = st['Z']
            if g == 80: st['mode'] = None; st['cycZ'] = None; st['R'] = None
        if 'F' in W:
            st['F'] = W['F']
            if cur_tool is not None: P['tools'][cur_tool]['F'].add(W['F'])
        has_axis = any(k in W for k in 'XYZA')
        if 'A' in W and W['A'] != st['A']:
            if st['brake']:
                P['issues'].append((ln, 'A move with brake on (no M11 before)'))
            if st['mode'] not in (0,):
                P['issues'].append((ln, 'A move not in G00'))
            P['events'].append((ln, 'A', dict(a0=st['A'], a1=W['A'], Z=st['Z'], X=st['X'], Y=st['Y'], T=cur_tool)))
            st['A'] = W['A']
        if not has_axis:
            continue
        if cur_tool is None:
            P['issues'].append((ln, 'axis move before any tool change: ' + code)); continue
        tl = P['tools'][cur_tool]
        if st['mode'] in (81, 82, 83, 84, 73, 85, 86):
            if 'R' in W: st['R'] = W['R']
            if 'Q' in W: st['Q'] = W['Q']
            if 'Z' in W: st['cycZ'] = W['Z']
            x = W.get('X', st['X']); y = W.get('Y', st['Y'])
            if not st['g43']: P['issues'].append((ln, 'canned cycle without G43 active'))
            if not st['spindle']: P['issues'].append((ln, 'canned cycle with spindle off'))
            if st['R'] is None or st['cycZ'] is None: P['issues'].append((ln, 'canned cycle missing R or Z'))
            P['holes'].append(dict(line=ln, cyc=st['mode'], T=cur_tool, X=x, Y=y, A=st['A'], Z=st['cycZ'], R=st['R'],
                                   Q=st['Q'], S=st['S'], F=st['F'], ret=st['ret'], initZ=st['initZ'], wcs=st['wcs']))
            tl['n_cyc'] += 1
            tl['zmin'] = min(tl['zmin'], st['cycZ'])
            st['X'], st['Y'] = x, y
            st['Z'] = st['initZ'] if st['ret'] == 'G98' else st['R']
            continue
        x0, y0, z0 = st['X'], st['Y'], st['Z']
        x1 = W.get('X', x0); y1 = W.get('Y', y0); z1 = W.get('Z', z0)
        mv = dict(line=ln, mode=st['mode'], T=cur_tool, p0=(x0, y0, z0), p1=(x1, y1, z1), A=st['A'], F=st['F'], S=st['S'],
                  I=W.get('I'), J=W.get('J'), wcs=st['wcs'], g43=st['g43'], spindle=st['spindle'])
        if 'Z' in W:
            if not st['g43']:
                P['issues'].append((ln, 'Z move with no G43 active after T%s: %s' % (cur_tool, code)))
            st['z_since_tc'] = True
        if st['mode'] in (1, 2, 3):
            if not st['spindle']: P['issues'].append((ln, 'feed move with spindle off'))
            if st['F'] is None: P['issues'].append((ln, 'feed move with no F'))
            tl['n_g1' if st['mode'] == 1 else 'n_arc'] += 1
        else:
            tl['n_g0'] += 1
        if st['mode'] in (2, 3):
            i = W.get('I', 0.0); j = W.get('J', 0.0)
            cx, cy = x0 + i, y0 + j
            r0 = math.hypot(i, j); r1 = math.hypot(x1 - cx, y1 - cy)
            mv['center'] = (cx, cy); mv['radius'] = r0
            if abs(r0 - r1) > 0.01:
                P['issues'].append((ln, 'arc radius mismatch %.4f vs %.4f' % (r0, r1)))
        if z1 is not None:
            tl['zmin'] = min(tl['zmin'], z1); tl['zmax'] = max(tl['zmax'], z1)
        P['moves'].append(mv)
        st['X'], st['Y'], st['Z'] = x1, y1, z1
    for t in P['tools'].values():
        t['S'] = sorted(t['S']); t['F'] = sorted(t['F'])
    return P

def extents(P):
    xs = [m['p1'][0] for m in P['moves'] if m['p1'][0] is not None] + [h['X'] for h in P['holes'] if h['X'] is not None]
    ys = [m['p1'][1] for m in P['moves'] if m['p1'][1] is not None] + [h['Y'] for h in P['holes'] if h['Y'] is not None]
    zs = [m['p1'][2] for m in P['moves'] if m['p1'][2] is not None] + [h['Z'] for h in P['holes']]
    f = lambda v: (min(v), max(v)) if v else None
    return dict(x=f(xs), y=f(ys), z=f(zs))

if __name__ == '__main__':
    for p in sys.argv[1:]:
        P = parse(p)
        out = dict(file=p.split('/')[-1], onum=P['onum'], lines=P['lines'], safe_start=P['safe_start'], end=P['ended'],
                   extents=extents(P), n_moves=len(P['moves']), n_holes=len(P['holes']),
                   tools={t: {k: v for k, v in d.items() if k != 'ops'} for t, d in P['tools'].items()},
                   issues=P['issues'][:40], n_issues=len(P['issues']))
        print(json.dumps(out, indent=1, default=str))
