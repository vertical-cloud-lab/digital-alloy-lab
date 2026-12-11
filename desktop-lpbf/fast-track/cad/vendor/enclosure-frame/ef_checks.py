"""Tool access and door swings for the enclosure-frame subsystem, on the real parts (#350).

    /tmp/venv/bin/python ef_checks.py            # all of it -> ../../out/ef-checks.json and ef-checks.md
    /tmp/venv/bin/python ef_checks.py access     # tool access only (FT-1 and FT-1V)
    /tmp/venv/bin/python ef_checks.py swing      # the two door swings only

Tool access: each fastener someone has to turn gets the envelope of the tool that turns it, along the axis it is
turned from, and every part that envelope runs into is listed (exact OCC booleans, bounding boxes first). The
envelopes (our estimates of ordinary tools, not measured):
  - the box latch (SCE-DLSBB): a flat screwdriver, a Ø7 shank 150 mm up from the bezel, then a Ø32 x 100 handle;
  - the cube's plate screws (1/4-20 SHCS, flush in their counterbores): a 3/16 in. ball-end driver, Ø6 x 100 out
    along the screw's axis, then a Ø28 x 100 handle;
  - the door's quick knobs (P107936): a hand, a Ø70 cylinder from the door's face to 60 mm out round the star;
  - the KF-25 U-clamps' #10 screws: a 5/32 in. driver, Ø5 x 100 out along the screw, then a Ø25 x 100 handle.
The parts the tool works on (the fastener, the plate or door it sits in, the clamp) are left out of its own row.

Door swings (python-fcl, ft_checks.fcl_sweep): the box lid about its concealed hinges' L-pins (ft_checks.door_swing,
now on the real pivot), and the cube's door about its two P106868 hinges' pin on its left edge (a vertical axis), with
the knobs undone (their studs out of the frame) and everything on the door riding with it.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent.parent
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))
import ft_checks as K  # noqa: E402
import ft_model as M  # noqa: E402
import ef_cube as EFC  # noqa: E402
import ef_parts as EFP  # noqa: E402
import ef_saginaw as EFS  # noqa: E402

V = cq.Vector
P = M.P
OUT = CAD / "out"
FACES = dict(top=("z", 1), bottom=("z", -1), front=("y", -1), back=("y", 1), left=("x", -1), right=("x", 1))
PLATE_NAME = dict(top="Cube top plate", bottom="Cube bottom plate", front="Cube front plate", back="Cube back plate",
                  left="Cube left plate", right="Cube right plate")


def _tool(p0, d, segs):
    """A tool envelope: coaxial cylinders along d from p0, segs = [(radius, length), ...] end to end."""
    d = V(*d).normalized()
    out, z = [], 0.0
    for r, L in segs:
        out.append(cq.Solid.makeCylinder(r, L, V(*p0) + d * z, d))
        z += L
    return cq.Compound.makeCompound(out)


def _hits(tool, parts, own):
    bb = tool.BoundingBox()
    out = []
    for p in parts:
        if p.name.startswith(own) or not K.bb_overlap(bb, p.shape.BoundingBox()):
            continue
        v = K.common_volume(tool, p.shape)
        if v > K.VOL_TOL or v != v:
            out.append(dict(part=p.name, volume_mm3=round(v, 1) if v == v else "OCC failed"))
    return out


def box_latch(state="FT-1", parts=None):
    """The lid's quarter-turn latches (two, moved to the door's front corners: EFS.LATCHES): a screwdriver straight
    down onto each slot."""
    parts = parts or M.build(state)
    L = M.levels(state)
    xc, yc = P["deck_c"]
    z0 = L["roof_out"] + 4.0 + 0.2                          # the bezel's top
    clear = [p for p in parts if not p.name.startswith(("Quarter-turn latch", "Box door"))]
    rows = []
    for a in EFS.LATCHES:
        lx, ly = xc + a, yc - EFS.S["latch"][0]
        tool = _tool((lx, ly, z0), (0, 0, 1), [(3.5, 150.0), (16.0, 100.0)])
        hits = _hits(tool, parts, ("Quarter-turn latch", "Box door"))
        near = sorted(((round(tool.distance(p.shape), 1), p.name) for p in clear
                       if K.bb_overlap(tool.BoundingBox(), p.shape.BoundingBox(), pad=60.0)))[:4]
        clear_h = {}
        for lab, r in (("shank_r3.5", 3.5), ("handle_r16", 16.0)):           # how tall a tool fits over the slot
            col = cq.Solid.makeCylinder(r, 400.0, V(lx, ly, z0), V(0, 0, 1))
            zs = []
            for p in clear:
                if K.bb_overlap(col.BoundingBox(), p.shape.BoundingBox()):
                    try:
                        cv = col.intersect(p.shape)
                        if cv.Volume() > K.VOL_TOL:
                            zs.append((round(cv.BoundingBox().zmin - z0, 1), p.name))
                    except Exception:  # noqa: BLE001
                        pass
            zs.sort()
            clear_h[lab] = dict(mm=zs[0][0], part=zs[0][1]) if zs else None
        rows.append(dict(at=[round(lx, 1), round(ly, 1), round(z0, 1)], blocked_by=hits,
                         nearest=[dict(part=n, clearance_mm=d) for d, n in near], clear_height=clear_h))
    return dict(state=state, tool="flat screwdriver, Ø7 x 150 shank, Ø32 x 100 handle, straight up from each latch",
                latches=rows)


def cube_screws(state="FT-1V", parts=None):
    """Every 1/4-20 SHCS that holds a cube plate: a driver straight out along its axis."""
    parts = parts or M.build(state)
    L = M.levels(state)
    xc, yc = P["deck_c"]
    c = (xc, yc, L["cube_c"])
    t = EFC.PLATE["t"]
    rows = []
    for f, (ax, sg) in FACES.items():
        if f == "front":
            continue                                        # the door: knobs, not screws
        own = (PLATE_NAME[f], "Cube plate screws", "Cube O-rings")
        for (u, v) in EFC.PLATE["screws"]:
            tool = EFP.place(_tool((u, v, t + 0.2), (0, 0, 1), [(3.0, 100.0), (14.0, 100.0)]), ax, sg, c)
            h = _hits(tool, parts, own)
            lk = _hits(EFP.place(_tool((u, v, t + 0.2), (0, 0, 1), [(3.0, 30.0)]), ax, sg, c), parts, own) if h else []
            rows.append(dict(plate=f, u=u, v=v, blocked_by=[x["part"] for x in h],
                             l_key_blocked_by=[x["part"] for x in lk]))
    return rows


def door_knobs(state="FT-1V", parts=None):
    """A hand round each of the door's four quick knobs."""
    parts = parts or M.build(state)
    L = M.levels(state)
    xc, yc = P["deck_c"]
    c = (xc, yc, L["cube_c"])
    own = ("Cube front plate", "Door quick", "Ideal Vacuum 12", "Door hinges", "Door hinge screws")
    rows = []
    for (kx, ky), _ in EFP.DOOR["knobs"]:
        tool = EFP.place(_tool((kx, ky, EFC.PLATE["t"] + 0.2), (0, 0, 1), [(35.0, 60.0)]), "y", -1, c)
        rows.append(dict(knob=[kx, ky], blocked_by=_hits(tool, parts, own)))
    return rows


