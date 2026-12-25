"""Audit analysis: does the MAP baseline's deficit come from its prior? (issue 343, recommendation 3)

Reads the reruns that ``map_prior_rerun.py`` made on the audit's runner (kept in
``audit/map_rerun/`` as one compact JSON per problem, written by ``--pack``) and compares, by seed:

- ``old`` (the repo's ``fit_map_node``, BoTorch's priors from before 0.12) against the committed
  ORC runs of the same arm: the calibration. The two machines do not reproduce each other run for
  run (see AUDIT.md), so this is a comparison of distributions over the same seeds;
- ``dimscaled`` (the same kernel with BoTorch 0.17.2's default priors) against ``old``, and
  against the committed SAAS (a) and median-model (d) arms.

    python -m benchmarks.partial_kgfn.audit.map_prior_analysis --pack /tmp/audit/map_rerun /tmp/audit/map_rerun_hd8
    python -m benchmarks.partial_kgfn.audit.map_prior_analysis

Writes ``map_prior_output.md`` next to this file.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORC = HERE.parent / "orc"
PACK = HERE / "map_rerun"
FLOOR = 1e-6
PROBLEMS = {
    "lpbf": {"title": "The LPBF network (item C, 48 seeds, 24 evaluations after 16)",
             "committed": ORC / "results_followup" / "c_lpbf" / "eifn" / "q1",
             "scores": ("regret_best_observed", "regret_recommended"), "published_map_over_a": "4.9x"},
    "manu_hd8": {"title": "The 20-input Manu (first session, 24 seeds, budget 2240)",
                 "committed": ORC / "results" / "step3_hd8" / "eifn" / "q1",
                 "scores": ("regret_best_observed",), "published_map_over_a": "8x"},
}
KEEP = ("batch", "cost", "regret_best_observed", "regret_recommended", "regret_best_noisy", "fit_seconds", "acq_seconds")


def pack(dirs: list[str]) -> None:
    """Keep each rerun's per-step scores (not its inputs) in one JSON per problem."""
    PACK.mkdir(exist_ok=True)
    for d, name in zip(dirs, PROBLEMS):
        out = {}
        for f in sorted((Path(d) / "eifn" / "q1").glob("pending_map_*_seed*.json")):
            run = json.loads(f.read_text())
            kind = f.name.split("pending_map_")[1].split("_seed")[0]
            out.setdefault(kind, {})[str(run["seed"])] = {
                "total_seconds": run["total_seconds"], "settings": run["settings"],
                "history": [{k: h[k] for k in KEEP if k in h} for h in run["history"]]}
        (PACK / f"{name}.json").write_text(json.dumps(out, indent=0, sort_keys=True))
        print(name, {k: len(v) for k, v in out.items()})
    # the pKGFN MAP arm on the 20-input Manu, scored as published by orc/pkgfn_rec.py
    out = {}
    for f in sorted((Path(dirs[1]) / "pkgfn_rec" / "q1").glob("pending_map_*_seed*.json")):
        rec = json.loads(f.read_text())
        kind = f.name.split("pending_map_")[1].split("_seed")[0]
        out.setdefault(kind, {})[str(rec["seed"])] = {
            "grid_match": rec["grid_match"],
            "checkpoints": [{k: c[k] for k in ("cost_target", "batch", "cost", "regret", "regret_grid")} for c in rec["checkpoints"]]}
    if out:
        (PACK / "manu_hd8_pkgfn.json").write_text(json.dumps(out, indent=0, sort_keys=True))
        print("manu_hd8_pkgfn", {k: len(v) for k, v in out.items()})


def lg(a):
    return np.log10(np.maximum(np.asarray(a, float), FLOOR))


