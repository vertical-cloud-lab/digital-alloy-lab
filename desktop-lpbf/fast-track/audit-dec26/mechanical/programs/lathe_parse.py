#!/usr/bin/env python3
"""Independent parser and checks for the ST-25Y programs of PR 504 (cf54bf0), shop/programs/st25y/*.nc.

Audit of Dec 26-28, 2026 (fork L). Not derived from the repo's st25y.py / lathe_sim.py. Standard library only.
Usage: python lathe_parse.py <st25y dir> <out dir>
Writes lathe-summary.csv (one row per tool block), lathe-flags.csv (one row per flag), lathe-cycles.csv
(every canned cycle, thread and tap line with the modes active when it is read).
Limits used (shop/machines.csv): main spindle 3,400 rpm, live tools 4,000 rpm, Y +-51 mm, bar 76 mm, chuck 254 mm.
"""
import csv, glob, math, os, re, sys

SPINDLE_MAX, LIVE_MAX, Y_MAX, BAR_MAX = 3400.0, 4000.0, 51.0, 76.0
WORD = re.compile(r'([A-Z])\s*(-?\d*\.?\d+)')


def strip(line):
    return re.sub(r'\([^)]*\)', '', line).strip()


def parse(path):
    raw = open(path).read().splitlines()
    name = os.path.basename(path)
    head = []
    for l in raw:
        if l.startswith('G00 G18'):
            break
        head.append(l)
    htxt = ' '.join(x.strip('()') for x in head if x.startswith('('))
    htxt = re.sub(r'\s+', ' ', htxt)
    info = dict(file=name, header=htxt)
    m = re.search(r'STOCK: ([^\[]*)\[([0-9.]+)', htxt)
    info['stock_d'] = float(m.group(2)) if m else None
    m = re.search(r'ID ([0-9.]+)\]', htxt)
    info['stock_id'] = float(m.group(1)) if m else (12.70 - 2 * 0.89 if 'X 0.89' in htxt else 0.0)
    m = re.search(r'(\d+) MM OUT', htxt)
    info['out'] = float(m.group(1)) if m else None
    m = re.search(r'SAWN ([0-9.]+) LONG', htxt)
    info['sawn'] = float(m.group(1)) if m else None
    info['mat'] = '304' if '304' in htxt.split('HOLD')[0] else '6061'
    st = dict(G_motion=0, feedmode=99, css=None, clamp=None, S=None, live=None, plane=18, X=None, Y=0.0, Z=None,
              C=None, F=None, T=None, cbrake=False, caxis=False, spin=False)
    blocks, cur, flags, cycles = [], None, [], []
    tooltxt = {}
    for l in head:
        m = re.match(r'\(T(\d\d) = (.*)', l)
        if m:
            tooltxt[int(m.group(1))] = m.group(2).rstrip(')')

    def flag(ln, code, msg):
        flags.append(dict(file=name, line=ln, tool=st['T'], code=code, msg=msg, raw=raw[ln - 1].strip()))

    def rpm_at(xd):
        if st['css'] is None:
            return st['S'] or 0.0
        if xd is None or abs(xd) < 1e-6:
            r = float('inf')
        else:
            r = 1000.0 * st['css'] / (math.pi * abs(xd))
        return min(r, st['clamp'] if st['clamp'] else SPINDLE_MAX)

    for i, l in enumerate(raw, 1):
        s = strip(l)
        if not s or s == '%' or s.startswith('O'):
            continue
        words = WORD.findall(s)
        gs = [float(v) for k, v in words if k == 'G']
        ms = [int(float(v)) for k, v in words if k == 'M']
        w = {k: float(v) for k, v in words if k not in 'GMN'}
        if 'T' in w and not gs:
            st['T'] = int(w['T']) // 100
            cur = dict(file=name, tool=st['T'], desc=tooltxt.get(st['T'], ''), line=i, clamp=None, css=None, rpm_g97=None,
                       live=None, xmin=1e9, xmax=-1e9, zmin=1e9, zmax=-1e9, ymin=0.0, ymax=0.0, fmin=1e9, fmax=0.0,
                       fmode=None, rpm_max_cut=0.0, rpm_min_cut=1e9, C=set(), cuts=0, rapids=0, vmax=0.0)
            blocks.append(cur)
            st['css'] = None; st['S'] = None  # a new tool must restate its speed
            continue
        if 50 in gs and 'S' in w:
            st['clamp'] = w['S']
            if cur: cur['clamp'] = w['S']
            continue
        for g in gs:
            if g in (0, 1, 2, 3): st['G_motion'] = int(g)
            elif g in (98, 99): st['feedmode'] = int(g)
            elif g in (17, 18, 19): st['plane'] = int(g)
            elif g == 96:
                st['css'] = w.get('S'); st['S'] = None
                if cur: cur['css'] = st['css']
                if st['clamp'] is None or (cur and cur['clamp'] is None):
                    flag(i, 'G96_NO_G50', 'G96 with no G50 clamp stated in this tool block')
            elif g == 97:
                st['css'] = None; st['S'] = w.get('S')
                if cur: cur['rpm_g97'] = st['S']
                if st['S'] and st['S'] > SPINDLE_MAX: flag(i, 'RPM', 'G97 S%.0f over %d' % (st['S'], SPINDLE_MAX))
        if 133 in ms or 134 in ms:
            st['live'] = w.get('P')
            if cur: cur['live'] = st['live']
            if st['live'] and st['live'] > LIVE_MAX: flag(i, 'LIVE_RPM', 'live tool P%.0f over %d' % (st['live'], LIVE_MAX))
            if st['spin']: flag(i, 'LIVE_WITH_SPINDLE', 'live tool started while the main spindle is still commanded on')
        if 135 in ms: st['live'] = None
        if 3 in ms or 4 in ms: st['spin'] = True
        if 5 in ms: st['spin'] = False
        if 154 in ms: st['caxis'] = True
        if 155 in ms: st['caxis'] = False
        if 14 in ms: st['cbrake'] = True
        if 15 in ms: st['cbrake'] = False
        cyc = [g for g in gs if g in (70, 71, 76, 81, 83, 95, 195, 241, 243, 92, 84, 184, 186, 196)]
        if cyc:
            cycles.append(dict(file=name, line=i, tool=st['T'], cycle='G%g' % cyc[0], feedmode='G%d' % st['feedmode'],
                               live_rpm=st['live'], main_css=st['css'], main_rpm=st['S'], F=w.get('F'), S=w.get('S'),
                               X=w.get('X'), Z=w.get('Z'), R=w.get('R'), Q=w.get('Q'), K=w.get('K'), D=w.get('D'),
                               cbrake=st['cbrake'], raw=s))
            if cyc[0] in (95, 195) and st['feedmode'] != 99:
                flag(i, 'TAP_FEEDMODE', 'live rigid tap G%g read in G98 (mm/min) with F%s; Haas lathe manual: G95/G195 need G99 '
                     'and F = pitch per rev' % (cyc[0], w.get('F')))
        if 53 in gs:
            if cur: cur['rapids'] += 1
            continue
        moved = any(k in w for k in 'XYZC')
        if 'F' in w: st['F'] = w['F']
        if not moved or cyc:
            if 'C' in w and cur: cur['C'].add(w['C'])
            continue
        nx, ny, nz = w.get('X', st['X']), w.get('Y', st['Y']), w.get('Z', st['Z'])
        if 'C' in w:
            st['C'] = w['C']
            if cur: cur['C'].add(w['C'])
            if st['cbrake']: flag(i, 'C_MOVE_BRAKED', 'C move with the spindle brake (M14) on')
        if cur:
            if abs(ny) > Y_MAX: flag(i, 'Y_TRAVEL', 'Y %.3f outside +-%g' % (ny, Y_MAX))
            cur['ymin'] = min(cur['ymin'], ny); cur['ymax'] = max(cur['ymax'], ny)
            if nx is not None: cur['xmin'] = min(cur['xmin'], nx); cur['xmax'] = max(cur['xmax'], nx)
            if nz is not None: cur['zmin'] = min(cur['zmin'], nz); cur['zmax'] = max(cur['zmax'], nz)
            if st['G_motion'] == 0:
                cur['rapids'] += 1
            else:
                cur['cuts'] += 1
                if st['F'] is None: flag(i, 'NO_FEED', 'cutting move before any F')
                else:
                    cur['fmin'] = min(cur['fmin'], st['F']); cur['fmax'] = max(cur['fmax'], st['F']); cur['fmode'] = st['feedmode']
                    if st['feedmode'] == 99 and st['F'] > 1.0: flag(i, 'FEED_UNITS', 'F%g read as mm/rev (G99)' % st['F'])
                    if st['feedmode'] == 98 and st['F'] < 5.0: flag(i, 'FEED_UNITS', 'F%g read as mm/min (G98)' % st['F'])
                if st['live'] is None and st['feedmode'] == 99:
                    if st['css'] is None and not st['S']:
                        flag(i, 'NO_SPEED', 'turning cut with no spindle speed stated in this tool block')
                    xs = [x for x in (st['X'], nx) if x is not None]
                    lo, hi = min(abs(x) for x in xs), max(abs(x) for x in xs)
                    r_hi = rpm_at(lo)
                    cur['rpm_max_cut'] = max(cur['rpm_max_cut'], r_hi)
                    cur['rpm_min_cut'] = min(cur['rpm_min_cut'], rpm_at(hi))
                    cur['vmax'] = max(cur['vmax'], math.pi * hi * rpm_at(hi) / 1000.0)
                    if r_hi > SPINDLE_MAX: flag(i, 'RPM', 'rpm %.0f over %d' % (r_hi, SPINDLE_MAX))
                if st['live'] is None and st['feedmode'] == 98 and not st['caxis']:
                    flag(i, 'G98_NO_LIVE', 'mm/min cut with no live tool running')
        st['X'], st['Y'], st['Z'] = nx, ny, nz
    return info, blocks, flags, cycles


