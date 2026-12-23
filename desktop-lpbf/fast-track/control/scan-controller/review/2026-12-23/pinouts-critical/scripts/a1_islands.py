"""For each exposed pad our board has under the Pico 2 (TPs, USB-shell pads, SWD pads): is the F.Cu copper an
isolated island (as the footprint intends, no net) or connected to something? Uses the released F_Cu Gerber and drills."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import gerb
from shapely.geometry import Point
def ds_to_gerber(dx, dy):
    px, py = dx - 10.5, 25.5 - dy
    kx, ky = 139.2 - py, 15.5 + px
    return kx, -ky
fcu = gerb.load('F_Cu')
polys = list(fcu.geoms)
drl = gerb.drills()
PTS = {'TP2/3 (9.5,49.8)': (9.5, 49.8), 'TP2/3 (11.5,49.8)': (11.5, 49.8), 'TP1 GND (10.5,46.5)': (10.5, 46.5),
       'TP4 GPIO23/PS (8,43)': (8, 43), 'TP5 LED (8,40.5)': (8, 40.5), 'TP6 BOOTSEL (8,38)': (8, 38),
       'A shell': (7.775, 49.5), 'B shell': (13.225, 49.5), 'C shell': (8.075, 46.47), 'D shell': (12.925, 46.47),
       'SWD left (7.96,1.1)': (7.96, 1.12), 'SWD mid (10.5,1.2)': (10.5, 1.19), 'SWD right (13.04,1.1)': (13.04, 1.12),
       'TP7 1V1 (11.5,30.5)': (11.5, 30.5)}
for name, (dx, dy) in PTS.items():
    gx, gy = ds_to_gerber(dx, dy)
    p = Point(gx, gy)
    owners = [q for q in polys if q.contains(p) or q.distance(p) < 0.05]
    if not owners:
        print('%-24s no F.Cu at the point' % name); continue
    q = owners[0]
    holes = [(round(x, 2), round(y, 2), d) for x, y, d, pl, k in drl if q.contains(Point(x, y))]
    gap = min((q.distance(o) for o in polys if o is not q and o.distance(q) < 2.0), default=None)
    b = q.bounds
    print('%-24s island area=%.2f mm2 bbox=%.2fx%.2f drills_in_island=%s nearest_other_copper=%.3f mm' % (name, q.area, b[2]-b[0], b[3]-b[1], holes, gap if gap is not None else -1))
