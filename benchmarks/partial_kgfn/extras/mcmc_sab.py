"""BoTorch's ``sample_around_best`` in place of the local starts: the hosted check (issue 343).

The EIFN MC-pending arm with BoTorch's own option (``orc/step3.py run --sample-around-best``):
BoTorch's sequential greedy, whose raw samples at every step, the first included, add
``raw_samples`` (128) truncated-normal perturbations of the best observed point (the best 5%
by the network's posterior mean, at least one) with standard deviation ``--sab-sigma`` in
units of the box width. ``NetworkQLogEI``'s ``X_baseline`` lets BoTorch find the observed
points (``mcmc_network.py``). Two settings ran on a GitHub runner (``mcmc_sab_hosted.sh``):
sigma = 1e-3, BoTorch's default, and sigma = 0.025, the width of the local starts.

Every run starts from the same design and initial NUTS fit as the first ORC session's runs of
its seed, so it pairs with ORC's MC-pending runs with local starts
(``orc/results/step3/eifn/q*/pending_local_*``, ``greedy_batch_local_starts``) and with
BoTorch's default starts (``pending_logmax_*``, the corrected qLogEI). The machines differ,
and two runs of one method on the two machines drift apart within the first batches (as for
the exact fantasy runs), so the pairing is by seed and initial fit, as between any two methods.

Statistics follow ``orc/analyze.py``: log10 regret of the best observed point, averaged over
seeds (a geometric mean), 95% percentile bootstrap intervals that resample the same seeds for
every method, paired differences per seed, and two-sided sign-flip permutation p-values
(``mcmc_holm.py``) with Holm's adjustment within each family of comparisons at q = 2, 4 and 8.
q = 1, run later with sigma = 0.025 only, pairs with ORC's q = 1 runs (default starts, and local
starts for every point) and keeps raw p-values. Run from the repo root::

    python -m benchmarks.partial_kgfn.extras.mcmc_sab

It also summarizes the same-state check (``mcmc_sab_state.py``, ``results/mcmc_batch/
sample_around_best/state/``): the four ways of starting the search at one late state per seed,
all on one machine. Writes ``results/sab_tables.md``, ``results/sab.json`` and
``figures/mcmc_sample_around_best.png``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.extras import mcmc_fixed_fantasy as FF  # noqa: E402
from benchmarks.partial_kgfn.extras.mcmc_holm import holm, sign_flip_p  # noqa: E402
from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402

HERE = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn, one up from extras/
SAB = HERE / "results" / "mcmc_batch" / "sample_around_best"
ORC = HERE / "orc" / "results" / "step3"
FIG = HERE / "figures"
OUT_MD = HERE / "results" / "sab_tables.md"
OUT_JSON = HERE / "results" / "sab.json"
QS = (1, 2, 4, 8)
BUDGET = 2240.0
MID = (1260.0, 1750.0)
N_FLIPS = 200_000
SAB_ARMS = {"saas_sab_s001": "sample_around_best, σ = 1e-3", "saas_sab_s025": "sample_around_best, σ = 0.025"}
# validated with the dataviz validator (light surface): lightness, chroma, CVD and normal-vision
# separation pass; contrast is below 3:1 for orange and aqua, so every curve is named in the
# legend and its numbers are in the tables
COL = {"saas_local": A.BLUE, "saas_logmax": A.GRAY, "saas": A.GRAY, "saas_sab_s001": A.ORANGE, "saas_sab_s025": A.AQUA}
MACHINE = {"saas_local": "ORC, 1 core", "saas_logmax": "ORC, 1 core", "saas": "ORC, 1 core",
           "saas_local_hosted": "GitHub runner, 2 threads",
           "saas_sab_s001": "GitHub runner, 2 threads", "saas_sab_s025": "GitHub runner, 2 threads"}


def K(q: int, variant: str) -> tuple:
    return ("eifn", q, "pending", variant)


def default_v(q: int) -> str:
    """ORC's default-start MC-pending runs: the corrected qLogEI for q > 1; at q = 1 the two agree."""
    return "saas" if q == 1 else "saas_logmax"


def label(variant: str) -> str:
    return {"saas_local": "local starts (ORC)", "saas_logmax": "default starts (ORC)", "saas": "default starts (ORC)",
            "saas_local_hosted": "local starts (GitHub runner)"}.get(variant, SAB_ARMS.get(variant, variant))


def load() -> dict:
    runs = A.load_step3(ORC)
    for p in sorted((SAB / "eifn").glob("q*/*_seed*.json")):
        r = json.loads(p.read_text())
        tag = r.get("settings", {}).get("tag", "")
        variant = r.get("nodes", "saas") + tag
        assert variant not in ("saas_local", "saas_logmax", "saas"), p  # never shadow ORC's runs
        runs[(r["family"], r["q"], r["method"], variant)][r["seed"]] = r
    return runs


