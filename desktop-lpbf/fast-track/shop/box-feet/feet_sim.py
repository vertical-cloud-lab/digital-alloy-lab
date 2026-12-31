"""Decision 8, option (a): saw the Wiegmann's two back tabs flush, drill the hold-down holes, bolt it to FT-1's frame
as drawn. Every step checked against the maker's STEP and FT-1's model, with the tools' own sizes.

    python3 -P -E desktop-lpbf/fast-track/shop/box-feet/feet_sim.py        (about 3 min; writes out/feet_sim.json, .md)

Checks (each prints and goes to out/feet_sim.json):
  A  the box on its feet as received, against the frame (audit 2 M-01's clash, reproduced)
  B  the two back tabs sawn off at the end wall plus a stub of 0 to 4 mm: clearance to the posts' 30-4302s
  C  the hold-down: holes, washers, screws, T-nuts, thread engagement, every clash
  D  reaching each screw: a 4 mm ball-end key and a 1/4 in. drive extension, every direction to 25 degrees
  E  the tools: hacksaw, multi-tool, angle grinder, band saw, the DM-1's end mill, the drill; each swept along its
     path against the box (the tab it cuts excepted for the cutting edge)
  F  tolerances: feet off by up to 3 mm, a fillet weld at the wall, foot thickness, stub, frame and drilling errors
"""
from __future__ import annotations

import json
import math
import sys
import time

import numpy as np

import pathlib

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # this folder (run with -P)
import feet_geom as G

T0 = time.time()
R = {"sources": {"step": G.STEP_URL, "step_sha256": G.STEP_SHA, "drawing": G.DRAWING_URL,
                 "model": "cad/ft_model.py build('FT-1') at this branch"}}


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


# ------------------------------------------------------------------------------------------------- load and place
step = G.box_step()
S = G.read_step_solids(step)
log("box solids", len(S))
tr = G.trsf_box_to_model()
parts = G.ft1_parts()
frame = [(r, s) for r, s in parts if G.is_frame(r)]
log("FT-1 parts", len(parts), "frame and off-box parts", len(frame))
rows = {r["i"]: r for r, _ in parts}
shape_of = {r["i"]: s for r, s in parts}


def solids_of(shape):
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    e = TopExp_Explorer(shape, TopAbs_SOLID)
    o = []
    while e.More():
        o.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return o


def near(bb_a, bb_b, pad):
    return all(bb_a[k] - pad <= bb_b[k + 3] and bb_b[k] - pad <= bb_a[k + 3] for k in range(3))


def against_frame(shape_model, pad=8.0, label=""):
    """Every frame solid within pad mm of a placed solid: common volume and gap."""
    out = []
    bb = G.bbox(shape_model)
    for r, s in frame:
        if not near(bb, r["bb"], pad):
            continue
        for k, so in enumerate(solids_of(s)):
            sb = G.bbox(so)
            if not near(bb, sb, pad):
                continue
            v = G.common_volume(shape_model, so)
            d = 0.0 if v > 0.5 else G.distance(shape_model, so)[0]
            out.append(dict(part=r["i"], solid=k, name=r["name"][:90], common_mm3=round(v, 1),
                            gap_mm=None if d is None else round(d, 2)))
    return sorted(out, key=lambda o: (o["gap_mm"] if o["gap_mm"] is not None else 99, -o["common_mm3"]))


# ------------------------------------------------------------------------------------------------- A: as received
log("A: the box on its feet as received")
A = {}
for f in G.SOLIDS["feet"]:
    fm = G.transform(S[f], tr)
    A[f] = dict(where="back" if f in G.BACK_FEET else "front", bb_model=[round(v, 2) for v in G.bbox(fm)],
                hits=[h for h in against_frame(fm) if h["common_mm3"] > 0.5 or (h["gap_mm"] or 99) < 3.0])
    log("  foot", f, A[f]["where"], [(h["part"], h["common_mm3"], h["gap_mm"]) for h in A[f]["hits"]])
R["A_as_received"] = A

# ------------------------------------------------------------------------------------------------- B: back tabs off
log("B: back tabs sawn at the end wall plus a stub")
B = {}
for stub in (0.0, 0.5, 1.0, 2.0, 3.0, 4.0):
    row = {}
    for f in G.BACK_FEET:
        yb = G.FOOT["y_out"] if G.bbox(S[f])[4] > 0 else -G.FOOT["y_out"]
        plane = math.copysign(G.HALF_L + stub, yb)
        cut = G.half_space_cut(S[f], plane)
        fm = G.transform(cut, tr)
        hits = against_frame(fm, pad=10.0)
        br = [h for h in hits if h["part"] in (29, 30, 31, 8)]
        row[f] = dict(min_gap_bracket=min([h["gap_mm"] for h in br if h["part"] == 29] or [None]),
                      min_gap_post=min([h["gap_mm"] for h in br if h["part"] == 8] or [None]),
                      min_gap_screw=min([h["gap_mm"] for h in br if h["part"] == 30] or [None]),
                      clash=[h for h in hits if h["common_mm3"] > 0.5])
    B[f"stub_{stub:g}"] = row
    log(f"  stub {stub:g} mm:", {f: (v['min_gap_bracket'], v['min_gap_post'], len(v['clash'])) for f, v in row.items()})
