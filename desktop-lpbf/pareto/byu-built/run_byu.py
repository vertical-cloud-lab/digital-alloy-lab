"""Search the BYU-built space for issue 435: what fits in $35,000 of purchases.

Phase 1 screens every combination of the front's variables (the lasers the lab now plans, both cooling routes, every
bed, gas, powder, frame, window and circuit level) with the cheapest make-at-BYU levels, on purchases, function and
the safety gate (the gate runs on every design). Phase 2 takes the safe designs on or near the purchases-function
front and, for each, every choice of who makes the recoater and piston stages, the I/O node, the made parts' route
and the T3 pieces' route, and schedules each on student hours (byu.student_schedule). Three designs are picked:

  best:     the highest function with expected purchases <= $35,000 (ties: fewer weeks, then lower price);
  cheapest: the lowest expected purchases that still prints the E8 bars (the T3 bed); ties: higher function, then
            fewer weeks;
  knee:     the front's knee rule (nearest the ideal after scaling) on (-function, weeks, purchases) among the safe
            designs at or under $35,000.

    python run_byu.py            # writes out/phase1.csv.gz, out/phase2.csv, out/picks.json
    python run_byu.py --repick   # the picks again from out/phase2.csv (no new search)
"""
from __future__ import annotations

import csv
import gzip
import itertools
import json
import multiprocessing as mp
import os
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu as B  # noqa: E402

B.install()
S, E = B.S, B.E
OUT = HERE / "out"
WORKERS = 3                      # the request: at most 3 heavy workers at once
BUDGET = B.BUDGET

# Phase 1: the front's variables (restricted as README explains) with the cheapest BYU levels
P1 = dict(
    laser=["L1v1", "L1v2", "L1b", "L1q"],          # the lasers the lab now plans (issue 435)
    cooling=["loop", "chiller"],
    chamber=["box", "cube"],
    bed=list(S.LEVELS["bed"]),
    t3_route=["mix_cheap", "byu_shop", "na"],      # xometry and mix_fast cost more for days the students don't use
    t3_gas=list(S.LEVELS["t3_gas"]),
    d40_gas=list(S.LEVELS["d40_gas"]),
    piston=["byu_screw"],
    powder=list(S.LEVELS["powder"]),
    frame=list(S.LEVELS["frame"]),
    route=["byu_shop"],
    dump=["eksma", "ophir"],
    window=["d100", "d508"],
    circuits=["C", "A", "D"],
    field_eval=["prebooked"],
    site=["buy"],                                   # cb154: the room has no O2 monitor (inventory.csv)
    handling=["glove_bag", "glovebox"],             # cb154_glovebox: never bought (inventory.csv)
    cylinder=["wall"],
    pump=["yes", "no"],
    controls=["rtc4_refurb_pc"],                    # rtc4_lab_pc: no spare lab PC found (inventory.csv)
    monitoring=["deferred"],
    crew=["2"],
    recoater=["byu_belt"], frame_src=["cut_8020"], heater=["generic"], cab=["lean"], io=["opta"],
    shop=["students"], owned=["checked"], tax=["byu"], well=["cold"], edm=["pf"],
)
# Phase 2: who makes what
P2 = dict(recoater=["zaber", "byu_belt", "misumi_lx"], piston=["thorlabs", "byu_screw", "misumi_lx"],
          io=["pinode", "opta"], route=["outside", "byu_shop"], t3_route=["mix_cheap", "byu_shop"])
N_E8 = 10                        # phase 2 takes the phase-1 front, the N_E8 cheapest E8 designs, and for each laser
                                 # its best design under the budget and its cheapest E8 design


def designs1():
    names = list(P1)
    for combo in itertools.product(*[P1[k] for k in names]):
        d = dict(zip(names, combo), family="diy")
        las = S.LEVELS["laser"][d["laser"]].meta
        if las["cooling"] == "air" and d["cooling"] != "loop":
            continue                                # an air-cooled laser brings its own recirculator
        if d["bed"] not in ("t3", "d40_then_t3") and d["t3_route"] != "na":
            continue
        if d["bed"] in ("t3", "d40_then_t3") and d["t3_route"] == "na":
            continue
        ok, _ = S.feasible(d)
        if ok:
            yield d


