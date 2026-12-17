"""Holes with no fastener, and fasteners with no hole, in the assembled FT-1 model.

    python holes.py     # after collect.py, in the same session (it reads /tmp/bom/brep)

Holes: in every part that is not a fastener, the concave cylindrical faces of radius 0.75-7 mm,
grouped by axis into holes, keeping those that go at least 3/4 of the way round (which drops fillets
and the half-round ends of slots). An extrusion's own profile bores (deeper than 25 mm, along it) are
not holes for this check.

Fasteners: every elongated solid of a part named as a screw, bolt, pin, dowel, rivet, stud or
anchor; its axis is that of its longest convex cylindrical face (the shank).

A hole that no fastener matches but another part's pin-like body fills (a cartridge heater, a
thermocouple, a tube, a rod: any convex cylinder on the same axis, 0.45-1 times the hole's radius)
is "filled"; one with neither is "empty".

A fastener and a hole match when their axes agree within 3 degrees and 0.5 mm, the hole's radius is
between 0.6 and 1 + 3.5 mm over the shank's, and they overlap along the axis. A screw whose shank ends
inside a T-slot extrusion, with no hole, is reported as "T-slot" (80/20 joints use T-nuts).

The check runs on S1, S2 and FT-1's three bed builds; a hole or fastener counts as matched if it is
matched in any build that has it. Writes out/holes-geometric.csv, out/fasteners-geometric.csv and
out/holes-summary.json.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import collect  # noqa: E402
import model  # noqa: E402

BUILDS = ["S1", "S2", "FT-1/t3", "FT-1/d40", "FT-1/d25"]
FASTENER = re.compile(r"screw|bolt|\bshcs\b|\bbhcs\b|\bfhcs\b|\bpins?\b|dowel|rivet|\bstuds?\b|anchor|set screw", re.I)
NOT_FASTENER = re.compile(r"terminal block|connector|switch|relay|breaker|header|plunger", re.I)
TSLOT = re.compile(r"t-slot|30-3030|45-4545|30-2565|rail|upright|cross-beam|brace|mast|boom|drop|post|80/20", re.I)


def analyse(args):
    """Per part name: its holes and its fastener axes, in world coordinates."""
    name, pid = args
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepGProp import BRepGProp_Face
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.gp import gp_Pnt, gp_Vec

    f = collect.BREP / (collect._key(name) + ".brep")
    if not f.exists():
        return name, None
    try:
        shp = cq.Shape.importBrep(str(f))
        solids = shp.Solids()
    except Exception:  # noqa: BLE001
        return name, None
    # vendor sub-bodies ("... [screws]") come with their item and are not checked as fasteners
    is_fast_part = bool(FASTENER.search(name)) and not NOT_FASTENER.search(name) and "[" not in name
    holes, fasts, boxes, pegs = [], [], [], []
    for j, s in enumerate(solids[:600]):
        bb = s.BoundingBox()
        boxes.append((bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax))
        cyls = []
        for fc in s.Faces():
            try:
                ad = BRepAdaptor_Surface(fc.wrapped)
                if ad.GetType() != GeomAbs_Cylinder:
                    continue
                cyl = ad.Cylinder()
                r = cyl.Radius()
                if r < 0.5 or r > 12:
                    continue
                ax = cyl.Axis()
                lo, dv = ax.Location(), ax.Direction()
                o = np.array([lo.X(), lo.Y(), lo.Z()])
                d = np.array([dv.X(), dv.Y(), dv.Z()])
                u0, u1 = ad.FirstUParameter(), ad.LastUParameter()
                v0, v1 = ad.FirstVParameter(), ad.LastVParameter()
                p, n = gp_Pnt(), gp_Vec()
                BRepGProp_Face(fc.wrapped).Normal((u0 + u1) / 2, (v0 + v1) / 2, p, n)
                pt = np.array([p.X(), p.Y(), p.Z()])
                w = pt - o
                radial = w - np.dot(w, d) * d
                concave = float(np.dot([n.X(), n.Y(), n.Z()], radial)) < 0
                # canonical axis: direction with a positive leading component, origin at the foot from 0
                if d[np.argmax(np.abs(d))] < 0:
                    d = -d
                t = np.dot(pt - o, d)
                foot = o - np.dot(o, d) * d
                t0 = float(np.dot(o, d) + min(np.dot((o + v0 * np.array([dv.X(), dv.Y(), dv.Z()])) - o, d), np.dot((o + v1 * np.array([dv.X(), dv.Y(), dv.Z()])) - o, d)))
                t1 = t0 + abs(v1 - v0)
                cyls.append(dict(r=r, d=d, foot=foot, t0=t0, t1=t1, span=abs(u1 - u0), concave=concave))
            except Exception:  # noqa: BLE001
                continue
        ext = sorted((bb.xlen, bb.ylen, bb.zlen), reverse=True)
        for c in cyls:
            if not c["concave"] and c["span"] >= 1.5 * math.pi * 0.999 and c["r"] <= 8.0:
                pegs.append(dict(j=j, r=c["r"], d=c["d"].tolist(), foot=c["foot"].tolist(), t0=c["t0"], t1=c["t1"]))
        if is_fast_part:
            convex = [c for c in cyls if not c["concave"]]
            corners = np.array([[x, y, z] for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)])
            if convex and ext[0] > 1.15 * ext[1]:
                # a whole screw, pin or rivet: the shank is the longest convex cylinder
                c = max(convex, key=lambda c: c["t1"] - c["t0"])
                proj = corners @ c["d"]
                fasts.append(dict(j=j, r=c["r"], d=c["d"].tolist(), foot=c["foot"].tolist(), t0=float(proj.min()),
                                  t1=float(proj.max()), cx=float(bb.center.x), cy=float(bb.center.y), cz=float(bb.center.z),
                                  len=float(ext[0]), head_only=False))
                continue
            if convex and ext[0] >= 4.0:
                # drawn as its head only: the head's outer cylinder gives the axis; the shank is taken as
                # the head's diameter / 1.85 and up to 30 mm either side of the head
                c = max(convex, key=lambda c: c["r"])
                proj = corners @ c["d"]
                fasts.append(dict(j=j, r=c["r"] / 1.85, d=c["d"].tolist(), foot=c["foot"].tolist(),
                                  t0=float(proj.min()) - 30.0, t1=float(proj.max()) + 30.0, cx=float(bb.center.x),
                                  cy=float(bb.center.y), cz=float(bb.center.z), len=float(ext[0]), head_only=True))
                continue
        # holes: group concave faces by axis and radius
        groups = []
        for c in cyls:
            if not c["concave"] or c["r"] < 0.75 or c["r"] > 7.0:
                continue
            for g in groups:
                if abs(g["r"] - c["r"]) < 0.05 and abs(abs(np.dot(g["d"], c["d"])) - 1) < 1e-4 and \
                        np.linalg.norm(np.cross(g["foot"] - c["foot"], g["d"])) < 0.05:
                    g["span"] += c["span"]
                    g["t0"], g["t1"] = min(g["t0"], c["t0"]), max(g["t1"], c["t1"])
                    break
            else:
                groups.append(dict(c))
        tslot_part = bool(TSLOT.search(name)) and not is_fast_part
        for g in groups:
            if tslot_part and g["t1"] - g["t0"] > 25.0:
                continue  # an extrusion profile's own bores, running along it
            if g["span"] >= 1.5 * math.pi * 0.999:
                holes.append(dict(j=j, r=g["r"], d=g["d"].tolist(), foot=g["foot"].tolist(), t0=g["t0"], t1=g["t1"]))
    return name, dict(pid=pid, fast_part=is_fast_part, holes=holes, fasts=fasts, boxes=boxes, pegs=pegs[:2000])


def main() -> None:
    rows = model.model_rows()
    cp = model.config_parts(rows)
    ft1 = cp["FT-1"]
    builds = defaultdict(set)
    for n, bs in ft1.items():
        for b in bs:
            builds[b].add(n)
    names = sorted(ft1)
    pid = {n: next(iter(ft1[n].values()))["pid"] for n in names}
    with Pool(4) as pool:
        res = dict(pool.map(analyse, [(n, pid[n]) for n in names], chunksize=4))
    hole_rows, fast_rows = {}, {}
    for n in names:
        a = res.get(n)
        if not a:
            continue
        for k, h in enumerate(a["holes"]):
            hole_rows[(n, k)] = dict(part=n, pid=a["pid"], hole=k, solid=h["j"], dia=round(2 * h["r"], 2),
                                     depth=round(h["t1"] - h["t0"], 2), axis=[round(x, 3) for x in h["d"]],
                                     at=[round(x, 1) for x in (np.array(h["foot"]) + np.array(h["d"]) * (h["t0"] + h["t1"]) / 2)],
                                     matched_by=set(), filled_by=set(), status="")
        for k, f in enumerate(a["fasts"]):
            fast_rows[(n, k)] = dict(part=n, pid=a["pid"], solid=f["j"], head_only=f["head_only"],
                                     dia=round(2 * f["r"], 2), length=round(f["len"], 1),
                                     axis=[round(x, 3) for x in f["d"]], at=[round(f["cx"], 1), round(f["cy"], 1), round(f["cz"], 1)],
                                     into=set(), tslot="", status="")
    for b in BUILDS:
        ns = [n for n in builds.get(b, ()) if res.get(n)]
        H = [(n, k, h) for n in ns for k, h in enumerate(res[n]["holes"])]
        if not H:
            continue
        hd = np.array([h["d"] for _, _, h in H])
        hf = np.array([h["foot"] for _, _, h in H])
        hr = np.array([h["r"] for _, _, h in H])
        ht0 = np.array([h["t0"] for _, _, h in H])
        ht1 = np.array([h["t1"] for _, _, h in H])
        # extrusion boxes for the T-slot test
        ext_boxes = [(n, np.array(bx)) for n in ns if TSLOT.search(n) and not res[n]["fast_part"] for bx in res[n]["boxes"]]
        for n in ns:
            for k, f in enumerate(res[n]["fasts"]):
                d = np.array(f["d"])
                ok = np.abs(hd @ d) > math.cos(math.radians(3))
                dist = np.linalg.norm(np.cross(hf - np.array(f["foot"]), d), axis=1)
                ok &= dist < np.maximum(0.5, 0.15 * f["r"])
                ok &= (hr > 0.6 * f["r"]) & (hr < f["r"] + 3.5)
                # overlap along the axis (hole t in its own canonical direction, same line up to sign)
                sgn = np.sign(hd @ d)
                a0 = np.where(sgn > 0, ht0, -ht1)
                a1 = np.where(sgn > 0, ht1, -ht0)
                ok &= (a0 < f["t1"] + 1.0) & (a1 > f["t0"] - 1.0)
                for i in np.nonzero(ok)[0]:
                    hn, hk, _ = H[i]
                    if hn == n:
                        continue
                    hole_rows[(hn, hk)]["matched_by"].add(n)
                    fast_rows[(n, k)]["into"].add(hn)
                if False:
                    pass
                if not fast_rows[(n, k)]["into"]:
                    tip = np.array(f["foot"]) + d * f["t0"], np.array(f["foot"]) + d * f["t1"]
                    for en, bx in ext_boxes:
                        if any(np.all(p >= bx[:3] - 0.5) and np.all(p <= bx[3:] + 0.5) for p in tip):
                            fast_rows[(n, k)]["tslot"] = en
                            break
    for b in BUILDS:
        ns = [n for n in builds.get(b, ()) if res.get(n)]
        P = [(n, g) for n in ns for g in res[n]["pegs"]]
        if not P:
            continue
        pd_ = np.array([g["d"] for _, g in P])
        pf = np.array([g["foot"] for _, g in P])
        pr = np.array([g["r"] for _, g in P])
        p0 = np.array([g["t0"] for _, g in P])
        p1 = np.array([g["t1"] for _, g in P])
        pn = [n for n, _ in P]
        for n in ns:
            for k, h in enumerate(res[n]["holes"]):
                row = hole_rows[(n, k)]
                if row["matched_by"]:
                    continue
                d = np.array(h["d"])
                ok = np.abs(pd_ @ d) > math.cos(math.radians(3))
                ok &= np.linalg.norm(np.cross(pf - np.array(h["foot"]), d), axis=1) < np.maximum(0.5, 0.15 * h["r"])
                ok &= (pr >= 0.45 * h["r"]) & (pr <= h["r"] + 0.3)
                sgn = np.sign(pd_ @ d)
                a0 = np.where(sgn > 0, p0, -p1)
                a1 = np.where(sgn > 0, p1, -p0)
                ok &= (a0 < h["t1"] + 0.5) & (a1 > h["t0"] - 0.5)
                for i in np.nonzero(ok)[0]:
                    if pn[i] != n:
                        row["filled_by"].add(pn[i])
    for h in hole_rows.values():
        if h["matched_by"]:
            h["status"] = "fastened"
        elif h["filled_by"]:
            h["status"] = "filled"
        else:
            h["status"] = "empty"
    for f in fast_rows.values():
        f["status"] = "in a hole" if f["into"] else ("T-slot" if f["tslot"] else "no hole")
    pcs = model.parts_csv()
    for path, data, extra in ((model.OUT / "holes-geometric.csv", hole_rows, ("matched_by", "filled_by")),
                              (model.OUT / "fasteners-geometric.csv", fast_rows, ("into",))):
        data = sorted(data.values(), key=lambda r: (r["status"], r["pid"], r["part"]))
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]) if data else ["part"])
            w.writeheader()
            for r in data:
                r = dict(r)
                for k in extra:
                    r[k] = " || ".join(sorted(r[k]))[:300]
                w.writerow(r)
    made = lambda p: p.startswith("MK-") or p in ("B2", "B5", "B9", "B4", "H2c", "G10")  # noqa: E731
    summ = {
        "holes": len(hole_rows), "holes_fastened": sum(1 for h in hole_rows.values() if h["matched_by"]),
        "holes_filled_by_other_parts": sum(1 for h in hole_rows.values() if h["status"] == "filled"),
        "holes_empty": sum(1 for h in hole_rows.values() if h["status"] == "empty"),
        "holes_empty_in_made_parts": sum(1 for h in hole_rows.values() if h["status"] == "empty" and made(h["pid"])),
        "fasteners": len(fast_rows), "fasteners_in_a_hole": sum(1 for f in fast_rows.values() if f["into"]),
        "fasteners_tslot": sum(1 for f in fast_rows.values() if not f["into"] and f["tslot"]),
        "fasteners_no_hole": sum(1 for f in fast_rows.values() if not f["into"] and not f["tslot"]),
    }
    byp = defaultdict(lambda: [0, 0])
    for h in hole_rows.values():
        byp[h["pid"]][0] += 1
        byp[h["pid"]][1] += 1 if h["status"] == "empty" else 0
    summ["holes_by_pid"] = {p: {"holes": v[0], "empty": v[1]} for p, v in sorted(byp.items())}
    (model.OUT / "holes-summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "holes_by_pid"}, indent=1))


if __name__ == "__main__":
    main()
