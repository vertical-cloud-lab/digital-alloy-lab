"""Independent recomputation of the issue 343 / PR 381 headline numbers (audit for issue 464).

Reads only the raw per-seed files (``orc/results*/``, ``results/mcmc_batch/``) and writes
``audit/recompute_343_output.md``: each headline of the PR 381 description that rests on
per-seed BO runs, published next to recomputed, plus checks the published tables do not
have (the unfloored regrets, other tests and intervals, dropped seeds, start-state and
budget equality of the two arms, cross-session timing).

It imports nothing from the repo's analysis scripts. The one thing taken from them, after
the first recomputation disagreed with the tables, is the published rule itself, so that it
can be reproduced exactly: regrets floored at 1e-6 before the log, and a percentile bootstrap
of 2,000 resamples drawn with ``numpy.random.default_rng(343)``.

    OMP_NUM_THREADS=1 python benchmarks/partial_kgfn/audit/recompute_343.py
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]  # benchmarks/partial_kgfn
OUT = Path(__file__).resolve().parent / "recompute_343_output.md"
RNG_SEED = 20261225
N_BOOT = 20000
N_FLIP = 200000
PUB_FLOOR = 1e-6  # orc/analyze.py FLOOR
PUB_BOOT, PUB_SEED = 2000, 343  # orc/analyze.py B and boot_idx

S1 = "orc/results/step3"
S1HD = "orc/results/step3_hd8"
S2 = "orc/results_fixed_fantasy/step3"
FU = "orc/results_followup"
HOSTED = "results/mcmc_batch/sample_around_best"
BO, REC, NOISY = "regret_best_observed", "regret_recommended", "regret_best_noisy"


# ---------------------------------------------------------------------------
# Reading runs
# ---------------------------------------------------------------------------

_cache: dict = {}


def _runs(folder: str, name: str) -> dict[int, dict]:
    key = (folder, name)
    if key not in _cache:
        out = {}
        pat = re.compile(re.escape(name) + r"_seed(\d+)\.json$")
        for p in sorted((ROOT / folder).glob(f"{name}_seed*.json")):
            m = pat.fullmatch(p.name)
            if m:
                out[int(m.group(1))] = json.loads(p.read_text())
        _cache[key] = out
    return _cache[key]


@dataclass(frozen=True)
class Arm:
    """One arm: ``root/{eifn|pkgfn}/q{q}/{name}_seed*.json``.

    EIFN regret: ``metric`` of the last history record. pKGFN regret: ``regret`` of the
    ``pkgfn_rec`` checkpoint at cost target 2240 (the refined recommendation; the run's own
    record is the best of a 1024-point grid, 0.0601 on Manu)."""

    root: str
    q: int
    name: str
    metric: str = BO
    fam: str = "eifn"
    lo: int = 0
    hi: int = 10 ** 6

    def _keep(self, d: dict) -> dict:
        return {s: v for s, v in d.items() if self.lo <= s <= self.hi}

    def final(self) -> dict[int, float]:
        if self.fam == "eifn":
            return self._keep({s: r["history"][-1][self.metric] for s, r in _runs(f"{self.root}/eifn/q{self.q}", self.name).items()})
        return self._keep({s: [c for c in r["checkpoints"] if c["cost_target"] == 2240][0]["regret"]
                           for s, r in _runs(f"{self.root}/pkgfn_rec/q{self.q}", self.name).items()})

    def start(self) -> dict[int, float]:
        """Best evaluated regret of the initial design (EIFN: the same design gives the same value whatever
        the model), or the grid recommendation's regret at cost 560 (pKGFN: it also depends on the model,
        so arms with different node models differ here although their designs are the same)."""
        if self.fam == "eifn":
            return self._keep({s: r["history"][0][BO] for s, r in _runs(f"{self.root}/eifn/q{self.q}", self.name).items()})
        return self._keep({s: r["history"][0][REC] for s, r in _runs(f"{self.root}/pkgfn/q{self.q}", self.name).items()})

    def cost(self) -> dict[int, float]:
        if self.fam == "eifn":
            return self._keep({s: r["history"][-1]["cost"] for s, r in _runs(f"{self.root}/eifn/q{self.q}", self.name).items()})
        return self._keep({s: [c for c in r["checkpoints"] if c["cost_target"] == 2240][0]["cost"]
                           for s, r in _runs(f"{self.root}/pkgfn_rec/q{self.q}", self.name).items()})

    def seconds(self) -> dict[int, float]:
        """Wall seconds after the initial fit (acquisition + refits), as the run recorded them."""
        return self._keep({s: r["history"][-1]["wall"] - r["history"][0]["wall"]
                           for s, r in _runs(f"{self.root}/{self.fam}/q{self.q}", self.name).items()})


@dataclass(frozen=True)
class Pool:
    arms: tuple

    def _merge(self, what: str) -> dict:
        out: dict = {}
        for a in self.arms:
            out.update(getattr(a, what)())
        return out

    def final(self):
        return self._merge("final")

    def start(self):
        return self._merge("start")

    def cost(self):
        return self._merge("cost")

    def seconds(self):
        return self._merge("seconds")


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def sign_flip_p(d: np.ndarray, rng) -> float:
    obs, hits, done = abs(d.mean()), 0, 0
    while done < N_FLIP:
        m = min(20000, N_FLIP - done)
        s = rng.integers(0, 2, size=(m, d.size)) * 2 - 1
        hits += int((np.abs((s * d).mean(axis=1)) >= obs - 1e-15).sum())
        done += m
    return (hits + 1) / (N_FLIP + 1)


def boot_ci(d: np.ndarray, rng, n: int = N_BOOT) -> tuple[float, float]:
    m = d[rng.integers(0, d.size, size=(n, d.size))].mean(axis=1)
    return float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def published_ci(d: np.ndarray) -> tuple[float, float]:
    """The published interval, resample for resample (orc/analyze.py boot_idx and boot_ci)."""
    idx = np.random.default_rng(PUB_SEED).integers(0, d.size, size=(PUB_BOOT, d.size))
    lo, hi = np.percentile(d[idx].mean(axis=1), [2.5, 97.5])
    return float(lo), float(hi)


def bca_ci(d: np.ndarray) -> tuple[float, float]:
    r = stats.bootstrap((d,), np.mean, n_resamples=9999, method="BCa", random_state=RNG_SEED)
    return float(r.confidence_interval.low), float(r.confidence_interval.high)


def holm(p: list[float]) -> list[float]:
    order, m, run = np.argsort(p), len(p), 0.0
    adj = np.empty(m)
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[i]))
        adj[i] = run
    return adj.tolist()


def tp(d: np.ndarray) -> float:
    return float(stats.ttest_1samp(d, 0.0).pvalue) if d.std() > 0 else 1.0


def compare(A, B, rng) -> dict:
    """Paired log10(A) - log10(B) over the seeds both arms have: raw and with the published floor."""
    a, b = A.final(), B.final()
    seeds = sorted(set(a) & set(b))
    ra, rb = np.array([a[s] for s in seeds], float), np.array([b[s] for s in seeds], float)
    d = np.log10(ra) - np.log10(rb)
    df = np.log10(np.maximum(ra, PUB_FLOOR)) - np.log10(np.maximum(rb, PUB_FLOOR))
    sa, sb, ca, cb = A.start(), B.start(), A.cost(), B.cost()
    res = {"n": len(seeds), "seeds": seeds, "same_seeds": set(a) == set(b),
           "bad": int((~np.isfinite(d)).sum() + (ra <= 0).sum() + (rb <= 0).sum()),
           "d": d, "ra": ra, "rb": rb,
           # raw
           "mean": float(d.mean()), "median": float(np.median(d)), "ci": boot_ci(d, rng), "bca": bca_ci(d),
           "p_flip": sign_flip_p(d, rng), "p_t": tp(d), "p_w": float(stats.wilcoxon(d).pvalue),
           "a_better": int((d < 0).sum()), "b_better": int((d > 0).sum()), "ties": int((d == 0).sum()),
           "gm_a": float(10 ** np.log10(ra).mean()), "gm_b": float(10 ** np.log10(rb).mean()),
           "med_a": float(np.median(ra)), "med_b": float(np.median(rb)), "am_a": float(ra.mean()), "am_b": float(rb.mean()),
           # the published rule
           "f_mean": float(df.mean()), "f_ci": published_ci(df), "f_p": sign_flip_p(df, rng),
           "f_gm_a": float(10 ** np.log10(np.maximum(ra, PUB_FLOOR)).mean()),
           "f_gm_b": float(10 ** np.log10(np.maximum(rb, PUB_FLOOR)).mean()),
           "below": (int((ra < PUB_FLOOR).sum()), int((rb < PUB_FLOOR).sum())),
           # do the arms start from the same state and stop at the same cost?
           "start_equal": sum(abs(sa[s] - sb[s]) < 1e-9 for s in seeds), "cost_equal": sum(ca[s] == cb[s] for s in seeds),
           "cost_a": (min(ca[s] for s in seeds), max(ca[s] for s in seeds)),
           "cost_b": (min(cb[s] for s in seeds), max(cb[s] for s in seeds))}
    nz = int((d != 0).sum())
    res["p_sign"] = float(stats.binomtest(int((d < 0).sum()), nz, 0.5).pvalue) if nz else 1.0
    order = np.argsort(-np.abs(d))
    res["extreme"] = [(seeds[i], float(d[i])) for i in order[:3]]
    fav = np.argsort(d) if d.mean() < 0 else np.argsort(-d)
    res["drop"] = [(float(np.delete(d, fav[:k]).mean()), tp(np.delete(d, fav[:k]))) for k in (1, 2, 3)]
    res["floors"] = []
    for fl in (1e-5, 1e-4):
        dd = np.log10(np.maximum(ra, fl)) - np.log10(np.maximum(rb, fl))
        res["floors"].append((float(dd.mean()), tp(dd), int((ra < fl).sum()), int((rb < fl).sum())))
    return res


def f2(x: float) -> str:
    return f"{x:+.2f}"


def fp(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def fe(x: float) -> str:
    return f"{x:.2e}"


def ci(c) -> str:
    return f"[{f2(c[0])}, {f2(c[1])}]"


# ---------------------------------------------------------------------------
# The comparisons: (group, label, published (mean, lo, hi, p) or None, first arm, second arm)
# ---------------------------------------------------------------------------


def comparisons() -> list[tuple]:
    C, A, B, E = f"{FU}/c_lpbf", f"{FU}/a_q8", f"{FU}/b_qlarge", f"{FU}/e_sab"
    L: list[tuple] = []
    # third session C: the LPBF network
    L += [
        ("C", "(a) - (d), q = 1, best evaluated point by its noiseless value", (-0.20, -0.32, -0.09, 0.002),
         Arm(C, 1, "pending"), Arm(C, 1, "pending_point")),
        ("C", "(a) - (d), q = 1, the model's recommendation", (-0.25, -0.46, -0.06, 0.018),
         Arm(C, 1, "pending", REC), Arm(C, 1, "pending_point", REC)),
        ("C", "(a) - (d), q = 1, point with the best noisy observation", None,
         Arm(C, 1, "pending", NOISY), Arm(C, 1, "pending_point", NOISY)),
        ("C", "(a) - MAP, q = 1, best evaluated point by its noiseless value", (-0.69, -0.82, -0.56, 0.0005),
         Arm(C, 1, "pending"), Arm(C, 1, "pending_map")),
        ("C", "(a) - MAP, q = 1, the model's recommendation", (-0.58, -0.79, -0.39, 0.0005),
         Arm(C, 1, "pending", REC), Arm(C, 1, "pending_map", REC)),
        ("C", "(a) - MAP, q = 1, point with the best noisy observation", None,
         Arm(C, 1, "pending", NOISY), Arm(C, 1, "pending_map", NOISY)),
        ("C", "(d) - MAP, q = 1, best evaluated point by its noiseless value", (-0.50, -0.61, -0.37, 0.0005),
         Arm(C, 1, "pending_point"), Arm(C, 1, "pending_map")),
        ("C", "within (a): best noisy observation - recommendation ('2.6x', PR 381 item 6)", None,
         Arm(C, 1, "pending", NOISY), Arm(C, 1, "pending", REC)),
        ("C", "within (a): recommendation - best evaluated point by its noiseless value", None,
         Arm(C, 1, "pending", REC), Arm(C, 1, "pending")),
    ]
    for q, pb, pr in ((2, (0.05, -0.07, 0.18, 0.427), (-0.03, -0.17, 0.12, 0.718)),
                      (4, (-0.17, -0.33, -0.03, 0.028), (-0.18, -0.35, -0.04, 0.030)),
                      (8, (-0.00, -0.13, 0.14, 0.960), (-0.01, -0.19, 0.16, 0.944))):
        L += [("C", f"MC pending - fantasy (fitted noise), q = {q}, best evaluated point", pb,
               Arm(C, q, "pending_local"), Arm(C, q, "fantasy_local")),
              ("C", f"MC pending - fantasy (fitted noise), q = {q}, recommendation", pr,
               Arm(C, q, "pending_local", REC), Arm(C, q, "fantasy_local", REC))]
    # SAAS against MAP and the options, first session
    L += [
        ("HD", "EIFN, MAP - (a), 20-input Manu ('8x')", (0.90, 0.28, 1.54, None),
         Arm(S1HD, 1, "pending_map"), Arm(S1HD, 1, "pending")),
        ("HD", "pKGFN, MAP - (a), 20-input Manu ('16x')", (1.20, 0.82, 1.59, None),
         Arm(S1HD, 1, "pending_map", fam="pkgfn"), Arm(S1HD, 1, "pending", fam="pkgfn")),
        ("HD", "EIFN, (d) - (a), 20-input Manu", (-0.01, -0.47, 0.46, None),
         Arm(S1HD, 1, "pending_point"), Arm(S1HD, 1, "pending")),
        ("HD", "pKGFN, (d) - (a), 20-input Manu", (0.06, -0.07, 0.19, None),
         Arm(S1HD, 1, "pending_point", fam="pkgfn"), Arm(S1HD, 1, "pending", fam="pkgfn")),
        ("HD", "EIFN, MAP - (a), Manu, seeds 0-23 (as published)", (0.04, -0.37, 0.47, None),
         Arm(S1, 1, "pending_map", hi=23), Arm(S1, 1, "pending", hi=23)),
        ("HD", "EIFN, MAP - (a), Manu, all 48 seeds on file", None, Arm(S1, 1, "pending_map"), Arm(S1, 1, "pending")),
        ("HD", "EIFN, (d) - (a), Manu, seeds 0-23 (as published)", (-0.00, -0.31, 0.30, None),
         Arm(S1, 1, "pending_point", hi=23), Arm(S1, 1, "pending", hi=23)),
        ("HD", "EIFN, (b) - (a), Manu, seeds 0-23 ('2-3x')", (0.46, 0.15, 0.81, None),
         Arm(S1, 1, "pending_per_sample"), Arm(S1, 1, "pending", hi=23)),
        ("HD", "EIFN, (c) - (a), Manu, seeds 0-23 ('2-3x')", (0.30, 0.05, 0.55, None),
         Arm(S1, 1, "pending_moment"), Arm(S1, 1, "pending", hi=23)),
        ("HD", "pKGFN, MAP - (a), Manu", (0.24, 0.07, 0.44, None),
         Arm(S1, 1, "pending_map", fam="pkgfn"), Arm(S1, 1, "pending", fam="pkgfn")),
        ("HD", "pKGFN, (d) - (a), Manu", (0.03, -0.04, 0.12, None),
         Arm(S1, 1, "pending_point", fam="pkgfn"), Arm(S1, 1, "pending", fam="pkgfn")),
    ]
    # EIFN batches, first session
    for q, pd, pl, pf in ((2, (0.08, -0.20, 0.38, None), (-0.12, -0.44, 0.20, 0.460), (0.17, -0.10, 0.44, None)),
                          (4, (0.80, 0.50, 1.09, None), (-0.06, -0.41, 0.29, 0.714), (0.57, 0.21, 0.91, None)),
                          (8, (0.58, 0.34, 0.82, None), (-0.01, -0.29, 0.26, 0.934), (0.40, 0.10, 0.68, None))):
        L += [("B1", f"MC pending - fantasy, default starts, q = {q}", pd, Arm(S1, q, "pending_logmax"), Arm(S1, q, "fantasy")),
              ("B1", f"MC pending - fantasy (fitted noise), local starts, q = {q}", pl,
               Arm(S1, q, "pending_local"), Arm(S1, q, "fantasy_local")),
              ("B1", f"first runs' MC pending (max over q smoothed in output units) - fantasy, q = {q}", pf,
               Arm(S1, q, "pending"), Arm(S1, q, "fantasy"))]
    # second session: exact conditioning
    for q, p1, p2 in ((2, (-0.23, -0.59, 0.12, 0.210), (0.11, -0.10, 0.33, 0.376)),
                      (4, (0.21, -0.06, 0.51, 0.139), (-0.28, -0.55, 0.03, 0.071)),
                      (8, (0.33, 0.08, 0.59, 0.015), (-0.34, -0.62, -0.07, 0.021))):
        L += [("S2", f"MC pending - exact fantasy, q = {q}", p1, Arm(S1, q, "pending_local"), Arm(S2, q, "fantasy_local")),
              ("S2", f"exact fantasy - fitted-noise fantasy, q = {q}", p2, Arm(S2, q, "fantasy_local"), Arm(S1, q, "fantasy_local"))]
    # third session A, B
    L += [("A", "MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance)", (0.16, -0.09, 0.41, 0.232),
           Arm(A, 8, "pending_local"), Arm(A, 8, "fantasy_local")),
          ("A", "the same, seeds 0-95 pooled (descriptive)", (0.24, 0.06, 0.42, 0.010),
           Pool((Arm(S1, 8, "pending_local"), Arm(A, 8, "pending_local"))), Pool((Arm(S2, 8, "fantasy_local"), Arm(A, 8, "fantasy_local")))),
          ("B", "MC pending - exact fantasy, q = 12", (0.29, 0.08, 0.49, 0.009), Arm(B, 12, "pending_local"), Arm(B, 12, "fantasy_local")),
          ("B", "MC pending - exact fantasy, q = 24", (0.39, 0.23, 0.57, 0.0005), Arm(B, 24, "pending_local"), Arm(B, 24, "fantasy_local")),
          ("B", "MC pending with 256 samples - exact fantasy, q = 12", (-0.09, -0.28, 0.11, 0.366),
           Arm(B, 12, "pending_local_mc256"), Arm(B, 12, "fantasy_local")),
          ("B", "MC pending with 256 samples - exact fantasy, q = 24", (0.34, 0.17, 0.52, 0.0005),
           Arm(B, 24, "pending_local_mc256"), Arm(B, 24, "fantasy_local"))]
    # third session D
    for lab, root, pub in (("Manu, M = 8 (first session)", S1, (-0.00, -0.34, 0.31, 0.984)),
                           ("Manu, M = 32", f"{FU}/d_m32", (-0.20, -0.51, 0.09, 0.206)),
                           ("Manu, M = 64", f"{FU}/d_m64", (-0.22, -0.46, 0.03, 0.075)),
                           ("20-input Manu, M = 8 (first session)", S1HD, (0.01, -0.46, 0.47, 0.955)),
                           ("20-input Manu, M = 32", f"{FU}/d_m32_hd8", (-0.16, -0.57, 0.23, 0.437)),
                           ("20-input Manu, M = 64", f"{FU}/d_m64_hd8", (0.02, -0.37, 0.43, 0.908))):
        L.append(("D", f"(a) - (d), {lab}", pub, Arm(root, 1, "pending"), Arm(root, 1, "pending_point")))
    # third session E
    for q, pl, pd in ((2, (-0.31, -0.62, -0.06, 0.024), (-1.09, -1.44, -0.75, 0.0005)),
                      (4, (-0.27, -0.54, 0.01, 0.064), (-1.21, -1.47, -0.95, 0.0005)),
                      (8, (0.01, -0.23, 0.26, 0.919), (-0.65, -0.96, -0.33, 0.0005))):
        L += [("E", f"sample_around_best - local starts, q = {q}", pl, Arm(E, q, "pending_sab_s025"), Arm(S1, q, "pending_local")),
              ("E", f"sample_around_best - 'default starts' as published (the first runs, max smoothed in output units), q = {q}", pd,
               Arm(E, q, "pending_sab_s025"), Arm(S1, q, "pending")),
              ("E", f"sample_around_best - default starts with the same qLogEI (the corrected runs), q = {q}", None,
               Arm(E, q, "pending_sab_s025"), Arm(S1, q, "pending_logmax"))]
    L += [("E", "sample_around_best - default starts, q = 1 ('2.1x')", (-0.33, -0.59, -0.07, 0.017),
           Arm(E, 1, "pending_sab_s025"), Arm(S1, 1, "pending")),
          ("E", "sample_around_best - local starts for every point (--local-first), q = 1", None,
           Arm(E, 1, "pending_sab_s025"), Arm(S1, 1, "pending_local")),
          ("E", "sample_around_best - local starts, q = 12", (-0.09, -0.32, 0.12, 0.428),
           Arm(B, 12, "pending_sab_s025"), Arm(B, 12, "pending_local")),
          ("E", "sample_around_best - local starts, q = 24", (-0.09, -0.24, 0.06, 0.254),
           Arm(B, 24, "pending_sab_s025"), Arm(B, 24, "pending_local")),
          ("E", "sample_around_best - exact fantasy, q = 12", (0.20, -0.04, 0.44, 0.118),
           Arm(B, 12, "pending_sab_s025"), Arm(B, 12, "fantasy_local")),
          ("E", "sample_around_best - exact fantasy, q = 24", (0.30, 0.15, 0.47, 0.0005),
           Arm(B, 24, "pending_sab_s025"), Arm(B, 24, "fantasy_local"))]
    # hosted check, 12 seeds (results/sab_tables.md)
    for q, pl in ((2, (-0.37, -0.80, 0.00, 0.100)), (4, (-0.46, -0.85, -0.10, 0.038))):
        L.append(("H", f"hosted sample_around_best (sigma 0.025) - ORC local starts, q = {q}, seeds 0-11", pl,
                  Arm(HOSTED, q, "pending_sab_s025"), Arm(S1, q, "pending_local", hi=11)))
    L.append(("H", "hosted sample_around_best (sigma 0.025) - ORC local starts, q = 8, seeds 0-11", None,
              Arm(HOSTED, 8, "pending_sab_s025"), Arm(S1, 8, "pending_local", hi=11)))
    for q, pl in ((2, (-0.50, -0.98, -0.06, 0.057)), (4, (-0.57, -0.98, -0.06, 0.048))):
        L.append(("H", f"hosted sigma 0.025 - sigma 1e-3, q = {q}", pl,
                  Arm(HOSTED, q, "pending_sab_s025"), Arm(HOSTED, q, "pending_sab_s001")))
    # pKGFN batches on Manu
    for q, pub in ((2, (-0.07, -0.20, 0.06, None)), (4, (-0.12, -0.24, -0.02, None)), (8, (-0.03, -0.08, 0.02, None))):
        L.append(("P", f"pKGFN, MC pending - fantasy, q = {q}", pub,
                  Arm(S1, q, "pending", fam="pkgfn"), Arm(S1, q, "fantasy", fam="pkgfn")))
    return L


TITLES = {
    "C": "Third session C: the LPBF network (48 seeds, cost 42,040)",
    "HD": "SAAS against MAP and the options (b)-(d), first session, q = 1",
    "B1": "EIFN batches, first session (48 seeds, cost 2240)",
    "S2": "Second session: fantasy models conditioned exactly (48 seeds)",
    "A": "Third session A: q = 8 on new seeds",
    "B": "Third session B: q = 12 and 24",
    "D": "Third session D: (a) against (d) with more NUTS draws",
    "E": "Third session E: sample_around_best (48 seeds)",
    "H": "Hosted sample_around_best check (12 seeds)",
    "P": "pKGFN batches on Manu, first session (refined recommendation at cost <= 2240)",
}


def verdict(pub, r) -> str:
    """Does the published row reproduce under the published rule?"""
    if pub is None:
        return "not published"
    m, lo, hi, p = pub
    bad = []
    if abs(r["f_mean"] - m) > 0.0051:
        bad.append(f"mean {f2(m)} vs {f2(r['f_mean'])}")
    if abs(r["f_ci"][0] - lo) > 0.0101 or abs(r["f_ci"][1] - hi) > 0.0101:
        bad.append(f"interval [{f2(lo)}, {f2(hi)}] vs {ci(r['f_ci'])}")
    if p is not None and abs(r["f_p"] - p) > max(0.01, 0.15 * p):
        bad.append(f"p {fp(p)} vs {fp(r['f_p'])}")
    return "reproduced" if not bad else "DIFFERS: " + "; ".join(bad)


def main() -> None:
    rng = np.random.default_rng(RNG_SEED)
    res = [(g, lab, pub, compare(a, b, rng)) for g, lab, pub, a, b in comparisons()]
    R = {(g, lab): r for g, lab, _, r in res}
    out = ["# Issue 343 / PR 381 headline numbers, recomputed from the raw per-seed files", "",
           "Written by `audit/recompute_343.py`, which imports none of the repo's analysis scripts. "
           "d = log10 regret (first arm) - log10 regret (second arm), paired by seed at the full budget; negative favors the first arm. "
           "EIFN regret is `regret_best_observed` of the last history record unless the row names another field; "
           "pKGFN regret is `regret` of the `pkgfn_rec` checkpoint at cost target 2240.", "",
           f"- **Published rule** columns reproduce the published statistic: regrets floored at {PUB_FLOOR:g} before the log, "
           f"percentile bootstrap with the published {PUB_BOOT} resamples (`default_rng({PUB_SEED})`), and a two-sided sign-flip p "
           f"({N_FLIP} sign vectors here, 10^6 published).",
           f"- **Raw** columns use the regrets as recorded (no floor), a percentile bootstrap of {N_BOOT} resamples and the same "
           f"sign-flip test, both from `default_rng({RNG_SEED})`.", ""]
    # summary of what does not reproduce and what the floor changes
    diff = [(g, lab, verdict(pub, r)) for g, lab, pub, r in res if verdict(pub, r).startswith("DIFFERS")]
    out += ["## Summary", "", f"{sum(pub is not None for _, _, pub, _ in res)} published comparisons checked; "
            f"{len(diff)} do not reproduce under the published rule:", ""]
    out += [f"- {TITLES[g].split(':')[0]}: {lab}: {v}" for g, lab, v in diff] or ["- none"]
    nfl = sum(1 for _, _, pub, r in res if pub is not None and sum(r["below"]) > 0)
    out += ["", f"{nfl} of the published comparisons have at least one final regret below the 1e-6 floor (all on Manu; none on the LPBF "
            "network). Comparisons where the floor moves the mean by 0.02 or more, or moves the interval across 0:", ""]
    for g, lab, pub, r in res:
        cross = (r["f_ci"][0] > 0 or r["f_ci"][1] < 0) != (r["ci"][0] > 0 or r["ci"][1] < 0)
        if abs(r["f_mean"] - r["mean"]) >= 0.02 or cross:
            out.append(f"- {lab}: floored {f2(r['f_mean'])} {ci(r['f_ci'])}, p = {fp(r['f_p'])}; raw {f2(r['mean'])} {ci(r['ci'])}, "
                       f"p = {fp(r['p_flip'])}; values below the floor: {r['below'][0]} + {r['below'][1]}"
                       + (" **(interval crosses 0)**" if cross else ""))
    out.append("")
    for g in TITLES:
        rows = [r for r in res if r[0] == g]
        out += [f"## {TITLES[g]}", "",
                "| comparison | published | published rule: mean d [95% CI], p | reproduces? | raw: mean d [95% CI], p | n | geometric means, raw (ratio) |",
                "|---|---|---|---|---|---|---|"]
        for _, lab, pub, r in rows:
            ptxt = "not published" if pub is None else f"{f2(pub[0])} [{f2(pub[1])}, {f2(pub[2])}]" + (
                "" if pub[3] is None else f", p {'< 0.001' if pub[3] < 0.001 else f'{pub[3]:.3f}'}")
            out.append(f"| {lab} | {ptxt} | {f2(r['f_mean'])} {ci(r['f_ci'])}, {fp(r['f_p'])} | {verdict(pub, r)} | "
                       f"{f2(r['mean'])} {ci(r['ci'])}, {fp(r['p_flip'])} | {r['n']} | {fe(r['gm_a'])} / {fe(r['gm_b'])} ({r['gm_a'] / r['gm_b']:.2f}x) |")
        out += ["", "Other tests and robustness (raw regrets):", "",
                "| comparison | t p | Wilcoxon p | sign-test p | first better / second better (ties) | median d | medians (ratio) | arithmetic means (ratio) | "
                "BCa 95% CI | 3 most extreme seeds (seed: d) | mean d (t p) without the 1 / 2 / 3 seeds most favorable to the effect | "
                "mean d (t p) floored at 1e-5 / 1e-4 [values below, first + second] |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, lab, pub, r in rows:
            out.append(
                f"| {lab} | {fp(r['p_t'])} | {fp(r['p_w'])} | {fp(r['p_sign'])} | {r['a_better']} / {r['b_better']} ({r['ties']}) | {f2(r['median'])} | "
                f"{fe(r['med_a'])} / {fe(r['med_b'])} ({r['med_a'] / r['med_b']:.2f}x) | {fe(r['am_a'])} / {fe(r['am_b'])} ({r['am_a'] / r['am_b']:.2f}x) | "
                f"{ci(r['bca'])} | " + ", ".join(f"{s}: {f2(v)}" for s, v in r["extreme"]) + " | "
                + " / ".join(f"{f2(m)} ({fp(p)})" for m, p in r["drop"]) + " | "
                + " / ".join(f"{f2(m)} ({fp(p)}) [{na}+{nb}]" for m, p, na, nb in r["floors"]) + " |")
        out += ["", "Pairing (does each seed start both arms from the same state and stop at the same cost?):", "",
                "| comparison | same seed set | seeds with the same start record (to 1e-9) | seeds with identical final cost | final cost, first arm (min-max) | second arm |",
                "|---|---|---|---|---|---|"]
        for _, lab, pub, r in rows:
            out.append(f"| {lab} | {'yes' if r['same_seeds'] else 'NO'} | {r['start_equal']} of {r['n']} | {r['cost_equal']} of {r['n']} | "
                       f"{r['cost_a'][0]:.0f}-{r['cost_a'][1]:.0f} | {r['cost_b'][0]:.0f}-{r['cost_b'][1]:.0f} |")
        out.append("")
    extra(out, rng, R)
    OUT.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(res)} comparisons, {len(diff)} published rows differ")
    for g, lab, v in diff:
        print("  ", g, "|", lab, "|", v)


# ---------------------------------------------------------------------------
# Holm, compute, the LPBF metrics, pKGFN's plateau, reproductions, regret values
# ---------------------------------------------------------------------------


def extra(out: list[str], rng, R: dict) -> None:
    C = f"{FU}/c_lpbf"
    # ---- Holm ----
    out += ["## Holm adjustments", ""]
    nine = []
    for q in (2, 4, 8):
        a, e, f = Arm(S1, q, "pending_local"), Arm(S2, q, "fantasy_local"), Arm(S1, q, "fantasy_local")
        for lab, x, y in ((f"q = {q}: MC pending - exact", a, e), (f"q = {q}: exact - fitted", e, f), (f"q = {q}: MC pending - fitted", a, f)):
            nine.append((lab, compare(x, y, rng)))
    pub9 = json.loads((ROOT / "results/holm.json").read_text())["rows"]
    adj_f, adj_r = holm([r["f_p"] for _, r in nine]), holm([r["p_flip"] for _, r in nine])
    adj_w = holm([r["p_w"] for _, r in nine])
    out += ["Second session, the nine comparisons of `results/holm.json` (sign-flip p, raw / Holm):", "",
            "| comparison | published mean | published p / Holm | published rule, recomputed: mean, p / Holm | raw regrets: mean, p / Holm | raw, Wilcoxon p / Holm |",
            "|---|---|---|---|---|---|"]
    for (lab, r), af, ar, aw, pr in zip(nine, adj_f, adj_r, adj_w, pub9):
        out.append(f"| {lab} | {pr['mean']:+.4f} | {pr['p_sign_flip']:.3f} / {pr['p_sign_flip_holm']:.3f} | {r['f_mean']:+.4f}, {r['f_p']:.3f} / {af:.3f} | "
                   f"{r['mean']:+.4f}, {r['p_flip']:.3f} / {ar:.3f} | {r['p_w']:.3f} / {aw:.3f} |")
    out.append("")
    groups = {
        "B over q = 12, 24 (published 0.009, < 0.001)": [("B", "MC pending - exact fantasy, q = 12"), ("B", "MC pending - exact fantasy, q = 24")],
        "C over (a) - (d) and (a) - MAP, best evaluated point (published 0.002, < 0.001)": [
            ("C", "(a) - (d), q = 1, best evaluated point by its noiseless value"), ("C", "(a) - MAP, q = 1, best evaluated point by its noiseless value")],
        "C over q = 2, 4, 8, best evaluated point (published 0.853, 0.084, 0.960)": [
            ("C", f"MC pending - fantasy (fitted noise), q = {q}, best evaluated point") for q in (2, 4, 8)],
        "C over q = 2, 4, 8, recommendation (published 1.000, 0.089, 1.000)": [
            ("C", f"MC pending - fantasy (fitted noise), q = {q}, recommendation") for q in (2, 4, 8)],
        "D over the four M > 8 cells (published 0.619, 0.298, 0.874, 0.908)": [
            ("D", f"(a) - (d), {lab}") for lab in ("Manu, M = 32", "Manu, M = 64", "20-input Manu, M = 32", "20-input Manu, M = 64")],
        "E over q = 2, 4, 8 against local starts (published 0.073, 0.128, 0.919)": [
            ("E", f"sample_around_best - local starts, q = {q}") for q in (2, 4, 8)],
    }
    out += ["Third session, Holm within each family as published:", "",
            "| family | published rule: raw p -> Holm | raw regrets: raw p -> Holm |", "|---|---|---|"]
    for name, keys in groups.items():
        pf, pr = [R[k]["f_p"] for k in keys], [R[k]["p_flip"] for k in keys]
        out.append(f"| {name} | {', '.join(fp(p) for p in pf)} -> {', '.join(fp(p) for p in holm(pf))} | "
                   f"{', '.join(fp(p) for p in pr)} -> {', '.join(fp(p) for p in holm(pr))} |")
    allk = list(dict.fromkeys([k for keys in groups.values() for k in keys] + [("A", "MC pending - exact fantasy, q = 8, seeds 48-95 (the test fixed in advance)")]))
    ps = [R[k]["f_p"] for k in allk]
    out += ["", f"For scale only: one Holm family over all {len(allk)} third-session tests above (the published tables adjust within each question, "
            "which is what the questions' own criteria ask for):", "", "| test | p (published rule) | Holm over all |", "|---|---|---|"]
    out += [f"| {k[1]} | {fp(p)} | {fp(a)} |" for k, p, a in zip(allk, ps, holm(ps))]
    out.append("")

    out += ["## Fixed in advance, or chosen after seeing data", "",
            "Checked by hand against the git history and the issue 343 thread (not computed by this script):", "",
            "- **Fixed in advance:** A's test. The progress comment on issue 343 carried the full statistic (best evaluated point at cost "
            "2240, floored at 1e-6, one comparison, confirmed if the interval excludes 0 on the positive side) in its edit of "
            "2026-12-15 20:06:50 UTC; A's first run started at 20:08:39 and the first one ended at 20:15:26 (provenance files).",
            "- **Criteria stated before the runs:** B, C, D and E, in the open questions of `MCMC_DIMENSION.md` at `fba576a5` "
            "(2026-12-14 19:52 UTC); the third session's first job started 2026-12-15 20:06 UTC. C's criterion was only 'the same signs "
            "as on Manu'; which regret to headline (the best evaluated point by its noiseless value, the recommendation, or the best "
            "noisy observation) was not stated.",
            "- **The 1e-6 floor** entered `orc/analyze.py` in `9748dc6d` (2026-12-12 08:14 UTC), before the first ORC run ended (08:25 UTC), "
            "so it was not tuned on the ORC results.",
            "- **Chosen after seeing data:** every comparison of the first and second sessions (`MCMC_DIMENSION.md` says so for the nine "
            "of the second); the corrected qLogEI (`c94f9803`) and the local starts (`d45e5cea`), both added after the first runs showed "
            "fantasy models ahead; pKGFN's refined recommendation (`pkgfn_rec.py`), added after the grid floor of 0.0601 was seen; the "
            "third session's extensions (sample_around_best at q = 1, 12 and 24, the 256-sample control); the '2.6x' of PR 381 item 6.", ""]

    # ---- (a) - (d) on Manu with more draws, pooled per seed ----
    d32 = compare(Arm(f"{FU}/d_m32", 1, "pending"), Arm(f"{FU}/d_m32", 1, "pending_point"), rng)
    d64 = compare(Arm(f"{FU}/d_m64", 1, "pending"), Arm(f"{FU}/d_m64", 1, "pending_point"), rng)
    dm = (d32["d"] + d64["d"]) / 2
    out += ["## (a) against (d) on Manu at M = 32 and 64, the two averaged per seed (not published)", "",
            f"The two cells share seeds (the same initial designs), so they are not independent tests. Per-seed average of the two "
            f"differences: mean {f2(dm.mean())} {ci(boot_ci(dm, rng))}, t p = {fp(tp(dm))}, sign-flip p = {fp(sign_flip_p(dm, rng))}, "
            f"Wilcoxon p = {fp(float(stats.wilcoxon(dm).pvalue))}, (a) better in {int((dm < 0).sum())} of {dm.size} seeds; "
            f"correlation of the two cells' differences across seeds {np.corrcoef(d32['d'], d64['d'])[0, 1]:+.2f}.", ""]
    h32 = compare(Arm(f"{FU}/d_m32_hd8", 1, "pending"), Arm(f"{FU}/d_m32_hd8", 1, "pending_point"), rng)
    h64 = compare(Arm(f"{FU}/d_m64_hd8", 1, "pending"), Arm(f"{FU}/d_m64_hd8", 1, "pending_point"), rng)
    d4 = (d32["d"] + d64["d"] + h32["d"] + h64["d"]) / 4
    out += [f"All four M > 8 cells (Manu and the 20-input Manu) averaged per seed: mean {f2(d4.mean())} {ci(boot_ci(d4, rng))}, "
            f"t p = {fp(tp(d4))}, (a) better in {int((d4 < 0).sum())} of {d4.size} seeds. Both poolings were chosen in this audit, "
            "after seeing the cells, so they describe the data and are not tests.", ""]

    # ---- compute ----
    out += ["## Compute (seconds after the initial fit, as each run recorded them)", "",
            "| quoted in PR 381 | n | median s, first / second | ratio of medians | median of per-seed ratios |", "|---|---|---|---|---|"]

    def ratio(lab, a, b):
        x, y = a.seconds(), b.seconds()
        seeds = sorted(set(x) & set(y))
        xa, ya = np.array([x[s] for s in seeds]), np.array([y[s] for s in seeds])
        out.append(f"| {lab} | {len(seeds)} | {np.median(xa):.0f} / {np.median(ya):.0f} | {np.median(xa) / np.median(ya):.2f} | {np.median(xa / ya):.2f} |")

    B = f"{FU}/b_qlarge"
    for q in (2, 4, 8):
        ratio(f"'0.6-0.8x': Manu, MC pending / fitted-noise fantasy, local starts, q = {q}", Arm(S1, q, "pending_local"), Arm(S1, q, "fantasy_local"))
    for q in (2, 4, 8):
        ratio(f"'0.35-0.5x': LPBF, MC pending / fantasy, q = {q}", Arm(C, q, "pending_local"), Arm(C, q, "fantasy_local"))
    for q in (2, 4, 8):
        ratio(f"'1.9x at q = 8': exact fantasy (second session) / MC pending (first session), q = {q}", Arm(S2, q, "fantasy_local"), Arm(S1, q, "pending_local"))
    for q in (12, 24):
        ratio(f"'1.4x and 0.9x': exact fantasy / MC pending, q = {q}", Arm(B, q, "fantasy_local"), Arm(B, q, "pending_local"))
    ratio("'3.3x': MC pending with 256 samples / exact fantasy, q = 12", Arm(B, 12, "pending_local_mc256"), Arm(B, 12, "fantasy_local"))
    for q in (1, 2, 4, 8):
        ratio(f"'1.2-1.5x': sample_around_best (third session) / local starts (first session), q = {q}", Arm(f"{FU}/e_sab", q, "pending_sab_s025"), Arm(S1, q, "pending_local"))
    for q in (12, 24):
        ratio(f"'1.2-1.5x': sample_around_best / local starts, q = {q}", Arm(B, q, "pending_sab_s025"), Arm(B, q, "pending_local"))
    for q in (2, 4, 8):
        ratio(f"'0.5-0.8x': pKGFN, MC pending / fantasy, q = {q}", Arm(S1, q, "pending", fam="pkgfn"), Arm(S1, q, "fantasy", fam="pkgfn"))
    for lab, root, fam in (("LPBF, EIFN", C, "eifn"), ("Manu, EIFN, M = 8", S1, "eifn"), ("Manu, pKGFN, M = 8", S1, "pkgfn"),
                           ("20-input Manu, EIFN, M = 8", S1HD, "eifn"), ("20-input Manu, pKGFN, M = 8", S1HD, "pkgfn"),
                           ("Manu, EIFN, M = 32", f"{FU}/d_m32", "eifn"), ("Manu, EIFN, M = 64", f"{FU}/d_m64", "eifn"),
                           ("20-input Manu, EIFN, M = 32", f"{FU}/d_m32_hd8", "eifn"), ("20-input Manu, EIFN, M = 64", f"{FU}/d_m64_hd8", "eifn")):
        ratio(f"'(d) saves only 7-15%': (d) / (a), {lab}", Arm(root, 1, "pending_point", fam=fam), Arm(root, 1, "pending", fam=fam))
    out.append("")

    # ---- cross-session reruns: same results? same speed? ----
    out += ["## Reruns of earlier arms in later sessions (is a cross-session pairing or time ratio safe?)", "",
            "| rerun | against | seeds | identical final regret | identical regret history | rerun / original seconds, median (min-max) |", "|---|---|---|---|---|---|"]
    for lab, new, old in (
            [(f"second session, MC pending, local starts, q = {q}", Arm(S2, q, "pending_local_repro"), Arm(S1, q, "pending_local")) for q in (2, 4, 8)]
            + [(f"second session, fitted-noise fantasy, local starts, q = {q}", Arm(S2, q, "fantasy_local_fitted_repro"), Arm(S1, q, "fantasy_local")) for q in (2, 4, 8)]
            + [(f"third session, MC pending, local starts, q = {q}", Arm(f"{FU}/e_sab", q, "pending_local_repro"), Arm(S1, q, "pending_local")) for q in (2, 4, 8)]):
        rn, ro = _runs(f"{new.root}/eifn/q{new.q}", new.name), _runs(f"{old.root}/eifn/q{old.q}", old.name)
        seeds = sorted(set(rn) & set(ro))
        same_final = sum(rn[s]["history"][-1][BO] == ro[s]["history"][-1][BO] for s in seeds)
        same_hist = sum([e[BO] for e in rn[s]["history"]] == [e[BO] for e in ro[s]["history"]] for s in seeds)
        tn, to = new.seconds(), old.seconds()
        rr = np.array([tn[s] / to[s] for s in seeds])
        out.append(f"| {lab} | first session | {len(seeds)} | {same_final} | {same_hist} | {np.median(rr):.2f} ({rr.min():.2f}-{rr.max():.2f}) |")
    out.append("")

    # ---- LPBF: the three ways of scoring a run ----
    out += ["## LPBF network, q = 1: geometric-mean regret by scoring rule (48 seeds)", "",
            "`regret_best_observed` is the evaluated point with the best noiseless objective, which an experimenter who only sees noisy "
            "outputs cannot pick out; `regret_recommended` is the model's posterior-mean maximizer over 1024 Sobol points and the "
            "evaluated points; `regret_best_noisy` is the evaluated point with the best noisy observation.", "",
            "| arm | after the 16-point design: best evaluated (noiseless) / recommendation / best noisy | at the budget: best evaluated (noiseless) / recommendation / best noisy |",
            "|---|---|---|"]
    gm = lambda v: 10 ** np.mean(np.log10(v))  # noqa: E731
    for lab, name in (("(a)", "pending"), ("(d)", "pending_point"), ("MAP", "pending_map")):
        rr = _runs(f"{C}/eifn/q1", name)
        cells = []
        for i in (0, -1):
            cells.append(" / ".join(fe(gm([r["history"][i][k] for r in rr.values()])) for k in (BO, REC, NOISY)))
        out.append(f"| {lab} | {cells[0]} | {cells[1]} |")
    a, dd, mp = (_runs(f"{C}/eifn/q1", n) for n in ("pending", "pending_point", "pending_map"))
    out += ["", "Ratios at the budget, (d) / (a) and MAP / (a): "
            + "; ".join(f"{lab} {gm([r['history'][-1][k] for r in dd.values()]) / gm([r['history'][-1][k] for r in a.values()]):.2f}x and "
                        f"{gm([r['history'][-1][k] for r in mp.values()]) / gm([r['history'][-1][k] for r in a.values()]):.2f}x"
                        for lab, k in (("best evaluated (noiseless)", BO), ("recommendation", REC), ("best noisy", NOISY))) + ".", ""]

    r0 = {n: {sd: r["history"][0][REC] for sd, r in _runs(f"{C}/eifn/q1", n).items()} for n in ("pending", "pending_point", "pending_map")}
    r1 = {n: {sd: r["history"][-1][REC] for sd, r in _runs(f"{C}/eifn/q1", n).items()} for n in ("pending", "pending_point", "pending_map")}
    sds = sorted(r0["pending"])
    out += ["The same comparison on the 16-point design, before any BO step (all three arms have the same data; (a) and (d) the same "
            "NUTS draws), and how much the gap grows by the budget (recommendation regret, paired log10):", "",
            "| comparison | on the design: mean d [95% CI], t p | identical recommendations | at the budget | growth over the run: mean [95% CI], t p |",
            "|---|---|---|---|---|"]
    for lab, n in (("(a) - (d)", "pending_point"), ("(a) - MAP", "pending_map")):
        g0 = np.array([np.log10(r0["pending"][sd]) - np.log10(r0[n][sd]) for sd in sds])
        g1 = np.array([np.log10(r1["pending"][sd]) - np.log10(r1[n][sd]) for sd in sds])
        out.append(f"| {lab} | {f2(g0.mean())} {ci(boot_ci(g0, rng))}, {fp(tp(g0))} | {int((g0 == 0).sum())} of {g0.size} | {f2(g1.mean())} | "
                   f"{f2((g1 - g0).mean())} {ci(boot_ci(g1 - g0, rng))}, {fp(tp(g1 - g0))} |")
    out.append("")

    # ---- pKGFN on Manu: where the recommendations sit ----
    out += ["## pKGFN on Manu: the refined recommendation at the budget", "",
            "The true optimum has x4 = -0.9551. A recommendation with x4 on the bound (-1) and the other inputs right has regret 5.14e-4.", "",
            "| arm | seeds | geometric mean | median | within 1% of 5.14e-4 | with x4 <= -0.999 | below 1e-4 | cost at the scored state, min / median / max | replay matched the run at every checkpoint |",
            "|---|---|---|---|---|---|---|---|---|"]
    for root, q, name in [(S1, 1, "pending"), (S1, 1, "pending_point"), (S1, 1, "pending_map"), (S1, 2, "pending"), (S1, 2, "fantasy"),
                          (S1, 4, "pending"), (S1, 4, "fantasy"), (S1, 8, "pending"), (S1, 8, "fantasy"),
                          (S1HD, 1, "pending"), (S1HD, 1, "pending_point"), (S1HD, 1, "pending_map")]:
        rr = _runs(f"{root}/pkgfn_rec/q{q}", name)
        cp = [[c for c in r["checkpoints"] if c["cost_target"] == 2240][0] for r in rr.values()]
        reg, cost = np.array([c["regret"] for c in cp]), np.array([c["cost"] for c in cp])
        x4 = np.array([c["x"][3] for c in cp])
        gmatch = sum(r["grid_match"] == len(r["checkpoints"]) for r in rr.values())
        out.append(f"| {'20-input Manu' if root == S1HD else 'Manu'}, q = {q}, {name} | {len(rr)} | {fe(gm(reg))} | {fe(np.median(reg))} | "
                   f"{int((np.abs(reg - 5.14e-4) < 5.14e-6).sum())} | {int((x4 <= -0.999).sum())} | {int((reg < 1e-4).sum())} | "
                   f"{cost.min():.0f} / {np.median(cost):.0f} / {cost.max():.0f} | {gmatch} of {len(rr)} |")
    out.append("")

    # ---- the regrets themselves ----
    out += ["## Regret values: zero, negative, non-finite, below the published floor", "",
            "| folder | files | regret values read | zero | negative | non-finite | below 1e-6 | smallest (field, file) |", "|---|---|---|---|---|---|---|---|"]
    for name, root in (("first session", S1), ("first session, 20-input Manu", S1HD), ("second session", S2),
                       ("third session", FU), ("hosted", "results/mcmc_batch")):
        nfile = nval = zero = neg = nonf = below = 0
        small = (np.inf, "", "")
        for p in sorted((ROOT / root).rglob("*_seed*.json")):
            if "/provenance/" in str(p) or "/init/" in str(p):
                continue
            try:
                d = json.loads(p.read_text())
            except json.JSONDecodeError:
                continue
            recs = d.get("history") or d.get("checkpoints") or []
            if not recs or not isinstance(recs[0], dict):
                continue
            nfile += 1
            for e in recs:
                for k, v in e.items():
                    if k.startswith("regret") and isinstance(v, (int, float)):
                        nval += 1
                        nonf += int(not np.isfinite(v))
                        zero += int(v == 0)
                        neg += int(v < 0)
                        below += int(0 < v < PUB_FLOOR)
                        if 0 < v < small[0]:
                            small = (v, k, str(p.relative_to(ROOT)))
        out.append(f"| {name} (`{root}`) | {nfile} | {nval} | {zero} | {neg} | {nonf} | {below} | {small[0]:.3e} (`{small[1]}`, `{small[2]}`) |")
    out += ["", "No run beats the optimum its regret is measured against. `audit/recompute_343_optimum_check.py` polishes the Manu optimum "
            "with tight tolerances and from a new 2^16-point scan: the stored f* is short of the best value found by 2.3e-13, so regrets "
            "between 1e-8 and 1e-6 are real differences, and the 1e-6 floor is a choice of the analysis, not a limit of the optimum.", ""]


if __name__ == "__main__":
    main()
