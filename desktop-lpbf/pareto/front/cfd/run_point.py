#!/tmp/t3cfd/venv/bin/python
"""One FT-1T3 gas-flow point (T3 bed, 112 x 51 plate, slot nozzle + collector), built, meshed, solved and
post-processed with the repo's own pipeline (desktop-lpbf/fast-track/analysis/configurations: gas_cases.py,
gas_run_case.sh, gas_post.py -> cfd/post_t3.py). Nothing in the repo checkout is written: geometry, cases and
caches go under $T3CFD_ROOT (default /tmp/t3cfd). Prints ONE JSON line on stdout (everything else goes to stderr).

    run_point.py --lpm 70                                  # coarse, 800 its (avg 500-800), solve on 4 ranks
    run_point.py --lpm 86 --res medium --np 4 --mem 10g
    run_point.py --lpm 80 --slot-h 3.0                     # geometry knob: slot height (mm), re-draws the STL
    run_point.py --lpm 80 --t3 'col=[125,5]'               # any ft_model.T3 entry (JSON value), re-draws the STL
    run_point.py --lpm 80 --screens 2                      # MK-27e screen count (porous zone only, same STL)
    run_point.py --lpm 75 --mapfrom /tmp/t3cfd/cases/X --iters 500 --avg-iters 250   # warm start
    run_point.py --post-only --name t3-coarse-q70          # re-post an existing case

Defaults reproduce gas_cases.py's T3 case (k-omega SST simpleFoam, 800 iterations from rest, fieldAverage over the
last 300), i.e. the 'simulated' FT-1T3 rows of out/configurations/gas/results.json; no stripfit (gas_run_case.sh
has none) unless --stripfit.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

REPO = pathlib.Path(os.environ.get("DAL_REPO", "/home/runner/work/digital-alloy-lab/digital-alloy-lab"))
AN = REPO / "desktop-lpbf" / "fast-track" / "analysis"
CFG, CFD = AN / "configurations", AN / "cfd"
ROOT = pathlib.Path(os.environ.get("T3CFD_ROOT", "/tmp/t3cfd"))
os.environ["FT_CFD_SCR"] = str(ROOT / "post")          # post.py / post_t3.py resample caches (read at import)
os.environ.setdefault("MPLBACKEND", "Agg")
sys.path[:0] = [str(CFG), str(CFD)]
sys.dont_write_bytecode = True                          # no __pycache__ inside the repo checkout


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def t3_overrides(a) -> dict:
    ov = {}
    for s in a.t3 or []:
        k, v = s.split("=", 1)
        ov[k.strip()] = json.loads(v)
    return ov


def geometry(ov: dict) -> pathlib.Path:
    """gas_cases.geom('t3') with ft_model.T3 entries overridden; cached per override set under ROOT/geom/<tag>."""
    tag = "base" if not ov else "t3-" + hashlib.sha1(json.dumps(ov, sort_keys=True).encode()).hexdigest()[:10]
    out = ROOT / "geom" / tag / "geom" / "t3"
    if (out / "geom.json").exists() and (out / "ft.stl").exists():
        return out
    import gas_cases as GC
    import geom as G                                    # the module gas_cases.geom() imports; G.M is cad/ft_model.py

    t3 = G.M.T3
    for k, v in ov.items():
        if k not in t3:
            raise SystemExit(f"--t3 {k}: not a key of ft_model.T3")
        old = t3[k]
        t3[k] = tuple(v) if isinstance(old, tuple) else type(old)(v) if isinstance(old, (int, float)) else v
    tmp = ROOT / "geom" / f".{tag}.{os.getpid()}"
    GC.SCR = tmp
    with contextlib.redirect_stdout(sys.stderr):
        GC.geom("t3")
    (tmp / "geom" / "t3" / "overrides.json").write_text(json.dumps(ov))
    (ROOT / "geom" / tag).mkdir(parents=True, exist_ok=True)
    try:
        os.replace(tmp / "geom", ROOT / "geom" / tag / "geom")
    except OSError:                                      # another process finished first: use its copy
        pass
    shutil.rmtree(tmp, ignore_errors=True)
    g = json.loads((out / "geom.json").read_text())
    for need in ("inlet", "outlet_l", "outlet_r", "bed"):
        if need not in g["regions"]:
            raise SystemExit(f"geometry {out}: no '{need}' region in the STL (knob moved a face geom.py keys on)")
    return out


def build_case(a, gdir: pathlib.Path, case: pathlib.Path):
    """gas_cases.case() with the geometry folder and lpm of this point. geom.json's lpm is set to the point's flow so
    that make_case's strip turbulence (k, omega held in MK-27e) and post_t3's reported lpm follow it."""
    import make_case as MC

    import gas_cases as GC                               # noqa: F401  (registers the 'mid' level in MC.RES)

    gi = case / "_geom"
    gi.mkdir(parents=True, exist_ok=True)
    g = json.loads((gdir / "geom.json").read_text())
    g["lpm"] = float(a.lpm)
    if a.screens is not None:
        st = g["gas"]["noz"]["strip"]
        st["screens"] = [int(a.screens)] + list(st["screens"][1:])
    (gi / "geom.json").write_text(json.dumps(g, indent=1))
    if not (gi / "ft.stl").exists():
        os.symlink(gdir / "ft.stl", gi / "ft.stl")
    ns = argparse.Namespace(geom=str(gi), out=str(case), kind="cross", t_hot=200.0, model="sst", res=a.res, bed="t3",
                            nozzle_lpm=float(a.lpm), purge_lpm=15.0, inlet="none", outlet="outlet", iters=a.iters,
                            avg_iters=a.avg_iters, t_end=2700.0, t_write=300.0, dt=0.5, max_co=4.0, profile="cross",
                            transient=False, avg_from=0.1)
    with contextlib.redirect_stdout(sys.stderr):
        MC.build(ns)


def run_sh(case, steps, np_, mem):
    env = dict(os.environ, NP=str(np_), MEM=mem)
    t0 = time.time()
    r = subprocess.run(["bash", str(CFG / "gas_run_case.sh"), str(case), *steps], env=env, stdout=sys.stderr,
                       stderr=sys.stderr)
    dt = time.time() - t0
    if r.returncode != 0:
        raise SystemExit(f"gas_run_case.sh {' '.join(steps)} failed ({r.returncode}); see {case}/log.*")
    return dt


def strip_depth(case: pathlib.Path, apply: bool):
    """The meshed porous zone's depth (mm) against the strip's 3 mm; with apply, post_t3.py's stripfit (scales the
    DarcyForchheimer d and f to it, as the repo's fix-2 study did)."""
    import post_t3 as PT

    if apply:
        with contextlib.redirect_stdout(sys.stderr):
            PT.cmd_stripfit(argparse.Namespace(case=str(case)))
        sm = json.loads((case / "case_meta.json").read_text())["strip"]
        return dict(zone_depth_mm=sm["mesh_zone_depth_mm"], scale_applied=sm["mesh_scale"])
    import numpy as np

    meta = json.loads((case / "case_meta.json").read_text())
    st, zb = meta["geom"]["gas"]["noz"]["strip"], meta["geom"]["zb"]
    r = PT.PO.pv.OpenFOAMReader(str(case / "case.foam"))
    r.set_active_time_value(r.time_values[0])
    m = r.read()["internalMesh"]
    c = np.asarray(m.cell_centers().points) * 1000.0
    v = np.asarray(m.compute_cell_sizes(length=False, area=False)["Volume"]) * 1e9
    (x0, x1), (y0, y1), (z0, z1) = st["x"], st["y"], st["z"]
    sel = ((c[:, 0] >= x0 - 0.5) & (c[:, 0] <= x1 + 0.5) & (c[:, 1] >= y0) & (c[:, 1] <= y1)
           & (c[:, 2] >= zb + z0 - 0.5) & (c[:, 2] <= zb + z1 + 0.5))
    depth = float(v[sel].sum()) / ((x1 - x0) * (z1 - z0))
    return dict(zone_depth_mm=depth, scale_applied=None)