def kf_clamps(state="FT-1V", parts=None):
    """The KF-25 U-clamps' #10 screws: a driver straight out along each."""
    parts = parts or M.build(state)
    L = M.levels(state)
    xc, yc = P["deck_c"]
    c = (xc, yc, L["cube_c"])
    U = EFC.UCLAMP
    z0 = EFC.PLATE["t"] + U["t"] + U["washer"][1] + U["screw"][1] + 0.2
    kf = dict(left=[(-60.0, 25.0), (-60.0, 95.0)], right=[(60.0, -60.0), (60.0, 60.0)], back=[(-60.0, 60.0), (60.0, 60.0)])
    own = ("KF-25", "Cube ", "Ideal Vacuum 12")
    rows = []
    for f, pts in kf.items():
        ax, sg = FACES[f]
        for (u, v) in pts:
            for a in U["screws_deg"]:
                x, y = u + U["bc"] / 2 * math.cos(math.radians(a)), v + U["bc"] / 2 * math.sin(math.radians(a))
                tool = EFP.place(_tool((x, y, z0), (0, 0, 1), [(2.5, 100.0), (12.5, 100.0)]), ax, sg, c)
                h = _hits(tool, parts, own)
                lk = _hits(EFP.place(_tool((x, y, z0), (0, 0, 1), [(2.5, 30.0)]), ax, sg, c), parts, own) if h else []
                rows.append(dict(plate=f, port=[u, v], screw_deg=a, blocked_by=[x_["part"] for x_ in h],
                                 l_key_blocked_by=[x_["part"] for x_ in lk]))
    return rows