R["B_trimmed"] = B

# the whole box (back tabs flush + 0.5 mm stub) against every frame part, to list anything new from the 3.175 lift
log("B2: the whole box on its feet (back tabs trimmed) against the frame")
trimmed = {f: G.half_space_cut(S[f], math.copysign(G.HALF_L + 0.5, G.bbox(S[f])[4])) for f in G.BACK_FEET}
box_solids = {i: (trimmed[i] if i in trimmed else S[i]) for i in range(len(S))}
B2 = []
for i, s in box_solids.items():
    for h in against_frame(G.transform(s, tr), pad=3.0):
        if h["common_mm3"] > 0.5 or (h["gap_mm"] is not None and h["gap_mm"] < 3.0):
            B2.append(dict(box_solid=i, **h))
R["B2_box_vs_frame"] = B2
log("  ", len(B2), "contacts under 3 mm:", [(b["box_solid"], b["part"], b["common_mm3"], b["gap_mm"]) for b in B2][:12])

# ------------------------------------------------------------------------------------------------- meshes for sweeps
import fcl
import trimesh

ON_BOX_EXTRA = (551, 552, 553, 554, 556)      # the fan and its bracket hang on the box's back wall
INV = None


def fcl_obj(v, f):
    m = fcl.BVHModel()
    m.beginModel(len(v), len(f))
    m.addSubModel(v, f)
    m.endModel()
    return fcl.CollisionObject(m, fcl.Transform())


def mesh_box_solids(ids, solids, lid_open=False):
    out = {}
    for i in ids:
        s = solids[i]
        if lid_open and (i == G.SOLIDS["lid"] or i == G.SOLIDS["gasket"] or i == G.SOLIDS["lid_stud"]):
            s = G.rotate_lid_open(s)
        out[i] = G.to_mesh(s, tol=0.1)
    return out


def model_to_box_mesh(shape_model):
    """FT-1 part (model coords) -> box coords, as a mesh (inverse of trsf_box_to_model)."""
    v, f = G.to_mesh(shape_model, tol=0.2)
    if len(v) == 0:
        return v, f
    X = G.YC - v[:, 1]
    Y = v[:, 0] - G.XC
    Z = v[:, 2] - G.UNDER - G.FOOT["t"]
    return np.c_[X, Y, Z], f


