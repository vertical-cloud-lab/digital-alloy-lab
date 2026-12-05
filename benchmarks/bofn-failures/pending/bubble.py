"""How far does a pending point reach? The "soft bubble" of BoTorch's X_pending (issue #274, Dec 4).

The Dec 4 question: when an abandoned run goes back in as a pending point with no data, is only that
exact point avoided, or a "soft bubble" around it, and how big is the bubble?

Part 1, BoTorch itself: one GP with a fixed length scale l (RBF, BoTorch's default kernel since 0.12,
and Matern-5/2), a pending point x_p, and a candidate at distance r. For qEI and qLogEI with
X_pending = x_p, the candidate's value beyond the pending point's own improvement is divided by its
value without the pending point. 1 means untouched, 0 means fully suppressed. The data sit far
away, so the posterior near x_p is the prior N(mu, 1), and the pending point "looked" z standard
deviations better than the incumbent (z = (mu - best_f) / sigma).

Part 2, the same from the bivariate normal (Gauss-Hermite), as a check on Part 1, plus the kriging
believer the Nov 26 benchmark used to emulate pending points (the pending point's missing outputs
added at the posterior mean, incumbent unchanged) and the believer with the incumbent updated.

Part 3, two dimensions with ARD length scales: the bubble is an ellipse with semi-axes
proportional to the length scales.

    python pending/bubble.py          # writes pending/bubble.json and figures/pending_bubble.png
"""

from __future__ import annotations

import json
import math
import warnings
from pathlib import Path

import numpy as np
import torch

warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ZS = (-1.0, 0.0, 1.0, 2.0)  # how promising the pending point looked: (mu - best) / sigma
R = np.round(np.linspace(0.0, 4.0, 81), 4)  # candidate distance from the pending point, in length scales
LS = 0.1


# --------------------------------------------------------------------------- analytic pieces
def ei(m, s, M):
    """E[(f - M)+] for f ~ N(m, s^2), elementwise (numpy)."""
    from scipy.stats import norm

    m, s, M = np.broadcast_arrays(*(np.atleast_1d(np.asarray(a, float)) for a in (m, s, M)))
    ok = s > 1e-12
    s_safe = np.where(ok, s, 1.0)
    u = (m - M) / s_safe
    return np.where(ok, s * norm.pdf(u) + (m - M) * norm.cdf(u), np.maximum(m - M, 0.0))


GH_T, GH_W = np.polynomial.hermite_e.hermegauss(160)
GH_W = GH_W / GH_W.sum()


def gain_joint(rho, z):
    """Candidate's value beyond the pending point's, BoTorch's joint q-batch EI: E[(f_c - max(b, f_p))+].

    Unit variances, both means 0, incumbent b = -z, correlation rho (scalar or array)."""
    rho = np.atleast_1d(np.asarray(rho, float))
    b = -z
    fp = GH_T[None, :]  # f_p = u
    m = rho[:, None] * fp
    s = np.sqrt(np.clip(1 - rho[:, None] ** 2, 0, None))
    return (ei(m, s, np.maximum(b, fp)) * GH_W[None, :]).sum(-1)


def ei_alone(z):
    return float(ei(0.0, 1.0, -z)[0])


def gain_kb(rho, z, update_incumbent=False):
    """Kriging believer: f_p fixed at its mean (0); the candidate keeps its mean, loses variance."""
    rho = np.atleast_1d(np.asarray(rho, float))
    b = -z
    M = max(b, 0.0) if update_incumbent else b
    return ei(0.0, np.sqrt(np.clip(1 - rho**2, 0, None)), M)


def corr(r, kernel):
    r = np.asarray(r, float)
    if kernel == "rbf":
        return np.exp(-0.5 * r**2)
    s5 = math.sqrt(5) * r
    return (1 + s5 + s5**2 / 3) * np.exp(-s5)


