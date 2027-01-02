"""What fix 2 changes: the ``reuse`` and ``choice`` arms' incumbent takes each observed point's
measured D50 and apparent density.

At every saved state of a stored run: the incumbent before the fix (``incumbent``, the full
network's plug-in objective, which puts the upstream nodes' means in place of the readings) and
after it (``measured_incumbent``). At the states given with ``--decide``, also the next
evaluation each incumbent leads to: its kind, powder, log EI and point, with the run's own next
evaluation beside them.

From the repository root::

    python -m benchmarks.partial_kgfn.orc.fix_check.eifn_incumbent ARM SEED OUT.json [--decide B ...]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from types import SimpleNamespace

from benchmarks.partial_kgfn import eifn_lpbf as E
from benchmarks.partial_kgfn.orc.fix_check.eifn_states import read_lines, states
from benchmarks.partial_kgfn.saas_network import incumbent

STEPS = Path(__file__).resolve().parents[1] / "refactor_check" / "out" / "new" / "reuse" / "reuse" / "q1"


def decide(st, arm, seed, measured):
    """The next evaluation from state ``st``, with the incumbent after the fix or before it."""
    fixed = E.measured_incumbent
    if not measured:
        E.measured_incumbent = lambda models, X, Y: incumbent(models, st.prob, X)
    try:
        kind, info, x_new, r = E.next_evaluation(arm, st.models, st.prob, st.X, st.Y, st.powders, st.readings,
                                                 st.cost, (E.N_INIT + E.EVALS) * E.FULL, 1000 * seed + st.b + 1,
                                                 SimpleNamespace(**E.SETTINGS))
    finally:
        E.measured_incumbent = fixed
    return {"kind": kind, "powder": st.powders.shape[0] if kind == "new" else r["powder"],
            "best_f": info["best_f"], "log_ei_new": info.get("log_ei_new"), "log_ei_reuse": info.get("log_ei_reuse"),
            "x": (x_new if kind == "new" else r["x"]).tolist()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("arm")
    ap.add_argument("seed", type=int)
    ap.add_argument("out")
    ap.add_argument("--decide", type=int, nargs="*", default=[])
    a = ap.parse_args()
    t0 = time.time()
    path = STEPS / f"{a.arm}_seed{a.seed}.steps.jsonl.gz"
    lines = read_lines(path)
    rows, decisions = [], {}
    for st in states(path, a.arm, a.seed):
        before, after = incumbent(st.models, st.prob, st.X), E.measured_incumbent(st.models, st.X, st.Y)
        nxt = lines[st.b + 1]["record"] if st.b + 1 < len(lines) else {}
        rows.append({"b": st.b, "before": before, "after": after, "stored": nxt.get("best_f")})
        print(f"{a.arm} seed {a.seed} b {st.b}: incumbent {before:.5f} -> {after:.5f} (stored {nxt.get('best_f')})",
              flush=True)
        if st.b in a.decide:
            ln = lines[st.b + 1]
            decisions[st.b] = {"stored": {"kind": ln["kind"], "powder": ln["powder"], "x": ln["x"],
                                          "log_ei": ln["record"]["log_ei"]},
                               "before": decide(st, a.arm, a.seed, measured=False),
                               "after": decide(st, a.arm, a.seed, measured=True)}
            print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "x"} for k, v in decisions[st.b].items()}),
                  flush=True)
    d = [r["after"] - r["before"] for r in rows]
    summary = {"arm": a.arm, "seed": a.seed, "states": len(rows),
               "before_matches_stored": sum(r["before"] == r["stored"] for r in rows if r["stored"] is not None),
               "with_next": sum(r["stored"] is not None for r in rows),
               "mean_change": sum(d) / len(d), "largest_decrease": min(d), "largest_increase": max(d),
               "lower_after": sum(x < 0 for x in d), "seconds": time.time() - t0}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"summary": summary, "rows": rows, "decisions": decisions}, indent=1))
    print(json.dumps(summary), flush=True)
