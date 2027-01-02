"""Audit analysis: does the MAP baseline's deficit come from its prior? (issue 343, recommendation 3)

Reads the reruns that ``map_prior_rerun.py`` made on the audit's runner (one file per seed
under ``audit/map_rerun_raw/``, so an interrupted rerun resumes where it stopped) and compares,
by seed:

- ``old`` (the repo's ``fit_map_node``, BoTorch's priors from before 0.12) against the committed
  ORC runs of the same arm: the calibration. The two machines do not reproduce each other run for
  run (see AUDIT.md), so this is a comparison of distributions over the same seeds;
- ``dimscaled`` (the same kernel with BoTorch 0.17.2's default priors) against ``old``, and
  against the committed SAAS (a) and median-model (d) arms.

    python -m benchmarks.partial_kgfn.audit.map_prior_analysis

Writes ``map_prior_output.md`` next to this file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORC = HERE.parent / "orc"
RAW = HERE / "map_rerun_raw"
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


def load_eifn(name: str) -> dict:
    """Each EIFN rerun's per-step scores, by kind and seed."""
    out = {}
    for f in sorted((RAW / name / "eifn" / "q1").glob("pending_map_*_seed*.json")):
        run = json.loads(f.read_text())
        kind = f.name.split("pending_map_")[1].split("_seed")[0]
        out.setdefault(kind, {})[str(run["seed"])] = {
            "total_seconds": run["total_seconds"], "settings": run["settings"],
            "history": [{k: h[k] for k in KEEP if k in h} for h in run["history"]]}
    return out


def load_pkgfn() -> dict:
    """The pKGFN MAP arm on the 20-input Manu, scored as published by orc/pkgfn_rec.py."""
    out = {}
    for f in sorted((RAW / "manu_hd8" / "pkgfn_rec" / "q1").glob("pending_map_*_seed*.json")):
        rec = json.loads(f.read_text())
        kind = f.name.split("pending_map_")[1].split("_seed")[0]
        out.setdefault(kind, {})[str(rec["seed"])] = {
            "grid_match": rec["grid_match"],
            "checkpoints": [{k: c[k] for k in ("cost_target", "batch", "cost", "regret", "regret_grid")} for c in rec["checkpoints"]]}
    return out


def lg(a):
    return np.log10(np.maximum(np.asarray(a, float), FLOOR))


def _own_rng(d: np.ndarray):
    """A generator seeded by the differences themselves, so a row keeps its interval when other rows are added."""
    return np.random.default_rng(int.from_bytes(hashlib.sha256(np.ascontiguousarray(d, dtype=float).tobytes()).digest()[:8], "little"))


def paired(d: np.ndarray, rng) -> str:
    if d.size < 3:
        return "n < 3"
    rng = _own_rng(d)
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(20000)])
    flips = rng.choice([-1.0, 1.0], size=(200000, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / 200001
    return (f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}], p {p:.3f}, "
            f"first better on {int((d < 0).sum())} of {d.size} ({10 ** abs(d.mean()):.1f}x)")


