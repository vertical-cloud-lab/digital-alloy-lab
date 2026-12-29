#!/usr/bin/env python3
"""Inventory of the order's Gerber zip (round 6 order-file review, task 1): every file, its role from its own
header, sha256 against SHA256SUMS and against the unpacked gerbers/ folder, formats, drill tools, the job file.

    python3 inventory.py --zip scan-controller-gerbers.zip --sums SHA256SUMS --gerber-dir gerbers/ \
        --bom bom.csv --cpl cpl.csv --scratch /tmp/dir --out inventory.json

The zip is unpacked into --scratch (a fresh folder); nothing in it is executed.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import argparse
import hashlib
import json
import zipfile
from collections import Counter

import gerberlib as G


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip", required=True)
    ap.add_argument("--sums", required=True)
    ap.add_argument("--gerber-dir", required=True)
    ap.add_argument("--bom", required=True)
    ap.add_argument("--cpl", required=True)
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    os.makedirs(args.scratch, exist_ok=True)
    if os.listdir(args.scratch):
        sys.exit("--scratch must be an empty folder")
    sums = {}
    for line in open(args.sums):
        if line.strip():
            h, name = line.split(None, 1)
            sums[name.strip()] = h
    res = dict(order_files={}, zip_members=[], files={})
    base = os.path.dirname(os.path.abspath(args.sums))
    for label, p in (("zip", args.zip), ("bom", args.bom), ("cpl", args.cpl)):
        rel = os.path.relpath(os.path.abspath(p), base)
        res["order_files"][label] = dict(path=rel, sha256=sha(p), in_sums=sums.get(rel), matches=sums.get(rel) == sha(p),
                                         bytes=os.path.getsize(p))
    with zipfile.ZipFile(args.zip) as z:
        for info in z.infolist():
            name = info.filename
            if name.startswith("/") or ".." in name.split("/") or "/" in name or "\\" in name:
                res["zip_members"].append(dict(name=name, problem="path inside the archive is not a plain file name"))
                continue
            res["zip_members"].append(dict(name=name, bytes=info.file_size))
            with z.open(info) as src, open(os.path.join(args.scratch, name), "wb") as dst:
                dst.write(src.read())
    names = sorted(os.listdir(args.scratch))
    dnames = sorted(os.listdir(args.gerber_dir))
    res["same_names_as_gerber_dir"] = names == dnames
    res["ascii_names"] = all(n.isascii() and " " not in n for n in names)
    for n in names:
        p = os.path.join(args.scratch, n)
        h = sha(p)
        dp = os.path.join(args.gerber_dir, n)
        ent = dict(bytes=os.path.getsize(p), sha256=h, matches_sums=sums.get("gerbers/" + n) == h,
                   matches_gerber_dir=os.path.isfile(dp) and sha(dp) == h)
        raw = open(p, "rb").read()
        ent["line_endings"] = "CRLF" if b"\r\n" in raw else "LF"
        ent["non_ascii_bytes"] = sum(1 for c in raw if c > 126)
        if n.lower().endswith(".drl"):
            df = G.read_excellon(p)
            ent.update(kind="Excellon", units=df.units, file_function=df.file_function,
                       tools={f"T{k}": dict(d=v["d"], function=v["func"], hits=v["hits"]) for k, v in df.tools.items()},
                       hits=len(df.hits), slots=sum(1 for x in df.hits if x.slot_to), warnings=df.warnings,
                       header=[x for x in df.header if not x.startswith(";")],
                       decimals=max((len(str(v).split(".")[1]) if "." in str(v) else 0) for x in df.hits for v in (x.x, x.y)) if df.hits else None)
        elif n.lower().endswith(".gbrjob"):
            j = json.loads(raw.decode("utf-8"))
            ent.update(kind="Gerber job file", general=j.get("GeneralSpecs"), design_rules=j.get("DesignRules"),
                       files=[(f["Path"], f["FileFunction"], f["FilePolarity"]) for f in j.get("FilesAttributes", [])],
                       stackup=[(m.get("Type"), m.get("Name"), m.get("Thickness")) for m in j.get("MaterialStackup", [])],
                       files_listed_but_missing=[f["Path"] for f in j.get("FilesAttributes", []) if f["Path"] not in names],
                       gerbers_not_listed=[x for x in names if not x.endswith((".drl", ".gbrjob")) and x not in {f["Path"] for f in j.get("FilesAttributes", [])}])
        else:
            gf = G.read_gerber(p)
            dark = [o for o in gf.objs if o.dark and o.geom is not None and not o.geom.is_empty]
            bx = None
            if dark:
                bs = [o.geom.bounds for o in dark]
                bx = [round(min(b[0] for b in bs), 3), round(min(b[1] for b in bs), 3), round(max(b[2] for b in bs), 3), round(max(b[3] for b in bs), 3)]
            ent.update(kind="RS-274X", units=gf.units, format=f"{gf.fmt[2]}.{gf.fmt[3]} {'leading zeros omitted' if gf.fmt[0] == 'L' else gf.fmt[0]} {'absolute' if gf.fmt[1] == 'A' else gf.fmt[1]}",
                       attributes="X2 commands" if gf.x2_commands else "X1 comments (G04 #@!)",
                       file_function=gf.file_attrs.get(".FileFunction"), polarity=gf.file_attrs.get(".FilePolarity"),
                       same_coordinates=gf.file_attrs.get(".SameCoordinates"), generator=gf.file_attrs.get(".GenerationSoftware"),
                       created=gf.file_attrs.get(".CreationDate"), apertures=len(gf.apertures), macros=sorted(gf.macros),
                       objects=gf.stats, object_attributes=sum(1 for o in gf.objs if o.attrs),
                       aperture_functions=dict(Counter(o.func or "-" for o in gf.objs)), extent_dark=bx,
                       warnings=gf.warnings[:5])
        res["files"][n] = ent
    js = json.dumps(res, indent=1)
    if args.out:
        open(args.out, "w").write(js)
    for n, e in res["files"].items():
        print(f"{n:42s} {e['kind']:16s} {str(e.get('file_function')):24s} sums={e['matches_sums']} dir={e['matches_gerber_dir']} "
              f"{e.get('units', '')} {e.get('format', '')} {e.get('attributes', '')} extent={e.get('extent_dark')}")
    print(json.dumps(res["order_files"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
