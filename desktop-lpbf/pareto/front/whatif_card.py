"""What BYU's card rule costs the T3 bed: three what-ifs on Xometry's two orders (not levels of the design space).

On the outside route Xometry makes $2,603 of the machine's parts, and every T3 route puts some or all of the T3 pieces
there too. Together they are over a card's $3,201 of goods, so `evaluate.card_rule` sends the T3 pieces a week later as
their own card order (or on a purchase order when they alone are over). This script re-evaluates the T3 designs that
could reach the front under three alternatives, rebuilds the front with the same objectives, and re-applies the
requirements check's picks:

  join     Xometry's made parts and T3 pieces go as one card order on day 0 (about $5,400 of goods: purchasing would
           have to allow it; the rule puts it on a PO)
  swap     the T3 pieces go first, on day 0, and Xometry's made parts a week later (each order under the limit)
  cardmix  the fastest mix kept on a card: MK-24 at Xometry's 21-day tier, $432 less than expedited, at the same
           arrival (the outsourced-parts run's quotes), so its share goes a week later as a card order, not on a PO

    python whatif_card.py      # after run_front.py: writes whatif_card.md and whatif_card.json

Every safe T3-first design on the outside routes is re-evaluated. A Ø40-then-T3 design needs its T3 pieces only after
the Ø40 coupons, so its expected weeks don't move; a seeded sample of them is re-evaluated to show it.
"""
from __future__ import annotations

import csv
import gzip
import json
import multiprocessing as mp
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SAMPLE = 300
MK24_SAVING = 432.0          # MK-24 at Xometry's 21-day tier against expedited (outsourced-parts run's quotes)
CASES = {
    "join": "Xometry's made parts and T3 pieces as one card order on day 0 (about $5,400 of goods)",
    "swap": "the T3 pieces first on day 0, Xometry's made parts a week later",
    "cardmix": "the fastest mix kept on a card (MK-24 at Xometry's 21-day tier, $432 less): a week later, not a PO",
}
CASE = None


def _setup(case):
    global CASE
    CASE = case
    sys.path.insert(0, str(HERE))
    import evaluate as E
    import space as S
    if case == "join":
        E.card_rule = lambda v, extra, arr: None if arr is None else tuple(arr)
    elif case == "swap":
        for key in ("v1", "v1_rush"):           # both outside routes have Xometry's made parts
            v = E.ROUTES[key]
            done = {}
            for r in v["rows"]:
                a = list(r.get("arr_eff") or r["arr"])
                if r["vendor"] == "Xometry":
                    a = [a[0] + E.STAGGER_WD, a[1] + E.STAGGER_WD]
                s = r["state"]
                done[s] = (max(done.get(s, (0, 0))[0], a[0]), max(done.get(s, (0, 0))[1], a[1]))
            for s in done:
                v["done"][s] = (max(v["done"][s][0], done[s][0]), max(v["done"][s][1], done[s][1]))
        E.card_rule = lambda vv, extra, arr: None if arr is None else tuple(arr)
    elif case == "cardmix":
        S.T3_VENDOR_USD["mix_fast"]["Xometry"] -= MK24_SAVING
        lo, hi = S.LEVELS["t3_route"]["mix_fast"].meta["usd"]
        S.LEVELS["t3_route"]["mix_fast"].meta["usd"] = (lo - MK24_SAVING, hi - MK24_SAVING)


def _eval(item):
    import evaluate as E
    pid, d = item
    r = E.evaluate(d)
    pf = r.get("price_facility", (0.0, 0.0, 0.0))
    return pid, dict(function=r["function"], weeks=list(r["weeks"]), price=list(r["price"]),
                     price_ex_facility=[r["price"][i] - pf[i] for i in range(3)])


def _nondom(F):
    keep = []
    for i in range(len(F)):
        dom = np.all(F <= F[i] + 1e-9, 1) & np.any(F < F[i] - 1e-9, 1)
        if not dom.any():
            keep.append(i)
    return keep


def evaluate_all(case, items):
    with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1), initializer=_setup, initargs=(case,)) as pool:
        return {pid: v for pid, v in (x for x in pool.map(_eval, items, chunksize=8) if x)}


