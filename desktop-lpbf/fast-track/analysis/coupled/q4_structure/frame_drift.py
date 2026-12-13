"""How far FT-1's laser spot on the bed moves when the scan-head gantry warms (issue 424, coupled model Q4, one-way).

Thermal-expansion load cases on the structure FE's gantry model, case 4c_model of ../../fea/ft_struct.py, with the frame
the README calls the one to build: P['gantry'] = 'four_post_braced_front_g3' (four 45 mm posts, front and back 30 mm
cross-beams, braces, the head hung from the MK-09 flange plate with its top flange and gussets, and the 10 mm support plate
on the head's far face). That is also the CAD model's default. The geometry, the bonded mesh, the head's footprint and the
fixed feet come from ../../fea/ft_joints.py (g3_geometry, mesh_model, head_nodes, feet_nodes): ft_struct.gantry_model_case's
bodies for g3, split into named groups (posts, beams, braces, the two halves of the head mount), which the load cases need.

Model, as 4c_model's gravity step: quadratic tets (C3D10), every member bonded, posts and beams as equivalent tubes, the
hurrySCAN and the lens as one rigid body (*RIGID BODY) on the flange plate's +x face and the far plate's -x face under the
head's footprint, every post foot (and each diagonal's held lower end) fixed in x, y and z. With cadquery 2.8 the
braces are meshed at 14.9 mm outer radius instead of 15 (MESH_TRIES): the drawn 30 mm tube is tangent to the 30 mm beam. Gravity is off, so the results
are thermal only. Each body keeps its material and gets *EXPANSION (6061 and the T-slot extrusions 23.6e-6/K, steel
12e-6/K); reference 22 C. The head itself is rigid and does not expand, so its footprint nodes move as one rigid body
carried by the plates. Temperatures are nodal; a node shared by two bodies gets the mean of their values.

Coordinates (CAD model, mm): x along the cross-beams, y fore-aft, z up, z = 0 the bed's top. Front is -y, the side away
from the box door's hinge (the hinge axis runs along x at the door's back top edge, +y). The lens axis is at
P['axis_off'] = (0, -30), the head's bottom (the lens flange) 348.1 mm above the bed.

Load cases (K over 22 C):
  T1  uniform +5 on every body (room drift).
  T2  cross-beams and the whole head mount (flange plate, its brackets, top flange and gussets, the far-side plate and its
      brackets) +8; posts and braces +2 (the warm plume off the box lid, under the head).
  T3  as T2, but the head mount linear in z from +12 at its lowest point to +6 at its highest (the plume heats the plates'
      lower part; the plates are vertical, so the gradient runs up the plate).
  T4  front posts +4, back posts 0, cross-beams and head mount +2, braces linear in y from +4 at the front posts' axis to 0
      at the back posts' axis (a lopsided room, a warm wall in front).
  T5  head mount only: +20 on the head's footprint (FOOT), steady conduction through the mount (Laplace, no convection) to
      0 where the mount meets any other body (the cross-beams); everything else 0 (an air-cooled head putting its 60 W into
      its plates, no chilled water).
  G0  check: 4c_model's gravity step on this mesh (struct.json "model_four_post_braced_front_g3" has the reference).

Spot error, as ft_struct.gantry_model_case reports it for gravity: the head's rigid motion (translation u at the head's
center of mass and small rotation theta, S.rigid_fit on the footprint nodes) carries the bed point on the lens axis,
u_bed = u + theta x (bed - cm). dx, dy are the spot's lateral shift on the bed, dz the focus shift (+ = the focus rises
above the bed). Only the frame moves here: the bench and base rails are rigid at 22 C and the bed's own growth is not in it.

Run:  cd desktop-lpbf/fast-track/analysis/coupled/q4_structure && OMP_NUM_THREADS=1 python frame_drift.py
      (Python 3.12 with cadquery, gmsh and shapely, and ccx on PATH; the CAD build imports shapely)
Env:  FRAME_DRIFT_HMAX (mesh size, default 10 mm, as struct.json's g3 run), FRAME_DRIFT_FINE (the T2 mesh check, default
      8.5 mm; 8 mm does not mesh, see MESH_TRIES), FRAME_DRIFT_SCRATCH (default /tmp/frame_drift; meshes are cached there as mesh_h<hmax>.pkl, delete to re-mesh).
Writes ../out/q4/frame_drift.json.
"""
from __future__ import annotations

