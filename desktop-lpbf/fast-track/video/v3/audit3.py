"""v3 (#364): audit.py for the frames of v3/render3.py (FT_VIDEO, default /tmp/ft-video3), writing v3/out/audit.json.
Besides the round-1 list, a pair the model draws overlapping at rest (story3.JWorld: a screw in its tapped hole, a cable
end in its gland) may overlap as deep as it does at rest and no deeper; the pairs and depths are the ones story3 recorded
while planning (/tmp/ft-video3/v2-joints.json), and the report counts how often each was used.

Audit of every drawn frame of the fast-track video for interpenetration (the method of PR 266's scene_audit.py).

render.py records, for every image it draws, each actor's drawn state (shown or not, translation, per-axis scale, the
fiber's blended vertices) and the solid effects (the coupons). This replays the recording and checks everything that moves
against everything drawn that is solid and at least 30 % opaque in the model (OPAQUE; a part faded for a cutaway view still
counts): python-fcl BVH collision on the drawn triangles, the mover shrunk 0.3 mm, the translational penetration depth
over 26 directions on the 1.5 mm ladder, containment by winding numbers (collide.py). A pair deeper than 1.5 mm is a
violation unless it is on the short ALLOWED list below. A pair whose relative pose never changes in the chapter is how the
model is drawn (the CAD's own overlap) and is listed apart as "rigid".

    /tmp/tools/capmem 2 /tmp/venv/bin/python desktop-lpbf/fast-track/video/audit.py 1 2 3     # -> video/out/audit.json
"""
from __future__ import annotations

import json
import pickle
import re
import sys
import time
from pathlib import Path

import numpy as np

import os  # noqa: E402

os.environ.setdefault("FT_VIDEO", "/tmp/ft-video3")
os.environ["FT_MODEL_REV"] = ""
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import collide as C  # noqa: E402
import scene as S  # noqa: E402

FR = S.SCRATCH / "frames"
OUT = HERE / "out"
OPAQUE = 0.3

# (label pattern a, label pattern b, depth it may reach (mm) or None for any, reason)
ALLOWED = [
    (r"^KF-25 pump hose", r"^KF-25 ports", 6.0,
     "the hose's clamp end is drawn over its KF-25 port's flange (the model's hose ends in the flange)"),
    (r"^KF-25 pump hose", r"^Rotary-vane pump", 15.0,
     "the hose's other end is drawn down into the pump's inlet on its top face"),
    (r"^Process fib(er|re)", r"^IPG YLR-400", 3.5,
     "the fiber's laser end starts 3 mm inside the laser envelope's top face, where the fiber leaves the laser (the model)"),
]


_J = None


def joints():
    global _J
    if _J is None:
        _J = {}
        js = []
        for p in sorted(S.SCRATCH.glob("v2-joints*.json")):
            js += json.loads(p.read_text())
        for j in js:
            dep = C.DEEP if j["depth_mm"] == "contained" else float(j["depth_mm"])
            k = frozenset((j["a"], j["b"]))
            # the planner allowed d + 2 + 0.15 d (its depth ladder is coarser than this audit's); the same margin here
            _J[k] = max(_J.get(k, 0.0), dep + 2.0 + 0.15 * dep if dep < C.DEEP else dep + 0.01)
    return _J


def allowed(la, lb):
    lim = joints().get(frozenset((la, lb)))
    if lim is not None:
        return lim, "drawn overlapping in the model at rest (a joint): allowed to that depth, no deeper"
    for pa, pb, lim, why in ALLOWED:
        if (re.search(pa, la) and re.search(pb, lb)) or (re.search(pa, lb) and re.search(pb, la)):
            return lim, why
    return None


def stream(path):
    with open(path, "rb") as f:
        while True:
            try:
                yield pickle.load(f)
            except EOFError:
                return


