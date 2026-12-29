"""Audit 8: do the shop pieces and the assembly steps fit in the same people's hours?

schedule_model.py (this audit's activity network) gives every assembly step 16 person-hours a day and has each
state's shop pieces done a fixed number of working days after the stock lands, whatever else the same people are
doing. This check levels both kinds of work against ONE pool of person-hours a day and the shop's machine hours,
day by day, and reports how far first tracks moves.

Inputs:
- out/shop-hours.json: each shop piece's steps and expected hours (CAM, machine, bench), the design's own estimate,
  dumped from the repo's piece table (fab/out/hours.csv and shop/out/cnc-compare.csv through shop/jan4_plan.pieces():
  Xometry's five and SendCutSend's two CNC pieces are bench-only here, as the Jan 4 plan has them);
- the arrivals, gates and assembly steps of schedule_model.py (imported: it is this audit's own model).

The leveling rules are this audit's own (the repo's planner is not imported):
- a pool of people x hours a day from Mon Jan 4; the shop's machines from Wed Jan 6, 7 h a day each (5.5 h on a
  Tuesday), and one person-hour per machine-hour; the printer runs unattended (a quarter hour to start a print);
- CAM needs only people; a machine step needs the stock in hand; a bench step on a bought or flat-cut piece needs
  that vendor's delivery; a piece finished on one day can be used the next working day;
- an assembly step is ready when its predecessors finished on an earlier day, its parts are in, its gates are open
  and its state's shop pieces were finished on an earlier day; it can use the whole pool;
- two orders of work are tried and both are printed: shop pieces first (the repo's rule), and assembly first.

    python3 people_check.py out/shop-hours.json > out/people-check.md
"""
from __future__ import annotations

import datetime as dt
import json
import sys

import schedule_model as sm

D = dt.date
NRAND = 60           # random orders of work tried in the tables, besides the three fixed ones
MACHINES = ("ST-25Y", "VF-4", "DM-1", "Pro 404")
PRINTER = "H2D"
STATE_ORDER = ["S1", "S2", "FT-0", "FT-1", "FT-1T3"]
START = D(2027, 1, 4)
END = D(2027, 4, 30)
FT1_SHARE = 0.5      # share of the pool FT-1's upgrade takes between first tracks and first coupons (assumed)


def load(path):
    P = [p for p in json.load(open(path)) if p["state"] in STATE_ORDER]
    for p in P:
        # The repo's piece table still mills the T3 well block (MK-24) here. budget-35k/t3.md and the ledger have
        # it bought from Xometry with its bore (MK-24-S, bought Dec 18): a bench step only, once it is in hand.
        if p["pid"] == "MK-24":
            p.update(kind="vendor", vendor="Xometry (T3 block)", steps=[["hand", 0.25]])
    rank = {"ST-25Y": 0, "VF-4": 1, "DM-1": 2, "H2D": 3, "Pro 404": 4}

    def key(p):
        m = next((b for b, _ in p["steps"] if b in rank), "zz")
        return (STATE_ORDER.index(p["state"]), 0 if p["kind"] == "here" else 1, rank.get(m, 9), p["pid"])
    return sorted(P, key=key)


