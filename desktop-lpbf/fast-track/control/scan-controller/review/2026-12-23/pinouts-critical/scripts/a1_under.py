"""What does the released board have under the Pico 2 (A1)? Lists F.Mask openings, F.Paste apertures, drills and
F.Cu features inside the module outline, in module coordinates (Pico data sheet frame: origin at the module's
bottom-left corner seen from the top, x across 0..21, y along 0..51 with USB at y=51)."""
import sys, math
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import gerb
from shapely.geometry import box, Point
from shapely import affinity
# A1 placement from the CPL (released): read it
import csv
cpl = list(csv.DictReader(open('/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/kicad/out/jlc/scan-controller-cpl.csv', encoding='utf-8-sig')))
row = [r for r in cpl if r['Designator'] == 'A1'][0]
print('CPL A1 row:', row)
# KiCad placement (design source) for the module frame: center (139.2, 15.5) rot -90 => Gerber center (139.2,-15.5)
CX, CY = 139.2, -15.5
# module local (KiCad fp frame, y down, pin1 at (-9.69,-24.13)); rot -90 in KiCad => abs = (x0 - py, y0 + px) in KiCad coords
def ds_to_gerber(dx, dy):
    px, py = dx - 10.5, 25.5 - dy          # data sheet frame -> KiCad fp local
    kx, ky = 139.2 - py, 15.5 + px         # fp local -> KiCad board
    return kx, -ky                         # -> Gerber
def gerber_to_ds(gx, gy):
    kx, ky = gx, -gy
    py = 139.2 - kx; px = ky - 15.5
    return px + 10.5, 25.5 - py
outline = box(*[min(ds_to_gerber(0, 0)[0], ds_to_gerber(21, 51)[0]), min(ds_to_gerber(0, 0)[1], ds_to_gerber(21, 51)[1]),
                max(ds_to_gerber(0, 0)[0], ds_to_gerber(21, 51)[0]), max(ds_to_gerber(0, 0)[1], ds_to_gerber(21, 51)[1])])
print('module outline (Gerber):', outline.bounds)
inner = outline.buffer(-1.0)   # stay clear of the castellations' edge region for "under the module" listing
for lname in ['F_Mask', 'F_Paste', 'F_Cu']:
    g = gerb.load(lname)
    hits = g.intersection(outline)
    geoms = list(getattr(hits, 'geoms', [hits]))
    print('\n== %s: %d separate features intersect the module outline' % (lname, len(geoms)))
    if lname == 'F_Cu':
        # only list small features fully inside 'inner' (exposed-copper candidates are those also in F_Mask)
        continue
    for gg in sorted(geoms, key=lambda q: (round(-q.centroid.y, 1), q.centroid.x)):
        c = gg.centroid; dx, dy = gerber_to_ds(c.x, c.y)
        b = gg.bounds
        print('  ds=(%6.2f,%6.2f) size=%.2fx%.2f area=%.2f' % (dx, dy, b[2]-b[0], b[3]-b[1], gg.area))
# drills inside the outline
print('\n== drills inside the module outline')
for x, y, d, pl, kind in gerb.drills():
    if outline.contains(Point(x, y)):
        dx, dy = gerber_to_ds(x, y)
        print('  ds=(%6.2f,%6.2f) gerber=(%.3f,%.3f) dia=%.3f plated=%s %s' % (dx, dy, x, y, d, pl, kind))
# Test points of the Pico 2 (data sheet p.10 fig 5): what is on the board at each one?
TPS = {'TP2/3a (9.5,49.8)': (9.5, 49.8), 'TP2/3b (11.5,49.8)': (11.5, 49.8), 'TP1 GND (10.5,46.5)': (10.5, 46.5), 'TP4 (8,43)': (8, 43),
       'TP5 (8,40.5)': (8, 40.5), 'TP6 BOOTSEL (8,38)': (8, 38), 'TP7 1V1 (11.5,30.5)': (11.5, 30.5),
       'A shell (7.775,49.5)': (7.775, 49.5), 'B shell (13.225,49.5)': (13.225, 49.5), 'C shell (8.075,46.47)': (8.075, 46.47), 'D shell (12.925,46.47)': (12.925, 46.47)}
cu = {n: gerb.load(n) for n in ['F_Cu', 'F_Mask', 'F_Paste']}
print('\n== at each Pico 2 bottom test point (1.5x1.5 mm pad + 0.3 mm margin)')
for name, (dx, dy) in TPS.items():
    gx, gy = ds_to_gerber(dx, dy)
    sq = box(gx - 1.05, gy - 1.05, gx + 1.05, gy + 1.05)
    res = []
    for n, g in cu.items():
        a = g.intersection(sq).area
        res.append('%s %.2f mm2' % (n, a))
    vias = [(round(x, 2), round(y, 2), d) for x, y, d, pl, k in gerb.drills() if sq.buffer(0.3).contains(Point(x, y))]
    print('  %-24s gerber=(%.2f,%.2f): %s; drills=%s' % (name, gx, gy, ', '.join(res), vias))