def _ev1(d):
    try:
        o = B.evaluate(d, detail=False, schedule=False)
    except Exception as ex:  # noqa: BLE001
        return dict(design=d, error=repr(ex))
    return dict(design=d, function=o["function"], safety=o["safety"], purchases=o["purchases"],
                facility=o["price_facility"], front_weeks=o["front_weeks"])


def _ev2(d):
    try:
        o = B.evaluate(d, detail=False, schedule=True)
    except Exception as ex:  # noqa: BLE001
        return dict(design=d, error=repr(ex))
    return dict(design=d, function=o["function"], safety=o["safety"], purchases=o["purchases"],
                facility=o["price_facility"], weeks=o["weeks"], hours=o["hours"], split=o["hours_split"],
                date=o["date"], owned_checks=o["owned_checks"], front_weeks=o["front_weeks"])


def pmap(fn, ds, chunk=200):
    with mp.get_context("fork").Pool(WORKERS) as pool:
        return pool.map(fn, ds, chunksize=chunk)


def nondominated(F):
    F = np.asarray(F, dtype=float)
    order = np.lexsort(F.T[::-1])
    mask = np.zeros(len(F), dtype=bool)
    best = np.empty((0, F.shape[1]))
    for i in order:
        f = F[i]
        if len(best) and np.any(np.all(best <= f, axis=1) & np.any(best < f, axis=1)):
            continue
        mask[i] = True
        if not (len(best) and np.any(np.all(best == f, axis=1))):
            best = np.vstack([best, f])
    return mask


def e8(d):
    return d["bed"] in ("t3", "d40_then_t3")


def key(d):
    return json.dumps({k: d[k] for k in sorted(d)}, sort_keys=True)


def phase2_designs(skel):
    out = {}
    for sk in skel:
        names = [k for k in P2 if not (k == "t3_route" and not e8(sk))]
        for combo in itertools.product(*[P2[k] for k in names]):
            d = dict(sk, **dict(zip(names, combo)))
            ok, _ = S.feasible(d)
            if ok:
                out[key(d)] = d
    return list(out.values())


def write_csv(rows, path, extra=()):
    cols = list(P1) + ["function", "safety", "purchases_low", "purchases_exp", "purchases_high", "facility_exp"]
    cols += list(extra)
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            d = r["design"]
            row = [d.get(k, "") for k in P1] + [round(r["function"], 4), r["safety"],
                                                 *[round(x) for x in r["purchases"]], round(r["facility"][1])]
            for k in extra:
                v = r.get(k.split(":")[0])
                if k.startswith("weeks"):
                    row.append(round(r["weeks"][int(k[-1])], 1))
                elif k.startswith("hours"):
                    row.append(round(r["hours"][int(k[-1])]))
                else:
                    row.append(v)
            w.writerow(row)


def pick(res2):
    safe = [r for r in res2 if r["safety"] and "error" not in r]
    under = [r for r in safe if r["purchases"][1] <= BUDGET]
    best = max(under, key=lambda r: (round(r["function"], 4), -r["weeks"][1], -r["purchases"][1])) if under else None
    e8s = [r for r in safe if e8(r["design"])]
    cheap = min(e8s, key=lambda r: (round(r["purchases"][1]), -round(r["function"], 4), r["weeks"][1])) if e8s else None
    kn = None
    if under:
        F = np.array([[-r["function"], r["weeks"][1], r["purchases"][1]] for r in under])
        m = nondominated(F)
        fr = [r for r, ok in zip(under, m) if ok]
        Fa = np.array([[-r["function"], r["weeks"][1], r["purchases"][1]] for r in fr])
        lo, hi = Fa.min(0), Fa.max(0)
        span = np.where(hi - lo > 1e-9, hi - lo, 1.0)
        z = np.sqrt((((Fa - lo) / span) ** 2).sum(1))
        kn = fr[int(np.argmin(z))]
    return dict(best=best, cheapest_e8=cheap, knee=kn)


