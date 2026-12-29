#!/usr/bin/env python3
"""Summarize the cached LCSC and EasyEDA records for LCSC numbers.

Usage: python3 -I show_part.py <cache_dir> C123 [C456 ...]

Prints: maker, MPN, package, data sheet URL, parameter list (LCSC), and JLCPCB's library footprint pads (EasyEDA:
pad number, center x/y in mm relative to the pad centroid, size, rotation) plus the EasyEDA symbol pin names.
EasyEDA units are 10 mil (0.254 mm); +y is DOWN, as in KiCad.
"""
import json
import os
import sys

U = 0.254


def lcsc(cache, c):
    p = os.path.join(cache, "lcsc_%s.json" % c)
    if not os.path.exists(p):
        print("  (no LCSC record cached)")
        return
    try:
        j = json.load(open(p))
    except Exception as e:  # noqa: BLE001
        print("  LCSC record unreadable:", e)
        return
    r = j.get("result") or {}
    print("  LCSC: brand=%r model=%r package=%r" % (r.get("brandNameEn"), r.get("productModel"), r.get("encapStandard")))
    print("  title=%r" % (r.get("title"),))
    print("  catalog=%r / %r" % (r.get("parentCatalogName"), r.get("catalogName")))
    print("  intro=%r" % (r.get("productIntroEn"),))
    print("  pdf=%r" % (r.get("pdfUrl"),))
    print("  stock=%r" % (r.get("stockNumber"),))
    for kv in r.get("paramVOList") or []:
        print("    %s = %s" % (kv.get("paramNameEn"), kv.get("paramValueEn")))


def easyeda(cache, c):
    p = os.path.join(cache, "easyeda_%s.json" % c)
    if not os.path.exists(p):
        print("  (no EasyEDA record cached)")
        return
    try:
        j = json.load(open(p))
    except Exception as e:  # noqa: BLE001
        print("  EasyEDA record unreadable:", e)
        return
    r = j.get("result") or {}
    if not r:
        print("  EasyEDA: empty result", str(j)[:200])
        return
    ds = r.get("dataStr") or {}
    head = ds.get("head") or {}
    cp = head.get("c_para") or {}
    print("  EasyEDA symbol c_para: package=%r name=%r mfr=%r mpn=%r" % (
        cp.get("package"), cp.get("name"), cp.get("Manufacturer"), cp.get("Manufacturer Part")))
    # symbol pins
    pins = []
    for s in ds.get("shape") or []:
        if s.startswith("P~"):
            segs = s.split("^^")
            f0 = segs[0].split("~")
            num = f0[3] if len(f0) > 3 else "?"
            name = "?"
            for seg in segs:
                f = seg.split("~")
                # the name segment: 1~x~y~rot~NAME~anchor~...
                if len(f) > 5 and f[0] in ("0", "1") and f[5] in ("start", "end", "middle") and name == "?":
                    name = f[4]
            pins.append((num, name))
    if pins:
        print("  EasyEDA symbol pins (number:name): " + ", ".join("%s:%s" % p for p in pins))
    pd = r.get("packageDetail") or {}
    pds = pd.get("dataStr") or {}
    ph = pds.get("head") or {}
    print("  EasyEDA footprint: title=%r c_para.package=%r" % (pd.get("title"), (ph.get("c_para") or {}).get("package")))
    pads = []
    for s in pds.get("shape") or []:
        if s.startswith("PAD~"):
            f = s.split("~")
            # PAD~shape~cx~cy~w~h~layer~net~number~hole~points~rotation~...
            shape, cx, cy, w, h, layer, _net, num, hole = f[1], float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[6], f[7], f[8], f[9]
            rot = f[11] if len(f) > 11 else "0"
            pads.append((num, cx, cy, w, h, rot, shape, hole, layer))
    if pads:
        mx = sum(p[1] for p in pads) / len(pads)
        my = sum(p[2] for p in pads) / len(pads)
        for num, cx, cy, w, h, rot, shape, hole, layer in pads:
            print("    pad %-3s x=%+7.3f y=%+7.3f  w=%.3f h=%.3f rot=%s %s hole=%s layer=%s" % (
                num, (cx - mx) * U, (cy - my) * U, w * U, h * U, rot, shape, hole, layer))
    # polarity / pin-1 marks and other hints on the footprint: list circles, texts, solid regions on silk/doc layers
    for s in pds.get("shape") or []:
        k = s.split("~")[0]
        if k in ("TEXT",):
            f = s.split("~")
            print("    TEXT", f[1:12])
        if k == "SVGNODE":
            try:
                node = json.loads(s.split("~", 1)[1])
                a = node.get("attrs", {})
                print("    3D model: title=%r c_origin=%r z=%r c_rotation=%r" % (a.get("title"), a.get("c_origin"), a.get("z"), a.get("c_rotation")))
            except Exception:  # noqa: BLE001
                pass


def main():
    cache = sys.argv[1]
    for c in sys.argv[2:]:
        print("=== %s" % c)
        lcsc(cache, c)
        easyeda(cache, c)


if __name__ == "__main__":
    main()
