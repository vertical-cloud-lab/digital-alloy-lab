"""CuDED-1 animation, part 1: the model's meshes, the collision world, the ID buffer and cameras (issue 469).

Reads the CAD exports (`custom-ded/cad/out/parts.json` and `parts/*.stl`, states 1-7; state 8, the robot variant,
is a separate scene and is not drawn). Every STL is in world mm at the home pose (Z carriage at 40 mm: nozzle tip
12 mm over the finished 40 mm wall); motion groups follow `parts.json["motion_groups"]`.

- `load_scene(cad)`: parts (name -> Part), split where a fused part has pieces that go in from different sides;
- `World`: python-fcl collision checks of a moving group against what is installed, the mover shrunk 0.3 mm,
  penetration found over 26 directions, 1.5 mm allowed (or a pair's own overlap at rest, as in the LPBF videos);
- `IDBuffer`: every part in its own flat color, offscreen, read back as labels: visible fractions, occluders,
  mating-feature points (after `desktop-lpbf/fast-track/video/visibility.py` on the PR 294 branch);
- `Cam`, `cam_at`, `cam_lerp`: cameras and eased moves.
"""
from __future__ import annotations

import json
import math
import re
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SHRINK_MM = 0.3          # the mover is shrunk this much before it is checked (faces that only touch do not count)
ALLOW_MM = 1.5           # penetration allowed along a path
DEEP_MM = 32.0           # deeper than this at rest: the pair is "contained" and not checked along the path
MUTE_TO = np.array([0.86, 0.87, 0.885])


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def T(t):
    M = np.eye(4)
    M[:3, 3] = t
    return M


def rot_z_about(px, py, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    M[:2, :2] = [[c, -s], [s, c]]
    M[:2, 3] = [px - c * px + s * py, py - s * px - c * py]
    return M


def apply(M, P):
    P = np.asarray(P, float)
    if M is None:
        return P
    return P @ M[:3, :3].T + M[:3, 3]


# ------------------------------------------------------------------------------------------------ parts
class Part:
    def __init__(self, name, V, F, rgb, state, group, sub, opacity=1.0, src=""):
        self.name = name
        self.V = np.asarray(V, float)
        self.F = np.asarray(F, np.int64).reshape(-1, 3)
        self.rgb = np.asarray(rgb, float)
        self.state, self.group, self.sub = state, group, sub
        self.op = opacity
        self.src = src
        self.lo, self.hi = self.V.min(0), self.V.max(0)
        self.spine_s = None            # per-vertex arc length for lines that grow along their spine
        self.spine_len = None
        self._pd = None
        self._tm = None

    @property
    def center(self):
        return (self.lo + self.hi) / 2

    @property
    def pd(self):
        if self._pd is None:
            import pyvista as pv
            faces = np.hstack([np.full((len(self.F), 1), 3, np.int64), self.F]).ravel()
            self._pd = pv.PolyData(self.V.astype(np.float32), faces)
        return self._pd

    @property
    def tm(self):
        if self._tm is None:
            import trimesh
            self._tm = trimesh.Trimesh(self.V, self.F, process=False)
        return self._tm


SPLIT = [r"^Lower-bay side and back skins"]         # fused pieces that go in from different sides
TRANSLUCENT = {r"^Laser-safety window 300": 0.55, r"^Cooling skid": 0.5}
LINES = [r"^Process fiber", r"^Main powder hose", r"^Exhaust hose", r"^Feeder \d outlet hose"]


def _spine(V, F):
    """Per-vertex arc length along a tube mesh made of rings (model.py's tube_mesh): BFS rings from one cap."""
    import trimesh
    m = trimesh.Trimesh(V, F, process=False)
    nb = m.vertex_neighbors
    val = np.array([len(n) for n in nb])
    caps = np.flatnonzero(val >= 10)
    if len(caps) != 2:
        return None, None, None
    dist = np.full(len(V), -1)
    q = deque([caps[0]])
    dist[caps[0]] = 0
    while q:
        k = q.popleft()
        for j in nb[k]:
            if dist[j] < 0:
                dist[j] = dist[k] + 1
                q.append(j)
    if (dist < 0).any():
        return None, None, None
    ring = dist.copy()
    nr = ring.max() + 1
    ctr = np.array([V[ring == r].mean(0) for r in range(nr)])
    seg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(ctr, axis=0), axis=1))]
    return seg[ring], seg[-1], (V[caps[0]], V[caps[1]])


