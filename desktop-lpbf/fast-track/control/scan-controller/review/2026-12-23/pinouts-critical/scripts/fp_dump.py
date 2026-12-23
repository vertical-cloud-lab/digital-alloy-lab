"""Dump a footprint's placement and pads from the KiCad board (design source, used only for pad names/positions).
usage: fp_dump.py REF [REF...]"""
import sys, math, re
import sexpdata
from sexpdata import Symbol
PCB = '/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/kicad/scan-controller.kicad_pcb'
S = lambda x: x.value() if isinstance(x, Symbol) else x
def find(node, name):
    return [c for c in node if isinstance(c, list) and c and S(c[0]) == name]
def first(node, name):
    r = find(node, name); return r[0] if r else None
board = sexpdata.loads(open(PCB).read())
want = set(sys.argv[1:])
for fp in find(board, 'footprint'):
    ref = None
    for pr in find(fp, 'property'):
        if S(pr[1]) == 'Reference': ref = S(pr[2])
    if ref not in want: continue
    at = first(fp, 'at'); x0, y0 = float(at[1]), float(at[2]); rot = float(at[3]) if len(at) > 3 else 0.0
    layer = S(first(fp, 'layer')[1])
    print('=== %s fp=%s at=(%.3f,%.3f) rot=%g layer=%s' % (ref, S(fp[1]), x0, y0, rot, layer))
    for pad in find(fp, 'pad'):
        num, typ, shape = S(pad[1]), S(pad[2]), S(pad[3])
        pat = first(pad, 'at'); px, py = float(pat[1]), float(pat[2]); prot = float(pat[3]) if len(pat) > 3 else 0
        sz = first(pad, 'size'); sx, sy = float(sz[1]), float(sz[2])
        dr = first(pad, 'drill'); drs = ' '.join(str(S(v)) for v in dr[1:]) if dr else ''
        lay = ' '.join(str(S(v)) for v in first(pad, 'layers')[1:])
        net = first(pad, 'net'); netn = S(net[2]) if net and len(net) > 2 else (S(net[1]) if net else '')
        # absolute (KiCad rotates CCW for positive angle with y down => use standard formula)
        a = math.radians(rot)
        ax = x0 + px*math.cos(a) + py*math.sin(a)
        ay = y0 - px*math.sin(a) + py*math.cos(a)
        extra = []
        for k in ['solder_mask_margin', 'solder_paste_margin', 'solder_paste_margin_ratio', 'roundrect_rratio']:
            e = first(pad, k)
            if e: extra.append('%s=%s' % (k, S(e[1])))
        print('  pad %-5s %-9s %-9s local=(%7.3f,%7.3f) r=%-4g size=%.3fx%.3f drill=%-12s abs=(%.3f,%.3f) layers=[%s] net=%s %s' % (num, typ, shape, px, py, prot, sx, sy, drs, ax, ay, lay, netn, ' '.join(extra)))
    for g in find(fp, 'fp_text') + find(fp, 'property'):
        pass