def diff(runs, a, b, seeds, cost=BUDGET) -> np.ndarray:
    return np.array([FF.regret_at(runs[a][s], cost) - FF.regret_at(runs[b][s], cost) for s in seeds])


def method_table(runs, q, variants, seeds, lines) -> dict:
    idx = A.boot_idx(len(seeds))
    lines.append("| method | final regret, geometric mean [95% CI] | median | batches with two points within 0.05 | "
                 "acquisition s per batch | NUTS s per batch | machine |")
    lines.append("|---|---|---|---|---|---|---|")
    out = {}
    for v in variants:
        rs = [runs[K(q, v)][s] for s in seeds]
        fin = np.array([FF.regret_at(r, BUDGET) for r in rs])
        m, lo, hi = A.boot_ci(fin, idx)
        cp = [FF.close_pairs(r) for r in rs] if q > 1 else []  # a one-point batch has no pairs
        nc, nb = sum(c[0] for c in cp), sum(c[1] for c in cp)
        acq = np.mean([np.mean([e["acq_seconds"] for e in A.hist(r)[1:]]) for r in rs])
        fit = np.mean([np.mean([e["fit_seconds"] for e in A.hist(r)[1:]]) for r in rs])
        out[v] = {"gm": 10 ** m, "ci": [10 ** lo, 10 ** hi], "median": float(np.median(10 ** fin)),
                  "close": [nc, nb], "acq_s": float(acq), "fit_s": float(fit)}
        lines.append(f"| {label(v)} | {10 ** m:.2e} [{10 ** lo:.2e}, {10 ** hi:.2e}] | {np.median(10 ** fin):.2e} | "
                     f"{f'{nc} of {nb}' if q > 1 else 'n/a'} | {acq:.1f} | {fit:.1f} | {MACHINE.get(v, '?')} |")
    lines.append("")
    return out


def pair_rows(runs, q, pairs, seeds, lines) -> list[dict]:
    idx = A.boot_idx(len(seeds))
    lines.append(f"Paired log10 regret, first minus second (negative: the first is better), {len(seeds)} seeds:\n")
    lines.append("| comparison | cost 1260 | cost 1750 | cost 2240 (budget) | p at the budget | "
                 "seeds where the first is better (ties) |")
    lines.append("|---|---|---|---|---|---|")
    rows = []
    for a, b in pairs:
        cells = []
        for c in (*MID, BUDGET):
            m, lo, hi = A.boot_ci(diff(runs, K(q, a), K(q, b), seeds, c), idx)
            cells.append((m, lo, hi))
        d = diff(runs, K(q, a), K(q, b), seeds)
        row = {"q": q, "first": a, "second": b, "n": len(seeds), "mid": [list(c) for c in cells[:2]],
               "mean": cells[2][0], "ci95": [cells[2][1], cells[2][2]], "p": sign_flip_p(d, N_FLIPS),
               "first_better": int((d < -1e-12).sum()), "ties": int((np.abs(d) <= 1e-12).sum())}
        rows.append(row)
        lines.append(f"| {label(a)} minus {label(b)} | "
                     + " | ".join(f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}]" for m, lo, hi in cells)
                     + f" | {row['p']:.3f} | {row['first_better']} of {len(seeds)} ({row['ties']}) |")
    lines.append("")
    return rows


