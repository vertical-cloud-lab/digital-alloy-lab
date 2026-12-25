"""Audit check (issue 464): does the acquisition search of the EIFN arm that pKGFN is compared
with find the acquisition's maximum?

The arm is EIFN (a) with BoTorch's sample_around_best raw samples (sd 0.025), q = 1, in
``orc/results_pkgfn/pk_lpbf/eifn/q1/pending_sab_s025_seed*.json``. Its search is
``mcmc_batch._opt``: 4 restarts from 128 Sobol raw samples plus 128 perturbations of the best
observed points, 100 L-BFGS-B iterations, for 13 inputs.

For a state (seed, step) this script

1. rebuilds the data before the step from the file (observations are a fixed function of the
   inputs) and refits the ten nodes with the run's NUTS seeds; the rebuilt incumbent must
   equal the file's ``best_f``;
2. builds the acquisition function the run maximized (same model, incumbent and base samples);
3. runs the published search on it with the run's seed (this must return the file's pick) and
   with other seeds for the raw samples;
4. runs one search with 16 restarts and 512 + 512 raw samples;
5. scores every pick on the run's acquisition function, on a 2048-sample reference of it, and
   by the true objective.

A search that finds the maximum reaches the same value whatever its seed. Rows are appended to
``search_miss.jsonl``; ``--summary`` writes ``search_miss_output.md``.

Run from the repo root (about 4 minutes per state on a free core):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.search_miss 1 8
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.search_miss --summary
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "orc" / "results_pkgfn" / "pk_lpbf" / "eifn" / "q1"
ROWS = HERE / "search_miss.jsonl"
OUT = HERE / "search_miss_output.md"
N_OTHER = 3  # search seeds besides the run's own


def one_state(seed: int, b: int) -> dict:
    from benchmarks.partial_kgfn import mcmc_batch as mb
    from benchmarks.partial_kgfn.audit.eifn_review_common import setup_lpbf
    from benchmarks.partial_kgfn.mcmc_network import fit_saas_node
    from benchmarks.partial_kgfn.orc import lpbf
    from botorch.utils.sampling import draw_sobol_samples

    torch.set_num_threads(1)
    prob = setup_lpbf()
    run = json.loads((RUNS / f"pending_sab_s025_seed{seed}.json").read_text())
    s, hist = run["settings"], run["history"]
    assert b >= 2, "step 1 uses the cached initial fit of another folder"
    args = argparse.Namespace(**s)
    X0 = draw_sobol_samples(bounds=prob.bounds, n=s["n_init"], q=1, seed=seed).squeeze(-2)
    X = torch.cat([X0] + [torch.tensor(h["X"]) for h in hist[1:b]])
    Y = prob.evaluate(X)
    for i, h in enumerate(hist[1:b]):  # the recorded noisy yield strength of each step
        assert abs(float(Y[s["n_init"] + i, 9]) - h["y_final"][0]) < 1e-12
    data = mb.NodeData(prob, X, Y)
    t0 = time.perf_counter()
    models = [fit_saas_node(data.tX[k], data.tY[k], warmup_steps=s["warmup"], num_samples=s["samples"],
                            thinning=s["thinning"], seed=100000 * seed + 100 * (b - 1) + k)
              for k in range(prob.n_nodes)]
    fit_s = time.perf_counter() - t0
    best_f = lpbf.incumbent(models, prob, X)
    net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    run_seed = 1000 * seed + b
    acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=s["n_mc"], seed=run_seed, X_baseline=X)
    ref = mb.NetworkQLogEI(net, best_f=best_f, n_mc=2048, seed=555)
    opts = mb.sample_around_best_options(args)

    def score(x: torch.Tensor) -> dict:
        with torch.no_grad():
            return {"acq": float(acq(x.unsqueeze(0))), "ref": float(ref(x.unsqueeze(0))),
                    "truth": float(lpbf.true_final(prob, x))}

    x_file = torch.tensor(hist[b]["X"])
    row = {"seed": seed, "step": b, "n": int(X.shape[0]), "fit_seconds": fit_s,
           "best_f": best_f, "best_f_file": hist[b]["best_f"],
           "best_true_evaluated": float(lpbf.true_final(prob, X).max()), "f_star": run["f_star"],
           "file_pick": score(x_file), "searches": []}
    for sd in [run_seed] + list(range(1, N_OTHER + 1)):
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, args, sd, sequential=True, options=opts)
        row["searches"].append({"search_seed": sd, **score(x), "seconds": time.perf_counter() - t0,
                                "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())})
        print(f"seed {seed} step {b}: search seed {sd}: {row['searches'][-1]}", flush=True)
    strong = argparse.Namespace(**{**s, "restarts": 16, "raw": 512})
    t0 = time.perf_counter()
    x = mb._opt(acq, prob, 1, strong, run_seed, sequential=True, options=opts)
    row["strong"] = {"restarts": 16, "raw": 512, **score(x), "seconds": time.perf_counter() - t0,
                     "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())}
    print(f"seed {seed} step {b}: 16 restarts: {row['strong']}", flush=True)
    return row


def summary() -> None:
    rows = sorted((json.loads(line) for line in ROWS.read_text().splitlines() if line.strip()),
                  key=lambda r: (r["seed"], r["step"]))
    out = ["# Does the EIFN search find the acquisition's maximum? (written by `search_miss.py`)", "",
           "EIFN (a) with sample_around_best starts, the arm pKGFN is compared with. Each row is one state of a",
           "published run, rebuilt from its file; the acquisition function is the one the run maximized.",
           "`acq` is the run's 64-sample log EI at a pick, `ref` a 2048-sample reference of it.", "",
           "| seed | step | rebuilt `best_f` minus the file's | run's seed returns the file's pick (max abs difference) | "
           "`acq` reached: run's seed | other seeds | 16 restarts | `ref` at the picks: run's seed | other seeds | "
           "16 restarts | true objective at the picks: run's seed | other seeds | 16 restarts |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    miss_acq, miss_ref, miss_strong, miss_strong_ref, worst = [], [], [], [], 0
    for r in rows:
        s0, others, st = r["searches"][0], r["searches"][1:], r["strong"]
        best_acq = max([s["acq"] for s in r["searches"]] + [st["acq"]])
        best_ref = max([s["ref"] for s in r["searches"]] + [st["ref"]])
        miss_acq.append(best_acq - s0["acq"])
        miss_ref.append(best_ref - s0["ref"])
        miss_strong.append(st["acq"] - s0["acq"])
        miss_strong_ref.append(st["ref"] - s0["ref"])
        worst += s0["acq"] <= min(s["acq"] for s in others) and s0["acq"] < st["acq"]
        out.append(f"| {r['seed']} | {r['step']} | {r['best_f'] - r['best_f_file']:+.1e} | "
                   f"{s0['max_abs_x_minus_file']:.1e} | {s0['acq']:.2f} | "
                   f"{', '.join(f'{s['acq']:.2f}' for s in others)} | {st['acq']:.2f} | {s0['ref']:.2f} | "
                   f"{', '.join(f'{s['ref']:.2f}' for s in others)} | {st['ref']:.2f} | {s0['truth']:.4f} | "
                   f"{', '.join(f'{s['truth']:.4f}' for s in others)} | {st['truth']:.4f} |")
    n = len(rows)
    a, rf, sg, sr = (np.array(v) for v in (miss_acq, miss_ref, miss_strong, miss_strong_ref))
    out += ["",
            f"Over {n} states, the published search (the run's seed) ends below the best of the "
            f"{N_OTHER + 2} searches by {a.mean():.2f} in log EI on average (median {np.median(a):.2f}, "
            f"largest {a.max():.2f}); on the reference, by {rf.mean():.2f} (median {np.median(rf):.2f}, "
            f"largest {rf.max():.2f}). It is within 0.1 of the best at {int((a < 0.1).sum())} of {n} states.",
            f"The 16-restart search reaches {sg.mean():+.2f} more than the published one on average "
            f"(median {np.median(sg):+.2f}; higher at {int((sg > 0.01).sum())} of {n} states, lower at "
            f"{int((sg < -0.01).sum())}); on the reference {sr.mean():+.2f} (median {np.median(sr):+.2f}).",
            f"The published search is the worst of the five at {worst} of {n} states.", ""]
    OUT.write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summary()
    else:
        seed, b = int(sys.argv[1]), int(sys.argv[2])
        done = set()
        if ROWS.exists():
            done = {(r["seed"], r["step"]) for r in map(json.loads, filter(str.strip, ROWS.read_text().splitlines()))}
        if (seed, b) in done:
            print(f"skip seed {seed} step {b} (done)")
        else:
            row = one_state(seed, b)
            with ROWS.open("a") as f:
                f.write(json.dumps(row) + "\n")
