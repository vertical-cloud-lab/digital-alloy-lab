"""The fast-track progression video, version 2 (issue #363): the merged CAD model (the six reconstruction PRs #357,
#359, #362, #361, #356 and #360 merged into PR 294's branch), the mock order schedule of ../../orders/ (boxes arriving on
their days, unpacked when their stage starts, with each box's cost and the running total), the stages S1 -> S2 -> FT-0 ->
FT-1 (the Ø40, first coupons) -> FT-1T3 (the three-bar plate) -> FT-1V, and the step to the full machine (PR 266).

Everything is drawn from the working tree's model (FT_MODEL_REV is forced to ""), tessellated once per state into a cache
keyed by a hash of every .py under cad/, so the frames are the model on this branch. The round-1 engine, planner and
collision test (../engine.py, ../plan.py, ../collide.py) are reused unchanged:

  * a part or a group comes in along a path checked every 2 mm against everything already drawn (the mover shrunk
    0.3 mm, a 1.5 mm depth limit). v2.1 (FT_V2_SEQ, on by default): the order and the paths come from taking the
    finished stage apart (`_disasm`: the latest group in the story first among those free to go, on a straight or
    two-leg path, else a grid search), reversed; a kept part in the way is lifted out and put back; a cable with no
    path is laid along its route. Groups are a vendor part's bodies ('name [body]') and any parts the model draws
    overlapping each other at rest, which travel together (v2 also joined a parts.csv line or MK number);
  * a new part the model draws overlapping a part already in place (a screw in its tapped hole, a cable end in its
    gland) may overlap it as far as it does at rest and no further, all the way in (`JWorld`); every such pair and its
    depth is written to /tmp/ft-video3/v2-joints.json, and audit3.py allows exactly those pairs to exactly that depth;
  * a part with no clear path fades in where it sits, and is counted (`FADES`) with what holds it, never moved
    through anything.

    build(n) -> Story for chapter n (0-8)
"""
from __future__ import annotations

import collections
import contextlib
import csv
import datetime as dt
import hashlib
import json
import math
import os
import pickle
import re
import sys
import time
from pathlib import Path

import numpy as np

os.environ["FT_MODEL_REV"] = ""                       # the merged model in the working tree
os.environ.setdefault("FT_VIDEO", "/tmp/ft-video3")
HERE = Path(__file__).resolve().parent
VID = HERE.parent
FT = VID.parent
sys.path.insert(0, str(VID))
import collide as CO  # noqa: E402
import engine as E  # noqa: E402
import plan as PL  # noqa: E402
import scan as SC  # noqa: E402
import scene as S  # noqa: E402

M = S.model()
P = M.P
ORD = FT / "orders" / "out"
JOINTS = S.SCRATCH / f"v2-joints-{os.getpid()}.json"       # one file per render process (audit3 reads them all)
FADES = S.SCRATCH / f"v2-fades-{os.getpid()}.json"
STAGGER = 0.30                       # s between the starts of parts coming in together
BUDGET = float(os.environ.get("FT_V2_BUDGET", "0") or 0)  # s of path planning a chapter; past it, groups fade in (0: none)
FADE_STAGGER = 0.10                  # fades in place follow each other this closely (they move nothing)
BIG_CARRY = {1: (400.0, 1500.0)}     # chapter: a group longer than this (mm) is carried at this speed (mm/s).
                                     # v2.1: planned forward, S1's T-slot frame goes in as one group, and at
                                     # 3 m/s it fills the picture from frame to frame (video_qa: cuts)
SWAP = False                         # re-ordering blocked groups: too slow on this model (O(n^2) re-plans)
E.HAND_V, E.HAND_A = 3000.0, 12000.0  # parts carried in at 3 m/s (a time-lapse of the assembly; v2: 1.5, round 1: 0.8)
LAYER = 0.030
MIN_SHOT = 5.0                       # s: the staging shot is held at least this long (video_qa: median run >= 4 s)

VARIANTS = {"S1": ("S1", None), "S2": ("S2", None), "FT-0": ("FT-0", None), "FT-1": ("FT-1", "d40"),
            "FT-1T3": ("FT-1", "t3"), "FT-1T3D": ("FT-1", "t3"), "FT-1V": ("FT-1V", None)}
DOSER = {"FT-1T3D"}                  # ft_model.build(..., doser=True): #354's doser bridge, FT-1's planned upgrade
ORDER = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]
TITLES = {"S1": "S1  optics bench: guide-laser and scanner checks",
          "S2": "S2  box closed round the beam: full power into a dump",
          "FT-0": "FT-0  single tracks: heated plate, argon, hand-spread layers",
          "FT-1": "FT-1  purge-box LPBF on the Ø40: first coupons",
          "FT-1T3": "FT-1T3  the three-bar plate: 112 x 51 mm, three tensile bars a build",
          "FT-1V": "FT-1V  the same cassette in a 12 in. vacuum cube, pump-purge",
          "FT-1T3D": "FT-1's upgrade  the doser line on a fixed bridge (#354), bought once a bench day proves it",
          "FULL": "The full machine (PR 266): what FT-1 hands on"}

# ------------------------------------------------------------------------------------------------ cameras (fixed tripods)
C = E.Cam
CAMS = dict(
    room=C((300.0, -4700.0, 1350.0), (800.0, 0.0, -650.0), 42, name="room"),
    staging=C((2100.0, -4300.0, 1300.0), (1700.0, -150.0, -850.0), 40, name="staging"),
    bench=C((-1900.0, -2450.0, 900.0), (-140.0, 60.0, -120.0), 32, name="bench"),
    wide=C((-1500.0, -2100.0, 1250.0), (-160.0, 40.0, 20.0), 30, name="wide"),
    core=C((-1180.0, -1480.0, 930.0), (-50.0, 40.0, 60.0), 30, name="core"),
    optics=C((-760.0, -1000.0, 760.0), (-60.0, 20.0, 230.0), 30, name="optics"),
    target=C((-330.0, -560.0, 330.0), (0.0, 0.0, 0.0), 26, name="target"),
    box=C((-980.0, -1330.0, 640.0), (-40.0, 40.0, 20.0), 30, name="box"),
    well=C((-150.0, -400.0, 175.0), (5.0, 5.0, -6.0), 24, name="well"),
    wellt3=C((-210.0, -470.0, 210.0), (0.0, 8.0, -6.0), 28, name="well (T3)"),
    lowwell=C((-120.0, -430.0, 60.0), (5.0, 10.0, -22.0), 22, name="lowwell"),
    cube=C((-1350.0, -1850.0, 1050.0), (-60.0, 40.0, 80.0), 30, name="cube"),
    full=C((-2600.0, -3300.0, 1700.0), (-120.0, 260.0, 60.0), 34, name="full machine"),
    full2=C((2200.0, -2900.0, 1300.0), (-120.0, 260.0, 60.0), 34, name="full machine, right"),
)
STAGE_CAM = {"S1": "optics", "S2": "box", "FT-0": "core", "FT-1": "core", "FT-1T3": "core", "FT-1V": "cube"}


# ------------------------------------------------------------------------------------------------ meshes
_SIG = []


NOT_MODEL = {"ft_checks.py"}            # under cad/ but builds nothing that is drawn: the checks (v2.1)


def model_sig():
    """A hash of every .py under cad/ (the model and its vendor libraries), taken once per process: the model module is
    imported once, so the meshes of one run all come from one version of the code."""
    if not _SIG:
        h = hashlib.blake2b(digest_size=6)
        for p in sorted((FT / "cad").rglob("*.py")):
            if "__pycache__" not in p.parts and p.name not in NOT_MODEL:
                h.update(p.read_bytes())
        _SIG.append(h.hexdigest())
    return _SIG[0]


_MS = {}


def _atomic(path, data):
    """Write a cache file so that a process reading it never sees it half written (#364: lanes share the cache)."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


TRI_CAP = int(os.environ.get("FT_V3_TRI_CAP", "120000") or 0)   # #364: a part's mesh over this many triangles, decimated
# to about this many before the planner, the director or the renderer sees it. FT-1V's argon supply hose alone was 4.9 M of
# chapter 7's 14.7 M triangles, and drawing took 97 % of each frame. Seams merged first; 0.001 mm from the original. 0: off


def _cap(key, out):
    """#364: meshes over TRI_CAP triangles, decimated (quadric) to about TRI_CAP, cached per variant. The vibration
    motor's cable keeps its own mesh: motor_cable.py's frames must have its vertices."""
    big = [k for k, d in out.items() if TRI_CAP and len(d["F"]) > TRI_CAP and not k.startswith("Vibration motor cable")]
    if not big:
        return out
    path = S.CACHE / f"v3-cap{TRI_CAP}-{key}-{model_sig()}{'-seq' if SEQ else ''}.pkl"
    dec = pickle.loads(path.read_bytes()) if path.exists() else {}
    if not all(k in dec for k in big):
        import pyvista as pv
        for k in big:
            if k in dec:
                continue
            V, F = out[k]["V"], out[k]["F"]
            try:
                pd = pv.PolyData(np.asarray(V, float), np.c_[np.full(len(F), 3), F].ravel().astype(np.int64)).clean()
                pd = pv.PolyData(pd.points, pd.faces)        # degenerate triangles come out of clean() as lines: drop them
                m = pd.decimate(1.0 - TRI_CAP / pd.n_cells, volume_preservation=True) if pd.n_cells > TRI_CAP else pd
                f4 = np.asarray(m.faces).reshape(-1, 4)
            except Exception as e:                          # keep the tessellation as it is
                print(f"  {key}: {k[:70]}: not decimated ({type(e).__name__})", flush=True)
                dec[k] = None
                continue
            if m.n_cells < 4 or not (f4[:, 0] == 3).all():
                dec[k] = None
                continue
            dec[k] = (np.asarray(m.points, np.float32), f4[:, 1:].astype(np.int32))
            print(f"  {key}: {k[:70]}: {len(F)} -> {len(dec[k][1])} triangles", flush=True)
        _atomic(path, pickle.dumps(dec, protocol=4))
    for k in big:
        if dec.get(k) is not None:
            out[k] = dict(out[k], V=dec[k][0], F=dec[k][1])
    return out


def meshes(key):
    """{name: dict(V, F, color, opacity, pid, sub, group)} of ft_model.build for a variant (cached)."""
    if key in _MS:
        return _MS[key]
    state, bed = VARIANTS[key]
    S.CACHE.mkdir(parents=True, exist_ok=True)
    path = S.CACHE / f"v2-{key}-{model_sig()}.pkl"
    if os.environ.get("FT_V2_ANYCACHE") and not path.exists():     # testing only: the newest cached build of this key
        old = sorted(S.CACHE.glob(f"v2-{key}-*.pkl"), key=lambda q: q.stat().st_mtime)
        if old:
            path = old[-1]
    if path.exists():
        out = pickle.loads(path.read_bytes())
        out = {k: v for k, v in out.items() if not k.startswith("Keep-out") and v.get("sub") != "keepout"}
    else:
        out = {}
        for p in M.build(state, bed=bed, **({"doser": True} if key in DOSER else {})):
            if p.name.startswith("Keep-out") or (p.sub or "") == "keepout":
                continue                                    # design envelopes (clearances), not parts: not drawn
            m = S.tess(p.shape)
            if m is None:
                continue
            name, k = p.name, 2
            while name in out:
                name = f"{p.name} #{k}"
                k += 1
            out[name] = dict(V=m[0], F=m[1], color=p.color, opacity=float(p.opacity), pid=p.pid or "", sub=p.sub or "",
                             group=p.group or "")
        _atomic(path, pickle.dumps(out, protocol=4))      # #364: two lanes may build the same state at once
    out = _split_doors(out)
    if SEQ:
        out = _split_halves(out)
    out = _cap(key, out)
    _MS[key] = out
    return out


DOOR_RE = re.compile(r"\[[^\]]*\bdoor\b[^\]]*\]")
SPLIT_RE = re.compile(r"(?i)\bsplit\b")


def _components(V, F):
    """Connected pieces of a mesh (vertices merged at 1 um): the piece label of each face."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    key = np.round(V * 1000.0).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    Fw = inv[F]
    e = np.r_[Fw[:, [0, 1]], Fw[:, [1, 2]]]
    m = int(inv.max()) + 1
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(m, m)), directed=False)
    return lab[Fw[:, 0]]


def _split_halves(out):
    """v2.1: a part drawn split ('Beam tube centre section, split, ...', two half-shells in one mesh) becomes its two
    halves, '<name> (half 1)' and '(half 2)'. The mesh's pieces (as tessellated, not merged: the halves touch) are divided
    across the axis (x or y) their centers spread along most; a piece on the cut plane itself (a cut face) goes with the
    half its normal points away from. Each half then comes off sideways, as the split is meant for."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    res = {}
    for n, d in out.items():
        if not SPLIT_RE.search(n):
            res[n] = d
            continue
        V, F = np.asarray(d["V"], float), np.asarray(d["F"])
        e = np.r_[F[:, [0, 1]], F[:, [1, 2]]]
        _, vlab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V))),
                                       directed=False)
        flab = vlab[F[:, 0]]
        labs = np.unique(flab)
        nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])      # area-weighted face normals
        fc = V[F].mean(1)
        area = np.linalg.norm(nrm, axis=1) + 1e-12
        cen = np.array([(fc[flab == c] * area[flab == c, None]).sum(0) / area[flab == c].sum() for c in labs])
        nsum = np.array([nrm[flab == c].sum(0) for c in labs])
        mid = (V.min(0) + V.max(0)) / 2.0
        ax = int(np.argmax([np.abs(cen[:, 0] - mid[0]).max(), np.abs(cen[:, 1] - mid[1]).max()]))
        side = {}
        for i, c in enumerate(labs):
            if abs(cen[i, ax] - mid[ax]) > 0.5:
                side[c] = bool(cen[i, ax] > mid[ax])
            else:                                       # a cut face: its normal points to the other half
                side[c] = bool(nsum[i, ax] < 0)
        if len(set(side.values())) < 2:              # one solid in the CAD: cut it by the plane x = its center
            fs = fc[:, 0] > mid[0]
        else:
            fs = np.array([side[c] for c in flab])
        for j, want in enumerate((False, True)):
            Fs = F[fs == want]
            used, Fn = np.unique(Fs, return_inverse=True)
            res[f"{n} (half {j + 1})"] = dict(d, V=V[used].astype(np.float32), F=Fn.reshape(-1, 3).astype(np.int32))
    return res


def _split_doors(out):
    """v2.1 (#363 item 1): a vendor enclosure drawn as one mesh with its door shut ('[body, feet, door]', the control
    cabinet) has its door taken out as a part of its own, '<name> (door)': the plate or pan across one face of its box,
    found among the mesh's connected pieces. The door can then be lifted off and put back while parts go in."""
    res = {}
    for n, d in out.items():
        if not DOOR_RE.search(n):
            res[n] = d
            continue
        V, F = np.asarray(d["V"]), np.asarray(d["F"])
        key = np.round(V * 1000.0).astype(np.int64)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        Fw = inv[F]
        e = np.r_[Fw[:, [0, 1]], Fw[:, [1, 2]]]
        m = int(inv.max()) + 1
        _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(m, m)), directed=False)
        flab = lab[Fw[:, 0]]
        lo, hi = V.min(0), V.max(0)
        door = None
        for c in np.unique(flab):
            vi = np.unique(F[flab == c])
            plo, phi = V[vi].min(0), V[vi].max(0)
            ext = phi - plo
            ax = int(np.argmin(ext))
            big = np.sort(ext)[1:]
            on_face = abs(phi[ax] - hi[ax]) < 0.5 or abs(plo[ax] - lo[ax]) < 0.5
            # #407: the control cabinet's door is a formed pan with a print pocket, 32.5 deep (Saginaw's STEP), not a plate
            if ext[ax] < 40.0 and np.all(big > 0.6 * np.sort(hi - lo)[1:]) and on_face:
                door = c
                break
        if door is None:
            res[n] = d
            continue
        for nm, sel in ((n, flab != door), (n + " (door)", flab == door)):
            Fs = F[sel]
            used, Fn = np.unique(Fs, return_inverse=True)
            res[nm] = dict(d, V=V[used].astype(np.float32), F=Fn.reshape(-1, 3).astype(np.int32))
    return res


