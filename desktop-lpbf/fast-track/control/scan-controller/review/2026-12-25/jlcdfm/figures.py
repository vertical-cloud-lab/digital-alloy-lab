"""Zoomed views of the released Gerbers at each JLCDFM result, flagged feature circled (issue 551, 2026-12-25).

Usage: python -I figures.py <work_dir> <out_dir>   (needs layers.pkl, model.pkl, <out_dir>/checks.json, wicking.json)
Gerber frame, mm. Layers: F_Cu fill, F_Mask openings (outline), F_Paste (hatched), printed F_Silkscreen,
silk that KiCad clipped at mask openings (gray), drill holes (black).
"""
import json
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, PathPatch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402

C_CU, C_MASK, C_PASTE, C_SILK = '#257de0', '#f47230', '#00b894', '#f2a600'  # categorical slots 1-4, fixed order
INK, INK2 = '#191919', '#666666'


def patch(geom, **kw):
    if geom.is_empty:
        return []
    polys = getattr(geom, 'geoms', [geom])
    out = []
    for p in polys:
        if p.geom_type != 'Polygon':
            continue
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            xy = list(ring.coords)
            verts += xy
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(xy) - 2) + [MPath.CLOSEPOLY]
        out.append(PathPatch(MPath(verts, codes), **kw))
    return out


def draw(ax, L, cx, cy, half, flags, title):
    w = box(cx - half, cy - half, cx + half, cy + half)
    lay = L['layers']
    for p in patch(lay['F_Cu']['union'].intersection(w), facecolor=C_CU, alpha=0.35, edgecolor=C_CU, lw=0.5):
        ax.add_patch(p)
    for p in patch(lay['F_Paste']['union'].intersection(w), facecolor='none', edgecolor=C_PASTE, hatch='////', lw=0.6):
        ax.add_patch(p)
    for p in patch(lay['F_Mask']['union'].intersection(w), facecolor='none', edgecolor=C_MASK, lw=1.2):
        ax.add_patch(p)
    S = lay['F_Silkscreen']
    for p in patch(S['raw'].intersection(S['clip']).intersection(w), facecolor='#bbbbbb', edgecolor='none'):
        ax.add_patch(p)
    for p in patch(S['union'].intersection(w), facecolor=C_SILK, edgecolor='none', alpha=0.9):
        ax.add_patch(p)
    for x, y, d, fn in L['pth']:
        if abs(x - cx) < half + d and abs(y - cy) < half + d:
            ax.add_patch(Circle((x, y), d / 2, facecolor=INK, edgecolor='none'))
    for (fx, fy, r, txt) in flags:
        ax.add_patch(Circle((fx, fy), r, facecolor='none', edgecolor=INK, lw=2.0))
        up = fy + r + half * 0.45 < cy + half  # room above the ring for the label, else put it below
        ax.annotate(txt, (fx, fy + r if up else fy - r), xytext=(fx, fy + r + half * 0.18 if up else fy - r - half * 0.18),
                    ha='center', va='bottom' if up else 'top', fontsize=7, color=INK,
                    arrowprops=dict(arrowstyle='-', color=INK, lw=0.8),
                    bbox=dict(boxstyle='round,pad=0.2', fc='white', ec=INK2, lw=0.5))
    ax.set_xlim(cx - half, cx + half)
    ax.set_ylim(cy - half, cy + half)
    ax.set_aspect('equal')
    ax.set_title(title, fontsize=8, color=INK)
    ax.tick_params(labelsize=6, colors=INK2)
    for s in ax.spines.values():
        s.set_color('#cccccc')


def legend(fig, ncol=6):
    from matplotlib.patches import Patch
    h = [Patch(facecolor=C_CU, alpha=0.35, edgecolor=C_CU, label='F_Cu copper'),
         Patch(facecolor='none', edgecolor=C_MASK, lw=1.2, label='F_Mask opening'),
         Patch(facecolor='none', edgecolor=C_PASTE, hatch='////', label='F_Paste aperture'),
         Patch(facecolor=C_SILK, label='silkscreen (printed)'),
         Patch(facecolor='#bbbbbb', label='silk clipped at pads (KiCad)'),
         Patch(facecolor=INK, label='drill hole')]
    fig.legend(handles=h, loc='lower center', ncol=ncol, fontsize=6.5, frameon=False)


def fig(L, panels, path, suptitle):
    f, axs = plt.subplots(1, len(panels), figsize=(3.3 * len(panels), 3.75))
    axs = [axs] if len(panels) == 1 else axs
    for ax, pnl in zip(axs, panels):
        draw(ax, L, *pnl)
    f.suptitle(suptitle, fontsize=9, color=INK)
    two_rows = len(panels) < 3
    legend(f, 3 if two_rows else 6)
    f.tight_layout(rect=(0, 0.10 if two_rows else 0.06, 1, 0.95))
    f.savefig(path, dpi=160)
    plt.close(f)


