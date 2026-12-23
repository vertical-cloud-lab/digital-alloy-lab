"""Read footprint pad geometry (ref, pad number, position, size, layers, drill) from the .kicad_pcb.

Net names in the board file are deliberately NOT read.
Usage: python -I parse_pcb.py <board.kicad_pcb> <work_dir>
Writes <work_dir>/pads.json: list of pads with KiCad-frame (y down) absolute centers.
"""
import json
import math
import sys
from pathlib import Path

import sexpdata
from sexpdata import Symbol


def sym(x):
    return x.value() if isinstance(x, Symbol) else x


def find(node, name):
    for c in node[1:]:
        if isinstance(c, list) and c and sym(c[0]) == name:
            return c
    return None


def findall(node, name):
    return [c for c in node[1:] if isinstance(c, list) and c and sym(c[0]) == name]


def kicad_rot(px, py, deg):
    """Rotate a local footprint offset by the footprint angle (KiCad: y down, angle CCW on screen)."""
    t = math.radians(deg)
    return px * math.cos(t) + py * math.sin(t), -px * math.sin(t) + py * math.cos(t)


def main():
    pcb = Path(sys.argv[1])
    out = Path(sys.argv[2])
    tree = sexpdata.loads(pcb.read_text())
    pads = []
    fps = []
    for fp in findall(tree, 'footprint'):
        lib = fp[1]
        layer = find(fp, 'layer')[1]
        at = find(fp, 'at')
        fx, fy = float(at[1]), float(at[2])
        frot = float(at[3]) if len(at) > 3 else 0.0
        ref = None
        for prop in findall(fp, 'property'):
            if prop[1] == 'Reference':
                ref = prop[2]
        attr = find(fp, 'attr')
        attrs = [sym(a) for a in attr[1:]] if attr else []
        fps.append(dict(ref=ref, lib=lib, layer=layer, x=fx, y=fy, rot=frot, attrs=attrs))
        for pad in findall(fp, 'pad'):
            num = pad[1]
            ptype = sym(pad[2])
            shape = sym(pad[3])
            pat = find(pad, 'at')
            px, py = float(pat[1]), float(pat[2])
            prot = float(pat[3]) if len(pat) > 3 else 0.0  # absolute pad orientation (includes footprint rot)
            size = find(pad, 'size')
            w, h = float(size[1]), float(size[2])
            drill = find(pad, 'drill')
            dr = None
            if drill is not None:
                vals = [d for d in drill[1:] if not isinstance(d, list)]
                vals = [sym(v) for v in vals]
                if vals and vals[0] == 'oval':
                    dr = ('oval', float(vals[1]), float(vals[2]) if len(vals) > 2 else float(vals[1]))
                elif vals:
                    dr = float(vals[0])
                off = find(drill, 'offset')
                if off is not None and (float(off[1]) or float(off[2])):
                    dr = ('offset', dr, float(off[1]), float(off[2]))
            layers = [sym(l) for l in find(pad, 'layers')[1:]]
            dx, dy = kicad_rot(px, py, frot)
            rr = find(pad, 'roundrect_rratio')
            pads.append(dict(ref=ref, pad=str(num), type=ptype, shape=shape, fp_layer=layer,
                             x=fx + dx, y=fy + dy, rot=prot, w=w, h=h, drill=dr, layers=layers,
                             rratio=float(rr[1]) if rr else None, fp_rot=frot, lib=lib))
    vias = []
    for v in findall(tree, 'via'):
        at = find(v, 'at')
        size = find(v, 'size')
        drill = find(v, 'drill')
        vias.append(dict(x=float(at[1]), y=float(at[2]), size=float(size[1]), drill=float(drill[1])))
    print(f'footprints={len(fps)} pads={len(pads)} vias={len(vias)}')
    from collections import Counter
    print('pad types', Counter(p['type'] for p in pads))
    print('fp layers', Counter(f['layer'] for f in fps))
    print('fp attrs', Counter(tuple(f['attrs']) for f in fps))
    json.dump(dict(footprints=fps, pads=pads, vias=vias), open(out / 'pads.json', 'w'), indent=0)


if __name__ == '__main__':
    main()
