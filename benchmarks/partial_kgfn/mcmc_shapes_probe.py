"""Probe: how BoTorch handles SAASBO's MCMC dimension (issue 343).

Run from the repo root::

    python benchmarks/partial_kgfn/mcmc_shapes_probe.py | tee benchmarks/partial_kgfn/mcmc_shapes_probe_output.txt

Every model here is fitted with NUTS (``fit_fully_bayesian_model_nuts``), so the
numbers come from real hyperparameter posteriors, not synthetic draws. The probe
checks six things and prints PASS/FAIL for each claim:

A. Posterior and sample shapes of ``SaasFullyBayesianSingleTaskGP``, and how the
   sampler shares base samples across the MCMC draws.
B. Where MC acquisition functions reduce the MCMC dimension: they average the
   *utilities* over draws, not the samples.
C. ``X_pending`` gives the same values as appending the pending points to the batch.
D. Fantasies: the SAAS model has no ``fantasize``; ``ModelListGP.fantasize`` fails
   on it; the unbound ``FantasizeMixin.fantasize`` fails too; a five-line
   workaround (``fantasize_fully_bayesian``) works and matches per-draw conditioning.
E. ``GaussianProcessNetwork`` with SAAS nodes: the MCMC dimension multiplies at each
   node, and the network's ``rsample_from_base_samples`` ignores the base samples
   below the root nodes.
F. Issue 104: fantasizing a batch-independent multi-output GP, and a double input
   transform in ``GaussianProcessNetwork.condition_on_observations``.
"""

from __future__ import annotations

import sys
import time
import warnings
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)

import botorch  # noqa: E402
import gpytorch  # noqa: E402
import pyro  # noqa: E402
from botorch.acquisition import qExpectedImprovement, qLogExpectedImprovement  # noqa: E402
from botorch.models import ModelListGP, SingleTaskGP  # noqa: E402
from botorch.models.fully_bayesian import MCMC_DIM, SaasFullyBayesianSingleTaskGP  # noqa: E402
from botorch.models.model import FantasizeMixin  # noqa: E402
from botorch.models.transforms.input import Normalize  # noqa: E402
from botorch.models.transforms.outcome import Standardize  # noqa: E402
from botorch.sampling import SobolQMCNormalSampler  # noqa: E402
from botorch.utils.safe_math import fatmax, log_fatplus, logmeanexp  # noqa: E402

from benchmarks.partial_kgfn.dag import DAG  # noqa: E402
from benchmarks.partial_kgfn.gp_network import GaussianProcessNetwork  # noqa: E402
from benchmarks.partial_kgfn.mcmc_network import (  # noqa: E402
    fantasize_fully_bayesian,
    fit_saas_node,
)

RESULTS: list[tuple[str, bool]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def header(title: str) -> None:
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)


def toy_data(n: int, d: int, seed: int) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, generator=g)
    Y = torch.sin(4 * X[:, :1]) + 0.5 * torch.cos(3 * X[:, 1:2]) + 0.05 * torch.randn(n, 1, generator=g)
    return X, Y


