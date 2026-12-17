"""Winter-break build schedule, Dec 17, 2026 to Jan 15, 2027 (issue 455, from PR 466's shop plan).

Takes route.py's recommended mix (which machine makes each piece, and its hours) and lays the S1 -> FT-1 pieces, then
FT-1T3's and FT-1V's, onto the break's working days: who is in, which machine, the supervision each session needs, and
low / expected / high hours. It is a greedy day-by-day fill, not an optimizer:

- days: BYU working days only. BYU's HR holiday schedule closes Dec 24-25 and Dec 31 - Jan 1; Winter classes start
  Jan 6, 2027 (academiccalendar.byu.edu). Nobody works weekends.
- people: the availability windows on issue 455 (2026-12-16 and 17): Chris, Josh and Audrey on the break's working days
  (7 h), and everyone at a class day (4 h) from Jan 6, Ronnie included (an assumption). Jacob is in person on the
  hours he gave (issue 455, Dec 17 06:23 UTC): Thu Dec 17 afternoon, Fri Dec 18 and Mon Dec 21 any time, Tue Dec 22
  11:30-2; then remote Dec 23 - Jan 5, when he gets desk work only (CAM, and his fixed remote tasks). From Jan 6 he
  expects about 4 h a week (4 h a day at best), not yet on set days, so the plan leaves him out from Jan 6 and the
  scenarios show both. Carl and Gage are the open slot, scheduled in the variant that adds one extra person.
- machines: one person per machine at a time, at most 7.0 h of a machine a day (5.5 h on Tuesdays, when 117 EB closes
  10:30-noon). The Haas machines and the router run only on days 117 EB is open: in scenario C (the plan since the
  follow-up of 2026-12-16 23:11 UTC), not from Dec 18 to Jan 5. The H2D prints unattended.
- order: each state's pieces before the next state's (S1, S2, FT-0, FT-1, then FT-1T3 and FT-1V); within a state,
  queue.md's order, with FT-0's MK-06a and MK-04 first (the plate-and-rod's potting cures overnight). A piece's CAM comes
  before its first machine step, and its bench step after its last. In a shop day a person takes machine work first,
  then bench work, then CAM.
- arrivals, with BYU's ordering lag (byu_orders.py; Sterling's comment of 2026-12-17): Sterling approves on Thu Dec 17
  and the ME office places most orders on Fri Dec 18, so the vendor's lead time starts then. Metal stock in hand on
  Tue Dec 22 (McMaster); the OSH Cut flat pieces on Wed Dec 23 (will-call in Spanish Fork, about 3 business days); the
  SendCutSend sheet pieces on Wed Dec 30 (2-4 business days plus 2-3 days in transit). The CNC pieces cnc_compare.py
  buys outside (out/cnc-compare.csv) arrive on their own dates and become bench work then. Bench work can't start
  before a piece is in.
- assembly: each step once its parts are in (out/order-now.csv's middle in-hand date: approved Dec 17, placed by the
  office, then the middle of the lead time) and its state's pieces are done, in the hours the shop work leaves. With
  CLOSED_350EB, a part due while 350 EB takes in no packages (Dec 19 - Jan 3) is in on Mon Jan 4.

Scenarios: C (no shop Dec 18 - Jan 5; 117 EB at semester hours from Jan 6), with the CNC pieces bought as
out/cnc-compare.md says (the day-by-day plan), all made here, or with 101 CTB's Dec 21 favor session (Josh there all
day), or if 350 EB takes in no packages Dec 19 - Jan 3, or with Jacob from Jan 6 at 4 h a week (one block on Wednesdays,
or on Fridays) or 4 h a day; and A (117 EB open all break, everything made there: the plan
before the follow-up). Each at the expected hours
and at the low and high ones (finish dates only), with two, three or four people. Scenario B (117 EB closed Dec 19 -
Jan 3) is kept in lab_open() for reference.

    python3 desktop-lpbf/fast-track/shop/break_plan.py

Writes out/break-plan.csv, out/break-plan.ics, out/break-plan.json, out/break-days.md, out/break-summary.md and
out/break-scenarios.md, and refreshes the two tables in break-plan.md (the narrative that cites them). Reads
out/order-now.csv (order_list.py) for when the parts come, and out/cnc-compare.csv (cnc_compare.py) for the pieces
bought outside. Standard library only.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import route as R  # noqa: E402
import byu_orders as O  # noqa: E402

FT = HERE.parent
OUT = HERE / "out"
D = dt.date
START, END = D(2026, 12, 17), D(2027, 1, 15)   # through the first week and a half of Winter semester (from Jan 6)
# Follow-up of 2026-12-16 23:11 UTC: no shop access Dec 18 - Jan 5. 101 CTB has no paid staff over the break (one
# possible personal-favor session on Mon Dec 21, 7:30 am - 3:30 pm, with our own tooling); nobody will be in 117 EB.
NO_SHOP = (D(2026, 12, 18), D(2027, 1, 5))
CLASSES = D(2027, 1, 6)
HOLIDAYS = {D(2026, 12, 24): "BYU holiday (Christmas)", D(2026, 12, 25): "BYU holiday (Christmas)",
            D(2026, 12, 31): "BYU holiday (New Year)", D(2027, 1, 1): "BYU holiday (New Year)"}
STATES = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]
TO_FT1 = STATES[:4]
CNC = ("ST-25Y", "DM-1", "VF-4", "Pro 404")
PRINTER = "H2D"
MACH_CAP = 7.0          # hours of one machine in a day
MACH_CAP_TUE = 5.5      # 117 EB closes 10:30-noon on Tuesdays
PRINTER_CAP = 20.0
# Arrivals count BYU's ordering lag (byu_orders.py): approved Thu Dec 17, placed by the ME office Fri Dec 18
STOCK_IN = O.when("ME Orders", 1, 2)["mid"]    # McMaster stock, "Delivers tomorrow": Tue Dec 22
BOX_IN = D(2027, 1, 4)    # Saginaw box (E1): Solutions Direct gives no stock or lead text; out/order-now.csv's date
                          # (an assumed 3-10 business days) replaces this when it exists (box_in())
# S2's "box cut and fitted" (one working day in the progression network, flat/out/schedule_flat.md): the door's and
# walls' holes on the VF-4, then fitting. Hours are this plan's estimate: VF-4 4 h (3-6), bench 2 h (1.5-3).
BOX = dict(state="S2", name="the box's holes and fit (E1)", steps=[("VF-4", 4.0), ("hand", 2.0)],
           ratios=(0.75, 1.5), kind="here", vendor="", ops=["VF-4", "hand"])
# OSH Cut: about 3 business days from the office's Friday placement, will-call in Spanish Fork (not through 350 EB);
# SendCutSend's sheet pieces: 2-4 business days plus 2-3 in transit, then 350 EB
VENDOR_IN = {"OSH Cut": O.bd_fwd(O.placed(O.APPROVE, "ME Orders"), 3), "SendCutSend": O.when("ME Orders", 4, 7)["mid"]}

# hours each person can give on each date (issue 455, 2026-12-16): confirmed windows only
FULL, HALF, CLASS_DAY = 7.0, 3.5, 4.0
# Jacob's own hours (issue 455, Dec 17): Thu Dec 17 in the afternoon (117 EB closes at 5 pm: 1-5 pm), Tue Dec 22 11:30-2
AFTERNOON, DEC22_WINDOW = 4.0, 2.5


def days():
    d = START
    while d <= END:
        yield d
        d += dt.timedelta(days=1)


def workday(d):
    return d.weekday() < 5 and d not in HOLIDAYS


BREAK_DAYS = [D(2026, 12, 21), D(2026, 12, 22), D(2026, 12, 23), D(2026, 12, 28), D(2026, 12, 29), D(2026, 12, 30),
              D(2027, 1, 4), D(2027, 1, 5)]
# Winter semester from Jan 6: everyone has classes, so the plan assumes a class day (4 h) each, to confirm
TERM_DAYS = [D(2027, 1, 6), D(2027, 1, 7), D(2027, 1, 8), D(2027, 1, 11), D(2027, 1, 12), D(2027, 1, 13),
             D(2027, 1, 14), D(2027, 1, 15)]
PEOPLE = {
    # Dec 17-18 less the hour the bookings, the print set-up and the hand-off video take (FIXED below)
    "Chris": {D(2026, 12, 17): FULL - 1.0, D(2026, 12, 18): HALF - 0.5, D(2027, 1, 4): FULL, D(2027, 1, 5): FULL,
              **{d: CLASS_DAY for d in TERM_DAYS}},
    "Josh": {**{d: FULL for d in BREAK_DAYS}, **{d: CLASS_DAY for d in TERM_DAYS}},
    # follow-up of 2026-12-16 22:35 UTC: "in person a lot from Saturday, Dec 19", and remote too. Weekends are remote
    # work (FIXED below); her days and hours are this plan's assumption until she confirms them.
    "Audrey": {**{d: FULL for d in BREAK_DAYS}, **{d: CLASS_DAY for d in TERM_DAYS}},
    # issue 455: away from Dec 17 until Winter classes start, so in from Jan 6 (his hours are an assumption)
    "Ronnie": {d: CLASS_DAY for d in TERM_DAYS},
    # issue 455, 2026-12-17 05:36 UTC: CNC, toolpaths and manual machining; signed off on all of 117 EB's machines,
    # CAM in Fusion 360; a volunteer. His hours (issue 455, 2026-12-17 06:23 UTC): Thu Dec 17 afternoon, Fri Dec 18 and
    # Mon Dec 21 any time, Tue Dec 22 11:30-2, then remote work until Jan 5. Dec 17 less the two hours of the 101 CTB
    # rating and the 117 EB read-off, Dec 22 less the hour of his hand-off (FIXED below). From Jan 6: about 4 h a week
    # (4 h a day at best), days not set, so only in the scenarios (JACOB_TERM).
    "Jacob": {D(2026, 12, 17): AFTERNOON - 2.0, D(2026, 12, 18): FULL, D(2026, 12, 21): FULL,
              D(2026, 12, 22): DEC22_WINDOW - 1.0, **{d: FULL for d in BREAK_DAYS if d > D(2026, 12, 22)}},
}
# person -> the dates they work remotely: desk work only (CAM), no bench, machine or assembly sessions
REMOTE = {"Jacob": {d for d in BREAK_DAYS if d > D(2026, 12, 22)}}
CONFIRMED = ("Chris", "Josh", "Jacob")          # the windows given on issue 455 itself
AWAY = {}       # (date, person) -> hours taken by something outside the plan (set per scenario in main)
EXTRA = "open slot (Carl or Gage)"


def lab_open(d, scenario):
    if not workday(d):
        return False
    if scenario == "B":
        return d < D(2026, 12, 19) or d >= D(2027, 1, 4)
    if scenario == "C":       # the plan since the follow-up: no shop Dec 18 - Jan 5
        return not (NO_SHOP[0] <= d <= NO_SHOP[1])
    return True


SUPERVISION = {
    "ST-25Y": "117 EB open (semester hours from Jan 6); a 117 EB lab assistant runs or signs off the Haas. Outside "
              "posted hours: permission from the lab's supervisor or Dave Laws",
    "DM-1": "as ST-25Y", "VF-4": "as ST-25Y",
    "Pro 404": "117 EB open; router training (the booking site's 'no assistance needed')",
    "H2D": "none: the lab's printer, unattended; read its nozzle diameters first",
    "hand": "none beyond the lab's rules (no laser, no powder)",
    "CAM": "none (desk; anywhere)",
}
WHERE = {"ST-25Y": "117 EB", "DM-1": "117 EB", "VF-4": "117 EB", "Pro 404": "117 EB", "H2D": "lab printer",
         "hand": "lab bench", "CAM": "desk"}


def pieces_and_hours(outsource=None, skip=()):
    """Per piece: state, ordered steps [(bucket, expected h)], (low, high) ratios, kind and vendor (route.py's mix).
    outsource: {pid: dict(vendor, arrive, bench_h)} for the CNC pieces bought outside instead (cnc_compare.py): each
    becomes a vendor piece with only its bench step (deburr, hand taps, checks), which can't start before it arrives."""
    pieces = {p["pid"]: p for p in json.load(open(FT / "fab/out/pieces.json"))["pieces"]}
    hours = {r["pid"]: r for r in R.load_csv(FT / "fab/out/hours.csv")}
    flat = {r["pid"]: r for r in R.load_csv(FT / "flat/out/hours_flat.csv")}
    byu = {r["id"]: r for r in R.load_csv(FT.parent / "pareto/byu-built/make_buy.csv") if r["id"].startswith("MK-")}
    for r in R.load_csv(FT / "printed/out/slice.csv"):
        R.PRINT_H[r["piece"]] = R.fnum(r["hours_total"])
    out = {}
    for pid, p in pieces.items():
        rt, h = R.R[pid], hours[pid]
        b = byu.get(pid, {})
        kind, vendor, _ = R.recommended(pid, rt, b.get("decision", ""), b.get("outside_best", ""))
        split = R.split_hours(p, h, rt)
        exp = R.fnum(h["total_h"]) or 1e-9
        ratios = (R.fnum(h["low_h"]) / exp, R.fnum(h["high_h"]) / exp)
        if kind == "vendor" and pid in flat and rt["src"] != "out":
            fr = flat[pid]
            fe = R.fnum(fr["flat_expected_h"]) or 1e-9
            split = {"hand": fe}
            ratios = (R.fnum(fr["flat_low_h"]) / fe, R.fnum(fr["flat_high_h"]) / fe)
        ops = [o[0] for o in rt["ops"]]
        steps = []
        if split.get("CAM", 0) > 0.01:
            steps.append(("CAM", split["CAM"]))
        for m in dict.fromkeys(o for o in ops if o in CNC or o == PRINTER):
            if split.get(m, 0) > 0.01:
                steps.append((m, split[m]))
        if split.get("hand", 0) > 0.01:
            steps.append(("hand", split["hand"]))
        out[pid] = dict(state=p["state"], name=p["name"], steps=steps, ratios=ratios, kind=kind, vendor=vendor,
                        ops=ops)
    for pid, o in (outsource or {}).items():
        p = out[pid]
        out[pid] = dict(state=p["state"], name=p["name"], steps=[("hand", o["bench_h"])], ratios=(0.75, 1.5),
                        kind="vendor", vendor=o["vendor"], ops=["hand"], arrive=o["arrive"])
    for pid in skip:
        out.pop(pid, None)
    out["E1 box"] = BOX
    return out


# pieces that wait on a decision, as in order_list.py (OUTSIDE_WAIT): not ordered, so not scheduled
WAIT_PIECES = {**{f"MK-08{x}": "the feed piston (issue 422)" for x in "abcde"}, "MK-15d": "MON5 (acoustic emission)"}


def queue_order(P):
    """Pieces in build order: state, then queue.md's machine order, with FT-0's MK-06a and MK-04 first."""
    first = {"MK-06a": 0, "MK-04": 1}
    mach_rank = {"ST-25Y": 0, "VF-4": 1, "DM-1": 2, "H2D": 3, "Pro 404": 4}

    def key(pid):
        p = P[pid]
        m = next((s[0] for s in p["steps"] if s[0] in mach_rank), "zz")
        return (STATES.index(p["state"]), first.get(pid, 9), 0 if p["kind"] == "here" else 1,
                mach_rank.get(m, 9), pid)
    return sorted((pid for pid in P if P[pid]["kind"] != "buy" and pid not in WAIT_PIECES), key=key)


def schedule(P, scenario="A", case=1, extra=False, states=TO_FT1, who=None, pre=None):
    """Greedy fill. case: 0 low, 1 expected, 2 high; who: the people to use (default all of PEOPLE); pre: hours
    already taken, by (date, person) and (date, machine). Returns (sessions, finish date per state, leftover hours)."""
    pre = pre or {}
    order = [pid for pid in queue_order(P) if P[pid]["state"] in states]
    left = {}
    for pid in order:
        f = 1.0 if case == 1 else P[pid]["ratios"][0 if case == 0 else 1]
        for i, (b, h) in enumerate(P[pid]["steps"]):
            left[(pid, i)] = h * f
    done_on = {}          # (pid, i) -> date finished
    sessions = []
    finish = {}
    for d in days():
        if not workday(d):
            continue
        people = [(n, a[d] - pre.get((d, n), 0.0) - AWAY.get((d, n), 0.0)) for n, a in PEOPLE.items()
                  if d in a and (who is None or n in who)]
        if extra:
            people.append((EXTRA, (FULL if d < CLASSES else CLASS_DAY) - pre.get((d, EXTRA), 0.0)))
        mcap = defaultdict(lambda: MACH_CAP_TUE if d.weekday() == 1 else MACH_CAP)
        mcap[PRINTER] = PRINTER_CAP
        for m in CNC + (PRINTER,):
            mcap[m] -= pre.get((d, m), 0.0)
        for name, avail in people:
            t = avail
            prefs = ("CAM",) if d in REMOTE.get(name, ()) else ("machine", "CAM", "hand")
            while t > 0.01:
                pick = None
                # state by state (S1's pieces before S2's); within a state, machine time first (it is the scarce
                # thing on days 117 EB is open), then the CAM that unlocks it, then the bench. Remote days: CAM only
                for st, pref in [(st, pref) for st in states for pref in prefs]:
                    for pid in order:
                        p = P[pid]
                        if p["state"] != st:
                            continue
                        for i, (b, h) in enumerate(p["steps"]):
                            if left[(pid, i)] <= 1e-6:
                                continue
                            if any(left[(pid, j)] > 1e-6 for j in range(i)):
                                break
                            kind = "machine" if b in CNC or b == PRINTER else b
                            if kind != pref:
                                break
                            if b in CNC and (not lab_open(d, scenario) or d < in_date(STOCK_IN) or mcap[b] <= 0.01):
                                break
                            if pid == "E1 box" and d < box_in():
                                break
                            if b == PRINTER and mcap[b] <= 0.01:
                                break
                            if b == "hand" and p["kind"] == "vendor" and \
                                    d < in_date(p.get("arrive") or VENDOR_IN.get(p["vendor"], START), p["vendor"]):
                                break
                            if b == "hand" and p["kind"] == "here" and d < in_date(STOCK_IN) and \
                                    not any(s[0] == PRINTER for s in p["steps"]):
                                break
                            pick = (pid, i, b)
                            break
                        if pick:
                            break
                    if pick:
                        break
                if not pick:
                    break
                pid, i, b = pick
                if b == PRINTER:      # unattended: costs the person a quarter hour to start and clear
                    hrs = min(left[(pid, i)], mcap[b])
                    mcap[b] -= hrs
                    t -= min(0.25, t)
                else:
                    hrs = min(left[(pid, i)], t, mcap[b] if b in CNC else t)
                    if b in CNC:
                        mcap[b] -= hrs
                    t -= hrs
                left[(pid, i)] -= hrs
                if left[(pid, i)] <= 0.01:
                    left[(pid, i)] = 0.0
                    done_on[(pid, i)] = d
                sessions.append(dict(date=d, person=name, bucket=b, pid=pid, state=P[pid]["state"], hours=hrs))
    for s in states:
        keys = [(pid, i) for pid in order if P[pid]["state"] == s for i in range(len(P[pid]["steps"]))]
        if keys and all(k in done_on for k in keys):
            finish[s] = max(done_on[k] for k in keys)
        else:
            finish[s] = None
    rem = defaultdict(float)
    for (pid, i), h in left.items():
        if h > 1e-6:
            rem[P[pid]["state"]] += h
    return sessions, finish, dict(rem)


# Assembly and checks after the shop pieces: the steps of flat/out/schedule_flat.md's progression network, in person-
# hours (low, expected, high; this plan's estimates, about one working day of two people each). Each goes into the
# plan's free person-hours on lab days, once the steps before it are done, its state's shop pieces are done (when
# `shop` is set), and its parts are in: the middle of today's lead time for an order placed Dec 17 (order_list.py's
# out/order-now.csv). A row whose lead no page showed is assumed in by PARTS_UNKNOWN_IN. A step behind a gate isn't
# placed: the gate is listed, and the steps after it wait.
PARTS_UNKNOWN_IN = D(2027, 1, 4)
ASSEMBLY = [
    dict(key="S1a", short="S1 frame", state="S1", name="S1: unpack; bench, frame and fiber mast",
         hours=(8, 12, 18), after=[], shop=False,
         parts=["B1", "B2", "B5", "B7", "B8", "B9", "B10", "E4", "L12"], gate=""),
    # follow-up of Dec 16 23:11 UTC: the cabinet's wiring and the gas panel need no shop, so they fill the break
    dict(key="S1r", short="cabinet rails", state="S1", name="Cabinet: DIN rails cut and loaded (breaker, terminals, "
         "end brackets, ground blocks), labeled and pre-wired on the bench before the enclosure comes",
         hours=(3, 5, 8), after=[], shop=False, parts=["C6-rails"], gate=""),
    dict(key="S1w", short="cabinet wiring", state="S1", name="Control cabinet: back panel in the enclosure, supplies, "
         "relays and the Pi I/O node wired and checked on the bench", hours=(6, 9, 14), after=["S1r"], shop=False,
         parts=["C6", "C2", "C3", "C4", "C5", "C6b"], gate=""),
    dict(key="F0g", short="gas panel", state="FT-0", name="Gas panel: regulator, valves, tees and fittings on its "
         "board, ready to leak-check (no argon until the room's O2 monitor is up)", hours=(4, 6, 10), after=[],
         shop=False, parts=["G10", "G1", "G3", "G7", "G10d"], gate=""),
    dict(key="S1b", short="S1 optics", state="S1", name="S1: laser and optics on the bench, the cabinet connected",
         hours=(6, 10, 15), after=["S1a", "S1w"], shop=True,
         parts=["L1", "L3", "L4", "L5b", "L6", "L7"], gate=""),   # MON4's coaxial branch goes on after S1's checks
    dict(key="S1c", short="S1 checks", state="S1", name="S1: guide-laser and scanner checks", hours=(10, 14, 21), after=["S1b"],
         shop=True, parts=["L5b"],
         gate="a Windows PC with a free PCIe slot (C1: a spare in the lab, or a new one, Mon Jan 11 through ME Orders "
              "or Fri Jan 8 on the card), and the LSO's word on guide-laser work in CB 154"),
    dict(key="S2a", short="S2 box and interlocks", state="S2", name="S2: box fitted, interlocks wired and proven", hours=(10, 14, 20),
         after=["S1b"], shop=True, parts=["E1", "S1", "S5", "S6", "C2", "C3", "C4", "C6b"], gate=""),
    dict(key="S2b", short="S2 full power", state="S2", name="S2: full power into the dump", hours=(7, 7, 14), after=["S1c", "S2a"],
         shop=True, parts=["L8b", "L9"],
         gate="the LSO's registration and SOP; the 208/240 V circuit; Facilities' chilled-water tie-in (L10w)"),
    dict(key="F0a", short="FT-0 in the box", state="FT-0", name="FT-0: assembled in the box", hours=(7, 10, 14), after=["S2a"], shop=True,
         parts=["H1", "H3", "G3", "G4", "F1", "M4", "E6"], gate=""),
    dict(key="F0b", short="FT-0 purge and heat", state="FT-0", name="FT-0: purge and heat, with the O2 log", hours=(5, 7, 10), after=["F0a", "F0g"],
         shop=True, parts=["G1", "G2", "G5", "H2", "G7", "G9", "G10", "S22"], gate=""),
    dict(key="F0c", short="FT-0 first tracks", state="FT-0", name="FT-0: first tracks", hours=(7, 7, 14), after=["S2b", "F0b"], shop=True,
         parts=[], gate="EHS's review of the aluminum powder work, and S2 at full power"),
]


def plan(P, scenario="A", case=1, extra=False, who=None):
    """The whole break: S1-FT-0's shop pieces first, then the assembly and checks in the time left, then FT-1's
    pieces in what is left after that (FT-1 isn't on the path to first tracks; S1-S2's assembly is).
    Returns (shop sessions, finish per state, hours left per state, assembly rows, assembly done, assembly waits)."""
    s1, f1, r1 = schedule(P, scenario, case, extra, states=TO_FT1[:3], who=who)
    rows, done, waits = assemble(s1, f1, who, extra, case, scenario)
    pre = defaultdict(float)
    for x in s1:
        if x["bucket"] != PRINTER:
            pre[(x["date"], x["person"])] += x["hours"]
        else:
            pre[(x["date"], x["person"])] += 0.25
        if x["bucket"] in CNC or x["bucket"] == PRINTER:
            pre[(x["date"], x["bucket"])] += x["hours"]
    for x in rows:
        pre[(x["date"], x["person"])] += x["h"]
    s2, f2, r2 = schedule(P, scenario, case, extra, states=["FT-1"], who=who, pre=pre)
    fin = {**f1, "FT-1": f2.get("FT-1")}
    rem = {**r1, **r2}
    return s1 + s2, fin, rem, rows, done, waits


def bd_fwd(d, n):
    """n BYU working days after d."""
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


# BYU's ordering lag (Sterling's comment of 2026-12-17 00:22 UTC; byu_orders.py): approved Thu Dec 17, the ME office
# places the order Fri Dec 18, and it is in hand at 350 EB on a day 350 EB takes in packages. CLOSED_350EB is the
# scenario where 350 EB takes in nothing from Dec 19 to Jan 3 (set per scenario in main()).
CLOSED_350EB = False
# rows whose slow line has an in-stock substitute (order-now.md): the date the plan uses instead
ARRIVAL_OVERRIDE = {
    # C6's AutomationDirect lines: free delivery in 1-2 business days from the office's Friday placement
    "C6-rails": O.when("ME Orders", 1, 2)["mid"],
    "S1": PARTS_UNKNOWN_IN,   # IDEC's FB3W-413Z box is a 27-week factory order: an in-stock 4-hole 22 mm box instead;
                              # the tower light (about 15 days) is needed for full power, not for proving the interlocks
}


def in_date(d, vendor=""):
    """A delivery date as the plan sees it: unchanged, or the first day 350 EB takes in packages when CLOSED_350EB
    (OSH Cut's will-call pickup skips 350 EB)."""
    if not CLOSED_350EB or vendor == "OSH Cut" or d is None:
        return d
    return O.in_hand(d, 0, "closed")


def box_in():
    """E1's in-hand date (out/order-now.csv), else BOX_IN."""
    return arrivals().get("E1", (BOX_IN, None))[0]


def arrivals():
    """parts.csv id -> (expected, latest) date in hand at 350 EB for an approval on Thu Dec 17: out/order-now.csv's
    in_hand_mid and in_hand_high (order_list.py, with byu_orders.py's lag), or its closed-350 EB dates."""
    ov = dict(ARRIVAL_OVERRIDE)
    if CLOSED_350EB:
        ov = {k: max(v, O.in_hand(v, 0, "closed")) for k, v in ov.items()}
    out = {k: (v, None) for k, v in ov.items()}
    path = OUT / "order-now.csv"
    if not path.exists():
        return out
    for r in csv.DictReader(open(path, newline="")):
        if r["id"] in ov or r["group"] == "dropped" or not r.get("in_hand_mid"):
            continue
        mid = D.fromisoformat(r["in_hand_mid_if_350eb_closed" if CLOSED_350EB else "in_hand_mid"])
        hi = D.fromisoformat(r["in_hand_if_350eb_closed" if CLOSED_350EB else "in_hand_high"])
        out[r["id"]] = (mid, hi)
    return out


def assemble(sessions, finish, who=None, extra=False, case=1, scenario="A"):
    """Place ASSEMBLY into the free person-hours the shop plan leaves. Returns (rows, done dates, waits)."""
    used = defaultdict(float)
    for s_ in sessions:
        if s_["bucket"] != PRINTER:
            used[(s_["date"], s_["person"])] += s_["hours"]
    arr = arrivals()
    done, rows, waits = {}, [], {}
    for a in ASSEMBLY:
        prev = [done.get(k) for k in a["after"]]
        if any(k in waits for k in a["after"]) or any(p is None for p in prev):
            waits[a["key"]] = "after " + ", ".join(k for k in a["after"] if k in waits or done.get(k) is None)
            continue
        if a["gate"]:
            waits[a["key"]] = a["gate"]
            continue
        start = max([START] + [bd_fwd(p, 1) for p in prev] + [arr.get(x, (START, None))[0] for x in a["parts"]])
        if a["shop"]:
            if finish.get(a["state"]) is None:
                waits[a["key"]] = f"{a['state']}'s shop pieces (not done by {END:%b %-d})"
                continue
            start = max(start, bd_fwd(finish[a["state"]], 0))
        left = a["hours"][case]
        d = start
        while left > 0.01 and d <= END:
            if workday(d):
                people = [(n, av[d] - AWAY.get((d, n), 0.0)) for n, av in PEOPLE.items()
                          if d in av and (who is None or n in who) and d not in REMOTE.get(n, ())]
                if extra:
                    people.append((EXTRA, FULL if d < CLASSES else CLASS_DAY))
                for n, av in people:
                    free = av - used[(d, n)]
                    if free > 0.25 and left > 0.01:
                        h = min(free, left)
                        used[(d, n)] += h
                        left -= h
                        rows.append(dict(date=d, person=n, key=a["key"], name=a["name"], short=a["short"],
                                         state=a["state"], h=h))
            if left > 0.01:
                d += dt.timedelta(days=1)
        if left > 0.01:
            waits[a["key"]] = f"not finished by {END:%b %-d} ({left:.0f} person-hours left)"
        else:
            done[a["key"]] = d
    return rows, done, waits


def fmt_d(d):
    return d.strftime("%a %b %-d") if d else f"after {END:%b %-d}"


def group_sessions(P, sessions):
    """One row per (date, person, bucket): its pieces and hours, with the low/high hours that expected time stands for."""
    rows = defaultdict(lambda: dict(pieces=[], h=0.0, lo=0.0, hi=0.0, states=[]))
    for s in sessions:
        k = (s["date"], s["person"], s["bucket"])
        r = rows[k]
        lo, hi = P[s["pid"]]["ratios"]
        if s["pid"] not in r["pieces"]:
            r["pieces"].append(s["pid"])
        if s["state"] not in r["states"]:
            r["states"].append(s["state"])
        r["h"] += s["hours"]
        r["lo"] += s["hours"] * lo
        r["hi"] += s["hours"] * hi
    out = []
    for (d, person, b), r in sorted(rows.items(), key=lambda kv: (kv[0][0], kv[0][1] != "Chris", kv[0][1],
                                                                  list(WHERE).index(kv[0][2]))):
        out.append(dict(date=d, person=person, bucket=b, where=WHERE[b], pieces=r["pieces"], states=r["states"],
                        h=r["h"], lo=r["lo"], hi=r["hi"], supervision=SUPERVISION[b]))
    return out


# fixed sessions that the greedy fill doesn't make: orders, bookings, prints, remote reviews and prep. Every shop,
# bench and assembly session is filmed on the neck-mounted first-person (POV) camera, conversations with lab TAs
# included (Slack #lpbf-build, Dec 16), and the remote reviewers work from those videos.
REVIEW_DAYS = [D(2026, 12, 22), D(2026, 12, 23), D(2026, 12, 28), D(2026, 12, 29), D(2026, 12, 30), D(2027, 1, 4),
               D(2027, 1, 5)] + TERM_DAYS
# the one possible shop day of the break: a personal-favor session in 101 CTB on Mon Dec 21, 7:30 am - 3:30 pm, on its
# manual machines, with our own tooling (break-plan.md lists it). Its pieces come off January's queue if it happens.
CTB_DAY = D(2026, 12, 21)
CTB_PIECES = ["MK-06a"]   # then MK-10a's lathe work as far as it gets (its slitting and M3 holes wait for January)
FIXED = [
    (D(2026, 12, 17), "Sterling", "orders", "In order-now.md section 0's order: first the line to the ME office "
     "(break staffing, and the latest time an approved order is placed the same day); then the Zaber requisition; on "
     "the card, SendCutSend's two CNC pieces by 1 pm Mountain, the used one-offs, and 101 CTB's stock if that session "
     "happens; everything else through ME Orders, which places it Friday. The six Xometry pieces are on quote "
     "Q45-2968-7519, at the same price either way (set MK-05 to 10 before checkout)", "none"),
    (D(2026, 12, 17), "Chris", "bookings", "Book the ST-25Y, DM-1 and VF-4 at 117 EB for Jan 6-15 at semester hours, "
     "and settle with Josh on Thursday whether 101 CTB's Dec 21 favor session happens: only if TJ agrees and Josh, who "
     "runs it, holds MFGEN 220 or ME EN 382. Its stock has to go on Sterling's card that day, while McMaster's pages "
     "still say 'Delivers tomorrow'", "none"),
    # Jacob (issue 455, Dec 17): a machinist's rating of the 101 CTB plan before its stock and tooling are bought, and a
    # read-off of what the January programs must match, on 117 EB's last open day. He can't do it by noon: afternoon.
    (D(2026, 12, 17), "Jacob", "101 CTB rating (desk)", "In the afternoon (not by noon): rate each 101 CTB piece from "
     "its drawing and STEP file (break-plan.md's table: sure, probably, or not in a day, with your own hours), and mark "
     "the tooling list: what 101 CTB or 117 EB can lend, what to buy on Sterling's card and what to drop. Josh runs the "
     "session if he's willing and holds MFGEN 220 or ME EN 382 (ME EN 372 isn't on 101 CTB's list)", "none (desk)"),
    (D(2026, 12, 17), "Jacob", "117 EB read-off", "In the afternoon, before 117 EB closes at 5 pm on its last open day, "
     "with the lab assistant's OK: write down what the January programs have to match. That is the DM-1's and VF-4's "
     "holders (CT40, per Michael Keyes) and the tools the lab stocks, the ST-25Y's turret stations, live-tool holders, "
     "jaws and control version, whether the lab has soft jaws for thin tube, which Fusion 360 posts the lab uses for "
     "the three Haas machines, and whether the collet lathe can take MK-03s's 5/16 in. Macor rod",
     "117 EB open; ask the lab assistant first"),
    (D(2026, 12, 17), "Chris", "fit-check prints", "Start the fit-check copies on 117 EB's last open day: window stack "
     "MK-02a/d/e (A1 or MK4S, PLA), beam-tube half-shells MK-10a (XL), T3 block and heater plate MK-24/25 (MK4S or "
     "A1), T3 nozzle and collector MK-27a/c (Form 4, Clear V5). Collect them by 5 pm; anything longer goes on the "
     "lab's H2D", "117 EB open; read the nozzle diameters first"),
    (D(2026, 12, 18), "Chris", "hand-off", "Record a short POV video walking through the January programs on the "
     "simulator and the set-up sheets, and write the hand-off notes for Josh, Audrey, Ronnie and Jacob. Go through the "
     "CAM with Jacob before midday: he finishes and checks it remotely", "none (desk)"),
    (D(2026, 12, 18), "Jacob", "101 CTB prep", "Only if the session is on (Josh is away Dec 18-20): receive its stock "
     "and tooling (on the card Thursday, for Friday); mic MK-06a's tube (accept 0.497-0.501 in.); print MK-10a's two "
     "Ø88.8 end plugs on the lab's H2D; pack the kit from break-plan.md's list for Josh", "none"),
    (D(2026, 12, 19), "Brandon", "review (remote)", "Check order-now.md and out/cnc-compare.md against parts.csv and "
     "the vendor pages: part numbers, quantities, lead times and order-by dates; comments on issue 455",
     "none (remote)"),
    (D(2026, 12, 19), "Audrey", "prep (remote)", "Read the frame, cabinet and gas-panel lists and drawings "
     "(break-plan.md, 'Work that needs no shop') and the S1 and S2 set-up sheets (../fab/out/setup-sheets.md); list "
     "what to receive and check first", "none (remote)"),
    (D(2026, 12, 20), "Brandon", "CAM review (remote)", "Review the CAM and programs for the pieces the shop keeps for "
     "January (out/cnc-compare.md) and the hand-off notes", "none (remote)"),
    (D(2026, 12, 20), "Audrey", "prep (remote)", "Finish Saturday's reading; write the receiving checklist for the "
     "vendor pieces (what to measure on each, from its drawing)", "none (remote)"),
    (CTB_DAY, "Josh (if 101 CTB agrees)", "101 CTB favor session", "Only if it happens, and only if its "
     "stock and tooling went on Sterling's card on Thu Dec 17 (through ME Orders they land Mon Dec 21 at the earliest): "
     "7:30 am - 3:30 pm on the manual machines, with our own tooling (break-plan.md's list): " + ", ".join(CTB_PIECES)
     + ", then MK-10a's lathe work as far as the day goes. Josh runs it if he's willing and holds MFGEN 220 or ME EN "
     "382 (Jacob's wish: he volunteers, and his ME EN 372 isn't on 101 CTB's list). Otherwise skip it: it moves no "
     "date. Jacob does the fit-check at CB 154", "a 101 CTB staff member opens the lab as a "
     "personal favor (no paid staff over the break); manual machines need MFGEN 220 or ME EN 382; one person per "
     "project"),
    (D(2026, 12, 21), "Jacob, Josh", "fit-check of the printed copies", "Fit the Dec 17 prints together and against "
     "their drawings: the window stack MK-02a/d/e, MK-10a's half-shells on it, the T3 block and heater plate MK-24/25, "
     "the T3 nozzle and collector MK-27a/c. Log what to change before January's metal. Josh joins if he isn't at "
     "101 CTB", "none"),
    (D(2026, 12, 21), "Ronnie, Chris", "video review (remote)", "Review the hand-off video and the fit-check photos; "
     "comments on issue 455 within a day", "none (remote)"),
    (D(2026, 12, 23), "Ronnie, Chris", "video review (remote)", "Review the cabinet-rails video (Dec 22) and the first "
     "receiving videos", "none (remote)"),
    (D(2026, 12, 30), "Ronnie, Chris", "video review (remote)", "Review the bench videos: the SendCutSend and OSH Cut "
     "pieces' checks and MK-09g's hand-tapped holes (Dec 23 and 30)", "none (remote)"),
    (D(2027, 1, 5), "Ronnie", "video review (remote)", "Review the gas-panel video (Jan 4)", "none (remote)"),
    # Sterling's comment of Dec 17: the ordering lag leaves the break's first days short of parts, so they go to work
    # that needs nothing new. Receiving runs on each day 350 EB may take in packages.
    (D(2026, 12, 21), "Audrey", "CB 154 prep", "Clear and measure the bench area; mark S1's footprint and the "
     "cabinet's place; check the outlets, the network drop and where the chilled-water tap is; set up a receiving "
     "shelf with bins labeled by parts.csv id", "none"),
    (D(2026, 12, 21), "Audrey", "safety paperwork (desk)", "Start the drafts the approvals need, from the repo's "
     "safety parts list and S2's drawings: the laser SOP and the authorized-user list (S11) for the LSO, then the "
     "powder-handling notes for EHS's review. The LSO's word and EHS's review gate first tracks", "none (desk)"),
    (D(2026, 12, 28), "Audrey", "safety paperwork (desk)", "Finish the SOP, user-list and powder-handling drafts; "
     "Brandon reviews them", "none (desk)"),
    (D(2026, 12, 29), "Josh", "Pi I/O node bring-up", "Flash the Pi 5's card and install the control software; test "
     "the MCC HATs on the bench as they land (C3's HATs about Dec 23, C2's Pi about Dec 29; C3's opto input board, about "
     "Jan 5, can wait for the cabinet). No cabinet needed", "none"),
    # on L1's middle in-hand date, Wed Dec 30 (out/order-now.csv)
    (D(2026, 12, 22), "Jacob", "January stock check", "11:30 am - 2 pm, if McMaster's stock (due today) is in by "
     "then: check each bar, tube and plate for January's pieces against its set-up sheet (alloy, size, length), mark "
     "the blanks, and stage each piece's stock with its printed set-up sheet for Jan 6. If it lands later, Audrey "
     "checks it in", "none"),
    (D(2026, 12, 22), "Jacob", "hand-off (desk)", "By 2 pm: commit the CAM files and notes from Dec 17-21, and list "
     "on issue 455 what is left for the remote days", "none (desk)"),
    # Jacob's remote days (Dec 23 - Jan 5): finish and check the January programs as the machinist. The plan's CAM
    # allowance (the CAM sessions above) covers this work; the remote days are where it lands if Dec 17-18 runs short.
    (D(2026, 12, 23), "Jacob", "Haas programs and checks (remote)", "By Tue Dec 29, in Fusion 360: program January's "
     "mill setups for the DM-1 and VF-4 (MK-22b, MK-10a's mill work, MK-10c, MK-15c, MK-19b, MK-21a and the box, E1) "
     "from each piece's STEP file, and post them with the Haas posts 117 EB uses, in place of the repo's FreeCAD "
     "linuxcnc posts. G54 at each set-up sheet's stock corner, tools numbered as 117 EB loads them. Simulate each, "
     "check each set-up sheet's holding, stock, tools and stick-out, and commit the posted programs and Fusion's "
     "set-up sheets beside the old ones", "none (remote)"),
    (D(2026, 12, 28), "Jacob", "ST-25Y programs (remote)", "By Mon Jan 4, in Fusion 360: the ST-25Y programs, which "
     "don't exist yet, for MK-06a, MK-10a, MK-19b and MK-21a: the turned and live-tool operations, the turret's tool "
     "list, and how each thin wall is held (MK-06a's 0.89 mm, MK-10a's 3.18 mm on its end plugs). Simulate each. "
     "MK-03s is Macor, which the ST-25Y's jaws would crush (Michael Keyes): write how it is made by hand, and where",
     "none (remote)"),
    (D(2026, 12, 30), "Jacob", "MK-22b's bore (remote)", "Once Josh has measured the collimator at the laser "
     "check-in (Dec 30, or the day the laser lands): set MK-22b's bore to the measured diameter + 0.10, then re-post "
     "and simulate it", "none (remote)"),
    (D(2027, 1, 4), "Jacob", "Jan 6-8 run sheet (remote)", "Each Haas machine's setups in order, the tools to load, "
     "the stock cut list and the questions for the lab assistant; flag any session whose hours look wrong to a "
     "machinist. Brandon reviews it on Jan 5", "none (remote)"),
    (D(2026, 12, 30), "Josh", "laser check-in", "If the laser (L1) has landed (Dec 28 - Jan 5, through the ELLB freight "
     "dock; Dec 30 is its middle date), or the day it lands: unbox it, photograph the label, and measure the collimator "
     "for MK-22b's bore. No power", "none"),
] + [(d, who, "receiving", "Pick up what landed at 350 EB (freight at the ELLB dock); check each box against "
      "out/order-now.csv's in-hand dates; photograph, log and shelve it. Unbox each used one-off the day it lands and "
      "check it inside its return window", "none")
     for d, who in ((D(2026, 12, 21), "Audrey"), (D(2026, 12, 22), "Audrey"), (D(2026, 12, 23), "Audrey"),
                    (D(2026, 12, 28), "Audrey"),
                    (D(2026, 12, 29), "Audrey"), (D(2026, 12, 30), "Audrey"), (D(2027, 1, 4), "Audrey"),
                    (D(2027, 1, 5), "Josh"))] + [(d, "Brandon", "video and CAM review (remote)", "Review the previous working day's POV videos (receiving, bench "
      "and assembly; machining from Jan 6) and the next shop day's programs; comments on issue 455", "none (remote)")
     for d in REVIEW_DAYS]


def outsource_from_csv():
    """cnc_compare.py's calls: {pid: dict(vendor, arrive, bench_h)} for the CNC pieces bought outside."""
    path = OUT / "cnc-compare.csv"
    out = {}
    if not path.exists():
        return out
    for r in csv.DictReader(open(path, newline="")):
        if r["recommendation"] in ("SendCutSend now", "Xometry now") and r["arrives"]:
            out[r["pid"]] = dict(vendor=r["recommendation"].replace(" now", ""), arrive=D.fromisoformat(r["arrives"]),
                                 bench_h=float(r["bench_h_after_arrival"] or 0.25))
    return out


def ics(rows, fixed, path):
    def esc(s):
        return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//vertical-cloud-lab//digital-alloy-lab break plan//EN",
         "CALSCALE:GREGORIAN", "X-WR-CALNAME:Desktop LPBF winter-break build", "X-WR-TIMEZONE:America/Denver",
         "BEGIN:VTIMEZONE", "TZID:America/Denver", "BEGIN:STANDARD", "DTSTART:19701101T020000",
         "RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU", "TZOFFSETFROM:-0600", "TZOFFSETTO:-0700", "TZNAME:MST",
         "END:STANDARD", "BEGIN:DAYLIGHT", "DTSTART:19700308T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU",
         "TZOFFSETFROM:-0700", "TZOFFSETTO:-0600", "TZNAME:MDT", "END:DAYLIGHT", "END:VTIMEZONE"]
    clock = defaultdict(lambda: 8.25)   # each person's day starts at 8:15
    n = 0
    for r in rows:
        k = (r["date"], r["person"])
        start = clock[k]
        dur = max(0.5, round(r["h"] * 4) / 4) if r["bucket"] != PRINTER else 0.25
        if r["date"].weekday() == 1 and start < 12.0 < start + dur + 1e-9 and r["where"] == "117 EB":
            pass
        clock[k] = start + dur
        t0 = dt.datetime.combine(r["date"], dt.time(int(start), int(round((start % 1) * 60)) % 60))
        t1 = t0 + dt.timedelta(hours=dur)
        n += 1
        what = {"CAM": "CAM", "hand": "bench", PRINTER: "print on the H2D"}.get(r["bucket"], r["bucket"])
        summ = f"{what}: {', '.join(r['pieces'])} ({r['person']})"
        desc = (f"{', '.join(r['states'])} pieces {', '.join(r['pieces'])}. Hours (low / expected / high): "
                f"{r['lo']:.1f} / {r['h']:.1f} / {r['hi']:.1f}. Supervision: {r['supervision']}. "
                "Plan: desktop-lpbf/fast-track/shop/break-plan.md")
        L += ["BEGIN:VEVENT", f"UID:dal-455-break-{n}@vertical-cloud-lab", f"DTSTAMP:{stamp}",
              f"DTSTART;TZID=America/Denver:{t0:%Y%m%dT%H%M%S}", f"DTEND;TZID=America/Denver:{t1:%Y%m%dT%H%M%S}",
              f"SUMMARY:{esc(summ)}", f"LOCATION:{esc(r['where'])}", f"DESCRIPTION:{esc(desc)}", "END:VEVENT"]
    for d, who, what, text, sup in fixed:
        n += 1
        nxt = d + dt.timedelta(days=1)
        L += ["BEGIN:VEVENT", f"UID:dal-455-break-{n}@vertical-cloud-lab", f"DTSTAMP:{stamp}",
              f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{nxt:%Y%m%d}",
              f"SUMMARY:{esc(what + ' (' + who + ')')}", f"DESCRIPTION:{esc(text + '. Supervision: ' + sup)}",
              "END:VEVENT"]
    for d, why in sorted(HOLIDAYS.items()):
        n += 1
        L += ["BEGIN:VEVENT", f"UID:dal-455-break-{n}@vertical-cloud-lab", f"DTSTAMP:{stamp}",
              f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + dt.timedelta(days=1):%Y%m%d}",
              f"SUMMARY:{esc(why + ': no work')}", "END:VEVENT"]
    L.append("END:VCALENDAR")

    def fold(line):   # RFC 5545: lines of at most 75 octets, continued with a leading space
        out, cur = [], ""
        for ch in line:
            if len((cur + ch).encode()) > (75 if not out else 74):
                out.append(cur)
                cur = ""
            cur += ch
        return "\r\n ".join(out + [cur])
    path.write_text("\r\n".join(fold(x) for x in L) + "\r\n", newline="")
    return n


