"""Audit illustration (issue 464): one acquisition with another incumbent, at published states.

Not a rerun of the benchmark. The MAP arm's fits are deterministic, so the state before any step
of a published run (orc/results_followup/c_lpbf/eifn/q1/pending_map_seedN.json) can be rebuilt
from the recorded inputs. At each state this runs ONE acquisition with the published settings
and seed, but with the incumbent set to the model's own posterior mean of the objective at its
best evaluated point (the largest Monte Carlo mean over the evaluated points, 512 samples)
instead of ``orc/lpbf.incumbent``'s plug-in value, and compares the point it picks with the
point the published run picked from the same state: the true objective there, and whether it
beats the best true evaluated value so far. The trajectory is not continued.

With ``--check`` the published incumbent is used again for the first state, and the pick must
equal the file's (this checks the rebuild beyond step 1).

Rows are appended to ``eifn_review_incumbent_onestep.jsonl``; ``summary`` prints the table.

Run from the repo root (about 2 minutes per seed with 5 states on a busy runner):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_incumbent_onestep 0 --steps 4,9,14,19,24 --check
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_incumbent_onestep summary
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

OUT = Path(__file__).resolve().parent / "eifn_review_incumbent_onestep.jsonl"


def run(seeds: list[int], steps: list[int], check: bool) -> None:
    prob = setup_lpbf()
    args = run_args()
    f_star = mb.optimum(prob)["f"]
    done = {(r["seed"], r["step"]) for r in map(json.loads, OUT.read_text().splitlines())} if OUT.exists() else set()
    for seed in seeds:
        X0, _, _ = init_models(prob, seed)
        hist = json.loads((ROOT / "eifn" / "q1" / f"pending_map_seed{seed}.json").read_text())["history"]
        for b in steps:
            if (seed, b) in done:
                continue
            X = torch.cat([X0] + [torch.tensor(h["X"]) for h in hist[1:b]])
            Y = prob.evaluate(X)
            data = mb.NodeData(prob, X, Y)
            base = 100000 * seed - 100 if b == 1 else 100000 * seed + 100 * (b - 1)
            models = [fit_map_node(data.tX[k], data.tY[k], seed=base + k) for k in range(prob.n_nodes)]
            Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
            net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
            with torch.no_grad():
                true = prob.objective_true(X)
                plug = float(lpbf._plugin_objective(models, prob, X).max())
                mc = float(net.posterior(X, n_mc=512, seed=11).mean[:, 0].max())
            x_file = torch.tensor(hist[b]["X"])
            row = {"seed": seed, "step": b, "best_f_plug": plug, "best_f_file": hist[b]["best_f"], "best_f_mc": mc,
                   "true_best": float(true.max()), "f_star": f_star, "true_file": hist[b]["y_final_true"][0]}
            if check:
                xr = mb.eifn_batch(models, prob, plug, "pending", args, seed=1000 * seed + b, diag=None,
                                   X_obs=X, Y_obs=Y_obj)
                row["replay_dx"] = float((xr - x_file).abs().max())
                print(f"seed {seed} step {b}: replay with the published incumbent, max |X - file| {row['replay_dx']:.1e}",
                      flush=True)
                check = False
            x_mc = mb.eifn_batch(models, prob, mc, "pending", args, seed=1000 * seed + b, diag=None,
                                 X_obs=X, Y_obs=Y_obj)
            row["true_mc"] = float(lpbf.true_final(prob, x_mc))
            row["x_mc"] = x_mc[0].tolist()
            with torch.no_grad():  # each pick under the other criterion, 2048-sample reference
                for tag, bf in (("plug", plug), ("mc", mc)):
                    ref = mb.NetworkQLogEI(net, best_f=bf, n_mc=2048, seed=555)
                    row[f"ref_{tag}_at_file"] = float(ref(x_file.unsqueeze(0)))
                    row[f"ref_{tag}_at_mc"] = float(ref(x_mc.unsqueeze(0)))
            print(f"seed {seed} step {b:2d}: incumbent plug-in {plug:.5f} (file {row['best_f_file']:.5f}), MC mean {mc:.5f}, "
                  f"best true evaluated {row['true_best']:.5f} | truth at the pick: published {row['true_file']:.4f}, "
                  f"with the MC-mean incumbent {row['true_mc']:.4f}", flush=True)
            with OUT.open("a") as f:
                f.write(json.dumps(row) + "\n")


def summary() -> None:
    rows = [json.loads(line) for line in OUT.read_text().splitlines()]
    t = lambda k, rr=rows: torch.tensor([r[k] for r in rr])  # noqa: E731
    g = torch.Generator().manual_seed(0)

    def line(rr, label):
        if not rr:
            return
        d = t("true_mc", rr) - t("true_file", rr)
        boot = d[torch.randint(len(rr), (4000, len(rr)), generator=g)].mean(1)
        imp_f = (t("true_file", rr) > t("true_best", rr)).double().mean()
        imp_m = (t("true_mc", rr) > t("true_best", rr)).double().mean()
        gain_f = (t("true_file", rr) - t("true_best", rr)).clamp_min(0).mean()
        gain_m = (t("true_mc", rr) - t("true_best", rr)).clamp_min(0).mean()
        print(f"  {label} ({len(rr)} states): truth at the pick, published {float(t('true_file', rr).mean()):.4f} "
              f"(median {float(t('true_file', rr).median()):.4f}), with the MC-mean incumbent "
              f"{float(t('true_mc', rr).mean()):.4f} (median {float(t('true_mc', rr).median()):.4f}); difference "
              f"{float(d.mean()):+.4f} [{float(boot.quantile(0.025)):+.4f}, {float(boot.quantile(0.975)):+.4f}], higher at "
              f"{int((d > 0).sum())}, lower at {int((d < 0).sum())}; share that beat the best true evaluated value "
              f"{float(imp_f):.2f} against {float(imp_m):.2f}; mean gain in it {float(gain_f):.5f} against {float(gain_m):.5f}")

    print(f"{len(rows)} states of {len({r['seed'] for r in rows})} published MAP runs; max |rebuilt best_f - file| "
          f"{float((t('best_f_plug') - t('best_f_file')).abs().max()):.1e}; plug-in minus MC-mean incumbent: mean "
          f"{float((t('best_f_plug') - t('best_f_mc')).mean()):+.5f}, median {float((t('best_f_plug') - t('best_f_mc')).median()):+.5f}")
    chk = [r["replay_dx"] for r in rows if "replay_dx" in r]
    if chk:
        print(f"replay with the published incumbent at {len(chk)} states: max |X - file| {max(chk):.1e}")
    line(rows, "all")
    line([r for r in rows if r["best_f_plug"] > r["f_star"]], "plug-in incumbent above f*")
    line([r for r in rows if r["best_f_plug"] <= r["f_star"]], "plug-in incumbent not above f*")
    med = float((t("best_f_plug") - t("best_f_mc")).median())
    line([r for r in rows if r["best_f_plug"] - r["best_f_mc"] > med], "plug-in minus MC mean above its median")
    line([r for r in rows if r["best_f_plug"] - r["best_f_mc"] <= med], "plug-in minus MC mean at or below its median")
    print("  2048-sample reference logEI, published pick minus the other pick: under the plug-in incumbent "
          f"{float((t('ref_plug_at_file') - t('ref_plug_at_mc')).mean()):+.2f}, under the MC-mean incumbent "
          f"{float((t('ref_mc_at_file') - t('ref_mc_at_mc')).mean()):+.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "summary":
        summary()
    else:
        steps = [int(s) for s in a[a.index("--steps") + 1].split(",")] if "--steps" in a else [4, 9, 14, 19, 24]
        skip = {a.index("--steps") + 1} if "--steps" in a else set()
        run([int(x) for i, x in enumerate(a) if x.isdigit() and i not in skip] or [0], steps, "--check" in a)
