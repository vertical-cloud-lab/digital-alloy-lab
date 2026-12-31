"""Review driver v2 (Dec 19): jan4_plan.py (the first attempt's driver, committed here with this review) with its inputs corrected for the $35k cap plan and the
Dec 18 round-2 buys, FT-1 (first coupons) added, and the five items the earlier review ranked higher costed one at a
time. Imports jan4_plan.py, break_plan.py and byu_orders.py unchanged and patches their inputs in memory.

Corrections to jan4_plan.py (each is a stated assumption, not a commitment):
- the cap plan's substitutes (budget-35k/out/order-now-cap.csv): FT-0's purge and the gas panel use G1b (the 86 L/min
  regulator and RMC-104, 6-12 working days) in place of G1, and G10c in place of G10d; FT-0's heat uses H2b's
  remaining lines (SL4848-VR-D, D1D20, contactor: 2-4) in place of H2; M4 (FT-0's spreader bar) is not bought;
- round 2 (Dec 18): the CN708, the HRP-600-24 and the M8 plug are bought; H2b, C5 and M1e still have lines to order
  on Jan 4 (H2b 2-4; C5's SDR-240-24 and DDR-30G-12 at the row's 5-9, or 2-4 from a distributor's own stock);
- FT-1 (first coupons): the progression network's upgrade (1 day), re-commission (1), powder layers (3) and coupons
  (2) = 7 working days (5 low, 10 high) after the latest of first tracks, FT-1's parts and FT-1's shop pieces; the
  BYU-built piston (A07-A16, the screw kit from China at 8-12 working days) plus 3 working days to make and fit it;
  the X-USBDC (pending; 5-10 working days from Zaber if not); the M8 cordset from Tameson (5-10, estimate);
- the gas panel (F0g) takes its hours after S2's full power: the greedy fill gives hours in ASSEMBLY's order, and the
  panel is off the critical path (no Jan 4 case moves; the Dec 17 check goes from Jan 20 back to Jan 15).

Also: late_date(step) finds the latest arrival for a step's parts (or 117 EB's stock, or the flat pieces) that moves
no state (the need-by dates of the Jan 4 list). Prints scenarios, what sets each step, the five items the review
ranked higher, gate floats and arrivals; writes nothing unless --json is given.

    python3 desktop-lpbf/fast-track/shop/jan4_v2.py [--json out.json] [--late]

Needs jan4_plan.py next to it. Standard library only.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import jan4_plan as J  # noqa: E402

B, O, D = J.B, J.O, J.D
J.setup_calendar()
BASE_ASM = copy.deepcopy(B.ASSEMBLY)

SUBST = {"G1": "G1b", "G10d": "G10c", "H2": "H2b"}
DROP = {"M4"}
for a in B.ASSEMBLY:
    a["parts"] = [SUBST.get(p, p) for p in a["parts"] if p not in DROP]
# the greedy fill gives hours in ASSEMBLY's order: put the gas panel (off the critical path) after S2's full power, so
# it doesn't take the hours S1's optics need (it moves the Dec 17 check from Jan 20 back to Jan 15; no Jan 4 case moves)
_f0g = next(a for a in B.ASSEMBLY if a["key"] == "F0g")
B.ASSEMBLY.remove(_f0g)
B.ASSEMBLY.insert([a["key"] for a in B.ASSEMBLY].index("F0a"), _f0g)

C5_LEAD = {"row": (5, 9), "stock": (2, 4)}
LEADS = {"H2b": (2, 4), "M1e": (5, 10), "G1b": None}     # None: the row's own lead
FT1_DAYS = {"best": 5, "mid": 7, "hi": 10}
PISTON = (8, 12)        # A14 from StepperOnline (China): the slowest piston line
PISTON_MAKE = 3         # working days to make the base plate and fit the piston (estimate)
XUSBDC = (5, 10)


def arr2(which="mid", pending=True, c5="row", **kw):
    out = J._arrivals0(which, pending, **kw)
    card = set().union(*[J.GROUPS[g] for g in kw.get("card", ())]) if kw.get("card") else set()
    back = set().union(*[J.GROUPS[g] for g in kw.get("dec17", ())]) if kw.get("dec17") else set()
    for i, ld in (("H2b", LEADS["H2b"]), ("M1e", LEADS["M1e"]), ("C5", C5_LEAD[c5])):
        r = J.ROW[i]
        if i in back:      # left on its Dec 17 date (the counterfactuals)
            continue
        if i in card:      # bought on the card on J.CARD_DAY: the vendor's lead from then
            w = O.when("Sterling's card", *ld, approve=J.CARD_DAY)
            out[i] = (J.rcv({"best": w["lo"], "mid": w["mid"], "hi": w["hi"]}[which]), J.rcv(w["hi"]))
            continue
        j = J.jan4_dates(r["via"], *ld)
        out[i] = (j[which], j["hi"])
    return out


J._arrivals0 = J.arrivals


def run2(which="mid", pending=True, c5="row", gates_shift=0, xom=None, card_day=None, approve=None,
         e1=None, l6=None, piston=None, **kw):
    """One scenario. gates_shift: working days added to every gate; xom: Xometry's five in hand on that date;
    card_day: the day a card order is placed (for card=(groups)); approve: the day Sterling approves the Jan 4 list
    (Dec 30: the office places it on Mon Jan 4; Jan 5: it places it Wed Jan 6); e1/l6: (lead lo, hi) if the pending
    box or HDR-150-15 order did not go through and is ordered with the Jan 4 list."""
    saved = (dict(J.GATES), J.XOMETRY_IN, J.CARD_DAY, J.JAN4)
    try:
        for k in J.GATES:
            J.GATES[k] = O.bd_fwd(J.GATES[k], gates_shift) if gates_shift else J.GATES[k]
        if xom:
            J.XOMETRY_IN = xom
        if card_day:
            J.CARD_DAY = card_day
        if approve:
            J.JAN4 = approve

        def patched(w="mid", p=True, closed=False, dec17=(), card=()):
            out = arr2(w, p, c5, closed=closed, dec17=dec17, card=card)
            if e1:
                j = J.jan4_dates("ME Orders", *e1)
                out["E1"] = (j[w], j["hi"])
            if l6:
                j = J.jan4_dates("ME Orders", *l6)
                out["L6"] = (j[w], j["hi"])
            return out
        J.arrivals = patched
        r = J.run(which=which, pending=pending, **kw)
    finally:
        J.GATES.clear()
        J.GATES.update(saved[0])
        J.XOMETRY_IN, J.CARD_DAY, J.JAN4 = saved[1], saved[2], saved[3]
        J.arrivals = J._arrivals0
    # FT-1: first coupons
    arr = r["arr"]
    pis = piston or PISTON
    jp = J.jan4_dates("ME Orders", *pis) if not approve else J.jan4_dates("ME Orders", *pis)
    piston_in = O.bd_fwd(jp[which], PISTON_MAKE)
    xu = arr.get("XUSBDC")
    if not pending:
        jx = J.jan4_dates("ME Orders", *XUSBDC)
        xu = jx[which]
    else:
        xu = D(2027, 1, 6)       # bought Dec 18 at Zaber: about Dec 28 - Jan 6, as C5's 48 V supply
    f = dict(F0c=(r["done"].get("F0c"), "first tracks"), pieces=(r["fin"].get("FT-1"), "FT-1's shop pieces"),
             piston=(piston_in, "the BYU-built piston (A07-A16 in, plus 3 days to make and fit)"),
             xusbdc=(xu, "the X-USBDC (the used stage's cable)"))
    for i in ("M1d", "C5", "M1e", "H2b", "G1b", "G10c", "G3b", "E7", "M3"):
        if i in arr:
            f[i] = (arr[i][0], i)
    c = sorted(((d, k, why) for k, (d, why) in f.items() if d), reverse=True)
    start = c[0][0]
    ft1 = O.bd_fwd(start, FT1_DAYS[which])
    r["FT1"] = ft1
    r["FT1_why"] = c[:5]
    return r


def F(d):
    return d.strftime("%a %b %-d") if d else "-"


STATE_KEY = {"S1": "S1c", "S2": "S2b", "FT-0": "F0c"}


def states(r):
    return dict(S1=r["done"].get("S1c"), S2=r["done"].get("S2b"), FT0=r["done"].get("F0c"), FT1=r["FT1"])


def row(label, r, ref=None):
    s = states(r)
    cells = []
    for k in ("S1", "S2", "FT0", "FT1"):
        d = s[k]
        if ref is not None:
            delta = J.bdays(states(ref)[k], d)
            cells.append(f"{F(d)} ({'+' if delta and delta > 0 else ''}{delta})")
        else:
            cells.append(F(d))
    return f"| {label} | " + " | ".join(cells) + " |"


def main():
    out = {}
    hdr = "| scenario | S1 done (checks) | S2 done (full power) | FT-0 first tracks | FT-1 first coupons |\n|---|---|---|---|---|"
    print("## A. Corrected re-run: S1, S2, FT-0 and FT-1 (working-day change against the corrected middle case)\n")
    print(hdr)
    mid = run2()
    hi = run2(which="hi")
    best = run2(which="best")
    S = [("middle: office places Tue Jan 5, middle leads (pending four through)", mid),
         ("high: office places Tue Jan 5, high leads", hi),
         ("best: office places Mon Jan 4, low leads", best),
         ("middle, approved before the break ends (office places Mon Jan 4)", run2(approve=D(2026, 12, 30))),
         ("middle, office backlog (places Wed Jan 6)", run2(approve=D(2027, 1, 5))),
         ("high, office backlog (places Wed Jan 6)", run2(which="hi", approve=D(2027, 1, 5))),
         ("middle, C5's 24 V supply from a distributor's stock (2-4)", run2(c5="stock")),
         ("middle, the pending four did NOT go through", run2(pending=False, e1=(3, 10), l6=(2, 4))),
         ("high, the pending four did NOT go through", run2(which="hi", pending=False, e1=(3, 10), l6=(2, 4))),
         ("middle, 350 EB takes in nothing Dec 19 - Jan 3 (only if every missed parcel is redirected to a carrier hold "
          "and collected)", run2(closed=True)),
         ("middle, high hours", run2(case=2)), ("high leads and high hours", run2(which="hi", case=2)),
         ("middle, Dec 17 plan's order dates (check)", run2(dec17=tuple(J.GROUPS)))]
    for lab, r in S:
        print(row(lab, r, mid))
        out[lab] = {k: str(v) for k, v in states(r).items()}
    print("\n## B. What sets each step (corrected middle case), latest constraints first\n")
    names = {a["key"]: a["short"] for a in B.ASSEMBLY}
    for k in J.KEYS:
        c = mid["why"][k][:4]
        print(f"- {k} ({names[k]}): done {F(mid['done'].get(k))}; starts no earlier than " +
              "; ".join(f"{F(d)} ({x})" for d, x in c))
    print(f"- FT-1 (first coupons): {F(mid['FT1'])} = 7 working days after the latest of: " +
          "; ".join(f"{F(d)} ({why})" for d, k, why in mid["FT1_why"]))
    print(f"- high case FT-1: {F(hi['FT1'])}, after: " + "; ".join(f"{F(d)} ({why})" for d, k, why in hi["FT1_why"][:3]))
    print("\nhigh case, what sets each step:")
    for k in ("S1a", "S1w", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b", "F0c"):
        c = hi["why"][k][:3]
        print(f"- {k}: done {F(hi['done'].get(k))}; " + "; ".join(f"{F(d)} ({x})" for d, x in c))
    print("\n## C. The five items the review ranked higher: working days each costs if deferred (+) or gained (-)\n")
    print(hdr)
    C = [("80/20 group on the card Dec 18 (the rest Jan 4)", run2(card=("80/20",), card_day=D(2026, 12, 18))),
         ("80/20 group on the card Mon Dec 28", run2(card=("80/20",), card_day=D(2026, 12, 28))),
         ("80/20 group on the card Mon Dec 28, C5's 24 V supply from a distributor's stock on Jan 4 (2-4)",
          run2(card=("80/20",), card_day=D(2026, 12, 28), c5="stock")),
         ("80/20 group on the card Fri Jan 1 - Sun Jan 3 (80/20 has it Mon Jan 4)",
          run2(card=("80/20",), card_day=D(2027, 1, 1))),
         ("80/20 + bench + cabinet electronics + AutomationDirect cabinet on the card Fri Jan 1 - Sun Jan 3",
          run2(card=("80/20", "bench", "cabinet electronics", "AutomationDirect cabinet"), card_day=D(2027, 1, 1))),
         ("those four groups on the card Mon Dec 28",
          run2(card=("80/20", "bench", "cabinet electronics", "AutomationDirect cabinet"), card_day=D(2026, 12, 28))),
         ("80/20, bench, cabinet electronics, AD cabinet, flat-cut, gas panel on the card Mon Dec 28",
          run2(card=("80/20", "bench", "cabinet electronics", "AutomationDirect cabinet", "flat-cut vendors",
                     "gas panel"), card_day=D(2026, 12, 28))),
         ("box (E1) not through, Jan 4 order, 3-10 days", run2(e1=(3, 10))),
         ("box (E1) not through, backordered: 15-25 days", run2(e1=(15, 25))),
         ("box (E1) not through, high leads", run2(which="hi", e1=(3, 10))),
         ("HDR-150-15 (L6) not through, Jan 4 order 2-4", run2(l6=(2, 4))),
         ("H2b's SL4848-VR-D gone: fallback SL4848-VR, assumed 3-8", None),
         ("X-USBDC not through (FT-1 only)", run2(pending=False)),
         ("Xometry's five on a Jan 4 order, standard tier (in hand about Jan 15, estimate)",
          run2(xom=D(2027, 1, 15))),
         ("Xometry's five on a Jan 4 order, economy tier (about Jan 25, estimate)", run2(xom=D(2027, 1, 25)))]
    LEADS_SAVE = dict(LEADS)
    for lab, r in C:
        if r is None:
            LEADS["H2b"] = (3, 8)
            r = run2()
            LEADS.update(LEADS_SAVE)
        print(row(lab, r, mid))
        out[lab] = {k: str(v) for k, v in states(r).items()}
    for lab, kw in (("80/20 on the card Dec 18", dict(card=("80/20",), card_day=D(2026, 12, 18))),
                    ("four groups on the card Fri Jan 1", dict(card=("80/20", "bench", "cabinet electronics",
                                                                     "AutomationDirect cabinet"), card_day=D(2027, 1, 1)))):
        r = run2(**kw)
        print(f"\n{lab}: what sets each step")
        for k in ("S1a", "S1w", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b", "F0c"):
            c = r["why"][k][:3]
            print(f"- {k}: done {F(r['done'].get(k))}; " + "; ".join(f"{F(d)} ({x})" for d, x in c))
    for cd in (D(2026, 12, 28), D(2027, 1, 1)):
        print(f"\n## C2. Card on {F(cd)}: groups added greedily by first-tracks days gained (corrected middle case)\n")
        print("| step | group added | Dec 17 list price of the group | S1 | S2 | FT-0 | FT-1 | first-tracks days gained (total) |")
        print("|---|---|---|---|---|---|---|---|")
        chosen = []
        cand = [g for g in J.GROUPS if g not in ("chiller", "window", "everything else")]
        for step in range(1, len(cand) + 1):
            best_ = None
            for g in cand:
                if g in chosen:
                    continue
                r = run2(card=tuple(chosen + [g]), card_day=cd)
                key = (states(r)["FT0"], states(r)["S1"], J.cost(g))
                if best_ is None or key < best_[0]:
                    best_ = (key, g, r)
            _, g, r = best_
            chosen.append(g)
            s_ = states(r)
            print(f"| {step} | {g} | ${J.cost(g):,.0f} | {F(s_['S1'])} | {F(s_['S2'])} | {F(s_['FT0'])} | {F(s_['FT1'])} | "
                  f"{J.bdays(s_['FT0'], states(mid)['FT0'])} |")
        r = run2(card=tuple(chosen), card_day=cd)
        print("all on the card, what sets each step: " + "; ".join(
            f"{k} {F(r['done'].get(k))} <- {r['why'][k][0][1]}" for k in ("S1a", "S1w", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b", "F0c")))
    print("\n## D. Gates: how many working days each can slip before it moves a state (corrected middle and high)\n")
    for which, ref in (("mid", mid), ("hi", hi)):
        for g in list(J.GATES):
            base = J.GATES[g]
            k = 0
            while k < 40:
                J.GATES[g] = O.bd_fwd(base, k + 1)
                r = run2(which=which)
                J.GATES[g] = base
                if states(r)["FT0"] != states(ref)["FT0"] or states(r)["S1"] != states(ref)["S1"] or \
                        states(r)["S2"] != states(ref)["S2"]:
                    break
                k += 1
            print(f"- {which}: {g} assumed {F(base)}; slips up to {k} working days (to {F(O.bd_fwd(base, k))}) "
                  f"without moving S1, S2 or first tracks")
        for lab, cool in (("chiller and booster", "COOL"),):
            base = J.COOL["jan4"]
            k = 0
            while k < 40:
                J.COOL["jan4"] = (O.bd_fwd(base[0], k + 1), O.bd_fwd(base[1], k + 1))
                r = run2(which=which)
                J.COOL["jan4"] = base
                if states(r)["S2"] != states(ref)["S2"] or states(r)["FT0"] != states(ref)["FT0"]:
                    break
                k += 1
            print(f"- {which}: {lab} assumed in and leak-tested {F(base[0])} (high {F(base[1])}); slips up to {k} "
                  f"working days without moving S2 or first tracks")
    print("\n## E. Arrivals that matter (corrected middle / high)\n")
    for i in ("E4", "L12", "B1", "B7", "C6b", "C6", "C2", "C3", "C5", "C4", "E1", "L6", "L7", "S1", "S5", "G1b",
              "G7", "G10", "H2b", "L8b", "DUMPFIT", "COOL", "M1d"):
        if i in mid["arr"]:
            print(f"- {i}: {F(mid['arr'][i][0])} / {F(hi['arr'][i][0])}")
    print("stock for 117 EB:", F(mid["stock"]), "/", F(hi["stock"]), "| flat pieces:",
          {k: F(v) for k, v in mid["vendor_in"].items()}, "| pieces done mid:", {k: F(v) for k, v in mid["fin"].items()},
          "| hi:", {k: F(v) for k, v in hi["fin"].items()})
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()


# ---- late dates: the latest a step's parts (or the stock, or the flat pieces) can arrive without moving a state ----
OVR = {"stock": None, "vendor": None}
_plan0 = B.plan


def _plan_ovr(*a, **k):
    if OVR["stock"]:
        B.STOCK_IN = OVR["stock"]
    if OVR["vendor"]:
        B.VENDOR_IN = dict(OVR["vendor"])
    return _plan0(*a, **k)


B.plan = _plan_ovr


def _probe_run(which, step, when):
    """run2 with a pseudo-part on `step` arriving on `when` (step 'STOCK': 117 EB's stock; 'FLAT': both flat vendors)."""
    if step == "STOCK":
        OVR["stock"] = when
        try:
            return run2(which=which)
        finally:
            OVR["stock"] = None
    if step == "FLAT":
        OVR["vendor"] = {"OSH Cut": when, "SendCutSend": when}
        try:
            return run2(which=which)
        finally:
            OVR["vendor"] = None
    for a in B.ASSEMBLY:
        if a["key"] == step:
            a["parts"].append("PROBE")
    old = J._arrivals0

    def ar(*x, **k):
        o = old(*x, **k)
        o["PROBE"] = (when, when)
        return o
    J._arrivals0 = ar
    try:
        return run2(which=which)
    finally:
        J._arrivals0 = old
        for a in B.ASSEMBLY:
            if "PROBE" in a["parts"]:
                a["parts"].remove("PROBE")


def late_date(step, which="mid", ref=None):
    """The latest arrival for `step`'s parts that leaves S1, S2 and FT-0 where `ref` has them."""
    ref = ref or run2(which=which)
    keep = (states(ref)["S1"], states(ref)["S2"], states(ref)["FT0"])
    d = D(2027, 1, 4)
    last = None
    while d <= D(2027, 2, 12):
        if O.byu_day(d):
            r = _probe_run(which, step, d)
            if (states(r)["S1"], states(r)["S2"], states(r)["FT0"]) != keep:
                break
            last = d
        d += dt.timedelta(days=1)
    return last


if __name__ == "__main__" and "--late" in sys.argv:
    for which in ("mid", "hi"):
        ref = run2(which=which)
        print(which, {k: str(late_date(k, which, ref)) for k in ["S1r", "S1a", "S1w", "F0g", "S1b", "S1c", "S2a", "S2b",
                                                                  "F0a", "F0b", "F0c", "STOCK", "FLAT"]})
