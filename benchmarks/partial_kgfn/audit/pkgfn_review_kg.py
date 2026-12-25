"""pKGFN review: the knowledge gradient's arithmetic, against independent computations.

On seed 0's initial models (the state every arm starts from):

1. ``mixture_fantasy_condition``: the fantasy value and each configuration's updated mean and
   variance at the fantasized point, against the closed form for one new observation
   (``m + v / (v + s2) (y - m)``, ``v - v^2 / (v + s2)``) built from the unconditioned
   posterior. This also checks that raw inputs and raw outcomes are what
   ``condition_on_observations`` expects here (a double or missing transform would break it),
   and that the fantasies carry the fitted observation noise.
2. ``propagate_mean_var`` against ``propagate_mean`` (the recommendation's code path).
3. ``lpbf_group_kg`` against an explicit loop over candidates, fantasies and inner points
   (no broadcasting, nothing skipped as "known"), with the plug-in window and with the
   window in expectation; and its invariance to ``chunk``.

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_kg
"""

from __future__ import annotations

import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel as BM
from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn import pkgfn_lpbf as pk
from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.lpbf_problem import PENALTY, violation
from benchmarks.partial_kgfn.mcmc_network import mixture_fantasy_condition, num_draws, topological_order
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective, refine_recommendation_obj


def check_condition(models, k: int, P: torch.Tensor, z: torch.Tensor, cf: torch.Tensor) -> None:
    model = models[k]
    C, F, d = num_draws(model), z.shape[0], P.shape[-1]
    with torch.no_grad():
        x = P.reshape(1, 1, d).expand(C, 1, d)
        lat = BM.posterior(model, x)
        noisy = BM.posterior(model, x, observation_noise=True)
        m, v, vn = lat.mean[:, 0, 0], lat.variance[:, 0, 0], noisy.variance[:, 0, 0]
        y = m[cf] + vn[cf].sqrt() * z[:, 0]  # F
        mean_exp = m + (v / vn) * (y.unsqueeze(-1) - m)  # F x C
        var_exp = (v - v ** 2 / vn).expand(F, C)
        fm, ll = mixture_fantasy_condition(model, P.reshape(1, 1, d), z, cf, return_loglik=True)
        post = BM.posterior(fm, P.reshape(1, 1, 1, 1, d).expand(1, F, C, 1, d))
        mean_got, var_got = post.mean[0, :, :, 0, 0], post.variance[0, :, :, 0, 0]
        ll_exp = torch.distributions.Normal(m, vn.sqrt()).log_prob(y.unsqueeze(-1))  # F x C
    print(f"  node {k}: sd of the node's observations (fitted noise) {float((vn - v).sqrt().mean()):.4f} "
          f"(problem's {float(mb.problem().noise_sd[k]):.4f}); latent sd at P {float(v.sqrt().mean()):.4f}; "
          f"max |mean - closed form| {float((mean_got - mean_exp).abs().max()):.1e}, "
          f"max |var - closed form| {float((var_got - var_exp).abs().max()):.1e}, "
          f"max |loglik - closed form| {float((ll[0] - ll_exp).abs().max()):.1e}; "
          f"mean shift at P over fantasies, sd {float((mean_got - m).std()):.4f}")