def write_days(rows, asm, path):
    """The day-by-day table: every date, its sessions (machine, pieces, hours low / expected / high, who, supervision)."""
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["date"]].append(r)
    asm_day = defaultdict(lambda: defaultdict(float))
    for a in asm:
        asm_day[a["date"]][(a["name"], a["person"])] += a["h"]
    fixed = defaultdict(list)
    for d, who, what, text, sup in FIXED:
        fixed[d].append((who, what, text, sup))
    L = ["| Date | Where and machine | Pieces (state) or task | Hours, low / exp. / high | Who | Supervision |",
         "|---|---|---|---|---|---|"]
    for d in days():
        ds = d.strftime("%a %b %-d")
        if d in HOLIDAYS:
            L.append(f"| {ds} | {HOLIDAYS[d]}: no work | | | | |")
            continue
        if d.weekday() >= 5 and not fixed[d]:
            continue
        if workday(d) and not by_day[d] and not fixed[d] and not asm_day[d]:
            L.append(f"| {ds} | nobody confirmed | | | open slot | |")
        for r in by_day[d]:
            what = {"CAM": "desk: CAM", "hand": "lab bench", PRINTER: "lab printer: H2D"}.get(
                r["bucket"], f"117 EB: {r['bucket']}")
            sup = {"ST-25Y": "117 EB staff; a lab assistant runs or signs off the Haas", "DM-1": "as above",
                   "VF-4": "as above", "Pro 404": "117 EB open", PRINTER: "none", "hand": "none", "CAM": "none"}[
                r["bucket"]]
            pcs = ", ".join(r["pieces"])
            L.append(f"| {ds} | {what} | {pcs} ({', '.join(r['states'])}) | {r['lo']:.1f} / {r['h']:.1f} / "
                     f"{r['hi']:.1f} | {r['person']} | {sup} |")
        for (name, person), h in asm_day[d].items():
            L.append(f"| {ds} | CB 154: assembly | {name} | {h:.1f} (expected) | {person} | none until the laser "
                     f"or powder is involved |")
        for who, what, text, sup in fixed[d]:
            L.append(f"| {ds} | {what} | {text} | | {who} | {sup} |")
    path.write_text("\n".join(L) + "\n")