def level(P, people=4, hours=4.0, rule="shop", shop_factor=1.0, shop_high=False, cam_done=False, mach_cap=7.0,
          asm_case=1, model_kw=None, r=None, order=None):
    """Return dict(tracks, coupons, bars, pieces={state: first day usable}, steps={key: (start, done)}).
    r: a result of schedule_model.run() to take the arrivals and gates from (else it is run with model_kw).
    order: the assembly steps' keys in the order they get people when several are ready (default: STEPS order)."""
    if r is None:
        r = sm.run(**(model_kw or {}))
    arr, gates = r["arr"], r["gates"]
    powder_missing = r["p"].get("powder_missing")
    powder_late = [None]
    left = {}
    for p in P:
        f = (p["high"] if shop_high else 1.0) * shop_factor
        for i, (b, h) in enumerate(p["steps"]):
            left[(p["pid"], i)] = 0.0 if (cam_done and b == "CAM") else h * f
    piece_done = {}                      # pid -> day its last step finished
    asm_left = {s["key"]: float(s["hours"][asm_case]) for s in sm.STEPS}
    steps = sm.STEPS if order is None else sorted(sm.STEPS, key=lambda s: order.index(s["key"]))
    asm_start, asm_done = {}, {}
    state_avail = {}                     # state -> first working day its pieces can be used
    tracks = coupons_start = None

    def vendor_in(p):
        if p["pid"] == "E1 box":
            return arr["box"]
        if p["pid"] == "MK-24":
            return arr["t3block"]
        if p["vendor"] == "Xometry":
            return arr["xometry"]
        if p["kind"] == "vendor":
            return arr["flat"]
        if p["kind"] == "buy":
            return arr["ft0box"]
        return arr["stock"]

    d = START
    used_log = []
    while d <= END:
        if not sm.workday(d):
            d += dt.timedelta(days=1)
            continue
        pool = people * hours
        share_asm_after = None
        mcap = {m: (5.5 if d.weekday() == 1 else 7.0) * mach_cap / 7.0 for m in MACHINES}
        mcap[PRINTER] = 20.0
        # states whose pieces were all finished before today
        for st in STATE_ORDER:
            if st not in state_avail:
                pids = [p["pid"] for p in P if p["state"] == st]
                if pids and all(pid in piece_done and piece_done[pid] < d for pid in pids):
                    state_avail[st] = d

        def do_shop(states, budget):
            spent = 0.0
            for p in P:
                if p["state"] not in states or p["pid"] in piece_done:
                    continue
                for i, (b, h) in enumerate(p["steps"]):
                    k = (p["pid"], i)
                    if left[k] <= 1e-6:
                        continue
                    if budget - spent <= 0.01 and b != PRINTER:
                        break
                    if b == "CAM":
                        x = min(left[k], budget - spent)
                    elif b in MACHINES:
                        if d < sm.SHOP_OPENS or d < vendor_in(p) or mcap[b] <= 0.01:
                            break
                        x = min(left[k], budget - spent, mcap[b])
                        mcap[b] -= x
                    elif b == PRINTER:
                        if mcap[b] <= 0.01 or budget - spent < 0.25:
                            break
                        x = min(left[k], mcap[b])
                        mcap[b] -= x
                        left[k] -= x
                        spent += 0.25
                        if left[k] > 1e-6:
                            break
                        continue
                    else:   # bench
                        if d < vendor_in(p):
                            break
                        x = min(left[k], budget - spent)
                    left[k] -= x
                    spent += x
                    if left[k] > 1e-6:
                        break
                if all(left[(p["pid"], i)] <= 1e-6 for i in range(len(p["steps"]))):
                    piece_done[p["pid"]] = d
            return spent

        def do_asm(budget):
            spent = 0.0
            for s in steps:
                k = s["key"]
                if k in asm_done:
                    continue
                if any(a not in asm_done or asm_done[a] >= d for a in s["after"]):
                    continue
                if any(arr[x] > d for x in s["parts"] if not (x == "powder" and powder_missing)):
                    continue
                if any(sm.on_or_after(gates[g]) > d for g in s["gates"]):
                    continue
                if s["pieces"] and state_avail.get(s["pieces"], END) > d:
                    continue
                if k == "F0c" and powder_missing:
                    # as in schedule_model.py: found missing at the readiness check, ordered the next working day
                    if powder_late[0] is None:
                        lead = sm.PURCHASES["powder"]["lead"]
                        mid = lead[1] if len(lead) == 3 else -(-(lead[0] + lead[1]) // 2)
                        powder_late[0] = sm.add_wd(d, 1 + mid)
                    if d < powder_late[0]:
                        continue
                if budget - spent <= 0.01:
                    break
                x = min(asm_left[k], budget - spent)
                asm_start.setdefault(k, d)
                asm_left[k] -= x
                spent += x
                if asm_left[k] <= 1e-6:
                    asm_done[k] = d
            return spent

        path_states = ["S1", "S2", "FT-0"]
        if tracks is None:
            if rule == "shop":
                u = do_shop(path_states, pool)
                u += do_asm(pool - u)
            else:
                u = do_asm(pool)
                u += do_shop(path_states, pool - u)
            u += do_shop(["FT-1"], pool - u)
            u += do_shop(["FT-1T3"], pool - u)
            if "F0c" in asm_done:
                tracks = asm_done["F0c"]
        else:
            # after first tracks: FT-1's upgrade takes FT1_SHARE of the pool (assumed); the rest goes to the shop
            u = do_shop(["FT-1"], pool * (1 - FT1_SHARE))
            u += do_shop(["FT-1T3"], pool * (1 - FT1_SHARE) - u)
        used_log.append((d, u, pool))
        if tracks and "FT-1" in state_avail and "FT-1T3" in state_avail:
            break
        d += dt.timedelta(days=1)
    c = r["p"].get("case", 1)
    out = dict(tracks=tracks, pieces=dict(state_avail), steps={k: (asm_start.get(k), asm_done.get(k)) for k in asm_left},
               used=used_log)
    if tracks and "FT-1" in state_avail:
        piston_in = sm.add_wd(arr["piston"], sm.PISTON_MAKE)
        ft1_in = max(tracks, piston_in, arr["ft1parts"], state_avail["FT-1"])
        out["coupons"] = sm.add_wd(ft1_in, sm.FT1_DAYS[c])
        if "FT-1T3" in state_avail:
            t3_in = max(out["coupons"], state_avail["FT-1T3"], arr["t3block"], arr["g1b"])
            out["bars"] = sm.add_wd(t3_in, sm.T3_DAYS[c])
    return out


F = lambda x: x.strftime("%a %b %-d") if x else "not by Apr 30"

# Orders of work to try. A greedy fill is not the best possible plan, so the check takes the best of several: the
# steps as listed, the chain to first tracks first (box, FT-0, purge ahead of the scanner checks), and random ones.
CHAIN_FIRST = ["S1a", "S1r", "S1w", "S1b", "S2a", "F0a", "F0g", "F0b", "S1c", "S2b", "F0c"]
CHECKS_FIRST = ["S1r", "S1w", "S1a", "S1b", "S1c", "S2a", "S2b", "F0g", "F0a", "F0b", "F0c"]


def orders(n_random=0, seed=667):
    import random
    out = [None, CHAIN_FIRST, CHECKS_FIRST]
    rng = random.Random(seed)
    keys = [s["key"] for s in sm.STEPS]
    for _ in range(n_random):
        k = keys[:]
        rng.shuffle(k)
        out.append(k)
    return out


def best(P, n_random=0, **kw):
    """The earliest first tracks (then earliest bars) over the two rules and the orders of work."""
    top = None
    for rule in ("shop", "asm"):
        for o in orders(n_random):
            x = level(P, rule=rule, order=o, **kw)
            if not x["tracks"]:
                continue
            key = (x["tracks"], x.get("bars") or END)
            if top is None or key < top[0]:
                top = (key, x, rule, o)
    return top[1], top[2], top[3]


def main():
    P = load(sys.argv[1])
    base = sm.run()
    tot = {}
    for p in P:
        for b, h in p["steps"]:
            tot.setdefault(p["state"], {}).setdefault(b, 0.0)
            tot[p["state"]][b] += h
    print("## The hours (expected), from the design's own tables\n")
    print("| work | person-hours | of which |")
    print("|---|---:|---|")
    for st in STATE_ORDER:
        t = tot.get(st, {})
        ppl = sum(h for b, h in t.items() if b != PRINTER)
        print(f"| {st}'s shop pieces | {ppl:.1f} | " + ", ".join(f"{b} {h:.1f}" for b, h in sorted(t.items())) + " |")
    asm = sum(s["hours"][1] for s in sm.STEPS)
    shop3 = sum(h for st in STATE_ORDER[:3] for b, h in tot.get(st, {}).items() if b != PRINTER)
    print(f"| assembly and checks, S1a to first tracks (11 steps) | {asm:.0f} | low {sum(s['hours'][0] for s in sm.STEPS)}, "
          f"high {sum(s['hours'][2] for s in sm.STEPS)} |")
    print(f"| **to first tracks: shop pieces (S1, S2, FT-0) plus assembly** | **{shop3 + asm:.0f}** | "
          f"{(shop3 + asm) / 16:.1f} working days of four people at 4 h; {(shop3 + asm) / 8:.1f} of two |")
    n = sm.wd_between(D(2027, 1, 6), base["tracks"]) + 1
    print(f"\nFrom Wed Jan 6 to the model's first tracks ({F(base['tracks'])}) there are {n} working days: "
          f"{n * 16} person-hours of four people at 4 h, {n * 8} of two.\n")

    rows = [
        ("four people at 4 h a class day (the repo's plan; hours to confirm)", dict(people=4)),
        ("three people at 4 h", dict(people=3)),
        ("two people at 4 h (two of the four have confirmed days in the break, on issue 455; nobody has confirmed hours in the term)", dict(people=2)),
        ("four people, the CAM done before Jan 4", dict(people=4, cam_done=True)),
        ("four people, shop hours at each piece's high estimate", dict(people=4, shop_high=True)),
        ("four people, shop hours at twice the expected (first pieces by new machinists)", dict(people=4, shop_factor=2.0)),
        ("four people, each machine free half the day (3.5 h)", dict(people=4, mach_cap=3.5)),
        ("two people, shop hours at the high estimate", dict(people=2, shop_high=True)),
        ("four people, high assembly hours and high shop hours", dict(people=4, shop_high=True, asm_case=2)),
        ("no limit on people (a check of this script against schedule_model.py)", dict(people=40)),
    ]
    print("## First tracks with the shop and the assembly drawing on one pool of people\n")
    print(f"schedule_model.py's base, which does not share people: first tracks {F(base['tracks'])}, coupons "
          f"{F(base['coupons'])}, bars {F(base['bars'])}. Each row below is the best of {2 * (3 + NRAND)} orders of "
          "work (shop first or assembly first, with the steps taken as listed, chain first, checks first, and in "
          f"{NRAND} random orders); the last column gives the two plain greedy orders.\n")
    print("| people and hours | S1 pieces usable | S2 | FT-0 | first tracks | vs the base (wd) | first coupons | "
          "first bars | bars vs the base | plain greedy: shop first / assembly first |")
    print("|---|---|---|---|---|---:|---|---|---:|---|")
    res = {}
    for label, kw in rows:
        a = level(P, rule="shop", **kw)
        b = level(P, rule="asm", **kw)
        top, _, _ = best(P, n_random=NRAND, **kw)
        res[label] = top
        dv = sm.wd_between(base["tracks"], top["tracks"]) if top["tracks"] else None
        db = sm.wd_between(base["bars"], top.get("bars")) if top.get("bars") else None
        print(f"| {label} | {F(top['pieces'].get('S1'))} | {F(top['pieces'].get('S2'))} | "
              f"{F(top['pieces'].get('FT-0'))} | **{F(top['tracks'])}** | {dv:+d} | {F(top.get('coupons'))} | "
              f"{F(top.get('bars'))} | {db:+d} | {F(a['tracks'])} / {F(b['tracks'])} |")

    print("\n## The same, on the other inputs of section 6\n")
    alts = [
        ("round 6, the stock and the flat pieces on a card Tue Dec 29",
         dict(board_order=D(2026, 12, 29), card={"stock": D(2026, 12, 29), "flat": D(2026, 12, 29)})),
        ("the stock and the flat pieces on a card Tue Dec 29 (no frame, no board)",
         dict(card={"stock": D(2026, 12, 29), "flat": D(2026, 12, 29)})),
        ("the frame (80/20, Unistrut) alone on a card Tue Dec 29",
         dict(card={k: D(2026, 12, 29) for k in ("8020", "c6b", "unistrut")})),
        ("the stock, the flat pieces and the frame (80/20, Unistrut) on a card Tue Dec 29",
         dict(card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut")})),
        ("the same, and round 6",
         dict(board_order=D(2026, 12, 29),
              card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut")})),
        ("the same, and the bench, the cabinet's parts, the head's supplies and the cord (the basket of "
         "schedule_model.py's window table)",
         dict(board_order=D(2026, 12, 29),
              card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut", "bench", "anchors",
                                                 "ad_rails", "ad_cab", "c2", "c3c4", "c5", "l6", "l7", "cord")})),
        ("high leads (case 2 of the model)", dict(case=2)),
    ]
    print("| inputs | people | model without sharing | with one pool | difference (wd) |")
    print("|---|---|---|---|---:|")
    for label, mkw in alts:
        m = sm.run(**mkw)
        for ppl in (4, 2):
            top, _, _ = best(P, n_random=NRAND, people=ppl, model_kw=mkw, asm_case=mkw.get("case", 1))
            print(f"| {label} | {ppl} at 4 h | {F(m['tracks'])} | {F(top['tracks'])} | "
                  f"{sm.wd_between(m['tracks'], top['tracks']):+d} |")

    print("\n## The order of work against the first tests of the used parts\n")
    print("The order that reaches first tracks soonest is not the one that tests the used lens and laser soonest. "
          "S1c is the scan field with the guide beam (the lens's return window closes about Jan 22); S2b is full "
          "power into the dump, where the laser's power is measured (its guarantee ends about Jan 27).\n")
    print(f"Model without sharing: S1c done {F(base['done']['S1c'])}, S2b done {F(base['done']['S2b'])}, first tracks "
          f"{F(base['tracks'])}.\n")
    print("| people | order of the assembly steps | when both are ready | S1c done | S2b done | first tracks | first bars |")
    print("|---|---|---|---|---|---|---|")
    for ppl in (4, 3, 2):
        for name, o_ in (("as listed", None), ("the chain to first tracks first", CHAIN_FIRST),
                         ("the checks first", CHECKS_FIRST)):
            for rule_ in ("shop", "asm"):
                x = level(P, people=ppl, rule=rule_, order=o_)
                print(f"| {ppl} | {name} | {'shop' if rule_ == 'shop' else 'assembly'} first | "
                      f"{F(x['steps']['S1c'][1])} | {F(x['steps']['S2b'][1])} | {F(x['tracks'])} | {F(x.get('bars'))} |")

    a, rule, o = best(P, n_random=NRAND, people=4)
    print(f"\n## Day by day, four people at 4 h, the best order found ({'shop' if rule == 'shop' else 'assembly'} "
          f"first; steps: {', '.join(o) if o else 'as listed'}) (person-hours used of 16)\n")
    print("| day | used | steps under way |")
    print("|---|---:|---|")
    for d, u, pool in a["used"]:
        if a["tracks"] and d > a["tracks"]:
            break
        on = [k for k, (s, e) in a["steps"].items() if s and s <= d and (e is None or e >= d)]
        print(f"| {F(d)} | {u:.1f} | {', '.join(on) or '-'} |")
    busy = [(d, u, pool) for d, u, pool in a["used"] if not a["tracks"] or d <= a["tracks"]]
    print(f"\nUsed {sum(u for _, u, _ in busy):.0f} of {sum(p for _, _, p in busy):.0f} person-hours to first tracks; "
          f"{sum(1 for _, u, p in busy if u >= p - 0.01)} of {len(busy)} days are full.")


if __name__ == "__main__":
    main()
