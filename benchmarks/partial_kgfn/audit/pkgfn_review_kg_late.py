"""pKGFN review: how much of a late-state knowledge gradient is the estimator's drift.

For a posterior mean that is a martingale under the fantasies, the mean over fantasies of the
inner objective AT THE CURRENT MAXIMIZER equals its current value, so
``kg = E_f[max_x U_f(x)] - max_x U(x) >= E_f[U_f(x*)] - U(x*) = 0``. The port's equal-weight
mixture with plug-in means is not a martingale (disclosed), and it uses 8 fantasies. This prints,
for candidates of several groups at a real late state, the knowledge gradient the code returns
and its ``drift = mean_f U_f(x*) - U(x*)``, the part that would be zero for a martingale.
``kg - drift`` (>= 0 always) is what the inner maximum adds.

State: seed 0's long run at the budget (step 295), models rebuilt by ``pkgfn_review_rebuild``
(its cached NUTS draws; run that first), the run's logged recommendation as ``x_rec``, the
run's own seeds for step 296, the full 257-point inner set.

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_kg_late [seed] [groups] [step, default: the last step within the budget] [all: every candidate]
"""

from __future__ import annotations

import sys
import time

import torch
from botorch.utils.sampling import draw_sobol_normal_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn import pkgfn_lpbf as pk
from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.audit.pkgfn_review_kg import brute_kg
from benchmarks.partial_kgfn.audit.pkgfn_review_rebuild import rebuild
from benchmarks.partial_kgfn.mcmc_network import mixture_fantasy_condition, num_draws
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective


def kg_and_drift(models, prob, nodes, inputs, X_inner, z, cf, chunk, xi):
    with torch.no_grad():
        m0, v0 = pk.propagate_mean_var(models, prob, X_inner, batch_ndim=1)
        base = pk.expected_objective(prob, m0, v0, X_inner, xi).mean(dim=-2)  # G
        j = int(base.argmax())
        changed = pk.descendants(prob.dag, nodes)
        known = {k: (m0[..., k], v0.get(k)) for k in range(prob.n_nodes) if k not in changed}
        kg, drift, sd = [], [], []
        for i in range(0, inputs[nodes[0]].shape[0], chunk):
            mods = list(models)
            for k in nodes:
                mods[k] = mixture_fantasy_condition(models[k], inputs[k][i:i + chunk].unsqueeze(-2), z[k][:, :1], cf)
            m, v = pk.propagate_mean_var(mods, prob, X_inner, batch_ndim=3, known=known)
            val = pk.expected_objective(prob, m, v, X_inner, xi).mean(dim=-2)  # b x F x G
            mx = val.max(dim=-1).values  # b x F
            kg.append(mx.mean(dim=-1) - base[j])
            drift.append(val[..., j].mean(dim=-1) - base[j])
            sd.append(mx.std(dim=-1) / mx.shape[-1] ** 0.5)
        return torch.cat(kg), torch.cat(drift), torch.cat(sd)


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    which = sys.argv[2].split(",") if len(sys.argv) > 2 else ["mech", "density", "thermal", "energy"]
    run = c.long_runs()[seed]
    h = run["history"]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else max(i for i, e in enumerate(h) if e["cost"] <= run["budget"])
    prob, lin, models, _ = rebuild(seed, step, run, max_seconds=0.0)
    if models is None:
        raise SystemExit("run pkgfn_review_rebuild for this seed first")
    a = c.args()
    x_rec = torch.tensor(h[step]["x_refined"], dtype=torch.double)
    s = 1000 * seed + step + 1  # the run's seed for its next step
    C = num_draws(models[0])
    z = mb.fantasy_normals(a.fantasies, 1, prob.n_nodes, seed=s + 31)
    cf = torch.arange(a.fantasies) % C
    xi = draw_sobol_normal_samples(d=2, n=a.window_draws, dtype=torch.double, seed=s + 41)
    X_base = lin.completions(x_rec)
    with torch.no_grad():
        score = _plugin_objective(models, prob, X_base)
    X_inner = pk.inner_set(models, prob, X_base, x_rec, a.grid, a.inner_local, a.sab_sigma, s + 17)
    gen = torch.Generator().manual_seed(s)
    costs = pk.group_costs()
    nxt = h[step + 1] if step + 1 < len(h) else None
    print(f"seed {seed}, state after step {step} (cost {h[step]['cost']:.0f}); inner set {X_inner.shape[0]} points; "
          f"the run's next step chose {nxt['group'] if nxt else None}")
    for g, name in enumerate(pk.GROUPS):
        cands = pk.group_candidates(lin, g, x_rec, score, a.n_cand, a.sab_sigma, gen, sobol_seed=s + 1 + g)
        if name not in which or not cands:
            if name in which:
                print(f"  {name}: no candidates")
            continue
        every = len(sys.argv) > 4 and sys.argv[4] == "all"
        keep = cands if len(cands) <= 4 or every else [cands[i] for i in (0, 1, len(cands) - 2, len(cands) - 1)]
        nodes = pk.GROUP_NODES[g]
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in keep]) for k in nodes}
        t0 = time.perf_counter()
        kg, drift, se = kg_and_drift(models, prob, nodes, inputs, X_inner, z, cf, 2, xi)
        ref = pk.lpbf_group_kg(models, prob, nodes, inputs, X_inner, z, cf, 2, xi) if g >= 4 else kg
        logged = nxt["by_group"].get(name, {}).get("kg_per_cost") if nxt else None
        print(f"  {name} ({len(cands)} candidates, {len(keep)} shown, {[k for _, _, k in keep]}; {time.perf_counter() - t0:.0f} s): "
              f"kg {[f'{float(t):+.2e}' for t in kg]}; drift {[f'{float(t):+.2e}' for t in drift]}; "
              f"kg - drift {[f'{float(t):+.2e}' for t in kg - drift]}; s.e. of the fantasy mean {[f'{float(t):.1e}' for t in se]}; "
              f"max |mine - lpbf_group_kg| {float((kg - ref).abs().max()):.1e}; "
              f"the run's logged best kg for the group at its next step: {None if logged is None else f'{logged * costs[g]:+.2e}'}", flush=True)
        jb = int(kg.argmax())
        print(f"    {name}: candidates whose kg is all drift (the inner maximizer moves in no fantasy): "
              f"{int(((kg - drift).abs() <= 1e-15).sum())} of {len(keep)}; best kg {float(kg[jb]):+.3e} "
              f"(kg/cost {float(kg[jb]) / costs[g]:+.3e}), of which drift {float(drift[jb]):+.3e}", flush=True)
        if g >= 5:  # the two groups pkgfn_review_kg could not reach: explicit loops, 12 inner points
            Xs = X_inner[torch.linspace(0, X_inner.shape[0] - 1, 12).long()]
            ref = pk.lpbf_group_kg(models, prob, nodes, inputs, Xs, z, cf, 2, xi)
            brute = brute_kg(models, prob, nodes, inputs, Xs, z, cf, xi)
            print(f"    explicit loops on 12 inner points: max |code - loops| {float((ref - brute).abs().max()):.1e}")


if __name__ == "__main__":
    main()