import io
import json
import math
import os
import pathlib
import pickle
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
SCRATCH = pathlib.Path(os.environ.get("FRAME_DRIFT_SCRATCH", "/tmp/frame_drift"))
os.environ["FT_STRUCT_RUN"] = str(SCRATCH / "run")           # ft_struct writes its .brep/.inp/.frd here
try:                                                         # the CAD build (recoater sheet, DIN parts) imports shapely
    import shapely  # noqa: F401
except ImportError:
    sys.exit("frame_drift.py: the CAD build needs shapely, which this venv lacks; put a cp312 shapely wheel's contents on "
             "PYTHONPATH (e.g. pip download --no-deps --only-binary=:all: --python-version 3.12 shapely, then unzip it)")

HERE = pathlib.Path(__file__).resolve().parent              # desktop-lpbf/fast-track/analysis/coupled/q4_structure
ANALYSIS = HERE.parents[1]                                   # desktop-lpbf/fast-track/analysis
REPO = HERE.parents[4]
sys.path.insert(0, str(ANALYSIS / "fea"))
import numpy as np  # noqa: E402
import ft_struct as S  # noqa: E402  (imports cadquery, gmsh and the CAD model cad/ft_model.py)
import ft_joints as J  # noqa: E402

OUT = HERE.parent / "out" / "q4" / "frame_drift.json"
T_REF = 22.0                                                 # C, zero thermal strain and the initial temperature
ALPHA = (("6061", 23.6e-6), ("alumin", 23.6e-6), ("steel", 12.0e-6), ("304", 12.0e-6))
HMAX = float(os.environ.get("FRAME_DRIFT_HMAX", "10"))
HMAX_FINE = float(os.environ.get("FRAME_DRIFT_FINE", "8.5"))
G3 = "four_post_braced_front_g3"

CASES = {
    "T1": "uniform +5 K on the whole frame (room drift)",
    "T2": "cross-beams and head mount (plates, brackets, top flange, gussets) +8 K; posts and braces +2 K (plume off the lid)",
    "T3": "as T2, head mount linear in z from +12 K (lowest point) to +6 K (highest point)",
    "T4": "front posts (-y) +4 K, back posts (+y, hinge side) 0 K, beams and head mount +2 K, braces linear in y between",
    "T5": "head mount only: +20 K on the head's footprint, steady conduction to 0 K at the cross-beams; rest 0 K",
}


def rel(p):
    return str(pathlib.Path(p).resolve().relative_to(REPO))


def alpha_of(label):
    for key, a in ALPHA:
        if key in label.lower():
            return a
    raise RuntimeError(f"no expansion coefficient for material {label!r}")


# --------------------------------------------------------------------------------------------
# model: g3 geometry and bonded mesh (cached per hmax)
# --------------------------------------------------------------------------------------------
_GEO = {}
# Meshing attempts, in order: (boolean tolerance in mm for gmsh's fragment, brace tubes slimmed to 14.9 mm outer radius).
# On cadquery 2.8 / OCC 7.9 the plain fragment leaves coincident faces where the front knee brace (a 30 mm round tube)
# meets the front cross-beam (30 mm wide): the tube is tangent to the beam's faces, and both of gmsh's 3D meshers stop
# ("overlapping facets", x 106-116, y -165.85, z 426-432). A 0.1 mm thinner brace wall (same bore) clears the tangency
# and changes the braces' stiffness by under 3 %. (Fusing the head mount into one solid, tried first, hung for 30 min.)
MESH_TRIES = ((0.0, False), (0.0, True))