def full_machine():
    """PR 266's machine (desktop-lpbf/cad/lpbf_model.build), tessellated, shifted onto the room's floor beside the bench."""
    path = S.CACHE / "v2-full-machine.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    sys.path.insert(0, str(FT.parent / "cad"))
    import lpbf_model as LM
    out = {}
    for p in LM.build(include_context=True):
        m = S.tess(p.shape)
        if m is None:
            continue
        name, k = p.name, 2
        while name in out:
            name = f"{p.name} #{k}"
            k += 1
        out[name] = dict(V=m[0], F=m[1], color=p.color, opacity=float(p.opacity or 1.0), pid="", sub="full", group="")
    _atomic(path, pickle.dumps(out, protocol=4))
    return out


def solid_of(d):
    return d["opacity"] >= 0.3 and d["sub"] != "keepout" and "(clearance)" not in d.get("label", "")


# ------------------------------------------------------------------------------------------------ the mock schedule
def _date(s):
    return dt.date.fromisoformat(s.strip()[:10])


def boxes_csv():
    rows = list(csv.DictReader(open(ORD / "boxes.csv")))
    for r in rows:
        r["arr"] = _date(r["arrival_date"])
        r["ids_l"] = r["ids"].split()
    return rows


def stages_csv():
    return {r["stage"]: r for r in csv.DictReader(open(ORD / "stages.csv"))}


BOXES = boxes_csv()
STAGES = stages_csv()
DAY0 = min(_date(r["order_date"]) for r in BOXES)


def day_txt(d):
    return f"{d:%a %b} {d.day}, {d.year}"


def weeks(d):
    return (d - DAY0).days / 7.0


def stage_start(st):
    return _date(STAGES[st]["start"])


def stage_first(r):
    s = r["first_stage"]
    return s if s in ORDER else "S1"


def box_dims(r):
    """A box a little bigger than the largest part it carries (the model's parts with its ids), else by its cost."""
    big = None
    for key in ORDER:
        for n, d in meshes(key).items():
            if d["pid"] in r["ids_l"] or any(d["pid"].startswith(i + " ") for i in r["ids_l"]):
                ext = np.sort(d["V"].max(0) - d["V"].min(0))[::-1]
                if big is None or ext[0] * ext[1] * ext[2] > big[0] * big[1] * big[2]:
                    big = ext
    if big is None:
        hi = float(r["cost_high"] or 0)
        big = np.array([200.0, 150.0, 100.0]) if hi < 500 else np.array([320.0, 240.0, 180.0])
    L, W, H = (float(min(max(v + 50.0, lo), cap)) for v, lo, cap in zip(big, (200.0, 150.0, 100.0), (520.0, 520.0, 420.0)))
    return L, W, H


CELL = 580.0
CELLS = [(860.0 + CELL * i, -1150.0 + CELL * j) for j in range(4) for i in range(5)]


def staging_layout():
    """Floor places for the boxes, right of the bench: each stage gets its own cells, stacks of up to three, so a
    stage's boxes come off the top of their own stacks."""
    zf = S.floor_z()
    out, k = {}, 0
    for st in ORDER:
        rows = [r for r in BOXES if stage_first(r) == st]
        stack, cell = 3, None
        for r in rows:
            L, W, H = box_dims(r)
            if stack >= 3 or cell is None or height + H > zf + 1100.0:
                cell = CELLS[k % len(CELLS)]
                k += 1
                stack, height = 0, zf
            out[r["n"]] = (cell[0], cell[1], height, L, W, H)
            height += H + 0.5
            stack += 1
    return out


def box_mesh(x, y, z0, L, W, H):
    V, F = S._box(x - L / 2, x + L / 2, y - W / 2, y + W / 2, z0, z0 + H)
    # a tape stripe: a thin slab on top along x
    V2, F2 = S._box(x - L / 2 - 0.5, x + L / 2 + 0.5, y - 25.0, y + 25.0, z0 + H, z0 + H + 0.6)
    return V.astype(np.float32), F, V2.astype(np.float32), F2


def money(v):
    v = float(v)
    if v < 250:
        return "under $250"
    return f"${int(round(v / 500.0) * 500):,}"


# ------------------------------------------------------------------------------------------------ collision world
class JWorld(PL.World):
    """plan.World with per-pair limits (a pair the model draws overlapping at rest may overlap that deep, no deeper) and
    the bounding boxes of everything in it kept as arrays between changes (plan.World rebuilt them every sample)."""

    def __init__(self):
        super().__init__()
        self.lim = {}
        self._c = None

    def put(self, name, V, F, t=(0.0, 0.0, 0.0)):
        super().put(name, V, F, t)
        self._c = None

    def put_geom(self, name, g, t=(0.0, 0.0, 0.0)):
        self.g[name] = g
        self.t[name] = np.asarray(t, float)
        self._c = None

    def drop(self, name):
        super().drop(name)
        self._c = None

    def move(self, name, t):
        super().move(name, t)
        self._c = None

    def _arrays(self):
        if self._c is None:
            names = list(self.g)
            lo = np.array([self.g[n].lo + self.t[n] for n in names]) if names else np.zeros((0, 3))
            hi = np.array([self.g[n].hi + self.t[n] for n in names]) if names else np.zeros((0, 3))
            self._c = (names, {n: k for k, n in enumerate(names)}, lo, hi)
        return self._c

    def hits(self, group, off, ignore=(), need=CO.DEPTH_MM, limits=True, contain=True):
        """contain=False skips the winding-number test for a part wholly inside another without touching it: along a path
        that starts outside everything, a part can only get inside something by crossing its surface first, which the
        surface test at every 2 mm sample catches. The place itself is always tested with it."""
        off = np.asarray(off, float)
        names, idx, lo, hi = self._arrays()
        if not names:
            return []
        mask = np.ones(len(names), bool)
        for n in list(group) + list(ignore):
            if n in idx:
                mask[idx[n]] = False
        out = []
        for m in group:
            gm, tm = self.g[m], self.t[m] + off
            mlo, mhi = gm.lo + tm, gm.hi + tm
            for jj in np.nonzero(mask & np.all((mlo <= hi) & (lo <= mhi), axis=1))[0]:
                n = names[jj]
                lim = self.lim.get(frozenset((m, n)), need) if limits else need
                if not contain:                      # v2.1: surface test only, and only as deep as needed
                    d = depth_surface(gm, tm, self.g[n], self.t[n], need=max(need, min(lim, 100.0)))
                else:
                    d = CO.depth(gm, tm, self.g[n], self.t[n], need=max(need, min(lim, 100.0)))
                if d > lim:
                    out.append((m, n, d))
        return out


def depth_surface(ga, ta, gb, tb, need=CO.DEPTH_MM):
    """collide.depth, faster along paths (contain=False): the containment test (winding numbers) runs only where one
    part's box lies inside the other's (a part wholly inside another is inside its box), and the ladder stops as soon as
    the depth is known to pass `need` (a path only needs to know that). The place itself is tested with collide.depth."""
    fcl = CO._fcl()
    oa = fcl.CollisionObject(ga.emodel(), fcl.Transform(np.eye(3), np.asarray(ta, float)))
    ob = fcl.CollisionObject(gb.model(), fcl.Transform(np.eye(3), np.asarray(tb, float)))

    lo_b, hi_b = gb.lo + tb, gb.hi + tb

    def hit(t):
        t = np.asarray(t, float)
        oa.setTransform(fcl.Transform(np.eye(3), t))
        if CO._collide(oa, ob):
            return True
        la, ha = ga.lo + t, ga.hi + t           # one inside the other's box: a thin part (a screw 1 mm thick) can be
        if (np.all(la >= lo_b) and np.all(ha <= hi_b)) or (np.all(lo_b >= la) and np.all(hi_b <= ha)):
            return CO._contained(ga, t, gb, tb)   # wholly inside a thick one between two 2 mm samples (v2's E-stop screws)
        return False
    if not hit(ta):
        return 0.0
    lo_a, hi_a = ga.lo + ta, ga.hi + ta
    c = 0.5 * (lo_a + hi_a) - 0.5 * (lo_b + hi_b)
    n = float(np.linalg.norm(c))
    order = np.argsort(-(CO._DIRS @ (c / n))) if n > 1e-9 else np.arange(len(CO._DIRS))
    prev = 0.0
    for step in CO.LADDER:
        free = []
        for i in order:
            if not hit(np.asarray(ta) + step * CO._DIRS[i]):
                free.append(i)
                if step <= need or len(free) >= 4:
                    break
        if free:
            if step <= need:
                return step
            best = step
            for i in free:
                lo, hi = prev, step
                for _ in range(4):
                    mid = 0.5 * (lo + hi)
                    if hit(np.asarray(ta) + mid * CO._DIRS[i]):
                        lo = mid
                    else:
                        hi = mid
                best = min(best, hi)
            return float(best)
        if step >= need:
            return CO.DEEP if step >= CO.LADDER[-1] else step + 1e-3   # deeper than needed: enough to reject
        prev = step
    return CO.DEEP


def _blocked_fast(world, group, off):
    """For the grid search's nodes: is the group, shifted by off, into anything? Surface collision of the shrunk mover
    only (no winding numbers, no depth ladder), except for pairs the model draws overlapping (their depth limit): fast
    and a little strict; the way found is checked every 2 mm in full afterwards."""
    fcl = CO._fcl()
    off = np.asarray(off, float)
    names, idx, lo, hi = world._arrays()
    if not names:
        return False
    mask = np.ones(len(names), bool)
    for n in group:
        if n in idx:
            mask[idx[n]] = False
    for m in group:
        gm, tm = world.g[m], world.t[m] + off
        mlo, mhi = gm.lo + tm, gm.hi + tm
        js = np.nonzero(mask & np.all((mlo <= hi) & (lo <= mhi), axis=1))[0]
        if not len(js):
            continue
        oa = fcl.CollisionObject(gm.emodel(), fcl.Transform(np.eye(3), tm))
        for jj in js:
            n = names[jj]
            lim = world.lim.get(frozenset((m, n)), CO.DEPTH_MM)
            if lim > CO.DEPTH_MM:
                if depth_surface(gm, tm, world.g[n], world.t[n], need=max(CO.DEPTH_MM, min(lim, 100.0))) > lim:
                    return True
                continue
            ob = fcl.CollisionObject(world.g[n].model(), fcl.Transform(np.eye(3), world.t[n]))
            if CO._collide(oa, ob):
                return True
    return False


def _touch(ga, ta, gb, tb):
    fcl = CO._fcl()
    oa = fcl.CollisionObject(ga.emodel(), fcl.Transform(np.eye(3), np.asarray(ta, float)))
    ob = fcl.CollisionObject(gb.model(), fcl.Transform(np.eye(3), np.asarray(tb, float)))
    return CO._collide(oa, ob)


def check_fast(world, group, way, ignore=(), first=True):
    """plan.check (every 2 mm along the path) with the surface test only: see JWorld.hits(contain=False). Installed as
    plan.check, so engine.Timeline.insert/remove verify a given path this way."""
    out = []
    for off in PL.samples(way):
        for m, n, d in world.hits(group, off, ignore, contain=False):
            out.append((tuple(np.round(off, 1)), m, n, d))
            if first:
                return out
    return out


PL.check = check_fast

HEIGHTS = (10, 30, 60, 100, 150, 200, 260, 330, 400)


def candidates(prefs=None):
    """plan.candidates without the three-leg 'step' paths and with fewer heights: each tried path is still checked every
    2 mm before it is used."""
    H = PL.FAR
    dirs = {"front": (0, -1, 0), "right": (1, 0, 0), "left": (-1, 0, 0), "back": (0, 1, 0)}
    order = prefs or ["down", "front-down", "right-down", "left-down", "back-down", "front", "right", "left", "back",
                      "front-up", "right-up", "left-up", "back-up"]
    out = []
    for p in order:
        if p == "down":
            out.append((p, [(0, 0, H), (0, 0, 0)]))
        elif p.endswith("-down") or p.endswith("-up"):
            d, kind = p.rsplit("-", 1)
            v = np.array(dirs[d], float) * H
            for h in HEIGHTS:
                hz = h if kind == "down" else -h
                out.append((f"{p} {h}", [tuple(v + (0, 0, hz)), (0, 0, hz), (0, 0, 0)]))
        else:
            out.append((p, [tuple(np.array(dirs[p], float) * H), (0, 0, 0)]))
    return out


def check2(world, group, way):
    """plan.check, coarse first: every 25 mm from the place outwards (rejects most blocked paths after a few samples),
    then every 2 mm (plan.STEP_MM) over the whole path, so a path that passes has been checked every 2 mm."""
    for step in (25.0, PL.STEP_MM):
        for off in PL.samples(way, step)[::-1]:
            h = world.hits(group, off, contain=bool(np.allclose(off, 0.0)))
            if h:
                return [(tuple(np.round(off, 1)),) + tuple(h[0])]
    return []


def check3(world, group, way):
    """check2 for the disassembly: the place itself is tested once (with containment) before any path is tried, so the
    samples along a path skip it and use the surface test only (a part that starts outside everything can only get
    inside something by crossing its surface, which a sample every 2 mm catches). Coarse (25 mm) first, then 2 mm."""
    for step in (25.0, PL.STEP_MM):
        for off in PL.samples(way, step)[::-1]:
            if np.allclose(off, 0.0):
                continue
            h = world.hits(group, off, contain=False)
            if h:
                return [(tuple(np.round(off, 1)),) + tuple(h[0])]
    return []


class NoPath(RuntimeError):
    def __init__(self, msg, blockers=(), top=None):
        super().__init__(msg)
        self.blockers = set(blockers)
        self.top = top                   # v2.1: the part most of the ways were blocked by, for the panel


def plan2(world, group, prefs=None):
    at = world.hits(group, (0.0, 0.0, 0.0))
    if at:
        raise NoPath(f"the place itself is taken: {at[0]}", [h[1] for h in at], at[0][1])
    tried = []
    for name, way in candidates(prefs):
        bad = check2(world, group, way)
        if not bad:
            return name, [tuple(map(float, w)) for w in way]
        tried.append((name, bad[0]))
    cnt = collections.Counter(t[1][2] for t in tried)
    raise NoPath(f"no clear path: first tries {tried[:2]}", [t[1][2] for t in tried[:6]],
                 cnt.most_common(1)[0][0] if cnt else None)


_JOINTS, _FADES, _LAYS, _SWINGS = [], [], [], []
LAYS = S.SCRATCH / f"v2-lays-{os.getpid()}.json"
SWINGS = S.SCRATCH / f"v3-swings-{os.getpid()}.json"      # v3: lids and doors swung on their hinges (fade_volume.py)
SEQ = os.environ.get("FT_V2_SEQ", "1") != "0"   # v2.1: the order from taking the finished scene apart (0: v2's)
PID_JOIN = os.environ.get("FT_V2_PID", "0") == "lids"   # FT_V2_PID=lids: a parts line's pieces together, except lids,
                         # doors, covers and ducts (chapter 1: 8 fades, not 33, but 88 L faded, not 17; fade_volume.py)
REST_GAP = 0.6                       # mm: two parts this close touch (one may rest on the other)
REST_DZ = 1.0                        # mm: ... if its lowest point is this much higher


GRID_MM = 12.0                       # the grid search's lattice (v2.1), mm
GRID_NODES = 500                     # nodes it may expand for one group
GRID_MAX_PARTS = 60                  # groups bigger than this are not searched
BIG_L = 25.0                         # litres: a kept part with a bigger box is not lifted out to let another in
LIFT_TRY = 12                        # stuck groups (the latest first) looked at for a kept part to lift
LIFT_MAX = 40                        # kept groups lifted in one disassembly, at most
LIFT_WAYS = ("down", "front", "right", "left", "back", "front-down 100", "right-down 100", "left-down 100",
             "back-down 100")


