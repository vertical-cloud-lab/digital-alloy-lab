# Fetch LCSC datasheet PDFs through the SOCKS proxy. Output dir given as argv[1], LCSC codes as rest.
import re, sys, os, requests
out = sys.argv[1]
px = {'https': 'socks5h://127.0.0.1:1080', 'http': 'socks5h://127.0.0.1:1080'}
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
for code in sys.argv[2:]:
    try:
        r = requests.get(f'https://www.lcsc.com/datasheet/{code}.pdf', proxies=px, headers=UA, timeout=60)
        links = re.findall(r'https://datasheet\.lcsc\.com/datasheet/pdf/[0-9a-f]+\.pdf\?productCode=' + code, r.text)
        title = re.findall(r'<title>(.*?)</title>', r.text)
        if not links:
            print(code, 'no link', r.status_code, title); continue
        p = requests.get(links[0], proxies=px, headers=UA, timeout=120)
        fn = os.path.join(out, f'lcsc_{code}.pdf')
        open(fn, 'wb').write(p.content)
        print(code, p.status_code, len(p.content), p.content[:5], title, links[0])
    except Exception as e:
        print(code, 'ERR', e)
