"""THT connector fit from the RELEASED drill file + maker drawings (numbers typed from the drawings, cited in REPORT.md).
J2: where does the CONNFLY DS1037 flange land relative to the board edge? J1/J3/J4: drilled hole vs KEFA's recommended hole."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import gerb
d = gerb.drills()
EDGE_Y = -100.0                      # Gerber frame, bottom edge (Edge_Cuts)
rows = sorted({round(y, 3) for x, y, dia, pl, k in d if 10 < x < 62 and -92 < y < -86 and abs(dia - 1.0) < 1e-6})
near = min(rows)                     # row closest to the edge (pins 14-25), more negative Y
far = max(rows)
print('J2 pin rows (Gerber Y):', rows, ' row pitch %.2f' % (far - near))
holes = sorted((round(x, 3), round(y, 3)) for x, y, dia, pl, k in d if 10 < x < 62 and -92 < y < -86 and abs(dia - 3.2) < 1e-6)
print('J2 board-lock holes (3.2 mm):', holes, ' spacing %.2f (CONNFLY B=47.04 +-0.2)' % (holes[1][0] - holes[0][0]))
print('near row to board edge: %.2f mm (measured)' % (near - EDGE_Y))
CONNFLY_NEAR_TO_FRONT = 8.10         # CONNFLY drawing, side view: flange front face -> near pin row
KICAD_NEAR_TO_FRONT = 9.90 + 0.40    # KiCad EdgePinOffset9.90 footprint: rear face 9.90, 0.4 mm flange
for name, v in [('CONNFLY (data sheet)', CONNFLY_NEAR_TO_FRONT), ('KiCad footprint model', KICAD_NEAR_TO_FRONT)]:
    face = near - v
    print('  %-22s flange front face at Gerber Y %.2f -> %+.2f mm relative to the edge (+ = beyond the edge)' % (name, face, EDGE_Y - face))
print('  D-shell tip (CONNFLY, +5.9 mm): %.2f mm beyond the edge' % (EDGE_Y - (near - CONNFLY_NEAR_TO_FRONT - 5.9)))
KEFA = {'J1': (146, 155, -92, -88, 1.6, 1.0), 'J3': (92, 106, -93, -91, 1.4, 0.8), 'J4': (119, 137, -93, -91, 1.4, 0.8)}
for ref, (x0, x1, y0, y1, rec, pin) in KEFA.items():
    hs = sorted({dia for x, y, dia, pl, k in d if x0 < x < x1 and y0 < y < y1})
    print('%s drilled %s mm; KEFA recommends %.1f (+0.1/-0) mm for a %.2f mm pin (square: diagonal %.2f mm)' % (ref, hs, rec, pin, pin * 2 ** 0.5))