def capsule_hits(objs, p0, d, r, L):
    """Does a cylinder from p0 along unit d (radius r, length L) hit any of objs? -> (hit, min distance, which)."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    c = np.asarray(p0, float) + d * (L / 2)
    z = np.array([0, 0, 1.0])
    ax = np.cross(z, d)
    if np.linalg.norm(ax) < 1e-9:
        Rm = np.eye(3)
    else:
        ax /= np.linalg.norm(ax)
        ang = math.acos(max(-1.0, min(1.0, float(np.dot(z, d)))))
        Rm = trimesh.transformations.rotation_matrix(ang, ax)[:3, :3]
    cap = fcl.CollisionObject(fcl.Cylinder(r, L), fcl.Transform(Rm, c))     # flat ends: no caps
    best, which = 1e9, None
    for name, o in objs.items():
        req = fcl.DistanceRequest()
        res = fcl.DistanceResult()
        dd = fcl.distance(cap, o, req, res)
        if dd < best:
            best, which = dd, name
    return best <= 0.0, best, which


def tm_obj(mesh):
    return fcl_obj(np.asarray(mesh.vertices, float), np.asarray(mesh.faces, int))


def min_dist(objs_a, objs_b):
    best, pair = 1e9, None
    for na, a in objs_a.items():
        for nb, b in objs_b.items():
            req = fcl.DistanceRequest()
            res = fcl.DistanceResult()
            d = fcl.distance(a, b, req, res)
            if d < best:
                best, pair = d, (na, nb)
    return best, pair


log("meshing the box and the parts round it")
box_closed = mesh_box_solids(range(len(S)), box_solids)
box_open = mesh_box_solids(range(len(S)), box_solids, lid_open=True)
box_full_feet = {i: G.to_mesh(S[i], tol=0.1) for i in G.SOLIDS["feet"]}      # untrimmed, for the cutting checks
inside = {}
for r, s in parts:
    if (r["pid"] in G.ON_THE_BOX or r["i"] in ON_BOX_EXTRA) and r["pid"] != "E1" and r["i"] != 105:
        v, f = model_to_box_mesh(s)
        if len(v):
            v[:, 2] += G.FOOT["t"]        # carried by the box: same place relative to its back as on the Saginaw
            inside[f"ft{r['i']}"] = (v, f, r["name"][:70])
frame_box = {}
for r, s in frame:
    if r["i"] in ON_BOX_EXTRA:
        continue
    v, f = model_to_box_mesh(s)
    if len(v):
        frame_box[f"ft{r['i']}"] = (v, f, r["name"][:70])
log("  box solids", len(box_closed), "box-attached parts", len(inside), "frame parts", len(frame_box))
NAMES = {k: v[2] for k, v in {**inside, **frame_box}.items()}

# ------------------------------------------------------------------------------------------------- C: the hold-down
log("C: hold-down hardware")
FLOOR_IN = G.WALL                              # inside face of the back (box Z)
SEAL = dict(d=18.0, t=1.5)                     # bonded sealing washer as listed (L160: re-pick; a true M6 seal is Ø14)
WASHER = dict(d=12.0, t=1.6)                   # DIN 125 M6 (L101)
HEAD = dict(d=10.5, k=3.3)                     # ISO 7380 M6 button head (L131: M6 x 16; front tab: M6 x 12)
TNUT = dict(l=16.0, w=8.0, h=6.0)              # 80/20 13117, its top against the slot's lips
C = {"screws": []}
hw_meshes = {}
for hp in G.hold_points(front_tab=True):
    X, Y = hp["X"], hp["Y"]
    if hp["through"] == "pad+floor":
        seat, stack, L_scr = FLOOR_IN, SEAL["t"] + WASHER["t"], 16.0
        under = SEAL["t"] + WASHER["t"] + G.WALL + G.FOOT["t"]
        parts_hw = [("seal", SEAL["d"], FLOOR_IN, SEAL["t"]), ("washer", WASHER["d"], FLOOR_IN + SEAL["t"], WASHER["t"])]
    else:
        seat, stack, L_scr = 0.0, WASHER["t"], 12.0
        under = WASHER["t"] + G.FOOT["t"]
        parts_hw = [("washer", WASHER["d"], 0.0, WASHER["t"])]
    z_head0 = seat + stack
    tip_below_rail = L_scr - under                     # from the rail's top face
    nut_top, nut_bot = G.LIP, G.LIP + TNUT["h"]
    engage = min(tip_below_rail, nut_bot) - nut_top
    ok_bottom = tip_below_rail < G.SLOT_DEPTH - 0.3
    rec = dict(hp, screw=f"M6 x {L_scr:g} button head", under_head_mm=round(under, 2),
               tip_below_rail_top_mm=round(tip_below_rail, 2), thread_in_tnut_mm=round(engage, 2),
               clear_of_slot_core_mm=round(G.SLOT_DEPTH - tip_below_rail, 2), ok=bool(ok_bottom and engage >= 4.5))
    # alternatives
    alts = {}
    for L_alt in (10.0, 12.0, 14.0, 16.0, 20.0):
        t_alt = L_alt - under
        alts[f"M6x{L_alt:g}"] = dict(thread=round(min(t_alt, nut_bot) - nut_top, 2), bottoms=bool(t_alt > G.SLOT_DEPTH - 0.3))
    rec["lengths"] = alts
    meshes = []
    for nm, d, z0, t in parts_hw:
        m = trimesh.creation.annulus(r_min=3.3, r_max=d / 2, height=t, sections=48)
        m.apply_translation([X, Y, z0 + t / 2])
        meshes.append((nm, m))
    head = trimesh.creation.cylinder(radius=HEAD["d"] / 2, height=HEAD["k"], sections=48)
    head.apply_translation([X, Y, z_head0 + HEAD["k"] / 2])
    shank = trimesh.creation.cylinder(radius=3.0, height=L_scr, sections=32)
    shank.apply_translation([X, Y, z_head0 - L_scr / 2])
    nut = trimesh.creation.box(extents=[TNUT["w"], TNUT["l"], TNUT["h"]])    # long along the rail (box Y)
    nut.apply_translation([X, Y, -G.FOOT["t"] - nut_top - TNUT["h"] / 2])
    meshes += [("head", head), ("shank", shank), ("tnut", nut)]
    hw_meshes[hp["name"]] = dict(meshes=meshes, head_top=z_head0 + HEAD["k"], X=X, Y=Y)
    # clashes of the head, washers and nut with the box and everything else (shank excepted: it is in its hole)
    objs = {f"box{i}": fcl_obj(*box_closed[i]) for i in box_closed}
    objs.update({k: fcl_obj(v[0], v[1]) for k, v in {**inside, **frame_box}.items()})
    hits = []
    for nm, m in meshes:
        if nm == "shank":
            continue
        o = tm_obj(m)
        for k, ob in objs.items():
            if nm in ("seal", "washer", "head") and k == "box5" and hp["through"] == "pad+floor":
                pass
            req = fcl.DistanceRequest()
            res = fcl.DistanceResult()
            dd = fcl.distance(o, ob, req, res)
            if dd < 1.0:
                hits.append(dict(item=nm, against=k, what=NAMES.get(k, k), gap_mm=round(dd, 2)))
    rec["contacts_under_1mm"] = hits
    # the nearest other T-nut in the same slot (bracket nuts, part 31)
    C["screws"].append(rec)
    log("  ", hp["name"], rec["screw"], "under head", rec["under_head_mm"], "thread", rec["thread_in_tnut_mm"],
        "core clear", rec["clear_of_slot_core_mm"], "contacts<1mm", [(h["item"], h["against"], h["gap_mm"]) for h in hits])

# ligaments of each new hole to the foot's own hole and slot and to the foot's edges
def foot_ligaments(X, Y, hole_d=6.6, dXf=0.0, dYf=0.0, trimmed=False):
    """Smallest metal (mm) between a new hole at (X, Y) and the foot's openings and edges (box coords). Every foot is
    the same part the same way round: a closed Ø11.13 hole at its +Y opening and a slot open toward -Y at its -Y
    opening, each 15.875 from the end wall (the STEP). dXf, dYf: the foot's position error."""
    sx, sy = (1 if X > 0 else -1), (1 if Y > 0 else -1)
    xo = sx * G.FOOT["hole"][0] + dXf
    r_o, r = G.FOOT["hole"][2] / 2, hole_d / 2
    ya = sy * G.HALF_L + G.FOOT["hole"][1] + dYf      # the foot's +Y opening: closed hole
    yb = sy * G.HALF_L - G.FOOT["hole"][1] + dYf      # the foot's -Y opening: slot open toward -Y
    to_hole = math.hypot(X - xo, Y - ya) - r_o - r
    to_slot = (abs(X - xo) if Y < yb else math.hypot(X - xo, Y - yb)) - r_o - r
    xs = sorted((sx * G.FOOT["x0"] + dXf, sx * G.FOOT["x1"] + dXf))
    ys = sorted((sy * G.FOOT["y_in"] + dYf, sy * (G.HALF_L if trimmed else G.FOOT["y_out"]) + dYf))
    return dict(to_closed_hole=round(to_hole, 2), to_slot=round(to_slot, 2),
                to_openings=round(min(to_hole, to_slot), 2),
                to_side_edges=round(min(X - xs[0], xs[1] - X) - r, 2),
                to_ends=round(min(Y - ys[0], ys[1] - Y) - r, 2))


