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
import os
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
N_DEFAULT = 4  # searches of the same acquisition from default (Sobol-only) raw samples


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
    # SEARCH_MISS_QUICK=1: only the run's own seed and the default-start searches (the later states)
    quick = bool(os.environ.get("SEARCH_MISS_QUICK"))
    row["quick"] = quick
    for sd in [run_seed] + ([] if quick else list(range(1, N_OTHER + 1))):
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, args, sd, sequential=True, options=opts)
        row["searches"].append({"search_seed": sd, **score(x), "seconds": time.perf_counter() - t0,
                                "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())})
        print(f"seed {seed} step {b}: search seed {sd}: {row['searches'][-1]}", flush=True)
    row["strong"] = None
    if not quick:
        strong = argparse.Namespace(**{**s, "restarts": 16, "raw": 512})
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, strong, run_seed, sequential=True, options=opts)
        row["strong"] = {"restarts": 16, "raw": 512, **score(x), "seconds": time.perf_counter() - t0,
                         "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())}
        print(f"seed {seed} step {b}: 16 restarts: {row['strong']}", flush=True)
    # second session: the five searches above all take half of their raw samples around the best observed
    # points, so agreeing with each other does not show that they reach the maximum. The same acquisition
    # searched the way C's runs search it (Sobol raw samples only), from four seeds; and one search with
    # the published 4 restarts given 400 L-BFGS-B iterations instead of 100.
    row["default_starts"] = []
    for sd in range(11, 11 + N_DEFAULT):
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, args, sd, sequential=True, options=None)
        row["default_starts"].append({"search_seed": sd, **score(x), "seconds": time.perf_counter() - t0,
                                      "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())})
        print(f"seed {seed} step {b}: default starts, search seed {sd}: {row['default_starts'][-1]}", flush=True)
    row["longer"] = None
    if not quick:
        longer = argparse.Namespace(**{**s, "maxiter": 400})
        t0 = time.perf_counter()
        x = mb._opt(acq, prob, 1, longer, run_seed, sequential=True, options=opts)
        row["longer"] = {"maxiter": 400, **score(x), "seconds": time.perf_counter() - t0,
                         "max_abs_x_minus_file": float((x[0] - x_file[0]).abs().max())}
        print(f"seed {seed} step {b}: 400 iterations: {row['longer']}", flush=True)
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
    all_rows, rows = rows, [r for r in rows if r.get("strong")]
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
    more = [r for r in all_rows if r.get("default_starts")]
    if more:
        out += ["## The same acquisition searched from default raw samples, and with more iterations", "",
                "The five searches above take half of their raw samples around the best observed points, so their agreement",
                "shows that the search is steady, not that it reaches the maximum. For the states below the same acquisition",
                f"is also searched the way C's runs search it (Sobol raw samples only, {N_DEFAULT} seeds), and once with the",
                "published settings and 400 L-BFGS-B iterations instead of 100.", "",
                "| seed | step | rebuilt `best_f` minus the file's | `acq` reached: the published search | default raw samples, by seed | 400 iterations | "
                "`ref`: the published search | default raw samples | 400 iterations | true objective: published | default raw samples | 400 iterations |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        above, above_ref, spread, longer, gain, gain_ref = 0, 0, [], [], [], []
        for r in more:
            s0, ds, lo = r["searches"][0], r["default_starts"], r.get("longer")
            above += max(d["acq"] for d in ds) > s0["acq"] + 0.1
            # the same comparison on the 2048-sample reference, at the default-start pick that is best by `acq`
            d_best = max(ds, key=lambda d: d["acq"])
            above_ref += d_best["ref"] > s0["ref"] + 0.1
            gain.append(d_best["acq"] - s0["acq"])
            gain_ref.append(d_best["ref"] - s0["ref"])
            spread.append(max(d["acq"] for d in ds) - min(d["acq"] for d in ds))
            if lo:
                longer.append(lo["acq"] - s0["acq"])
            fmt_lo = (lambda k, f: format(lo[k], f)) if lo else (lambda k, f: "-")
            out.append(f"| {r['seed']} | {r['step']} | {r['best_f'] - r['best_f_file']:+.1e} | {s0['acq']:.2f} | "
                       f"{', '.join(f'{d['acq']:.2f}' for d in ds)} | {fmt_lo('acq', '.2f')} | "
                       f"{s0['ref']:.2f} | {', '.join(f'{d['ref']:.2f}' for d in ds)} | {fmt_lo('ref', '.2f')} | {s0['truth']:.4f} | "
                       f"{', '.join(f'{d['truth']:.4f}' for d in ds)} | {fmt_lo('truth', '.4f')} |")
        out += ["", f"At {above} of {len(more)} states a search from default raw samples reaches more than 0.1 above the published "
                f"pick ({above_ref} of {len(more)} on the 2048-sample reference at that pick). The best of the {N_DEFAULT} default-start "
                f"searches minus the published search: {np.mean(gain):+.2f} in log EI on average (range {np.min(gain):+.2f} to "
                f"{np.max(gain):+.2f}); on the reference {np.mean(gain_ref):+.2f} ({np.min(gain_ref):+.2f} to {np.max(gain_ref):+.2f}). "
                f"The default-start searches differ among themselves by {np.mean(spread):.2f} in log EI on average "
                f"(largest {np.max(spread):.2f})."
                + (f" 400 iterations reach {np.mean(longer):+.2f} more than 100 on average (largest gain {np.max(longer):+.2f}; "
                   f"{len(longer)} states)." if longer else ""), ""]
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