def main():
    src, out = sys.argv[1], sys.argv[2]
    rows, allflags, allcyc, infos = [], [], [], []
    for p in sorted(glob.glob(os.path.join(src, '*.nc'))):
        info, blocks, flags, cycles = parse(p)
        infos.append(info)
        onum = re.search(r'^O(\d+)', open(p).read().splitlines()[1]).group(1)
        if not os.path.basename(p).startswith('O' + onum): flags.append(dict(file=info['file'], line=2, tool=None, code='O_NUMBER', msg='file name and O number differ', raw=''))
        if info['stock_d'] and info['stock_d'] > BAR_MAX:
            flags.append(dict(file=info['file'], line=6, tool=None, code='STOCK_OVER_BAR', msg='stock %.1f mm is over the %g mm bar capacity: a sawn slug in the chuck, not bar fed' % (info['stock_d'], BAR_MAX), raw=''))
        for b in blocks:
            b['C'] = ' '.join('%g' % c for c in sorted(b['C']))
            b['stock_d'] = info['stock_d']; b['mat'] = info['mat']
            for k in ('xmin', 'xmax', 'zmin', 'zmax', 'fmin', 'rpm_min_cut'):
                if abs(b[k]) > 1e8: b[k] = ''
            rows.append(b)
        allflags += flags; allcyc += cycles
    for fn, data in (('lathe-summary.csv', rows), ('lathe-flags.csv', allflags), ('lathe-cycles.csv', allcyc)):
        if not data: continue
        with open(os.path.join(out, fn), 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(data[0].keys())); wr.writeheader()
            for r in data:
                wr.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print(len(infos), 'programs', len(rows), 'tool blocks', len(allflags), 'flags', len(allcyc), 'cycle lines')
    from collections import Counter
    print(Counter(f['code'] for f in allflags))


if __name__ == '__main__':
    main()
