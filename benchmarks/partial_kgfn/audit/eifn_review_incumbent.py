"""Audit check (issue 464): the EI incumbent ``orc/lpbf.incumbent`` on the same data, by rule.

``best_f`` is the largest *plug-in* objective at the evaluated points: node means pushed through
the network, then the window objective, averaged over configurations. EI's samples are the
objective of *sampled* node values. This compares, on identical data and identical NUTS draws:

- ``plug (a)``: the rule as arm (a) applies it (8 configurations, averaged);
- ``plug (d)``: the rule as arm (d) applies it (one median model);
- ``MC (a)`` / ``MC (d)``: the largest Monte Carlo posterior mean of the objective at the
  evaluated points under the same model (what EI's samples average to; 512 samples per
  configuration);
- ``plug MAP`` / ``MC MAP``: the same for the MAP baseline's fit of the same data;

each next to the true objective at its own incumbent point and the best true evaluated value.

    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_incumbent init 0 47
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_incumbent state point 0 4
"""

from __future__ import annotations

import sys

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import init_models, setup_lpbf
from benchmarks.partial_kgfn.audit.eifn_review_state import load_state
from benchmarks.partial_kgfn.mcmc_network import point_estimate_model
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node


def rules(prob, X, Y, saas, map_seed_base: int) -> dict:
    data = mb.NodeData(prob, X, Y)
    arms = {"a": list(saas), "d": [point_estimate_model(m) for m in saas],
            "MAP": [fit_map_node(data.tX[k], data.tY[k], seed=map_seed_base + k) for k in range(prob.n_nodes)]}
    with torch.no_grad():
        true = prob.objective_true(X)
    out = {"true_best": float(true.max())}
    for name, models in arms.items():
        net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
        with torch.no_grad():
            plug = lpbf._plugin_objective(models, prob, X)
            mc = net.posterior(X, n_mc=512, seed=11).mean[:, 0]
        for tag, v in (("plug", plug), ("mc", mc)):
            i = int(v.argmax())
            out[f"{tag}_{name}"] = float(v.max())
            out[f"{tag}_{name}_true"] = float(true[i])
        out[f"gap_{name}"] = float((plug - mc)[plug.argmax()])  # plug-in minus MC mean at the plug-in incumbent
    return out


def show(rows: list[dict], f_star: float) -> None:
    t = lambda k: torch.tensor([r[k] for r in rows])  # noqa: E731
    print(f"{len(rows)} states; f* = {f_star:.5f}; mean best true evaluated value {float(t('true_best').mean()):.5f}")
    print("rule        mean incumbent   minus best true evaluated   minus truth at its own point   share above f*")
    for tag in ("plug", "mc"):
        for name in ("a", "d", "MAP"):
            v = t(f"{tag}_{name}")
            print(f"  {tag:4s} {name:4s} {float(v.mean()):.5f}        {float((v - t('true_best')).mean()):+.5f}                  "
                  f"{float((v - t(f'{tag}_{name}_true')).mean()):+.5f}                     {float((v > f_star).double().mean()):.2f}")
    for name in ("a", "d", "MAP"):
        g = t(f"gap_{name}")
        print(f"  plug-in minus MC mean at the plug-in incumbent, {name}: mean {float(g.mean()):+.5f}, "
              f"max {float(g.max()):+.5f}")


def main() -> None:
    prob = setup_lpbf()
    f_star = mb.optimum(prob)["f"]
    if sys.argv[1] == "init":
        lo, hi = int(sys.argv[2]), int(sys.argv[3])
        rows = []
        for seed in range(lo, hi + 1):
            X, Y, saas = init_models(prob, seed)
            rows.append(rules(prob, X, Y, saas, 100000 * seed - 100))
        show(rows, f_star)
        return
    arm, seed, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    X, Y, saas, models, hist = load_state(prob, arm, seed, b)
    r = rules(prob, X, Y, saas, 100000 * seed + 100 * (b - 1))
    print(f"arm {arm} seed {seed}, the state before step {b} ({X.shape[0]} points); file best_f {hist[b]['best_f']:.5f}; "
          f"f* {f_star:.5f}; best true evaluated {r['true_best']:.5f}")
    for name in ("a", "d", "MAP"):
        print(f"  {name:4s} plug-in incumbent {r[f'plug_{name}']:.5f} (truth there {r[f'plug_{name}_true']:.5f}); "
              f"MC-mean incumbent {r[f'mc_{name}']:.5f} (truth there {r[f'mc_{name}_true']:.5f}); "
              f"plug-in minus MC mean at the plug-in incumbent {r[f'gap_{name}']:+.5f}")


if __name__ == "__main__":
    main()