# v3 (#364): lids and doors on their own hinges. A kept one (in the scene at the chapter's start and end) swings open
# about its hinge's axis before the chapter's first part moves and shut after its last, a morph that turns its vertices
# (as _lay grows a cable), and the planner's world holds it open meanwhile, so the parts behind it come apart and go in
# on checked paths where they can. What must come off first slides off first: the beam tube's center section, split
# for this, its halves straight out sideways (ft_checks.tube_removal: free 54 and 60 mm in FT-1, the halves 47.6 wide).
# Box lid: the concealed hinges' L-pins along x (ft_model.door_hinge: y 188.0, z 154.6), opened 21 deg, #350's free
# angle with the layer camera on it (ef-checks.md: the camera met the input-mirror block as then drawn at 22; on the
# merged model it swings free to 25, issue 493). Cabinet door: on its left edge (as drawn,
# the -y edge; enclosures.py: hinges at x = 0 of the enclosure's own frame), opened 95 deg toward +x. Cube door: the
# two P106868 hinges' pin, vertical (ef-checks.md: pin (-186.8, -113.8), free to 120 deg), opened 100 deg toward -y.
CUBE_DOOR = ("Cube front plate", "Door quick knobs", "Door interlock key", "Raking light from -y",
             "Light port ring and window (MK-21, MON3)")
HINGES = [
    dict(name="box lid", parts=lambda lab: lab.startswith(M.DOOR_GROUP), inside=lambda lab: lab.startswith("Saginaw"),
         axis="box", deg=-21.0, first=("Beam tube centre section",), first_with=("Surface thermocouples",), slide=53.0),
    dict(name="control cabinet's door",
         parts=lambda lab: lab.startswith("Control cabinet") and (lab.endswith("(door)") or "[gasket, latches]" in lab)
         or " (door) [" in lab or lab.endswith(" (door)"),
         inside=lambda lab: lab.startswith("Control cabinet") and "[body" in lab and not lab.endswith("(door)"),
         axis="cabinet", deg=-95.0, first=(), first_with=(), slide=0.0),
    dict(name="cube door", parts=lambda lab: lab.startswith(CUBE_DOOR), inside=lambda lab: lab.startswith("Ideal Vacuum 12"),
         axis=((-186.8, -113.8, 0.0), (0.0, 0.0, 1.0)), deg=-100.0, first=(), first_with=(), slide=0.0),
]
SWING_S = 1.8                        # s for a door to swing open or shut
HINGE_ON = os.environ.get("FT_V3_HINGES", "1") != "0"     # 0: v2's lifting and fading (to compare with fade_volume.py)
HINGE_TAG = "-hinges" if HINGE_ON else ""
SLIDE_S = 1.2                        # s for what comes off first to slide off (or back)


def _rot(V, p, u, deg):
    """V turned by deg (right-handed) about the axis through p along u (Rodrigues)."""
    p = np.asarray(p, float)
    u = np.asarray(u, float) / np.linalg.norm(u)
    a = math.radians(deg)
    K = np.array([[0.0, -u[2], u[1]], [u[2], 0.0, -u[0]], [-u[1], u[0], 0.0]])
    R = np.eye(3) + math.sin(a) * K + (1.0 - math.cos(a)) * (K @ K)
    return ((np.asarray(V, float) - p) @ R.T + p).astype(np.float32)



def _seg_hits(w, sol, a, b, step=PL.STEP_MM):
    """Any hit along the straight segment a -> b (offsets), sampled every `step` mm (surface test, nested boxes
    with containment)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, int(np.ceil(np.linalg.norm(b - a) / 25.0)))
    for k in range(1, n + 1):                         # coarse first
        if w.hits(sol, a + (b - a) * k / n, contain=False):
            return True
    n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
    for k in range(1, n + 1):
        if w.hits(sol, a + (b - a) * k / n, contain=False):
            return True
    return False


def _near(ga, gb, gap=REST_GAP):
    """Two meshes (at their places) within `gap` mm of each other (python-fcl distance on the drawn triangles)."""
    fcl = CO._fcl()
    oa = fcl.CollisionObject(ga.model(), fcl.Transform())
    ob = fcl.CollisionObject(gb.model(), fcl.Transform())
    d = fcl.distance(oa, ob, fcl.DistanceRequest(), fcl.DistanceResult())
    return d <= gap


_FINE = set()            # actors whose mesh _lay has subdivided
LAY_EDGE = float(os.environ.get("FT_V3_LAY_EDGE", "16"))   # #364: mm, the longest edge _lay leaves (v2.2: 4). A swept
# tube's long sliver triangles split 4-way until every edge is this short: 4 mm made FT-1V's argon supply hose 4.9 M
# triangles (drawing then took 97 % of each frame); 16 mm is 16 times fewer, and the growing end is within 16 mm of its cut


def _lay_frames(V, F, K=24):
    """K + 1 vertex sets for a cable laid along its route: a parameter 0..1 along each connected piece (the arc length of
    the nearest point of its spine, the shortest path over the mesh between its two farthest points), and for a share q
    of it laid, every vertex past q pulled back onto the laid end (the triangles past it collapse there). frames[K] is
    the part as built.
    v2.2 (not rendered yet): the laid end is the centroid of the laid corners of the triangles the cut crosses, so the cap stays inside
    the tube. It was the centroid of every vertex in the last 4 % of the length, which on a bend lies off the tube: the
    cap's triangles reached up to 53 mm into the parts the line runs past (the audit's cylinder 2 and the laser
    chassis in chapter 4, a gantry upright in chapter 3)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components, dijkstra
    V = np.asarray(V, np.float64)
    F = np.asarray(F, np.int64)
    key = np.round(V * 1000.0).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    W = V[first]
    Fw = inv[F]
    e = np.r_[Fw[:, [0, 1]], Fw[:, [1, 2]], Fw[:, [2, 0]]]
    # v2.2 (not rendered yet): join vertices closer than 0.5 mm, so the distance along the part follows it across the seams of a mesh
    # made of separate patches (the argon supply hose: 24, with seams that share no vertices)
    from scipy.spatial import cKDTree
    pr = cKDTree(W).query_pairs(0.5, output_type="ndarray")
    e = np.r_[e, pr]
    wt = np.linalg.norm(W[e[:, 0]] - W[e[:, 1]], axis=1) + 1e-6
    nW = len(W)
    G = coo_matrix((np.r_[wt, wt], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(nW, nW)).tocsr()
    nc, lab = connected_components(G, directed=False)
    s = np.zeros(nW)
    for c in range(nc):
        idx = np.nonzero(lab == c)[0]
        if len(idx) < 2:
            continue
        d0 = dijkstra(G, indices=int(idx[0]), limit=np.inf)
        a = int(idx[np.argmax(np.where(np.isfinite(d0[idx]), d0[idx], -1))])
        da, pred = dijkstra(G, indices=a, return_predecessors=True)
        dd = np.where(np.isfinite(da[idx]), da[idx], -1.0)
        b = int(idx[np.argmax(dd)])
        # the spine: the shortest path over the mesh between the part's two farthest points; each vertex takes the arc
        # length of the nearest spine vertex, so s runs along the part even where the mesh's own distances do not
        path = [b]
        while path[-1] != a and pred[path[-1]] >= 0:
            path.append(int(pred[path[-1]]))
        path = np.array(path[::-1])
        arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(W[path], axis=0), axis=1))]
        from scipy.spatial import cKDTree as _T
        _, j = _T(W[path]).query(W[idx])
        s[idx] = arc[j] / max(float(arc[-1]), 1e-9)
    # v2.2 (not rendered yet): a small piece of the part (a nut or ferrule on the tube: under 100 mm and under half the largest piece) is
    # shown whole: grown, its cap crossed the fitting it is threaded onto
    ext = np.array([float(np.ptp(W[lab == c], axis=0).max()) for c in range(nc)])
    small = ext < min(100.0, 0.5 * float(ext.max()))
    frames = []
    for q in np.linspace(0.0, 1.0, K + 1):
        Wq = W.copy()
        if q < 1.0:
            pf = (s > q)[Fw]
            cut = pf.any(1) & ~pf.all(1)                   # triangles the cut crosses
            front = np.zeros(nW, bool)
            front[Fw[cut][~pf[cut]]] = True                # their laid corners
            for c in range(nc):
                idx = np.nonzero(lab == c)[0]
                past = idx[s[idx] > q]
                if not len(past) or small[c]:
                    continue
                ring = idx[front[idx]]
                if not len(ring):
                    ring = idx[np.argsort(s[idx])[:max(1, min(8, len(idx)))]] if q <= 0.0 else \
                        idx[s[idx] <= q][-1:] if np.any(s[idx] <= q) else idx[:1]
                Wq[past] = W[ring].mean(0)
        frames.append(Wq[inv].astype(np.float32))
    return s[inv], frames


def _why_short(why):
    why = str(why)
    if why.startswith("budget"):
        return "(not planned: time budget)"
    if why.startswith(("held", "its place", "blocked")):     # v2.1: what it could not get past
        return f"(no clear path: {why.split(', ')[0][:44]})"
    return "(no clear path)"


def _flush():
    JOINTS.write_text(json.dumps(_JOINTS, indent=0))
    FADES.write_text(json.dumps(_FADES, indent=0))
    LAYS.write_text(json.dumps(_LAYS, indent=0))
    SWINGS.write_text(json.dumps(_SWINGS, indent=0))


