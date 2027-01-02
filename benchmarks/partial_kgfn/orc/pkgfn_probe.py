"""Issue 464 follow-up (PR 468): does a higher-fidelity knowledge gradient change pKGFN's choices
or regret on the LPBF network?

The probe reran pKGFN (a) from C's initial fits on a few seeds with more fantasies and inner points
than the full-budget runs (8 fantasies; 128 Sobol + 128 local + 1 inner points = 257), with
``--chunk 8`` and a 3 h cap, from the same code snapshot (``dca04b5``) as those runs:

    f32         32 fantasies, 257 inner points      seeds 0, 3, 6, 7, 8, 9, 13, 18   (16494110)
    i1025       8 fantasies, 1025 inner points      the same seeds                    (16494111)
    f32_i1025   32 fantasies, 1025 inner points     seeds 0, 3, 6, 7                  (16494112)

Every arm of a seed starts from the same state, and a step whose choice (group and inputs) is the
same leaves the same state behind: the observation's noise is a fixed function of the inputs, the
refit's seed is the seed and step's, and the recommendation follows. So the base run (the long (a)
run of that seed, ``results_pkgfn/pk_lpbf/pkgfn/q1/pending_long_seed{S}.json.gz``) and a probe
run agree step for step until the first step where they choose differently. At step 1 the two
knowledge gradients are computed on the same models and candidates, so their values compare
directly; past the first difference the runs part and only their regret compares.

Every probe task died after 2 h 6 min to 2 h 23 min (00:47-01:04 UTC on 2026-12-18), when ORC's
/nobackup folder reached its file quota, so the probe is read from its logs, over the steps they
reached (0.7 to 3.5 full evaluations), with peak memory and hours from sacct
(``results_pkgfn/followup/died_dec18.json``).

Reads ``results_pkgfn/followup/pk_probe/`` (fetched by ``fetch_pkgfn.sh`` with ``DEST``) and
writes ``results_pkgfn/followup/probe_tables.md`` and ``probe_summary.json``. Run from the repo
root::

    python -m benchmarks.partial_kgfn.orc.pkgfn_probe
"""

from __future__ import annotations

import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.orc import pkgfn_analyze as P  # noqa: E402

HERE = Path(__file__).resolve().parent
BASE = HERE / "results_pkgfn" / "pk_lpbf"
PROBE = HERE / "results_pkgfn" / "followup" / "pk_probe"
OUT = HERE / "results_pkgfn" / "followup"
VARIANTS = {"f32": "32 fantasies, 257 inner points", "i1025": "8 fantasies, 1025 inner points",
            "f32_i1025": "32 fantasies, 1025 inner points"}
ARRAYS = {"f32": "16494110", "i1025": "16494111", "f32_i1025": "16494112"}
DIED = OUT / "died_dec18.json"  # sacct's record of the probe tasks (they died at /nobackup's file quota)
BUDGETS = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)


def load_json(path: Path) -> dict | None:
    if path.exists():
        return json.loads(gzip.decompress(path.read_bytes()))
    plain = path.with_suffix("")  # .json
    return json.loads(plain.read_text()) if plain.exists() else None


def load_variant(tag: str) -> dict[int, dict]:
    """The probe's results, or for a run that has not written one, its log's steps."""
    out = {}
    for f in sorted((PROBE / "pkgfn" / "q1").glob(f"pending_{tag}_seed*.json*")):
        seed = int(f.name.split(".json")[0].rsplit("_seed", 1)[1])
        out[seed] = load_json(f) if f.suffix == ".gz" else json.loads(f.read_text())
    for f in sorted((PROBE / "logs" / "pkgfn").glob(f"pending_q1_saas_{tag}_seed*.log")):
        seed = int(f.stem.rsplit("_seed", 1)[1])
        if seed not in out:
            text = f.read_text()
            hist = [{"batch": int(m.group(2)), "group": m.group(3), "kg_per_cost": float(m.group(4)),
                     "cost": float(m.group(5)), "regret_recommended": float(m.group(6)) or P.LOG_ZERO,
                     "regret_refined": float(m.group(7)) or P.LOG_ZERO, "acq_seconds": float(m.group(8)),
                     "fit_seconds": float(m.group(9))} for m in P.STEP.finditer(text)]
            if hist:
                out[seed] = {"history": hist, "from_log": True, "truncated": True, "full_cost": 1051.0}
    return out


