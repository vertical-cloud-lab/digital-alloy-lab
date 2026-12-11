"""The assembly-animation skill's rules for the v3 renderer (#364; `.github/skills/assembly-animation/SKILL.md`).

Before a chapter is drawn, every step of its timeline (a part or group carried in or out on its path, a line laid or
taken up, a fade, a lid or door swung on its hinge) is looked at from the camera that will draw it, with
`../visibility.py`'s ID buffer (320 x 240, the picture's 4:3), at the times its joint is made: as the part starts its
last 25 % of travel and as it seats (for a part taken out: as it leaves its place). For each step:

- **mates**: the parts drawn then whose surface comes within 2 mm of the active part's at its place (a k-d tree on the
  vertices); the active part is the step's biggest drawn piece;
- **ghosted**: the parts in front of the active part covering more than 2 % of its pixels (`occluders`), other than
  its group, its mates and the housings, drawn at 20 % opacity (half a second in and out);
- **section**: a housing in front of it (the purge box, the cube's frame and plates, the cabinet's body, the box lid)
  is cut by a plane facing the camera, through the active part's near side (a VTK clipping plane on those actors);
- **muted**: everything else drawn, its color 60 % toward light gray, while any step is under way;
- **camera**: kept while the step passes; when it doesn't, the chapter's camera and 24 candidates round the active
  part (8 azimuths x 3 elevations at the camera's own distance) are scored (`score_cameras`, everything but the
  active part and its mates see-through, as ghosting would make them), and the camera moves to the best on an eased
  path sized to the camera check's speed limit (`frames_for`), ending as the step starts, and holds there at least 5 s
  (until the chapter's next cut);
- **measured**: the active part's visible fraction (after ghosting and the cut, in frame) and each mate's mating
  feature (its vertices within 2 mm of the active part at its place, with their outward normals; hidden by anything
  but the part going onto it): pass when the active part is at least 70 % and every feature at least 90 % at both
  times.

The numbers go to `$FT_VIDEO/frames/chN/visibility.json`; `audit3.py` puts them in `out/audit.json` and the README's
table. The measurements are made on the same timeline states and cameras the frames are drawn from (the renderer
applies the same ghosting, cut and camera), not on the JPEGs.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E  # noqa: E402
import visibility as VZ  # noqa: E402

HOUSING = re.compile(r"^(A\||B\|)?(Saginaw|Ideal Vacuum 12|Cube (top|bottom|front|back|left|right) plate|Control cabinet.*\[body"
                     r"|Box door \(the lid\)|Closed-loop box: Hammond)")
GHOST_OP = 0.20                      # the skill: 10-30 %
GHOST_SHARE = 0.02                   # ghost what covers more than 2 % of the active part
MUTE = 0.60                          # installed parts' color, this far toward MUTE_TO
MUTE_TO = np.array([0.84, 0.855, 0.87])
RAMP = 0.5                           # s: ghosting and muting fade in and out over this
HOLD = 0.4                           # s after a step's end that it stays the active step
MATE_MM = 2.0
NEED_A, NEED_F = 0.70, 0.90
MIN_HOLD = 5.0                       # s: a camera moved to is held at least this long
MAX_SEARCH = int(os.environ.get("FT_V3_MAX_SEARCH", "60"))   # camera searches a chapter (one per group of steps)
WIN = float(os.environ.get("FT_V3_WIN", "9.0"))   # s: one camera serves the steps of this long a run, in one shot
SCORE_N = 4                          # the group's worst steps a candidate camera is scored on
GAIN = 0.10                          # a camera of its own must lift the group's score this much over the shot's
STEP_WHAT = ("adding", "taking out", "lay", "take up", "lifting out", "putting back", "fade in", "fade out",
             "swing open", "swing shut")
OUT_WHAT = ("taking out", "take up", "lifting out", "fade out", "swing open")
JOINT_WHAT = ("adding", "lay", "putting back", "fade in", "swing shut")   # #364: steps that make a joint, where
#                                                     the mating features must show (NEED_F)


def _world(P, X):
    """Points of a part's own frame moved by its xform (a translation, or a 4 x 4)."""
    P = np.asarray(P, float)
    if np.ndim(X) == 1:
        return P + np.asarray(X, float)
    X = np.asarray(X, float)
    return P @ X[:3, :3].T + X[:3, 3]


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def rgb2hex(c):
    c = np.clip(np.asarray(c) * 255.0 + 0.5, 0, 255).astype(int)
    return "#%02x%02x%02x" % tuple(c)


