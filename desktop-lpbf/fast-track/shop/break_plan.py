"""Winter-break build schedule, Dec 17, 2026 to Jan 6, 2027 (issue 455, from PR 466's shop plan).

Takes route.py's recommended mix (which machine makes each piece, and its hours) and lays the S1 -> FT-1 pieces, then
FT-1T3's and FT-1V's, onto the break's working days: who is in, which machine, the supervision each session needs, and
low / expected / high hours. It is a greedy day-by-day fill, not an optimizer:

- days: BYU working days only. BYU's HR holiday schedule closes Dec 24-25 and Dec 31 - Jan 1; Winter classes start
  Jan 6, 2027 (academiccalendar.byu.edu). Nobody works weekends.
- people: the availability windows on issue 455 (2026-12-16). Only confirmed windows carry work; the unknowns (Jacob,
  Carl, Gage, Michael Keyes's access, Ronnie between Christmas and Jan 6) are open slots, scheduled in the variant that
  adds one extra person.
- machines: one person per machine at a time, at most 7.0 h of a machine a day (5.5 h on Tuesdays, when 117 EB closes
  10:30-noon). The Haas machines and the router run only on days 117 EB is open. The H2D prints unattended.
- order: each state's pieces before the next state's (S1, S2, FT-0, FT-1, then FT-1T3 and FT-1V); within a state,
  queue.md's order, with FT-0's MK-06a and MK-04 first (the plate-and-rod's potting cures overnight). A piece's CAM comes
  before its first machine step, and its bench step after its last. In a shop day a person takes machine work first,
  then bench work, then CAM.
- arrivals: metal stock in hand on Mon Dec 21 (ordered Thu Dec 17, McMaster); the OSH Cut flat pieces on Tue Dec 22
  (will-call in Spanish Fork, about 3 business days); the SendCutSend pieces on Mon Dec 28 (2-4 business days plus 2-3
  days in transit). Their bench work can't start before then.

Scenarios: A (117 EB keeps its semester hours on working days), B (117 EB closed from Dec 19 until Mon Jan 4), each at
the expected hours (the day-by-day plan) and at the low and high ones (finish dates only), with and without one extra
person on every working day.

    python3 desktop-lpbf/fast-track/shop/break_plan.py

Writes out/break-plan.csv, out/break-plan.ics, out/break-plan.json, out/break-days.md, out/break-summary.md and
out/break-scenarios.md, and refreshes the two tables in break-plan.md (the narrative that cites them). Reads
out/order-now.csv (order_list.py) for when the parts come. Standard library only.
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

FT = HERE.parent
OUT = HERE / "out"
D = dt.date
START, END = D(2026, 12, 17), D(2027, 1, 6)
HOLIDAYS = {D(2026, 12, 24): "BYU holiday (Christmas)", D(2026, 12, 25): "BYU holiday (Christmas)",
            D(2026, 12, 31): "BYU holiday (New Year)", D(2027, 1, 1): "BYU holiday (New Year)"}
STATES = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]
TO_FT1 = STATES[:4]
CNC = ("ST-25Y", "DM-1", "VF-4", "Pro 404")
PRINTER = "H2D"
MACH_CAP = 7.0          # hours of one machine in a day
MACH_CAP_TUE = 5.5      # 117 EB closes 10:30-noon on Tuesdays
PRINTER_CAP = 20.0
STOCK_IN = D(2026, 12, 21)
BOX_IN = D(2027, 1, 4)    # Saginaw box (E1): Solutions Direct gives no stock or lead text; assume it is in by Jan 4
# S2's "box cut and fitted" (one working day in the progression network, flat/out/schedule_flat.md): the door's and
# walls' holes on the VF-4, then fitting. Hours are this plan's estimate: VF-4 4 h (3-6), bench 2 h (1.5-3).
BOX = dict(state="S2", name="the box's holes and fit (E1)", steps=[("VF-4", 4.0), ("hand", 2.0)],
           ratios=(0.75, 1.5), kind="here", vendor="", ops=["VF-4", "hand"])
VENDOR_IN = {"OSH Cut": D(2026, 12, 22), "SendCutSend": D(2026, 12, 28)}

# hours each person can give on each date (issue 455, 2026-12-16): confirmed windows only
FULL, HALF, CLASS_DAY = 7.0, 3.5, 4.0


def days():
    d = START
    while d <= END:
        yield d
        d += dt.timedelta(days=1)


def workday(d):
    return d.weekday() < 5 and d not in HOLIDAYS


BREAK_DAYS = [D(2026, 12, 21), D(2026, 12, 22), D(2026, 12, 23), D(2026, 12, 28), D(2026, 12, 29), D(2026, 12, 30),
              D(2027, 1, 4), D(2027, 1, 5)]
PEOPLE = {
    # Dec 17-18 less the hour the bookings, the print set-up and the hand-off video take (FIXED below)
    "Chris": {D(2026, 12, 17): FULL - 1.0, D(2026, 12, 18): HALF - 0.5, D(2027, 1, 4): FULL, D(2027, 1, 5): FULL,
              D(2027, 1, 6): CLASS_DAY},
    "Josh": {**{d: FULL for d in BREAK_DAYS}, D(2027, 1, 6): CLASS_DAY},
    # follow-up of 2026-12-16 22:35 UTC: "in person a lot from Saturday, Dec 19", and remote too. Weekends are remote
    # work (FIXED below); her days and hours are this plan's assumption until she confirms them.
    "Audrey": {**{d: FULL for d in BREAK_DAYS}, D(2027, 1, 6): CLASS_DAY},
}
CONFIRMED = ("Chris", "Josh")          # the windows given on issue 455 itself
EXTRA = "open slot (Jacob, Carl or Gage)"


def lab_open(d, scenario):
    if not workday(d):
        return False
    if scenario == "B":
        return d < D(2026, 12, 19) or d >= D(2027, 1, 4)
    return True


SUPERVISION = {
    "ST-25Y": "117 EB open; a 117 EB lab assistant runs or signs off the Haas (Michael Keyes, to confirm). Outside "
              "posted hours: permission from the lab's supervisor or Dave Laws",
    "DM-1": "as ST-25Y", "VF-4": "as ST-25Y",
    "Pro 404": "117 EB open; router training (the booking site's 'no assistance needed')",
    "H2D": "none: the lab's printer, unattended; read its nozzle diameters first",
    "hand": "none beyond the lab's rules (no laser, no powder)",
    "CAM": "none (desk; anywhere)",
}
WHERE = {"ST-25Y": "117 EB", "DM-1": "117 EB", "VF-4": "117 EB", "Pro 404": "117 EB", "H2D": "lab printer",
         "hand": "lab bench", "CAM": "desk"}


def pieces_and_hours():
    """Per piece: state, ordered steps [(bucket, expected h)], (low, high) ratios, kind and vendor (route.py's mix)."""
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
        people = [(n, a[d] - pre.get((d, n), 0.0)) for n, a in PEOPLE.items() if d in a and (who is None or n in who)]
        if extra:
            people.append((EXTRA, (FULL if d != END else CLASS_DAY) - pre.get((d, EXTRA), 0.0)))
        mcap = defaultdict(lambda: MACH_CAP_TUE if d.weekday() == 1 else MACH_CAP)
        mcap[PRINTER] = PRINTER_CAP
        for m in CNC + (PRINTER,):
            mcap[m] -= pre.get((d, m), 0.0)
        for name, avail in people:
            t = avail
            while t > 0.01:
                pick = None
                # state by state (S1's pieces before S2's); within a state, machine time first (it is the scarce
                # thing on days 117 EB is open), then the CAM that unlocks it, then the bench
                for st, pref in [(st, pref) for st in states for pref in ("machine", "CAM", "hand")]:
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
                            if b in CNC and (not lab_open(d, scenario) or d < STOCK_IN or mcap[b] <= 0.01):
                                break
                            if pid == "E1 box" and d < BOX_IN:
                                break
                            if b == PRINTER and mcap[b] <= 0.01:
                                break
                            if b == "hand" and p["kind"] == "vendor" and d < VENDOR_IN.get(p["vendor"], START):
                                break
                            if b == "hand" and p["kind"] == "here" and d < STOCK_IN and \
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
    dict(key="S1b", short="S1 optics", state="S1", name="S1: laser, cabinet and optics on the bench",
         hours=(8, 14, 20), after=["S1a"], shop=True,
         parts=["L1", "L3", "L4", "L5b", "L6", "L7", "C6"], gate=""),   # MON4's coaxial branch goes on after S1's checks
    dict(key="S1c", short="S1 checks", state="S1", name="S1: guide-laser and scanner checks", hours=(10, 14, 21), after=["S1b"],
         shop=True, parts=["L5b"],
         gate="a Windows PC with a free PCIe slot (C1: a spare in the lab, or a new one about Jan 8), and the LSO's "
              "word on guide-laser work in CB 154"),
    dict(key="S2a", short="S2 box and interlocks", state="S2", name="S2: box fitted, interlocks wired and proven", hours=(10, 14, 20),
         after=["S1b"], shop=True, parts=["E1", "S1", "S5", "S6", "C2", "C3", "C4", "C6b"], gate=""),
    dict(key="S2b", short="S2 full power", state="S2", name="S2: full power into the dump", hours=(7, 7, 14), after=["S1c", "S2a"],
         shop=True, parts=["L8b", "L9"],
         gate="the LSO's registration and SOP; the 208/240 V circuit; Facilities' chilled-water tie-in (L10w)"),
    dict(key="F0a", short="FT-0 in the box", state="FT-0", name="FT-0: assembled in the box", hours=(7, 10, 14), after=["S2a"], shop=True,
         parts=["H1", "H3", "G3", "G4", "F1", "M4", "E6"], gate=""),
    dict(key="F0b", short="FT-0 purge and heat", state="FT-0", name="FT-0: purge and heat, with the O2 log", hours=(5, 7, 10), after=["F0a"],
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


# rows whose slow line has an in-stock substitute (order-now.md): the date the plan uses instead
ARRIVAL_OVERRIDE = {
    "S1": PARTS_UNKNOWN_IN,   # IDEC's FB3W-413Z box is a 27-week factory order: an in-stock 4-hole 22 mm box instead;
                              # the tower light (about 15 days) is needed for full power, not for proving the interlocks
}


def arrivals():
    """parts.csv id -> (expected, latest) date in hand, for orders placed Dec 17 (out/order-now.csv)."""
    out = {k: (v, None) for k, v in ARRIVAL_OVERRIDE.items()}
    path = OUT / "order-now.csv"
    if not path.exists():
        return out
    for r in csv.DictReader(open(path, newline="")):
        if r["id"] in ARRIVAL_OVERRIDE:
            continue
        lo = R.fnum(r["lead_bd_low"]) if r["lead_bd_low"].strip() else None
        hi = R.fnum(r["lead_bd_high"]) if r["lead_bd_high"].strip() else None
        if hi is None:
            out[r["id"]] = (PARTS_UNKNOWN_IN, None)
        else:
            mid = bd_fwd(START, int(-(-((lo if lo is not None else hi) + hi) // 2)))
            if "not read" in r["stock_and_lead_today"]:    # a line with no lead time: assume PARTS_UNKNOWN_IN
                out[r["id"]] = (max(mid, PARTS_UNKNOWN_IN), None)
            else:
                out[r["id"]] = (mid, bd_fwd(START, int(hi)))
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
                waits[a["key"]] = f"{a['state']}'s shop pieces (not done by Jan 6)"
                continue
            start = max(start, bd_fwd(finish[a["state"]], 0))
        left = a["hours"][case]
        d = start
        while left > 0.01 and d <= END:
            if workday(d):
                people = [(n, av[d]) for n, av in PEOPLE.items() if d in av and (who is None or n in who)]
                if extra:
                    people.append((EXTRA, FULL if d != END else CLASS_DAY))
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
            waits[a["key"]] = f"not finished by Jan 6 ({left:.0f} person-hours left)"
        else:
            done[a["key"]] = d
    return rows, done, waits


def fmt_d(d):
    return d.strftime("%a %b %-d") if d else "after Jan 6"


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
               D(2027, 1, 5), D(2027, 1, 6)]
FIXED = [
    (D(2026, 12, 17), "Sterling", "orders", "Order the 'order now' group and the rows due Dec 17 in order-now.md "
     "through ME Orders, and the shop stock (order-now.md section 6) from McMaster", "none"),
    (D(2026, 12, 17), "Chris", "bookings", "Book the ST-25Y, DM-1 and VF-4 with 117 EB for Dec 21-23, Dec 28-30 and "
     "Jan 4-6, and ask for its break hours and who can sign people off over the break", "none"),
    (D(2026, 12, 17), "Chris", "fit-check prints", "Start the fit-check copies: window stack MK-02a/d/e (A1 or MK4S, "
     "PLA), beam-tube half-shells MK-10a (XL), T3 block and heater plate MK-24/25 (MK4S or A1), T3 nozzle and "
     "collector MK-27a/c (Form 4, Clear V5)", "117 EB open for its printers; read the nozzle diameters first"),
    (D(2026, 12, 18), "Chris", "hand-off", "Record a short POV video of the DM-1 set-up and of the posted programs "
     "proved out on the control's graphics, and write the hand-off notes for Josh and Audrey", "117 EB open"),
    (D(2026, 12, 19), "Brandon", "review (remote)", "Check order-now.md against parts.csv and the vendor pages: part "
     "numbers, quantities, lead times and order-by dates; comments on issue 455", "none (remote)"),
    (D(2026, 12, 19), "Audrey", "prep (remote)", "Read the S1 and S2 drawings and set-up sheets "
     "(../fab/out/setup-sheets.md), simulate the S1 programs in ../fab/gcode/ (CAMotics or NC Viewer), and read "
     "117 EB's rules", "none (remote)"),
    (D(2026, 12, 20), "Brandon", "CAM review (remote)", "Review the CAM and programs for Monday's pieces (S1 and S2 in "
     "out/queue.md) and the hand-off notes", "none (remote)"),
    (D(2026, 12, 20), "Audrey", "prep (remote)", "Finish Saturday's reading; list what to ask at 117 EB on Monday "
     "(sign-off, tooling, stock storage)", "none (remote)"),
    (D(2026, 12, 21), "Ronnie, Chris", "video review (remote)", "Review Chris's DM-1 hand-off video and the fit-check "
     "photos; comments on issue 455 within a day", "none (remote)"),
    (D(2026, 12, 23), "Ronnie, Chris", "video review (remote)", "Review the S1 and S2 first-article videos: the "
     "window-ring seat and the beam-tube slitting", "none (remote)"),
    (D(2026, 12, 30), "Ronnie, Chris", "video review (remote)", "Review the FT-0 videos: the plate-and-rod potting, "
     "the MK-03 bore gate and the rod gland", "none (remote)"),
] + [(d, "Brandon", "video and CAM review (remote)", "Review the previous shop day's POV videos and the next day's "
      "programs; comments on issue 455", "none (remote)") for d in REVIEW_DAYS]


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
                     {p for v in asm_day[d].values() for p in v}, key=lambda n: list(PEOPLE).index(n)
                     if n in PEOPLE else 9)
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
            (desk if ("remote" in what or what in ("orders", "bookings")) else bench).append(f"{what} ({who})")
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


PEOPLE_SETS = [("Chris + Josh", ("Chris", "Josh"), False), ("+ Audrey (the plan)", None, False),
               ("+ Audrey + one more", None, True)]


def main():
    OUT.mkdir(exist_ok=True)
    P = pieces_and_hours()
    # the day-by-day plan: scenario A, expected hours, Chris, Josh and Audrey
    sessions, finish, rem, asm, done, waits = plan(P, "A", 1, False)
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
    for sc in ("A", "B"):
        for label, who, extra in PEOPLE_SETS:
            for case, cname in ((0, "low"), (1, "expected"), (2, "high")):
                _, fin, rm, _, dn, wt = plan(P, sc, case, extra, who)
                scen[f"{sc}|{label}|{cname}"] = dict(
                    finish={s_: (fin[s_].isoformat() if fin.get(s_) else None) for s_ in TO_FT1},
                    left_h={s_: round(v, 1) for s_, v in rm.items()},
                    assembly_done={k: v.isoformat() for k, v in dn.items()}, assembly_waits=wt)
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
         "how far the assembly gets, by scenario. A: 117 EB keeps its semester hours on BYU working days. B: 117 EB "
         "is closed from Dec 19 until Mon Jan 4. People: Chris and Josh (the windows on issue 455), plus Audrey (the "
         "plan), plus one more person on every working day (Jacob, Carl or Gage). 'after Jan 6' means the state's "
         "pieces aren't all done by Jan 6; the hours left are in brackets. Assembly steps behind a gate (the PC, "
         "the LSO, Facilities, EHS) aren't placed.", "",
         "| Lab | People | Hours | " + " | ".join(TO_FT1) + " | Assembly done by Jan 6 |",
         "|---|---|---|" + "---|" * len(TO_FT1) + "---|"]
    names = {a["key"]: a["short"] for a in ASSEMBLY}
    for k, v in scen.items():
        sc, ppl, cname = k.split("|")
        cells = []
        for s_ in TO_FT1:
            f = v["finish"][s_]
            lh = v["left_h"].get(s_, 0)
            cells.append(fmt_d(D.fromisoformat(f)) if f else f"after Jan 6 ({'<1' if lh < 1 else f'{lh:.0f}'} h left)")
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