def run_case(case, front, cands):
    new = evaluate_all(case, cands)
    rows = {r["id"]: dict(r) for r in front}
    pareto = {}
    for r in csv.DictReader(gzip.open(HERE / "pareto.csv.gz", "rt")):
        if r["id"] in new:
            pareto[r["id"]] = r
    for pid, v in new.items():
        r = dict(pareto[pid])
        # the sweep's own precision (run_front.write_pareto), so a design and its twin with the same score tie, as
        # they do in front.csv (comparing unrounded scores with the CSV's made T3-first designs look 0.00004 better)
        r["function_score"] = f"{v['function']:.4f}"
        r["weeks_low"], r["weeks_expected"], r["weeks_high"] = (f"{x:.2f}" for x in v["weeks"])
        for i, k in enumerate(("low", "expected", "high")):
            r[f"price_ex_facility_{k}_usd"] = f"{v['price_ex_facility'][i]:.0f}"
            r[f"price_{k}_usd"] = f"{v['price'][i]:.0f}"
        rows[pid] = r
    ids = list(rows)
    F = np.array([(-float(rows[k]["function_score"]), float(rows[k]["weeks_expected"]),
                   float(rows[k]["price_ex_facility_expected_usd"]) + 1e-6 * float(rows[k]["price_expected_usd"]))
                  for k in ids])
    fr = [ids[i] for i in _nondom(F)]
    Ff = F[[ids.index(k) for k in fr]]
    lo, hi = Ff.min(0), Ff.max(0)
    span = np.where(hi - lo > 1e-9, hi - lo, 1.0)
    within = [i for i, k in enumerate(fr) if float(rows[k]["weeks_expected"]) <= 6.0] or list(range(len(fr)))
    Z = (Ff[within] - lo) / span
    knee = fr[within[int(np.argmin(np.sqrt((Z ** 2).sum(1))))]]
    sys.path.insert(0, str(HERE))
    import evaluate as E
    import requirements_check as RQ
    rr = [rows[k] for k in fr]
    for r in rr:
        if "sub_scores" not in r:                 # front.csv has it; a pareto.csv.gz row has the s_ columns
            r["sub_scores"] = " ".join(f"{k}={r['s_' + k]}" for k in E.WEIGHTS)
    out = []
    for row in rr:
        T, _, _, _ = RQ.check(row)
        hard = [k for k, (s, _) in T.items() if RQ.KINDS[k] == "hard" and s == "fail"]
        out.append(dict(hard_fails=" ".join(hard), **{k: f"{s}: {t}" for k, (s, t) in T.items()}))
    picks = RQ.pick_with_requirements(rr, out)["picks"]
    old = {r["id"] for r in front}
    brief = lambda k: dict(function=round(float(rows[k]["function_score"]), 3),  # noqa: E731
                           weeks=[round(float(rows[k][c]), 2) for c in ("weeks_low", "weeks_expected", "weeks_high")],
                           price_ex_facility_expected=round(float(rows[k]["price_ex_facility_expected_usd"])))
    by_laser = {}                                 # each laser's fastest T3-first design (the README quotes L1c and L1)
    for k in sorted(new, key=lambda k: (float(rows[k]["weeks_expected"]), float(rows[k]["price_ex_facility_expected_usd"]))):
        if rows[k]["bed"] == "t3":
            by_laser.setdefault(rows[k]["laser"], k)
    return dict(case=CASES[case], evaluated=len(new), front=len(fr), knee=knee, picks=picks,
                t3_first_by_laser={lv: dict(id=k, **brief(k)) for lv, k in by_laser.items()},
                joined={k: brief(k) for k in fr if k not in old}, left=sorted(old - set(fr)),
                t3_first_best={k: brief(k) for k in sorted(new, key=lambda k: float(rows[k]["weeks_expected"]))[:4]
                               if rows[k]["bed"] == "t3"},
                pick_detail={role: brief(k) for role, k in picks.items()})


