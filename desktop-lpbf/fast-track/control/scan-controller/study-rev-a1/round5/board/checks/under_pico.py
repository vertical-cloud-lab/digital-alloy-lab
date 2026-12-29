#!/usr/bin/env python3
"""Round 5 board review: what bare metal faces the underside of the Pico 2 module (A1)?

The module lies flat on the board, and its underside carries bare test points and the ends of its
castellated pads.  Anything bare on the board under the module's body that is not one of A1's own pads
could touch one of them.  This reads the top mask and top copper from the order Gerbers and the pads from
the extract of the board file (extract_board.py), and lists

  - every mask opening inside the module's body that is not over one of A1's own pads;
  - every pad of another part that lies inside the body;
  - A1's own pads beyond the 40 pins: which have copper, a mask opening and paste, and which have a net.

The module's body is 51 x 21 mm (Raspberry Pi's Pico 2 data sheet), centered on the footprint's origin.

usage: under_pico.py <unzipped order Gerbers> <board.json> [out.json]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerber
from shapely.geometry import box, Point
from shapely.ops import unary_union

zipdir, bj = sys.argv[1], sys.argv[2]
b = json.load(open(bj))
A1 = b['parts']['A1']

def pad_box(q, grow=0.1):
    """The pad's bounding box in the Gerber frame (y up, so y = -KiCad y)."""
    sx, sy = q['sx'], q['sy']
    if q['shape'] == 'CustomShape':
        sx, sy = 3.2, 1.6          # the square-ended pads (pin 1, the grounds, debug GND) report their anchor only
    if round(q['pad_rot']) % 180 == 90:
        sx, sy = sy, sx
    return box(q['x'] - sx / 2 - grow, -q['y'] - sy / 2 - grow, q['x'] + sx / 2 + grow, -q['y'] + sy / 2 + grow)

long_x = round(A1['rot']) % 180 == 90          # the module's long side lies along x on this board
hx, hy = (25.5, 10.5) if long_x else (10.5, 25.5)
body = box(A1['x'] - hx, -A1['y'] - hy, A1['x'] + hx, -A1['y'] + hy)

mask = gerber.Gerber(os.path.join(zipdir, 'scan-controller-F_Mask.gts')).copper()
cu = gerber.Gerber(os.path.join(zipdir, 'scan-controller-F_Cu.gtl')).copper()
own = unary_union([pad_box(q) for q in A1['pads'] if 'F.Mask' in q['layers']])
open_in = mask.intersection(body)
other = open_in.difference(own)

spots = []
for g in getattr(other, 'geoms', [other]):
    if g.area > 0.005:
        spots.append({'bounds': [round(v, 3) for v in g.bounds], 'area_mm2': round(g.area, 4),
                      'copper_mm2': round(g.intersection(cu).area, 4)})

inside = []
for r, p in b['parts'].items():
    if r == 'A1':
        continue
    for q in p['pads']:
        if any(l in q['layers'] for l in ('F.Cu', '*.Cu')) and body.contains(Point(q['x'], -q['y'])):
            inside.append({'part': r, 'pad': q['num'], 'net': q['net'], 'x': q['x'], 'y': q['y']})

extra = []
for q in A1['pads']:
    if q['num'].isdigit() and 1 <= int(q['num']) <= 40:
        continue
    if 'F.Cu' not in q['layers']:
        continue                    # paste-only openings belong to the pins' pads
    extra.append({'pad': q['num'] or '(no name)', 'x': q['x'], 'y': q['y'], 'size': [q['sx'], q['sy']],
                  'net': q['net'] or '(none)', 'paste': 'F.Paste' in q['layers']})

out = {'body_gerber_frame': [round(v, 2) for v in body.bounds],
       'mask_open_inside_body_mm2': round(open_in.area, 2),
       'open_not_over_own_pads': spots,
       'other_parts_pads_inside_body': inside,
       'own_pads_beyond_the_40_pins': extra}
print('body (Gerber frame):', out['body_gerber_frame'])
print('mask opening inside the body: %.1f mm2' % open_in.area)
print('openings not over one of A1\'s own pads:', len(spots))
for s in spots:
    print('  ', s)
print('pads of other parts inside the body:', len(inside))
for s in inside:
    print('  ', s)
print('A1 pads beyond the 40 pins that have copper:')
for e in extra:
    print('   %-9s at (%.2f, %.2f)  %s x %s mm  net %s  paste %s' % (e['pad'], e['x'], e['y'], e['size'][0], e['size'][1],
                                                               e['net'], 'yes' if e['paste'] else 'no'))
if len(sys.argv) > 3:
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
sys.exit(1 if spots or inside else 0)
