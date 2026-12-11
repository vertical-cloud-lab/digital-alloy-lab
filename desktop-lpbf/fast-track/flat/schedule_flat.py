"""The 3-week schedule with FT-1's flat parts, drawn on calendar dates (#260, PR 294, 2026-12-11).

cad/ft_progression.py's network (scenario A: stages on PCards), every task that leads to FT-1's first coupons, with
the shop tasks fixed at plan_flat.py's finish days for the case named below and the vendor's flat parts arriving on
plan_flat.py's vendor day. Bars are each task's early-end window; the thin line runs on to its late-end finish (every
order, approval and assembly step at the long end of its range). Outlined bars are the critical path to the first
coupons at the early end. Working days map to dates from ORDER_DAY, skipping weekends and the holidays below.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/schedule_flat.py [case people]   -> img/schedule-3wk.png,
                                                                                      out/schedule_flat.json, .md
"""
from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
IMG = HERE / "img"
sys.path.insert(0, str(FT / "fab"))
sys.path.insert(0, str(FT / "cad"))
import plan as PL  # noqa: E402

ORDER_DAY = dt.date(2026, 12, 14)        # assumption: decided this week, orders out the following Monday
# BYU staff holidays as listed by acadcalendar.com (third-party, not confirmed with BYU HR): Dec 24-25, Dec 31, Jan 1.
# Zaber's site (read 2026-12-09): closed Dec 25, Dec 28 and Jan 1. OSH Cut's holiday schedule was not read.
# Martin Luther King Jr. Day (Mon 2027-01-18), a federal holiday, is assumed to be a BYU holiday too: it only moves
# late-end dates.
HOLIDAYS = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1),
            dt.date(2027, 1, 18)}
FLAT_TASK = "flat parts in hand (OSH Cut)"


def workday_dates(n, start=ORDER_DAY, holidays=HOLIDAYS):
    """date of working day k (k = 0 is the order day), for k = 0..n"""
    out, d = [start], start
    while len(out) <= n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in holidays:
            out.append(d)
    return out


def end_date(dates, x):
    """the working day a task that ends at x (working days from the order day's start) ends on: x = 2.0 is the end of
    the order day's second working day, dates[1]"""
    k = max(0, math.ceil(x - 1e-6) - 1)
    return dates[min(k, len(dates) - 1)]


def network(done_day, vendor_day):
    tasks = PL.FP.tasks_for(PL.SCN)
    t = {k: (v[0], v[1], v[2]) for k, v in tasks.items()}
    kind = {k: v[3] for k, v in tasks.items()}
    for s in PL.NET_STATES:
        d = done_day[s]
        t[PL.SHOP[s]] = ((d, d), [], "fixed: plan_flat.py's shop finish")
    t[FLAT_TASK] = ((vendor_day, vendor_day), [], "plan_flat.py's vendor day")
    kind[FLAT_TASK] = "orders"
    f = PL.FP.F.forward(t)
    return t, kind, f


def ancestors(t, k, acc=None):
    acc = set() if acc is None else acc
    for d in t[k][1]:
        if d not in acc:
            acc.add(d)
            ancestors(t, d, acc)
    return acc


def critical(t, f, k="FT-1 FIRST COUPONS", end=0):
    chain = [k]
    while t[k][1]:
        k = max(t[k][1], key=lambda x: f[x][2 + end])
        chain.append(k)
    return chain[::-1]