C["ligaments"] = {}
for hp in G.hold_points(front_tab=True) + [h for h in G.hold_points(front_tab=False) if h["name"].startswith("front")]:
    key = hp["name"] + (" (tab)" if hp["through"] == "tab" else " (pad)")
    C["ligaments"][key] = foot_ligaments(hp["X"], hp["Y"], trimmed=hp["name"].startswith("back"))
    log("  ligaments", key, C["ligaments"][key])
R["C_hold_down"] = C

# ------------------------------------------------------------------------------------------------- D: reaching them
log("D: reaching each screw head with a ball-end key and a 1/4 in. drive extension")


def one_obj(mesh_list):
    vs, fs, off = [], [], 0
    for v, f in mesh_list:
        vs.append(v)
        fs.append(f + off)
        off += len(v)
    return fcl_obj(np.vstack(vs), np.vstack(fs))


def direction(theta, phi):
    t, p = math.radians(theta), math.radians(phi)
    return np.array([math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)])


raised_deck = trimesh.creation.box(extents=[245.0, 306.0, 10.0])    # MK-01's outline on the collar seats (decision 9)
raised_deck.apply_translation([G.YC - 45.0 - 0.0 + 0.0 - (G.YC - 45.0), (-181.0 + 125.0) / 2 - G.XC, G.WALL + 25.4 + 5.0])
D = {}
obst_in = [box_open[i] for i in box_open] + [(v[0], v[1]) for v in inside.values()]
obst_in_deck = obst_in + [(np.asarray(raised_deck.vertices), np.asarray(raised_deck.faces))]
obst_out = [box_open[i] for i in box_open] + [(v[0], v[1]) for v in frame_box.values()]
O_in, O_in_deck, O_out = one_obj(obst_in), one_obj(obst_in_deck), one_obj(obst_out)
for nm, hw in hw_meshes.items():
    p0 = np.array([hw["X"], hw["Y"], hw["head_top"] + 1.0])
    rec = {}
    for tool, r, L in (("key", G.TOOLS["key"]["r"], 240.0), ("driver", G.TOOLS["driver"]["r"], 240.0)):
        for tag, O in ((("as drawn", O_in), ("deck on the seats", O_in_deck)) if nm.startswith("back") else (("outside", O_out),)):
            ok = []
            for th in range(0, 26):
                for ph in range(0, 360, 10):
                    d = direction(th, ph)
                    sk = G.TOOLS["driver"]["socket"]
                    hit, dist, _ = capsule_hits({"o": O}, p0 + d * (sk[1] if tool == "driver" else 0.0), d, r, L)
                    if tool == "driver" and not hit:      # the ball-end socket over the head: Ø15 x 32
                        hit2, d2, _ = capsule_hits({"o": O}, p0 - d * 0.5, d, sk[0], sk[1])
                        hit, dist = hit or hit2, min(dist, d2)
                    if not hit:
                        ok.append((th, ph, round(dist, 1)))
                if any(o[0] == th for o in ok) and th >= 2 and len([o for o in ok if o[0] <= th]) > 6:
                    pass
            th_min = min([o[0] for o in ok], default=None)
            rec[f"{tool}, {tag}"] = dict(min_tilt_deg=th_min, n_ok=len(ok), of=26 * 36,
                                         at_min=[o for o in ok if o[0] == th_min][:6])
            log("  ", nm, tool, tag, "min tilt", th_min, "ok", len(ok))
    D[nm] = rec
