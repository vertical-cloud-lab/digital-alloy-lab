"""Analysis of issue 464's ORC runs: pKGFN against EIFN on the lab's LPBF network at equal cost.

Reads ``orc/results_pkgfn/pk_lpbf/`` (fetched by ``fetch_pkgfn.sh``) and C's EIFN runs at
q = 1 from the third session (``orc/results_followup/c_lpbf/eifn/q1/pending_seed*.json``), and
writes ``orc/results_pkgfn/tables.md``, ``orc/results_pkgfn/summary.json`` and
``orc/figures/pkgfn_lpbf_*.png``.

Every arm starts from the same 16-point design and initial NUTS fit per seed, so the budget is
counted after it, in full evaluations: a full pass costs 1051 (871 with atomization at 20),
and EIFN spends one per evaluation, while pKGFN spends a group's cost per step. Regret is that
of the recommendation on the noiseless network at the budget (the last step whose cumulative
cost is within it): ``regret_recommended``, C's rule (the best of a fixed 1024-point Sobol set
and the completely evaluated points by the plug-in objective), and ``regret_refined``, that
point refined with L-BFGS-B, which this session's runs record for both methods. Statistics are
the earlier sessions' (``orc/analyze.py``): log10 regret floored at 1e-6, paired per-seed
differences, 95% percentile bootstrap intervals over seeds (2,000 resamples), two-sided
sign-flip p-values (``mcmc_holm.sign_flip_p``). A run that the time cap stopped before the
budget has no value past its last cost (NaN, left out of the means at that budget).

A pKGFN run killed before it wrote its JSON (out of memory: the 3 h 10 min (a) arrays ran with
glibc's default allocator, whose fragmentation grew them past their 10 GB) is read from its log,
which has a line per step with the group, cost and both regrets (to four decimals; a regret
logged as 0.0000 is taken as 5e-5, the rounding bound). Its step-0 entry is not logged: for
option (a) it is EIFN's (``add_step0``), and a (d) run has no value below its first step's
cost. It has no records or knowledge gradients by group either: the
spend table's "not continued" counts it only where it is exact (no later step in the next
group), and the knowledge-gradient table leaves it out.

The same goes for the 23 tasks of the long (a) array (16444610) that died when ORC's home reached
its file quota on 2026-12-17 (``results_pkgfn/died_16444610.json``): every write failed, so their
logs stop at the last step they completed, without /usr/bin/time's report. They are read from
their logs up to that step. They were run again twice, into ``results_pkgfn/followup/``: from the
start (16494002, tag ``_long2``) and resumed from their logs (tag ``_long3``: each run repeats its
log's steps, checking every one against it, then carries on; ``pkgfn_lpbf.py``'s ``replay_log``, now
``pkgfn_replay.py``).
Both died at ``/nobackup``'s file quota on 2026-12-18, and a third try, resumed from the same logs
in home (16576486, tag ``_long4``, ``results_pkgfn/resume/``), finished all 23 seeds on
2026-12-20. A finished rerun's result replaces that seed's log (a resumed run first, as it ends
sooner), so the long (a) arm has all 48 seeds to the full budget. A repeated step's times are the
died run's, as its log gives them (``acq_seconds_log``, ``fit_seconds_log``), in the compute
table, and the knowledge-gradient table leaves repeated steps out (they computed only the logged
group's).

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.pkgfn_analyze
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.extras import mcmc_holm as H  # noqa: E402
from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "results_pkgfn"
PK = RES / "pk_lpbf"
C_EIFN = HERE / "results_followup" / "c_lpbf" / "eifn" / "q1"
DIED = RES / "died_16444610.json"  # the long (a) tasks that died at ORC's home file quota
RERUN = RES / "followup" / "pk_lpbf"  # their reruns (16494002, 16494800), when fetched (fetch_pkgfn.sh, DEST)
RESUME = RES / "resume" / "pk_lpbf"  # resumed again from ORC's home (16576486, tag _long4), fetched with DEST
FIG = HERE / "figures"
FULL = {"file": 1051.0, "atom20": 871.0}
N_INIT, EVALS = 16, 24
BUDGETS = [0, 2, 4, 8, 12, 16, 20, 24]  # full evaluations after the initial design (0: the shared start)
PAIRED = (2, 4, 8, 12, 16, 20, 24)
THIRDS = ((0, 8), (8, 16), (16, 24))  # where the budget goes, by group, in each third of the run
GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]


def load(folder: Path, name: str) -> dict[int, dict]:
    """``{name}_seed{S}.json`` or, as fetch_pkgfn.sh keeps pKGFN's results, ``.json.gz``."""
    out = {}
    for f in sorted(folder.glob(f"{name}_seed*.json*")):
        seed = int(f.name.split(".json")[0].rsplit("_seed", 1)[1])
        out[seed] = json.loads(gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_text())
    return out


STEP = re.compile(r"lpbf pkgfn seed (\d+) step (\d+): (\w+) \(kg/cost ([^)]*)\), cost (\d+), "
                  r"regret rec ([0-9.]+) refined ([0-9.]+), acq ([0-9.]+) s, fit ([0-9.]+) s")
LOG_ZERO = 5e-5  # a regret logged as 0.0000 is below this


def died_seeds() -> set[int]:
    """Seeds of the long (a) array whose tasks died at the home file quota (their logs have no
    /usr/bin/time report, but the tasks ended)."""
    return {t["seed"] for t in json.loads(DIED.read_text())["tasks"]} if DIED.exists() else set()