def write_summary(rows, asm, path):
    """One line per day: who is in, the 117 EB machines and their pieces, the bench and assembly, the remote work."""
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["date"]].append(r)
    asm_day = defaultdict(lambda: defaultdict(set))
    for a in asm:
        asm_day[a["date"]][a["short"]].add(a["person"])
    fixed = defaultdict(list)
    for d, who, what, text, sup in FIXED:
        fixed[d].append((who, what))
    L = ["| Date | In person | 117 EB machines (pieces, expected h) | Bench, prints and assembly | Remote and desk |",
         "|---|---|---|---|---|"]
    for d in days():
        ds = d.strftime("%a %b %-d")
        if d in HOLIDAYS:
            L.append(f"| {ds} | BYU holiday | | | |")
            continue
        if d.weekday() >= 5 and not fixed[d]:
            continue
        inp = sorted({r["person"] for r in by_day[d] if r["bucket"] != "CAM"} |
                     {p for v in asm_day[d].values() for p in v} |
                     {n for who, what in fixed[d] for n in who.split(", ")
                      if n in PEOPLE and not ("remote" in what or "desk" in what)},
                     key=lambda n: list(PEOPLE).index(n) if n in PEOPLE else 9)
        mach = defaultdict(lambda: [set(), 0.0, set()])
        bench = []
        desk = []
        for r in by_day[d]:
            if r["bucket"] in CNC:
                m = mach[r["bucket"]]
                m[0].update(r["pieces"])
                m[1] += r["h"]
                m[2].add(r["person"])
            elif r["bucket"] == PRINTER:
                bench.append(f"H2D prints {', '.join(r['pieces'])}")
            elif r["bucket"] == "hand":
                bench.append(f"bench: {', '.join(r['pieces'])} ({r['person']})")
            else:
                desk.append(f"CAM {', '.join(r['pieces'])} ({r['person']})")
        for name, ppl in asm_day[d].items():
            bench.append(f"**assembly: {name}** ({', '.join(sorted(ppl, key=lambda n: list(PEOPLE).index(n)))})")
        for who, what in fixed[d]:
            (desk if ("remote" in what or "desk" in what or what in ("orders", "bookings")) else bench).append(
                f"{what.replace(' (desk)', '')} ({who})")
        mtxt = "; ".join(f"{m} {', '.join(sorted(v[0]))} ({v[1]:.1f} h, {', '.join(sorted(v[2]))})"
                         for m, v in mach.items())
        L.append(f"| {ds} | {', '.join(inp) or '-'} | {mtxt or '-'} | {'; '.join(bench) or '-'} | "
                 f"{'; '.join(desk) or '-'} |")
    path.write_text("\n".join(L) + "\n")


