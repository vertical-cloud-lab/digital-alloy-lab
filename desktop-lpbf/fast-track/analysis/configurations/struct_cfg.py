"""Configuration comparison, structure (CalculiX 2.21): the T-slot gantry with the scan head on MK-09 (PR 294, 2026-12-11).

Wraps analysis/fea/ft_joints.py and ft_struct.py without editing them: the same gantry model (every member meshed on
its own, bolted joints as rigid patches joined by springs; or every member fused, "bonded"), with these additions:

  * mount options, built from the model's own MK-09 solids:
      asdrawn       the model as drawn (since PR 364: the two gussets over the input stack are trapezoids)
      fullgussets   the three gussets as full triangles (MK-09 before PR 364's gusset fix)
      nogussets     no gussets at all (a bound)
      flat          the flat study's stock thicknesses (flat/README.md): flange plate and top flange 1/2 in. (12.7, were
                    12), gussets 3/8 in. (9.53, were 8), far-side plate 3/8 in. (9.53, was 10), brackets from bought
                    1-1/2 x 1 x 3/16 in. angle; the plate's outer face, its brackets and the gussets 0.7 mm further -x
      split         the entrance-side mount as separate pieces (flange plate + brackets, top flange, each gusset) joined
                    by springs of joint class 'tnut' (the flat study's T-nut-slot joints); the plate stops under the top
                    flange, as the flat piece does
      far12         the far-side plate in 1/2 in. (the flat README's option)
    combined with '+', e.g. 'flat+fullgussets', 'flat+split'
  * frame options: g3 (the model's default, P['gantry'] = 'four_post_braced_front_g3') and g4b (g3 + the lower front and
    the back portal diagonal, ft_joints' 'front_lower_back_g4b')
  * a static job on the same mesh: unit forces and moments on the head (rigid body, at its center of mass) give its 6 x 6
    compliance, and one step applies gravity (the frame's own weight and the head's 7.14 kg); any load on the head
    (a collimator's weight, a fiber's pull at the collimator) is then a product with that matrix (struct_report.py)
  * extra point masses on the head body for the modal job (a collimator module; the vendor-true payload of FIDELITY.md)

Nothing is written to analysis/out/fea/: ft_joints' JSON path and save_run are redirected to scratch.

Run (1 core):  /tmp/venv/bin/python desktop-lpbf/fast-track/analysis/configurations/struct_cfg.py run <stage> [<stage> ...]
Stages: see STAGES. Each finished case writes /tmp/cfg-struct/cases/<key>.json (env CFG_STRUCT_SCRATCH) and then
struct_report.py rewrites analysis/out/configurations/struct/results.json. A case whose JSON exists is skipped.
CFG_STRUCT_OLDCAD=<folder> runs an older cad/ft_model.py (and what it imports) from that folder; keys start 'old_'.
Needs trimesh and rtree (ft_joints) and shapely (the model); a folder <scratch>/pylib is added to sys.path if present.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import resource
import subprocess
import sys
import time

SCRATCH = pathlib.Path(os.environ.get("CFG_STRUCT_SCRATCH", "/tmp/cfg-struct"))
os.environ.setdefault("FT_STRUCT_RUN", str(SCRATCH / "run"))
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("CCX_NPROC_EQUATION_SOLVER", "1")
HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
if (SCRATCH / "pylib").is_dir():
    sys.path.append(str(SCRATCH / "pylib"))
OLDCAD = os.environ.get("CFG_STRUCT_OLDCAD")
if OLDCAD:
    sys.path.insert(0, OLDCAD)
    import ft_model  # noqa: F401,E402  (ft_struct's own import then finds this one)
sys.path.insert(0, str(FT / "analysis" / "fea"))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import ft_struct as S  # noqa: E402
import ft_joints as J  # noqa: E402

M, P = S.M, S.P
CASES_DIR = SCRATCH / "cases"
MODEL_TAG = "old" if OLDCAD else "cur"
JMIN = int(os.environ.get("CFG_JMIN", "0"))                        # see build_model
JSUF = f"_jmin{JMIN}" if JMIN else ""
# never touch the committed FEA results
S.OUT = J.OUT = SCRATCH / "out-fea"
J.JSON = S.OUT / "struct-joints.json"
J.save_run = lambda *a, **k: None
IN = 25.4
V = cq.Vector
CCX_MEM_KB = int(os.environ.get("CFG_CCX_MEM_KB", "3800000"))     # ulimit -v for ccx
F_UNIT, M_UNIT = 100.0, 1.0e4                                      # N and N mm of the unit load cases
WD = 297.0                                                         # mm, lens to bed (296-298 in the model)

_build0, _bcache = M.build, {}
KEEP = ("Gantry", "Brace pivot", "Scan-head flange plate", "Flange-to-beam angle brackets", "Head-plate", "Head far-side", "Far-side support",
        "SCANLAB hurrySCAN", "LINOS F-Theta", "Collimator")


class _Part:
    def __init__(self, name, shape):
        self.name, self.shape = name, shape


def _build(*a, **k):
    """ft_model.build, once per process; the parts this study uses are also kept as BREP files in scratch (keyed by the
    model file's hash), so that later processes skip the full build (2-3 min)."""
    key = repr((a, sorted(k.items())))
    if key in _bcache:
        return _bcache[key]
    sha = hashlib.sha256(pathlib.Path(M.__file__).read_bytes()).hexdigest()[:12]
    cdir = SCRATCH / "parts" / f"{MODEL_TAG}-{sha}-{'-'.join(map(str, a))}"
    t0 = time.time()
    if (cdir / "names.json").exists() and not k:
        parts = [_Part(n, cq.Shape.importBrep(str(cdir / fn))) for n, fn in json.loads((cdir / "names.json").read_text())]
        print(f"  ft_model parts from {cdir.name}: {len(parts)} parts, {time.time() - t0:.0f} s", flush=True)
    else:
        parts = _build0(*a, **k)
        print(f"  ft_model.build{a}: {time.time() - t0:.0f} s", flush=True)
        if not k:
            cdir.mkdir(parents=True, exist_ok=True)
            names = []
            for i, p_ in enumerate(parts):
                if p_.name.startswith(KEEP):
                    p_.shape.exportBrep(str(cdir / f"p{i}.brep"))
                    names.append((p_.name, f"p{i}.brep"))
            (cdir / "names.json").write_text(json.dumps(names))
    _bcache[key] = parts
    return parts


M.build = _build

_jc0 = J.joint_class


def _joint_class(ka, kb):
    """'tnut': two pieces of the split head mount touching (the flat study's T-nut-slot joints). 'pivot': an end of a brace
    that the model draws on an 80/20 14014 pivot (see fix_braces); it takes the 'brace' stiffness unless a case sets its own."""
    if ka == "mount" and kb == "mount":
        return "tnut"
    if "brace_pivot" in (ka, kb):
        return "pivot"
    return _jc0(ka, kb)


J.joint_class = _joint_class


# --------------------------------------------------------------------------------------------
# stiffness cases (ft_joints.SWEEP's, by short names) and the T-nut class
# --------------------------------------------------------------------------------------------
STIFF = {
    "rigid": J.SWEEP["stiff"],                         # rigid springs: the joint model's stiff end
    "mid": J.SWEEP["kr3e6_kt2e4"],                     # single brackets, middle (3 kN m/rad, 20 kN/mm), feet fixed:
                                                       # the case struct.md treats as realistic for g3 as drawn
    "soft": J.SWEEP["kr1e6_kt1e4"],                    # soft end of the single-bracket range
    "stiffend": J.SWEEP["kr1e7_kt5e4"],                # stiff end
    "mid_thick": J.SWEEP["kr3e6_kt2e4_base1e8"],       # middle, feet on thick plates (100 kN m/rad, 100 kN/mm)
    "mid_plate": J.SWEEP["kr3e6_kt2e4_base3e7"],       # middle, feet on bolted plates (30 kN m/rad, 50 kN/mm)
    "br": J.SWEEP["kr3e6_braces1e8"],                  # brace ends stiffened (100 kN m/rad, 100 kN/mm), feet fixed
    "br_thick": J.SWEEP["kr3e6_braces1e8_base1e8"],    # ... feet on thick plates: g4b's 61.6 Hz case
    "br_plate": J.SWEEP["kr3e6_braces1e8_base3e7"],    # ... feet on bolted plates
}
# the same with the pivoted brace ends free to turn (1 N m/rad): a 14014 pivot is a pin, not a corner bracket
for _n in ("mid", "soft", "stiffend", "br", "br_thick"):
    _c = STIFF[_n]
    STIFF[_n + "_pinned"] = dict(_c, kr_by=dict(_c["kr_by"], pivot=1e3), kt_by=dict(_c["kt_by"], pivot=_c["kt_by"].get("brace", _c["kt"])))
TNUT = {                                               # per T-nut-slot joint (one interface): kr N mm/rad, kt N/mm
    "rigid": (J.STIFF, J.STIFF_T),
    "1e8": (1e8, 1e5),
    "1e7": (1e7, 5e4),
    "3e6": (3e6, 2e4),
    "1e6": (1e6, 1e4),
    "1e3": (1e3, 10.0),                                # a probe: 1,000 times softer than the soft end
}


def stiff_case(name, tnut=None):
    st = STIFF[name]
    st = dict(st, kr_by=dict(st["kr_by"]), kt_by=dict(st["kt_by"]))
    if tnut is not None:
        st["kr_by"]["tnut"], st["kt_by"]["tnut"] = TNUT[tnut]
    return st


# --------------------------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def bbl(shape):
    b = shape.BoundingBox()
    return [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]


def grow(shape, v):
    """The shape swept by the small shift v: its union with a shifted copy (v smaller than the shape's thickness)."""
    return shape.fuse(shape.translate(V(*v))).clean()


def frame_extra(frame):
    if frame == "g3":
        return ()
    posts = J.g3_geometry()["posts"]
    yf = np.mean([g["c"][1] for g in posts if g["c"][1] < 0])
    yb = np.mean([g["c"][1] for g in posts if g["c"][1] > 0])
    xl = np.mean([g["c"][0] for g in posts if g["c"][0] < 0])
    xr = np.mean([g["c"][0] for g in posts if g["c"][0] > 0])
    return tuple(J.VARIANTS[{"g4b": "front_lower_back_g4b", "g4": "portals_braced"}[frame]](yf, yb, xl, xr))


def fix_braces(geo):
    """Since #350 (merged with PR 364) the model draws the side diagonals and the back knee braces cut square between
    80/20 14014 pivots, so those profiles stop 40-60 mm short of the posts and beams. ft_joints.g3_geometry() runs each
    brace on by 20 mm, which reached the members when the braces were drawn face to face; now it finds no joint there and
    the braces hang free (six modes near 0 Hz). Here each brace end that is not inside a post or beam is run on along
    its center line to the member's face and 20 mm into it, which restores what ft_joints did before. Those braces get
    kind 'brace_pivot', so their end joints are class 'pivot'. Returns what was changed."""
    G = geo["G"]
    boxes = [(g["name"], g["env"][1]) for g in G if g["kind"] in ("post", "beam")]
    r_in = (30.0 ** 4 - 64 * S.I_TSLOT / math.pi) ** 0.25 / 2

    def inside(p, tol=0.05):
        return any(all(b[2 * i] - tol <= p[i] <= b[2 * i + 1] + tol for i in range(3)) for _, b in boxes)

    def enter(p, u):
        best = None
        for name, b in boxes:
            t0, t1 = 0.0, 1e18
            for i in range(3):
                if abs(u[i]) < 1e-12:
                    if not (b[2 * i] <= p[i] <= b[2 * i + 1]):
                        t0, t1 = 1.0, 0.0
                        break
                else:
                    ta, tb = (b[2 * i] - p[i]) / u[i], (b[2 * i + 1] - p[i]) / u[i]
                    t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
            if t0 <= t1 and (best is None or t0 < best[0]):
                best = (t0, name)
        return best
    log = []
    for g in G:
        if g["kind"] != "brace":
            continue
        p0, p1 = np.array(g["env"][1][0], float), np.array(g["env"][1][1], float)
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        new = [p0.copy(), p1.copy()]
        for i, (p_, u) in enumerate(((p0, -d), (p1, d))):
            if inside(p_):
                continue
            e = enter(p_, u)
            if e is not None and e[0] < 150.0:
                new[i] = p_ + (e[0] + 20.0) * u
                log.append(dict(brace=g["name"], end=i, run_on_mm=round(e[0] + 20.0, 1), into=e[1]))
            else:
                log.append(dict(brace=g["name"], end=i, run_on_mm=None, into=None))
        if any(l_["brace"] == g["name"] and l_["run_on_mm"] for l_ in log):
            g["bodies"] = [(g["bodies"][0][0], J.rtube(new[0], new[1], r_in))]
            g["env"] = ("cyl", (new[0], new[1], 15.0))
            g["ends"] = (new[0].round(1).tolist(), new[1].round(1).tolist())
            g["kind"] = "brace_pivot"
    return log


def apply_mount(geo, mount):
    """Rebuild the two head-mount groups of ft_joints.g3_geometry() for a mount option. Returns a description."""
    opts = set(mount.split("+")) - {"asdrawn"}
    bad = opts - {"fullgussets", "nogussets", "flat", "split", "far12", "short"}
    if bad:
        raise ValueError(bad)
    G = geo["G"]
    near = next(g for g in G if g["kind"] == "mount" and "entrance" in g["name"])
    far = next(g for g in G if g["kind"] == "mount" and "far side" in g["name"])
    (n_fl, fl), (n_ang, ang), (n_tf, tf), (n_gs, gs) = near["bodies"]
    (n_fp, fp), (n_fb, fbr) = far["bodies"]
    al = S.MAT["al6061"]
    f0, t0, a0, x0b = bbl(fl), bbl(tf), bbl(ang), bbl(fp)
    gus = sorted(gs.Solids(), key=lambda s: s.Center().y)
    info = dict(mount=mount, as_drawn=dict(flange_plate_t=f0[1] - f0[0], top_flange_t=t0[5] - t0[4], far_plate_t=x0b[1] - x0b[0],
                                           gussets=[dict(y=round(s.Center().y, 2), t=round(bbl(s)[3] - bbl(s)[2], 3),
                                                         height_on_plate=round(bbl(s)[5] - bbl(s)[4], 2),
                                                         volume_mm3=round(s.Volume(), 1)) for s in gus]))
    if "fullgussets" in opts:
        wg = P["head_flange"] - 5.0
        gus = [cq.Workplane("XZ").polyline([(f0[0], t0[4]), (f0[0] - wg, t0[4]), (f0[0], f0[4])]).close().extrude(4.0, both=True).val()
               .translate(V(0, yg, 0)) for yg in sorted(P["head_gussets_y_g2"])]
    if "nogussets" in opts:
        gus = []
    if "flat" in opts:
        d = 0.5 * IN - (f0[1] - f0[0])                                 # the plate's outer face moves this far -x (0.7)
        fl = grow(fl, (-d, 0, 0))
        tf = grow(tf, (0, 0, 0.5 * IN - (t0[5] - t0[4])))
        g2 = []
        for s in gus:
            e = (0.375 * IN - (bbl(s)[3] - bbl(s)[2])) / 2
            g2.append(s.translate(V(0, e, 0)).fuse(s.translate(V(0, -e, 0))).clean().translate(V(-d, 0, 0)))
        gus = g2
        # MK-09c: bought angle 1-1/2 x 1 x 3/16 in., 30 long: the 1 in. leg on the plate, the 1-1/2 in. leg on the beam
        ta, la, lb_ = 0.1875 * IN, 1.0 * IN, 1.5 * IN
        xo, y0, y1, z0, z1 = f0[0] - d, f0[2], f0[3], a0[4], a0[5]
        ang = cq.Compound.makeCompound([
            box(xo - ta, xo, y1 - la, y1, z0, z1).fuse(box(xo - lb_, xo, y1 - ta, y1, z0, z1)).clean(),
            box(xo - ta, xo, y0, y0 + la, z0, z1).fuse(box(xo - lb_, xo, y0, y0 + ta, z0, z1)).clean()])
        tfar = (0.5 if "far12" in opts else 0.375) * IN
        xf0 = x0b[0]
        fp = box(xf0, xf0 + tfar, x0b[2], x0b[3], x0b[4], x0b[5]).intersect(grow(fp, (max(tfar - (x0b[1] - x0b[0]), 0.0) + 1e-9, 0, 0))
                                                                             if tfar > x0b[1] - x0b[0] else fp)
        xf1 = xf0 + tfar
        fbr = cq.Compound.makeCompound([
            box(xf1, xf1 + ta, y1 - la, y1, z0, z1).fuse(box(xf1, xf1 + lb_, y1 - ta, y1, z0, z1)).clean(),
            box(xf1, xf1 + ta, y0, y0 + la, z0, z1).fuse(box(xf1, xf1 + lb_, y0, y0 + ta, z0, z1)).clean()])
    elif "far12" in opts:
        d12 = 0.5 * IN - (x0b[1] - x0b[0])
        fp = grow(fp, (d12, 0, 0))
        fbr = fbr.translate(V(d12, 0, 0))
    if "split" in opts:
        # the plate stops under the top flange (the flat piece MK-09a is 100 tall, with T-nut slots in its top edge)
        fb_ = bbl(fl)
        fl = fl.intersect(box(fb_[0] - 1, fb_[1] + 1, fb_[2] - 1, fb_[3] + 1, fb_[4] - 1, bbl(tf)[4]))
        new = [dict(name="head mount, entrance side: flange plate and angle brackets (MK-09a, c)", kind="mount",
                    bodies=[(n_fl, fl), (n_ang, ang)], mats=[al, al], env=("mesh", None)),
               dict(name="head mount, entrance side: top flange (MK-09d)", kind="mount", bodies=[(n_tf, tf)], mats=[al], env=("mesh", None))]
        for s in gus:
            new.append(dict(name=f"head mount, entrance side: gusset at y {s.Center().y:.1f} (MK-09e)", kind="mount",
                            bodies=[(f"gusset y {s.Center().y:.1f}", s)], mats=[al], env=("mesh", None)))
        i = G.index(near)
        G[i:i + 1] = new
    else:
        if "short" in opts:   # the split model's plate (stops under the top flange), but the mount kept as one fused group
            fb_ = bbl(fl)
            fl = fl.intersect(box(fb_[0] - 1, fb_[1] + 1, fb_[2] - 1, fb_[3] + 1, fb_[4] - 1, bbl(tf)[4]))
        near["bodies"] = [(n_fl, fl), (n_ang, ang), (n_tf, tf)] + ([(n_gs, cq.Compound.makeCompound(gus))] if gus else [])
        near["mats"] = [al] * len(near["bodies"])
    far["bodies"] = [(n_fp, fp), (n_fb, fbr)]
    b = bbl(fl)
    geo["head"]["fbb"] = tuple(b)
    geo["head"]["xbb"] = tuple(bbl(fp))
    info["built"] = dict(flange_plate_t=round(b[1] - b[0], 3), flange_plate_z=[round(b[4], 2), round(b[5], 2)],
                         top_flange_t=round(bbl(tf)[5] - bbl(tf)[4], 3), far_plate_t=round(bbl(fp)[1] - bbl(fp)[0], 3),
                         gussets=[dict(y=round(s.Center().y, 2), t=round(bbl(s)[3] - bbl(s)[2], 3),
                                       height_on_plate=round(bbl(s)[5] - bbl(s)[4], 2), volume_mm3=round(s.Volume(), 1)) for s in gus],
                         volumes_mm3=dict(flange_plate=round(fl.Volume(), 1), top_flange=round(tf.Volume(), 1),
                                          brackets=round(ang.Volume(), 1), far_plate=round(fp.Volume(), 1), far_brackets=round(fbr.Volume(), 1)))
    return info


def load_points(geo):
    """Points on the head body: its center of mass (as ft_joints), the lens center, the focus on the bed, the collimator's
    center and the fiber's exit (the collimator's end away from the head)."""
    h = geo["head"]
    mh, ml = S.HEAD["mass"], S.LENS["mass"]
    cm = (mh * h["c_head"] + ml * h["c_lens"]) / (mh + ml)
    L = M.levels("FT-1")
    lens_bot = float(L["lens_bot"])
    pts = dict(cm=cm.tolist(), c_head=np.asarray(h["c_head"]).tolist(), c_lens=np.asarray(h["c_lens"]).tolist(), lens_bot_z=lens_bot,
               bed=[float(h["c_lens"][0]), float(h["c_lens"][1]), lens_bot - WD], wd=WD)
    parts = M.build("FT-1")
    col = next((p for p in parts if p.name.startswith("Collimator (")), None)
    if col is not None:
        b = bbl(col.shape)
        c = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
        ext = np.array([b[1] - b[0], b[3] - b[2], b[5] - b[4]])
        ax = int(np.argmax(ext))
        ends = [c.copy(), c.copy()]
        ends[0][ax] -= ext[ax] / 2
        ends[1][ax] += ext[ax] / 2
        far_end = max(ends, key=lambda e: np.linalg.norm(e - np.asarray(h["c_head"])))
        boot = next((p for p in parts if p.name.startswith("Collimator strain relief")), None)
        if boot is not None:                         # the fiber leaves at the boot's far end
            bb_ = bbl(boot.shape)
            e2 = far_end.copy()
            e2[ax] = bb_[2 * ax + 1] if far_end[ax] > c[ax] else bb_[2 * ax]
            far_end = e2
        pts.update(collimator=c.tolist(), fiber_exit=far_end.tolist(), collimator_axis="xyz"[ax], collimator_part=col.name[:60],
                   collimator_bbox=[round(x, 2) for x in b])
    return pts


# --------------------------------------------------------------------------------------------
# meshes (the frame's members are meshed once per size and reused across mount options)
# --------------------------------------------------------------------------------------------
_mcache = {}


def _sig(g, hmax):
    out = [g["kind"], hmax]
    for _, s in g["bodies"]:
        out += [round(s.Volume(), 2)] + [round(x, 2) for x in bbl(s)]
    return tuple(out)


def build_model(frame, mount, h, bonded):
    t0 = time.time()
    geo = J.g3_geometry(frame_extra(frame))
    J.geo_cache["geo"] = geo
    blog = fix_braces(geo)
    minfo = apply_mount(geo, mount)
    minfo["braces_run_on"] = blog
    G = geo["G"]
    tag = f"{MODEL_TAG}_{frame}_{mount.replace('+', '-')}_h{h:g}"
    mats = [mt for g in G for mt in g["mats"]]
    if bonded:
        bl = [b for g in G for b in g["bodies"]]
        try:
            m = S.mesh_bodies(bl, f"{tag}_bonded", hmax=h, hmin=1.5, curv=8)
        except Exception as e:  # noqa: BLE001
            # on the model after PR 364 (pivoted braces run on into the posts) HXT fails on the fused volume and
            # ft_struct's frontal fallback returns no tetrahedra; gmsh's Delaunay mesher (1) is tried next
            print(f"  bonded mesh failed with HXT/frontal ({str(e)[:120]}); retrying with Delaunay", flush=True)
            try:
                import gmsh
                gmsh.finalize()
            except Exception:  # noqa: BLE001
                pass
            m = S.mesh_bodies(bl, f"{tag}_bonded_d", hmax=h, hmin=1.5, curv=8, alg=1)
        joints = []
    else:
        meshes = []
        for gi, g in enumerate(G):
            key = _sig(g, h)
            if key not in _mcache:
                _mcache[key] = S.mesh_bodies(g["bodies"], f"{tag}_g{gi}", hmax=h, hmin=1.5, curv=8)
            meshes.append(_mcache[key])
        m = J.merge(meshes)
    foot = J.head_nodes(m, geo)
    feet = J.feet_nodes(m, geo)
    if not bonded:
        joints = J.find_joints(m, geo, np.union1d(foot, np.concatenate(list(feet.values()))))
        if JMIN:          # drop touches with fewer nodes than JMIN on a side (the h 9 mesh finds a 3-node touch of a knee brace)
            dropped = [j["cls"] for j in joints if min(len(j["A"]), len(j["B"])) < JMIN]
            joints = [j for j in joints if min(len(j["A"]), len(j["B"])) >= JMIN]
            print(f"  CFG_JMIN {JMIN}: dropped {len(dropped)} joints {dropped}", flush=True)
    cls = {}
    for j in joints:
        cls[j["cls"]] = cls.get(j["cls"], 0) + 1
    mdl = dict(frame=frame, mount=mount, h=h, bonded=bonded, geo=geo, m=m, mats=mats, foot=foot, feet=feet, joints=joints,
               minfo=minfo, pts=load_points(geo), joint_classes=cls, mesh_s=round(time.time() - t0),
               nodes=int(len(m["ntags"])), elements=int(len(m["tets"])), n_foot=int(len(foot)))
    print(f"  model {tag} {'bonded' if bonded else 'joints'}: {mdl['nodes']} nodes, {mdl['elements']} C3D10, {len(joints)} joints {cls}, "
          f"{len(foot)} head nodes, {mdl['mesh_s']} s", flush=True)
    return mdl


# --------------------------------------------------------------------------------------------
# CalculiX input (after ft_joints.write_inp, with a static job and extra masses)
# --------------------------------------------------------------------------------------------
LOADCASES = ("fx", "fy", "fz", "mx", "my", "mz", "grav")


def write_inp(job, mdl, stiff, step, masses=(), nmodes=6, frd=False):
    m, mats, geo, foot, feet, joints = (mdl[k] for k in ("m", "mats", "geo", "foot", "feet", "joints"))
    S.RUN.mkdir(parents=True, exist_ok=True)
    ne = len(m["tets"])
    nxt = int(m["ntags"].max()) + 1
    ref, rot = nxt, nxt + 1
    nxt += 2
    hn, hm, htags, cm = J.head_mass_lines(geo, ref, nxt, ne + 1, True)
    nxt += 16
    el = ne + 1 + 16
    lines_nodes = [f"{ref},{cm[0]:.6f},{cm[1]:.6f},{cm[2]:.6f}\n{rot},{cm[0]:.6f},{cm[1]:.6f},{cm[2]:.6f}\n", hn]
    xtags, xm = [], []
    for p, kg in masses:
        lines_nodes.append(f"{nxt},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}\n")
        xm.append(f"*ELEMENT, TYPE=MASS, ELSET=MX{el}\n{el},{nxt}\n*MASS, ELSET=MX{el}\n{kg * 1e-3:.6E}\n")
        xtags.append(nxt)
        nxt += 1
        el += 1
    lines_extra = [S.nset("FOOT", list(foot) + htags + xtags), f"*RIGID BODY, NSET=FOOT, REF NODE={ref}, ROT NODE={rot}\n", hm] + xm
    lines_bc = []
    springs = {}

    def add_spring(name, dof, k, n1, n2=None):
        springs.setdefault((name, dof, k, n2 is None), []).append((n1, n2))
    if stiff is None or stiff.get("kr_base") is None:
        lines_extra.append(S.nset("FEET", np.unique(np.concatenate(list(feet.values())))))
        lines_bc.append("FEET,1,3\n")
    else:
        for k_, ids in feet.items():
            c = m["xyz"][m["idx"][ids]].mean(0)
            r1, r2 = nxt, nxt + 1
            nxt += 2
            lines_nodes.append(f"{r1},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}\n{r2},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}\n")
            lines_extra.append(S.nset(f"FT{k_}", ids) + f"*RIGID BODY, NSET=FT{k_}, REF NODE={r1}, ROT NODE={r2}\n")
            for d in (1, 2, 3):
                add_spring("BT", d, stiff["kt_base"], r1)
                add_spring("BR", d, stiff["kr_base"], r2)
    if stiff is not None:
        for j, jt in enumerate(joints):
            refs = []
            for side in ("A", "B"):
                r1, r2 = nxt, nxt + 1
                nxt += 2
                c = jt["c"]
                lines_nodes.append(f"{r1},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}\n{r2},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}\n")
                lines_extra.append(S.nset(f"J{j}{side}", jt[side]) + f"*RIGID BODY, NSET=J{j}{side}, REF NODE={r1}, ROT NODE={r2}\n")
                refs.append((r1, r2))
            cls = jt["cls"]                      # a pivot joint takes the brace value unless the case sets its own
            kr = stiff["kr_by"].get(cls, stiff["kr_by"].get("brace", stiff["kr"]) if cls == "pivot" else stiff["kr"])
            kt = stiff["kt_by"].get(cls, stiff["kt_by"].get("brace", stiff["kt"]) if cls == "pivot" else stiff["kt"])
            for d in (1, 2, 3):
                add_spring("JT", d, kt, refs[0][0], refs[1][0])
                add_spring("JR", d, kr, refs[0][1], refs[1][1])
    for i, ((name, dof, k, one), pairs) in enumerate(sorted(springs.items(), key=lambda kv: str(kv[0]))):
        es = f"S{name}{dof}_{i}"
        lines_extra.append(f"*ELEMENT, TYPE={'SPRING1' if one else 'SPRING2'}, ELSET={es}\n")
        for n1, n2 in pairs:
            lines_extra.append(f"{el},{n1}\n" if one else f"{el},{n1},{n2}\n")
            el += 1
        lines_extra.append(f"*SPRING, ELSET={es}\n{dof}\n{k:.6E}\n" if one else f"*SPRING, ELSET={es}\n{dof},{dof}\n{k:.6E}\n")
    eids = np.arange(1, ne + 1)
    W = (S.HEAD["mass"] + S.LENS["mass"]) * 1e-3 * S.G
    with open(S.RUN / f"{job}.inp", "w") as f:
        f.write("*HEADING\nFT " + job + "\n*NODE, NSET=NALL\n")
        np.savetxt(f, np.column_stack([m["ntags"], m["xyz"]]), fmt=["%d", "%.6f", "%.6f", "%.6f"], delimiter=",")
        f.write("".join(lines_nodes))
        for k in np.unique(m["body"]):
            sel = m["body"] == k
            f.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{k}\n")
            np.savetxt(f, np.column_stack([eids[sel], m["tets"][sel]]), fmt="%d", delimiter=",")
        f.write(f"*ELSET, ELSET=EALL, GENERATE\n1,{ne},1\n")
        f.write("".join(lines_extra))
        for lc in ("",) + LOADCASES:
            f.write(S.nset(f"HREF{lc.upper()}", [ref, rot]))
        for k in np.unique(m["body"]):
            mat = mats[int(k)]
            f.write(f"*MATERIAL, NAME=M{k}\n*ELASTIC\n{mat['E']},{mat['nu']}\n*DENSITY\n{mat['rho'] * 1e-12:.5e}\n")
            f.write(f"*SOLID SECTION, ELSET=B{k}, MATERIAL=M{k}\n")
        if lines_bc:
            f.write("*BOUNDARY\n" + "".join(lines_bc))
        if step == "modal":
            f.write(f"*STEP\n*FREQUENCY, SOLVER=SPOOLES\n{nmodes}\n*NODE PRINT, NSET=HREF\nU\n" + ("*NODE FILE\nU\n" if frd else "") + "*END STEP\n")
        else:
            for lc in LOADCASES:
                f.write("*STEP\n*STATIC, SOLVER=SPOOLES\n*CLOAD, OP=NEW\n")
                if lc == "grav":
                    f.write(f"{ref},3,{-W:.6f}\n*DLOAD\nEALL,GRAV,{S.G:.1f},0.,0.,-1.\n")
                else:
                    node, mag = (ref, F_UNIT) if lc[0] == "f" else (rot, M_UNIT)
                    f.write(f"{node},{'xyz'.index(lc[1]) + 1},{mag:.6f}\n")
                f.write(f"*NODE PRINT, NSET=HREF{lc.upper()}\nU\n*END STEP\n")
    return dict(ref=ref, rot=rot, cm=np.asarray(cm).tolist(), head_weight_N=W)


def run_ccx(job):
    t0 = time.time()
    r = subprocess.run(["bash", "-c", f"ulimit -v {CCX_MEM_KB}; exec ccx -i {job}"], cwd=S.RUN, env=dict(os.environ), capture_output=True, text=True)
    (S.RUN / f"{job}.log").write_text(r.stdout[-300000:] + r.stderr[-20000:])
    if "*ERROR" in r.stdout or r.returncode != 0 or not (S.RUN / f"{job}.dat").exists():
        tail = "\n".join([l for l in r.stdout.splitlines() if "ERROR" in l][:10]) or (r.stdout[-1500:] + r.stderr[-500:])
        raise RuntimeError(f"ccx failed for {job} (rc {r.returncode}):\n{tail}")
    return time.time() - t0


def read_dat_sets(job):
    """{set name: [block, ...]}, block = {node: [vx, vy, vz]}, in the order printed."""
    out, cur = {}, None
    with open(S.RUN / f"{job}.dat") as f:
        for l in f:
            if "displacements" in l and "for set" in l:
                cur = {}
                out.setdefault(l.split("for set")[1].split()[0], []).append(cur)
                continue
            p = l.split()
            if cur is not None and len(p) == 4:
                try:
                    cur[int(p[0])] = [float(x) for x in p[1:]]
                except ValueError:
                    cur = None
            elif cur is not None and p:
                cur = None
    return out


def cleanup(job, keep_frd=False):
    for ext in ("frd", "inp", "12d", "cvg", "sta", "eig"):
        p = S.RUN / f"{job}.{ext}"
        if p.exists() and not (keep_frd and ext == "frd"):
            p.unlink()


def modal(job, mdl, stiff, masses=(), frd=False):
    info = write_inp(job, mdl, stiff, "modal", masses, frd=frd)
    t = run_ccx(job)
    f = S.read_freqs(job)
    blocks = read_dat_sets(job).get("HREF", [])
    modes = []
    for k, b in enumerate(blocks[:len(f)]):
        modes.append(dict(f_hz=f[k], u_cm=b[info["ref"]], theta=b[info["rot"]]))
    if frd:
        m, geo, foot = mdl["m"], mdl["geo"], mdl["foot"]
        names = ("x (along the cross-beams)", "y (fore-aft)", "z (vertical)")
        ng = m.get("ngroup")
        for k, blk in enumerate([x for x in S.read_frd(job) if x["name"] == "DISP"][:len(modes)]):
            Um = S.field(m, blk, 3)
            ur, tr = S.rigid_fit(m, Um, foot, info["cm"])
            mag = np.linalg.norm(Um, axis=1)
            j = int(np.argmax(mag))
            modes[k].update(max_at=m["xyz"][j].round(0).tolist(), dominant_head_axis=names[int(np.argmax(np.abs(ur)))],
                            head_share=float(np.linalg.norm(ur) / (mag.max() + 1e-30)),
                            fit_u_cm=np.asarray(ur).tolist(), fit_theta=np.asarray(tr).tolist())
            if ng is not None:
                modes[k]["max_in"] = geo["G"][int(ng[j])]["name"]
    cleanup(job)
    return dict(freqs_hz=[round(x, 3) for x in f], modes=modes, ccx_s=round(t))


def static(job, mdl, stiff):
    info = write_inp(job, mdl, stiff, "static")
    t = run_ccx(job)
    sets = read_dat_sets(job)
    C = np.zeros((6, 6))
    for k, lc in enumerate(LOADCASES[:6]):
        b = sets[f"HREF{lc.upper()}"][-1]
        C[:, k] = np.array(b[info["ref"]] + b[info["rot"]]) / (F_UNIT if lc[0] == "f" else M_UNIT)
    g = sets["HREFGRAV"][-1]
    n_iter = {k: len(v) for k, v in sets.items()}
    cleanup(job)
    return dict(compliance=C.tolist(), compliance_units="rows u_x,u_y,u_z (mm), th_x,th_y,th_z (rad) of the head body at its center of mass; "
                "columns per unit F_x,F_y,F_z (N) there and M_x,M_y,M_z (N mm)",
                asym=float(np.abs(C - C.T).max() / np.abs(C).max()), gravity=dict(u_cm=g[info["ref"]], theta=g[info["rot"]]),
                head_weight_N=info["head_weight_N"], blocks_per_step=n_iter, ccx_s=round(t))


# --------------------------------------------------------------------------------------------
# cases
# --------------------------------------------------------------------------------------------
def case_key(mdl, sname, tnut=None, mass=None):
    k = f"{MODEL_TAG}_{mdl['frame']}_{mdl['mount'].replace('+', '-')}_h{mdl['h']:g}_{'bonded' if mdl['bonded'] else sname}"
    if tnut is not None:
        k += f"_tnut{tnut}"
    if mass:
        k += f"_m{mass}"
    return k + JSUF


def mass_spec(name, pts):
    """Extra point masses on the head body. 'c0.5' = 0.5 kg at the collimator's center; 'v' = the vendor-true payload
    (FIDELITY.md, 'What the head plate carries': 10.37 kg on MK-09 against the FEA's 7.14, the center of gravity 55.9 mm
    toward -x, 5.2 mm forward (-y) and 8.0 mm lower), as one point mass of 3.23 kg that moves the center of mass by that;
    'v+c1' = both."""
    out = []
    for tok in name.split("+"):
        if tok == "v":
            m0 = S.HEAD["mass"] + S.LENS["mass"]
            dm = 10.37 - m0
            off = np.array([-55.9, -5.2, -8.0]) * 10.37 / dm
            out.append(((np.array(pts["cm"]) + off).tolist(), dm))
        elif tok.startswith("c"):
            out.append((pts["collimator"], float(tok[1:])))
        else:
            raise ValueError(tok)
    return out


def run_case(mdl, sname, do=("modal", "static"), tnut=None, mass=None, frd=False):
    key = case_key(mdl, sname, tnut, mass)
    path = CASES_DIR / f"{key}.json"
    if path.exists() and not os.environ.get("CFG_FORCE"):
        print(f"  {key}: exists, skipped", flush=True)
        return
    stiff = None if mdl["bonded"] else stiff_case(sname, tnut)
    if stiff is not None and mdl["joint_classes"].get("tnut") and tnut is None:
        raise RuntimeError("split mount needs a tnut stiffness")
    r = dict(key=key, model=MODEL_TAG, frame=mdl["frame"], mount=mdl["mount"], h=mdl["h"], bonded=mdl["bonded"], stiff_name=None if mdl["bonded"] else sname,
             stiffness=stiff, tnut=tnut, mass=mass, nodes=mdl["nodes"], elements=mdl["elements"], n_joints=len(mdl["joints"]),
             joint_classes=mdl["joint_classes"], joints=J.describe_joints(mdl["geo"], mdl["joints"]), pts=mdl["pts"], minfo=mdl["minfo"],
             mesh_s=mdl["mesh_s"], gantry=M.P.get("gantry"), commit=S.model_commit(), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    try:
        masses = mass_spec(mass, mdl["pts"]) if mass else ()
        r["masses"] = [dict(at=[round(x, 2) for x in p], kg=round(kg, 3)) for p, kg in masses]
        if "modal" in do:
            r["modal"] = modal(key + "_modal", mdl, stiff, masses, frd)
        if "static" in do and not mass:
            r["static"] = static(key + "_static", mdl, stiff)
        r["status"] = "ok"
    except Exception as e:  # noqa: BLE001
        r["status"] = "failed"
        r["error"] = str(e)[:2000]
    r["peak_child_rss_mb"] = round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024)
    CASES_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, indent=1, default=float))
    tmp.rename(path)
    msg = r.get("modal", {}).get("freqs_hz", [])[:3]
    print(f"  {time.strftime('%H:%M:%S', time.gmtime())} {key}: {r['status']} {msg} modal {r.get('modal', {}).get('ccx_s')} s, static "
          f"{r.get('static', {}).get('ccx_s')} s{' ' + r.get('error', '')[:300] if r['status'] != 'ok' else ''}", flush=True)
    try:
        import struct_report
        struct_report.write_results(quiet=True)
    except Exception as e:  # noqa: BLE001
        print(f"  report failed: {e}", flush=True)


