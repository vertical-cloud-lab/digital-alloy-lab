import csv, json, sys, os, time, concurrent.futures as cf
import requests
bom = list(csv.DictReader(open(sys.argv[1])))
out = sys.argv[2]
PROX = {'https': 'socks5h://127.0.0.1:1080'} if os.environ.get('VIA_PI') else None
parts = sorted({r['LCSC Part #'] for r in bom})
def get(c):
    p = os.path.join(out, c + '.json')
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return c, 'cached'
    for attempt in range(3):
        try:
            r = requests.get(f'https://easyeda.com/api/products/{c}/components?version=6.4.19.5', timeout=40, headers={'User-Agent': 'curl/8.5.0', 'Accept': '*/*'}, proxies=PROX)
            if r.status_code == 200 and r.json().get('success'):
                open(p, 'w').write(r.text)
                return c, 'ok'
            last = f'http {r.status_code}'
        except Exception as e:
            last = repr(e)[:80]
        time.sleep(2)
    return c, last
with cf.ThreadPoolExecutor(8) as ex:
    for c, s in ex.map(get, parts):
        if s not in ('ok', 'cached'):
            print(c, s)
print(len(parts), 'parts')
