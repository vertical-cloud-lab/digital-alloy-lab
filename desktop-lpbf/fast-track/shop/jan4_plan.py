"""Re-run break_plan.py's schedule for the situation on Sat Dec 19, 2026: what was bought on Dec 18 arrives on its
vendor's dates, and everything else is approved on Mon Jan 4, 2027 (the ME office's first day back).

A review driver, not a replacement for break_plan.py. It imports break_plan.py and byu_orders.py unchanged, then
replaces their inputs in memory:

- the calendar runs to Fri Feb 26 (break_plan.py stops on Jan 15), with Martin Luther King Jr. Day (Jan 18) and
  Presidents' Day (Feb 15) holidays, and everyone at a class day (4 h) on each BYU working day from Jan 6;
- arrivals(): each out/order-now.csv row gets byu_orders.when(via, lead, approve=Jan 4): the office places it on
  Tue Jan 5 (Mon Jan 4 in the best case), and the row's own lead time runs from then. Rows bought on Dec 18
  (budget-35k/bought.csv) keep the vendor's arrival window; the four pending buys (E1's box, L6's HDR-150-15, C3's
  eletechsup board, the X-USBDC) are in one case or the other;
- STOCK_IN (McMaster's stock for the pieces made in 117 EB), VENDOR_IN (OSH Cut's and SendCutSend's flat pieces)
  and the CNC pieces bought outside: Xometry's five bought pieces on Jan 6, MK-07 (not bought; PR 562 redraws it as
  port plate S) made in 117 EB with MK-07's hours, MK-09c and MK-09g from SendCutSend on a Jan 4 order or made here;
- the gates (the LSO, the 208/240 V circuit, cooling, EHS, the scan controller board's bench gate) become dated
  inputs, so S1's checks, S2's full power and first tracks are placed too. Their dates are this review's
  assumptions (GATES below), not anyone's commitment.

Counterfactuals: each group of deferred orders (80/20, the flat-cut vendors, AutomationDirect's cabinet order,
McMaster, the chiller, the window) put back on its Dec 17 date, one at a time, to see how many days its deferral
costs.

    python3 desktop-lpbf/fast-track/shop/jan4_plan.py [--json out.json]

Prints tables; writes nothing unless --json is given. Standard library only.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import break_plan as B  # noqa: E402
import byu_orders as O  # noqa: E402

D = dt.date
JAN4, DEC18 = D(2027, 1, 4), D(2026, 12, 18)
END = D(2027, 2, 26)
ROWS = list(csv.DictReader(open(B.OUT / "order-now.csv", newline="")))
ROW = {r["id"]: r for r in ROWS}

# Bought on Dec 18 (budget-35k/bought.csv: the vendor's window, low and high). L5b's place in the model is taken by
# A30, the scan controller boards (the RTC4 card was not bought).
BOUGHT = {"L1": (D(2026, 12, 28), D(2026, 12, 31)), "L3": (D(2026, 12, 22), D(2026, 12, 26)),
          "L4": (D(2026, 12, 22), D(2026, 12, 28)), "G5": (D(2026, 12, 23), D(2026, 12, 30)),
          "M1d": (D(2026, 12, 29), D(2026, 12, 30)), "L9": (D(2026, 12, 28), D(2026, 12, 31)),
          "L5b": (D(2027, 1, 4), D(2027, 1, 7))}
XOMETRY_IN = D(2027, 1, 6)          # MK-02a, MK-02b, MK-03, MK-04, MK-05: economy tier, "about Jan 6"
XOMETRY = ("MK-02a", "MK-02b", "MK-03", "MK-04", "MK-05")
# Pending on the evening of Dec 18: (lead low, high in BYU working days) if it went through on the card that night
PENDING = {"E1": (3, 10), "L6": (2, 4)}
# C3's slow line is the eletechsup board (6-10 working days). If that pending buy went through, the rest of the row
# is stock at Digi-Key and Digilent (2-4), ordered Jan 4.
C3_REST = (2, 4)
# Groups of deferred orders, by order-now.csv row. Every row not bought falls in exactly one group.
G8020 = {"E4", "B10", "L12", "C6b", "B2", "B9", "B5", "B3"}       # 80/20 lengths, brackets and the plates on them
GBENCH = {"B1", "B7", "B8"}                                        # the bench (freight), its anchors and inserts
GADC = {"C6", "C6-rails"}
GCAB = {"C2", "C3", "C4", "C5"}                                    # the cabinet's Pi, I/O, relays and 24 V supply
GGAS = {"G7", "G10", "G2"}                                         # valves and panel hardware not chosen; the argon
GMCM = {r["id"] for r in ROWS if r["vendor"].startswith("McMaster")} - GGAS - G8020
GWIN = {"L8b"}
GROUPS = {"80/20": G8020, "bench": GBENCH, "flat-cut vendors": {"H2c"}, "AutomationDirect cabinet": GADC,
          "cabinet electronics": GCAB, "McMaster": GMCM, "gas panel": GGAS, "window": GWIN, "chiller": {"COOL"}}
_named = set().union(*GROUPS.values())
GROUPS["everything else"] = {r["id"] for r in ROWS} - _named - {"L1", "L3", "L4", "L5b", "G5", "M1d", "L9"} | {"S1", "DUMPFIT"}
# Gates as dated inputs (assumptions; the Dec 17 plan says first tracks hold "only if the LSO, EHS and Facilities
# clear their parts by about Jan 11-13"). COOL: the chiller and booster in hand (budget-35k README: Jan 8-12 for a
# Jan 4 order) plus a day to build and leak-test the loop.
GATES = {"GATE-board": D(2027, 1, 12),      # the scan controller board's bench gate (issue 549)
         "GATE-LSO-guide": D(2027, 1, 11),  # the LSO's word on guide-laser work in CB 154
         "GATE-LSO-power": D(2027, 1, 13),  # the LSO's registration and SOP, and the 208/240 V circuit
         "GATE-EHS": D(2027, 1, 14)}        # EHS's review of the aluminum powder work
COOL = {"jan4": (D(2027, 1, 12), D(2027, 1, 13)), "dec17": (D(2027, 1, 12), D(2027, 1, 12))}
DUMP_FIT = (2, 4)      # A33-A35: the dump's lens (Edmund), fittings (AutomationDirect) and barbs (MSC), from Jan 4


def lead(r):
    if r["lead_bd_high"]:
        hi = int(float(r["lead_bd_high"]))
        return (int(float(r["lead_bd_low"])) if r["lead_bd_low"] else hi), hi
    if r["lead_assumed_bd"]:
        a, b = r["lead_assumed_bd"].split("-")
        return int(a), int(b)
    return None


def rcv(d, closed=False):
    """The first day 350 EB takes in packages, from d."""
    return O.nxt(d, lambda x: O.receives(x, "closed" if closed else "expected"), include=True)


def jan4_dates(via, lo, hi, heavy=False):
    w = O.when("ME Orders" if via == "Sterling's card" else via, lo, hi, approve=JAN4, heavy=heavy)
    return dict(best=w["best"], lo=w["lo"], mid=w["mid"], hi=w["hi"], placed=w["placed"])


CARD_DAY = D(2026, 12, 21)      # a card order placed on Mon Dec 21 (the counterfactual "buy it now")


def arrivals(which="mid", pending=True, closed=False, dec17=(), card=()):
    """id -> (date, high date). which: best (office places Jan 4, low lead), mid or hi (placed Jan 5).
    dec17: the groups left on their Dec 17 dates (the counterfactuals); card: the groups bought on the card on
    CARD_DAY instead (in hand on the first day 350 EB takes in packages)."""
    back = set().union(*[GROUPS[g] for g in dec17]) if dec17 else set()
    now = set().union(*[GROUPS[g] for g in card]) if card else set()
    out = {}
    for r in ROWS:
        i = r["id"]
        if r["group"] == "dropped":
            continue
        ld = lead(r)
        if i in back and r["in_hand_mid"]:
            out[i] = (D.fromisoformat(r["in_hand_mid"]), D.fromisoformat(r["in_hand_high"]))
            continue
        if ld is None:
            continue
        lo, hi = ld
        if i == "C3" and pending:
            lo, hi = C3_REST
        if i in now:
            w = O.when("Sterling's card", lo, hi, approve=CARD_DAY, heavy=bool(r["over_70_lb"]))
            out[i] = (rcv({"best": w["lo"], "mid": w["mid"], "hi": w["hi"]}[which], closed), rcv(w["hi"], closed))
            continue
        j = jan4_dates(r["via"], lo, hi, bool(r["over_70_lb"]))
        out[i] = (j[which], j["hi"])
    for i, (a, b) in BOUGHT.items():
        mid = a + (b - a) // 2
        out[i] = (rcv(a if which == "best" else (b if which == "hi" else mid), closed), rcv(b, closed))
    if pending:
        for i, (lo, hi) in PENDING.items():
            w = O.when("Sterling's card", lo, hi, approve=DEC18)
            out[i] = (rcv({"best": w["lo"], "mid": w["mid"], "hi": w["hi"]}[which], closed), rcv(w["hi"], closed))
    # break_plan.py's two overrides, on the new dates
    if "AutomationDirect cabinet" in dec17:
        out["C6-rails"] = (O.when("ME Orders", 1, 2)["mid"], None)
    elif "AutomationDirect cabinet" in card:
        out["C6-rails"] = (rcv(O.when("Sterling's card", 1, 2, approve=CARD_DAY)["mid"], closed), None)
    else:
        out["C6-rails"] = (jan4_dates("ME Orders", 1, 2)[which], None)
    # S1's interlock station: Digi-Key stock (2-4), with an in-stock 4-hole box in place of IDEC's (27 weeks)
    if "everything else" in dec17:
        out["S1"] = (B.PARTS_UNKNOWN_IN, None)
    else:
        out["S1"] = (jan4_dates("ME Orders", 2, 4)[which], jan4_dates("ME Orders", 2, 4)["hi"])
    # gates and cooling
    for k, v in GATES.items():
        out[k] = (v, v)
    c = COOL["dec17" if "chiller" in dec17 else "jan4"]
    out["COOL"] = (c[1] if which == "hi" else c[0], c[1])
    out["DUMPFIT"] = (jan4_dates("ME Orders", *DUMP_FIT)[which], jan4_dates("ME Orders", *DUMP_FIT)["hi"])
    if "everything else" in dec17:
        out["DUMPFIT"] = (JAN4, JAN4)
    return out


def setup_calendar():
    B.END = END
    B.HOLIDAYS[D(2027, 1, 18)] = "BYU holiday (Martin Luther King Jr. Day)"
    # Presidents' Day, Mon Feb 15, 2027 (hrs.byu.edu's holiday list; added Dec 19 by the review's check)
    B.HOLIDAYS[D(2027, 2, 15)] = "BYU holiday (Presidents' Day)"
    O.HOLIDAYS.add(D(2027, 2, 15))
    d = B.CLASSES
    while d <= END:
        if O.byu_day(d):
            for n in ("Chris", "Josh", "Audrey", "Ronnie"):
                B.PEOPLE[n][d] = B.CLASS_DAY
        d += dt.timedelta(days=1)


def gated_assembly():
    """break_plan.ASSEMBLY with each gate replaced by dated pseudo-parts."""
    out = []
    add = {"S1c": ["GATE-board", "GATE-LSO-guide"], "S2b": ["GATE-LSO-power", "COOL", "DUMPFIT"],
           "F0c": ["GATE-EHS"]}
    for a in B.ASSEMBLY:
        a = dict(a)
        if a["key"] in add:
            a["gate"] = ""
            a["parts"] = list(a["parts"]) + add[a["key"]]
        out.append(a)
    return out


def pieces(scs_cnc="jan4", which="mid", dec17=(), card=()):
    """The shop pieces: Xometry's five on their date, MK-07 made here, MK-09c and MK-09g from SendCutSend
    (ordered Jan 4, or on the Dec 17 date) or made here (scs_cnc='here')."""
    src = B.outsource_from_csv()
    for p in XOMETRY:
        src[p]["arrive"] = XOMETRY_IN
    src.pop("MK-07", None)
    flat17 = "flat-cut vendors" in dec17
    for p in ("MK-09c", "MK-09g"):
        if scs_cnc == "here" and not flat17:
            src.pop(p, None)
        elif "flat-cut vendors" in card:
            src[p]["arrive"] = O.when("Sterling's card", 3, 4, approve=CARD_DAY)["mid"]
        elif not flat17:        # SendCutSend CNC: about 3-4 business days from the order (the Dec 16 read)
            src[p]["arrive"] = jan4_dates("ME Orders", 3, 4)[which]
    return B.pieces_and_hours(src)


def run(which="mid", pending=True, closed=False, dec17=(), scs_cnc="jan4", case=1, gates=True, who=None, card=()):
    arr = arrivals(which, pending, closed, dec17, card)
    B.arrivals = lambda: arr
    B.CLOSED_350EB = False
    j = (lambda lo, hi: jan4_dates("ME Orders", lo, hi)[which])
    B.STOCK_IN = O.when("ME Orders", 1, 2)["mid"] if "McMaster" in dec17 else j(1, 2)
    if "McMaster" in card:
        B.STOCK_IN = rcv(O.when("Sterling's card", 1, 2, approve=CARD_DAY)["mid"], closed)
    if "flat-cut vendors" in dec17:
        B.VENDOR_IN = {"OSH Cut": O.bd_fwd(O.placed(O.APPROVE, "ME Orders"), 3),
                       "SendCutSend": O.when("ME Orders", 4, 7)["mid"]}
    elif "flat-cut vendors" in card:      # OSH Cut is will-call (no 350 EB); SendCutSend comes through 350 EB
        B.VENDOR_IN = {"OSH Cut": O.bd_fwd(CARD_DAY, 3),
                       "SendCutSend": rcv(O.when("Sterling's card", 4, 7, approve=CARD_DAY)["mid"], closed)}
    else:
        placed = JAN4 if which == "best" else O.placed(JAN4, "ME Orders")
        B.VENDOR_IN = {"OSH Cut": O.bd_fwd(placed, 2 if which == "best" else (4 if which == "hi" else 3)),
                       "SendCutSend": j(4, 7)}
    keep = B.ASSEMBLY
    B.ASSEMBLY = gated_assembly() if gates else keep
    P = pieces(scs_cnc, which, dec17, card)
    sessions, fin, rem, rows, done, waits = B.plan(P, "C", case, False, who)
    asm = B.ASSEMBLY
    B.ASSEMBLY = keep
    # what sets each step's start: the latest of its predecessors, its parts and its state's shop pieces
    why = {}
    for a in asm:
        c = [(B.bd_fwd(done[k], 1), f"after {k}") for k in a["after"] if k in done]
        c += [(arr[x][0], x) for x in a["parts"] if x in arr]
        if a["shop"] and fin.get(a["state"]):
            c.append((fin[a["state"]], f"{a['state']}'s shop pieces"))
        c.sort(reverse=True)
        why[a["key"]] = c
    last = {}
    for s in sessions:
        k = (s["state"], s["pid"])
        last[k] = max(last.get(k, s["date"]), s["date"])
    return dict(fin=fin, rem=rem, done=done, waits=waits, why=why, arr=arr, last=last, P=P,
                stock=B.STOCK_IN, vendor_in=dict(B.VENDOR_IN))


def f(d):
    return d.strftime("%a %b %-d") if d else "-"


KEYS = ["S1r", "S1a", "S1w", "F0g", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b", "F0c"]


def line(label, r):
    return f"| {label} | " + " | ".join(f(r["fin"].get(s)) for s in B.TO_FT1) + " | " + \
        " | ".join(f(r["done"].get(k)) for k in KEYS) + " |"


def header():
    return "| scenario | " + " | ".join(s + " pieces" for s in B.TO_FT1) + " | " + " | ".join(KEYS) + " |\n|" + \
        "---|" * (1 + len(B.TO_FT1) + len(KEYS))


def bdays(a, b):
    """BYU working days from a to b (negative if b is earlier)."""
    if a is None or b is None:
        return None
    s, lo, hi = (1, a, b) if b >= a else (-1, b, a)
    n, d = 0, lo
    while d < hi:
        d += dt.timedelta(days=1)
        if O.byu_day(d):
            n += 1
    return s * n


def cost(g):
    """What a group costs (out/order-now.csv's price_today_usd; the flat-cut pieces from out/routes.csv)."""
    tot = sum(float(ROW[i]["price_today_usd"] or 0) for i in GROUPS[g] if i in ROW)
    return tot


def main():
    setup_calendar()
    names = {a["key"]: a["short"] for a in B.ASSEMBLY}
    print("keys:", ", ".join(f"{k} = {names[k]}" for k in KEYS))
    ALL = tuple(GROUPS)
    base17 = run(dec17=ALL)
    print("\n## A. Scenarios (expected hours unless said; Chris, Josh, Audrey, Ronnie at 4 h a day from Jan 6)\n")
    print(header())
    S = [("Dec 17 plan's order dates, with the Dec 18 buys on their real dates (check)", dict(dec17=ALL)),
         ("actual: pending buys went through; office places Jan 5; middle leads", dict()),
         ("actual, pending buys did NOT go through", dict(pending=False)),
         ("actual, best: office places Jan 4, low leads", dict(which="best")),
         ("actual, high leads", dict(which="hi")),
         ("actual, high leads, pending not through", dict(which="hi", pending=False)),
         ("actual, MK-09c/g made in 117 EB instead of SendCutSend", dict(scs_cnc="here")),
         ("actual, 350 EB takes in nothing Dec 19 - Jan 3", dict(closed=True)),
         ("actual, low hours", dict(case=0)), ("actual, high hours", dict(case=2)),
         ("actual, gates not dated (as break_plan.py: gated steps not placed)", dict(gates=False))]
    res = {}
    for label, kw in S:
        res[label] = run(**kw)
        print(line(label, res[label]))
    act = res[S[1][0]]
    print("\n## B. What sets each step (actual, middle case): the latest constraints on its start\n")
    for k in KEYS:
        c = act["why"][k][:5]
        print(f"- {k} ({names[k]}): done {f(act['done'].get(k))}; starts no earlier than " +
              "; ".join(f"{f(d)} ({x})" for d, x in c))
    print("\nstock for 117 EB in:", f(act["stock"]), "| flat pieces in:", {k: f(v) for k, v in act["vendor_in"].items()})
    print("\n## C. Last shop pieces per state (actual, middle case)\n")
    for s in B.TO_FT1:
        ps = sorted(((d, pid) for (st, pid), d in act["last"].items() if st == s), reverse=True)[:6]
        print(f"- {s}: pieces done {f(act['fin'].get(s))}; last: " + ", ".join(
            f"{pid} {f(d)} ({act['P'][pid]['kind']}{' ' + act['P'][pid]['vendor'] if act['P'][pid]['vendor'] else ''})"
            for d, pid in ps))
    print("\n## D. One group at a time put back on its Dec 17 date: working days recovered (actual, middle case)\n")
    print("| group back on Dec 17's date | " + " | ".join(KEYS) + " |\n|" + "---|" * (1 + len(KEYS)))
    for g in GROUPS:
        r = run(dec17=(g,))
        print(f"| {g} | " + " | ".join(str(bdays(r["done"].get(k), act["done"].get(k))) for k in KEYS) + " |")
    print("\n## E. One group at a time deferred to Jan 4, every other group on Dec 17's dates: working days lost\n")
    print("| group deferred alone | " + " | ".join(KEYS) + " |\n|" + "---|" * (1 + len(KEYS)))
    for g in GROUPS:
        r = run(dec17=tuple(x for x in GROUPS if x != g))
        print(f"| {g} | " + " | ".join(str(bdays(base17["done"].get(k), r["done"].get(k))) for k in KEYS) + " |")
    print("| (all on Dec 17's dates) | " + " | ".join(f(base17["done"].get(k)) for k in KEYS) + " |")
    print("| (all deferred: actual) | " + " | ".join(f(act["done"].get(k)) for k in KEYS) + " |")
    print("\n## G. Buying on the card on Mon Dec 21 instead of Jan 4: greedy order by first-tracks days gained\n")
    print("| step | group added to the card | list price of the group | S1a | S1w | S1b | S2a | F0b | F0c | days gained on F0c (total) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    chosen, cur = [], act
    cand = [g for g in GROUPS if g not in ("chiller", "window")]
    for step in range(1, len(cand) + 1):
        best = None
        for g in cand:
            if g in chosen:
                continue
            r = run(card=tuple(chosen + [g]))
            key = (r["done"].get("F0c") or END, r["done"].get("S1b") or END, r["done"].get("S1a") or END)
            if best is None or key < best[0]:
                best = (key, g, r)
        _, g, r = best
        chosen.append(g)
        print(f"| {step} | {g} | ${cost(g):,.0f} | " + " | ".join(f(r["done"].get(k)) for k in ("S1a", "S1w", "S1b", "S2a", "F0b", "F0c")) +
              f" | {bdays(r['done'].get('F0c'), act['done'].get('F0c'))} |")
        cur = r
    for g in cand:
        r = run(card=(g,))
        print(f"| alone | {g} | ${cost(g):,.0f} | " + " | ".join(f(r["done"].get(k)) for k in ("S1a", "S1w", "S1b", "S2a", "F0b", "F0c")) +
              f" | {bdays(r['done'].get('F0c'), act['done'].get('F0c'))} |")
    print("\n## F. Arrivals by state (actual, middle and high), latest first\n")
    arr = act["arr"]
    for s in ("S1", "S2", "FT-0", "FT-1"):
        rows = sorted(((arr[r["id"]][0], r["id"]) for r in ROWS if r["first_needed_state"] == s and r["id"] in arr
                       and r["group"] != "wait"), reverse=True)
        print(f"- {s}: " + "; ".join(f"{i} {f(d)} (high {f(arr[i][1])})" for d, i in rows[:14]))
    if "--json" in sys.argv:
        p = sys.argv[sys.argv.index("--json") + 1]
        json.dump({lab: dict(fin={k: str(v) for k, v in r["fin"].items()},
                             done={k: str(v) for k, v in r["done"].items()},
                             arrivals={k: [str(v[0]), str(v[1])] for k, v in r["arr"].items()})
                   for lab, r in res.items()}, open(p, "w"), indent=1)


if __name__ == "__main__":
    main()