R["D_reach"] = D

# ------------------------------------------------------------------------------------------------- E: the tools
log("E: the tools, swept along their paths at the +Y end's back foot (solid 1; the -Y end is its mirror)")
WORK = 1                                          # the back foot being cut
XW0, XW1 = -G.FOOT["x1"], -G.FOOT["x0"]          # its X span: -146.05 to -95.25
XWC = (XW0 + XW1) / 2
YW = G.HALF_L                                     # the end wall's outer face


def box_obj(exclude=(), untrimmed=True):
    lst = []
    for i in range(len(S)):
        if i in exclude:
            continue
        if untrimmed and i in G.SOLIDS["feet"]:
            lst.append(box_full_feet[i])
        else:
            lst.append(box_closed[i])
    return one_obj(lst)


OBJ_ALL = box_obj()                         # the box as received
OBJ_BUT_WORK = box_obj(exclude=(WORK,))     # everything the cutting edge must not touch


def tm(m):
    return tm_obj(m)


def bx(ext, c, R=None):
    m = trimesh.creation.box(extents=ext)
    if R is not None:
        m.apply_transform(R)
    m.apply_translation(c)
    return m


def cyl(r, h, c, axis):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=48)
    ax = np.asarray(axis, float)
    ax /= np.linalg.norm(ax)
    z = np.array([0, 0, 1.0])
    if abs(np.dot(z, ax)) < 0.999:
        Rm = trimesh.transformations.rotation_matrix(math.acos(np.dot(z, ax)), np.cross(z, ax))
        m.apply_transform(Rm)
    elif np.dot(z, ax) < 0:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    m.apply_translation(c)
    return m


def dist_to(obj, meshes):
    best = 1e9
    for m in meshes:
        req = fcl.DistanceRequest()
        res = fcl.DistanceResult()
        best = min(best, fcl.distance(tm(m), obj, req, res))
    return best


def tool_pose(tool, **k):
    """-> (cutting meshes, body meshes) in box coordinates."""
    T = G.TOOLS["drill" if tool == "drill_out" else tool]
    if tool == "hacksaw":
        g, zt, xc = k["gap"], k["zt"], k["xc"]
        L, w, t = T["blade"]
        yb = YW + g + T["kerf"] / 2
        blade = bx([L, T["kerf"], w], [xc, yb, zt - w / 2])
        th = T["throat"]
        bar = bx([L + 40, T["frame_bar"][1], T["frame_bar"][0]], [xc, yb, zt - th - T["frame_bar"][0] / 2])
        post1 = bx([12, 12, th - w], [xc - L / 2 - 6, yb, zt - w - (th - w) / 2])
        post2 = bx([12, 12, th - w], [xc + L / 2 + 6, yb, zt - w - (th - w) / 2])
        handle = bx([110, 28, 34], [xc - L / 2 - 60, yb, zt - th / 2])
        return [blade], [bar, post1, post2, handle]
    if tool == "multitool":
        g, zt, xc = k["gap"], k["zt"], k["xc"]
        yb = YW + g + T["blade_t"] / 2
        blade = bx([T["blade_w"], T["blade_t"], T["blade_l"]], [xc, yb, zt - T["blade_l"] / 2])
        crank = bx([T["blade_w"], T["crank"] + T["blade_t"], 4.0], [xc, yb + T["crank"] / 2, zt - T["blade_l"] - 2])
        hw_, hl = T["head"]
        head = bx([hw_, 60.0, hl], [xc, yb + T["crank"] + 30.0, zt - T["blade_l"] - 4 - hl / 2])
        body = cyl(T["body"][0] / 2, T["body"][1], [xc, yb + T["crank"] + 30.0, zt - T["blade_l"] - 4 - hl - T["body"][1] / 2],
                   [0, 0, 1])
        return [blade], [crank, head, body]
    if tool == "grinder":
        g, zc, xc = k["gap"], k["zc"], k["xc"]
        D, t = T["wheel"]
        yw = YW + g + t / 2
        wheel = cyl(D / 2, t, [xc, yw, zc], [0, 1, 0])
        nut = cyl(T["nut"][0] / 2, T["nut"][1], [xc, YW + g - T["nut"][1] / 2, zc], [0, 1, 0])
        gear = cyl(T["gear"][0] / 2, T["gear"][1], [xc, YW + g + t + 4 + T["gear"][1] / 2, zc], [0, 1, 0])
        guard = trimesh.creation.cylinder(radius=T["guard_r"], height=6.0, sections=48)   # its half away from the work
        guard = guard.slice_plane([0, 0, 0], [0, -1, 0], cap=True) if False else guard
        gmesh = cyl(T["guard_r"], 3.0, [xc, YW + g + t + 1.5, zc - 0.0], [0, 1, 0])
        gmesh = gmesh.slice_plane([xc, 0, zc], [0, 0, -1], cap=True)                        # only the -Z half
        body = cyl(T["body"][0] / 2, T["body"][1], [xc - T["body"][1] / 2 - 25, YW + g + t + 4 + T["gear"][1] / 2, zc],
                   [1, 0, 0])
        return [wheel], [nut, gear, gmesh, body]
    if tool == "endmill":
        s, zb, xc = k["stub"], k["zb"], k["xc"]
        r = T["d"] / 2
        yc_ = YW + s + r
        flutes = cyl(r, T["loc"], [xc, yc_, zb - T["loc"] / 2], [0, 0, 1])
        shank = cyl(r, T["stick"] - T["loc"], [xc, yc_, zb - T["loc"] - (T["stick"] - T["loc"]) / 2], [0, 0, 1])
        holder = cyl(T["holder"][0] / 2, T["holder"][1], [xc, yc_, zb - T["stick"] - T["holder"][1] / 2], [0, 0, 1])
        return [flutes], [shank, holder]
    if tool == "drill_out":
        X, Y, zt = k["X"], k["Y"], k["zt"]
        prot = T["L"] - T["grip"]
        bit = cyl(T["d"] / 2, prot, [X, Y, zt - prot / 2], [0, 0, 1])
        chuck = cyl(T["chuck"][0] / 2, T["chuck"][1], [X, Y, zt - prot - T["chuck"][1] / 2], [0, 0, 1])
        return [bit], [chuck]
    raise KeyError(tool)


