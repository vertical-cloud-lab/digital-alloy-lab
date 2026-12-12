"""When the controls and the circuits are ready, against the dates the fast-track schedule needs them (issue #392).

The schedule is fast-track/flat's (`flat/out/schedule_flat.json`, written by flat/schedule_flat.py: expected case,
2 people, orders out 2026-12-14, weekends and the listed BYU holidays skipped). Its tasks that need this run's work:
- "S1 guide-laser and scanner checks": the laser on a circuit, the scan card and its PC (it starts at working day 5.0);
- "S2 interlocks wired and proven": the safety chain (working days 4.5-5.5);
- "FT-0 purge and heat (O2 log)": the cabinet's heaters, O2 and gas I/O (working days 5.5-6.5).
The schedule has no task for building and wiring the cabinet itself, and it carries the laser's circuit as "208/240 V
circuit for the laser" (3-15 working days, fast_track.py COMMON). This script puts the controls work next to it:
  circuits ready = order day + the circuit plan's lead (the gate's CIRCUIT_CONFIRM / CIRCUIT_NEW weeks);
  parts ready    = order day + the longest lead among the parts the panel is built from (options.csv, calendar
                   days); the O2 analyzer, the scan card and the interlock switches plug in at the end (LATE);
  cabinet ready  = the later of: parts ready + the bundle's BYU hours (hours.py; less the hours the schedule already
                   carries) / (people x productive hours a day), and the last LATE part + half a working day to hook
                   it up; in working days.
Productive hours a day (6) and the crew are estimates.

Two knock-ons on first coupons are given. "Parts limit": the latest of the lateness figures, in working days, as if a
second pair of hands built the cabinet. "Same crew": the schedule's own two people build it; plan_flat.py
list-schedules them on the shop work until working day ~4.9 and the assembly tasks follow on the critical path, so the
cabinet's working days add to the path; the figure is the larger of the two (a lower bound for a shared crew).

    python3 desktop-lpbf/pareto/controls/schedule.py   -> out/controls-schedule.md, out/controls-schedule.json
"""
from __future__ import annotations

import copy
import csv
import datetime as dt
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hours  # noqa: E402

FT = HERE.parents[1] / "fast-track"
OUT = HERE / "out"
SCHED = FT / "flat" / "out" / "schedule_flat.json"
H_PER_DAY = 6.0                         # productive hours a person a day (estimate)
# A staged build: FT-0's purge and heat needs the panel (AC, 24 V, supplies), both heater zones and the I/O for O2,
# pressure and the argon valves (about 20 of io-list.csv's 78 points: IO_FT0 of the I/O node's hours, estimate); the
# rest (stages, recoater, vibrator, the remaining I/O, scan and laser wiring) is needed by "FT-1 re-commission".
IO_FT0 = 0.3
# Parts that connect by cable once the panel is built, so they don't hold the start of the wiring
LATE = ("CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B", "CTL-ILK-D4NS", "CTL-ILK-INCH")
HOOKUP_WD = 0.5
# hours the schedule already carries as tasks of its own (they are not added again): "S2 interlocks wired and proven"
# (1-2 days, two people) covers the safety subsystem; "FT-1 re-commission" (1-2 days) covers the supervisor bring-up.
IN_SCHEDULE = ("safety", "pc")


def load_schedule():
    d = json.loads(SCHED.read_text())
    tasks = {t["task"]: t for t in d["tasks"]}
    hol = {dt.date.fromisoformat(x) for x in d["holidays"]}
    return d, tasks, hol


def workday_add(start: dt.date, n: float, hol) -> dt.date:
    """The date n working days after start (n rounded up; weekends and holidays skipped)."""
    d, k = start, math.ceil(n - 1e-9)
    while k > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in hol:
            k -= 1
    return d


def workday_index(order: dt.date, x: float, hol) -> dt.date:
    """The date of working day x (0 = the order day), as schedule_flat.py counts."""
    return workday_add(order, x, hol)


