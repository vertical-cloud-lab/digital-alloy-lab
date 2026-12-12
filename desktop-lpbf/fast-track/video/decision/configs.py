"""The six configurations the video compares, each computed from data/*.csv (PR 294).

A is the execution plan as written (2026-12-11). B changes its parts route, C, D and E change B's laser, and F
changes A's machine, so a difference in the table has one cause. Since 2026-12-12 the plan is D's laser, IPG's
300 W YLR-300-AC on 120 V (sourcing/2026-12-11-120v-lasers.md section 8; Sterling on PR 378), so D is the one the
charts emphasize (PLAN):

    A  400 W, machined     FT-1 (Ø40 bed, then the three-bar bed), the used 400 W laser, every piece machined at BYU
    B  400 W, flat, rush   A with the flat redesign cut at OSH Cut's Priority Rush (the shop machines what stays machined)
    C  200 W backup        B with the refurbished 200 W backup; its type plate reads 230 V (listing photos), so it
                           takes B's two-pole circuit unless IPG confirms it runs on 120 V; a stronger laser later
    D  the plan            B with an air-cooled IPG YLR-300-AC on 120 V: the one used unit (from abroad, as is) gives
                           its cost and its early dates; a new one is by quote, so its dates are an estimate (fc_new)
    E  new 500 W           B with a new PRC-made 500 W single-mode laser (by quote)
    F  vacuum cube         FT-1V: the Ø40 bed in the vacuum cube, with the used 400 W laser (built instead of FT-1)

Cost = bought parts (with the monitoring set) + made parts (stock and outside orders) + shop time at $65/h, each
low to high as fast_track.py gives them (shop time: the low hours to the expected hours). A laser swap takes out
parts.csv's L1 line (and the chiller L10 when the new laser is air-cooled) and puts in the other laser's price with
freight. Dates: first coupons for an order on Mon 2026-12-14, early and late end.

F's cost is fast_track.costs()'s FT-1V "built on its own", so its dates are on the same basis: A's dates plus the
working days by which FT-1V's first coupons follow FT-1's in fast_track.schedule() (cube_extra_wd(): 5 to 15). The
mock order schedule's FT-1V dates (2027-02-05 to 2027-04-05) are a different plan: there the cube is ordered only
after FT-0's oxygen log, and the path also buys the three-bar bed. They are kept as F's `fc_staged`.

`python configs.py` writes out/configurations.csv and out/configurations.md (every column), and
out/configurations-shown.md (the table as the video shows it, for the README and the report).
"""
from __future__ import annotations

import csv
import datetime as dt
import math
import re
from pathlib import Path

import facts as FA
from facts import D, F, L, M, R, num, pair, r500, usd_range

HERE = Path(__file__).resolve().parent
RATE = 65.0
PO_WAIT_WD = (10, 14)                 # a purchase order waits 10-14 working days (data/lasers.csv: payment)
NEW_LEAD_WEEKS = (10, 12)             # a new IPG YLR: "10-12 weeks ARO" (IPG's 500 W quote; the 120 V report: probably
                                      # the same for the YLR-300-AC, which IPG has not quoted yet): an estimate
PLAN = "D"                            # the plan since 2026-12-12: the 300 W YLR-300-AC on 120 V
HOLIDAYS = [dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1),
            dt.date(2027, 1, 18)]


def holidays():
    p = FA.FT / "flat" / "out" / "schedule_flat.json"
    if p.exists():
        import json
        return [D(x) for x in json.loads(p.read_text())["holidays"]]
    return HOLIDAYS


LASER_CHAIN = ("S1 optics bench assembled", "S1 guide-laser and scanner checks", "S2 FULL POWER INTO THE DUMP",
               "FT-0 FIRST TRACKS", "FT-1 powder layers: dose, spread, pads", "FT-1 FIRST COUPONS")


def chain_after_laser():
    """Working days from a late laser's arrival to FT-1's first coupons, low and high, when everything else is ready:
    the S1 bench with the laser, its checks, full power into the dump, FT-0's first tracks, FT-1's powder layers and
    the first coupons, each at its duration in cad/ft_progression.py's task network (the flat schedule's network)."""
    import sys
    cad = str(FA.HERE.parent.parent / "cad")
    if cad not in sys.path:
        sys.path.insert(0, cad)
    import ft_progression as P
    durs = [P.PATH[n][0] for n in LASER_CHAIN]
    return sum(d[0] for d in durs), sum(d[1] for d in durs)