def from_log(path: Path, atomization: float, ended: bool = False) -> dict | None:
    """A run killed before its JSON, rebuilt from its log's step lines (None if the task has not
    ended: /usr/bin/time's report closes the log of every task that ended, except those that died
    at the file quota, which ``ended`` marks)."""
    text = path.read_text()
    report = "Maximum resident set size" in text
    if not report and not ended:
        return None
    costs = dict(zip(GROUPS, [1.0, atomization + 100, 100.0, 100.0, 50.0, 200.0, 300.0]))
    hist = []
    for m in STEP.finditer(text):
        _, b, g, kpc, cost, rec, ref, acq, fit = m.groups()
        hist.append({"batch": int(b), "group": g, "kg_per_cost": float(kpc), "cost": float(cost),
                     "regret_recommended": float(rec) or LOG_ZERO, "regret_refined": float(ref) or LOG_ZERO,
                     "acq_seconds": float(acq), "fit_seconds": float(fit), "line": (g, cost, rec, ref)})
    if not hist:
        return None
    n_eval = [sum(e["group"] == g for e in hist) for g in GROUPS]
    rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", text)
    return {"history": hist, "from_log": True, "truncated": True, "records": None,
            "full_cost": sum(costs.values()), "n_eval": n_eval,
            "spend": [n * costs[g] for n, g in zip(n_eval, GROUPS)],
            "killed": "terminated by signal 9" in text, "died_at_quota": not report,
            "max_rss_kb": int(rss.group(1)) if rss else None}


def load_pkgfn(name: str, tag: str, atomization: float = 200.0, ended: set[int] | None = None,
               root: Path = PK) -> dict[int, dict]:
    """pKGFN's JSONs, plus, for seeds with none, the runs rebuilt from their ended logs."""
    out = load(root / "pkgfn" / "q1", name)
    for f in sorted((root / "logs" / "pkgfn").glob(f"pending_q1_{tag}_seed*.log")):
        seed = int(f.stem.rsplit("_seed", 1)[1])
        if seed not in out and (r := from_log(f, atomization, seed in (ended or ()))) is not None:
            out[seed] = r
    return out


RERUN_CHECK: dict = {}


def merge_reruns(long_: dict) -> dict:
    """Each finished rerun of a seed that died at the quota replaces that seed's log-read run: a
    run resumed from its log (``_long4``, from ORC's home, or ``_long3``) if one has ended, else the
    one from the start (``_long2``). ``RERUN_CHECK`` records whether each kind repeats the died logs
    step for step, and whether the kinds agree where both have ended; the ``*_logs`` entries do the
    same for every try's log, ended or not (16494002 and 16494800 died at /nobackup's file quota on
    2026-12-18, after 83 to 130 steps, and 16576486's tasks may still be running)."""
    q1 = RERUN / "pkgfn" / "q1"
    rr = load(q1, "pending_long2") if q1.exists() else {}
    rs = load(q1, "pending_long3") if q1.exists() else {}
    q4 = RESUME / "pkgfn" / "q1"
    r4 = load(q4, "pending_long4") if q4.exists() else {}
    died = {s: r for s, r in long_.items() if r.get("died_at_quota")}
    for key, runs in (("from_start", rr), ("resumed", rs), ("resumed_home", r4)):
        if runs:
            RERUN_CHECK[key] = overlap(died, runs)
    if rr and (rs or r4):
        RERUN_CHECK["resumed_vs_from_start"] = overlap(rr, {**rs, **r4})
    for key, root, tag in (("from_start_logs", RERUN, "saas_long2"), ("resumed_logs", RERUN, "saas_long3"),
                           ("resumed_home_logs", RESUME, "saas_long4")):
        logs = {}
        for f in sorted((root / "logs" / "pkgfn").glob(f"pending_q1_{tag}_seed*.log")):
            seed = int(f.stem.rsplit("_seed", 1)[1])
            if seed in died and (r := from_log(f, 200.0, True)) is not None:
                logs[seed] = r
        if logs:
            RERUN_CHECK[key] = overlap(died, logs)
    for s in died:
        if s in r4 or s in rs or s in rr:
            long_[s] = (r4.get(s) or rs.get(s) or rr[s]) | {"rerun": "resumed" if s in r4 or s in rs else "from_start"}
    return long_


def steps_of(r: dict) -> list[dict]:
    """A run's steps, without its step-0 entry (batch 0) if it has one."""
    h = r["history"]
    return h[1:] if h and h[0]["batch"] == 0 else h


STEP0_CHECK: dict[str, list[int]] = {}


def add_step0(runs: dict, eifn: dict, arm: str) -> None:
    """Option (a)'s step 0 is EIFN's: the same initial fit, recommendation rule and refinement
    (checked on every run that wrote its JSON; ``STEP0_CHECK`` has the counts). A run rebuilt
    from its log gets the EIFN run's step-0 regrets at its own initial cost."""
    keys = ("regret_recommended", "regret_refined")
    same = [all(r["history"][0][k] == eifn[s]["history"][0][k] for k in keys)
            for s, r in runs.items() if not r.get("from_log") and s in eifn]
    STEP0_CHECK[arm] = [int(sum(same)), len(same)]
    if not same or not all(same):
        return
    for s, r in runs.items():
        if r.get("from_log") and s in eifn:
            e0 = eifn[s]["history"][0]
            r["history"].insert(0, {"batch": 0, "cost": N_INIT * r["full_cost"], **{k: e0[k] for k in keys}})


def arms() -> dict[str, dict[int, dict]]:
    A_ = {
        "pkgfn": load_pkgfn("pending", "saas"),
        "pkgfn_d": load_pkgfn("pending_point", "point"),
        "pkgfn_atom20": load_pkgfn("pending_atom20", "saas_atom20", 20.0),
        "pkgfn_long": merge_reruns(load_pkgfn("pending_long", "saas_long", ended=died_seeds())),
        "pkgfn_d_long": load_pkgfn("pending_point_long", "point_long"),
        "eifn_sab": load(PK / "eifn" / "q1", "pending_sab_s025"),
        "eifn_c": load(C_EIFN, "pending"),
    }
    for arm in ("pkgfn", "pkgfn_atom20", "pkgfn_long"):  # (d) has its own model, so its own step 0
        add_step0(A_[arm], A_["eifn_sab"], arm)
    return A_