def g3_geo():
    """ft_joints.g3_geometry(), cached in SCRATCH/geo (bodies as BREP) so that a re-run skips the 5 min CAD build."""
    if "geo" in _GEO:
        return _GEO["geo"]
    d = SCRATCH / "geo"
    if (d / "geo.pkl").exists():
        with open(d / "geo.pkl", "rb") as f:
            geo = pickle.load(f)
        for grp in geo["G"]:
            grp["bodies"] = [(n, S.cq.Shape.importBrep(str(d / fn))) for n, fn in grp["bodies"]]
        _GEO.update(geo=geo, t=0.0)
        return geo
    t0 = time.time()
    geo = J.g3_geometry()                                     # raises unless the model's gantry is g3
    _GEO.update(geo=geo, t=time.time() - t0)
    print(f"  CAD build: {_GEO['t']:.0f} s", flush=True)
    d.mkdir(parents=True, exist_ok=True)
    lite, k = dict(held=geo["held"], posts=geo["posts"], head=geo["head"], G=[]), 0
    for grp in geo["G"]:
        bl = []
        for n, sh in grp["bodies"]:
            sh.exportBrep(str(d / f"b{k}.brep"))
            bl.append((n, f"b{k}.brep"))
            k += 1
        lite["G"].append(dict({kk: vv for kk, vv in grp.items() if kk != "bodies"}, bodies=bl))
    with open(d / "geo.pkl", "wb") as f:
        pickle.dump(lite, f)
    return geo


def slim_braces(geo, r=14.9):
    """The braces as round tubes of outer radius r (ft_struct/ft_joints draw 15 mm) on the same ends and bore."""
    r_in = (30.0 ** 4 - 64 * S.I_TSLOT / math.pi) ** 0.25 / 2
    G = []
    for grp in geo["G"]:
        if grp["kind"] == "brace":
            a, b = (S.cq.Vector(*map(float, v)) for v in grp["ends"])
            d = b - a
            tube = S.cq.Solid.makeCylinder(r, d.Length, a, d.normalized()).cut(S.cq.Solid.makeCylinder(r_in, d.Length, a, d.normalized()))
            grp = dict(grp, bodies=[(grp["bodies"][0][0], tube)])
        G.append(grp)
    return dict(geo, G=G)


def mesh_g3(hmax):
    """J.mesh_model on the g3 geometry, trying MESH_TRIES in turn. Returns (geo used, m, mats, the try that worked)."""
    occ = S.gmsh.model.occ
    imp = occ.importShapes
    for tol, slim in MESH_TRIES:
        geo = slim_braces(g3_geo()) if slim else g3_geo()

        def imp_tol(*a, _tol=tol, **k):                         # mesh_bodies calls gmsh.initialize(), then imports
            S.gmsh.option.setNumber("Geometry.ToleranceBoolean", _tol)
            return imp(*a, **k)
        occ.importShapes = imp_tol
        try:
            m, mats = J.mesh_model(geo, hmax, True, f"fd_h{hmax:g}")
            return geo, m, mats, dict(boolean_tolerance_mm=tol, brace_outer_radius_mm=14.9 if slim else 15.0)
        except Exception as e:  # noqa: BLE001
            print(f"  mesh h{hmax:g} (tolerance {tol}, slim braces {slim}) failed: {str(e)[:120]}", flush=True)
            if S.gmsh.isInitialized():
                S.gmsh.finalize()
        finally:
            occ.importShapes = imp
    raise RuntimeError(f"no mesh at hmax {hmax}")


def build_model(hmax):
    cache = SCRATCH / f"mesh_h{hmax:g}.pkl"
    if cache.exists():
        with open(cache, "rb") as f:
            mm = pickle.load(f)
        print(f"  mesh h{hmax:g}: cached, {len(mm['m']['ntags'])} nodes, {len(mm['m']['tets'])} C3D10", flush=True)
        return mm
    t0 = time.time()
    geo, m, mats, how = mesh_g3(hmax)
    t_mesh = time.time() - t0
    J.geo_cache["geo"] = geo
    bodies = []
    for g in geo["G"]:
        for (bname, _), mat in zip(g["bodies"], g["mats"]):
            bodies.append(dict(group=g["name"], kind=g["kind"], body=bname, label=mat["label"],
                               front=("front" in g["name"]) if g["kind"] in ("post", "beam") else None))
    assert len(bodies) == len(mats) and int(m["body"].max()) < len(bodies)
    foot = J.head_nodes(m, geo)
    feet = np.unique(np.concatenate(list(J.feet_nodes(m, geo).values())))
    h = geo["head"]
    m_head, m_lens = S.HEAD["mass"], S.LENS["mass"]
    cm = (m_head * h["c_head"] + m_lens * h["c_lens"]) / (m_head + m_lens)
    ax = S.P["axis_off"]
    L = S.M.levels("FT-1")
    post_c = [dict(c=[float(v) for v in p["c"]], front=bool(p["c"][1] < 0)) for p in geo["posts"]]
    nmax = int(m["ntags"].max())
    mm = dict(m=m, mats=mats, bodies=bodies, foot=foot, feet=feet, cm=cm, mass_t=(m_head + m_lens) * 1e-3,
              bed=np.array([ax[0], ax[1], 0.0]), lens_bot=np.array([ax[0], ax[1], L["lens_bot"]]), ref=nmax + 1, rot=nmax + 2,
              hmax=hmax, t_mesh=t_mesh, how=how, posts=post_c, head=dict(hbb=h["hbb"], fbb=h["fbb"], xbb=h["xbb"]),
              hinge_yz=[float(v) for v in S.M.door_hinge("FT-1")])
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with open(cache, "wb") as f:
        pickle.dump(mm, f)
    return mm


