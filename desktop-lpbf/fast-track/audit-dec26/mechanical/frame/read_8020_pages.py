"""Pull the published spec table out of saved 8020.net product pages (untrusted HTML: text only, no execution).
Usage: python -I read_8020_pages.py /tmp/dl-frame/30-3030.html ..."""
import html, json, re, sys
out = {}
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8", errors="replace").read()
    rows = re.findall(r'<td class="snug">(.*?)</td>\s*<td[^>]*>(.*?)</td>', t, flags=re.S)
    d = {}
    for k, v in rows:
        k = html.unescape(re.sub(r"<[^>]+>", "", k)).strip()
        v = html.unescape(re.sub(r"<[^>]+>", "", v)).strip()
        d[k] = re.sub(r"\s+", " ", v)[:160]
    m = re.search(r"<title>(.*?)</title>", t, flags=re.S)
    d["_title"] = html.unescape(m.group(1)).strip()[:160] if m else ""
    m = re.search(r'<meta name="description" content="(.*?)"', t, flags=re.S)
    d["_desc"] = html.unescape(m.group(1)).strip()[:600] if m else ""
    out[path.split("/")[-1]] = d
print(json.dumps(out, indent=1))
