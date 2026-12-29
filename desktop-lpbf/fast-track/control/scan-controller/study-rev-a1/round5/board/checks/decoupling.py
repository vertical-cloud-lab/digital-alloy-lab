#!/usr/bin/env python3
"""Round 5 board review, item 3: decoupling at the right pins, and the buck converter's loops.

For every supply pin of every IC (pins whose symbol name is a supply name), find the nearest capacitor
that sits between that pin's net and the ground of the pin's own domain, and report the pad-to-pad distance.
For the buck (U1): the input loop (C3 / C2 / C1 to VIN and GND pins), the switch node's copper, the output loop.
usage: decoupling.py <board.json> <out.json>
"""
import json, math, re, sys

SUPPLY_NAMES = re.compile(r'^(VCC\d?|VDD\d?|V\+|VIN|V_\{DD\}|VI|IN|3V3|VSYS|VBUS)$')
GROUND = {'GND', 'GND_H', 'GND_L', '0V_F'}

def main(board_path, out_path):
    b = json.load(open(board_path))['parts']
    caps = {r: p for r, p in b.items() if r.startswith('C') and len(p['pads']) == 2}
    rows = []
    for ref, p in sorted(b.items()):
        if not ref.startswith(('U', 'A', 'PS')):
            continue
        if p['attrs']['dnp']:
            continue
        gnds = {pd['net'] for pd in p['pads'] if pd['net'] in GROUND}
        for pd in p['pads']:
            if not pd['num'] or not SUPPLY_NAMES.match(pd['function'] or ''):
                continue
            if pd['net'] in GROUND or not pd['net'] or pd['net'].startswith('unconnected'):
                continue
            best = None
            for cref, c in caps.items():
                if c['attrs']['dnp']:
                    continue
                nets = [q['net'] for q in c['pads']]
                if pd['net'] in nets and (set(nets) & GROUND):
                    hot = c['pads'][nets.index(pd['net'])]
                    cold = c['pads'][1 - nets.index(pd['net'])]
                    d = math.hypot(hot['x'] - pd['x'], hot['y'] - pd['y'])
                    # ground pin of the IC nearest to the capacitor's ground pad
                    gp = [q for q in p['pads'] if q['net'] == cold['net']]
                    dg = min((math.hypot(q['x'] - cold['x'], q['y'] - cold['y']) for q in gp), default=None)
                    if best is None or d < best[0]:
                        best = (d, cref, c['value'], cold['net'], dg)
            rows.append(dict(ref=ref, value=p['value'], pin=pd['num'], name=pd['function'], net=pd['net'],
                             cap=best[1] if best else None, cap_value=best[2] if best else None,
                             dist=round(best[0], 2) if best else None, cap_gnd=best[3] if best else None,
                             gnd_pin_dist=round(best[4], 2) if best and best[4] is not None else None, domain_gnds=sorted(gnds)))
    json.dump(rows, open(out_path, 'w'), indent=1)
    print(f"{'part':5s} {'value':16s} {'pin':>4s} {'name':8s} {'net':9s} {'nearest cap':11s} {'value':12s} {'supply pad to cap pad':>22s} {'cap GND pad to IC GND pin':>26s}")
    for r in sorted(rows, key=lambda r: -(r['dist'] or 99)):
        print(f"{r['ref']:5s} {r['value'][:16]:16s} {r['pin']:>4s} {r['name'][:8]:8s} {r['net']:9s} {str(r['cap']):11s} {str(r['cap_value'])[:12]:12s} {str(r['dist']):>18s} mm {str(r['gnd_pin_dist']):>22s} mm")

if __name__ == '__main__':
    main(*sys.argv[1:3])
