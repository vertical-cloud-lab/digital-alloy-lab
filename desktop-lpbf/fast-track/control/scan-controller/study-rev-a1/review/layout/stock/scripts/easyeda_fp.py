#!/usr/bin/env python3
"""JLC's library footprint and pin names for LCSC parts, from EasyEDA's public component API.

    python3 easyeda_fp.py <raw dir> C16360 C7394016 ...

Prints, per part: the footprint name and uuid, each pad's number, center (mm, relative to the footprint origin, y up),
size and rotation, and the symbol's pin number -> name map. Parts with the same footprint uuid, or the same pad
numbers at the same places, are placed identically by one CPL row.
"""
import json
import re
import sys
import time
from pathlib import Path

import requests

RAW = Path(sys.argv[1]) / "easyeda"
RAW.mkdir(parents=True, exist_ok=True)
U = 0.254  # EasyEDA units are 10 mil


def get(c):
    p = RAW / f"{c}.json"
    if p.exists() and p.stat().st_size > 1000:
        return json.loads(p.read_text())
    for k in range(3):
        try:
            r = requests.get(f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5", timeout=40,
                             headers={"User-Agent": "curl/8.5.0", "Accept": "*/*"})
            if r.status_code == 200 and r.json().get("success"):
                p.write_text(r.text)
                return r.json()
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2)
    return None


def footprint(d):
    res = d["result"]
    pk = res["packageDetail"]
    ds = pk["dataStr"]
    ox, oy = float(ds["head"]["x"]), float(ds["head"]["y"])
    pads = []
    for s in ds["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            # PAD~shape~x~y~w~h~layer~net~number~holeR~points~rotation~id~...
            pads.append({"num": f[8], "shape": f[1], "x": round((float(f[2]) - ox) * U, 3), "y": round(-(float(f[3]) - oy) * U, 3),
                         "w": round(float(f[4]) * U, 3), "h": round(float(f[5]) * U, 3), "rot": f[11] if len(f) > 11 else ""})
    pins = {}
    for s in res["dataStr"]["shape"]:
        if s.startswith("P~"):
            segs = s.split("^^")
            head = segs[0].split("~")
            num = head[3]
            name = ""
            for seg in segs:
                g = seg.split("~")
                # the pin-name segment: 1~x~y~rot~NAME~anchor~...
                if len(g) > 4 and g[0] in ("0", "1") and re.search(r"[A-Za-z]", g[4] or "") and not name:
                    name = g[4]
            pins[num] = name
    return {"title": res.get("title"), "package": pk.get("title"), "package_uuid": pk.get("uuid"),
            "c_para": {k: v for k, v in (ds["head"].get("c_para") or {}).items() if k in ("package", "link", "Contributor", "3DModel")},
            "pads": sorted(pads, key=lambda p: p["num"]), "pins": pins}


out = {}
for c in sys.argv[2:]:
    d = get(c)
    if not d:
        print(c, "no EasyEDA record")
        continue
    f = footprint(d)
    out[c] = f
    print("=====", c, "|", f["title"], "| footprint:", f["package"], "| uuid", f["package_uuid"])
    for p in f["pads"]:
        print("    pad %s  x %7.3f  y %7.3f  %5.3f x %5.3f  rot %s  %s" % (p["num"], p["x"], p["y"], p["w"], p["h"], p["rot"], p["shape"]))
    print("    pins:", f["pins"])
json.dump(out, open(RAW / "_summary.json", "w"), indent=1)
