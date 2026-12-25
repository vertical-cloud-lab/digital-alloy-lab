#!/usr/bin/env python3
"""Pull the main part's fields out of a cached jlcpcb.com/partdetail page (Next.js flight data)."""
import re, sys
for c in sys.argv[1:]:
    try:
        t = open(f"/tmp/r5/cache/jlc_{c}.html", encoding="utf-8", errors="replace").read()
    except Exception as e:
        print(c, "no page", e); continue
    # join the pushed chunks and unescape
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', t, re.S)
    s = "".join(chunks).replace('\\"', '"').replace("\\n", "\n")
    out = {}
    i = s.find(f'"componentCode":"{c}"')
    # take the object around the first hit that also has stock info
    for m in re.finditer(re.escape(f'"componentCode":"{c}"'), s):
        seg = s[max(0, m.start()-1500): m.start()+6000]
        for k in ["componentModelEn", "componentBrandEn", "describe", "componentSpecificationEn", "stockCount", "componentLibraryType", "assemblyMode", "dataManualUrl", "minPurchaseNum", "leastPatchNumber", "componentTypeEn", "firstTypeNameEn", "secondTypeNameEn", "noBuyReason", "isBuyComponent", "eccnCode", "lifeCycle", "componentProductType"]:
            mm = re.search(r'"%s":("(?:[^"\\]|\\.)*"|[^,}]*)' % k, seg[1400:]) or re.search(r'"%s":("(?:[^"\\]|\\.)*"|[^,}]*)' % k, seg)
            if mm and k not in out:
                out[k] = mm.group(1)[:150]
    print("=====", c)
    for k, v in out.items():
        print(f"  {k}: {v}")
    # all stockCount occurrences close to the component code
    for m in re.finditer(r'"stockCount":(\d+)', s):
        ctx = s[max(0, m.start()-4000): m.start()]
        if f'"componentCode":"{c}"' in ctx[-2500:]:
            print("  stockCount near code:", m.group(1)); break
