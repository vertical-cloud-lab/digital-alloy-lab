"""Assembly-animation clips for the fast track's decision video (PR 294), after `.github/skills/assembly-animation`.

A clip is a short run of steps on one model variant. Each step carries a group of parts in along a path checked
every 2 mm with python-fcl (`../../plan.py`, `../../collide.py`), and is drawn so it can be seen:

- the group going in and its mates in full color, installed parts muted (60 % toward light gray);
- whatever stands between the camera and the group at 20 % opacity (`visibility.occluders`, share over 2 %);
- a section cut of the housings (the purge box and its lid, the cube) for a step inside them, the cut face in one
  flat color;
- one camera per run of steps, the best of its candidates by a measured visibility score, reached on an eased path
  sized to the camera check's speed limit (`visibility.smooth_path`, `frames_for`); no cut inside a clip;
- measured on an ID buffer at the picture's aspect (384 x 180) over the joint's frames (the group within 25 mm of its
  place, and the hold after): the group's visible fraction (need 0.70) and each mate's mating feature (need 0.90).

The picture is 1920 x 900 with no text; the video's compose step draws the title band above it.

    xvfb-run -a /tmp/venv/bin/python anim.py ft1 --stills     # plan, measure, contact sheet
    xvfb-run -a /tmp/venv/bin/python anim.py ft1              # the same, then every frame -> /tmp/dv/anim/ft1.mp4
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

os.environ["FT_MODEL_REV"] = ""
os.environ.setdefault("FT_VIDEO", "/tmp/ft-video3")
HERE = Path(__file__).resolve().parent
VID = HERE.parents[1]
sys.path[:0] = [str(VID), str(VID / "v3")]
import collide as CO  # noqa: E402
import plan as PL  # noqa: E402
import visibility as VZ  # noqa: E402

W, H, FPS = 1920, 900, 30
ASPECT = W / H
ID_SIZE = (384, 180)                 # the picture at 1/5 scale: the frame's edges count
OUT = HERE / "out"
SCR = Path("/tmp/dv/anim")
GHOST_OP, GHOST_SHARE = 0.20, 0.02   # the skill: 10-30 % opacity for what covers more than 2 % of the part going in
MUTE, MUTE_TO = 0.60, np.array([0.84, 0.855, 0.87])
RAMP = 0.5                           # s: ghosting, muting and the section fade in and out over this
SEAT_MM = 25.0                       # the joint is being made from here in
NEED_A, NEED_F = 0.70, 0.90
MATE_MM = 2.0
FACE_DOT = 0.3                       # a mate's feature points: its surface within 2 mm that faces the part going in
CARRY, SEAT_S, HOLD_S = 900.0, 0.9, 1.0   # mm/s carried in; s for the last 25 mm; s held after
ACCENT = (0.90, 0.33, 0.05)          # the edges of the group going in
CAP = (0.93, 0.62, 0.25)
EDGE_OP = 0.40
CAM_MAX_S = 3.4            # a camera move is sized by VZ.frames_for and capped at this, to keep the clips short             # the section's cut face
HOUSING = re.compile(r"^(Saginaw SCE|Box door \(the lid\)|Poured-in-place door gasket|Ideal Vacuum 12|"
                     r"Cube (top|bottom|front|back|left|right) plate)")
Cam = VZ.Cam


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def vnormals(V, F):
    V = np.asarray(V, float)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for c in range(3):
        np.add.at(vn, F[:, c], fn)
    return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)


def apply(X, P):
    P = np.asarray(P, float)
    if X is None:
        return P
    X = np.asarray(X, float)
    if X.shape == (3,):
        return P + X
    return P @ X[:3, :3].T + X[:3, 3]


class Part:
    def __init__(self, name, V, F, color, opacity=1.0, pid="", sub="", group=""):
        self.name = name
        self.V = np.asarray(V, np.float32)
        self.F = np.asarray(F, np.int64).reshape(-1, 3)
        self.rgb = hex2rgb(color) if isinstance(color, str) else np.asarray(color, float)
        self.op = float(opacity)
        self.pid, self.sub, self.group = pid, sub, group
        self.lo, self.hi = self.V.min(0).astype(float), self.V.max(0).astype(float)
        self._pd = self._vn = None

    @property
    def pd(self):
        if self._pd is None:
            self._pd = VZ.to_polydata(self.V, self.F)
        return self._pd

    @property
    def vn(self):
        if self._vn is None:
            self._vn = vnormals(self.V, self.F)
        return self._vn


SOFT = re.compile(r"(?i)\b(cables?|cords?|hoses?|leads?|harness|pigtail|wires?|lines?|tubing|loom|bellows|"
                  r"sample line|feed|thermocouples?|tape|label)\b")
HARD = re.compile(r"(?i)\b(clamp|screws?|terminal block)\b")


def is_solid(p):
    """In the collision world or not. story3's rule (drawn at 30 % opacity or more, not a keep-out or a clearance
    volume), less the flexible parts (cables, hoses, leads, thermocouple wires): a hand moves those aside, and here they
    are already routed when the next configuration's parts come in."""
    if p.op < 0.3 or p.sub == "keepout" or "(clearance)" in p.name:
        return False
    return not (SOFT.search(p.name) and not HARD.search(p.name))


def make_world(solid):
    import story3 as ST                                  # its world: per-pair rest limits, boxes kept as arrays

    class World(ST.JWorld):
        def put(self, name, V, F, t=(0.0, 0.0, 0.0)):
            if name in solid:
                super().put(name, V, F, t)

        def hits(self, group, off, ignore=(), **kw):
            return super().hits([m for m in group if m in self.g], off, ignore, **kw)
    return World()


def load_variant(key):
    """{name: Part} of a model variant, from the v3 video's mesh cache (story3.meshes)."""
    import story3 as ST
    return {n: Part(n, v["V"], v["F"], v["color"], v["opacity"], v["pid"], v["sub"], v["group"])
            for n, v in ST.meshes(key).items()}, ST


def same(a, b):
    return len(a.V) == len(b.V) and np.allclose(a.lo, b.lo, atol=0.05) and np.allclose(a.hi, b.hi, atol=0.05)


def ease(s):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(s, 0.0), 1.0))


def along(way, s):
    """The offset at arc length s along a polyline of offsets."""
    way = [np.asarray(w, float) for w in way]
    for a, b in zip(way[:-1], way[1:]):
        L = float(np.linalg.norm(b - a))
        if s <= L or b is way[-1]:
            return a + (b - a) * (min(s, L) / L if L > 1e-9 else 1.0)
        s -= L
    return way[-1]


def length(way):
    return float(sum(np.linalg.norm(np.asarray(b, float) - np.asarray(a, float)) for a, b in zip(way[:-1], way[1:])))


