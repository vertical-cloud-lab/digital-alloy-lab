#!/usr/bin/env python3
"""Real body rectangles of helper A's parts (from the makers' drawings, worst case where a tolerance is
given) placed on the board, against every other footprint's courtyard box, other parts' pads, and the board edge.
Body rectangles are given in the footprint frame (KiCad: +y down) unless marked 'board'.
Reads /tmp/r5/board.json (made by the coordinator from round4/scan-controller.kicad_pcb). Read-only.
Usage: python3 -I neighbors.py [gap_mm]"""
import json, math, sys
GAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
b = json.load(open('/tmp/r5/board.json'))
P = b['parts']

def to_board(part, lx, ly):
    th = math.radians(part['rot']); c, s = math.cos(th), math.sin(th)
    return part['x'] + lx * c + ly * s, part['y'] - lx * s + ly * c

def rect_board(part, r):
    xs, ys = [], []
    for lx in (r[0], r[2]):
        for ly in (r[1], r[3]):
            x, y = to_board(part, lx, ly); xs.append(x); ys.append(y)
    return [min(xs), min(ys), max(xs), max(ys)]

def pad_box(p):
    """Axis-aligned box of a pad on the board; pad_rot is the pad's total rotation (only 0/90/180/270 occur here)."""
    sx, sy = (p['sy'], p['sx']) if round(p['pad_rot']) % 180 == 90 else (p['sx'], p['sy'])
    return [p['x'] - sx / 2, p['y'] - sy / 2, p['x'] + sx / 2, p['y'] + sy / 2]

def gap(a, c):
    dx = max(c[0] - a[2], a[0] - c[2], 0.0); dy = max(c[1] - a[3], a[1] - c[3], 0.0)
    if dx == 0 and dy == 0:
        # overlap depth (negative number)
        return -min(a[2] - c[0], c[2] - a[0], a[3] - c[1], c[3] - a[1])
    return math.hypot(dx, dy)

# real bodies, footprint frame: [x0, y0, x1, y1]
BODY = {
 'PS1': ('RLT B0505S-1WR3 body 11.6x6.0 (+/-0.25), pins 0.9 from the printed face; ends at EVISUN-style worst case', [-1.15, -6.34, 5.35, 6.59]),
 'PS2': ('EVISUN B0512S-1WR3 body 11.68x6.0 (+/-0.25), pin 1 at 2.03+/-0.50 from the end', [-1.15, -6.34, 5.35, 6.59]),
 'C1':  ('Honor RVT 10x10.2 base 10.3x10.3 (+0.2 allowance)', [-5.25, -5.25, 5.25, 5.25]),
 'L1':  ('Sunlord SWPA6045S 6.0+/-0.3 square', [-3.15, -3.15, 3.15, 3.15]),
 'U1':  ('TI DDA 5.0 max long, 6.2 max over leads', [-3.1, -2.5, 3.1, 2.5]),
 'U23': ('SOIC16-WB 10.4 max long, 10.5 max over leads', [-5.25, -5.2, 5.25, 5.2]),
 'U31': ('SOIC16-WB 10.4 max long, 10.5 max over leads', [-5.25, -5.2, 5.25, 5.2]),
 'U32': ('SOIC-8 5.0 max long, 6.2 max over leads', [-3.1, -2.5, 3.1, 2.5]),
 'U20': ('6N137S-L body 9.68+/-0.5 long, 10.16+/-0.3 over leads', [-5.23, -5.09, 5.23, 5.09]),
 'U21': ('6N137S-L body 9.68+/-0.5 long, 10.16+/-0.3 over leads', [-5.23, -5.09, 5.23, 5.09]),
 'U41': ('EL357N body 4.10+/-0.20 along the pitch, 7.00+/-0.30 over leads', [-3.65, -2.15, 3.65, 2.15]),
 'U42': ('EL357N', [-3.65, -2.15, 3.65, 2.15]),
 'U43': ('EL357N', [-3.65, -2.15, 3.65, 2.15]),
 'U44': ('EL357N', [-3.65, -2.15, 3.65, 2.15]),
 'SW2': ('XKB TS-1187A 5.1x5.1 body, 6.5+/-0.25 over terminals', [-3.375, -2.55, 3.375, 2.55]),
 'J9':  ('XFCN PZ254V 1x2: plastic 2.5 x 5.08', [-1.25, -1.27, 1.25, 3.81]),
 'JP1': ('XFCN PZ254V 1x2', [-1.25, -1.27, 1.25, 3.81]),
 'JP2': ('XFCN PZ254V 1x2', [-1.25, -1.27, 1.25, 3.81]),
 'F1':  ('Littelfuse 466: 3.175+/-0.127 x 1.524+/-0.127', [-1.65, -0.83, 1.65, 0.83]),
}
# bodies given directly in board coordinates (computed in the report from the makers' side views)
def pads_center(ref):
    xs = [p['x'] for p in P[ref]['pads'] if p['num'].isdigit()]; ys = [p['y'] for p in P[ref]['pads'] if p['num'].isdigit()]
    return (min(xs) + max(xs)) / 2, min(ys), max(ys)
