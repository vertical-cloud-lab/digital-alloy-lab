"""Interference checks on the cached model (run cad/build.py first).

    python cad/interference.py          # a few minutes on 4 cores; writes out/interference.json, .md

1. Static: every pair of parts whose bounding boxes come within 10 mm is intersected exactly (OpenCascade
   BRepAlgoAPI_Common). Overlap > 0.5 mm^3 = interference. The gap between non-overlapping parts is measured
   on the tessellated surfaces (0.08 mm chordal tolerance, both directions, vertices and face centres):
   gap < 0.15 mm = contact (mating faces, sliding fits, threads drawn at major diameter); < 2 mm = tight.
2. Install paths: each part with explode > 0 travels from its exploded start to its installed position along
   its `insert` direction in steps of at most 10 mm (and half the part's own length along that direction).
   At every step its mesh is intersected with the meshes of everything already installed (manifold3d), and
   any overlap over 5 mm^3 is re-checked exactly with OpenCascade, so coincident sliding faces don't count.
   Parts of one step that share a direction and distance move together as a module.
3. LOX-loaded (cold) state: closed-form thermal contraction of the LOX-wetted parts and what absorbs it.
"""

from __future__ import annotations

import itertools
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cadquery as cq
import manifold3d as mf
import numpy as np
import trimesh
from cadquery import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

CACHE = P.OUT / "cache"
TOL_VOL, CONTACT, TIGHT, NEAR, MESH_VOL = 0.5, 0.15, 2.0, 10.0, 5.0
SH: dict = {}
TM: dict = {}
MF: dict = {}


def _init(keys):
    for k in keys:
        SH[k] = cq.Shape.importBrep(str(CACHE / f"{k}.brep"))
        m = trimesh.load(str(CACHE / f"{k}.stl"), force="mesh", process=True)
        TM[k] = m
        try:
            man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                                      tri_verts=np.asarray(m.faces, np.uint32)))
            MF[k] = man if man.status() == mf.Error.NoError and not man.is_empty() else None
        except Exception:  # noqa: BLE001
            MF[k] = None


def _bb_overlap(a, b, pad=0.0):
    return all(a[i] - pad <= b[i + 3] and b[i] - pad <= a[i + 3] for i in range(3))


def _common_vol(a, b):
    try:
        return max(a.intersect(b).Volume(), 0.0)
    except Exception:  # noqa: BLE001
        return float("nan")


def _in_box(m, box):
    lo, hi = np.array(box[:3]), np.array(box[3:])
    c = m.triangles_center
    f = np.where(np.all((c >= lo) & (c <= hi), axis=1))[0]
    return m.submesh([f], append=True) if len(f) else None


def _cloud(m, n=20000):
    pts, _ = trimesh.sample.sample_surface(m, n, seed=0)
    return np.vstack([pts, m.vertices])


def _gap(a, b):
    """Minimum distance between two tessellated surfaces: point clouds pick the 300 closest candidates in each
    direction, then exact point-to-triangle distances refine them."""
    from scipy.spatial import cKDTree
    A, B = TM[a], TM[b]
    ba, bb = np.r_[A.bounds[0], A.bounds[1]], np.r_[B.bounds[0], B.bounds[1]]
    box = np.r_[np.maximum(ba[:3], bb[:3]) - NEAR, np.minimum(ba[3:], bb[3:]) + NEAR]
    sa, sb = _in_box(A, box), _in_box(B, box)
    if sa is None or sb is None:
        return math.inf
    ca, cb = _cloud(sa), _cloud(sb)
    best = math.inf
    for src, dst_mesh, dst_cloud in ((ca, sb, cb), (cb, sa, ca)):
        d, _ = cKDTree(dst_cloud).query(src, k=1)
        idx = np.argsort(d)[:300]
        _, dd, _ = trimesh.proximity.closest_point(dst_mesh, src[idx])
        best = min(best, float(dd.min()))
    return best


def _pair(args):
    a, b = args
    t = time.time()
    vol = _common_vol(SH[a], SH[b])
    gap = 0.0 if vol > TOL_VOL else _gap(a, b)
    return a, b, vol, gap, time.time() - t