# --------------------------------------------------------------------------------------------
# temperature fields
# --------------------------------------------------------------------------------------------
def nodal_dT(mm, fn):
    """Nodal temperature rise: fn(body, node tags, xyz) on each body's nodes, averaged where bodies share a node."""
    m = mm["m"]
    s, c = np.zeros(len(m["ntags"])), np.zeros(len(m["ntags"]))
    for bi, b in enumerate(mm["bodies"]):
        el = m["body"] == bi
        if not el.any():
            continue
        ids = np.unique(m["tets"][el])
        rows = m["idx"][ids]
        s[rows] += np.broadcast_to(np.asarray(fn(b, ids, m["xyz"][rows]), float), rows.shape)
        c[rows] += 1
    return np.where(c > 0, s / np.maximum(c, 1), 0.0), int((c == 0).sum())


def conduction_field(mm, hot=20.0):
    """T5: steady conduction (no convection) through the head mount, +hot on the head's footprint and 0 on every node the
    mount shares with another body. Returns (dT lookup by node tag, info)."""
    m = mm["m"]
    is_mount = np.array([b["kind"] == "mount" for b in mm["bodies"]])
    el = is_mount[m["body"]]
    tets = m["tets"][el]
    ids = np.unique(tets)
    cold = np.intersect1d(ids, np.unique(m["tets"][~el]))
    hot_ids = np.intersect1d(ids, mm["foot"])
    touch = {}
    for bi, b in enumerate(mm["bodies"]):
        if b["kind"] != "mount":
            n = len(np.intersect1d(cold, np.unique(m["tets"][m["body"] == bi])))
            if n:
                touch[b["group"]] = touch.get(b["group"], 0) + n
    job = f"fd_h{mm['hmax']:g}_T5_conduction"
    S.RUN.mkdir(parents=True, exist_ok=True)
    with open(S.RUN / f"{job}.inp", "w") as f:
        f.write(f"*HEADING\nFT frame drift {job}\n*NODE, NSET=NALL\n")
        np.savetxt(f, np.column_stack([ids, m["xyz"][m["idx"][ids]]]), fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter=",")
        f.write("*ELEMENT, TYPE=DC3D10, ELSET=EALL\n")
        np.savetxt(f, np.column_stack([np.arange(1, len(tets) + 1), tets]), fmt="%d", delimiter=",")
        f.write("*MATERIAL, NAME=AL\n*CONDUCTIVITY\n167.\n*DENSITY\n2.7e-9\n*SPECIFIC HEAT\n8.96e8\n"
                "*SOLID SECTION, ELSET=EALL, MATERIAL=AL\n" + S.nset("HOT", hot_ids) + S.nset("COLD", cold)
                + "*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL,0.\n"
                + f"*STEP\n*HEAT TRANSFER, STEADY STATE\n1.,1.\n*BOUNDARY\nHOT,11,11,{hot}\nCOLD,11,11,0.\n*NODE FILE\nNT\n*END STEP\n")
    t = S.run_ccx(job)
    blk = [x for x in S.read_frd(job) if x["name"] == "NDTEMP"][-1]
    lut = np.zeros(int(m["ntags"].max()) + 1)
    lut[blk["ids"]] = blk["vals"][:, 0]
    tv = lut[ids]
    info = dict(job=job, ccx_s=round(t, 1), mount_nodes=int(len(ids)), hot_nodes=int(len(hot_ids)), cold_nodes=int(len(cold)),
                cold_nodes_shared_with=touch, mount_dT_K=dict(min=float(tv.min()), mean=float(tv.mean()), max=float(tv.max())))
    return lut, info