# ------------------------------------------------------------------------------------------------ the story of one chapter
class Story:
    def __init__(self, num, title, a, b, state_title=None, boxes_present=(), extra_actors=None, room=True, person=None):
        self.num, self.a, self.b = num, a, b
        self._t_start = time.time()
        self._why = {}                                # stuck group's first key -> why it fades (v2.1)
        acts, present, self.Am, self.Bm = {}, set(), {}, {}
        ma = meshes(a) if a else {}
        mb = meshes(b) if b else {}
        if not a and b:
            ma = {k: v for k, v in mb.items() if k.startswith("Bench top")}
        for n, d in ma.items():
            k = f"A|{n}"
            acts[k] = E.Actor(k, d["V"], d["F"], d["color"], d["opacity"], d["pid"], group=d["group"], label=n,
                              solid=solid_of(dict(d, label=n)))
            present.add(k)
            self.Am[n] = k
        for n, d in mb.items():
            if n in ma and _same(ma[n], d):
                self.Bm[n] = self.Am[n]
                continue
            k = f"B|{n}"
            acts[k] = E.Actor(k, d["V"], d["F"], d["color"], d["opacity"], d["pid"], group=d["group"], label=n,
                              solid=solid_of(dict(d, label=n)))
            self.Bm[n] = k
        if room:
            for n, d in S.room().items():
                acts[n] = E.Actor(n, d["V"], d["F"], d["color"], 1.0, "", kind="room", edges=False, label=n)
                present.add(n)
            V, F = S._box(2150.0, 3700.0, -2400.0, 2400.0, S.floor_z() - 20.0, S.floor_z())
            acts["Room: floor, extended"] = E.Actor("Room: floor, extended", V.astype(np.float32), F, "#d9dcdf", 1.0, "",
                                                    kind="room", edges=False, label="floor")
            present.add("Room: floor, extended")
            V, F = S._box(2200.0, 3700.0, 2400.0, 2420.0, S.floor_z(), S.floor_z() + 2700.0)
            acts["Room: back wall, extended"] = E.Actor("Room: back wall, extended", V.astype(np.float32), F, "#eef0f2", 1.0,
                                                        "", kind="room", edges=False, label="back wall")
            present.add("Room: back wall, extended")
        if person is not None:
            for (n, V, F, col) in S.person_meshes(person):
                acts[n] = E.Actor(n, V, F, col, 1.0, "", kind="person", edges=False, label="person for scale")
                present.add(n)
        # the boxes on the floor: every box of the schedule is an actor; the ones already there are drawn from the start
        self.lay = staging_layout()
        self.box_keys = {}
        for r in BOXES:
            x, y, z0, L, W, H = self.lay[r["n"]]
            V, F, V2, F2 = box_mesh(x, y, z0, L, W, H)
            k = f"Box {int(r['n']):02d}: {r['vendor']}"
            acts[k] = E.Actor(k, V, F, "#c49a6c", 1.0, " ".join(r["ids_l"]), label=k)
            acts[k + " tape"] = E.Actor(k + " tape", V2, F2, "#d9c7a0", 1.0, "", label=k + " tape", solid=False,
                                        edges=False)
            self.box_keys[r["n"]] = k
            if r["n"] in boxes_present:
                present |= {k, k + " tape"}
        for k, a_ in (extra_actors or {}).items():
            acts[k] = a_
        self.tl = E.Timeline(num, title, acts, present)
        w = JWorld()
        for n in present:
            a_ = acts[n]
            if a_.solid and a_.kind != "person":
                w.put(n, a_.V, a_.F)
        self.tl.world = w
        self.tl.overlay("chapter", (num, title), 0.0)
        self.tl.overlay("state", state_title or TITLES.get(b, ""), 0.0)
        self.fades = []
        self._gc = {}

    # --- calendar and spend
    def cal(self, d, note=""):
        self.tl.overlay("calendar", (d.isoformat(), (d - DAY0).days, note))

    def speed(self, text):
        self.tl.overlay("speed", text)

    def spend(self, upto_n, recent):
        r = [x for x in BOXES if int(x["n"]) <= upto_n]
        lo = sum(float(x["cost_low"] or 0) for x in r)
        hi = sum(float(x["cost_high"] or 0) for x in r)
        self.tl.overlay("spend", (lo, hi, list(recent)[-4:]))

    # --- parts in, in groups
    SMALL = re.compile(r"(?i)\b(screws?|nuts?|t-nuts?|washers?|bolts?|rivets?|pins?|labels?|plugs?|cables?|cords?|"
                       r"wires?|ties?|hoses?|leads?|pigtail|fittings?|push-ins|sockets|jackscrews|grommets?|glands?|"
                       r"ferrules?|tape|sleeve|harness|loop)\b")

    CABLE = re.compile(r"(?i)\b(cables?|cords?|hoses?|leads?|harness|pigtail|wires?|lines?|tubing|loom|"
                       r"bellows|sample line|feed)\b")
    BOX = re.compile(r"(?i)\b(enclosure|cabinet|tower|chassis|housing|case)\b")
    LID = re.compile(r"(?i)\b(lids?|doors?|covers?|ducts?|hood|shroud|cap)\b")

    @staticmethod
    def assembly(name):
        if name.endswith(" (door)") or re.search(r" \(half \d\)$", name):   # split from one mesh: on its own (v2.1)
            return name
        n = name.split(" [")[0]
        n = re.sub(r" #\d+$", "", n)
        return n.split(": ")[0] if ": " in n[:40] else n

    def groups(self, keys):
        """Union-find: the same pid (parts.csv line or MK number), the same assembly (a vendor STEP split into its
        bodies: 'name [body]'), and parts the model draws overlapping at rest. Order: the bigger, structural groups
        bottom first (60 mm bins of their lowest point), then small parts (fasteners, labels, cables), so a slot or a
        hole is there before what goes into it."""
        tl = self.tl
        keys = [k for k in keys if k in tl.actors]
        par = {k: k for k in keys}

        def f(k):
            while par[k] != k:
                par[k] = par[par[k]]
                k = par[k]
            return k

        def u(a, b):
            ra, rb = f(a), f(b)
            if ra != rb:
                par[ra] = rb
        by = {}
        cab = {k for k in keys if self.CABLE.search(tl.actors[k].label) and tl.actors[k].group not in ("piston", "recoater")}
        door = {k for k in keys if tl.actors[k].label.endswith(" (door)") or re.search(r" \(half \d\)$", tl.actors[k].label)}
        for k in keys:
            a_ = tl.actors[k]
            if k in cab or k in door:
                continue                           # cables join nothing: they are routed last, each on its own
            if a_.group in ("piston", "recoater"):
                by.setdefault(("g", a_.group), []).append(k)
                continue
            if a_.pid and (not SEQ or (PID_JOIN and not self.LID.search(re.split(r"[\[(]", a_.label)[0]))):
                by.setdefault(("p", a_.pid), []).append(k)   # v2.1, FT_V2_PID=lids: a lid, door or duct goes on its own
            by.setdefault(("a", self.assembly(a_.label)), []).append(k)
        for ks in by.values():
            for k in ks[1:]:
                u(ks[0], k)
        sol = [k for k in keys if tl.actors[k].solid and k not in cab and k not in door]
        geo = {k: self._geom(k) for k in sol}
        lo = np.array([geo[k].lo for k in sol]) if sol else np.zeros((0, 3))
        hi = np.array([geo[k].hi for k in sol]) if sol else np.zeros((0, 3))
        z3 = np.zeros(3)
        for i, a in enumerate(sol):
            ov = np.nonzero(np.all((lo[i] <= hi) & (lo <= hi[i]), axis=1))[0]
            for j in ov:
                if j <= i:
                    continue
                b = sol[j]
                if f(a) == f(b):
                    continue
                if CO.depth(geo[a], z3, geo[b], z3) > CO.DEPTH_MM:
                    u(a, b)
        out = {}
        for k in keys:
            out.setdefault(f(k), []).append(k)
        gs = list(out.values())

        gs.sort(key=lambda g: self.order_key(g, cab))
        self._cab = cab
        return gs

    def order_key(self, g, cab=()):
        """Cables last; then small parts (fasteners, labels); else by the group's biggest part: its lowest point (60 mm
        bins), the bigger first (a frame before the cabinet hung on it)."""
        tl = self.tl
        big = max(g, key=lambda k: float(np.prod(np.maximum(tl.actors[k].V.max(0) - tl.actors[k].V.min(0), 1.0))))
        V = tl.actors[big].V
        ext = np.maximum(V.max(0) - V.min(0), 1.0)
        small = all(self.SMALL.search(tl.actors[k].label) for k in g)
        cable = all(k in cab for k in g)
        if SEQ:                                   # v2.1: lids, doors, covers and ducts after what they close over
            lid = any(self.LID.search(tl.actors[k].label) for k in g)
            return (cable, small, lid, round(float(V[:, 2].min()) / 60.0), -float(ext[0] * ext[1] * ext[2]))
        return (cable, small, round(float(V[:, 2].min()) / 60.0), -float(ext[0] * ext[1] * ext[2]))

    def _geom(self, k):
        if k not in self._gc:
            a_ = self.tl.actors[k]
            self._gc[k] = CO.Geom(a_.V, a_.F)
        return self._gc[k]

    def _put(self, keys):
        w = self.tl.world
        for k in keys:
            if self.tl.actors[k].solid and k not in w.g:
                w.put_geom(k, self._geom(k))

    def _drop(self, keys):
        for k in keys:
            self.tl.world.drop(k)

    def _label(self, g):
        tl = self.tl
        g2 = sorted(g, key=lambda k: -len(tl.actors[k].F))
        lab = tl.actors[g2[0]].label
        pid = tl.actors[g2[0]].pid
        more = f" (+{len(g) - 1} parts)" if len(g) > 1 else ""
        return [(lab + more, pid)]

    def _fade_in(self, g, dur=0.7, why=""):
        tl = self.tl
        t0 = tl.t

        def fn(st, t, g=g, t0=t0):
            if t < t0:
                return
            a = min(1.0, (t - t0) / dur)
            for n in g:
                st[n]["vis"] = True
                st[n]["op"] = tl.actors[n].opacity * (0.15 + 0.85 * a)
        tl.events.append((t0, t0 + dur, fn))
        for n in g:
            a_ = tl.actors[n]
            if a_.solid:
                tl.world.put(n, a_.V, a_.F)
        tl.overlay("adding", ("fading in " + _why_short(why), self._label(g)), t0, t0 + dur + 0.5)
        tl.notes.append(dict(t=round(t0, 2), what="fade in", names=g, how="fade", why=why, seconds=dur))
        _FADES.append(dict(chapter=self.num, t=round(t0, 2), parts=[tl.actors[n].label for n in g], why=why))
        return t0 + dur

    def _joint_ok(self, g):
        """Pairs of g with parts already placed that overlap at rest: allow them that deep (recorded)."""
        tl = self.tl
        sol = [k for k in g if tl.actors[k].solid]
        self._put(sol)
        at = tl.world.hits(sol, (0.0, 0.0, 0.0), limits=False)
        for (m, n, d) in at:
            lim = d + 2.0 + 0.15 * d                      # the depth's ladder and bisection are coarse: a margin
            tl.world.lim[frozenset((m, n))] = lim
            la, lb = tl.actors[m].label, tl.actors[n].label if n in tl.actors else n
            _JOINTS.append(dict(chapter=self.num, a=la, b=lb, depth_mm=(round(d, 2) if d < CO.DEEP else "contained")))
        return at

    # --- planning one group, with the wait for crossing groups
    def _plan(self, g, prefs, removal=False):
        """(way, None) with way from outside to the place, or (None, reason)."""
        tl = self.tl
        sol = [k for k in g if tl.actors[k].solid]
        if not sol:
            return [(0.0, 0.0, PL.FAR), (0.0, 0.0, 0.0)], None
        self._put(sol)
        self._joint_ok(sol)
        if BUDGET and time.time() - self._t_start > BUDGET:
            return None, f"budget: not planned (the chapter's {BUDGET:.0f} s planning budget was spent)"
        try:
            how, way = plan2(tl.world, sol, prefs=prefs)
            return way, None
        except NoPath as e:
            if not removal:
                for k in sol:
                    tl.world.drop(k)
            self._blockers = e.blockers
            if e.top is not None:                        # v2.1: say what it could not get past, as the panel shows it
                b = self._short(e.top)
                if str(e).startswith("the place"):
                    return None, f"its place overlaps {b}"
                return None, f"held in by {b}" if removal else f"blocked by {b}"
            return None, str(e)[:240]

    @contextlib.contextmanager
    def _carry(self, g):
        """Carry a group slower if it is longer than its chapter's BIG_CARRY length (the hand speed is read when a path
        is made)."""
        big, old = BIG_CARRY.get(self.num), E.HAND_V
        if big:
            tl = self.tl
            ext = (np.max([tl.actors[k].V.max(0) for k in g], axis=0)
                   - np.min([tl.actors[k].V.min(0) for k in g], axis=0))
            if float(ext.max()) > big[0]:
                E.HAND_V = big[1]
        try:
            yield
        finally:
            E.HAND_V = old

    def _footprint(self, g, gap=1.0):
        """The group's box in place, as columns: its x-y extent widened by `gap`, and every height (z unbounded), so two
        parts moving straight down together are apart only if their columns are."""
        tl = self.tl
        lo = np.min([tl.actors[k].V.min(0) for k in g], axis=0) - gap
        hi = np.max([tl.actors[k].V.max(0) for k in g], axis=0) + gap
        lo[2], hi[2] = -1e9, 1e9
        return lo, hi

    def _swept(self, g, way):
        tl = self.tl
        lo = np.min([tl.actors[k].V.min(0) for k in g], axis=0) - 30.0
        hi = np.max([tl.actors[k].V.max(0) for k in g], axis=0) + 30.0
        slo, shi = lo.copy(), hi.copy()
        for w in (way or [(0.0, 0.0, 0.0)]):
            w = np.asarray(w, float)
            slo, shi = np.minimum(slo, lo + w), np.maximum(shi, hi + w)
        return slo, shi

    def _queue(self, gs, prefs, removal):
        """Plan every group. A group blocked by one planned earlier in this run goes in before it instead (once each);
        a group still without a path splits into its parts; a part with no path fades."""
        out, todo = [], list(gs)
        swapped = set()
        while todo:
            g = todo.pop(0)
            way, why = self._plan(g, prefs, removal)
            if SWAP and way is None and not removal and id(g) not in swapped:
                owner = {k: i for i, (g2, w2, _) in enumerate(out) for k in g2}
                hit = sorted({owner[b] for b in getattr(self, "_blockers", ()) if b in owner})
                if hit:
                    i = hit[0]
                    later = out[i:]
                    out = out[:i]
                    for g2, w2, _ in later:
                        self._drop(g2)
                    swapped.add(id(g))
                    for g2, _, _ in later:
                        swapped.add(id(g2))
                    todo = [g] + [g2 for g2, _, _ in later] + todo
                    continue
            if way is None and len(g) > 1:
                todo = sorted([[k] for k in g], key=lambda g1: self.order_key(g1, getattr(self, "_cab", ()))) + todo
                continue
            out.append((g, way, why))
            if removal:                              # planned out: it leaves the world now (later plans see it gone)
                self._drop(g)
            elif way is None:                        # it will fade in at its place: later plans go round it
                self._put(g)
        return out

    def run(self, gs, prefs=None, verb="adding", stagger=STAGGER, removal=False, seat_v=E.SEAT_V):
        """Insert (or remove) groups, each `stagger` after the one before, waiting for any moving group whose swept box
        it would cross."""
        tl = self.tl
        plans = self._queue(gs, prefs, removal)
        allk = [k for g, _, _ in plans for k in g]
        if removal:
            self._put(allk)                          # all back; each removal drops its own group as it goes
        else:
            self._drop(allk)                         # all out; each insertion puts its own group back first
        cur = tl.t
        moving = []
        t_end = tl.t
        for g, way, why in plans:
            slo, shi = self._swept(g, way)
            flo, fhi = self._footprint(g)
            vert = way is not None and len(way) == 2 and abs(way[0][0]) < 1e-6 and abs(way[0][1]) < 1e-6
            t0 = cur
            for (te, a, b, vt, fd, fa, fb) in moving:
                if vert and vt and not (np.all(fa <= fhi) and np.all(flo <= fb)):
                    continue                    # both straight down (or up) in columns apart: neither crosses the other
                if way is None and fd:
                    continue                    # a fade in place waits for parts on the move, not for other fades
                if te > t0 and np.all(a <= shi) and np.all(slo <= b):
                    t0 = max(t0, te + 0.05)
            tl.t = t0
            lab = self._label(g)
            if not removal:
                self._put(g)
            if way is None:
                end = self._fade(g, why=why, out=removal)
            elif removal:
                with self._carry(g):
                    Pm = tl.remove(g, way=[tuple(w) for w in way[::-1]], verb=verb, label=lab, seat_v=seat_v)
                end = t0 + Pm.T
            else:
                with self._carry(g):
                    Pm = tl.insert(g, way=way, verb=verb, label=lab, seat_v=seat_v)
                end = t0 + Pm.T
            moving.append((end, slo, shi, vert, way is None, flo, fhi))
            t_end = max(t_end, end)
            cur = t0 + (FADE_STAGGER if way is None else stagger)
        tl.t = max(t_end, cur) + 0.2
        _flush()
        return plans

    def _fade(self, g, why="", out=False, dur=0.7):
        tl = self.tl
        t0 = tl.t

        def fn(st, t, g=g, t0=t0):
            if t < t0:
                return
            a = min(1.0, (t - t0) / dur)
            for n in g:
                if out:
                    st[n]["vis"] = a < 1.0
                    st[n]["op"] = tl.actors[n].opacity * (1.0 - 0.85 * a)
                else:
                    st[n]["vis"] = True
                    st[n]["op"] = tl.actors[n].opacity * (0.15 + 0.85 * a)
        tl.events.append((t0, t0 + dur, fn))
        for n in g:
            a_ = tl.actors[n]
            if out:
                tl.world.drop(n)
            elif a_.solid:
                tl.world.put(n, a_.V, a_.F)
        tl.overlay("adding", (("fading out " if out else "fading in ") + _why_short(why), self._label(g)), t0,
                   t0 + dur + 0.5)
        tl.notes.append(dict(t=round(t0, 2), what="fade out" if out else "fade in", names=g, how="fade", why=why,
                             seconds=dur))
        _FADES.append(dict(chapter=self.num, t=round(t0, 2), out=out, parts=[tl.actors[n].label for n in g], why=why))
        return t0 + dur

    # --- the boxes
    def arrivals(self, rows, gap=0.45):
        """Boxes coming in on their days: each drops onto its place by the bench; date, its cost and the total."""
        tl = self.tl
        recent = []
        for r in rows:
            k = self.box_keys[r["n"]]
            self.cal(r["arr"], f"box {int(r['n'])} of {len(BOXES)} arrives")
            recent.append((r["vendor"], r["channel"], r["cost"]))
            self.spend(int(r["n"]), recent)
            way, why = self._plan([k], ["down"])
            t0 = tl.t
            if way is None:
                self._fade([k, k + " tape"], why=why)
            else:
                tl.insert([k, k + " tape"], way=way, verb="arriving", label=[(f"{r['vendor']} ({r['channel']}): "
                                                                               f"{r['cost']}", r["ids"])], seat_v=250.0)
            tl.t = t0 + gap
        tl.t += 1.0

    def unpack(self, rows):
        tl = self.tl
        tl.caption("Unpacking", ", ".join(sorted({r["vendor"] for r in rows}))[:110])
        gs = [[self.box_keys[r["n"]], self.box_keys[r["n"]] + " tape"] for r in rows]
        gs.sort(key=lambda g: -float(tl.actors[g[0]].V[:, 2].max()))      # top of each stack first
        self.run(gs, prefs=["down", "front", "right", "back", "left"], verb="unpacking", stagger=0.25, removal=True,
                 seat_v=400.0)

    # --- the parts
    def new_parts(self):
        return [k for k in set(self.Bm.values()) if k.startswith("B|")]

    def leaving(self):
        """Start-state parts the target doesn't draw where they are."""
        keep = set(self.Bm.values())
        return [k for k in self.Am.values() if k not in keep]

    def build_up(self, prefs=None):
        if SEQ:
            return self.build_up_seq(prefs)
        tl = self.tl
        lv = self.leaving()
        if lv:
            gs = self.groups(lv)[::-1]                    # top first
            self.run(gs, prefs=prefs, verb="taking out", removal=True)
        self.run(self.groups(self.new_parts()), prefs=prefs, verb="adding")
        return lv

    # --- v2.1 (#363 item 1): the order found by taking the finished scene apart
    def _world_parts(self, keys):
        """The planner's world holds the room, the boxes on the floor and exactly these parts, at their places."""
        w = self.tl.world
        for k in list(w.g):
            if k.startswith("A|") or k.startswith("B|"):
                w.drop(k)
        for k in keys:
            if self.tl.actors[k].solid:
                w.put_geom(k, self._geom(k))

    def _rests(self, gs, sol):
        """dep[j] = {i: group i rests on group j}: a solid of i within REST_GAP of one of j, and i's lowest point at least
        REST_DZ above j's. Taken apart, nothing goes while something still rests on it; put together, a part goes in
        after what it stands on or is fixed to."""
        n = len(gs)
        tl = self.tl
        zmin = [min(float(tl.actors[k].V[:, 2].min()) for k in g) for g in gs]
        owner = {k: i for i, s in enumerate(sol) for k in s}
        keys = list(owner)
        dep = [set() for _ in range(n)]
        nosup = {i for i, g in enumerate(gs) if g and all(self.CABLE.search(tl.actors[k].label) for k in g)}
        if not keys:
            return dep, zmin
        geo = {k: self._geom(k) for k in keys}
        lo = np.array([geo[k].lo for k in keys]) - REST_GAP
        hi = np.array([geo[k].hi for k in keys]) + REST_GAP
        for a in range(len(keys)):
            for b in np.nonzero(np.all((lo[a] <= hi) & (lo <= hi[a]), axis=1))[0]:
                if b <= a:
                    continue
                ia, ib = owner[keys[a]], owner[keys[b]]
                if ia == ib or abs(zmin[ia] - zmin[ib]) < REST_DZ:
                    continue
                up, dn = (ia, ib) if zmin[ia] > zmin[ib] else (ib, ia)
                if up in dep[dn] or dn in nosup:
                    continue                          # a cable or hose holds nothing up
                if _near(geo[keys[a]], geo[keys[b]], REST_GAP):
                    dep[dn].add(up)
        return dep, zmin

    def _all_blockers(self, sol, way, step=10.0):
        """Every part a path runs into (not just the first), sampled every `step` mm."""
        w = self.tl.world
        out = set()
        for off in PL.samples(way, step):
            for m, n, d in w.hits(sol, off, contain=bool(np.allclose(off, 0.0))):
                out.add(n)
        return out

    def _near_keys(self, sol, pad=250.0):
        """The parts in the world within `pad` mm of a group's box (a grid search is worth trying again only when one
        of them has gone)."""
        w = self.tl.world
        names, idx, lo, hi = w._arrays()
        if not names:
            return frozenset()
        glo = np.min([self._geom(k).lo for k in sol], axis=0) - pad
        ghi = np.max([self._geom(k).hi for k in sol], axis=0) + pad
        m = np.all((lo <= ghi) & (glo <= hi), axis=1)
        return frozenset(names[j] for j in np.nonzero(m)[0])

    def _big_kept(self):
        """Parts too big to lift out and put back to let another in (a cabinet, the bench, the frame): a box over
        BIG_L litres."""
        if getattr(self, "_bigk", None) is None:
            self._bigk = {k for k, a_ in self.tl.actors.items()
                          if float(np.prod(np.maximum(a_.V.max(0) - a_.V.min(0), 1.0))) > BIG_L * 1e6}
        return self._bigk

    def _grid_path(self, sol, step=GRID_MM, max_nodes=GRID_NODES):
        """A way out for a group that no straight or two-leg path frees: best-first search on a lattice of offsets
        `step` apart (each node and the midpoint of each edge checked against the world), preferring up, until a
        straight path up or out to the front, back or sides is clear; then shortened (a leg is kept only where the
        straight line to a later waypoint is not clear) and checked every 2 mm. Returns the insertion way (outside ->
        place) or None."""
        import heapq
        w = self.tl.world
        dirs6 = [(0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)]
        outs = [np.array(d, float) * PL.FAR for d in ((0, 0, 1), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0))]

        def free_at(off):
            return not _blocked_fast(w, sol, off)

        def out_from(node):
            off = np.asarray(node, float) * step
            for o in outs:
                way = [tuple(off + o), tuple(off)]
                if not check3(w, sol, way):
                    return [tuple(off + o)]
            return None
        start = (0, 0, 0)
        par = {start: None}
        pq = [(0.0, 0, start)]
        cnt, tie = 0, 0
        goal = None
        ext = [0, 0, 0, 0, 0]                        # the furthest up, front, right, left, back an exit was tried from
        sgn = [(2, 1), (1, -1), (0, 1), (0, -1), (1, 1)]
        while pq and cnt < max_nodes:
            _, _, node = heapq.heappop(pq)
            cnt += 1
            for e, (ax, sg) in enumerate(sgn):      # an exit is tried only from a node further out than any before
                if node[ax] * sg > ext[e]:
                    ext[e] = node[ax] * sg
                    off = np.asarray(node, float) * step
                    way = [tuple(off + outs[e]), tuple(off)]
                    if not check3(w, sol, way):
                        goal = (node, [tuple(off + outs[e])])
                        break
            if goal is not None:
                break
            for d in dirs6:
                nb = (node[0] + d[0], node[1] + d[1], node[2] + d[2])
                if nb in par:
                    continue
                off = np.asarray(nb, float) * step
                mid = (np.asarray(node, float) + np.asarray(nb, float)) * 0.5 * step
                if not (free_at(off) and free_at(mid)):
                    par[nb] = False
                    continue
                par[nb] = node
                tie += 1
                pri = -nb[2] * 1.0 + 0.35 * (abs(nb[0]) + abs(nb[1])) + 0.15 * max(0, -nb[2])
                heapq.heappush(pq, (pri, tie, nb))
        if goal is None:
            return None
        node, tail = goal
        chain = []
        while node is not None:
            chain.append(np.asarray(node, float) * step)
            node = par[node]
        chain = chain[::-1]                          # place -> goal node
        pts = chain + [np.asarray(tail[0], float)]

        def seg_ok(a, b):
            return not check3(w, sol, [tuple(b), tuple(a)]) if np.allclose(a, 0.0) else \
                not _seg_hits(w, sol, a, b)
        out = [pts[0]]
        i = 0
        while i < len(pts) - 1:
            j = len(pts) - 1
            while j > i + 1 and not seg_ok(pts[i], pts[j]):
                j -= 1
            out.append(pts[j])
            i = j
        way = [tuple(map(float, p)) for p in out[::-1]]     # outside -> place
        if check3(w, sol, way):
            return None
        return way

    def _disasm(self, gs, prefs=None, moving_ok=False, tag="", liftable=None):
        """Take the groups gs (all in the world at their places; gs in story order) out one at a time, the latest in
        the story first among those free to go: nothing still in place rests on it and a straight path out is clear
        (check2: every 25 mm, then every 2 mm, against everything still there). The reverse is an order to put them
        in, each along its path, past only what is already in. A cable or hose with no straight path is laid along its
        route instead (it never leaves its own place). A group that cannot go is merged with the moving group that
        blocks it (they travel together); one blocked only by parts that stay (`fixed`) is reported in `need`, with
        the fixed parts whose lifting out would free it.

        Returns (plans, need, stuck): plans [(group, way, how)] in the order taken out (way from outside to the place),
        need {fixed key}, stuck [group]. Leaves gs out of the world."""
        tl = self.tl
        w = tl.world
        cands = candidates(prefs)
        gs = [list(g) for g in gs]
        n = len(gs)
        sol = [[k for k in g if tl.actors[k].solid] for g in gs]
        cab = [bool(g) and all(k in self._cab for k in g) for g in gs]
        for s in sol:
            if s:
                self._joint_ok(s)                     # the model's own overlaps: allowed to their depth, no deeper
        dep, zmin = self._rests(gs, sol)
        rem = set(range(n))
        blk = [dict() for _ in range(n)]           # candidate index -> the part that blocks it
        todo = [None] * n                          # None: never tried; else the candidate indices to try again
        watch = {}
        out = []
        need, stuck = set(), []
        t0 = time.time()
        nchk = 0
        gtried = {}
        liftable = liftable or {}
        lifted, lifted_ids = [], set()
        gofree = {}

        def lift_set(x):
            """The kept group of x and the kept cables in its way, if it has a straight way out now past only those
            cables (taken up with it); else None. A part held by another kept part is not lifted."""
            g = liftable[x]
            if id(g) in gofree:
                return gofree[id(g)]
            s_ = [k for k in g if tl.actors[k].solid and k in w.g]
            res = None if s_ else [g]
            if s_:
                self._joint_ok(s_)                    # its own overlaps at rest with its neighbors are allowed
            for nm, way in (cands if s_ else ()):
                if nm not in LIFT_WAYS:
                    continue
                bs2 = sorted({b for b in self._all_blockers(s_, way) if b not in s_})
                if all(b in liftable and self.CABLE.search(tl.actors[b].label) for b in bs2):
                    res = [g] + [liftable[b] for b in bs2 if id(liftable[b]) != id(g)]
                    break
            gofree[id(g)] = res
            return res

        def new_group(g):
            """A kept group lifted out to free another: it joins the groups to take apart, ahead of all of them."""
            i = len(gs)
            gs.append(list(g))
            s_ = [k for k in g if tl.actors[k].solid]
            sol.append(s_)
            cab.append(bool(g) and all(k in self._cab or self.CABLE.search(tl.actors[k].label) for k in g))
            blk.append({})
            todo.append(None)
            dep.append(set())
            if s_:
                self._joint_ok(s_)
            z_new = min(float(tl.actors[k].V[:, 2].min()) for k in g)
            zmin.append(z_new)
            cable_new = cab[-1]
            for j in list(rem):
                if not sol[j] or not s_ or abs(zmin[j] - z_new) < REST_DZ:
                    continue
                if not any(_near(self._geom(a_), self._geom(b_), REST_GAP) for a_ in s_ for b_ in sol[j]
                           if np.all(self._geom(a_).lo - REST_GAP <= self._geom(b_).hi)
                           and np.all(self._geom(b_).lo - REST_GAP <= self._geom(a_).hi)):
                    continue
                if z_new > zmin[j] and not cab[j]:
                    dep[j].add(i)                   # the lifted part rests on j: it goes first
                elif zmin[j] > z_new and not cable_new:
                    dep[i].add(j)
            rem.add(i)

        def attempt(i):
            nonlocal nchk
            s = sol[i]
            if not s:
                return [(0.0, 0.0, PL.FAR), (0.0, 0.0, 0.0)]
            if todo[i] is None:
                at = w.hits(s, (0.0, 0.0, 0.0))
                if at:
                    blk[i][-1] = at[0][1]
                    watch.setdefault(at[0][1], set()).add((i, -1))
                    todo[i] = set()
                    return None
                idx = range(len(cands))
                todo[i] = set()
            else:
                idx = sorted(todo[i])
                todo[i] = set()
                if -1 in idx:                         # the place was taken: try everything again
                    if w.hits(s, (0.0, 0.0, 0.0)):
                        todo[i] = {-1}
                        return None
                    blk[i].pop(-1, None)
                    idx = range(len(cands))
            for c in idx:
                if c in blk[i] and blk[i][c] in w.g:
                    continue
                nchk += 1
                bad = check3(w, s, cands[c][1])
                if not bad:
                    blk[i].pop(c, None)
                    return [tuple(map(float, p)) for p in cands[c][1]]
                b = bad[0][2]
                blk[i][c] = b
                watch.setdefault(b, set()).add((i, c))
            return None

        def take(i, way, how):
            out.append((gs[i], way, how))
            rem.discard(i)
            for k in sol[i]:
                w.drop(k)
            for k in sol[i]:
                for (j, c) in watch.pop(k, ()):
                    if j in rem and todo[j] is not None:
                        todo[j].add(c)

        while rem:
            pick = None
            for i in sorted(rem, reverse=True):
                if any(j in rem for j in dep[i]):
                    continue
                way = attempt(i)
                if way is not None:
                    pick = (i, way, "path")
                    break
                if cab[i]:
                    pick = (i, None, "lay")
                    break
            if pick is not None:
                take(*pick)
                continue
            # stuck on straight paths: a grid search (out from under an overhang, round a corner), the latest first
            free = [i for i in sorted(rem, reverse=True) if not any(j in rem for j in dep[i])]
            found = None
            for i in free:
                if not sol[i] or len(sol[i]) > GRID_MAX_PARTS:
                    continue
                near = self._near_keys(sol[i])
                if gtried.get(i) is not None and gtried[i] <= near:
                    continue                          # nothing near it has gone since its last search failed
                way = self._grid_path(sol[i])
                if way is not None:
                    found = (i, way)
                    break
                gtried[i] = near
            if found is not None:
                take(found[0], found[1], "grid")
                continue
            merged = False
            for i in free if moving_ok else ():
                own = {k: j for j in rem for k in sol[j]}
                bl = [own[b] for c, b in sorted(blk[i].items()) if b in own and own[b] != i]
                if bl and moving_ok:
                    j = max(set(bl), key=bl.count)
                    a, b = (i, j) if i > j else (j, i)       # keep the later story slot
                    gs[a] = gs[a] + gs[b]
                    sol[a] = sol[a] + sol[b]
                    cab[a] = False
                    for x in range(n):
                        if b in dep[x]:
                            dep[x].discard(b)
                            if x != a:
                                dep[x].add(a)
                    dep[a] |= dep[b]
                    dep[a].discard(a)
                    rem.discard(b)
                    todo[a] = None
                    blk[a] = {}
                    merged = True
                    break
            if merged:
                continue
            # held only by parts that stay: the cheapest straight way out says which to lift out (and put back)
            add = []
            for i in free[:LIFT_TRY]:
                if len(lifted) >= LIFT_MAX:
                    break
                best = None
                for c, (nm, way) in enumerate(cands):
                    if nm not in LIFT_WAYS:
                        continue
                    bs = self._all_blockers(sol[i], way)
                    if not bs or any(x not in liftable for x in bs):
                        continue                    # a moving part, the room, a cabinet, the bench: not this way
                    sets = [lift_set(x) for x in sorted(set(bs))]
                    if any(x is None for x in sets):
                        continue                    # a part to lift is itself held (a head by its fiber): not this way
                    gl = {id(g): g for st_ in sets for g in st_}
                    cost = sum(len(tl.actors[k].F) for g in gl.values() for k in g)
                    if best is None or cost < best[0]:
                        best = (cost, list(gl.values()))
                if best is not None:
                    for g in best[1]:
                        if id(g) not in lifted_ids:
                            lifted_ids.add(id(g))
                            add.append(g)
                    if add:
                        break
            if add:
                more = []                            # what is mounted on a lifted part (smaller, touching) comes too
                for g in add:
                    gl = np.min([tl.actors[k].V.min(0) for k in g], axis=0) - REST_GAP
                    gh = np.max([tl.actors[k].V.max(0) for k in g], axis=0) + REST_GAP
                    vg = float(np.prod(np.maximum(gh - gl, 1.0)))
                    for h in {id(v): v for v in liftable.values()}.values():
                        if id(h) in lifted_ids or any(id(h) == id(x) for x in more):
                            continue
                        hl = np.min([tl.actors[k].V.min(0) for k in h], axis=0)
                        hh = np.max([tl.actors[k].V.max(0) for k in h], axis=0)
                        if not (np.all(hl <= gh) and np.all(gl <= hh)) or float(np.prod(np.maximum(hh - hl, 1.0))) >= vg:
                            continue
                        if any(self.CABLE.search(tl.actors[k].label) for k in h):
                            continue
                        hs = [k for k in h if tl.actors[k].solid]
                        gs_ = [k for k in g if tl.actors[k].solid]
                        if any(_near(self._geom(a_), self._geom(b_), REST_GAP) for a_ in hs for b_ in gs_):
                            more.append(h)
                for h in more:
                    lifted_ids.add(id(h))
                add = more + add                     # the mounted parts first (taken off before what holds them)
                for g in add:
                    new_group(g)
                    lifted.append(g)
                print(f"  disasm{tag}: lifting out {len(add)} kept group(s) to free '{tl.actors[gs[free[0]][0]].label[:50]}'"
                      f": {[tl.actors[g[0]].label[:40] for g in add]}", flush=True)
                continue
            stuck = [gs[i] for i in sorted(rem)]
            own = {k: j for j in rem for k in sol[j]}
            for i in sorted(rem):                    # a short reason: what most of its tried ways ran into first
                cnt = {}
                for c, b in blk[i].items():
                    if c == -1:
                        continue
                    cnt[b] = cnt.get(b, 0) + 1
                above = [j for j in dep[i] if j in rem]
                if -1 in blk[i]:
                    why = f"its place overlaps {self._short(blk[i][-1])}"
                elif not cnt and above and sol[above[0]]:     # never free to try: a part still on it
                    why = f"held in by {self._short(sol[above[0]][0])}, itself held"
                elif cnt:
                    b = max(cnt, key=cnt.get)
                    who = self._short(b)
                    why = (f"held in by {who}, itself held" if b in own else f"held in by {who}, which stays")
                else:
                    why = "no straight path out"
                self._why[gs[i][0]] = why
            for i in sorted(rem):
                for k in sol[i]:
                    w.drop(k)
            break
        print(f"  disasm{tag}: {len(out)} out ({sum(1 for o in out if o[2] == 'lay')} laid, "
              f"{sum(1 for o in out if o[2] == 'grid')} by grid), {len(lifted)} kept groups lifted, {len(stuck)} stuck, "
              f"{nchk} path checks, {time.time() - t0:.0f} s", flush=True)
        return out, lifted, stuck

    def _short(self, k):
        """A part's label, short: the name before its first comma, colon or bracket."""
        lab = self.tl.actors[k].label if k in self.tl.actors else str(k)
        return re.split(r"[,:\[(]", lab)[0].strip()[:48]

    def _liftable(self, keep):
        """Kept parts that may be lifted out and put back to let a part in: their groups (groups()), if the group's box
        is under BIG_L litres (a lid, a door, a lens; not a cabinet, the bench or the frame)."""
        out = {}
        for g in self.groups(keep):
            V = np.vstack([self.tl.actors[k].V for k in g])
            cable = all(self.CABLE.search(self.tl.actors[k].label) for k in g)
            if cable or float(np.prod(np.maximum(V.max(0) - V.min(0), 1.0))) <= BIG_L * 1e6:
                for k in g:
                    out[k] = g                         # (a cable is taken up along its route and laid again)
        return out

    def _hinged(self, keep, moving):
        """The kept lids and doors to swing open for this chapter: those with a moving part (leaving or new) inside what
        they close. Each: dict(name, keys, V (open), axis, deg, slides {key: offset})."""
        tl = self.tl
        out = []
        allk = list(tl.actors)
        for h in HINGES:
            keys = [k for k in keep if tl.actors[k].kind == "part" and h["parts"](tl.actors[k].label)]
            if not keys:
                continue
            ins = [k for k in keep if h["inside"](tl.actors[k].label)]
            if not ins:
                continue
            lo = np.min([tl.actors[k].V.min(0) for k in ins], axis=0)
            hi = np.max([tl.actors[k].V.max(0) for k in ins], axis=0)
            inside = [k for k in moving if k in tl.actors and tl.actors[k].kind == "part"
                      and np.all((tl.actors[k].V.min(0) + tl.actors[k].V.max(0)) / 2.0 >= lo)
                      and np.all((tl.actors[k].V.min(0) + tl.actors[k].V.max(0)) / 2.0 <= hi)]
            if not inside:
                continue
            if h["axis"] == "box":
                yh, zh = M.door_hinge(VARIANTS[self.b][0])
                p, u = (0.0, yh, zh), (1.0, 0.0, 0.0)
            elif h["axis"] == "cabinet":
                body = [k for k in ins]
                door = [k for k in keys if tl.actors[k].label.startswith("Control cabinet") and
                        tl.actors[k].label.endswith("(door)")]
                if not door:
                    continue
                dV = tl.actors[door[0]].V
                bV = np.vstack([tl.actors[k].V for k in body])
                p, u = (float(dV[:, 0].min()), float(bV[:, 1].min()), 0.0), (0.0, 0.0, 1.0)
            else:
                p, u = h["axis"]
            slides = {}
            if h["first"]:
                fk = [k for k in keep if tl.actors[k].label.startswith(h["first"]) and "(half " in tl.actors[k].label]
                if len(fk) == 2:
                    c = [(tl.actors[k].V.min(0) + tl.actors[k].V.max(0)) / 2.0 for k in fk]
                    ax = int(np.argmax(np.abs(c[0] - c[1])[:2]))
                    mid = (c[0][ax] + c[1][ax]) / 2.0
                    for k, c_ in zip(fk, c):
                        d = np.zeros(3)
                        d[ax] = h["slide"] if c_[ax] > mid else -h["slide"]
                        slides[k] = d
                    for k in keep:                     # what rides on the section goes with the nearer half
                        if tl.actors[k].label.startswith(h["first_with"]):
                            ck = (tl.actors[k].V.min(0) + tl.actors[k].V.max(0)) / 2.0
                            slides[k] = slides[fk[0]] if (ck[ax] <= mid) == (c[0][ax] <= mid) else slides[fk[1]]
            Vo = {k: _rot(tl.actors[k].V, p, u, h["deg"]) for k in keys}
            out.append(dict(name=h["name"], keys=keys, V=Vo, axis=(tuple(map(float, p)), tuple(map(float, u))),
                            deg=h["deg"], slides=slides, inside=len(inside)))
            print(f"  hinge: {h['name']} swings {abs(h['deg']):.0f} deg about {tuple(round(float(x), 1) for x in p)} "
                  f"along {u} ({len(keys)} parts on it, {len(slides)} slid off first; {len(inside)} moving parts inside)",
                  flush=True)
        return out

    def _hinge_world(self, hgs, opened):
        """The planner's geometry of the swung parts: open (and what came off first, slid off) or as built."""
        for hg in hgs:
            for k in hg["keys"]:
                a_ = self.tl.actors[k]
                self._gc[k] = CO.Geom(hg["V"][k], a_.F) if opened else CO.Geom(a_.V, a_.F)
            for k, d in hg["slides"].items():
                a_ = self.tl.actors[k]
                self._gc[k] = CO.Geom((a_.V + d).astype(np.float32), a_.F) if opened else CO.Geom(a_.V, a_.F)
            w = self.tl.world
            for k in list(hg["keys"]) + list(hg["slides"]):
                if k in w.g:
                    w.put_geom(k, self._geom(k))

    def _swing(self, hgs, opening):
        """Slide off what comes off first, then swing open (opening=True); or swing shut, then slide back. Advances
        tl.t. The shutting events are added after the opening ones and take over from their start."""
        tl = self.tl
        if not hgs:
            return
        t0 = tl.t
        sl = any(hg["slides"] for hg in hgs)
        ts = t0 if opening else t0 + SWING_S          # slides: first when opening, last when shutting
        tw = t0 + (SLIDE_S if sl else 0.0) if opening else t0

        def ease(x):
            return 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, x)))
        for hg in hgs:
            for k, d in hg["slides"].items():
                def fn(st, t, k=k, d=d, ts=ts, opening=opening):
                    if t < ts:
                        return
                    x = ease((t - ts) / SLIDE_S)
                    st[k]["off"] = st[k]["off"] + (d * x if opening else -d * x)
                tl.events.append((ts, ts + SLIDE_S, fn))
            p, u = hg["axis"]
            for k in hg["keys"]:
                V0 = tl.actors[k].V

                def fn(st, t, k=k, V0=V0, tw=tw, opening=opening, p=p, u=u, deg=hg["deg"]):
                    if t < tw:
                        return
                    if not opening and t >= tw + SWING_S:
                        st[k]["morph"] = ("shut", V0)
                        return
                    x = ease((t - tw) / SWING_S)
                    a = deg * (x if opening else 1.0 - x)
                    st[k]["morph"] = (("swing", round(a, 2)), _rot(V0, p, u, a))
                tl.events.append((tw, tw + SWING_S, fn))
            lab = self._short(hg["keys"][0])
            tl.overlay("adding", ("opening on its hinges" if opening else "shutting on its hinges",
                                  [(f"{hg['name']} ({lab})", "")]), t0, t0 + SWING_S + (SLIDE_S if sl else 0.0) + 0.3)
            tl.notes.append(dict(t=round(tw, 2), what="swing open" if opening else "swing shut", names=hg["keys"],
                                 how=f"about its hinge, {abs(hg['deg']):.0f} deg", seconds=round(SWING_S, 2)))
            if hg["slides"]:
                tl.notes.append(dict(t=round(ts, 2), what="slide off" if opening else "slide back",
                                     names=list(hg["slides"]), how="straight, sideways", seconds=round(SLIDE_S, 2)))
            _SWINGS.append(dict(chapter=self.num, t=round(t0, 2), name=hg["name"], opening=opening,
                                deg=abs(hg["deg"]), parts=len(hg["keys"]), slid=len(hg["slides"])))
        tl.t = t0 + SWING_S + (SLIDE_S if sl else 0.0) + 0.2

    def build_up_seq(self, prefs=None):
        """The leaving parts come out in the order the start scene comes apart; the new parts go in in the reverse of
        the order the finished scene comes apart. A kept part that blocks either (a lens over a new tube, the cabinet's
        door) is lifted out with the leaving parts and put back with the new ones."""
        tl = self.tl
        lv = self.leaving()
        nw = self.new_parts()
        keep = sorted({k for k in self.Bm.values() if k.startswith("A|")})
        start = [k for k in self.Am.values()]
        end = sorted(set(self.Bm.values()))
        hgs = self._hinged(keep, list(lv) + list(nw)) if HINGE_ON else []
        swung = {k for hg in hgs for k in list(hg["keys"]) + list(hg["slides"])}
        self._hinge_world(hgs, True)                  # v3: the planner works with the lids and doors open
        cpath = S.CACHE / f"v3-seq-ch{self.num}-{model_sig()}{HINGE_TAG}.json"
        if os.environ.get("FT_V2_ANYCACHE") and not cpath.exists():
            old = sorted(S.CACHE.glob(f"v3-seq-ch{self.num}-*.json"), key=lambda q: q.stat().st_mtime)
            cpath = old[-1] if old else cpath
        cached = json.loads(cpath.read_text()) if cpath.exists() and not os.environ.get("FT_V2_REPLAN") else None
        if cached is not None:                         # a plan made before a part was split in two: the halves together

            def fix(g):
                out_ = []
                for k in g:
                    if k not in tl.actors and f"{k} (half 1)" in tl.actors:
                        out_ += [f"{k} (half 1)", f"{k} (half 2)"]
                    else:
                        out_.append(k)
                return out_
            for ph in ("in", "out", "x"):
                cached[ph] = [(fix(g), w_, h) for g, w_, h in cached[ph]]
            for ph in ("st_in", "st_out", "st_x"):
                cached[ph] = [fix(g) for g in cached[ph]]
            cached["temp"] = fix(cached["temp"])
            if not all(k in tl.actors for ph in ("st_in", "st_out", "st_x") for g in cached[ph] for k in g):
                cached = None
        if cached is not None and all(k in tl.actors for ph in ("in", "out", "x") for g, _, _ in cached[ph] for k in g):
            def tup(ph):
                return [(list(g), None if w_ is None else [tuple(p_) for p_ in w_], h) for g, w_, h in cached[ph]]
            seq_in, seq_out, seq_x = tup("in"), tup("out"), tup("x")
            st_in, st_out, st_x = cached["st_in"], cached["st_out"], cached["st_x"]
            temp = set(cached["temp"])
            self._why.update(cached.get("why", {}))
            for world, done, stk in ((end, seq_in, st_in), (start, seq_out, st_out)):
                if all(self._why.get(g[0], "no straight path out") != "no straight path out" for g in stk):
                    continue
                self._world_parts(world)                 # an older cache: the reasons, from the straight ways only
                for g, _, _ in done:
                    for k in g:
                        tl.world.drop(k)
                own = {k: j for j, g in enumerate(stk) for k in g}
                for j, g in enumerate(stk):
                    if self._why.get(g[0], "no straight path out") != "no straight path out":
                        continue
                    sol_ = [k for k in g if tl.actors[k].solid and k in tl.world.g]
                    cnt = {}
                    for nm, way in candidates(prefs):
                        if nm in LIFT_WAYS and sol_:
                            bad = check3(tl.world, sol_, way)
                            if bad:
                                cnt[bad[0][2]] = cnt.get(bad[0][2], 0) + 1
                    if cnt:
                        b = max(cnt, key=cnt.get)
                        self._why[g[0]] = (f"held in by {self._short(b)}, itself held" if b in own and own[b] != j
                                           else f"held in by {self._short(b)}, which stays")
            for world, phs in ((end, (seq_in, seq_x)), (start, (seq_out,))):   # the joints, for the audit and checks
                self._world_parts(world)
                for ph in phs:
                    for g, _, _ in ph:
                        sol_ = [k for k in g if tl.actors[k].solid]
                        if sol_:
                            self._joint_ok(sol_)
            print(f"  plan read from {cpath.name}", flush=True)
        else:
            liftable = {k: g for k, g in self._liftable(keep).items() if k not in swung}
            self._world_parts(end)
            gin = self.groups(nw)
            seq_in, lift_in, st_in = self._disasm(gin, prefs, tag=" in", liftable=liftable)
            temp = {k for g in lift_in for k in g}
            self._world_parts(start)
            gout = self.groups(lv + sorted(temp))
            seq_out, lift_out, st_out = self._disasm(gout, prefs, tag=" out",
                                                     liftable={k: g for k, g in liftable.items() if k not in temp})
            seq_x, st_x = [], []
            if lift_out:                                 # lifted to let a leaving part out: put back last
                temp |= {k for g in lift_out for k in g}
                self._world_parts(end)
                seq_x, _, st_x = self._disasm(lift_out, prefs, tag=" back", liftable={})
            S.CACHE.mkdir(parents=True, exist_ok=True)
            cpath = S.CACHE / f"v3-seq-ch{self.num}-{model_sig()}{HINGE_TAG}.json"
            cpath.write_text(json.dumps(dict(
                chapter=self.num, a=self.a, b=self.b, temp=sorted(temp), st_in=st_in, st_out=st_out, st_x=st_x,
                why=dict(self._why),
                **{ph: [(list(g), w_, h) for g, w_, h in seq] for ph, seq in (("in", seq_in), ("out", seq_out),
                                                                               ("x", seq_x))})))
        self._seq_report = dict(temp=len(temp), stuck_in=len(st_in), stuck_out=len(st_out), stuck_back=len(st_x))
        self._world_parts(start)
        self._swing(hgs, True)                        # v3: open on its hinges first
        plans = [(g, w_, h) for g, w_, h in seq_out] + [(g, None, "stuck") for g in st_out]
        if plans:
            self.run_plans(plans, verb="taking out", removal=True, temp=temp)
        plans = [(g, None, "stuck") for g in st_in] + [(g, w_, h) for g, w_, h in seq_in[::-1]] + \
            [(g, None, "stuck") for g in st_x] + [(g, w_, h) for g, w_, h in seq_x[::-1]]
        if plans:
            self.run_plans(plans, verb="adding", removal=False, temp=temp)
        self._swing(hgs, False)                       # and shut after the last part is in
        self._hinge_world(hgs, False)
        _flush()
        return lv

    def run_plans(self, plans, verb="adding", stagger=STAGGER, removal=False, seat_v=E.SEAT_V, temp=()):
        """run() with the paths already planned: [(group, way from outside to the place, how)], how 'path', 'lay' (a
        cable laid along its route) or 'stuck' (fades, with the reason)."""
        tl = self.tl
        allk = [k for g, _, _ in plans for k in g]
        if removal:
            self._put(allk)
        else:
            self._drop(allk)
        cur = tl.t
        moving = []
        t_end = tl.t
        for g, way, how in plans:
            slo, shi = self._swept(g, way)
            flo, fhi = self._footprint(g)
            vert = way is not None and len(way) == 2 and abs(way[0][0]) < 1e-6 and abs(way[0][1]) < 1e-6
            t0 = cur
            for (te, a, b, vt, fd, fa, fb) in moving:
                if vert and vt and not (np.all(fa <= fhi) and np.all(flo <= fb)):
                    continue                    # v2.1: straight down side by side; one onto the other waits (the
                                                # FT-1V pump's adapter overtook the pump on its shorter drop)
                if te > t0 and np.all(a <= shi) and np.all(slo <= b):
                    t0 = max(t0, te + 0.05)
            tl.t = t0
            lab = self._label(g)
            vb = ("putting back" if not removal else "lifting out") if set(g) & set(temp) and not (set(g) - set(temp)) \
                else verb
            if not removal:
                self._put(g)
            if how == "lay":
                end = self._lay(g, out=removal)
            elif how == "stuck" or way is None:
                end = self._fade(g, why=self._why.get(g[0], "no straight path out"), out=removal)
            elif removal:
                with self._carry(g):
                    Pm = tl.remove(g, way=[tuple(w_) for w_ in way[::-1]], verb=vb, label=lab, seat_v=seat_v)
                end = t0 + Pm.T
            else:
                with self._carry(g):
                    Pm = tl.insert(g, way=way, verb=vb, label=lab, seat_v=seat_v)
                end = t0 + Pm.T
            moving.append((end, slo, shi, vert, False, flo, fhi))
            t_end = max(t_end, end)
            cur = t0 + (FADE_STAGGER if how == "stuck" or way is None else stagger)
        tl.t = max(t_end, cur) + 0.2
        _flush()

    def _lay(self, g, out=False):
        """A cable, hose or tube laid along its own route from one end (out=True: taken up from the far end): the
        drawn part grows along its length and never leaves its place in the model, so it passes through nothing
        (_lay_frames keeps the growing end's cap inside the tube)."""
        tl = self.tl
        t0 = tl.t
        K = 24
        ext = {k: float(np.ptp(tl.actors[k].V, axis=0).max()) for k in g}
        L = max(ext.values())
        evs = []
        # v2.2: a fitting (a piece under 100 mm, laid alone or with its line) goes in whole: grown, its cap closed the
        # bore round the tube already seated in it (the audit read 4.9-17.7 mm)
        whole = [k for k in g if ext[k] < 100.0]
        for k in g:
            if k not in whole:
                a_ = tl.actors[k]
                if k not in _FINE:
                    # short edges (4 mm), so the cut crosses small triangles and the cap stays at the line; the actor
                    # is drawn (and recorded for the audit) with the finer mesh, the same surface
                    import trimesh
                    V2, F2 = trimesh.remesh.subdivide_to_size(np.asarray(a_.V, np.float64), np.asarray(a_.F),
                                                             max_edge=LAY_EDGE, max_iter=14)
                    a_.V, a_.F = V2.astype(np.float32), F2.astype(np.int64)
                    _FINE.add(k)
                s, frames = _lay_frames(a_.V, a_.F, K)
                evs.append((k, frames))
        dur = float(np.clip(L / 400.0, 0.8, 2.0))

        def fn(st, t, evs=evs, t0=t0, dur=dur, out=out, whole=whole):
            if t < t0:
                return
            p = min(1.0, (t - t0) / dur)
            q = 1.0 - p if out else p
            i = int(round(q * K))
            for k in whole:
                st[k]["vis"] = not (out and p >= 1.0)
            for k, frames in evs:
                if out and p >= 1.0:
                    st[k]["vis"] = False
                    continue
                st[k]["vis"] = True
                st[k]["morph"] = (round(i / K, 3), frames[i])
        tl.events.append((t0, t0 + dur, fn))
        for k in g:
            if tl.actors[k].solid:
                if out:
                    tl.world.drop(k)
                else:
                    tl.world.put_geom(k, self._geom(k))
        word = "taking up along its route" if out else "laying along its route"
        tl.overlay("adding", (word + " (flexible)", self._label(g)), t0, t0 + dur + 0.5)
        tl.notes.append(dict(t=round(t0, 2), what="take up" if out else "lay", names=g, how="along its route",
                             seconds=round(dur, 2)))
        _LAYS.append(dict(chapter=self.num, t=round(t0, 2), out=out, parts=[tl.actors[n].label for n in g]))
        return t0 + dur