class Clip:
    """The planner: the scene's state as the clip goes, its frames, its steps' measurements."""

    def __init__(self, name, key, parts, start, cam0, sig=""):
        self.name, self.key, self.sig = name, key, sig
        self.parts = parts                               # every part the clip ever draws
        self.order = list(parts)
        self.shown = set(start)
        self.X = {}                                      # name -> xform now (a translation or a 4 x 4), None = as built
        self.frames, self.steps, self.notes = [], [], []
        self.cam = cam0
        self.gm = 0.0                                    # how muted the installed parts are (0 at the opening shot)
        self.style = {}                                  # name -> (mute, opacity) where not the default
        self.cuts = {}                                   # name -> dict(kept=PolyData, gone=PolyData, a=opacity of gone)
        self.accent = frozenset()
        self.base = {}                                   # name -> 0..1: ghosted for the whole shot (see ghost_shot)
        self.solid = {n for n, p in parts.items() if is_solid(p)}
        self.world = make_world(self.solid)
        self.rest_pairs = []
        for n in start:
            self.world.put(n, parts[n].V, parts[n].F)
        self.dynamic = set(n for n, p in parts.items() if p.op < 0.999 or n not in start)
        self.audit = dict(frames=0, moving=0, pairs=[])

    # ---- frames
    def emit(self, step=None):
        style = dict(self.style)
        for n, g in self.base.items():                   # the shot's ghosts, under whatever the step sets itself
            if n not in style and g > 1e-4:
                op = self.parts[n].op
                style[n] = (self.gm, op * (1 - g) + min(op, GHOST_OP) * g)
        self.frames.append(dict(cam=self.cam, X=dict(self.X), shown=frozenset(self.shown), gm=self.gm,
                                style=style, cuts={n: (id(c["kept"]), c["a"]) for n, c in self.cuts.items()},
                                accent=self.accent, step=step))

    def hold(self, sec, step=None):
        for _ in range(max(1, int(round(sec * FPS)))):
            self.emit(step)

    def t(self):
        return len(self.frames) / FPS

    def ramp_mute(self, to, sec=RAMP):
        n = max(1, int(round(sec * FPS)))
        self.run(n, [self.mute_fn(to)])
        self.gm = to

    def run(self, n, fns, step=None):
        """n frames with several things moving at once: each fn(k, n) sets the state for frame k of n."""
        for k in range(1, n + 1):
            for f in fns:
                f(k, n)
            self.emit(step)

    def cam_fn(self, cam_b, n):
        path = VZ.smooth_path(self.cam, cam_b, n + 1)[1:]

        def f(k, n_):
            self.cam = path[min(k, len(path)) - 1] if k < n_ else cam_b
        return f

    def cam_frames(self, cam_b, min_sec=0.0):
        if VZ.cam_move(self.cam, cam_b) < 1e-3:
            return max(1, int(min_sec * FPS))
        return min(max(VZ.frames_for(self.cam, cam_b, fps=FPS, aspect=ASPECT), int(min_sec * FPS)),
                   max(int(CAM_MAX_S * FPS), int(min_sec * FPS)))

    def move_cam(self, cam_b, min_sec=0.0, also=()):
        n = self.cam_frames(cam_b, min_sec)
        self.run(n, [self.cam_fn(cam_b, n), *also])
        self.cam = cam_b
        return n / FPS

    def mute_fn(self, to):
        g0 = self.gm

        def f(k, n):
            self.gm = g0 + (to - g0) * ease(k / n)
        return f

    # ---- the scene as lists for the ID buffer
    def lists(self, see_cut=True):
        names = [n for n in self.order if n in self.shown]
        meshes, xf = [], []
        for n in names:
            if see_cut and n in self.cuts:
                meshes.append(self.cuts[n]["kept"])
                xf.append(None)
            else:
                meshes.append(self.parts[n].pd)
                xf.append(self.X.get(n))
        return names, meshes, xf

    def world_pts(self, n, P=None):
        return apply(self.X.get(n), self.parts[n].V if P is None else P)

    def in_view(self, every=6, margin=4.0):
        """Names of the parts that are in the picture in some frame: a cone test on each part's bounding sphere, wide
        enough for the picture's corners. The rest are not drawn (they are never on screen)."""
        names = list(self.parts)
        c = np.array([(self.parts[n].lo + self.parts[n].hi) / 2 for n in names])
        r = np.array([np.linalg.norm(self.parts[n].hi - self.parts[n].lo) / 2 for n in names])
        keep = np.zeros(len(names), bool)
        seen_cams = set()
        moved = set()
        for fr in self.frames[::every] + self.frames[-1:]:
            moved |= set(fr["X"])
            cam = fr["cam"]
            key = (cam.pos, cam.focal, cam.angle)
            if key in seen_cams:
                continue
            seen_cams.add(key)
            pos, foc = np.asarray(cam.pos, float), np.asarray(cam.focal, float)
            d = (foc - pos) / np.linalg.norm(foc - pos)
            half = math.atan(math.tan(math.radians(cam.angle) / 2) * math.hypot(1.0, W / H)) + math.radians(margin)
            v = c - pos
            dist = np.maximum(np.linalg.norm(v, axis=1), 1e-9)
            ang = np.arccos(np.clip((v @ d) / dist, -1, 1))
            keep |= ang <= half + np.arcsin(np.clip(r / dist, 0, 1))
        return {n for n, k in zip(names, keep) if k or n in moved}

    # ---- doors and slides (rigid, about a real hinge)
    def swing_fn(self, names, point, axis, deg, label=None, window=(0.0, 1.0)):
        """fn for run(): the parts turned by deg about the hinge over the window (shares of the run); call .done()
        after the run so the planner's world holds them where they now are."""
        names = [n for n in names if n in self.shown]
        base = {n: self.X.get(n) for n in names}
        self.dynamic |= set(names)

        def f(k, n):
            u = (k / n - window[0]) / max(window[1] - window[0], 1e-9)
            Mh = VZ.hinge(point, axis, deg * ease(u))
            for nm in names:
                b = base[nm]
                self.X[nm] = Mh if b is None else Mh @ VZ._xform_matrix(b)

        def done(reset=False):
            for nm in names:
                if reset:
                    self.X.pop(nm, None)
                    self.world.put(nm, self.parts[nm].V, self.parts[nm].F)
                else:
                    self.world.put(nm, apply(self.X[nm], self.parts[nm].V).astype(np.float32), self.parts[nm].F)
            self.notes.append(dict(t=round(self.t(), 2), what=label or "swing", names=names, deg=deg,
                                   about=[list(map(float, point)), list(map(float, axis))]))
        f.done = done
        return f

    def slide_fn(self, names, off, label=None, window=(0.0, 1.0), check=True):
        names = [n for n in names if n in self.shown]
        off = np.asarray(off, float)
        base = {n: (np.zeros(3) if self.X.get(n) is None else np.asarray(self.X[n], float)) for n in names}
        self.dynamic |= set(names)
        bad = []
        if check and names:
            for n in names:
                self.world.put(n, self.parts[n].V, self.parts[n].F, base[n])
            self.rest_ok(names)
            bad = PL.check(self.world, names, [tuple(0 * off), tuple(off)])

        def f(k, n):
            u = (k / n - window[0]) / max(window[1] - window[0], 1e-9)
            for nm in names:
                self.X[nm] = base[nm] + off * ease(u)

        def done(reset=False):
            for nm in names:
                if reset:
                    self.X.pop(nm, None)
                    self.world.put(nm, self.parts[nm].V, self.parts[nm].F)
                else:
                    self.world.put(nm, self.parts[nm].V, self.parts[nm].F, self.X[nm])
            self.notes.append(dict(t=round(self.t(), 2), what=label or "slide", names=names, off=list(off),
                                   path="clear, checked every 2 mm" if not bad else
                                   f"blocked by {bad[0][2]} ({bad[0][3]:.1f} mm)"))
        f.done = done
        f.bad = bad
        return f

    # ---- mates and features (direct3's definition, with the facing filter)
    def mates_of(self, group, extra_skip=()):
        from scipy.spatial import cKDTree
        A = np.vstack([self.world_pts(n) for n in group])
        lo, hi = A.min(0) - MATE_MM, A.max(0) + MATE_MM
        ca = (A.min(0) + A.max(0)) / 2.0
        tree = cKDTree(A)
        out = []
        for n in self.order:
            if n not in self.shown or n in group or n in extra_skip:
                continue
            p = self.parts[n]
            Bw = self.world_pts(n)
            if HOUSING.search(n) and np.all(ca >= Bw.min(0)) and np.all(ca <= Bw.max(0)):
                continue                                 # the box round it: cut away, not a mate
            m = np.all((Bw >= lo) & (Bw <= hi), axis=1)
            if m.sum() < 3:
                continue
            d, j = tree.query(Bw[m], distance_upper_bound=MATE_MM)
            ok = np.isfinite(d)
            near = np.flatnonzero(m)[ok]
            if len(near) < 3:
                continue
            X = self.X.get(n)
            R = np.eye(3) if X is None or np.asarray(X).shape == (3,) else np.asarray(X, float)[:3, :3]
            nw = p.vn[near] @ R.T
            to = A[j[ok]] - Bw[near]
            dist = np.linalg.norm(to, axis=1)
            face = (np.einsum("ij,ij->i", nw, to) >= FACE_DOT * dist) | (dist < 0.05)
            near = near[face]
            if len(near) < 3:
                continue
            sel = near if len(near) <= 160 else near[np.linspace(0, len(near) - 1, 160).astype(int)]
            out.append((n, p.V[sel].astype(float), p.vn[sel], len(near)))
        out.sort(key=lambda r: -r[3])
        return out[:4]

    # ---- measuring one moment
    def _merged(self, group):
        key = tuple(group)
        if not hasattr(self, "_mg"):
            self._mg = {}
        if key not in self._mg:
            import pyvista as pv
            Vs, Fs, o = [], [], 0
            for n in group:
                p = self.parts[n]
                Vs.append(p.V)
                Fs.append(p.F + o)
                o += len(p.V)
            self._mg[key] = VZ.to_polydata(np.vstack(Vs), np.vstack(Fs))
        return self._mg[key]

    def measure(self, group, mates, cam, off=None, ghost=None, quick=False):
        """The group's visible fraction (merged: one part) and each mate's feature, from cam, with the group at `off`
        (default: where it is). quick: everything but the group and its mates is taken as seen through (as ghosting
        or the cut would make it), for scoring cameras. Returns a dict; ghost names are found unless given."""
        names, meshes, xf = self.lists()
        gset = set(group)
        gi = [i for i, n in enumerate(names) if n in gset]
        g_off = self.X.get(group[0]) if off is None else off
        keep = [i for i, n in enumerate(names) if n not in gset]
        names2 = [names[i] for i in keep] + ["<group>"]
        meshes2 = [meshes[i] for i in keep] + [self._merged(group)]
        xf2 = [xf[i] for i in keep] + [g_off]
        a = len(names2) - 1
        idx = {n: i for i, n in enumerate(names2)}
        mate_names = {m[0] for m in mates}
        if quick:
            ghost_i = [i for i, n in enumerate(names2) if n != "<group>" and n not in mate_names]
            ghost_names, occ = [], []
        else:
            base_i = [idx[n] for n, g in self.base.items() if g > 0.99 and n in idx and n not in mate_names]
            if ghost is None:
                occ = VZ.occluders(meshes2, a, cam, size=ID_SIZE, xforms=xf2, see_through=base_i)
                ghost_names = [names2[j] for j, sh in occ if sh >= GHOST_SHARE and names2[j] not in mate_names
                               and names2[j] not in self.cuts and names2[j] not in self.base]
                occ = [(names2[j], round(float(sh), 3)) for j, sh in occ]
            else:
                ghost_names, occ = list(ghost), []
            ghost_i = [idx[n] for n in ghost_names if n in idx] + base_i
        v = VZ.visibility(meshes2, a, cam, size=ID_SIZE, see_through=ghost_i, xforms=xf2)
        feats = []
        for (n, pts, nrm, _) in mates:
            if n not in idx:
                continue
            r = VZ.feature_visible_fraction(meshes2, idx[n], pts, cam, size=ID_SIZE, xforms=xf2, normals=nrm,
                                            see_through=ghost_i + [a], detail=True)
            Pw = apply(xf2[idx[n]], pts)
            X = xf2[idx[n]]
            R = np.eye(3) if X is None or np.asarray(X).shape == (3,) else np.asarray(X, float)[:3, :3]
            to = np.asarray(cam.pos, float) - Pw
            cs = np.einsum("ij,ij->i", nrm @ R.T, to) / np.maximum(np.linalg.norm(to, axis=1), 1e-9)
            facing = cs >= math.sin(math.radians(10.0))
            vis = np.asarray(r["visible"], bool)
            cut = self.cuts.get(n)
            if cut is not None and "normal" in cut:      # points on the half the section takes away are not drawn
                vis = vis & (((Pw - np.asarray(cut["origin"], float)) @ np.asarray(cut["normal"], float)) <= 0.0)
            feats.append(dict(mate=n, strict=float(vis.mean()), facing_share=float(facing.mean()),
                              facing=float(vis.sum() / max(1, facing.sum()))))
        return dict(fraction=float(v["fraction"]), in_frame=float(v["in_frame"]), unoccluded=float(v["unoccluded"]),
                    alone_px=int(v["alone_px"]), ghost=ghost_names, occ=occ, features=feats)

    # ---- choosing a camera for a run of steps
    def choose_cam(self, specs, cands, prev=None, tag=""):
        """specs: [(group, mates)] with every group at its place (hidden parts are placed for the test)."""
        best, rows = None, []
        hidden = [n for g, _ in specs for n in g if n not in self.shown]
        self.shown |= set(hidden)
        saveX = dict(self.X)
        for g, _ in specs:
            for n in g:
                self.X.pop(n, None)
        try:
            for c in cands:
                sc, fr, ff = [], [], []
                for g, mates in specs:
                    r = self.measure(g, mates, c, quick=True)
                    f = min([x["facing"] for x in r["features"]], default=1.0)
                    fs = min([x["facing_share"] for x in r["features"]], default=1.0)
                    sc.append(0.6 * min(1.0, r["fraction"] / NEED_A) + 0.25 * min(1.0, f / NEED_F) + 0.15 * min(1.0, fs / 0.6))
                    fr.append(r["fraction"])
                    ff.append(f)
                mv = VZ.cam_move(prev, c) if prev is not None else 0.0
                rows.append(dict(cam=c, score=float(np.mean(sc)) - 0.08 * mv, active=min(fr), feat=min(ff), move=mv))
            rows.sort(key=lambda r: -r["score"])
            # the full measure (what must be ghosted) on the best few: fewer ghosts win among near-equal scores
            for r in rows[:5]:
                gh = 0.0
                for g, mates in specs:
                    full = self.measure(g, mates, r["cam"])
                    gh += sum(sh for n_, sh in full["occ"] if n_ not in self.cuts)
                r["ghost_share"] = gh / len(specs)
                r["final"] = r["score"] - 0.5 * min(1.0, r["ghost_share"])
            top = max(rows[:5], key=lambda r: r["final"])
            best = top["cam"]
            log(f"  camera{tag}: {best.name} score {top['score']:.3f} active {top['active']:.2f} feat {top['feat']:.2f} "
                f"ghost share {top['ghost_share']:.2f} move {top['move']:.2f}")
        finally:
            self.shown -= set(hidden)
            self.X = saveX
        return best

    # ---- the section
    def cut_on(self, names, normal, origin, sec=RAMP):
        import pyvista as pv
        made = []
        for n in names:
            if n not in self.shown:
                continue
            p = self.parts[n]
            pd = VZ.to_polydata(apply(self.X.get(n), p.V).astype(np.float32), p.F)
            try:
                kept = VZ.section([pd], normal, origin, cap=True)[0]
                gone = pd.clip(normal=tuple(map(float, normal)), origin=tuple(map(float, origin)), invert=False)
            except Exception:                            # a mesh the cap cannot close: left whole
                continue
            if gone.n_cells == 0:
                continue
            if kept.n_cells:
                kept = kept.triangulate()
                c = kept.cell_centers().points
                nn = kept.compute_normals(cell_normals=True, point_normals=False)["Normals"]
                d = (c - np.asarray(origin, float)) @ np.asarray(normal, float)
                cap = (np.abs(d) < 1e-3) & (np.abs(nn @ np.asarray(normal, float)) > 0.99)
                kept.cell_data["cap"] = cap.astype(np.uint8)
            self.cuts[n] = dict(kept=kept, gone=gone, a=1.0, normal=list(map(float, normal)),
                                origin=list(map(float, origin)))
            made.append(n)
        n_fr = max(1, int(round(sec * FPS)))
        for k in range(1, n_fr + 1):
            for n in made:
                self.cuts[n]["a"] = 1.0 - ease(k / n_fr)
            self.emit()
        self.dynamic |= set(made)
        return made

    def cut_off(self, sec=RAMP, names=None):
        """The cut-away halves come back: every cut part, or only `names` (a part that is about to move)."""
        sel = [n for n in (list(self.cuts) if names is None else names) if n in self.cuts]
        if not sel:
            return
        n_fr = max(1, int(round(sec * FPS)))
        for k in range(1, n_fr + 1):
            for n in sel:
                self.cuts[n]["a"] = ease(k / n_fr)
            self.emit()
        self._cut_keep = getattr(self, "_cut_keep", []) + [dict(self.cuts[n]) for n in sel]
        for n in sel:
            del self.cuts[n]

    # ---- ghosts for a whole shot
    def region_occluders(self, lo, hi, cam, share=GHOST_SHARE, skip=()):
        """Names of the parts that stand between the camera and a box-shaped region (lo, hi): each covers more than
        `share` of the region's pixels. For a run of steps in one place seen from one camera."""
        import pyvista as pv
        box = pv.Box(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])).triangulate()
        names, meshes, xf = self.lists()
        keep = [i for i, n in enumerate(names) if n not in skip]
        names2 = [names[i] for i in keep] + ["<region>"]
        meshes2 = [meshes[i] for i in keep] + [box]
        xf2 = [xf[i] for i in keep] + [None]
        occ = VZ.occluders(meshes2, len(names2) - 1, cam, size=ID_SIZE, xforms=xf2)
        return [names2[j] for j, sh in occ if sh >= share and names2[j] not in self.cuts]

    def ghost_shot_fn(self, names, to=1.0):
        """fn for run(): `names` ghosted (to=1) or brought back (to=0) for the shot, over the run."""
        names = [n for n in names if n in self.parts]
        self.dynamic |= set(names)
        g0 = {n: self.base.get(n, 0.0) for n in names}

        def f(k, n_):
            for nm in names:
                self.base[nm] = g0[nm] + (to - g0[nm]) * ease(k / n_)
                if to == 0.0 and k == n_:
                    self.base.pop(nm, None)
        return f

    def ghost_shot(self, names, to=1.0, sec=RAMP):
        names = [n for n in names if n in self.parts and (to > 0 or n in self.base)]
        if names:
            self.run(max(1, int(round(sec * FPS))), [self.ghost_shot_fn(names, to)])
            self.notes.append(dict(t=round(self.t() - sec, 2), what="ghosted for the shot (20 % opacity)" if to else
                                   "back to full opacity", names=names))

    # ---- a path for a group
    def rest_ok(self, group):
        """story3's rule: a pair the model itself draws overlapping at rest (a screw in its tapped hole, a cable in its
        gland) may overlap that deep along the way and no deeper. Returns the pairs, and records them."""
        at = self.world.hits(group, (0.0, 0.0, 0.0), limits=False)
        for m, n, d in at:
            self.world.lim[frozenset((m, n))] = d + 2.0 + 0.15 * d
            self.rest_pairs.append(dict(t=round(self.t(), 2), a=m, b=n,
                                        depth_mm=(round(float(d), 2) if d < CO.DEEP else "contained")))
        return at

    def find_path(self, group, ways, budget=60.0):
        """The first clear way of `ways` ([(name, [offsets from the place...])]). Each leg is checked from its end nearer
        the place outwards, coarse (every 12 mm) and then every 2 mm (story3's surface test: python-fcl, mover shrunk
        0.3 mm, 1.5 mm allowed or the pair's own depth at rest); legs shared by several ways are checked once."""
        for n in group:
            self.world.put(n, self.parts[n].V, self.parts[n].F)
        at = self.rest_ok(group)
        t0 = time.time()
        legs = {}

        def leg(a, b):
            key = (tuple(np.round(a, 2)), tuple(np.round(b, 2)))
            if key not in legs:
                bad = None
                L = float(np.linalg.norm(b - a))
                for step in (12.0, PL.STEP_MM):
                    k = max(1, int(np.ceil(L / step)))
                    for i in range(k, -1, -1):
                        off = a + (b - a) * i / k
                        h = self.world.hits(group, off, contain=False)
                        if h:
                            bad = (off, h[0])
                            break
                    if bad:
                        break
                legs[key] = bad
            return legs[key]
        why, tried = "", 0
        for name, way in ways:
            if time.time() - t0 > budget:
                why += f" (search stopped after {tried} ways, {budget:.0f} s)"
                break
            tried += 1
            pts = [np.asarray(w, float) for w in way]
            bad = None
            for a, b in list(zip(pts[:-1], pts[1:]))[::-1]:
                bad = leg(a, b)
                if bad:
                    break
            if bad is None:
                note = "clear, checked every 2 mm"
                if at:
                    note += f" ({len(at)} pairs the model draws overlapping at rest allowed that deep)"
                return name, [tuple(map(float, w)) for w in way], note
            why = (f"{name}: {bad[1][0][:44]} meets {bad[1][1][:54]} ({bad[1][2]:.1f} mm deep) at offset "
                   f"{np.round(bad[0], 0).tolist()}")
        return None, None, f"no clear way of {tried} tried; the last, {why}"

    # ---- one step
    def insert(self, label, group, ways, ghost_extra=(), mates=None, fade_if_blocked=True, carry=CARRY, sid=None,
               budget=60.0, ride=(), note="", appear=0.0, t_max=2.2):
        """One step: the group comes in along the first clear way and is set down. ride: parts that travel with it
        (checked with it, drawn with it) but are not the step's subject: they stay muted and are not measured."""
        group = [n for n in group if n in self.parts]
        movers = group + [n for n in ride if n in self.parts and n not in group]
        fresh = [n for n in movers if n not in self.shown]
        t_begin = self.t()
        for n in movers:
            self.dynamic.add(n)
        name, way, why = self.find_path(movers, ways, budget)
        for n in movers:
            self.shown.add(n)
        if mates is None:
            mates = self.mates_of(group, extra_skip=movers)
        cam = self.cam
        seat = self.measure(group, mates, cam, off=np.zeros(3))
        ghost = [g for g in seat["ghost"]] + [g for g in ghost_extra if g in self.shown and g not in group]
        mate_names = [m[0] for m in mates]
        step = dict(id=sid or f"{self.name}-{len(self.steps) + 1}", label=label, active=group, mates=mate_names,
                    section=bool(self.cuts), cut=sorted(self.cuts), ghosted=ghost, camera=cam.name,
                    path=name or "none", path_check=why, t_start=round(t_begin, 2))
        if ride:
            step["rides_along"] = [n for n in movers if n not in group]
        if note:
            step["note"] = note
        k_step = len(self.steps)
        focus = set(group) | set(mate_names)
        for n in ghost:
            self.dynamic.add(n)
        for n in focus:
            self.dynamic.add(n)
        self.accent = frozenset(group)

        def styles(g, f):
            """g: ghosting 0..1; f: focus 0..1 (the group and its mates un-muted)."""
            st = {}
            for n in ghost:
                st[n] = (self.gm, self.parts[n].op * (1 - g) + min(self.parts[n].op, GHOST_OP) * g)
            for n in focus:
                st[n] = (self.gm * (1 - f), self.parts[n].op)
            return st

        samples = []
        if way is None:
            if not fade_if_blocked:
                raise RuntimeError(f"{label}: no clear path ({why})")
            # no clear path: the group fades in at its place (said in the report), nothing passes through anything
            n_r = int(RAMP * FPS)
            for k in range(1, n_r + 1):
                self.style = styles(ease(k / n_r), ease(k / n_r))
                for n in fresh:
                    self.style[n] = (0.0, self.parts[n].op * 0.0)
                self.emit(k_step)
            n_f = int(0.8 * FPS)
            t_joint = self.t()
            for k in range(1, n_f + 1):
                for n in fresh:
                    self.style[n] = (0.0 if n in group else self.gm, self.parts[n].op * ease(k / n_f))
                self.emit(k_step)
            self.style = styles(1.0, 1.0)
            joint_frames = [(len(self.frames) - 1, np.zeros(3))]
            step["path"] = "fade in at its place"
        else:
            L = length(way)
            Lc = max(L - SEAT_MM, 0.0)
            T1 = min(max(Lc / carry, 1.0), t_max)
            n1, n2 = int(round(T1 * FPS)), int(round(SEAT_S * FPS))
            n_r = int(RAMP * FPS)
            if appear and fresh:                         # it comes into the picture at the start of its checked way
                n_a = max(2, int(appear * FPS))
                for k in range(1, n_a + 1):
                    for n in movers:
                        self.X[n] = np.asarray(way[0], float)
                    for n in fresh:
                        self.style[n] = (0.0 if n in group else self.gm, self.parts[n].op * ease(k / n_a))
                    self.emit(k_step)
                step["appears"] = f"faded in at the start of its checked way, {np.round(way[0], 0).tolist()} from its place"
            t_joint = None
            joint_frames = []
            for k in range(1, n1 + n2 + 1):
                if k <= n1:
                    s = Lc * ease(k / n1)
                else:
                    u = (k - n1) / n2
                    s = Lc + (L - Lc) * (1 - (1 - u) ** 2)
                off = along(way, s)
                for n in movers:
                    self.X[n] = off
                r = min(1.0, k / n_r)
                self.style = styles(ease(r), ease(r))
                self.emit(k_step)
                self.audit["frames"] += 1
                if k > n1:
                    if t_joint is None:
                        t_joint = (len(self.frames) - 1) / FPS
                    joint_frames.append((len(self.frames) - 1, off.copy()))
                if k % 3 == 0 or k > n1:                 # the frame audit: the drawn offsets, re-checked
                    h = self.world.hits(movers, off, contain=False)
                    self.audit["moving"] += 1
                    if h:
                        self.audit["pairs"].append(dict(step=step["id"], frame=len(self.frames) - 1, mover=h[0][0],
                                                        other=h[0][1], depth=round(float(h[0][2]), 2)))
            for n in movers:
                self.X.pop(n, None)
        hold0 = len(self.frames)
        self.hold(HOLD_S, k_step)
        joint_frames += [(hold0 + 2, np.zeros(3)), (len(self.frames) - 1, np.zeros(3))]
        # the measurements, over the joint's frames (every third, and the hold)
        fr, feats = [], {}
        for i, (kf, off) in enumerate(joint_frames):
            if 0 < i < len(joint_frames) - 2 and i % 3:
                continue
            for n in movers:
                self.X[n] = off
            r = self.measure(group, mates, cam, off=off, ghost=ghost)
            fr.append(r["fraction"])
            for f in r["features"]:
                feats.setdefault(f["mate"], []).append((f["strict"], f["facing"], f["facing_share"]))
        for n in movers:
            self.X.pop(n, None)
        fmin = {m: dict(strict_min=round(min(x[0] for x in v), 3), facing_min=round(min(x[1] for x in v), 3),
                        facing_share=round(min(x[2] for x in v), 3)) for m, v in feats.items()}
        strict = min([v["strict_min"] for v in fmin.values()], default=None)
        facing = min([v["facing_min"] for v in fmin.values()], default=None)
        step.update(t_joint_start=round(t_joint, 2), visible_min=round(min(fr), 3),
                    visible_median=round(float(np.median(fr)), 3), features=fmin, feature_min_strict=strict,
                    feature_min_facing=facing, joint_frames_measured=len(fr),
                    feature_definition="each mate's vertices within 2 mm of the group at its place whose surface faces "
                                       "the group (direct3's feature, plus the facing filter), up to 160 points with "
                                       "their outward normals; hidden by anything but the group going onto it, and "
                                       "points on a half that the section takes away count as hidden")
        ok_a = min(fr) >= NEED_A
        ok_f = strict is None or strict >= NEED_F
        ok_ff = facing is None or facing >= NEED_F
        step["pass"] = bool(ok_a and ok_f)
        step["pass_facing_side"] = bool(ok_a and ok_ff)
        step["why"] = ("" if step["pass"] else
                       "; ".join(x for x in [None if ok_a else f"the group is {min(fr):.0%} visible",
                                             None if ok_f else f"a feature is {strict:.0%} visible over all its points"
                                             + (f" ({facing:.0%} of the side that faces the camera)" if ok_ff else "")]
                                 if x))
        # un-ghost and mute the group again
        n_r = int(0.4 * FPS)
        for k in range(1, n_r + 1):
            self.style = styles(1 - ease(k / n_r), 1 - ease(k / n_r))
            self.emit(k_step)
        self.style = {}
        self.accent = frozenset()
        step["t_end"] = round(self.t(), 2)
        self.steps.append(step)
        log(f"  step {step['id']}: {label} | path {step['path']} | visible {step['visible_min']:.2f}/"
            f"{step['visible_median']:.2f} | feat strict {strict} facing {facing} | ghost {len(ghost)} | "
            f"{'PASS' if step['pass'] else 'pass on the facing side' if step['pass_facing_side'] else 'FAIL'} {step['why']}")
        return step

    def swing(self, label, group, point, axis, deg, sec=2.4, ignore=(), sid=None, note="", check_deg=2.0, pivot=()):
        """One step: the group (a door and what rides on it) turned by deg about a real hinge, from where it is now to
        its place. The swing is checked every check_deg degrees against everything in the scene but the parts whose
        names start with `ignore` (the pivot's own), with the surface test of a carried path; the group's visible
        fraction and its mates' features are measured over the last quarter of the swing and the hold. A blocked
        swing is not drawn: the group fades out where it is and in at its place, and the step says so."""
        group = [n for n in group if n in self.shown]
        t_begin = self.t()
        base = {n: self.X.get(n) for n in group}
        self.dynamic |= set(group)
        ign = [n for n in self.order if n in self.shown and n.startswith(tuple(ignore))] if ignore else []

        def pose(a):
            Mh = VZ.hinge(point, axis, a)
            return {n: (Mh if base[n] is None else Mh @ VZ._xform_matrix(base[n])) for n in group}

        def put(Xs):
            for n in group:
                self.world.put(n, apply(Xs[n], self.parts[n].V).astype(np.float32), self.parts[n].F)
        end = pose(deg)
        home = all(np.allclose(np.asarray(end[n], float), np.eye(4), atol=1e-6) for n in group)
        put(end)
        at = self.rest_ok(group)
        k_chk = max(1, int(math.ceil(abs(deg) / check_deg)))
        bad = None
        for i in range(k_chk, -1, -1):
            put(pose(deg * i / k_chk))
            h = self.world.hits(group, np.zeros(3), ign, contain=False)
            if h:
                bad = (deg * (k_chk - i) / k_chk, h[0])
                break
        why = (f"clear, checked every {abs(deg) / k_chk:.1f} deg of the swing" +
               (f" against everything but {', '.join(ignore)} (the pivot's own parts)" if ignore else "") +
               (f" ({len(at)} pairs the model draws overlapping at rest allowed that deep)" if at else "")) if bad is None \
            else (f"blocked {abs(bad[0]):.0f} deg before its place: {bad[1][0][:44]} meets {bad[1][1][:54]} "
                  f"({bad[1][2]:.1f} mm deep)")
        for n in group:
            self.X[n] = end[n]
        mates = [m for m in self.mates_of(group, extra_skip=[n for n in self.order if pivot and n.startswith(tuple(pivot))])]
        cam = self.cam
        seat = self.measure(group, mates, cam, off=end[group[0]])
        ghost = list(seat["ghost"])
        mate_names = [m[0] for m in mates]
        step = dict(id=sid or f"{self.name}-{len(self.steps) + 1}", label=label, active=group, mates=mate_names,
                    section=bool(self.cuts), cut=sorted(self.cuts), ghosted=ghost, camera=cam.name,
                    path=f"swung {abs(deg):.0f} deg about its hinge" if bad is None else "fade in at its place",
                    path_check=why, t_start=round(t_begin, 2), about=[list(map(float, point)), list(map(float, axis))])
        if pivot:
            step["not_mates"] = (f"parts named {', '.join(pivot)}: the group turns on them and is joined to them before "
                                 "and after the step")
        if note:
            step["note"] = note
        k_step = len(self.steps)
        focus = set(group) | set(mate_names)
        self.dynamic |= set(ghost) | focus
        self.accent = frozenset(group)

        def styles(g):
            st = {n: (self.gm, self.parts[n].op * (1 - g) + min(self.parts[n].op, GHOST_OP) * g) for n in ghost}
            for n in focus:
                st[n] = (self.gm * (1 - g), self.parts[n].op)
            return st
        n_r = int(RAMP * FPS)
        joint = []
        if bad is None:
            n = max(2, int(round(sec * FPS)))
            for k in range(1, n + 1):
                Xs = pose(deg * ease(k / n))
                for nm in group:
                    self.X[nm] = Xs[nm]
                self.style = styles(ease(min(1.0, k / n_r)))
                self.emit(k_step)
                self.audit["frames"] += 1
                if k >= 0.75 * n:
                    joint.append((len(self.frames) - 1, Xs[group[0]]))
                if k % 3 == 0 or k == n:                 # the frame audit: the drawn angles, re-checked
                    put(Xs)
                    h = self.world.hits(group, np.zeros(3), ign, contain=False)
                    self.audit["moving"] += 1
                    if h:
                        self.audit["pairs"].append(dict(step=step["id"], frame=len(self.frames) - 1, mover=h[0][0],
                                                        other=h[0][1], depth=round(float(h[0][2]), 2)))
            t_joint = joint[0][0] / FPS
        else:
            for nm in group:
                self.X[nm] = base[nm] if base[nm] is not None else np.eye(4)
            n_f = int(0.6 * FPS)
            for k in range(1, n_f + 1):
                self.style = styles(ease(k / n_f))
                for nm in group:
                    self.style[nm] = (0.0, self.parts[nm].op * (1 - ease(k / n_f)))
                self.emit(k_step)
            for nm in group:
                self.X[nm] = end[nm]
            t_joint = self.t()
            for k in range(1, n_f + 1):
                for nm in group:
                    self.style[nm] = (0.0, self.parts[nm].op * ease(k / n_f))
                self.emit(k_step)
            self.style = styles(1.0)
        for nm in group:
            self.X[nm] = end[nm]
        put(end)
        hold0 = len(self.frames)
        self.hold(HOLD_S, k_step)
        joint += [(hold0 + 2, end[group[0]]), (len(self.frames) - 1, end[group[0]])]
        fr, feats = [], {}
        for i, (kf, Xg) in enumerate(joint):
            if 0 < i < len(joint) - 2 and i % 3:
                continue
            for nm in group:
                self.X[nm] = Xg
            r = self.measure(group, mates, cam, off=Xg, ghost=ghost)
            fr.append(r["fraction"])
            for f in r["features"]:
                feats.setdefault(f["mate"], []).append((f["strict"], f["facing"], f["facing_share"]))
        for nm in group:
            if home:
                self.X.pop(nm, None)
            else:
                self.X[nm] = end[nm]
        if home:
            for nm in group:
                self.world.put(nm, self.parts[nm].V, self.parts[nm].F)
        fmin = {m: dict(strict_min=round(min(x[0] for x in v), 3), facing_min=round(min(x[1] for x in v), 3),
                        facing_share=round(min(x[2] for x in v), 3)) for m, v in feats.items()}
        strict = min([v["strict_min"] for v in fmin.values()], default=None)
        facing = min([v["facing_min"] for v in fmin.values()], default=None)
        step.update(t_joint_start=round(t_joint, 2), visible_min=round(min(fr), 3),
                    visible_median=round(float(np.median(fr)), 3), features=fmin, feature_min_strict=strict,
                    feature_min_facing=facing, joint_frames_measured=len(fr),
                    feature_definition="each mate's vertices within 2 mm of the group at its place whose surface faces "
                                       "the group, up to 160 points with their outward normals; hidden by anything but "
                                       "the group closing onto it, and points on a half that the section takes away "
                                       "count as hidden")
        ok_a = min(fr) >= NEED_A
        ok_f = strict is None or strict >= NEED_F
        ok_ff = facing is None or facing >= NEED_F
        step["pass"] = bool(ok_a and ok_f)
        step["pass_facing_side"] = bool(ok_a and ok_ff)
        step["why"] = ("" if step["pass"] else
                       "; ".join(x for x in [None if ok_a else f"the group is {min(fr):.0%} visible",
                                             None if ok_f else f"a feature is {strict:.0%} visible over all its points"
                                             + (f" ({facing:.0%} of the side that faces the camera)" if ok_ff else "")]
                                 if x))
        n_r = int(0.4 * FPS)
        for k in range(1, n_r + 1):
            self.style = styles(1 - ease(k / n_r))
            self.emit(k_step)
        self.style = {}
        self.accent = frozenset()
        step["t_end"] = round(self.t(), 2)
        self.steps.append(step)
        log(f"  step {step['id']}: {label} | {step['path']} ({why[:90]}) | visible {step['visible_min']:.2f}/"
            f"{step['visible_median']:.2f} | feat strict {strict} facing {facing} | ghost {len(ghost)} | "
            f"{'PASS' if step['pass'] else 'pass on the facing side' if step['pass_facing_side'] else 'FAIL'} {step['why']}")
        return step

    def fade_fn(self, names, a0, a1, window=(0.0, 1.0)):
        """fn for run(): the parts' opacity from a0 to a1 of their own over the window."""
        names = [n for n in names if n in self.parts]
        self.dynamic |= set(names)

        def f(k, n):
            u = (k / n - window[0]) / max(window[1] - window[0], 1e-9)
            a = a0 + (a1 - a0) * ease(u)
            for nm in names:
                self.style[nm] = (self.gm, self.parts[nm].op * a)
        return f

    def hide(self, names):
        for n in names:
            self.shown.discard(n)
            self.style.pop(n, None)
            self.X.pop(n, None)
            self.world.drop(n)

    def show(self, names, X=None, opacity=None):
        for n in names:
            self.shown.add(n)
            self.dynamic.add(n)
            if X is not None:
                self.X[n] = X
            if opacity is not None:
                self.style[n] = (self.gm, self.parts[n].op * opacity)

    def place(self, names, off):
        """Parts drawn (and checked) at an offset from where the model has them."""
        for n in names:
            self.X[n] = np.asarray(off, float)
            self.dynamic.add(n)
            if n in self.world.g:
                self.world.move(n, off)

    def fade_out(self, names, sec=0.6, reason=""):
        names = [n for n in names if n in self.shown]
        if not names:
            return
        self.dynamic |= set(names)
        n_f = max(2, int(sec * FPS))
        for k in range(1, n_f + 1):
            for n in names:
                self.style[n] = (self.gm, self.parts[n].op * (1 - ease(k / n_f)))
            self.emit()
        self.hide(names)
        self.notes.append(dict(t=round(self.t() - sec, 2), what="fade out", names=names, reason=reason))

    def fade_in(self, names, sec=0.8, reason=""):
        names = [n for n in names if n in self.parts and n not in self.shown]
        if not names:
            return
        for n in names:
            self.shown.add(n)
            self.dynamic.add(n)
            self.world.put(n, self.parts[n].V, self.parts[n].F)
        n_f = max(2, int(sec * FPS))
        for k in range(1, n_f + 1):
            for n in names:
                self.style[n] = (self.gm, self.parts[n].op * ease(k / n_f))
            self.emit()
        for n in names:
            self.style.pop(n, None)
        self.notes.append(dict(t=round(self.t() - sec, 2), what="fade in", names=names, reason=reason))

    def remove(self, label, group, ways, carry=CARRY, sid=None, vanish=0.0, note=""):
        """A group taken out along a checked path (the reverse of going in)."""
        group = [n for n in group if n in self.shown]
        t_begin = self.t()
        for n in group:
            self.dynamic.add(n)
        name, way, why = self.find_path(group, ways)
        mates = self.mates_of(group)
        cam = self.cam
        seat = self.measure(group, mates, cam, off=np.zeros(3))
        ghost = list(seat["ghost"])
        for n in ghost:
            self.dynamic.add(n)
        step = dict(id=sid or f"{self.name}-{len(self.steps) + 1}", label=label, active=group, mates=[m[0] for m in mates],
                    section=bool(self.cuts), cut=sorted(self.cuts), ghosted=ghost, camera=cam.name, path=name or "none",
                    path_check=why, t_start=round(t_begin, 2), out=True)
        k_step = len(self.steps)
        self.accent = frozenset(group)
        n_r = int(RAMP * FPS)

        def styles(g):
            st = {n: (self.gm, self.parts[n].op * (1 - g) + min(self.parts[n].op, GHOST_OP) * g) for n in ghost}
            for n in group:
                st[n] = (self.gm * (1 - g), self.parts[n].op)
            return st
        for k in range(1, n_r + 1):
            self.style = styles(ease(k / n_r))
            self.emit(k_step)
        fr = [self.measure(group, mates, cam, off=np.zeros(3), ghost=ghost)["fraction"]]
        if way is None:
            n_f = int(0.8 * FPS)
            for k in range(1, n_f + 1):
                for n in group:
                    self.style[n] = (0.0, self.parts[n].op * (1 - ease(k / n_f)))
                self.emit(k_step)
            step["path"] = "fade out at its place"
        else:
            rev = way[::-1]
            L = length(rev)
            T1 = min(max(L / carry, 1.2), 2.4)
            n1 = int(round(T1 * FPS))
            for k in range(1, n1 + 1):
                off = along(rev, L * ease(k / n1))
                for n in group:
                    self.X[n] = off
                self.emit(k_step)
                self.audit["frames"] += 1
                if k % 3 == 0:
                    h = self.world.hits(group, off, contain=False)
                    self.audit["moving"] += 1
                    if h:
                        self.audit["pairs"].append(dict(step=step["id"], frame=len(self.frames) - 1, mover=h[0][0],
                                                        other=h[0][1], depth=round(float(h[0][2]), 2)))
        if vanish and way is not None:                   # taken away from the end of its checked way: not drawn leaving
            n_v = max(2, int(vanish * FPS))
            for k in range(1, n_v + 1):
                for n in group:
                    self.style[n] = (0.0, self.parts[n].op * (1 - ease(k / n_v)))
                self.emit(k_step)
            step["vanishes"] = f"faded out at the end of its checked way, {np.round(way[0], 0).tolist()} from its place"
        if note:
            step["note"] = note
        for n in group:
            self.shown.discard(n)
            self.X.pop(n, None)
            self.world.drop(n)
        for k in range(1, int(0.3 * FPS) + 1):
            self.style = styles(1 - ease(k / int(0.3 * FPS)))
            self.emit(k_step)
        self.style = {}
        self.accent = frozenset()
        step.update(t_joint_start=round(t_begin + RAMP, 2), t_end=round(self.t(), 2), visible_min=round(min(fr), 3),
                    visible_median=round(min(fr), 3), features={}, feature_min_strict=None, feature_min_facing=None,
                    feature_definition="a part taken out: no joint is made, so only the group's visible fraction as it "
                                       "leaves its place is measured")
        step["pass"] = step["pass_facing_side"] = bool(min(fr) >= NEED_A)
        step["why"] = "" if step["pass"] else f"the group is {min(fr):.0%} visible"
        self.steps.append(step)
        log(f"  step {step['id']}: {label} | out by {step['path']} | visible {step['visible_min']:.2f} | "
            f"{'PASS' if step['pass'] else 'FAIL'}")
        return step