def main() -> None:
    t0 = time.time()
    print(f"torch {torch.__version__}, botorch {botorch.__version__}, gpytorch {gpytorch.__version__}, "
          f"pyro {pyro.__version__}")
    X, Y = toy_data(12, 2, seed=0)
    saas = fit_saas_node(X, Y, warmup_steps=64, num_samples=64, thinning=4, seed=0)
    M = saas.num_mcmc_samples
    print(f"Fitted SaasFullyBayesianSingleTaskGP with NUTS on n=12, d=2: M = {M} draws")

    # ------------------------------------------------------------------ A
    header("A. Posterior and sample shapes")
    b, q, n_mc = 5, 3, 64
    Xt = torch.rand(b, q, 2, generator=torch.Generator().manual_seed(1))
    post = saas.posterior(Xt)
    sampler = SobolQMCNormalSampler(sample_shape=torch.Size([n_mc]), seed=0)
    samples = sampler(post)
    print(f"  model.batch_shape                 = {tuple(saas.batch_shape)}  (one GP per draw)")
    print(f"  MCMC_DIM                          = {MCMC_DIM}")
    print(f"  X                                 = {tuple(Xt.shape)}  (b x q x d)")
    print(f"  posterior.mean                    = {tuple(post.mean.shape)}  (b x M x q x 1)")
    print(f"  posterior.distribution.batch_shape= {tuple(post.distribution.batch_shape)}")
    print(f"  posterior.base_sample_shape       = {tuple(post.base_sample_shape)}")
    print(f"  posterior.batch_range             = {post.batch_range}")
    print(f"  posterior.mixture_mean            = {tuple(post.mixture_mean.shape)}  (b x q x 1)")
    print(f"  samples                           = {tuple(samples.shape)}  (n x b x M x q x 1)")
    print(f"  sampler.base_samples              = {tuple(sampler.base_samples.shape)}  (collapsed over b and M)")
    check("posterior inserts the draws at MCMC_DIM: mean is b x M x q x 1",
          post.mean.shape == torch.Size([b, M, q, 1]))
    check("samples are n x b x M x q x 1", samples.shape == torch.Size([n_mc, b, M, q, 1]))
    check("base samples are shared across t-batches and MCMC draws (common random numbers)",
          sampler.base_samples.shape == torch.Size([n_mc, 1, 1, q]))
    per_draw_mean = torch.stack(
        [SingleTaskGP.posterior(saas, Xt.unsqueeze(-3)).mean[:, m] for m in range(M)], dim=1
    )
    check("draw m of the posterior is the GP with hyperparameter draw m",
          torch.allclose(per_draw_mean, post.mean))

    # ------------------------------------------------------------------ B
    header("B. Where MC acquisition functions reduce the MCMC dimension")
    best_f = Y.quantile(0.75)  # an incumbent that leaves room for improvement
    Xb = torch.rand(16, 2, 2, generator=torch.Generator().manual_seed(2))
    for cls_name, cls in [("qExpectedImprovement", qExpectedImprovement),
                          ("qLogExpectedImprovement", qLogExpectedImprovement)]:
        sam = SobolQMCNormalSampler(sample_shape=torch.Size([256]), seed=0)
        acq = cls(model=saas, best_f=best_f, sampler=sam)
        val = acq(Xb).detach()
        s = sam(saas.posterior(Xb))[..., 0].detach()  # n x b x M x q (same base samples)
        if cls is qExpectedImprovement:
            per_util = (s.max(dim=-1).values - best_f).clamp_min(0)  # n x b x M
            util_avg = per_util.mean(dim=(0, 2))
            sample_avg = (s.mean(dim=2).max(dim=-1).values - best_f).clamp_min(0).mean(dim=0)
        else:
            # logei.py: log-improvement per q point, fatmax over q, logmeanexp over (MC, MCMC)
            log_u = fatmax(log_fatplus(s - best_f, tau=acq.tau_relu), dim=-1, tau=acq.tau_max)
            util_avg = logmeanexp(log_u, dim=(0, -1))
            s_bar = s.mean(dim=2)
            sample_avg = logmeanexp(fatmax(log_fatplus(s_bar - best_f, tau=acq.tau_relu), dim=-1,
                                           tau=acq.tau_max), dim=0)
        rel = ((sample_avg - val).abs() / val.abs().clamp_min(1e-12)).max().item()
        print(f"  {cls_name}: BoTorch value[0:4]           = {val[:4].numpy().round(5)}")
        print(f"  {cls_name}: mean of per-draw utility[0:4] = {util_avg[:4].numpy().round(5)}")
        print(f"  {cls_name}: utility of draw-averaged[0:4] = {sample_avg[:4].numpy().round(5)}")
        check(f"{cls_name} = average over (MC, MCMC) of the utility", torch.allclose(val, util_avg, atol=1e-10))
        check(f"{cls_name} != utility of samples averaged over draws first",
              not torch.allclose(val, sample_avg, rtol=1e-3), f"max rel. diff {rel:.3f}")
    print("  Code: monte_carlo.py:257-262 adds dim -1 (the MCMC dim after the q reduction) to the")
    print("  sample reduction when is_ensemble(model); logei.py:134 swaps mean for logmeanexp.")

    # ------------------------------------------------------------------ C
    header("C. X_pending vs. appending the pending points to the batch")
    Xp = torch.rand(2, 2, generator=torch.Generator().manual_seed(3))
    Xc = torch.rand(8, 1, 2, generator=torch.Generator().manual_seed(4))
    for cls_name, cls in [("qExpectedImprovement", qExpectedImprovement),
                          ("qLogExpectedImprovement", qLogExpectedImprovement)]:
        sam = SobolQMCNormalSampler(sample_shape=torch.Size([128]), seed=0)
        acq = cls(model=saas, best_f=best_f, sampler=sam)
        joint = acq(torch.cat([Xc, Xp.expand(8, 2, 2)], dim=-2)).detach()
        acq.set_X_pending(Xp)
        pend = acq(Xc).detach()
        check(f"{cls_name}: value with X_pending == value on [X, X_pending]",
              torch.allclose(joint, pend, atol=1e-12))
    print("  Code: utils/transforms.py:398-399 concatenates X_pending to X before forward;")
    print("  optim/optimize.py:262-320 (sequential=True) re-sets X_pending after each pick.")
    print("  So pending points are sampled jointly with the candidate from the same posterior")
    print("  (Balandat et al. 2020, App. F.2); no fantasy model is built.")

    # ------------------------------------------------------------------ D
    header("D. Fantasies with a fully Bayesian model")
    check("SaasFullyBayesianSingleTaskGP has no fantasize()", not hasattr(saas, "fantasize"))
    check("SaasFullyBayesianSingleTaskGP is not a FantasizeMixin", not isinstance(saas, FantasizeMixin))
    sam_f = SobolQMCNormalSampler(sample_shape=torch.Size([4]), seed=0)
    Xf = torch.rand(3, 1, 2, generator=torch.Generator().manual_seed(5))
    saas2 = fit_saas_node(X, -Y, warmup_steps=64, num_samples=64, thinning=4, seed=1)
    try:
        ModelListGP(saas, saas2).fantasize(Xf, sam_f)
        ok, msg = False, "no error"
    except AttributeError as e:
        ok, msg = True, str(e)
    check("ModelListGP(saas, saas).fantasize raises AttributeError", ok, msg)
    try:
        FantasizeMixin.fantasize(saas, Xf, sam_f)
        ok, msg = False, "no error"
    except RuntimeError as e:
        ok, msg = True, str(e).split("!")[0]
    check("unbound FantasizeMixin.fantasize(saas, ...) fails", ok, msg)
    print("    Why: Y_fantasized is F x b x M x q x 1, X is b x q x d, and")
    print("    fully_bayesian.py:1044-1048 calls X.repeat(*Y.shape[:-2], 1, 1), which tiles the b")
    print("    dimension M times (b*M rows) instead of inserting a draw dimension.")
    fm = fantasize_fully_bayesian(saas, Xf, sam_f)
    print(f"  fantasize_fully_bayesian: train_inputs {tuple(fm.train_inputs[0].shape)}"
          f" (F x b x M x (n+q) x d); batch_shape property reports {tuple(fm.batch_shape)}")
    X_new = torch.rand(3, 2, 2, generator=torch.Generator().manual_seed(6))
    fpost = fm.posterior(X_new)
    print(f"  fantasy posterior mean at b x q' x d: {tuple(fpost.mean.shape)}  (F x b x M x q' x 1)")
    # Reference: condition the GP of draw m on its own fantasy, one at a time.
    Yf = sam_f(saas.posterior(Xf, observation_noise=True))  # F x b x M x q x 1
    f_idx, b_idx, m_idx = 2, 1, M - 1
    from benchmarks.partial_kgfn.mcmc_network import subset_draws

    one = subset_draws(saas, torch.tensor([m_idx]))
    _ = one.posterior(Xf[b_idx])  # gpytorch needs the prediction caches before conditioning
    ref = one.condition_on_observations(X=Xf[b_idx], Y=Yf[f_idx, b_idx, m_idx])
    ref_mean = ref.posterior(X_new[b_idx]).mean[0]
    check("fantasize_fully_bayesian matches conditioning draw m on its own fantasy",
          torch.allclose(fpost.mean[f_idx, b_idx, m_idx], ref_mean, atol=1e-8))
    ml_f = ModelListGP(*[fantasize_fully_bayesian(m, Xf, sam_f) for m in (saas, saas2)])
    check("per-model fantasies give a working ModelListGP of SAAS models",
          ml_f.posterior(X_new).mean.shape == torch.Size([4, 3, M, 2, 2]),
          f"posterior mean {tuple(ml_f.posterior(X_new).mean.shape)}")

    # ------------------------------------------------------------------ E
    header("E. GaussianProcessNetwork with SAAS nodes")
    K = 3
    g = torch.Generator().manual_seed(7)
    Xn = torch.rand(14, K, generator=g)
    Yn = torch.empty(14, K)
    for k in range(K):
        prev = Yn[:, k - 1] if k else 0.0
        Yn[:, k] = torch.sin(3 * Xn[:, k] + prev)
    tx = [Xn[:, [0]]] + [torch.cat([Xn[:, [k]], Yn[:, [k - 1]]], -1) for k in range(1, K)]
    nodes = [fit_saas_node(tx[k], Yn[:, [k]], warmup_steps=48, num_samples=32, thinning=4, seed=10 + k)
             for k in range(K)]
    Mk = nodes[0].num_mcmc_samples
    dag = DAG([[]] + [[k - 1] for k in range(1, K)])
    aii = [[k] for k in range(K)]
    x = torch.rand(2, 1, K, generator=g)  # b x q x d
    shapes = []
    out = None
    for k in range(K):
        if out is None:
            xin = x[..., [k]]
            out = nodes[k].posterior(xin).rsample(torch.Size([8]))[..., 0]  # n x b x M x q
        else:
            par = out.unsqueeze(-1)  # n x b x (M,)*k x q x 1
            x_k = x[..., [k]].reshape(x.shape[:-2] + (1,) * k + x.shape[-2:-1] + (1,))
            xin = torch.cat([x_k.expand(par.shape), par], dim=-1)
            out = nodes[k].posterior(xin).mean[..., 0]  # BoTorch's own broadcasting
        shapes.append(tuple(out.shape))
        print(f"  node {k}: input {tuple(xin.shape)} -> output {tuple(out.shape)}")
    check("each SAAS node adds one more M dimension (M ** depth configurations)",
          shapes[-1] == (8, 2) + (Mk,) * K + (1,), f"M = {Mk}, final shape {shapes[-1]}")
    print("    Why: fully_bayesian.py:1009 unsqueezes X at MCMC_DIM, so an input that already")
    print("    carries the parent's draw dimension gets a new one in front of q (it broadcasts")
    print("    against the node's own M draws), and the parent's draws move one step left.")
    net = GaussianProcessNetwork(train_X=tx, train_Y=[Yn[:, [k]] for k in range(K)], dag=dag,
                                 active_input_indices=aii, node_GPs=nodes)
    try:
        sam_n = SobolQMCNormalSampler(sample_shape=torch.Size([8]), seed=0)
        sam_n(net.posterior(x))
        ok, msg = False, "no error"
    except Exception as e:  # noqa: BLE001
        ok, msg = True, f"{type(e).__name__}: {str(e)[:90]}"
    check("GaussianProcessNetwork's sampler path breaks with SAAS nodes", ok, msg)
    # Determinism of the existing network with ordinary SingleTaskGP nodes
    st_nodes = []
    for k in range(K):
        m = SingleTaskGP(tx[k], Yn[:, [k]], input_transform=Normalize(d=tx[k].shape[-1]),
                         outcome_transform=Standardize(m=1))
        m.eval()
        st_nodes.append(m)
    net_st = GaussianProcessNetwork(train_X=tx, train_Y=[Yn[:, [k]] for k in range(K)], dag=dag,
                                    active_input_indices=aii, node_GPs=st_nodes)
    base = torch.randn(16, 2, 1, K, generator=torch.Generator().manual_seed(8))
    for b_ in (2, 1):
        try:
            net_st.posterior(x[:b_]).rsample_from_base_samples(torch.Size([16]), base[:, :b_])
            ok, msg = False, "no error"
        except RuntimeError as e:
            ok, msg = True, str(e)[:60]
        check(f"existing rsample_from_base_samples raises at the root node (b = {b_})", ok, msg)
    print("    Why: gp_network.py:281-284 passes base_samples[..., [k]] (one trailing dim too many)")
    print("    to the node posterior, and gp_network.py:299 draws non-root nodes with rsample(),")
    print("    ignoring base_samples, so even with the root fixed the network's samples would not")
    print("    be a deterministic function of X. mcmc_network.propagate uses base_samples[..., k]")
    print("    at every node.")

    # ------------------------------------------------------------------ F
    header("F. Issue 104: fantasizing a batch-independent multi-output GP")
    Y2 = torch.cat([Y, Y.pow(2)], dim=-1)
    mo = SingleTaskGP(X, Y2, outcome_transform=Standardize(m=2))
    mo.eval()
    print(f"  SingleTaskGP with m=2 outputs: batch_shape {tuple(mo.batch_shape)}, internal "
          f"_aug_batch_shape {tuple(mo._aug_batch_shape)} (outputs are a hidden batch dim)")
    fmo = mo.fantasize(Xf, sam_f)
    print(f"  fantasize(X b x q x d, F=4): batch_shape {tuple(fmo.batch_shape)}, train_inputs "
          f"{tuple(fmo.train_inputs[0].shape)} (F x b x m x (n+q) x d)")
    pmo = fmo.posterior(X_new)
    print(f"  fantasy posterior at b x q' x d: mean {tuple(pmo.mean.shape)} (F x b x q' x m)")
    check("multi-output fantasy keeps outputs last: F x b x q' x m",
          pmo.mean.shape == torch.Size([4, 3, 2, 2]))
    post_k = mo.posterior(Xf[0])  # q x d, no batch
    y_one = post_k.rsample()
    print(f"  posterior(x).rsample() at a 1 x d point: {tuple(y_one.shape)}  (sample x q x m: "
          "rsample's default sample_shape adds a leading 1)")
    cond = mo.condition_on_observations(X=Xf[0], Y=y_one)
    print(f"  condition_on_observations(X 1 x d, Y 1 x 1 x m): batch_shape {tuple(cond.batch_shape)}"
          " <- the extra dimension")
    check("rsample()'s leading sample dim becomes an extra batch dim of the conditioned model",
          cond.batch_shape == torch.Size([1]))
    cond_ok = mo.condition_on_observations(X=Xf[0], Y=y_one[0])
    check("dropping it (Y = rsample()[0]) conditions without an extra dim",
          cond_ok.batch_shape == torch.Size([]))
    # Double input transform in GaussianProcessNetwork.condition_on_observations
    lo, hi = -1.0, 1.0
    Xw = lo + (hi - lo) * X
    m1 = SingleTaskGP(Xw, Y, input_transform=Normalize(d=2), outcome_transform=Standardize(m=1))
    m1.eval()
    x_new = torch.tensor([[0.8, -0.6]])
    y_new = torch.tensor([[2.0]])
    _ = m1.posterior(x_new)
    right = m1.condition_on_observations(X=x_new, Y=y_new, noise=torch.full_like(y_new, 1e-6))
    wrong = m1.condition_on_observations(X=m1.transform_inputs(x_new), Y=y_new,
                                         noise=torch.full_like(y_new, 1e-6))
    pr = right.posterior(x_new).mean.item()
    pw = wrong.posterior(x_new).mean.item()
    print(f"  condition at x_new on y=2.0, then predict at x_new: raw X -> {pr:.3f},"
          f" pre-transformed X (gp_network.py:123) -> {pw:.3f}")
    check("condition_on_observations expects raw X (it applies the input transform itself)",
          abs(pr - 2.0) < 0.05 and abs(pw - 2.0) > 0.05)

    header("Summary")
    n_pass = sum(ok for _, ok in RESULTS)
    print(f"  {n_pass}/{len(RESULTS)} checks passed in {time.time() - t0:.0f} s")
    for name, ok in RESULTS:
        if not ok:
            print(f"  FAILED: {name}")


if __name__ == "__main__":
    main()