def verify_end(story):
    """At the chapter's end the drawn scene must be the target variant: every part drawn where the model puts it, and
    nothing else from the model drawn (stage motions allowed for the piston and the hopper)."""
    tl = story.tl
    st = tl.state(tl.t + 1e-3)
    tgt = meshes(story.b)
    probs, drawn = [], {}
    for k, a in tl.actors.items():
        if a.kind != "part" or not (k.startswith("A|") or k.startswith("B|")):
            continue
        s = st[k]
        if not s["vis"]:
            continue
        o = s["off"] + s["stage"]
        drawn.setdefault(a.label, []).append((a.V.min(0) + o, a.V.max(0) + o, k))
    for n, d in tgt.items():
        lo, hi = d["V"].min(0), d["V"].max(0)
        tol = np.array([0.6, 0.6, 0.6])
        if d["group"] == "recoater":
            tol[0] = 200.0
        if d["group"] == "piston":
            tol[2] = 40.0
        if not any(np.all(np.abs(lo - l2) <= tol) and np.all(np.abs(hi - h2) <= tol) for (l2, h2, _) in drawn.get(n, [])):
            probs.append(f"missing or misplaced: {n}")
    for n, lst in drawn.items():
        if n not in tgt:
            probs.append(f"drawn but not in {story.b}: {n}")
        elif len(lst) > 1:
            probs.append(f"drawn twice: {n}")
    return probs


