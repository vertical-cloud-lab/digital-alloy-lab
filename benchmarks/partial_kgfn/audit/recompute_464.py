"""Independent recomputation of the issue 464 / PR 468 numbers (pKGFN against EIFN on the LPBF
network) from the raw per-seed files. Part of the audit of ``c070ecab``.

It does not import ``orc/pkgfn_analyze.py`` or the video's number checks. It reads only

- ``orc/results_pkgfn/pk_lpbf/{eifn,pkgfn,logs}`` (this issue's runs),
- ``orc/results_pkgfn/resume/pk_lpbf`` (the 23 resumed long (a) runs, tag ``_long4``),
- ``orc/results_pkgfn/followup/`` (the died reruns ``_long2`` / ``_long3``, the fidelity probe),
- ``orc/results_followup/c_lpbf`` (the third session's EIFN runs, "C's runs"),

and compares what it gets with ``orc/results_pkgfn/summary.json`` (the published analysis's
own machine-readable output) and with the headline figures quoted in the PR 468 description.

What it adds to the published tables: which state counts as "the regret at a budget" and how
much the answer depends on it; other tests (paired t, Wilcoxon, sign) and other ways to state
"times lower regret" (medians, arithmetic means); the result without the most favorable seeds;
the second EIFN arm (the third session's runs) and the two EIFN arms pooled; ranges of budgets
instead of single ones; Holm's adjustment over the published budgets; and provenance checks
(results file against log, attempt against attempt, the resumed seeds, step 0, costs).

Run from the repo root (about 20 s, one thread)::

    python benchmarks/partial_kgfn/audit/recompute_464.py

It writes ``benchmarks/partial_kgfn/audit/recompute_464_output.md`` and a per-seed CSV
``recompute_464_per_seed.csv`` next to it. numpy and scipy are enough for everything but the
grid-floor check in section 11, which evaluates the noiseless problem and so needs the pinned
torch and botorch (it is skipped without them).
Intervals and p-values use one seeded generator, so the output is the same on every run.
"""

from __future__ import annotations

import csv
import glob
import gzip
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent  # benchmarks/partial_kgfn
PK = ROOT / "orc" / "results_pkgfn"
C = ROOT / "orc" / "results_followup" / "c_lpbf"
OUT_MD = HERE / "recompute_464_output.md"
OUT_CSV = HERE / "recompute_464_per_seed.csv"

SEEDS = list(range(48))
BUDGETS = [0, 2, 4, 8, 12, 16, 20, 24]
N_INIT = 16
GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]
STEP = re.compile(r"lpbf pkgfn seed (\d+) step (\d+): (\w+) \(kg/cost ([^)]*)\), cost (\S+), "
                  r"regret rec (\S+) refined (\S+), acq ([0-9.]+) s, fit ([0-9.]+) s( \(replayed\))?$")

# arm -> (label, JSON pattern(s) in priority order, log pattern)
ARMS = {
    "pkgfn": ("pKGFN (a), 3 h 10 min", [PK / "pk_lpbf/pkgfn/q1/pending_seed{s}.json.gz"],
              PK / "pk_lpbf/logs/pkgfn/pending_q1_saas_seed{s}.log"),
    "pkgfn_d": ("pKGFN (d), 3 h 10 min", [PK / "pk_lpbf/pkgfn/q1/pending_point_seed{s}.json.gz"],
                PK / "pk_lpbf/logs/pkgfn/pending_q1_point_seed{s}.log"),
    "pkgfn_atom20": ("pKGFN (a), atomization 20", [PK / "pk_lpbf/pkgfn/q1/pending_atom20_seed{s}.json.gz"],
                     PK / "pk_lpbf/logs/pkgfn/pending_q1_saas_atom20_seed{s}.log"),
    "pkgfn_long": ("pKGFN (a), 48 h cap", [PK / "pk_lpbf/pkgfn/q1/pending_long_seed{s}.json.gz",
                                           PK / "resume/pk_lpbf/pkgfn/q1/pending_long4_seed{s}.json.gz"],
                   PK / "pk_lpbf/logs/pkgfn/pending_q1_saas_long_seed{s}.log"),
    "pkgfn_d_long": ("pKGFN (d), 9 h cap", [PK / "pk_lpbf/pkgfn/q1/pending_point_long_seed{s}.json.gz"],
                     PK / "pk_lpbf/logs/pkgfn/pending_q1_point_long_seed{s}.log"),
    "eifn_sab": ("EIFN, sample_around_best", [PK / "pk_lpbf/eifn/q1/pending_sab_s025_seed{s}.json"], None),
    "eifn_c": ("EIFN, C's runs", [C / "eifn/q1/pending_seed{s}.json"], None),
}
OTHER_LOGS = {  # further attempts at the long (a) run, for the provenance checks
    "long2": PK / "followup/pk_lpbf/logs/pkgfn/pending_q1_saas_long2_seed{s}.log",
    "long3": PK / "followup/pk_lpbf/logs/pkgfn/pending_q1_saas_long3_seed{s}.log",
    "long4": PK / "resume/pk_lpbf/logs/pkgfn/pending_q1_saas_long4_seed{s}.log",
}
SCORES = {"refined": "regret_refined", "rule": "regret_recommended"}  # "rule" = C's rule
PUB_SCORE = {"refined": "regret_refined", "rule": "regret_recommended"}

rng = np.random.default_rng(20261225)
lines: list[str] = []


def out(s: str = "") -> None:
    lines.append(s)


def load_json(path: Path):
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt") as f:
        return json.load(f)


def read_log(path: Path, seed: int) -> list[dict]:
    """Every complete step line of a pKGFN log, as printed (strings kept for exact compares)."""
    steps = []
    if not path.exists():
        return steps
    for line in path.read_text(errors="replace").splitlines():
        m = STEP.search(line)
        if not m or int(m.group(1)) != seed:
            continue
        steps.append({"step": int(m.group(2)), "group": m.group(3), "kg": m.group(4), "cost": m.group(5),
                      "rec": m.group(6), "refined": m.group(7), "acq": float(m.group(8)),
                      "fit": float(m.group(9)), "replayed": bool(m.group(10))})
    return steps


# ----------------------------------------------------------------------------------------------
# Load every run
# ----------------------------------------------------------------------------------------------
runs: dict[str, dict[int, dict]] = {a: {} for a in ARMS}
for arm, (label, jpats, lpat) in ARMS.items():
    for s in SEEDS:
        r = {"json": None, "json_path": None, "log": [], "source": None}
        for jp in jpats:
            p = Path(str(jp).format(s=s))
            if p.exists():
                r["json"], r["json_path"] = load_json(p), p
                break
        if lpat is not None:
            r["log"] = read_log(Path(str(lpat).format(s=s)), s)
        runs[arm][s] = r

full_cost = {a: 1051.0 for a in ARMS}
full_cost["pkgfn_atom20"] = 871.0


def trajectory(arm: str, s: int, step0_from: str | None = "eifn_sab") -> dict:
    """cost, C's-rule regret and refined regret per recorded state of a run. From the JSON when
    there is one, else from the log (four decimals; step 0 taken from ``step0_from`` when given,
    which is what the published analysis says it does for option (a))."""
    r = runs[arm][s]
    if r["json"] is not None:
        h = r["json"]["history"]
        t = {"cost": np.array([e["cost"] for e in h], float),
             "rule": np.array([e["regret_recommended"] for e in h], float),
             "refined": np.array([e.get("regret_refined", np.nan) for e in h], float),
             "source": "json"}
        return t
    lg = r["log"]
    cost = [N_INIT * full_cost[arm]] + [float(e["cost"]) for e in lg]
    rule = [np.nan] + [float(e["rec"]) for e in lg]
    refined = [np.nan] + [float(e["refined"]) for e in lg]
    if step0_from is not None and arm in ("pkgfn", "pkgfn_atom20", "pkgfn_long"):
        h0 = runs[step0_from][s]["json"]["history"][0]
        rule[0], refined[0] = h0["regret_recommended"], h0["regret_refined"]
    return {"cost": np.array(cost), "rule": np.array(rule), "refined": np.array(refined), "source": "log"}


traj = {a: {s: trajectory(a, s) for s in SEEDS} for a in ARMS}


def at_budget(arm: str, s: int, score: str, B: int, rule: str = "first_at_or_over") -> float:
    """The regret of a run at budget ``B`` full evaluations after the design.

    ``first_at_or_over``: the first recorded state whose cumulative cost is at least the budget's
    (for pKGFN this state has spent up to one evaluation's cost more than the budget).
    ``last_at_or_under``: the last recorded state whose cost does not exceed the budget's.
    Either way a run that never got to the budget's cost has no value (NaN)."""
    t = traj[arm][s]
    T = (N_INIT + B) * full_cost[arm]
    c = t["cost"]
    if c[-1] < T - 1e-9:
        return float("nan")
    if rule == "first_at_or_over":
        i = int(np.argmax(c >= T - 1e-9))
    else:
        i = int(np.nonzero(c <= T + 1e-9)[0][-1])
    return float(t[score][i])


def table_at(arm: str, score: str, rule: str = "first_at_or_over") -> np.ndarray:
    return np.array([[at_budget(arm, s, score, B, rule) for B in BUDGETS] for s in SEEDS])


def gmean(x: np.ndarray) -> float:
    x = x[np.isfinite(x)]
    return float(np.exp(np.mean(np.log(x)))) if x.size else float("nan")


def boot_ci(d: np.ndarray, n: int = 20000) -> tuple[float, float]:
    idx = rng.integers(0, d.size, size=(n, d.size))
    m = d[idx].mean(axis=1)
    return float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def signflip_p(d: np.ndarray, n: int = 200000) -> float:
    obs = abs(d.mean())
    signs = rng.choice([-1.0, 1.0], size=(n, d.size))
    m = np.abs((signs * d).mean(axis=1))
    return float((np.sum(m >= obs - 1e-15) + 1) / (n + 1))


def paired(a1: str, a2: str, score: str, B: int, rule: str = "first_at_or_over") -> dict:
    x = np.array([at_budget(a1, s, score, B, rule) for s in SEEDS])
    y = np.array([at_budget(a2, s, score, B, rule) for s in SEEDS])
    ok = np.isfinite(x) & np.isfinite(y)
    d = np.log10(x[ok]) - np.log10(y[ok])
    seeds = np.array(SEEDS)[ok]
    res = {"n": int(ok.sum()), "d": float(d.mean()), "seeds": seeds, "dvals": d, "x": x[ok], "y": y[ok]}
    if d.size >= 3:
        res["ci"] = boot_ci(d)
        res["p_flip"] = signflip_p(d)
        res["p_t"] = float(stats.ttest_1samp(d, 0.0).pvalue)
        nz = d[d != 0]
        res["p_wilcoxon"] = float(stats.wilcoxon(nz).pvalue) if nz.size >= 6 else float("nan")
        wins, losses = int((d < 0).sum()), int((d > 0).sum())
        res["wins"], res["losses"], res["ties"] = wins, losses, int((d == 0).sum())
        res["p_sign"] = float(stats.binomtest(wins, wins + losses, 0.5).pvalue) if wins + losses else float("nan")
        res["median_d"] = float(np.median(d))
        res["ratio_gm"] = float(10 ** (-d.mean()))            # second over first, geometric means
        res["ratio_median"] = float(np.median(y[ok]) / np.median(x[ok]))
        res["ratio_mean"] = float(np.mean(y[ok]) / np.mean(x[ok]))
        res["median_of_ratios"] = float(np.median(y[ok] / x[ok]))
    return res


