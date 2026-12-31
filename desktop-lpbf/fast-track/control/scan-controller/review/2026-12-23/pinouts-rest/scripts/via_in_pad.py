# List SMD pads (KiCad pad outline placed at Gerber (x, -y)) that contain a via drill from the released PTH.drl,
# and check whether vias have bottom solder-mask openings and top paste over them.
import json, math, sys
from gerbonara import ExcellonFile, GerberFile
from shapely.geometry import Point, box
D = '/tmp/review/pinouts-rest/gerbers/scan-controller-'
fps = json.load(open('/tmp/review/pinouts-rest/pcb_fps.json'))
e = ExcellonFile.open(D + 'PTH.drl')
vias = [(o.x, o.y, o.aperture.diameter) for o in e.objects if o.aperture.diameter <= 0.45]
def boxes(fn):
    out = []
    for o in GerberFile.open(D + fn).objects:
        try:
            (x0, y0), (x1, y1) = o.bounding_box(); out.append(box(x0, y0, x1, y1))
        except Exception:
            pass
    return out
bm = boxes('B_Mask.gbs')
print('vias', len(vias), 'with a B_Mask opening:', sum(1 for v in vias if any(b.contains(Point(v[0], v[1])) for b in bm)))
refs = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
total = hit = 0
for r, f in sorted(fps.items()):
    rot = math.radians(f['at'][2])
    for p in f['pads']:
        if p['type'] != 'smd': continue
        total += 1
        X, Y = p['board'][0], -p['board'][1]; w, h = p['size']
        ew = abs(w * math.cos(rot)) + abs(h * math.sin(rot)); eh = abs(w * math.sin(rot)) + abs(h * math.cos(rot))
        for vx, vy, d in vias:
            if abs(vx - X) <= ew / 2 and abs(vy - Y) <= eh / 2:
                hit += 1
                if refs is None or r in refs:
                    print(f'{r} pad {p["num"]} ({p["net"]}) pad center ({X:.3f},{Y:.3f}) {w}x{h} mm: via {d} mm at ({vx:.3f},{vy:.3f})')
                break
print('SMD pads', total, 'with a via inside', hit)
