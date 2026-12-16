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

Writes out/break-plan.csv, out/break-plan.ics, out/break-plan.json and out/break-scenarios.md; break-plan.md is the
narrative that cites them. Standard library only.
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


PEOPLE = {
    # Dec 17-18 less the hour the orders, the print set-up and the hand-off video take (FIXED below)
    "Chris": {D(2026, 12, 17): FULL - 1.0, D(2026, 12, 18): HALF - 0.5, D(2027, 1, 4): FULL, D(2027, 1, 5): FULL,
              D(2027, 1, 6): CLASS_DAY},
    "Josh": {D(2026, 12, 21): FULL, D(2026, 12, 22): FULL, D(2026, 12, 23): FULL, D(2026, 12, 28): FULL,
             D(2026, 12, 29): FULL, D(2026, 12, 30): FULL, D(2027, 1, 4): FULL, D(2027, 1, 5): FULL,
             D(2027, 1, 6): CLASS_DAY},
}
EXTRA = "open slot (Jacob, Carl, Gage or Michael)"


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


def queue_order(P):
    """Pieces in build order: state, then queue.md's machine order, with FT-0's MK-06a and MK-04 first."""
    first = {"MK-06a": 0, "MK-04": 1}
    mach_rank = {"ST-25Y": 0, "VF-4": 1, "DM-1": 2, "H2D": 3, "Pro 404": 4}

    def key(pid):
        p = P[pid]
        m = next((s[0] for s in p["steps"] if s[0] in mach_rank), "zz")
        return (STATES.index(p["state"]), first.get(pid, 9), 0 if p["kind"] == "here" else 1,
                mach_rank.get(m, 9), pid)
    return sorted((pid for pid in P if P[pid]["kind"] != "buy"), key=key)


def schedule(P, scenario="A", case=1, extra=False, states=TO_FT1):
    """Greedy fill. case: 0 low, 1 expected, 2 high. Returns (sessions, finish date per state, leftover hours)."""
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
        people = [(n, a[d]) for n, a in PEOPLE.items() if d in a]
        if extra:
            people.append((EXTRA, FULL if d != END else CLASS_DAY))
        mcap = defaultdict(lambda: MACH_CAP_TUE if d.weekday() == 1 else MACH_CAP)
        mcap[PRINTER] = PRINTER_CAP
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


COMMISSION_DAYS = 7      # S1 checks 2, S2 interlocks 1, S2 full power 1, FT-0 assembled 1, purge and heat 1, tracks 1
OVERLAP_WITH_EXTRA = 4   # with a third person, S1's checks and S2 (4 days) run while the shop finishes


def wd_after(d, n):
    """The nth BYU working day after d."""
    while n > 0:
        d += dt.timedelta(days=1)
        if workday(d) or (d > END and d.weekday() < 5):
            n -= 1
    return d


def first_tracks(shop_done, ready, extra):
    """First tracks: the commissioning chain after the later of FT-0's pieces and the approvals/Facilities."""
    if extra:
        start = max(wd_after(shop_done, 0), ready)
        n = COMMISSION_DAYS - OVERLAP_WITH_EXTRA if ready <= shop_done else COMMISSION_DAYS
        return wd_after(max(shop_done, ready), n) if ready <= shop_done else wd_after(ready, COMMISSION_DAYS - 1)
    return wd_after(max(shop_done, ready), COMMISSION_DAYS)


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


# fixed sessions that the greedy fill doesn't make: no-shop work for people who are away, prints, videos, assembly
FIXED = [
    (D(2026, 12, 17), "Chris", "orders", "Send Sterling the order list (order-now.md) and the stock list for ME "
     "Orders; book the ST-25Y, DM-1 and VF-4 for Dec 21-23 and Dec 28-30 with 117 EB", "none"),
    (D(2026, 12, 17), "Chris", "fit-check prints", "start the fit-check copies: window stack MK-02a/d/e (A1 or MK4S, "
     "PLA), beam-tube half-shells MK-10a (XL), T3 block and heater plate MK-24/25 (MK4S or A1), T3 nozzle and "
     "collector MK-27a/c (Form 4, Clear V5)", "117 EB open for its printers; the H2D and A1 minis are the lab's"),
    (D(2026, 12, 18), "Chris", "hand-off", "record a short video of the DM-1 set-up and the posted programs' prove-out "
     "on the control's graphics, and write the hand-off notes for Josh", "117 EB open"),
    (D(2026, 12, 21), "Ronnie, Chris", "video review", "review the S1 first-article video (DM-1) and the fit-check "
     "photos; comments in the issue thread within a day", "none (remote)"),
    (D(2026, 12, 23), "Ronnie, Chris", "video review", "review the S2 videos: window-ring seat and beam-tube slitting",
     "none (remote)"),
    (D(2026, 12, 30), "Ronnie, Chris", "video review", "review the FT-0 videos: the plate-and-rod potting, the MK-03 "
     "bore gate, the rod gland", "none (remote)"),
]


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
    path.write_text("\r\n".join(L) + "\r\n")
    return n


