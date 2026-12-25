"""Audit rerun: is the MAP baseline of issue 343 (item C, the LPBF network) a fair one?

``orc/step3.fit_map_node`` fits the MAP GP with BoTorch's priors from before 0.12
(Gamma(3, 6) on the lengthscales, Gamma(2, 0.15) on the outputscale, Gamma(1.1, 0.05) on the
noise). The installed BoTorch (0.17.2) no longer uses them: ``SingleTaskGP``'s default is the
dimension-scaled LogNormal lengthscale prior of Hvarfner et al. (2024), which was introduced
because the old priors do badly as the input dimension grows. Recommendation 3 of PR 381 ("Keep
the SAAS prior. A MAP GP ended ... 4.9x higher on the LPBF network") rests on the old priors.

This script reruns item C's q = 1 EIFN arm through the audited code path, unchanged
(``orc/step3.py run --nodes map --problem lpbf --n-init 16 --no-wilson``), with one of:

- ``old``: the repo's ``fit_map_node`` as it is (a calibration: does this runner reproduce the
  committed ORC results of the MAP arm?);
- ``dimscaled``: the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors
  (``get_covar_module_with_dim_scaled_prior(use_rbf_kernel=False)``, the default LogNormal noise
  prior, no outputscale since the outputs are standardized).

``--problem manu_hd8`` reruns instead the first session's q = 1 EIFN MAP arm on the 20-input Manu
(``orc/step3.py run --nodes map --dummies 8``, seeds 0-23), the "8x" of the same recommendation.

``--family pkgfn`` (20-input Manu only) reruns that session's q = 1 pKGFN MAP arm, the "16x", and
scores it as published, with ``orc/pkgfn_rec.py`` (the recommendation at cost 2240), one fresh
process per seed.

``--restarts 16 --raw 512`` (EIFN arms) reruns with a stronger acquisition search than the
published 4 restarts from 128 raw samples, tagged ``_r16``: the same MAP model and seeds, so the
pair measures what the search effort is worth on this network.

Run from the repo root:
    python -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 47 --out /tmp/audit/map_rerun
    python -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --problem manu_hd8 --out /tmp/audit/map_rerun_hd8
    python -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --problem manu_hd8 --family pkgfn --out /tmp/audit/map_rerun_hd8
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
C_OUT = HERE.parent / "orc" / "results_followup" / "c_lpbf"
HD8_OUT = HERE.parent / "orc" / "results" / "step3_hd8"


def fit_map_node_dimscaled(train_X: torch.Tensor, train_Y: torch.Tensor, seed: int | None = None):
    """MAP GP, Matern-5/2 ARD with BoTorch 0.17.2's default priors, packed as a one-draw SAAS
    model the way ``step3.fit_map_node`` packs its fit."""
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms.input import Normalize
    from botorch.models.transforms.outcome import Standardize
    from botorch.models.utils.gpytorch_modules import get_covar_module_with_dim_scaled_prior
    from gpytorch.mlls import ExactMarginalLogLikelihood

    from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws

    if seed is not None:
        torch.manual_seed(seed)
    d = train_X.shape[-1]
    covar = get_covar_module_with_dim_scaled_prior(ard_num_dims=d, use_rbf_kernel=False)
    gp = SingleTaskGP(train_X, train_Y, covar_module=covar, input_transform=Normalize(d=d),
                      outcome_transform=Standardize(m=1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    draws = {
        "mean": gp.mean_module.constant.detach().reshape(1),
        "lengthscale": covar.lengthscale.detach().reshape(1, d),
        "noise": gp.likelihood.noise.detach().reshape(1),
        "outputscale": torch.ones(1, dtype=train_X.dtype),
    }
    return saas_from_draws(train_X, train_Y, draws)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["old", "dimscaled"])
    p.add_argument("first", type=int)
    p.add_argument("last", type=int)
    p.add_argument("--out", default="/tmp/audit/map_rerun")
    p.add_argument("--problem", choices=["lpbf", "manu_hd8"], default="lpbf")
    p.add_argument("--family", choices=["eifn", "pkgfn"], default="eifn")
    p.add_argument("--single", action="store_true", help="internal: one pKGFN seed in this process")
    p.add_argument("--restarts", type=int, default=None,
                   help="EIFN only: L-BFGS-B restarts of the acquisition search (published: 4); tags the run _rN")
    p.add_argument("--raw", type=int, default=None, help="EIFN only: raw samples of the search (published: 128)")
    a = p.parse_args()
    if a.family == "pkgfn" and a.problem != "manu_hd8":
        raise SystemExit("--family pkgfn is for --problem manu_hd8")
    if a.family == "pkgfn" and not a.single:  # step3 and pkgfn_rec patch mcmc_batch module-wide
        for seed in range(a.first, a.last + 1):
            subprocess.run([sys.executable, "-W", "ignore", "-m", "benchmarks.partial_kgfn.audit.map_prior_rerun",
                            a.kind, str(seed), str(seed), "--out", a.out, "--problem", a.problem,
                            "--family", "pkgfn", "--single"], check=False)
        return
    out = Path(a.out)
    src_out = C_OUT if a.problem == "lpbf" else HD8_OUT
    extra = ["--problem", "lpbf", "--n-init", "16", "--no-wilson"] if a.problem == "lpbf" else ["--dummies", "8"]
    (out / "init").mkdir(parents=True, exist_ok=True)
    shutil.copy(src_out / "optimum.json", out / "optimum.json")
    for seed in range(a.first, a.last + 1):
        src = src_out / "init" / f"seed{seed}.json"
        if src.exists() and not (out / "init" / src.name).exists():
            shutil.copy(src, out / "init" / src.name)

    from benchmarks.partial_kgfn.orc import step3

    if a.kind == "dimscaled":
        step3.fit_map_node = fit_map_node_dimscaled  # install_node_variant looks the name up at call time
    if a.single:
        seed = a.first
        sys.argv = ["step3", "run", "--out", str(out), "--family", "pkgfn", "--method", "pending", "--q", "1",
                    "--seed", str(seed), "--nodes", "map", *extra, "--tag", f"_{a.kind}"]
        step3.main()
        from benchmarks.partial_kgfn.orc import pkgfn_rec

        print(pkgfn_rec.evaluate_run((out / "pkgfn" / "q1" / f"pending_map_{a.kind}_seed{seed}.json").resolve(),
                                     out.resolve()), flush=True)
        return
    tag = f"_{a.kind}"
    if a.restarts is not None:  # a stronger acquisition search (audit finding on EIFN's search)
        extra += ["--restarts", str(a.restarts), "--raw", str(a.raw if a.raw is not None else 128)]
        tag += f"_r{a.restarts}"
    for seed in range(a.first, a.last + 1):
        sys.argv = ["step3", "run", "--out", str(out), "--family", "eifn", "--method", "pending", "--q", "1",
                    "--seed", str(seed), "--nodes", "map", *extra, "--tag", tag]
        # every run patches mcmc_batch afresh, so reload it and step3 between seeds
        import importlib

        from benchmarks.partial_kgfn import mcmc_batch

        importlib.reload(mcmc_batch)
        importlib.reload(step3)
        if a.kind == "dimscaled":
            step3.fit_map_node = fit_map_node_dimscaled
        step3.main()


if __name__ == "__main__":
    main()
