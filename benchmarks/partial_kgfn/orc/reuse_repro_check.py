"""Does ``eifn_lpbf.run``'s loop repeat the stored EIFN arm? (PR 468)

``eifn_lpbf.run("new", ...)`` (``orc/reuse_eifn.py --arm new``) is the stored
``sample_around_best`` EIFN arm (job 16439780) run through the loop that also runs the reuse arms.
An earlier version of that loop appended each evaluation's row to the node data. It repeated the
stored seeds 0 and 1 bit for bit for three evaluations, and then the refined recommendation
recorded after the third differed. The cause was the memory layout of the node data, not the
method. The stored loop rebuilt each node's training data from the full tables after every
evaluation, so a node's outputs were a strided view of the 10-column table, while appended rows
are a contiguous copy. The values are the same to the bit, but a reduction over a strided and
over a contiguous array can round differently, and NUTS turns a last-bit change into different
draws. At the third refit this changed the draws of nodes 4 and 5 (melt-pool width and depth)
for seed 0 and of node 9 (yield strength) for seed 1. The ``new`` arm now rebuilds the node data
from the full tables, as the stored loop did; the reuse arms append rows, since a reuse adds
rows to the six downstream nodes only.

This script shows both halves on any machine, from the committed stored runs
(``results_pkgfn/pk_lpbf/eifn/q1/pending_sab_s025_seed{S}.json``):

1. *layout*: every node's third refit for each seed, from the stored run's evaluations, with
   the same values held as a strided view and as a contiguous copy;
2. *repeat*: the ``new`` arm for ``--evals`` evaluations, each record compared field by field
   with the stored seed's.

Run from the repo root (about 100 s per evaluation on one core)::

    OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.reuse_repro_check --seed 1 --evals 6 \
        --out /tmp/repro_seed1.json
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import time
import warnings
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.eifn_lpbf import C_LPBF, SETTINGS, run  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402
from benchmarks.partial_kgfn.saas_network import draws_of, fit_node, initial_fit, node_data  # noqa: E402

torch.set_default_dtype(torch.double)
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
STORED = HERE / "results_pkgfn" / "pk_lpbf" / "eifn" / "q1"
TIMINGS = ("acq_seconds", "fit_seconds", "wall")


def stored_history(seed: int) -> list[dict]:
    p = STORED / f"pending_sab_s025_seed{seed}.json"
    data = json.loads(p.read_text()) if p.exists() else json.loads(gzip.decompress(Path(f"{p}.gz").read_bytes()))
    return data["history"]


def compare(a: dict, b: dict) -> list[str]:
    """Fields of record ``a`` that differ from ``b`` (timings aside), with the largest difference."""
    out = []
    for k in sorted(set(a) & set(b)):
        if k in TIMINGS:
            continue
        try:
            xa, xb = np.asarray(a[k], float), np.asarray(b[k], float)
            if xa.shape != xb.shape:
                out.append(f"{k} (shape)")
            elif not np.array_equal(xa, xb):
                out.append(f"{k} (max |d| {np.max(np.abs(xa - xb)):.3g})")
        except (TypeError, ValueError):
            if a[k] != b[k]:
                out.append(k)
    return out


def layout_check(seed: int, args) -> dict:
    """Every node's refit after the stored run's third evaluation, its outputs strided (as the
    stored loop holds them) and contiguous (as the new loop does): the largest change in a draw."""
    prob = LPBFNetwork()
    X0, Y0, _, _ = initial_fit(prob, seed, C_LPBF)
    hist = stored_history(seed)
    Xs = [torch.tensor(hist[b]["X"], dtype=torch.double) for b in (1, 2, 3)]
    X = torch.cat([X0] + Xs)
    Y = torch.cat([Y0] + [prob.evaluate(x) for x in Xs])
    assert all(float(Y[16 + i, 9]) == hist[1 + i]["y_final"][0] for i in range(3))
    tX, tY = node_data(prob, X, Y)
    out = {"tY_stride": list(tY[9].stride()), "tY_contiguous_stride": list(tY[9].contiguous().stride()),
           "values_equal": all(torch.equal(t, t.contiguous()) for t in tY), "max_draw_difference": {}}
    for k in range(prob.n_nodes):
        kw = dict(seed=100000 * seed + 100 * 3 + k, warmup=args.warmup, samples=args.samples,
                  thinning=args.thinning)
        strided = draws_of(fit_node(tX[k], tY[k], **kw))
        contiguous = draws_of(fit_node(tX[k], tY[k].contiguous(), **kw))
        out["max_draw_difference"][k] = max(float(np.max(np.abs(np.asarray(strided[n]) - np.asarray(contiguous[n]))))
                                            for n in strided)
    return out


def repeat_check(seed: int, args, n_evals: int) -> list[dict]:
    """The ``new`` arm of ``eifn_lpbf.run`` (node data in the stored layout), record by record
    against the stored seed."""
    history = run("new", seed, args, max_evals=n_evals)["history"]
    hist = stored_history(seed)
    return [{"record": i, "differs": compare(history[i], hist[i]),
             "regret_refined": history[i]["regret_refined"], "stored": hist[i]["regret_refined"]}
            for i in range(len(history))]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--evals", type=int, default=6)
    p.add_argument("--out", required=True)
    p.add_argument("--skip-layout", action="store_true")
    p.add_argument("--layout-only", action="store_true")
    a = p.parse_args()
    args = SimpleNamespace(**SETTINGS)
    t0 = time.perf_counter()
    res = {"seed": a.seed, "evals": a.evals, "threads": torch.get_num_threads()}
    if not a.skip_layout:
        res["layout"] = layout_check(a.seed, args)
        print(f"seed {a.seed} layout: {res['layout']}", flush=True)
    if a.layout_only:
        Path(a.out).write_text(json.dumps(res, indent=1))
        return
    res["repeat"] = repeat_check(a.seed, args, a.evals)
    for r in res["repeat"]:
        print(f"seed {a.seed} record {r['record']}: " + ("identical" if not r["differs"] else "; ".join(r["differs"])),
              flush=True)
    res["identical"] = all(not r["differs"] for r in res["repeat"])
    res["seconds"] = time.perf_counter() - t0
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(f"seed {a.seed}: {'all records identical' if res['identical'] else 'records differ'} "
          f"({res['seconds']:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