# Each circuit plan's lead for the laser's circuit and for the cabinet's, in calendar days (low, exp, high), from the
# gate's needs: CIRCUIT_CONFIRM 0.5-1-2 weeks, CIRCUIT_NEW 2-4-8 weeks; a receptacle change 1-2-4 weeks (estimate)
CONFIRM, NEW, RECEPT = (4, 7, 14), (14, 28, 56), (7, 14, 28)
CIRCUIT_LEADS = {"EL-CIRC-A-PC": (CONFIRM, NEW), "EL-CIRC-A": (CONFIRM, NEW), "EL-CIRC-B": (NEW, CONFIRM),
                 "EL-CIRC-BORROW": (CONFIRM, CONFIRM), "EL-CIRC-C": (RECEPT, CONFIRM), "EL-CIRC-C2": (RECEPT, NEW),
                 "EL-CIRC-D": (NEW, NEW)}


# The whole bundle through the safety gate: the rows' gate changes (out/gate-results.json, written by options.py) merged
# onto gate.baseline() in turn, then one gate.check over every area. EL-PSU-RIGHT is left out: the circuit plans' rows
# already carry the right-sized cabinet's currents, and its own circuits list would replace theirs.
GATE_ALWAYS = ("CTL-IO-*", "CTL-O2-ROOM-OX6")


def gate_bundle(bundle: dict, G, gate_log: dict) -> dict:
    ids = [bundle["circuits"]] + [p for p in bundle["parts"] if p != "EL-PSU-RIGHT"] + list(GATE_ALWAYS)
    design, used = G.baseline(), []
    for oid in ids:
        r = gate_log.get(oid)
        if r and r.get("changes"):
            design = G.with_changes(r["changes"], base=design)
            used.append(oid)
    design["name"] = "bundle: " + ", ".join(used)
    res = G.check(design, G.AREAS)
    return dict(passed=bool(res["pass"]), failed_rules=res["failed_rules"], needs=[n["key"] for n in res["needs"]],
                rows=used)


def read_options():
    with open(HERE / "options.csv", newline="") as f:
        return {r["option_id"]: r for r in csv.DictReader(f)}


# Bundles: the circuit plan, the parts (option ids whose lead counts) and the hours options
BUNDLES = {
    "as drawn, base Dell PC": dict(circuits="EL-CIRC-A-PC", pc="CTL-PC-QCT1250",
                                   parts=["CTL-PANEL-DIY", "CTL-IO-PINODE", "CTL-SAFE-G9SE", "CTL-ILK-D4NS",
                                          "EL-PSU-RIGHT", "CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B"],
                                   h=dict()),
    "as drawn, the Dell that ships this week": dict(circuits="EL-CIRC-A-PC", pc="CTL-PC-QCT1250-FAST",
                                                    parts=["CTL-PANEL-DIY", "CTL-IO-PINODE", "CTL-SAFE-G9SE",
                                                           "CTL-ILK-D4NS", "EL-PSU-RIGHT", "CTL-O2-TRACE-AO3000-USED",
                                                           "CTL-SCAN-RTC4-L5B"], h=dict()),
    "as drawn, lab spare PC, borrowed circuits": dict(circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
                                                      parts=["CTL-PANEL-DIY", "CTL-IO-PINODE", "CTL-SAFE-G9SE",
                                                             "CTL-ILK-D4NS", "EL-PSU-RIGHT",
                                                             "CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B"],
                                                      h=dict()),
    "premade cables, lab PC, borrowed circuits": dict(circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
                                                      parts=["CTL-PANEL-PREMADE", "CTL-IO-PINODE", "CTL-SAFE-G9SE",
                                                             "CTL-ILK-D4NS", "EL-PSU-RIGHT",
                                                             "CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B"],
                                                      h=dict(panel="panel_diy_premade")),
    "as drawn, staged build, lab PC, borrowed circuits": dict(circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
                                                              parts=["CTL-PANEL-DIY", "CTL-IO-PINODE", "CTL-SAFE-G9SE",
                                                                     "CTL-ILK-D4NS", "EL-PSU-RIGHT",
                                                                     "CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B"],
                                                              h=dict(), staged=True),
    "staged build, the safety run's Dold relay and IDEM switches, lab PC, borrowed circuits": dict(
        circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
        parts=["CTL-PANEL-DIY", "CTL-IO-PINODE", "CTL-SAFE-LG5925", "CTL-ILK-INCH", "EL-PSU-RIGHT",
               "CTL-O2-TRACE-AO3000-USED", "CTL-SCAN-RTC4-L5B"], h=dict(safety="safety_lg5924"), staged=True),
    "as drawn, staged build, fast Dell, new cabinet circuit": dict(circuits="EL-CIRC-A-PC", pc="CTL-PC-QCT1250-FAST",
                                                                   parts=["CTL-PANEL-DIY", "CTL-IO-PINODE",
                                                                          "CTL-SAFE-G9SE", "CTL-ILK-D4NS",
                                                                          "EL-PSU-RIGHT", "CTL-O2-TRACE-AO3000-USED",
                                                                          "CTL-SCAN-RTC4-L5B"], h=dict(), staged=True),
    "CLICK I/O, lab PC, borrowed circuits": dict(circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
                                                 parts=["CTL-PANEL-DIY", "CTL-IO-CLICK", "CTL-SAFE-G9SE", "CTL-ILK-D4NS",
                                                        "EL-PSU-RIGHT", "CTL-O2-TRACE-AO3000-USED",
                                                        "CTL-SCAN-RTC4-L5B"], h=dict(io="io_click_ziplink")),
    "UL 508A panel shop, lab PC, borrowed circuits": dict(circuits="EL-CIRC-BORROW", pc="CTL-PC-LAB",
                                                          parts=["CTL-PANEL-SHOP", "CTL-SCAN-RTC4-L5B",
                                                                 "CTL-O2-TRACE-AO3000-USED"],
                                                          h=dict(panel="panel_shop")),
    "as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit)": dict(circuits="EL-CIRC-C", pc="CTL-PC-LAB",
                                                                parts=["CTL-PANEL-DIY", "CTL-IO-PINODE",
                                                                       "CTL-SAFE-G9SE", "CTL-ILK-D4NS", "EL-PSU-RIGHT",
                                                                       "CTL-O2-TRACE-AO3000-USED",
                                                                       "CTL-SCAN-RTC4-L5B"], h=dict()),
}