def _rot_z(a):
    c_, s_ = math.cos(a), math.sin(a)
    return np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]], float)


CUBE_DOOR = ("Cube front plate", "Door quick knobs", "Door interlock key", "Raking light from -y",
             "Light port ring and window (MK-21, MON3)")


def cube_door_swing(state="FT-1V", max_deg=120, step=1.0):
    """The cube's door, its knobs (undone: studs out, so the studs are left out) and what rides on it, swung open about
    the hinges' pin (vertical, at the door's left edge); the first angle at which they touch anything outside."""
    parts = M.build(state)
    L = M.levels(state)
    xc, yc = P["deck_c"]
    H = EFC.FRAME["F"] / 2
    px, py = xc - H - 6.35, yc - H - 6.35                   # EFP.door_open's pin
    door = [p for p in parts if p.name.startswith(CUBE_DOOR)]
    statics = [p for p in parts if p not in door and not p.name.startswith(
        ("Ideal Vacuum 12", "Door hinges", "Door hinge screws", "Door quick-knob studs", "Cube O-rings", "Bench top",
         "Surface thermocouples"))]
    pivot = np.array([px, py, 0.0])
    poses = []
    for k in range(0, int(max_deg / step) + 1):
        R = _rot_z(-math.radians(k * step))                 # the free (right) edge comes out toward -y
        poses.append((k * step, R, pivot - R @ pivot))
    skip = lambda m, s: m.name.startswith("Door interlock key") and s.name.startswith("Door interlock:")  # noqa: E731
    rows, hits = K.fcl_sweep(statics, door, poses, "cube door", skip=skip)
    first = None
    if hits:
        a0 = min(h["pose"] for h in hits)
        first = dict(angle_deg=float(a0), contacts=[h for h in hits if h["pose"] == a0][:6])
    key_exit = _key_exit(parts, px, py)
    return dict(pin=[round(px, 1), round(py, 1)], cube_centre_z=round(L["cube_c"], 1), first_contact=first,
                last_free_deg=(first["angle_deg"] - step) if first else max_deg, closest=rows[:5],
                key_leaves_switch_deg=key_exit)


def _key_exit(parts, px, py):
    """The angle at which the interlock key is out of its switch's head (the head's slot is 4.4 wide: the key swings out
    on an arc, so this is where it no longer overlaps the head)."""
    key = [p for p in parts if p.name.startswith("Door interlock key")]
    sw = [p for p in parts if p.name.startswith("Door interlock:")]
    if not key or not sw:
        return None
    for k in range(0, 31):
        kk = key[0].shape.rotate(V(px, py, 0), V(px, py, 1), -k)
        if K.common_volume(kk, sw[0].shape) <= K.VOL_TOL:
            return k
    return ">30"


def access(states=(("FT-1", None), ("FT-0", None), ("S2", None))):
    out = {}
    for st, bed in states:
        out[f"box_latch_{st}"] = box_latch(st)
    parts = M.build("FT-1V")
    sc = cube_screws("FT-1V", parts)
    out["cube_screws"] = dict(n=len(sc), reachable=sum(not r["blocked_by"] for r in sc),
                              reachable_l_key=sum(not r["l_key_blocked_by"] for r in sc),
                              blocked=[r for r in sc if r["blocked_by"]])
    out["door_knobs"] = door_knobs("FT-1V", parts)
    kc = kf_clamps("FT-1V", parts)
    out["kf_clamp_screws"] = dict(n=len(kc), reachable=sum(not r["blocked_by"] for r in kc),
                                  reachable_l_key=sum(not r["l_key_blocked_by"] for r in kc),
                                  blocked=[r for r in kc if r["blocked_by"]])
    return out


def swing():
    return dict(box_lid=K.door_swing("FT-1"), box_lid_S2=K.door_swing("S2"), cube_door=cube_door_swing("FT-1V"))