def figure(runs, res) -> None:
    import matplotlib.pyplot as plt

    qs = [q for q in QS if q in res]
    if not qs:
        return
    grid = np.arange(A.INIT_COST, BUDGET + 81, 10.0)  # final values held past the budget
    ncol = 2 if len(qs) == 4 else len(qs)
    nrow = -(-len(qs) // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.6 * ncol, 3.5 * nrow + 0.5), sharey=True, squeeze=False)
    for ax, q in zip(axes.flat, qs):
        A.style(ax)
        seeds = res[q]["seeds"]
        variants = res[q]["variants"]
        dflt = default_v(q)
        styles = {K(q, v): (COL.get(v, A.MAGENTA), "--" if v == dflt else "-",
                            1.4 if v == dflt else 2.0, v != dflt) for v in variants}
        A.draw_curves(ax, runs, "eifn", [K(q, v) for v in variants], styles, seeds, "cost", grid,
                      labels={K(q, v): label(v) for v in variants})
        ax.axvline(BUDGET, color=A.TEXT2, lw=0.8, ls=":")
        ax.text(BUDGET - 8, ax.get_ylim()[1], "budget", color=A.TEXT2, fontsize=7, ha="right", va="top")
        txt = ["local starts at every point (q = 1)"] if q == 1 else []
        txt.append("minus local starts at the budget (log10):")
        for r in res[q]["pairs"]:
            if r["second"] == "saas_local" and r["first"] in SAB_ARMS:
                sig = r["first"].split("_s")[-1]
                txt.append(f"σ = {'1e-3' if sig == '001' else '0.025'}: {r['mean']:+.2f} "
                           f"[{r['ci95'][0]:+.2f}, {r['ci95'][1]:+.2f}]")
        ax.text(0.03, 0.04, "\n".join(txt), transform=ax.transAxes, color=A.TEXT, fontsize=7.2, ha="left",
                va="bottom")
        kind = "sequential" if q == 1 else "MC pending points"
        ax.set_title(f"EIFN, q = {q}, {kind} ({len(seeds)} seeds)", fontsize=9, color=A.TEXT, loc="left")
        ax.set_xlabel("cumulative cost", fontsize=8)
    for ax in axes[:, 0]:
        ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
    seen = {}  # every panel's curves once (q = 1 has one sample_around_best arm)
    for ax in axes.flat:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(ll, hh)
    order = [label(v) for v in ("saas_logmax", "saas_local", *SAB_ARMS, "saas_local_hosted")]
    lab = sorted(seen, key=lambda x: order.index(x) if x in order else len(order))
    fig.legend([seen[x] for x in lab], lab, fontsize=8, frameon=False, loc="lower center", ncol=len(lab))
    fig.tight_layout(rect=(0, 0.5 / (3.5 * nrow + 0.5), 1, 1))
    fig.savefig(FIG / "mcmc_sample_around_best.png", dpi=150)
    plt.close(fig)


STATE_METHODS = {"default": "default starts", "local": "local starts", "sab_s001": SAB_ARMS["saas_sab_s001"],
                 "sab_s025": SAB_ARMS["saas_sab_s025"]}


def state_check(lines) -> dict:
    """``mcmc_sab_state.py``: the four ways of starting the search at one late state per seed
    (after 16 evaluations of the seed's first MC-pending run), all on the GitHub runner, every
    batch scored by its qEI with the same 4096 QMC samples. Ratios are to the local starts'."""
    out = {}
    for q in QS:
        recs = [json.loads(p.read_text()) for p in sorted((SAB / "state").glob(f"q{q}_seed*.json"),
                                                          key=lambda p: int(p.stem.split("seed")[1]))]
        recs = [r for r in recs if all(m in r for m in STATE_METHODS)]
        if not recs:
            continue
        n = len(recs)
        idx = A.boot_idx(n)
        if not out:
            lines.append("## Same state, four batches (GitHub runner)\n")
            lines.append("At one late state per seed (after 16 evaluations of the seed's first MC-pending run, the "
                         "state of `orc/batch_check.py`), the next batch built four ways with the run's settings and "
                         "seed, all scored by their qEI on the SAAS network with the same 4096 QMC samples. Ratios are "
                         "to the local starts' batch: geometric means over seeds with 95% bootstrap intervals.\n")
            lines.append("| q | seeds | method | qEI / local starts' | at least as good as local starts | "
                         "best point's regret, geometric mean | closest pair in the batch, median | s per batch |")
            lines.append("|---|---|---|---|---|---|---|---|")
        row = {"seeds": [r["seed"] for r in recs], "methods": {}}
        loc = np.array([r["local"]["qei"] for r in recs])
        for m, name in STATE_METHODS.items():
            v = np.array([r[m]["qei"] for r in recs])
            lr = np.log10(np.maximum(v, 1e-300) / np.maximum(loc, 1e-300))
            mm, lo, hi = A.boot_ci(lr, idx)
            ge = int((v >= loc * (1 - 1e-9)).sum())
            reg = 10 ** np.mean(np.log10(np.maximum([r[m]["regret_best_in_batch"] for r in recs], A.FLOOR)))
            dmin = float(np.median([r[m]["min_distance"] for r in recs]))
            sec = float(np.mean([r[m]["seconds"] for r in recs]))
            row["methods"][m] = {"ratio": 10 ** mm, "ci": [10 ** lo, 10 ** hi], "at_least_local": ge,
                                 "regret_best_in_batch": float(reg), "min_distance": dmin, "seconds": sec}
            ratio = "1" if m == "local" else f"{10 ** mm:.2f} [{10 ** lo:.2f}, {10 ** hi:.2f}]"
            lines.append(f"| {q} | {n} | {name} | {ratio} | {'' if m == 'local' else f'{ge} of {n}'} | "
                         f"{reg:.2e} | {dmin:.2f} | {sec:.1f} |")
        match = [abs(r["old_pending"]["qei"] / r["orc_old_pending_qei"] - 1) for r in recs if r.get("orc_old_pending_qei")]
        row["state_vs_orc_rel"] = [float(x) for x in match]
        row["early_vs_orc_rel"] = [float(abs(r["early"]["qei"] / r["early"]["orc_qei"] - 1)) for r in recs
                                   if r.get("early", {}).get("orc_qei")]
        out[q] = row
    if out:
        lines.append("")
        m = [x for r in out.values() for x in r["state_vs_orc_rel"]]
        e = [x for r in out.values() for x in r["early_vs_orc_rel"]]
        if m:
            lines.append(f"The rebuilt states are this machine's, not ORC's: the NUTS refit at the late state drifts "
                         f"across machines, as the runs do, so the first run's own batch there has a qEI within a "
                         f"relative {np.median(m):.2f} (median; at most {max(m):.2f}) of what `orc/batch_check.py` "
                         f"recorded on ORC. All four methods share each rebuilt state, so the comparison is within "
                         f"one machine.")
            if e:
                lines.append(f"Without a refit the machines agree: at the first state (the committed initial fit) the "
                             f"run's first batch scores within a relative {max(e):.0e} of ORC's record ({len(e)} "
                             f"states).")
            lines.append("")
    return out


def main() -> None:
    runs = load()
    lines = ["# BoTorch's sample_around_best in place of the local starts (hosted check)\n",
             "Written by `mcmc_sab.py`. EIFN with MC pending points on Manu, q = 2, 4 and 8, the budget of 24 "
             "evaluations after 8 initial ones (cost 2240), and q = 1 where it ran. `sample_around_best` arms: BoTorch's sequential greedy "
             "with the option at every step, on a GitHub runner; the other arms are the first ORC session's runs "
             "of the same seeds, from the same initial fits. Compute times are not comparable across machines.\n"]
    res, all_rows = {}, []
    for q in QS:
        present = [v for v in SAB_ARMS if runs.get(K(q, v))]
        if not present:
            continue
        variants = [default_v(q), "saas_local"] + present
        if runs.get(K(q, "saas_local_hosted")):
            variants.append("saas_local_hosted")
        seeds = A.seeds_common(runs, [K(q, v) for v in variants])
        if not seeds:
            continue
        lines.append(f"## q = {q}, seeds {seeds[0]}-{seeds[-1]} ({len(seeds)})\n")
        if q == 1:
            lines.append("At q = 1 every point is a batch's first, so ORC's local starts start every point locally "
                         "(`--local-first`), while `sample_around_best` keeps its 128 Sobol points beside the "
                         "perturbations.\n")
        tab = method_table(runs, q, variants, seeds, lines)
        pairs = [(v, "saas_local") for v in present] + [(v, default_v(q)) for v in present]
        if len(present) == 2:
            pairs.append(("saas_sab_s025", "saas_sab_s001"))
        pairs.append(("saas_local", default_v(q)))
        if "saas_local_hosted" in variants:
            pairs.append(("saas_local_hosted", "saas_local"))
        rows = pair_rows(runs, q, pairs, seeds, lines)
        res[q] = {"seeds": seeds, "variants": variants, "methods": tab, "pairs": rows}
        all_rows += rows
    # Holm within each family: sample_around_best against local starts, and against default starts,
    # at q = 2, 4 and 8 (the planned check). q = 1, added later against a different local-start
    # method (every point local), keeps raw p-values.
    for second in ("local", "default"):
        fam = [r for r in all_rows if r["first"] in SAB_ARMS and r["q"] > 1
               and r["second"] == ("saas_local" if second == "local" else default_v(r["q"]))]
        for r, a in zip(fam, holm([r["p"] for r in fam])):
            r["p_holm"] = a
    lines.append("## Summary at the budget\n")
    lines.append("| q | seeds | " + " | ".join(f"{SAB_ARMS[v]} minus local starts" for v in SAB_ARMS) + " | "
                 + " | ".join(f"{SAB_ARMS[v]} minus default starts" for v in SAB_ARMS) + " | local minus default starts |")
    lines.append("|---|---|" + "---|" * (2 * len(SAB_ARMS) + 1))
    for q, r in res.items():
        cell = {}
        for row in r["pairs"]:
            ph = f", Holm {row['p_holm']:.2f}" if "p_holm" in row else ""
            cell[(row["first"], row["second"])] = (f"{row['mean']:+.2f} [{row['ci95'][0]:+.2f}, {row['ci95'][1]:+.2f}]; "
                                                   f"p {row['p']:.2f}{ph}")
        d = default_v(q)
        cs = [cell.get((v, "saas_local"), "") for v in SAB_ARMS] + [cell.get((v, d), "") for v in SAB_ARMS]
        lines.append(f"| {q} | {len(r['seeds'])} | " + " | ".join(cs) + f" | {cell[('saas_local', d)]} |")
    lines.append("")
    state = state_check(lines)
    OUT_MD.write_text("\n".join(lines))
    OUT_JSON.write_text(json.dumps({"runs": {str(q): r for q, r in res.items()},
                                    "state": {str(q): r for q, r in state.items()}}, indent=1, default=float))
    figure(runs, res)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