def add_wd(d: dt.date, n: float) -> dt.date:
    """The date n BYU working days after d (weekends and the schedule's holidays skipped)."""
    hol = set(holidays())
    k = int(round(n))
    while k > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in hol:
            k -= 1
    return d


def cube_extra_wd():
    """Working days by which FT-1V's first coupons follow FT-1's, early and late end, in fast_track.schedule()
    (data/machines.csv: first_coupons_weeks_*, five working days a week; the late end rounded up)."""
    v, t = pair(M["FT-1V"], "first_coupons_weeks"), pair(M["FT-1T3"], "first_coupons_weeks")
    return tuple(int(math.ceil((a - b) * 5 - 1e-6)) for a, b in zip(v, t))


def flat_hours_t3():
    """Shop hours with the three-bar bed, flat and machined (low, expected, high), from made_parts.csv route b."""
    m = re.search(r"with the T3 bed ([\d.]+) / ([\d.]+) / ([\d.]+) against ([\d.]+) / ([\d.]+) / ([\d.]+)",
                  R["b"]["shop_hours_note"])
    v = [float(x) for x in m.groups()]
    return tuple(v[:3]), tuple(v[3:])


def flat_hours_fc():
    """Shop hours to first coupons, flat and machined (low, expected, high)."""
    b = R["b"]
    m = re.search(r"against ([\d.]+) / ([\d.]+) / ([\d.]+) machined", b["shop_hours_note"])
    return ((num(b["shop_hours_low"]), num(b["shop_hours_expected"]), num(b["shop_hours_high"])),
            tuple(float(x) for x in m.groups()))


def laser_cost(lid):
    """(low, high) with freight, and the chiller's (low, high) if this laser needs one."""
    l = L[lid]
    lo, hi = num(l.get("price_with_freight_low")), num(l.get("price_with_freight_high"))
    ch = (num(l.get("chiller_low"), 0.0), num(l.get("chiller_high"), 0.0))
    return (lo, hi), ch


