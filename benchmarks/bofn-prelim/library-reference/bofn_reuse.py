"""BOFN with powder reuse from BoTorch's own functions (issue 655, planner 4).

Each step chooses, by network expected improvement per dollar, between
- a new alloy carried through all four stages ($4,210), with the design found by
  `optimize_acqf` over the whole 7-D box, and
- a reprint of an existing powder lot plus its tensile test ($2,700), with the lot and its
  laser settings found by `optimize_acqf_mixed` over one fixed-feature set per lot
  (composition and atomizer setting fixed, power and speed free).

The acquisition is `qLogExpectedImprovement` on the network posterior (`network.GPNetwork`)
with a `GenericMCObjective` that subtracts the known mineral burden, 128 Sobol QMC samples
and `best_f` = the best tested objective. Optimizer settings are Ax's defaults for
`optimize_acqf` (20 restarts, 1,024 raw samples).

Custom code, one line each:
- the network model (`network.py`): BoTorch has no function-network model;
- per-dollar comparison of the two options (log EI minus log cost): BoTorch's cost-aware
  utilities are for multi-fidelity KG, not for a choice between discrete item types;
- running the choice through `bofn_alloy.Lab`: the lab's inventory and costs are this
  benchmark's.
"""

from __future__ import annotations

import math
import time

import torch
from botorch.acquisition import qLogExpectedImprovement
from botorch.acquisition.objective import GenericMCObjective
from botorch.optim import optimize_acqf, optimize_acqf_mixed
from botorch.sampling import SobolQMCNormalSampler

import network
from bofn_alloy import COMP, COSTS, IA, IPV, ORDER
from common import initial, run_record, versions

NUM_RESTARTS, RAW_SAMPLES, MC = 20, 1024, 128
BOUNDS = torch.stack([torch.zeros(7), torch.ones(7)]).double()
COST_NEW = COSTS["C"] + COSTS["A"] + COSTS["L"] + COSTS["T"]
COST_REUSE = COSTS["L"] + COSTS["T"]


def choose(net, d, left, it, seed):
    best_f = max(v for _, v in d.full)
    acq = qLogExpectedImprovement(
        model=net, best_f=best_f,
        sampler=SobolQMCNormalSampler(sample_shape=torch.Size([MC]), seed=1000 * seed + it),
        objective=GenericMCObjective(network.objective_fn),
    )
    opts = []
    if COST_NEW <= left:
        x, v = optimize_acqf(acq, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES)
        opts.append(("full", float(v) - math.log(COST_NEW), x.reshape(-1).detach(), float(v), -1))
    if COST_REUSE <= left and d.lots:
        ffl = [{**{i: float(L["c"][i]) for i in range(4)}, IA: float(L["a"])} for L in d.lots]
        x, v = optimize_acqf_mixed(acq, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES, fixed_features_list=ffl)
        x = x.reshape(-1).detach()
        lot = next(i for i, L in enumerate(d.lots) if torch.allclose(L["c"], x[COMP]) and abs(L["a"] - float(x[IA])) < 1e-9)
        opts.append(("reuse", float(v) - math.log(COST_REUSE), x, float(v), lot))
    return opts


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
    torch.manual_seed(seed)
    network.FIT_LOG.update(calls=0, failures=0)
    truth, d, lab = initial(kappa, seed)
    net = network.GPNetwork(d)
    rec = run_record(d)
    rec.add("init")
    it = 0
    while d.spent + COST_REUSE <= budget:
        it += 1
        t0 = time.time()
        opts = choose(net, d, budget - d.spent, it, seed)
        if not opts:
            break
        kind, score, x, logei, lot = max(opts, key=lambda o: o[1])
        t_acq = time.time() - t0
        if kind == "reuse":
            lab.tensile(lab.print_(lot, x[IPV]))
            changed = ["rho", "U"]
        else:
            new_alloy = tuple(round(float(v), 6) for v in x[COMP]) not in d.calphad
            lab.full_eval(x)
            changed = (["s", "f", "g"] if new_alloy else []) + ["q", "rho", "U"]
        net.refit(d, changed)
        rec.add(kind, x=x, extra={
            "lot": lot, "log_ei": logei, "log_ei_per_dollar": {o[0]: o[1] for o in opts},
            "t_acq_s": round(t_acq, 2), "t_step_s": round(time.time() - t0, 2),
        })
        log(f"bofn_reuse k{kappa:g} s{seed} it {it:2d} {kind:5s} ${d.spent:7.0f} best {rec.rows[-1]['best_validated']:.4f} logEI {logei:.2f} {time.time() - t0:.1f}s")
        if ckpt_dir is not None and it % 5 == 0:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            torch.save({"it": it, "node_gp_state": net.state(), "obs": d.obs, "lots": d.lots, "builds": d.builds}, ckpt_dir / f"it{it:03d}.pt")
    out = rec.result("bofn_reuse_lib", kappa, seed, budget)
    out["settings"] = {"num_restarts": NUM_RESTARTS, "raw_samples": RAW_SAMPLES, "mc_samples": MC, "acqf": "qLogExpectedImprovement"}
    out["gp_fits"] = dict(network.FIT_LOG)
    out["versions"] = versions()
    return out


if __name__ == "__main__":
    import argparse

    from common import run_cells

    ap = argparse.ArgumentParser()
    ap.add_argument("--kappas", nargs="+", type=float, default=[1.0])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    run_cells("bofn_reuse_lib", run, a.kappas, a.seeds, a.workers)