def load_scene(cad):
    import trimesh
    cad = Path(cad)
    meta = json.loads((cad / "parts.json").read_text())
    parts = {}
    for rec in meta["parts"]:
        if rec["state"] > 7:
            continue
        m = trimesh.load(cad / rec["file"], force="mesh", process=True)
        X = np.asarray(rec.get("transform", np.eye(4)), float)
        V = np.asarray(m.vertices, float)
        if not np.allclose(X, np.eye(4)):
            V = apply(X, V)
        F = np.asarray(m.faces)
        op = 1.0
        for pat, o in TRANSLUCENT.items():
            if re.search(pat, rec["name"]):
                op = o
        rgb = hex2rgb(rec["color"])
        if any(re.search(p, rec["name"]) for p in SPLIT):
            for k, c in enumerate(trimesh.Trimesh(V, F, process=False).split(only_watertight=False)):
                nm = f"{rec['name']} [{k + 1}]"
                parts[nm] = Part(nm, c.vertices, c.faces, rgb, rec["state"], rec["motion_group"], rec["subsystem"], op)
            continue
        p = Part(rec["name"], V, F, rgb, rec["state"], rec["motion_group"], rec["subsystem"], op, rec.get("source", ""))
        if any(re.search(pat, rec["name"]) for pat in LINES):
            s, L, ends = _spine(V, F)
            if s is not None:
                p.spine_s, p.spine_len, p.spine_ends = s, L, ends
        parts[p.name] = p
    return parts, meta


def pick(parts, pats, taken=()):
    out = []
    for pat in pats:
        for n in parts:
            if n not in taken and n not in out and re.search(pat, n):
                out.append(n)
    return out


# ------------------------------------------------------------------------------------------------ collisions
DIRS26 = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)],
                  float)
DIRS26 /= np.linalg.norm(DIRS26, axis=1)[:, None]


def shrink(V, F, s):
    """Each vertex moved inward so that every face next to it moves about s: least squares on the distinct normals
    of its faces (a box corner moves s along each of its three faces)."""
    V = np.asarray(V, float)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ln = np.linalg.norm(fn, axis=1)
    ok = ln > 1e-12
    fn[ok] /= ln[ok][:, None]
    out = V.copy()
    vf = [[] for _ in range(len(V))]
    for fi, f in enumerate(F):
        if ok[fi]:
            for v in f:
                vf[v].append(fi)
    for v, fl in enumerate(vf):
        if not fl:
            continue
        N = np.unique(np.round(fn[fl], 3), axis=0)
        d, *_ = np.linalg.lstsq(N, -s * np.ones(len(N)), rcond=None)
        n = np.linalg.norm(d)
        if n > 3 * s:
            d *= 3 * s / n
        out[v] = V[v] + d
    return out


