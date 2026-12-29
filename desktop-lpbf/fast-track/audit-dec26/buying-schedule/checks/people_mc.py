"""Audit 8: the sampled schedule (schedule_mc.py) with the shop and the assembly on one pool of people.

schedule_mc.py samples leads, hours and the offices' answer times, but gives every step all the people it wants.
This script takes the same draws (same seed, same draw() and evaluate(), read from schedule_mc.py's own source) and
levels each one with people_check.level(): one pool of people at 4 h a class day, the shop's machine hours, and the
shop's hours scaled in each draw between the pieces' low and high estimates.

    python3 people_mc.py ../out/shop-hours.json [draws] > ../out/people-mc.md

Assumed, with no data behind it: the shop's hours in a draw are the expected hours times a factor drawn between the
hour-weighted low and high ratios of the pieces (triangular, peaked at 1). The number of people is not sampled: it is
the question, so each row fixes it.
"""
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import people_check as pc  # noqa: E402

# schedule_mc.py runs its studies when imported, so take only its definitions (everything above `def study`).
_src = open(os.path.join(HERE, "schedule_mc.py")).read().split("\ndef study(")[0]
_argv, sys.argv = sys.argv, [sys.argv[0]]
mc = {"__file__": os.path.join(HERE, "schedule_mc.py"), "__name__": "schedule_mc_defs"}
exec(compile(_src, "schedule_mc.py", "exec"), mc)
sys.argv = _argv
sm = mc["sm"]
pc.sm = sm          # one copy of the model for both scripts: evaluate() changes its tables in place


def main():
    P = pc.load(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    # hour-weighted low and high ratios of the pieces on the path
    path = [p for p in P if p["state"] in ("S1", "S2", "FT-0")]
    h = sum(x for p in path for _, x in p["steps"])
    lo = sum(p["low"] * x for p in path for _, x in p["steps"]) / h
    hi = sum(p["high"] * x for p in path for _, x in p["steps"]) / h
    rng = random.Random(mc["SEED"])
    worlds = [mc["draw"](rng) for _ in range(n)]
    rng2 = random.Random(mc["SEED"] + 1)
    factors = [rng2.triangular(lo, hi, 1.0) for _ in range(n)]
    day, back, pct = mc["day"], mc["back"], mc["pct"]
    F = sm.F
    print("## The sampled schedule with the shop and the assembly on one pool of people (people_mc.py)\n")
    print(f"{n} draws, the same seed and the same sampling as schedule_mc.py's study A (the board passes). The shop's "
          f"hours in each draw are the expected hours times a factor between {lo:.2f} and {hi:.2f} (the pieces' own "
          "low and high estimates, weighted by hours). Each row is the better of the two orders of work.\n")
    print("| actions | people at 4 h a class day | first tracks: middle | 10th to 90th | first bars: middle | "
          "10th to 90th | first tracks later than the model without sharing, mean (wd) |")
    print("|---|---|---|---|---|---|---:|")
    sets = (("none", "nothing changes before Jan 4", set()), ("all", "all five actions", set(mc["ALL"])))
    for key, label, acts in sets:
        base_t, base_b, res = [], [], {4: ([], []), 3: ([], []), 2: ([], [])}
        for w, f in zip(worlds, factors):
            r = mc["evaluate"](w, acts)
            base_t.append(day(r["tracks"]))
            base_b.append(day(r["bars"]))
            for ppl in res:
                best = None
                for rule in ("shop", "asm"):
                    x = pc.level(P, people=ppl, rule=rule, shop_factor=f, r=r)
                    if x["tracks"] and (best is None or x["tracks"] < best["tracks"]):
                        best = x
                res[ppl][0].append(day(best["tracks"]))
                res[ppl][1].append(day(best["bars"]) if best.get("bars") else day(pc.END))
        print(f"| {label} | not shared (schedule_mc.py) | {F(back(statistics.median(base_t)))} | "
              f"{F(back(pct(base_t, .1)))} to {F(back(pct(base_t, .9)))} | {F(back(statistics.median(base_b)))} | "
              f"{F(back(pct(base_b, .1)))} to {F(back(pct(base_b, .9)))} | |")
        for ppl, (t, b) in res.items():
            more = statistics.mean(x - y for x, y in zip(t, base_t))
            print(f"| {label} | {ppl} | {F(back(statistics.median(t)))} | {F(back(pct(t, .1)))} to "
                  f"{F(back(pct(t, .9)))} | {F(back(statistics.median(b)))} | {F(back(pct(b, .1)))} to "
                  f"{F(back(pct(b, .9)))} | {more:+.1f} |")
    mc["restore"]()


if __name__ == "__main__":
    main()