LABELS = {"pkgfn": "pKGFN (a)", "pkgfn_d": "pKGFN (d)", "pkgfn_atom20": "pKGFN (a), atomization 20, 3 h 10 min",
          "pkgfn_long": "pKGFN (a), 48 h cap", "pkgfn_d_long": "pKGFN (d), 9 h cap",
          "eifn_sab": "EIFN, sample_around_best", "eifn_c": "EIFN, C's runs (default starts)"}


def own_full(r: dict) -> float:
    """The cost of one full pass in the units the run recorded its costs in: pKGFN records it
    (871 with atomization at 20); EIFN charges the file's 1051 per evaluation in every run."""
    return float(r.get("full_cost", FULL["file"]))


def value_at(r: dict, n_full: float, key: str) -> float:
    """log10 regret after ``n_full`` full evaluations' worth of cost past the initial design
    (NaN if the time cap stopped the run before that cost). The budget is counted in full
    evaluations of the run's own cost model, so EIFN's axis is the same under either atomization
    cost: it spends one full evaluation per step whatever a full evaluation costs."""
    h = r["history"]
    if key not in h[0]:
        return np.nan
    x = np.array([e["cost"] for e in h], dtype=float) / own_full(r) - N_INIT
    y = np.log10(np.maximum([e[key] for e in h], A.FLOOR))
    spent = x[-1] >= EVALS - 1e-9
    return float(A.step_at(x, y, np.array([n_full]), hold=spent or not r.get("truncated"))[0])


def matrix(runs: dict, key: str, grid=BUDGETS) -> tuple[list[int], np.ndarray]:
    seeds = sorted(runs)
    return seeds, np.array([[value_at(runs[s], n, key) for n in grid] for s in seeds])


def paired(a: dict, b: dict, n_full: float, key_a: str, key_b: str) -> dict:
    seeds = sorted(set(a) & set(b))
    d = np.array([value_at(a[s], n_full, key_a) - value_at(b[s], n_full, key_b) for s in seeds])
    ok = ~np.isnan(d)
    d, seeds = d[ok], [s for s, o in zip(seeds, ok) if o]
    if len(d) == 0:
        return {"n": 0}
    m, lo, hi = A.boot_ci(d, A.boot_idx(len(d)))
    return {"n": len(d), "mean": m, "lo": lo, "hi": hi, "p": H.sign_flip_p(d),
            "a_better": int((d < 0).sum()), "b_better": int((d > 0).sum()), "ties": int((d == 0).sum()),
            "d": d.tolist(), "seeds": seeds}


def geo(runs: dict, n_full: float, key: str) -> tuple[float, float, float, int]:
    v = np.array([value_at(r, n_full, key) for r in runs.values()])
    v = v[~np.isnan(v)]
    if len(v) == 0:
        return np.nan, np.nan, np.nan, 0
    m, lo, hi = A.boot_ci(v, A.boot_idx(len(v)))
    return 10 ** m, 10 ** lo, 10 ** hi, len(v)


def spend(runs: dict) -> dict:
    """Per group: the mean share of the budget spent, the mean number of evaluations, and, of
    the records a run made in the group, the share that no later step continued (a CALPHAD
    record never atomized "stops at CALPHAD")."""
    share, n_eval, stop, made = [], [], [], []
    for r in runs.values():
        sp = np.array(r["spend"], dtype=float)
        share.append(sp / max(sp.sum(), 1e-9))
        n_eval.append(np.array(r["n_eval"], dtype=float))
        recs = r["records"]
        if recs is None:
            # rebuilt from a log: a group's new records are all not continued when the run made
            # nothing in the next group; otherwise which ones were is unknown (NaN, left out)
            ne = r["n_eval"]
            made.append([float(n) for n in ne])
            stop.append([float(ne[i]) if i + 1 == len(GROUPS) or ne[i + 1] == 0 else np.nan
                         for i in range(len(GROUPS))])
            continue
        kids = [0] * len(recs)
        for rec in recs:
            if rec["parent"] >= 0:
                kids[rec["parent"]] += 1
        st, md = [], []
        for g in GROUPS:
            new = [i for i, rec in enumerate(recs) if rec["batch"] > 0 and rec["group"] == g]
            md.append(len(new))
            st.append(sum(kids[i] == 0 for i in new))
        stop.append(st)
        made.append(md)
    share, n_eval, stop, made = map(lambda a: np.array(a, dtype=float), (share, n_eval, stop, made))
    out = {}
    for gi, g in enumerate(GROUPS):
        known = ~np.isnan(stop[:, gi])
        tot = made[known, gi].sum()
        out[g] = {"share": float(share[:, gi].mean()), "evals_mean": float(n_eval[:, gi].mean()),
                  "evals_median": float(np.median(n_eval[:, gi])),
                  "runs_using": int((n_eval[:, gi] > 0).sum()),
                  "made": int(made[:, gi].sum()), "not_continued": int(stop[known, gi].sum()),
                  "not_continued_of": int(tot), "not_continued_runs": int(known.sum()),
                  "not_continued_share": float(stop[known, gi].sum() / tot) if tot else None}
    out["n_runs"] = len(runs)
    out["from_log"] = int(sum(bool(r.get("from_log")) for r in runs.values()))
    out["steps_median"] = float(np.median([len(steps_of(r)) for r in runs.values()]))
    # a complete lineage ends in a tensile test, so the new complete ones are the tensile steps
    out["new_complete_median"] = float(np.median([r["n_eval"][-1] for r in runs.values()]))
    out["truncated"] = int(sum(bool(r.get("truncated")) for r in runs.values()))
    return out


