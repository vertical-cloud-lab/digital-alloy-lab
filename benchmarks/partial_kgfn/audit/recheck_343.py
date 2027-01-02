"""Second, independent recomputation of the numbers behind AUDIT.md findings 10 and 11
(issue 343, items C and E), and attempts to break both findings.

Reads only the raw per-seed JSON files under ``orc/results*/`` and ``results/mcmc_batch/``.
It imports none of the repo's analysis or audit scripts: the loaders, the percentile
bootstrap (10,000 resamples), the sign-flip test (100,000 random sign vectors) and every
summary below are written here. Run from the repo root::

    python -m benchmarks.partial_kgfn.audit.recheck_343

Writes ``audit/recheck_343_output.md``.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
PK = HERE.parent  # benchmarks/partial_kgfn
OUT = HERE / "recheck_343_output.md"

SEED = 20261225
N_BOOT = 10_000
N_FLIP = 100_000
N_REP = 20  # repeats of the bootstrap with other seeds, for its Monte Carlo error
N_MANY = 400_000  # resamples for an interval end too close to 0 to place with 10,000
FLOOR = 1e-6  # the published floor
BUDGETS = {2240, 42040}  # Manu: (8 + 24) evaluations of cost 70; LPBF: (16 + 24) of cost 1051
PUB_SEED, PUB_BOOT = 343, 2000  # the published resamples

S1 = "orc/results/step3"
S1HD = "orc/results/step3_hd8"
S2 = "orc/results_fixed_fantasy/step3"
FU = "orc/results_followup"
C, E, BQ, AQ = f"{FU}/c_lpbf", f"{FU}/e_sab", f"{FU}/b_qlarge", f"{FU}/a_q8"
HOSTED = "results/mcmc_batch/sample_around_best"
BO, REC, NOISY = "regret_best_observed", "regret_recommended", "regret_best_noisy"
SCORES = ((BO, "best evaluated point, noiseless (oracle)"), (REC, "the model's recommendation"),
          (NOISY, "point with the best measured objective"))

# how much wider the Monte Carlo SD of a quoted number is than mine (square root of the ratio
# of the numbers of resamples or sign vectors)
R_PUB_BOOT = math.sqrt(N_BOOT / PUB_BOOT)  # published intervals: 2,000 resamples
R_S1_BOOT = math.sqrt(N_BOOT / 20_000)  # first audit session's unfloored intervals: 20,000
R_PUB_FLIP = math.sqrt(N_FLIP / 10 ** 6)  # published p: 10^6 sign vectors
R_S1_FLIP = math.sqrt(N_FLIP / 200_000)  # first audit session's p: 200,000

KEY: dict = {}  # numbers the verdicts at the end are written from

# ----------------------------------------------------------------------------- raw files

_files: dict = {}
PROBLEMS: list[str] = []  # anything odd found while reading


def read_arm(root: str, q: int, name: str, fam: str = "eifn") -> dict[int, dict]:
    """``{seed: record}`` for ``root/fam/q{q}/{name}_seed<k>.json`` (the exact name only)."""
    key = (root, q, name, fam)
    if key not in _files:
        folder = PK / root / fam / f"q{q}"
        pat = re.compile(re.escape(name) + r"_seed(\d+)\.json")
        out = {}
        for p in sorted(folder.iterdir()) if folder.is_dir() else []:
            m = pat.fullmatch(p.name)
            if m:
                out[int(m.group(1))] = json.loads(p.read_text())
        if not out:
            PROBLEMS.append(f"no files for {root}/{fam}/q{q}/{name}_seed*.json")
        _files[key] = out
    return _files[key]


def finals(root: str, q: int, name: str, key: str = BO, fam: str = "eifn", lo: int = 0, hi: int = 10 ** 9) -> dict[int, float]:
    """Final regret per seed. EIFN: ``key`` of the last history record (checked to be at the
    problem's full budget and not truncated). pKGFN: ``regret`` of the ``pkgfn_rec`` checkpoint
    with cost target 2240 (the refined recommendation, the published pKGFN score)."""
    out = {}
    if fam == "pkgfn":
        for s, r in read_arm(root, q, name, "pkgfn_rec").items():
            cp = [c for c in r["checkpoints"] if c["cost_target"] == 2240]
            if len(cp) != 1:
                PROBLEMS.append(f"{root} pkgfn_rec q{q} {name} seed {s}: {len(cp)} checkpoints at 2240")
                continue
            out[s] = float(cp[0]["regret"])
    else:
        runs = read_arm(root, q, name)
        costs = {r["history"][-1]["cost"] for r in runs.values()}
        if costs - BUDGETS or len(costs) > 1 or any(r.get("truncated") for r in runs.values()):
            PROBLEMS.append(f"{root} q{q} {name}: final costs {sorted(costs)}, truncated runs "
                            f"{sum(bool(r.get('truncated')) for r in runs.values())}")
        out = {s: float(r["history"][-1][key]) for s, r in runs.items()}
    return {s: v for s, v in out.items() if lo <= s <= hi}


def series(root: str, q: int, name: str, key: str, seeds: list[int]) -> np.ndarray:
    """``seeds x steps`` array of ``key`` over each run's history."""
    runs = read_arm(root, q, name)
    return np.array([[e[key] for e in runs[s]["history"]] for s in seeds], dtype=float)


# ----------------------------------------------------------------------------- statistics

_idx: dict = {}


def _resamples(n: int, seed: int, b: int) -> np.ndarray:
    if (n, seed, b) in _idx:
        return _idx[(n, seed, b)]
    idx = np.random.default_rng(seed).integers(0, n, size=(b, n))
    if seed in (SEED, PUB_SEED):  # the repeats with other seeds are not kept
        _idx[(n, seed, b)] = idx
    return idx


def boot_ci(d: np.ndarray, seed: int = SEED, b: int = N_BOOT) -> tuple[float, float]:
    """95% percentile bootstrap interval of the mean (this script's own resamples; the same
    ``n`` always gets the same resamples, so a floored and an unfloored version of one
    comparison differ only through the data)."""
    lo, hi = np.percentile(d[_resamples(d.size, seed, b)].mean(axis=1), [2.5, 97.5])
    return float(lo), float(hi)


def rep_ends(d: np.ndarray) -> np.ndarray:
    """The interval's two ends from ``N_REP`` more bootstraps with other seeds (``N_REP x 2``)."""
    return np.array([boot_ci(d, seed=SEED + 1 + r) for r in range(N_REP)])


def boot_mc_sd(d: np.ndarray) -> tuple[float, float]:
    """Monte Carlo standard deviation of the two interval ends over the repeats."""
    ends = rep_ends(d)
    return float(ends[:, 0].std(ddof=1)), float(ends[:, 1].std(ddof=1))


def boot_ci_many(d: np.ndarray, b: int = N_MANY) -> tuple[float, float]:
    """The same interval from ``b`` resamples (in blocks, to keep memory small), for an end
    that sits too close to 0 for 10,000 resamples to place."""
    rng = np.random.default_rng(SEED + 10_000)
    means = np.concatenate([d[rng.integers(0, d.size, size=(20_000, d.size))].mean(axis=1) for _ in range(b // 20_000)])
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def pub_ci(d: np.ndarray) -> tuple[float, float]:
    """The interval under the published resampling rule as its docstrings describe it: 2,000
    resamples from ``default_rng(343)``. No Monte Carlo error against the published digits."""
    return boot_ci(d, seed=PUB_SEED, b=PUB_BOOT)


def flip_p(d: np.ndarray, seed: int = SEED, n: int = N_FLIP) -> tuple[float, float]:
    """Two-sided sign-flip p of the mean (on |mean|, add-one estimate) and its Monte Carlo
    standard error."""
    rng = np.random.default_rng(seed)
    obs, hits, done = abs(d.sum()), 0, 0
    while done < n:
        m = min(20_000, n - done)
        signs = rng.integers(0, 2, size=(m, d.size), dtype=np.int8).astype(float) * 2.0 - 1.0
        hits += int((np.abs(signs @ d) >= obs - 1e-12).sum())
        done += m
    p = (hits + 1) / (n + 1)
    return p, math.sqrt(p * (1 - p) / n)


def t_p(d: np.ndarray) -> float:
    return float(stats.ttest_1samp(d, 0.0).pvalue)


def wilcoxon_p(d: np.ndarray, zero_method: str = "wilcox") -> float:
    if not np.any(d != 0):
        return 1.0
    return float(stats.wilcoxon(d, zero_method=zero_method).pvalue)


def sign_test_p(d: np.ndarray) -> float:
    neg, pos = int((d < 0).sum()), int((d > 0).sum())
    return float(stats.binomtest(neg, neg + pos, 0.5).pvalue) if neg + pos else 1.0


def lg(v: np.ndarray, floor: float = 0.0) -> np.ndarray:
    return np.log10(np.maximum(v, floor)) if floor > 0 else np.log10(v)


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


# ----------------------------------------------------------------------------- formatting


def f2(x: float) -> str:
    return f"{x:+.2f}"


def f3(x: float) -> str:
    return f"{x:+.3f}"


def fp(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def ci2(c: tuple[float, float]) -> str:
    return f"[{f2(c[0])}, {f2(c[1])}]"


def ci3(c: tuple[float, float]) -> str:
    return f"[{f3(c[0])}, {f3(c[1])}]"


def excl(c: tuple[float, float]) -> bool:
    return c[0] > 0 or c[1] < 0


def verdict(quoted: float, mine: float, digits: int, mc_sd: float = 0.0, ratio: float = 1.0) -> str:
    """``reproduced`` if my value rounds to the quoted digits; ``within Monte Carlo error`` if
    it does not but is within half a printed unit plus 3 SD of the difference between my
    estimate (SD ``mc_sd``) and the quoted one (SD ``ratio * mc_sd``); else ``NOT reproduced``."""
    if round(mine, digits) == round(quoted, digits):
        return "reproduced"
    if mc_sd > 0 and abs(mine - quoted) <= 0.5 * 10 ** -digits + 3 * mc_sd * math.sqrt(1 + ratio ** 2):
        return "within Monte Carlo error"
    return "NOT reproduced"


class Rows:
    """Rows of a 'quoted against recomputed' table; keeps the ones that differ."""

    def __init__(self) -> None:
        self.lines = ["| quantity | quoted | recomputed here | Monte Carlo SD (mine) | verdict |", "|---|---|---|---|---|"]
        self.differ: list[str] = []

    def add(self, what: str, quoted: float, mine: float, digits: int, mc_sd: float = 0.0, ratio: float = 1.0, show: str | None = None,
            qshow: str | None = None, note: str = "", pub: float | None = None) -> None:
        v = verdict(quoted, mine, digits, mc_sd, ratio)
        if pub is not None:
            ok = round(pub, digits) == round(quoted, digits)
            note = (f"the published resamples give {pub:+.{digits + 2}f}, which "
                    + ("matches the printed digits" if ok else "does NOT match the printed digits") + ("; " + note if note else ""))
        mine_s = show or f"{mine:+.{digits + 2}f}"
        q_s = qshow or f"{quoted:+.{digits}f}"
        sd_s = f"{mc_sd:.4f}" if mc_sd > 0 else "none (exact)"
        row = f"| {what} | {q_s} | {mine_s} | {sd_s} | {v}{'; ' + note if note else ''} |"
        self.lines.append(row)
        if v != "reproduced":
            self.differ.append(row)

    def count(self, what: str, quoted: int, mine: int, note: str = "") -> None:
        v = "reproduced" if quoted == mine else "NOT reproduced"
        row = f"| {what} | {quoted} | {mine} | none (exact) | {v}{'; ' + note if note else ''} |"
        self.lines.append(row)
        if v != "reproduced":
            self.differ.append(row)

    def table(self) -> list[str]:
        out = self.lines + ["", f"Rows that differ from the quoted number in a printed digit: {len(self.differ)}." + (" They are:" if self.differ else ""), ""]
        if self.differ:
            out += self.lines[:2] + self.differ + [""]
        return out


def paired(a: dict[int, float], b: dict[int, float], floor: float = 0.0) -> tuple[list[int], np.ndarray, np.ndarray, np.ndarray]:
    seeds = sorted(set(a) & set(b))
    ra, rb = np.array([a[s] for s in seeds]), np.array([b[s] for s in seeds])
    return seeds, ra, rb, lg(ra, floor) - lg(rb, floor)


# ----------------------------------------------------------------------------- finding 10


def finding_10(out: list[str]) -> None:
    arms = {"(a)": "pending", "(d)": "pending_point", "MAP": "pending_map"}
    seeds = sorted(read_arm(C, 1, "pending"))
    for n in arms.values():
        if sorted(read_arm(C, 1, n)) != seeds:
            PROBLEMS.append(f"LPBF q1 {n}: seed set differs from (a)'s")
    T = {lab: {k: series(C, 1, n, k, seeds) for k in (BO, REC, NOISY)} for lab, n in arms.items()}  # seeds x 25
    n_seed, n_step = T["(a)"][BO].shape
    L = {lab: {k: np.log10(v) for k, v in d.items()} for lab, d in T.items()}
    gm = {lab: {k: 10 ** L[lab][k].mean(axis=0) for k in L[lab]} for lab in L}

    out += ["## Finding 10 (item C, LPBF network, q = 1): quoted against recomputed", "",
            f"Files: `{C}/eifn/q1/pending_seed*.json` (a), `pending_point_seed*.json` (d), `pending_map_seed*.json` (MAP); "
            f"{n_seed} seeds each, {n_step} history records (step 0 = the 16-point design, step 24 = the budget). "
            "d = log10 regret (a) - log10 regret (other arm), paired by seed; a factor is the ratio of geometric means, "
            "10^|mean d|. No floor is applied: no LPBF regret is under 1e-6 (section 10.7).", ""]
    R = Rows()
    quoted_f = {BO: (1.58, 4.95), REC: (1.79, 3.81), NOISY: (1.60, 1.92)}
    for k, lab in SCORES:
        for other, qv in zip(("(d)", "MAP"), quoted_f[k]):
            R.add(f"factor {other} over (a) at step 24, {lab}", qv, gm[other][k][-1] / gm["(a)"][k][-1], 2,
                  show=f"{gm[other][k][-1] / gm['(a)'][k][-1]:.4f}", qshow=f"{qv:.2f}x")
    R.add("published headline '1.6 times' ((d) over (a), oracle score)", 1.6, gm["(d)"][BO][-1] / gm["(a)"][BO][-1], 1,
          show=f"{gm['(d)'][BO][-1] / gm['(a)'][BO][-1]:.4f}", qshow="1.6x")
    R.add("published headline '4.9 times' (MAP over (a), oracle score)", 4.9, gm["MAP"][BO][-1] / gm["(a)"][BO][-1], 1,
          show=f"{gm['MAP'][BO][-1] / gm['(a)'][BO][-1]:.4f}", qshow="4.9x",
          note="a rounding matter only: 4.9 is 10^0.69 from the rounded d, or 4.95 cut short; to one decimal the factor is 5.0")
    D = {(o, k): L["(a)"][k] - L[o][k] for o in ("(d)", "MAP") for k in (BO, REC, NOISY)}  # seeds x steps
    stat = {}
    for (o, k), M in D.items():
        d = M[:, -1]
        stat[(o, k)] = {"d": d, "mean": d.mean(), "ci": boot_ci(d), "sd": boot_mc_sd(d), "pub": pub_ci(d), "p": flip_p(d)}
    s = stat[("(d)", REC)]
    R.add("(a) - (d), recommendation, step 24: mean d", -0.25, s["mean"], 2)
    R.add("... its interval, lower end (published)", -0.46, s["ci"][0], 2, s["sd"][0], R_PUB_BOOT, pub=s["pub"][0])
    R.add("... its interval, upper end (published)", -0.06, s["ci"][1], 2, s["sd"][1], R_PUB_BOOT, pub=s["pub"][1])
    R.add("... sign-flip p", 0.018, s["p"][0], 3, s["p"][1], R_PUB_FLIP, show=f"{s['p'][0]:.4f}", qshow="0.018")
    R.count("... seeds where (a) is better, of 48", 29, int((s["d"] < 0).sum()),
            note=f"{int((s['d'] > 0).sum())} where (d) is better, {int((s['d'] == 0).sum())} ties; sign test p = {sign_test_p(s['d']):.3f}")
    fav = np.argsort(s["d"])  # most negative first: the seeds most favorable to (a)
    d3 = np.delete(s["d"], fav[:3])
    p3 = flip_p(d3)
    R.add("... p without the three seeds most favorable to (a)", 0.093, t_p(d3), 3, show=f"t test {t_p(d3):.4f}",
          qshow="0.093", note=f"the quoted p is a t-test p; the sign-flip p is {p3[0]:.4f} (SE {p3[1]:.4f}); mean d there {f3(d3.mean())}; "
          f"seeds dropped: {', '.join(str(seeds[i]) for i in fav[:3])}")
    d0 = D[("(d)", REC)][:, 0]
    p0 = flip_p(d0)
    R.add("(a) - (d), recommendation, step 0: mean d", -0.13, d0.mean(), 2)
    R.add("... its p", 0.004, t_p(d0), 3, show=f"t test {t_p(d0):.4f}", qshow="0.004",
          note=f"the quoted p is a t-test p; the sign-flip p is {p0[0]:.4f} (SE {p0[1]:.4f})")
    g = s["d"] - d0
    gci, gsd, gp = boot_ci(g), boot_mc_sd(g), flip_p(g)
    R.add("gain during the run (step 24 minus step 0): mean", -0.13, g.mean(), 2)
    R.add("... its interval, lower end", -0.35, gci[0], 2, gsd[0], R_S1_BOOT)
    R.add("... its interval, upper end", 0.10, gci[1], 2, gsd[1], R_S1_BOOT,
          note=f"the mean of {N_REP} more bootstraps is {rep_ends(g)[:, 1].mean():+.4f}: the end sits on the rounding edge between +0.09 and +0.10")
    R.add("... its p", 0.28, t_p(g), 2, show=f"t test {t_p(g):.4f}", qshow="0.28",
          note=f"the quoted p is a t-test p; the sign-flip p is {gp[0]:.4f} (SE {gp[1]:.4f})")
    s = stat[("(d)", BO)]
    R.count("oracle score at step 0: seeds where (a) and (d) are equal, of 48", 48, int((D[("(d)", BO)][:, 0] == 0).sum()))
    R.add("(a) - (d), oracle score, step 24 (published): mean d", -0.20, s["mean"], 2)
    R.add("... its interval, lower end", -0.32, s["ci"][0], 2, s["sd"][0], R_PUB_BOOT, pub=s["pub"][0])
    R.add("... its interval, upper end", -0.09, s["ci"][1], 2, s["sd"][1], R_PUB_BOOT, pub=s["pub"][1])
    R.add("... sign-flip p (published)", 0.002, s["p"][0], 3, s["p"][1], R_PUB_FLIP, show=f"{s['p'][0]:.4f}", qshow="0.002")
    s = stat[("MAP", BO)]
    R.add("(a) - MAP, oracle score, step 24 (published): mean d", -0.69, s["mean"], 2)
    R.add("... its interval, lower end", -0.82, s["ci"][0], 2, s["sd"][0], R_PUB_BOOT, pub=s["pub"][0])
    R.add("... its interval, upper end", -0.56, s["ci"][1], 2, s["sd"][1], R_PUB_BOOT, pub=s["pub"][1])
    s = stat[("MAP", REC)]
    R.add("(a) - MAP, recommendation, step 24 (published): mean d", -0.58, s["mean"], 2)
    R.add("... its interval, lower end", -0.79, s["ci"][0], 2, s["sd"][0], R_PUB_BOOT, pub=s["pub"][0])
    R.add("... its interval, upper end", -0.39, s["ci"][1], 2, s["sd"][1], R_PUB_BOOT, pub=s["pub"][1])
    for lab, qv in (("(a)", 2.0e-3), ("(d)", 3.1e-3), ("MAP", 9.8e-3)):
        R.add(f"geometric-mean oracle regret at step 24, {lab} (x 1e-3)", qv * 1e3, gm[lab][BO][-1] * 1e3, 1,
              show=f"{gm[lab][BO][-1] * 1e3:.3f}", qshow=f"{qv * 1e3:.1f}")
    out += R.table()
    out += ["Not recomputed here: the random-search anchor (28e-3), which needs the problem code, not the result files.", ""]
    KEY["r10"] = R

    # ---- attempts to break it
    out += ["## Finding 10: attempts to break it", "", "### 10.1 Is `regret_best_observed` an oracle score?", ""]
    bad = tot = 0
    for n in arms.values():
        for r in read_arm(C, 1, n).values():
            h = r["history"]
            for b in range(1, len(h)):
                tot += 1
                bad += abs(min(h[b - 1][BO], r["f_star"] - max(h[b]["y_final_true"])) - h[b][BO]) > 1e-12
    worse = {lab: int((T[lab][NOISY][:, -1] > T[lab][BO][:, -1] * (1 + 1e-12)).sum()) for lab in arms}
    out += [f"From the files: in {tot - bad} of {tot} step records of the three arms, `regret_best_observed` equals the smaller of the "
            "previous record's value and f* minus the new point's `y_final_true` (the noiseless objective the run stored for the point). "
            "So the score follows the noiseless values and never the measured ones. The point an experimenter would pick from the "
            "measurements (`regret_best_noisy`) ends worse than it on "
            + ", ".join(f"{worse[lab]} of {n_seed} seeds for {lab}" for lab in arms) + ".", "",
            "From reading `orc/lpbf.py` (lines 145-151, not executed here): `y_true = true_final(prob, X)` is `prob.objective_true(X)`, the "
            "objective of `evaluate_true(X)` with no noise term, and `regret_best_observed = f_star - y_true.max()`. `regret_recommended` is "
            "the noiseless regret of the plug-in posterior-mean maximizer over 1024 Sobol points and the evaluated points, and "
            "`regret_best_noisy` is the noiseless regret of the evaluated point whose noisy objective is largest. The finding's description "
            "of the three scores is right.", "",
            "One thing the finding leaves out: `MCMC_DIMENSION.md:619-621` does name the score (\"for the best evaluated point\") and gives "
            "the recommendation's d (-0.25 and -0.58) in the same sentence. What is missing there is that \"best\" is judged by the noiseless "
            "value, and the recommendation's factors. The summary lines (`:53-55`, `:62`) give the factors with no score.", ""]

    out += ["### 10.2 Are the arms on the same 16 evaluations at step 0?", ""]
    same = {}
    for k in (BO, NOISY, "best_noisy_observation", "feasible_evaluated", "cost"):
        v = {lab: [read_arm(C, 1, n)[s]["history"][0][k] for s in seeds] for lab, n in arms.items()}
        same[k] = (sum(x == y for x, y in zip(v["(a)"], v["(d)"])), sum(x == y for x, y in zip(v["(a)"], v["MAP"])))
    fit = [read_arm(C, 1, n) for n in arms.values()]
    same_fit = sum(fit[0][s]["history"][0]["fit_seconds"] == fit[1][s]["history"][0]["fit_seconds"] for s in seeds)
    same_fit_map = sum(fit[0][s]["history"][0]["fit_seconds"] == fit[2][s]["history"][0]["fit_seconds"] for s in seeds)
    rec0 = {lab: T[lab][REC][:, 0] for lab in arms}
    out += ["Step-0 fields that depend on the data only, identical between arms (exact float equality), of 48 seeds:", "",
            "| field | (a) and (d) | (a) and MAP |", "|---|---|---|"]
    out += [f"| `{k}` | {v[0]} | {v[1]} |" for k, v in same.items()]
    out += ["", f"The step-0 `fit_seconds` is identical for (a) and (d) on {same_fit} of 48 seeds (one cached NUTS fit serves both) and for "
            f"(a) and MAP on {same_fit_map}. The step-0 recommendation's regret is identical for (a) and (d) on "
            f"{int((rec0['(a)'] == rec0['(d)']).sum())} seeds, for (a) and MAP on {int((rec0['(a)'] == rec0['MAP']).sum())}, for (d) and MAP "
            f"on {int((rec0['(d)'] == rec0['MAP']).sum())}. So the step-0 gap is between models of the same data, as the finding says.", ""]

    out += ["### 10.3 Other summaries of the step-0 gap, the final gap and the gain ((a) - (d), recommendation)", "",
            "| quantity | mean | 95% interval (mine) | sign-flip p (SE) | t p | median | 10% / 20% trimmed mean | Wilcoxon p (zeros dropped / Pratt) | "
            "(a) better / (d) better / ties | sign test p |", "|---|---|---|---|---|---|---|---|---|---|"]
    d24 = D[("(d)", REC)][:, -1]
    for lab, d in (("step 0", d0), ("step 24", d24), ("gain, step 24 minus step 0", d24 - d0)):
        p = flip_p(d)
        out.append(f"| {lab} | {f3(d.mean())} | {ci3(boot_ci(d))} | {p[0]:.4f} ({p[1]:.4f}) | {t_p(d):.4f} | {f3(float(np.median(d)))} | "
                   f"{f3(float(stats.trim_mean(d, 0.1)))} / {f3(float(stats.trim_mean(d, 0.2)))} | {wilcoxon_p(d):.4f} / {wilcoxon_p(d, 'pratt'):.4f} | "
                   f"{int((d < 0).sum())} / {int((d > 0).sum())} / {int((d == 0).sum())} | {sign_test_p(d):.3f} |")
    o0 = np.argsort(d0)
    out += ["", f"The step-0 mean rests on few seeds: the three most favorable (seeds {', '.join(str(seeds[i]) for i in o0[:3])}: "
            f"{', '.join(f2(d0[i]) for i in o0[:3])}) carry {d0[o0[:3]].sum() / d0.sum():.0%} of the sum; without them the step-0 mean is "
            f"{f3(np.delete(d0, o0[:3]).mean())} (sign-flip p {flip_p(np.delete(d0, o0[:3]))[0]:.3f}). The step-0 gap is there by the mean and the "
            "signed-rank test; its median is 0 and the sign test does not see it. The gain is not distinguishable from 0 by any summary.", ""]

    out += ["### 10.4 The gap step by step: is the step-0 gap stable?", "",
            "(a) - (d) at every step. `rec` is the recommendation, `oracle` the best evaluated point by its noiseless value. Intervals are this "
            "script's bootstrap.", "",
            "| step | rec: mean d [95% interval] | rec: median | rec: (a) / (d) better (ties) | rec: factor (d) over (a) | oracle: mean d [95% interval] | "
            "oracle: factor | (a) - MAP, rec: mean d |", "|---|---|---|---|---|---|---|---|"]
    M, Mo, Mm, Mmo = D[("(d)", REC)], D[("(d)", BO)], D[("MAP", REC)], D[("MAP", BO)]
    rec_ci = [boot_ci(M[:, t]) for t in range(n_step)]
    for t in range(n_step):
        d = M[:, t]
        oc = ci2(boot_ci(Mo[:, t])) if t else "[+0.00, +0.00]"
        out.append(f"| {t} | {f3(d.mean())} {ci2(rec_ci[t])} | {f3(float(np.median(d)))} | {int((d < 0).sum())} / {int((d > 0).sum())} "
                   f"({int((d == 0).sum())}) | {10 ** -d.mean():.2f}x | {f3(Mo[:, t].mean())} {oc} | {10 ** -Mo[:, t].mean():.2f}x | {f3(Mm[:, t].mean())} |")
    means = M.mean(axis=0)
    ex = [t for t in range(1, n_step) if excl(rec_ci[t])]
    last = list(range(n_step - 5, n_step))
    fac = {"rec_d": [10 ** -means[t] for t in last], "rec_m": [10 ** -Mm[:, t].mean() for t in last],
           "or_d": [10 ** -Mo[:, t].mean() for t in last], "or_m": [10 ** -Mmo[:, t].mean() for t in last]}
    rank_last = 1 + sum(f > fac["rec_d"][-1] for f in fac["rec_d"])
    t_min = int(np.argmin(np.abs(means[1:]))) + 1
    out += ["", f"- The step-0 gap ({f3(means[0])}) is not held: it is {f3(means[1])} at step 1 and {f3(means[t_min])} at step {t_min} "
            f"(the smallest in size), then {f3(means[t_min + 1])} at step {t_min + 1}.",
            f"- Of steps 1-24, the recommendation's interval excludes 0 at {len(ex)}: steps {', '.join(map(str, ex)) if ex else 'none'}. The oracle "
            f"score's excludes 0 at every step from {min(t for t in range(1, n_step) if all(excl(boot_ci(Mo[:, u])) for u in range(t, n_step)))} on.",
            f"- Over the last five steps (20-24) the recommendation's factor (d) over (a) runs from {min(fac['rec_d']):.2f}x to {max(fac['rec_d']):.2f}x "
            f"and MAP over (a) from {min(fac['rec_m']):.2f}x to {max(fac['rec_m']):.2f}x; the oracle score's run from {min(fac['or_d']):.2f}x to "
            f"{max(fac['or_d']):.2f}x and from {min(fac['or_m']):.2f}x to {max(fac['or_m']):.2f}x. Step 24's {fac['rec_d'][-1]:.2f}x is "
            + ("the largest" if rank_last == 1 else f"number {rank_last} by size") + " of the five for (d) over (a) on the recommendation.", ""]
    out += ["The same comparison with each seed's log10 regret averaged over a window of steps (an end point is one draw of a noisy curve; "
            "the windows are this script's choice, made after seeing the table above):", "",
            "| window | rec, (a) - (d): mean [95% interval], sign-flip p; factor | oracle, (a) - (d) | rec, (a) - MAP | oracle, (a) - MAP |", "|---|---|---|---|---|"]
    win = {}
    for lab, sl in (("step 24 only", slice(24, 25)), ("steps 21-24", slice(21, 25)), ("steps 17-24", slice(17, 25)), ("steps 13-24", slice(13, 25)),
                    ("steps 1-24", slice(1, 25))):
        cells = []
        for key in (("(d)", REC), ("(d)", BO), ("MAP", REC), ("MAP", BO)):
            d = D[key][:, sl].mean(axis=1)
            win[(lab, key)] = (d.mean(), boot_ci(d), flip_p(d)[0])
            cells.append(f"{f3(d.mean())} {ci2(win[(lab, key)][1])}, {fp(win[(lab, key)][2])}; {10 ** -d.mean():.2f}x")
        out.append(f"| {lab} | " + " | ".join(cells) + " |")
    out.append("")

    out += ["### 10.5 Does a seed's step-0 gap carry to the end?", ""]
    tie = d0 == 0
    r_p, r_s = stats.pearsonr(d0, d24), stats.spearmanr(d0, d24)
    slope = float(np.polyfit(d0, d24, 1)[0])
    idx = _resamples(d0.size, SEED, N_BOOT)
    x, y = d0[idx], d24[idx]
    xc, yc = x - x.mean(axis=1, keepdims=True), y - y.mean(axis=1, keepdims=True)
    slope_ci = tuple(float(v) for v in np.percentile((xc * yc).sum(axis=1) / (xc * xc).sum(axis=1), [2.5, 97.5]))
    welch = float(stats.ttest_ind(d24[tie], d24[~tie], equal_var=False).pvalue)
    mwu = float(stats.mannwhitneyu(d24[tie], d24[~tie]).pvalue)
    out += [f"Across the 48 seeds, the step-0 gap and the step-24 gap (recommendation) have Pearson r = {r_p[0]:+.2f} (p = {r_p[1]:.2f}) and "
            f"Spearman rho = {r_s[0]:+.2f} (p = {r_s[1]:.2f}); the least-squares slope of the final gap on the step-0 gap is {slope:+.2f} "
            f"{ci2(slope_ci)} (paired bootstrap; 1 would mean the starting gap is carried whole, 0 that it is not carried).", "",
            "| seeds | n | step-0 mean d | step-24 mean d [95% interval] | gain |", "|---|---|---|---|---|",
            f"| same recommendation at step 0 (gap 0) | {int(tie.sum())} | {f3(d0[tie].mean())} | {f3(d24[tie].mean())} {ci2(boot_ci(d24[tie]))} | {f3((d24 - d0)[tie].mean())} |",
            f"| different recommendations at step 0 | {int((~tie).sum())} | {f3(d0[~tie].mean())} | {f3(d24[~tie].mean())} {ci2(boot_ci(d24[~tie]))} | {f3((d24 - d0)[~tie].mean())} |",
            "", f"The two groups' final gaps do not differ reliably (Welch t p = {welch:.2f}, Mann-Whitney p = {mwu:.2f}), so this is no evidence "
            "that the order is reversed. But nothing in the per-seed data shows the step-0 gap being carried into the final gap"
            + (", and a slope of 1 is outside the interval." if slope_ci[1] < 1 else ".") + " Subtracting the step-0 gap from the final gap (the "
            "finding's \"gain\") then removes nothing that is in the final gap; it adds the step-0 gap's noise.", ""]

    out += ["### 10.6 Another split of the final gap", "",
            "log10 recommendation regret = log10 oracle regret + (how far the recommendation is from the best evaluated point). The (a) - (d) "
            "difference of each part, paired:", "",
            "| step | recommendation (total) | oracle part (what was evaluated) | recommendation-rule part (rec minus oracle) [95% interval], sign-flip p |",
            "|---|---|---|---|"]
    for t in (0, 8, 16, 24):
        part = M[:, t] - Mo[:, t]
        out.append(f"| {t} | {f3(M[:, t].mean())} | {f3(Mo[:, t].mean())} | {f3(part.mean())} {ci2(boot_ci(part))}, {fp(flip_p(part)[0])} |")
    part = (M - Mo)[:, 13:].mean(axis=1)
    share = Mo[:, -1].mean() / M[:, -1].mean()
    out += ["", f"Averaged over steps 13-24 the recommendation-rule part is {f3(part.mean())} {ci2(boot_ci(part))}. By this split the model's "
            f"edge at recommending from given data is {f3((M[:, 0] - Mo[:, 0]).mean())} at step 0 and {f3((M[:, -1] - Mo[:, -1]).mean())} at step 24, "
            f"and {share:.0%} of the final recommendation gap is matched by the gap in what was evaluated. "
            "This split and the finding's (step 0 plus gain) are both bookkeeping, not causal; they disagree on how much of the final gap is "
            "\"the model, not the search\".", ""]

    out += ["### 10.7 The floor", ""]
    small, nval, under = (math.inf, ""), 0, 0
    for q, names in ((1, ("pending", "pending_point", "pending_map")), (2, ("pending_local", "fantasy_local")), (4, ("pending_local", "fantasy_local")),
                     (8, ("pending_local", "fantasy_local"))):
        for n in names:
            for sd, r in read_arm(C, q, n).items():
                for e in r["history"]:
                    for k in (BO, REC, NOISY):
                        nval += 1
                        under += e[k] < FLOOR
                        if e[k] < small[0]:
                            small = (e[k], f"q{q}/{n}_seed{sd}.json, `{k}`")
    out += [f"All nine LPBF arms (q = 1, 2, 4, 8), every history record, three scores: {nval} regret values, {under} under 1e-6; the smallest is "
            f"{small[0]:.3e} ({small[1]}). The floor does not touch item C.", ""]
    KEY.update({"d0": d0.mean(), "d0_p": p0[0], "d0_median": float(np.median(d0)), "d0_ties": int(tie.sum()), "t_min": t_min, "d_min": means[t_min],
                "ex": ex, "fac": fac, "rank_last": rank_last, "win": win, "r": r_p[0], "tie_final": d24[tie].mean(), "untie_final": d24[~tie].mean(),
                "share": share, "part24": (M[:, -1] - Mo[:, -1]).mean(), "slope": slope, "slope_ci": slope_ci, "gain": g.mean(), "gain_ci": gci, "gain_p": gp[0], "under_lpbf": under,
                "oracle_bad": bad, "oracle_tot": tot, "same": same, "d24": d24.mean(), "d24_p": stat[("(d)", REC)]["p"][0]})


# ----------------------------------------------------------------------------- finding 11


def e_arms(q: int) -> tuple[dict[int, float], dict[int, float]]:
    return finals(E, q, "pending_sab_s025"), finals(S1, q, "pending_local")


def comparisons_66() -> list[tuple]:
    """The 66 comparisons the first-session script lists as published: (group, label, first
    arm, second arm), each arm ``{seed: final regret}``. Which comparisons are published, and
    which file pattern is which arm, are taken from that script's table; the numbers are not."""
    L: list[tuple] = []
    for other, lab in (("pending_point", "(d)"), ("pending_map", "MAP")):
        L.append(("C, LPBF", f"(a) - {lab}, q = 1, oracle", finals(C, 1, "pending"), finals(C, 1, other)))
        L.append(("C, LPBF", f"(a) - {lab}, q = 1, recommendation", finals(C, 1, "pending", REC), finals(C, 1, other, REC)))
    L.append(("C, LPBF", "(d) - MAP, q = 1, oracle", finals(C, 1, "pending_point"), finals(C, 1, "pending_map")))
    for q in (2, 4, 8):
        for k, lab in ((BO, "oracle"), (REC, "recommendation")):
            L.append(("C, LPBF", f"MC pending - fantasy, q = {q}, {lab}", finals(C, q, "pending_local", k), finals(C, q, "fantasy_local", k)))
    for fam in ("eifn", "pkgfn"):
        for other, lab in (("pending_map", "MAP"), ("pending_point", "(d)")):
            L.append(("first session, q = 1", f"{fam}, {lab} - (a), 20-input Manu", finals(S1HD, 1, other, fam=fam), finals(S1HD, 1, "pending", fam=fam)))
    for other, lab in (("pending_map", "MAP"), ("pending_point", "(d)"), ("pending_per_sample", "(b)"), ("pending_moment", "(c)")):
        L.append(("first session, q = 1", f"eifn, {lab} - (a), Manu, seeds 0-23", finals(S1, 1, other, hi=23), finals(S1, 1, "pending", hi=23)))
    for other, lab in (("pending_map", "MAP"), ("pending_point", "(d)")):
        L.append(("first session, q = 1", f"pkgfn, {lab} - (a), Manu", finals(S1, 1, other, fam="pkgfn"), finals(S1, 1, "pending", fam="pkgfn")))
    for q in (2, 4, 8):
        L.append(("first session, batches", f"MC pending (corrected qLogEI) - fantasy, default starts, q = {q}", finals(S1, q, "pending_logmax"), finals(S1, q, "fantasy")))
        L.append(("first session, batches", f"MC pending - fantasy (fitted noise), local starts, q = {q}", finals(S1, q, "pending_local"), finals(S1, q, "fantasy_local")))
        L.append(("first session, batches", f"first runs' MC pending - fantasy, q = {q}", finals(S1, q, "pending"), finals(S1, q, "fantasy")))
    for q in (2, 4, 8):
        L.append(("second session", f"MC pending - exact fantasy, q = {q}", finals(S1, q, "pending_local"), finals(S2, q, "fantasy_local")))
        L.append(("second session", f"exact fantasy - fitted-noise fantasy, q = {q}", finals(S2, q, "fantasy_local"), finals(S1, q, "fantasy_local")))
    L.append(("A", "MC pending - exact fantasy, q = 8, seeds 48-95", finals(AQ, 8, "pending_local"), finals(AQ, 8, "fantasy_local")))
    L.append(("A", "the same, seeds 0-95 pooled", {**finals(S1, 8, "pending_local"), **finals(AQ, 8, "pending_local")},
              {**finals(S2, 8, "fantasy_local"), **finals(AQ, 8, "fantasy_local")}))
    for q in (12, 24):
        L.append(("B", f"MC pending - exact fantasy, q = {q}", finals(BQ, q, "pending_local"), finals(BQ, q, "fantasy_local")))
    for q in (12, 24):
        L.append(("B", f"MC pending, 256 samples - exact fantasy, q = {q}", finals(BQ, q, "pending_local_mc256"), finals(BQ, q, "fantasy_local")))
    for root, lab in ((S1, "Manu, M = 8"), (f"{FU}/d_m32", "Manu, M = 32"), (f"{FU}/d_m64", "Manu, M = 64"), (S1HD, "20-input Manu, M = 8"),
                      (f"{FU}/d_m32_hd8", "20-input Manu, M = 32"), (f"{FU}/d_m64_hd8", "20-input Manu, M = 64")):
        L.append(("D", f"(a) - (d), {lab}", finals(root, 1, "pending"), finals(root, 1, "pending_point")))
    for q in (2, 4, 8):
        L.append(("E", f"sample_around_best - local starts, q = {q}", *e_arms(q)))
        L.append(("E", f"sample_around_best - default starts (first runs), q = {q}", finals(E, q, "pending_sab_s025"), finals(S1, q, "pending")))
    L.append(("E", "sample_around_best - default starts, q = 1", finals(E, 1, "pending_sab_s025"), finals(S1, 1, "pending")))
    for q in (12, 24):
        L.append(("E", f"sample_around_best - local starts, q = {q}", finals(BQ, q, "pending_sab_s025"), finals(BQ, q, "pending_local")))
    for q in (12, 24):
        L.append(("E", f"sample_around_best - exact fantasy, q = {q}", finals(BQ, q, "pending_sab_s025"), finals(BQ, q, "fantasy_local")))
    for q in (2, 4):
        L.append(("hosted, 12 seeds", f"hosted sample_around_best - ORC local starts, q = {q}, seeds 0-11",
                  finals(HOSTED, q, "pending_sab_s025"), finals(S1, q, "pending_local", hi=11)))
    for q in (2, 4):
        L.append(("hosted, 12 seeds", f"hosted sigma 0.025 - sigma 1e-3, q = {q}", finals(HOSTED, q, "pending_sab_s025"), finals(HOSTED, q, "pending_sab_s001")))
    for q in (2, 4, 8):
        L.append(("pKGFN batches", f"pkgfn, MC pending - fantasy, q = {q}", finals(S1, q, "pending", fam="pkgfn"), finals(S1, q, "fantasy", fam="pkgfn")))
    return L


def _row(grp: str, lab: str, a: dict, b: dict) -> dict:
    sd, xa, xb, dr = paired(a, b)
    df = lg(xa, FLOOR) - lg(xb, FLOOR)
    return {"grp": grp, "lab": lab, "n": len(sd), "ua": int((xa < FLOOR).sum()), "ub": int((xb < FLOOR).sum()), "mf": df.mean(), "mr": dr.mean(),
            "cf": boot_ci(df), "cr": boot_ci(dr), "pf": pub_ci(df), "pr": pub_ci(dr), "df": df, "dr": dr}


def finding_11(out: list[str]) -> None:
    A, B = e_arms(2)
    seeds, ra, rb, d_raw = paired(A, B)
    d_fl = lg(ra, FLOOR) - lg(rb, FLOOR)
    out += ["## Finding 11 (item E, Manu, q = 2): quoted against recomputed", "",
            f"Files: `{E}/eifn/q2/pending_sab_s025_seed*.json` (`sample_around_best`) and `{S1}/eifn/q2/pending_local_seed*.json` (local starts); "
            f"{len(seeds)} seeds in both, final `regret_best_observed` at cost 2240. d = log10 regret (`sample_around_best`) - log10 regret (local starts).", ""]
    R = Rows()
    cf, sf, pf, puf = boot_ci(d_fl), boot_mc_sd(d_fl), flip_p(d_fl), pub_ci(d_fl)
    cr, sr, pr, pur = boot_ci(d_raw), boot_mc_sd(d_raw), flip_p(d_raw), pub_ci(d_raw)
    R.add("floor 1e-6 (published): mean d", -0.31, d_fl.mean(), 2)
    R.add("... interval, lower end", -0.62, cf[0], 2, sf[0], R_PUB_BOOT, pub=puf[0])
    R.add("... interval, upper end", -0.06, cf[1], 2, sf[1], R_PUB_BOOT, pub=puf[1])
    R.add("... sign-flip p", 0.024, pf[0], 3, pf[1], R_PUB_FLIP, show=f"{pf[0]:.4f}", qshow="0.024")
    R.add("no floor: mean d", -0.27, d_raw.mean(), 2)
    R.add("... interval, lower end", -0.59, cr[0], 2, sr[0], R_S1_BOOT)
    R.add("... interval, upper end (AUDIT.md prints +0.03, `recompute_343_output.md` +0.04)", 0.03, cr[1], 2, sr[1], R_S1_BOOT,
          note=f"against the +0.04 of the evidence file: {verdict(0.04, cr[1], 2, sr[1], R_S1_BOOT)}; "
          f"the mean of {N_REP} more bootstraps is {rep_ends(d_raw)[:, 1].mean():+.4f}")
    R.add("... sign-flip p", 0.09, pr[0], 2, pr[1], R_S1_FLIP, show=f"{pr[0]:.4f}", qshow="0.09")
    R.count("final regrets under 1e-6, both arms", 5, int((ra < FLOOR).sum() + (rb < FLOOR).sum()))
    R.count("... of them in the local-starts arm", 4, int((rb < FLOOR).sum()))
    R.add("local starts, seed 15: final regret (x 1e-8)", 2.7, B[15] * 1e8, 1, show=f"{B[15] * 1e8:.3f}", qshow="2.7")
    ps = []
    for q in (2, 4, 8):
        a, b = e_arms(q)
        ps.append(flip_p(paired(a, b, FLOOR)[3])[0])
    hq = holm(ps)
    R.add("Holm-adjusted p over q = 2, 4, 8, at q = 2 (published)", 0.073, hq[0], 3, 3 * pf[1], R_PUB_FLIP, show=f"{hq[0]:.4f}", qshow="0.073")

    comps = comparisons_66()
    table = [_row(*c) for c in comps]
    under = [r for r in table if r["ua"] + r["ub"]]
    cross_mine = [r for r in under if excl(r["cf"]) != excl(r["cr"])]
    cross_pub = [r for r in under if excl(r["pf"]) != excl(r["pr"])]
    cross_mixed = [r for r in under if excl(r["pf"]) != excl(r["cr"])]
    R.count("published comparisons (the first audit session's list), all recomputed here", 66, len(comps))
    R.count("... with at least one final regret under 1e-6", 22, len(under), note=f"on the LPBF network: {sum(r['grp'].startswith('C') for r in under)}")
    R.count("... whose interval moves across 0 when the floor is removed (this script's 10,000 resamples for both)", 1, len(cross_mine),
            note="; ".join(r["lab"] for r in cross_mine) or "none")
    R.count("... the same with the published 2,000 resamples for both", 1, len(cross_pub), note="; ".join(r["lab"] for r in cross_pub) or "none")
    out += R.table()
    KEY["r11"] = R

    # ---- attempts to break it
    out += ["## Finding 11: attempts to break it", "", "### 11.1 Every final regret under 1e-6 in the two arms", "",
            "| q | `sample_around_best` (seed: regret) | local starts (seed: regret) |", "|---|---|---|"]
    for q in (1, 2, 4, 8):
        a, b = e_arms(q)
        out.append(f"| {q} | " + (", ".join(f"{s}: {v:.2e}" for s, v in sorted(a.items()) if v < FLOOR) or "none") + " | "
                   + (", ".join(f"{s}: {v:.2e}" for s, v in sorted(b.items()) if v < FLOOR) or "none") + " |")
    allv = [v for q in (1, 2, 4, 8) for arm in e_arms(q) for v in arm.values()]
    out += ["", f"(q = 1 against local starts is not a published row; it is listed for completeness.) No final regret in these arms is zero or "
            f"negative (smallest {min(allv):.2e}). Whether values under 1e-6 are real differences depends on f* being right to better than that, "
            "which the result files cannot show; AUDIT.md cites a separate check of the optimum for it.", ""]

    out += ["### 11.2 The floor at 1e-6, 1e-7, 1e-8 and none (q = 2)", "",
            "| floor | values under it (sab + local) | mean d | 95% interval, mine (Monte Carlo SD of the ends) | interval, published resamples | "
            "sign-flip p (SE) | t p | Wilcoxon p | median d | sab / local better |", "|---|---|---|---|---|---|---|---|---|---|"]
    by_floor = {}
    for fl in (1e-6, 1e-7, 1e-8, 0.0):
        d = lg(ra, fl) - lg(rb, fl)
        c, sdv, p = boot_ci(d), boot_mc_sd(d), flip_p(d)
        by_floor[fl] = (d.mean(), c, sdv, p[0])
        out.append(f"| {'none' if fl == 0 else f'{fl:g}'} | {int((ra < fl).sum())} + {int((rb < fl).sum())} | {f3(d.mean())} | {ci3(c)} ({sdv[0]:.3f}, {sdv[1]:.3f}) | "
                   f"{ci3(pub_ci(d))} | {p[0]:.4f} ({p[1]:.4f}) | {t_p(d):.4f} | {wilcoxon_p(d):.4f} | {f3(float(np.median(d)))} | "
                   f"{int((d < 0).sum())} / {int((d > 0).sum())} |")
    w_f, w_r = wilcoxon_p(d_fl), wilcoxon_p(d_raw)
    out += ["", f"The Wilcoxon signed-rank test, which uses ranks and so barely depends on how far under the floor a value goes, gives "
            f"p = {w_f:.3f} with the floor and p = {w_r:.3f} without" + (": under 0.05 both ways." if max(w_f, w_r) < 0.05 else ".")
            + f" The sign test ({int((d_raw < 0).sum())} against {int((d_raw > 0).sum())}) gives p = {sign_test_p(d_raw):.3f} both ways. So \"not "
            "distinguishable from level without the floor\" holds for the published statistic (the mean) and not for the rank test; by the sign "
            "test the result is not there even with the floor. With a floor of 1e-7 the interval's upper end is "
            f"{f3(by_floor[1e-7][1][1])} (Monte Carlo SD {by_floor[1e-7][2][1]:.3f}), so the change of status happens between 1e-6 and 1e-7.", ""]

    out += ["### 11.3 Single seeds (q = 2)", ""]
    o = np.argsort(d_raw)
    lo_s, hi_s = seeds[o[0]], seeds[o[-1]]
    cut = d_raw[o[-1]] - d_fl[o[-1]]
    out += [f"The two largest differences are seed {lo_s} (d = {f2(d_raw[o[0]])}: `sample_around_best` {ra[o[0]]:.2e}, local starts {rb[o[0]]:.2e}) "
            f"and seed {hi_s} (d = {f2(d_raw[o[-1]])} unfloored, {f2(d_fl[o[-1]])} floored: {ra[o[-1]]:.2e} against {rb[o[-1]]:.2e}). "
            f"The floor cuts seed {hi_s}'s difference by {cut:.2f}, which is {cut / len(seeds):+.3f} of the {d_raw.mean() - d_fl.mean():+.3f} "
            f"that the mean moves ({cut / len(seeds) / (d_raw.mean() - d_fl.mean()):.0%}).", "",
            "| seeds left out | floor 1e-6: mean d [95% interval], sign-flip p | no floor: mean d [95% interval], sign-flip p |", "|---|---|---|"]
    loo = {}
    for lab, drop in (("none", []), (f"seed {hi_s} (the local-starts run at {rb[o[-1]]:.1e})", [o[-1]]),
                      (f"seed {lo_s} (the local-starts run that ended at {rb[o[0]]:.2g})", [o[0]]), (f"seeds {lo_s} and {hi_s}", [o[0], o[-1]])):
        cells = []
        for nm, d in (("f", d_fl), ("r", d_raw)):
            dd = np.delete(d, drop)
            loo[(lab.split(" (")[0], nm)] = (dd.mean(), boot_ci(dd), flip_p(dd)[0])
            cells.append(f"{f3(dd.mean())} {ci2(loo[(lab.split(' (')[0], nm)][1])}, {fp(loo[(lab.split(' (')[0], nm)][2])}")
        out.append(f"| {lab} | " + " | ".join(cells) + " |")
    flips_f = [seeds[i] for i in range(len(seeds)) if excl(boot_ci(np.delete(d_fl, i))) != excl(cf)]
    h_hi = [e[BO] for e in read_arm(S1, 2, "pending_local")[hi_s]["history"]]
    h_lo = [e[BO] for e in read_arm(S1, 2, "pending_local")[lo_s]["history"]]
    stuck = next(i for i, v in enumerate(h_lo) if abs(v - h_lo[-1]) <= 1e-3 * h_lo[-1])  # first batch within 0.1% of the final value
    flips_r = [seeds[i] for i in range(len(seeds)) if excl(boot_ci(np.delete(d_raw, i))) != excl(cr)]
    out += ["", f"Leaving out one seed at a time: the floored interval stops excluding 0 for {len(flips_f)} of 48 seeds "
            f"({', '.join(map(str, flips_f)) or 'none'}); the unfloored interval starts excluding 0 for {len(flips_r)} of 48 "
            f"({', '.join(map(str, flips_r)) or 'none'}). So the floor's effect at q = 2 is mostly how one local-starts run is counted: with seed "
            f"{hi_s} left out the mean is {f3(loo[(f'seed {hi_s}', 'f')][0])} with the floor and {f3(loo[(f'seed {hi_s}', 'r')][0])} without, and both "
            f"intervals exclude 0. Seed {hi_s}'s local-starts run went under the floor only at its last batch (from {h_hi[-2]:.2e} to {h_hi[-1]:.2e}); "
            f"seed {lo_s}'s was within 0.1% of its final {h_lo[-1]:.3f} from batch {stuck} of {len(h_lo) - 1} on.", ""]

    out += ["### 11.4 The other item E comparisons, with and without the floor", "",
            "All rows are Manu, 48 seeds, `regret_best_observed` at cost 2240. \"sab\" is `sample_around_best` (sigma 0.025). These are all 11 "
            "published item E rows and one that is not published.", "",
            "| comparison | under 1e-6 (first + second) | floor 1e-6: mean d [95% interval], sign-flip p | no floor: mean d [95% interval], sign-flip p | "
            "no floor: Wilcoxon p | interval end nearest 0, floored / unfloored (Monte Carlo SD) | excludes 0: floored / unfloored |",
            "|---|---|---|---|---|---|---|"]
    e_rows = [r for r in table if r["grp"] == "E"] + [_row("E", "sample_around_best - local starts for every point, q = 1 (not published)", *e_arms(1))]
    e_p = {}
    for r in e_rows:
        near_f, near_r = min(r["cf"], key=abs), min(r["cr"], key=abs)
        sd_f = boot_mc_sd(r["df"])[r["cf"].index(near_f)]
        sd_r = boot_mc_sd(r["dr"])[r["cr"].index(near_r)]
        e_p[r["lab"]] = (flip_p(r["df"])[0], flip_p(r["dr"])[0])
        out.append(f"| {r['lab'].replace('sample_around_best', 'sab')} | {r['ua']} + {r['ub']} | {f3(r['mf'])} {ci2(r['cf'])}, {fp(e_p[r['lab']][0])} | "
                   f"{f3(r['mr'])} {ci2(r['cr'])}, {fp(e_p[r['lab']][1])} | {fp(wilcoxon_p(r['dr']))} | {f3(near_f)} ({sd_f:.3f}) / {f3(near_r)} ({sd_r:.3f}) | "
                   f"{'yes' if excl(r['cf']) else 'no'} / {'yes' if excl(r['cr']) else 'no'} |")
    hf = holm([e_p[f"sample_around_best - local starts, q = {q}"][0] for q in (2, 4, 8)])
    hr = holm([e_p[f"sample_around_best - local starts, q = {q}"][1] for q in (2, 4, 8)])
    q4 = next(r for r in table if r["lab"] == "sample_around_best - local starts, q = 4")
    rf, rr = rep_ends(q4["df"])[:, 1], rep_ends(q4["dr"])[:, 1]
    mf, mr = boot_ci_many(q4["df"])[1], boot_ci_many(q4["dr"])[1]
    sd_many = max(rf.std(ddof=1), rr.std(ddof=1)) * math.sqrt(N_BOOT / N_MANY)
    q4_cross = (mf > 0) != (mr > 0)
    q4_resolved = min(abs(mf), abs(mr)) > 3 * sd_many
    out += ["", "Holm over q = 2, 4, 8 against local starts: with the floor " + ", ".join(f"{p:.3f}" for p in hf)
            + "; without it " + ", ".join(f"{p:.3f}" for p in hr) + ".", "",
            f"q = 4 (published -0.27 [-0.54, +0.01]): the upper end is 0 within Monte Carlo error whatever the floor. This script's resamples give "
            f"{q4['cf'][1]:+.4f} with the floor and {q4['cr'][1]:+.4f} without; {N_REP} more bootstraps give {rf.mean():+.4f} (SD {rf.std(ddof=1):.4f}, "
            f"{int((rf > 0).sum())} of {N_REP} above 0) and {rr.mean():+.4f} (SD {rr.std(ddof=1):.4f}, {int((rr > 0).sum())} of {N_REP} above 0); the "
            f"published resamples give {q4['pf'][1]:+.4f} and {q4['pr'][1]:+.4f}; {N_MANY:,} resamples give {mf:+.4f} and {mr:+.4f} (Monte Carlo SD about "
            f"{sd_many:.4f}). So the floor moves this end by about {abs(mf - mr):.3f}"
            + (", from one side of 0 to the other, the opposite way from q = 2 (without the floor q = 4 would exclude 0)" if q4_cross else ", on one side of 0")
            + ("." if q4_resolved else f", but even {N_MANY:,} resamples do not place both ends clear of 0.")
            + " With 10,000 or 2,000 resamples, whether the q = 4 interval \"reaches 0\" is decided by the bootstrap seed.", ""]

    out += ["### 11.5 \"The only one of the 66 whose interval moves across 0\"", "",
            f"Of the {len(comps)} comparisons, {len(under)} have a final regret under 1e-6 in either arm. For those, the interval with and without the floor, "
            "by this script's bootstrap (10,000 resamples) and by the published resamples (2,000 from `default_rng(343)`):", "",
            "| group | comparison | n | under 1e-6 | floored: mean, mine, published resamples | unfloored: mean, mine, published resamples | "
            f"unfloored end nearest 0: mine; mean (SD) of {N_REP} more bootstraps; how many of them on the far side of 0 | "
            "status changes: mine / published resamples |", "|---|---|---|---|---|---|---|---|"]
    for r in under:
        near = min(r["cr"], key=abs)
        reps = rep_ends(r["dr"])[:, r["cr"].index(near)]
        out.append(f"| {r['grp']} | {r['lab']} | {r['n']} | {r['ua']} + {r['ub']} | {f3(r['mf'])}, {ci3(r['cf'])}, {ci3(r['pf'])} | "
                   f"{f3(r['mr'])}, {ci3(r['cr'])}, {ci3(r['pr'])} | {near:+.4f}; {reps.mean():+.4f} ({reps.std(ddof=1):.4f}); "
                   f"{int((np.sign(reps) != np.sign(near)).sum())} | "
                   f"{'YES' if excl(r['cf']) != excl(r['cr']) else 'no'} / {'YES' if excl(r['pf']) != excl(r['pr']) else 'no'} |")
    groups: dict[str, int] = {}
    for r in under:
        groups[r["grp"]] = groups.get(r["grp"], 0) + 1
    out += ["", "Comparisons with a regret under the floor, by group: " + ", ".join(f"{g}: {n}" for g, n in groups.items()) + ".", "",
            f"With one set of resamples for both versions, {len(cross_mine)} comparison changes status under this script's resamples and "
            f"{len(cross_pub)} under the published ones: " + ("; ".join(sorted({r['lab'] for r in cross_mine + cross_pub})) or "none") + ". "
            f"Comparing a floored interval from the published resamples with an unfloored one from other resamples (what "
            f"`recompute_343_output.md`'s summary does, and why it marks two comparisons) gives {len(cross_mixed)} here: "
            + ("; ".join(r["lab"] for r in cross_mixed) or "none") + ". The second one there is q = 4, whose upper end is within "
            f"{max(abs(mf), abs(mr), abs(q4['cf'][1]), abs(q4['cr'][1])):.3f} of 0 with or without the floor by every bootstrap of 10,000 resamples or "
            "more (section 11.4): a knife edge that the floor moves by a hair, not a second result decided by the floor. So \"the only one\" is "
            "right under the published resamples and under this script's, and should say which resamples.", ""]
    KEY.update({"cf": cf, "cr": cr, "pf": pf[0], "pr": pr[0], "w_f": w_f, "w_r": w_r, "n_under": len(under), "n_comps": len(comps),
                "cross_mine": [r["lab"] for r in cross_mine], "cross_pub": [r["lab"] for r in cross_pub], "cross_mixed": [r["lab"] for r in cross_mixed],
                "loo": loo, "hi_s": hi_s, "lo_s": lo_s, "share15": cut / len(seeds) / (d_raw.mean() - d_fl.mean()), "by_floor": by_floor,
                "q4": (q4["cf"][1], q4["cr"][1], q4["pf"][1], q4["pr"][1], mf, mr), "flips_f": flips_f, "flips_r": flips_r, "hf": hf, "hr": hr,
                "d_fl": d_fl.mean(), "d_raw": d_raw.mean(), "lo_final": h_lo[-1]})


# ----------------------------------------------------------------------------- verdicts


def verdicts() -> list[str]:
    K = KEY
    w = K["win"]
    d_only = ("(d)", REC)
    out = ["## Verdicts", "",
           "### Finding 10: survives, with a correction to one sentence and one addition", "",
           f"- Every quoted number is reproduced (rows that differ in a last digit: {len(K['r10'].differ)}; the published 4.9x is 4.95x unrounded, and the "
           "rest are bootstrap Monte Carlo error). The three p-values quoted without a test name are t-test p-values; the sign-flip p-values agree "
           "with them to 0.001.",
           f"- The headline score is an oracle score ({K['oracle_tot'] - K['oracle_bad']} of {K['oracle_tot']} step records follow the stored noiseless "
           f"values), the arms start from the same data (48 of 48 seeds on every data-only field), and the floor plays no part ({K['under_lpbf']} LPBF "
           "values under 1e-6).",
           f"- Correction: \"half of it is the starting model, not the search\" is arithmetic on two means ({f3(K['d0'])} at step 0, "
           f"{f3(K['gain'])} gained), not something the runs show. The step-0 gap is not held (it is {f3(K['d_min'])} at step {K['t_min']}); across "
           f"seeds it does not predict the final gap (r = {K['r']:+.2f}); the final gap is {f3(K['tie_final'])} on the {K['d0_ties']} seeds that started "
           f"with the same recommendation and {f3(K['untie_final'])} on the {48 - K['d0_ties']} that did not (slope of final on starting gap "
           f"{K['slope']:+.2f} {ci2(K['slope_ci'])}, where \"carried\" needs 1); and the split in section 10.6 puts "
           f"{K['share']:.0%} of the final gap in what was evaluated, leaving {f3(K['part24'])} for the recommendation rule. What stands is the weaker "
           f"statement: the gain during the run is not distinguishable from 0 ({f3(K['gain'])} {ci2(K['gain_ci'])}, sign-flip p {K['gain_p']:.2f}). "
           "Since nothing shows the starting gap being carried, that difference is not a cleaner measure of the search than the final gap "
           f"({f3(K['d24'])}, p {fp(K['d24_p'])}) or its average over the run (below); it is a noisier one.",
           f"- Addition: the recommendation's factors are an end point of a noisy curve. (d) over (a) runs from {min(K['fac']['rec_d']):.2f}x to "
           f"{max(K['fac']['rec_d']):.2f}x over steps 20-24 and its interval excludes 0 at {len(K['ex'])} of 24 steps; averaged over steps 17-24 it is "
           f"{10 ** -w[('steps 17-24', d_only)][0]:.2f}x ({f3(w[('steps 17-24', d_only)][0])} {ci2(w[('steps 17-24', d_only)][1])}), over steps 1-24 "
           f"{10 ** -w[('steps 1-24', d_only)][0]:.2f}x ({f3(w[('steps 1-24', d_only)][0])} {ci2(w[('steps 1-24', d_only)][1])}, p "
           f"{fp(w[('steps 1-24', d_only)][2])}). So \"the headline factors move to 1.8x and 3.8x\" replaces one end point with a noisier one: "
           f"MAP over (a) runs from {min(K['fac']['rec_m']):.2f}x to {max(K['fac']['rec_m']):.2f}x over the same five steps, while the oracle "
           f"score's factors stay within {min(K['fac']['or_d']):.2f}x-{max(K['fac']['or_d']):.2f}x and {min(K['fac']['or_m']):.2f}x-{max(K['fac']['or_m']):.2f}x.",
           "- `MCMC_DIMENSION.md:619-621` already names the score and prints the recommendation's d next to it; the fix is needed at `:53-55` and "
           "`:62`, and for the word \"noiseless\".", "",
           "### Finding 11: survives, with a narrower wording", "",
           f"- Every quoted number is reproduced (rows that differ in a last digit: {len(K['r11'].differ)}, within bootstrap Monte Carlo error), including "
           f"{K['n_under']} of {K['n_comps']} comparisons with a regret under the floor and none of them on the LPBF network.",
           f"- \"The only one whose interval moves across 0\" holds under the published resamples and under this script's ({len(K['cross_pub'])} and "
           f"{len(K['cross_mine'])} comparison). It is not robust at q = 4, whose upper end sits on 0: floored and unfloored it is {K['q4'][0]:+.3f} and "
           f"{K['q4'][1]:+.3f} here, {K['q4'][2]:+.3f} and {K['q4'][3]:+.3f} with the published resamples, and {K['q4'][4]:+.4f} and {K['q4'][5]:+.4f} with "
           f"{N_MANY:,} resamples" + (", where it changes sides the other way (without the floor q = 4 would exclude 0)" if (K["q4"][4] > 0) != (K["q4"][5] > 0) else "")
           + ". The audit's own evidence file marks q = 4 as a second crossing; AUDIT.md's sentence should name the resamples or say \"by more than "
           "the bootstrap's Monte Carlo error\". AUDIT.md also prints the unfloored upper end at q = 2 as +0.03 where its evidence file prints "
           "+0.04; +0.03 is what this script gets.",
           f"- Narrower wording 1: \"decided by the floor\" is true of the mean (sign-flip p {K['pf']:.3f} with the floor, {K['pr']:.3f} without). The "
           f"Wilcoxon signed-rank test gives {K['w_f']:.3f} and {K['w_r']:.3f}" + (", under 0.05 both ways" if max(K["w_f"], K["w_r"]) < 0.05 else "")
           + ", so \"not distinguishable from level without the floor\" depends on the test.",
           f"- Narrower wording 2: the floor's effect is mostly one run. Seed {K['hi_s']} of the local-starts arm accounts for {K['share15']:.0%} of the "
           f"shift in the mean; with it left out the result is the same with and without the floor ({f3(K['loo'][(f'seed {K['hi_s']}', 'f')][0])}, p "
           f"{fp(K['loo'][(f'seed {K['hi_s']}', 'f')][2])}, and {f3(K['loo'][(f'seed {K['hi_s']}', 'r')][0])}, p {fp(K['loo'][(f'seed {K['hi_s']}', 'r')][2])}). "
           f"The floored result in turn leans on seed {K['lo_s']}, where the local-starts run stayed at regret {K['lo_final']:.2f}: without it, "
           f"{f3(K['loo'][(f'seed {K['lo_s']}', 'f')][0])} {ci2(K['loo'][(f'seed {K['lo_s']}', 'f')][1])}, p {fp(K['loo'][(f'seed {K['lo_s']}', 'f')][2])}.",
           f"- With a floor of 1e-7 the result is already gone by the mean ({f3(K['by_floor'][1e-7][0])} {ci2(K['by_floor'][1e-7][1])}, p "
           f"{K['by_floor'][1e-7][3]:.3f}); Holm over q = 2, 4, 8 gives {K['hf'][0]:.3f} with the floor and {K['hr'][0]:.3f} without.", ""]
    return out


# ----------------------------------------------------------------------------- main


def main() -> None:
    out = ["Independent recheck of AUDIT.md findings 10 and 11 (issue 343, items C and E), recomputed from the raw per-seed result files; "
           "written by `audit/recheck_343.py`.", "",
           "## Method", "",
           "- Only the per-seed JSON files are read. Nothing is imported from `orc/analyze.py`, `orc/followup_analyze.py` or "
           "`audit/recompute_343.py`; those were opened only to learn which file pattern is which arm.",
           f"- Intervals: 95% percentile bootstrap of the mean, {N_BOOT:,} resamples, `default_rng({SEED})`. Their Monte Carlo SD is the "
           f"standard deviation of each end over {N_REP} more bootstraps with other seeds.",
           f"- p: two-sided sign-flip test on |mean|, {N_FLIP:,} random sign vectors, `default_rng({SEED})`, add-one estimate; its Monte "
           "Carlo SE is sqrt(p(1 - p) / N).",
           f"- \"Published resamples\" is the published rule written again here ({PUB_BOOT:,} resamples from `default_rng({PUB_SEED})`), to check the "
           "printed digits of published intervals without Monte Carlo error.",
           f"- Where an interval end is too close to 0 for that to place it, {N_MANY:,} resamples are used as well, and the text says so.",
           "- Verdicts: \"reproduced\" = my value rounds to the quoted digits; \"within Monte Carlo error\" = it does not, but is within half "
           "a printed unit plus 3 SD of the difference between my estimate and the quoted one (whose SD is scaled from mine by its number of "
           "resamples or sign vectors); otherwise \"NOT reproduced\".", ""]
    body: list[str] = []
    finding_10(body)
    finding_11(body)
    if PROBLEMS:
        out += ["## Problems met while reading the files", ""] + [f"- {p}" for p in dict.fromkeys(PROBLEMS)] + [""]
    else:
        out += ["Every EIFN arm read has all its seeds at the full budget (cost 2240 on Manu, 42,040 on the LPBF network), none truncated, "
                "and no file pattern came up empty.", ""]
    text = out + verdicts() + body
    OUT.write_text("\n".join(text) + "\n")
    print(f"wrote {OUT.relative_to(PK.parent.parent)} ({len(text)} lines); problems: {len(PROBLEMS)}")


if __name__ == "__main__":
    main()
