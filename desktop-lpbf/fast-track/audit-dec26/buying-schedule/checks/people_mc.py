"""Audit 8: the sampled schedule (schedule_mc.py) with the shop and the assembly on one pool of people.

schedule_mc.py samples leads, hours and the offices' answer times, but gives every step all the people it wants.
This script takes the same draws (same seed, same draw() and evaluate(), read from schedule_mc.py's own source) and
levels each one with people_check.level(): one pool of people at 4 h a class day, the shop's machine hours, and the
shop's hours scaled in each draw between the pieces' low and high estimates.

    python3 people_mc.py ../out/shop-hours.json 2000 > ../out/people-mc.md      (the stored file; the default is 1,000 draws)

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
          "low and high estimates, weighted by hours). Each row is the best of six orders of work (shop first or "
          "assembly first; the steps as listed, chain first, checks first).\n")
    print("| actions | people at 4 h a class day | first tracks: middle | 10th to 90th | first bars: middle | "
          "10th to 90th | first tracks later than the model without sharing, mean (wd) |")
    print("|---|---|---|---|---|---|---:|")
    sets = (("none", "nothing changes before Jan 4", set()), ("all", "all five actions", set(mc["ALL"])))
    # the first tests of the used lens (S1c) and laser (S2b) in each draw, all five actions taken
    LENS, LASER = sm.D(2027, 1, 22), sm.D(2027, 1, 27)
    tests = {"not shared": []}
    for key, label, acts in sets:
        base_t, base_b, res = [], [], {4: ([], []), 3: ([], []), 2: ([], [])}
        for w, f in zip(worlds, factors):
            r = mc["evaluate"](w, acts)
            base_t.append(day(r["tracks"]))
            base_b.append(day(r["bars"]))
            if key == "all":
                tests["not shared"].append((r["tests"]["S1c"], r["tests"]["S2b"], r["tracks"]))
            for ppl in res:
                best, _, _ = pc.best(P, people=ppl, shop_factor=f, r=r)
                res[ppl][0].append(day(best["tracks"]))
                res[ppl][1].append(day(best["bars"]) if best.get("bars") else day(pc.END))
                if key == "all":
                    st = best["steps"]
                    tests.setdefault((ppl, "the order with the earliest first tracks"), []).append(
                        (st["S1c"][1] or pc.END, st["S2b"][1] or pc.END, best["tracks"]))
                    alts = [pc.level(P, people=ppl, shop_factor=f, r=r, rule=rule, order=pc.CHECKS_FIRST)
                            for rule in ("shop", "asm")]
                    c = min(alts, key=lambda x: (x["steps"]["S2b"][1] or pc.END, x["tracks"] or pc.END))
                    tests.setdefault((ppl, "the checks on the used parts first"), []).append(
                        (c["steps"]["S1c"][1] or pc.END, c["steps"]["S2b"][1] or pc.END, c["tracks"] or pc.END))
        print(f"| {label} | not shared (schedule_mc.py) | {F(back(statistics.median(base_t)))} | "
              f"{F(back(pct(base_t, .1)))} to {F(back(pct(base_t, .9)))} | {F(back(statistics.median(base_b)))} | "
              f"{F(back(pct(base_b, .1)))} to {F(back(pct(base_b, .9)))} | |")
        for ppl, (t, b) in res.items():
            more = statistics.mean(x - y for x, y in zip(t, base_t))
            print(f"| {label} | {ppl} | {F(back(statistics.median(t)))} | {F(back(pct(t, .1)))} to "
                  f"{F(back(pct(t, .9)))} | {F(back(statistics.median(b)))} | {F(back(pct(b, .1)))} to "
                  f"{F(back(pct(b, .9)))} | {more:+.1f} |")
    print("\n### The first tests of the used lens and laser with people shared (all five sampled actions taken)\n")
    print("Share of draws in which the scan field is checked in the frame by Jan 22 (the lens's window) and the "
          "laser's power is measured by Jan 27 (its guarantee), and the middle date of first tracks.\n")
    print("| people at 4 h | order of work | lens checked by Jan 22 | laser's power measured by Jan 27 | "
          "first tracks, middle |")
    print("|---|---|---:|---:|---|")
    for k, v in tests.items():
        who, order = ("not shared (schedule_mc.py)", "-") if k == "not shared" else (str(k[0]), k[1])
        a = sum(1 for x in v if x[0] <= LENS) / len(v)
        b = sum(1 for x in v if x[1] <= LASER) / len(v)
        print(f"| {who} | {order} | {a:.0%} | {b:.0%} | {F(back(statistics.median(day(x[2]) for x in v)))} |")

    # What this week's card orders are worth once people are shared: the other four sampled actions taken, and
    # (a) nothing more on a card, (b) the shop stock, flat pieces and frame (schedule_mc.py's own action), (c) those
    # plus the bench, its anchors, the cabinet's parts and the laser's cord.
    wide = ("bench", "anchors", "ad_rails", "ad_cab", "c2", "c3c4", "c5", "cord")
    rows = {ppl: {"b": [], "c": [], "tb": [], "tc": []} for ppl in (4, 3, 2)}
    for w, f in zip(worlds, factors):
        variants = {}
        variants["a"] = mc["evaluate"](w, set(mc["ALL"]) - {"stock"})
        variants["b"] = mc["evaluate"](w, set(mc["ALL"]))
        pw = dict(variants["b"]["p"])
        pw["card"] = {**pw["card"], **{k: mc["CARD_DAY"] for k in wide}}
        variants["c"] = sm.run(**pw)
        for ppl in rows:
            t = {}
            for key, r in variants.items():
                t[key] = day(pc.best(P, people=ppl, shop_factor=f, r=r)[0]["tracks"])
            rows[ppl]["b"].append(t["a"] - t["b"])
            rows[ppl]["c"].append(t["a"] - t["c"])
    print("\n### What this week's card orders are worth with people shared\n")
    print("The other four sampled actions taken. Working days of first tracks saved against no stock, flat pieces or "
          "frame on a card (mean; share of draws in which first tracks moves earlier).\n")
    print("| people at 4 h | shop stock, flat pieces and frame on a card Dec 29 | those plus the bench, the "
          "cabinet's parts and the laser's cord |")
    print("|---|---|---|")
    for ppl, d in rows.items():
        sb = sum(1 for x in d["b"] if x > 0) / len(d["b"])
        sc = sum(1 for x in d["c"] if x > 0) / len(d["c"])
        print(f"| {ppl} | {statistics.mean(d['b']):.1f}; {sb:.0%} | {statistics.mean(d['c']):.1f}; {sc:.0%} |")
    mc["restore"]()


if __name__ == "__main__":
    main()