def plan(bundle: dict, opts: dict, d: dict, tasks: dict, hol, people: int, case: int):
    """case: 0 low, 1 expected, 2 high (leads and hours)."""
    order = dt.date.fromisoformat(d["order_day"])
    lead_key = ("lead_days_low", "lead_days_exp", "lead_days_high")[case]
    lc, cc = CIRCUIT_LEADS[bundle["circuits"]]
    laser_circ = order + dt.timedelta(days=lc[case])
    cab_circ = order + dt.timedelta(days=cc[case])
    circ_ready = max(laser_circ, cab_circ)
    def lead(ps):
        return max((int(float(opts[p][lead_key])) for p in ps if opts[p][lead_key] != ""), default=0)
    parts_ready = order + dt.timedelta(days=lead([p for p in bundle["parts"] if p not in LATE]))
    late_parts = [p for p in bundle["parts"] if p in LATE]
    late_ready = order + dt.timedelta(days=lead(late_parts)) if late_parts else parts_ready
    last_part = max(late_parts, key=lambda p: int(float(opts[p][lead_key])), default="")
    pc = opts[bundle["pc"]]
    pc_ready = order + dt.timedelta(days=int(float(pc[lead_key])))
    dh = hours.design_hours(**bundle["h"])
    per = dh["per_subsystem"]
    h = sum(v[case] for n, v in per.items() if n not in IN_SCHEDULE)
    if bundle.get("staged"):
        h_ft0 = per["panel"][case] + per["heaters"][case] + IO_FT0 * per["io"][case]
    else:
        h_ft0 = h
    build_days = h / (people * H_PER_DAY)
    hooked = workday_add(late_ready, HOOKUP_WD, hol)
    cab_ready = max(workday_add(parts_ready, h_ft0 / (people * H_PER_DAY), hol), hooked)
    rest_ready = max(workday_add(parts_ready, build_days, hol), hooked)
    need = {
        "laser on a circuit, scan card and PC (S1 checks start)": workday_index(
            order, tasks["S1 guide-laser and scanner checks"]["start"], hol),
        "cabinet wired: heaters, O2, gas (FT-0 purge and heat starts)": workday_index(
            order, tasks["FT-0 purge and heat (O2 log)"]["start"], hol),
        "the rest of the cabinet (FT-1 re-commission starts)": workday_index(
            order, tasks["FT-1 re-commission"]["start"], hol),
    }
    ready = {
        "laser on a circuit, scan card and PC (S1 checks start)": max(laser_circ, pc_ready,
                                                                      order + dt.timedelta(days=int(float(
                                                                          opts["CTL-SCAN-RTC4-L5B"][lead_key])))),
        "cabinet wired: heaters, O2, gas (FT-0 purge and heat starts)": max(cab_ready, cab_circ),
        "the rest of the cabinet (FT-1 re-commission starts)": max(rest_ready, cab_circ),
    }
    slack = {k: (need[k] - ready[k]).days for k in need}
    # rough knock-on: the later of the two lateness figures, in working days, moves first coupons by as much
    late_wd = 0
    for k in need:
        if ready[k] > need[k]:
            n, x = 0, need[k]
            while x < ready[k]:
                x += dt.timedelta(days=1)
                if x.weekday() < 5 and x not in hol:
                    n += 1
            late_wd = max(late_wd, n)
    fc = dt.date.fromisoformat(d["first_coupons_dates"][0])
    fc_shifted = workday_add(fc, late_wd, hol) if late_wd else fc
    late_crew = max(late_wd, math.ceil(build_days - 1e-9))
    fc_crew = workday_add(fc, late_crew, hol) if late_crew else fc
    return dict(circuits=bundle["circuits"], circ_ready=f"laser {laser_circ:%b %d}, cabinet {cab_circ:%b %d}",
                laser_circuit_ready=str(laser_circ), cabinet_circuit_ready=str(cab_circ), parts_ready=str(parts_ready),
                late_parts_ready=str(late_ready), last_late_part=last_part,
                pc_ready=str(pc_ready), build_hours=round(h, 1), build_workdays=round(build_days, 1),
                cabinet_ready=str(cab_ready), cabinet_rest_ready=str(rest_ready), ft0_hours=round(h_ft0, 1),
                need={k: str(v) for k, v in need.items()},
                ready={k: str(v) for k, v in ready.items()}, slack_days=slack,
                worst_slack_days=min(slack.values()), binding=min(slack, key=slack.get), late_workdays=late_wd,
                first_coupons_schedule=str(fc), first_coupons_with_controls=str(fc_shifted),
                late_workdays_same_crew=late_crew, first_coupons_same_crew=str(fc_crew))