# ------------------------------------------------------------------------------------------------ effects
def fx_lines(segs, color, width=2.0):
    return dict(kind="lines", data=np.asarray(segs, np.float32).reshape(-1, 2, 3), color=color, width=width, solid=False)


def disc(r, z0, z1, n=72, x_max=None, c=(0.0, 0.0)):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    xy = np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]
    if x_max is not None:
        xy[:, 0] = np.minimum(xy[:, 0], x_max)
    V = np.vstack([np.c_[xy, np.full(n, z0)], np.c_[xy, np.full(n, z1)], [[c[0], c[1], z0], [c[0], c[1], z1]]])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [[i, j, n + j], [i, n + j, n + i], [2 * n, j, i], [2 * n + 1, n + i, n + j]]
    return V.astype(np.float32), np.array(F, np.int32)


def boxes_mesh(bxs, z0, z1):
    Vs, Fs, k = [], [], 0
    for (x0, y0, x1, y1) in bxs:
        V, F = S._box(x0, x1, y0, y1, z0, z1)
        Vs.append(V)
        Fs.append(F + k)
        k += len(V)
    return np.vstack(Vs).astype(np.float32), np.vstack(Fs).astype(np.int32)


_BEAM = {}


def beam(key):
    if key not in _BEAM:
        state, bed = VARIANTS[key]
        _BEAM[key] = S.tess(M.beam_cone(state, 0.0, None, bed))
    return _BEAM[key]


