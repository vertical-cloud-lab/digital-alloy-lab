"""Summary figure: copper islands of each layer colored by isolation domain, with the barrier minima.

Usage: python -I plot.py <work_dir> <out_dir>
"""
import json
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch
from matplotlib.path import Path as MPath
import numpy as np

LAYERS = ['F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu']
TITLES = {'F_Cu': 'L1 F_Cu (top)', 'In1_Cu': 'L2 In1_Cu', 'In2_Cu': 'L3 In2_Cu', 'B_Cu': 'L4 B_Cu (bottom)'}
# categorical slots 1-4 of the reference palette (orange/yellow never touch on this board: HEAD and FIELD are
# 45 mm apart), CHASSIS as a neutral gray; every domain is also direct-labeled on the map
COLORS = {'LOGIC': '#257de0', 'HEAD': '#f47230', 'LASER': '#00b894', 'FIELD': '#f2a600', 'CHASSIS': '#6b6b6b'}
TEXT = '#191919'
TEXT2 = '#666666'


def poly_patch(poly, **kw):
    verts, codes = [], []
    for ring in [poly.exterior] + list(poly.interiors):
        xy = np.asarray(ring.coords)
        verts.extend(xy.tolist())
        codes.extend([MPath.MOVETO] + [MPath.LINETO] * (len(xy) - 2) + [MPath.CLOSEPOLY])
    return PathPatch(MPath(verts, codes), **kw)


def main():
    work = Path(sys.argv[1]); out = Path(sys.argv[2])
    C = pickle.load(open(work / 'conn.pkl', 'rb'))
    B = pickle.load(open(work / 'barrier.pkl', 'rb'))
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    conn = json.load(open(out / 'connectivity.json'))
    islands = C['islands']
    idom = B['island_dom']
    outline = L['outline']
    fig, axes = plt.subplots(2, 2, figsize=(16, 10.6), dpi=150)
    for ax, ln in zip(axes.ravel(), LAYERS):
        ax.set_facecolor('#ffffff')
        ox, oy = outline.exterior.xy
        ax.plot(ox, oy, color=TEXT2, lw=0.8)
        best = {}
        for i, p in enumerate(islands[ln]):
            d = idom[(ln, i)]
            ax.add_patch(poly_patch(p, facecolor=COLORS.get(d, '#cccccc'), edgecolor='none', alpha=0.85))
            if d not in best or p.area > best[d][0]:
                best[d] = (p.area, p)
        # holes
        hx = [h[0] for h in L['pth']]; hy = [h[1] for h in L['pth']]; hd = [h[2] for h in L['pth']]
        ax.scatter(hx, hy, s=[max(0.3, (d * 4) ** 2 / 4) for d in hd], c='#ffffff', linewidths=0, zorder=3)
        # direct labels for each domain (largest island of that domain on this layer)
        for d, (a, p) in best.items():
            if d == 'CHASSIS':
                continue
            rp = p.representative_point()
            ax.text(rp.x, rp.y, d, ha='center', va='center', fontsize=10, color=TEXT, weight='bold',
                    bbox=dict(boxstyle='round,pad=0.2', fc='#ffffff', ec='none', alpha=0.85), zorder=5)
        # barrier minima on this layer (outside the bridging parts' pin zones), and the PS1/PS2 pin gaps
        for (l2, da, db), v in B['res_same_out'].items():
            if l2 != ln or 'CHASSIS' in (da, db) or v['min_mm'] > 10:
                continue
            x1, y1, x2, y2 = v['at']
            ax.plot([x1, x2], [y1, y2], color=TEXT, lw=1.6, zorder=6)
            ax.plot([x1, x2], [y1, y2], 'o', ms=3, color=TEXT, zorder=6)
        for (l2, da, db), v in B['res_same'].items():
            if l2 == ln and v['min_mm'] < 1.0 and 'CHASSIS' not in (da, db):
                x1, y1, x2, y2 = v['at']
                ax.annotate(f"{v['min_mm']:.2f} mm\n{'/'.join(v['bridge_zone'])} pins 2-3",
                            xy=(x1, (y1 + y2) / 2), xytext=(x1 - 9, (y1 + y2) / 2 + 13), fontsize=7.5, color=TEXT,
                            arrowprops=dict(arrowstyle='-', color=TEXT, lw=0.8), zorder=7)
        ax.set_xlim(-2, 168); ax.set_ylim(-102, 2)
        ax.set_aspect('equal')
        ax.set_title(f"{TITLES[ln]}: {len(islands[ln])} islands", fontsize=11, color=TEXT, loc='left')
        ax.tick_params(colors=TEXT2, labelsize=8)
        for s in ax.spines.values():
            s.set_color('#d0d0d0')
        ax.set_xlabel('X (mm, Gerber frame)', fontsize=8, color=TEXT2)
        ax.set_ylabel('Y (mm)', fontsize=8, color=TEXT2)
    handles = [Patch(facecolor=c, label=d) for d, c in COLORS.items()]
    handles.append(plt.Line2D([], [], color=TEXT, lw=1.6, marker='o', ms=3,
                              label='closest pair outside bridging-part pins (3.5-3.7 mm)'))
    fig.legend(handles=handles, loc='lower center', ncol=6, frameon=False, fontsize=9)
    nets = conn['nets_checked']; comps = conn['copper_components']
    fig.suptitle(f"Released Gerbers (zip sha256 5414f062...8828) vs schematic: 0 opens, 0 shorts, 0 missing pins. "
                 f"{nets} nets on {nets} separate copper components (+13 unnetted A1 pads, each alone); "
                 f"{conn['board_copper_pads']} copper pads, {conn['holes']} plated holes, 0 NPTH",
                 fontsize=9.5, color=TEXT, x=0.01, ha='left')
    fig.text(0.01, 0.955, 'Copper islands colored by isolation domain (measured). Domain-to-domain copper is >= 3.5 mm on every layer '
             'and between layers, except at bridging parts\' own pins (0.94 mm PS1/PS2 pins 2-3; 3.0 mm U32 pad rows); CHASSIS is 0.30 mm from GND_H and GND.',
             fontsize=8.5, color=TEXT2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(out / 'netlist_summary.png', dpi=150)
    print('saved', out / 'netlist_summary.png')


if __name__ == '__main__':
    main()