# Rows every bundle buys besides its circuits, PC and panel parts (for the cost total only; the I/O row is in parts)
COST_ALWAYS = ("CTL-O2-ROOM-OX6", "CTL-P-DWYER616KD", "EL-CORD-12AWG", "EL-LOCKOUT")


def bundle_cost(bundle: dict, opts: dict) -> dict:
    """(low, exp, high) USD of the bundle's rows: circuits, PC, panel parts and COST_ALWAYS. Also the same without the
    rows whose parts the safety run's options.csv prices too (function_metrics same_parts_as_safety_run), so the
    synthesis can add this to the safety run's total without counting them twice. BYU hours: hours.py's total for
    the bundle (all subsystems, including the safety chain and the PC) plus what hours.py doesn't carry: the circuit
    row's, EL-PSU-RIGHT's and EL-LOCKOUT's own hours, and the PC row's hours over hours.py's PC bring-up (a lab spare
    takes 2 h more to clear and set up). The 12 AWG cord is already in hours.py's panel ("cord"), and the O2 and
    pressure rows' wiring in its I/O and safety counts, so those rows' hours are not added again."""
    ids = [bundle["circuits"], bundle["pc"]] + list(bundle["parts"])
    ids += [i for i in COST_ALWAYS if i not in ids]
    tot, own, shared = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], []
    for i in ids:
        r = opts[i]
        c = [float(r[k] or 0.0) for k in ("cost_low_usd", "cost_exp_usd", "cost_high_usd")]
        tot = [a + b for a, b in zip(tot, c)]
        if json.loads(r["function_metrics"] or "{}").get("same_parts_as_safety_run"):
            shared.append(i)
        else:
            own = [a + b for a, b in zip(own, c)]
    extra_h = sum(float(opts[i]["byu_hours"] or 0.0) for i in (bundle["circuits"], "EL-PSU-RIGHT", "EL-LOCKOUT")
                  if i in ids)
    extra_h += max(0.0, float(opts[bundle["pc"]]["byu_hours"] or 0.0) - hours.fixed_rows()["pc"][1])
    dh = hours.design_hours(**bundle["h"])["total"]
    return dict(rows=ids, usd=[round(x, 2) for x in tot], usd_without_safety_overlap=[round(x, 2) for x in own],
                overlap_rows=shared, byu_hours=[round(h + extra_h, 1) for h in dh])


CREW_SENS = "as drawn, staged build, lab PC, borrowed circuits"