def fill_doc(path, parts):
    """Replace the text between <!-- name:start ... --> and <!-- name:end --> in break-plan.md with fresh tables."""
    if not path.exists():
        return
    doc = path.read_text()
    for name, text in parts.items():
        a = doc.find(f"<!-- {name}:start")
        b = doc.find(f"<!-- {name}:end -->")
        if a < 0 or b < 0:
            continue
        a = doc.index("-->", a) + 3
        doc = doc[:a] + "\n" + text + doc[b:]
    path.write_text(doc)


# Jacob from Jan 6 (issue 455, Dec 17): "Ideally 4 a day. More likely 4 hours a week", days not set. The weekly case
# is one 4 h block, put early in the week (Wednesdays: the first shop day, Jan 6) or late (Fridays), to show how much
# the day matters. The day-by-day plan leaves him out from Jan 6 until he names his hours.
JACOB_TERM = {
    "4 h a day (his best case)": {d: CLASS_DAY for d in TERM_DAYS},
    "4 h a week, on Wednesdays (Jan 6 and 13)": {D(2027, 1, 6): CLASS_DAY, D(2027, 1, 13): CLASS_DAY},
    "4 h a week, on Fridays (Jan 8 and 15)": {D(2027, 1, 8): CLASS_DAY, D(2027, 1, 15): CLASS_DAY},
}

