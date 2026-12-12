"""Every number the decision video states, with its source and status (PR 294).

story.py reads numbers only from here, so a new CSV changes the slides, the charts and the narration together.
Each fact is (value, status, source). Status is one of:

    simulated   from the simulation run's analysis/out/configurations/ (its own statuses are kept: simulated,
                hand calculation, from repo, estimate)
    quoted      a vendor's quote or cart read on 2026-12-11
    listed      a listing or a data sheet read on 2026-12-11
    computed    from the repo's schedules, hours and cost scripts
    estimate    a figure nobody has confirmed yet (shown as an estimate on screen)

`python facts.py` writes out/inputs.md: the table of inputs for the description and the report.
"""
from __future__ import annotations

import csv
import datetime as dt
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]                      # desktop-lpbf/fast-track
REPO = HERE.parents[3]
DATA = HERE / "data"
SIMS = FT / "analysis" / "out" / "configurations"
SCRATCH = Path(os.environ.get("DV_SCRATCH", "/tmp/dv"))

ORDER_DAY = dt.date(2026, 12, 14)         # the Monday the schedules start from
MARK_3WK = dt.date(2027, 1, 4)            # three calendar weeks later


class Facts(dict):
    def put(self, key, value, status, source):
        self[key] = dict(value=value, status=status, source=source)

    def __call__(self, key):
        return self[key]["value"]

    def status(self, key):
        return self[key]["status"]

    def est(self, *keys):
        """True if any of the facts is still an estimate."""
        return any(self[k]["status"] == "estimate" for k in keys)


F = Facts()


# ------------------------------------------------------------------------------------------------ formatting
def r500(x):
    return int(round(float(x) / 500.0) * 500)


def usd(x):
    """A price on screen, to the nearest $500 (under $250 shows as such)."""
    v = r500(x)
    return "under $250" if v == 0 else f"${v:,}"


def usd_range(lo, hi):
    a, b = r500(lo), r500(hi)
    return f"${a:,}" if a == b else f"${a:,}–{b:,}"


def say_usd(x):
    """A price in the narration: '24,500 dollars'."""
    return f"{r500(x):,} dollars"


def say_range(lo, hi):
    a, b = r500(lo), r500(hi)
    return f"{a:,} dollars" if a == b else f"{a:,} to {b:,} dollars"


def say_k(lo, hi):
    """A rounder spoken range for totals: '24 to 41 thousand dollars' (the slide shows the $500 figures)."""
    def k(v):
        t = r500(v) / 1000.0
        if abs(t - round(t)) < 1e-9:
            return f"{int(round(t))}"
        return f"{int(t)} and a half"
    return f"{k(lo)} to {k(hi)} thousand dollars"


def date_s(d: dt.date, dow=False):
    s = f"{d.strftime('%b')} {d.day}"
    return f"{d.strftime('%a')} {s}" if dow else s


def say_date(d: dt.date):
    return f"{d.strftime('%B')} {d.day}"


def weeks_from_order(d: dt.date):
    return (d - ORDER_DAY).days / 7.0


def wk(x):
    return f"{x:.1f}"


def D(s):
    return dt.date.fromisoformat(str(s)[:10])


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------------------------------------ the facts
def load():
    """Fill F. The provisional block comes first; each loader below overwrites what its CSV has."""
    F.clear()
    _provisional()
    for fn in (_from_data, _from_sims):
        fn()
    return F