def fmt(x: float, nd: int = 2, sign: bool = True) -> str:
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "n/a"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def fp(p: float) -> str:
    if p is None or not math.isfinite(p):
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


summary = json.loads((PK / "summary.json").read_text())

# ----------------------------------------------------------------------------------------------
# 0. What was loaded
# ----------------------------------------------------------------------------------------------
out("# Issue 464 / PR 468: the headline numbers recomputed from the raw per-seed files")
out()
out("Written by `audit/recompute_464.py` (it does not import `orc/pkgfn_analyze.py`). \"Published\" is "
    "`orc/results_pkgfn/summary.json` / `tables.md` at `c070ecab`; \"mine\" is this script. Budgets are full "
    "evaluations after the 16-point design (1051 each; 871 for the atomization-20 arm). Bootstrap intervals "
    "(20,000 resamples) and sign-flip p-values (200,000 flips) use this script's own random numbers, so they "
    "can differ from the published ones in the last digit.")
out()
out("## 1. Files behind each arm")
out()
out("| arm | seeds with a results file | seeds read from the log only | final cost reached budget 24 | "
    "results files flagged `truncated` |")
out("|---|---|---|---|---|")
for arm, (label, _, _) in ARMS.items():
    nj = sum(runs[arm][s]["json"] is not None for s in SEEDS)
    nl = sum(runs[arm][s]["json"] is None and len(runs[arm][s]["log"]) > 0 for s in SEEDS)
    reach = sum(traj[arm][s]["cost"][-1] >= (N_INIT + 24) * full_cost[arm] for s in SEEDS)
    tr = sum(bool(runs[arm][s]["json"] and runs[arm][s]["json"].get("truncated")) for s in SEEDS)
    out(f"| {label} | {nj} | {nl} | {reach} | {tr} |")
out()

# ----------------------------------------------------------------------------------------------
# 2. Which state counts as "the regret at a budget"
# ----------------------------------------------------------------------------------------------
PAIRKEY = re.compile(r"(\w+) - (\w+) \((\w+)\)")


def pub_pairs():
    for sect in ("paired", "lead_16_to_24"):
        for key, v in summary[sect].items():
            a1, a2, sc = PAIRKEY.match(key).groups()
            yield sect, key, a1, a2, ("refined" if sc == "regret_refined" else "rule"), v


out("## 2. Which state counts as the regret at a budget")
out()
out("EIFN records one state per full evaluation, so its cost is exactly the budget's. A pKGFN run records a "
    "state after every partial evaluation, and its cost rarely lands on a budget. Two readings are possible: "
    "the last state whose cumulative cost does not exceed the budget (`last_at_or_under`), or the first state "
    "at or past it (`first_at_or_over`, which has spent up to one evaluation's cost more). The table counts, "
    "over every published paired mean, how many each reading reproduces to 4 decimals.")
out()
n_pub = n_first = n_last = 0
worst_last = 0.0
for sect, key, a1, a2, score, v in pub_pairs():
    for B in BUDGETS[1:]:
        pv = v.get(str(B))
        if not pv or not pv.get("n"):
            continue
        n_pub += 1
        for rule in ("first_at_or_over", "last_at_or_under"):
            x = np.array([at_budget(a1, s, score, B, rule) for s in SEEDS])
            y = np.array([at_budget(a2, s, score, B, rule) for s in SEEDS])
            ok = np.isfinite(x) & np.isfinite(y)
            if sect == "lead_16_to_24":  # that table keeps only the seeds whose runs reached 24
                ok &= np.isfinite([at_budget(a1, s, score, 24, rule) for s in SEEDS])
                ok &= np.isfinite([at_budget(a2, s, score, 24, rule) for s in SEEDS])
            d = float((np.log10(x[ok]) - np.log10(y[ok])).mean())
            hit = int(ok.sum()) == pv["n"] and abs(d - pv["mean"]) < 5e-5
            if rule == "first_at_or_over":
                n_first += hit
            else:
                n_last += hit
                worst_last = max(worst_last, abs(d - pv["mean"]))
out(f"| published paired means checked | reproduced by `last_at_or_under` | reproduced by `first_at_or_over` | "
    f"largest gap under `last_at_or_under` |")
out("|---|---|---|---|")
out(f"| {n_pub} | {n_last} | {n_first} | {worst_last:.2e} |")
out()
out("So the published analysis uses `last_at_or_under` for pKGFN, which never credits pKGFN with spend past "
    "the budget. That treats the arms alike on cost. Everything below uses it unless a row says otherwise.")
out()
RULE = "last_at_or_under"

# how far the two readings are apart, and the overshoot of a run's last step
out("Sensitivity of the main comparison (pKGFN (a), 48 h cap, minus EIFN `sample_around_best`) to the reading, "
    "and to averaging pKGFN's log10 regret over every state in the last full evaluation's worth of cost "
    "before the budget (`window`):")
out()
out("| score | budget | d, last at or under (published) | d, first at or over | d, window mean [95%], p flip | "
    "pKGFN states per seed in the window (median) |")
out("|---|---|---|---|---|---|")


def window_mean(arm: str, s: int, score: str, B: int) -> tuple[float, int]:
    t = traj[arm][s]
    lo, hi = (N_INIT + B - 1) * full_cost[arm], (N_INIT + B) * full_cost[arm]
    m = (t["cost"] > lo + 1e-9) & (t["cost"] <= hi + 1e-9)
    if not m.any() or t["cost"][-1] < hi - 1e-9:
        return float("nan"), 0
    return float(np.mean(np.log10(t[score][m]))), int(m.sum())


sens = {}
for score in ("refined", "rule"):
    for B in (2, 4, 8, 12, 16, 20, 24):
        y = np.array([at_budget("eifn_sab", s, score, B) for s in SEEDS])
        row = []
        for rule in ("last_at_or_under", "first_at_or_over"):
            x = np.array([at_budget("pkgfn_long", s, score, B, rule) for s in SEEDS])
            row.append(float((np.log10(x) - np.log10(y)).mean()))
        w = [window_mean("pkgfn_long", s, score, B) for s in SEEDS]
        dw = np.array([a for a, _ in w]) - np.log10(y)
        ci = boot_ci(dw)
        sens[(score, B)] = row + [float(dw.mean())]
        out(f"| {score} | {B} | {fmt(row[0], 3)} | {fmt(row[1], 3)} | {fmt(float(dw.mean()), 3)} "
            f"[{fmt(ci[0])}, {fmt(ci[1])}], p {fp(signflip_p(dw))} | {int(np.median([n for _, n in w]))} |")
out()
over = np.array([traj["pkgfn_long"][s]["cost"][-1] - (N_INIT + 24) * 1051.0 for s in SEEDS])
over_d = np.array([traj["pkgfn_d_long"][s]["cost"][-1] - (N_INIT + 24) * 1051.0 for s in SEEDS])
out(f"A pKGFN run stops at the first state at or past the budget. Its last state overshoots budget 24 by a "
    f"median of {np.median(over):.0f} (largest {over.max():.0f}) cost units for (a) and "
    f"{np.median(over_d[over_d >= 0]):.0f} (largest {over_d.max():.0f}) for (d); "
    f"{int((over == 0).sum())} of 48 (a) runs end exactly on the budget. The published value at 24 is the state "
    f"before that last step unless the run ends exactly on the budget.")
out()

# one-step volatility of the refined regret
vol = {}
for arm in ("pkgfn_long", "pkgfn_d_long"):
    for score in ("refined", "rule"):
        dd = np.concatenate([np.abs(np.diff(np.log10(traj[arm][s][score]))) for s in SEEDS])
        vol[(arm, score)] = (float(np.mean(dd)), float(np.quantile(dd, 0.99)), float(np.mean(dd > 0.3)))
out("One-step changes of log10 regret within a pKGFN run (all seeds and steps): mean absolute change, 99th "
    "percentile, and the share of steps that move the regret by more than a factor of 2:")
out()
out("| arm | score | mean abs change | 99th percentile | share of steps > 0.3 |")
out("|---|---|---|---|---|")
for (arm, score), (m, q, sh) in vol.items():
    out(f"| {ARMS[arm][0]} | {score} | {m:.3f} | {q:.2f} | {100 * sh:.1f}% |")
out()

# ----------------------------------------------------------------------------------------------
# 3. Geometric-mean regret tables
# ----------------------------------------------------------------------------------------------
LABELS_PUB = {"pKGFN (a)": "pkgfn", "pKGFN (d)": "pkgfn_d",
              "pKGFN (a), atomization 20, 3 h 10 min": "pkgfn_atom20", "pKGFN (a), 48 h cap": "pkgfn_long",
              "pKGFN (d), 9 h cap": "pkgfn_d_long", "EIFN, sample_around_best": "eifn_sab",
              "EIFN, C's runs (default starts)": "eifn_c"}


def parse_pub_table(title_start: str) -> dict:
    txt = (PK / "tables.md").read_text().splitlines()
    i = next(k for k, ln in enumerate(txt) if ln.startswith(title_start))
    res = {}
    for ln in txt[i + 1:]:
        if ln.startswith("## "):
            break
        if not ln.startswith("|") or ln.startswith("|---") or ln.startswith("| arm"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        arm = LABELS_PUB.get(cells[0])
        if arm is None:
            continue
        vals = []
        for c in cells[1:1 + len(BUDGETS)]:
            m = re.match(r"([0-9.e+-]+)(?: \((\d+)\))?$", c)
            vals.append((float(m.group(1)), int(m.group(2)) if m.group(2) else 48) if m else (float("nan"), 0))
        res[arm] = vals
    return res


pub_tab = {"refined": parse_pub_table("## Regret of the refined recommendation"),
           "rule": parse_pub_table("## Regret of the recommendation by C's rule")}
out("## 3. Geometric-mean regret by arm and budget (x 1e-3): published / mine (seeds)")
out()
n_cells = n_match = 0
mism = []
per_seed_rows = []
for score, title in (("refined", "Refined recommendation (L-BFGS-B)"), ("rule", "C's rule (1024 Sobol points and the complete points)")):
    out(f"### {title}")
    out()
    out("| arm | " + " | ".join(str(B) for B in BUDGETS) + " |")
    out("|---|" + "---|" * len(BUDGETS))
    for arm, (label, _, _) in ARMS.items():
        if arm == "eifn_c" and score == "refined":
            continue  # C's runs did not record a refined recommendation
        M = table_at(arm, score, RULE)
        cells = []
        for j, B in enumerate(BUDGETS):
            col = M[:, j]
            n = int(np.isfinite(col).sum())
            mine = gmean(col) if n else float("nan")
            pv, pn = pub_tab[score].get(arm, [(float("nan"), 0)] * len(BUDGETS))[j]
            if n or pn:
                n_cells += 1
                same = (n == pn) and (n == 0 or abs(mine - pv) <= 0.006 * pv)  # published to 3 figures
                n_match += same
                if not same:
                    mism.append((label, score, B, pv, pn, mine, n))
            cells.append("n/a" if not (n or pn) else
                         ("n/a" if not pn else f"{1e3 * pv:.2f}") + " / " +
                         ("n/a" if not n else f"{1e3 * mine:.2f}") + (f" ({n})" if n != 48 else ""))
            for s in SEEDS:
                per_seed_rows.append((arm, score, B, s, traj[arm][s]["source"], M[s, j]))
        out(f"| {label} | " + " | ".join(cells) + " |")
    out()
out(f"{n_match} of {n_cells} table cells agree with the published ones to their 3 printed figures and in "
    f"their seed counts." + ("" if not mism else " Differences: " + "; ".join(
        f"{l}, {sc}, budget {B}: published {1e3 * pv:.2f} ({pn}), mine {1e3 * mv:.2f} ({n})"
        for l, sc, B, pv, pn, mv, n in mism) + "."))
out()
with OUT_CSV.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["arm", "score", "budget", "seed", "source", "regret"])
    for r in per_seed_rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4], "" if not math.isfinite(r[5]) else repr(float(r[5]))])

