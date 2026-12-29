#!/usr/bin/env python3
"""Round 5 board review: fetch JLCPCB's own library footprint for every LCSC number in the BOM,
fresh from EasyEDA's public API (no sign-in), and write a compact JSON of pads in mm.

usage: fetch_jlc_footprints.py <bom.csv> <cache_dir> <out.json>
EasyEDA units are 10 mil (0.254 mm); canvas +y is DOWN. Pad positions are written relative to the
footprint's own origin (head.x, head.y), which is the point JLCPCB's placement file refers to.
"""
import csv, json, os, subprocess, sys, time

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
U = 0.254

def get(lcsc, cache):
    path = os.path.join(cache, f'easyeda_{lcsc}.json')
    if os.path.exists(path) and os.path.getsize(path) > 200:
        return json.load(open(path))
    url = f'https://easyeda.com/api/products/{lcsc}/components?version=6.4.19.5'
    # EasyEDA refuses the runner after a few requests (HTTP 403), so go through the SOCKS proxy if one is given
    proxy = os.environ.get('R5_SOCKS')          # e.g. 127.0.0.1:1080
    for attempt in range(3):
        try:
            cmd = ['curl', '-sS', '-f', '-m', '40', '-A', UA] + (['--socks5-hostname', proxy] if proxy else []) + [url]
            data = subprocess.run(cmd, check=True, capture_output=True).stdout
            j = json.loads(data)
            open(path, 'wb').write(data)
            time.sleep(1.2)
            return j
        except Exception as e:
            err = e
            time.sleep(3)
    raise err

def parse(j):
    r = j.get('result')
    if not r:
        return None
    pk = r['packageDetail']
    ds = pk['dataStr']
    head = ds['head']
    ox, oy = float(head['x']), float(head['y'])
    pads, holes, body = [], [], []
    for s in ds['shape']:
        f = s.split('~')
        if f[0] == 'PAD':
            shape, x, y, w, h, layer, net, num, hole_r = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[6], f[7], f[8], float(f[9] or 0)
            rot = float(f[11] or 0)
            slot = float(f[13] or 0) if len(f) > 13 and f[13] else 0.0
            pads.append(dict(num=num, shape=shape, x=round((x - ox) * U, 4), y=round((y - oy) * U, 4), w=round(w * U, 4), h=round(h * U, 4),
                             layer=layer, hole=round(2 * hole_r * U, 4), slot=round(slot * U, 4), rot=rot,
                             plated=(f[15] if len(f) > 15 else '')))
        elif f[0] == 'HOLE':
            holes.append(dict(x=round((float(f[1]) - ox) * U, 4), y=round((float(f[2]) - oy) * U, 4), d=round(2 * float(f[3]) * U, 4)))
        elif f[0] in ('SOLIDREGION', 'SVGNODE'):
            pass
    cp = head.get('c_para', {})
    info = dict(lcsc=r.get('lcsc', {}).get('number') if isinstance(r.get('lcsc'), dict) else None,
                title=r.get('title'), package=cp.get('package'), origin=[ox, oy],
                symbol_title=(r.get('dataStr', {}).get('head', {}).get('c_para', {}) or {}).get('name'),
                mfr=(r.get('dataStr', {}).get('head', {}).get('c_para', {}) or {}).get('Manufacturer'),
                mpn=(r.get('dataStr', {}).get('head', {}).get('c_para', {}) or {}).get('Manufacturer Part'),
                jlc_class=(r.get('dataStr', {}).get('head', {}).get('c_para', {}) or {}).get('JLCPCB Part Class'),
                pads=pads, holes=holes, canvas=ds.get('canvas'))
    # symbol pins: number -> name
    sym = []
    for s in r.get('dataStr', {}).get('shape', []):
        if s.startswith('P~'):
            segs = s.split('^^')
            f0 = segs[0].split('~')
            num = f0[3]
            name = segs[3].split('~')[4] if len(segs) > 3 else ''
            sym.append([num, name])
    info['symbol_pins'] = sym
    return info

def main(bom, cache, out):
    os.makedirs(cache, exist_ok=True)
    lcscs = []
    for row in csv.DictReader(open(bom)):
        if row['LCSC Part #'] not in lcscs:
            lcscs.append(row['LCSC Part #'])
    res = {}
    for c in lcscs:
        try:
            res[c] = parse(get(c, cache))
        except Exception as e:
            res[c] = dict(error=str(e))
        print(c, (res[c] or {}).get('title'), (res[c] or {}).get('package'), len((res[c] or {}).get('pads', [])), 'pads', (res[c] or {}).get('error', ''))
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)

if __name__ == '__main__':
    main(*sys.argv[1:4])