def write_days(rows, path):
    """The day-by-day table: every date, its sessions (machine, pieces, hours low / expected / high, who, supervision)."""
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["date"]].append(r)
    fixed = defaultdict(list)
    for d, who, what, text, sup in FIXED:
        fixed[d].append((who, what, text, sup))
    L = ["| Date | Where and machine | Pieces (state) | Hours, low / exp. / high | Who | Supervision |",
         "|---|---|---|---|---|---|"]
    for d in days():
        ds = d.strftime("%a %b %-d")
        if d in HOLIDAYS:
            L.append(f"| {ds} | {HOLIDAYS[d]}: no work | | | | |")
            continue
        if d.weekday() >= 5:
            continue
        if not by_day[d] and not fixed[d]:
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
        for who, what, text, sup in fixed[d]:
            L.append(f"| {ds} | {what} | {text} | | {who} | {sup} |")
    path.write_text("\n".join(L) + "\n")


def main():
    OUT.mkdir(exist_ok=True)
    P = pieces_and_hours()
    # the day-by-day plan: scenario A, expected hours, confirmed people only
    sessions, finish, rem = schedule(P, "A", 1, False)
    rows = group_sessions(P, sessions)
    with open(OUT / "break-plan.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "weekday", "person", "where", "machine_or_work", "states", "pieces", "hours_low",
                    "hours_expected", "hours_high", "supervision"])
        for r in rows:
            w.writerow([r["date"].isoformat(), r["date"].strftime("%a"), r["person"], r["where"], r["bucket"],
                        " ".join(r["states"]), " ".join(r["pieces"]), f"{r['lo']:.1f}", f"{r['h']:.1f}",
                        f"{r['hi']:.1f}", r["supervision"]])
        for d, who, what, text, sup in FIXED:
            w.writerow([d.isoformat(), d.strftime("%a"), who, "", what, "", "", "", "", "", sup + "; " + text])
    n_ev = ics(rows, FIXED, OUT / "break-plan.ics")
    write_days(rows, OUT / "break-days.md")
    # scenarios
    scen = {}
    for sc in ("A", "B"):
        for extra in (False, True):
            for case, cname in ((0, "low"), (1, "expected"), (2, "high")):
                _, fin, rm = schedule(P, sc, case, extra)
                scen[f"{sc}|{'+1' if extra else 'confirmed'}|{cname}"] = dict(
                    finish={s: (fin[s].isoformat() if fin[s] else None) for s in TO_FT1},
                    left_h={s: round(v, 1) for s, v in rm.items()})
    # totals for the break by person and bucket (scenario A, expected)
    by_person = defaultdict(float)
    by_bucket = defaultdict(float)
    for s in sessions:
        by_person[s["person"]] += s["hours"] if s["bucket"] != PRINTER else 0.0
        by_bucket[s["bucket"]] += s["hours"]
    need = defaultdict(lambda: [0.0, 0.0, 0.0])
    for pid, p in P.items():
        for b, h in p["steps"]:
            for i, f in enumerate((p["ratios"][0], 1.0, p["ratios"][1])):
                need[(p["state"], b)][i] += h * f
    json.dump(dict(finish_A_expected={s: (finish[s].isoformat() if finish[s] else None) for s in TO_FT1},
                   left_A_expected={s: round(v, 1) for s, v in rem.items()}, scenarios=scen,
                   hours_by_person={k: round(v, 1) for k, v in by_person.items()},
                   hours_by_bucket={k: round(v, 1) for k, v in by_bucket.items()},
                   need={f"{s}|{b}": [round(x, 1) for x in v] for (s, b), v in sorted(need.items())},
                   events=n_ev), open(OUT / "break-plan.json", "w"), indent=1)
    # scenario table
    L = ["# Winter-break scenarios (`break_plan.py`)", "",
         "When each state's shop pieces are done (made here, printed, and the bench work on the vendor pieces), by "
         "scenario. A: 117 EB keeps its semester hours on BYU working days. B: 117 EB is closed from Dec 19 until "
         "Mon Jan 4. 'Confirmed' uses only Chris's and Josh's windows on issue 455; '+1' adds one more person on "
         "every working day (Jacob, Carl, Gage or Michael). 'after Jan 6' means the state's pieces aren't all done by "
         "Jan 6; the hours left are in brackets.", "",
         "| Scenario | People | Hours | " + " | ".join(TO_FT1) + " |", "|---|---|---|" + "---|" * len(TO_FT1)]
    for k, v in scen.items():
        sc, ppl, cname = k.split("|")
        cells = []
        for s in TO_FT1:
            f = v["finish"][s]
            cells.append(fmt_d(D.fromisoformat(f)) if f else f"after Jan 6 ({v['left_h'].get(s, 0):.0f} h left)")
        L.append(f"| {sc} | {ppl} | {cname} | " + " | ".join(cells) + " |")
    (OUT / "break-scenarios.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print("A expected, confirmed: finish", {s: fmt_d(finish[s]) for s in TO_FT1})
    print("hours by person", {k: round(v, 1) for k, v in by_person.items()}, "events", n_ev)


if __name__ == "__main__":
    main()