def main():
    case = sys.argv[1] if len(sys.argv) > 1 else "exp"
    people = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    P = json.loads((OUT / "plan_flat.json").read_text())
    run = [r for r in P["flat"]["runs"] if r["case"] == case and r["people"] == people][0]
    vday = P["vendor_day"]
    t, kind, f = network(run["done_day"], vday)
    goal = "FT-1 FIRST COUPONS"
    keep = ancestors(t, goal) | {goal, FLAT_TASK}
    keep -= {"FT-1V FIRST COUPONS (< 100 ppm)"}
    crit = set(critical(t, f, goal, 0))
    order = {"orders": 0, "approvals": 1, "S1": 2, "S2": 3, "FT-0": 4, "FT-1": 5}
    rows = sorted(keep, key=lambda k: (order.get(kind[k], 9), f[k][2], k))
    n = int(max(f[k][3] for k in rows)) + 2
    dates = workday_dates(n + 5)
    dates_long = workday_dates(80)
    rec = []
    for k in rows:
        rec.append(dict(task=k, group=kind[k], start=round(f[k][0], 1), finish=round(f[k][2], 1),
                        finish_late=round(f[k][3], 1), critical=k in crit,
                        finish_date=str(end_date(dates, f[k][2])), finish_date_late=str(end_date(dates, f[k][3])),
                        basis=t[k][2]))
    goal_wd = (f[goal][2], f[goal][3])
    res = dict(case=case, people=people, vendor_day=vday, order_day=str(ORDER_DAY), holidays=sorted(map(str, HOLIDAYS)),
               first_coupons_workdays=[round(x, 1) for x in goal_wd],
               first_coupons_dates=[rec[[r["task"] for r in rec].index(goal)]["finish_date"],
                                    rec[[r["task"] for r in rec].index(goal)]["finish_date_late"]],
               three_calendar_weeks_end=str(ORDER_DAY + dt.timedelta(days=18)),
               workdays_in_three_calendar_weeks=sum(1 for d in dates if d <= ORDER_DAY + dt.timedelta(days=18)),
               critical_path=[k for k in critical(t, f, goal, 0)], critical_path_late=critical(t, f, goal, 1),
               tasks=rec)
    OUT.mkdir(exist_ok=True)
    (OUT / "schedule_flat.json").write_text(json.dumps(res, indent=1))
    L = ["| Task | Group | Working days (early end) | Done by the end of (early / late end) |", "|---|---|---|---|"]
    for r in rec:
        L.append("| %s%s%s | %s | %.1f-%.1f | %s / %s |" % ("**" if r["critical"] else "", r["task"], "**" if r["critical"] else "",
                                                            r["group"], r["start"], r["finish"], r["finish_date"],
                                                            r["finish_date_late"]))
    # FT-1's first coupons as dates, machined and flat, for every case and team size (plan_flat.py's runs)
    D = ["", "| Hours | People | FT-1 first coupons, machined (early / late end) | with the flat parts | "
             "Calendar days saved (early / late end) |", "|---|---:|---|---|---|"]
    res["first_coupons_dates_by_run"] = []
    for cs in ("low", "exp", "high"):
        for ppl in (1, 2, 3):
            got = {}
            for side in ("machined", "flat"):
                rr = [r for r in P[side]["runs"] if r["case"] == cs and r["people"] == ppl][0]
                m = rr["milestones"][goal]
                got[side] = [end_date(dates_long, m["early_wk"] * 5), end_date(dates_long, m["late_wk"] * 5)]
            sv = [(a - b).days for a, b in zip(got["machined"], got["flat"])]
            res["first_coupons_dates_by_run"].append(dict(case=cs, people=ppl, machined=list(map(str, got["machined"])),
                                                          flat=list(map(str, got["flat"])), days_saved=sv))
            D.append("| %s | %d | %s / %s | **%s / %s** | %d / %d |" % (
                {"exp": "expected"}.get(cs, cs), ppl, got["machined"][0].strftime("%a %b %-d"),
                got["machined"][1].strftime("%a %b %-d"), got["flat"][0].strftime("%a %b %-d"),
                got["flat"][1].strftime("%a %b %-d"), sv[0], sv[1]))
    (OUT / "schedule_flat.json").write_text(json.dumps(res, indent=1))
    (OUT / "schedule_flat.md").write_text("\n".join(L + D) + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    COL = {"orders": "#9e9e9e", "approvals": "#9e9e9e", "S1": "#f47230", "S2": "#f47230", "FT-0": "#f47230",
           "FT-1": "#f47230"}
    SHOPS = set(PL.SHOP.values()) | {FLAT_TASK}
    fig, ax = plt.subplots(figsize=(12.5, 0.34 * len(rec) + 2.2))
    for i, r in enumerate(rec):
        y = len(rec) - 1 - i
        c = "#257de0" if r["task"] in SHOPS else COL.get(r["group"], "#9e9e9e")
        w = max(r["finish"] - r["start"], 0.0)
        if w == 0:
            ax.plot([r["finish"]], [y], marker="D", ms=8, color=INK, zorder=4)
        else:
            ax.barh(y, w, left=r["start"], height=0.62, color=c, edgecolor=INK if r["critical"] else "white",
                    linewidth=2.0 if r["critical"] else 1.0, zorder=3)
        if r["finish_late"] > r["finish"] + 0.05:
            ax.plot([r["finish"], r["finish_late"]], [y, y], color=INK2, lw=1.2, zorder=2)
            ax.plot([r["finish_late"]], [y], marker="|", ms=8, color=INK2, zorder=2)
    ax.set_yticks(range(len(rec)))
    labels = [r["task"] for r in rec][::-1]
    ax.set_yticklabels(labels, fontsize=8.5, color=INK)
    for tl, r in zip(ax.get_yticklabels(), rec[::-1]):
        if r["critical"]:
            tl.set_fontweight("bold")
    xmax = max(n, 16)
    ax.set_xlim(0, xmax)
    ax.set_xticks(range(0, xmax + 1, 1))
    ax.set_xticklabels([str(k) if k % 5 == 0 else "" for k in range(0, xmax + 1)], fontsize=8, color=INK2)
    ax.set_xlabel("working days after the orders go out", fontsize=9, color=INK2)
    ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    top = ax.secondary_xaxis("top")
    top.set_xticks(range(0, xmax + 1, 1))
    top.set_xticklabels([dates[k].strftime("%b %-d") if k % 2 == 0 else "" for k in range(0, xmax + 1)], fontsize=7.5,
                        color=INK2)
    # a working-day axis skips the holidays, so mark the day each one would have been between
    for h in sorted(HOLIDAYS):
        k = sum(1 for d in dates if d < h)           # the boundary between the working days either side of it
        if 0 < k < xmax:
            ax.axvline(k, color="#c4c4c4", lw=3, alpha=0.6, zorder=1)
    k3 = res["workdays_in_three_calendar_weeks"]
    ax.axvline(k3, color=INK, lw=1.2, ls="--", zorder=5)
    ax.text(k3 + 0.1, len(rec) - 0.6, "3 calendar weeks\n(%s)" % (ORDER_DAY + dt.timedelta(days=18)).strftime("%b %-d"),
            fontsize=8, color=INK, va="top")
    ax.axvline(15, color=INK2, lw=1.0, ls=":", zorder=5)
    ax.text(15.1, len(rec) - 3.0, "15 working days", fontsize=8, color=INK2, va="top")
    ax.legend(handles=[Patch(color="#9e9e9e", label="orders and approvals"),
                       Patch(color="#257de0", label="made parts (shop, and the vendor's flat parts)"),
                       Patch(color="#f47230", label="assembly and commissioning"),
                       Patch(facecolor="white", edgecolor=INK, lw=2, label="critical path (early end)")],
              loc="upper right", fontsize=8, frameon=False)
    ax.set_title("FT-1 with flat parts: %s hours, %d %s; orders out Mon %s; grey bands: holidays" % (
        {"exp": "expected", "low": "low", "high": "high"}[case], people, "person" if people == 1 else "people",
        ORDER_DAY.strftime("%b %-d, %Y")), fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    IMG.mkdir(exist_ok=True)
    fig.savefig(IMG / "schedule-3wk.png", dpi=130)
    print(json.dumps({k: res[k] for k in ("first_coupons_workdays", "first_coupons_dates", "workdays_in_three_calendar_weeks",
                                          "critical_path")}, indent=1))


if __name__ == "__main__":
    main()
