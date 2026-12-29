#!/usr/bin/env python3
"""Print one board part's pads (footprint frame and board frame), courtyard and
the JLCPCB library footprint pads for its LCSC number, side by side.
Usage: python3 -I part_summary.py REF [REF...]
Reads /tmp/r5/board.json and /tmp/r5/jlc_fp.json (both made by the coordinator)."""
import json, sys
b = json.load(open('/tmp/r5/board.json'))
j = json.load(open('/tmp/r5/jlc_fp.json'))
for ref in sys.argv[1:]:
    p = b['parts'][ref]
    c = p['fields'].get('LCSC')
    print(f"== {ref} {p['value']} {p['fpid']} at ({p['x']},{p['y']}) rot {p['rot']} LCSC {c} courtyard {p.get('courtyard')}")
    for pad in p['pads']:
        print(f"   pad {pad['num'] or '-':>3} l=({pad['lx']:8.3f},{pad['ly']:8.3f}) size {pad['sx']}x{pad['sy']} {pad['shape']} drill {pad['drill']} "
              f"board=({pad['x']:.3f},{pad['y']:.3f}) rot {pad['pad_rot']} {'/'.join(pad['layers'])} net={pad['net']}")
    e = j.get(c)
    if e:
        print(f"   JLC lib: mfr={e.get('mfr')} mpn={e.get('mpn')} package={e.get('package')}")
        for q in e.get('pads', []):
            print(f"      jlc pad {q.get('num'):>3} ({q.get('x'):8.3f},{q.get('y'):8.3f}) {q.get('w')}x{q.get('h')} hole {q.get('hole')} rot {q.get('rot')}")
        if e.get('symbol_pins'):
            print('      symbol pins:', e['symbol_pins'])
    else:
        print('   JLC lib: no entry')
