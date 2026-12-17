"""Checks on the CuDED-1 lower bay's cooling, power and safety parts (issue 521).

    python custom-ded/cad/lower_bay/checks_lb.py                  # baseline
    python custom-ded/cad/lower_bay/checks_lb.py --variant rack   # rack variant

(a) Clashes of this subsystem's parts with everything else in the machine (exact OpenCascade booleans, a mesh
    second opinion), in the first build state holding both parts; designed contacts are exact name pairs
    (layout.joint). The full-machine sweep is still checks.py's job; this one isolates the lower bay's pairs.
(b) Hose and pipe bend radii along each routed line against the line's data-sheet minimum.
(c) Heights above the servicing level (the floor, Z 0), for the parts that have rules:
    - the disconnect handle's grip center no higher than 2.0 m (NEC 404.8(A); NFPA 79 5.3.4.1);
    - operator control devices and e-stops at least 0.6 m (IEC 60204-1 10.1);
    - controlgear that needs regular maintenance or adjustment between 0.4 and 2.0 m (IEC 60204-1 11.2.1);
    - terminals at least 0.2 m (IEC 60204-1 11.2.1, a recommendation).
(d) The cabinet door's swing (0 to its stop angle) against the frame and the parts in front of it, and the space the
    lower-bay doors leave for the door-mounted devices.
(e) Service access: the filter bowl's drop, the reservoir's fill cap, the cable bend space under the cabinet's glands.
(f) The drip tray holds the loop's water.

Writes custom-ded/cad/out/lower-bay/checks.md and checks.json (variant: checks-rack.*). Exit status 1 if a check fails.
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent
sys.path.insert(0, str(CAD))

VARIANT = None
if "--variant" in sys.argv:
    VARIANT = sys.argv[sys.argv.index("--variant") + 1]

import model as M  # noqa: E402

M.VARIANT = VARIANT
from lower_bay import layout as LB  # noqa: E402

OUT = CAD / "out" / "lower-bay"
VOL_TOL = 0.5      # mm3, as checks.py

SOURCES = {
    "nec404": "NEC 404.8(A), as quoted in https://ecmweb.com/national-electrical-code/article/55340307/"
              "working-space-requirements-for-elevated-and-other-nonstandard-equipment-locations (2.0 m to the "
              "center of the grip); NFPA 79 5.3.4.1 gives the same 2.0 m",
    "iec10": "IEC 60204-1 10.1 (operator control devices at least 0.6 m above the servicing level) and 10.7.1 "
             "(e-stops at each operator control station, readily accessible), as reproduced (EN 60204-1:2014) at "
             "https://dnaop.com/html/61446_9.html, read 2026-12-17",
    "iec11": "IEC 60204-1 11.2.1 (devices needing regular maintenance or adjustment between 0.4 m and 2.0 m above "
             "the servicing level; terminals recommended at least 0.2 m), same reproduction, read 2026-12-17",
}


def part_list(state=7):
    return M.machine_parts(*M.HOME, state=state)


# ------------------------------------------------------------------------------------------------ (a) clashes
def clash_lb():
    import checks as CK
    t0 = time.time()
    ps = part_list(7)
    own = [i for i, p in enumerate(ps) if p.name in LB.OWN]
    meshes = {}

    def mesh(i):
        if i not in meshes:
            meshes[i] = M.part_mesh(ps[i])
        return meshes[i]
    bbs = {}
    for i in range(len(ps)):
        bbs[i] = mesh(i).bounds
    clashes, contacts, touching, pairs = [], [], 0, 0
    for i in own:
        for j in range(len(ps)):
            if j == i or (j in own and j < i):
                continue
            if not CK.bbox_overlap(bbs[i], bbs[j], 0.01):
                continue
            pairs += 1
            a, b = ps[i], ps[j]
            vol = CK.inter_volume(a, b, mesh(i), mesh(j))
            why = CK.joint_of(a.name, b.name)
            if not why and vol <= VOL_TOL and a.shape is not None and b.shape is not None:
                try:
                    vm = float((CK.to_manifold(mesh(i)) ^ CK.to_manifold(mesh(j))).volume())
                    if vm > 5 * VOL_TOL:
                        vol = vm
                except Exception:
                    pass
            unknown = math.isnan(vol)
            rec = {"a": a.name, "b": b.name, "volume_mm3": None if unknown else round(vol, 1),
                   "state": max(a.state, b.state)}
            if (vol > VOL_TOL or unknown) and not why:
                clashes.append(rec)
            elif why:
                rec["why"] = why
                contacts.append(rec)
            else:
                touching += 1
    return {"parts": len(own), "pairs": pairs, "clashes": clashes, "contacts": len(contacts),
            "touching": touching, "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------------------ (b) bends
def bends():
    rows = []
    for h in LB.HOSES:
        pts = np.asarray(h["points"], float)
        r = M.radii_along(pts)
        rmin = float(np.min(r)) if len(r) else float("inf")
        need = float(h.get("min_bend_r", 0.0))
        length = float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))
        rows.append({"line": h["name"], "od_mm": h.get("od"), "min_radius_mm": round(rmin, 1) if rmin < 1e6 else None,
                     "data_sheet_min_mm": need, "length_mm": round(length), "ok": rmin >= need - 0.5,
                     "source": h.get("bend_src", "")})
    return rows


# ------------------------------------------------------------------------------------------------ (c) heights
def heights():
    rows = []
    for rec in LB.HEIGHTS:
        z = rec["z"]
        lo, hi = rec.get("min"), rec.get("max")
        ok = (lo is None or z >= lo - 0.5) and (hi is None or z <= hi + 0.5)
        rows.append({**rec, "ok": ok})
    return rows


# ------------------------------------------------------------------------------------------------ (d) door swing
def door_swing():
    """Sweep each hinged door in LB.DOORS from 0 to its stop angle in 5 degree steps against the static parts."""
    import trimesh
    import checks as CK
    out = []
    ps = part_list(7)
    stat = [p for p in ps if p.group in ("static", "door")]
    smesh = {p.name: M.part_mesh(p) for p in stat}
    for d in LB.DOORS:
        names = d.get("parts") or [d["part"]]
        movers = [p for p in ps if p.name in names]
        if not movers:
            out.append({"door": names[0], "ok": False, "note": "part not found"})
            continue
        door = movers[0]
        dm = trimesh.util.concatenate([M.part_mesh(p) for p in movers])
        worst, hit_at = None, None
        for ang in range(0, int(d["stop_deg"]) + 1, 5):
            T = trimesh.transformations.rotation_matrix(math.radians(ang * d["sign"]), [0, 0, 1],
                                                        [d["hinge"][0], d["hinge"][1], 0])
            m = dm.copy()
            m.apply_transform(T)
            mo = CK.fcl_obj(m)
            for name, sm in smesh.items():
                if name in names or name in d.get("ignore", ()) or any(k in name for k in d.get("ignore_frag", ())):
                    continue
                if not CK.bbox_overlap(m.bounds, sm.bounds, 5):
                    continue
                dist = CK.fcl_dist(mo, CK.fcl_obj(sm))
                if worst is None or dist < worst[1]:
                    worst = (name, dist, ang)
                if dist <= 0 and hit_at is None:
                    hit_at = (name, ang)
        out.append({"door": " + ".join(names), "stop_deg": d["stop_deg"], "first_hit": hit_at,
                    "closest": None if worst is None else {"part": worst[0], "mm": round(worst[1], 1),
                                                           "deg": worst[2]},
                    "ok": hit_at is None, "note": d.get("note", "")})
    return out


# ------------------------------------------------------------------------------------------------ (g) inside the cabinet
def cabinet_inside():
    """Overlaps between the cabinet's own items (devices, rails, ducts, glands, enclosure), which the machine check
    treats as designed contacts because they are grouped per bought part there."""
    from lower_bay import cabinet as CB
    t0 = time.time()
    its = LB.CABINET.get("items", [])
    hits = CB.overlaps(its, skip={("enclosure", "door")})
    return {"items": len(its), "overlaps": [{"a": a, "b": b, "volume_mm3": v} for a, b, v in hits],
            "seconds": round(time.time() - t0, 1),
            "note": "the door's gasket bead pressed on the collar is a designed contact (enclosure x door)"}


# ------------------------------------------------------------------------------------------------ (e, f) service
def service():
    return [{**r} for r in LB.SERVICE]


def md_table(rows, cols):
    if not rows:
        return "(none)"
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        L.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(L)


def main():
    t0 = time.time()
    R = {"utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "variant": VARIANT or "baseline"}
    part_list(7)          # fills LB.OWN, HOSES, HEIGHTS, DOORS, SERVICE
    R["clash"] = clash_lb()
    R["bends"] = bends()
    R["heights"] = heights()
    R["doors"] = door_swing()
    R["service"] = service()
    R["cabinet"] = cabinet_inside()
    R["notes"] = LB.NOTES
    R["open_ports"] = LB.OPEN_PORTS
    fails = []
    if R["clash"]["clashes"]:
        fails.append(f"{len(R['clash']['clashes'])} clashes")
    fails += [f"bend {r['line']}" for r in R["bends"] if not r["ok"]]
    fails += [f"height {r['what']}" for r in R["heights"] if not r["ok"] and r.get("level") != "should"]
    fails += [f"door {r['door']}" for r in R["doors"] if not r["ok"]]
    fails += [f"service {r['what']}" for r in R["service"] if not r.get("ok", True) and r.get("level") != "should"]
    fails += [f"cabinet overlap {o['a']} x {o['b']}" for o in R["cabinet"]["overlaps"]]
    R["fails"] = fails
    R["warnings"] = ([f"height {r['what']}" for r in R["heights"] if not r["ok"] and r.get("level") == "should"] +
                     [f"service {r['what']}" for r in R["service"] if not r.get("ok", True)
                      and r.get("level") == "should"])
    R["seconds"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    tag = "" if VARIANT is None else "-" + VARIANT
    (OUT / f"checks{tag}.json").write_text(json.dumps(R, indent=1, default=str))
    L = [f"# Lower-bay checks ({R['variant']}), generated by `lower_bay/checks_lb.py`", "",
         f"Run {R['utc']} UTC. **{'PASS' if not fails else 'FAIL: ' + ', '.join(fails)}.**"
         + (f" Warnings (rules that say 'should'): {len(R['warnings'])}, listed in the tables." if R['warnings'] else ""),
         "",
         "## (a) Clashes of this subsystem's parts with the rest of the machine", "",
         f"{R['clash']['parts']} parts of this subsystem; {R['clash']['pairs']} pairs with overlapping bounding boxes "
         f"intersected exactly; {len(R['clash']['clashes'])} clashes, {R['clash']['contacts']} designed contacts, "
         f"{R['clash']['touching']} touching without overlap.", "",
         md_table(R["clash"]["clashes"], ["a", "b", "volume_mm3", "state"]), "",
         "## (b) Hose and pipe bends against the data sheets", "",
         md_table(R["bends"], ["line", "od_mm", "min_radius_mm", "data_sheet_min_mm", "length_mm", "ok", "source"]),
         "", "## (c) Heights above the floor", "",
         "Rules: " + "; ".join(SOURCES.values()) + ".", "",
         md_table(R["heights"], ["what", "z", "min", "max", "rule", "level", "ok"]), "",
         "## (d) Doors", "", md_table(R["doors"], ["door", "stop_deg", "first_hit", "closest", "ok", "note"]), "",
         "## (e, f) Service access and the drip tray", "",
         md_table(R["service"], ["what", "value", "need", "level", "ok", "note"]), "",
         "## (g) Inside the cabinet", "",
         f"{R['cabinet']['items']} items; {len(R['cabinet']['overlaps'])} overlaps over 1 mm3 ({R['cabinet']['note']}).",
         "", md_table(R["cabinet"]["overlaps"], ["a", "b", "volume_mm3"]),
         "", "## Connections left to other children (machine coordinates, mm)", "",
         md_table(R["open_ports"], ["what", "pos", "dir", "kind", "to"]), "", "## Layout notes", ""]
    L += [f"- **{a}:** {b}" for a, b in R["notes"]]
    (OUT / f"checks{tag}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:6]))
    print("seconds", R["seconds"])
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