def short(d: np.ndarray, rng) -> str:
    rng = _own_rng(d)
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(10000)])
    return f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}] ({10 ** abs(d.mean()):.1f}x)"


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    rng = np.random.default_rng(20261225)
    L = ["# The MAP baseline with BoTorch's current default prior", "",
         "Written by `audit/map_prior_analysis.py` from reruns on the audit's runner (`map_prior_rerun.py`).",
         "`old` is the repo's `fit_map_node` unchanged (Gamma(3, 6) lengthscale prior, as before BoTorch 0.12);",
         "`dimscaled` is the same Matern-5/2 ARD kernel with BoTorch 0.17.2's default priors; `dimscaled_r16` is",
         "`dimscaled` with 16 restarts from 512 raw samples in the acquisition search instead of 4 from 128, and `old_r16` is",
         "`old` with that wider search (the published arm with only its search changed). ORC arms are the",
         "committed runs. d = log10 regret (first) - log10 regret (second) at the end of the run, paired by seed;",
         "mean [95% bootstrap interval], sign-flip p. Regrets floored at 1e-6 as in the published analysis.", ""]
    for name, P in PROBLEMS.items():
        runs = load_eifn(name)
        if not runs:
            continue
        L += [f"## {P['title']}", ""]

        def committed(tag, seed, key):
            return json.loads((P["committed"] / f"pending{tag}_seed{seed}.json").read_text())["history"][-1][key]

        for key in P["scores"]:
            cols = {}
            for kind in ("old", "dimscaled", "dimscaled_r16", "old_r16"):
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
                                  ("runner dimscaled_r16", "ORC SAAS (a)"), ("runner dimscaled_r16", "ORC MAP"),
                                  ("runner old_r16", "runner old"), ("runner old_r16", "ORC MAP"),
                                  ("runner old_r16", "ORC SAAS (a)"), ("runner dimscaled_r16", "runner old_r16")):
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
                wide, narrow = cols.get("runner dimscaled_r16"), cols.get("runner dimscaled")
                if wide and narrow:  # is the wider search's gain only the runs it frees from the local optimum?
                    common = sorted(set(wide) & set(narrow))
                    L += [f"The wider search against the published one, split by where the runs end ({len(common)} seeds both have):", "",
                          "| seeds | n | geometric-mean final regret, published search | wider search | wider - published |", "|---|---|---|---|---|"]
                    for label, sel in (("end below 0.01 with both searches", lambda s: narrow[s] <= 0.01 and wide[s] <= 0.01),
                                       ("stuck with the published search, freed by the wider one", lambda s: narrow[s] > 0.01 and wide[s] <= 0.01),
                                       ("stuck with both", lambda s: narrow[s] > 0.01 and wide[s] > 0.01),
                                       ("stuck with the wider search only", lambda s: narrow[s] <= 0.01 and wide[s] > 0.01)):
                        ss = [s for s in common if sel(s)]
                        if not ss:
                            L.append(f"| {label} | 0 | | | |")
                            continue
                        a, b = lg([wide[s] for s in ss]), lg([narrow[s] for s in ss])
                        dd = a - b
                        L.append(f"| {label} | {len(ss)} | {10 ** b.mean():.2e} | {10 ** a.mean():.2e} | "
                                 + (paired(dd, rng) if len(ss) >= 3 else f"{dd.mean():+.2f}") + " |")
                    L.append("")
                    saas = cols["ORC SAAS (a)"]
                    ss = [s for s in common if wide[s] <= 0.01 and saas[s] <= 0.01]
                    if len(ss) >= 3:
                        dd = lg([wide[s] for s in ss]) - lg([saas[s] for s in ss])
                        L += [f"On the {len(ss)} seeds where neither the wider-search MAP run nor ORC's SAAS (a) run ends stuck, "
                              f"wider-search MAP - SAAS (a): {paired(dd, rng)}.", ""]
                    # the same under the published search: is MAP against SAAS only a count of stuck runs there?
                    for label, col in (("ORC's published MAP run", cols["ORC MAP"]),
                                       ("the default-prior MAP run with the published search", narrow)):
                        ss = [s for s in sorted(set(col) & set(saas)) if col[s] <= 0.01 and saas[s] <= 0.01]
                        if len(ss) >= 3:
                            dd = lg([col[s] for s in ss]) - lg([saas[s] for s in ss])
                            L += [f"On the {len(ss)} seeds where neither {label} nor ORC's SAAS (a) run ends stuck, "
                                  f"that MAP run - SAAS (a): {paired(dd, rng)}.", ""]
        if runs.get("old"):  # the calibration step by step: where does the runner's unchanged arm leave ORC's run?
            first = {}
            for sd, r in sorted(runs["old"].items(), key=lambda t: int(t[0])):
                orc_h = json.loads((P["committed"] / f"pending_map_seed{sd}.json").read_text())["history"]
                diff = [i for i, (x, y) in enumerate(zip(r["history"], orc_h))
                        if any(abs(x[k] - y[k]) > 1e-9 * max(1.0, abs(y[k])) for k in ("regret_best_observed", "regret_recommended"))]
                first[int(sd)] = diff[0] if diff else None
            same = [sd for sd, v in first.items() if v is None]
            L += [f"**Calibration, step by step.** The runner's `old` rerun has ORC's recorded regrets at every step on {len(same)} of "
                  f"{len(first)} seeds. First step at which they differ, by seed: "
                  + ", ".join(f"{sd}: {'never' if v is None else v}" for sd, v in first.items()) + ".", ""]
        if runs.get("dimscaled"):  # the same comparison along the run, not only at its end (second session)
            key = P["scores"][0]
            n_all = 48 if name == "lpbf" else 24
            seeds = sorted(int(s) for s in runs["dimscaled"])

            def hist(tag, seed):
                return json.loads((P["committed"] / f"pending{tag}_seed{seed}.json").read_text())["history"]

            orc = {tag: {s: hist(tag, s) for s in seeds} for tag in ("_map", "", "_point")}
            L += [f"**Along the run** (`{key}`, the {len(seeds)} seeds `dimscaled` has; d as above, with its factor):", "",
                  "| evaluations after the design | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |",
                  "|---|---|---|---|---|"]
            for step in (4, 8, 12, 16, 20, 24):
                dm = lg([runs["dimscaled"][str(s)]["history"][step][key] for s in seeds])
                c = {tag: lg([orc[tag][s][step][key] for s in seeds]) for tag in orc}
                L.append(f"| {step} | " + " | ".join(short(x, rng) for x in (dm - c["_map"], dm - c[""], dm - c["_point"], c["_map"] - c[""])) + " |")
            L.append("")
        for wide_kind, narrow_kind in (("dimscaled_r16", "dimscaled"), ("old_r16", "old")):  # the wider search along the run
            if not (runs.get(wide_kind) and runs.get(narrow_kind)):
                continue
            key = P["scores"][0]
            seeds = sorted(set(runs[wide_kind]) & set(runs[narrow_kind]), key=int)
            if len(seeds) < 3:
                continue
            L += [f"**The wider search along the run** (`{key}`; `{wide_kind}` - `{narrow_kind}`, both on the runner, {len(seeds)} seeds):", "",
                  "| evaluations after the design | d |", "|---|---|"]
            for st in (4, 8, 12, 16, 20, 21, 22, 23, 24):
                L.append(f"| {st} | " + short(lg([runs[wide_kind][s]["history"][st][key] for s in seeds])
                                             - lg([runs[narrow_kind][s]["history"][st][key] for s in seeds]), rng) + " |")
            L.append("")
        secs = {k: np.median([r["total_seconds"] for r in v.values()]) for k, v in runs.items()}
        L += ["Median wall-clock per run on the runner (loaded, so only a rough guide): "
              + ", ".join(f"{k} {v:.0f} s" for k, v in secs.items()) + ".", ""]
    runs = load_pkgfn()
    if runs:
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
        seeds = sorted(cols["runner dimscaled"])
        if len(seeds) >= 3:  # by cost: the arms end on the same plateau (AUDIT.md, finding 8), so the end hides when each got there
            def at(rec, ct):
                return [c["regret"] for c in rec["checkpoints"] if c["cost_target"] == ct][0]

            orc = {tag: {s: json.loads((root / f"pending{tag}_seed{s}.json").read_text()) for s in seeds} for tag in ("_map", "", "_point")}
            L += [f"**By cost** (the {len(seeds)} seeds `dimscaled` has; geometric-mean regret, and d with its factor):", "",
                  "| cost | dimscaled | ORC MAP | ORC SAAS (a) | dimscaled - ORC MAP | dimscaled - ORC SAAS (a) | dimscaled - ORC (d) | ORC MAP - ORC SAAS (a) |",
                  "|---|---|---|---|---|---|---|---|"]
            for ct in (840, 1120, 1400, 1680, 1960, 2240):
                dm = lg([at(runs["dimscaled"][str(s)], ct) for s in seeds])
                c = {tag: lg([at(orc[tag][s], ct) for s in seeds]) for tag in orc}
                L.append(f"| {ct} | {10 ** dm.mean():.2e} | {10 ** c['_map'].mean():.2e} | {10 ** c[''].mean():.2e} | "
                         + " | ".join(short(x, rng) for x in (dm - c["_map"], dm - c[""], dm - c["_point"], c["_map"] - c[""])) + " |")
            L.append("")
    (HERE / "map_prior_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