def build():
    t3, v = M["FT-1T3"], M["FT-1V"]
    bought = tuple(a + b for a, b in zip(pair(t3, "cost_bought_parts"), pair(t3, "cost_monitoring")))
    stock = pair(t3, "cost_made_parts_stock")
    shop_mach = pair(t3, "cost_shop_time")
    (fl, fe, fh), _ = flat_hours_t3()
    shop_flat = (fl * RATE, fe * RATE)
    flat_out = num(R["b"]["price_total"])
    (l1, l1h), (c1, c1h) = laser_cost("L1")
    fc_flat = (D(R["b"]["first_coupons_two_people"]), D(R["b"]["first_coupons_two_people_late"]))
    # A is two people at both ends, as B and C are (v3 took its late end from one person: Feb 5 against Feb 3)
    fc_mach = (D(R["a"]["first_coupons_two_people"]), D(R["a"]["first_coupons_two_people_late"]))
    order = FA.ORDER_DAY
    after_laser = chain_after_laser()  # (low, high) working days from the laser's arrival to first coupons

    def swap(lid):
        (a, b), (ca, cb) = laser_cost(lid)
        if a is None:
            return None
        return (bought[0] - l1 - c1 + a + ca, bought[1] - l1h - c1h + b + cb)

    out = []

    def cfg(**k):
        k["made"] = k.pop("made", (stock[0] + flat_out, stock[1] + flat_out))
        k["shop"] = k.pop("shop", shop_flat)
        if k.get("bought") is not None:
            k["total"] = tuple(k["bought"][i] + k["made"][i] + k["shop"][i] for i in (0, 1))
        else:
            k["total"] = None
            k["rest"] = tuple((bought[i] - (l1, l1h)[i]) + k["made"][i] + k["shop"][i] for i in (0, 1))
        out.append(k)

    cfg(id="A", name="400 W, machined", change="every piece machined at BYU",
        machine="FT-1, Ø40 then three-bar bed", laser="L1", laser_s="used 400 W", power=400, route="a",
        bought=bought, made=stock, shop=shop_mach, fc=fc_mach, fc_note="two people; one person: "
        + FA.date_s(D(R["a"]["first_coupons_one_person"])), sets="the shop",
        circuit="new 208/240 V", cooling="chiller", o2="100–1,000 ppm", pay="cards; PO for the stages",
        risk="shop hours")
    cfg(id="B", name="400 W, flat at rush", change="flat parts cut at rush speed",
        machine="FT-1, Ø40 then three-bar bed", laser="L1", laser_s="used 400 W", power=400, route="b",
        bought=bought, fc=fc_flat, fc_note="two people", sets="approvals",
        circuit="new 208/240 V", cooling="chiller", o2="100–1,000 ppm", pay="cards; PO for the stages",
        risk="one used unit")
    cfg(id="C", name="200 W backup", change="the 200 W backup now, a stronger laser later",
        machine="FT-1, Ø40 then three-bar bed", laser="L1b", laser_s="used 200 W", power=200, route="b",
        bought=swap("L1b"), fc=fc_flat, fc_note="two people; B's two-pole circuit (its type plate reads 230 V)",
        sets="approvals",
        circuit="new 208/240 V (plate: 230 V)", cooling="chiller", o2="100–1,000 ppm", pay="cards; PO for the stages",
        risk="plate reads 230 V")
    po = (add_wd(order, PO_WAIT_WD[0]), add_wd(order, PO_WAIT_WD[1]))
    ship = (5, 15)                    # working days of international shipping: an estimate, the listing gives none
    d_fc = (add_wd(po[0], ship[0] + after_laser[0]), add_wd(po[1], ship[1] + after_laser[1]))
    arr_new = (po[0] + dt.timedelta(weeks=NEW_LEAD_WEEKS[0]), po[1] + dt.timedelta(weeks=NEW_LEAD_WEEKS[1]))
    d_new = (add_wd(arr_new[0], after_laser[0]), add_wd(arr_new[1], after_laser[1]))
    cfg(id="D", name="The plan: 300 W on 120 V", change="an air-cooled 300 W laser on 120 V",
        machine="FT-1, Ø40 then three-bar bed", laser="L1v2", laser_s="300 W on 120 V", power=300, route="b",
        bought=swap("L1v2"), fc=d_fc, fc_est=True, fc_new=d_new, arr_new=arr_new,
        fc_note=("the used unit on a purchase order, shipped from abroad; a new one from IPG: "
                 f"{NEW_LEAD_WEEKS[0]}–{NEW_LEAD_WEEKS[1]} weeks after the order (estimate); then "
                 f"{after_laser[0]}–{after_laser[1]} working days from the laser's arrival for S1, S2, FT-0 "
                 "and FT-1 (ft_progression.py)"),
        sets="the laser's delivery",
        circuit="120 V, 20 A", cooling="air", o2="100–1,000 ppm", pay="PO for the laser",
        risk="used: sold as is; new: no quote yet")
    cfg(id="E", name="New 500 W", change="a new PRC-made 500 W laser",
        machine="FT-1, Ø40 then three-bar bed", laser="L1p1", laser_s="new 500 W", power=500, route="b",
        bought=None, fc=None, fc_est=True, fc_note="by quote: no price or lead time yet",
        sets="the laser's quote", circuit="new 208/240 V", cooling="chiller", o2="100–1,000 ppm",
        pay="PO for the laser", risk="no price yet")
    vb = tuple(a + b for a, b in zip(pair(v, "cost_bought_parts"), pair(v, "cost_monitoring")))
    extra = cube_extra_wd()
    fcv = (add_wd(fc_mach[0], extra[0]), add_wd(fc_mach[1], extra[1]))
    cfg(id="F", name="Vacuum cube", change="FT-1V instead of FT-1",
        machine="FT-1V, Ø40 bed in the cube", laser="L1", laser_s="used 400 W", power=400, route="a",
        bought=vb, made=pair(v, "cost_made_parts_stock"), shop=pair(v, "cost_shop_time"), fc=fcv, fc_est=True,
        fc_extra_wd=extra, fc_staged=F("ft1v.orders"),
        fc_note=f"A's dates plus the {extra[0]} to {extra[1]} working days the cube adds in fast_track.py's "
                "schedule; the cube ordered on the order day",
        sets="the cube's parts and pump-down",
        circuit="new 208/240 V", cooling="chiller", o2="under 100 ppm", pay="POs: stages and cube",
        risk="cost and weeks")
    for c in out:
        c["bed"] = "5 cubes" if c["id"] == "F" else "5 cubes, then 3 bars"
        c["spot"] = num(L[c["laser"]].get("spot_um_f254"))
        c["stage"] = "FT-1V (vacuum cube)" if c["id"] == "F" else "FT-1"
        c["route_s"] = {"a": "machined at BYU", "b": "flat parts at rush"}[c["route"]]
        laser = {"A": "used 400 W", "B": "used 400 W", "C": "used 200 W backup", "D": "300 W on 120 V",
                 "E": "new PRC 500 W", "F": "used 400 W"}[c["id"]]
        c["laser_long"] = laser
        # follow-up on PR 378 (2026-12-12): every configuration named with its machine as well as its letter
        # (F's name carries the cube, so its laser moves to the gray line to keep its rows one line wide)
        if c["id"] == "F":
            c["label"] = f"{c['id']}: {c['stage']}"
            c["sub"] = f"{laser}, {c['route_s']}"
        else:
            c["label"] = f"{c['id']}: {c['stage']}, {laser}"
            c["sub"] = c["route_s"] + (" · the plan" if c["id"] == PLAN else "")
        c["full"] = f"{c['id']}: {c['stage']}, {laser}, {c['route_s']}"
    return out