def _provisional():
    p = F.put
    R = "desktop-lpbf/fast-track/README.md, short answer"
    # machines: totals with the monitoring set, parts + stock + shop time at $65/h
    p("ft0.cost", (24500, 41000), "computed", R)
    p("ft1.cost", (37500, 61500), "computed", R + " (with FT-1T3's bed)")
    p("ft1v.cost", (44000, 66000), "computed", R)
    p("pr266.cost", (70500, 154000), "computed", "desktop-lpbf/cost-scenarios.md")
    p("ft0.weeks", (2.4, 6.9), "computed", R + " (first tracks)")
    p("ft1.weeks", (4.2, 11.0), "computed", R + " (first coupons, Ø40 bed)")
    p("t3.weeks", (4.6, 12.0), "computed", R + " (first bars)")
    p("ft1v.weeks", (5.2, 13.9), "computed", R + " (first coupons)")
    p("pr266.weeks", (10.0, 11.5), "computed", "desktop-lpbf/robot-build/lead-times.md (to an assembled machine, used laser)")
    p("pr266.shop_h", 287, "computed", R)
    p("ft1.shop_h", (81, 164), "computed", R)
    p("t3.shop_h", (44, 90), "computed", R)
    p("o2.box", (100, 1000), "computed", R + " (flow purge; purge CFD)")
    p("o2.cube", 100, "estimate", R + " (pump-purge in the cube: under 100 ppm)")
    p("o2.pr266", (1, 10), "computed", R)
    p("spot_um", 76, "computed", "desktop-lpbf/fast-track/out/summary.md (optics: 5 mm beam, f = 254 mm, M2 1.1)")
    p("start.P", 255, "computed", "desktop-lpbf/fast-track/process/README.md (AlSi10Mg starting set)")
    p("start.v", 1.25, "computed", "desktop-lpbf/fast-track/process/README.md")
    p("build10.h", (1.5, 3.0), "computed", R + " (10 mm build, substrate within +10 K)")
    # lasers
    S = "desktop-lpbf/fast-track/sourcing/2026-12-11-laser-and-used-parts.md"
    V = "desktop-lpbf/fast-track/sourcing/2026-12-11-120v-lasers.md"
    C = "desktop-lpbf/fast-track/sourcing/2026-12-11-prc-candidates.md"
    p("L1.price", 2099.99, "listed", S + " §1 (the seller's own store, read 15:37-16:58 UTC)")
    p("L1c.price", 14000, "listed", S + " §1 (rank 2)")
    p("L1d.price", 3995, "listed", S + " §1 (rank 3, or Best Offer)")
    p("L1b.price", 2450, "listed", "desktop-lpbf/fast-track/parts.csv row L1b")
    p("L1v2.price", 4266, "listed", V + " §3 (about $3,000 + $1,266 shipping, as is)")
    p("L1v1.lead_weeks", (10, 12), "estimate", V + " §3 (a new YLR-300-AC, by quote)")
    p("L1v1.amps", 8.8, "listed", V + " §4 (IPG's sheet: 1,000 W input)")
    p("chiller.price", 2000, "estimate", "desktop-lpbf/fast-track/parts.csv row L10")
    p("prc.price", None, "estimate", C + " §1 (sold by quote)")
    # made parts
    FL = "desktop-lpbf/fast-track/flat/README.md and flat/out/"
    Q = "desktop-lpbf/fast-track/quotes/quotes.csv"
    p("pieces.total", 62, "computed", FL)
    p("pieces.flat", 25, "computed", FL)
    p("hours.machined", 165, "computed", FL + "hours_flat.md (expected, to first coupons)")
    p("hours.flat", 76, "computed", FL + "hours_flat.md (expected, to first coupons)")
    p("oshcut.rush", 2285.82, "quoted", Q + " (OSH Cut, FT-1 flat set, Priority Rush)")
    p("oshcut.std", 1576.44, "quoted", Q + " (OSH Cut, FT-1 flat set, Standard)")
    p("scs.flat", 1290, "quoted", Q + " (SendCutSend, FT-1 flat set)")
    p("scs.cnc", 3111, "quoted", Q + " (SendCutSend CNC, 9 pieces, model only)")
    p("jlc.low", 623.80 + 94.79, "quoted", Q + " (JLCCNC, 19 pieces, Economic, with shipping)")
    p("jlc.high", 1084.18 + 94.79, "quoted", Q + " (JLCCNC, 19 pieces, Expedited, with shipping)")
    X = "desktop-lpbf/fast-track/fab/out/xometry/totals.json"
    p("xom.pieces", 47, "quoted", X)
    p("xom.least", 10756.40, "quoted", X + " (all 47 at the cheapest lead option)")
    p("xom.fastest", 16177.93, "quoted", X + " (all 47 at the fastest lead option)")
    p("xom.in_house", 14524.0, "computed", X + " (the same 47 pieces in the shop at $65/h)")
    # schedule (flat/out/schedule_flat.md, order on Mon 2026-12-14)
    SF = "desktop-lpbf/fast-track/flat/out/schedule_flat.md"
    p("fc.flat2", D("2027-01-06"), "computed", SF + " (flat parts, two people, expected hours)")
    p("fc.flat1", D("2027-01-11"), "computed", SF + " (flat parts, one person)")
    p("fc.mach2", D("2027-01-12"), "computed", SF + " (machined, two people)")
    p("fc.mach1", D("2027-01-27"), "computed", SF + " (machined, one person)")
    p("fc.late", D("2027-02-03"), "computed", SF + " (late end: approvals and the circuit at 3 weeks)")
    p("days.in3wk", 11, "computed", "desktop-lpbf/fast-track/flat/README.md (BYU working days, Dec 14 to Jan 4)")
    p("days.path", 14, "computed", SF + " (the shortest path to first coupons)")
    p("card.purchase", 3500, "listed", "PR 294 (BYU card limits)")
    p("card.month", 10000, "listed", "PR 294 (BYU card limits)")


