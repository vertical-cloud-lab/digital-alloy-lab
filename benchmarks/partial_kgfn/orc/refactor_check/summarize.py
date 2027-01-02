"""The equivalence table of PR 468's refactor check, from the files ``fetch.py`` brought back (``out/``).

Each row compares the old code's output with the new code's, every number but timings: how many values,
how many differ, and the largest difference. "As stored" says whether the new code's run also repeats
the stored run it reproduces, over the same steps.

    python benchmarks/partial_kgfn/orc/refactor_check/summarize.py > table.md
"""

import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compare_runs import compare  # noqa: E402
from compare_states import compare as compare_state  # noqa: E402

OUT, ORC = HERE / "out", HERE.parent
TIMINGS = {"wall", "fit_seconds", "acq_seconds", "acq_seconds_log", "fit_seconds_log"}
KINDS = {"eifn_new": "EIFN `new`", "reuse": "EIFN `reuse`", "choice": "EIFN `choice`", "pk_a": "pKGFN (a)",
         "pk_d": "pKGFN (d)"}


def load(p):
    p = Path(p)
    with (gzip.open if p.suffix == ".gz" else open)(p, "rt") as f:
        return [json.loads(x) for x in f if x.strip()] if ".jsonl" in p.name else json.load(f)


def steps_file(a, b):
    """Two steps files line by line (draws, model states and records), timings aside."""
    return compare({"history": [{k: v for k, v in x.items() if k != "record"} for x in a] +
                    [{k: v for k, v in x["record"].items() if k not in TIMINGS} for x in a]},
                   {"history": [{k: v for k, v in x.items() if k != "record"} for x in b] +
                    [{k: v for k, v in x["record"].items() if k not in TIMINGS} for x in b]})


def row(name, results, stored=None):
    """One table row from ``compare`` results ``(values, different, largest difference, first)``."""
    n, nd, worst = sum(r[0] for r in results), sum(r[1] for r in results), max(r[2] for r in results)
    st = "" if stored is None else ("yes" if stored else "no")
    print(f"| {name} | {n:,} | {nd:,} | {worst:.3g} | {st} |")


print("| check | values compared | different | largest difference | as stored |")
print("|---|---|---|---|---|")
seeds = (0, 21, 47)
for side in ("new", "final"):
    label = "12a38f01" if side == "new" else "814eb801"
    for arm in ("new", "reuse", "choice"):
        pairs, same = [], []
        for s in seeds:
            if arm == "new":
                fo = OUT / f"old/eifn/eifn/q1/pending_sab_s025_seed{s}.json.gz"
                stored = ORC / f"results_pkgfn/pk_lpbf/eifn/q1/pending_sab_s025_seed{s}.json"
            else:
                fo = OUT / f"old/reuse/reuse/q1/{arm}_seed{s}.json.gz"
                stored = ORC / f"results_reuse/reuse/q1/{arm}_seed{s}.json.gz"
            fn = OUT / f"{side}/reuse/reuse/q1/{arm}_seed{s}.json.gz"
            if not (fo.exists() and fn.exists()):
                continue
            a, b = load(fo), load(fn)
            pairs.append(compare(a, b))
            if arm != "new":
                pairs.append(steps_file(load(str(fo).replace(".json.gz", ".steps.jsonl.gz")),
                                        load(str(fn).replace(".json.gz", ".steps.jsonl.gz"))))
            same.append(compare({"history": load(stored)["history"]}, {"history": b["history"]})[1] == 0)
        if pairs:
            row(f"EIFN `{arm}`, full budget, seeds {', '.join(map(str, seeds))} (new code {label})", pairs,
                all(same))
for tag, label, stored_name in (("pending_first12", "pKGFN (a), first 12 steps", None),
                                ("pending_point_first12", "pKGFN (d), first 12 steps", "pending_point_long")):
    pairs, same = [], []
    for s in seeds:
        fo, fn = OUT / f"old/pk/pkgfn/q1/{tag}_seed{s}.json.gz", OUT / f"new/pk/pkgfn/q1/{tag}_seed{s}.json.gz"
        if fo.exists() and fn.exists():
            b = load(fn)
            pairs.append(compare(load(fo), b))
            if stored_name:
                st = load(ORC / f"results_pkgfn/pk_lpbf/pkgfn/q1/{stored_name}_seed{s}.json.gz")
                same.append(compare({"history": st["history"][:13]}, {"history": b["history"][:13]})[1] == 0)
    if pairs:
        row(f"{label}, seeds {', '.join(map(str, seeds))}, 1 thread", pairs, all(same) if same else None)
pairs = []
for s in (0, 21):
    fo = OUT / f"old/pk2/pkgfn/q1/pending_first6_t2_seed{s}.json.gz"
    fn = OUT / f"new/pk2/pkgfn/q1/pending_first6_t2_seed{s}.json.gz"
    if fo.exists() and fn.exists():
        pairs.append(compare(load(fo), load(fn)))
if pairs:
    b = load(OUT / "new/pk2/pkgfn/q1/pending_first6_t2_seed0.json.gz")
    st = load(ORC / "results_pkgfn/pk_lpbf/pkgfn/q1/pending_long_seed0.json.gz")
    row("pKGFN (a), first 6 steps, seeds 0 and 21, 2 threads", pairs,
        compare({"history": st["history"][:7]}, {"history": b["history"][:7]})[1] == 0)
states = {}
# ss2: the EIFN new-powder states again, rows evaluated one at a time; ss3: the pKGFN (a) states at 2 threads
for folder in ("ss", "ss2", "ss3"):
    for fo in sorted((OUT / folder).glob("old_*.json.gz")):
        states[(fo.name[4:-8], folder == "ss3")] = (fo, fo.with_name("new_" + fo.name[4:]))
for (name, t2), (fo, fn) in sorted(states.items(), key=lambda kv: (kv[0][0].rsplit("_b", 1)[0], kv[0][1],
                                                                   int(kv[0][0].rsplit("_b", 1)[1]))):
    a, b = load(fo), load(fn)
    res = compare_state(a, b)
    n, nd = sum(v[0] for v in res.values()), sum(v[1] for v in res.values())
    worst = max(v[2] for v in res.values())
    if "stored_next_x" in b:
        same = b["next_x"] == b["stored_next_x"]
    elif "stored_next" in b:
        sn = b["stored_next"]
        mine = b["next_reuse"] if sn["kind"] == "reuse" else b.get("next_new")
        same = mine is not None and mine["x"] == sn["x"][:len(mine["x"])]
    else:
        same = all(s["stored"]["group"] == s["group"] and s["stored"]["own"] == s["own"] for s in b["steps"])
    kind, seed, step = name.rsplit("_s", 1)[0], *name.rsplit("_s", 1)[1].split("_b")
    label = f"saved state: {KINDS[kind]}, seed {seed}, step {step}" + (", 2 threads" if t2 else "")
    print(f"| {label} | {n:,} | {nd:,} | {worst:.3g} | {'yes' if same else 'no'} |")
