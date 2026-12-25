#!/usr/bin/env python3
"""Print every object in a cached JLCPCB part page that names the part's own C-number together with a stock field."""
import re, sys
for c in sys.argv[1:]:
    t = open(f"/tmp/r5/cache/jlc_{c}.html", encoding="utf-8", errors="replace").read()
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', t, re.S)
    s = "".join(chunks).replace('\\"', '"').replace("\\n", "\n")
    print("=====", c, "len", len(s))
    keys = set(re.findall(r'"([A-Za-z]*[Ss]tock[A-Za-z]*)":', s))
    print("  stock-like keys:", sorted(keys))
    for k in sorted(keys):
        vals = re.findall(r'"%s":([^,}\]]*)' % k, s)
        print(f"   {k}: n={len(vals)} first={vals[:6]}")
    # the main object: find '"componentCode":"C..."' occurrences and print nearby stock keys with offsets
    for m in re.finditer(re.escape(f'"componentCode":"{c}"'), s):
        a = max(0, m.start()-3000); b = min(len(s), m.start()+8000)
        seg = s[a:b]
        hits = [(mm.start()+a-m.start(), mm.group(0)) for mm in re.finditer(r'"[A-Za-z]*[Ss]tock[A-Za-z]*":[^,}\]]*', seg)]
        print("  code at", m.start(), "nearby stock fields (offset, field):", hits[:12])