def crossing(r, y, level):
    """First r where y reaches `level` (linear interpolation); None if it never does."""
    for i in range(1, len(r)):
        if (y[i - 1] - level) * (y[i] - level) <= 0 and y[i] != y[i - 1]:
            return float(r[i - 1] + (level - y[i - 1]) * (r[i] - r[i - 1]) / (y[i] - y[i - 1]))
    return None


# --------------------------------------------------------------------------- BoTorch
def botorch_curves(kernel):
    from botorch.acquisition import qExpectedImprovement, qLogExpectedImprovement
    from botorch.models import SingleTaskGP
    from botorch.sampling import SobolQMCNormalSampler
    from gpytorch.kernels import MaternKernel, RBFKernel

    out = {}
    for z in ZS:
        b = -z
        covar = RBFKernel() if kernel == "rbf" else MaternKernel(nu=2.5)
        # one observation far away (its correlation with [0, 1] is ~0), so the posterior near x_p is the prior
        model = SingleTaskGP(torch.tensor([[-5.0]]), torch.tensor([[b]]), train_Yvar=torch.tensor([[1e-6]]),
                             covar_module=covar, outcome_transform=None, input_transform=None)
        model.covar_module.lengthscale = LS
        model.mean_module.constant.data.fill_(0.0)
        model.eval()
        xp = torch.tensor([[0.5]])
        X = (0.5 + torch.tensor(R) * LS).reshape(-1, 1, 1)
        res = {}
        for name, cls in (("qEI", qExpectedImprovement), ("qLogEI", qLogExpectedImprovement)):
            sampler = SobolQMCNormalSampler(sample_shape=torch.Size([2**14]), seed=0)
            with torch.no_grad():
                acq_p = cls(model, best_f=b, sampler=sampler, X_pending=xp)
                v_with = acq_p(X)
                sampler0 = SobolQMCNormalSampler(sample_shape=torch.Size([2**14]), seed=0)
                v_without = cls(model, best_f=b, sampler=sampler0)(X)
            if name == "qLogEI":
                v_with, v_without = v_with.exp(), v_without.exp()
            gain = (v_with - v_with[0]).numpy()  # X[0] is x_p itself: its value is the pending point's own EI
            res[name] = (gain / v_without.numpy()).tolist()
        out[str(z)] = res
    return out


# --------------------------------------------------------------------------- main
def main():
    summary = {"length_scale_used": LS, "r_over_l": R.tolist(), "z": list(ZS), "kernels": {}}
    for kernel in ("rbf", "matern52"):
        rho = corr(R, kernel)
        kern = {"analytic": {}, "kb": {}, "kb_update": {}, "botorch": botorch_curves(kernel), "r50": {}, "r90": {}, "far": {}}
        for z in ZS:
            e0 = ei_alone(z)
            joint = gain_joint(rho, z) / e0
            far = float(gain_joint(np.array([0.0]), z)[0] / e0)
            kern["analytic"][str(z)] = joint.tolist()
            kern["kb"][str(z)] = (gain_kb(rho, z) / e0).tolist()
            kern["kb_update"][str(z)] = (gain_kb(rho, z, True) / e0).tolist()
            kern["far"][str(z)] = far
            # the bubble relative to the far field: 0 at x_p, 1 far away
            rel = joint / far
            kern["r50"][str(z)] = crossing(R, rel, 0.5)
            kern["r90"][str(z)] = crossing(R, rel, 0.9)
            bq = np.array(kern["botorch"][str(z)]["qEI"])
            kern.setdefault("max_abs_err_botorch_vs_analytic", {})[str(z)] = float(np.abs(bq - joint).max())
        summary["kernels"][kernel] = kern
    # two-dimensional ARD example: l = (0.1, 0.3), pending at the center, z = 1
    g = np.linspace(-0.6, 0.6, 121)
    XX, YY = np.meshgrid(g, g)
    r2 = np.sqrt((XX / 0.1) ** 2 + (YY / 0.3) ** 2)
    z = 1.0
    rel2 = gain_joint(corr(r2.ravel(), "rbf"), z) / float(gain_joint(np.array([0.0]), z)[0])
    summary["ard_example"] = {"ls": [0.1, 0.3], "z": z, "grid": g.tolist()}
    (HERE / "bubble.json").write_text(json.dumps(summary, indent=1))
    plot(summary, XX, YY, rel2.reshape(XX.shape))
    for kernel, k in summary["kernels"].items():
        print(kernel, "r50", k["r50"], "r90", k["r90"], "far", {kk: round(v, 3) for kk, v in k["far"].items()},
              "max |BoTorch qEI - analytic|", {kk: round(v, 4) for kk, v in k["max_abs_err_botorch_vs_analytic"].items()})