def brute_kg(models, prob, nodes, inputs, X_inner, z, cf, xi) -> torch.Tensor:
    """The knowledge gradient by explicit loops. Every node is evaluated again for every
    candidate, fantasy and inner point; configurations stay a batch dimension."""
    C = num_draws(models[0])
    order = topological_order(prob.dag)

    def value(mods, batch):  # max over the inner set of the configuration-averaged objective
        best = -float("inf")
        for x in X_inner:
            out, var = {}, {}
            for k in order:
                a = x[list(prob.active_input_indices[k])].expand(C, -1)
                par = [out[j] for j in prob.parent_nodes[k]]
                xin = torch.cat([a] + [p.unsqueeze(-1) for p in par], dim=-1)  # C x d_k
                mdl = mods[k]
                if mdl is models[k]:
                    post = BM.posterior(mdl, xin.unsqueeze(-2))
                    out[k], var[k] = post.mean[:, 0, 0], post.variance[:, 0, 0]
                else:  # a fantasy model, batch 1 x 1 x C
                    post = BM.posterior(mdl, xin.reshape(1, 1, C, 1, -1))
                    out[k], var[k] = post.mean[0, 0, :, 0, 0], post.variance[0, 0, :, 0, 0]
            if xi is None:
                viol = violation(out[4], out[5], x[8].expand(C))
            else:
                w = out[4].unsqueeze(-1) + var[4].clamp_min(0).sqrt().unsqueeze(-1) * xi[:, 0]
                dd = out[5].unsqueeze(-1) + var[5].clamp_min(0).sqrt().unsqueeze(-1) * xi[:, 1]
                viol = violation(w, dd, x[8].expand(w.shape)).mean(dim=-1)
            best = max(best, float((out[9] - PENALTY * viol).mean()))
        return best

    with torch.no_grad():
        base = value(models, False)
        B = inputs[nodes[0]].shape[0]
        out = []
        for b in range(B):
            tot = 0.0
            for f in range(z[nodes[0]].shape[0]):
                mods = list(models)
                for k in nodes:
                    mods[k] = mixture_fantasy_condition(models[k], inputs[k][b].reshape(1, 1, -1),
                                                        z[k][f:f + 1, :1], cf[f:f + 1])
                tot += value(mods, True)
            out.append(tot / z[nodes[0]].shape[0] - base)
    return torch.tensor(out)


def main() -> None:
    prob, X, Y, models, f_star = c.lpbf_state(0)
    C = num_draws(models[0])
    F = 8
    seed = 1
    z = mb.fantasy_normals(F, 1, prob.n_nodes, seed=seed + 31)
    cf = torch.arange(F) % C
    print(f"configurations {C}, fantasies {F}, configuration of each fantasy {cf.tolist()}")

    print("1. mixture_fantasy_condition against the closed form:")
    data = mb.NodeData(prob, X, Y)
    g = torch.Generator().manual_seed(0)
    for k in (0, 4, 7, 9):
        lo, hi = data.tX[k].min(0).values, data.tX[k].max(0).values
        P = lo + (hi - lo) * torch.rand(data.tX[k].shape[-1], generator=g, dtype=torch.double)
        check_condition(models, k, P, z[k][:, :1], cf)

    print("2. propagate_mean_var against propagate_mean:")
    Xs = draw_sobol_samples(bounds=prob.bounds, n=24, q=1, seed=7).squeeze(-2)
    with torch.no_grad():
        m0, v0 = pk.propagate_mean_var(models, prob, Xs, batch_ndim=1)
        a = pk.expected_objective(prob, m0, v0, Xs, None).mean(dim=-2)
        b = _plugin_objective(models, prob, Xs)
    print(f"  max |difference| of the configuration-averaged plug-in objective over 24 points: {float((a - b).abs().max()):.1e}")

    print("3. lpbf_group_kg against explicit loops (12 inner points, 3 candidates a group):")
    lin = pk.Lineages.from_design(prob, X, Y)
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    x_rec = refine_recommendation_obj(models, prob, torch.cat([grid, X]), n_starts=3)
    X_base = lin.completions(x_rec)
    with torch.no_grad():
        score = _plugin_objective(models, prob, X_base)
    X_inner = pk.inner_set(models, prob, X_base, x_rec, 6, 5, 0.025, seed + 17)
    xi = draw_sobol_normal_samples(d=2, n=16, dtype=torch.double, seed=seed + 41)
    gen = torch.Generator().manual_seed(seed)
    for gi, name in enumerate(pk.GROUPS[:5]):
        cands = pk.group_candidates(lin, gi, x_rec, score, 16, 0.025, gen, sobol_seed=seed + 1 + gi)
        cands = [cands[0], cands[len(cands) // 2], cands[-1]]
        nodes = pk.GROUP_NODES[gi]
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in nodes}
        for label, w in (("plug-in window", None), ("expected window", xi)):
            ref = pk.lpbf_group_kg(models, prob, nodes, inputs, X_inner, z, cf, 2, w)
            one = pk.lpbf_group_kg(models, prob, nodes, inputs, X_inner, z, cf, 1, w)
            brute = brute_kg(models, prob, nodes, inputs, X_inner, z, cf, w)
            print(f"  {name:8s} {label:15s}: kg {[f'{float(t):+.3e}' for t in ref]}; "
                  f"max |chunk 2 - chunk 1| {float((ref - one).abs().max()):.1e}; "
                  f"max |code - loops| {float((ref - brute).abs().max()):.1e}", flush=True)


if __name__ == "__main__":
    main()