def _sweep(args):
    key, static, insert, explode, extent = args
    u = np.array(insert, float)
    u /= np.linalg.norm(u)
    step = max(min(10.0, extent / 2.0), 1.0)
    offs = list(np.arange(explode, 0.0, -step)) + [0.5]
    hits, n_exact = [], 0
    M, Mm = SH[key], MF.get(key)
    for sft in offs:
        d = -u * sft
        bb = np.r_[TM[key].bounds[0] + d, TM[key].bounds[1] + d]
        Mt = None
        for sk, sbb in static:
            if not _bb_overlap(bb, sbb):
                continue
            Sm = MF.get(sk)
            if Mm is not None and Sm is not None:
                v_mesh = (Mm.translate(tuple(d)) ^ Sm).volume()
                if v_mesh <= MESH_VOL:
                    continue
            if Mt is None:
                Mt = M.translate(V(*d))
            v = _common_vol(Mt, SH[sk])
            n_exact += 1
            if v > TOL_VOL:
                hits.append((sk, float(sft), float(v)))
    return key, len(offs), n_exact, hits


def cold_state(meta, st):
    """LOX-loaded thermal contraction (293 K -> 90 K), integrated strains from NIST cryogenic data."""
    eps = {"Al 6061-T6": -0.0038, "316L": -0.0027}
    z = {d["key"]: d["bbox_mm"] for d in meta}
    l_dc = z["downcomer"][5] - z["downcomer"][2]
    l_lt = z["lox_tank_wall"][5] - z["lox_tank_wall"][2]
    return dict(
        downcomer_length_mm=l_dc, downcomer_shortening_mm=-eps["316L"] * l_dc,
        lox_tank_length_mm=l_lt, lox_tank_shortening_mm=-eps["Al 6061-T6"] * l_lt,
        lox_bulkhead_radial_shrink_mm=-eps["Al 6061-T6"] * st["R_in"],
        downcomer_restrained_thermal_stress_MPa=193e3 * -eps["316L"])