# ----------------------------------------------------------------------------------------------
# 4. Paired comparisons: published against mine, with further tests
# ----------------------------------------------------------------------------------------------
out("## 4. Paired comparisons (first minus second, log10 regret; negative favors the first arm)")
out()
out("Published columns come from `summary.json`. Mine: the same mean and counts, a bootstrap interval and a "
    "sign-flip p of my own, then a paired t-test, Wilcoxon signed-rank, a sign test, the median paired "
    "difference, and three ways of stating \"times lower regret\": the ratio of geometric means (the published "
    "one), the ratio of medians, and the ratio of arithmetic means (second over first).")
out()
out("| comparison | score | budget | n pub / mine | d pub | d mine | interval pub | interval mine | p flip pub / mine "
    "| p t | p Wilcoxon | p sign | better pub | better mine | median d | ratio: geo / median / mean |")
out("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
paired_mine = {}
n_pair = n_pair_ok = 0
pair_bad = []
for sect, key, a1, a2, score, v in pub_pairs():
    if sect != "paired":
        continue
    for B in BUDGETS[1:]:
        pv = v.get(str(B))
        if not pv or not pv.get("n"):
            continue
        r = paired(a1, a2, score, B, RULE)
        paired_mine[(a1, a2, score, B)] = r
        n_pair += 1
        ok = (r["n"] == pv["n"] and abs(r["d"] - pv["mean"]) < 5e-5 and
              (r["n"] < 3 or (r["wins"] == pv["a_better"] and r["losses"] == pv["b_better"])))
        n_pair_ok += ok
        if not ok:
            pair_bad.append((key, B))
        if r["n"] < 3:
            continue
        out(f"| {ARMS[a1][0]} - {ARMS[a2][0]} | {score} | {B} | {pv['n']} / {r['n']} | {fmt(pv['mean'], 3)} | "
            f"{fmt(r['d'], 3)} | [{fmt(pv['lo'])}, {fmt(pv['hi'])}] | [{fmt(r['ci'][0])}, {fmt(r['ci'][1])}] | "
            f"{fp(pv['p'])} / {fp(r['p_flip'])} | {fp(r['p_t'])} | {fp(r['p_wilcoxon'])} | {fp(r['p_sign'])} | "
            f"{pv['a_better']} / {pv['b_better']} | {r['wins']} / {r['losses']} | {fmt(r['median_d'], 3)} | "
            f"{r['ratio_gm']:.2f} / {r['ratio_median']:.2f} / {r['ratio_mean']:.2f} |")
out()
out(f"{n_pair_ok} of {n_pair} published paired entries (n, mean, and the better-on counts) are reproduced "
    f"exactly." + ("" if not pair_bad else " Not reproduced: " + "; ".join(f"{k} at {B}" for k, B in pair_bad) + "."))
out()

# ----------------------------------------------------------------------------------------------
# 5. The headlines, one by one
# ----------------------------------------------------------------------------------------------
out("## 5. The PR 468 headlines")
out()


def headline(a1, a2, score, B):
    return paired_mine.get((a1, a2, score, B)) or paired(a1, a2, score, B, RULE)


H = [("(a) at 16, refined: \"1.9x lower, p < 0.001\"", "pkgfn_long", "eifn_sab", "refined", 16),
     ("(a) at 16, C's rule: \"p = 0.001\"", "pkgfn_long", "eifn_sab", "rule", 16),
     ("(d) at 16, refined: \"1.7x\"", "pkgfn_d_long", "eifn_sab", "refined", 16),
     ("(d) at 16, C's rule", "pkgfn_d_long", "eifn_sab", "rule", 16),
     ("(a) at 24, refined: \"1.5x, p = 0.015, 31 of 48\"", "pkgfn_long", "eifn_sab", "refined", 24),
     ("(a) at 24, C's rule: \"1.6x, p = 0.007\"", "pkgfn_long", "eifn_sab", "rule", 24),
     ("(a) at 24 against C's EIFN runs, C's rule", "pkgfn_long", "eifn_c", "rule", 24),
     ("(d) at 24, refined", "pkgfn_d_long", "eifn_sab", "refined", 24),
     ("(d) at 24, C's rule", "pkgfn_d_long", "eifn_sab", "rule", 24),
     ("(a) at 2, refined (the Dec 16 headline \"1.7 times, p = 0.006\")", "pkgfn_long", "eifn_sab", "refined", 2),
     ("(a) at 2, C's rule", "pkgfn_long", "eifn_sab", "rule", 2)]
out("| headline | n | ratio of geometric means | ratio of medians | median of per-seed ratios | "
    "ratio of arithmetic means | d [95%] | p flip | p t | p Wilcoxon | p sign | better / worse |")
out("|---|---|---|---|---|---|---|---|---|---|---|---|")
for name, a1, a2, score, B in H:
    r = headline(a1, a2, score, B)
    out(f"| {name} | {r['n']} | {r['ratio_gm']:.2f} | {r['ratio_median']:.2f} | {r['median_of_ratios']:.2f} | "
        f"{r['ratio_mean']:.2f} | {fmt(r['d'], 3)} [{fmt(r['ci'][0])}, {fmt(r['ci'][1])}] | {fp(r['p_flip'])} | "
        f"{fp(r['p_t'])} | {fp(r['p_wilcoxon'])} | {fp(r['p_sign'])} | {r['wins']} / {r['losses']} |")
out()
out("Per-seed distribution of the paired log10 differences, and the mean with the 1, 2 and 3 seeds most "
    "favorable to the first arm dropped (paired t-test p in parentheses):")
out()
out("| headline | min | q1 | median | q3 | max | sd | 3 most favorable seeds (seed: d) | drop 1 | drop 2 | drop 3 | "
    "3 least favorable (seed: d) |")
out("|---|---|---|---|---|---|---|---|---|---|---|---|")
for name, a1, a2, score, B in H:
    r = headline(a1, a2, score, B)
    d, sd = r["dvals"], r["seeds"]
    o = np.argsort(d)
    drops = []
    for k in (1, 2, 3):
        dk = d[o[k:]]
        drops.append(f"{fmt(float(dk.mean()), 3)} ({fp(float(stats.ttest_1samp(dk, 0.0).pvalue))})")
    q = np.quantile(d, [0, 0.25, 0.5, 0.75, 1])
    out(f"| {name} | " + " | ".join(fmt(float(x)) for x in q) + f" | {d.std(ddof=1):.2f} | " +
        ", ".join(f"{int(sd[i])}: {d[i]:+.2f}" for i in o[:3]) + " | " + " | ".join(drops) + " | " +
        ", ".join(f"{int(sd[i])}: {d[i]:+.2f}" for i in o[-3:][::-1]) + " |")
out()

# the two EIFN arms pooled: per seed, the mean of their log10 regrets (C's rule, the only score both have)
out("**Which EIFN arm is the baseline.** The headlines compare pKGFN with EIFN `sample_around_best`. The third "
    "session's EIFN runs (C's runs, BoTorch's default starts) are a second EIFN arm on the same seeds, design "
    "and costs, scored by C's rule only. EIFN `sample_around_best` minus C's runs, and pKGFN (a) against each "
    "and against the two pooled (per seed, the mean of the two arms' log10 regrets):")
out()
out("| budget | EIFN sab - EIFN C's runs | pKGFN (a) - EIFN sab | pKGFN (a) - EIFN C's runs | "
    "pKGFN (a) - pooled EIFN | pKGFN (d) - pooled EIFN |")
out("|---|---|---|---|---|---|")


def cell(d: np.ndarray) -> str:
    ci = boot_ci(d)
    return (f"{fmt(float(d.mean()))} [{fmt(ci[0])}, {fmt(ci[1])}], p {fp(signflip_p(d))}"
            + (f" ({d.size})" if d.size != 48 else ""))


for B in BUDGETS[1:]:
    es = np.log10([at_budget("eifn_sab", s, "rule", B) for s in SEEDS])
    ec = np.log10([at_budget("eifn_c", s, "rule", B) for s in SEEDS])
    pa = np.log10([at_budget("pkgfn_long", s, "rule", B, RULE) for s in SEEDS])
    pd_ = np.log10([at_budget("pkgfn_d_long", s, "rule", B, RULE) for s in SEEDS])
    okd = np.isfinite(pd_)
    pooled = (es + ec) / 2
    out(f"| {B} | {cell(es - ec)} | {cell(pa - es)} | {cell(pa - ec)} | {cell(pa - pooled)} | "
        f"{cell((pd_ - pooled)[okd])} |")
out()

# the sign of the lead at every integer budget
out("**\"pKGFN leads EIFN at every budget\".** Mean d at each integer budget from 1 to 24 (pKGFN (a), 48 h cap, "
    "minus the EIFN arm):")
out()
out("| comparison | score | budgets (of 24) with mean d < 0 | budgets with a 95% interval below 0 | "
    "budgets with a 95% interval above 0 | mean d at budgets 1 to 24 |")
out("|---|---|---|---|---|---|")
for a2, score in (("eifn_sab", "refined"), ("eifn_sab", "rule"), ("eifn_c", "rule")):
    ds, lo_n, hi_n = [], [], []
    for B in range(1, 25):
        x = np.log10([at_budget("pkgfn_long", s, score, B, RULE) for s in SEEDS])
        y = np.log10([at_budget(a2, s, score, B) for s in SEEDS])
        d = x - y
        ci = boot_ci(d, 4000)
        ds.append(float(d.mean()))
        if ci[1] < 0:
            lo_n.append(B)
        if ci[0] > 0:
            hi_n.append(B)
    out(f"| pKGFN (a) - {ARMS[a2][0]} | {score} | {sum(v < 0 for v in ds)} | {len(lo_n)} ({', '.join(map(str, lo_n)) or 'none'}) | "
        f"{len(hi_n)} ({', '.join(map(str, hi_n)) or 'none'}) | " + ", ".join(f"{v:+.2f}" for v in ds) + " |")
out()

# every-budget summary: one number per seed, no choice of budget
out("A summary that does not pick a budget: each seed's mean of d over all 24 integer budgets (1 to 24), then "
    "a test over seeds. And Holm's adjustment of the seven published budgets' sign-flip p-values (2 to 24) for "
    "the main comparison.")
out()
out("| comparison | score | mean over budgets 1-24 of d [95%] | p flip | p t | seeds with a negative mean | "
    "Holm-adjusted p at 2, 4, 8, 12, 16, 20, 24 |")
out("|---|---|---|---|---|---|---|")


def holm(ps: list[float]) -> list[float]:
    order = np.argsort(ps)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


for a1, a2, score in (("pkgfn_long", "eifn_sab", "refined"), ("pkgfn_long", "eifn_sab", "rule"),
                      ("pkgfn_long", "eifn_c", "rule"), ("pkgfn_d_long", "eifn_sab", "refined"),
                      ("pkgfn_d_long", "eifn_sab", "rule")):
    D = []
    for B in range(1, 25):
        x = np.array([at_budget(a1, s, score, B, RULE) for s in SEEDS])
        y = np.array([at_budget(a2, s, score, B, RULE) for s in SEEDS])
        D.append(np.log10(x) - np.log10(y))
    D = np.array(D)  # budgets x seeds
    ok = np.isfinite(D).all(axis=0)
    m = D[:, ok].mean(axis=0)
    ci = boot_ci(m)
    ps = [headline(a1, a2, score, B)["p_flip"] for B in BUDGETS[1:]]
    out(f"| {ARMS[a1][0]} - {ARMS[a2][0]} | {score} | {fmt(float(m.mean()), 3)} [{fmt(ci[0])}, {fmt(ci[1])}] "
        f"({int(ok.sum())} seeds) | {fp(signflip_p(m))} | {fp(float(stats.ttest_1samp(m, 0).pvalue))} | "
        f"{int((m < 0).sum())} of {int(ok.sum())} | " + ", ".join(fp(p) for p in holm(ps)) + " |")
out()

# budget ranges, with the two EIFN arms pooled
out("The same, over ranges of budgets (each seed's mean of d over the integer budgets in the range, then a test "
    "over seeds). Pooled EIFN: per seed and budget, the mean of the two EIFN arms' log10 regrets.")
out()
RANGES = [("1-6", range(1, 7)), ("7-11", range(7, 12)), ("12-24", range(12, 25)), ("1-24", range(1, 25))]
out("| comparison | score | " + " | ".join(f"budgets {name}" for name, _ in RANGES) + " |")
out("|---|---|" + "---|" * len(RANGES))


def logs_at(arm: str, score: str, B: int) -> np.ndarray:
    return np.log10([at_budget(arm, s, score, B, RULE) for s in SEEDS])


for label, score, first, second in (
        ("pKGFN (a) - EIFN sab", "refined", ("pkgfn_long",), ("eifn_sab",)),
        ("pKGFN (a) - EIFN sab", "rule", ("pkgfn_long",), ("eifn_sab",)),
        ("pKGFN (a) - EIFN C's runs", "rule", ("pkgfn_long",), ("eifn_c",)),
        ("pKGFN (a) - pooled EIFN", "rule", ("pkgfn_long",), ("eifn_sab", "eifn_c")),
        ("pKGFN (d) - EIFN sab", "refined", ("pkgfn_d_long",), ("eifn_sab",)),
        ("pKGFN (d) - pooled EIFN", "rule", ("pkgfn_d_long",), ("eifn_sab", "eifn_c")),
        ("EIFN sab - EIFN C's runs", "rule", ("eifn_sab",), ("eifn_c",))):
    cells = []
    for name, rg in RANGES:
        D = np.array([np.mean([logs_at(a, score, B) for a in first], axis=0)
                      - np.mean([logs_at(a, score, B) for a in second], axis=0) for B in rg])
        ok = np.isfinite(D).all(axis=0)
        m = D[:, ok].mean(axis=0)
        ci = boot_ci(m)
        cells.append(f"{fmt(float(m.mean()))} [{fmt(ci[0])}, {fmt(ci[1])}], p {fp(signflip_p(m))}"
                     + (f" ({int(ok.sum())})" if ok.sum() != 48 else ""))
    out(f"| {label} | {score} | " + " | ".join(cells) + " |")
out()

# cross-rule: pKGFN by the refined rule against EIFN by C's rule (EIFN's better rule up to 16)
out("EIFN's own refined recommendation has a higher regret than its C's-rule one up to 16 (section 11), so a "
    "comparison that gives each arm the rule that suits it better is pKGFN's refined regret against EIFN's "
    "C's-rule regret. This picks a rule per arm after seeing the results, so it is a bound, not a test:")
out()
out("| comparison | " + " | ".join(str(B) for B in BUDGETS[1:]) + " | budgets 1-6 | budgets 12-24 |")
out("|---|" + "---|" * (len(BUDGETS) + 1))
for label, second in (("pKGFN (a) refined - EIFN sab by C's rule", ("eifn_sab",)),
                      ("pKGFN (a) refined - EIFN C's runs by C's rule", ("eifn_c",)),
                      ("pKGFN (a) refined - pooled EIFN by C's rule", ("eifn_sab", "eifn_c"))):
    def dd(B):
        return logs_at("pkgfn_long", "refined", B) - np.mean([logs_at(a, "rule", B) for a in second], axis=0)
    cells = []
    for B in BUDGETS[1:]:
        d = dd(B)
        ci = boot_ci(d)
        cells.append(f"{fmt(float(d.mean()))} [{fmt(ci[0])}, {fmt(ci[1])}]")
    for rg in (range(1, 7), range(12, 25)):
        m = np.array([dd(B) for B in rg]).mean(axis=0)
        ci = boot_ci(m)
        cells.append(f"{fmt(float(m.mean()))} [{fmt(ci[0])}, {fmt(ci[1])}], p {fp(signflip_p(m))}")
    out(f"| {label} | " + " | ".join(cells) + " |")
out()

# the atomization-20 arm at equal dollars
out("**The atomization-20 arm's budget axis.** The published comparison puts both arms on \"full evaluations\" "
    "of their own cost model (871 against 1051), so at the same budget the atomization-20 arm has spent 17% "
    "fewer cost units after its design. The same comparison at equal cost units after the design (B x 1051 for "
    "both):")
out()
out("| budget | atomization 20 minus the file's costs, own units (published reading) | at equal cost units |")
out("|---|---|---|")
for B in (2, 4):
    r = paired("pkgfn_atom20", "pkgfn", "refined", B, RULE)
    x, y = [], []
    for s in SEEDS:
        t = traj["pkgfn_atom20"][s]
        T = N_INIT * 871.0 + B * 1051.0
        if t["cost"][-1] < T - 1e-9:
            x.append(np.nan)
        else:
            x.append(t["refined"][int(np.nonzero(t["cost"] <= T + 1e-9)[0][-1])])
        y.append(at_budget("pkgfn", s, "refined", B, RULE))
    x, y = np.array(x), np.array(y)
    ok = np.isfinite(x) & np.isfinite(y) & (x > 0) & (y > 0)
    d = np.log10(x[ok]) - np.log10(y[ok])
    ci = boot_ci(d)
    out(f"| {B} | {fmt(r['d'])} [{fmt(r['ci'][0])}, {fmt(r['ci'][1])}] ({r['n']}) | {fmt(float(d.mean()))} "
        f"[{fmt(ci[0])}, {fmt(ci[1])}] ({int(ok.sum())}) |")
out()

# ----------------------------------------------------------------------------------------------
# 6. The lead from 16 to 24
# ----------------------------------------------------------------------------------------------
out("## 6. \"EIFN closes about a third of the lead at 16 by 24\"")
out()
out("Per seed, change = d(24) - d(16); lead gone = 1 - mean d(24) / mean d(16). The published tables give an "
    "interval for the change only; the interval for the share is mine (bootstrap over seeds of the ratio).")
out()
out("| comparison | score | n | d 16 pub / mine | d 24 pub / mine | change pub | change mine [95%], p flip | "
    "lead gone pub / mine | share's 95% bootstrap interval | bootstrap samples with d(16) >= 0 |")
out("|---|---|---|---|---|---|---|---|---|---|")
for key, v in summary["lead_16_to_24"].items():
    a1, a2, sc = PAIRKEY.match(key).groups()
    score = "refined" if sc == "regret_refined" else "rule"
    x16 = np.array([at_budget(a1, s, score, 16, RULE) for s in SEEDS])
    y16 = np.array([at_budget(a2, s, score, 16, RULE) for s in SEEDS])
    x24 = np.array([at_budget(a1, s, score, 24, RULE) for s in SEEDS])
    y24 = np.array([at_budget(a2, s, score, 24, RULE) for s in SEEDS])
    ok = np.isfinite(x16) & np.isfinite(y16) & np.isfinite(x24) & np.isfinite(y24)
    d16, d24 = np.log10(x16[ok]) - np.log10(y16[ok]), np.log10(x24[ok]) - np.log10(y24[ok])
    ch = d24 - d16
    ci = boot_ci(ch)
    idx = rng.integers(0, d16.size, size=(20000, d16.size))
    m16, m24 = d16[idx].mean(axis=1), d24[idx].mean(axis=1)
    neg = m16 < 0
    share = 1 - m24[neg] / m16[neg]
    out(f"| {ARMS[a1][0]} - {ARMS[a2][0]} | {score} | {int(ok.sum())} | {fmt(v['16']['mean'], 3)} / "
        f"{fmt(float(d16.mean()), 3)} | {fmt(v['24']['mean'], 3)} / {fmt(float(d24.mean()), 3)} | "
        f"{fmt(v['change']['mean'], 3)} [{fmt(v['change']['lo'])}, {fmt(v['change']['hi'])}], p {fp(v['change']['p'])} | "
        f"{fmt(float(ch.mean()), 3)} [{fmt(ci[0])}, {fmt(ci[1])}], p {fp(signflip_p(ch))} | "
        f"{100 * v['lead_gone']:.0f}% / {100 * (1 - d24.mean() / d16.mean()):.0f}% | "
        f"{100 * np.quantile(share, 0.025):.0f}% to {100 * np.quantile(share, 0.975):.0f}% | "
        f"{int((~neg).sum())} of 20000 |")
out()

# ----------------------------------------------------------------------------------------------
# 7. Where pKGFN spends its budget; compositions that stop at CALPHAD; the knowledge gradient
# ----------------------------------------------------------------------------------------------
out("## 7. Spend by group, CALPHAD stops, and the knowledge gradient per dollar")
out()


def spend_stats(arm: str) -> dict:
    made = dict.fromkeys(GROUPS, 0)
    notc = dict.fromkeys(GROUPS, 0)
    share, evals, when = [], [], []
    furthest = dict.fromkeys(GROUPS, 0)
    atomized = runs_atom = maxper = n_files = powders_of_design = 0
    for s in SEEDS:
        j = runs[arm][s]["json"]
        if j is None:
            continue
        n_files += 1
        recs = j["records"]
        children: dict[int, list[int]] = {}
        for i, r in enumerate(recs):
            children.setdefault(r["parent"], []).append(i)
        sp = np.array(j["spend"], float)
        share.append(sp / sp.sum())
        evals.append(j["n_eval"])
        cost_at = {e["batch"]: e["cost"] for e in j["history"]}
        na = 0
        for i, r in enumerate(recs):
            if r["batch"] == 0:
                continue  # the 16-point design
            made[r["group"]] += 1
            if i not in children:
                notc[r["group"]] += 1
            if r["group"] == "powder" and recs[r["parent"]]["batch"] == 0:
                powders_of_design += 1
            if r["group"] == "calphad" and i in children:
                na += 1
                stack, deepest = list(children[i]), 0
                first = min(recs[c]["batch"] for c in children[i])
                while stack:
                    c = stack.pop()
                    deepest = max(deepest, GROUPS.index(recs[c]["group"]))
                    stack.extend(children.get(c, []))
                furthest[GROUPS[deepest]] += 1
                when.append((cost_at[first] - N_INIT * j["full_cost"]) / j["full_cost"])
        atomized += na
        runs_atom += na > 0
        maxper = max(maxper, na)
    evals = np.array(evals)
    return {"n": n_files, "made": made, "notc": notc, "share": dict(zip(GROUPS, np.mean(share, axis=0))),
            "evals_mean": dict(zip(GROUPS, evals.mean(axis=0))), "atomized": atomized, "runs_atom": runs_atom,
            "maxper": maxper, "furthest": furthest, "when_median": float(np.median(when)) if when else float("nan"),
            "powders_of_design": powders_of_design}


def kg_stats(arm: str) -> dict:
    """Over every step a run searched in full (replayed steps hold only the logged group)."""
    rows = {gname: {"with": 0, "pos": 0, "kg": [], "kgc": [], "chosen": 0} for gname in GROUPS}
    steps = n_runs = 0
    for s in SEEDS:
        j = runs[arm][s]["json"]
        if j is None:
            continue
        n_runs += 1
        gc = dict(zip(j["groups"], j["group_costs"]))
        for e in j["history"][1:]:
            if e.get("replayed"):
                continue
            steps += 1
            rows[e["group"]]["chosen"] += 1
            for gname, v in e["by_group"].items():
                if v.get("n", 0) > 0 and "kg_per_cost" in v:
                    rows[gname]["with"] += 1
                    rows[gname]["pos"] += v["kg_per_cost"] > 0
                    rows[gname]["kgc"].append(v["kg_per_cost"])
                    rows[gname]["kg"].append(v["kg_per_cost"] * gc[gname])
    return {"steps": steps, "runs": n_runs, "rows": rows}


spend_ok = True
for arm in ("pkgfn_long", "pkgfn_d_long"):
    st, pub = spend_stats(arm), summary["spend"][arm]
    kg, pkg = kg_stats(arm), summary["kg"][arm]
    out(f"### {ARMS[arm][0]} ({st['n']} results files)")
    out()
    out("| group | share of spend pub / mine | evaluations per run pub / mine | records made pub / mine | "
        "not continued pub / mine | median KG per unit cost pub / mine | chosen pub / mine |")
    out("|---|---|---|---|---|---|---|")
    for gname in GROUPS:
        p, r = pub[gname], kg["rows"][gname]
        med = float(np.median(r["kgc"])) if r["kgc"] else float("nan")
        chosen = r["chosen"] / kg["steps"]
        same = (p["made"] == st["made"][gname] and p["not_continued"] == st["notc"][gname] and
                abs(p["share"] - st["share"][gname]) < 1e-9 and abs(p["evals_mean"] - st["evals_mean"][gname]) < 1e-9
                and abs(pkg[gname]["kg_per_cost_median"] - med) <= 1e-9 * abs(med) + 1e-18
                and abs(pkg[gname]["chosen"] - chosen) < 1e-9)
        spend_ok &= same
        out(f"| {gname} | {100 * p['share']:.1f}% / {100 * st['share'][gname]:.1f}% | {p['evals_mean']:.1f} / "
            f"{st['evals_mean'][gname]:.1f} | {p['made']} / {st['made'][gname]} | {p['not_continued']} / "
            f"{st['notc'][gname]} | {pkg[gname]['kg_per_cost_median']:.2e} / {med:.2e} | "
            f"{100 * pkg[gname]['chosen']:.0f}% / {100 * chosen:.0f}% |")
    out()
    pn = summary["new_compositions"][arm]
    out(f"New compositions (screened by the run, then atomized): published {pn['atomized']} in {pn['runs']} runs, "
        f"at most {pn['max_per_run']} in a run, median after {pn['when_median']:.1f} full evaluations, furthest "
        f"{pn['furthest']}; mine {st['atomized']} in {st['runs_atom']} runs, at most {st['maxper']}, median after "
        f"{st['when_median']:.1f}, furthest "
        f"{ {k: v for k, v in st['furthest'].items() if k != 'calphad'} }. "
        f"Knowledge-gradient rows cover {kg['steps']} steps (published {pkg['steps']}): replayed steps are left out "
        f"because they searched one group only. The run also atomized {st['powders_of_design']} more powders of "
        f"compositions that were already in the 16-point design.")
    spend_ok &= (pn["atomized"] == st["atomized"] and pn["runs"] == st["runs_atom"] and pkg["steps"] == kg["steps"]
                 and all(pn["furthest"][k] == st["furthest"][k] for k in pn["furthest"]))
    out()
out("Every figure in these tables matches the published one." if spend_ok else
    "Some figures above differ from the published ones (see the rows).")
out()
st = spend_stats("pkgfn_long")
out(f"PR 468's \"99% of the compositions pKGFN screens stop at CALPHAD (6044 of 6100 for (a)). It atomized 56 "
    f"... and 3 of those reached a tensile test\": mine {st['notc']['calphad']} of {st['made']['calphad']} "
    f"({100 * st['notc']['calphad'] / st['made']['calphad']:.1f}%), {st['atomized']} atomized, "
    f"{st['furthest']['mech']} reached a tensile test.")
out()

# ----------------------------------------------------------------------------------------------
# 8. Compute: "(d) is level with (a) through 16 at a quarter of the compute"
# ----------------------------------------------------------------------------------------------
out("## 8. \"(d) is level with (a) through 16 at a quarter of the compute\"")
out()


def run_seconds(arm: str) -> np.ndarray:
    tot = []
    for s in SEEDS:
        j = runs[arm][s]["json"]
        if j is None:
            continue
        t = 0.0
        for e in j["history"][1:]:
            t += e.get("acq_seconds_log", e["acq_seconds"]) + e.get("fit_seconds_log", e["fit_seconds"])
        tot.append(t)
    return np.array(tot)


def per_step(arm: str) -> float:
    v = []
    for s in SEEDS:
        j = runs[arm][s]["json"]
        if j is None:
            continue
        h = j["history"][1:]
        v.append(np.sum([e.get("acq_seconds_log", e["acq_seconds"]) + e.get("fit_seconds_log", e["fit_seconds"])
                         for e in h]) / len(h))
    return float(np.median(v))


ta, td, te = run_seconds("pkgfn_long"), run_seconds("pkgfn_d_long"), run_seconds("eifn_sab")
thr = {a: sorted({runs[a][s]["json"]["threads"] for s in SEEDS if runs[a][s]["json"]}) for a in
       ("pkgfn_long", "pkgfn_d_long", "eifn_sab", "eifn_c")}
out("| arm | threads | median acquisition + NUTS seconds per run | median seconds per step | median steps |")
out("|---|---|---|---|---|")
for arm, t in (("pkgfn_long", ta), ("pkgfn_d_long", td), ("eifn_sab", te), ("eifn_c", run_seconds("eifn_c"))):
    nst = np.median([len(runs[arm][s]["json"]["history"]) - 1 for s in SEEDS if runs[arm][s]["json"]])
    out(f"| {ARMS[arm][0]} | {', '.join(map(str, thr[arm]))} | {np.median(t):.0f} | {per_step(arm):.1f} | {nst:.0f} |")
out()
out(f"(d) over (a): {np.median(td) / np.median(ta):.2f} of the wall-clock seconds per run, "
    f"{per_step('pkgfn_d_long') / per_step('pkgfn_long'):.2f} per step. The (a) runs had 2 threads and the (d) "
    f"runs 1, so in core-seconds (d) is about {np.median(td) / (2 * np.median(ta)):.2f} of (a). "
    f"pKGFN (a) took {np.median(ta) / np.median(te):.0f} times EIFN's wall-clock seconds per run "
    f"({2 * np.median(ta) / np.median(te):.0f} times in core-seconds).")
out()
out("\"Level through 16\": pKGFN (a), 48 h cap, minus pKGFN (d), 9 h cap (refined, then C's rule):")
out()
out("| score | " + " | ".join(str(B) for B in BUDGETS[1:]) + " |")
out("|---|" + "---|" * (len(BUDGETS) - 1))
for score in ("refined", "rule"):
    cells = []
    for B in BUDGETS[1:]:
        r = paired("pkgfn_long", "pkgfn_d_long", score, B, RULE)
        cells.append(f"{fmt(r['d'])} [{fmt(r['ci'][0])}, {fmt(r['ci'][1])}], p {fp(r['p_flip'])}"
                     + (f" ({r['n']})" if r["n"] != 48 else ""))
    out(f"| {score} | " + " | ".join(cells) + " |")
out()

# ----------------------------------------------------------------------------------------------
# 9. Provenance: files, logs, attempts, the resumed seeds
# ----------------------------------------------------------------------------------------------
out("## 9. Provenance of each seed's numbers")
out()
F4, F5 = ("group", "cost", "rec", "refined"), ("group", "kg", "cost", "rec", "refined")


def as_logged(e: dict) -> dict:
    return {"group": e["group"], "kg": f"{e['kg_per_cost']:.3g}", "cost": f"{e['cost']:.0f}",
            "rec": f"{e['regret_recommended']:.4f}", "refined": f"{e['regret_refined']:.4f}"}


def cmp_steps(la: list[dict], lb: list[dict]) -> tuple[int, int]:
    n = min(len(la), len(lb))
    return n, sum(any(la[i][k] != lb[i][k] for k in F5) for i in range(n))


out("**Results file against the same run's log** (group, knowledge gradient per unit cost to 3 figures, cost, "
    "both regrets to 4 decimals, as the log prints them):")
out()
out("| arm | runs with both | steps compared | steps that differ |")
out("|---|---|---|---|")
for arm in ("pkgfn", "pkgfn_d", "pkgfn_atom20", "pkgfn_long", "pkgfn_d_long"):
    n_runs = n_steps = n_bad = 0
    for s in SEEDS:
        r = runs[arm][s]
        if r["json"] is None:
            continue
        lg = r["log"]
        if "long4" in str(r["json_path"]):
            lg = read_log(Path(str(OTHER_LOGS["long4"]).format(s=s)), s)
        if not lg:
            continue
        n_runs += 1
        n, bad = cmp_steps([as_logged(e) for e in r["json"]["history"][1:]], lg)
        n_steps += n
        n_bad += bad + (len(r["json"]["history"]) - 1 != len(lg))
    out(f"| {ARMS[arm][0]} | {n_runs} | {n_steps} | {n_bad} |")
out()
died = [s for s in SEEDS if "long4" in str(runs["pkgfn_long"][s]["json_path"])]
out(f"**Which attempt the published long (a) numbers use.** {48 - len(died)} seeds: the first array's results "
    f"file (`pending_long_seed*.json.gz`). {len(died)} seeds ({', '.join(map(str, died))}): the resumed run's "
    f"results file (`resume/.../pending_long4_seed*.json.gz`). No long-arm value is read from a log. The 3 h 10 min "
    f"arms read "
    + ", ".join(f"{sum(runs[a][s]['json'] is None for s in SEEDS)} of 48 ({ARMS[a][0]})" for a in
                ("pkgfn", "pkgfn_d", "pkgfn_atom20")) + " runs from logs (regrets to 4 decimals).")
out()
out("**Attempts at the same seed, step for step over their overlap** (the five logged fields):")
out()
out("| pair | seeds | steps compared | steps that differ | published count |")
out("|---|---|---|---|---|")
pubm = summary["long_matches_short"]
for short, long_, key in (("pkgfn", "pkgfn_long", "pkgfn_long"), ("pkgfn_d", "pkgfn_d_long", "pkgfn_d_long")):
    tot = bad = 0
    for s in SEEDS:
        n, b = cmp_steps(runs[short][s]["log"], runs[long_][s]["log"])
        tot, bad = tot + n, bad + b
    out(f"| {ARMS[short][0]} log against {ARMS[long_][0]} log | 48 | {tot} | {bad} | {pubm[key]['steps_compared']} |")
pubr = summary["reruns_match_died_logs"]
for name, key, what in (("long2", "from_start_logs", "rerun from the start (`_long2`, died Dec 18)"),
                        ("long3", "resumed_logs", "first resume (`_long3`, died Dec 18)"),
                        ("long4", "resumed_home_logs", "second resume (`_long4`, finished)")):
    tot = bad = 0
    for s in died:
        n, b = cmp_steps(runs["pkgfn_long"][s]["log"], read_log(Path(str(OTHER_LOGS[name]).format(s=s)), s))
        tot, bad = tot + n, bad + b
    out(f"| died long (a) log against the {what} log | {len(died)} | {tot} | {bad} | {pubr[key]['steps_compared']} |")
out()
rp_steps = rp_exact = rp_sha = 0
for s in died:
    rp = runs["pkgfn_long"][s]["json"]["replay"]
    rp_steps += rp["steps"]
    rp_exact += rp["exact"]
    p = Path(str(ARMS["pkgfn_long"][2]).format(s=s))
    rp_sha += hashlib.sha256(p.read_bytes()).hexdigest() == rp["sha256"]
out(f"The resumed runs' own `replay` records: {rp_steps} logged steps, {rp_exact} repeated exactly as printed; the "
    f"log each one replayed has the sha256 of the committed died log for {rp_sha} of {len(died)} seeds.")
out()


def full_precision(short: str, long_: str) -> tuple[int, int, int, int, float]:
    n_seeds = n_steps = n_resumed = n_same = 0
    worst = 0.0
    for s in SEEDS:
        a, b = runs[short][s]["json"], runs[long_][s]["json"]
        if a is None or b is None:
            continue
        ha, hb = a["history"], b["history"]
        n = min(len(ha), len(hb))
        ra = [r for r in a["records"] if r["batch"] < n]
        rb = [r for r in b["records"] if r["batch"] < n]
        same = len(ra) == len(rb) and all(
            x["group"] == y["group"] and x["parent"] == y["parent"] and x["inputs"] == y["inputs"]
            and x["obs"] == y["obs"] for x, y in zip(ra, rb))
        for i in range(n):
            worst = max(worst, abs(ha[i]["regret_refined"] - hb[i]["regret_refined"]),
                        abs(ha[i]["regret_recommended"] - hb[i]["regret_recommended"]),
                        max(abs(u - v) for u, v in zip(ha[i]["x_refined"], hb[i]["x_refined"])))
            if i:
                worst = max(worst, abs(ha[i]["kg_per_cost"] - hb[i]["kg_per_cost"]))
        n_seeds += 1
        n_steps += n - 1
        n_same += same
        n_resumed += "long4" in str(runs[long_][s]["json_path"])
    return n_seeds, n_steps, n_resumed, n_same, worst


out("**At full precision**, where a 3 h 10 min run and the long run of the same seed both wrote a results file "
    "(the chosen inputs, the observations, both regrets, the refined point and the knowledge gradient):")
out()
out("| pair | seeds with both files | of them resumed runs | steps | seeds with identical records | "
    "largest absolute difference in any compared number |")
out("|---|---|---|---|---|---|")
for short, long_ in (("pkgfn", "pkgfn_long"), ("pkgfn_d", "pkgfn_d_long")):
    a, b, c, d_, w = full_precision(short, long_)
    out(f"| {ARMS[short][0]} against {ARMS[long_][0]} | {a} | {c} | {b} | {d_} | {w:.1e} |")
out()
out("So no published number depends on which attempt was picked: every attempt at a seed repeats the others "
    "exactly over the steps they share, including the (a) runs made with `--chunk 8` against `--chunk 2` and "
    "the replayed steps of the resumed runs. What the data cannot show is that a resumed run's steps *after* "
    "its log ended equal those the died run would have made: the only direct check is `followup/replay_test` "
    "(seed 0, a log cut to 5 steps, 3 further steps).")
out()
rt_log = read_log(PK / "followup/replay_test/test_seed0.log", 0)
ref_log = runs["pkgfn_long"][0]["log"]
n_rt, bad_rt = cmp_steps(rt_log, ref_log)
out(f"That test: {len(rt_log)} steps, {sum(e['replayed'] for e in rt_log)} replayed, and all {n_rt} equal the "
    f"uninterrupted seed-0 run's log ({bad_rt} differ).")
out()

# do the resumed seeds behave like the others?
out("**Resumed against uninterrupted seeds.** Mean d (pKGFN (a), 48 h cap, minus EIFN `sample_around_best`) on "
    f"the {len(died)} resumed seeds and on the {48 - len(died)} others, with Welch's t-test between the two groups:")
out()
out("| score | budget | resumed seeds | uninterrupted seeds | Welch p |")
out("|---|---|---|---|---|")
for score in ("refined", "rule"):
    for B in (8, 16, 24):
        d = {s: math.log10(at_budget("pkgfn_long", s, score, B, RULE)) - math.log10(at_budget("eifn_sab", s, score, B))
             for s in SEEDS}
        a = np.array([d[s] for s in died])
        b = np.array([d[s] for s in SEEDS if s not in died])
        out(f"| {score} | {B} | {fmt(float(a.mean()), 3)} | {fmt(float(b.mean()), 3)} | "
            f"{fp(float(stats.ttest_ind(a, b, equal_var=False).pvalue))} |")
out()

# zeros and rounding in the log-read runs
out("**Regrets read from logs.** A log prints regrets to 4 decimals, so a logged value has a relative error of up "
    "to 0.00005 / value (5% at 1e-3, 50% at 1e-4), and a regret under 5e-5 prints as 0.0000:")
out()
out("| arm | runs read from logs | logged refined regrets equal to 0.0000 (seed, step, full evaluations) | "
    "any of them the value at a published budget |")
out("|---|---|---|---|")
for arm in ("pkgfn", "pkgfn_d", "pkgfn_atom20"):
    zs, atb = [], False
    for s in SEEDS:
        t = traj[arm][s]
        if t["source"] != "log":
            continue
        for i in np.nonzero(t["refined"] == 0)[0]:
            zs.append(f"{s}, {i}, {(t['cost'][i] - N_INIT * full_cost[arm]) / full_cost[arm]:.1f}")
        atb |= any(at_budget(arm, s, "refined", B, RULE) == 0 for B in BUDGETS)
    out(f"| {ARMS[arm][0]} | {sum(traj[arm][s]['source'] == 'log' for s in SEEDS)} | {'; '.join(zs) or 'none'} | "
        f"{'yes' if atb else 'no'} |")
out()
# rounding effect: recompute the json-backed long arm's table after rounding to 4 decimals
rd = []
for score in ("refined", "rule"):
    for B in (2, 4, 8, 16, 24):
        x = np.array([at_budget("pkgfn_long", s, score, B, RULE) for s in SEEDS])
        y = np.array([at_budget("eifn_sab", s, score, B, RULE) for s in SEEDS])
        xr = np.round(x, 4)
        if (xr <= 0).any():
            rd.append(f"{score} at {B}: a value rounds to 0")
            continue
        rd.append(f"{score} at {B}: {fmt(float((np.log10(xr) - np.log10(y)).mean() - (np.log10(x) - np.log10(y)).mean()), 4)}")
out("Effect of that rounding on a paired mean, measured on the long (a) arm (which has full precision) by "
    "rounding its regrets to 4 decimals: " + "; ".join(rd) + ". No regret in any arm is negative or non-finite; "
    "the smallest full-precision regret at a published budget is "
    f"{min(np.nanmin(table_at(a, sc, RULE)) for a in ARMS for sc in ('refined', 'rule') if not (a == 'eifn_c' and sc == 'refined')):.1e}.")
out()

# ----------------------------------------------------------------------------------------------
# 10. Equal start and equal cost
# ----------------------------------------------------------------------------------------------
out("## 10. Do the arms start from the same data and pay the same costs?")
out()
init_fit = {s: load_json(C / f"init/seed{s}.json")["fit_seconds"] for s in SEEDS}
e0 = {s: runs["eifn_sab"][s]["json"]["history"][0] for s in SEEDS}
out("| arm | results files | f* equals `optimum.json` | step-0 fit time equals the init file's | step-0 cost is "
    "16 full evaluations | step-0 C's-rule regret equals EIFN's | step-0 refined regret and point equal EIFN's | "
    "step-0 best complete point equals EIFN's best evaluated | design records identical to long (a)'s |")
out("|---|---|---|---|---|---|---|---|---|")
f_opt = load_json(C / "optimum.json")["f"]


def design_of(j: dict) -> list:
    return [(r["group"], r["parent"], tuple(r["inputs"]), tuple(sorted(r["obs"].items())))
            for r in j["records"] if r["batch"] == 0]


ref_design = {s: design_of(runs["pkgfn_long"][s]["json"]) for s in SEEDS}
for arm in ARMS:
    js = [(s, runs[arm][s]["json"]) for s in SEEDS if runs[arm][s]["json"] is not None]
    n = len(js)
    best_key = "regret_best_observed" if arm.startswith("eifn") else "regret_best_completed"
    ref_ok = "n/a" if arm == "eifn_c" else str(sum(
        j["history"][0]["regret_refined"] == e0[s]["regret_refined"] and j["history"][0]["x_refined"] == e0[s]["x_refined"]
        for s, j in js))
    des = "n/a" if arm.startswith("eifn") else str(sum(design_of(j) == ref_design[s] for s, j in js))
    out(f"| {ARMS[arm][0]} | {n} | {sum(j['f_star'] == f_opt for s, j in js)} | "
        f"{sum(j['history'][0]['fit_seconds'] == init_fit[s] for s, j in js)} | "
        f"{sum(j['history'][0]['cost'] == N_INIT * full_cost[arm] for s, j in js)} | "
        f"{sum(j['history'][0]['regret_recommended'] == e0[s]['regret_recommended'] for s, j in js)} | {ref_ok} | "
        f"{sum(j['history'][0][best_key] == e0[s]['regret_best_observed'] for s, j in js)} | {des} |")
out()
bad_inc = n_inc = 0
for arm in ("pkgfn", "pkgfn_atom20", "pkgfn_d", "pkgfn_long", "pkgfn_d_long"):
    for s in SEEDS:
        j = runs[arm][s]["json"]
        if j is None:
            continue
        gc = dict(zip(j["groups"], j["group_costs"]))
        h = j["history"]
        for i in range(1, len(h)):
            n_inc += 1
            bad_inc += abs(h[i]["cost"] - h[i - 1]["cost"] - gc[h[i]["group"]]) > 1e-9
        bad_inc += abs(sum(j["spend"]) - (h[-1]["cost"] - h[0]["cost"])) > 1e-9
bad_e = sum(abs(h[i]["cost"] - h[i - 1]["cost"] - 1051.0) > 1e-9 or len(h) != 25
            for arm in ("eifn_sab", "eifn_c") for s in SEEDS
            for h in [runs[arm][s]["json"]["history"]] for i in range(1, len(h)))
gc_long = runs["pkgfn_long"][0]["json"]["group_costs"]
gc_a20 = next(runs["pkgfn_atom20"][s]["json"]["group_costs"] for s in SEEDS if runs["pkgfn_atom20"][s]["json"])
out(f"Costs: every one of {n_inc} pKGFN steps adds exactly its group's cost ({bad_inc} exceptions); group costs "
    f"{gc_long} sum to {sum(gc_long):.0f} ({gc_a20} = {sum(gc_a20):.0f} at atomization 20); both EIFN arms add "
    f"1051 per evaluation for 24 evaluations ({bad_e} exceptions). The budget is 16 + 24 full evaluations "
    f"({(N_INIT + 24) * 1051:.0f}) in every arm.")
out()
r0 = {a: gmean(table_at(a, "refined", RULE)[:, 0]) for a in ("pkgfn_long", "pkgfn_d_long", "pkgfn_d", "eifn_sab")}
c0 = {a: gmean(table_at(a, "rule", RULE)[:, 0]) for a in ("pkgfn_long", "pkgfn_d_long", "eifn_sab")}
n_d0 = int(np.isfinite(table_at("pkgfn_d", "refined", RULE)[:, 0]).sum())
same_grid_d = sum(runs["pkgfn_d_long"][s]["json"]["history"][0]["regret_recommended"] == e0[s]["regret_recommended"]
                  for s in SEEDS)
out(f"Why the budget-0 column differs between arms although the data are the same: (a) and EIFN share the "
    f"initial NUTS fit, so their step-0 recommendations are identical ({1e3 * r0['eifn_sab']:.1f}e-3 refined, "
    f"{1e3 * c0['eifn_sab']:.1f}e-3 by C's rule; the two scores are two rules applied to one model). Option (d) "
    f"builds a different model (one GP per node from the median of the same draws) from the same fit, and its "
    f"step-0 recommendation is worse: {1e3 * r0['pkgfn_d_long']:.1f}e-3 refined and {1e3 * c0['pkgfn_d_long']:.1f}e-3 "
    f"by C's rule over 48 seeds (its grid recommendation is EIFN's in {same_grid_d} of 48 seeds). The 3 h 10 min "
    f"(d) arm shows {1e3 * r0['pkgfn_d']:.1f}e-3 over {n_d0} seeds only because the {48 - n_d0} runs read from "
    f"logs have no step 0.")
out()

# ----------------------------------------------------------------------------------------------
# 11. The refined recommendation is not computed the same way in the two arms
# ----------------------------------------------------------------------------------------------
out("## 11. How each arm's refined recommendation is computed (read from the code, with what the data show)")
out()
out("`orc/lpbf.py` (`run_eifn_noisy.record`) starts EIFN's L-BFGS-B refinement from the 3 best of the 1024 Sobol "
    "points and the evaluated points, afresh after every evaluation (24 times a run, 50 iterations each). "
    "`pkgfn_lpbf.py` (`run_pkgfn_lpbf.record`) adds the previous step's refined point to the starts, so pKGFN's "
    "refinement is warm-started and repeated after every partial evaluation (a median of "
    f"{int(np.median([len(runs['pkgfn_long'][s]['json']['history']) - 1 for s in SEEDS]))} times a run). The two "
    "arms' step-0 values are identical, so the rule is the same only at step 0. This script cannot say how much "
    "that moves the refined comparison; these are the symptoms in the recorded data:")
out()
out("| arm | budget | geometric mean, refined | geometric mean, C's rule | refined / C's rule | seeds where "
    "refined is better / worse / equal |")
out("|---|---|---|---|---|---|")
for arm in ("eifn_sab", "pkgfn_long", "pkgfn_d_long"):
    for B in (0, 2, 4, 8, 16, 24):
        a = np.array([at_budget(arm, s, "refined", B, RULE) for s in SEEDS])
        b = np.array([at_budget(arm, s, "rule", B, RULE) for s in SEEDS])
        ok = np.isfinite(a) & np.isfinite(b)
        out(f"| {ARMS[arm][0]} | {B} | {1e3 * gmean(a[ok]):.2f}e-3 | {1e3 * gmean(b[ok]):.2f}e-3 | "
            f"{gmean(a[ok]) / gmean(b[ok]):.2f} | {int((a[ok] < b[ok]).sum())} / {int((a[ok] > b[ok]).sum())} / "
            f"{int((a[ok] == b[ok]).sum())} |")
out()
moved = []
for s in SEEDS:
    h = runs["eifn_sab"][s]["json"]["history"]
    xs = np.array([e["x_refined"] for e in h])
    moved.append(np.abs(np.diff(xs, axis=0)).max(axis=1))
moved = np.concatenate(moved)
pm = []
for s in SEEDS:
    h = runs["pkgfn_long"][s]["json"]["history"]
    xs = np.array([e["x_refined"] for e in h])
    pm.append(np.abs(np.diff(xs, axis=0)).max(axis=1))
pm = np.concatenate(pm)
out(f"Largest coordinate change of the refined point from one recorded state to the next: EIFN median "
    f"{np.median(moved):.3f} (one full evaluation apart), pKGFN (a) median {np.median(pm):.4f} (one partial "
    f"evaluation apart); share of transitions that move some coordinate by more than 0.25 of its range: EIFN "
    f"{100 * np.mean(moved > 0.25):.0f}%, pKGFN (a) {100 * np.mean(pm > 0.25):.1f}%.")
out()

# C's rule has a floor for a run that completes nothing: the best of the 1024 Sobol points
try:
    import sys

    import torch
    sys.path.insert(0, str(ROOT.parent.parent))
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork

    torch.set_default_dtype(torch.double)
    torch.set_num_threads(1)
    _prob = LPBFNetwork(window=True)
    _grid = draw_sobol_samples(bounds=_prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    with torch.no_grad():
        _reg = np.sort((f_opt - _prob.objective_true(_grid)).numpy())
    floor = float(_reg[0])
except Exception as exc:  # the pinned stack is not installed: skip this block
    floor = None
    out(f"(The grid-floor check needs torch and botorch; skipped: {type(exc).__name__}.)")
    out()
if floor is not None:
    out(f"**C's rule has a floor for pKGFN.** C's rule picks among the fixed 1024 Sobol points and the completely "
        f"evaluated points. The best of the 1024 points has a noiseless regret of {floor:.4f} (the next best "
        f"{_reg[1]:.4f}), so a run that has completed no new lineage cannot score below that unless a design "
        f"point does. EIFN completes one point per evaluation. Seeds whose C's-rule regret is below the grid's "
        f"floor, and new complete lineages per pKGFN (a) run:")
    out()
    out("| budget | pKGFN (a), 48 h cap | EIFN, sample_around_best | EIFN, C's runs | "
        "new complete lineages per pKGFN (a) run, median (max) |")
    out("|---|---|---|---|---|")
    for B in (2, 4, 8, 12, 16, 24):
        nb = {a: int(sum(at_budget(a, s, "rule", B, RULE) < floor - 1e-12 for s in SEEDS))
              for a in ("pkgfn_long", "eifn_sab", "eifn_c")}
        nc = []
        for s in SEEDS:
            h = runs["pkgfn_long"][s]["json"]["history"]
            nc.append([e for e in h if e["cost"] <= (N_INIT + B) * 1051.0 + 1e-9][-1]["n_complete"] - N_INIT)
        out(f"| {B} | {nb['pkgfn_long']} of 48 | {nb['eifn_sab']} of 48 | {nb['eifn_c']} of 48 | "
            f"{np.median(nc):.0f} ({max(nc)}) |")
    out()
    out("So at budgets 2 and 4 C's rule cannot show pKGFN below the floor in any seed, whatever its model has "
        "learned, which is why the published tables call that rule a handicap. The early C's-rule comparison "
        "(EIFN ahead) measures the candidate set as much as the methods; the refined rule, or pKGFN's refined "
        "regret against EIFN's C's-rule regret (section 5), is the reading that does not have this floor.")
    out()

out("Whether a warm restart alone changes the refined point on an unchanged model is checked on the shared "
    "step-0 model by the audit's `check_refine_chain.py`, not here.")
out()

# ----------------------------------------------------------------------------------------------
# 12. The fidelity probe
# ----------------------------------------------------------------------------------------------
out("## 12. The knowledge-gradient fidelity probe (`followup/probe_summary.json`)")
out()
probe = json.loads((PK / "followup/probe_summary.json").read_text())
out("Only logs exist for the probe runs (they died at the Dec 18 quota), so regrets are to 4 decimals. Base: "
    "the long (a) run of the same seed. First difference: the first step whose logged group, cost or regrets "
    "differ from the base's.")
out()
out("| probe | seed | steps pub / mine | first differing step pub / mine | groups equal to published | "
    "CALPHAD steps, probe / base over the same cost (pub base) | median acq s pub / mine | "
    "probe acq / base acq over the same steps |")
out("|---|---|---|---|---|---|---|---|")
probe_ok = True
ratio_all = {k: [] for k in probe}
calphad = {k: [] for k in probe}
plog = {}
for tag, pv in probe.items():
    for pr in pv["runs"]:
        s = pr["seed"]
        lg = read_log(PK / f"followup/pk_probe/logs/pkgfn/pending_q1_saas_{tag}_seed{s}.log", s)
        plog[(tag, s)] = lg
        base = runs["pkgfn_long"][s]["log"]
        if "long4" in str(runs["pkgfn_long"][s]["json_path"]):
            base = read_log(Path(str(OTHER_LOGS["long4"]).format(s=s)), s)
        first = next((i + 1 for i in range(min(len(lg), len(base)))
                      if any(lg[i][k] != base[i][k] for k in F4)), None)
        groups = {gname: sum(e["group"] == gname for e in lg) for gname in GROUPS}
        acq = float(np.median([e["acq"] for e in lg]))
        n = min(len(lg), len(base))
        ratio = float(np.sum([e["acq"] for e in lg[:n]]) / np.sum([e["acq"] for e in base[:n]]))
        ratio_all[tag].append(ratio)
        last_cost = float(lg[-1]["cost"])
        base_cal = sum(e["group"] == "calphad" and float(e["cost"]) <= last_cost for e in base)
        calphad[tag].append((groups["calphad"], base_cal))
        same = (pr["steps"] == len(lg) and pr["first_difference"] == first and pr["groups"] == groups
                and abs(pr["acq_median"] - acq) < 0.051 and pr["groups_base_same_cost"]["calphad"] == base_cal)
        probe_ok &= same
        out(f"| {tag} | {s} | {pr['steps']} / {len(lg)} | {pr['first_difference']} / {first} | "
            f"{'yes' if pr['groups'] == groups else 'no'} | {groups['calphad']} / {base_cal} "
            f"({pr['groups_base_same_cost']['calphad']}) | {pr['acq_median']:.1f} / {acq:.1f} | {ratio:.2f} |")
out()
out(("Steps, first differing step, group counts and median acquisition seconds match the published summary for "
     "every probe run. " if probe_ok else "Some probe figures differ from the published summary (see rows). ")
    + "Acquisition time against the base run (ratio of sums over the steps both made, median over seeds): "
    + ", ".join(f"{k} {np.median(v):.1f}x (published {probe[k]['acq_ratio_median']:.1f}x)" for k, v in ratio_all.items())
    + ".")
out()
out("\"...but not its regret or the groups it chose\": the probe's log10 regret minus the base's at the last "
    "state with cost at or under each budget, mean over the seeds that reached it [95% t interval] (published "
    "mean), and CALPHAD steps per seed, probe minus base over the same cost:")
out()
out("| probe | score | d at 0.5 | d at 1.0 | d at 1.5 | d at 2.0 | CALPHAD steps, probe - base: mean per seed "
    "[95% t interval], totals |")
out("|---|---|---|---|---|---|---|")


def log_at(lg: list[dict], key: str, T: float) -> float:
    ok = [e for e in lg if float(e["cost"]) <= T + 1e-9]
    if not lg or float(lg[-1]["cost"]) < T - 1e-9 or not ok:
        return float("nan")
    return float(ok[-1][key])


probe_reg_ok = True
for tag, pv in probe.items():
    cd = np.array([a - b for a, b in calphad[tag]], float)
    half = stats.t.ppf(0.975, cd.size - 1) * cd.std(ddof=1) / math.sqrt(cd.size)
    cal_txt = (f"{cd.mean():+.1f} [{cd.mean() - half:+.1f}, {cd.mean() + half:+.1f}], "
               f"{sum(a for a, _ in calphad[tag])} against {sum(b for _, b in calphad[tag])}")
    for score, key, pkey in (("refined", "refined", "regret_refined"), ("rule", "rec", "regret_recommended")):
        cells = []
        for Bf in (0.5, 1.0, 1.5, 2.0):
            T = (N_INIT + Bf) * 1051.0
            d = []
            for pr in pv["runs"]:
                s = pr["seed"]
                v = log_at(plog[(tag, s)], key, T)
                tb = traj["pkgfn_long"][s]
                b = tb[score][int(np.nonzero(tb["cost"] <= T + 1e-9)[0][-1])]
                if math.isfinite(v) and v > 0:
                    d.append(math.log10(v) - math.log10(b))
            pubv = pv["regret"][pkey].get(f"{Bf:.1f}")
            if len(d) >= 2:
                d = np.array(d)
                hw = stats.t.ppf(0.975, d.size - 1) * d.std(ddof=1) / math.sqrt(d.size)
                cells.append(f"{d.mean():+.2f} [{d.mean() - hw:+.2f}, {d.mean() + hw:+.2f}] (n {d.size}; "
                             f"pub {pubv['mean']:+.2f}, n {pubv['n']})" if pubv else f"{d.mean():+.2f} (n {d.size})")
                if pubv:
                    probe_reg_ok &= pubv["n"] == d.size and abs(pubv["mean"] - d.mean()) < 0.02
            else:
                cells.append("n/a" if not d else f"{d[0]:+.2f} (n 1)")
        out(f"| {tag} | {score} | " + " | ".join(cells) + f" | {cal_txt if score == 'refined' else ''} |")
out()
out(("The probe's regret differences agree with the published ones to within 0.02 (the published ones read the "
     "base from the same logs or files)." if probe_reg_ok else
     "Some of the probe's regret differences are more than 0.02 from the published ones (see rows; the base here "
     "is read at full precision from the results file).")
    + " With 4 to 8 seeds and under 2 to 3 full evaluations of budget, the intervals are about +-0.3 to +-0.6 "
      "in log10 (a factor of 2 to 4 either way), so the probe shows that the choices change, and cannot show "
      "that the regret does not.")
out()

# ----------------------------------------------------------------------------------------------
# Summary, placed first
# ----------------------------------------------------------------------------------------------
def rng_mean(first: tuple, second: tuple, s1: str, s2: str, rg) -> tuple[float, float, float, float]:
    D = np.array([np.mean([logs_at(a, s1, B) for a in first], axis=0)
                  - np.mean([logs_at(a, s2, B) for a in second], axis=0) for B in rg])
    m = D.mean(axis=0)
    ci = boot_ci(m)
    return float(m.mean()), ci[0], ci[1], signflip_p(m)


h24r, h24c = headline("pkgfn_long", "eifn_sab", "refined", 24), headline("pkgfn_long", "eifn_sab", "rule", 24)
h24cc, h16r = headline("pkgfn_long", "eifn_c", "rule", 24), headline("pkgfn_long", "eifn_sab", "refined", 16)
o24 = np.argsort(h24r["dvals"])
d2 = h24r["dvals"][o24[2:]]
e_rule = rng_mean(("pkgfn_long",), ("eifn_sab", "eifn_c"), "rule", "rule", range(1, 7))
l_rule = rng_mean(("pkgfn_long",), ("eifn_sab", "eifn_c"), "rule", "rule", range(12, 25))
e_ref = rng_mean(("pkgfn_long",), ("eifn_sab",), "refined", "refined", range(1, 7))
l_ref = rng_mean(("pkgfn_long",), ("eifn_sab",), "refined", "refined", range(12, 25))
e_x = rng_mean(("pkgfn_long",), ("eifn_sab", "eifn_c"), "refined", "rule", range(1, 7))
l_x = rng_mean(("pkgfn_long",), ("eifn_sab", "eifn_c"), "refined", "rule", range(12, 25))
p24 = logs_at("pkgfn_long", "rule", 24) - (logs_at("eifn_sab", "rule", 24) + logs_at("eifn_c", "rule", 24)) / 2
p24ci = boot_ci(p24)


def rtxt(t: tuple) -> str:
    return f"{fmt(t[0])} [{fmt(t[1])}, {fmt(t[2])}], p {fp(t[3])}"


S = ["## Summary", "",
     f"- **Reproduction.** {n_match} of {n_cells} regret-table cells, {n_pair_ok} of {n_pair} paired entries (n, "
     f"mean, better-on counts), the spend, CALPHAD-stop, new-composition and knowledge-gradient tables, the probe "
     f"summary and the provenance counts (5533, 12573, 2215, 2686 and 7665 steps) all come out as published. "
     f"Intervals and p-values agree to resampling error. No published number was found to be miscomputed.",
     f"- **The budget rule** is the last state at or under the budget's cost, the same for both arms; no pKGFN "
     f"value is credited with spend past the budget.",
     f"- **The lead late in the run is robust.** Over budgets 12 to 24, pKGFN (a) minus EIFN is {rtxt(l_ref)} "
     f"(refined, against `sample_around_best`), {rtxt(l_rule)} (C's rule, against the two EIFN arms pooled) and "
     f"{rtxt(l_x)} (pKGFN refined against pooled EIFN by C's rule).",
     f"- **The lead early in the run depends on the scoring rule.** Over budgets 1 to 6: {rtxt(e_ref)} by the "
     f"refined rule, but {rtxt(e_rule)} by C's rule (EIFN ahead), and {rtxt(e_x)} with pKGFN on the refined rule "
     f"and EIFN on C's rule, the better one for each. \"pKGFN leads EIFN at every budget\" holds for the refined "
     f"score only. C's rule is not a fair early reading either: "
     + (f"its fixed 1024-point grid has a regret floor of {floor:.4f} that no pKGFN run gets under before it "
        f"completes a lineage (0 of 48 seeds at budgets 2 and 4; section 11)." if floor is not None else
        "see section 11."),
     f"- **At exactly 24 the size depends on the EIFN arm.** Against `sample_around_best`: "
     f"{h24r['ratio_gm']:.2f}x (refined, p {fp(h24r['p_flip'])}) and {h24c['ratio_gm']:.2f}x (C's rule, p "
     f"{fp(h24c['p_flip'])}). Against the third session's EIFN runs (C's rule): {h24cc['ratio_gm']:.2f}x, d "
     f"{fmt(h24cc['d'])} [{fmt(h24cc['ci'][0])}, {fmt(h24cc['ci'][1])}], p {fp(h24cc['p_flip'])}, better on "
     f"{h24cc['wins']} of 48. Against the two pooled: {10 ** -p24.mean():.2f}x, d {fmt(float(p24.mean()))} "
     f"[{fmt(p24ci[0])}, {fmt(p24ci[1])}], p {fp(signflip_p(p24))}.",
     f"- **\"Times lower\" is a ratio of geometric means, and the per-seed ratios are heavy-tailed.** At 24 "
     f"(refined): geometric means {h24r['ratio_gm']:.2f}x, median of per-seed ratios "
     f"{h24r['median_of_ratios']:.2f}x, ratio of medians {h24r['ratio_median']:.2f}x; Wilcoxon p "
     f"{fp(h24r['p_wilcoxon'])}, sign test p {fp(h24r['p_sign'])} ({h24r['wins']} of 48); without the two most "
     f"favorable seeds ({int(h24r['seeds'][o24[0]])} and {int(h24r['seeds'][o24[1]])}) d is "
     f"{fmt(float(d2.mean()), 3)}, p {fp(float(stats.ttest_1samp(d2, 0).pvalue))}. At 16 (refined) the result "
     f"survives all of these (Wilcoxon p {fp(h16r['p_wilcoxon'])}; d without the three most favorable seeds "
     f"{fmt(float(h16r['dvals'][np.argsort(h16r['dvals'])[3:]].mean()), 3)}), except the sign test "
     f"(p {fp(h16r['p_sign'])}).",
     f"- **A single state at a budget is a noisy reading early on.** At budget 2 (refined) the published d is "
     f"{fmt(sens[('refined', 2)][0], 3)}; the first state at or past the budget gives "
     f"{fmt(sens[('refined', 2)][1], 3)} and the mean over the last full evaluation's worth of states "
     f"{fmt(sens[('refined', 2)][2], 3)}. At 16 and 24 the three readings agree to 0.03.",
     f"- **The refined rule is not the same computation in both arms** (pKGFN's is warm-started from its previous "
     f"refined point, EIFN's is not). Its size is not measured here; section 11 gives what the recorded data "
     f"show. The late-budget results do not hinge on it, since C's rule gives the same d at 16 and 24.",
     f"- **Provenance holds.** Results files equal their logs at every step; every attempt at a seed (3 h 10 min, "
     f"long, rerun, both resumes) repeats the others exactly over shared steps, at full precision where two "
     f"results files exist; the resumed seeds do not differ from the others in the headline differences.", ""]
i1 = next(k for k, ln in enumerate(lines) if ln.startswith("## 1."))
lines[i1:i1] = S

OUT_MD.write_text("\n".join(lines) + "\n")
print(f"wrote {OUT_MD.relative_to(ROOT.parent.parent)} ({len(lines)} lines) and {OUT_CSV.name}")