MASSES = ("c0.5", "c1", "c2", "v", "v+c0.5", "v+c1", "v+c2")

# stage -> [(frame, mount, h, bonded, [(stiffness, dict(do=..., tnut=..., mass=..., frd=...)), ...]), ...]
STAGES = {
    "smoke": [("g3", "asdrawn", 12, False, [("mid", dict(frd=True))])],
    "baseline": [
        ("g3", "asdrawn", 12, False, [("mid", dict(frd=True)), ("rigid", {}), ("soft", {}), ("stiffend", {}),
                                      ("mid_thick", dict(do=("modal",))), ("mid_plate", dict(do=("modal",)))]),
        ("g3", "asdrawn", 12, True, [("bonded", dict(frd=True))]),
        ("g4b", "asdrawn", 12, False, [("br_thick", dict(frd=True)), ("br", dict(do=("modal",))), ("br_plate", dict(do=("modal",)))]),
    ],
    "flat": [
        ("g3", "flat", 12, False, [("mid", {}), ("soft", dict(do=("modal",))), ("stiffend", dict(do=("modal",)))]),
        ("g4b", "flat", 12, False, [("br_thick", {})]),
        ("g3", "flat", 12, True, [("bonded", {})]),
    ],
    "gusset": [
        ("g3", "fullgussets", 12, False, [("mid", {})]),
        ("g4b", "fullgussets", 12, False, [("br_thick", {})]),
        ("g3", "fullgussets", 12, True, [("bonded", {})]),
        ("g3", "flat+fullgussets", 12, False, [("mid", {})]),
        ("g4b", "flat+fullgussets", 12, False, [("br_thick", {})]),
        ("g3", "nogussets", 12, False, [("mid", {})]),
    ],
    "loads": [
        ("g3", "asdrawn", 12, False, [("mid", dict(do=("modal",), mass=ms)) for ms in MASSES]),
        ("g4b", "asdrawn", 12, False, [("br_thick", dict(do=("modal",), mass=ms)) for ms in MASSES]),
    ],
    "tnut": [
        ("g3", "flat+split", 12, False, [("mid", dict(tnut=t)) for t in ("rigid", "1e8", "1e7", "3e6", "1e6")]),
        ("g4b", "flat+split", 12, False, [("br_thick", dict(tnut=t)) for t in ("rigid", "1e7", "3e6", "1e6")]),
        ("g3", "split", 12, False, [("mid", dict(tnut=t)) for t in ("rigid", "3e6")]),
    ],
    "conv": [
        ("g3", "asdrawn", 16, False, [("mid", {})]),
        ("g3", "asdrawn", 9, False, [("mid", {})]),
        ("g3", "asdrawn", 9, True, [("bonded", {})]),
        ("g3", "asdrawn", 16, True, [("bonded", {})]),
        ("g3", "asdrawn", 7, False, [("mid", {})]),
    ],
    "conv7b": [("g3", "asdrawn", 7, True, [("bonded", {})])],
    # the same cases split so that the minimum check (bolted, h 16 and 9) runs first
    "conv_a": [("g3", "asdrawn", 16, False, [("mid", {})]), ("g3", "asdrawn", 9, False, [("mid", {})])],
    "conv_b": [("g3", "asdrawn", 16, True, [("bonded", {})]), ("g3", "asdrawn", 9, True, [("bonded", {})])],
    "conv7": [("g3", "asdrawn", 7, False, [("mid", {})])],
    # run with CFG_JMIN=10: the same mesh check without touches of fewer than 10 nodes a side
    "conv_j9": [("g3", "asdrawn", 9, False, [("mid", {})])],
    "conv_j7": [("g3", "asdrawn", 7, False, [("mid", {})])],
    # the bonded mesh fails on the current model (overlapping facets where the braces run on into the posts), so the
    # stiff end of the range is the rigid-spring case; this adds it for the flat mount
    # why the split flat mount is 1 Hz above the fused one (see struct README)
    "tnut_probe": [("g3", "flat+split", 12, False, [("mid", dict(tnut="1e3"))])],
    "short": [("g3", "flat+short", 12, False, [("mid", {})]), ("g4b", "flat+short", 12, False, [("br_thick", dict(do=("modal",)))])],
    # the full head (10.37 kg) on the stiffer bolted frames
    "fullhead": [("g4b", "asdrawn", 12, False, [("stiffend", dict(do=("modal",), mass="v")), ("br", dict(do=("modal",), mass="v")),
                                                ("rigid", dict(do=("modal",), mass="v"))]),
                 ("g3", "asdrawn", 12, False, [("stiffend", dict(do=("modal",), mass="v")), ("rigid", dict(do=("modal",), mass="v"))])],
    # mesh checks of the other reported cases (run with CFG_JMIN=10, like the baseline's series)
    "conv16x": [("g3", "flat", 16, False, [("mid", {})]),
                ("g4b", "asdrawn", 16, False, [("br_thick", {}), ("br_thick", dict(do=("modal",), mass="v"))]),
                ("g3", "asdrawn", 16, False, [("mid", dict(do=("modal",), mass="v"))]),
                ("g3", "fullgussets", 16, False, [("mid", {})])],
    "conv9x": [("g3", "flat", 9, False, [("mid", {})]), ("g4b", "asdrawn", 9, False, [("br_thick", {})])],
    # round 3 of mesh checks (CFG_JMIN=10): the full head on g4b's stiffer joints, then every other reported case at 16 mm
    "conv_fh": [("g4b", "asdrawn", 16, False, [("br", dict(do=("modal",), mass="v")), ("stiffend", dict(do=("modal",), mass="v"))]),
                ("g4b", "asdrawn", 9, False, [("br", dict(do=("modal",), mass="v"))])],
    "conv16y": [("g4b", "asdrawn", 16, False, [("br_thick", dict(do=("modal",), mass=ms)) for ms in ("c0.5", "c1", "c2")]),
                ("g3", "asdrawn", 16, False, [("soft", {}), ("stiffend", {}), ("rigid", {})]
                 + [("mid", dict(do=("modal",), mass=ms)) for ms in ("c0.5", "c1", "c2")]),
                ("g3", "flat+split", 16, False, [("mid", dict(tnut=t)) for t in ("rigid", "1e6")])],
    # the split mount at 16 mm with every touch tied: its gusset-to-plate touches are real joints of 5 to 9 nodes a side
    "conv16s": [("g3", "flat+split", 16, False, [("mid", dict(tnut=t)) for t in ("rigid", "1e6")])],
    "flat_rigid": [("g3", "flat", 12, False, [("rigid", dict(do=("modal",)))])],
    "extra": [
        ("g3", "flat+far12", 12, False, [("mid", {})]),
        ("g4b", "flat+far12", 12, False, [("br_thick", {})]),
        ("g4b", "flat", 12, False, [("br_thick", dict(do=("modal",), mass=ms)) for ms in ("v", "v+c2")]),
        ("g3", "flat", 12, False, [("mid", dict(do=("modal",), mass="v"))]),
    ],
    # the model the repo's struct-joints.json was run on (CFG_STRUCT_OLDCAD): reproduces its numbers
    "old": [
        ("g3", "asdrawn", 12, False, [("mid", {})]),
        ("g4b", "asdrawn", 12, False, [("br_thick", dict(do=("modal",)))]),
        ("g3", "asdrawn", 12, True, [("bonded", dict(do=("modal",)))]),
    ],
}