def by_third(runs: dict) -> dict:
    """Where the budget goes in each third of the run (``THIRDS``, in full evaluations after the
    design): per group, the mean share of the third's spend and the mean evaluations per run, and
    the atomizations and tensile tests in it. A step belongs to the third its cumulative cost ends
    in; a run's last step can end past 24 (it starts within the budget), and counts in the last."""
    nT, nG = len(THIRDS), len(GROUPS)
    cost = np.zeros((len(runs), nT, nG))
    n = np.zeros_like(cost)
    for i, r in enumerate(runs.values()):
        prev = r["history"][0]["cost"] if r["history"][0]["batch"] == 0 else N_INIT * own_full(r)
        for e in steps_of(r):
            x = e["cost"] / own_full(r) - N_INIT
            t = next((j for j, (_, hi) in enumerate(THIRDS) if x <= hi + 1e-9), nT - 1)
            g = GROUPS.index(e["group"])
            cost[i, t, g] += e["cost"] - prev
            n[i, t, g] += 1
            prev = e["cost"]
    share = cost / np.maximum(cost.sum(axis=2, keepdims=True), 1e-9)
    out = {}
    for t, (lo, hi) in enumerate(THIRDS):
        out[f"{lo}-{hi}"] = {"share": {g: float(share[:, t, gi].mean()) for gi, g in enumerate(GROUPS)},
                             "evals_mean": {g: float(n[:, t, gi].mean()) for gi, g in enumerate(GROUPS)},
                             "atomizations": int(n[:, t, 1].sum()), "runs_atomizing": int((n[:, t, 1] > 0).sum()),
                             "tensile": int(n[:, t, -1].sum())}
    return out


def new_compositions(runs: dict) -> dict | None:
    """The compositions a run screened (CALPHAD records it made) and then atomized: how many, in
    how many runs, after how many full evaluations (each one's first atomization), and the furthest
    group its lineages reached. Needs every run's records (None if a run was read from its log)."""
    if any(r["records"] is None for r in runs.values()):
        return None
    when, furthest, per_run = [], [], []
    for r in runs.values():
        recs, h = r["records"], r["history"]
        kids: dict[int, list[int]] = {}
        for i, rec in enumerate(recs):
            kids.setdefault(rec["parent"], []).append(i)
        k = 0
        for c, rec in enumerate(recs):
            pw = [i for i in kids.get(c, []) if recs[i]["group"] == "powder"]
            if rec["group"] != "calphad" or rec["batch"] == 0 or not pw:
                continue  # a design composition, or one never atomized
            k += 1
            when.append(min(h[recs[i]["batch"]]["cost"] for i in pw) / own_full(r) - N_INIT)
            todo, deep = list(pw), GROUPS.index("powder")
            while todo:
                j = todo.pop()
                deep = max(deep, GROUPS.index(recs[j]["group"]))
                todo += kids.get(j, [])
            furthest.append(GROUPS[deep])
        per_run.append(k)
    third = [next((j for j, (_, hi) in enumerate(THIRDS) if x <= hi + 1e-9), len(THIRDS) - 1) for x in when]
    return {"atomized": len(when), "runs": int(sum(k > 0 for k in per_run)), "max_per_run": max(per_run),
            "when_median": float(np.median(when)) if when else None, "when_min": float(min(when)) if when else None,
            "by_third": [third.count(j) for j in range(len(THIRDS))],
            "furthest": {g: furthest.count(g) for g in GROUPS[1:]}}


def overlap(a: dict, b: dict) -> dict:
    """Whether the runs in ``b`` repeat those in ``a`` step for step where both have steps."""
    def steps(r):  # every step as its log line records it (a log-rebuilt run keeps its line)
        return [e.get("line") or (e["group"], f"{e['cost']:.0f}", f"{e['regret_recommended']:.4f}",
                                  f"{e['regret_refined']:.4f}") for e in steps_of(r)]

    seeds = sorted(set(a) & set(b))
    ident, first, compared = 0, [], 0
    for s in seeds:
        ha, hb = steps(a[s]), steps(b[s])
        n = min(len(ha), len(hb))
        compared += n
        diff = next((i + 1 for i in range(n) if ha[i] != hb[i]), None)
        ident += diff is None
        if diff is not None:
            first.append(diff)
    return {"n": len(seeds), "identical": ident, "first_diff_min": min(first) if first else None,
            "steps_compared": compared}


def kg_table(runs: dict) -> dict:
    """Per group, over every step of every run: how often it had candidates, how often its best
    knowledge gradient was positive, the medians of that knowledge gradient and of it per unit
    cost, and how often the group was chosen; and the share of chosen candidates that were local."""
    runs = {k: r for k, r in runs.items() if not r.get("from_log")}
    # each step with its run's group costs (the runs record the knowledge gradient per unit cost);
    # a step a resumed run repeated from its log computed only the logged group's
    steps = [(e, r["group_costs"]) for r in runs.values() for e in r["history"][1:] if not e.get("replayed")]
    out = {"steps": len(steps), "runs": len(runs),
           "local_share": float(np.mean([e.get("kind") == "local" for e, _ in steps])) if steps else None}
    for gi, g in enumerate(GROUPS):
        bg = [(e.get("by_group", {}).get(g, {}), c[gi]) for e, c in steps]
        kg = np.array([b["kg_per_cost"] * c for b, c in bg if b.get("n")])
        kpc = np.array([b["kg_per_cost"] for b, _ in bg if b.get("n")])
        out[g] = {"with_candidates": float(len(kg) / len(steps)) if steps else None,
                  "positive": float((kg > 0).mean()) if len(kg) else None,
                  "kg_median": float(np.median(kg)) if len(kg) else None,
                  "kg_per_cost_median": float(np.median(kpc)) if len(kpc) else None,
                  "chosen": float(np.mean([e.get("group") == g for e, _ in steps])) if steps else None}
    return out