def crew_sensitivity(opts: dict, d: dict, tasks: dict, hol) -> dict:
    """The staged bundle, expected hours, with a dedicated cabinet crew of 2-4 people beside the schedule's own two
    ("parts limit" knock-on), with the panel parts at their expected lead and expedited to their low lead (2-day
    shipping; the O2 analyzer, scan card and switches still plug in at the end). Crowding in one cabinet is not
    modeled: with three or four people, the back panel, the door and the cables are built on the bench in parallel."""
    b = BUNDLES[CREW_SENS]
    fast = copy.deepcopy(opts)
    for p in b["parts"]:
        if p not in LATE:
            fast[p]["lead_days_exp"] = fast[p]["lead_days_low"]
    out = {}
    for label, o in (("expected lead", opts), ("expedited panel parts", fast)):
        for people in (2, 3, 4):
            r = plan(b, o, d, tasks, hol, people, 1)
            out[f"{label}, {people} people"] = dict(
                parts_ready=r["parts_ready"], cabinet_ready=r["cabinet_ready"], cabinet_rest_ready=r["cabinet_rest_ready"],
                slack_days=r["slack_days"], first_coupons=r["first_coupons_with_controls"])
    return out


def main():
    d, tasks, hol = load_schedule()
    opts = read_options()
    import options as OPT                                   # the same gate options.py used
    G, gate_src = OPT.load_gate()
    gate_log = {r["option_id"]: r for r in json.loads((OUT / "gate-results.json").read_text())["results"]}
    res, gates, costs = {}, {}, {}
    for name, b in BUNDLES.items():
        res[name] = {f"{case}/{people}p": plan(b, opts, d, tasks, hol, people, i)
                     for i, case in enumerate(("low", "exp", "high")) for people in (1, 2)}
        gates[name] = gate_bundle(b, G, gate_log)
        costs[name] = bundle_cost(b, opts)
    sens = crew_sensitivity(opts, d, tasks, hol)
    OUT.mkdir(exist_ok=True)
    (OUT / "controls-schedule.json").write_text(json.dumps(dict(
        schedule=str(SCHED.relative_to(HERE.parents[2])), order_day=d["order_day"], holidays=d["holidays"],
        h_per_day=H_PER_DAY, in_schedule=IN_SCHEDULE, gate=dict(source=gate_src, version=G.GATE_VERSION),
        bundle_gate=gates, bundle_cost=costs, crew_sensitivity=dict(bundle=CREW_SENS, case="exp", runs=sens),
        results=res), indent=1))
    lines = ["# Controls and circuits against the fast-track schedule (written by schedule.py)", "",
             "## Each bundle in one line (expected case, 2 people)", "",
             "| Bundle | Gate | Cost: low / exp / high | Without the safety run's parts | BYU hours | Cabinet ready for "
             "FT-0 / all | First coupons: parts limit -> same crew |", "|---|---|---|---|---|---|---|"]
    for name, b in BUNDLES.items():
        r, cst, gr = res[name]["exp/2p"], costs[name], gates[name]
        lines.append(f"| {name} | {'pass' if gr['passed'] else 'FAIL'} | "
                     f"${cst['usd'][0]:,.0f} / ${cst['usd'][1]:,.0f} / ${cst['usd'][2]:,.0f} | "
                     f"${cst['usd_without_safety_overlap'][1]:,.0f} | "
                     f"{cst['byu_hours'][1]} ({cst['byu_hours'][0]}-{cst['byu_hours'][2]}) | "
                     f"{r['cabinet_ready']} / {r['cabinet_rest_ready']} | "
                     f"{r['first_coupons_with_controls']} -> {r['first_coupons_same_crew']} |")
    lines += ["", "Cost: the bundle's rows in options.csv (circuits, PC, panel parts, I/O, safety relay and station, "
                  "switches, O2 analyzers, box pressure, cord and lockouts), at each row's low, expected and high. "
                  "The laser, the scan head and the safety run's own items are not in it. 'Without the safety run's "
                  "parts' drops the rows whose parts the safety run's options.csv prices too (G9SE and station, D4NS, "
                  "OX-6, the trace analyzer, a new circuit), for adding to that run's total. BYU hours: hours.py's "
                  "total for all subsystems, plus the circuit and supply rows' own hours (estimates).", "",
             f"## A dedicated cabinet crew ({CREW_SENS}, expected hours)", "",
             "| Panel parts | Cabinet crew | Parts in | Cabinet ready for FT-0 / all | First coupons (goal Jan 8, "
             "threshold Feb 1) |", "|---|---:|---|---|---|"]
    for k, v in sens.items():
        lab, crew = k.split(", ")
        lines.append(f"| {lab} | {crew} | {v['parts_ready']} | {v['cabinet_ready']} / {v['cabinet_rest_ready']} | "
                     f"{v['first_coupons']} |")
    lines += ["", "The crew is beside the schedule's own two people (the parts-limit knock-on). Expedited: the panel "
                  "parts at their low lead in options.csv (2-day shipping, estimate). Crowding in one cabinet is not "
                  "modeled; with three or four people the back panel, the door and the cables are built on the bench in "
                  "parallel (estimate).", "",
             "## Details", "",
             f"Orders out {d['order_day']}; working days skip weekends and {', '.join(d['holidays'])} "
             f"(flat/schedule_flat.py). Need-by dates are the starts of the schedule's tasks (expected case, its own "
             f"2 people). BYU hours exclude the safety chain and the supervisor bring-up, which the schedule already "
             f"carries; {H_PER_DAY:.0f} productive hours a person a day (estimate). Slack is calendar days: negative = "
             f"late.", "",
             "| Bundle | Circuits | Case | Crew | Circuits ready | PC ready | Panel parts in / last plug-in part | Cabinet hours | Cabinet "
             "ready for FT-0 / all | Slack: S1 (laser, card, PC) | Slack: FT-0 heat | Slack: FT-1 re-commission | "
             "First coupons: schedule -> parts limit -> same crew |",
             "|---|---|---|---:|---|---|---|---:|---|---:|---:|---:|---|"]
    for name, runs in res.items():
        for key, r in runs.items():
            case, crew = key.split("/")
            s1, ft0, ft1 = list(r["slack_days"].values())
            lines.append(f"| {name} | {r['circuits']} | {case} | {crew} | {r['circ_ready']} | {r['pc_ready']} | "
                         f"{r['parts_ready']} / {r['late_parts_ready']} | {r['build_hours']} | "
                         f"{r['cabinet_ready']} / {r['cabinet_rest_ready']} | "
                         f"{s1:+d} | {ft0:+d} | {ft1:+d} | "
                         f"{r['first_coupons_schedule']} -> {r['first_coupons_with_controls']} -> "
                         f"{r['first_coupons_same_crew']} |")
    lines += ["", f"Each bundle as one design through the safety gate ({G.GATE_VERSION}, {gate_src}): its rows' changes "
                  "merged onto gate.baseline(), checked over every area.", "",
              "| Bundle | Gate | Failed rules | Rows merged |", "|---|---|---|---|"]
    for name, gr in gates.items():
        lines.append(f"| {name} | {'pass' if gr['passed'] else 'FAIL'} | {', '.join(gr['failed_rules']) or '-'} | "
                     f"{', '.join(gr['rows'])} |")
    need = res[next(iter(res))]["exp/2p"]["need"]
    lines += ["", "Need-by dates (expected case): " + "; ".join(f"{k}: {v}" for k, v in need.items()), "",
              "First coupons, parts limit: the schedule's expected early-end date (its 2 people) moved by the "
              "latest of the lateness figures, in working days, as if a second pair of hands built the cabinet. Same "
              "crew: moved by the larger of that and the cabinet's own working days, since the schedule's two people "
              "are busy cutting parts until about working day 4.9 (plan_flat.py) and then on the critical path. Both "
              "are rough knock-ons: they assume the delay passes straight down the critical path and nothing else "
              "moves.", ""]
    (OUT / "controls-schedule.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:3]))
    for name, gr in gates.items():
        print(f"gate {name:52s} {'pass' if gr['passed'] else 'FAIL ' + ','.join(gr['failed_rules'])}")
    for name, runs in res.items():
        r = runs["exp/2p"]
        print(f"{name:52s} exp/2p: circuits {r['circ_ready']}, PC {r['pc_ready']}, cabinet {r['cabinet_ready']} "
              f"({r['build_hours']} h); slack {list(r['slack_days'].values())}; first coupons "
              f"{r['first_coupons_schedule']} -> {r['first_coupons_with_controls']} -> same crew "
              f"{r['first_coupons_same_crew']}")
    return res


if __name__ == "__main__":
    main()
