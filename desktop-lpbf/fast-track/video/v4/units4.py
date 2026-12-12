"""Version 4 of the fast-track progression video (#363): the model's parts as the pieces a person handles.

ft_model.build() draws many physical pieces as one compound: "T-slot base and support rails" is ten extrusions,
"Bracket screws, M6 button heads" is 52 screws, a valve is a body, a bonnet and a coil. For an assembly that is shown
piece by piece, each state is regrouped here into **units**:

  * a compound whose solids are separate items (extrusions, brackets, screws, T-nuts, washers, terminal blocks,
    standoffs, gussets) is split, one unit a solid, or one a cluster of touching solids when the name gives a count
    ("hinges (2)") smaller than the number of solids;
  * a bought device drawn in components ("...: body", "...: bonnet", "... [screws]") stays together as one **device**;
  * each unit is classified: fastener (screw, bolt, nut, T-nut, washer, rivet), line (cable, hose, fiber, lead: laid
    segment by segment along its route), member (T-slot extrusion), context (the bench top, keep-outs: not drawn), or
    part. A fastener gets its axis and head end from its own vertices.

    load(key) -> dict(units=[...], devices={...}) for S1, S2, FT-0, FT-1, FT-1T3, FT-1T3D, FT-1V (cached under
    $FT_VIDEO/cache by a hash of every .py under cad/).
"""
from __future__ import annotations

import hashlib
import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np

os.environ["FT_MODEL_REV"] = ""
os.environ.setdefault("FT_VIDEO", "/tmp/ft-video4")
HERE = Path(__file__).resolve().parent
VID = HERE.parent
FT = VID.parent
CAD = FT / "cad"
for d in (CAD, FT, FT.parent / "cad"):
    sys.path.insert(0, str(d))
SCRATCH = Path(os.environ["FT_VIDEO"])
CACHE = SCRATCH / "cache"
TOL, ANG = 0.3, 0.4                   # tessellation (mm, rad): a little coarser than the checks' 0.25 / 0.3

VARIANTS = {"S1": ("S1", None, False), "S2": ("S2", None, False), "FT-0": ("FT-0", None, False),
            "FT-1": ("FT-1", "d40", False), "FT-1T3": ("FT-1", "t3", False), "FT-1T3D": ("FT-1", "t3", True),
            "FT-1V": ("FT-1V", None, False)}
ORDER = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]

FASTENER_RE = re.compile(r"(?i)(\bscrews?\b|\bbolts?\b|t-nuts?|\bnuts?\b|\bwashers?\b|\brivets?\b|\bSHCS\b|button heads?|"
                         r"flat heads?|wood screws)")
NOT_FASTENER_RE = re.compile(r"(?i)\[[^\]]*(screws|jackscrews|studs|nuts)[^\]]*\]|thumbscrews|panel studs|collar studs|"
                             r"lead screw|leadscrew|ground stud|spring screws|\bfeet\b.*\bscrews\b")
SPLIT_RE = re.compile(r"(?i)\b(rails?|uprights?|braces|pivots|brackets|feet|standoffs|gussets|tie bars|foot plates|"
                      r"clamp cups|loop clamps|halves|ties|members|posts|clamps)\b")
LINE_RE = re.compile(r"(?i)\b(cable|cables|hose|hoses|fiber|cord|leads?|pigtail|wires?|water lines?|harness)\b")
CONTEXT_RE = re.compile(r"(?i)^(keep-out|bench top\b)")
MEMBER_RE = re.compile(r"(?i)^(T-slot|Gantry uprights|Gantry cross-beam|Gantry braces|Gantry knee braces|Gantry portal|"
                       r"Cabinet stand: two|Fiber supports: 80/20 30-3030)")
COUNT_RE = re.compile(r"\((\d+)\)|\bx (\d+)\b|\((\d+), ")


def model_sig():
    h = hashlib.blake2b(digest_size=6)
    for p in sorted(CAD.rglob("*.py")):
        if "__pycache__" not in p.parts and p.name != "ft_checks.py":
            h.update(p.read_bytes())
    for p in sorted((FT.parent / "cad").glob("*.py")):
        h.update(p.read_bytes())
    return h.hexdigest()


def tess(shape):
    vs, ts = shape.tessellate(TOL, ANG)
    if not ts:
        return None
    V = np.array([(v.x, v.y, v.z) for v in vs], np.float32)
    F = np.array(ts, np.int32).reshape(-1, 3)
    return V, F


