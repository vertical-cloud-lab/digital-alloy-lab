"""Checks the real parts make possible (#349): fasteners against the holes they go into, cable bends over the
strokes, the recoater's sweep with its cable, screw lengths, and the build piston over its whole stroke on every bed. Writes out/mp_checks.json and out/mp_checks.md.

    /tmp/venv/bin/python vendor/motion-powder/mp_checks.py          (from desktop-lpbf/fast-track/cad)

Holes on the vendor side come from Zaber's STEP (derived/*.json: every round hole, its axis and radius); holes on our
side from fab/parts.py's hole tables and mp_sheet's folded hopper.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent.parent
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))

import cadquery as cq  # noqa: E402

V = cq.Vector


def _file_to_local(model, p):
    import mp_zaber as Z
    fr = Z.FRAMES[model]
    M, t = fr["M"], fr["t"]
    return tuple(sum(M[i][k] * p[k] for k in range(3)) + t[i] for i in range(3))


def vendor_holes(model, roles, shift=(0.0, 0.0, 0.0)):
    """[(axis point a, axis point b, r, role)] in the local frame for the solids with these roles; shift moves them
    (the carriage's or platform's travel)"""
    import mp_zaber as Z
    out = []
    for role, _s, rec in Z.solids(model):
        if role not in roles:
            continue
        for h in rec["holes"]:
            k = h["axis"]
            o = [i for i in range(3) if i != k]
            pa, pb = [0.0] * 3, [0.0] * 3
            pa[k], pb[k] = h["lo"], h["hi"]
            pa[o[0]] = pb[o[0]] = h["c"][0]
            pa[o[1]] = pb[o[1]] = h["c"][1]
            a = _file_to_local(model, pa)
            b = _file_to_local(model, pb)
            a = tuple(a[i] + shift[i] for i in range(3))
            b = tuple(b[i] + shift[i] for i in range(3))
            out.append((a, b, h["r"], role))
    return out


def _offset(p, a, b):
    """distance of point p from the line through a, b, and whether the axes are parallel to z"""
    P, A, B = V(*p), V(*a), V(*b)
    u = (B - A).normalized()
    w = P - A
    return (w - u * w.dot(u)).Length


def match(points, holes, axis=(0, 0, 1), label=""):
    """for each fastener point (on an axis parallel to `axis`), the nearest hole with a parallel axis: offset, r"""
    ax = V(*axis).normalized()
    rows = []
    for p in points:
        best = None
        for a, b, r, role in holes:
            u = (V(*b) - V(*a)).normalized()
            if abs(abs(u.dot(ax)) - 1.0) > 1e-3:
                continue
            d = _offset(p, a, b)
            if best is None or d < best[0]:
                best = (d, r, role)
        rows.append(dict(at=[round(v, 2) for v in p], offset=round(best[0], 3) if best else None,
                         hole_d=round(2 * best[1], 2) if best else None, into=best[2] if best else None))
    return dict(what=label, rows=rows, worst=max((r["offset"] for r in rows if r["offset"] is not None), default=None))


def hole_checks():
    import ft_model as M
    import ft_vendor as VEN
    import mp_zaber as Z
    import mp_sheet as SH
    sys.path.insert(0, str(CAD.parent / "fab"))
    import parts as F
    out = []
    # 1. the deck's M3 taps under the X-LSM's base slots. Zaber's STEP (cylinder faces, read 2026-12-10): each slot is
    #    Ø3.6 with its end arcs 2.75 apart about ft_vendor's base_slots point (X-LSM150B: ends at x -85.28 / -82.53
    #    about -83.90), under a Ø6.0 counterbore 1.8 deep; the derivation keeps only full half-rounds, so the ends are
    #    taken from base_slots +- 1.375 here
    for model, rc in (("X-LSM150B-E03", M.RC150), ("X-LSM100B-E03", dict(x0=M.P["rc_x0"], y=M.P["rc_y"]))):
        taps = F.lsm_base_taps(model)
        slots = VEN.LSM_MODELS[model]["base_slots"]
        rows = []
        for x, y in taps:
            lx, ly = x - rc["x0"], y - rc["y"]
            sx, sy = min(slots, key=lambda q: math.hypot(q[0] - lx, q[1] - ly))
            dx, dy = lx - sx, ly - sy
            rows.append(dict(at=[round(lx, 2), round(ly, 2)], from_slot_center=[round(dx, 3), round(dy, 3)],
                             in_slot=abs(dx) <= 1.375 + 0.01 and abs(dy) < 0.05))
        out.append(dict(what=f"deck M3 taps (fab lsm_base_taps) vs {model}'s base slots (STEP: Ø3.6, ends 2.75 apart)",
                        rows=rows, worst=max(abs(r["from_slot_center"][0]) for r in rows),
                        ok=all(r["in_slot"] for r in rows),
                        note="the taps sit at the slots' +x end arcs (1.375 off center): they fit, with no room to "
                             "adjust toward +x"))
    # 2. the carriage bracket's 4 x M3 into the carriage (MK-28e rows +5/+15, MK-08e rows -5/+15) vs the carriage's
    #    tapped holes in Zaber's STEP (carriage at mid travel, pos 0)
    for model in ("X-LSM150B-E03", "X-LSM100B-E03"):
        fr = Z.FRAMES[model]
        hs = vendor_holes(model, ("carriage",), shift=(0.0 - fr["file_pos"], 0.0, 0.0))
        for mk, rows in (("MK-28e", (5.0, 15.0)), ("MK-08e", (-5.0, 15.0))):
            pts = [(x, y, 21.0) for (x, y) in VEN.LSM150["car_m3"] if abs(x) == 15.0 and y in rows]
            m = match(pts, hs, label=f"{mk}'s c'bores vs the {model} carriage's taps (STEP)")
            m["ok"] = m["worst"] is not None and m["worst"] < 0.1
            out.append(m)
    # 3. the riser's M6 taps (MK-15b, ft_vendor VSR base_holes) vs the X-VSR20A's base holes. Zaber's STEP (cylinder
    #    faces, read 2026-12-10): Ø6.6 through the 3 mm base at (-25, -25), (-25, 25), (25, 25) and a 2 in. set at
    #    (-25.4, -25.4), (-25.4, 25.4), (25.4, 25.4); nothing at the +x -y corner (under the drive)
    vsr_base = [(-25.0, -25.0), (-25.0, 25.0), (25.0, 25.0), (-25.4, -25.4), (-25.4, 25.4), (25.4, 25.4)]
    rows = []
    for x, y in VEN.VSR["base_holes"]:
        d = min(math.hypot(x - a, y - b) for a, b in vsr_base)
        rows.append(dict(at=[x, y], offset=round(d, 3), hole=d < 0.1))
    out.append(dict(what="MK-15b's 4 x M6 taps vs the X-VSR20A's base holes (STEP)", rows=rows,
                    worst=max(r["offset"] for r in rows), ok=all(r["hole"] for r in rows),
                    note="the stage has M6 clearance holes at 3 corners of the 50 mm square only (and a 1/4-20 set on "
                         "2 in. at the same 3): the riser's tap at the stage's +x -y corner gets no screw; 3 x M6 hold "
                         "the stage"))
    # 4. the rod-end block's 4 x M6 (MK-15c, +-25, +-12.5) vs the platform's taps (STEP)
    hs = vendor_holes("X-VSR20A-E01", ("platform",))
    pts = [(sx * 25.0, sy * 12.5, 73.0) for sx in (-1, 1) for sy in (-1, 1)]
    m = match(pts, hs, label="MK-15c's 4 x M6 vs the X-VSR20A platform's taps (STEP)")
    m["ok"] = m["worst"] is not None and m["worst"] < 0.1
    out.append(m)
    # 5. the hoppers: clamp M2 and arm M3 (fab hole tables) vs the folded walls' holes; rivets; nesting
    for kind in ("t3", "d40"):
        for fix in (False, True):
            f = SH.fold(kind, fix)
            d = f["dims"]
            hl, hh = d["hl"], d["hh"]
            if kind == "t3":
                cl = [pc for pc in F.mk28() if pc.pid == "MK-28c"][0]
                arm = [pc for pc in F.mk28() if pc.pid == "MK-28d"][0]
                cl_pts = [(p[1], p[2]) for h in cl.holes if h["id"] == "A" for p in h["pts"]]
                wall = [pc for pc in F.mk28() if pc.pid == "MK-28a"][0]
                wall_pts = [(u, v + d["vz"]) for u, v, dd in wall.sheet["holes"] if dd == 2.4]  # A's M2 holes (fab)
            else:
                cl = F.mk08_clamp()
                arm = F.mk08_arm("box")
                cl_pts = [(-p[1], p[2]) for h in cl.holes if h["id"] == "A" for p in h["pts"]]   # turned 180 deg
                wall = [pc for pc in F.mk08_hopper() if pc.pid == "MK-08a"][0]
                wall_pts = [(u, v + 6.0) for u, v, dd in wall.sheet["holes"] if dd == 2.4]  # A's M2 holes (fab), z
                #                                   from the lip's bend line at z 6
                if not fix:                       # fab before #349: the clamp's M2 at z 6.0, both at y +-15
                    cl_pts = [(15.0 if y_ > 0 else -15.0, 6.0) for y_, _ in cl_pts]
                    wall_pts = [(15.0 if u > 0 else -15.0, z) for u, z in wall_pts]
            off = max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in wall_pts) for a in cl_pts)
            arm_pts = [(p[0], hh - 8.0 + p[2]) for h in arm.holes if h["id"] == "C" for p in h["pts"]]
            wall_arm = [(x, z) for x, z in f["screws_A"]]
            off_arm = max(min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in wall_arm) for a in arm_pts)
            rep = f["report"]
            out.append(dict(what=f"{d['pid']} hopper ({'fab now, corrected in #349' if fix else 'fab before #349'}): clamp M2 vs wall A, arm M3 vs "
                                 "the end wall, rivets, nesting",
                            clamp_offset=round(off, 2), arm_offset=round(off_arm, 2),
                            rivet_x=rep["rivet hole x: A end wall / B flange"], nests=rep["B nests in A"],
                            inside_length=rep["inside length between A's end walls"],
                            ok=off < 0.2 and off_arm < 0.2 and rep["rivet holes line up"] and rep["B nests in A"]))
    return out


def cable_checks(states=(("FT-1", "t3"), ("FT-1", "d40"), ("FT-1V", None))):
    """the vibration motor's rolling loop over the recoater's travel (and the fixed cables' least bends)"""
    import ft_model as M
    import mp_model as MP
    out, fixed = [], []
    for state, bed in states:
        rc = M.rc_of(state)
        lo, hi = rc["x0"] - rc["travel"] / 2, rc["x0"] + rc["travel"] / 2
        for hx in (lo, rc["x0"], hi):
            M.build(state, hx=hx, bed=bed, monitoring=False)
            c = MP.LAST_CTX
            mc, m8 = c.get("motor_cable", {}), c.get("m8_cable", {})
            out.append(dict(state=state, bed=bed, hx=round(hx, 2), loop_R=round(mc.get("r_loop_used", 0) or 0, 2),
                            loop_need=mc.get("need"), motor_least=round(mc.get("rmin", 0), 2),
                            motor_fixed_need=MP.MOTOR_CABLE_R["fixed"] * MP.MOTOR_CABLE_D, motor_len=round(mc.get("length", 0)),
                            m8_least=round(m8.get("rmin", 0), 2), m8_need=m8.get("need"),
                            ok=(mc.get("r_loop_used", 0) or 0) >= mc.get("need", 1e9) - 0.05
                            and mc.get("rmin", 0) >= MP.MOTOR_CABLE_R["fixed"] * MP.MOTOR_CABLE_D - 0.05
                            and m8.get("rmin", 0) >= m8.get("need", 1e9)))
            if hx == rc["x0"]:          # the fixed cables at the X-VSR20A and outside the box (5 x OD)
                vc, mo = c.get("vsr_cables", {}), c.get("m8_out", {})
                for what, r_, d_ in (("X-USBDC cable (Ø4.5)", vc.get("usb_rmin"), 4.5),
                                     ("48 V cable (Ø5)", vc.get("power_rmin"), 5.0),
                                     ("cordset outside the box (Ø4.5)", mo.get("rmin"), 4.5)):
                    if r_ is not None:
                        fixed.append(dict(state=state, bed=bed, cable=what, least=round(r_, 1), need=5 * d_,
                                          ok=r_ >= 5 * d_ - 0.05))
    return out, fixed


def screw_checks():
    """the recoater's screws: thread engaged (length less what it clamps) against the thread there is (fab's hole tables;
    the carriage's 3.7 mm top plate from Zaber), now and as first chosen"""
    import mp_model as MP
    import parts as F

    def thread_of(pc, hid):                 # fab's callout: "M2 x 3 deep thread, tap drill ..."
        import re
        h = [h for h in pc.holes if h["id"] == hid][0]
        return float(re.search(r"x ([0-9.]+) deep thread", h["callout"]).group(1))
    t_clamp = {"MK-08c": thread_of(F.mk08_clamp(), "A"), "MK-28c": thread_of([q for q in F.mk28() if q.pid == "MK-28c"][0], "A")}
    first = dict(clamp={"MK-08c": 5.0, "MK-28c": 4.0}, arm_hopper=8.0, arm_bracket=12.0, bracket=10.0)
    rows = []
    for key, (th, head, L, clamp, thread, where) in MP.SCREWS.items():
        d = float(th[1:])
        for pid, avail in (t_clamp.items() if key == "clamp" else [("", thread)]):
            L0 = first[key][pid] if key == "clamp" else first[key]
            eng, eng0 = L - clamp, L0 - clamp
            rows.append(dict(screw=f"{th} {head}" + (f" ({pid})" if pid else ""), where=where, length=L, first_length=L0,
                             engaged=round(eng, 2), first_engaged=round(eng0, 2), thread=avail,
                             ok=d <= eng + 1e-6 and eng <= avail - 0.2 + 1e-6, first_ok=eng0 <= avail - 0.2 + 1e-6))
    return rows


PISTON_CASES = (("FT-0", None), ("FT-1", "t3"), ("FT-1", "d40"), ("FT-1", "d25"), ("FT-1V", None))
PISTON_PZ = (5.0, 0.0, -5.0, -10.0, -11.0, -13.0, -15.0)


def piston_travel(cases=PISTON_CASES, pzs=PISTON_PZ, near=3.0):
    """The build piston over its whole stroke on every bed, exact booleans: each part that moves with the plate
    (group "piston") against every part that doesn't, at each pz (ft_checks' piston_checks() looks at the two ends on
    FT-1's default bed only). Designed contacts (ft_checks.JOINTS) are left out; the gaps are kept for pairs within
    `near` mm."""
    import ft_checks as C
    import ft_model as M
    rows = []
    for state, bed in cases:
        clashes, gaps = [], {}
        for pz in pzs:
            parts = M.build(state, pz=pz, bed=bed, monitoring=False)
            movers = [q for q in parts if q.group == "piston"]
            statics = [q for q in parts if q.group != "piston"]
            sbbs = [q.shape.BoundingBox() for q in statics]
            for m_ in movers:
                mbb = m_.shape.BoundingBox()
                for s_, sbb in zip(statics, sbbs):
                    if not C.bb_overlap(mbb, sbb, pad=near) or C.joint(m_.name, s_.name):
                        continue
                    v = C.common_volume(m_.shape, s_.shape)
                    if v > C.VOL_TOL or v != v:
                        clashes.append(dict(pz=pz, mover=m_.name, part=s_.name,
                                            volume_mm3=round(v, 1) if v == v else "OCC failed"))
                        continue
                    if not C.bb_overlap(mbb, sbb, pad=0.0) and not C.bb_overlap(mbb, sbb, pad=near):
                        continue
                    try:
                        d = m_.shape.distance(s_.shape)
                    except Exception:  # noqa: BLE001
                        continue
                    k = (m_.name, s_.name)
                    if d < near and (k not in gaps or d < gaps[k][0]):
                        gaps[k] = (d, pz)
        g = sorted(([round(d, 2), a, b, z] for (a, b), (d, z) in gaps.items()), key=lambda r: r[0])
        rows.append(dict(state=state, bed=bed, pz=list(pzs), clashes=clashes, nearest=g[:6], ok=not clashes))
        print(f"piston {state} {bed or ''}: {len(clashes)} clashes; nearest {g[:3]}", flush=True)
    return rows


def main():
    t0 = time.time()
    cab, fixed = cable_checks()
    res = dict(holes=hole_checks(), cables=cab, fixed_cables=fixed, screws=screw_checks(), piston=piston_travel())
    res["run_s"] = round(time.time() - t0, 1)
    od = HERE / "out"
    od.mkdir(exist_ok=True)
    (od / "mp_checks.json").write_text(json.dumps(res, indent=1))
    lines = ["# Motion and powder handling: fit checks on the real parts (#349)", "",
             "Generated by `vendor/motion-powder/mp_checks.py`. Holes on the vendor side are from Zaber's STEP "
             "(derived/*.json); ours from fab/parts.py's hole tables and mp_sheet's folded hoppers.", "",
             "## Fasteners against their holes", "", "| check | worst offset (mm) | ok | note |", "|---|---|---|---|"]
    for h in res["holes"]:
        if "rows" in h:
            lines.append(f"| {h['what']} | {h['worst']} | {'yes' if h['ok'] else '**no**'} | {h.get('note', '')} |")
        else:
            lines.append(f"| {h['what']} | clamp {h['clamp_offset']}, arm {h['arm_offset']}, rivet holes x "
                         f"{h['rivet_x'][0]} / {h['rivet_x'][1]}, B nests: {h['nests']}, inside {h['inside_length']} | "
                         f"{'yes' if h['ok'] else '**no**'} | |")
    lines += ["", "## Cables over the recoater's travel", "",
              "| state | bed | hopper x | loop R (need) | motor cable least bend (need) | length | M8 least bend (need) | ok |",
              "|---|---|---|---|---|---|---|---|"]
    for r in res["cables"]:
        lines.append(f"| {r['state']} | {r['bed'] or ''} | {r['hx']} | {r['loop_R']} ({r['loop_need']}) | {r['motor_least']} "
                     f"({r['motor_fixed_need']}) | {r['motor_len']} | {r['m8_least']} ({r['m8_need']}) | "
                     f"{'yes' if r['ok'] else '**no**'} |")
    lines += ["", "## Fixed cables (bends of at least 5 x OD)", "", "| state | bed | cable | least bend (need) | ok |",
              "|---|---|---|---|---|"]
    for r in res["fixed_cables"]:
        lines.append(f"| {r['state']} | {r['bed'] or ''} | {r['cable']} | {r['least']} ({r['need']}) | "
                     f"{'yes' if r['ok'] else '**no**'} |")
    lines += ["", "## Screw lengths against their threads (at least 1 x d engaged, at most the thread less 0.2)", "",
              "| screw | through | length (first) | engaged (first) | thread | ok (first) |", "|---|---|---|---|---|---|"]
    for r in res["screws"]:
        lines.append(f"| {r['screw']} | {r['where']} | {r['length']:g} ({r['first_length']:g}) | {r['engaged']} "
                     f"({r['first_engaged']}) | {r['thread']:g} | {'yes' if r['ok'] else '**no**'} "
                     f"({'yes' if r['first_ok'] else 'no'}) |")
    lines += ["", "## The build piston over its stroke (exact booleans at pz " +
              ", ".join(f"{z:+g}" for z in PISTON_PZ) + ")", "",
              "Each part that moves with the plate against every part that doesn't; designed contacts (rod in its "
              "gland, plate in its bore) left out. ft_checks' piston check looks at the two ends on FT-1's default bed.",
              "", "| state | bed | clashes | nearest pairs (gap mm at pz) | ok |", "|---|---|---|---|---|"]
    for r in res["piston"]:
        cl = "; ".join(f"{c['mover']} / {c['part']} {c['volume_mm3']} mm3 at {c['pz']:+g}" for c in r["clashes"]) or "0"
        nr = "; ".join(f"{a} / {b}: {d} at {z:+g}" for d, a, b, z in r["nearest"][:3])
        lines.append(f"| {r['state']} | {r['bed'] or ''} | {cl} | {nr} | {'yes' if r['ok'] else '**no**'} |")
    lines += ["", f"Run time {res['run_s']} s."]
    (od / "mp_checks.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