def show_beam(tl, key, t0, t1, color, op):
    V, F = beam(key)

    def fn(st, t):
        if t0 <= t < t1:
            st["_fx"]["beam"] = dict(kind="mesh", data=(V, F), color=color, opacity=op, solid=False, key=f"beam{key}{color}")
    tl.fx(fn, t0, t1)


def draw_vectors(tl, vecs, times, t0, slow, z, cold="#4d5157", hot="#ffb000", name="scan", keep=None):
    """Vectors drawn as the laser marks them (times from scan.timeline), `slow` times slower than real time."""
    def fn(st, t):
        if t < t0 or (keep is not None and t > keep):
            return
        tr = (t - t0) / slow
        segs, hots = [], []
        for (x0, y0, x1, y1, *_), (ta, tb) in zip(vecs, times):
            if tr < ta:
                break
            f = min(1.0, (tr - ta) / max(tb - ta, 1e-9))
            seg = ((x0, y0, z), (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z))
            (hots if tr - tb < 0.15 * slow / max(slow, 1) else segs).append(seg)
        if segs:
            st["_fx"][name] = fx_lines(segs, cold, 1.6)
        if hots:
            st["_fx"][name + " hot"] = fx_lines(hots, hot, 2.6)
    tl.fx(fn, t0, keep)


# ------------------------------------------------------------------------------------------------ chapters
NARR = {}
_np = HERE / "out" / "narration.json"
if _np.exists():
    NARR = {int(k): float(v["seconds"]) for k, v in json.loads(_np.read_text()).items()}
LEAD = 1.2                        # narration3.LEAD: a passage starts this long after its chapter


def _end(s):
    """Hold the last frame until the chapter's narration has finished (+0.8 s)."""
    tl = s.tl
    need = LEAD + NARR.get(s.num, 0.0) + 0.8
    if tl.t < need:
        tl.wait(need - tl.t)
    return tl.end()


def _boxes_upto(d):
    return [r for r in BOXES if r["arr"] <= d]


def ch0():
    first = ORDER[0]
    s = Story(0, "Day 0: the orders go out", None, first, state_title="Day 0: the orders go out; nothing has arrived")
    tl = s.tl
    tl.overlay("spend", (0.0, 0.0, []), 0.0)
    s.cal(DAY0, "every order goes out today")
    tl.shot(CAMS["room"])
    ch = {}
    day0 = [r for r in BOXES if r["order_date"][:10] == DAY0.isoformat()]     # v3: FT-1V's and the doser's go later
    for r in day0:
        ch[r["channel"]] = ch.get(r["channel"], 0) + 1
    txt = ", ".join(f"{v} {k}" for k, v in sorted(ch.items(), key=lambda kv: -kv[1]))
    tl.caption("Day 0: the first orders go out", f"{len(day0)} boxes: {txt}; {len(BOXES) - len(day0)} ordered later")
    tl.wait(2.5)
    tl.overlay("gantt", str(ORD / "gantt.png"), tl.t, tl.t + 9.0)
    tl.caption("The mock schedule", "each vendor's own lead time and transit; which arrivals gate which stage")
    tl.wait(9.5)
    rows = [r for r in BOXES if r["arr"] <= stage_start(first)]
    tl.caption("Boxes arrive", f"{len(rows)} boxes by {day_txt(stage_start(first))}, when {first} can start")
    tl.shot(CAMS["staging"])
    s.arrivals(rows)
    tl.wait(1.0)
    _end(s)
    s.present_after = {r["n"] for r in rows}
    return s


def stage_chapter(num, key):
    i = ORDER.index(key)
    prev = ORDER[i - 1] if i else None
    t_in = stage_start(prev) if prev else stage_start(key)
    done = set(ORDER[:i])
    present = {r["n"] for r in BOXES if r["arr"] <= t_in and stage_first(r) not in done}
    s = Story(num, TITLES[key].split("  ")[0] + ": " + TITLES[key].split("  ")[1].split(":")[0], prev, key,
              boxes_present=present)
    tl = s.tl
    upto = max([int(r["n"]) for r in BOXES if r["arr"] <= t_in] or [0])
    s.spend(upto, [])
    s.cal(t_in if prev else stage_start(key), "")
    new = [r for r in BOXES if t_in < r["arr"] <= stage_start(key)]
    tl.shot(CAMS["staging"])
    t_shot = tl.t
    if new:
        tl.caption("More boxes arrive", f"{len(new)} by {day_txt(stage_start(key))}")
        s.arrivals(new)
    st = STAGES.get(key, {})
    s.cal(stage_start(key), f"{key} starts: waits on {st.get('start_waits_on', '')}")
    mine = [r for r in BOXES if stage_first(r) == key and r["arr"] <= stage_start(key)]
    if mine:
        s.unpack(mine)
    if tl.t - t_shot < MIN_SHOT:                  # #363 item 4: no shot shorter than video_qa's 4 s median run
        tl.wait(MIN_SHOT - (tl.t - t_shot))
    tl.shot(CAMS[STAGE_CAM[key]])
    tl.caption(f"{key}: parts go in", "each along a path checked every 2 mm against what is already there")
    s.speed("assembly time-lapse: parts carried at 3 m/s" + (f" (longer than {BIG_CARRY[s.num][0]:.0f} mm: "
            f"{BIG_CARRY[s.num][1] / 1000:.1f} m/s)" if s.num in BIG_CARRY else "") + ", set down at 90 mm/s")
    s.build_up()
    tl.overlay("adding", None)
    return s


def _milestone(s, key, line=""):
    st = STAGES.get(key, {})
    d = _date(st["milestone_date"]) if st.get("milestone_date") else stage_start(key)
    late = st.get("milestone_late", "")
    s.cal(d, f"late case {late}" if late else "")
    s.tl.caption(st.get("milestone", key), line or f"{day_txt(d)} (late case {late}); bought so far "
                                                    f"{st.get('bought_through_stage', '')}")
    s.tl.wait(3.5)


def ch1():
    s = stage_chapter(1, "S1")
    tl = s.tl
    tl.shot(CAMS["target"])
    s.speed("")
    tl.caption("Guide laser on the target", "the scanner's field checked at low power; the RTC4 drives the head")
    show_beam(tl, "S1", tl.t, tl.t + 6.0, "#ff3b30", 0.30)
    L = M.levels("S1")
    sq = []
    for k in range(4):
        a, b = k * math.pi / 2, (k + 1) * math.pi / 2
        sq.append((15 * math.cos(a), 15 * math.sin(a), 15 * math.cos(b), 15 * math.sin(b), 200.0))
    tt = SC.timeline(sq)
    draw_vectors(tl, sq, tt, tl.t + 1.0, 20.0, L["dz"] + 0.05, cold="#ff6b5e", hot="#ff2d20", name="guide")
    tl.wait(6.0)
    _milestone(s, "S1")
    _end(s)
    return s


def ch2():
    s = stage_chapter(2, "S2")
    tl = s.tl
    tl.shot(CAMS["box"])
    s.speed("")
    tl.caption("Full power into the dump", "400 W through the window into the water-cooled dump, the box interlocked")
    show_beam(tl, "S2", tl.t, tl.t + 5.0, "#ff8c1a", 0.35)
    tl.wait(5.5)
    _milestone(s, "S2")
    _end(s)
    return s


def ch3():
    s = stage_chapter(3, "FT-0")
    tl = s.tl
    prog = SC.program()
    tl.shot(CAMS["well"])
    tr = prog["tracks"]
    tt = SC.timeline(tr, prog.get("tracks_timing"))
    T = tt[-1][1]
    slow = max(1.0, 9.0 / max(T, 1e-6))
    tl.overlay("scan", f"process/out/{prog.get('tracks_file', '')} (the process programs): {len(tr)} tracks, RTC5 timing")
    tl.caption("Single tracks", f"{len(tr)} power-speed pairs on one 50 um layer: {T:.2f} s of lasing, shown "
                                f"{slow:.0f}x slower")
    s.speed(f"slow motion: 1/{slow:.0f}")
    show_beam(tl, "FT-0", tl.t, tl.t + T * slow + 0.5, "#ffb000", 0.10)
    draw_vectors(tl, tr, tt, tl.t + 0.3, slow, 0.05)
    tl.wait(T * slow + 2.0)
    s.speed("")
    _milestone(s, "FT-0")
    _end(s)
    return s


def _motor_frames(key):
    """motor_cable.py's meshes of the vibration motor's cable at N hopper positions (same triangles), or None."""
    try:
        import motor_cable as MC
    except ImportError:
        return None
    d = MC.load(key)
    if d is None and os.environ.get("FT_V2_ANYCACHE"):
        old = sorted(S.CACHE.glob(f"v2-motorcable-{key}-*.pkl"), key=lambda q: q.stat().st_mtime)
        d = pickle.loads(old[-1].read_bytes()) if old else None
    if d is None or not all(len(f["V"]) == len(d["frames"][0]["V"]) for f in d["frames"]):
        print(f"  ! no motor-cable frames for {key}: the cable rides with the hopper", flush=True)
        return None
    return d


def _parks(key):
    import ft_checks as FC
    state, bed = VARIANTS[key]
    t = FC.travel_needed(state, bed)
    return float(t["left_park"]), float(t["right_park"])


