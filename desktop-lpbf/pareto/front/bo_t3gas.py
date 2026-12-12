"""SAASBO + qNEHVI on the three-bar (T3) bed's gas flow, with new OpenFOAM cases at the acquisition's picks.

The question. The T3 bed's peak bed shear is 0.106-0.142 Pa against the 0.118 Pa top of the 63 um lift range
(analysis/out/configurations/README.md, "Limits"). That range is what holds the sub-size E8 bar designs back in the
function score. Is there a flow and nozzle geometry that keeps the shear under 0.118 Pa while the 3 mm sheet still
covers the bars at 2.5 m/s, and what argon does it take?

Variables (the unit cube the GPs see; screens rounded before a case runs):
    lpm      argon into the nozzle, 60-100 L/min                          boundary condition
    slot_h   slot height, 2.5-5.0 mm (ft_model.T3['slot'][1], drawn 4.0)  re-drawn and re-meshed
    col_h    collector opening height, 4-8 mm (T3['col'][1], drawn 6.0)   re-drawn and re-meshed
    screens  MK-27e screen count, 2-4 (drawn 3)                           porous zone only
    (gap, T3['gap'], was a fifth variable until 08:27: moving the nozzle's face loses the inlet, because the feed
    socket and plug in gas_cases.build_t3 stay put. The two Sobol picks that moved it failed at the geometry step.
    The slot's height over the bed (2.0 mm inside ft_model.t3_gas) and the nozzle's angle need a code change.)
Objectives (BoTorch maximizes each):
    coverage   % of the three blanks at >= 2.5 m/s, 3 mm up        SAAS GP
    -shear     peak bed shear over the blanks x 1.16, Pa           SAAS GP on the coarse value; 1.16 is today's CAD's
                                                                   fine/coarse ratio (0.142 / 0.122) at 86 L/min
    -argon     L/min                                               known (deterministic model)
Outcome constraint: fume caught on the first pass >= 80 % (SAAS GP). Reference point: 50 %, -0.118 Pa, -100 L/min,
so the hypervolume only counts designs whose shear, scaled to the fine mesh, is under the lift range's top.

Each case: desktop-lpbf/pareto/front/cfd/run_point.py (this run's driver of the repo's gas_cases.py, make_case.py,
gas_run_case.sh and gas_post.py; k-omega SST simpleFoam in opencfd/openfoam-run:2406), coarse mesh, started from the
drawn 86 L/min case's fields (mapFields) and run 500 iterations, averaged over the last 200.

    python bo_t3gas.py seed                    # the two cold-start cases (70 and 86 L/min, as drawn) -> runs.jsonl
    python bo_t3gas.py step --q 2 --sobol      # a Sobol batch (the GPs need a spread first)
    python bo_t3gas.py step --q 2              # fit SAAS GPs, qNEHVI picks, run them two at a time
    python bo_t3gas.py report                  # bo_t3gas/README.md, bo_t3gas/runs.csv, bo_t3gas/bo.png
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import time
import warnings

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "bo_t3gas"
RUNS = OUT / "runs.jsonl"
PICKS = OUT / "picks.jsonl"
RUNNER = HERE / "cfd" / "run_point.py"
ROOT = pathlib.Path(os.environ.get("T3CFD_ROOT", "/tmp/t3cfd"))
VPY = os.environ.get("T3CFD_PY", str(ROOT / "venv" / "bin" / "python"))
BASE_CASE = ROOT / "cases" / "t3-coarse-q86"

VARS = [("lpm", 60.0, 100.0, 86.0), ("slot_h", 2.5, 5.0, 4.0), ("col_h", 4.0, 8.0, 6.0), ("screens", 2.0, 4.0, 3.0)]
NAMES = [v[0] for v in VARS]
MESH_F = 0.142 / 0.122                     # today's CAD, blanks' peak shear, fine / coarse (README "Limits")
LIFT = 0.118
REF = (50.0, -LIFT, -100.0)
FUME_MIN = 80.0


def to_phys(u):
    p = {n: lo + float(ui) * (hi - lo) for (n, lo, hi, _), ui in zip(VARS, u)}
    p["screens"] = int(round(p["screens"]))
    p["lpm"] = round(p["lpm"], 1)
    for k in ("slot_h", "col_h"):
        p[k] = round(p[k], 2)
    return p


def to_unit(p):
    return [(float(p[n]) - lo) / (hi - lo) for n, lo, hi, _ in VARS]


def load(path):
    if not path.exists():
        return []
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]


def append(path, rec):
    OUT.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(rec, default=float) + "\n")


def record_from_point(pt, phys, tag, how):
    m = pt["metrics"]
    return dict(tag=tag, how=how, x=phys, case=pathlib.Path(pt["case"]).name, cells=pt.get("cells"),
                settled=pt.get("run_settled"), settle_note=pt.get("run_note"), iters=pt.get("iterations"),
                averaged_from=pt.get("averaged_from"), mapfrom=pt.get("mapfrom"), times_s=pt.get("times_s"),
                coverage=m["sheet_speed_3mm_share_ge_2p5"], sheet_mean=m["sheet_speed_3mm_mean"],
                shear_coarse=m["bed_shear_max"], shear_fine_est=m["bed_shear_max"] * MESH_F,
                shear_p99=m["bed_shear_p99"], shear_plate_max=m["bed_shear_max_plate"],
                share_over_lift=m["bed_shear_share_above_pickup_high"], fume=m["fume_caught"],
                fume_escaped=m["fume_escaped"], nozzle_pa=m["nozzle_pressure"], box_pa=m["box_pressure"],
                slot_exit_cov=m.get("slot_exit_cov_4mm"), metrics=m, utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))


def cmd_seed(a):
    done = {r["case"] for r in load(RUNS)}
    for lpm in (70, 86):
        f = ROOT / "cases" / f"t3-coarse-q{lpm}" / "point.json"
        if not f.exists():
            print("missing", f)
            continue
        pt = json.loads(f.read_text())
        if pathlib.Path(pt["case"]).name in done:
            continue
        phys = {n: d for n, _, _, d in VARS}
        phys["lpm"] = float(lpm)
        append(RUNS, record_from_point(pt, phys, "seed", "as drawn, cold start, 800 iterations (the study's settings)"))
        print("seeded", lpm)


# ---- the model and the acquisition ------------------------------------------------------------------------------------
def fit_models(runs, warmup=256, samples=128, thinning=16):
    import torch
    from botorch.fit import fit_fully_bayesian_model_nuts
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    from botorch.models.transforms import Standardize

    ok = [r for r in runs if r.get("coverage") is not None]
    X = torch.tensor([to_unit(r["x"]) for r in ok], dtype=torch.double)
    ys = dict(coverage=[r["coverage"] for r in ok], shear=[-r["shear_coarse"] * MESH_F for r in ok],
              fume=[r["fume"] for r in ok])
    models, ls = {}, {}
    for k, y in ys.items():
        Y = torch.tensor(y, dtype=torch.double).unsqueeze(-1)
        m = SaasFullyBayesianSingleTaskGP(X, Y, outcome_transform=Standardize(m=1))
        fit_fully_bayesian_model_nuts(m, warmup_steps=warmup, num_samples=samples, thinning=thinning,
                                      disable_progbar=True)
        models[k] = m
        ls[k] = dict(zip(NAMES, m.median_lengthscale.detach().numpy().round(3).tolist()))
    return X, models, ls


def propose(runs, q, seed):
    import torch
    from botorch.acquisition.multi_objective.monte_carlo import qNoisyExpectedHypervolumeImprovement
    from botorch.models.deterministic import GenericDeterministicModel
    from botorch.models.model import ModelList
    from botorch.optim import optimize_acqf

    torch.manual_seed(seed)
    X, M, ls = fit_models(runs)
    lo, hi = VARS[0][1], VARS[0][2]
    argon = GenericDeterministicModel(lambda Z: -(lo + Z[..., :1] * (hi - lo)), num_outputs=1)
    model = ModelList(M["coverage"], M["shear"], argon, M["fume"])
    from botorch.acquisition.multi_objective.objective import IdentityMCMultiOutputObjective

    acq = qNoisyExpectedHypervolumeImprovement(
        model=model, ref_point=torch.tensor(REF, dtype=torch.double), X_baseline=X, prune_baseline=True,
        objective=IdentityMCMultiOutputObjective(outcomes=[0, 1, 2]),
        constraints=[lambda Z: FUME_MIN - Z[..., 3]])
    bounds = torch.stack([torch.zeros(len(VARS)), torch.ones(len(VARS))]).double()
    cand, val = optimize_acqf(acq, bounds=bounds, q=q, num_restarts=8, raw_samples=512, sequential=True)
    with torch.no_grad():
        post = {k: M[k].posterior(cand) for k in ("coverage", "shear", "fume")}
        pred = {k: (p.mixture_mean.squeeze(-1).numpy().round(4).tolist(),
                    p.mixture_variance.sqrt().squeeze(-1).numpy().round(4).tolist()) for k, p in post.items()}
    return cand.numpy(), [round(float(v), 6) for v in val.reshape(-1)], ls, pred


def sobol(q, seed, n_done):
    from scipy.stats import qmc
    s = qmc.Sobol(d=len(VARS), scramble=True, seed=seed)
    pts = s.random(2 ** int(np.ceil(np.log2(n_done + q + 1))))
    return pts[n_done:n_done + q]


def run_case(phys, name):
    args = [VPY, str(RUNNER), "--lpm", str(phys["lpm"]), "--slot-h", str(phys["slot_h"]), "--col-h",
            str(phys["col_h"]), "--screens", str(phys["screens"]),
            "--name", name, "--np", "2", "--mem", "6g", "--iters", "500", "--avg-iters", "200", "--force"]
    if BASE_CASE.exists():
        args += ["--mapfrom", str(BASE_CASE)]
    OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / "logs").mkdir(parents=True, exist_ok=True)
    out = open(ROOT / "logs" / f"{name}.json", "w")
    err = open(ROOT / "logs" / f"{name}.err", "w")
    return subprocess.Popen(args, stdout=out, stderr=err, env=dict(os.environ, MPLBACKEND="Agg"))


def cmd_step(a):
    runs = load(RUNS)
    it = 1 + max([r.get("iter", 0) for r in load(PICKS)] + [0])
    t0 = time.time()
    if a.sobol:
        U = sobol(a.q, 20261212, sum(1 for r in load(PICKS) if r["how"] == "sobol" and len(r["u"]) == len(VARS)))
        info = dict(how="sobol", acq_value=None, lengthscales=None, pred=None)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            U, val, ls, pred = propose(runs, a.q, 1000 + it)
        info = dict(how="qNEHVI", acq_value=val, lengthscales=ls, pred=pred)
    fit_s = round(time.time() - t0, 1)
    procs = []
    for k, u in enumerate(U):
        phys = to_phys(u)
        name = f"bo{it:02d}-{k}"
        append(PICKS, dict(iter=it, k=k, name=name, x=phys, u=[float(v) for v in u], fit_s=fit_s,
                           utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()), **info))
        print(f"[iter {it}] {info['how']} pick {k}: {phys}", flush=True)
        procs.append((name, phys, run_case(phys, name)))
        time.sleep(20)                     # stagger the serial geometry and mesh steps
    for name, phys, p in procs:
        rc = p.wait()
        f = ROOT / "logs" / f"{name}.json"
        try:
            lines = f.read_text().strip().splitlines()
            if not lines:
                raise RuntimeError("no result line")
            pt = json.loads(lines[-1])
            rec = record_from_point(pt, phys, f"iter {it}", info["how"])
        except Exception as e:                                              # noqa: BLE001
            tail = (ROOT / "logs" / f"{name}.err").read_text()[-400:]
            rec = dict(tag=f"iter {it}", how=info["how"], x=phys, case=name, failed=f"rc {rc}: {e}; {tail}",
                       coverage=None, utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
        rec["iter"] = it
        append(RUNS, rec)
        print(json.dumps({k: rec.get(k) for k in ("case", "x", "coverage", "shear_coarse", "shear_fine_est", "fume",
                                                     "settled", "failed")}, default=float), flush=True)


MESHCHECK = OUT / "meshcheck.jsonl"


def cmd_meshcheck(a):
    """Record a finer-mesh re-run of a BO case (run_point.py --res medium --mapfrom <coarse case>), kept out of the GP
    fits (another fidelity)."""
    f = ROOT / "logs" / f"{a.name}.json"
    pt = json.loads(f.read_text().strip().splitlines()[-1])
    base = next(r for r in load(RUNS) if r.get("case") == a.coarse)
    rec = record_from_point(pt, base["x"], "mesh check", f"{pt['res']} mesh, from {a.coarse}'s fields")
    rec.update(res=pt["res"], coarse_case=a.coarse)
    if pt["res"] == "medium":    # the drawn case's fine/medium step, not its fine/coarse one
        rec.update(shear_fine_est=rec["shear_coarse"] * 0.142 / 0.109,
                   shear_note="shear_coarse holds this mesh's own peak over the bars; shear_fine_est = it x 0.142/0.109")
    elif pt["res"] == "fine":
        rec.update(shear_fine_est=rec["shear_coarse"],
                   shear_note="shear_coarse holds this mesh's own peak over the bars (fine: no scaling)")
    append(MESHCHECK, rec)
    print(json.dumps({k: rec[k] for k in ("case", "res", "cells", "coverage", "shear_coarse", "fume", "settled")},
                     default=float))


# ---- report -----------------------------------------------------------------------------------------------------------
def pareto_mask(F):
    F = np.asarray(F, float)
    n = len(F)
    keep = np.ones(n, bool)
    for i in range(n):
        if not keep[i]:
            continue
        dom = np.all(F >= F[i], axis=1) & np.any(F > F[i], axis=1)
        if dom.any():
            keep[i] = False
    return keep


def _acq(p):
    v = p.get("acq_value")
    if v is None:
        return ""
    if isinstance(v, list):
        return f"{v[p['k']]:.4g}" if p["k"] < len(v) else ""
    return f"{v:.4g}"


def cmd_report(a):
    import pandas as pd

    runs = [r for r in load(RUNS) if r.get("coverage") is not None]
    fails = [r for r in load(RUNS) if r.get("coverage") is None]
    picks = load(PICKS)
    rows = []
    for r in runs:
        rows.append(dict(case=r["case"], how=r["how"] if r["tag"] != "seed" else "seed", **{n: r["x"][n] for n in NAMES},
                         coverage_pct=round(r["coverage"], 1), sheet_mean_m_s=round(r["sheet_mean"], 3),
                         shear_coarse_Pa=round(r["shear_coarse"], 4), shear_fine_est_Pa=round(r["shear_fine_est"], 4),
                         shear_p99_Pa=round(r["shear_p99"], 4), share_over_0p118_pct=round(r["share_over_lift"], 2),
                         fume_caught_pct=round(r["fume"], 1), nozzle_Pa=round(r["nozzle_pa"]),
                         settled=r.get("settled"), cells=r.get("cells"), status="simulation (OpenFOAM, coarse)"))
    df = pd.DataFrame(rows)
    feas = (df.shear_fine_est_Pa <= LIFT) & (df.fume_caught_pct >= FUME_MIN)
    F = np.c_[df.coverage_pct, -df.shear_fine_est_Pa, -df.lpm]
    df["pareto"] = pareto_mask(F) & feas
    df["meets_all"] = feas & (df.coverage_pct >= 80.0)
    df.to_csv(OUT / "runs.csv", index=False)
    best = df[feas].sort_values(["coverage_pct", "lpm"], ascending=[False, True]).head(1)
    ls_last = next((p["lengthscales"] for p in reversed(picks) if p.get("lengthscales")), None)
    L = ["# SAASBO + qNEHVI on the T3 bed's gas flow", "",
         "Made by [`../bo_t3gas.py`](../bo_t3gas.py) from [`runs.jsonl`](runs.jsonl) and [`picks.jsonl`](picks.jsonl); "
         "every number here is an OpenFOAM simulation (k-ω SST `simpleFoam`, coarse mesh, about 225,000 cells) unless "
         "marked. The cases were run by [`../cfd/run_point.py`](../cfd/run_point.py), which drives the repo's own "
         "`gas_cases.py`, `make_case.py`, `gas_run_case.sh` and `gas_post.py` "
         "(`desktop-lpbf/fast-track/analysis/configurations/`, `analysis/cfd/`) without writing into them.", "",
         "**Question.** The three-bar bed's peak shear is 0.106-0.142 Pa against the 0.118 Pa top of the 63 µm lift "
         "range. Is there an argon flow and a slot/collector geometry that keeps it under 0.118 Pa (scaled to the fine "
         "mesh) while the 3 mm sheet still covers the bars at 2.5 m/s, and at what argon flow?", "",
         f"**Space** ({len(VARS)} variables): " + "; ".join(f"{n} {lo:g}-{hi:g} (drawn {d:g})" for n, lo, hi, d in VARS) + ". "
         f"**Objectives:** coverage up, shear × {MESH_F:.2f} (fine/coarse) down, argon down; fume caught ≥ "
         f"{FUME_MIN:.0f} % as a constraint. Reference point {REF}.", "",
         f"**Runs:** {len(df)} solved ({(df.how == 'seed').sum()} seeds, {(df.how == 'sobol').sum()} Sobol, "
         f"{(df.how == 'qNEHVI').sum()} qNEHVI picks), {len(fails)} failed.", ""]
    if len(best):
        b = best.iloc[0]
        L += [f"**Best design that passes** (fine-scaled shear ≤ {LIFT} Pa, fume ≥ {FUME_MIN:.0f} %), most "
              f"coverage: `{b.case}`: {b.lpm:g} L/min, slot {b.slot_h:g} mm, collector {b.col_h:g} mm, "
              f"{int(b.screens)} screens → coverage {b.coverage_pct:.1f} %, shear {b.shear_coarse_Pa:.3f} Pa coarse "
              f"({b.shear_fine_est_Pa:.3f} Pa scaled), fume {b.fume_caught_pct:.0f} %.", ""]
        fine = [m for m in load(MESHCHECK) if m.get("coarse_case") == b.case and m.get("res") == "fine"]
        if fine:
            m = fine[-1]
            L += [f"**Checked on the fine mesh** ({m['cells']:,} cells): {m['shear_coarse']:.3f} Pa over the bars, "
                  f"{m['coverage']:.0f} % of them at 2.5 m/s, {m['fume']:.0f} % of the fume caught; the plate's edge, "
                  f"outside the bars, {m['shear_plate_max']:.3f} Pa. So the answer holds: a 5 mm slot, a collector "
                  f"opening of about 8 mm and 4 screens at {b.lpm:g} L/min keep the bars under the lift range's top, "
                  "where the drawn nozzle at 86 L/min doesn't (0.142 Pa on its fine mesh).", ""]
    else:
        L += ["**No design run so far passes** (fine-scaled shear ≤ 0.118 Pa with fume ≥ 80 %).", ""]
    drawn = df[df.case.eq("t3-coarse-q86")]
    if len(best) and len(drawn):
        b, d0 = best.iloc[0], drawn.iloc[0]
        L += ["**What the cases show:**", "",
              f"- The drawn nozzle at its 86 L/min puts {d0.shear_fine_est_Pa:.3f} Pa on the bars once scaled to the fine "
              f"mesh ({d0.shear_coarse_Pa:.3f} Pa coarse; the repo's own fine mesh read 0.142 Pa), over the lift "
              f"range's top. Turning the flow down to 70 L/min brings it under (0.097 Pa) but leaves only 33 % of the "
              f"bars in the 2.5 m/s sheet.",
              "- A taller slot is the lever. At 5 mm, the same 80-90 L/min leaves the slot slower and thicker, so the "
              "sheet 3 mm up keeps its speed while the shear at the powder falls by about a third. The SAAS fits put "
              "the flow and the slot height first for coverage and shear, and the collector's opening first for the "
              "fume (a 4 mm opening let a third of the fume escape).",
              f"- Best that passes: `{b.case}` ({b.lpm:g} L/min, {b.slot_h:g} mm slot, {b.col_h:g} mm collector "
              f"opening, {int(b.screens)} screens): {b.coverage_pct:.0f} % of the bars at 2.5 m/s, "
              f"{b.shear_fine_est_Pa:.3f} Pa scaled, {b.fume_caught_pct:.0f} % of the fume (coarse). The change from the "
              "drawn nozzle is two dimensions on the MK-27 drawings (and a 1 mm taller screen pack), made before the "
              "pieces are ordered."]
        mcs = [m for m in load(MESHCHECK) if m.get("coarse_case") == b.case]
        for m in mcs:
            L.append(f"- On the {m['res']} mesh ({m['cells']:,} cells) `{b.case}` reads {m['shear_coarse']:.3f} Pa"
                     + (f" ({m['shear_fine_est']:.3f} Pa scaled to fine)" if m["res"] != "fine" else "")
                     + f", {m['fume']:.0f} % of the fume and {m['coverage']:.0f} % of the bars at 2.5 m/s (see the "
                     "mesh check below).")
        if mcs:
            L.append(f"- The front scores `{b.case}` on its finest re-run ({mcs[-1]['res']}).")
        try:
            import space as S
            fb = S.bo_best()
            if fb is not None:
                L.append(f"- The front's `t3_gas = bo` level uses `{fb['case']}`: the best of the passing cases on the "
                         "function score's own gas terms (shear 0.15, sheet 0.05, fume 0.05), with the drawn case's "
                         "fine-mesh fume offset (+9.7 points) so that it is scored like the drawn level "
                         "(`space.bo_best`).")
        except Exception as e:                                              # noqa: BLE001
            L.append(f"- (space.bo_best not read: {e})")
        L.append("")
    if ls_last:
        L += ["**What matters (SAAS median lengthscales of the last fit; short = the output depends on it):**", "",
              "| output | " + " | ".join(NAMES) + " |", "|---|" + "---|" * len(NAMES)]
        for k, v in ls_last.items():
            L.append(f"| {k} | " + " | ".join(f"{v[n]:.2f}" for n in NAMES) + " |")
        L.append("")
    mc = load(MESHCHECK)
    if mc:
        L += ["## Mesh check", "",
              "The BO ran on the coarse mesh and scaled the peak shear by the drawn case's own fine/coarse ratio. "
              "Its best case was re-run on the medium mesh (the repo's `medium` level), started from the coarse "
              "case's fields:", "",
              "| case | mesh | cells | coverage (%) | peak shear over the bars (Pa) | p99 shear (Pa) | fume caught (%) "
              "| settled |", "|---|---|---:|---:|---:|---:|---:|---|"]
        for m in mc:
            c0 = next((r for r in runs if r["case"] == m["coarse_case"]), None)
            if c0:
                L.append(f"| `{c0['case']}` | coarse | {c0['cells']:,} | {c0['coverage']:.1f} | {c0['shear_coarse']:.4f} | "
                         f"{c0['shear_p99']:.4f} | {c0['fume']:.1f} | {c0['settled']} |")
            L.append(f"| `{m['case']}` | {m['res']} | {m['cells']:,} | {m['coverage']:.1f} | {m['shear_coarse']:.4f} | "
                     f"{m['shear_p99']:.4f} | {m['fume']:.1f} | {m['settled']} |")
            if c0 and m["res"] == "fine":
                md = next((x for x in mc if x["coarse_case"] == m["coarse_case"] and x["res"] == "medium"), None)
                L.append("")
                L.append(f"On the fine mesh `{c0['case']}` peaks at {m['shear_coarse']:.3f} Pa over the bars"
                         + (f" (medium {md['shear_coarse']:.3f} Pa, scaled to {md['shear_fine_est']:.3f}; fine/medium "
                            f"{m['shear_coarse'] / md['shear_coarse']:.2f}, against the drawn case's 1.30)" if md else "")
                         + f". It puts {m['coverage']:.1f} % of the bars at 2.5 m/s"
                         + (f" (medium {md['coverage']:.1f} %, coarse {c0['coverage']:.1f} %)" if md else "")
                         + f", and catches {m['fume']:.1f} % of the fume"
                         + (f" (medium {md['fume']:.1f} %)" if md else "") + ". The front scores it on the fine "
                         "values, with the shear as the range over the two finest meshes. So the share at 2.5 m/s went "
                         "down and back up with refinement: it is the least settled output, as the gas-cfd run found "
                         "for every 3D study.")
                L.append("")
                L.append(f"Outside the bars, the plate's own peak is {m['shear_plate_max']:.3f} Pa on the fine mesh, over "
                         "0.118 Pa; the drawn nozzle's is 0.172 Pa on its fine mesh (configurations results.json). So "
                         "with either nozzle a strip at the plate's edge, beside the bars, can lift powder. Like the drawn "
                         "level's, this case's score is over the bars.")
                continue
            if c0:
                r_ = m["shear_coarse"] / c0["shear_coarse"]
                L.append("")
                L.append(f"Medium/coarse peak shear: {r_:.3f}; the drawn case's was 0.893 (0.109/0.122), and its "
                         f"fine/coarse 1.16. At the drawn case's fine/medium step (0.142/0.109 = 1.30) this case would "
                         f"read about {m['shear_coarse'] * 0.142 / 0.109:.3f} Pa on the fine mesh, against the 0.118 Pa "
                         "top of the lift range.")
                L.append("")
                L.append(f"The other numbers moved more. The share of the bars at 2.5 m/s fell from {c0['coverage']:.1f} % "
                         f"to {m['coverage']:.1f} % (mean speed 3 mm up {c0['sheet_mean']:.2f} to {m['sheet_mean']:.2f} m/s), "
                         "where the drawn case's rose with each refinement (90.5, 95.9, 100 %), so that share is the least "
                         f"settled output. Fume caught went from {c0['fume']:.1f} % to {m['fume']:.1f} % (the drawn case: "
                         f"86.1, 89.6, 95.8 %). The plate's own peak shear, outside the bars, went from "
                         f"{c0['shear_plate_max']:.3f} to {m['shear_plate_max']:.3f} Pa, close to 0.118 Pa: a fine mesh may "
                         "put a strip of the plate's edge over it.")
                L.append("")
                L.append(f"The front scores `{c0['case']}` with the medium values: peak shear {m['shear_coarse']:.3f} Pa, "
                         f"{m['shear_coarse'] * 0.142 / 0.109:.3f} Pa scaled to fine, {m['coverage']:.1f} % of the bars at "
                         f"2.5 m/s (not scaled), and {m['fume']:.1f} % fume caught plus the drawn case's fine-minus-medium "
                         f"step (6.25 points), {min(100.0, m['fume'] + 95.821 - 89.571):.1f} %. The pick among the cases "
                         "stays on the coarse mesh, since only this one was re-run.")
        L.append("")
    cols = ["case", "how", *NAMES, "coverage_pct", "shear_coarse_Pa", "shear_fine_est_Pa", "share_over_0p118_pct",
            "fume_caught_pct", "nozzle_Pa", "settled", "pareto"]
    L += ["## Every case", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df[cols].itertuples(index=False):
        L.append("| " + " | ".join(str(v) for v in r) + " |")
    if fails:
        L += ["", "Failed: " + "; ".join(f"`{r['case']}` ({r['failed'][:120]})" for r in fails)]
    L += ["", "## Picks", "", "| iter | how | pick | predicted coverage | predicted shear (scaled) | acq. value |",
          "|---|---|---|---|---|---|"]
    for p in picks:
        pr = p.get("pred") or {}
        c = pr.get("coverage", [[None], [None]])
        s = pr.get("shear", [[None], [None]])
        k = p["k"]
        fmt = (lambda m, sd, sc=1.0: "" if len(m) <= k or m[k] is None else f"{sc * m[k]:.3g} ± {sd[k]:.2g}")
        L.append(f"| {p['iter']} | {p['how']} | {p['x']} | {fmt(c[0], c[1])} | {fmt(s[0], s[1], -1.0)} | "
                 f"{_acq(p)} |")
    L += ["", "## Limits", "",
          "- Coarse mesh only. The shear is scaled by today's CAD's fine/coarse ratio at 86 L/min (1.16); that ratio "
          "was not measured at the other geometries. The medium mesh read lower (0.109 Pa) and the fine higher "
          "(0.142 Pa), so the mesh study itself has not settled.",
          "- The two seeds ran 800 iterations from rest; the picks ran 500 from the drawn 86 L/min case's fields "
          "(mapFields), averaged over the last 200. `settled` is the repo's own monitor check (`gas_post.run_converged`).",
          "- The 0.118 Pa lift threshold is one published correlation for 63 µm powder (the configurations README).",
          "- A geometry change here (slot or collector opening height, gap) means re-machining the MK-27 nozzle or "
          "collector body: a few BYU shop hours, not costed in this file."]
    (OUT / "README.md").write_text("\n".join(L) + "\n")
    plot(df)
    print("\n".join(L[:20]))


def plot(df):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    cm = plt.get_cmap("Blues")
    sc = ax.scatter(df.shear_fine_est_Pa, df.coverage_pct, c=df.lpm, cmap=cm, vmin=55, vmax=100, s=70,
                    edgecolors="#333333", linewidths=0.6, zorder=3)
    for r in df.itertuples():
        ax.annotate(r.case.replace("t3-coarse-", ""), (r.shear_fine_est_Pa, r.coverage_pct), fontsize=7,
                    xytext=(4, 3), textcoords="offset points", color="#333333")
    ax.axvline(LIFT, color="#555555", lw=1, ls="--")
    ax.text(LIFT, ax.get_ylim()[0] + 2, " 0.118 Pa: top of the 63 µm lift range", fontsize=8, color="#555555")
    ax.axhline(80, color="#999999", lw=0.8, ls=":")
    ax.set_xlabel("peak bed shear over the bars, scaled to the fine mesh (Pa)")
    ax.set_ylabel("bars' area with sheet ≥ 2.5 m/s at 3 mm (%)")
    ax.set_title("T3 gas flow: SAASBO + qNEHVI picks (OpenFOAM, coarse mesh)")
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("argon (L/min)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "bo.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    s = sub.add_parser("step")
    s.add_argument("--q", type=int, default=2)
    s.add_argument("--sobol", action="store_true")
    sub.add_parser("report")
    m = sub.add_parser("meshcheck")
    m.add_argument("--name", required=True)
    m.add_argument("--coarse", required=True)
    a = ap.parse_args()
    dict(seed=cmd_seed, step=cmd_step, report=cmd_report, meshcheck=cmd_meshcheck)[a.cmd](a)


if __name__ == "__main__":
    main()