def muted(color, m):
    return rgb2hex(hex2rgb(color) * (1 - MUTE * m) + MUTE_TO * MUTE * m)


def _vnormals(V, F):
    """Area-weighted vertex normals (OCC's tessellation winds faces outward)."""
    V = np.asarray(V, float)
    F = np.asarray(F)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for c in range(3):
        np.add.at(vn, F[:, c], fn)
    n = np.linalg.norm(vn, axis=1, keepdims=True)
    return vn / np.maximum(n, 1e-12)


def _polydata(V, F):
    import pyvista as pv
    F = np.asarray(F)
    return pv.PolyData(np.asarray(V, np.float32), np.hstack([np.full((len(F), 1), 3), F]).ravel())


class Director:
    def __init__(self, story, fps=E.FPS):
        self.s = story
        self.tl = story.tl
        self.fps = fps
        self.pd = {}
        self.mpd = {}
        self.vn = {}
        self.steps = []
        self.track = []                   # [(t0, t1, cams list, shot name)]: camera moves and holds
        self.rows = []
        self.searches = 0

    # ---- the scene as a frame draws it
    def _pd(self, n, mo=None):
        if mo is None:
            if n not in self.pd:
                a = self.tl.actors[n]
                self.pd[n] = _polydata(a.V, a.F)
            return self.pd[n]
        key = (n, str(mo[0]))
        if key not in self.mpd:
            if len(self.mpd) > 400:
                self.mpd.clear()
            self.mpd[key] = _polydata(mo[1], self.tl.actors[n].F)
        return self.mpd[key]

    def scene(self, t):
        st = self.tl.state(t)
        names, meshes, xf = [], [], []
        for n, a in self.tl.actors.items():
            x = st[n]
            if not x["vis"] or x["op"] <= 0.05:
                continue
            off = np.asarray(x["off"], float) + np.asarray(x["stage"], float)
            sc = x.get("scale")
            if sc is None:
                X = off
            else:
                X = np.eye(4)
                X[:3, :3] = np.diag(sc[:3])
                X[:3, 3] = off + np.array([0.0, 0.0, sc[3]]) - np.diag(sc[:3]) @ np.array([0.0, 0.0, sc[3]])
            names.append(n)
            meshes.append(self._pd(n, x.get("morph")))
            xf.append(X)
        return st, names, meshes, xf

    # ---- steps
    def collect(self):
        tl = self.tl
        for nt in tl.notes:
            if "how" not in nt or nt.get("what") not in STEP_WHAT:
                continue
            g = [k for k in nt["names"] if k in tl.actors and tl.actors[k].kind == "part"]
            if not g:
                continue
            t0, dur = float(nt["t"]), float(nt.get("seconds") or 0.5)
            out = nt["what"] in OUT_WHAT
            tj = [t0 + 0.05, t0 + 0.25 * dur] if out else [t0 + 0.75 * dur, t0 + dur - 0.02]
            self.steps.append(dict(t0=t0, t1=t0 + dur, what=nt["what"], how=nt["how"], g=g, tj=tj, out=out))
        self.steps.sort(key=lambda s_: s_["tj"][-1])

    def _mates(self, st_place, names, g, act):
        """Mates of the step: parts drawn whose vertices come within MATE_MM of the active part's at its place, with
        the feature (their vertices near it, local frame) and its normals."""
        from scipy.spatial import cKDTree
        tl = self.tl
        A = np.asarray(tl.actors[act].V, float)
        lo, hi = A.min(0) - MATE_MM, A.max(0) + MATE_MM
        tree = None
        out = []
        ca = (A.min(0) + A.max(0)) / 2.0
        for n in names:
            if n in g or tl.actors[n].kind != "part":
                continue
            B = np.asarray(tl.actors[n].V, float)
            if HOUSING.search(n) and np.all(ca >= B.min(0)) and np.all(ca <= B.max(0)):
                continue                                   # the box round it: cut away, not a mate
            off = np.asarray(st_place[n]["off"], float) + np.asarray(st_place[n]["stage"], float)
            Bw = B + off
            m = np.all((Bw >= lo) & (Bw <= hi), axis=1)
            if m.sum() < 3:
                continue
            if tree is None:
                tree = cKDTree(A)
            d, _ = tree.query(Bw[m], distance_upper_bound=MATE_MM)
            near = np.flatnonzero(m)[np.isfinite(d)]
            if len(near) < 3:
                continue
            if n not in self.vn:
                self.vn[n] = _vnormals(tl.actors[n].V, tl.actors[n].F)
            sel = near if len(near) <= 160 else near[np.linspace(0, len(near) - 1, 160).astype(int)]
            out.append((n, B[sel], self.vn[n][sel], len(near)))
        out.sort(key=lambda r: -r[3])
        return out[:4]

    def measure(self, step, t, cam, mates_spec):
        st, names, meshes, xf = self.scene(t)
        idx = {n: i for i, n in enumerate(names)}
        g = [k for k in step["g"] if k in idx]
        if not g:
            return None
        act = max(g, key=lambda k: float(np.ptp(self.tl.actors[k].V, axis=0).sum()))
        a = idx[act]
        mates = [m for m in mates_spec if m[0] in idx]
        keep = set(g) | {m[0] for m in mates}
        occ = VZ.occluders(meshes, a, cam, xforms=xf)
        ghost, cut = [], []
        for j, share in occ:
            n = names[j]
            if n in keep or share < GHOST_SHARE:
                continue
            (cut if HOUSING.search(n) else ghost).append(n)
        st_ = [idx[n] for n in ghost + cut]
        v = VZ.visibility(meshes, a, cam, xforms=xf, see_through=st_)
        through = []
        if v["fraction"] < NEED_A and mates:
            # #364, the skill's "section cut for steps inside something": a mate that covers the part (a heater in its
            # bore) is cut through the part's center, square to the view, so the part and the far half of its seat show
            mn = {m[0] for m in mates}
            through = [names[j] for j, sh in occ if names[j] in mn and sh >= GHOST_SHARE]
            if through:
                v2 = VZ.visibility(meshes, a, cam, xforms=xf, see_through=st_ + [idx[n] for n in through])
                if v2["fraction"] > v["fraction"] + 0.05:
                    v = v2
                else:
                    through = []
        c = _world(np.asarray(self.tl.actors[act].V, float), xf[a])
        c = (c.min(0) + c.max(0)) / 2.0
        vd = np.asarray(cam.pos, float) - c
        vd /= max(np.linalg.norm(vd), 1e-9)
        feats = []
        for (n, pts, nrm, _) in mates:
            see = st_ + [idx[k] for k in g]
            if n in through:                                # only the far half of a cut mate is left to see
                far = (_world(pts, xf[idx[n]]) - c) @ vd <= 0.0
                if far.sum() < 3:
                    continue
                pts, nrm, see = pts[far], nrm[far], see + [idx[n]]
            f = VZ.feature_visible_fraction(meshes, idx[n], pts, cam, xforms=xf, normals=nrm, see_through=see)
            feats.append((n, float(f)))
        need_f = step["what"] in JOINT_WHAT
        return dict(t=round(t, 2), active=act, fraction=float(v["fraction"]), in_frame=float(v["in_frame"]),
                    alone_px=int(v["alone_px"]), ghost=ghost, cut=cut, through=through, features=feats, center=c,
                    ok=bool(v["fraction"] >= NEED_A and (not need_f or all(f >= NEED_F for _, f in feats))))

    # ---- the camera
    def cut_at(self, t):
        """Index of the chapter's shot (a cut; a drift inside a shot is not one) at t."""
        k = 0
        for i, x in enumerate(self.tl.shots):
            if x[0] <= t and x[3] != "drift":
                k = i
        return k

    def cam_at(self, t):
        base, shot = self.tl.cam_at(t)
        cut = self.cut_at(t)
        for (t0, t1, cams, c0, live) in reversed(self.track):
            if t < t0:
                continue
            if c0 != cut:
                break                                   # the chapter cut to another shot since: follow it
            if t < t1:
                k = min(len(cams) - 1, int((t - t0) * self.fps))
                return cams[k], shot
            return (base if live else cams[-1]), shot   # live: back on the shot's own (drifting) camera
        return base, shot

    def _path(self, a, b, n):
        return [c if isinstance(c, E.Cam) else E.Cam(tuple(c.pos), tuple(c.focal), float(c.angle), tuple(c.up), "")
                for c in VZ.smooth_path(a, b, n)]

    def quick(self, step, t, cam):
        """measure() for scoring cameras: every part but the step's and its mates' is taken as seen through (the
        measure ghosts or cuts whatever covers more than GHOST_SHARE of it), so one render plus one per mate."""
        st, names, meshes, xf = self.scene(t)
        idx = {n: i for i, n in enumerate(names)}
        g = [k for k in step["g"] if k in idx]
        if not g:
            return None
        act = max(g, key=lambda k: float(np.ptp(self.tl.actors[k].V, axis=0).sum()))
        mates = [m for m in step["mates"] if m[0] in idx]
        keep = set(g) | {m[0] for m in mates}
        see = [i for i, n in enumerate(names) if n not in keep]
        v = VZ.visibility(meshes, idx[act], cam, xforms=xf, see_through=see)
        feats = [(n, float(VZ.feature_visible_fraction(meshes, idx[n], pts, cam, xforms=xf, normals=nrm,
                                                        see_through=see + [idx[k] for k in g])))
                 for (n, pts, nrm, _) in mates]
        return dict(fraction=float(v["fraction"]), features=feats,
                    ok=bool(v["fraction"] >= NEED_A and all(f >= NEED_F for _, f in feats)))

    def _group_score(self, grp, cam):
        """Mean over the group's steps of 0.7 x min(1, active / NEED_A) + 0.3 x min(1, worst feature / NEED_F)."""
        sc, rows = [], []
        for step in grp:
            r = self.quick(step, step["tj"][-1], cam)
            if r is None:
                continue
            fa = min(1.0, r["fraction"] / NEED_A)
            ff = [min(1.0, f / NEED_F) for _, f in r["features"]]
            sc.append(0.7 * fa + 0.3 * (min(ff) if ff else fa))
            rows.append(r)
        return (float(np.mean(sc)) if sc else 0.0), rows

    def _group_cams(self, grp, base):
        """Candidates round the group's active parts where they are at their measure times, at a distance that frames
        them (never farther than the shot's camera)."""
        pts = []
        for step in grp:
            st = self.tl.state(step["tj"][-1])
            for k in step["g"]:
                if k not in self.tl.actors or not st[k]["vis"]:
                    continue
                off = np.asarray(st[k]["off"], float) + np.asarray(st[k]["stage"], float)
                V = np.asarray(self.tl.actors[k].V, float)
                pts += [V.min(0) + off, V.max(0) + off]
        if not pts:
            return []
        P = np.array(pts)
        lo, hi = P.min(0), P.max(0)
        c = (lo + hi) / 2.0
        r = max(float(np.linalg.norm(hi - lo)) / 2.0, 20.0)
        bd = float(np.linalg.norm(np.asarray(base.pos, float) - np.asarray(base.focal, float)))
        th = math.tan(math.radians(base.angle) / 2.0)
        d = min(bd, max(r / th * 1.3, 150.0))
        return VZ.around(c, d, azimuths=range(0, 360, 45), elevations=(25, 50), angle=base.angle)  # 16

    def _search(self, step, t, cam, mates_spec):
        st, names, meshes, xf = self.scene(t)
        idx = {n: i for i, n in enumerate(names)}
        g = [k for k in step["g"] if k in idx]
        if not g:
            return None
        act = max(g, key=lambda k: float(np.ptp(self.tl.actors[k].V, axis=0).sum()))
        a = idx[act]
        mates = [m for m in mates_spec if m[0] in idx]
        keep = {idx[k] for k in g} | {idx[m[0]] for m in mates}
        see = [i for i in range(len(names)) if i not in keep]
        A = np.asarray(self.tl.actors[act].V, float) + (xf[a] if np.ndim(xf[a]) == 1 else 0.0)
        c = (A.min(0) + A.max(0)) / 2.0
        base, _ = self.tl.cam_at(t)
        dist = float(np.linalg.norm(np.asarray(cam.pos) - np.asarray(cam.focal)))
        cands = [cam, base] + VZ.around(c, dist, azimuths=range(0, 360, 45), elevations=(20, 40, 60), angle=cam.angle)
        feats = [(idx[m[0]], m[1], m[2]) for m in mates]
        k, rows = VZ.score_cameras(meshes, a, [idx[m[0]] for m in mates], cands, prev=cam, features=feats,
                                   see_through=see, xforms=xf)
        self.searches += 1
        if k is None:
            return None
        new = cands[k]
        if not isinstance(new, E.Cam):
            new = E.Cam(tuple(new.pos), tuple(new.focal), float(new.angle), tuple(new.up), getattr(new, "name", ""))
        return new, rows[k], k

    def run(self, out_json=None):
        """#364: one camera per group of steps (a run of at most WIN s inside one shot), scored on every step of the
        group; a group that the shot's own camera serves well enough goes back to it."""
        t_start = time.time()
        self.collect()
        for step in self.steps:
            tj = step["tj"]
            st_place, names, _, _ = self.scene(tj[-1] if not step["out"] else tj[0])
            act_all = [k for k in step["g"] if k in names] or step["g"]
            act = max(act_all, key=lambda k: float(np.ptp(self.tl.actors[k].V, axis=0).sum()))
            step["mates"] = self._mates(st_place, names, step["g"], act) if act in self.tl.actors else []
        groups, cur = [], []
        for step in self.steps:
            t = step["tj"][-1]
            if cur and (t - cur[0]["tj"][-1] > WIN or self.cut_at(t) != self.cut_at(cur[0]["tj"][-1])):
                groups.append(cur)
                cur = []
            cur.append(step)
        if cur:
            groups.append(cur)
        away, prev_cut = False, None
        for grp in groups:
            g_t0 = min(s_["t0"] for s_ in grp)
            t_m = grp[0]["tj"][-1]
            cut = self.cut_at(t_m)
            if cut != prev_cut:
                away = False                                # a new shot starts on its own camera
            prev_cut = cut
            base = self.tl.cam_at(t_m)[0]
            pick, info = None, None
            if self.searches < MAX_SEARCH:
                per = [self._group_score([st_], base) for st_ in grp]          # each step on the shot's camera
                b_rows = [r for _, rr in per for r in rr]
                if b_rows and not all(r["ok"] for r in b_rows):
                    self.searches += 1
                    # score the candidates on the group's worst steps on the shot's camera (at most SCORE_N)
                    worst = sorted(range(len(grp)), key=lambda i: per[i][0] if per[i][1] else 9.0)[:SCORE_N]
                    sub = [grp[i] for i in sorted(worst)]
                    sub_b = float(np.mean([per[i][0] for i in worst]))
                    best_s, best_c = sub_b, None
                    for cnd in self._group_cams(grp, base):
                        sc_, _ = self._group_score(sub, cnd)
                        if sc_ > best_s + 1e-6:
                            best_s, best_c = sc_, cnd
                    if best_c is not None and best_s >= sub_b + GAIN:
                        b_score = sub_b
                        pick = E.Cam(tuple(best_c.pos), tuple(best_c.focal), float(best_c.angle), tuple(best_c.up),
                                     getattr(best_c, "name", ""))
                        info = dict(to=pick.name, score=round(best_s, 3), shot_score=round(b_score, 3))
            last_end = max([x[1] for x in self.track if x[3] == cut] + [self.tl.shots[cut][0]])
            if pick is not None or away:
                to = pick if pick is not None else self.tl.cam_at(g_t0)[0]
                frm0 = self.cam_at(max(last_end, g_t0 - 1e-3))[0]
                n = VZ.frames_for(frm0, to, fps=self.fps)
                dur = n / self.fps
                t_a = max(g_t0 - dur, last_end)
                frm = self.cam_at(t_a)[0]
                self.track.append((t_a, t_a + dur, self._path(frm, to, n), cut, pick is None))
                info = dict(info or dict(to="the shot's own camera"), at=round(t_a, 2), seconds=round(dur, 2))
                away = pick is not None
            grp[0]["moved"] = info if (pick is not None or info and "at" in info) else None
        last_tj = -1e9
        for step in self.steps:
            tj, mates = step["tj"], step["mates"]
            res = [self.measure(step, t, self.cam_at(t)[0], mates) for t in tj]
            res = [r for r in res if r is not None]
            if not res:
                continue
            last_tj = max(last_tj, max(tj))
            fr = [r["fraction"] for r in res]
            ff = [f for r in res for _, f in r["features"]]
            row = dict(t0=round(step["t0"], 2), t1=round(step["t1"], 2), what=step["what"], how=step["how"],
                       active=self.tl.actors[res[0]["active"]].label, n_parts=len(step["g"]),
                       mates=[self.tl.actors[m[0]].label for m in mates],
                       active_min=round(min(fr), 3), active_median=round(float(np.median(fr)), 3),
                       feature_min=round(min(ff), 3) if ff else None, alone_px=min(r["alone_px"] for r in res),
                       in_frame_min=round(min(r["in_frame"] for r in res), 3),
                       ghost=sorted({n for r in res for n in r["ghost"]}), cut=sorted({n for r in res for n in r["cut"]}),
                       through=sorted({n for r in res for n in r["through"]}),
                       camera_moved=step.get("moved"), ok=all(r["ok"] for r in res))
            step["style"] = dict(ghost=set(row["ghost"]), cut=set(row["cut"]), through=set(row["through"]),
                                 keep=set(step["g"]) | {m[0] for m in mates}, cam_t=tj[-1], center=res[-1]["center"])
            if row["cut"] or row["through"]:
                self.tl.overlay("section", "section view", step["t0"] - RAMP, step["t1"] + HOLD + RAMP)
            self.rows.append(row)
        el = time.time() - t_start
        summ = dict(steps=len(self.rows), ok=sum(r["ok"] for r in self.rows),
                    active_min=min([r["active_min"] for r in self.rows], default=None),
                    active_median=float(np.median([r["active_median"] for r in self.rows])) if self.rows else None,
                    feature_min=min([r["feature_min"] for r in self.rows if r["feature_min"] is not None], default=None),
                    camera_moves=len(self.track), searches=self.searches, groups=len(groups),
                    sections=sum(bool(r["cut"] or r["through"]) for r in self.rows),
                    mate_sections=sum(bool(r["through"]) for r in self.rows),
                    ghosted_steps=sum(bool(r["ghost"]) for r in self.rows), seconds=round(el, 1))
        print(f"  direct: {summ['ok']}/{summ['steps']} steps pass (active >= {NEED_A}, features >= {NEED_F}); "
              f"{summ['camera_moves']} camera moves, {summ['sections']} sections, {summ['ghosted_steps']} ghosted; "
              f"{el:.0f} s", flush=True)
        if out_json:
            ghost_lab = lambda ns: [self.tl.actors[n].label for n in ns]  # noqa: E731
            rows = [dict(r, ghost=ghost_lab(r["ghost"])[:8], cut=ghost_lab(r["cut"]), through=ghost_lab(r["through"]))
                    for r in self.rows]
            Path(out_json).write_text(json.dumps(dict(summary=summ, steps=rows), indent=1))
        return summ

    # ---- per frame
    def style(self, t):
        """{actor: (op, color, clip)} overrides at t: the active steps' ghosting and cuts, and muting while any step
        is under way. clip: (origin, normal) of the cut, or None."""
        cur = []
        for s_ in self.steps:
            sty = s_.get("style")
            if sty is None:
                continue
            if s_["t0"] - RAMP <= t <= s_["t1"] + HOLD + RAMP:
                a_in = min(1.0, max(0.0, (t - (s_["t0"] - RAMP)) / RAMP))
                a_out = min(1.0, max(0.0, (s_["t1"] + HOLD + RAMP - t) / RAMP))
                cur.append((s_, min(a_in, a_out)))
        if not cur:
            return {}, 0.0, {}
        ghost, keep, cuts, act = {}, set(), {}, set()
        for s_, w in cur:
            keep |= s_["style"]["keep"]
            act |= set(s_["g"])
            for n in s_["style"]["ghost"]:
                ghost[n] = max(ghost.get(n, 0.0), w)
            for n in s_["style"]["cut"]:
                cuts[n] = (s_, False)
            for n in s_["style"].get("through", ()):
                cuts[n] = (s_, True)
        mute = max(w for _, w in cur)
        for n in keep:
            ghost.pop(n, None)
        clip = {}
        cam = self.cam_at(t)[0]
        for n, (s_, mid) in cuts.items():
            if n in act or (n in keep and not mid):
                continue
            c = np.asarray(s_["style"]["center"], float)
            A = [self.tl.actors[k].V for k in s_["g"] if k in self.tl.actors]
            r = float(np.linalg.norm(np.ptp(np.vstack(A), axis=0))) / 2.0 if A else 0.0
            nrm = np.asarray(cam.pos, float) - c
            nrm /= max(np.linalg.norm(nrm), 1e-9)
            # VTK keeps the side its normal points to: the far side, away from the camera. A housing is cut in front of
            # the part; a mate it sits in, through its center (#364)
            clip[n] = (tuple(map(float, c + nrm * (0.0 if mid else r + 5.0))), tuple(map(float, -nrm)))
        return ghost, mute, dict(clip=clip, keep=keep)