class World:
    """What is installed, as python-fcl BVH models at their world poses, and checks for a moving group."""

    def __init__(self, parts):
        import fcl
        self.fcl = fcl
        self.parts = parts
        self.static = {}                       # name -> (obj, lo, hi)
        self._bvh = {}
        self._mover = {}
        self.lim = {}                          # frozenset(pair) -> allowed depth (the pair's own overlap at rest)
        self.skip = set()                      # pairs contained at rest: not checked

    def _model(self, V, F):
        fcl = self.fcl
        m = fcl.BVHModel()
        m.beginModel(len(V), len(F))
        m.addSubModel(np.asarray(V, float), np.asarray(F, np.int32))
        m.endModel()
        return m

    def put(self, name, M=None):
        p = self.parts[name]
        if name not in self._bvh:
            self._bvh[name] = self._model(p.V, p.F)
        V = apply(M, p.V)
        obj = self.fcl.CollisionObject(self._bvh[name], self._tf(M))
        self.static[name] = (obj, V.min(0), V.max(0))

    def drop(self, name):
        self.static.pop(name, None)

    def _tf(self, M):
        if M is None:
            return self.fcl.Transform()
        return self.fcl.Transform(np.asarray(M[:3, :3], float), np.asarray(M[:3, 3], float))

    def mover(self, name):
        if name not in self._mover:
            p = self.parts[name]
            Vs = shrink(p.V, p.F, SHRINK_MM)
            self._mover[name] = (self.fcl.CollisionObject(self._model(Vs, p.F), self.fcl.Transform()), Vs.min(0), Vs.max(0))
        return self._mover[name]

    def _collide(self, a, b):
        req = self.fcl.CollisionRequest()
        res = self.fcl.CollisionResult()
        return self.fcl.collide(a, b, req, res) > 0

    def depth(self, m, M, other):
        """Smallest move (over 26 directions) that takes mover m at pose M out of `other`."""
        obj, _, _ = self.mover(m)
        o = self.static[other][0]
        best = DEEP_MM
        for d in DIRS26:
            lo, hi = 0.0, None
            for t in (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, DEEP_MM):
                if t >= best:
                    break
                obj.setTransform(self._tf(T(d * t) @ M))
                if not self._collide(obj, o):
                    hi = t
                    break
                lo = t
            if hi is None:
                continue
            for _ in range(5):
                mid = (lo + hi) / 2
                obj.setTransform(self._tf(T(d * mid) @ M))
                if self._collide(obj, o):
                    lo = mid
                else:
                    hi = mid
            best = min(best, hi)
        obj.setTransform(self._tf(M))
        return best

    def hits(self, movers, poses, ignore=(), depth=True):
        """[(mover, other, depth)] for movers at poses (name -> 4x4) that go deeper than allowed."""
        out = []
        names = [n for n in self.static if n not in movers and n not in ignore]
        if not names:
            return out
        los = np.array([self.static[n][1] for n in names])
        his = np.array([self.static[n][2] for n in names])
        for m in movers:
            obj, lo0, hi0 = self.mover(m)
            M = poses[m]
            c = apply(M, np.array([[x, y, z] for x in (lo0[0], hi0[0]) for y in (lo0[1], hi0[1])
                                   for z in (lo0[2], hi0[2])]))
            lo, hi = c.min(0) - 0.5, c.max(0) + 0.5
            cand = np.flatnonzero(np.all(los <= hi, axis=1) & np.all(his >= lo, axis=1))
            if not len(cand):
                continue
            obj.setTransform(self._tf(M))
            for i in cand:
                n = names[i]
                key = frozenset((m, n))
                if key in self.skip:
                    continue
                if self._collide(obj, self.static[n][0]):
                    if not depth:
                        out.append((m, n, None))
                        continue
                    d = self.depth(m, M, n)
                    if d > max(ALLOW_MM, self.lim.get(key, 0.0)):
                        out.append((m, n, d))
        return out

    def rest(self, movers, poses):
        """The model's own overlaps at rest for a group at its place: allowed that deep along the way (d + 2 + 15 %),
        or not checked if contained. Returns [(a, b, depth or 'contained')]."""
        rec = []
        for m, n, d in self.hits(movers, poses, depth=True):
            key = frozenset((m, n))
            if d >= DEEP_MM:
                self.skip.add(key)
                rec.append((m, n, "contained"))
            else:
                self.lim[key] = d + 2.0 + 0.15 * d
                rec.append((m, n, round(float(d), 2)))
        return rec


# ------------------------------------------------------------------------------------------------ cameras
@dataclass
class Cam:
    pos: tuple
    focal: tuple
    up: tuple = (0.0, 0.0, 1.0)
    angle: float = 30.0

    def as_dict(self):
        return dict(pos=list(map(float, self.pos)), focal=list(map(float, self.focal)), up=list(map(float, self.up)),
                    angle=float(self.angle))

    @staticmethod
    def from_dict(d):
        return Cam(tuple(d["pos"]), tuple(d["focal"]), tuple(d.get("up", (0, 0, 1))), d.get("angle", 30.0))