def device_key(name):
    """A bought device drawn in components keeps one key: 'X [body]', 'X: bonnet' and 'X: o ring' -> 'X'."""
    k = re.sub(r"\s*\[[^\]]*\]$", "", name)
    for _ in range(2):
        m = re.match(r"^(.*?)\s*:\s*([a-z0-9][a-z0-9 ,\-]{0,30})$", k)     # a short lowercase suffix: a component
        if m and len(m.group(2).split()) <= 3:
            k = m.group(1)
    return k


def kind_of(name, sub, nsol):
    if CONTEXT_RE.search(name) or sub == "keepout":
        return "context"
    if FASTENER_RE.search(name) and not NOT_FASTENER_RE.search(name):
        return "fastener"
    if LINE_RE.search(name) and not re.search(r"(?i)plug|gland|clamp|support|reel|bracket|terminal|socket|"
                                              r"bend restrictor|strain relief|collimator|tees?\b|flowmeter|duct", name):
        return "line"
    if MEMBER_RE.search(name):
        return "member"
    return "part"


def _count(name):
    m = COUNT_RE.search(name)
    if not m:
        return 0
    return int(next(g for g in m.groups() if g))


def _clusters(boxes, gap=0.8):
    """Group solids whose boxes touch (union-find)."""
    n = len(boxes)
    par = list(range(n))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            a, b = boxes[i], boxes[j]
            if np.all(a[0] - gap <= b[1]) and np.all(b[0] - gap <= a[1]):
                par[f(i)] = f(j)
    out = {}
    for i in range(n):
        out.setdefault(f(i), []).append(i)
    return list(out.values())


def fastener_axis(V, kind_name):
    """(axis unit vector pointing from the tip to the head, head point, length) of a fastener's vertices."""
    c = V.mean(0)
    X = V - c
    w, U = np.linalg.eigh(np.cov(X.T))
    nutlike = re.search(r"(?i)nut|washer", kind_name) and not re.search(r"(?i)screw|bolt", kind_name)
    a = U[:, 0] if nutlike else U[:, 2]                 # nuts and washers: the thin direction; screws: the long one
    t = X @ a
    lo, hi = t.min(), t.max()
    L = hi - lo
    if L <= 1e-6:
        return a, c, 0.0
    r = np.linalg.norm(X - np.outer(t, a), axis=1)
    top = np.percentile(r[t > hi - 0.15 * L], 95) if np.any(t > hi - 0.15 * L) else 0   # the head's rim, not its socket
    bot = np.percentile(r[t < lo + 0.15 * L], 95) if np.any(t < lo + 0.15 * L) else 0
    if bot > top:
        a = -a
        t = -t
        lo, hi = -hi, -lo
    head = c + a * hi
    return a.astype(float), head.astype(float), float(L)


def _unit(name, piece, V, F, p, kind, dev, idx):
    lo, hi = V.min(0), V.max(0)
    u = dict(name=name, piece=piece, device=dev, pid=p.pid or "", sub=p.sub or "", group=p.group or "", color=p.color,
             opacity=float(p.opacity), kind=kind, V=V, F=F, lo=lo.astype(float), hi=hi.astype(float),
             c=((lo + hi) / 2).astype(float), part=p.name, idx=idx)
    if kind == "fastener":
        ax, head, L = fastener_axis(V, p.name)
        u.update(axis=ax, head=head, flen=L)
    return u