def main():
    sys.path.insert(0, str(HERE))
    import run_front as RF
    front = list(csv.DictReader(open(HERE / "front.csv")))
    t3first, d40t3 = {c: [] for c in CASES}, []
    for r in csv.DictReader(gzip.open(HERE / "pareto.csv.gz", "rt")):
        if r["safety_pass"] != "yes" or r["bed"] not in ("t3", "d40_then_t3") or r["t3_route"] not in (
                "xometry", "mix_cheap", "mix_fast") or not r["route"].startswith("outside"):
            continue
        item = (r["id"], {v: r[v] for v in RF.VARS})
        if r["bed"] == "d40_then_t3":
            d40t3.append(item)
            continue
        for c in CASES:                         # every T3-first design: no pre-filter
            if c == "cardmix" and r["t3_route"] != "mix_fast":
                continue
            t3first[c].append(item)
    # a Ø40-then-T3 design needs its T3 pieces only after the Ø40 coupons: check on a sample that its expected weeks
    # don't move in any case (the swap only delays its made parts, so it is left out there)
    import random
    sample = random.Random(0).sample(d40t3, min(SAMPLE, len(d40t3)))
    asrun = {pid: d for pid, d in sample}
    wk = {r["id"]: float(r["weeks_expected"]) for r in csv.DictReader(gzip.open(HERE / "pareto.csv.gz", "rt"))
          if r["id"] in asrun}
    d40_check = {}
    for c in ("join", "cardmix"):
        got = evaluate_all(c, sample if c == "join" else [x for x in sample if x[1]["t3_route"] == "mix_fast"])
        d40_check[c] = dict(n=len(got), max_weeks_change=round(max((abs(round(v["weeks"][1], 2) - wk[k])
                                                                   for k, v in got.items()), default=0.0), 3))
    cands = t3first
    res = {case: run_case(case, front, cands[case]) for case in CASES}
    res["candidates"] = {c: len(v) for c, v in cands.items()}
    res["d40_then_t3_sample"] = d40_check
    (HERE / "whatif_card.json").write_text(json.dumps(res, indent=1))
    r5 = lambda x: int(round(x / 500.0)) * 500  # noqa: E731
    base = json.loads((HERE / "requirements_summary.json").read_text())["picks"]["picks"]
    knee0 = json.loads((HERE / "summary.json").read_text())["knee"]
    L = ["# What BYU's card rule costs the T3 bed (three what-ifs)", "",
         "Generated by `whatif_card.py` from `front.csv` and `pareto.csv.gz`. Each case re-evaluates every safe "
         "T3-first design on the outside routes, rebuilds the front with the same objectives at the sweep's "
         f"precision, and re-applies the requirements check's picks. As run, the front has {len(front)} points.", "",
         "A Ø40-then-T3 design needs its T3 pieces only after the Ø40 coupons. On a sample of "
         f"{d40_check['join']['n']} of them, the expected weeks move by at most {d40_check['join']['max_weeks_change']} "
         f"with one Xometry order, and by at most {d40_check['cardmix']['max_weeks_change']} on the card-kept mix "
         f"({d40_check['cardmix']['n']} designs); the swap only delays their made parts.", ""]
    for case, r in res.items():
        if case in ("candidates", "d40_then_t3_sample"):
            continue
        L += [f"## {case}: {r['case']}", "",
              f"{r['evaluated']} T3-first designs re-evaluated; the front has {r['front']} points ({len(r['joined'])} join, "
              f"{len(r['left'])} leave). Knee: `{r['knee']}`" + (" (as run)." if r["knee"] == knee0 else "."), ""]
        if r["t3_first_best"]:
            L.append("Fastest T3-first designs: " + "; ".join(
                f"`{k}` {v['weeks'][1]:.2f} weeks, function {v['function']:.3f}, ${r5(v['price_ex_facility_expected']):,}"
                for k, v in list(r["t3_first_best"].items())[:2]) + ".")
            L.append("")
            bl = sorted(r["t3_first_by_laser"].items(), key=lambda kv: kv[1]["weeks"][1])
            L.append("The fastest T3-first design for each laser: " + "; ".join(
                f"{lv} {v['weeks'][1]:.2f} weeks (`{v['id']}`, function {v['function']:.3f}, "
                f"${r5(v['price_ex_facility_expected']):,})" for lv, v in bl) + ".")
            L.append("")
        L += ["| Pick (requirements applied) | As run | This case |", "|---|---|---|"]
        for role, pid in r["picks"].items():
            v = r["pick_detail"][role]
            L.append(f"| {role} | `{base.get(role, '')}` | `{pid}`: {v['weeks'][1]:.2f} weeks, function "
                     f"{v['function']:.3f}, ${r5(v['price_ex_facility_expected']):,} all-in |")
        if r["joined"]:
            L += ["", "Joined: " + ", ".join(f"`{k}` ({v['weeks'][1]:.2f} weeks)" for k, v in r["joined"].items())]
        if r["left"]:
            L += ["", "Left: " + ", ".join(f"`{k}`" for k in r["left"])]
        L.append("")
    (HERE / "whatif_card.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