def fmt_p(p: float) -> str:
    return "< 0.001" if p < 1e-3 else f"{p:.3f}" if p < 0.01 else f"{p:.2f}"


def fmt_d(c: dict, n_all: int) -> str:
    if not c.get("n"):
        return "n/a"
    tail = "" if c["n"] == n_all else f" ({c['n']} seeds)"
    return f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]{tail}"


def tables(A_: dict, summary: dict) -> list[str]:
    L = ["# Issue 464: pKGFN against EIFN on the LPBF network at equal cost", "",
         "Written by `orc/pkgfn_analyze.py`. Budgets are in full evaluations after the 16-point initial design "
         "(1051 each; 871 for the atomization-20 arm). Regret is the geometric mean over seeds; d is "
         "the mean paired log10 regret difference [95% interval], negative favoring the first arm. A number in "
         "parentheses is how many runs reached that budget before the time cap, when not all did.", ""]
    logs = {arm: sum(bool(r.get("from_log")) for r in runs.values()) for arm, runs in A_.items()}
    if any(logs.values()):
        killed = {arm: sum(bool(r.get("killed")) for r in runs.values()) for arm, runs in A_.items()}
        quota = {arm: sum(bool(r.get("died_at_quota")) for r in runs.values()) for arm, runs in A_.items()}
        summary["from_log"], summary["killed"], summary["died_at_quota"] = logs, killed, quota
        if RERUN_CHECK:
            summary["reruns_match_died_logs"] = RERUN_CHECK
        chk = "; ".join(f"{LABELS[a]} {c[0]} of {c[1]}" for a, c in STEP0_CHECK.items() if c[1])
        summary["step0_equals_eifn"] = STEP0_CHECK
        why = lambda a: ", ".join(x for x in (f"{killed[a]} killed for memory" if killed[a] else "",
                                              f"{quota[a]} died at ORC's home file quota" if quota[a] else "") if x)
        L += ["Runs that ended before writing their results are read from their logs (regrets to four "
              "decimals): " + "; ".join(f"{LABELS[a]} {n} of {len(A_[a])} ({why(a)})" for a, n in logs.items() if n)
              + ". Each such run stops at its last logged step, like a run the time cap stopped. The logs do not "
              "give step 0, the recommendation from the initial fit: option (a)'s is EIFN's (the same fit, rule and "
              f"refinement; identical on every run with a results file: {chk}), so those runs take EIFN's, and the "
              "(d) runs read from logs have no value at budget 0.", ""]
    rer = {k: sum(r.get("rerun") == k for r in A_.get("pkgfn_long", {}).values()) for k in ("resumed", "from_start")}
    if any(rer.values()):
        summary["reruns_merged"] = rer
        L += [f"Of the long (a) runs that died at ORC's home file quota, {sum(rer.values())} are their reruns' "
              f"results: {rer['resumed']} resumed from the died logs and {rer['from_start']} run again from the "
              "start (`summary.json`'s `reruns_match_died_logs` checks them against the died logs, step for step).",
              ""]
    for key, title in (("regret_refined", "refined recommendation (L-BFGS-B), recorded by this session's runs"),
                       ("regret_recommended", "recommendation by C's rule (1024 Sobol points and the completely evaluated points)")):
        L += [f"## Regret of the {title}", "",
              "| arm | " + " | ".join(f"{n}" for n in BUDGETS) + " | seeds |",
              "|---|" + "---|" * len(BUDGETS) + "---|"]
        for arm, runs in A_.items():
            if not runs or key not in next(iter(runs.values()))["history"][-1]:
                continue  # C's runs did not record a refined recommendation
            cells = []
            for n in BUDGETS:
                g, lo, hi, k = geo(runs, n, key)
                # a budget that the time cap kept some runs from reaching shows how many did
                cells.append("n/a" if np.isnan(g) else f"{g:.2e}" + ("" if k == len(runs) else f" ({k})"))
            L.append(f"| {LABELS[arm]} | " + " | ".join(cells) + f" | {len(runs)} |")
        L.append("")
    # seeds with a value at each budget: a run stops at the time cap, or at its last logged step if
    # it ended without results (killed for memory)
    L += ["## Seeds per arm at each budget", "",
          "Runs with a regret at each budget (full evaluations after the design); one number where both scores "
          "have the same count, else refined / C's rule.", "",
          "| arm | " + " | ".join(f"{n}" for n in BUDGETS) + " |", "|---|" + "---|" * len(BUDGETS)]
    summary["seeds_at_budget"] = {}
    for arm, runs in A_.items():
        if not runs:
            continue
        cnt = {key: {n: int(sum(not np.isnan(value_at(r, n, key)) for r in runs.values())) for n in BUDGETS}
               for key in ("regret_refined", "regret_recommended")
               if key in next(iter(runs.values()))["history"][-1]}
        summary["seeds_at_budget"][arm] = {k.replace("regret_", ""): {str(n): c for n, c in v.items()}
                                           for k, v in cnt.items()}
        cells = [" / ".join(str(v[n]) for v in cnt.values()) if len({v[n] for v in cnt.values()}) > 1
                 else str(next(iter(cnt.values()))[n]) for n in BUDGETS]
        L.append(f"| {LABELS[arm]} | " + " | ".join(cells) + " |")
    L.append("")
    comps = [("pkgfn", "eifn_sab", "regret_refined", "regret_refined"),
             ("pkgfn", "eifn_sab", "regret_recommended", "regret_recommended"),
             ("pkgfn", "eifn_c", "regret_recommended", "regret_recommended"),
             ("eifn_sab", "eifn_c", "regret_recommended", "regret_recommended"),
             ("pkgfn", "pkgfn_d", "regret_refined", "regret_refined"),
             ("pkgfn_d", "eifn_sab", "regret_refined", "regret_refined"),
             ("pkgfn_d", "eifn_sab", "regret_recommended", "regret_recommended"),
             ("pkgfn_d", "eifn_c", "regret_recommended", "regret_recommended"),
             ("pkgfn_atom20", "eifn_sab", "regret_refined", "regret_refined"),
             ("pkgfn_atom20", "pkgfn", "regret_refined", "regret_refined"),
             ("pkgfn_long", "eifn_sab", "regret_refined", "regret_refined"),
             ("pkgfn_long", "eifn_sab", "regret_recommended", "regret_recommended"),
             ("pkgfn_long", "eifn_c", "regret_recommended", "regret_recommended"),
             ("pkgfn_d_long", "eifn_sab", "regret_refined", "regret_refined"),
             ("pkgfn_d_long", "eifn_sab", "regret_recommended", "regret_recommended"),
             ("pkgfn_d_long", "eifn_c", "regret_recommended", "regret_recommended"),
             ("pkgfn_long", "pkgfn_d_long", "regret_refined", "regret_refined")]
    L += ["## Paired comparisons", "",
          "p (two-sided sign flip) and the seeds each arm did better on are at the largest budget every seed of "
          "both arms reached (B).", "",
          "| first - second | metric | " + " | ".join(f"d at {n}" for n in PAIRED) + " | B | p at B | first better / second better at B |",
          "|---|---|" + "---|" * len(PAIRED) + "---|---|---|"]
    summary["paired"] = {}
    for a, b, ka, kb in comps:
        if not A_[a] or not A_[b]:
            continue
        cs = {n: paired(A_[a], A_[b], n, ka, kb) for n in PAIRED}
        n_all = len(set(A_[a]) & set(A_[b]))
        if not n_all:
            continue
        full_n = [n for n in PAIRED if cs[n].get("n") == n_all]
        name = f"{a} - {b} ({ka})"
        summary["paired"][name] = {str(n): {k: v for k, v in c.items() if k not in ("d", "seeds")} for n, c in cs.items()}
        if full_n:
            B = max(full_n)
            cB = cs[B]
            summary["paired"][name]["B"] = B
            tail = f"{B} | {fmt_p(cB['p'])} | {cB['a_better']} / {cB['b_better']}"
        else:
            tail = "n/a | n/a | n/a"
        L.append(f"| {LABELS[a]} - {LABELS[b]} | {ka.replace('regret_', '')} | "
                 + " | ".join(fmt_d(cs[n], n_all) for n in PAIRED) + f" | {tail} |")
    L.append("")
    # How much of the lead at 16 full evaluations is left at 24, on the seeds whose runs reached 24
    # (all 48 for (a) since 16576486; 47 for (d), whose seed 1 stopped at its 9 h cap at 23.7): the
    # per-seed change in d from 16 to 24, with its interval and p, and the share of the lead at 16
    # that is gone by 24 (positive when EIFN closes it)
    L += ["## The lead from 16 to 24 full evaluations, on the same seeds", "",
          "d at 16, 20 and 24 on the seeds whose runs reached 24; the per-seed change in d from 16 to 24 [95% "
          "interval] and its p (positive: the second arm gains on the first); the share of the lead at 16 that is "
          "gone at 24; and the ratio of geometric-mean regrets (second over first, 10^-d) at 16 and 24.", "",
          "| first - second | metric | seeds | d at 16 | d at 20 | d at 24 | change 16 to 24, p | lead gone | "
          "regret ratio at 16, 24 |", "|---|---|---|---|---|---|---|---|---|"]
    summary["lead_16_to_24"] = {}
    late = [c for c in comps if c[0] in ("pkgfn_long", "pkgfn_d_long") and c[1] in ("eifn_sab", "eifn_c")]
    for a, b, ka, kb in late:
        if not A_[a] or not A_[b]:
            continue
        fin = {s: r for s, r in A_[a].items() if not np.isnan(value_at(r, 24, ka))}
        cs = {n: paired(fin, A_[b], n, ka, kb) for n in (16, 20, 24)}
        if not cs[24].get("n"):
            continue
        d16 = dict(zip(cs[16]["seeds"], cs[16]["d"]))
        d24 = dict(zip(cs[24]["seeds"], cs[24]["d"]))
        seeds = sorted(set(d16) & set(d24))
        ch = np.array([d24[s] - d16[s] for s in seeds])
        m, lo, hi = A.boot_ci(ch, A.boot_idx(len(ch)))
        p_ch = H.sign_flip_p(ch)
        m16, m24 = float(np.mean([d16[s] for s in seeds])), float(np.mean([d24[s] for s in seeds]))
        gone = (m24 - m16) / -m16 if m16 < 0 else np.nan
        name = f"{a} - {b} ({ka})"
        summary["lead_16_to_24"][name] = {
            **{str(n): {k: v for k, v in c.items() if k not in ("d", "seeds")} for n, c in cs.items()},
            "change": {"n": len(ch), "mean": m, "lo": lo, "hi": hi, "p": p_ch},
            "lead_gone": None if np.isnan(gone) else gone, "ratio_16": 10 ** -m16, "ratio_24": 10 ** -m24}
        cells = [f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}], p {fmt_p(c['p'])}" for c in cs.values()]
        L.append(f"| {LABELS[a]} - {LABELS[b]} | {ka.replace('regret_', '')} | {len(seeds)} | " + " | ".join(cells)
                 + f" | {m:+.2f} [{lo:+.2f}, {hi:+.2f}], p {fmt_p(p_ch)} | "
                 + ("n/a" if np.isnan(gone) else f"{100 * gone:.0f}%") + f" | {10 ** -m16:.2f}, {10 ** -m24:.2f} |")
    L.append("")
    L += ["## Where pKGFN spends its budget", "",
          "Share of each run's spend (mean over runs), evaluations per run (mean, median), runs that used the "
          "group, and of the records the runs made there, the share that no later step continued (for CALPHAD: "
          "compositions screened and never atomized).", ""]
    summary["spend"] = {}
    for arm in ("pkgfn", "pkgfn_d", "pkgfn_atom20", "pkgfn_long", "pkgfn_d_long"):
        if not A_[arm]:
            continue
        sp = spend(A_[arm])
        summary["spend"][arm] = sp
        from_logs = f", {sp['from_log']} read from logs" if sp["from_log"] else ""
        L += [f"### {LABELS[arm]} ({sp['n_runs']} runs; median {sp['steps_median']:.0f} steps, "
              f"{sp['new_complete_median']:.0f} new complete lineages; {sp['truncated']} stopped by the time cap "
              f"or killed{from_logs})", "",
              "| group | share of spend | evaluations, mean (median) | runs using it | records made | not continued |",
              "|---|---|---|---|---|---|"]
        for g in GROUPS:
            s = sp[g]
            nc = "n/a" if s["not_continued_share"] is None else f"{s['not_continued']} ({100 * s['not_continued_share']:.0f}%)"
            if s["not_continued_share"] is not None and s["not_continued_runs"] < sp["n_runs"]:
                nc += f" of {s['not_continued_of']} in the {s['not_continued_runs']} runs where it is known"
            L.append(f"| {g} | {100 * s['share']:.1f}% | {s['evals_mean']:.1f} ({s['evals_median']:.0f}) | "
                     f"{s['runs_using']} | {s['made']} | {nc} |")
        L.append("")
    L += ["## Where the budget goes in each third of the run", "",
          "For the full-budget arms: per group, the share of each third's spend (mean over runs) and, in "
          "parentheses, evaluations per run in it (mean); then the third's atomizations (in how many runs) and "
          "tensile tests. A step counts in the third its cumulative cost ends in, and a run's last step, which can "
          "end past 24, in the last.", ""]
    summary["by_third"], summary["new_compositions"] = {}, {}
    for arm in ("pkgfn_long", "pkgfn_d_long"):
        if not A_[arm]:
            continue
        bt = by_third(A_[arm])
        summary["by_third"][arm] = bt
        L += [f"### {LABELS[arm]} ({len(A_[arm])} runs)", "",
              "| third | " + " | ".join(GROUPS) + " | atomizations (runs) | tensile tests |",
              "|---|" + "---|" * (len(GROUPS) + 2)]
        for t, b in bt.items():
            L.append(f"| {t} | " + " | ".join(f"{100 * b['share'][g]:.1f}% ({b['evals_mean'][g]:.1f})" for g in GROUPS)
                     + f" | {b['atomizations']} ({b['runs_atomizing']}) | {b['tensile']} |")
        L.append("")
        nc = new_compositions(A_[arm])
        if nc is None:
            continue
        summary["new_compositions"][arm] = nc
        L += [f"New compositions atomized (screened by the run, then atomized): {nc['atomized']} in {nc['runs']} of "
              f"{len(A_[arm])} runs (at most {nc['max_per_run']} in a run), the first after "
              + (f"{nc['when_min']:.1f} full evaluations, the median after {nc['when_median']:.1f}; by third "
                 f"{', '.join(map(str, nc['by_third']))}" if nc["atomized"] else "none")
              + ". The furthest each one's lineage reached: "
              + ", ".join(f"{g} {k}" for g, k in nc["furthest"].items()) + ".", ""]
    L += ["## The knowledge gradient by group", "",
          "Over every step of every run: the share of steps at which the group had candidates, the share of those at "
          "which its best candidate's knowledge gradient was positive, the medians of that knowledge gradient and of "
          "it per unit cost, and the share of steps that chose the group.", ""]
    summary["kg"] = {}
    for arm in ("pkgfn", "pkgfn_d", "pkgfn_atom20", "pkgfn_long", "pkgfn_d_long"):
        if not A_[arm]:
            continue
        kt = kg_table(A_[arm])
        if not kt["steps"]:
            continue
        summary["kg"][arm] = kt
        L += [f"### {LABELS[arm]} ({kt['runs']} runs with results files, {kt['steps']} steps; "
              f"{100 * kt['local_share']:.0f}% of the chosen candidates local)", "",
              "| group | with candidates | KG > 0 | median KG | median KG per unit cost | chosen |",
              "|---|---|---|---|---|---|"]
        for g in GROUPS:
            k = kt[g]
            pct = lambda v: "n/a" if v is None else f"{100 * v:.0f}%"
            num = lambda v: "n/a" if v is None else f"{v:.2e}"
            L.append(f"| {g} | {pct(k['with_candidates'])} | {pct(k['positive'])} | {num(k['kg_median'])} | "
                     f"{num(k['kg_per_cost_median'])} | {pct(k['chosen'])} |")
        L.append("")
    for short, long_ in (("pkgfn", "pkgfn_long"), ("pkgfn_d", "pkgfn_d_long")):
        if not (A_[short] and A_[long_]):
            continue
        same = overlap(A_[short], A_[long_])
        summary.setdefault("long_matches_short", {})[long_] = same
        L += [f"## {LABELS[long_]} against the 3 h 10 min runs", "",
              f"Over the steps both made, {same['identical']} of {same['n']} seeds chose the same group and recorded "
              f"the same cost and regrets (as the logs give them, to four decimals) at every step"
              + (f"; the earliest difference is at step {same['first_diff_min']}." if same["first_diff_min"] else "."),
              ""]
    L += ["## Compute", "", "| arm | runs | median steps | median s per step (acquisition + NUTS) | median acquisition s "
          "| median NUTS s | peak memory of the killed runs, GiB |",
          "|---|---|---|---|---|---|---|"]
    for arm, runs in A_.items():
        if not runs:
            continue
        hs = [steps_of(r) for r in runs.values()]
        # a step repeated from a died run's log counts that run's times, as the log gives them
        acq = [sum(e.get("acq_seconds_log", e["acq_seconds"]) for e in h) for h in hs]
        fit = [sum(e.get("fit_seconds_log", e["fit_seconds"]) for e in h) for h in hs]
        per = [(a + f) / max(len(h), 1) for a, f, h in zip(acq, fit, hs)]
        rss = [r["max_rss_kb"] / 1024 ** 2 for r in runs.values() if r.get("killed") and r.get("max_rss_kb")]
        L.append(f"| {LABELS[arm]} | {len(runs)} | {np.median([len(h) for h in hs]):.0f} | {np.median(per):.1f} | "
                 f"{np.median(acq):.0f} | {np.median(fit):.0f} | "
                 + (f"{min(rss):.1f}–{max(rss):.1f} ({len(rss)} runs)" if rss else "") + " |")
    L.append("")
    return L