def ch4():
    s = stage_chapter(4, "FT-1")
    tl = s.tl
    prog = SC.program()
    cp = prog["coupons"]
    rec = [k for k in tl.actors if tl.actors[k].group == "recoater" and tl.actors[k].kind == "part"
           and (k in s.Bm.values())]
    pis = [k for k in tl.actors if tl.actors[k].group == "piston" and (k in s.Bm.values())]
    left, right = _parks("FT-1")
    hx0 = float(P["hx_default"])
    tl.shot(CAMS["well"])
    tl.overlay("scan", f"process/out/{cp['file']} (the process programs): layer 1, RTC5 timing")
    tl.caption("One layer: dose, spread, scan", "the vibrator runs 0.15 s, then the relay brakes it: 0.60 g, 2x a layer "
                                                "(it laid ~25x with the vibrator on all stroke)")
    s.speed("real time")
    tl.overlay("panel", ["pulse-and-brake (#355, ftctl):", "vibrator on 0.15 s at the stroke's start",
                         "relay brake: stops in 0.09 s, not 0.46", "Ø40: a shutter is still open"])
    Lr = right - left
    t_ret, f_ret = E.trapezoid(Lr, 40.0, 200.0)
    t_sp, f_sp = E.trapezoid(Lr, 10.0, 50.0)
    vec0 = cp["layer"](0)
    tt0 = SC.timeline(vec0, cp.get("timing"))
    t_scan = tt0[-1][1]
    a0 = tl.t + 0.5
    a_sp = a0 + t_ret + 0.5
    a_scan = a_sp + t_sp + 0.4
    t_end = a_scan + t_scan + 0.6

    def hx(t):
        if t < a0:
            return right - hx0
        if t < a_sp:
            return right - hx0 - f_ret(t - a0)
        if t < a_scan:
            return left - hx0 + f_sp(t - a_sp)
        return right - hx0
    # v2.1 (#363 item 2): the vibration motor's cable flexes (its rolling loop) instead of riding with the hopper
    cab = [k for k in rec if tl.actors[k].label.startswith("Vibration motor cable")]
    mc = _motor_frames("FT-1") if cab else None
    if mc is not None:
        xs = np.array([f["hx"] for f in mc["frames"]])
        Vs = [f["V"] for f in mc["frames"]]
        Vb = {k: tl.actors[k].V for k in cab}
        i0 = int(np.clip(np.searchsorted(xs, hx0), 1, len(xs) - 1))
        w0 = float(np.clip((hx0 - xs[i0 - 1]) / max(xs[i0] - xs[i0 - 1], 1e-9), 0.0, 1.0))
        V0 = Vs[i0 - 1] * (1.0 - w0) + Vs[i0] * w0
        dev = max(float(np.abs(V0 - Vb[k]).max()) if len(V0) == len(Vb[k]) else 1e9 for k in cab)
        print(f"  motor cable: {len(xs)} positions, {dev:.2f} mm from the drawn cable at hx {hx0:.1f}", flush=True)
        if dev > 2.0:
            mc = None
    if mc is not None:
        rec = [k for k in rec if k not in cab]

        def flex(st, t):
            if t < a0 - 1e-3:
                return
            if t >= t_end + 0.8:                  # the time-lapse (t1) puts the hopper back where the model draws it
                for k in cab:
                    st[k]["morph"] = ("as built", Vb[k])
                return
            x = hx0 + hx(min(t, t_end))
            i = int(np.clip(np.searchsorted(xs, x), 1, len(xs) - 1))
            w = float(np.clip((x - xs[i - 1]) / max(xs[i] - xs[i - 1], 1e-9), 0.0, 1.0))
            V = Vs[i - 1] * (1.0 - w) + Vs[i] * w
            for k in cab:
                st[k]["morph"] = (round(x, 1), V)
        tl.events.append((a0 - 1e-3, t_end + 0.8, flex))
    tl.stage(rec, lambda t: (hx(t), 0.0, 0.0), a0 - 1e-3, t_end)
    tl.stage(pis, lambda t: (0.0, 0.0, -LAYER if t >= a_sp - 0.3 else 0.0), a0, t_end)

    def bed(st, t):
        if a_sp <= t < a_scan:
            xb = left + f_sp(t - a_sp) - P["hopper"][0] / 2 - 2.0
            if xb > -20:
                V, F = disc(19.9, -LAYER, 0.0, x_max=min(xb, 20.0))
                st["_fx"]["fresh layer"] = dict(kind="mesh", data=(V, F), color="#9a9c9e", opacity=1.0, solid=False,
                                                key=f"fresh{xb:.1f}")
        elif t >= a_scan:
            V, F = disc(19.9, -LAYER, 0.0)
            st["_fx"]["fresh layer"] = dict(kind="mesh", data=(V, F), color="#9a9c9e", opacity=1.0, solid=False, key="fresh")
    tl.fx(bed, a_sp, t_end + 0.5)
    draw_vectors(tl, vec0, tt0, a_scan, 1.0, 0.05, keep=t_end + 0.5)
    tl.t = t_end + 0.5
    # the time-lapse
    tl.overlay("panel", None)
    n = int(cp["n_layers"])
    step = max(1, math.ceil(n / 300))
    tl.caption("Coupons growing", f"{n} layers of {LAYER * 1000:.0f} um, {n * LAYER:.0f} mm: one frame per {step} layers")
    s.speed(f"time-lapse: one frame per {step} layers")
    t1 = tl.t + 0.3
    T = math.ceil(n / step) / E.FPS
    bxs = cp["boxes"]

    def grow(st, t):
        if t < t1:
            return
        k = min(n, (int((t - t1) * E.FPS) + 1) * step)
        h = k * LAYER
        for a in pis:
            st[a]["stage"] = np.array([0.0, 0.0, -h])
        for a in rec:
            st[a]["stage"] = np.array([0.0, 0.0, 0.0])
        V, F = boxes_mesh(bxs, -h, 0.0)
        st["_fx"]["coupons"] = dict(kind="mesh", data=(V, F), color="#b9bec4", opacity=1.0, solid=True, key=f"c{k}")
        V, F = disc(19.9, -h, 0.0)
        st["_fx"]["powder bed"] = dict(kind="mesh", data=(V, F), color="#8b8d8f", opacity=0.35, solid=False, key=f"b{k}")
        vec = cp["layer"](k - 1)
        st["_fx"]["scan"] = fx_lines([((x0, y0, 0.05), (x1, y1, 0.05)) for (x0, y0, x1, y1, v) in vec], "#ffb000", 1.4)
        st["_fx"].pop("scan hot", None)
        st["_fx"].pop("fresh layer", None)
    tl.fx(grow, t1, t1 + T + 0.2)
    tl.wait(0.3 + T + 1.0)
    s.speed("")
    tl.overlay("scan", None)
    _milestone(s, "FT-1")
    _end(s)
    return s


def ch5():
    s = stage_chapter(5, "FT-1T3")
    tl = s.tl
    pis = [k for k in tl.actors if tl.actors[k].group == "piston" and (k in s.Bm.values())]
    T3 = M.T3
    cx, cy = T3["c"]
    bl = [(x0 + cx, y0 + cy, x1 + cx, y1 + cy) for (x0, x1, y0, y1) in T3["blanks"]]
    t3p = SC.program().get("t3")                # process/optics_t3.py's program for the three blanks
    n = t3p["n_layers"] if t3p else int(round(T3["blank_h"] / LAYER))
    step = max(1, math.ceil(n / 240))
    tl.shot(CAMS["wellt3"])
    if t3p:
        tl.overlay("scan", f"the T3 build program ({t3p['file']}, process/optics_t3.py): hatch 0.10 mm, turning 67 "
                           f"deg a layer, then each contour; every 4th hatch line drawn")
    else:
        tl.overlay("scan", "hatch drawn by the video (scan.py's generator: 0.1 mm, 67 deg a layer); no T3 program found")
    tl.caption("Three bars a build", f"three blanks of 104 x 13 mm, {T3['blank_h']:.0f} mm tall: {n} layers, one frame "
                                     f"per {step}")
    s.speed(f"time-lapse: one frame per {step} layers")
    t1 = tl.t + 0.3
    T = math.ceil(n / step) / E.FPS
    pl = T3["plate"]
    plate = [(cx - pl[0] / 2, cy - pl[1] / 2, cx + pl[0] / 2, cy + pl[1] / 2)]

    def grow(st, t):
        if t < t1:
            return
        k = min(n, (int((t - t1) * E.FPS) + 1) * step)
        h = k * LAYER
        for a in pis:
            st[a]["stage"] = np.array([0.0, 0.0, -h])
        V, F = boxes_mesh(bl, -h, 0.0)
        st["_fx"]["bars"] = dict(kind="mesh", data=(V, F), color="#b9bec4", opacity=1.0, solid=True, key=f"t{k}")
        V, F = boxes_mesh(plate, -h, 0.0)
        st["_fx"]["powder bed"] = dict(kind="mesh", data=(V, F), color="#8b8d8f", opacity=0.30, solid=False, key=f"p{k}")
        vec = []
        if t3p:                                 # layer k's vectors: the contours and every 4th hatch line
            seg = t3p["layer"](k - 1)
            vec = [v for i, v in enumerate(seg) if v[5] == 1 or i % 4 == 0]
        else:
            for b in bl:
                vec += SC._hatch_box(b[0] + 0.05, b[1] + 0.05, b[2] - 0.05, b[3] - 0.05, (67.0 * k) % 180.0, 0.4, 1250.0)
        st["_fx"]["scan"] = fx_lines([((x0, y0, 0.05), (x1, y1, 0.05)) for (x0, y0, x1, y1, *_) in vec], "#ffb000", 1.2)
    tl.fx(grow, t1, t1 + T + 0.2)
    tl.wait(0.3 + T + 1.0)
    s.speed("")
    tl.overlay("scan", None)
    _milestone(s, "FT-1T3")
    _end(s)
    return s


def ch6():
    """FT-1's upgrade (#354): the doser line on its bridge in place of the hopper. v3 (#364): bought as a dated later
    purchase (parts.csv M5, orders/mock_orders.py's LATER): ordered the second working day after FT-1T3's first bars (a
    bench day proves the line tube first); its box arrives on its own date and is unpacked, then the line goes in."""
    st = STAGES.get("FT-1T3", {})
    d = _date(st["milestone_date"]) if st.get("milestone_date") else stage_start("FT-1T3")
    later = [r for r in BOXES if "M5" in r["ids_l"]]
    present = {r["n"] for r in BOXES if r["arr"] <= stage_start("FT-1T3") and stage_first(r) not in set(ORDER[:5])}
    s = Story(6, "FT-1's upgrade: the doser bridge", "FT-1T3", "FT-1T3D", state_title=TITLES["FT-1T3D"],
              boxes_present=present)
    tl = s.tl
    upto = max([int(r["n"]) for r in BOXES if r["arr"] <= d and r not in later] or [0])
    s.spend(upto, [])
    s.cal(d, "FT-1's first bars; next, a bench day proves the doser's line tube")
    tl.shot(CAMS["staging"])
    t_shot = tl.t
    if later:
        r = later[0]
        tl.caption("FT-1's upgrade is ordered", f"the doser line on a fixed bridge (#354, parts.csv M5): {r['cost']}, "
                                                f"ordered {day_txt(_date(r['order_date']))}")
        tl.wait(1.5)
        s.cal(_date(r["order_date"]), "the doser line is ordered, after the bench day")
        tl.wait(1.0)
        s.arrivals(later)
        s.unpack(later)
    if tl.t - t_shot < MIN_SHOT:
        tl.wait(MIN_SHOT - (tl.t - t_shot))
    tl.shot(CAMS["wellt3"])
    tl.caption("FT-1's upgrade: the doser line", "#354: a doser on a fixed bridge lays a weighed line; ~$1,000")
    s.speed("assembly time-lapse: parts carried at 3 m/s, set down at 90 mm/s")
    s.build_up()
    tl.overlay("adding", None)
    tl.overlay("panel", ["#354's recommendation for FT-1:", "a doser line on a fixed bridge, ~$1,000,",
                         "bought once a bench day proves it;", "the pulsed, braked hopper (#355) stays",
                         "for the first builds"])
    tl.wait(3.0)
    tl.overlay("panel", None)
    s.speed("")
    _end(s)
    return s


def ch7():
    s = stage_chapter(7, "FT-1V")
    tl = s.tl
    tl.shot(CAMS["cube"])
    tl.caption("Pump-purge", "pump the cube down, back-fill argon, repeat: below 100 ppm O2 before the first layer")
    tl.wait(3.0)
    _milestone(s, "FT-1V")
    _end(s)
    return s


CARRY = ("Fiber laser source", "Process fiber", "Collimator", "galvo scan head", "f-theta lens", "Scan + laser controller",
         "Trace O2 analyzer", "O2 sample line", "Safety relay", "E-stop", "Key switch", "Emission indicator",
         "Guard-locking door switch", "Stack light", "Layer camera", "Supervisor", "Chiller")
FULL_SHIFT = np.array([1950.0, 250.0, 0.0], np.float32)


def ch8():
    fm = full_machine()
    zmin = min(float(d["V"][:, 2].min()) for d in fm.values())
    shift = FULL_SHIFT + np.array([0.0, 0.0, S.floor_z() - zmin], np.float32)
    extra = {}
    for n, d in fm.items():
        k = f"F|{n}"
        extra[k] = E.Actor(k, d["V"] + shift, d["F"], d["color"], d["opacity"], "", label=f"Full machine: {n}")
    s = Story(8, "The step to the full machine (PR 266)", "FT-1V", "FT-1V", state_title=TITLES["FULL"],
              extra_actors=extra)
    tl = s.tl
    end_ft = _date(STAGES["FT-1V"]["finish"]) if STAGES.get("FT-1V", {}).get("finish") else stage_start("FT-1V")
    s.spend(len(BOXES), [])
    s.cal(end_ft, "FT-1V done; PR 266's machine next")
    tl.shot(CAMS["full"])
    fk = [k for k in extra if k.startswith("F|")]
    tl.caption("PR 266's machine beside FT-1V", "a sealed chamber, a servo build module, a ball-screw recoater, a gas loop")
    tl.overlay("panel", ["Carries over from FT-1:", "laser chain: IPG 400 W, hurrySCAN 25, RTC4, f-theta lens",
                         "O2 analyzers, heater control", "safety relay, interlocks, e-stop, stack light", "stages, monitoring set"])
    # it comes in on a checked path, as a group, from the right
    way, why = s._plan(fk, ["right", "back", "down"])
    if way is None:
        s._fade(fk, why=why)
        tl.t += 0.8
    else:
        tl.insert(fk, way=way, verb="the full machine", label=[("PR 266's machine (lpbf_model.py)", "")], seat_v=300.0)
    tl.wait(1.0)
    carry = [k for k in fk if any(c.lower() in k.lower() for c in CARRY)]
    t0 = tl.t
    for k in carry:
        tl.paint(k, "#f0a63a", t0)
    tl.caption("What carries over (orange)", f"{len(carry)} of its {len(fk)} parts are jobs FT-1's parts already do")
    tl.wait(5.0)
    tl.overlay("panel", ["New for the full machine:", "welded 6.2 L chamber, lid and door seals", "Z servo, Ø53 piston, wear ring",
                         "ball-screw recoater, roller doser", "gas loop: blower, HEPA, pump-purge to 1-10 ppm",
                         "laser guard enclosure, controls box"])
    tl.caption("What is new", "the chamber, the build module, the recoater and doser, the gas loop, the guard")
    tl.drift(CAMS["full2"], 8.0)
    tl.wait(8.0)
    w0 = end_ft + dt.timedelta(weeks=10)
    w1 = end_ft + dt.timedelta(weeks=11.5)
    tl.overlay("panel", ["Its schedule (PR 266, robot-build/lead-times.md):", "used laser chain: assembled ~10-11.5 weeks",
                         "new laser: 12-15 weeks to arrive, 13-16 weeks", "287 shop hours; outside honing 3-6 weeks",
                         "two safety switches: 19-27 weeks unless swapped"])
    s.cal(w0, f"if its fabrication starts when FT-1V is done: assembled {day_txt(w0)} to {day_txt(w1)}")
    tl.caption("Its schedule", f"fabrication sets the date: about 10-11.5 weeks, so {w0:%b %d}-{w1:%b %d, %Y}")
    tl.wait(6.0)
    tl.overlay("panel", None)
    _end(s)
    return s


def ch9():
    s = Story(9, "Milestones and spend", "FT-1V", "FT-1V", state_title="Summary: the mock schedule")
    tl = s.tl
    s.spend(len(BOXES), [])
    tl.shot(CAMS["room"])
    rows = []
    for k in ORDER:
        st = STAGES.get(k, {})
        if st:
            rows.append((st["milestone"], st["milestone_date"], st["milestone_late"], st["bought_through_stage"]))
    tl.overlay("summary", dict(rows=rows, day0=DAY0.isoformat()))
    tl.caption("Milestones and spend", f"from the order day, {day_txt(DAY0)}; prices to the nearest $500")
    tl.wait(12.0)
    _end(s)
    return s


CHAPTERS = {0: ch0, 1: ch1, 2: ch2, 3: ch3, 4: ch4, 5: ch5, 6: ch6, 7: ch7, 8: ch8, 9: ch9}


def build(n):
    return CHAPTERS[n]()

def _same(a, b):
    return len(a["F"]) == len(b["F"]) and np.allclose(a["V"].min(0), b["V"].min(0), atol=0.01) and \
        np.allclose(a["V"].max(0), b["V"].max(0), atol=0.01)