def write_picks(picks):
    js = {}
    for k, r in picks.items():
        if r:
            js[k] = dict(design=r["design"], function=r["function"], safety=r["safety"], purchases=r["purchases"],
                         facility=r["facility"], weeks=r["weeks"], hours=r["hours"], split=r["split"], date=r["date"],
                         owned_checks=r["owned_checks"])
            print(k, round(r["purchases"][1]), round(r["function"], 3), [round(w, 1) for w in r["weeks"]],
                  round(r["hours"][1]), flush=True)
    json.dump(js, open(OUT / "picks.json", "w"), indent=1)


def repick():
    """The picks from out/phase2.csv: each row's design rebuilt, the three picked, and the picks evaluated again."""
    rows = []
    with open(OUT / "phase2.csv") as f:
        for r in csv.DictReader(f):
            d = {k: r[k] for k in P1}
            d["family"] = "diy"
            rows.append(dict(design=d, function=float(r["function"]), safety=r["safety"] == "True",
                             purchases=(float(r["purchases_low"]), float(r["purchases_exp"]), float(r["purchases_high"])),
                             weeks=(float(r["weeks0"]), float(r["weeks1"]), float(r["weeks2"]))))
    picks = pick(rows)
    write_picks({k: (_ev2(r["design"]) if r else None) for k, r in picks.items()})


def main():
    if "--repick" in sys.argv:
        return repick()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    ds = list(designs1())
    print(f"phase 1: {len(ds)} designs", flush=True)
    res1 = [r for r in pmap(_ev1, ds) if "error" not in r]
    print(f"  evaluated in {time.time() - t0:.0f} s; safe {sum(r['safety'] for r in res1)}", flush=True)
    write_csv(res1, OUT / "phase1.csv.gz")
    safe = [r for r in res1 if r["safety"]]
    F = np.array([[r["purchases"][1], -r["function"]] for r in safe])
    m = nondominated(F)
    fr = sorted([r for r, ok in zip(safe, m) if ok], key=lambda r: r["purchases"][1])
    # phase 2's skeletons: the front (its ties included), the cheapest E8 designs, and each laser's best and cheapest
    skel = list(fr)
    e8f = sorted([r for r in safe if e8(r["design"])], key=lambda r: r["purchases"][1])
    skel += e8f[:N_E8]
    for las in P1["laser"]:
        mine = [r for r in safe if r["design"]["laser"] == las]
        und = [r for r in mine if r["purchases"][1] <= BUDGET]
        if und:
            skel.append(max(und, key=lambda r: (round(r["function"], 4), -r["purchases"][1])))
        me8 = [r for r in mine if e8(r["design"])]
        if me8:
            skel.append(min(me8, key=lambda r: r["purchases"][1]))
    seen, sk2 = set(), []
    for r in skel:
        k = key(r["design"])
        if k not in seen:
            seen.add(k)
            sk2.append(r["design"])
    print(f"  front {len(fr)} points; phase 2 skeletons {len(sk2)}", flush=True)
    ds2 = phase2_designs(sk2)
    print(f"phase 2: {len(ds2)} designs", flush=True)
    t1 = time.time()
    res2 = [r for r in pmap(_ev2, ds2, chunk=4) if "error" not in r]
    print(f"  scheduled in {time.time() - t1:.0f} s", flush=True)
    write_csv(res2, OUT / "phase2.csv", extra=("weeks0", "weeks1", "weeks2", "hours0", "hours1", "hours2"))
    write_picks(pick(res2))
    # the front of phase 2 (all safe designs) for the plot
    safe2 = [r for r in res2 if r["safety"]]
    F2 = np.array([[-r["function"], r["weeks"][1], r["purchases"][1]] for r in safe2])
    m2 = nondominated(F2)
    json.dump([dict(design=r["design"], function=r["function"], purchases=r["purchases"], weeks=r["weeks"],
                    hours=r["hours"], on_front=bool(ok)) for r, ok in zip(safe2, m2)],
              open(OUT / "phase2_safe.json", "w"))
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
