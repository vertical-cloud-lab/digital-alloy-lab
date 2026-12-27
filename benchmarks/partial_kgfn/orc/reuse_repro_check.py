"""Does ``reuse_eifn.py``'s loop repeat the stored EIFN arm? (PR 468)

``reuse_eifn.py --arm new`` is the stored ``sample_around_best`` EIFN arm (job 16439780) run
through the new loop. On ORC and on a GitHub runner it repeats the stored seeds 0 and 1 bit for
bit for three evaluations, and then the refined recommendation recorded after the third differs
(everything else in that record still agrees). The cause is the memory layout of the node data,
not the method. After every evaluation the stored loop rebuilds each node's training data from
the full tables (``mcmc_batch.NodeData``), so a node's outputs are a strided view of the
10-column table. The new loop appends a row to the nodes that got data (``NodeData.add``), so
they are a contiguous copy, as the reuse arms need (a reuse adds rows to the six downstream nodes
only). The values are the same to the bit, but a reduction over a strided and over a contiguous
array can round differently, and NUTS turns a last-bit change into different draws. At the
third refit this changed the draws of nodes 4 and 5 (melt-pool width and depth) for seed 0 and
of node 9 (yield strength) for seed 1, and of no other node; the records after the first two
refits are identical either way. So the arms differ from the stored one by rounding, as a
different MCMC seed would, and not in what they do.

This script shows both halves on any machine, from the committed stored runs
(``results_pkgfn/pk_lpbf/eifn/q1/pending_sab_s025_seed{S}.json``):

1. *layout*: every node's third refit for each seed, from the stored run's evaluations, with
   the same values held as a strided view and as a contiguous copy;
2. *repeat*: the new loop for ``--evals`` evaluations with the stored layout (the node data
   rebuilt from the full tables after every evaluation, which the ``new`` arm allows because
   every node gets every row), each record compared field by field with the stored seed's.

Run from the repo root (about 100 s per evaluation on one core)::

    OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.reuse_repro_check --seed 1 --evals 6 \
        --out /tmp/repro_seed1.json
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402
from benchmarks.partial_kgfn import mcmc_network as mn  # noqa: E402
from benchmarks.partial_kgfn.orc import reuse_eifn as R  # noqa: E402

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
    prob = mb.problem()
    X0, Y0, _, _ = mb.initial_fit(prob, seed, args)
    hist = stored_history(seed)
    Xs = [torch.tensor(hist[b]["X"], dtype=torch.double) for b in (1, 2, 3)]
    X = torch.cat([X0] + Xs)
    Y = torch.cat([Y0] + [prob.evaluate(x) for x in Xs])
    assert all(float(Y[16 + i, 9]) == hist[1 + i]["y_final"][0] for i in range(3))
    data = mb.NodeData(prob, X, Y)
    out = {"tY_stride": list(data.tY[9].stride()), "tY_contiguous_stride": list(data.tY[9].contiguous().stride()),
           "values_equal": all(torch.equal(t, t.contiguous()) for t in data.tY), "max_draw_difference": {}}
    for k in range(prob.n_nodes):
        kw = dict(warmup_steps=args.warmup, num_samples=args.samples, thinning=args.thinning,
                  seed=100000 * seed + 100 * 3 + k)
        strided = R.draws_of(mn.fit_saas_node(data.tX[k], data.tY[k], **kw))
        contiguous = R.draws_of(mn.fit_saas_node(data.tX[k], data.tY[k].contiguous(), **kw))
        out["max_draw_difference"][k] = max(float(np.max(np.abs(np.asarray(strided[n]) - np.asarray(contiguous[n]))))
                                            for n in strided)
    return out


def repeat_check(seed: int, args, n_evals: int) -> list[dict]:
    """The new loop, node data in the stored layout, record by record against the stored seed."""
    run = R.Run("new", seed, args, None)
    orig_apply = run.apply

    def apply(kind, j, x, y):
        nodes = orig_apply(kind, j, x, y)
        assert kind == "new"
        run.data = mb.NodeData(run.prob, run.X, run.Y)  # the stored loop's layout
        return nodes

    run.apply = apply
    run.history.append(run.record(run.fit0, 0.0))
    while run.b < n_evals:
        run.step()
    hist = stored_history(seed)
    return [{"record": i, "differs": compare(run.history[i], hist[i]),
             "regret_refined": run.history[i]["regret_refined"], "stored": hist[i]["regret_refined"]}
            for i in range(len(run.history))]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--evals", type=int, default=6)
    p.add_argument("--out", required=True)
    p.add_argument("--skip-layout", action="store_true")
    p.add_argument("--layout-only", action="store_true")
    a = p.parse_args()
    R.setup()
    args = SimpleNamespace(**R.SETTINGS)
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