def same_step(a: dict, b: dict) -> bool:
    """The same choice: group and inputs (results files), or group, cost and both regrets (logs)."""
    if "own" in a and "own" in b:
        return a["group"] == b["group"] and a["parent"] == b["parent"] and np.allclose(a["own"], b["own"],
                                                                                       rtol=0, atol=1e-12)
    keys = ("regret_recommended", "regret_refined")
    return (a["group"] == b["group"] and round(a["cost"]) == round(b["cost"])
            and all(f"{a[k]:.4f}" == f"{b[k]:.4f}" for k in keys))


def first_difference(base: dict, probe: dict) -> int | None:
    hb, hp = P.steps_of(base), P.steps_of(probe)
    for i in range(min(len(hb), len(hp))):
        if not same_step(hb[i], hp[i]):
            return i + 1
    return None


def main() -> None:
    base = P.load_pkgfn("pending_long", "saas_long")
    summary, L = {}, ["# Issue 464 follow-up: a higher-fidelity knowledge gradient for pKGFN (a)", "",
                      "Written by `orc/pkgfn_probe.py`. Base: the full-budget (a) runs (8 fantasies, 257 inner points, "
                      "chunk 2). Probe: the same seeds from the same state with more fantasies or inner points, chunk 8, "
                      "a 3 h cap; every probe task died after 2 h 6 min to 2 h 23 min at /nobackup's file quota, so they "
                      "are read from their logs, with peak memory and hours from sacct (died_dec18.json). Budgets in full evaluations after the 16-point design (1051 each); d is the probe's "
                      "log10 regret minus the base run's, per seed (negative: the probe did better).", ""]
    died = json.loads(DIED.read_text())["tasks"] if DIED.exists() else []
    for tag, what in VARIANTS.items():
        runs = load_variant(tag)
        if not runs:
            continue
        sacct = {t["seed"]: t for t in died if t["array"] == ARRAYS[tag]}

        def hours(t: dict | None) -> float | None:
            if not t:
                return None
            h, m, sec = (int(x) for x in t["elapsed"].split(":"))
            return h + m / 60 + sec / 3600
        rows, s1, diffs, ratios, kg_rel = [], [], [], [], []
        for s, r in sorted(runs.items()):
            b = base.get(s)
            if b is None:
                continue
            hp, hb = P.steps_of(r), P.steps_of(b)
            n = len(hp)
            reach = hp[-1]["cost"] / 1051.0 - P.N_INIT if hp else 0.0
            fd = first_difference(b, r)
            diffs.append(fd)
            # step 1: same state, so the knowledge gradients compare directly
            if hp and hb:
                p1, b1 = hp[0], hb[0]
                s1.append({"seed": s, "same_group": p1["group"] == b1["group"], "same": same_step(b1, p1),
                           "kpc_ratio": p1["kg_per_cost"] / b1["kg_per_cost"] if b1["kg_per_cost"] else math.nan,
                           "base": b1["group"], "probe": p1["group"]})
                if "by_group" in p1 and "by_group" in b1:
                    for g, v in p1["by_group"].items():
                        w = b1["by_group"].get(g, {})
                        if v.get("n") and w.get("n") and v["kg_per_cost"] > 0 and w["kg_per_cost"] > 0:
                            kg_rel.append(abs(math.log10(v["kg_per_cost"] / w["kg_per_cost"])))
            # acquisition time against the base run's over the steps both made
            k = min(len(hp), len(hb))
            ratios += [hp[i]["acq_seconds"] / hb[i]["acq_seconds"] for i in range(k) if hb[i]["acq_seconds"] > 0]
            rows.append({"seed": s, "steps": n, "reach": reach, "first_difference": fd,
                         "acq_median": float(np.median([e["acq_seconds"] for e in hp])) if hp else None,
                         "acq_last": hp[-1]["acq_seconds"] if hp else None,
                         "fit_median": float(np.median([e["fit_seconds"] for e in hp])) if hp else None,
                         "peak_gib": (r.get("peak_rss_mb", math.nan) / 1024 if not r.get("from_log")
                                      else (sacct.get(s) or {}).get("max_rss_gib")),
                         "total_h": (r.get("total_seconds", math.nan) / 3600 if not r.get("from_log")
                                     else hours(sacct.get(s))),
                         "groups": {g: sum(e["group"] == g for e in hp) for g in P.GROUPS},
                         "groups_base_same_cost": {g: sum(e["group"] == g and e["cost"] <= hp[-1]["cost"] for e in hb)
                                                   for g in P.GROUPS} if hp else {}})
        reg = {}
        for key in ("regret_refined", "regret_recommended"):
            reg[key] = {}
            for n_full in BUDGETS:
                d = [P.value_at(runs[s], n_full, key) - P.value_at(base[s], n_full, key)
                     for s in sorted(runs) if s in base]
                d = np.array([x for x in d if not np.isnan(x)])
                if len(d):
                    reg[key][str(n_full)] = {"n": int(len(d)), "mean": float(d.mean()),
                                             "sd": float(d.std(ddof=1)) if len(d) > 1 else None,
                                             "probe_better": int((d < 0).sum()), "base_better": int((d > 0).sum()),
                                             "same": int((d == 0).sum())}
        summary[tag] = {"what": what, "runs": rows, "step1": s1, "regret": reg,
                        "acq_ratio_median": float(np.median(ratios)) if ratios else None,
                        "kg_per_cost_abs_log10_ratio_median_step1": float(np.median(kg_rel)) if kg_rel else None}
        nd = [x for x in diffs if x is not None]
        L += [f"## {tag}: {what} ({len(rows)} seeds)", "",
              f"- Step 1 (the same state): the same choice as the base run on {sum(x['same'] for x in s1)} of {len(s1)} "
              f"seeds, the same group on {sum(x['same_group'] for x in s1)}; chosen KG per unit cost, probe over base, "
              f"median {np.nanmedian([x['kpc_ratio'] for x in s1]):.2f}"
              + (f"; each group's best KG per unit cost differs from the base run's by a median factor of "
                 f"{10 ** summary[tag]['kg_per_cost_abs_log10_ratio_median_step1']:.2f}" if kg_rel else "") + ".",
              f"- First step where the probe chose differently: " + ", ".join(
                  f"seed {r_['seed']}: {r_['first_difference'] if r_['first_difference'] else 'none in ' + str(r_['steps']) + ' steps'}"
                  for r_ in rows) + (f" (median {np.median(nd):.0f})" if nd else "") + ".",
              f"- Acquisition time, probe over base over the steps both made: median {summary[tag]['acq_ratio_median']:.1f} times.",
              "- Groups chosen (probe; base over the same cost): " + ", ".join(
                  f"{g} {sum(r_['groups'][g] for r_ in rows)} ({sum(r_['groups_base_same_cost'].get(g, 0) for r_ in rows)})"
                  for g in P.GROUPS if sum(r_['groups'][g] + r_['groups_base_same_cost'].get(g, 0) for r_ in rows)) + ".",
              "", "| seed | steps | full evaluations reached | median acquisition s | last step's acquisition s | "
              "median NUTS s | peak memory, GiB | hours |", "|---|---|---|---|---|---|---|---|"]
        for r_ in rows:
            f = lambda v, fmt: "n/a" if v is None or (isinstance(v, float) and math.isnan(v)) else format(v, fmt)
            L.append(f"| {r_['seed']} | {r_['steps']} | {r_['reach']:.2f} | {f(r_['acq_median'], '.0f')} | "
                     f"{f(r_['acq_last'], '.0f')} | {f(r_['fit_median'], '.0f')} | {f(r_['peak_gib'], '.1f')} | "
                     f"{f(r_['total_h'], '.2f')} |")
        L += ["", "| score | " + " | ".join(f"d at {b}" for b in BUDGETS) + " |", "|---|" + "---|" * len(BUDGETS)]
        for key in ("regret_refined", "regret_recommended"):
            cells = []
            for n_full in BUDGETS:
                c = reg[key].get(str(n_full))
                cells.append("n/a" if not c else f"{c['mean']:+.2f} ({c['probe_better']}/{c['base_better']}/{c['same']} of {c['n']}"
                             + (f"; sd {c['sd']:.2f})" if c.get("sd") is not None else ")"))
            L.append(f"| {key.replace('regret_', '')} | " + " | ".join(cells) + " |")
        L += ["", "(probe better / base better / same of n seeds; sd: the per-seed differences' standard deviation)", ""]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "probe_tables.md").write_text("\n".join(L) + "\n")
    (OUT / "probe_summary.json").write_text(json.dumps(summary, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