# the dataviz reference palette's categorical slots, in fixed order (validated: lightness band,
# chroma floor, adjacent CVD and normal-vision separation, all passing on white); each arm keeps
# its color in every panel, and tables.md is the table view the contrast warning asks for
COLORS = {"pkgfn": "#257de0", "eifn_sab": "#f47230", "pkgfn_d": "#00b894", "eifn_c": "#f2a600",
          "pkgfn_atom20": "#ee7fac", "pkgfn_long": "#257de0", "pkgfn_d_long": "#00b894"}


def figures(A_: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # the long runs repeat the 3 h 10 min runs step for step, so when they are back they
    # replace them in the figures
    a_arm = "pkgfn_long" if A_.get("pkgfn_long") else "pkgfn"
    d_arm = "pkgfn_d_long" if A_.get("pkgfn_d_long") else "pkgfn_d"
    order = [a_arm, "eifn_sab", d_arm, "eifn_c", "pkgfn_atom20"]
    grid = np.linspace(0, EVALS, 97)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, key, title in ((axes[0], "regret_refined", "Refined recommendation"),
                           (axes[1], "regret_recommended", "Recommendation by C's rule")):
        for arm in order:
            runs = A_.get(arm)
            if not runs or key not in next(iter(runs.values()))["history"][0]:
                continue
            M = np.array([[value_at(r, n, key) for n in grid] for r in runs.values()])
            m, lo, hi = A.boot_mean(M, A.boot_idx(M.shape[0]))
            # past the cost that 90% of the runs reached, the mean would be over a selected subset
            few = (~np.isnan(M)).sum(axis=0) < 0.9 * M.shape[0]
            m, lo, hi = (np.where(few, np.nan, v) for v in (m, lo, hi))
            ax.plot(grid, m, color=COLORS[arm], lw=2, label=f"{LABELS[arm]} ({len(runs)})")
            ax.fill_between(grid, lo, hi, color=COLORS[arm], alpha=0.15, lw=0)
        A.style(ax)
        ax.set_title(title, fontsize=10, color="#333333")
        ax.set_xlabel("cost after the initial design (full evaluations of 1051, or 871 at atomization 20)",
                      fontsize=8)
    axes[0].set_ylabel("log10 regret (mean over seeds, 95% interval)")
    axes[1].legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.suptitle("LPBF network: pKGFN against EIFN at equal cost (issue 464)", fontsize=11, color="#333333")
    died = [r for r in A_.get(a_arm, {}).values() if r.get("died_at_quota")]
    if died:
        reach = [r["history"][-1]["cost"] / own_full(r) - N_INIT for r in died]
        why = (f"pKGFN (a): {len(died)} runs died at ORC's file quota after {min(reach):.1f} to "
               f"{max(reach):.1f} full evaluations; atomization 20: the 3 h 10 min cap")
    else:
        why = "the 3 h 10 min cap, or killed for memory"
    fig.text(0.5, 0.905, "48 seeds per arm; a curve stops where fewer than 90% of its runs reached that cost "
             f"({why})", ha="center", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "pkgfn_lpbf_regret.png", dpi=150)
    plt.close(fig)

    arms_ = [a for a in (a_arm, d_arm, "pkgfn_atom20") if A_.get(a)]
    if arms_:
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
        y = np.arange(len(GROUPS))
        h = 0.8 / len(arms_)
        for i, arm in enumerate(arms_):
            sp = spend(A_[arm])
            off = (i - (len(arms_) - 1) / 2) * h
            for ax, vals in ((axes[0], [100 * sp[g]["share"] for g in GROUPS]),
                             (axes[1], [sp[g]["evals_mean"] for g in GROUPS])):
                ax.barh(y + off, vals, height=h, color=COLORS[arm], edgecolor="white", lw=1,
                        label=f"{LABELS[arm]} ({sp['n_runs']})")
        axes[0].set_yticks(y, GROUPS, fontsize=8)
        axes[0].invert_yaxis()  # the groups in the order a sample goes through them
        axes[0].set_xlabel("share of the run's spend (%, mean over runs)", fontsize=8)
        axes[1].set_xlabel("evaluations per run (mean)", fontsize=8)
        for ax in axes:
            A.style(ax)
            ax.grid(True, axis="x")
            ax.grid(False, axis="y")
        axes[1].legend(fontsize=7.5, frameon=False, loc="lower right")
        fig.suptitle("Where pKGFN spends its budget (issue 464)", fontsize=11, color="#333333")
        fig.tight_layout()
        fig.savefig(FIG / "pkgfn_lpbf_spend.png", dpi=150)
        plt.close(fig)


def main() -> None:
    A_ = arms()
    summary = {"n": {k: len(v) for k, v in A_.items()}}
    L = tables(A_, summary)
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.md").write_text("\n".join(L) + "\n")
    (RES / "summary.json").write_text(json.dumps(summary, indent=1))
    figures(A_)
    print("\n".join(L))


if __name__ == "__main__":
    main()