def _md(res):
    L = ["# Enclosure-frame tool access and door swings (#350)", "",
         "Written by `cad/vendor/enclosure-frame/ef_checks.py` on the model as built; tool envelopes are estimates "
         "(see the script's docstring).", ""]
    a = res.get("access", {})
    for k, v in a.items():
        if k.startswith("box_latch"):
            for r in v["latches"]:
                b = ", ".join(f"{h['part']} ({h['volume_mm3']} mm³)" for h in r["blocked_by"]) or "nothing"
                n = "; ".join(f"{x['part']} {x['clearance_mm']} mm" for x in r["nearest"])
                ch = r.get("clear_height") or {}
                hh = "; ".join(f"{k.split('_')[0]} (r {k.split('_r')[1]}) up to {x['mm']} mm, then {x['part']}"
                               for k, x in ch.items() if x)
                L.append(f"- **Box latch at x {r['at'][0]}, {v['state']}:** a 250 mm screwdriver straight down onto it "
                         f"runs into {b}. Clear over the slot: {hh}. Nearest: {n}.")
    if "cube_screws" in a:
        cs = a["cube_screws"]
        L.append(f"- **Cube plate screws:** {cs['reachable']} of {cs['n']} reachable with a 200 mm straight driver, "
                 f"{cs['reachable_l_key']} with an L-key (its short arm, 30 mm along the axis, clear).")
        by = {}
        for r in cs["blocked"]:
            lk = " (L-key: " + (", ".join(sorted(set(r["l_key_blocked_by"]))) or "clear") + ")"
            by.setdefault(r["plate"], []).append(f"({r['u']:g}, {r['v']:g}): {', '.join(sorted(set(r['blocked_by'])))}"
                                                 + lk)
        for f, rr in by.items():
            L.append(f"  - {f} plate, {len(rr)} blocked: " + "; ".join(rr))
    if "door_knobs" in a:
        for r in a["door_knobs"]:
            b = ", ".join(h["part"] for h in r["blocked_by"]) or "clear"
            L.append(f"- **Door knob at ({r['knob'][0]:g}, {r['knob'][1]:g}):** a hand round it: {b}.")
    if "kf_clamp_screws" in a:
        kc = a["kf_clamp_screws"]
        L.append(f"- **KF-25 U-clamp screws:** {kc['reachable']} of {kc['n']} reachable with a 200 mm straight driver, "
                 f"{kc['reachable_l_key']} with an L-key.")
        for r in kc["blocked"]:
            L.append(f"  - {r['plate']} port ({r['port'][0]:g}, {r['port'][1]:g}), screw at {r['screw_deg']} deg: "
                     + ", ".join(sorted(set(r["blocked_by"]))))
    s = res.get("swing", {})
    for k in ("box_lid", "box_lid_S2"):
        if k in s:
            d = s[k]
            fc = d["first_contact"]
            what = (f"first touches at {fc['angle_deg']:g} deg: " + "; ".join(f"{h['mover']} / {h['part']}" for h in
                                                                             fc["contacts"])) if fc else "free"
            L.append(f"- **Box lid ({k}):** pin at y {d['hinge_axis_y']}, z {d['hinge_axis_z']}; free to "
                     f"{d['last_free_deg']:g} deg; {what}.")
    if "cube_door" in s:
        d = s["cube_door"]
        fc = d["first_contact"]
        what = (f"first touches at {fc['angle_deg']:g} deg: " + "; ".join(f"{h['mover']} / {h['part']}" for h in
                                                                         fc["contacts"])) if fc else "free"
        L.append(f"- **Cube door:** pin at x {d['pin'][0]}, y {d['pin'][1]}; free to {d['last_free_deg']:g} deg; "
                 f"{what}. The interlock key is out of its head at {d['key_leaves_switch_deg']} deg.")
    return "\n".join(L) + "\n"


def main(which=("access", "swing")):
    t0 = time.time()
    path = OUT / "ef-checks.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    if "latch" in which:                                    # the box latches only, into an existing run's results
        for st in ("FT-1", "FT-0", "S2"):
            res.setdefault("access", {})[f"box_latch_{st}"] = box_latch(st)
    if "access" in which:
        res["access"] = access()
        path.write_text(json.dumps(res, indent=1))
    if "swing" in which:
        res["swing"] = swing()
    res["seconds"] = round(time.time() - t0)
    path.write_text(json.dumps(res, indent=1))
    (OUT / "ef-checks.md").write_text(_md(res))
    print(_md(res))


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ("access", "swing"))       # or: latch (the box latches only)
