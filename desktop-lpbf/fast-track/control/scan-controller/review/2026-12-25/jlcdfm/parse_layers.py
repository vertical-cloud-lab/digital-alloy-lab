"""Parse the released top-side Gerbers and the drill files into shapely geometry (issue 551, 2026-12-25).

Reuses the Dec 23 netlist review's converter (gerbonara -> shapely, dark polarity only):
../../2026-12-23/netlist/parse_gerbers.py.

Usage: python -I parse_layers.py <unzipped_gerber_dir> <work_dir>
Writes <work_dir>/layers.pkl: per layer {union, flashes, draws} and the PTH/NPTH hole lists.
The legend (F_Silkscreen) has a clear block (KiCad's "subtract mask from silk"), handled by parse_silk().
"""
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # don't leave a __pycache__ in the Dec 23 folder
sys.path.insert(0, str(HERE.parent.parent / '2026-12-23' / 'netlist'))
from parse_gerbers import parse_copper, parse_excellon, prim_to_shapely  # noqa: E402
from gerbonara import GerberFile  # noqa: E402
from gerbonara import graphic_objects as go  # noqa: E402
from gerbonara.utils import MM  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

FILES = {'F_Cu': 'scan-controller-F_Cu.gtl', 'F_Mask': 'scan-controller-F_Mask.gts',
         'F_Paste': 'scan-controller-F_Paste.gtp', 'F_Silkscreen': 'scan-controller-F_Silkscreen.gto',
         'B_Mask': 'scan-controller-B_Mask.gbs', 'B_Cu': 'scan-controller-B_Cu.gbl'}


def parse_silk(path):
    """KiCad writes the legend as one dark block, then the mask openings as one clear block (silk clipped at pads).

    Returns the dark silk before clipping (raw), the clear shapes (clip), and raw - clip (what JLC prints),
    plus each dark stroke/flash/region as its own geometry (for per-feature distances).
    """
    g = GerberFile.open(path)
    dark, clear, seen_clear, late_dark = [], [], False, 0
    for obj in g.objects:
        shp = [prim_to_shapely(p) for p in obj.to_primitives(MM)]
        shp = [s for s in shp if s is not None and not s.is_empty]
        if not shp:
            continue
        geo = unary_union(shp) if len(shp) > 1 else shp[0]
        if obj.polarity_dark:
            if seen_clear:
                late_dark += 1
            dark.append((type(obj).__name__, geo))
        else:
            seen_clear = True
            clear.append(geo)
    if late_dark:
        raise SystemExit(f'{path}: {late_dark} dark objects after the clear block; ordered evaluation needed')
    raw = unary_union([d[1] for d in dark])
    clip = unary_union(clear)
    return dict(raw=raw, clip=clip, union=raw.difference(clip), features=dark, nclear=len(clear),
                nobjects=len(g.objects))


def main():
    g = Path(sys.argv[1]); work = Path(sys.argv[2])
    out = {}
    for name, fn in FILES.items():
        t = time.time()
        if name == 'F_Silkscreen':
            d = parse_silk(g / fn)
            out[name] = d
            print(f'{name}: objects={d["nobjects"]} dark={len(d["features"])} clear={d["nclear"]} '
                  f'raw={d["raw"].area:.2f} mm2 printed={d["union"].area:.2f} mm2 ({time.time() - t:.1f} s)', flush=True)
            continue
        d = parse_copper(g / fn)
        out[name] = d
        print(f'{name}: objects={d["nobjects"]} flashes={len(d["flashes"])} draws={len(d["draws"])} '
              f'regions={d["regions"]} area={d["union"].area:.2f} mm2 ({time.time() - t:.1f} s)', flush=True)
    pth, ptools, _ = parse_excellon(g / 'scan-controller-PTH.drl')
    npth, ntools, _ = parse_excellon(g / 'scan-controller-NPTH.drl')
    print('PTH tools', ptools, 'holes', len(pth), '| NPTH holes', len(npth))
    pickle.dump(dict(layers=out, pth=pth, npth=npth), open(work / 'layers.pkl', 'wb'))


if __name__ == '__main__':
    main()