def build_units(key):
    import ft_model as M
    state, bed, doser = VARIANTS[key]
    parts = M.build(state, bed=bed, **({"doser": True} if doser else {}))
    units = []
    seen = {}
    for p in parts:
        kind0 = kind_of(p.name, p.sub or "", 1)
        if kind0 == "context" and not p.name.startswith("Bench top"):
            continue
        try:
            sols = p.shape.Solids()
        except Exception:
            sols = []
        n = len(sols)
        cnt = _count(p.name)
        split = (n > 1 and (kind0 in ("fastener", "member") or SPLIT_RE.search(p.name)) and kind0 != "line"
                 and not re.search(r"(?i)^(PC with|IPG|hurrySCAN input-mirror mount)", p.name))
        groups = None
        if split:
            if cnt and 1 < cnt < n and kind0 != "member":
                bxs = []
                for s in sols:
                    bb = s.BoundingBox()
                    bxs.append((np.array([bb.xmin, bb.ymin, bb.zmin]), np.array([bb.xmax, bb.ymax, bb.zmax])))
                cl = _clusters(bxs)
                groups = cl if len(cl) == cnt else [list(range(n))]
                if len(cl) != cnt and kind0 == "fastener":
                    groups = [[i] for i in range(n)]
            else:
                groups = [[i] for i in range(n)]
        base = p.name
        k = seen.get(base, 0) + 1
        seen[base] = k
        pname = base if k == 1 else f"{base} #{k}"
        dev = device_key(pname)
        if groups and len(groups) > 1:
            for gi, g in enumerate(groups):
                Vs, Fs, off = [], [], 0
                for i in g:
                    m = tess(sols[i])
                    if m is None:
                        continue
                    Vs.append(m[0])
                    Fs.append(m[1] + off)
                    off += len(m[0])
                if not Vs:
                    continue
                V, F = np.concatenate(Vs), np.concatenate(Fs)
                kind = kind0
                if kind0 == "fastener" and re.search(r"(?i)t-nuts?", p.name) and not re.search(r"(?i)screw", p.name):
                    kind = "fastener"
                units.append(_unit(f"{pname} [{gi + 1}/{len(groups)}]", gi, V, F, p, kind, f"{dev} [{gi + 1}]", len(units)))
        else:
            m = tess(p.shape)
            if m is None:
                continue
            units.append(_unit(pname, 0, m[0], m[1], p, kind0, dev, len(units)))
    # fastener sub-kinds and per-solid axes for mixed compounds (screws with washers and T-nuts)
    for u in units:
        if u["kind"] != "fastener":
            continue
        ext = u["hi"] - u["lo"]
        e = np.sort(ext)
        screwy = re.search(r"(?i)screw|bolt|button head|flat head|SHCS", u["part"])
        u["fkind"] = ("washer" if e[0] < 2.2 and e[2] > 3 * e[0] and e[1] > 0.8 * e[2]
                      else "tnut" if re.search(r"(?i)t-nut", u["part"]) and not screwy
                      else "screw" if screwy
                      else "nut")
        if u["fkind"] in ("nut", "washer", "tnut"):
            ax, head, L = fastener_axis(u["V"], "nut")
            u.update(axis=ax, head=head, flen=L)
    return units


def load(key):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"units4-{key}-{model_sig()}.pkl"
    if path.exists():
        units = pickle.loads(path.read_bytes())
    else:
        units = build_units(key)
        tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
        tmp.write_bytes(pickle.dumps(units, protocol=4))
        os.replace(tmp, path)
    for u in units:                                   # device keys follow device_key() as it is now
        m = re.search(r" \[(\d+)/(\d+)\]$", u["name"])
        u["device"] = f"{device_key(u['part'])} [{m.group(1)}]" if m else device_key(u["name"])
        if u["kind"] == "fastener":                   # axes follow fastener_axis() as it is now
            ax, head, L = fastener_axis(u["V"], "nut" if u.get("fkind") in ("nut", "washer", "tnut") else u["part"])
            u.update(axis=ax, head=head, flen=L)
    return units
    units = build_units(key)
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
    tmp.write_bytes(pickle.dumps(units, protocol=4))
    os.replace(tmp, path)
    return units


def same_place(a, b, tol=0.6):
    return (np.abs(a["lo"] - b["lo"]).max() < tol and np.abs(a["hi"] - b["hi"]).max() < tol
            and len(a["F"]) == len(b["F"]))


def diff(prev, cur):
    """(kept, moved, new, gone): kept and moved are (prev_unit, cur_unit) pairs matched by name."""
    pm = {u["name"]: u for u in prev}
    cm = {u["name"]: u for u in cur}
    kept, moved, new = [], [], []
    for n, u in cm.items():
        if n in pm:
            (kept if same_place(pm[n], u) else moved).append((pm[n], u))
        else:
            new.append(u)
    gone = [u for n, u in pm.items() if n not in cm]
    return kept, moved, new, gone


if __name__ == "__main__":
    import collections
    import time
    for key in sys.argv[1:] or ORDER:
        t = time.time()
        us = load(key)
        kc = collections.Counter(u["kind"] for u in us)
        fk = collections.Counter(u.get("fkind") for u in us if u["kind"] == "fastener")
        nt = sum(len(u["F"]) for u in us)
        print(f"{key}: {len(us)} units, {len({u['device'] for u in us})} devices, {nt / 1e6:.2f} M triangles, "
              f"{dict(kc)}, fasteners {dict(fk)}, {time.time() - t:.0f} s", flush=True)