def case_fn(case, mm, lut=None):
    m = mm["m"]
    is_mount = np.array([b["kind"] == "mount" for b in mm["bodies"]])
    mount_z = m["xyz"][m["idx"][np.unique(m["tets"][is_mount[m["body"]]])], 2]
    z0, z1 = float(mount_z.min()), float(mount_z.max())
    yf = float(np.mean([p["c"][1] for p in mm["posts"] if p["front"]]))
    yb = float(np.mean([p["c"][1] for p in mm["posts"] if not p["front"]]))
    conv = dict(mount_z_mm=[round(z0, 1), round(z1, 1)], front_posts_y_mm=round(yf, 1), back_posts_y_mm=round(yb, 1))

    def fn(b, ids, xyz):
        k = b["kind"]
        if case == "T1":
            return 5.0
        if case in ("T2", "T3"):
            if k == "mount" and case == "T3":
                return 12.0 - 6.0 * np.clip((xyz[:, 2] - z0) / (z1 - z0), 0.0, 1.0)
            return 8.0 if k in ("beam", "mount") else 2.0
        if case == "T4":
            if k == "post":
                return 4.0 if b["front"] else 0.0
            if k == "brace":
                return 4.0 * np.clip((yb - xyz[:, 1]) / (yb - yf), 0.0, 1.0)
            return 2.0
        if case == "T5":
            return lut[ids] if k == "mount" else 0.0
        raise KeyError(case)
    return fn, conv


# --------------------------------------------------------------------------------------------
# CalculiX static step (thermal or gravity), head motion and spot error
# --------------------------------------------------------------------------------------------
def run_static(mm, job, dT=None, gravity=False):
    m = mm["m"]
    ref, rot, cm = mm["ref"], mm["rot"], mm["cm"]
    extra = (f"*NODE, NSET=REFS\n{ref},{cm[0]:.6f},{cm[1]:.6f},{cm[2]:.6f}\n{rot},{cm[0]:.6f},{cm[1]:.6f},{cm[2]:.6f}\n"
             + S.nset("FOOT", mm["foot"]) + S.nset("FEET", mm["feet"])
             + f"*RIGID BODY, NSET=FOOT, REF NODE={ref}, ROT NODE={rot}\n")
    if gravity:
        extra += f"*ELEMENT, TYPE=MASS, ELSET=MHEAD\n{len(m['tets']) + 1},{ref}\n*MASS, ELSET=MHEAD\n{mm['mass_t']}\n"
    extra += f"*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL,{T_REF}\nREFS,{T_REF}\n"
    path = S.write_model(job, m, mm["mats"], extra)
    txt = path.read_text()
    for k in np.unique(m["body"]):                            # *EXPANSION into each body's material
        sec = f"*SOLID SECTION, ELSET=B{k}, MATERIAL=M{k}\n"
        assert txt.count(sec) == 1, sec
        txt = txt.replace(sec, f"*EXPANSION, ZERO={T_REF}\n{alpha_of(mm['mats'][int(k)]['label']):.6e}\n" + sec)
    step = "*STEP\n*STATIC, SOLVER=SPOOLES\n*BOUNDARY\nFEET,1,3\n"
    if gravity:
        step += f"*DLOAD\nEALL,GRAV,9810.,0.,0.,-1.\n*CLOAD\n{ref},3,{-mm['mass_t'] * S.G:.6g}\n"
    if dT is not None:
        buf = io.StringIO()
        np.savetxt(buf, np.column_stack([m["ntags"], T_REF + dT]), fmt=["%d", "%.5f"], delimiter=",")
        step += "*TEMPERATURE\n" + buf.getvalue()
    else:                                                     # *EXPANSION needs a final temperature: none changes
        step += f"*TEMPERATURE\nNALL,{T_REF}\n"
    step += "*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n"
    path.write_text(txt + step)
    t = S.run_ccx(job)
    log = (S.RUN / f"{job}.log").read_text()
    warn = sorted({l.strip() for l in log.splitlines() if "WARNING" in l.upper() or "singular" in l.lower() or "zero pivot" in l.lower()})
    b = S.read_frd(job)
    D = [x for x in b if x["name"] == "DISP"][-1]
    U = S.field(m, D, 3)
    vm = S.von_mises(S.field(m, [x for x in b if x["name"] == "STRESS"][-1], 6))
    u_ref, th = S.rigid_fit(m, U, mm["foot"], cm)
    rows = m["idx"][mm["foot"]]
    resid = np.linalg.norm(U[rows] - (u_ref + np.cross(th, m["xyz"][rows] - cm)), axis=1)

    def rigid_point(pt):                                      # as ft_struct.gantry_model_case
        return np.asarray(u_ref) + np.cross(th, np.asarray(pt) - cm)
    u_bed, u_lens = rigid_point(mm["bed"]), rigid_point(mm["lens_bot"])
    rot_node = S.node_value(D, rot)
    ref_node = S.node_value(D, ref)
    umag = np.linalg.norm(U, axis=1)
    j = int(np.argmax(umag))
    th_u = np.asarray(th) * 1e6
    return dict(spot_dx_um=round(float(u_bed[0] * 1e3), 2), spot_dy_um=round(float(u_bed[1] * 1e3), 2),
                focus_dz_um=round(float(u_bed[2] * 1e3), 2), tilt_urad=th_u.round(2).tolist(),
                tilt_xy_urad=round(float(np.hypot(th_u[0], th_u[1])), 2),
                head_cm_u_um=(np.asarray(u_ref) * 1e3).round(2).tolist(), lens_bottom_u_um=(u_lens * 1e3).round(2).tolist(),
                check_ref_node_u_um=None if ref_node is None else (np.asarray(ref_node[:3]) * 1e3).round(2).tolist(),
                check_rot_node_urad=None if rot_node is None else (np.asarray(rot_node[:3]) * 1e6).round(2).tolist(),
                footprint_fit_residual_um=dict(rms=round(float(np.sqrt((resid ** 2).mean()) * 1e3), 4), max=round(float(resid.max() * 1e3), 4)),
                frame_u_max_um=round(float(umag.max() * 1e3), 1), frame_u_max_at_mm=m["xyz"][j].round(0).tolist(),
                vm_max_MPa=round(float(vm.max()), 2), ccx_s=round(t, 1), ccx_warnings=warn[:10])