def placed(meshes, name, st, cache, latest):
    """(Geom, translation, geometry key) of an actor as drawn: its mesh (or blended mesh), scaled about its own z0,
    translated. A blended (fiber) or scaled (lift column) mesh changes from frame to frame, so only the newest one per actor
    is kept (keeping them all ran a 2 GB cap out on chapter 2); the key, not id(), identifies the geometry in the depth
    cache."""
    m = meshes[name]
    sc = st.get("scale")
    scaled = sc is not None and not np.allclose(sc[:3], 1.0)
    key = (name, st.get("morph"), tuple(sc) if scaled else None)
    g = cache.get(key)
    if g is None:
        old = latest.get(name)
        if old is not None and old != key and (old[1] is not None or old[2] is not None):
            cache.pop(old, None)
        base = (name, st.get("morph"), None)
        g0 = cache.get(base)
        if g0 is None:
            V = st["V"] if st.get("V") is not None else m["V"]
            g0 = C.Geom(V, m["F"])
            if not scaled:
                cache[base] = g0
        g = cache[key] = g0.scaled(tuple(sc[:3])) if scaled else g0
        latest[name] = key
    off = np.asarray(st["off"], float)
    if scaled:
        off = off + np.array([0.0, 0.0, sc[3] * (1.0 - sc[2])])
    return g, off, key


