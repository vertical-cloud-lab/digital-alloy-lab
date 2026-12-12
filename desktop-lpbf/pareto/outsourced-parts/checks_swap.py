"""ft_checks.py's interference and beam checks with the simplified pieces swapped in (issue 391).

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn
with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and
an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60
instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about
its own axis (holes kept), for the states that carry the Ø40 bed.

    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py <lane>     # lane: ft0 | ft1 | d40, one per process
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py merge      # -> out/checks/checks_swap.json and .md

The gusset lanes (g-s1, g-s2, g-ft0, g-ft1) check MK-09g cut from 3/8 in. plate at OSH Cut (oshcut_more.py): the two
trapezoid gussets over the input stack (y -100.6 and -15) drawn 8.0 thick become 9.525, 0.7625 more on each face.
`g-near` measures each one's nearest parts, as drawn and cut, centered and grown to one side only
(-> out/checks/gusset_clearance.json). The hold-down lanes (h-ft1, h-ft1v) put MK-15d in as quoted at OSH Cut: bent
from 0.080 in. sheet at OSH Cut's inside radius on the model's mold lines, for mon_parts' square-cornered 2.0 boxes.

Each lane is ft_checks.py's own state run (interference with OpenCascade's exact booleans, the scanned-beam cone, the
gas and vacuum lines, the fiber route), the same calls as fast-track/cad/out/checks.json's run r3; the sweeps, door,
camera and gas tables (ft_checks.py's tail) are not re-run: none of them involves the substrate's rim.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1] / "fast-track" / "cad"
OUTC = HERE / "out" / "checks"
D_NEW = 39.60
LANES = {"ft0": ("FT-0", "FT-0"), "ft1": ("FT-1", "FT-1"), "d40": ("FT-1", "FT-1 (bed d40)")}
G_LANES = {"g-s1": ("S1", "S1"), "g-s2": ("S2", "S2"), "g-ft0": ("FT-0", "FT-0"), "g-ft1": ("FT-1", "FT-1")}
G_Y = (-100.6, -15.0)      # ft_model P["head_gussets_y_g2"]: the two trapezoids (MK-09g); the one at y 22 is MK-09e
G_T_DRAWN, G_T_NEW = 8.0, 25.4 * 3 / 8
H_LANES = {"h-ft1": ("FT-1", "FT-1"), "h-ft1v": ("FT-1V", "FT-1V")}   # MK-15d as quoted at OSH Cut (oshcut_more.py)


def install(M, log):
    import cadquery as cq
    orig = M.build

    def build(*a, **k):
        parts = orig(*a, **k)
        for p in parts:
            if getattr(p, "pid", None) == "MK-05":
                bb = p.shape.BoundingBox()
                cx, cy = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2
                d_old = max(bb.xmax - bb.xmin, bb.ymax - bb.ymin)
                cut = cq.Solid.makeCylinder(D_NEW / 2, bb.zmax - bb.zmin + 2.0, cq.Vector(cx, cy, bb.zmin - 1.0))
                v0 = p.shape.Volume()
                p.shape = p.shape.intersect(cut)
                log.append(dict(state=a[0] if a else k.get("state"), bed=k.get("bed"), name=p.name,
                                d_old=round(d_old, 3), d_new=D_NEW, vol_old=round(v0, 1),
                                vol_new=round(p.shape.Volume(), 1)))
        return parts
    M.build = build


def install_gussets(M, log):
    """MK-09g at 9.525 instead of the model's 8.0: each trapezoid solid becomes the union of itself moved +-0.7625 in y
    (its section is constant along y, so the union is the same trapezoid, 9.525 thick)"""
    import cadquery as cq
    orig = M.build
    dy = (G_T_NEW - G_T_DRAWN) / 2

    def build(*a, **k):
        parts = orig(*a, **k)
        for p in parts:
            if getattr(p, "pid", None) == "MK-09" and p.name.startswith("Head-plate gussets"):
                out, n = [], 0
                for so in p.shape.Solids():
                    bb = so.BoundingBox()
                    yc = (bb.ymin + bb.ymax) / 2
                    if any(abs(yc - y) < 0.5 for y in G_Y) and abs((bb.ymax - bb.ymin) - G_T_DRAWN) < 0.01:
                        thick = so.translate(cq.Vector(0, dy, 0)).fuse(so.translate(cq.Vector(0, -dy, 0))).clean()
                        log.append(dict(state=a[0] if a else k.get("state"), name=p.name, y=round(yc, 2),
                                        t_old=round(bb.ymax - bb.ymin, 3),
                                        t_new=round(thick.BoundingBox().ymax - thick.BoundingBox().ymin, 3),
                                        vol_old=round(so.Volume(), 1), vol_new=round(thick.Volume(), 1)))
                        out.append(thick)
                        n += 1
                    else:
                        out.append(so)
                if n:
                    p.shape = cq.Compound.makeCompound(out)
        return parts
    M.build = build


def install_holddown(M, log):
    """MK-15d as quoted: the bridge bent from 0.080 in. sheet at OSH Cut's inside radius on the model's mold lines
    (oshcut_more._bridge), with the model's M4 thumbscrew and M3 head kept, in place of mon_parts.ae_hold_down's
    square-cornered 2.0 mm boxes"""
    import cadquery as cq
    sys.path.insert(0, str(HERE))
    import oshcut_more as OM
    MOP = M.MOP
    orig = MOP.ae_hold_down

    def ae_hold_down(y_top):
        ae = MOP.AE
        hb = ae["h"] + 1.0
        y0, y1 = ae["d"] / 2 + 0.5, y_top - 0.5
        bent = OM._bridge(0.080 * 25.4, OM.R_OSH_5052_080, y0, y1, hb + 2.0, -6.0,
                          [("tab", y0 + 3.2, 3.4), ("down", 0.0, 4.5)])
        screw = MOP._zc(2.0, ae["h"], hb + 8.0)
        m3 = MOP._zc(2.75, 2.0, 4.6, 0.0, y0 + 3.2)
        shape = MOP._fuse([bent, screw, m3])
        model = orig(y_top)
        log.append(dict(state="?", name="MK-15d", y_top=round(y_top, 3), vol_model=round(model.Volume(), 1),
                        vol_quoted=round(shape.Volume(), 1), outside_model_mm3=round(shape.cut(model).Volume(), 2)))
        return shape
    MOP.ae_hold_down = ae_hold_down


def lane(name):
    st, key = (LANES.get(name) or G_LANES.get(name) or H_LANES[name])
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    log = []
    (install_gussets if name in G_LANES else install_holddown if name in H_LANES else install)(M, log)
    OUTC.mkdir(parents=True, exist_ok=True)
    C.OUT = OUTC
    C.PARTIAL = f"checks-{name}.json"
    os.environ["FT_CHECKS_KEYS"] = key
    sys.argv = [sys.argv[0], st]
    t0 = time.time()
    C.main()
    p = OUTC / C.PARTIAL
    res = json.loads(p.read_text())
    seen = {}
    for e in log:
        seen.setdefault((e["state"], e.get("bed"), e["name"], e.get("y")), e)
    res["swap_log"] = list(seen.values())
    res["lane"], res["key"], res["wall_s"] = name, key, round(time.time() - t0)
    p.write_text(json.dumps(res, indent=1, default=str))
    print(f"{name}: {key} done in {time.time() - t0:.0f} s; pieces swapped: {len(seen)}")


def gusset_near(states=("S1", "S2", "FT-0", "FT-1"), reach=10.0):
    """the nearest parts to each MK-09g trapezoid, as drawn (8.0) and as cut (9.525): exact distances (OpenCascade's
    BRepExtrema through cadquery's Shape.distance) to every other part whose box comes within `reach` mm"""
    import cadquery as cq
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    dy = (G_T_NEW - G_T_DRAWN) / 2
    out = {}
    for st in states:
        parts = M.build(st)
        g = next(p for p in parts if getattr(p, "pid", None) == "MK-09" and p.name.startswith("Head-plate gussets"))
        rows = []
        for so in g.shape.Solids():
            bb = so.BoundingBox()
            yc = (bb.ymin + bb.ymax) / 2
            if not any(abs(yc - y) < 0.5 for y in G_Y):
                continue
            thick = so.translate(cq.Vector(0, dy, 0)).fuse(so.translate(cq.Vector(0, -dy, 0))).clean()
            # one-sided: the drawn face on one side stays put, all 1.525 goes to the other (the M5 edge holes drilled
            # 0.76 off the plate's mid-plane, so the bolts in MK-09's plates don't move)
            plus = so.fuse(so.translate(cq.Vector(0, 2 * dy, 0))).clean()      # grows toward +y
            minus = so.fuse(so.translate(cq.Vector(0, -2 * dy, 0))).clean()    # grows toward -y
            tb = thick.BoundingBox()
            near = []
            for p in parts:
                if p is g:
                    continue
                ob = p.shape.BoundingBox()
                gap_box = max(ob.xmin - tb.xmax, tb.xmin - ob.xmax, ob.ymin - tb.ymax, tb.ymin - ob.ymax,
                              ob.zmin - tb.zmax, tb.zmin - ob.zmax)
                if gap_box > reach:
                    continue
                d0, d1 = so.distance(p.shape), thick.distance(p.shape)
                near.append(dict(part=p.name, pid=getattr(p, "pid", ""), drawn_mm=round(d0, 3), cut_mm=round(d1, 3),
                                 cut_grow_plus_y_mm=round(plus.distance(p.shape), 3),
                                 cut_grow_minus_y_mm=round(minus.distance(p.shape), 3)))
            near.sort(key=lambda e: e["cut_mm"])
            rows.append(dict(y=round(yc, 1), nearest=near[:6]))
        out[st] = rows
        for r in rows:
            print(st, r["y"], [(e["part"][:44], e["drawn_mm"], e["cut_mm"], e["cut_grow_plus_y_mm"],
                                e["cut_grow_minus_y_mm"]) for e in r["nearest"][:5]], flush=True)
    OUTC.mkdir(parents=True, exist_ok=True)
    (OUTC / "gusset_clearance.json").write_text(json.dumps(dict(
        note=gusset_near.__doc__.replace("\n", " "), t_drawn=G_T_DRAWN, t_cut=round(G_T_NEW, 3), states=out), indent=1))


def merge():
    base = json.loads((CAD / "out" / "checks.json").read_text())
    out = dict(note=__doc__.split("\n\n")[1].replace("\n", " "), d_new_mm=D_NEW, lanes={})
    md = ["# ft_checks with the simplified pieces swapped in (issue 391)", "",
          out["note"], "",
          "| state | parts | MK-05 parts swapped | clashes | designed contacts | beam hits | nearest to the beam "
          "| as drawn (r3): clashes, beam hits |", "|---|---|---|---|---|---|---|---|"]
    for name, (st, key) in LANES.items():
        p = OUTC / f"checks-{name}.json"
        if not p.exists():
            md.append(f"| {key} | not run | | | | | | |")
            continue
        r = json.loads(p.read_text())
        s = r["states"][key]
        b = base["states"].get(key, {})
        near = "; ".join(f"{n.get('part', n.get('name', '?'))[:40]} {n.get('clearance_mm', n.get('d_mm', '?'))}"
                         for n in (s.get("beam_nearest") or [])[:2]) if s.get("beam_nearest") else ""
        out["lanes"][name] = dict(key=key, n_parts=s["n_parts"], clashes=s["clashes"], n_contacts=len(s["contacts"]),
                                  beam_hits=s["beam_hits"], beam_nearest=s.get("beam_nearest"),
                                  swapped=r.get("swap_log"), runtime_s=r.get("runtime_s"),
                                  as_drawn=dict(clashes=len(b.get("clashes", [])), beam_hits=len(b.get("beam_hits", [])),
                                                n_contacts=len(b.get("contacts", []))))
        md.append(f"| {key} | {s['n_parts']} | {len(r.get('swap_log') or [])} | {len(s['clashes'])} | "
                  f"{len(s['contacts'])} | {len(s['beam_hits'])} | {near} | {len(b.get('clashes', []))}, "
                  f"{len(b.get('beam_hits', []))} |")
    md += ["", "## MK-09g cut from 3/8 in. plate (OSH Cut): the two trapezoid gussets 9.525 thick instead of 8.0", "",
           "| state | parts | gussets thickened | clashes | designed contacts | beam hits | contacts with a gusset |",
           "|---|---|---|---|---|---|---|"]
    out["gusset_lanes"] = {}
    for name, (st, key) in G_LANES.items():
        p = OUTC / f"checks-{name}.json"
        if not p.exists():
            md.append(f"| {key} | not run | | | | | |")
            continue
        r = json.loads(p.read_text())
        s = r["states"][key]
        gc = [c for c in s["contacts"] if "gusset" in json.dumps(c).lower()]
        out["gusset_lanes"][name] = dict(key=key, n_parts=s["n_parts"], clashes=s["clashes"],
                                         n_contacts=len(s["contacts"]), gusset_contacts=gc, beam_hits=s["beam_hits"],
                                         swapped=r.get("swap_log"), runtime_s=r.get("runtime_s"))
        md.append(f"| {key} | {s['n_parts']} | {len(r.get('swap_log') or [])} | {len(s['clashes'])} | "
                  f"{len(s['contacts'])} | {len(s['beam_hits'])} | {len(gc)} |")
    md += ["", "## MK-15d as quoted at OSH Cut: bent 0.080 in. sheet on the model's mold lines", "",
           "| state | parts | clashes | designed contacts | beam hits | quoted part outside the model's |",
           "|---|---|---|---|---|---|"]
    out["holddown_lanes"] = {}
    for name, (st, key) in H_LANES.items():
        p = OUTC / f"checks-{name}.json"
        if not p.exists():
            md.append(f"| {key} | not run | | | | |")
            continue
        r = json.loads(p.read_text())
        s = r["states"][key]
        sw = (r.get("swap_log") or [{}])[0]
        out["holddown_lanes"][name] = dict(key=key, n_parts=s["n_parts"], clashes=s["clashes"],
                                           n_contacts=len(s["contacts"]), beam_hits=s["beam_hits"],
                                           swapped=r.get("swap_log"), runtime_s=r.get("runtime_s"))
        md.append(f"| {key} | {s['n_parts']} | {len(s['clashes'])} | {len(s['contacts'])} | {len(s['beam_hits'])} | "
                  f"{sw.get('outside_model_mm3', '?')} mm3 of {sw.get('vol_quoted', '?')} |")
    gn = OUTC / "gusset_clearance.json"
    if gn.exists():
        g = json.loads(gn.read_text())
        out["gusset_clearance"] = g
        md += ["", "Nearest parts to each trapezoid gusset that it doesn't bolt to (`g-near`, exact distances; the same in "
               "S1, S2, FT-0 and FT-1). \"Cut, one side\" keeps the drawn face next to the nearest part where it is "
               "and puts all 1.525 mm on the other face, with the M5 edge holes drilled 4.0 mm from the kept face "
               "instead of on the plate's mid-plane:", "",
               "| gusset at y | nearest part | drawn, 8.0 thick | cut, centered | cut, one side | grown toward |",
               "|---|---|---:|---:|---:|---|"]
        for r in g["states"]["FT-1"]:
            for e in [e for e in r["nearest"] if e["drawn_mm"] > 0][:2]:
                plus, minus = e["cut_grow_plus_y_mm"], e["cut_grow_minus_y_mm"]
                ok_plus = min(x["cut_grow_plus_y_mm"] for x in r["nearest"] if x["drawn_mm"] > 0)
                ok_minus = min(x["cut_grow_minus_y_mm"] for x in r["nearest"] if x["drawn_mm"] > 0)
                side, val = ("+y", plus) if ok_plus >= ok_minus else ("-y", minus)
                md.append(f"| {r['y']} | {e['part'][:60]} | {e['drawn_mm']:.2f} | {e['cut_mm']:.2f} | {val:.2f} | "
                          f"{side} |")
    (OUTC / "checks_swap.json").write_text(json.dumps(out, indent=1, default=str))
    (OUTC / "checks_swap.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg in LANES or arg in G_LANES or arg in H_LANES:
        lane(arg)
    elif arg == "g-near":
        gusset_near()
    elif arg == "merge":
        merge()
    else:
        sys.exit(__doc__)