E = {}


def sweep(tool, poses, work_excl=True):
    cut_min, body_min, where = 1e9, 1e9, None
    for p in poses:
        cutm, body = tool_pose(tool, **p)
        dc = dist_to(OBJ_BUT_WORK, cutm)
        db = dist_to(OBJ_ALL, body)
        if dc < cut_min:
            cut_min = dc
        if db < body_min:
            body_min, where = db, p
    return round(cut_min, 2), round(body_min, 2), where


# hacksaw: box upside down, blade on the wall line (0.3 mm off), strokes along X, cutting toward +Z through the tab
for gap in (0.3,):
    poses = [dict(gap=gap, zt=zt, xc=XWC + dx) for zt in np.linspace(-G.FOOT["t"] - 1, 1.5, 6) for dx in (-55, 0, 55)]
    c, b, w = sweep("hacksaw", poses)
    # the longest stroke before the blade's far end reaches the other foot at this end (the front tab, X 95.25 on)
    L = G.TOOLS["hacksaw"]["blade"][0]
    stroke_max = G.FOOT["x0"] - (XWC + L / 2)
    E["hacksaw"] = dict(tool=G.TOOLS["hacksaw"]["name"], blade_gap_to_wall_mm=gap, cutting_edge_min_gap=c,
                        frame_and_handle_min_gap=b, stroke_each_way_before_front_tab_mm=round(stroke_max, 1),
                        covers_cut=True, stub_mm=round(gap, 2), orientation="box upside down (back up) on a padded bench")
    log("  hacksaw", E["hacksaw"])

# multi-tool: two plunges, blade riding on the wall
poses = [dict(gap=0.2, zt=zt, xc=xc) for zt in np.linspace(-G.FOOT["t"] - 2, 1.0, 5) for xc in (XW0 + 16, XW1 - 16)]
c, b, w = sweep("multitool", poses)
E["multitool"] = dict(tool=G.TOOLS["multitool"]["name"], cutting_edge_min_gap=c, head_and_body_min_gap=b,
                      plunges=2, covers_cut=bool(2 * G.TOOLS["multitool"]["blade_w"] >= (XW1 - XW0)), stub_mm=0.2,
                      orientation="any; upright with the end over the bench edge, or upside down")
log("  multitool", E["multitool"])

# grinder: plunge then traverse; wheel 1.0 mm off the wall (leaves a 1 mm stub to file), nut toward the wall
D_w = G.TOOLS["grinder"]["wheel"][0]
zc_end = -54.0
poses = [dict(gap=1.0, zc=zc, xc=XWC) for zc in np.linspace(-D_w / 2 - 8, zc_end, 6)]
poses += [dict(gap=1.0, zc=zc_end, xc=XWC + dx) for dx in (-15, -7, 7, 15)]
c, b, w = sweep("grinder", poses)
half = lambda zc, z: math.sqrt(max(0.0, (D_w / 2) ** 2 - (z - zc) ** 2))
cover = (XWC - 15 - half(zc_end, 0.0) <= XW0) and (XWC + 15 + half(zc_end, 0.0) >= XW1)
rim_past_back = zc_end + D_w / 2
tilt_to_touch = math.degrees(math.asin(1.0 / abs(zc_end)))
E["grinder"] = dict(tool=G.TOOLS["grinder"]["name"], wheel_gap_to_wall_mm=1.0, cutting_edge_min_gap=c,
                    nut_gear_guard_body_min_gap=b, covers_cut=bool(cover), rim_past_back_plane_mm=round(rim_past_back, 1),
                    tilt_that_puts_the_wheel_on_the_wall_deg=round(tilt_to_touch, 2), stub_mm=1.0,
                    orientation="box upside down; wheel center 54 mm out from the back")