def plot(summary, XX, YY, rel2):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"-1.0": "#1f77b4", "0.0": "#2ca02c", "1.0": "#d62728", "2.0": "#9467bd"}
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), gridspec_kw=dict(width_ratios=[1.15, 1.15, 0.9]))
    r = np.array(summary["r_over_l"])
    k = summary["kernels"]["rbf"]
    ax = axes[0]
    for z in summary["z"]:
        zs = str(z)
        ax.plot(r, k["analytic"][zs], color=colors[zs], lw=2, label=f"z = {z:+.0f}")
        ax.plot(r[::4], np.array(k["botorch"][zs]["qEI"])[::4], "o", ms=3.5, color=colors[zs], alpha=0.8)
        ax.plot(r[::4], np.array(k["botorch"][zs]["qLogEI"])[::4], "x", ms=4, color=colors[zs], alpha=0.8)
        ax.axhline(k["far"][zs], color=colors[zs], lw=0.8, ls=":")
    ax.set_xlabel("distance from the pending point, in length scales (r / l)")
    ax.set_ylabel("candidate's value with the pending point / without")
    ax.set_title("BoTorch X_pending (RBF): lines analytic,\no qEI, x qLogEI; dotted: far-field level", fontsize=10)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(title="pending point looked\nz sd better than the incumbent", fontsize=8, title_fontsize=8, loc="lower right")
    ax.grid(alpha=0.3)
    ax = axes[1]
    for z in (0.0, 1.0):
        zs = str(z)
        ax.plot(r, np.array(k["analytic"][zs]), color=colors[zs], lw=2, label=f"joint X_pending (BoTorch), z = {z:+.0f}")
        ax.plot(r, k["kb"][zs], color=colors[zs], lw=1.6, ls="--", label=f"kriging believer, incumbent kept (Nov 26), z = {z:+.0f}")
        ax.plot(r, k["kb_update"][zs], color=colors[zs], lw=1.2, ls="-.", label=f"believer, incumbent updated, z = {z:+.0f}")
    ax.set_xlabel("distance from the pending point, in length scales (r / l)")
    ax.set_title("the Nov 26 benchmark's emulation vs BoTorch", fontsize=10)
    ax.set_ylim(-0.02, 1.05)
    ax.legend(fontsize=7, loc="lower right")
    ax.grid(alpha=0.3)
    ax = axes[2]
    cs = ax.contourf(XX, YY, rel2, levels=np.linspace(0, 1, 11), cmap="Greys_r")
    ax.contour(XX, YY, rel2, levels=[0.5, 0.9], colors=["#d62728", "#ff9896"], linewidths=1.5)
    ax.plot([0], [0], "x", color="#d62728", ms=8, mew=2)
    ax.set_aspect("equal")
    ax.set_xlabel("input 1 (l = 0.1)")
    ax.set_ylabel("input 2 (l = 0.3)")
    ax.set_title("two inputs, ARD: an ellipse (z = +1)\ncontours: 50 % and 90 % of the far-field value", fontsize=10)
    fig.colorbar(cs, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    out = ROOT / "figures" / "pending_bubble.png"
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    main()