PEOPLE_SETS = [("Chris + Josh", ("Chris", "Josh"), False),
               ("+ Audrey, without Jacob", ("Chris", "Josh", "Audrey", "Ronnie"), False),
               ("+ Audrey + Jacob (the plan)", None, False),
               ("+ Audrey + Jacob + one more", None, True)]
PLAN_SET = PEOPLE_SETS[2:3]


def main():
    OUT.mkdir(exist_ok=True)
    OUTSRC = outsource_from_csv()
    P = pieces_and_hours(OUTSRC)
    P_in = pieces_and_hours()
    P_ctb = pieces_and_hours(OUTSRC, skip=[x for x in CTB_PIECES if x not in OUTSRC])
    # the day-by-day plan: scenario C (no shop Dec 18 - Jan 5), the CNC pieces bought as cnc_compare.py recommends,
    # expected hours, Chris, Josh, Audrey and Ronnie
    sessions, finish, rem, asm, done, waits = plan(P, "C", 1, False)
    rows = group_sessions(P, sessions)
    with open(OUT / "break-plan.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "weekday", "person", "where", "machine_or_work", "states", "pieces_or_task", "hours_low",
                    "hours_expected", "hours_high", "supervision"])
        for r in rows:
            w.writerow([r["date"].isoformat(), r["date"].strftime("%a"), r["person"], r["where"], r["bucket"],
                        " ".join(r["states"]), " ".join(r["pieces"]), f"{r['lo']:.1f}", f"{r['h']:.1f}",
                        f"{r['hi']:.1f}", r["supervision"]])
        for a in asm:
            w.writerow([a["date"].isoformat(), a["date"].strftime("%a"), a["person"], "CB 154", "assembly", a["state"],
                        a["name"], "", f"{a['h']:.1f}", "", "none until the laser or powder is involved"])
        for d, who, what, text, sup in FIXED:
            w.writerow([d.isoformat(), d.strftime("%a"), who, "", what, "", text, "", "", "", sup])
    asm_rows = [dict(date=a["date"], person=a["person"], bucket="hand", where="CB 154", pieces=[a["name"]],
                     states=[a["state"]], h=a["h"], lo=a["h"], hi=a["h"], supervision="none until the laser or powder "
                     "is involved") for a in asm]
    n_ev = ics(sorted(rows + asm_rows, key=lambda r: (r["date"], r["person"])), FIXED, OUT / "break-plan.ics")
    write_days(rows, asm, OUT / "break-days.md")
    write_summary(rows, asm, OUT / "break-summary.md")
    # scenarios
    scen = {}
    runs = [("C: buy as out/cnc-compare.md says (the plan)", P, "C", PEOPLE_SETS, {}, {}),
            ("C: make every CNC piece from Jan 6", P_in, "C", PLAN_SET, {}, {}),
            ("C: buy, plus 101 CTB's Dec 21 session (" + ", ".join(CTB_PIECES) + "; Josh there all day)",
             P_ctb, "C", PLAN_SET, {(CTB_DAY, "Josh"): FULL}, {}),
            ("C: buy, if 350 EB takes in no packages Dec 19 - Jan 3", P, "C-closed", PLAN_SET, {}, {})]
    runs += [(f"C: buy, with Jacob in from Jan 6 at {k}", P, "C", PLAN_SET, {}, v) for k, v in JACOB_TERM.items()]
    runs += [("A: before the follow-up (117 EB open all break, all made here)", P_in, "A", PLAN_SET, {}, {})]
    global CLOSED_350EB
    jacob = dict(PEOPLE["Jacob"])
    for sc_label, PP, sc, psets, away, jterm in runs:
        AWAY.clear()
        AWAY.update(away)
        CLOSED_350EB = sc.endswith("-closed")
        PEOPLE["Jacob"] = {**jacob, **jterm}
        sc = sc.replace("-closed", "")
        for label, who, extra in psets:
            for case, cname in ((0, "low"), (1, "expected"), (2, "high")):
                _, fin, rm, _, dn, wt = plan(PP, sc, case, extra, who)
                scen[f"{sc_label}|{label}|{cname}"] = dict(
                    finish={s_: (fin[s_].isoformat() if fin.get(s_) else None) for s_ in TO_FT1},
                    left_h={s_: round(v, 1) for s_, v in rm.items()},
                    assembly_done={k: v.isoformat() for k, v in dn.items()}, assembly_waits=wt)
    AWAY.clear()
    CLOSED_350EB = False
    PEOPLE["Jacob"] = jacob
    by_person = defaultdict(float)
    by_bucket = defaultdict(float)
    for s_ in sessions:
        by_person[s_["person"]] += s_["hours"] if s_["bucket"] != PRINTER else 0.0
        by_bucket[s_["bucket"]] += s_["hours"]
    for a in asm:
        by_person[a["person"]] += a["h"]
        by_bucket["assembly"] += a["h"]
    need = defaultdict(lambda: [0.0, 0.0, 0.0])
    for pid, p in P.items():
        for b, h in p["steps"]:
            for i, f in enumerate((p["ratios"][0], 1.0, p["ratios"][1])):
                need[(p["state"], b)][i] += h * f
    json.dump(dict(finish_plan={s_: (finish[s_].isoformat() if finish.get(s_) else None) for s_ in TO_FT1},
                   left_plan={s_: round(v, 1) for s_, v in rem.items()},
                   assembly_done={k: v.isoformat() for k, v in done.items()}, assembly_waits=waits,
                   arrivals={k: [v[0].isoformat(), v[1].isoformat() if v[1] else None] for k, v in arrivals().items()},
                   scenarios=scen, hours_by_person={k: round(v, 1) for k, v in by_person.items()},
                   hours_by_bucket={k: round(v, 1) for k, v in by_bucket.items()},
                   need={f"{s_}|{b}": [round(x, 1) for x in v] for (s_, b), v in sorted(need.items())},
                   events=n_ev), open(OUT / "break-plan.json", "w"), indent=1)
    L = ["# Winter-break scenarios (`break_plan.py`)", "",
         "When each state's shop pieces are done (made here, printed, and the bench work on the vendor pieces), and "
         "how far the assembly gets, by scenario, through Fri Jan 15. C: no shop access Dec 18 - Jan 5 (the follow-up "
         "of Dec 16), 117 EB at semester hours from Jan 6. A: the plan before that follow-up, with 117 EB open on every "
         "working day. People: Chris and Josh (the windows on issue 455), plus Audrey, plus Jacob (in person on his "
         "hours until Dec 22, remote to Jan 5: the plan), plus one more person on every working day (Carl or Gage); "
         "from Jan 6, each at a class day (4 h), Ronnie included, and Jacob only in his own rows. 'after "
         "Jan 15' means the state's pieces aren't all done by then; the hours left are in brackets. Assembly steps "
         "behind a gate (the PC, the LSO, Facilities, EHS) aren't placed.", "",
         "| Plan | People | Hours | " + " | ".join(TO_FT1) + " | Assembly done by Jan 15 |",
         "|---|---|---|" + "---|" * len(TO_FT1) + "---|"]
    names = {a["key"]: a["short"] for a in ASSEMBLY}
    for k, v in scen.items():
        sc, ppl, cname = k.split("|")
        cells = []
        for s_ in TO_FT1:
            f = v["finish"][s_]
            lh = v["left_h"].get(s_, 0)
            cells.append(fmt_d(D.fromisoformat(f)) if f else f"after Jan 15 ({'<1' if lh < 1 else f'{lh:.0f}'} h left)")
        asm_txt = "; ".join(f"{names[a]} {fmt_d(D.fromisoformat(d))}" for a, d in v["assembly_done"].items()) or "none"
        L.append(f"| {sc} | {ppl} | {cname} | " + " | ".join(cells) + f" | {asm_txt} |")
    (OUT / "break-scenarios.md").write_text("\n".join(L) + "\n")
    fill_doc(HERE / "break-plan.md", {"summary": (OUT / "break-summary.md").read_text(),
                                      "scenarios": "\n".join(x for x in L if x.startswith("|")) + "\n"})
    print("\n".join(L))
    print("plan: finish", {s_: fmt_d(finish.get(s_)) for s_ in TO_FT1}, "assembly", {k: fmt_d(v) for k, v in done.items()})
    print("waits", waits)
    print("hours by person", {k: round(v, 1) for k, v in by_person.items()}, "events", n_ev)


if __name__ == "__main__":
    main()