log("  grinder", E["grinder"])

# end mill on the DM-1: box upside down on parallels, side-milling the tab off at 0.1 mm from the wall line
poses = [dict(stub=0.1, zb=zb, xc=xc) for zb in (-1.5, 0.5) for xc in np.linspace(XW0 - 8, XW1 + 8, 7)]
c, b, w = sweep("endmill", poses)
E["endmill"] = dict(tool=G.TOOLS["endmill"]["name"], cutting_edge_min_gap=c, shank_holder_min_gap=b, covers_cut=True,
                    stub_mm=0.1, orientation="box upside down on the DM-1, in the floor program's setup")
log("  endmill", E["endmill"])

# band saw: the smallest height under the upper guide that clears the box, upright and upside down
def guide_hits(H, upside):
    gx, gy, gz = G.TOOLS["bandsaw"]["guide"]
    yb = YW + 0.5 + G.TOOLS["bandsaw"]["kerf"] / 2
    for xc in np.linspace(XW0 - 10, XW1 + 10, 9):
        if not upside:      # feet on the table (Z = -3.175); the guide's underside H above the table
            m = bx([gx, gy, gz], [xc, yb, -G.FOOT["t"] + H + gz / 2])
        else:               # lid on spacers, table at Z = 235 (clear of the staple, Z 234.45)
            m = bx([gx, gy, gz], [xc, yb, 235.0 - H - gz / 2])
        if dist_to(OBJ_ALL, [m]) <= 0.0:
            return True
    return False


bs = {}
for upside in (False, True):
    lo, hi = 0.0, 400.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if guide_hits(mid, upside):
            lo = mid
        else:
            hi = mid
    bs["upside_down" if upside else "upright"] = round(hi, 1)
need_upside = 235.0 - (-G.FOOT["t"]) + 3.0          # the guide must also be above the tab when upside down
bs["upside_down"] = round(max(bs["upside_down"], need_upside), 1)
E["bandsaw"] = dict(tool=G.TOOLS["bandsaw"]["name"], height_under_guide_needed_mm=bs,
                    note="a 14 in. band saw cuts 152 mm (6 in.) under its guide, 305 mm with a riser block")
log("  bandsaw", E["bandsaw"])

# drill: from outside (box upside down), through pad and floor; and the reason it can't be done from inside
dr = {}
for hp in G.hold_points(front_tab=True):
    zt_end = (G.WALL + 3.0) if hp["through"] == "pad+floor" else 3.0
    poses = [dict(X=hp["X"], Y=hp["Y"], zt=zt) for zt in np.linspace(-G.FOOT["t"] - 3, zt_end, 4)]
    cutm, body = tool_pose("drill_out", **poses[-1])
    dr[hp["name"]] = dict(chuck_min_gap=round(min(dist_to(OBJ_ALL, tool_pose("drill_out", **p)[1]) for p in poses), 1))
# from inside: a long drill straight down onto the back holes would have to pass through the roof flange
blocked = []
for hp in G.hold_points(front_tab=True):
    if hp["through"] != "pad+floor":
        continue
    hit, dd, _ = capsule_hits({"o": OBJ_ALL}, np.array([hp["X"], hp["Y"], G.WALL + 0.5]), [0, 0, 1], 3.3, 300.0)
    blocked.append(dict(hole=hp["name"], straight_down_from_inside_hits_the_box=bool(hit),
                        hole_axis_inboard_of_the_opening_mm=round(min(abs(hp["X"]) - G.OPENING[0],
                                                                      abs(hp["Y"]) - G.OPENING[1]), 2)))
E["drill"] = dict(tool=G.TOOLS["drill"]["name"], from_outside=dr, from_inside=blocked)
log("  drill", E["drill"])
R["E_tools"] = E

# ------------------------------------------------------------------------------------------------- F: tolerances
log("F: tolerances (Monte Carlo, 20,000 boxes)")
rng = np.random.default_rng(20261231)
N = 20000
F_ = {}
SLOT_OK = (G.SLOT_OPEN - 6.0) / 2 + (6.6 - 6.0) / 2         # how far a hole may sit off the slot's center line


def bracket_gap(stub, dL, dx_box, d_br):
    return 4.3 - stub - dL / 2 - np.abs(dx_box) + d_br


