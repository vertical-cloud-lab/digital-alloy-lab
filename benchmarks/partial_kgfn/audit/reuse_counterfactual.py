"""Audit check: how much of pKGFN's lead is the price of a new powder at every EIFN evaluation?

Issue 464's EIFN baseline pays 1051 per evaluation: CALPHAD (1) and an atomization (300) for a
new composition and powder each time, then the five downstream experiments (750). pKGFN may
print on a powder it already has, and nearly all of its spend does (RESULTS.md: "The gain comes
from single tracks and pads on the design powders"). ``check_powder_value.py`` shows the powder is
worth almost nothing on this problem, so a full-evaluation method that reused one of the 16
design powders would give up little and pay 750 per evaluation.

No such arm was run. This script reads the committed runs and asks the nearest question they can
answer: where is pKGFN when it has spent what EIFN's n evaluations would cost at 750 each? That
is pKGFN at the last state with cost <= 16 * 1051 + 750 n, against EIFN after n evaluations, next
to the published design at the same spend (EIFN at the last evaluation it could pay for at 1051).
It is a counterfactual, not a result: it assumes EIFN restricted to the design powders would do
as well per evaluation as the EIFN that was run. The runs stop at 24 evaluations, so it says
nothing past a spend of 17.1 full passes.

    python -m benchmarks.partial_kgfn.audit.reuse_counterfactual

Writes ``reuse_counterfactual_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PK = HERE.parent / "orc" / "results_pkgfn"
C = HERE.parent / "orc" / "results_followup" / "c_lpbf"
FLOOR = 1e-6
FULL, REUSE, N_INIT = 1051.0, 750.0, 16
SEEDS = range(48)


def load(path: Path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        return json.load(f)


def pkgfn(seed: int, point: bool = False) -> list[dict]:
    if point:
        return load(PK / f"pk_lpbf/pkgfn/q1/pending_point_long_seed{seed}.json.gz")["history"]
    for p in (PK / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz",
              PK / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"):
        if p.exists():
            return load(p)["history"]
    raise FileNotFoundError(seed)


def eifn(seed: int, arm: str) -> list[dict]:
    if arm == "sab":
        return load(PK / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{seed}.json")["history"]
    return load(C / f"eifn/q1/pending_seed{seed}.json")["history"]


def last_at_or_under(h: list[dict], cost: float, key: str) -> float:
    ok = [e for e in h if e["cost"] <= cost + 1e-9]
    return float(ok[-1][key])


def lg(x):
    return np.log10(np.maximum(np.asarray(x, float), FLOOR))


def paired(d: np.ndarray, rng) -> str:
    d = d[np.isfinite(d)]
    bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(20000)])
    flips = rng.choice([-1.0, 1.0], size=(200000, d.size))
    p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / 200001
    who = "pKGFN" if d.mean() < 0 else "EIFN"
    return (f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}], p {p:.3f}, "
            f"pKGFN better on {int((d < 0).sum())} of {d.size} ({who} {10 ** abs(d.mean()):.2f}x lower)")


def main() -> None:
    rng = np.random.default_rng(20261225)
    L = ["# pKGFN against EIFN if EIFN's evaluations reused a design powder (a counterfactual)", "",
         "Written by `audit/reuse_counterfactual.py` from the committed runs. EIFN after n evaluations is",
         "compared with pKGFN at the last state that has spent no more than 16 x 1051 + 750 n, the cost of",
         "those n evaluations without CALPHAD and atomization. d = log10 regret (pKGFN) - log10 regret (EIFN),",
         "paired by seed, mean [95% bootstrap interval], sign-flip p. Alongside: the published design at the",
         "same spend (EIFN at the last evaluation it has paid for at 1051 each), and the published comparison",
         "at budget n.", ""]
    arms = {"pKGFN (a)": False, "pKGFN (d)": True}
    for label, point in arms.items():
        for score, key, earm in (("refined recommendation", "regret_refined", "sab"),
                                 ("C's rule", "regret_recommended", "sab"), ("C's rule", "regret_recommended", "c")):
            ename = "EIFN, sample_around_best" if earm == "sab" else "EIFN, C's runs"
            L += [f"## {label} against {ename}, {score}", "",
                  "| EIFN evaluations n | spend at 750 n (full passes) | published design at that spend | "
                  "EIFN paying 750 per evaluation, at that spend | published, at budget n |", "|---|---|---|---|---|"]
            for n in (8, 12, 16, 20, 24):
                pub, cf, same = [], [], []
                for s in SEEDS:
                    try:
                        hp = pkgfn(s, point)
                    except FileNotFoundError:
                        continue
                    he = eifn(s, earm)
                    e = lg(he[n][key])
                    if hp[-1]["cost"] >= (N_INIT + n) * FULL - FULL:  # the run got (nearly) to the budget
                        pub.append(lg(last_at_or_under(hp, (N_INIT + n) * FULL, key)) - e)
                    spend = N_INIT * FULL + REUSE * n
                    pk = lg(last_at_or_under(hp, spend, key))
                    cf.append(pk - e)
                    same.append(pk - lg(last_at_or_under(he, spend, key)))
                L.append(f"| {n} | {REUSE * n / FULL:.1f} | {paired(np.array(same), rng)} | {paired(np.array(cf), rng)} | "
                         f"{paired(np.array(pub), rng)} |")
            # the same two comparisons averaged over ranges of n, per seed, then over seeds
            for lo, hi in ((1, 24), (13, 24)):
                cf, same = [], []
                for s in SEEDS:
                    try:
                        hp = pkgfn(s, point)
                    except FileNotFoundError:
                        continue
                    he = eifn(s, earm)
                    spends = [N_INIT * FULL + REUSE * n for n in range(lo, hi + 1)]
                    pk = [lg(last_at_or_under(hp, c, key)) for c in spends]
                    cf.append(np.mean([a - lg(he[n][key]) for a, n in zip(pk, range(lo, hi + 1))]))
                    same.append(np.mean([a - lg(last_at_or_under(he, c, key)) for a, c in zip(pk, spends)]))
                L.append(f"| mean over n = {lo} to {hi} | {REUSE * lo / FULL:.1f} to {REUSE * hi / FULL:.1f} | "
                         f"{paired(np.array(same), rng)} | {paired(np.array(cf), rng)} | |")
            L.append("")
    (HERE / "reuse_counterfactual_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
