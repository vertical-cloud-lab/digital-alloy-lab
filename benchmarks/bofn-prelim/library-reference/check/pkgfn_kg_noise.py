"""How noisy is the authors' KG estimate for the $10 CALPHAD step, next to its 250x dearer peers?

At the starting data of one seed, build the authors' acquisition exactly as a run does
(8 fantasies, 64 inner samples, one fixed discretization set from `get_suggested_node_and_input`'s
recipe), then re-draw only its random numbers 20 times and evaluate the KG of
- the CALPHAD step at the composition the run chose first, and at 16 Sobol compositions;
- the print step for every existing lot, at a power and speed not printed before (Sobol).
If the CALPHAD values scatter around zero with a spread far above a print's KG divided by 250,
the per-dollar choice of CALPHAD is driven by the estimator's noise (and by maximizing a noisy
function over compositions), not by a real value. Run in the pKGFN environment:

    PKGFN_EFFORT=reduced PKGFN_TS_RESTARTS=10 PKGFN_TS_RAW=100 /tmp/pkgfn-venv/bin/python check/pkgfn_kg_noise.py 1 1
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import pkgfn_authors as pa  # noqa: E402  (applies the adapter's patches, chdirs to the authors' checkout)
import torch  # noqa: E402
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction  # noqa: E402
from botorch.sampling import SobolQMCNormalSampler  # noqa: E402
from partial_kgfn.acquisition.partial_kgfn import PartialKnowledgeGradientFN  # noqa: E402

R = 20


def main(kappa, seed):
    torch.set_num_threads(1)
    truth = pa.AlloyTruth(kappa)
    problem = pa.AlloyNetworkProblem()
    torch.manual_seed(seed)
    d, lab = pa.policies.initial_data(truth, seed)
    X, Y = pa.node_data(d)
    model = pa.GaussianProcessNetwork(train_X=X, train_Y=Y, dag=problem.dag, active_input_indices=problem.active_input_indices,
                                      node_groups=problem.node_groups, problem=problem, noisy=False)
    model.inventory = d
    pa.fit_gp_network(model)
    best_design, best_pm = pa.rot.optimize_posterior_mean(model=model, problem=problem, objective=pa.OBJECTIVE)
    Xlo = pa.rot.generate_X_fantasies_candidates_RaLo(radius=0.2, no_random=0, no_local=10, problem=problem, best_design=best_design, include_best=True)
    Xts = pa.rot.generate_X_fantasies_candidates_TS(no_points=10, model=model, problem=problem, objective=pa.OBJECTIVE)
    Xf = torch.cat([Xts, Xlo])

    def acq(group, r):
        torch.manual_seed(10_000 + r)
        mask = torch.zeros(problem.n_nodes, dtype=int)
        mask[group] = 1
        return PartialKnowledgeGradientFN(
            model=model, d=problem.dim, q=1, node_dim=problem.node_dims[group[0]], num_fantasies=8,
            X_fantasies_candidates=Xf, problem_bounds=problem.bounds, objective=pa.OBJECTIVE, X_evaluation_mask=mask,
            inner_sampler=SobolQMCNormalSampler(torch.Size([64])), current_value=best_pm)

    run_rows = json.loads((HERE / "out" / "partial" / f"k{kappa:g}" / f"pkgfn_ref_s{seed}.json").read_text())["rows"]
    first = run_rows[1]
    comps = torch.quasirandom.SobolEngine(4, scramble=True, seed=seed).draw(16).double()
    if first["action"] == "C":
        comps = torch.cat([torch.tensor([first["node_input"][:4]], dtype=torch.double), comps])
    Zl = pa.available_parent_outputs(model, pa.NODE["rho"])
    # unobserved power and speed for each lot (an observed setting carries no information in a noise-free GP)
    pv = torch.quasirandom.SobolEngine(2, scramble=True, seed=100 + seed).draw(Zl.shape[0]).double()
    kg_c = torch.zeros(R, comps.shape[0])
    kg_l = torch.zeros(R, Zl.shape[0])
    with torch.no_grad():
        for r in range(R):
            a = acq([0, 1, 2], r)
            kg_c[r] = torch.stack([a(c.view(1, 1, -1)).reshape(()) for c in comps])
            a = acq([4], r)
            vals = []
            for i in range(Zl.shape[0]):
                f = FixedFeatureAcquisitionFunction(acq_function=a, d=a.node_dim, columns=[2, 3, 4], values=Zl[i])
                vals.append(f(pv[i].view(1, 1, -1)).reshape(()))
            kg_l[r] = torch.stack(vals)
            print("draw", r, flush=True)
    out = {
        "kappa": kappa, "seed": seed, "draws": R, "num_fantasies": 8, "inner_samples": 64,
        "calphad": {"compositions": comps.tolist(), "first_is_runs_choice": first["action"] == "C",
                    "kg_mean": kg_c.mean(0).tolist(), "kg_sd": kg_c.std(0).tolist()},
        "print": {"lots": Zl.tolist(), "pv": pv.tolist(), "kg_mean": kg_l.mean(0).tolist(), "kg_sd": kg_l.std(0).tolist()},
        "run_first_step": {"action": first["action"], "acq_per_dollar": first["acq_per_dollar"]},
    }
    path = HERE / "out" / f"pkgfn_kg_noise_k{kappa:g}_s{seed}.json"
    path.write_text(json.dumps(out, indent=1))
    c_mean, c_sd = kg_c.mean(0), kg_c.std(0)
    l_mean, l_sd = kg_l.mean(0), kg_l.std(0)
    print(f"CALPHAD KG over {R} draws: mean across compositions {c_mean.mean():.2e}, sd of one estimate {c_sd.mean():.2e}, "
          f"mean of the per-draw max over {comps.shape[0]} compositions {kg_c.max(1).values.mean():.2e}")
    if first["action"] == "C":
        print(f"  at the run's first composition: mean {c_mean[0]:.2e}, sd {c_sd[0]:.2e} (the run's own estimate: {10 * first['acq_per_dollar']['C']:.2e})")
    print(f"print KG at the existing lots: mean {l_mean.tolist()}, sd {l_sd.mean():.2e}")
    print(f"per dollar: CALPHAD sd / $10 = {c_sd.mean() / 10:.2e}; best print mean / $2,500 = {l_mean.max() / 2500:.2e}")


if __name__ == "__main__":
    main(float(sys.argv[1]), int(sys.argv[2]))