def post(case: pathlib.Path) -> dict:
    import gas_post as GP

    GP.SCR = ROOT                                         # metrics() clears ROOT/post/<case>_*.npz first
    with contextlib.redirect_stdout(sys.stderr):
        r = GP.metrics(str(case))
    out = {k: float(fn(r)) for k, (fn, _, _) in GP.KEYS_T3.items()}
    sh = r["bed_shear_Pa"]["blanks_all"]
    out.update(bed_shear_p99=sh["p99"], bed_shear_p99_plate=r["bed_shear_Pa"]["plate"]["p99"],
               sheet_speed_3mm_p5=r["horizontal_speed_m_s"]["blanks_all"]["z3"]["p5"],
               slot_exit_cov=r["slot_exit"]["raw_0p25mm"]["cov"], slot_exit_cov_4mm=r["slot_exit"]["avg_4mm"]["cov"],
               ports_total_L_min=r["ports"].get("total_L_min"), left_port_share=r["ports"].get("left_share"))
    ok, note = GP.run_converged(r)
    return dict(metrics=out, run_settled=ok, run_note=note, cells=r["cells"], iterations=r["iterations"],
                averaged_from=r["averaged_from_iteration"], lpm_in_geom=r["lpm"],
                final_initial_residuals=r["convergence"]["final_initial_residuals"],
                mesh=r["mesh"], clock_s=r.get("clock_s"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lpm", type=float, default=86.0, help="argon into the nozzle's feed bore, L/min")
    ap.add_argument("--res", default="coarse", choices=("coarse", "mid", "medium", "fine", "xfine"))
    ap.add_argument("--iters", type=int, default=800)
    ap.add_argument("--avg-iters", type=int, default=300)
    ap.add_argument("--np", type=int, default=4, help="ranks for simpleFoam")
    ap.add_argument("--mesh-np", type=int, default=1, help="ranks for snappyHexMesh (1 = the study's serial mesh)")
    ap.add_argument("--mem", default="10g", help="docker --memory")
    ap.add_argument("--slot-h", type=float, default=None, help="T3['slot'][1], mm (default 4.0)")
    ap.add_argument("--col-h", type=float, default=None, help="T3['col'][1], collector opening height, mm (default 6.0)")
    ap.add_argument("--t3", action="append", help="KEY=JSON override of ft_model.T3 (repeatable)")
    ap.add_argument("--screens", type=int, default=None, help="MK-27e screen count (default 3); porous zone only")
    ap.add_argument("--stripfit", action="store_true", help="scale the strip's d, f to the meshed zone (repo fix-2 study)")
    ap.add_argument("--mapfrom", default=None, help="start from this solved case's last fields (mapFields)")
    ap.add_argument("--name", default=None)
    ap.add_argument("--force", action="store_true", help="delete an existing case of the same name first")
    ap.add_argument("--post-only", action="store_true")
    ap.add_argument("--mesh-only", action="store_true", help="geometry, case and mesh (checkMesh) only: no solve")
    a = ap.parse_args()

    ov = t3_overrides(a)
    if a.slot_h is not None:
        ov["slot"] = [120.0, a.slot_h] if "slot" not in ov else [ov["slot"][0], a.slot_h]
    if a.col_h is not None:
        ov["col"] = [125.0, a.col_h] if "col" not in ov else [ov["col"][0], a.col_h]
    def tagof(k, v):
        vv = v if isinstance(v, list) else [v]
        if all(isinstance(x, (int, float)) for x in vv):
            return f"-{k}" + "x".join(f"{x:g}" for x in vv)
        return f"-{k}" + hashlib.sha1(json.dumps(v).encode()).hexdigest()[:6]

    name = a.name or ("t3-%s-q%g" % (a.res, a.lpm) + "".join(tagof(k, v) for k, v in sorted(ov.items()))
                      + (f"-scr{a.screens}" if a.screens is not None else "") + ("-sf" if a.stripfit else ""))
    case = ROOT / "cases" / name
    T = {}
    t_all = time.time()
    if not a.post_only:
        if case.exists():
            if not a.force:
                raise SystemExit(f"{case} exists: --force to redo it, --post-only to re-post it")
            shutil.rmtree(case)
        t0 = time.time()
        gdir = geometry(ov)
        T["geom_s"] = round(time.time() - t0, 1)
        t0 = time.time()
        build_case(a, gdir, case)
        T["case_s"] = round(time.time() - t0, 1)
        log(f"[{name}] meshing ({a.res}, snappyHexMesh on {a.mesh_np})")
        T["mesh_s"] = round(run_sh(case, ["mesh"], a.mesh_np, a.mem), 1)
        t0 = time.time()
        sd = strip_depth(case, a.stripfit)
        T["strip_s"] = round(time.time() - t0, 1)
        if a.mesh_only:
            ck = __import__("gas_post").check_mesh(case)
            print(json.dumps(dict(case=str(case), geometry=str(gdir), t3_overrides=ov, strip=sd, mesh=ck, times_s=T)))
            return
        steps = (["mapfrom", a.mapfrom] if a.mapfrom else []) + ["solve"]
        log(f"[{name}] solving: {a.iters} iterations on {a.np} ranks" + (f", from {a.mapfrom}" if a.mapfrom else ""))
        T["solve_s"] = round(run_sh(case, steps, a.np, a.mem), 1)
    else:
        sd = None
    t0 = time.time()
    res = post(case)
    T["post_s"] = round(time.time() - t0, 1)
    T["total_s"] = round(time.time() - t_all, 1)
    out = dict(case=str(case), lpm=a.lpm, res=a.res, t3_overrides=ov, screens=a.screens, stripfit=a.stripfit,
               mapfrom=a.mapfrom, np=a.np, iters=a.iters, avg_iters=a.avg_iters, strip=sd, times_s=T, **res)
    (case / "point.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main()