M: dict = {}          # machines.csv rows by id: FT-0, FT-1-d40, FT-1T3, FT-1V, PR266
L: dict = {}          # lasers.csv rows by id: L1, L1b, L1c, L1p1, L1v1, L1v2, ...
R: dict = {}          # made_parts.csv rows by route: a (BYU shop), b (flat), c (rush), d (cheapest), e (Xometry)
SC: dict = {}         # the simulation run's configurations.csv rows by config_id


def num(x, default=None):
    try:
        v = float(x)
        return default if v != v else v
    except (TypeError, ValueError):
        return default


def pair(row, stem, default=0.0):
    return (num(row.get(stem + "_low"), default), num(row.get(stem + "_high"), default))


def _table(path, key):
    return {r[key]: r for r in rows(path)} if path.exists() else {}


def _from_data():
    """Numbers from data/*.csv (build_data.py derives them from the repo's files)."""
    M.clear(), L.clear(), R.clear()
    M.update(_table(DATA / "machines.csv", "id"))
    L.update(_table(DATA / "lasers.csv", "id"))
    R.update(_table(DATA / "made_parts.csv", "route"))
    p = F.put
    for mid, key, stem in (("FT-0", "ft0", "first_tracks_weeks"), ("FT-1-d40", "ft1", "first_coupons_weeks"),
                           ("FT-1T3", "t3", "first_bars_weeks"), ("FT-1V", "ft1v", "first_coupons_weeks"),
                           ("PR266", "pr266", "assembled_weeks")):
        m = M.get(mid)
        if not m:
            continue
        src = "video/decision/data/machines.csv row " + mid
        p(f"{key}.cost", pair(m, "cost_total"), m["status"], src + ": cost_total (" + m["cost_basis"][:80] + ")")
        p(f"{key}.bought", tuple(a + b for a, b in zip(pair(m, "cost_bought_parts"), pair(m, "cost_monitoring"))),
          m["status"], src + ": bought parts plus the monitoring set")
        p(f"{key}.stock", pair(m, "cost_made_parts_stock"), m["status"], src + ": stock for the made parts")
        p(f"{key}.shop", pair(m, "cost_shop_time"), m["status"], src + ": shop time at $65/h")
        if mid == "PR266":
            p(f"{key}.weeks", (num(m["assembled_weeks_low_used_majors"]), num(m["assembled_weeks_high_used_majors"])),
              m["status"], src + ": weeks to an assembled machine, laser, scan head and card bought used")
            p("pr266.shop_h", round(num(m["shop_hours_expected"])), m["status"], src + ": shop_hours_expected")
        else:
            p(f"{key}.weeks", pair(m, stem), m["status"], src + ": " + stem)
            if m.get("orders_milestone_date"):
                p(f"{key}.orders", (D(m["orders_milestone_date"]), D(m["orders_milestone_date_late"])), m["status"],
                  src + ": the mock order schedule's " + m["orders_milestone"])
    for lid in L:
        l = L[lid]
        if num(l.get("price_listed_usd")) is not None:
            p(f"{lid}.price", num(l["price_listed_usd"]), l["status"], "video/decision/data/lasers.csv row " + lid)
    if "L1v2" in L:
        # v3.1: the high end too, with up to $500 of import fees (parts.csv L1v2's basis: an estimate)
        p("L1v2.price_high", num(L["L1v2"]["price_with_freight_high"]), "estimate",
          "video/decision/data/lasers.csv row L1v2 (price_with_freight_high: import fees up to $500, an estimate)")
        p("L1v2.price", num(L["L1v2"]["price_with_freight_low"]), "listed",
          "video/decision/data/lasers.csv row L1v2: listing price plus the listed shipping")
    if "L1v1" in L:
        p("L1v1.amps", num(L["L1v1"]["amps_at_120V"]), "listed", "video/decision/data/lasers.csv row L1v1")
        p("L1v1.lead_weeks", (int(num(L["L1v1"]["lead_time_weeks_low"])), int(num(L["L1v1"]["lead_time_weeks_high"]))),
          "estimate", "video/decision/data/lasers.csv row L1v1: " + L["L1v1"]["lead_time"])
    if "L1" in L:
        p("chiller.price", (num(L["L1"]["chiller_low"]), num(L["L1"]["chiller_high"])), "estimate",
          "video/decision/data/lasers.csv row L1: chiller_low, chiller_high (parts.csv L10)")
    for rid, key in (("a", "mach"), ("b", "flat")):
        r = R.get(rid)
        if not r:
            continue
        src = "video/decision/data/made_parts.csv route " + rid
        p(f"fc.{key}2", D(r["first_coupons_two_people"]), r["status"], src + ": first_coupons_two_people")
        p(f"fc.{key}1", D(r["first_coupons_one_person"]), r["status"], src + ": first_coupons_one_person")
    if "b" in R:
        p("fc.late", D(R["b"]["first_coupons_two_people_late"]), "computed",
          "video/decision/data/made_parts.csv route b: first_coupons_two_people_late")
    xt = FT / "fab" / "out" / "xometry" / "totals.json"
    if xt.exists():
        import json
        t = json.loads(xt.read_text())
        X = "desktop-lpbf/fast-track/fab/out/xometry/totals.json: "
        p("xom.pieces", t["least"]["pieces"], "quoted",
          X + f"least.pieces (of {t['least']['pieces'] + t['not_priced']['pieces']}; the two Macor pieces not offered)")
        p("xom.least", t["least"]["all_xometry_usd"], "quoted", X + "least.all_xometry_usd (cheapest lead time)")
        p("xom.standard", t["standard"]["all_xometry_usd"], "quoted", X + "standard.all_xometry_usd")
        p("xom.fastest", t["fastest"]["all_xometry_usd"], "quoted", X + "fastest.all_xometry_usd")
        p("xom.in_house", t["least"]["all_in_house_usd"], "computed",
          X + "least.all_in_house_usd (the fab plan's hours at $65/h, plus SendCutSend for the sheet pieces)")
        it = t["in_time"]
        p("xom.calls", it["cheapest_mix_usd"], "computed", X + "in_time.cheapest_mix_usd (the run's calls)")
        p("xom.calls_bought", it["bought_xometry"], "computed", X + "in_time.bought_xometry")
        p("xom.calls_usd", it["xometry_usd"], "quoted", X + "in_time.xometry_usd")
        p("xom.hours", (it["all_in_house_h_expected"], it["in_house_h_expected"]), "computed",
          X + "in_time: all_in_house_h_expected, in_house_h_expected")
        p("xom.not_priced", t["not_priced"]["pieces"], "quoted", X + "not_priced.pieces (the two Macor standoffs)")
        p("xom.in_time", dict(usd=it["cheapest_mix_usd"], xometry=it["bought_xometry"],
                              sendcutsend=it["bought_sendcutsend"], made=it["made"],
                              shop_usd=it["in_house_usd"]), "computed",
          X + "in_time: the cheapest option that arrives by each piece's need date")
    e = R.get("e")
    if e:
        import re
        m = re.search(r"(\d{4}-\d{2}-\d{2}) at the least expensive", e.get("in_hand_note", ""))
        if m:
            p("xom.in_hand_least", D(m.group(1)), "quoted",
              "video/decision/data/made_parts.csv route e: in_hand_note (Xometry's arrival at its least expensive "
              "option, as quoted on Dec 11)")


