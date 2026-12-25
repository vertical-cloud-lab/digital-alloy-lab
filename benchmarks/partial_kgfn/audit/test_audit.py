"""Minimal tests behind the audit's findings (issue 464 audit of c070ecab; see ../AUDIT.md).

Each test states one finding as an assertion on the problem definition or on the committed raw
per-seed files, so a finding can be re-checked in seconds and fails loudly if the code or data it
rests on changes. They assert what the audit FOUND, including things that are wrong: a test that
starts failing after a fix is the fix working.

    python -m pytest benchmarks/partial_kgfn/audit/test_audit.py -q
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pytest
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, violation  # noqa: E402

HERE = Path(__file__).resolve().parent
PK = HERE.parent
RES464 = PK / "orc" / "results_pkgfn"
RES_C = PK / "orc" / "results_followup" / "c_lpbf"
PROB = LPBFNetwork(window=True)
F_STAR = json.loads((RES_C / "optimum.json").read_text())["f"]
FULL, N_INIT, FLOOR = 1051.0, 16, 1e-6


# ----------------------------------------------------------------------------- helpers


def lg(a, floor=FLOOR):
    a = np.asarray(a, float)
    return np.log10(np.maximum(a, floor) if floor else a)


def paired(d, seed=0, n_boot=20000, n_flip=200000):
    """Mean, 95% percentile-bootstrap interval and two-sided sign-flip p of paired differences."""
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(n_boot)])
    flips = rng.choice([-1.0, 1.0], size=(n_flip, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / (n_flip + 1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), float(p)


def load(path: Path) -> dict:
    return json.load(gzip.open(path) if path.suffix == ".gz" else open(path))


def pkgfn_a(seed: int) -> dict:
    p = RES464 / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
    return load(p if p.exists() else RES464 / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz")


def eifn_sab(seed: int) -> dict:
    return load(RES464 / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{seed}.json")


def eifn_c(seed: int, tag: str = "") -> dict:
    return load(RES_C / f"eifn/q1/pending{tag}_seed{seed}.json")


def at_budget(run: dict, b: int) -> dict:
    return [h for h in run["history"] if h["cost"] <= (N_INIT + b) * FULL + 1e-6][-1]


@pytest.fixture(scope="module")
def runs464():
    return {"pk": [pkgfn_a(s) for s in range(48)], "sab": [eifn_sab(s) for s in range(48)],
            "c": [eifn_c(s) for s in range(48)]}


# ----------------------------------------------------------------------------- the problem


def test_stored_optimum_is_9e6_below_the_maximum():
    """A point on the keyholing boundary beats the stored f* by 9.4e-6 (check_optimum.py found it
    with SLSQP). The gain is in the penalized objective, so it already pays for the solver's
    leftover violation of 3e-10."""
    found = json.loads((HERE / "check_optimum.json").read_text())
    x = torch.tensor(found["x"]).unsqueeze(0)
    with torch.no_grad():
        Y = PROB.evaluate_true(x)
        assert float(violation(Y[:, 4], Y[:, 5], x[:, 8])) < 1e-9
        gain = float(PROB.objective_true(x)[0]) - F_STAR
    assert 9.0e-6 < gain < 9.8e-6


def test_recommendation_grid_cannot_score_below_1e2():
    """C's rule picks from 1024 fixed Sobol points and the complete evaluations. The best grid
    point has regret 1.06e-2, so any smaller score by that rule is a completely evaluated point."""
    G = draw_sobol_samples(bounds=PROB.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    with torch.no_grad():
        reg = F_STAR - PROB.objective_true(G)
        Y = PROB.evaluate_true(G)
        feasible = int((violation(Y[:, 4], Y[:, 5], G[:, 8]) == 0).sum())
    assert feasible == 21
    assert 0.0105 < float(reg.min()) < 0.0107


def test_noise_is_a_hash_of_the_input_bytes():
    """A change of 5e-8 in one input, far below any optimizer tolerance, redraws the noise, so two
    machines whose arithmetic differs in the last digits run different experiments from then on."""
    x = draw_sobol_samples(bounds=PROB.bounds, n=1, q=1, seed=7).squeeze(-2)
    x2 = x.clone()
    x2[0, 5] += 5e-8
    with torch.no_grad():
        true_shift = (PROB.evaluate_true(x2) - PROB.evaluate_true(x)).abs().max()
        obs_shift = (PROB.evaluate(x2) - PROB.evaluate(x)).abs()
    assert float(true_shift) < 1e-6
    assert float(obs_shift[0, 9]) > 1e-4  # yield strength: noise sd 5.1e-3
    assert torch.equal(PROB.evaluate(x), PROB.evaluate(x.clone()))  # same bytes, same noise


def test_composition_and_powder_are_worth_under_2e3():
    """With the powder (inputs 0-4) fixed and the process re-optimized, the best of each seed's 16
    design powders is within 0.4e-3 of the optimum and no powder is worse than 1.7e-3
    (check_powder_value.py; Edison's analytic solve agrees). The arms end at 3.5e-3 to 5.5e-3."""
    d = json.loads((HERE / "check_powder_value.json").read_text())
    best = np.array([min(r["regret_by_design_powder"]) for r in d["seeds"]])
    every = np.array([v for r in d["seeds"] for v in r["regret_by_design_powder"]])
    assert len(d["seeds"]) == 48
    assert best.max() < 4e-4 and np.median(best) < 1.5e-4
    assert every.max() < 1.7e-3
    assert d["summary"]["random_powder_regret"]["max"] < 1.7e-3


def test_one_design_powder_live():
    """The same thing computed here for one powder (seed 7's best), not read from the JSON."""
    from benchmarks.partial_kgfn.audit.check_powder_value import STORED, best_for_powder

    d = json.loads((HERE / "check_powder_value.json").read_text())
    reg = d["seeds"][7]["regret_by_design_powder"]
    i = int(np.argmin(reg))
    X = draw_sobol_samples(bounds=PROB.bounds, n=16, q=1, seed=7).squeeze(-2).numpy()
    rng = np.random.default_rng(0)
    x_star = np.array(STORED["x"])
    starts = [x_star[5:]] + [rng.random(8) for _ in range(3)]
    v = best_for_powder(X[i, :5], starts)
    assert abs((F_STAR - v) - reg[i]) < 2e-6 and F_STAR - v < 1e-4


# ----------------------------------------------------------------------------- issue 464


def test_all_arms_start_from_the_same_state(runs464):
    for s in range(48):
        a, b, c = (runs464[k][s]["history"][0] for k in ("pk", "sab", "c"))
        assert a["regret_recommended"] == b["regret_recommended"] == c["regret_recommended"]
        assert a["regret_refined"] == b["regret_refined"]
        assert a["cost"] == b["cost"] == c["cost"] == N_INIT * FULL


def test_lead_at_24_depends_on_the_eifn_arm(runs464):
    """1.5x and p < 0.05 against the sample_around_best arm; 1.3x and p > 0.1 against PR 381's own
    EIFN runs, by the rule those runs were scored with."""
    pk_ref = lg([at_budget(r, 24)["regret_refined"] for r in runs464["pk"]])
    pk_rule = lg([at_budget(r, 24)["regret_recommended"] for r in runs464["pk"]])
    sab_ref = lg([at_budget(r, 24)["regret_refined"] for r in runs464["sab"]])
    c_rule = lg([at_budget(r, 24)["regret_recommended"] for r in runs464["c"]])
    m1, lo1, hi1, p1 = paired(pk_ref - sab_ref)
    m2, lo2, hi2, p2 = paired(pk_rule - c_rule)
    assert abs(m1 - (-0.19)) < 0.01 and hi1 < 0 and p1 < 0.05
    assert abs(m2 - (-0.12)) < 0.01 and lo2 < 0 < hi2 and p2 > 0.1
    assert int((pk_rule < c_rule).sum()) == 26


def test_by_cs_rule_eifn_is_ahead_early(runs464):
    """'Leads at every budget' holds on the refined score only."""
    for b in (2, 4):
        d_rule = lg([at_budget(r, b)["regret_recommended"] for r in runs464["pk"]]) \
            - lg([at_budget(r, b)["regret_recommended"] for r in runs464["sab"]])
        d_ref = lg([at_budget(r, b)["regret_refined"] for r in runs464["pk"]]) \
            - lg([at_budget(r, b)["regret_refined"] for r in runs464["sab"]])
        m, lo, hi, p = paired(d_rule)
        assert m > 0.1 and lo > 0 and p < 0.05
        assert d_ref.mean() < 0


def test_oracle_score_shows_no_lead_at_16_or_24(runs464):
    """By the best completely evaluated point (noiseless), the score of PR 381's item C headline,
    pKGFN and EIFN are level late and pKGFN is far behind at 8."""
    for b, sign in ((8, 1), (16, 0), (24, 0)):
        pk = lg([at_budget(r, b)["regret_best_completed"] for r in runs464["pk"]])
        for arm in ("sab", "c"):
            e = lg([at_budget(r, b)["regret_best_observed"] for r in runs464[arm]])
            m, lo, hi, p = paired(pk - e)
            if sign:
                assert m > 0.3 and lo > 0
            else:
                assert abs(m) < 0.06 and lo < 0 < hi and p > 0.5


def test_warm_started_refinement_changes_nothing_on_the_initial_fits():
    rows = [json.loads(line) for line in (HERE / "check_refine_chain.jsonl").read_text().splitlines()]
    assert len({r["seed"] for r in rows}) == 48
    d = np.array([np.log10(r["chain"][-1][1]) - np.log10(r["chain"][0][1]) for r in rows])
    assert abs(d.mean()) < 0.005 and int((np.abs(d) > 0.02).sum()) <= 1


# ----------------------------------------------------------------------------- issue 343


def test_item_c_headline_is_on_the_oracle_score():
    """The published -0.20 (1.6x) and -0.69 (4.9x) are on the best evaluated point by its noiseless
    value; by the model's recommendation they are -0.25 (1.8x) and -0.58 (3.8x)."""
    fin = {tag: [eifn_c(s, tag)["history"][-1] for s in range(48)] for tag in ("", "_point", "_map")}
    for key, want_d, want_map in (("regret_best_observed", -0.20, -0.69), ("regret_recommended", -0.25, -0.58)):
        a, d, m = (lg([h[key] for h in fin[t]]) for t in ("", "_point", "_map"))
        assert abs((a - d).mean() - want_d) < 0.006
        assert abs((a - m).mean() - want_map) < 0.006


def test_item_c_gap_by_recommendation_is_a_noisy_end_point():
    """By recommendation, (a) is ahead of (d) on the 16 starting points (same data, different model),
    but that gap is gone by step 7 and does not predict a seed's final gap, so the first draft's "half
    of the gap is the starting model" does not hold (second session). The end point (1.79x at 24) is
    the largest of the last five steps; averaged over steps 17-24 the interval reaches 0. On the
    oracle score the gap is steady."""
    def series(tag, key):
        return np.array([lg([e[key] for e in eifn_c(s, tag)["history"]]) for s in range(48)])

    d = series("", "regret_recommended") - series("_point", "regret_recommended")
    m0, lo0, hi0, p0 = paired(d[:, 0])
    assert m0 < -0.1 and hi0 < 0  # the step-0 gap is there...
    assert abs(d[:, 7].mean()) < 0.03  # ...and gone by step 7
    assert abs(np.corrcoef(d[:, 0], d[:, 24])[0, 1]) < 0.2  # it does not predict the final gap
    factors = 10 ** -d.mean(0)[20:25]
    assert factors.min() < 1.25 and factors.max() > 1.7 and factors.argmax() == 4
    m, lo, hi, p = paired(d[:, 17:25].mean(1))
    assert lo < 0 < hi and p > 0.05
    o = series("", "regret_best_observed") - series("_point", "regret_best_observed")
    mo, loo, hio, po = paired(o[:, 17:25].mean(1))
    assert hio < 0 and (10 ** -o.mean(0)[20:25]).min() > 1.4


def test_item_e_q2_is_decided_by_the_regret_floor():
    """sample_around_best minus local starts at q = 2 is published as -0.31 [-0.62, -0.06],
    p = 0.024. Without the 1e-6 floor (the small regrets are real: f* holds to 1e-12) the
    interval includes 0 and p = 0.09."""
    orc = PK / "orc"
    a = np.array([load(orc / f"results_followup/e_sab/eifn/q2/pending_sab_s025_seed{s}.json")["history"][-1]
                  ["regret_best_observed"] for s in range(48)])
    b = np.array([load(orc / f"results/step3/eifn/q2/pending_local_seed{s}.json")["history"][-1]
                  ["regret_best_observed"] for s in range(48)])
    assert int((b < FLOOR).sum()) == 4 and int((a < FLOOR).sum()) == 1
    m_f, lo_f, hi_f, p_f = paired(lg(a) - lg(b))
    m_r, lo_r, hi_r, p_r = paired(lg(a, floor=0) - lg(b, floor=0))
    assert hi_f < 0 and p_f < 0.05
    assert lo_r < 0 < hi_r and p_r > 0.05
    # second session: the floor's effect is one run (seed 15 of the local-starts arm, 2.7e-8) ...
    keep = np.arange(48) != 15
    for fl in (FLOOR, 0):
        m, lo, hi, pv = paired(lg(a[keep], floor=fl) - lg(b[keep], floor=fl))
        assert hi < 0 and pv < 0.05 and -0.37 < m < -0.34
    # ... and the floored result leans on one run the other way (seed 45, local starts stuck at 0.17)
    keep = np.arange(48) != 45
    m, lo, hi, pv = paired(lg(a[keep]) - lg(b[keep]))
    assert -0.24 < m < -0.21 and hi > -0.03


# ----------------------------------------------------------------------------- added later in the audit


def test_only_power_matters_near_the_optimum():
    """A move of 0.1 in composition, rotation or contour changes the objective by under 0.05e-3;
    a move of 0.01 in power costs about 6 times more on the keyholing side than on the safe side,
    and on that side it is as large as the arms' final regrets."""
    x0 = torch.tensor(json.loads((HERE / "check_optimum.json").read_text())["x"])

    def f(x):
        with torch.no_grad():
            return float(PROB.objective_true(x.unsqueeze(0)))

    f0 = f(x0)
    for i in (0, 1, 2, 9, 10):
        x = x0.clone()
        x[i] = x0[i] - 0.1 if x0[i] >= 0.1 else x0[i] + 0.1
        assert f0 - f(x) < 5e-5
    up, down = x0.clone(), x0.clone()
    up[5] += 0.01
    down[5] -= 0.01
    assert 3e-3 < f0 - f(up) < 4e-3 and 4e-4 < f0 - f(down) < 7e-4


def test_eifn_at_750_an_evaluation_would_take_about_a_third_of_the_lead(runs464):
    """A counterfactual, not a run: pKGFN at the spend of EIFN's n evaluations if each reused a
    powder (750 instead of 1051), against the published design at the same spend, averaged over
    n = 13 to 24 per seed. The lead shrinks from 1.7x to 1.4x and keeps its interval."""
    cf, same = [], []
    for pk, e in zip(runs464["pk"], runs464["sab"]):
        a, b = [], []
        for n in range(13, 25):
            spend = N_INIT * FULL + 750 * n
            x = lg([h for h in pk["history"] if h["cost"] <= spend + 1e-6][-1]["regret_refined"])
            a.append(x - lg(e["history"][n]["regret_refined"]))
            b.append(x - lg([h for h in e["history"] if h["cost"] <= spend + 1e-6][-1]["regret_refined"]))
        cf.append(np.mean(a))
        same.append(np.mean(b))
    m1, lo1, hi1, p1 = paired(np.array(same))
    m2, lo2, hi2, p2 = paired(np.array(cf))
    assert abs(m1 - (-0.23)) < 0.01 and abs(m2 - (-0.15)) < 0.01 and hi2 < 0


def test_manu_pkgfn_ends_behind_eifn_at_equal_cost():
    """PR 381's own runs on Manu, same seeds, same starting data, cost 2240: pKGFN's refined
    recommendation against EIFN's best evaluated point (the problem is noiseless)."""
    res = PK / "orc" / "results" / "step3"
    pk = lg([[c["regret"] for c in load(res / f"pkgfn_rec/q1/pending_seed{s}.json")["checkpoints"]
              if c["cost_target"] == 2240][0] for s in range(48)])
    e = lg([load(res / f"eifn/q1/pending_seed{s}.json")["history"][-1]["regret_best_observed"] for s in range(48)])
    m, lo, hi, p = paired(pk - e)
    assert m > 1.0 and lo > 0.8 and int((pk < e).sum()) == 8


def test_manu_pkgfn_is_ahead_of_eifn_for_the_first_half_of_the_budget():
    """The same comparison by cost (second session): pKGFN is far ahead up to cost 1400, level at
    1680 and behind only at 1960 and 2240, where its recommendation sits one input short of the
    optimum (x3 on its bound, x4 within 0.036 of its bound; the optimum has x4 = -0.955)."""
    res = PK / "orc" / "results" / "step3"
    means = {}
    for ct in (840, 1120, 1400, 1680, 1960, 2240):
        pk = lg([[c["regret"] for c in load(res / f"pkgfn_rec/q1/pending_seed{s}.json")["checkpoints"]
                  if c["cost_target"] == ct][0] for s in range(48)])
        e = lg([[h for h in load(res / f"eifn/q1/pending_seed{s}.json")["history"] if h["cost"] <= ct][-1]
                ["regret_best_observed"] for s in range(48)])
        means[ct] = paired(pk - e)[:3]
    assert all(means[ct][2] < -0.6 for ct in (840, 1120, 1400))  # the whole interval: over 4x ahead
    assert means[1680][1] < 0 < means[1680][2]  # level
    assert means[1960][1] > 0.2 and means[2240][1] > 0.8  # behind
    x = np.array([[c["x"] for c in load(res / f"pkgfn_rec/q1/pending_seed{s}.json")["checkpoints"]
                   if c["cost_target"] == 2240][0] for s in range(48)]).reshape(48, -1)
    assert (x[:, 2] > 1 - 1e-9).all() and x[:, 3].max() < -0.96 and int((x[:, 3] < -1 + 1e-9).sum()) == 25


def test_map_baseline_uses_the_priors_from_before_botorch_012():
    """The MAP arm's Gamma priors are not the installed BoTorch's default (a LogNormal lengthscale
    prior scaled with the input dimension)."""
    import inspect

    from botorch.models import SingleTaskGP

    from benchmarks.partial_kgfn.orc import step3

    src = inspect.getsource(step3.fit_map_node)
    assert "GammaPrior(3.0, 6.0)" in src and "GammaPrior(2.0, 0.15)" in src and "GammaPrior(1.1, 0.05)" in src
    gp = SingleTaskGP(torch.rand(8, 3), torch.rand(8, 1))
    assert type(gp.covar_module.lengthscale_prior).__name__ == "LogNormalPrior"


def test_the_reruns_default_prior_model_is_the_fitted_gp():
    """`map_prior_rerun.fit_map_node_dimscaled` packs its fit as a one-draw SAAS model, the way
    the audited `fit_map_node` does. The packed model's posterior is the fitted GP's, and its
    lengthscale prior is the installed default's (on a Matern-5/2 kernel; the default kernel is RBF)."""
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms.input import Normalize
    from botorch.models.transforms.outcome import Standardize
    from botorch.models.utils.gpytorch_modules import get_covar_module_with_dim_scaled_prior
    from gpytorch.mlls import ExactMarginalLogLikelihood

    from benchmarks.partial_kgfn.audit import map_prior_rerun as mpr

    d, n = 10, 20
    torch.manual_seed(3)
    X = torch.rand(n, d, dtype=torch.double) * 2 - 1
    Y = (torch.sin(3 * X[:, :1]) + 0.3 * X[:, 1:2] ** 2 + 0.05 * torch.randn(n, 1, dtype=torch.double)) * 7 + 3
    torch.manual_seed(0)
    covar = get_covar_module_with_dim_scaled_prior(ard_num_dims=d, use_rbf_kernel=False)
    gp = SingleTaskGP(X, Y, covar_module=covar, input_transform=Normalize(d=d), outcome_transform=Standardize(m=1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    packed = mpr.fit_map_node_dimscaled(X, Y, seed=0)
    Xt = torch.rand(50, d, dtype=torch.double) * 2 - 1
    with torch.no_grad():
        p1, p2 = gp.posterior(Xt), packed.posterior(Xt)
    assert float((p1.mean.squeeze() - p2.mean.squeeze()).abs().max()) < 1e-8
    assert float(((p1.variance.squeeze() - p2.variance.squeeze()).abs() / p1.variance.squeeze()).max()) < 1e-8
    default = SingleTaskGP(X, Y).covar_module
    assert type(default).__name__ == "RBFKernel" and type(covar).__name__ == "MaternKernel"
    assert abs(float(default.lengthscale_prior.loc) - float(covar.lengthscale_prior.loc)) < 1e-12
    assert abs(float(default.lengthscale_prior.scale) - float(covar.lengthscale_prior.scale)) < 1e-12


def test_manu_has_a_local_optimum_where_the_stuck_map_runs_end():
    """Finding 4: the MAP EIFN runs on the 20-input Manu that stop improving sit at a regret of
    0.129 (8 of the 10 published ones), which is a local optimum of the function: the optimum's
    first two inputs with the other two at the opposite end of their ranges."""
    import json

    from scipy.optimize import minimize

    from benchmarks.partial_kgfn import mcmc_batch as mb

    prob = mb.problem()
    f_star = float(mb.optimum(prob)["f"])

    def neg(x):
        return -float(mb.true_final(prob, torch.tensor(np.atleast_2d(x))).reshape(-1)[0])

    r = minimize(neg, np.array([-0.5, 0.1, -0.9, 0.9]), method="L-BFGS-B", bounds=[(-1, 1)] * 4)
    assert abs((f_star + r.fun) - 0.129) < 1e-3 and r.x[2] < -0.99 and r.x[3] > 0.999
    res = PK / "orc" / "results" / "step3_hd8" / "eifn" / "q1"
    final = [json.loads((res / f"pending_map_seed{s}.json").read_text())["history"][-1]["regret_best_observed"]
             for s in range(24)]
    stuck = [v for v in final if v > 0.01]
    assert len(stuck) == 10 and sum(0.129 <= v <= 0.1305 for v in stuck) == 8
    saas = [json.loads((res / f"pending_seed{s}.json").read_text())["history"][-1]["regret_best_observed"]
            for s in range(24)]
    assert sum(v > 0.01 for v in saas) == 3


def _final(path: Path, key: str = "regret_best_observed") -> float:
    return json.loads(path.read_text())["history"][-1][key]


def test_default_priors_halve_the_map_arms_regret_on_the_lpbf_network():
    """Finding 4: the audit's reruns of the LPBF MAP arm with BoTorch 0.17.2's default priors
    (48 seeds, committed under audit/map_rerun_raw/) end 2.0x below ORC's MAP arm and 2.5x above
    ORC's SAAS (a) arm, where the published factor between MAP and SAAS is 4.9x."""
    rerun = HERE / "map_rerun_raw" / "lpbf" / "eifn" / "q1"
    new = lg([_final(rerun / f"pending_map_dimscaled_seed{s}.json") for s in range(48)])
    old = lg([_final(RES_C / "eifn" / "q1" / f"pending_map_seed{s}.json") for s in range(48)])
    saas = lg([_final(RES_C / "eifn" / "q1" / f"pending_seed{s}.json") for s in range(48)])
    m, lo, hi, p = paired(new - old)
    assert -0.32 < m < -0.26 and hi < -0.15 and p < 0.001 and int((new < old).sum()) == 38
    m, lo, hi, p = paired(new - saas)
    assert 0.37 < m < 0.43 and lo > 0.2
    assert 0.66 < float((old - saas).mean()) < 0.72  # the published 4.9x


def test_a_wider_search_lowers_the_20_input_manu_map_arm_to_the_saas_arm():
    """Finding 9: on the 20-input Manu the default-prior MAP arm rerun with 16 restarts from 512
    raw samples (published: 4 from 128) ends 5.1x lower on the same 24 seeds, level with ORC's
    SAAS (a) arm, whose search is the published one. The arm with the published priors does not
    gain from the same search and stays 7.6x behind SAAS, so it takes both changes."""
    rerun = HERE / "map_rerun_raw" / "manu_hd8" / "eifn" / "q1"
    orc = PK / "orc" / "results" / "step3_hd8" / "eifn" / "q1"
    narrow = lg([_final(rerun / f"pending_map_dimscaled_seed{s}.json") for s in range(24)])
    wide = lg([_final(rerun / f"pending_map_dimscaled_r16_seed{s}.json") for s in range(24)])
    saas = lg([_final(orc / f"pending_seed{s}.json") for s in range(24)])
    settings = json.loads((rerun / "pending_map_dimscaled_r16_seed0.json").read_text())["settings"]
    assert (settings["restarts"], settings["raw"]) == (16, 512)
    m, lo, hi, p = paired(wide - narrow)
    assert -0.75 < m < -0.67 and hi < -0.1 and p < 0.02 and int((wide < narrow).sum()) == 15
    m, lo, hi, p = paired(wide - saas)
    assert abs(m) < 0.15 and lo < 0 < hi
    both = (narrow < -2) & (wide < -2)  # runs that end below 0.01 with either search
    assert int(both.sum()) == 13 and float((wide - narrow)[both].mean()) < -0.6
    # the published priors with the same wider search: no gain, and still about 8x behind SAAS
    old_narrow = lg([_final(rerun / f"pending_map_old_seed{s}.json") for s in range(24)])
    old_wide = lg([_final(rerun / f"pending_map_old_r16_seed{s}.json") for s in range(24)])
    m, lo, hi, p = paired(old_wide - old_narrow)
    assert abs(m) < 0.2 and lo < 0 < hi
    m, lo, hi, p = paired(old_wide - saas)
    assert 0.8 < m < 0.95 and lo > 0
    m, lo, hi, p = paired(wide - old_wide)
    assert m < -0.9 and hi < -0.4
    # under the published search MAP against SAAS is the stuck runs: level where neither ends above 0.01
    published = lg([_final(orc / f"pending_map_seed{s}.json") for s in range(24)])
    for arm in (published, narrow):
        free = (arm < -2) & (saas < -2)
        m, lo, hi, p = paired((arm - saas)[free])
        assert int(free.sum()) == 13 and abs(m) < 0.3 and lo < 0 < hi


def test_pkgfn_lead_is_a_tighter_scatter_around_the_keyholing_limit(runs464):
    """On the noiseless network both arms' final recommendations sit on the violating side of the
    keyholing limit on average, and EIFN's scatter around it is about twice pKGFN's: the square
    root of the ratio of their width and depth measurements (172 against 40)."""
    from benchmarks.partial_kgfn.lpbf_problem import demo

    def g(x):
        X = torch.tensor(x).unsqueeze(0)
        with torch.no_grad():
            Y = PROB.evaluate_true(X)
            return float(demo.keyhole_constraint(torch.stack([Y[:, 4], Y[:, 5]], dim=-1)))

    gp = np.array([g(at_budget(r, 24)["x_refined"]) for r in runs464["pk"]])
    ge = np.array([g(at_budget(r, 24)["x_refined"]) for r in runs464["sab"]])
    n_pk = np.median([N_INIT + at_budget(r, 24)["n_eval"][2] for r in runs464["pk"]])
    assert gp.mean() > 0 and ge.mean() > 0 and int((gp > 0).sum()) == 36 and int((ge > 0).sum()) == 27
    ratio = ge.std(ddof=1) / gp.std(ddof=1)
    assert abs(ratio - np.sqrt(n_pk / 40)) < 0.15


# ----------------------------------------------------------------------------- the acquisitions


def test_eifn_search_is_4_restarts_from_128_raw_samples_for_13_inputs(runs464):
    """Every published LPBF EIFN run searched its acquisition from 4 restarts and 128 raw samples
    (BOFN's and the pKGFN authors' code use 10 and 100 per input: 130 and 1300 here)."""
    for r in runs464["sab"] + runs464["c"]:
        assert (r["settings"]["restarts"], r["settings"]["raw"], r["settings"]["maxiter"]) == (4, 128, 100)
    assert PROB.bounds.shape[-1] == 13


def test_restarts_share_one_lbfgsb_problem_with_the_pinned_scipy():
    """Finding 9: with the pinned scipy (1.18.1) BoTorch 0.17.2 does not use its per-restart
    L-BFGS-B, so all restarts of an acquisition search are one problem under one iteration limit
    (more restarts make the search wider, not deeper)."""
    from botorch.generation.gen import get_reasons_against_fast_path

    why = get_reasons_against_fast_path(method="L-BFGS-B", with_grad=True, minimize_options={"maxiter": 100},
                                        timeout_sec=None)
    assert len(why) == 1 and "Scipy version" in why[0]


def test_eifn_incumbent_overshoots_most_in_the_map_arm():
    """EI's incumbent (``best_f``, a plug-in value) minus the best true value evaluated so far,
    averaged over all steps of item C's 48 runs: about 0 for (a), larger for (d), largest for the
    MAP arm; and it is above the true optimum at about a fifth of all steps."""
    mean, above = {}, {}
    for tag in ("", "_point", "_map"):
        diffs, over = [], []
        for s in range(48):
            h = eifn_c(s, tag)["history"]
            X0 = draw_sobol_samples(bounds=PROB.bounds, n=N_INIT, q=1, seed=s).squeeze(-2)
            best = float(PROB.objective_true(X0).max())
            for e in h[1:]:
                diffs.append(e["best_f"] - best)
                over.append(e["best_f"] > F_STAR)
                best = max(best, max(e["y_final_true"]))
        mean[tag], above[tag] = float(np.mean(diffs)), float(np.mean(over))
    assert abs(mean[""]) < 0.002 and 0.002 < mean["_point"] < 0.006 and 0.007 < mean["_map"] < 0.013
    assert all(0.15 < v < 0.25 for v in above.values())


def test_pkgfn_knowledge_gradient_with_one_candidate_is_a_coin_flip(runs464):
    """A knowledge gradient cannot be negative. When the density or tensile group has a single
    candidate, the value pKGFN logs for it is positive at fewer than half of the steps."""
    for name in ("density", "mech"):
        v = [e["by_group"][name]["kg_per_cost"] for r in runs464["pk"] for e in r["history"][1:]
             if e["by_group"].get(name, {}).get("n") == 1 and e["by_group"][name].get("kg_per_cost") is not None]
        assert len(v) > 1500 and 0.40 < np.mean(np.array(v) > 0) < 0.50


def test_pkgfn_runs_all_end_past_the_budget(runs464):
    """``while cost < budget`` starts a step whenever any budget is left, so every run's last
    step overshoots; the published tables read the last state within the budget."""
    budget = (N_INIT + 24) * FULL
    over = [r["history"][-1]["cost"] - budget for r in runs464["pk"]]
    assert min(over) > 0 and max(over) < 300
    assert all(at_budget(r, 24)["cost"] <= budget for r in runs464["pk"])