def run(ch):
    d = FR / f"ch{ch}"
    meshes = pickle.load(open(d / "meshes.pkl", "rb"))
    t0 = time.time()
    # pass 1: who moves
    seen = {}
    for rec in stream(d / "audit.pkl"):
        for name, st in rec["changed"].items():
            k = (tuple(st["off"]), st["scale"], st["morph"])
            seen.setdefault(name, set()).add(k if st["vis"] else ("hidden",))
    movers = {n for n, s in seen.items() if len(s) > 1 and meshes[n]["kind"] in ("part",)}
    solid = {n for n, m in meshes.items() if m["solid"] and m["opacity"] >= OPAQUE}
    cur = {}
    fx = {}
    cache, gcache, latest = {}, {}, {}
    viol, rigid_rel, allow_hits = {}, {}, {}
    built = {}

    def as_built(name):
        """Drawn with the model's own vertices: not a cable mid-lay or mid-flex (no translation, but not at rest)."""
        st = cur.get(name)
        if st is None or st.get("V") is None:
            return True
        k = (name, st.get("morph"))
        if k not in built:
            V0 = np.asarray(meshes[name]["V"])
            V1 = np.asarray(st["V"])
            built[k] = V1.shape == V0.shape and bool(np.allclose(V1, V0, atol=0.01))
        return built[k]
    frames = 0
    for rec in stream(d / "audit.pkl"):
        frames += 1
        n = rec["n"]
        for name, st in rec["changed"].items():
            cur[name] = st
        for fname, (key, data, op) in rec["fx"].items():
            if data is not None:
                fx[fname] = (key, C.Geom(data[0], data[1]))
            elif fname not in fx:
                continue
        live = {}
        for name, st in cur.items():
            if st["vis"] and name in solid:
                live[name] = placed(meshes, name, st, gcache, latest)
        for fname in rec["fx"]:
            if fname in fx:
                live["fx:" + fname] = (fx[fname][1], np.zeros(3), ("fx", fname, fx[fname][0]))
        names = list(live)
        lo = np.array([live[k][0].lo + live[k][1] for k in names])
        hi = np.array([live[k][0].hi + live[k][1] for k in names])
        mv = [i for i, k in enumerate(names) if k in movers or k.startswith("fx:")]
        done = set()
        for i in mv:
            ov = np.all((lo[i] <= hi) & (lo <= hi[i]), axis=1)
            ov[i] = False
            for j in np.nonzero(ov)[0]:
                a, b = names[i], names[j]
                pair = (a, b) if a < b else (b, a)
                if pair in done:
                    continue
                done.add(pair)
                ga, ta, ka = live[a]
                gb, tb, kb = live[b]
                rel = tuple(np.round(tb - ta, 2))
                sig = (ka, kb, rel)
                dep = cache.get(sig)
                if dep is None:
                    dep = cache[sig] = C.depth(ga, ta, gb, tb)
                la = meshes[a]["label"] if a in meshes else a
                lb = meshes[b]["label"] if b in meshes else b
                al = allowed(la, lb)
                lim = al[0] if al else C.DEPTH_MM
                if dep > 0 and al:
                    h = allow_hits.setdefault(al[1], dict(pairs=set(), frames=0, worst=0.0))
                    h["pairs"].add(f"{la} / {lb}")
                    h["frames"] += 1
                    h["worst"] = max(h["worst"], dep)
                if dep > lim:
                    v = viol.setdefault(pair, dict(worst=0.0, frame=n, frames=[], labels=(la, lb), lim=lim, moving=0))
                    # both drawn at their places in the model (a part fading in, or the frame it seats): the model's
                    # own overlap, not a part passing through another on its way. v2.1: and as built; a line mid-lay
                    # has no translation, but its growing end is not where the model has it
                    v["moving"] += int(not (np.allclose(ta, 0.0, atol=0.01) and np.allclose(tb, 0.0, atol=0.01)
                                            and as_built(a) and as_built(b)))
                    v["frames"].append(n)
                    if dep > v["worst"]:
                        v["worst"], v["frame"] = dep, n
                    rigid_rel.setdefault(pair, set()).add(rel)
    rows, rigid, rest = [], [], []
    for pair, v in sorted(viol.items(), key=lambda kv: -kv[1]["worst"]):
        r = dict(a=v["labels"][0], b=v["labels"][1], worst_mm=round(v["worst"], 1) if v["worst"] < C.DEEP else ">100",
                 worst_frame=v["frame"], frames=len(v["frames"]), first=v["frames"][0], last=v["frames"][-1],
                 frames_moving=v["moving"])
        if v["moving"] == 0:
            rest.append(r)
        else:
            (rigid if len(rigid_rel[pair]) == 1 and _both_move_together(pair, seen) else rows).append(r)
    out = dict(chapter=ch, frames_checked=frames, movers=len(movers), threshold_mm=C.DEPTH_MM, opaque_min=OPAQUE,
               violations=len(rows), worst_mm=rows[0]["worst_mm"] if rows else 0.0, pairs=rows[:60], rigid_pairs=rigid[:40],
               at_rest_overlaps=rest[:60],
               allowed=[dict(reason=k, pairs=sorted(h["pairs"])[:6], pair_frames=h["frames"], worst_mm=round(h["worst"], 1))
                        for k, h in allow_hits.items()],
               seconds=round(time.time() - t0, 1))
    vis = FR / f"ch{ch}" / "visibility.json"            # v3: the skill's visible fractions, per step (direct3.py)
    if vis.exists():
        v_ = json.loads(vis.read_text())
        out["visibility"] = v_["summary"]
        out["visibility_failing"] = [dict(t0=r["t0"], what=r["what"], active=r["active"][:70], active_min=r["active_min"],
                                          feature_min=r["feature_min"], alone_px=r["alone_px"],
                                          camera_moved=bool(r["camera_moved"]))
                                     for r in v_["steps"] if not r["ok"]][:80]
    print(f"ch{ch}: {frames} drawn frames, {len(movers)} movers, {len(rows)} violating pairs "
          f"(worst {out['worst_mm']}), {len(rigid)} rigid, {len(rest)} at rest, {out['seconds']} s", flush=True)
    for tag, lst in (("", rows), ("at rest ", rest)):
        for r in lst[:12]:
            print(f"   {tag}{r['worst_mm']!s:>6} mm  {r['a'][:45]}  x  {r['b'][:45]}  frames {r['frames']} "
                  f"({r['first']}-{r['last']}), moving in {r['frames_moving']}", flush=True)
    return out


def _both_move_together(pair, seen):
    """Both actors of a pair have the same history of drawn states (they move as one group)."""
    a, b = pair
    return seen.get(a) is not None and seen.get(a) == seen.get(b)


if __name__ == "__main__":
    chs = [int(x) for x in sys.argv[1:]] or [int(p.name[2:]) for p in sorted(FR.glob("ch*")) if (p / "audit.pkl").exists()]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "audit.json"
    for c in chs:                      # one chapter at a time, re-reading the file, so two runs can share it
        if (FR / f"ch{c}" / "audit.pkl").exists():
            r = run(c)
            res = json.loads(path.read_text()) if path.exists() else {}
            res[f"ch{c}"] = r
            path.write_text(json.dumps(res, indent=1, default=str) + "\n")