def paired(d: np.ndarray, rng) -> str:
    if d.size < 3:
        return "n < 3"
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(20000)])
    flips = rng.choice([-1.0, 1.0], size=(200000, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / 200001
    return (f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}], p {p:.3f}, "
            f"first better on {int((d < 0).sum())} of {d.size} ({10 ** abs(d.mean()):.1f}x)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", nargs=2, metavar=("LPBF_DIR", "HD8_DIR"))
    a = ap.parse_args()
    if a.pack:
        pack(a.pack)
    rng = np.random.default_rng(20261225)
    L = ["# The MAP baseline with BoTorch's current default prior", "",
         "Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).",
         "`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);",
         "`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is",
         "`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128. ORC arms are the",
         "committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;",
         "mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.", ""]
    for name, P in PROBLEMS.items():
        f = PACK / f"{name}.json"
        if not f.exists():
            continue
        runs = json.loads(f.read_text())
        L += [f"## {P['title']}", ""]

        def committed(tag, seed, key):
            return json.loads((P["committed"] / f"pending{tag}_seed{seed}.json").read_text())["history"][-1][key]

        for key in P["scores"]:
            cols = {}
            for kind in ("old", "dimscaled", "dimscaled_r16"):
                if runs.get(kind):
                    cols[f"runner {kind}"] = {int(s): r["history"][-1][key] for s, r in runs[kind].items()}
            n_all = 48 if name == "lpbf" else 24
            for tag, label in (("_map", "ORC MAP"), ("", "ORC SAAS (a)"), ("_point", "ORC median model (d)")):
                cols[label] = {s: committed(tag, s, key) for s in range(n_all)}
            L += [f"**Score: `{key}`.** Geometric-mean final regret (seeds):", ""]
            L += ["- " + ", ".join(f"{k} {10 ** lg(list(v.values())).mean():.2e} ({len(v)})" for k, v in cols.items() if v), ""]
            L += ["| first - second | on the seeds both have |", "|---|---|"]
            for first, second in (("runner old", "ORC MAP"), ("runner dimscaled", "runner old"), ("runner dimscaled", "ORC MAP"),
                                  ("runner dimscaled", "ORC SAAS (a)"), ("runner dimscaled", "ORC median model (d)"),
                                  ("ORC MAP", "ORC SAAS (a)"), ("runner dimscaled_r16", "runner dimscaled"),
                                  ("runner dimscaled_r16", "ORC SAAS (a)")):
                if first not in cols or second not in cols:
                    continue
                seeds = sorted(set(cols[first]) & set(cols[second]))
                if len(seeds) < 3:
                    continue
                d = lg([cols[first][s] for s in seeds]) - lg([cols[second][s] for s in seeds])
                L.append(f"| {first} - {second} | {paired(d, rng)} |")
            L.append("")
            if name == "manu_hd8":  # a bimodal arm: a run either finds the optimum's basin or stays out of it
                L += ["Runs that end stuck (final regret above 0.01): "
                      + ", ".join(f"{k} {sum(x > 0.01 for x in v.values())} of {len(v)}" for k, v in cols.items() if v) + ".", ""]
        secs = {k: np.median([r["total_seconds"] for r in v.values()]) for k, v in runs.items()}
        L += ["Median wall-clock per run on the runner (loaded, so only a rough guide): "
              + ", ".join(f"{k} {v:.0f} s" for k, v in secs.items()) + ".", ""]
    f = PACK / "manu_hd8_pkgfn.json"
    if f.exists():
        runs = json.loads(f.read_text())
        root = ORC / "results" / "step3_hd8" / "pkgfn_rec" / "q1"

        def at_2240(rec):
            return [c["regret"] for c in rec["checkpoints"] if c["cost_target"] == 2240][0]

        cols = {f"runner {kind}": {int(s): at_2240(r) for s, r in runs.get(kind, {}).items()} for kind in ("old", "dimscaled")}
        for tag, label in (("_map", "ORC MAP"), ("", "ORC SAAS (a)"), ("_point", "ORC median model (d)")):
            cols[label] = {s: at_2240(json.loads((root / f"pending{tag}_seed{s}.json").read_text())) for s in range(24)}
        L += ["## pKGFN on the 20-input Manu (first session, 24 seeds, the recommendation at cost 2240)", "",
              "Scored as published: `orc/pkgfn_rec.py`'s refined recommendation at the last state with cost <= 2240.", "",
              "- " + ", ".join(f"{k} {10 ** lg(list(v.values())).mean():.2e} ({len(v)})" for k, v in cols.items() if v), ""]
        same = [s for s in cols["runner old"] if abs(cols["runner old"][s] - cols["ORC MAP"][s]) <= 1e-9 * max(1.0, cols["ORC MAP"][s])]
        if cols["runner old"]:
            L += [f"The runner's `old` reruns equal ORC's committed MAP run on {len(same)} of {len(cols['runner old'])} seeds "
                  "(the regret at 2240 agrees to nine digits), so this arm reproduces across machines and `dimscaled` is "
                  "compared with ORC's arms directly.", ""]
        L += ["| first - second | on the seeds both have |", "|---|---|"]
        for first, second in (("runner dimscaled", "ORC MAP"), ("runner dimscaled", "ORC SAAS (a)"),
                              ("runner dimscaled", "ORC median model (d)"), ("ORC MAP", "ORC SAAS (a)")):
            seeds = sorted(set(cols[first]) & set(cols[second]))
            if len(seeds) < 3:
                continue
            d = lg([cols[first][s] for s in seeds]) - lg([cols[second][s] for s in seeds])
            L.append(f"| {first} - {second} | {paired(d, rng)} |")
        L.append("")
    (HERE / "map_prior_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
