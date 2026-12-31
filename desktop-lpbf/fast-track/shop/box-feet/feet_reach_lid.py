"""How far the Wiegmann's lid opens on FT-1, and what reaches the two back screws at that angle.

feet_sim.py's reach check (D) swung the lid 100 degrees with no frame round it. On FT-1 the lid meets the f-theta
lens at about 30 degrees (the bare lid; cad/README.md gives 24 to 26 with the window stack and camera port), the
scan head at about 42 with the lens off, and the gantry's back braces at 76 with the head off. This finds each limit
(1-degree steps, 0.5 mm clearance) and sweeps three tools from the back screws' heads at that lid angle:
a 4 mm ball-end L-key (its short arm's sweep at the top), a ball-end screwdriver (handle 32 x 100) and a 1/4 in.
drive extension (ratchet head's sweep at the top), each 120 to 300 mm long, 0 to 30 degrees off vertical.

    python3 -P -E feet_reach_lid.py        # out/reach_lid.json, about 10 minutes
"""
import sys, math, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, fcl, trimesh
import feet_geom as G
S = G.read_step_solids(G.box_step())
parts = G.ft1_parts()
LENS = {41, 42, 43}
HEAD = set(range(32, 61)) | set(range(84, 91)) | {567, 568, 570, 571}
frame = [(r, s) for r, s in parts if G.is_frame(r) and r['i'] not in (551, 552, 553, 554, 555, 556)]
XC, YC, UNDER, TF = G.XC, G.YC, G.UNDER, G.FOOT["t"]
def to_model_v(v):
    return np.c_[v[:, 1] + XC, -v[:, 0] + YC, v[:, 2] + UNDER + TF]
def bvh(vs, fs):
    m = fcl.BVHModel(); m.beginModel(len(vs), len(fs)); m.addSubModel(vs, fs); m.endModel()
    return fcl.CollisionObject(m, fcl.Transform())
def merge(lst):
    vs, fs, off = [], [], 0
    for v, f in lst:
        vs.append(v); fs.append(f + off); off += len(v)
    return np.vstack(vs), np.vstack(fs)
# box meshes (trimmed back feet), lid parts separately
trim = {i: G.half_space_cut(S[i], math.copysign(G.HALF_L + 0.1, G.bbox(S[i])[4])) for i in G.BACK_FEET}
LID = (G.SOLIDS["lid"], G.SOLIDS["gasket"], G.SOLIDS["lid_stud"])
body = merge([(to_model_v(v), f) for i in range(len(S)) if i not in LID for v, f in [G.to_mesh(trim.get(i, S[i]), tol=0.2)]])
lid_box = {i: G.to_mesh(S[i], tol=0.2) for i in LID}
(px, py, pz), _ = G.HINGE_AXIS
def lid_mesh(deg):
    a = math.radians(-deg)
    out = []
    for v, f in lid_box.values():
        x, z = v[:, 0] - px, v[:, 2] - pz
        vv = np.c_[x * math.cos(a) + z * math.sin(a) + px, v[:, 1], -x * math.sin(a) + z * math.cos(a) + pz]
        out.append((to_model_v(vv), f))
    return merge(out)
fr = {}
for r, s in frame:
    v, f = G.to_mesh(s, tol=0.4)
    if len(v):
        fr[r['i']] = (v, f)
def frame_obj(excl):
    return bvh(*merge([vf for i, vf in fr.items() if i not in excl]))
F_all, F_nolens, F_nohead = frame_obj(set()), frame_obj(LENS), frame_obj(HEAD)
BODY = bvh(*body)
def dist(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())
# 1) lid limit for each frame state
lim = {}
for tag, F in (("lens on", F_all), ("lens off", F_nolens), ("head off", F_nohead)):
    last = 0
    for deg in range(2, 101, 1):
        L = bvh(*lid_mesh(deg))
        if dist(L, F) <= 0.5:
            break
        last = deg
    lim[tag] = last
    print("lid limit", tag, last, flush=True)
# 2) reach: tools from the head top of each back screw
SEAL, WASH, HEADK = 1.5, 1.6, 3.3
def cyl(p0, d, r, L):
    d = np.asarray(d, float) / np.linalg.norm(d)
    c = np.asarray(p0, float) + d * (L / 2)
    z = np.array([0, 0, 1.0]); ax = np.cross(z, d)
    if np.linalg.norm(ax) < 1e-9: Rm = np.eye(3)
    else:
        ax /= np.linalg.norm(ax); Rm = trimesh.transformations.rotation_matrix(math.acos(np.clip(d @ z, -1, 1)), ax)[:3, :3]
    return fcl.CollisionObject(fcl.Cylinder(r, L), fcl.Transform(Rm, c))
def direction(th, ph):
    t, p = math.radians(th), math.radians(ph)
    return np.array([math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)])
TOOLS = {
    "L-key, 4 mm ball end, long arm L, short arm swept r 35": lambda p0, d, L: [cyl(p0, d, 2.31, L), cyl(p0 + d * (L - 3), d, 35.0, 6.0)],
    "ball-end screwdriver, blade L, handle 32 x 100": lambda p0, d, L: [cyl(p0, d, 2.31, L), cyl(p0 + d * L, d, 16.0, 100.0)],
    "1/4 in. drive: ball-end bit socket and extension L, ratchet head swept r 40": lambda p0, d, L: [cyl(p0, d, 6.35, L), cyl(p0 + d * L, d, 40.0, 30.0)],
}
res = {"lid_limit_deg": lim, "reach": {}}
for scr in ("back +Y end", "back -Y end"):
    Y = 184.15 if "+Y" in scr else -184.15
    z_head = G.WALL + SEAL + WASH + HEADK
    p0 = np.array(G.to_model(-133.35, Y, z_head + 0.5))
    for tag, F in (("lens on", F_all), ("lens off", F_nolens), ("head off", F_nohead)):
        deg = lim[tag]
        LIDO = bvh(*lid_mesh(deg))
        for tname, mk in TOOLS.items():
            for L in (120, 160, 200, 230, 260, 300):
                ok = []
                for th in range(0, 31, 1):
                    for ph in range(0, 360, 10):
                        d = direction(th, ph)
                        objs = mk(p0, d, L)
                        clear = min(min(dist(o, BODY), dist(o, LIDO), dist(o, F)) for o in objs)
                        if clear > 0.5:
                            ok.append((th, ph, round(clear, 1)))
                key = f"{scr} | lid {deg} deg ({tag}) | {tname} | L {L}"
                res["reach"][key] = dict(n_ok=len(ok), min_tilt=min([o[0] for o in ok], default=None),
                                         max_tilt=max([o[0] for o in ok], default=None), sample=ok[:4])
                print(key, len(ok), res["reach"][key]["min_tilt"], res["reach"][key]["max_tilt"], flush=True)
json.dump(res, open(G.OUT / 'reach_lid.json', 'w'), indent=1)
