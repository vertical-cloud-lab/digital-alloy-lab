"""How much search does the authors' pKGFN need here? Time and value of the inner optimizers.

On a saved state (default: the starting data of `kappa = 1`, seed 0), build the authors'
acquisition for each node group exactly as `get_suggested_node_and_input` does (8 fantasies,
64 inner samples, 21 discretization points from 10 Thompson-sample maximizers, 10 local points
and the posterior-mean maximizer), then optimize it with the authors' settings (10·d restarts
and 100·d raw samples, d = 7, one restart at a time) and with cheaper settings, on the same
acquisition object (same base samples). Reports wall time and the best value found per node
input (composition, lot, build), so the cost of every cut is measured, not assumed.

    /tmp/pkgfn-venv/bin/python check/bench_pkgfn_search.py --kappa 1 --seed 0 --items 3
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import torch  # noqa: E402

import pkgfn_authors as pa  # noqa: E402  (applies the adapter's patches)
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction  # noqa: E402
from botorch.sampling import SobolQMCNormalSampler  # noqa: E402
from partial_kgfn.acquisition.partial_kgfn import PartialKnowledgeGradientFN  # noqa: E402


def build(kappa, seed):
    truth = pa.AlloyTruth(kappa)
    problem = pa.AlloyNetworkProblem()
    torch.manual_seed(seed)
    d, lab = pa.policies.initial_data(truth, seed)
    X, Y = pa.node_data(d)
    model = pa.GaussianProcessNetwork(train_X=X, train_Y=Y, dag=problem.dag, active_input_indices=problem.active_input_indices,
                                      node_groups=problem.node_groups, problem=problem, noisy=False)
    model.inventory = d
    pa.fit_gp_network(model)
    return truth, problem, d, model


def acqf(model, problem, group, Xf, best_post_mean):
    mask = torch.zeros(problem.n_nodes, dtype=int)
    mask[group] = 1
    return PartialKnowledgeGradientFN(
        model=model, d=problem.dim, q=1, node_dim=problem.node_dims[group[0]], num_fantasies=8,
        X_fantasies_candidates=Xf, problem_bounds=problem.bounds, objective=pa.OBJECTIVE, X_evaluation_mask=mask,
        inner_sampler=SobolQMCNormalSampler(torch.Size([64])), current_value=best_post_mean,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kappa", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--items", type=int, default=3, help="node inputs (compositions, lots) to time per group")
    ap.add_argument("--settings", default="70:700:1,10:100:10,4:40:4,2:16:2", help="restarts:raw:batch_limit,...")
    ap.add_argument("--full-items", type=int, default=1, help="items timed at the authors' 70:700 setting")
    ap.add_argument("--groups", default="C,A,L", help="node groups to time, e.g. L")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    torch.set_num_threads(1)
    truth, problem, d, model = build(a.kappa, a.seed)
    t0 = time.time()
    best_design, best_post_mean = pa.rot.optimize_posterior_mean(model=model, problem=problem, objective=pa.OBJECTIVE)
    t_pm = time.time() - t0
    t0 = time.time()
    Xlo = pa.rot.generate_X_fantasies_candidates_RaLo(radius=0.2, no_random=0, no_local=10, problem=problem, best_design=best_design, include_best=True)
    Xts = pa.rot.generate_X_fantasies_candidates_TS(no_points=10, model=model, problem=problem, objective=pa.OBJECTIVE)
    t_ts = time.time() - t0
    Xf = torch.cat([Xts, Xlo])
    print(f"posterior-mean max {t_pm:.1f}s, discretization set (10 TS + 10 local + best) {t_ts:.1f}s", flush=True)
    settings = [tuple(int(v) for v in s.split(":")) for s in a.settings.split(",")]
    rows = []
    bounds = problem.bounds.double()
    for group, name in (([0, 1, 2], "C"), ([3], "A"), ([4], "L")):
        if name not in a.groups.split(","):
            continue
        acq = acqf(model, problem, group, Xf, best_post_mean)
        k = group[0]
        act = problem.active_input_indices[k]
        if name == "C":
            items = [None]
        else:
            Z = pa.available_parent_outputs(model, k)
            items = list(range(min(a.items, Z.shape[0])))
        for i in items:
            for (R, raw, bl) in settings:
                if (R, raw) == (70, 700) and (i or 0) >= a.full_items:
                    continue  # the authors' setting is slow; time it on the first item(s) only
                torch.manual_seed(1234)
                t0 = time.time()
                if name == "C":
                    f, bb = acq, bounds[:, act]
                else:
                    nfix = Z.shape[-1]
                    f = FixedFeatureAcquisitionFunction(acq_function=acq, d=acq.node_dim, columns=list(range(acq.node_dim - nfix, acq.node_dim)), values=Z[i])
                    bb = bounds[:, act]
                cand, val = pa._optimize_acqf(acq_function=f, bounds=bb, q=1, num_restarts=R, raw_samples=raw, return_best_only=True,
                                              options={"batch_limit": bl, "init_batch_limit": min(raw, pa.INIT_CHUNK)})
                dt = time.time() - t0
                row = {"group": name, "item": i, "restarts": R, "raw": raw, "batch_limit": bl, "seconds": round(dt, 2),
                       "best_kg": float(val), "x": [round(float(v), 5) for v in cand.reshape(-1)]}
                rows.append(row)
                print(json.dumps(row), flush=True)
                if a.out:  # write as we go, so a killed run keeps its rows
                    Path(a.out).write_text(json.dumps({"t_posterior_mean_s": t_pm, "t_discretization_s": t_ts, "rows": rows}, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps({"t_posterior_mean_s": t_pm, "t_discretization_s": t_ts, "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