def _from_sims():
    """The simulation run's configurations.csv, when its branch has been merged.

    PR 266's own numbers come from here: the simulation run read them from PR 266's branch
    (origin/claude/issue-260-20261113-2332), which is newer than this checkout's copy of desktop-lpbf/bom.csv
    (71 lines and $123,499-196,221 on the branch against 64 lines and $76,339-161,155 here; checked 2026-12-11).
    """
    SC.clear()
    SC.update(_table(SIMS / "configurations.csv", "config_id"))
    m = SC.get("PR266")
    if not m:
        return
    p = F.put
    src = "analysis/out/configurations/configurations.csv row PR266, from PR 266's branch: "
    p("pr266.cost", (num(m["cost_low_usd"]), num(m["cost_high_usd"])), "computed",
      src + "desktop-lpbf/bom.csv, 71 lines, all new (2026-12-09)")
    p("pr266.cost_used", (90000, 152000), "computed",
      "analysis/out/configurations/configurations_long.csv PR266 cost_used_parts, from PR 266's branch: "
      "desktop-lpbf/cost-scenarios.md Short answer")
    p("pr266.weeks", (num(m["first_coupons_weeks_low"]), num(m["first_coupons_weeks_high"])), "estimate",
      src + "execution-plan.md §4.2, first prints counted from the design freeze (week 8-9 with a used laser, "
            "13-14 with a new one)")
    p("pr266.shop_h", round(num(m["shop_hours_expected_h"])), "computed",
      src + "README.md status block (74 machined parts, 2026-12-09)")
    p("pr266.laser_weeks", (10, 12), "listed", src + "README.md §3.2: a new IPG YLR-500 arrives 10-12 weeks "
                                               "after the order")
    p("o2.pr266", 100, "estimate", src + "README.md §4: under 100 ppm, ideally about 10")


def inputs_md():
    load()
    out = ["| Input | Value | Status | Source |", "|---|---|---|---|"]
    for k in sorted(F):
        v = F[k]
        out.append(f"| `{k}` | {v['value']} | {v['status']} | {v['source']} |")
    return "\n".join(out) + "\n"


load()

if __name__ == "__main__":
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "inputs.md").write_text(inputs_md())
    print(f"{len(F)} inputs; estimates: {sorted(k for k in F if F[k]['status'] == 'estimate')}")
