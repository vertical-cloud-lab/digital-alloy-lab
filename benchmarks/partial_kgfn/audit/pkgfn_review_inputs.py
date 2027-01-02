"""pKGFN review: what a node's GP is trained on when pKGFN adds a record.

1. Layout: for every design row and node, ``Lineages.node_input`` (the GP input pKGFN builds for a
   new record) equals the row ``utils.construct_obs_set`` built for EIFN's models from the same
   noisy full evaluation. So the two arms' training inputs have the same columns, in the same
   order, and take the parents' NOISY observations.
2. For every record a real run added (seed 0's long run), the GP input rebuilt from the result
   file uses the parents' logged ``obs`` values, never their ``true`` values: the largest
   difference between the two candidates is printed, and the one that matches the parents'
   observations is counted.
3. ``Lineages.evaluate`` uses the true (noiseless) upstream values to compute a record's own
   true values (measurement noise does not propagate), as ``LPBFNetwork.evaluate`` does for a
   full evaluation: checked by comparing the last group's truth along a full new lineage with
   ``evaluate_true`` at the same 13 inputs.

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_inputs
"""

from __future__ import annotations

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.orc.lpbf import install_lpbf
from benchmarks.partial_kgfn.pkgfn_lpbf import END, GROUP_INPUTS, GROUP_NODES, GROUPS, Lineages


def main() -> None:
    install_lpbf(window=True)
    prob = mb.problem()
    worst = 0.0
    for seed in range(4):
        X = draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=seed).squeeze(-2)
        Y = prob.evaluate(X)
        data = mb.NodeData(prob, X, Y)
        lin = Lineages.from_design(prob, X, Y)
        for i in range(16):
            for g, ks in enumerate(GROUP_NODES):
                parent = -1 if g == 0 else 7 * i + g - 1
                for k in ks:
                    xin = lin.node_input(k, parent, X[i, GROUP_INPUTS[g]])
                    worst = max(worst, float((xin - data.tX[k][i]).abs().max()))
                    assert float(data.tY[k][i]) == lin.obs[7 * i + g][k]
    print(f"1. design rows: max |Lineages.node_input - construct_obs_set row| over 4 seeds, 16 rows, 10 nodes: {worst:.1e}")

    run = c.long_runs()[0]
    rec = run["records"]
    n = uses_obs = 0
    gap = 0.0
    for j in range(112, len(rec)):
        q = rec[j]
        g = GROUPS.index(q["group"])
        obs, true = {}, {}
        r = q["parent"]
        while r >= 0:
            obs.update(rec[r]["obs"])
            true.update(rec[r]["true"])
            r = rec[r]["parent"]
        for k in GROUP_NODES[g]:
            for p in prob.parent_nodes[k]:
                n += 1
                gap = max(gap, abs(obs[str(p)] - true[str(p)]))
    # the run's own training inputs are not stored; rebuild them with the run's code path
    X = draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=0).squeeze(-2)
    Y = prob.evaluate(X)
    lin = Lineages.from_design(prob, X, Y)
    for j in range(112, len(rec)):
        q = rec[j]
        g = GROUPS.index(q["group"])
        own = torch.tensor(q["inputs"][END[g] - len(GROUP_INPUTS[g]):], dtype=torch.double)
        for k in GROUP_NODES[g]:
            xin = lin.node_input(k, q["parent"], own)
            na = len(prob.active_input_indices[k])
            par_obs = lin.lineage_obs(q["parent"]) if q["parent"] >= 0 else {}
            uses_obs += all(float(xin[na + i]) == par_obs[p] for i, p in enumerate(prob.parent_nodes[k]))
        lin.add(g, q["parent"], torch.tensor(q["inputs"], dtype=torch.double),
                {int(k): v for k, v in q["obs"].items()}, {int(k): v for k, v in q["true"].items()}, q["batch"])
    n_nodes = sum(len(GROUP_NODES[GROUPS.index(q["group"])]) for q in rec[112:])
    print(f"2. seed 0's long run: {n_nodes} node inputs built for {len(rec) - 112} new records; "
          f"{uses_obs} use the parents' logged observations; largest |obs - true| of a parent value used: {gap:.3f}")

    # 3. a full new lineage, group by group, against the full noiseless network
    g0 = torch.Generator().manual_seed(1)
    x = torch.rand(13, generator=g0, dtype=torch.double)
    lin = Lineages(prob)
    parent, tr = -1, {}
    for g in range(7):
        own = x[GROUP_INPUTS[g]]
        o, t = lin.evaluate(g, parent, own)
        tr.update(t)
        parent = lin.add(g, parent, lin.new_prefix(g, parent, own), o, t, batch=1)
    with torch.no_grad():
        yt = prob.evaluate_true(x.unsqueeze(0))[0]
    print(f"3. a lineage evaluated group by group: max |truth - evaluate_true(x)| over the 10 nodes: "
          f"{max(abs(tr[k] - float(yt[k])) for k in range(10)):.1e}")


if __name__ == "__main__":
    main()
