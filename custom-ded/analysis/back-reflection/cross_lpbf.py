#!/usr/bin/env python3
"""The aluminum LPBF study's own tracer run on this study's cases (issue 514; the LPBF study is issue 451).

The LPBF study's code (desktop-lpbf/analysis/optics/back-reflection/sim/ on PR 294's branch,
claude/desktop-lpbf-fast-track) traces that machine's galvos, f-theta lens and single-mode fiber, which CuDED-1
doesn't have, so head.py is a new tracer (README §9). What the two share is the physics at the work: Fresnel
reflection off a metal, and a particle-resolved powder bed after Boley et al. 2015. This runs the LPBF's own
functions on CuDED-1's cases, unchanged except for the constants each case sets, and compares:

  1. Fresnel: the LPBF's surfaces.fresnel_metal against materials.fresnel_R, for its Al indices and this study's
     Cu, NAB, CuNi and steel states, at 0-89°;
  2. powder: the LPBF's powder.trace and this study's powder.PowderLayer on the same beds (this study's deposit():
     Cu spheres of 45-150 um in a 1.2 mm periodic cell: a sprinkle, a monolayer and two layers, three beds each),
     lit straight down by the same Gaussian beam (sigma 0.2 mm), with the same reflectance (Cu polished, particles
     and plate). It compares the reflected total and the shares within 50, 100 and 200 mrad of the reversed beam,
     the directions the head can take back. Then the LPBF's own powder bed (its deposit(): Al-sized 20-63 um
     spheres, deep) is traced by both codes the same way.

The LPBF's two files are read with `git show` at a pinned commit into a temporary directory, and imported under
other names so they don't shadow this study's surfaces.py and powder.py.

The LPBF's trace stops after 40 bounces and counts the rays still bouncing as absorbed. `--bounces` reruns the
LPBF's deep bed (seed 7, 15,000 rays) with its cap at 40 and at 400 against this study's tracer, to see how much
of the two codes' gap on deep beds that cap explains.

    python cross_lpbf.py             # about 16 min
    python cross_lpbf.py --bounces   # about 3 min
Writes out/cross_lpbf.json and out/cross_lpbf.md (`--bounces`: out/cross_lpbf_bounces.json).
"""
from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import materials as M  # noqa: E402
import powder as DP  # noqa: E402
from head import Tally  # noqa: E402

LPBF_BRANCH = "claude/desktop-lpbf-fast-track"
LPBF_REF = "169c14bc54b16bf8a68ba0354a8177acb565578c"     # the branch's head when this was written (2026-12-17)
LPBF_DIR = "desktop-lpbf/analysis/optics/back-reflection/sim"
N_RAYS = 60_000
SIG_BEAM = 0.2            # mm, the Gaussian beam's sigma on the bed (both codes)
CONES = (0.05, 0.10, 0.20)


