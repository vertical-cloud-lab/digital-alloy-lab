"""One seed of one method on the lab calendar: the pilot's driver (and the future ORC task).

Methods: ``eifn-new``, ``eifn-choice``, ``pkgfn`` (option (a)), ``random``; ``--one-at-a-time``
makes a method wait until all its results are back before it chooses again. The problem is
``lpbf_calphad`` at ``--accuracy``, the starting set ``--plan`` at ``--grams`` per atomizer run,
the budget ``--budget`` dollars after the starting set and the horizon ``--days`` working days,
with the recommendation scored every ``--every`` days. ``--max-seconds`` stops a run early (the
pilot's time box); the output records how far it got.

    python -m benchmarks.partial_kgfn.composition.pilot --method pkgfn --seed 0 --out OUT
"""

from __future__ import annotations

import argparse
import json
import resource
import time
from pathlib import Path

import torch

from benchmarks.partial_kgfn.composition import lab_calendar as LC
from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition.cal_eifn import CalendarEIFN
from benchmarks.partial_kgfn.composition.cal_pkgfn import CalendarPKGFN

HERE = Path(__file__).resolve().parent
BUDGET = 25_224.0  # the stored runs' budget after the starting set (24 full passes of 1,051)
DAYS = 130.0  # 26 working weeks
EVERY = 5.0


class TimeBox:
    """Wraps a method so that ``simulate`` stops choosing after ``max_seconds``."""

    def __init__(self, method, max_seconds):
        self.m, self.t0, self.max_s = method, time.perf_counter(), max_seconds
        self.stopped_at = None

    def receive(self, b):
        self.m.receive(b)

    def checkpoint(self, t):
        self.m.checkpoint(t)

    def choose(self, cal):
        if time.perf_counter() - self.t0 > self.max_s:
            self.stopped_at = self.stopped_at if self.stopped_at is not None else cal.t
            return False
        return self.m.choose(cal)


def make(method, prob, seed, budget, f_star, settings, plan, grams, one_at_a_time):
    if method == "pkgfn":
        return CalendarPKGFN(prob, seed, budget, f_star, settings, plan, grams, one_at_a_time)
    arm = method.split("-", 1)[1] if method.startswith("eifn") else "random"
    return CalendarEIFN(prob, arm, seed, budget, f_star, settings, plan, grams, one_at_a_time)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", required=True, choices=["eifn-new", "eifn-choice", "pkgfn", "random"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--accuracy", default="medium")
    ap.add_argument("--plan", default="baseline")
    ap.add_argument("--grams", type=float, default=25.0)
    ap.add_argument("--budget", type=float, default=BUDGET)
    ap.add_argument("--days", type=float, default=DAYS)
    ap.add_argument("--every", type=float, default=EVERY)
    ap.add_argument("--one-at-a-time", action="store_true")
    ap.add_argument("--max-seconds", type=float, default=float("inf"))
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--settings", default="{}", help="JSON overrides of the method's SETTINGS")
    args = ap.parse_args(argv)
    torch.set_num_threads(args.threads)
    t0 = time.perf_counter()
    prob = L.CalphadLPBFNetwork(args.accuracy)
    f_star = L.optimum(prob, HERE / "out" / f"calphad_optimum_{args.accuracy}.json")["f"]
    m = make(args.method, prob, args.seed, args.budget, f_star, json.loads(args.settings), args.plan, args.grams,
             args.one_at_a_time)
    cal = LC.Calendar()
    box = TimeBox(m, args.max_seconds - (time.perf_counter() - t0))
    checks = [args.every * i for i in range(int(args.days // args.every) + 1)]
    n = LC.simulate(box, cal, args.days, checks)
    res = m.result()
    res.update({"method": args.method, "one_at_a_time": args.one_at_a_time, "accuracy": args.accuracy, "plan": args.plan,
                "grams": args.grams, "budget": args.budget, "days": args.days, "f_star": f_star, "n_actions": n,
                "stopped_at_day": box.stopped_at, "wall_seconds": time.perf_counter() - t0,
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, "threads": args.threads,
                "bookings": [{"what": b.what, "powder": b.powder, "start": b.start, "machine_end": b.machine_end,
                              "done": b.done} for b in cal.history]})
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = "-oaat" if args.one_at_a_time else ""
    (out / f"{args.method}{tag}_seed{args.seed}.json").write_text(json.dumps(res))
    last = res["checkpoints"][-1] if res["checkpoints"] else {}
    print(f"{args.method}{tag} seed {args.seed}: {n} actions, day {cal.t:.1f}, spent {m.led.spent:.0f}, "
          f"regret {last.get('regret', float('nan')):.4f}, wall {res['wall_seconds']:.0f} s, "
          f"peak {res['peak_rss_mb']:.0f} MB", flush=True)


if __name__ == "__main__":
    main()