for case, foot_err, stub_rng, drill_err in (
        ("as the maker draws it, hacksaw and file, drill press", 1.6, (0.0, 0.5), 0.5),
        ("feet off by up to 3 mm, hacksaw and file, drill press", 3.0, (0.0, 0.5), 0.5),
        ("feet off by up to 3 mm, grinder stub left unfiled, hand drill", 3.0, (0.5, 1.5), 0.8),
        ("feet off by up to 3 mm, DM-1 end mill and drill", 3.0, (0.05, 0.15), 0.1)):
    dX = rng.uniform(-foot_err, foot_err, (N, 4))           # each foot across the box
    dY = rng.uniform(-foot_err, foot_err, (N, 4))           # each foot along the box
    dL = rng.uniform(-1.6, 1.6, N)                          # box length (16 in. +- 1/16)
    stub = rng.uniform(*stub_rng, (N, 2))
    dxb = rng.uniform(-1.0, 1.0, N)                         # the box's place along the rails (its holes)
    dbr = rng.uniform(-1.0, 1.0, (N, 2))                    # each back post's bracket as assembled
    gap = np.minimum(bracket_gap(stub[:, 0], dL, dxb, dbr[:, 0]), bracket_gap(stub[:, 1], dL, dxb, dbr[:, 1]))
    # ligament between each new hole and its foot's own opening, holes at the drawn places
    ligs = []
    for k, hp in enumerate(G.hold_points(front_tab=True)):
        sx = 1 if hp["X"] > 0 else -1
        xo = sx * G.FOOT["hole"][0] + dX[:, k]
        sy = 1 if hp["Y"] > 0 else -1
        ya = sy * G.HALF_L + G.FOOT["hole"][1] + dY[:, k]
        yb = sy * G.HALF_L - G.FOOT["hole"][1] + dY[:, k]
        to_hole = np.hypot(hp["X"] - xo, hp["Y"] - ya) - 5.565 - 3.3
        to_slot = np.where(hp["Y"] < yb, np.abs(hp["X"] - xo), np.hypot(hp["X"] - xo, hp["Y"] - yb)) - 5.565 - 3.3
        ligs.append(np.minimum(to_hole, to_slot))
    lig = np.min(np.array(ligs), axis=0)
    # the pad's bearing on the rail outboard of the slot (the narrower side), worst of the four feet
    bear = np.min(np.minimum(G.FOOT["x1"] + dX * np.array([-1, 1, -1, 1]) * 0 + dX, 148.35) - (133.35 + G.SLOT_OPEN / 2), axis=1)
    # the hole against the slot: drilling error plus the rails' spacing as assembled (+-0.5 each)
    e_y = np.abs(rng.uniform(-drill_err, drill_err, (N, 4)) + rng.uniform(-0.5, 0.5, (N, 1)))
    slot_fail = np.mean(np.any(e_y > SLOT_OK, axis=1))
    F_[case] = dict(bracket_gap_mm=dict(p0_1=round(float(np.percentile(gap, 0.1)), 2),
                                        p1=round(float(np.percentile(gap, 1)), 2),
                                        median=round(float(np.median(gap)), 2),
                                        share_under_0_5=round(float(np.mean(gap < 0.5)), 4)),
                    hole_to_foot_opening_mm=dict(p1=round(float(np.percentile(lig, 1)), 2),
                                                 median=round(float(np.median(lig)), 2),
                                                 share_under_1_5=round(float(np.mean(lig < 1.5)), 4),
                                                 share_broken_through=round(float(np.mean(lig < 0.0)), 4)),
                    pad_bearing_outboard_of_slot_mm=dict(min=round(float(np.min(bear)), 2)),
                    screw_misses_slot_share=round(float(slot_fail), 4))
    log("  ", case, F_[case])
F_["notes"] = ("Holes stay at the drawn places (box X +-133.35, the rails' slot lines; Y +-184.15 through the back pads, "
               "+-219.075 through the front tabs). A hole may sit %.2f mm off the slot's center line (8.13 slot, M6, "
               "6.6 hole). Bracket gap: 4.3 mm drawn, less the stub, half the box's length error, the box's place "
               "along the rails and each bracket's place as assembled." % SLOT_OK)
R["F_tolerances"] = F_

# where to put a hole when a foot is off: slide it along the rail, away from the foot's own opening
best = {}
for hp in G.hold_points(front_tab=True):
    sx = 1 if hp["X"] > 0 else -1
    sy = 1 if hp["Y"] > 0 else -1
    rows_ = []
    for dXf in (-3.0, 0.0, 3.0):
        if hp["through"] == "pad+floor":     # the seal (Ø14 true M6 bonded seal) must stay on the flat floor inside
            y_lo, y_hi = G.FOOT["y_in"] + 3.3 + 1.0, G.HALF_L - G.WALL - 0.8 - 7.0
        else:
            y_lo, y_hi = G.HALF_L + 6.0 + 0.5, G.FOOT["y_out"] - 3.3 - 2.0
        ys = np.linspace(y_lo, y_hi, 200)
        L_ = [min(foot_ligaments(hp["X"], sy * y, dXf=sx * dXf)["to_openings"],
                  foot_ligaments(hp["X"], sy * y, dXf=sx * dXf)["to_ends"] + 0.0) for y in ys]
        j = int(np.argmax(L_))
        rows_.append(dict(foot_off_mm=sx * dXf, best_Y=round(float(sy * ys[j]), 1), ligament_there=round(float(L_[j]), 2),
                          ligament_at_drawn_Y=foot_ligaments(hp["X"], hp["Y"], dXf=sx * dXf)["to_openings"]))
    best[hp["name"]] = rows_
R["F_best_hole_place"] = best
for k, v in best.items():
    log("  best place", k, v)

json.dump(R, open(G.OUT / "feet_sim.json", "w"), indent=1, default=float)
log("wrote", G.OUT / "feet_sim.json")