def main():
    t0 = time.time()
    meta = json.loads((P.OUT / "parts.json").read_text())
    mp = json.loads((P.OUT / "mass_properties.json").read_text())
    keys = [m["key"] for m in meta]
    bbs = {m["key"]: m["bbox_mm"] for m in meta}
    pairs = [(a, b) for a, b in itertools.combinations(keys, 2) if _bb_overlap(bbs[a], bbs[b], NEAR)]
    print(f"{len(keys)} parts, {len(keys) * (len(keys) - 1) // 2} pairs, {len(pairs)} within {NEAR} mm by bbox",
          flush=True)
    static = []
    with ProcessPoolExecutor(max_workers=4, initializer=_init, initargs=(keys,)) as ex:
        for a, b, vol, gap, dt in ex.map(_pair, pairs, chunksize=1):
            cls = ("boolean failed" if math.isnan(vol) else "interference" if vol > TOL_VOL else
                   "contact" if gap < CONTACT else "tight" if gap < TIGHT else "clear")
            static.append(dict(a=a, b=b, overlap_mm3=vol, gap_mm=gap, cls=cls, seconds=dt))
        print(f"static done in {time.time() - t0:.0f} s", flush=True)
        jobs = []
        for i, m in enumerate(meta):
            if m["explode"] <= 0:
                continue
            grp = (tuple(m["insert"]), m["explode"])
            installed = [n for n in meta[:i] if n["step"] < m["step"] or
                         (n["step"] == m["step"] and (tuple(n["insert"]), n["explode"]) != grp)]
            u = np.abs(np.array(m["insert"], float))
            bb = np.array(m["bbox_mm"])
            jobs.append((m["key"], [(n["key"], n["bbox_mm"]) for n in installed], m["insert"], m["explode"],
                         float(u @ (bb[3:] - bb[:3]) / np.linalg.norm(u))))
        sweeps = list(ex.map(_sweep, jobs, chunksize=1))
    sweep_out = [dict(part=k, samples=n, exact_checks=ne, blocked_by=sorted({h[0] for h in hits}),
                      first_block_offset_mm=max((h[1] for h in hits), default=None),
                      max_overlap_mm3=max((h[2] for h in hits), default=0.0)) for k, n, ne, hits in sweeps]
    print(f"sweep done in {time.time() - t0:.0f} s", flush=True)

    cold = cold_state(meta, mp["stations_mm"])
    out = dict(static=static, sweep=sweep_out, cold=cold,
               settings=dict(tol_overlap_mm3=TOL_VOL, contact_mm=CONTACT, tight_mm=TIGHT, near_mm=NEAR,
                             mesh_prefilter_mm3=MESH_VOL))
    (P.OUT / "interference.json").write_text(json.dumps(out, indent=1))

    names = {m["key"]: m["name"] for m in meta}
    cnt = {c: sum(1 for s in static if s["cls"] == c) for c in ("interference", "contact", "tight", "clear",
                                                                  "boolean failed")}
    L = ["# Interference report", "",
         f"{len(keys)} parts; {len(pairs)} pairs whose bounding boxes come within {NEAR:.0f} mm were intersected "
         "exactly with OpenCascade, and their gaps measured on the tessellated surfaces.", "",
         "| Result | Pairs |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cnt.items()]
    L += ["", "## Interferences (overlap > 0.5 mm³)", ""]
    bad = [s for s in static if s["cls"] in ("interference", "boolean failed")]
    L += (["| Part A | Part B | Overlap (mm³) |", "|---|---|---|"] +
          [f"| {names[s['a']]} | {names[s['b']]} | {s['overlap_mm3']:.1f} |" for s in bad]) if bad else ["None."]
    L += ["", f"## Tightest clearances ({CONTACT} to {TIGHT:.0f} mm)", ""]
    tight = sorted([s for s in static if s["cls"] == "tight"], key=lambda s: s["gap_mm"])
    L += (["| Part A | Part B | Gap (mm) |", "|---|---|---|"] +
          [f"| {names[s['a']]} | {names[s['b']]} | {s['gap_mm']:.2f} |" for s in tight]) if tight else ["None."]
    L += ["", "## Install-path sweep", "", "| Step | Part | Moves | Travel (mm) | Positions | Result |",
          "|---|---|---|---|---|---|"]
    mm = {m["key"]: m for m in meta}
    for s in sweep_out:
        m = mm[s["part"]]
        res_ = "clear" if not s["blocked_by"] else \
            f"**blocked** by {', '.join(names[b] for b in s['blocked_by'])} ({s['max_overlap_mm3']:.0f} mm³)"
        d = {(0, 0, 1): "up", (0, 0, -1): "down", (0, 1, 0): "+y", (0, -1, 0): "-y"}.get(
            tuple(int(v) for v in m["insert"]), str(m["insert"]))
        L.append(f"| {m['step']} | {m['name']} | {d} | {m['explode']:.0f} | {s['samples']} | {res_} |")
    L += ["", "## LOX-loaded (cold) state, 293 K to 90 K", "",
          f"- Downcomer: {cold['downcomer_length_mm']:.0f} mm of 316L shortens {cold['downcomer_shortening_mm']:.1f} "
          f"mm. Restrained, it would see {cold['downcomer_restrained_thermal_stress_MPa']:.0f} MPa, so the bellows "
          "between its flange and the MOV takes the movement.",
          f"- LOX tank wall: {cold['lox_tank_length_mm']:.0f} mm of 6061 shortens "
          f"{cold['lox_tank_shortening_mm']:.1f} mm. The raceway (ambient) needs slotted holes; the fuel-tank "
          "pressurant line keeps its bends as expansion loops.",
          f"- LOX bulkhead shoulders shrink {cold['lox_bulkhead_radial_shrink_mm']:.2f} mm in radius inside the "
          "ambient intertank and pressurant-bay tubes; the radial bolts carry that joint (the O-rings sit between "
          "the bulkhead and the tank wall, which chill together).", ""]
    (P.OUT / "interference.md").write_text("\n".join(L))
    print("\n".join(L[:30]))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