BOARD_BODY = {}
cx, y0, y1 = pads_center('J1'); BOARD_BODY['J1'] = ('Kefa KF2EDGR-5.08-2P: 10.16 long, 12.20 deep, pin row 1.30 from the back', [cx - 5.08, y0 - 1.30, cx + 5.08, y0 - 1.30 + 12.20])
cx, y0, y1 = pads_center('J3'); BOARD_BODY['J3'] = ('Kefa KF2EDGR-3.81-4P: 16.04 long, 9.20 deep, pin row 1.30 from the back', [cx - 8.02, y0 - 1.30, cx + 8.02, y0 - 1.30 + 9.20])
cx, y0, y1 = pads_center('J4'); BOARD_BODY['J4'] = ('Kefa KF2EDGR-3.81-5P: 19.85 long, 9.20 deep', [cx - 9.925, y0 - 1.30, cx + 9.925, y0 - 1.30 + 9.20])
j2 = [p for p in P['J2']['pads'] if p['num'].isdigit()]
fx = max(p['y'] for p in j2); cx = (min(p['x'] for p in j2) + max(p['x'] for p in j2)) / 2
BOARD_BODY['J2'] = ('Connfly DS1037-25F: flange front 8.10 ahead of the front pin row, body 12.4 behind it, shell 5.9 ahead; 53.04 wide', [cx - 26.52, fx + 8.10 - 12.40, cx + 26.52, fx + 8.10 + 5.90])
BOARD_BODY['A1'] = ('Pico 2: 51x21 PCB plus micro-USB 1.3 typ past the end', [113.7, 5.0, 166.0, 26.0])

W, H = 166.0, 100.0
allr = {}
for ref, (txt, r) in BODY.items(): allr[ref] = (txt, rect_board(P[ref], r))
for ref, (txt, r) in BOARD_BODY.items(): allr[ref] = (txt, r)
for ref in sorted(allr):
    txt, r = allr[ref]
    cy = P[ref].get('courtyard')
    print(f"== {ref}: real body box x {r[0]:.2f}..{r[2]:.2f} y {r[1]:.2f}..{r[3]:.2f}  ({txt})")
    if cy:
        over = [cy[0] - r[0], cy[1] - r[1], r[2] - cy[2], r[3] - cy[3]]
        print(f"   own courtyard x {cy[0]:.2f}..{cy[2]:.2f} y {cy[1]:.2f}..{cy[3]:.2f}; body beyond courtyard (left, top, right, bottom): " + ", ".join(f"{max(o,0):.2f}" for o in over))
    print(f"   to board edges: left {r[0]:.2f}, top {r[1]:.2f}, right {W - r[2]:.2f}, bottom {H - r[3]:.2f}")
    for o, q in sorted(P.items()):
        if o == ref or q['layer'] != P[ref]['layer']: continue
        oc = allr[o][1] if o in allr else q.get('courtyard')
        if not oc: continue
        g = gap(r, oc)
        if g < GAP:
            kind = 'real body' if o in allr else 'courtyard'
            # nearest pad of the other part
            pg = min((gap(r, pad_box(p)) for p in q['pads'] if 'F.Cu' in p['layers'] or 'B.Cu' in p['layers']), default=None)
            print(f"   near {o} ({q['value']}, {q['fpid'].split(':')[-1]}; dnp={q['attrs']['dnp']}): gap to its {kind} {g:.2f}; to its nearest pad {pg if pg is None else round(pg,2)}")
