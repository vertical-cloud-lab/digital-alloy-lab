# Dump footprints (position, rotation, pads with numbers, positions (board coords), sizes, nets) from a kicad_pcb.
import sys, json, math, sexpdata
from sexpdata import Symbol
src = open(sys.argv[1]).read()
tree = sexpdata.loads(src)
refs = set(sys.argv[2].split(',')) if len(sys.argv) > 2 and sys.argv[2] != 'ALL' else None
def S(x): return x.value() if isinstance(x, Symbol) else x
def find(node, name):
    return [c for c in node if isinstance(c, list) and c and S(c[0]) == name]
def first(node, name):
    r = find(node, name); return r[0] if r else None
out = {}
for fp in find(tree, 'footprint'):
    lib = S(fp[1])
    at = first(fp, 'at'); x, y = float(at[1]), float(at[2]); rot = float(at[3]) if len(at) > 3 else 0.0
    layer = S(first(fp, 'layer')[1])
    ref = None
    for p in find(fp, 'property'):
        if S(p[1]) == 'Reference': ref = S(p[2])
    if ref is None:
        for t in find(fp, 'fp_text'):
            if S(t[1]) == 'reference': ref = S(t[2])
    if refs is not None and ref not in refs: continue
    pads = []
    for pd in find(fp, 'pad'):
        num = S(pd[1]); typ = S(pd[2]); shape = S(pd[3])
        pat = first(pd, 'at'); px, py = float(pat[1]), float(pat[2]); prot = float(pat[3]) if len(pat) > 3 else 0.0
        sz = first(pd, 'size'); w, h = float(sz[1]), float(sz[2])
        net = first(pd, 'net'); netname = S(net[2]) if net is not None and len(net) > 2 else (S(net[1]) if net is not None else '')
        pf = first(pd, 'pinfunction'); pfn = S(pf[1]) if pf is not None else ''
        drill = first(pd, 'drill'); dr = [S(v) for v in drill[1:]] if drill is not None else None
        # board coords: rotate local by fp rot (KiCad: positive rot is CCW on screen with y down -> use -rot math)
        a = math.radians(rot)
        bx = x + px * math.cos(a) + py * math.sin(a)
        by = y - px * math.sin(a) + py * math.cos(a)
        pads.append({'num': num, 'type': typ, 'shape': shape, 'local': [px, py], 'board': [round(bx, 4), round(by, 4)], 'size': [w, h], 'padrot': prot, 'net': netname, 'pinfunction': pfn, 'drill': dr})
    out[ref] = {'lib': lib, 'at': [x, y, rot], 'layer': layer, 'pads': pads}
json.dump(out, sys.stdout, indent=1)
