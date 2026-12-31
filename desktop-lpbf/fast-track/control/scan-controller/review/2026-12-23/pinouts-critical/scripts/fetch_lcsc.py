"""Fetch LCSC product pages (through the lab SOCKS proxy) and the data sheets they link.
Saves raw downloads under /tmp/review/pinouts-critical/dl/ (untrusted data, never executed).
Prints, per part: brand, model, package, pdf url, pdf sha256/size."""
import json, re, sys, hashlib, os, time
import requests
PROXY = {'https': 'socks5h://127.0.0.1:1080', 'http': 'socks5h://127.0.0.1:1080'}
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'}
DL = '/tmp/review/pinouts-critical/dl'
parts = sys.argv[1:]
out = {}
for p in parts:
    pg = os.path.join(DL, 'lcsc_pages', p + '.html')
    os.makedirs(os.path.dirname(pg), exist_ok=True)
    if not os.path.exists(pg) or os.path.getsize(pg) < 10000:
        r = requests.get(f'https://www.lcsc.com/product-detail/{p}.html', headers=UA, proxies=PROXY, timeout=60)
        open(pg, 'wb').write(r.content)
    h = open(pg, encoding='utf-8', errors='replace').read()
    # find the JSON object of THIS product: locate productCode":"Cxxx" and look around it
    rec = {}
    for m in re.finditer(r'"productCode":"%s"' % re.escape(p), h):
        seg = h[max(0, m.start()-6000): m.start()+6000]
        for key in ['brandNameEn', 'productModel', 'encapStandard', 'pdfUrl', 'productNameEn', 'productIntroEn']:
            mm = re.search(r'"%s":"([^"]*)"' % key, seg)
            if mm and key not in rec:
                rec[key] = mm.group(1)
        if 'pdfUrl' in rec and 'productModel' in rec:
            break
    pdf = rec.get('pdfUrl', '')
    if pdf and productcode_ok(p, pdf) if False else pdf:
        d = os.path.join(DL, 'ds_' + p)
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, p + '.pdf')
        if not os.path.exists(fn):
            r = requests.get(pdf, headers=UA, proxies=PROXY, timeout=120)
            open(fn, 'wb').write(r.content)
        b = open(fn, 'rb').read()
        rec['pdf_sha256'] = hashlib.sha256(b).hexdigest()[:16]
        rec['pdf_size'] = len(b)
        rec['pdf_is_pdf'] = b[:4] == b'%PDF'
    out[p] = rec
    print(p, json.dumps(rec, ensure_ascii=False))
json.dump(out, open(os.path.join(DL, 'lcsc_records_%d.json' % int(time.time())), 'w'), indent=1, ensure_ascii=False)
