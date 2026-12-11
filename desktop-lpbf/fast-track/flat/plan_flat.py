"""The shop calendar and the progression network's milestones with FT-1's flat parts (#260, PR 294, 2026-12-11).

fab/plan.py's model, unchanged: each piece is a CAM task and a floor task (after its CAM and after its stock or parts
arrive), list-scheduled for one to three people who both program and cut, 8 h a working day, pieces in the order of
the state that needs them; the finish day of each state's pieces then replaces the network's shop task in
cad/ft_progression.py (scenario A), whose milestones come out in weeks. Here:
  - the hours are hours_flat.py's: the flat pieces take only their CAM (flat pattern and drawing) on day 0, then
    receiving, deburr and the hand work once the vendor's parts arrive;
  - a flat piece, and a simplified piece whose blank or layers come from the vendor, is ready on VENDOR_DAY (working
    days after the order; from quotes/quotes.csv's fastest OSH Cut option for the slowest flat piece, plus a day in
    transit, else the default below);
  - the sheet parts already sent out (hopper walls, shields) go to OSH Cut too, and arrive the same day; McMaster
    stock for the machined pieces on day 1, as fab/plan.py.
Milestones are given at the network's early end (as fab/plan.py) and at its late end (every order, approval and
assembly step at the long end of its range), so the 3-week question is answered at both ends.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/plan_flat.py [VENDOR_DAY]   -> out/plan_flat.json, out/plan_flat.md
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT / "fab"))
sys.path.insert(0, str(FT / "cad"))
import plan as PL  # noqa: E402

VENDOR_DAY_DEFAULT = 4          # estimate, used only if quotes/quotes.csv has no OSH Cut ship dates
ORDER_DAY = dt.date(2026, 12, 14)   # a Monday: the day the orders would go out if decided this week (assumption)


def workdays_between(d0, d1):
    n, d = 0, d0
    while d < d1:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def _ship_workdays(r):
    """working days from the order to shipping: OSH Cut states 'Ships Today' or 'Ships in N business days'; else the
    dates (read in UTC, which is the evening before in Utah, so the dates can run a day short)"""
    import re
    lt = r.get("lead_time", "")
    if "today" in lt.lower():
        return 0
    m = re.search(r"(\d+)\s+business day", lt)
    if m:
        return int(m.group(1))
    try:
        ship = dt.date.fromisoformat(r["ship_or_delivery_date"][:10])
        read = dt.date.fromisoformat(r["date_read_utc"][:10])
    except (ValueError, KeyError):
        return None
    return workdays_between(read, ship)


def vendor_day_from_quotes(option=None):
    """Working day the vendor's flat parts are in hand: the FT-1 set's cart (one OSH Cut order) at its fastest lead
    option (or the option named), else the slowest flat piece's fastest option; + 1 day in transit (Utah to Provo,
    ground; an estimate). None if no quotes."""
    p = FT / "quotes" / "quotes.csv"
    if not p.exists():
        return None, "no quotes/quotes.csv"
    # the flat request's own reads (OSH Cut's API); the browser carts of the quotes request are other designs
    rows = [r for r in csv.DictReader(open(p)) if "osh" in r.get("site", "").lower()
            and r.get("source", "API") == "API"]
    sets = [r for r in rows if r.get("part", "").startswith("FT-1 flat set") and _ship_workdays(r) is not None
            and (option is None or r.get("option") == option)]
    if sets:
        r = min(sets, key=_ship_workdays)
        wd = _ship_workdays(r)
        return wd + 1, "OSH Cut, the FT-1 flat set in one cart, %s (%s, $%s): %d working days to ship, +1 in transit" % (
            r.get("option"), r.get("lead_time"), r.get("price_usd"), wd)
    best = {}
    for r in rows:
        if option is not None and r.get("option") != option:
            continue
        wd = _ship_workdays(r)
        if wd is None:
            continue
        k = r.get("parent") or r.get("part")
        if k not in best or wd < best[k]:
            best[k] = wd
    if not best:
        return None, "no OSH Cut ship dates in quotes.csv"
    slow = max(best.values())
    return slow + 1, "OSH Cut's fastest option for the slowest of %d flat pieces: %d working days to ship, +1 in transit" % (
        len(best), slow)


def rows_flat():
    H = json.loads((HERE / "out" / "hours_flat.json").read_text())
    rows, outs = [], set()
    for d in H["pieces"]:
        f = d["flat"]
        disp = d["disposition"].lower()
        route = f["route"]
        if disp == "flat" or disp == "already sheet":
            route = "sheet: " + route
        rows.append(dict(pid=d["pid"], state=d["state"], route=route, cam_h=f["cam_h"], total_h=f["total_h"],
                         low_h=f["low_h"], high_h=f["high_h"], byu_h_split=f["total_h"]))
        if d.get("outsourced") and disp.startswith("machined, simplified"):
            outs.add(d["pid"])
    return rows, outs


def run(rows, vendor_day, outs, label, in_house=frozenset()):
    need = PL.need_dates()
    cube_day = int(need["_cube_arrives"][0])
    PL.SCS_DAY = vendor_day
    PL.IN_HOUSE_SHEET = set(in_house)
    res = []
    for case in ("low", "exp", "high"):
        for people in (1, 2, 3):
            tasks = PL.piece_tasks(rows, case, "", cube_day)
            tasks = [(t[0], t[1], t[2], t[3], max(t[4], vendor_day * PL.DAY) if t[0] in outs else t[4]) for t in tasks]
            bys, log = PL.simulate(tasks, people)
            fin = {s: round(bys.get(s, 0.0) / PL.DAY, 2) for s in PL.STATES}
            res.append(dict(case=case, people=people, done_day=fin, milestones=milestones_both(fin)))
    return dict(label=label, vendor_day=vendor_day, runs=res)


def milestones_both(done_day):
    tasks = PL.FP.tasks_for(PL.SCN)
    t = {k: (v[0], v[1], v[2]) for k, v in tasks.items()}
    for s in PL.NET_STATES:
        d = done_day[s]
        t[PL.SHOP[s]] = ((d, d), [], "fixed")
    f = PL.FP.F.forward(t)
    return {m: dict(early_wk=round(f[m][2] / 5, 2), late_wk=round(f[m][3] / 5, 2)) for m in PL.FP.MILESTONES}


def critical_path(done_day, end=0):
    """The chain of tasks that sets FT-1 FIRST COUPONS at the early (end=0) or late (end=1) end."""
    tasks = PL.FP.tasks_for(PL.SCN)
    t = {k: (v[0], v[1], v[2]) for k, v in tasks.items()}
    for s in PL.NET_STATES:
        d = done_day[s]
        t[PL.SHOP[s]] = ((d, d), [], "fixed")
    f = PL.FP.F.forward(t)
    chain, k = [], "FT-1 FIRST COUPONS"
    while k:
        chain.append(dict(task=k, finish_day=round(f[k][2 + end], 1), dur=t[k][0][end]))
        deps = t[k][1]
        if not deps:
            break
        k = max(deps, key=lambda x: f[x][2 + end])
    return chain[::-1]


def main():
    vday, basis = (int(sys.argv[1]), "given") if len(sys.argv) > 1 else vendor_day_from_quotes()
    if vday is None:
        vday, basis = VENDOR_DAY_DEFAULT, "default (estimate): " + basis
    H = json.loads((FT / "fab" / "out" / "hours.json").read_text())
    base = run(H["pieces"], 5, set(), "machined (fab/out/hours.json, SendCutSend sheet on day 5)", in_house={"MK-18b"})
    rows, outs = rows_flat()
    flat = run(rows, vday, outs, "flat (flat/out/hours_flat.json, vendor parts on day %d)" % vday)
    exp2 = [r for r in flat["runs"] if r["case"] == "exp" and r["people"] == 2][0]
    exp1 = [r for r in flat["runs"] if r["case"] == "exp" and r["people"] == 1][0]
    cp = {"exp, 1 person, early end": critical_path(exp1["done_day"], 0),
          "exp, 2 people, early end": critical_path(exp2["done_day"], 0),
          "exp, 2 people, late end": critical_path(exp2["done_day"], 1)}
    # sensitivity: OSH Cut's Expedited, Standard and Standby options instead of the fastest
    sens = {}
    for opt in ("Expedited", "Standard", "Standby"):
        vd, b = vendor_day_from_quotes(opt)
        if vd is not None and vd != vday:
            fr = run(rows, vd, outs, "flat, OSH Cut %s (vendor parts on day %d)" % (opt, vd))
            sens[opt] = dict(vendor_day=vd, basis=b, runs=[dict(case=r["case"], people=r["people"],
                                                                done_ft1=r["done_day"]["FT-1"],
                                                                coupons=r["milestones"]["FT-1 FIRST COUPONS"])
                                                           for r in fr["runs"]])
    res = dict(method=__doc__.split("\n\n")[1], vendor_day=vday, vendor_day_basis=basis, order_day=str(ORDER_DAY),
               machined=base, flat=flat, critical_path=cp, vendor_option_sensitivity=sens)
    OUT.mkdir(exist_ok=True)
    (OUT / "plan_flat.json").write_text(json.dumps(res, indent=1))
    names = {"low": "low", "exp": "expected", "high": "high"}
    L = ["Vendor parts in hand on working day %d (%s)." % (vday, basis), "",
         "| Hours | People | FT-1's pieces done, working day: machined -> **flat** | FT-0 first tracks, weeks (early / late end): "
         "machined -> **flat** | FT-1 first coupons, weeks (early / late end): machined -> **flat** |",
         "|---|---:|---|---|---|"]
    for a, b in zip(base["runs"], flat["runs"]):
        ma, mb = a["milestones"], b["milestones"]
        L.append("| %s | %d | %.1f -> **%.1f** | %.1f / %.1f -> **%.1f / %.1f** | %.1f / %.1f -> **%.1f / %.1f** |" % (
            names[a["case"]], a["people"], a["done_day"]["FT-1"], b["done_day"]["FT-1"],
            ma["FT-0 FIRST TRACKS"]["early_wk"], ma["FT-0 FIRST TRACKS"]["late_wk"],
            mb["FT-0 FIRST TRACKS"]["early_wk"], mb["FT-0 FIRST TRACKS"]["late_wk"],
            ma["FT-1 FIRST COUPONS"]["early_wk"], ma["FT-1 FIRST COUPONS"]["late_wk"],
            mb["FT-1 FIRST COUPONS"]["early_wk"], mb["FT-1 FIRST COUPONS"]["late_wk"]))
    for opt, s in sens.items():
        L += ["", "With OSH Cut's %s option instead (%s): FT-1 first coupons, weeks (early / late end), expected hours, "
              "1 / 2 / 3 people: %s." % (opt, s["basis"], "; ".join(
                  "%.1f / %.1f" % (r["coupons"]["early_wk"], r["coupons"]["late_wk"]) for r in s["runs"] if r["case"] == "exp"))]
    L += ["", "Critical path to FT-1's first coupons (flat, expected hours):", ""]
    for k, ch in cp.items():
        L.append("- **%s:** " % k + " -> ".join("%s (day %.1f)" % (c["task"], c["finish_day"]) for c in ch))
    (OUT / "plan_flat.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
