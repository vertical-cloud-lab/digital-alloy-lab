"""Parse cached jlcpcb.com/partdetail pages precisely: decode the Next.js flight payload,
find the JSON objects whose componentCode is the part, and read fields from those objects only.
Usage: python3 -I jlc_parse2.py <cache_dir> <out_json> C1 C2 ..."""
import re, sys, os, json
cache, out = sys.argv[1], sys.argv[2]
codes = sys.argv[3:]

def payload(h):
    parts = []
    for m in re.finditer(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', h):
        try:
            parts.append(json.loads(m.group(1)))
        except Exception:
            pass
    return "".join(parts)

def enclosing_objects(s, key):
    """yield dicts that directly contain the given key text"""
    res = []
    for m in re.finditer(re.escape(key), s):
        # scan back for the opening brace at depth 0
        depth = 0; i = m.start(); start = None; instr = False
        j = i
        while j >= 0:
            ch = s[j]
            if ch == '}': depth += 1
            elif ch == '{':
                if depth == 0: start = j; break
                depth -= 1
            j -= 1
        if start is None: continue
        # scan forward with a JSON decoder
        try:
            obj, end = json.JSONDecoder().raw_decode(s[start:])
        except Exception:
            continue
        if isinstance(obj, dict):
            res.append(obj)
    return res

rows = {}
for c in codes:
    p = os.path.join(cache, "jlc_%s.html" % c)
    if not os.path.exists(p):
        print(c, "NO PAGE"); rows[c] = None; continue
    h = open(p, encoding="utf-8", errors="replace").read()
    s = payload(h)
    objs = [o for o in enclosing_objects(s, '"componentCode":"%s"' % c) if o.get("componentCode") == c]
    merged = {}
    for o in objs:
        for k, v in o.items():
            if isinstance(v, (str, int, float, bool)) or v is None:
                merged.setdefault(k, set()).add(json.dumps(v, ensure_ascii=False))
    def g(k):
        v = merged.get(k)
        if not v: return None
        v = sorted(v)
        return json.loads(v[0]) if len(v) == 1 else [json.loads(x) for x in v]
    r = dict(n_objs=len(objs), brand=g("componentBrandEn"), model=g("componentModelEn"), spec=g("componentSpecificationEn"),
             lib=g("componentLibraryType"), canPresale=g("canPresaleNumber"), overseas=g("overseasStockCount"),
             stock=g("stockCount"), describe=g("describe"), name=g("componentName"), msl=g("moistureSensitivityLevelEn"),
             minPurchase=g("preMinPurchaseNum") , leastPatch=g("leastPatchNumber"), loss=g("lossNumber"),
             noBuyReason=g("noBuyReason"), assemblyMode=g("assemblyMode"), ds=g("dataManualUrl"))
    rows[c] = r
    d = r["describe"]; d = d if isinstance(d, str) else (d[0] if d else "")
    print("%-9s n=%d | %-34s | %-24s | %-18s | %-6s | presale=%s overseas=%s stock=%s | %s" % (
        c, r["n_objs"], r["brand"], r["model"], r["spec"], r["lib"], r["canPresale"], r["overseas"], r["stock"], d[:120]))
json.dump(rows, open(out, "w"), indent=1, ensure_ascii=False)