def cost_text(c):
    if c["total"] is None:
        return usd_range(*c["rest"]) + " + laser"
    return usd_range(*c["total"])


def fc_text(c):
    if c["fc"] is None:
        return "by quote"
    a, b = c["fc"]
    return f"{FA.date_s(a)} to {FA.date_s(b)}"


def table_rows(cs=None):
    cs = cs or build()
    rows = []
    for c in cs:
        rows.append({
            "Configuration": f"{c['id']}  {c['name']}", "Machine": c["machine"], "Laser": c["laser_s"],
            "Spot (µm)": f"{c['spot']:.0f}" if c["spot"] else "not stated",
            "Made parts": {"a": "machined at BYU", "b": "flat, OSH Cut rush"}[c["route"]],
            "Bought parts": usd_range(*c["bought"]) if c["bought"] else "by quote",
            "Made parts and stock": usd_range(*c["made"]), "Shop time at $65/h": usd_range(*c["shop"]),
            "Total": cost_text(c), "First coupons (early to late)": fc_text(c), "What sets the date": c["sets"],
            "Circuit in CB 154": c["circuit"], "Cooling": c["cooling"], "Oxygen": c["o2"],
            "One build makes": c["bed"], "Main risk": c["risk"],
        })
    return rows


def write():
    rows = table_rows()
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    with open(out / "configurations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cols = list(rows[0])
    md = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows]
    (out / "configurations.md").write_text("\n".join(md) + "\n")
    return rows


def shown_md():
    """The configuration table as the video shows it: the decide chapter's four slides in one table (what each
    configuration is, its cost, its first-coupon dates, and the performance table's columns)."""
    import figs_process
    cs = build()
    perf = {r["id"]: r["cells"] for r in figs_process.config_slides(cs)[0]["spec"]["rows"]}

    def txt(c):
        return c[0] if isinstance(c, tuple) else c

    cols = ["Configuration", "Machine", "Laser", "Made parts", "Cost", "First coupons", "cm³/h, Al / 316L",
            "Three bars, with the dwell", "Circuits, cooling", "Oxygen, expected"]
    md = ["| " + " | ".join(cols) + " |", "|---|---|---|---|---|---|---|---|---|---|"]
    for c in cs:
        fc = fc_text(c) + (" (estimate)" if c.get("fc_est") and c["fc"] else "")
        cost = cost_text(c).replace("+ laser", "+ the laser")
        row = [f"**{c['id']}** {c['name']}", "FT-1V, vacuum cube" if c["id"] == "F" else "FT-1", c["laser_s"],
               {"a": "machined at BYU", "b": "flat, cut at rush"}[c["route"]], cost, fc,
               *[txt(x) for x in perf[c["id"]]]]
        md.append("| " + " | ".join(row) + " |")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "configurations-shown.md").write_text(shown_md())
    for r in write():
        print(r["Configuration"], "|", r["Total"], "|", r["First coupons (early to late)"], "|", r["Bought parts"],
              "|", r["Made parts and stock"], "|", r["Shop time at $65/h"])