def diag():
    """Posts, beams and brace ends as ft_joints.g3_geometry() finds them."""
    geo = J.g3_geometry()
    for g in geo["G"]:
        if g["kind"] in ("post", "beam"):
            print(f"  {g['kind']:5s} {g['name']:28s} box {[round(x, 1) for x in g['env'][1]]}")
    for g in geo["G"]:
        if g["kind"] == "brace":
            p0, p1 = g["env"][1][0], g["env"][1][1]
            print(f"  brace {g['name']:14s} {np.round(p0, 1).tolist()} -> {np.round(p1, 1).tolist()} L {np.linalg.norm(p1 - p0):.1f}")
    print("  held", [(np.round(a, 1).tolist(), np.round(b, 3).tolist()) for a, b in geo["held"]])
    for l_ in fix_braces(geo):
        print("  fix", l_)
    for g in geo["G"]:
        if g["kind"].startswith("brace"):
            p0, p1 = g["env"][1][0], g["env"][1][1]
            print(f"  fixed {g['kind']:12s} {g['name']:14s} {np.round(p0, 1).tolist()} -> {np.round(p1, 1).tolist()} L {np.linalg.norm(p1 - p0):.1f}")
    print("  head", {k: (np.round(v, 2).tolist() if hasattr(v, '__len__') else v) for k, v in geo["head"].items()})
    print("  pts", load_points(geo))
    for p_ in M.build("FT-1"):
        if p_.name.startswith(("Gantry braces", "Brace pivots", "Gantry knee braces")):
            for s_ in p_.shape.Solids():
                print(f"  {p_.name[:30]:30s} solid bbox {[round(x, 1) for x in bbl(s_)]} vol {s_.Volume():.0f}")


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "diag":
        return diag()
    if len(sys.argv) < 3 or sys.argv[1] != "run":
        raise SystemExit(__doc__)
    print(f"model: {MODEL_TAG} ({'CFG_STRUCT_OLDCAD' if OLDCAD else 'working tree'}), P['gantry'] = {M.P.get('gantry')}, commit {S.model_commit()}", flush=True)
    for stage in sys.argv[2:]:
        print(f"== stage {stage} {time.strftime('%H:%M:%S', time.gmtime())}", flush=True)
        for frame, mount, h, bonded, cases in STAGES[stage]:
            todo = [(s, o) for s, o in cases
                    if os.environ.get("CFG_FORCE") or not (CASES_DIR / (f"{MODEL_TAG}_{frame}_{mount.replace('+', '-')}_h{h:g}_"
                                                                          f"{'bonded' if bonded else s}"
                                                                          f"{'_tnut' + o['tnut'] if o.get('tnut') else ''}"
                                                                          f"{'_m' + o['mass'] if o.get('mass') else ''}{JSUF}.json")).exists()]
            if not todo:
                continue
            try:
                mdl = build_model(frame, mount, h, bonded)
            except Exception as e:  # noqa: BLE001
                print(f"  model {frame} {mount} h{h} {'bonded' if bonded else 'joints'} FAILED: {str(e)[:1500]}", flush=True)
                try:                 # a failed mesh leaves gmsh initialized, and every later mesh then fails too
                    import gmsh
                    gmsh.finalize()
                except Exception:  # noqa: BLE001
                    pass
                continue
            for s, o in todo:
                run_case(mdl, s, **o)
            del mdl
    print(f"== done {time.strftime('%H:%M:%S', time.gmtime())}", flush=True)


if __name__ == "__main__":
    main()