def cam_at(focal, az, el, dist, angle=30.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    f = np.asarray(focal, float)
    return Cam(tuple(f + dist * d), tuple(f), (0.0, 0.0, 1.0), angle)


def ease(s):
    s = min(max(s, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * s)


def smoother(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * s * (s * (6 * s - 15) + 10)


def cam_lerp(a, b, s):
    """In-between at s: the view direction turned on a great circle, the distance geometric, the focal point lerped
    (with the distance on a zoom), the view angle lerped."""
    fa, fb = np.asarray(a.focal, float), np.asarray(b.focal, float)
    da, db = np.asarray(a.pos, float) - fa, np.asarray(b.pos, float) - fb
    ra, rb = np.linalg.norm(da), np.linalg.norm(db)
    ua, ub = da / ra, db / rb
    om = math.acos(float(np.clip(ua @ ub, -1, 1)))
    if om < 1e-6:
        u = ua
    else:
        u = (math.sin((1 - s) * om) * ua + math.sin(s * om) * ub) / math.sin(om)
    r = math.exp(math.log(ra) * (1 - s) + math.log(rb) * s)
    # on a zoom the focal point moves with the distance, not with s: its shift is then the same share of the
    # (shrinking or growing) picture every frame, instead of speeding up on screen as the camera closes in
    w = (ra - r) / (ra - rb) if abs(math.log(rb / ra)) > 0.2 else s
    f = fa * (1 - w) + fb * w
    return Cam(tuple(f + r * u), tuple(f), (0.0, 0.0, 1.0), a.angle * (1 - s) + b.angle * s)


# ------------------------------------------------------------------------------------------------ the ID buffer
def _code(k):
    c = k + 1
    return (c & 255) / 255.0, ((c >> 8) & 255) / 255.0, ((c >> 16) & 255) / 255.0


def make_plotter(size, lighting=None, tries=10):
    """An offscreen plotter whose GL context works. Under a loaded Xvfb some contexts never become current (black
    frames, "Render window is not current") while the next one works: probe each with a red sphere, keep the first
    that reads back red."""
    import time
    import pyvista as pv
    for i in range(tries):
        pl = pv.Plotter(off_screen=True, window_size=list(size), lighting=lighting)
        pl.set_background((0.0, 0.0, 0.0))
        probe = pl.add_mesh(pv.Sphere(radius=0.5), color=(1.0, 0.0, 0.0), lighting=False)
        try:
            img = pl.screenshot(return_img=True)
            h, w = img.shape[:2]
            good = int(img[h // 2, w // 2, 0]) > 200
        except Exception:
            good = False
        if good:
            pl.remove_actor(probe)
            return pl
        pl.close()
        time.sleep(0.3)
    raise RuntimeError(f"no working GL context in {tries} tries")


class IDBuffer:
    """One offscreen plotter: labels of what is drawn, -1 = background (flat colors, no lighting or smoothing)."""

    def __init__(self, size=(384, 216)):
        self.size = size
        pl = make_plotter(size, lighting=None)
        pl.set_background((0.0, 0.0, 0.0))
        pl.disable_anti_aliasing()
        pl.render_window.SetMultiSamples(0)
        pl.render_window.SetLineSmoothing(False)
        pl.render_window.SetPolygonSmoothing(False)
        pl.render_window.SetPointSmoothing(False)
        self.pl = pl
        self.act = {}
        self.on = []
        self._shot()

    def _shot(self):
        """Render and read the window back; the first read under Xvfb sometimes finds the context not current."""
        for i in range(4):
            try:
                self.pl.render()
                return self.pl.screenshot(return_img=True)
            except Exception:
                if i == 3:
                    raise
                self.pl.render_window.MakeCurrent()

    def _actor(self, key, pd):
        from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper
        if key in self.act:
            a = self.act[key]
            if a.GetMapper().GetInput() is not pd:
                a.GetMapper().SetInputData(pd)
            return a
        mp = vtkPolyDataMapper()
        mp.SetInputData(pd)
        mp.ScalarVisibilityOff()
        a = vtkActor()
        a.SetMapper(mp)
        pr = a.GetProperty()
        pr.LightingOff()
        pr.SetInterpolationToFlat()
        pr.SetAmbient(0.0)
        pr.SetDiffuse(1.0)
        pr.SetSpecular(0.0)
        a.SetVisibility(False)
        self.pl.renderer.AddActor(a)
        self.act[key] = a
        return a

    def _camera(self, cam, wide=1.0):
        c = self.pl.camera
        c.position, c.focal_point, c.up = cam.pos, cam.focal, cam.up
        ang = cam.angle if wide == 1.0 else math.degrees(2 * math.atan(wide * math.tan(math.radians(cam.angle) / 2)))
        c.view_angle = ang
        c.clipping_range = (5.0, 20000.0)

    def render(self, items, cam, wide=1.0):
        """items: [(key, polydata, 4x4 or None, label)] -> label image (h, w)."""
        from vtkmodules.vtkCommonMath import vtkMatrix4x4
        for a in self.on:
            a.SetVisibility(False)
        self.on = []
        for key, pd, M, lab in items:
            a = self._actor(key, pd)
            a.GetProperty().SetColor(*_code(lab))
            if M is None:
                a.SetUserMatrix(None)
            else:
                vm = vtkMatrix4x4()
                for r in range(4):
                    for c in range(4):
                        vm.SetElement(r, c, float(M[r, c]))
                a.SetUserMatrix(vm)
            a.SetVisibility(True)
            self.on.append(a)
        self._camera(cam, wide)
        img = np.asarray(self._shot())[:, :, :3].astype(np.int64)
        return (img[:, :, 0] + (img[:, :, 1] << 8) + (img[:, :, 2] << 16) - 1).astype(np.int32)

    def project(self, P, cam):
        w, h = self.size
        self._camera(cam)
        Mx = self.pl.camera.GetCompositeProjectionTransformMatrix(w / h, -1, 1)
        A = np.array([[Mx.GetElement(r, c) for c in range(4)] for r in range(4)])
        P = np.asarray(P, float).reshape(-1, 3)
        q = np.c_[P, np.ones(len(P))] @ A.T
        ww = np.where(np.abs(q[:, 3]) > 1e-12, q[:, 3], 1e-12)
        col = np.floor((q[:, 0] / ww + 1) / 2 * w).astype(int)
        row = h - 1 - np.floor((q[:, 1] / ww + 1) / 2 * h).astype(int)
        return col, row

    def close(self):
        self.pl.close()


def visible_fraction(B, items, group_label, cam):
    """dict(fraction, unoccluded, in_frame, occluders {label: share}) of the items carrying group_label."""
    full = B.render(items, cam)
    g_items = [it for it in items if it[3] == group_label]
    alone = B.render(g_items, cam) == group_label
    tot = int(alone.sum())
    if tot == 0:
        lab = B.render(g_items, cam, wide=3.0)
        return dict(fraction=0.0, unoccluded=0.0, in_frame=0.0, occluders={}, alone_px=0,
                    off_frame=bool((lab == group_label).sum()))
    vis = int((full == group_label)[alone].sum())
    occ = {}
    labs, cnt = np.unique(full[alone], return_counts=True)
    for l, c in zip(labs, cnt):
        if l != group_label and l >= 0:
            occ[int(l)] = c / tot
    border = alone[0].any() or alone[-1].any() or alone[:, 0].any() or alone[:, -1].any()
    inf = 1.0
    if border:
        lab = B.render(g_items, cam, wide=3.0) == group_label
        h, w = lab.shape
        cw, ch = w / 6.0, h / 6.0
        c0, c1, r0, r1 = int(round(w / 2 - cw)), int(round(w / 2 + cw)), int(round(h / 2 - ch)), int(round(h / 2 + ch))
        inf = float(lab[r0:r1, c0:c1].sum()) / max(1, int(lab.sum()))
    un = vis / tot
    return dict(fraction=un * inf, unoccluded=un, in_frame=inf, occluders=occ, alone_px=tot)


def feature_fraction(B, items, mate_label, pts, nrm, cam, lab=None):
    """(strict, facing, facing_share) for a mate's feature points: strict = share seen of all of them; a point is
    seen when its face is turned at least 10 deg toward the camera and the label at its pixel (or a neighbor's) is
    the mate's; facing = share seen of the points on faces turned toward the camera; facing_share = their share."""
    if lab is None:
        lab = B.render(items, cam)
    col, row = B.project(pts, cam)
    h, w = lab.shape
    to = np.asarray(cam.pos, float) - pts
    facing = np.einsum("ij,ij->i", nrm, to) >= math.sin(math.radians(10.0)) * np.linalg.norm(to, axis=1)
    ok = np.zeros(len(pts), bool)
    for i in np.flatnonzero(facing):
        r0, r1, c0, c1 = row[i] - 1, row[i] + 2, col[i] - 1, col[i] + 2
        if r0 < 0 or c0 < 0 or r1 > h or c1 > w:
            continue
        ok[i] = bool((lab[r0:r1, c0:c1] == mate_label).any())
    if not len(ok):
        return 1.0, 1.0, 1.0
    nf = int(facing.sum())
    return float(ok.mean()), (float(ok.sum()) / nf if nf else 0.0), nf / len(ok)


def feature_points(mate, group_tms, n=4000, max_pts=200, rng=None):
    """Points on a mate's surface within 2 mm of the group (at its place) on faces turned toward it."""
    import trimesh
    rng = np.random.default_rng(0) if rng is None else rng
    tm = mate.tm
    if tm.area <= 0:
        return None
    pts, fi = trimesh.sample.sample_surface(tm, n, seed=int(rng.integers(1 << 30)))
    nrm = tm.face_normals[fi]
    best_d = np.full(len(pts), np.inf)
    best_c = np.zeros_like(pts)
    for g in group_tms:
        lo, hi = g.bounds[0] - 2.0, g.bounds[1] + 2.0
        sel = np.flatnonzero(np.all((pts >= lo) & (pts <= hi), axis=1))
        if not len(sel):
            continue
        c, d, _ = trimesh.proximity.closest_point(g, pts[sel])
        better = d < best_d[sel]
        best_d[sel[better]] = d[better]
        best_c[sel[better]] = c[better]
    near = best_d < 2.0
    if near.sum() < 3:
        return None
    to = best_c - pts
    face = (np.einsum("ij,ij->i", nrm, to) >= 0.3 * best_d) | (best_d < 0.05)
    keep = np.flatnonzero(near & face)
    if len(keep) < 3:
        return None
    if len(keep) > max_pts:
        keep = keep[np.linspace(0, len(keep) - 1, max_pts).astype(int)]
    return pts[keep], nrm[keep]