def cams_around(center, dist, azimuths=range(0, 360, 30), elevations=(10, 24, 38, 54), angle=30.0, tag=""):
    out = VZ.around(center, dist, azimuths=azimuths, elevations=elevations, angle=angle)
    return [Cam(c.pos, c.focal, c.angle, c.up, f"{tag}{c.name}") for c in out]


def frame_dist(size_mm, share=0.30, angle=30.0):
    """Camera distance at which a length size_mm spans `share` of the picture's width."""
    return size_mm / (share * 2 * math.tan(math.radians(angle) / 2) * ASPECT)


# ------------------------------------------------------------------------------------------------ rendering
class Renderer:
    def __init__(self, clip):
        import pyvista as pv
        self.pv = pv
        self.c = clip
        VZ.buffer(ID_SIZE).close()                       # the ID buffer's window, before the picture's opens
        VZ._BUF.clear()
        pv.OFF_SCREEN = True
        self.pl = pv.Plotter(off_screen=True, window_size=[W, H])
        self.pl.set_background("white")
        aa = os.environ.get("DV_AA", "fxaa")           # 0.33 s a frame under llvmpipe; MSAA x 4 takes 2.3 s
        try:
            if aa == "msaa":
                self.pl.enable_anti_aliasing("msaa", multi_samples=4)
            elif aa == "fxaa":
                self.pl.enable_anti_aliasing("fxaa")
        except Exception:
            pass
        if os.environ.get("DV_PEEL", "0") != "0":         # depth peeling drops translucent parts under xvfb's llvmpipe
            try:
                self.pl.enable_depth_peeling(number_of_peels=4, occlusion_ratio=0.0)
            except Exception:
                pass
        seen = clip.in_view()
        self.culled = [n for n in clip.order if n not in seen]
        self.static = [n for n in clip.order if n not in clip.dynamic and n in seen]
        self.dyn = [n for n in clip.order if n in clip.dynamic and n in seen]
        self._build_static()
        self.act, self.edg = {}, {}
        for n in self.dyn:
            p = clip.parts[n]
            a = self.pl.add_mesh(p.pd, color=tuple(p.rgb), opacity=p.op, smooth_shading=False, specular=0.15,
                                 ambient=0.28, diffuse=0.78, show_scalar_bar=False, name=f"p:{n}")
            a.SetVisibility(False)
            self.act[n] = a
            e = self._edges(p.pd)
            if e is not None:
                ea = self.pl.add_mesh(e, color=(0.25, 0.27, 0.30), line_width=1.0, opacity=0.6, lighting=False,
                                      name=f"e:{n}")
                ea.SetVisibility(False)
                self.edg[n] = ea
        self.cut_act = {}
        self.last_state = None
        self.pl.screenshot(return_img=True)

    def _edges(self, pd):
        try:
            e = pd.extract_feature_edges(feature_angle=40.0, boundary_edges=True, non_manifold_edges=False,
                                         manifold_edges=False)
            return e if e.n_cells else None
        except Exception:
            return None

    def _build_static(self):
        """Everything that never moves or changes, as one mesh. Colors are per point (parts share no points): per-cell
        colors go through a buffer texture, and above about a million cells llvmpipe draws nothing at all."""
        Vs, Fs, o = [], [], 0
        full, mut = [], []
        for n in self.static:
            p = self.c.parts[n]
            Vs.append(p.V)
            Fs.append(p.F + o)
            o += len(p.V)
            full.append(np.repeat((p.rgb * 255)[None, :], len(p.V), 0))
            mut.append(np.repeat(((p.rgb * (1 - MUTE) + MUTE_TO * MUTE) * 255)[None, :], len(p.V), 0))
        self.gm = None
        self.st_edges = None
        if not Vs:
            self.st_act = None
            return
        pd = VZ.to_polydata(np.vstack(Vs), np.vstack(Fs))
        self.c_full, self.c_mut = np.vstack(full), np.vstack(mut)
        pd.point_data["rgb"] = self.c_full.astype(np.uint8)
        self.st_pd = pd
        self.st_act = self.pl.add_mesh(pd, scalars="rgb", rgb=True, smooth_shading=False, specular=0.1, ambient=0.3,
                                       diffuse=0.75, show_scalar_bar=False, name="static")
        e = self._edges(pd)
        if e is not None:
            e.clear_data()
            self.st_edges = self.pl.add_mesh(e, color=(0.35, 0.37, 0.40), line_width=1.0, opacity=EDGE_OP, lighting=False,
                                             name="static-edges")

    def _place(self, act, X):
        VZ.IDBuffer._place(None, act, X)

    def draw(self, fr):
        c, pl = self.c, self.pl
        if self.st_act is not None and (self.gm is None or abs(fr["gm"] - self.gm) > 1e-6):
            self.gm = fr["gm"]
            self.st_pd.point_data["rgb"] = (self.c_full * (1 - self.gm) + self.c_mut * self.gm).astype(np.uint8)
            self.st_pd.Modified()
        shown, X, style, cuts, accent = fr["shown"], fr["X"], fr["style"], fr["cuts"], fr["accent"]
        for n in self.dyn:
            a = self.act[n]
            e = self.edg.get(n)
            vis = n in shown and n not in cuts
            p = c.parts[n]
            m, op = style.get(n, (fr["gm"], p.op))
            if op <= 0.004:
                vis = False
            a.SetVisibility(vis)
            if e is not None:
                e.SetVisibility(vis)
            if not vis:
                continue
            rgb = p.rgb * (1 - MUTE * m) + MUTE_TO * MUTE * m
            pr = a.GetProperty()
            pr.SetColor(*map(float, rgb))
            pr.SetOpacity(float(op))
            self._place(a, X.get(n))
            if e is not None:
                self._place(e, X.get(n))
                ep = e.GetProperty()
                if n in accent:
                    ep.SetColor(*ACCENT)
                    ep.SetLineWidth(2.6)
                    ep.SetOpacity(1.0)
                else:
                    ep.SetColor(0.25, 0.27, 0.30)
                    ep.SetLineWidth(1.0)
                    ep.SetOpacity(0.6 * min(1.0, op / max(p.op, 1e-6)) if op < p.op else 0.6)
        # the cut housings
        live = set()
        for n, (kid, a_gone) in cuts.items():
            key = (n, kid)
            live.add(key)
            if key not in self.cut_act:
                cd = self._cutdata[kid]
                p = c.parts[n]
                kept = cd["kept"]
                acts = []
                if kept.n_cells:
                    col = np.repeat(((p.rgb * (1 - MUTE) + MUTE_TO * MUTE) * 255)[None, :], kept.n_cells, 0)
                    if "cap" in kept.cell_data:
                        col[kept.cell_data["cap"] > 0] = np.array(CAP) * 255
                    kept.cell_data["rgb"] = col.astype(np.uint8)
                    acts.append(pl.add_mesh(kept, scalars="rgb", rgb=True, opacity=max(p.op, 0.55), smooth_shading=False,
                                            show_scalar_bar=False, name=f"k:{n}:{kid}"))
                    ek = self._edges(kept)
                    if ek is not None:
                        acts.append(pl.add_mesh(ek, color=(0.55, 0.30, 0.05), line_width=1.6, lighting=False,
                                                name=f"ke:{n}:{kid}"))
                g = pl.add_mesh(cd["gone"], color=tuple(p.rgb * (1 - MUTE) + MUTE_TO * MUTE), opacity=p.op,
                                smooth_shading=False, show_scalar_bar=False, name=f"g:{n}:{kid}")
                self.cut_act[key] = (acts, g, p.op)
            acts, g, op0 = self.cut_act[key]
            for a in acts:
                a.SetVisibility(True)
            g.SetVisibility(a_gone > 0.004)
            g.GetProperty().SetOpacity(float(op0 * a_gone))
        for key, (acts, g, _) in self.cut_act.items():
            if key not in live:
                for a in acts:
                    a.SetVisibility(False)
                g.SetVisibility(False)
        cam = fr["cam"]
        k = pl.camera
        k.position, k.focal_point, k.up = cam.pos, cam.focal, cam.up
        k.view_angle = cam.angle
        k.clipping_range = (20.0, 12000.0)
        pl.render()
        return np.asarray(pl.screenshot(return_img=True))[:, :, :3]

    def key(self, fr):
        cam = fr["cam"]
        return (cam.pos, cam.focal, cam.angle, round(fr["gm"], 4), fr["shown"], fr["accent"],
                tuple(sorted((n, tuple(np.round(np.asarray(x, float).ravel(), 3))) for n, x in fr["X"].items()
                             if x is not None)),
                tuple(sorted((n, round(v[0], 3), round(v[1], 3)) for n, v in fr["style"].items())),
                tuple(sorted((n, v[0], round(v[1], 3)) for n, v in fr["cuts"].items())))