def main():
    work, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = pickle.load(open(work / 'layers.pkl', 'rb'))
    M = pickle.load(open(work / 'model.pkl', 'rb'))
    chk = json.load(open(out / 'checks.json'))
    fps = M['fps']
    pos = lambda r: fps[r]['pos']  # noqa: E731
    vip = {(r['ref'], r['pad']): r for r in chk['via_in_pad']['rows'] if r['hole_frac_in_pad'] > 0}
    vflag = lambda ref, pad, txt: (vip[(ref, pad)]['x'], vip[(ref, pad)]['y'], 0.42, txt)  # noqa: E731

    # 1. vias in pads
    fig(L, [
        (*pos('U53'), 1.9, [vflag('U53', '1', 'pin 1 DWELL_WIN\n66 % of hole in pad'),
                            vflag('U53', '8', 'pin 8 +3V3')], 'U53 (VSSOP-8, 0.5 mm pitch)'),
        (*pos('U57'), 2.0, [vflag('U57', '4', 'pin 4 GATE_FINAL'), vflag('U57', '5', 'pin 5 +3V3')],
         'U57 (SOT-23-6): pins 4 and 5'),
        (*pos('R34'), 1.4, [vflag('R34', '2', 'pad 2 GATE_OUT')], 'R34 (0603), typical chip pad'),
    ], out / 'fig1_via_in_pad.png', 'Via placed within a pad: open 0.3 mm holes in SMD pads, under paste')

    # 2. via to pad
    d5 = [r for r in chk['via_to_pad']['ring_touching_pad'] if r['ref'] == 'D5'][0]
    u10 = [r for r in chk['via_to_pad']['ring_touching_pad'] if r['ref'] == 'U10'][0]
    fig(L, [
        (d5['x'], d5['y'], 1.3, [(d5['x'], d5['y'], 0.40, f"GND via: hole edge {d5['hole_edge_to_pad']:.3f} mm\nfrom D5 pad 1 (GND)")],
         'D5 pad 1: the 0.03 mm result (same net)'),
        (u10['x'], u10['y'], 1.3, [(u10['x'], u10['y'], 0.40, 'via ring touches U10 pad 8\n(+3V3, same net)')],
         'U10 pad 8: a 0 mm via-to-pad (same net)'),
    ], out / 'fig2_via_to_pad.png', 'Via to pad: rings touching their own pad; no different-net via within 0.15 mm')

    # 3. mask opening to trace
    m = chk['mask_to_trace']['within_0p05']
    pick = [r for r in m if r['pad'][0][0] in ('U12', 'D5', 'U34')]
    panels = []
    for r in pick[:3]:
        (x1, y1), (x2, y2) = r['track'][0], r['track'][-1]
        px = [p for p in M['pads'] if p['ref'] == r['pad'][0][0] and p['num'] == r['pad'][0][1]][0]
        tx, ty = (x1 + x2) / 2, (y1 + y2) / 2
        g = Point(px['x'], px['y'])
        # flag the point of the track nearest the opening
        from shapely.geometry import LineString
        ls = LineString(r['track']) if len(r['track']) > 1 and r['track'][0] != r['track'][-1] else Point(r['track'][0])
        npt = ls.interpolate(ls.project(px['geo'].centroid)) if ls.geom_type == 'LineString' else ls
        panels.append((px['x'], px['y'], 1.3, [(npt.x, npt.y, 0.30, f"{r['track_net']} track {r['dist']:.3f} mm\nfrom its own pad's opening")],
                       f"{r['pad'][0][0]} pad {r['pad'][0][1]} ({r['pad'][0][2]})"))
    fig(L, panels, out / 'fig3_mask_to_trace.png', 'Mask opening to trace: same-net tracks passing their own pad (mask expansion 0)')

    # 4. through-hole to SMD
    th = chk['th_to_smd']['component_pairs_below_2mm']
    j4 = [r for r in th if r['th'] == 'J4' and r['th_pad'] == '1'][0]
    j3 = [r for r in th if r['th'] == 'J3' and r['th_pad'] == '1'][0]
    jp1 = [r for r in th if r['th'] == 'JP1'][0]
    mk = lambda r: ((r['th_xy'][0] + r['smd_xy'][0]) / 2, (r['th_xy'][1] + r['smd_xy'][1]) / 2)  # noqa: E731
    fig(L, [
        (*mk(j4), 3.2, [(*mk(j4), 0.9, f"J4:1 to R41:1 {j4['pad_to_pad']:.3f} mm (FIN1)")], 'J4 and R41-R44 (the 1.43 mm results)'),
        (*mk(j3), 3.2, [(*mk(j3), 0.9, f"J3:1 to D11:1 {j3['pad_to_pad']:.2f} mm (GATE_OUT)")], 'J3 and D10/D11'),
        (*mk(jp1), 3.2, [(*mk(jp1), 0.9, f"JP1:1 to A1:39 {jp1['pad_to_pad']:.2f} mm")], 'JP1 and the Pico 2 (A1)'),
    ], out / 'fig4_th_to_smd.png', 'Through-hole to SMD < 2.0 mm (pad edge to pad edge): 19 pairs')

    # 5. silkscreen
    j9 = [p for p in M['pads'] if p['ref'] == 'J9' and p['num'] == '1'][0]
    q2 = [i for i in chk['silk']['over_via_holes'] if i['ref'] == 'Q2' and i['kind'] == 'text'][0]
    j4t = [i for i in chk['silk']['clipped_items'] if i['ref'] == 'J4' and i['kind'] == 'text'][0]
    bc = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)  # noqa: E731
    fig(L, [
        (j9['x'], j9['y'] - 1.2, 2.6, [(j9['x'], j9['y'], 0.75, 'board-level box line\ncrosses J9 pins 1-2')], 'J9: the "GATE PERMIT" box'),
        (*bc(q2['bounds']), 1.6, [(*bc(q2['bounds']), 0.6, 'Q2 label over a\ntented via')], 'Q2: silk over a via hole'),
        (*bc(j4t['bounds']), 2.0, [(*bc(j4t['bounds']), 0.8, f"J4 label, {j4t['clipped_frac'] * 100:.0f} % clipped")], 'J4 reference: clipped at the pads'),
    ], out / 'fig5_silkscreen.png', 'Silkscreen to pads and holes: labels and a box line, no polarity or pin-1 mark clipped')


if __name__ == '__main__':
    main()
