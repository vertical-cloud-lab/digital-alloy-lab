"""ft_checks.py's interference and beam checks with the simplified pieces swapped in (issue 391).

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn
with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and
an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60
instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about
its own axis (holes kept), for the states that carry the Ø40 bed.

    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py <lane>     # lane: ft0 | ft1 | d40 | g-* | h-* | c-ft1v,
                                                                           # one per process
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py s-g|s-c    # sight lines, as drawn and swapped
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py r-ft1|r-ft1v[-drawn]   # recoater and piston sweeps
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py r-key      # FT-1V's gaps the swap could close
    python desktop-lpbf/pareto/outsourced-parts/checks_swap.py merge      # -> out/checks/checks_swap.json and .md

The gusset lanes (g-s1, g-s2, g-ft0, g-ft1) check MK-09g cut from 3/8 in. plate at OSH Cut (oshcut_more.py): the two
trapezoid gussets over the input stack (y -100.6 and -15) drawn 8.0 thick become 9.525, 0.7625 more on each face.
`g-near` measures each one's nearest parts, as drawn and cut, centered and grown to one side only
(-> out/checks/gusset_clearance.json). The hold-down lanes (h-ft1, h-ft1v) put MK-15d in as quoted at OSH Cut: bent
from 0.080 in. sheet at OSH Cut's inside radius on the model's mold lines, for mon_parts' square-cornered 2.0 boxes.
The cube lane (c-ft1v) puts in oshcut_cube.py's pieces: flat_b's bent MK-08e (picked for FT-1; the cube shares it) with
the flat MK-08f arm, and the bent MK-12b shield. It then sweeps the bracket and arm over the X-LSM100B's travel, with
these pieces and as drawn (ft_checks.py's own recoater sweep, which moves every recoater part, is lane r-ft1v).

Each lane is ft_checks.py's own state run (interference with OpenCascade's exact booleans, the scanned-beam cone, the
gas and vacuum lines, the fiber route), the same calls as fast-track/cad/out/checks.json's run r3. Two parts of
ft_checks.py's tail are re-run, each as drawn and swapped. Its sight lines (`s-g`, `s-c`): the share of the plate the
layer camera sees and each light reaches, with the gussets (grown 1.525 on both faces), MK-15d as quoted and the
cube's pieces swapped in. Its recoater and piston sweeps for FT-1 and FT-1V (`r-ft1`, `r-ft1v`; `-drawn` for as
drawn): the exact-boolean recoater sweep with its smallest gaps, the piston checks at the stroke's ends and the
python-fcl sweeps, with MK-05-S, MK-15d as quoted (it rides the piston on the rod-end block) and, in FT-1V, the cube's
pieces. Those lanes are slow (over 40 min each on a 4-core runner); `r-key` is the short form for FT-1V with every
swap (11 min): each recoater part against the swapped shield, MK-15d and the substrate at three hopper positions, and
MK-15d and the substrate against every static part at the stroke's ends. The rest of the tail (the door, tube removal,
the bed swaps, the camera and gas tables) is not re-run.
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
C_LANES = {"c-ft1v": ("FT-1V", "FT-1V")}   # the cube's flat pieces (oshcut_cube.py) with the bent MK-08e
S_LANES = {"s-g": ("FT-0", "FT-1"), "s-c": ("FT-1V",)}   # sight lines (ft_checks' tail), as drawn and swapped
R_LANES = {"r-ft1": "FT-1", "r-ft1v": "FT-1V"}   # the tail's recoater and piston sweeps; "<lane>-drawn" as drawn
G_T_ENVELOPE = G_T_DRAWN + 2 * 1.525      # 1.525 more on both faces: covers the cut plate drilled toward either face
CUBE_ARM = "Carriage bracket and arm (MK-08)"
CUBE_SHIELD = "Stage shield (MK-12)"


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


def cube_shapes():
    """oshcut_cube.py's pieces in their part frames: the bent MK-08e at the cube's X-LSM100B (flat_b.bracket_flat:
    x about the hopper, y world, z from the powder plane), the flat MK-08f arm (z 0 = its underside) and the bent
    MK-12b (z 0 = the deck's top)"""
    sys.path.insert(0, str(HERE))
    import oshcut_cube as OC
    return OC.mk08e_cube().solid(), OC.mk08f_flat()[0].solid(), OC.mk12b_layer().bent, OC.P["hopper"][2]


def _outside(new, model):
    """volume of `new` outside `model`, each compound fused first (a cut by a compound of two solids came back
    almost whole)"""
    from functools import reduce
    fuse = lambda sh: reduce(lambda a, b: a.fuse(b), sh.Solids()).clean()        # noqa: E731
    return sum(so.cut(fuse(model)).Volume() for so in new.Solids())


def install_cube(M, log):
    """FT-1V with oshcut_cube.py's pieces in place of ft_model's 'Carriage bracket and arm (MK-08)' (the bent MK-08e,
    picked for FT-1 and shared with the cube, and the flat MK-08f) and 'Stage shield (MK-12)' (the bent MK-12b). The flat
    deck MK-01c-F is the machined deck less 0.475 off its top, inside the machined one, so it is not swapped"""
    import cadquery as cq
    br, arm, sh, hh = cube_shapes()
    orig = M.build_as_drawn = M.build

    def build(*a, **k):
        parts = orig(*a, **k)
        st = a[0] if a else k.get("state")
        if st != "FT-1V":
            return parts
        hop = next((p for p in parts if getattr(p, "pid", None) == "MK-08" and p.name.startswith("Hopper")), None)
        for p in parts:
            if p.name == CUBE_ARM and hop is not None:
                hb, bb = hop.shape.BoundingBox(), p.shape.BoundingBox()
                xc, zpp = (hb.xmin + hb.xmax) / 2, bb.zmax - hh       # the machined arm's top is hh over the powder plane
                new = cq.Compound.makeCompound([br.translate(cq.Vector(xc, 0, zpp)),
                                                arm.translate(cq.Vector(xc, 0, zpp + hh - 8.0))])
                log.append(dict(state=st, name=p.name, y=None, xc=round(xc, 2), z_powder_plane=round(zpp, 2),
                                vol_model=round(p.shape.Volume(), 1), vol_flat=round(new.Volume(), 1),
                                outside_model_mm3=round(_outside(new, p.shape), 1)))
                p.shape = new
            elif p.name == CUBE_SHIELD:
                z0 = p.shape.BoundingBox().zmin
                new = sh.translate(cq.Vector(0, 0, z0))
                log.append(dict(state=st, name=p.name, y=None, z_deck_top=round(z0, 2),
                                vol_model=round(p.shape.Volume(), 1), vol_flat=round(new.Volume(), 1),
                                outside_model_mm3=round(_outside(new, p.shape), 1)))
                p.shape = new
        return parts
    M.build = build


def cube_sweep(M, C, n=13, pad=15.0):
    """the recoater sweep for the swapped bracket and arm only: the stage carries them over its full travel (the
    mover translated along x from the nominal build), exact common volume and distance to every static part near them"""
    st = "FT-1V"
    rc = M.rc_of(st)
    half = rc["travel"] / 2
    parts = M.build(st, hx=rc["x0"])
    mover = next(p for p in parts if p.name == CUBE_ARM)
    statics = [p for p in parts if p.group != "recoater"]
    clashes, gaps = [], {}
    for k in range(n):
        hx = rc["x0"] - half + 2 * half * k / (n - 1)
        m = mover.shape.translate(__import__("cadquery").Vector(hx - rc["x0"], 0, 0))
        mbb = m.BoundingBox()
        for s in statics:
            if not C.bb_overlap(mbb, s.shape.BoundingBox(), pad=pad) or C.joint(mover.name, s.name):
                continue
            v = C.common_volume(m, s.shape)
            if v > C.VOL_TOL:
                clashes.append(dict(hx=round(hx, 1), part=s.name, volume_mm3=round(v, 2)))
                continue
            dd = m.distance(s.shape)
            if s.name not in gaps or dd < gaps[s.name][0]:
                gaps[s.name] = (dd, hx)
    rows = sorted((dict(part=a, min_gap_mm=round(g, 2), at_hx=round(x, 1)) for a, (g, x) in gaps.items()),
                  key=lambda r: r["min_gap_mm"])
    return dict(n=n, travel=(round(rc["x0"] - half, 1), round(rc["x0"] + half, 1)), clashes=clashes, gaps=rows[:10])


def lane(name):
    st, key = (LANES.get(name) or G_LANES.get(name) or H_LANES.get(name) or C_LANES[name])
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    log = []
    (install_gussets if name in G_LANES else install_holddown if name in H_LANES else
     install_cube if name in C_LANES else install)(M, log)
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
    if name in C_LANES:                       # the swapped bracket and arm over the stage's travel, then as drawn
        res["cube_sweep"] = cube_sweep(M, C)
        swapped, M.build = M.build, M.build_as_drawn
        res["cube_sweep_as_drawn"] = cube_sweep(M, C)
        M.build = swapped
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
    md += ["", "## The cube's flat pieces (oshcut_cube.py) with the bent MK-08e, FT-1V", "",
           "| state | parts | clashes | designed contacts | beam hits | swapped: volume outside the model's |",
           "|---|---|---|---|---|---|"]
    out["cube_lanes"] = {}
    for name, (st, key) in C_LANES.items():
        p = OUTC / f"checks-{name}.json"
        if not p.exists():
            md.append(f"| {key} | not run | | | | |")
            continue
        r = json.loads(p.read_text())
        s = r["states"][key]
        sw = "; ".join(f"{e['name']}: {e.get('outside_model_mm3', '?')} mm3 of {e.get('vol_flat', '?')}"
                       for e in r.get("swap_log") or [])
        out["cube_lanes"][name] = dict(key=key, n_parts=s["n_parts"], clashes=s["clashes"],
                                       n_contacts=len(s["contacts"]), beam_hits=s["beam_hits"],
                                       swapped=r.get("swap_log"), sweep=r.get("cube_sweep"),
                                       sweep_as_drawn=r.get("cube_sweep_as_drawn"), runtime_s=r.get("runtime_s"))
        md.append(f"| {key} | {s['n_parts']} | {len(s['clashes'])} | {len(s['contacts'])} | {len(s['beam_hits'])} | "
                  f"{sw} |")
        cs, c0 = r.get("cube_sweep"), r.get("cube_sweep_as_drawn")
        if cs:
            md += ["", f"The bracket and arm swept over the X-LSM100B's travel (x {cs['travel'][0]} to {cs['travel'][1]}, "
                       f"{cs['n']} positions): {len(cs['clashes'])} clashes with the flat pieces, "
                       f"{len(c0['clashes']) if c0 else '?'} as drawn. Smallest gaps:", "",
                   "| static part | flat pieces: gap (mm) | at x | as drawn: gap (mm) | at x |", "|---|---:|---:|---:|---:|"]
            d0 = {g["part"]: g for g in (c0 or {}).get("gaps", [])}
            for g in cs["gaps"][:6]:
                g0 = d0.get(g["part"], {})
                md.append(f"| {g['part'][:70]} | {g['min_gap_mm']} | {g['at_hx']} | {g0.get('min_gap_mm', '')} | "
                          f"{g0.get('at_hx', '')} |")
    out["sight_lanes"] = {}
    rows = []
    for name, states in S_LANES.items():
        p = OUTC / f"sight-{name}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        out["sight_lanes"][name] = r
        for st in states:
            for park, d in r["as_drawn"][st].items():
                s = r["swapped"][st].get(park, {})
                for k, v in d.items():
                    rows.append(f"| {st} | {park} | {k.replace('_pct', '').replace('_', ' ')} | {v} | {s.get(k, '?')} |")
    if rows:
        md += ["", "## Sight lines: what share of the plate the layer camera sees and each light reaches (`s-g`, `s-c`)",
               "", "ft_checks.py's `sight_lines` (from its tail), run in one process as drawn and then swapped. `s-g`: "
               f"FT-0 and FT-1 with the two MK-09g gussets {G_T_ENVELOPE:.3f} thick (1.525 on both faces: the cut plate "
               "drilled toward either face) and MK-15d as quoted. `s-c`: FT-1V with the cube's flat pieces and the bent "
               "MK-08e. The substrate is left out of the scene in ft_checks itself, so MK-05-S can't change these.", "",
               "| state | hopper | seen by | as drawn (%) | swapped (%) |", "|---|---|---|---:|---:|"] + rows
    out["sweep_lanes"] = {}
    srows, grows = [], []
    base = json.loads((CAD / "out" / "checks.json").read_text())["states"]     # run r3, as drawn
    for name, st in R_LANES.items():
        p1, p0 = OUTC / f"sweeps-{name}.json", OUTC / f"sweeps-{name}-drawn.json"
        if not p1.exists():
            continue
        r1 = json.loads(p1.read_text())
        if p0.exists():
            r0, lab0 = json.loads(p0.read_text()), "as drawn"
        else:
            r0 = {k: base[st][k] for k in ("recoater_clashes", "recoater_gaps", "piston", "mesh")}
            lab0 = "as drawn (checks.json r3)"
        out["sweep_lanes"][name] = dict(swapped=r1, as_drawn=r0, as_drawn_from=lab0)
        for lab, r in ((lab0, r0), ("swapped", r1)):
            pis = r["piston"]
            top, bot = pis.get("pz=+5", {}), pis.get("pz=-15", {})
            n_pc = len(bot.get("clashes", [])) + len(top.get("clashes", []))
            mr, mp = r["mesh"]["recoater"], r["mesh"]["piston"]
            srows.append(f"| {st} | {lab} | {len(r['recoater_clashes'])} | {mr['n_contacts']} in {mr['poses']} poses | "
                         f"{n_pc} | {mp['n_contacts']} in {mp['poses']} poses | "
                         f"{top.get('block_top_below_gland_mm', '?')} | {bot.get('plate_bottom_above_deck_mm', '?')} | "
                         f"{bot.get('rope_inside_bore', '?')} and {top.get('rope_inside_bore', '?')} |")
        d0 = {(g["mover"], g["part"]): g for g in r0["recoater_gaps"]}
        for g in r1["recoater_gaps"][:6]:
            g0 = d0.get((g["mover"], g["part"]), {})
            grows.append(f"| {st} | {g['mover'][:48]} | {g['part'][:48]} | {g0.get('min_gap_mm', '')} | "
                         f"{g0.get('at_hx', '')} | {g['min_gap_mm']} | {g['at_hx']} |")
        n0 = {(g["mover"], g["part"]): g for g in r0["mesh"]["piston"]["nearest"]}
        for g in r1["mesh"]["piston"]["nearest"][:3]:
            g0 = n0.get((g["mover"], g["part"]), {})
            grows.append(f"| {st}, piston (fcl) | {g['mover'][:48]} | {g['part'][:48]} | {g0.get('min_dist_mm', '')} | "
                         f"{g0.get('at', '')} | {g['min_dist_mm']} | {g['at']} |")
    if srows:
        md += ["", "## The recoater and piston sweeps (`r-ft1`, `r-ft1v`, each also `-drawn`)", "",
               "ft_checks.py's own `recoater_sweep` (exact booleans at 13 hopper positions over the stage's travel), "
               "`piston_checks` (the stroke's ends) and `mesh_sweeps` (python-fcl: the recoater in 2.5 mm steps, its "
               "flexible rolling loop left out as ft_checks does, and the piston in 1 mm steps), run as drawn and with "
               "MK-05-S, MK-15d as quoted and, in FT-1V, the cube's flat pieces with the bent MK-08e swapped in.", "",
               "| state | run | recoater clashes | fcl recoater contacts | piston clashes | fcl piston contacts "
               "| block top under the gland at the top (mm) | plate bottom over the deck at the bottom (mm) "
               "| rope in the bore |", "|---|---|---:|---:|---:|---:|---:|---:|---|"] + srows
        md += ["", "Smallest gaps, swapped against as drawn (the recoater's from the 13-position boolean sweep, at the "
               "hopper's x; the piston's from fcl, at its z offset):", "",
               "| state | mover | part | as drawn (mm) | at | swapped (mm) | at |",
               "|---|---|---|---:|---:|---:|---:|"] + grows
    kp = OUTC / "key-gaps.json"
    if kp.exists():
        k = json.loads(kp.read_text())
        out["key_gaps"] = k
        g0 = [g for g in base["FT-1V"]["recoater_gaps"] if g["part"] == CUBE_SHIELD and "rolling loop" in g["mover"]]
        md += ["", "## FT-1V's key gaps with every swap (`r-key`)", "",
               "FT-1V with MK-05-S, MK-15d as quoted and the cube's flat pieces with the bent MK-08e: every recoater "
               "part against the bent MK-12b, MK-15d and the substrate with the hopper at the stage's travel ends and "
               "the sweep's second position, then MK-15d and the substrate against every static part at the piston "
               "stroke's ends (exact booleans and distances). As drawn, ft_checks' own recoater sweep (checks.json r3) "
               "puts the vibration motor cable's rolling loop "
               + (f"{g0[0]['min_gap_mm']} mm from the machined shield at x {g0[0]['at_hx']}" if g0 else "(not listed)")
               + ". The names are the model's; the shapes are the swapped ones (the substrate is MK-05-S, Ø39.60).", "",
               "| sweep | at | mover | part | common volume (mm3) | gap (mm) |", "|---|---|---|---|---:|---:|"]
        for kk in ("recoater", "piston"):
            for r in k[kk][:6]:
                md.append(f"| {kk} | {r['at']} | {r['mover'][:60]} | {r['part'][:60]} | {r['volume_mm3']} | "
                          f"{r['gap_mm']} |")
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


def sight(name):
    """ft_checks.py's sight lines (the share of the plate the layer camera sees and each light reaches, with the hopper
    at both parks), as drawn and then swapped, in one process. `s-g`: FT-0 and FT-1 with the MK-09g gussets grown
    1.525 on both faces (the envelope of the cut plate drilled toward either face) and MK-15d as quoted; `s-c`: FT-1V
    with the cube's pieces (install_cube) -> out/checks/sight-<lane>.json"""
    global G_T_NEW
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    t0 = time.time()
    states, log = S_LANES[name], []
    res = dict(lane=name, as_drawn={st: C.sight_lines(st) for st in states})
    print(f"{name}: as drawn done in {time.time() - t0:.0f} s", flush=True)
    if name == "s-g":
        G_T_NEW = G_T_ENVELOPE
        install_gussets(M, log)
        install_holddown(M, log)
    else:
        install_cube(M, log)
    res["swapped"] = {st: C.sight_lines(st) for st in states}
    seen = {}
    for e in log:
        seen.setdefault((e["state"], e["name"], e.get("y"), e.get("y_top")), e)
    res["swap_log"] = list(seen.values())
    res["wall_s"] = round(time.time() - t0)
    OUTC.mkdir(parents=True, exist_ok=True)
    (OUTC / f"sight-{name}.json").write_text(json.dumps(res, indent=1, default=str))
    print(f"{name}: done in {res['wall_s']} s; pieces swapped: {len(seen)}")


def sweeps(name):
    """ft_checks.py's recoater sweep (exact booleans at 13 hopper positions, with the smallest gaps), piston checks
    (the stroke's two ends) and python-fcl sweeps (recoater over its travel in 2.5 mm steps, piston over its stroke in
    1 mm), for FT-1 or FT-1V: with MK-05-S, MK-15d as quoted and, in FT-1V, the cube's pieces (install_cube) swapped
    in; `<lane>-drawn` runs the same calls as drawn -> out/checks/sweeps-<name>.json"""
    drawn = name.endswith("-drawn")
    st = R_LANES[name[:-len("-drawn")] if drawn else name]
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    log = []
    if not drawn:
        install(M, log)
        install_holddown(M, log)
        if st == "FT-1V":
            install_cube(M, log)
    t0 = time.time()
    c, g = C.recoater_sweep(st)
    res = dict(lane=name, state=st, swapped=not drawn, recoater_clashes=c, recoater_gaps=g[:12])
    print(f"{name}: recoater sweep {len(c)} clashes ({time.time() - t0:.0f} s)", flush=True)
    res["piston"] = C.piston_checks(st)
    print(f"{name}: piston checks ({time.time() - t0:.0f} s)", flush=True)
    res["mesh"] = C.mesh_sweeps(st)
    seen = {}
    for e in log:
        seen.setdefault((e["state"], e.get("bed"), e["name"], e.get("y"), e.get("y_top")), e)
    res["swap_log"] = list(seen.values())
    res["wall_s"] = round(time.time() - t0)
    OUTC.mkdir(parents=True, exist_ok=True)
    (OUTC / f"sweeps-{name}.json").write_text(json.dumps(res, indent=1, default=str))
    print(f"{name}: done in {res['wall_s']} s; fcl {res['mesh']['recoater']['n_contacts']} / "
          f"{res['mesh']['piston']['n_contacts']} contacts; pieces swapped: {len(seen)}")


def key_gaps():
    """the gaps the swap could close, without the full sweeps (`r-key`): FT-1V with MK-05-S, MK-15d as quoted and the
    cube's pieces swapped in. Every recoater part against the bent MK-12b, MK-15d and the substrate, with the hopper at
    the stage's two travel ends and the recoater sweep's second position (the as-drawn sweep's nearest gaps are at the
    near end); then MK-15d and the substrate against every static part at the piston stroke's two ends. Exact common
    volume and distance, ft_checks' joints and VOL_TOL -> out/checks/key-gaps.json"""
    sys.path.insert(0, str(CAD))
    os.chdir(CAD)
    import ft_model as M
    import ft_checks as C
    log = []
    install(M, log)
    install_holddown(M, log)
    install_cube(M, log)
    st = "FT-1V"
    rc = M.rc_of(st)
    half = rc["travel"] / 2
    picked = lambda n: n == CUBE_SHIELD or n.startswith("AE sensor hold-down") or n.startswith("Substrate disc")  # noqa
    res, t0 = dict(state=st, recoater=[], piston=[]), time.time()

    def pairs(movers, statics, key, pos):
        for m_ in movers:
            mbb = m_.shape.BoundingBox()
            for s_ in statics:
                if not C.bb_overlap(mbb, s_.shape.BoundingBox(), pad=15.0) or C.joint(m_.name, s_.name):
                    continue
                v = C.common_volume(m_.shape, s_.shape)
                d = 0.0 if v > C.VOL_TOL else m_.shape.distance(s_.shape)
                res[key].append(dict(at=pos, mover=m_.name, part=s_.name, volume_mm3=round(v, 2), gap_mm=round(d, 2)))
    for hx in (rc["x0"] - half, rc["x0"] - half + 2 * half / 12, rc["x0"] + half):
        parts = M.build(st, hx=hx)
        pairs([p for p in parts if p.group == "recoater"],
              [p for p in parts if p.group != "recoater" and picked(p.name)], "recoater", f"hx={hx:.1f}")
        print(f"r-key: hopper at x {hx:.1f} ({time.time() - t0:.0f} s)", flush=True)
    for pz in (M.P["pz_bot"], M.P["pz_top"]):
        parts = M.build(st, pz=pz)
        pairs([p for p in parts if p.group == "piston" and picked(p.name)],
              [p for p in parts if p.group != "piston"], "piston", f"pz={pz:+.0f}")
        print(f"r-key: piston at z {pz:+.0f} ({time.time() - t0:.0f} s)", flush=True)
    for k in ("recoater", "piston"):
        res[k].sort(key=lambda r: r["gap_mm"])
    seen = {}
    for e in log:
        seen.setdefault((e["state"], e.get("bed"), e["name"], e.get("y"), e.get("y_top")), e)
    res["swap_log"], res["wall_s"] = list(seen.values()), round(time.time() - t0)
    OUTC.mkdir(parents=True, exist_ok=True)
    (OUTC / "key-gaps.json").write_text(json.dumps(res, indent=1, default=str))
    print(f"r-key: done in {res['wall_s']} s; nearest: {res['recoater'][:2]} {res['piston'][:2]}")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg in LANES or arg in G_LANES or arg in H_LANES or arg in C_LANES:
        lane(arg)
    elif arg in S_LANES:
        sight(arg)
    elif arg.removesuffix("-drawn") in R_LANES:
        sweeps(arg)
    elif arg == "r-key":
        key_gaps()
    elif arg == "g-near":
        gusset_near()
    elif arg == "merge":
        merge()
    else:
        sys.exit(__doc__)
