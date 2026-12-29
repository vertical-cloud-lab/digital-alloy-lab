#!/usr/bin/env python3
"""Read JLCPCB's public part pages (https://jlcpcb.com/partdetail/Cxxxx, saved as Cxxxx.html) for stock and type.

Usage (run with -I, the pages are downloaded data):
    python3 -I jlc_stock.py <bom.csv> <dir with Cxxxx.html> <out.json>

The page is a Next.js stream: JSON fragments inside self.__next_f.push([1,"..."]) calls. The fragments are joined and
unescaped, then the record that names this part's componentCode is searched for the fields below. A snapshot only:
stock changes by the hour.
"""
import csv
import json
import os
import re
import sys

FIELDS = ["componentModelEn", "componentBrandEn", "componentSpecificationEn", "componentLibraryType", "assemblyMode",
          "stockCount", "overseasStockCount", "canPresaleNumber", "leastPatchNumber", "componentTypeEn",
          "firstTypeNameEn", "secondTypeNameEn", "dataManualUrl", "noBuyReason", "isBuyComponent", "allowPostFlag",
          "assemblyComponentFlag", "moistureSensitivityLevelEn", "describe"]


def stream(html):
    parts = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', html, re.S)
    out = []
    for p in parts:
        try:
            out.append(json.loads('"' + p + '"'))
        except Exception:      # noqa: BLE001
            out.append(p.replace('\\"', '"'))
    return "".join(out)


def field(text, name):
    vals = []
    for m in re.finditer(r'"%s":("(?:[^"\\]|\\.)*"|-?[0-9.]+|true|false|null)' % re.escape(name), text):
        v = m.group(1)
        try:
            v = json.loads(v)
        except Exception:      # noqa: BLE001
            pass
        vals.append(v)
    return vals


def main():
    bom_path, pdir, out_path = sys.argv[1:4]
    seen, rows = set(), []
    for r in csv.DictReader(open(bom_path, newline="")):
        c = r["LCSC Part #"].strip()
        if c in seen:
            continue
        seen.add(c)
        rec = dict(lcsc=c, refs=r["Designator"], comment=r["Comment"])
        p = os.path.join(pdir, c + ".html")
        if not os.path.exists(p):
            rec["error"] = "page not fetched"
            rows.append(rec)
            continue
        s = stream(open(p, errors="replace").read())
        # the records that carry this part's own code
        best = None
        for m in re.finditer(r'"componentCode":"%s"' % re.escape(c), s):
            # take a window around the hit that is inside one JSON object: expand to the enclosing braces
            i = m.start()
            depth, a = 0, i
            while a > 0:
                ch = s[a]
                if ch == "}":
                    depth += 1
                elif ch == "{":
                    if depth == 0:
                        break
                    depth -= 1
                a -= 1
            depth, b = 0, i
            while b < len(s):
                ch = s[b]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    if depth == 0:
                        break
                    depth -= 1
                b += 1
            obj = s[a:b + 1]
            if "overseasStockCount" in obj or "stockCount" in obj:
                if best is None or len(obj) > len(best):
                    best = obj
        if best is None:
            rec["error"] = "no record with this componentCode and a stock field"
            rows.append(rec)
            continue
        for f in FIELDS:
            v = field(best, f)
            if v:
                rec[f] = v[0] if len(set(map(str, v))) == 1 else v[:4]
        rows.append(rec)
    json.dump(rows, open(out_path, "w"), indent=1, ensure_ascii=False)
    for r in rows:
        print(f"{r['lcsc']:10s} {r['refs'][:18]:18s} {str(r.get('componentBrandEn'))[:14]:14s} {str(r.get('componentModelEn'))[:22]:22s} "
              f"{str(r.get('componentSpecificationEn'))[:22]:22s} type={r.get('componentLibraryType')} mode={r.get('assemblyMode')} "
              f"stock={r.get('stockCount')} overseas={r.get('overseasStockCount')} presale={r.get('canPresaleNumber')} "
              f"{r.get('error', '')}")


if __name__ == "__main__":
    main()
