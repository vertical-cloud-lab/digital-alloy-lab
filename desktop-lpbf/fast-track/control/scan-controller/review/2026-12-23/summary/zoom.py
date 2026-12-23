import sys, importlib.util
spec = importlib.util.spec_from_file_location('pg', sys.argv[1]); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import box, Point
Z = sys.argv[2]
cu = pg.parse_copper(Z + '/scan-controller-F_Cu.gtl')['union']
paste = pg.parse_copper(Z + '/scan-controller-F_Paste.gtp')['union']
mask = pg.parse_copper(Z + '/scan-controller-F_Mask.gts')['union']
holes, tools, slots = pg.parse_excellon(Z + '/scan-controller-PTH.drl')
def draw(ax, geom, **kw):
    gs = getattr(geom, 'geoms', [geom])
    for g in gs:
        if g.is_empty: continue
        x, y = g.exterior.xy; ax.fill(x, y, **kw)
        for i in g.interiors:
            xi, yi = i.xy; ax.fill(xi, yi, color='white')
parts = [a.split(':') for a in sys.argv[4:]]
fig, axs = plt.subplots(1, len(parts), figsize=(6 * len(parts), 6))
for ax, (name, cx, cy, half) in zip(axs, parts):
    cx, cy, half = float(cx), float(cy), float(half)
    win = box(cx - half, cy - half, cx + half, cy + half)
    draw(ax, cu.intersection(win), color='#c8a040', alpha=0.9, lw=0)
    draw(ax, mask.intersection(win), facecolor='none', edgecolor='green', lw=1.2) if False else None
    for g in getattr(mask.intersection(win), 'geoms', [mask.intersection(win)]):
        if not g.is_empty: ax.plot(*g.exterior.xy, color='green', lw=1.0)
    draw(ax, paste.intersection(win), color='#e05050', alpha=0.45, lw=0)
    for h in holes:
        x, y, d = h[0], h[1], h[2]
        if abs(x - cx) < half and abs(y - cy) < half:
            ax.add_patch(plt.Circle((x, y), d / 2, color='black'))
    ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect('equal')
    ax.set_title(f'{name}: F_Cu (gold), F_Paste (red), F_Mask openings (green), PTH drills (black)', fontsize=8)
plt.tight_layout(); plt.savefig(sys.argv[3], dpi=130)
print('saved')