def mesh_info(mm):
    m = mm["m"]
    return dict(hmax_mm=mm["hmax"], hmin_mm=1.5, curvature=8, nodes=int(len(m["ntags"])), elements=int(len(m["tets"])),
                element="C3D10", mesh_s=round(mm["t_mesh"], 1), foot_nodes=int(len(mm["foot"])), feet_nodes=int(len(mm["feet"])),
                bodies=int(len(mm["bodies"])), **mm["how"])


def main():
    t_all = time.time()
    R = dict(question="FT-1: the laser spot's drift on the bed from thermal expansion of the scan-head gantry (issue 424, Q4)",
             script=rel(__file__), model=f"{rel(ANALYSIS / 'fea' / 'ft_struct.py')} case 4c_model, P['gantry'] = {G3!r} (the README's frame "
             "to build and the CAD default), geometry and bonded mesh via " + rel(ANALYSIS / "fea" / "ft_joints.py") + " g3_geometry/mesh_model",
             utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), commit=S.model_commit(), solver="CalculiX 2.21, SPOOLES, OMP_NUM_THREADS="
             + os.environ.get("OMP_NUM_THREADS", "?"), t_ref_C=T_REF, cases=CASES)
    mm = build_model(HMAX)
    labels = sorted({b["label"] for b in mm["bodies"]})
    R["materials"] = {lb: dict(alpha_per_K=alpha_of(lb), bodies=sum(b["label"] == lb for b in mm["bodies"])) for lb in labels}
    R["bodies"] = [dict(group=b["group"], kind=b["kind"], body=b["body"], material=b["label"]) for b in mm["bodies"]]
    R["conventions"] = dict(axes="x along the cross-beams, y fore-aft, z up; z = 0 the bed's top (CAD model, mm)",
                            front="-y (away from the box door's hinge)", door_hinge_axis_yz_mm=[round(v, 1) for v in mm["hinge_yz"]],
                            posts=mm["posts"], bed_point_mm=mm["bed"].tolist(), lens_bottom_mm=mm["lens_bot"].round(1).tolist(),
                            head_cm_mm=mm["cm"].round(1).tolist(), head_bottom_above_bed_mm=S.LENS["flange_z"],
                            head_bbox_mm=[round(v, 1) for v in mm["head"]["hbb"]],
                            spot="u_bed = u_cm + theta x (bed - cm): dx, dy the spot's shift on the bed, dz the focus shift (+ = up)",
                            boundary="post feet and the diagonals' held lower ends fixed in x, y, z; bench and base rails rigid at 22 C; "
                                     "gravity off; head rigid (non-expanding) on its footprint")
    R["mesh"] = mesh_info(mm)
    if "t" in _GEO:
        R["mesh"]["cad_build_s"] = round(_GEO["t"], 1)
    res = {}
    lut, R["T5_conduction"] = conduction_field(mm)
    for case in CASES:
        fn, conv = case_fn(case, mm, lut)
        dT, orphans = nodal_dT(mm, fn)
        r = run_static(mm, f"fd_h{HMAX:g}_{case}", dT=dT)
        r.update(dT_K=dict(min=round(float(dT.min()), 3), mean=round(float(dT.mean()), 3), max=round(float(dT.max()), 3)), orphan_nodes=orphans)
        if case in ("T3", "T4"):
            r["convention"] = conv
        res[case] = r
        print(f"  {case}: spot dx {r['spot_dx_um']:+.2f} dy {r['spot_dy_um']:+.2f} dz {r['focus_dz_um']:+.2f} um, tilt {r['tilt_urad']} urad, "
              f"ccx {r['ccx_s']:.0f} s", flush=True)
        R["results"] = res
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(R, indent=1))
    if HMAX_FINE and HMAX_FINE != HMAX:
        try:
            mf = build_model(HMAX_FINE)
        except RuntimeError as e:
            mf = None
            R["mesh_check"] = dict(case="T2", failed=str(e))
    if HMAX_FINE and HMAX_FINE != HMAX and mf is not None:
        fn, _ = case_fn("T2", mf)
        dT, orphans = nodal_dT(mf, fn)
        r = run_static(mf, f"fd_h{HMAX_FINE:g}_T2", dT=dT)
        base = res["T2"]
        keys = ("spot_dx_um", "spot_dy_um", "focus_dz_um")
        R["mesh_check"] = dict(case="T2", coarse=dict(mesh=R["mesh"], **{k: base[k] for k in keys}, tilt_urad=base["tilt_urad"]),
                               fine=dict(mesh=mesh_info(mf), **{k: r[k] for k in keys}, tilt_urad=r["tilt_urad"], ccx_s=r["ccx_s"]),
                               change_um={k: round(r[k] - base[k], 2) for k in keys},
                               change_tilt_urad=(np.asarray(r["tilt_urad"]) - np.asarray(base["tilt_urad"])).round(2).tolist(), fine_full=r)
        print(f"  mesh check T2 h{HMAX_FINE:g}: spot dx {r['spot_dx_um']:+.2f} dy {r['spot_dy_um']:+.2f} dz {r['focus_dz_um']:+.2f} um, "
              f"tilt {r['tilt_urad']} urad", flush=True)
    g = run_static(mm, f"fd_h{HMAX:g}_G0_gravity", gravity=True)
    ref = json.loads((ANALYSIS / "out" / "fea" / "struct.json").read_text())["4c"]["variants"].get("model_" + G3, {})
    g["struct_json_reference"] = dict(gravity=ref.get("gravity"), run=ref.get("run"))
    R["gravity_check"] = g
    print(f"  G0 gravity: spot {g['spot_dx_um']:+.2f} {g['spot_dy_um']:+.2f} dz {g['focus_dz_um']:+.2f} um, tilt {g['tilt_urad']} urad "
          f"(struct.json {ref.get('gravity', {}).get('beam_error_at_bed_um')}, {ref.get('gravity', {}).get('focus_shift_um')}, "
          f"{ref.get('gravity', {}).get('tilt_urad')})", flush=True)
    OUT.write_text(json.dumps(R, indent=1))
    R["wall_s"] = round(time.time() - t_all)
    OUT.write_text(json.dumps(R, indent=1))
    print(f"wrote {rel(OUT)} ({R['wall_s']} s)")


if __name__ == "__main__":
    main()