def render(clip, stills=None, mp4=None):
    """stills: frame indices -> a contact sheet (returned as a PIL image); mp4: every frame, piped to ffmpeg."""
    from PIL import Image
    cutdata = {}
    for c in list(clip.cuts.values()) + getattr(clip, "_cut_keep", []):
        cutdata[id(c["kept"])] = c
    R = Renderer(clip)
    R._cutdata = cutdata
    log(f"  renderer: {len(R.static)} parts merged, {len(R.dyn)} on their own")
    if stills is not None:
        ims = []
        for k in stills:
            ims.append(Image.fromarray(R.draw(clip.frames[k])))
        cols = 4
        rows = (len(ims) + cols - 1) // cols
        tw, th = 640, 300
        sheet = Image.new("RGB", (cols * tw, rows * th), "white")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % cols) * tw, (i // cols) * th))
        R.pl.close()
        return sheet
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", str(mp4)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0, last_key, img, drawn = time.time(), None, None, 0
    for i, fr in enumerate(clip.frames):
        k = R.key(fr)
        if k != last_key:
            img = R.draw(fr)
            last_key = k
            drawn += 1
        ff.stdin.write(img.tobytes())
        if i % 150 == 0:
            log(f"    frame {i}/{len(clip.frames)} ({drawn} drawn, {time.time() - t0:.0f} s)")
    ff.stdin.close()
    ff.wait()
    R.pl.close()
    log(f"  {mp4}: {len(clip.frames)} frames, {drawn} drawn, {time.time() - t0:.0f} s")
    return drawn


def finish(clip, stills_only=False):
    """Contact sheet, the clip's JSON, then every frame."""
    OUT.mkdir(parents=True, exist_ok=True)
    SCR.mkdir(parents=True, exist_ok=True)
    n = len(clip.frames)
    marks = sorted({0, n - 1} | {min(n - 1, int((s["t_joint_start"] + 0.2) * FPS)) for s in clip.steps}
                   | {min(n - 1, int((s["t_end"] - 0.6) * FPS)) for s in clip.steps})
    if len(marks) > 12:
        marks = [marks[i] for i in np.linspace(0, len(marks) - 1, 12).astype(int)]
    meta = dict(clip=clip.name, model_key=clip.key, model_hash=clip.sig, fps=FPS, frames=n, seconds=round(n / FPS, 2),
                size=[W, H], id_buffer=list(ID_SIZE), need=dict(active=NEED_A, feature=NEED_F),
                steps=clip.steps, notes=clip.notes,
                frame_audit=dict(method="every third drawn frame of each carried group, and every frame of its last "
                                        "25 mm, re-checked at the drawn offset with story3.JWorld.hits (python-fcl, mover "
                                        "shrunk 0.3 mm; 1.5 mm allowed, or a pair's own depth at rest in the model) "
                                        "against everything in the scene", moving_frames_checked=clip.audit["moving"],
                                 pairs_too_deep=len(clip.audit["pairs"]), pairs=clip.audit["pairs"][:20]),
                rest_overlaps_allowed=clip.rest_pairs,
                contact_frames=marks)
    (OUT / f"{clip.name}.json").write_text(json.dumps(meta, indent=1))
    sheet = render(clip, stills=marks)
    sheet.save(OUT / f"contact-{clip.name}.jpg", quality=86)
    log(f"  contact sheet: {OUT / ('contact-' + clip.name + '.jpg')} ({len(marks)} frames)")
    if stills_only:
        return meta
    render(clip, mp4=SCR / f"{clip.name}.mp4")
    (SCR / f"{clip.name}.DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    return meta


if __name__ == "__main__":
    import clips
    name = sys.argv[1]
    clip = getattr(clips, name.replace("-", "_"))()
    finish(clip, stills_only="--stills" in sys.argv)