def load_lpbf():
    """The LPBF's surfaces.py and powder.py at LPBF_REF, imported as lpbf_surfaces and lpbf_powder."""
    have = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", LPBF_REF + "^{commit}"],
                          capture_output=True).returncode == 0
    if not have:
        subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "origin", LPBF_BRANCH], check=True)
    tmp = Path(tempfile.mkdtemp(prefix="lpbf_sim_"))
    for f in ("surfaces.py", "powder.py"):
        src = subprocess.run(["git", "-C", str(ROOT), "show", f"{LPBF_REF}:{LPBF_DIR}/{f}"], check=True,
                             capture_output=True, text=True).stdout
        if f == "powder.py":   # its `import surfaces as S` would find this study's surfaces.py
            assert src.count("import surfaces as S") == 1
            src = src.replace("import surfaces as S", "import lpbf_surfaces as S")
        (tmp / ("lpbf_" + f)).write_text(src)
    mods = {}
    for name in ("lpbf_surfaces", "lpbf_powder"):
        spec = importlib.util.spec_from_file_location(name, tmp / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        mods[name] = mod
    return mods["lpbf_surfaces"], mods["lpbf_powder"]


def fresnel_check(LS):
    mats = {"LPBF Al solid": LS.N_AL_SOLID, "LPBF Al liquid": LS.N_AL_LIQUID}
    for alloy in M.ABSORPTANCE:
        for st, m in M.states(alloy).items():
            mats[f"{alloy} {st}"] = m.n
    for st, m in M.steel_states().items():
        mats[f"316 {st}"] = m.n
    c = np.cos(np.radians(np.linspace(0, 89, 179)))
    worst = max(float(np.max(np.abs(LS.fresnel_metal(c, n) - M.fresnel_R(c, n)))) for n in mats.values())
    return dict(indices=len(mats), angles=len(c), max_abs_difference=worst)


def cone_shares(D, W, n):
    up = np.array([0.0, 0.0, 1.0])
    ang = np.arccos(np.clip(D @ up, -1, 1))
    return {f"{int(cn * 1e3)} mrad": float(W[ang < cn].sum() / n) for cn in CONES}


def ded_trace(C, R, cell, mat, n, seed):
    """This study's PowderLayer on a given bed: rays straight down, Gaussian positions about the cell's center."""
    layer = DP.PowderLayer.__new__(DP.PowderLayer)
    DP.Work.__init__(layer)
    # the same set-up as PowderLayer.__init__, from the given spheres
    reps = []
    rmax = R.max()
    for ox in (-cell, 0.0, cell):
        for oy in (-cell, 0.0, cell):
            Cs = C + np.array([ox, oy, 0.0])
            near = (np.abs(Cs[:, 0]) < cell / 2 + 2 * rmax) & (np.abs(Cs[:, 1]) < cell / 2 + 2 * rmax)
            reps.append((Cs[near], R[near]))
    layer.C = np.concatenate([a for a, _ in reps])
    layer.R = np.concatenate([b for _, b in reps])
    layer.cell = cell
    layer.ztop = float((C[:, 2] + R).max()) + 1e-6
    layer.mats = [mat, mat]
    rng = np.random.default_rng(seed)
    q = np.c_[rng.normal(0, SIG_BEAM, (n, 2)), np.full(n, layer.ztop)]
    d = np.tile([0.0, 0.0, -1.0], (n, 1))
    t = Tally()
    out = layer.reflect(q, d, np.ones(n), t)
    return dict(R_total=float(out.w.sum() / n), **cone_shares(out.d, out.w, n))


def lpbf_trace(LP, LS, C, R, cell, mat, n, seed):
    """The LPBF's powder.trace on the same bed, in its units (um, cell from 0 to CELL), with the same beam and
    reflectance. Its module constants are set for this case and restored after."""
    saved = (LP.CELL, LP.W0, LP.TH0, LS.fresnel_metal)
    try:
        LP.CELL = cell * 1e3
        LP.W0 = 2 * SIG_BEAM * 1e3            # its beam: positions N(0, W0 / 2)
        LP.TH0 = 1e-9                         # straight down
        LS.fresnel_metal = lambda cos_i, n_c, _m=mat: _m.R(cos_i)
        Cu = np.c_[(C[:, :2] + cell / 2) * 1e3, C[:, 2] * 1e3]
        P, D, W, A, K = LP.trace(Cu, R * 1e3, n, np.random.default_rng(seed), half=1.6 * cell * 1e3)
        return dict(R_total=float(W.sum() / n), absorbed=float(A), **cone_shares(D, W, n))
    finally:
        LP.CELL, LP.W0, LP.TH0, LS.fresnel_metal = saved


def main():
    t0 = time.time()
    LS, LP = load_lpbf()
    out = dict(lpbf=dict(branch=LPBF_BRANCH, ref=LPBF_REF, files=[f"{LPBF_DIR}/surfaces.py", f"{LPBF_DIR}/powder.py"]),
               fresnel=fresnel_check(LS), n_rays=N_RAYS, beam_sigma_mm=SIG_BEAM, powder=[])
    cu = M.states("Cu")["polished"]
    covers = {"sprinkle 0.3": dict(coverage=0.3), "monolayer 0.6": dict(coverage=0.6), "2 layers": dict(mean_layers=2.0)}
    for cname, kw in covers.items():
        for seed in (11, 12, 13):
            C, R, cov, mtop = DP.deposit(np.random.default_rng(seed), cell=1.2, **kw)
            a = ded_trace(C, R, 1.2, cu, N_RAYS, seed=100 + seed)
            b = lpbf_trace(LP, LS, C, R, 1.2, cu, N_RAYS, seed=200 + seed)
            out["powder"].append(dict(bed=f"CuDED-1 {cname}", seed=seed, particles=int(len(R)), coverage=round(cov, 3),
                                      mean_top_mm=round(mtop, 4), this_study=a, lpbf=b))
            print(cname, seed, {k: round(v, 4) for k, v in a.items()}, {k: round(v, 4) for k, v in b.items()},
                  flush=True)
    # the LPBF's own bed (its deposit(): 20-63 um spheres, deep), traced by both, in mm for this study's code
    for seed in (7, 8):
        Cl, Rl, covl, mtopl = LP.deposit(np.random.default_rng(seed), depth=100.0)
        cell = LP.CELL / 1e3
        C = np.c_[Cl[:, :2] / 1e3 - cell / 2, Cl[:, 2] / 1e3]
        R = Rl / 1e3
        a = ded_trace(C, R, cell, cu, N_RAYS, seed=300 + seed)
        b = lpbf_trace(LP, LS, C, R, cell, cu, N_RAYS, seed=400 + seed)
        out["powder"].append(dict(bed="LPBF deep bed (its deposit(), 20-63 um, Cu optics)", seed=seed,
                                  particles=int(len(R)), coverage=round(float(covl), 3), mean_top_mm=round(mtopl / 1e3, 4),
                                  this_study=a, lpbf=b))
        print("LPBF bed", seed, {k: round(v, 4) for k, v in a.items()}, {k: round(v, 4) for k, v in b.items()},
              flush=True)
    diffs = [abs(r["this_study"]["R_total"] - r["lpbf"]["R_total"]) for r in out["powder"]]
    out["max_abs_difference_R_total"] = max(diffs)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "out" / "cross_lpbf.json").write_text(json.dumps(out, indent=1))

    L = ["# The LPBF study's tracer on this study's cases (generated by cross_lpbf.py)\n",
         f"The LPBF's `sim/surfaces.py` and `sim/powder.py` at {LPBF_REF[:8]} (branch `{LPBF_BRANCH}`).\n",
         f"**Fresnel:** the LPBF's `fresnel_metal` and this study's `fresnel_R` agree to "
         f"{out['fresnel']['max_abs_difference']:.1e} over {out['fresnel']['indices']} indices and "
         f"{out['fresnel']['angles']} angles from 0 to 89°.\n",
         f"**Powder**, the same beds traced by both codes: {N_RAYS:,} rays straight down, Gaussian sigma {SIG_BEAM} mm, "
         "Cu polished reflectance on particles and plate (the LPBF's `trace` with this study's reflectance). Reflected "
         "total, and the shares within 50, 100 and 200 mrad of the reversed beam:\n",
         "| Bed | Seed | Particles | Coverage | This study: reflected | LPBF: reflected | This study: 50 / 100 / 200 mrad | "
         "LPBF: 50 / 100 / 200 mrad |",
         "|---|---:|---:|---:|---:|---:|---|---|"]
    for r in out["powder"]:
        a, b = r["this_study"], r["lpbf"]
        fa = " / ".join(f"{a[f'{int(c * 1e3)} mrad']:.4f}" for c in CONES)
        fb = " / ".join(f"{b[f'{int(c * 1e3)} mrad']:.4f}" for c in CONES)
        L.append(f"| {r['bed']} | {r['seed']} | {r['particles']} | {r['coverage']:.2f} | {a['R_total']:.4f} | "
                 f"{b['R_total']:.4f} | {fa} | {fb} |")
    L.append(f"\nLargest difference in the reflected total: {out['max_abs_difference_R_total']:.4f}. "
             f"{time.time() - t0:.0f} s")
    (HERE / "out" / "cross_lpbf.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def bounces(seed=7, n=15_000):
    """The LPBF's deep bed with its trace's bounce cap at 40 (its default) and at 400, against this study's tracer."""
    import functools
    t0 = time.time()
    LS, LP = load_lpbf()
    cu = M.states("Cu")["polished"]
    Cl, Rl, covl, mtopl = LP.deposit(np.random.default_rng(seed), depth=100.0)
    cell = LP.CELL / 1e3
    C = np.c_[Cl[:, :2] / 1e3 - cell / 2, Cl[:, 2] / 1e3]
    R = Rl / 1e3
    out = dict(bed="LPBF deep bed (its deposit(), 20-63 um, Cu optics)", seed=seed, n_rays=n, particles=int(len(R)),
               this_study=ded_trace(C, R, cell, cu, n, seed=300 + seed))
    orig = LP.trace
    try:
        for mb in (40, 400):
            LP.trace = functools.partial(orig, max_bounce=mb)
            out[f"lpbf_max_bounce_{mb}"] = lpbf_trace(LP, LS, C, R, cell, cu, n, seed=400 + seed)
    finally:
        LP.trace = orig
    out["gap_R_total"] = {str(mb): round(out["this_study"]["R_total"] - out[f"lpbf_max_bounce_{mb}"]["R_total"], 4)
                          for mb in (40, 400)}
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "out" / "cross_lpbf_bounces.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    bounces() if "--bounces" in sys.argv else main()
