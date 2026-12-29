"""Compare the flat route's DXFs (flat/out/dxf and fab/out/dxf, the files a cutting vendor would get) with the
current fab pack (fab/out/pieces.json), piece by piece, for every 'outside pieces' row of shop/out/jan4.csv.
For each piece: DXF age (git), outline size against the fab piece's bounding box, and every through-face hole of
the fab piece looked up in the DXF (same center within 0.3 mm after aligning the two outlines' lower-left corners).
Usage: dxf_vs_fab.py <fast-track dir> > dxf_vs_fab.json"""
import sys, csv, json, glob, os, subprocess, collections, math
import ezdxf
ft = sys.argv[1]
pieces = json.load(open(f"{ft}/fab/out/pieces.json")); pieces = pieces.get("pieces", pieces)
pieces = {p["pid"]: p for p in (pieces if isinstance(pieces, list) else pieces.values())}
rows = [r for r in csv.DictReader(open(f"{ft}/shop/out/jan4.csv")) if r["row"].startswith("outside pieces")]

def dxf_read(f):
    doc = ezdxf.readfile(f); msp = doc.modelspace()
    xs, ys, circ = [], [], []
    for e in msp:
        t = e.dxftype()
        if t == "CIRCLE":
            circ.append((e.dxf.center.x, e.dxf.center.y, 2 * e.dxf.radius, e.dxf.layer))
        elif t == "LINE":
            xs += [e.dxf.start.x, e.dxf.end.x]; ys += [e.dxf.start.y, e.dxf.end.y]
        elif t == "LWPOLYLINE":
            for p in e.get_points("xy"): xs.append(p[0]); ys.append(p[1])
        elif t == "ARC":
            a0, a1 = math.radians(e.dxf.start_angle), math.radians(e.dxf.end_angle)
            if a1 < a0: a1 += 2 * math.pi
            n = 24
            for k in range(n + 1):
                a = a0 + (a1 - a0) * k / n
                xs.append(e.dxf.center.x + e.dxf.radius * math.cos(a)); ys.append(e.dxf.center.y + e.dxf.radius * math.sin(a))
    if not xs:                                   # outline made of circles only
        for x, y, d, _ in circ: xs += [x - d / 2, x + d / 2]; ys += [y - d / 2, y + d / 2]
    return circ, (min(xs), min(ys), max(xs), max(ys))

def git_date(f):
    r = subprocess.run(["git", "-C", ft, "log", "-1", "--format=%h %ad", "--date=short", "--", os.path.relpath(f, ft)], capture_output=True, text=True)
    return r.stdout.strip()

out = []
for r in rows:
    pid = r["part_number"]; p = pieces.get(pid)
    files = sorted(glob.glob(f"{ft}/flat/out/dxf/{pid}.dxf") + glob.glob(f"{ft}/flat/out/dxf/{pid}-[0-9]*.dxf") + glob.glob(f"{ft}/flat/out/dxf/{pid}-blank.dxf") + glob.glob(f"{ft}/fab/out/dxf/{pid}.dxf"))
    rec = dict(pid=pid, vendor=r["vendor"], item=r["item"][:70], need_by=r["need_by"], dxf=[os.path.relpath(f, ft) for f in files], in_fab_pack=bool(p))
    if p:
        rec["fab_bbox"] = p.get("bbox"); rec["fab_route"] = p.get("route")
        rec["fab_notes_open"] = [n[:160] for n in p.get("notes", []) if "NOT RESOLVED" in n or "not here yet" in n.lower()] + [c[:160] for c in p.get("changes", []) if "not here" in c.lower()]
    for f in files:
        circ, b = dxf_read(f)
        d = dict(file=os.path.basename(f), last_change=git_date(f), size=[round(b[2] - b[0], 2), round(b[3] - b[1], 2)], n_circles=len(circ),
                 circles=sorted(collections.Counter(round(c[2], 2) for c in circ).items()))
        if p and p.get("bbox"):
            bb = p["bbox"]; dims = sorted([bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]], reverse=True)
            d["fab_size_two_largest"] = [round(dims[0], 2), round(dims[1], 2)]
            # holes along z in the fab piece, part (x, y); align lower-left corners
            ox, oy = b[0] - bb[0], b[1] - bb[2]
            miss, diff, found = [], [], 0
            for h in p.get("holes", []):
                if h.get("axis") not in ("+z", "-z"): continue
                for pt in h["pts"]:
                    x, y = pt[0] + ox, pt[1] + oy
                    near = min(circ, key=lambda c: math.hypot(c[0] - x, c[1] - y)) if circ else None
                    if near is None or math.hypot(near[0] - x, near[1] - y) > 0.3:
                        miss.append(dict(hole=h["id"], size=h["size"], kind=h["kind"], at=[round(pt[0], 2), round(pt[1], 2)],
                                         nearest_dxf_circle_mm=None if near is None else round(math.hypot(near[0] - x, near[1] - y), 1)))
                    else:
                        found += 1
            # DXF circles with no fab hole
            fab_pts = [(pt[0] + ox, pt[1] + oy) for h in p.get("holes", []) if h.get("axis") in ("+z", "-z") for pt in h["pts"]]
            extra = [dict(d=round(c[2], 2), at=[round(c[0] - ox, 2), round(c[1] - oy, 2)]) for c in circ
                     if not fab_pts or min(math.hypot(c[0] - x, c[1] - y) for x, y in fab_pts) > 0.3]
            d.update(fab_holes_found=found, fab_holes_missing_in_dxf=miss, dxf_circles_not_in_fab=extra)
        rec.setdefault("files", []).append(d)
    out.append(rec)
json.dump(out, sys.stdout, indent=1)
