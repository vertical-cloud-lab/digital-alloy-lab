"""Build options.csv for the controls and electrical areas of the desktop LPBF Pareto study (issue #392, PR #294).

Inputs, all in this folder unless named:
- power_budget.py -> out/power-budget.json: currents per circuit, heater supplies per plate, circuit plans per laser
- reads.csv: every price and lead time read for this run, with its URL and UTC time
- hours.py: BYU hours per subsystem and option (estimates)
- the safety run's gate (desktop-lpbf/pareto/safety/gate.py, v1.x): each option is merged onto the gate's passing
  baseline with gate.with_changes() and checked with gate.check(). Loaded from ../safety/gate.py when present, else from
  the safety run's branch with `git show`.

Run: python3 desktop-lpbf/pareto/controls/options.py   (writes options.csv and out/gate-results.json)

Conventions: costs in USD with shipping where the seller showed it; Utah sales tax is not added (no seller showed it,
and BYU's purchases may be exempt). Lead days are calendar days from the order to the part at BYU. A value with no
data sheet, quote or simulation behind it is marked "estimate" in notes, and the row's status is "estimate" when its
cost is.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hours  # noqa: E402
import power_budget  # noqa: E402
import pl_estimate  # noqa: E402

OUT = HERE / "out"
SAFETY_BRANCH = "origin/claude/pareto-safety-20261212"
GATE_PATH = "desktop-lpbf/pareto/safety/gate.py"
COLUMNS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
           "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
           "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]
REPO_URL = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-controls-20261212/desktop-lpbf"
PB_URL = f"{REPO_URL}/pareto/controls/out/power-budget.md"
HOURS_URL = f"{REPO_URL}/pareto/controls/hours.py"


# --------------------------------------------------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------------------------------------------------
def load_gate():
    """The safety run's gate module and where it came from."""
    local = HERE.parent / "safety" / "gate.py"
    if local.exists():
        path, src = local, str(local.relative_to(HERE.parents[2]))
    else:
        root = HERE.parents[2]
        rev = subprocess.run(["git", "rev-parse", "--short", SAFETY_BRANCH], cwd=root, capture_output=True, text=True)
        text = subprocess.run(["git", "show", f"{SAFETY_BRANCH}:{GATE_PATH}"], cwd=root, capture_output=True, text=True)
        if text.returncode != 0:
            raise SystemExit(f"safety gate not found: {local} or {SAFETY_BRANCH}:{GATE_PATH}")
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="gate_")) / "gate.py"
        tmp.write_text(text.stdout)
        path, src = tmp, f"{SAFETY_BRANCH}:{GATE_PATH} at {rev.stdout.strip()}"
    spec = importlib.util.spec_from_file_location("safety_gate", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["safety_gate"] = mod
    spec.loader.exec_module(mod)
    return mod, src


def load_reads():
    with open(HERE / "reads.csv", newline="") as f:
        return {r["key"]: r for r in csv.DictReader(f)}


def money(x):
    return None if x in (None, "") else round(float(x), 2)


# --------------------------------------------------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------------------------------------------------
GATE_LOG = []


def gate_eval(G, option_id, changes, areas=None, expect_area=None):
    """('yes'|'no', notes) for `changes` merged onto the gate's baseline. Notes list failed rules with the gate's
    reasons and the needs this option adds to the baseline's."""
    areas = areas or G.AREAS
    base = G.check(G.baseline(), areas)
    d = G.with_changes(changes)
    d["name"] = option_id
    r = G.check(d, areas)
    base_needs = {n["key"] for n in base["needs"]}
    new_needs = [n for n in r["needs"] if n["key"] not in base_needs]
    parts = []
    if r["pass"]:
        parts.append(f"gate {r['gate_version']}: pass ({', '.join(areas) if len(areas) < 4 else 'all four areas'})")
    else:
        why = []
        for area, ar in r["areas"].items():
            for f in ar["failed"]:
                why.append(f"{f['rule']} {f['why']}")
        parts.append(f"gate {r['gate_version']}: FAIL " + "; ".join(why))
    if new_needs:
        parts.append("adds needs: " + "; ".join(f"{n['key']} ({n['who']}, {n['weeks'][0]}-{n['weeks'][2]} wk)"
                                                for n in new_needs))
    GATE_LOG.append(dict(option_id=option_id, changes=changes, areas=list(areas), result=dict(
        passed=r["pass"], failed_rules=r["failed_rules"], needs=[n["key"] for n in r["needs"]],
        new_needs=[n["key"] for n in new_needs],
        failed=[f for ar in r["areas"].values() for f in ar["failed"]])))
    return ("yes" if r["pass"] else "no"), " | ".join(parts)


def circ(cid, loads, volts=120, breaker=20, receptacle=20, assigned=None, pending=False, new=False):
    c = {"id": cid, "volts": volts, "breaker_a": breaker, "receptacle_a": receptacle, "loads_a": loads,
         "assigned_to": assigned}
    if assigned:
        c["confirmed_free"] = "pending" if pending else False
    if new:
        c["new"] = True
    return c


MX120 = "Mastrex MX120 (planned on R4939 E1.0)"
HX = "atomizer heat exchanger (planned on R4939 E1.0)"


# --------------------------------------------------------------------------------------------------------------------
# Rows
# --------------------------------------------------------------------------------------------------------------------
def metrics(**kw):
    return json.dumps(kw, ensure_ascii=False)


def hrs(h):
    """'31.5 h (16.8-53.1, estimate)' from (low, exp, high)."""
    return f"{h[1]} h ({h[0]}-{h[2]}, estimate)"


def build(G, gate_src, pb, reads):
    rows = []

    def add(**kw):
        r = {c: "" for c in COLUMNS}
        r.update(kw)
        for c in ("cost_low_usd", "cost_exp_usd", "cost_high_usd"):
            if r[c] not in ("", None):
                r[c] = f"{float(r[c]):.2f}"
        rows.append(r)

    # ---------------- machine numbers (power_budget) ----------------
    mb = pb["machine_base"]
    m_t3 = [m for m in pb["machine"] if m["bed"] == "t3" and m["supply"] == "HRP-600-24"][0]
    PC_A = 3.0
    MONITOR_A = power_budget.MONITOR_A   # 1.5 A: a common 24 in. monitor's rated input (reads.csv dell_p2425h_ug)
    np_right = {m["bed"] + "|" + m["supply"]: m["nameplate_right_sized_A"] for m in pb["machine"]}
    np_drawn = {m["bed"] + "|" + m["supply"]: m["nameplate_A"] for m in pb["machine"]}
    PCM = PC_A + MONITOR_A                                      # power_budget's machine figures include both
    cab_right_sdr = np_right["t3|SDR-480-24"] - PCM            # cabinet without the PC and monitor, right-sized
    cab_drawn = np_drawn["t3|HRP-600-24"] - PCM                 # cabinet without the PC and monitor, as drawn
    laser_pc = 8.8 + PC_A + MONITOR_A
    RECIRC_A = 5.6                    # CW-5000DI's rated maximum at 110 V (reads.csv cw5000di_signin: 0.4-5.6 A)
    FT1V_PUMP_A = 7.0                                            # EL-PUMP-FT1V (McMaster 4396K21, 7 A at 115 V)
    ylr = [L for L in pb["lasers"] if L["id"] == "L1v1"][0]

    common_el_notes = ("Load-based currents from fast-track/cad/out/electrical.json (FT-1, T3 bed) at 115 VAC; "
                       "nameplate sums from Mean Well's data sheets (power-budget.md). The gate is fed the nameplate "
                       "sum, the conservative reading of NEC 210.23(B)(1) with UL 508A practice (FLA = sum of the "
                       "loads' input ratings); Facilities may accept the load-based number instead.")
    req = "Facilities request and follow-up: 1-2 h (estimate)"

    # ---------------- circuit plans for the YLR-300-AC ----------------
    plans = [
        ("EL-CIRC-A-PC", "YLR-300-AC, PC and monitor on 1PA-12 (existing 5-20R); the cabinet on one new 120 V 20 A "
         "circuit, with right-sized PFC supplies (SDR-480-24 heater supply). Recommended.",
         [circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
          circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1)], new=True)],
         2, 1, "the MX120 not coming (Facilities confirms 1PA-12 is free)",
         {"laser_circuit_A": f"{laser_pc:.1f} A (8.8 laser + {PC_A} PC + {MONITOR_A} monitor, Dell's rating for a "
                             "common 24 in. monitor)",
          "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A", "cabinet_peak_by_load_A": f"{m_t3['peak_A'] - PCM:.1f} A",
          "cabinet_held_by_load_A": f"{m_t3['held_A'] - PCM:.1f} A"}),
        ("EL-CIRC-A", "YLR-300-AC alone on 1PA-12 (existing 5-20R); PC and monitor on the counter circuit 1PA-20 "
         f"(the fallback if the laser's label shows over {16 - PC_A - MONITOR_A:.1f} A); the cabinet on one new 120 V "
         "20 A circuit, with right-sized PFC supplies. The PC and monitor can't join the cabinet: "
         f"{cab_right_sdr + PC_A + MONITOR_A:.1f} A (EL-CIRC-C-PCWITHCABINET)",
         [circ("1PA-12", [8.8], assigned=MX120, pending=True),
          circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1)], new=True),
          circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
               pending=True)],
         3, 1, f"the MX120 not coming; {PCM:.1f} A free on the counter circuit",
         {"laser_circuit_A": "8.8 A", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A (of 16 A)",
          "pc_circuit_A": f"{PC_A + MONITOR_A:.1f} A on 1PA-20",
          "cabinet_peak_by_load_A": f"{m_t3['peak_A'] - PCM:.1f} A",
          "cabinet_held_by_load_A": f"{m_t3['held_A'] - PCM:.1f} A"}),
        ("EL-CIRC-A-ASDRAWN", "As A, with the supplies as drawn (HRP-600-24, 2 x HDR-150-15, SDR-240-24, Zaber brick): "
         "the cabinet's nameplate sum is over 16 A even without the PC",
         [circ("1PA-12", [8.8], assigned=MX120, pending=True),
          circ("new 120 V 20 A (cabinet)", [round(cab_drawn, 1)], new=True),
          circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
               pending=True)],
         3, 1, "the MX120 not coming",
         {"laser_circuit_A": "8.8 A", "cabinet_nameplate_A": f"{cab_drawn:.1f} A (of 16 A)",
          "with_pc_and_monitor_A": f"{cab_drawn + PC_A + MONITOR_A:.1f} A",
          "cabinet_peak_by_load_A": f"{m_t3['peak_A'] - PCM:.1f} A",
          "cabinet_held_by_load_A": f"{m_t3['held_A'] - PCM:.1f} A"}),
        ("EL-CIRC-B", "YLR-300-AC, PC and monitor on one new 120 V 20 A circuit; the cabinet on 1PA-12, right-sized "
         "supplies",
         [circ("new 120 V 20 A (laser)", [8.8, PC_A, MONITOR_A], new=True),
          circ("1PA-12", [round(cab_right_sdr, 1)], assigned=MX120, pending=True)],
         2, 1, "the MX120 not coming",
         {"laser_circuit_A": f"{laser_pc:.1f} A", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A"}),
        ("EL-CIRC-C", "YLR-300-AC on 1PA-3,5 at 208 V (its Type F receptacle changed to a NEMA 6-20R); the "
         "cabinet on 1PA-12 (right-sized supplies); PC and monitor on the counter circuit 1PA-20: no new circuit",
         [circ("1PA-3,5 (208 V)", [ylr["A_208"]], volts=208, assigned=HX, pending=True),
          circ("1PA-12", [round(cab_right_sdr, 1)], assigned=MX120, pending=True),
          circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
               pending=True)],
         3, 0, "1PA-3,5 unused and its breaker <= 20 A (IPG) and >= the laser's label (its size is not on E1.0: "
               f"taken as 20 A); the MX120 not coming; {PCM:.1f} A free on the counter circuit",
         {"laser_circuit_A": f"{ylr['A_208']} A at 208 V", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A",
          "pc_circuit_A": f"{PC_A + MONITOR_A:.1f} A on 1PA-20"}),
        ("EL-CIRC-C-PCWITHCABINET", "As C, with the PC and monitor on 1PA-12 beside the cabinet: "
         f"{np_right['t3|SDR-480-24'] - 16.0:.1f} A over by nameplate (shown so the reason is on record)",
         [circ("1PA-3,5 (208 V)", [ylr["A_208"]], volts=208, assigned=HX, pending=True),
          circ("1PA-12", [round(np_right["t3|SDR-480-24"], 1)], assigned=MX120, pending=True)],
         2, 0, "as C",
         {"laser_circuit_A": f"{ylr['A_208']} A at 208 V",
          "machine_nameplate_A": f"{np_right['t3|SDR-480-24']:.1f} A (with the PC and monitor)"}),
        ("EL-CIRC-C2", "YLR-300-AC on 1PA-3,5 at 208 V (receptacle changed); the cabinet on one new 120 V 20 A "
         "circuit; PC and monitor on the counter circuit 1PA-20 (1PA-12 left to the MX120)",
         [circ("1PA-3,5 (208 V)", [ylr["A_208"]], volts=208, assigned=HX, pending=True),
          circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1)], new=True),
          circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
               pending=True)],
         3, 1, f"1PA-3,5 unused; {PCM:.1f} A free on the counter circuit",
         {"laser_circuit_A": f"{ylr['A_208']} A at 208 V", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A",
          "pc_circuit_A": f"{PC_A + MONITOR_A:.1f} A on 1PA-20"}),
        ("EL-CIRC-BORROW", "YLR-300-AC, PC and monitor on 1PA-12; the cabinet on an assigned 120 V 20 A circuit "
         "whose instrument isn't in use yet (1PA-10, the tensile tester, or 1PA-14, the particle sizer), until a new "
         "circuit is in: no Facilities work beyond confirming both",
         [circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
          circ("1PA-10 or 1PA-14 (borrowed)", [round(cab_right_sdr, 1)], assigned="tensile tester or particle sizer",
               pending=True)],
         2, 0, "Facilities confirms 1PA-12 is free and that the borrowed circuit's instrument isn't installed yet; "
               "a tag on that receptacle; the cabinet moves to a new circuit before the instrument arrives",
         {"laser_circuit_A": f"{laser_pc:.1f} A", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A",
          "temporary": "yes: a new 20 A circuit (EL-CIRC-A-PC) follows"}),
        ("EL-CIRC-BORROW-RECIRC", "As BORROW, with the cooling run's CW-5000DI recirculator for the scan head and "
         "the beam dump (PR #417): the recirculator on 1PA-12 beside the YLR-300-AC, the PC and monitor on the "
         "counter circuit 1PA-20, the cabinet on the borrowed circuit. With the PC and monitor on the laser's circuit "
         f"it fits on neither: {laser_pc + RECIRC_A:.1f} A on the laser's, {cab_right_sdr + RECIRC_A:.1f} A on the "
         "cabinet's",
         [circ("1PA-12", [8.8, RECIRC_A], assigned=MX120, pending=True),
          circ("1PA-10 or 1PA-14 (borrowed)", [round(cab_right_sdr, 1)], assigned="tensile tester or particle sizer",
               pending=True),
          circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
               pending=True)],
         3, 0, f"as BORROW, plus {PCM:.1f} A free on the counter circuit 1PA-20; the laser's label at "
               f"{16 - RECIRC_A:.1f} A or less, else the recirculator goes on 1PA-20 beside the PC and monitor "
               f"({PCM + RECIRC_A:.1f} A; FT-1V's pump then needs a circuit of its own, "
               f"{PCM + RECIRC_A + FT1V_PUMP_A:.1f} A); on the GFCI circuit 1PA-20 a trip stops the recirculator, and "
               "the cooling string then stops the laser mid-build",
         {"laser_circuit_A": f"{8.8 + RECIRC_A:.1f} A (8.8 laser + {RECIRC_A} recirculator, its rated maximum at "
                             "110 V; reads.csv cw5000di_signin)",
          "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A",
          "pc_circuit_A": f"{PCM:.1f} A on 1PA-20; {PCM + FT1V_PUMP_A:.1f} A with FT-1V's 7 A pump (EL-PUMP-FT1V)",
          "recirculator_inrush": "10-15 A at start-up (the cooling run's figure), momentary, not counted against 16 A",
          "on_plan_C": f"the laser at 208 V, so the recirculator goes on 1PA-20 beside the PC and monitor "
                       f"({PCM + RECIRC_A:.1f} A); FT-1V's pump then needs another circuit "
                       f"({PCM + RECIRC_A + FT1V_PUMP_A:.1f} A); on 1PA-12 beside the cabinet it is "
                       f"{cab_right_sdr + RECIRC_A:.1f} A",
          "temporary": "yes: as BORROW"}),
        ("EL-CIRC-D", "Two new 120 V 20 A circuits: YLR-300-AC + PC + monitor on one, cabinet on the other",
         [circ("new 120 V 20 A (laser)", [8.8, PC_A, MONITOR_A], new=True),
          circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1)], new=True)],
         2, 2, "nothing from existing circuits; two breaker spaces in 1PA",
         {"laser_circuit_A": f"{laser_pc:.1f} A", "cabinet_nameplate_A": f"{cab_right_sdr:.1f} A"}),
        ("EL-CIRC-ONE", "Everything (YLR-300-AC, PC, monitor, cabinet) on one 120 V 20 A circuit: not allowed "
         "(shown so the reason is on record)",
         [circ("1PA-12", [8.8, PC_A, MONITOR_A, round(cab_right_sdr, 1)], assigned=MX120, pending=True)],
         1, 0, "-",
         {"sum_nameplate_right_sized_A": f"{8.8 + np_right['t3|SDR-480-24']:.1f} A",
          "sum_nameplate_as_drawn_A": f"{8.8 + np_drawn['t3|HRP-600-24']:.1f} A",
          "sum_held_by_load_A": f"{8.8 + m_t3['held_A']:.1f} A (the monitor at its rating)",
          "sum_peak_by_load_A": f"{8.8 + m_t3['peak_A']:.1f} A", "limit_A": "16 A"}),
    ]
    for pid, desc, circuits, n_circ, n_new, needs, extra in plans:
        ok, note = gate_eval(G, pid, {"electrical": {"circuits": circuits}}, areas=("electrical",))
        peak = max(sum(c["loads_a"]) for c in circuits)
        receptacle_cost = (300, 600, 1200) if "1PA-3,5" in desc else (0, 0, 0)          # estimate
        new_cost = (800, 2000, 4000)                                                       # estimate, per circuit
        cost = [n_new * new_cost[i] + receptacle_cost[i] for i in range(3)]
        weeks = (2, 4, 8) if n_new else ((1, 2, 4) if "1PA-3,5" in desc else (0.5, 1, 2))
        add(option_id=pid, area="electrical", description=desc, vendor="BYU Physical Facilities (work order on R4939)",
            part_numbers="NEMA 5-20R / 6-20R branch circuits", qty=n_circ,
            cost_low_usd=cost[0], cost_exp_usd=cost[1], cost_high_usd=cost[2],
            lead_days_low=round(weeks[0] * 7), lead_days_exp=round(weeks[1] * 7), lead_days_high=round(weeks[2] * 7),
            byu_hours=1.5, safety_pass=ok, safety_notes=note,
            function_metrics=metrics(circuits_needed=n_circ, new_circuits=n_new,
                                     peak_current=f"{peak:.1f} A on the most loaded circuit (nameplate)",
                                     integration_hours="1.5 h (1-2, estimate: the request)", **extra,
                                     needs=needs),
            status="estimate", source_url=PB_URL, read_utc="2026-12-12T07:00Z",
            notes=("Cost and lead are estimates: a new branch circuit $800-4,000 (no BYU rate read) and 2-8 weeks "
                   "(the gate's CIRCUIT_NEW need); a receptacle change $300-1,200. " + common_el_notes))

    # ---------------- every laser: circuits it needs ----------------
    for L in pb["lasers"]:
        if L["id"] in ("L1v1",):
            continue
        a120, a208 = L["A_120"], L["A_208"]
        cab_c = round(cab_right_sdr, 1)
        if a120 is not None and L["own_120V_circuit_A"] == 20:
            lc = circ("1PA-12 (laser)", [a120], assigned=MX120, pending=True)
            n_circ, n_new, plan = 2, 1, "laser on 1PA-12, cabinet on a new 20 A circuit"
            loads = [lc, circ("new 120 V 20 A (cabinet)", [cab_c], new=True)]
        elif a120 is not None:
            lc = circ("new 120 V 30 A (laser)", [a120], breaker=30, receptacle=30, new=True)
            n_circ, n_new, plan = 2, 1, "laser on a new 30 A 5-30R circuit (10 AWG), cabinet on 1PA-12"
            loads = [lc, circ("1PA-12", [cab_c], assigned=MX120, pending=True)]
        else:
            lc = circ("new 208 V 2-pole 20 A (laser)", [a208], volts=208, new=True)
            n_circ, n_new, plan = 2, 1, "laser on a new two-pole 208 V circuit, cabinet on 1PA-12"
            loads = [lc, circ("1PA-12", [cab_c], assigned=MX120, pending=True)]
        # the PC and monitor: beside a 120 V laser on a 20 A circuit if they fit under its 16 A, else on the counter
        # circuit 1PA-20 (a 30 A circuit takes only 30 A receptacles, NEC Table 210.21(B)(3), so no 5-15P plugs)
        if a120 is not None and lc["breaker_a"] == 20 and a120 + PC_A + MONITOR_A <= 16.0 + 1e-9:
            lc["loads_a"] = lc["loads_a"] + [PC_A, MONITOR_A]
            plan += "; PC and monitor on the laser's circuit" + (" (as EL-CIRC-A-PC)" if lc["id"].startswith("1PA-12")
                                                                 else "")
        else:
            loads.append(circ("1PA-20 (GFCI counter, general use)", [PC_A + MONITOR_A], assigned="counter receptacles",
                              pending=True))
            n_circ += 1
            plan += "; PC and monitor on the counter circuit 1PA-20" + (" (as EL-CIRC-A)" if lc["id"].startswith("1PA-12")
                                                                        else "")
        if L["chiller"]:
            if a120 is not None and a120 + power_budget.CHILLER["A"] <= 16 and L["own_120V_circuit_A"] == 20:
                loads[0]["loads_a"] = loads[0]["loads_a"] + [power_budget.CHILLER["A"]]
                chill_note = "chiller on the laser's circuit"
            else:
                loads.append(circ("new 120 V 20 A (chiller)", [power_budget.CHILLER["A"]], new=True))
                n_circ, n_new = n_circ + 1, n_new + 1
                chill_note = "chiller on its own new circuit"
        else:
            chill_note = "air-cooled"
        oid = f"EL-LASER-{L['id']}"
        ok, note = gate_eval(G, oid, {"electrical": {"circuits": loads}}, areas=("electrical",))
        add(option_id=oid, area="electrical", description=f"Circuits for {L['laser']}: {plan}; {chill_note}",
            vendor="BYU Physical Facilities", part_numbers=L["plug_120"] if a120 else L["plug_208"], qty=n_circ,
            cost_low_usd=800 * n_new, cost_exp_usd=2000 * n_new, cost_high_usd=4000 * n_new,
            lead_days_low=14, lead_days_exp=28, lead_days_high=56, byu_hours=1.5, safety_pass=ok,
            safety_notes=note + " (electrical area only: the laser's own rules are the laser runs')",
            function_metrics=metrics(circuits_needed=n_circ, new_circuits=n_new,
                                     peak_current=f"{max(sum(c['loads_a']) for c in loads):.1f} A on the most loaded "
                                                  "circuit (nameplate)",
                                     laser_current=(f"{a120} A at 120 V" if a120 else f"{a208} A at 208 V"),
                                     laser_supply=L["supply_V"] + " V", cooling=L["cooling"],
                                     integration_hours="1.5 h (1-2, estimate: the request)"),
            status="estimate", source_url=PB_URL, read_utc="2026-12-12T07:00Z",
            notes=f"Laser input: {L['basis']}. Cost and lead of the circuit work are estimates. " + common_el_notes)

    # ---------------- heater supplies by plate ----------------
    heat = pb["heaters"]
    for sup, key, part in (("LRS-350-24", "lrs350", "Mean Well LRS-350-24"),
                           ("HRP-600-24", "hrp600", "Mean Well HRP-600-24"),
                           ("SDR-480-24", "sdr480_dk", "Mean Well SDR-480-24"),
                           ("RSP-1000-24", "rsp1000_trc", "Mean Well RSP-1000-24")):
        rows_s = [h for h in heat if h["supply"] == sup]
        fits = {h["bed"]: f"{h['use_pct']} % {'ok' if h['fits'] else 'OVER'}" for h in rows_s}
        beds_ok = [h["bed"] for h in rows_s if h["fits"]]
        # gate: the cabinet (no PC) on its own 20 A circuit with this heater supply's nameplate
        cab = round(mb["nameplate_other_right_sized"] - PCM + power_budget.SUPPLIES[sup]["ac_A_115"], 1)
        ok, note = gate_eval(G, f"EL-HTR-{sup}", {"electrical": {"circuits": [
            circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
            circ("new 120 V 20 A (cabinet)", [cab], new=True)]}}, areas=("electrical",))
        r = reads.get(key) if key else None
        price = money(r["price_usd"]) if r else None
        peak_by_bed = {m["bed"]: f"{m['peak_A']} A" for m in pb["machine"] if m["supply"] == sup}
        add(option_id=f"EL-HTR-{sup}", area="electrical",
            description=f"Heater supply {part} (24 V) for the plate heaters; carries: {', '.join(beds_ok) or 'none'}",
            vendor="Mean Well (distributors)", part_numbers=sup, qty=1,
            cost_low_usd=price if price else "", cost_exp_usd=price if price else "",
            cost_high_usd=round(price * 1.2, 2) if price else "",
            lead_days_low=(7 if sup == "RSP-1000-24" else 3) if price else "",
            lead_days_exp=(21 if sup == "RSP-1000-24" else 5) if price else "",
            lead_days_high=(60 if sup == "RSP-1000-24" else 10) if price else "",
            byu_hours=0.5, safety_pass=ok,
            safety_notes=note + f" (cabinet on its own 20 A circuit, nameplate {cab} A with right-sized supplies and "
                                "the PC and monitor on the laser's circuit)",
            function_metrics=metrics(circuits_needed=1, peak_current=f"{power_budget.SUPPLIES[sup]['ac_A_115']} A "
                                                                     "nameplate input at 115 VAC",
                                     use_by_bed=fits, machine_peak_by_load_with_pc_and_monitor=peak_by_bed,
                                     inrush=f"{power_budget.SUPPLIES[sup]['inrush_115']} A cold start at 115 VAC",
                                     pfc=power_budget.SUPPLIES[sup]["pfc"], cabinet_nameplate=f"{cab} A",
                                     integration_hours="0.5 h (estimate: swap on the rail)"),
            status="datasheet" if price is None else "quote",
            source_url=(r["url"] if r else f"https://www.meanwell.com/Upload/PDF/{sup.split('-')[0]}/"
                                            f"{sup.split('-')[0]}-SPEC.PDF"),
            read_utc=r["read_utc"] if r else "2026-12-12T07:00Z",
            notes=("Price: " + (f"${price:.2f}, {r['stock_or_lead']} ({r['how']})" if price else "not read yet") +
                   f". Data sheet: {power_budget.SUPPLIES[sup]['note']}. Plates over 400 W (p100 ~750 W, p120 "
                   "~1050 W) are scaled by area from the T3 (estimate)." +
                   (" RSP-1000-24 stock is thin: TRC not in stock, Avnet 0 with a 136-week factory lead (search "
                    "result), Digi-Key about 246 (search result); lead days are an estimate." if sup == "RSP-1000-24"
                    else "") +
                   (" Digi-Key 196 in stock (17-week factory lead for more)." if sup == "SDR-480-24" else "")))

    # ---------------- right-sized supply set ----------------
    ok, note = gate_eval(G, "EL-PSU-RIGHT", {"electrical": {"circuits": [
        circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
        circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1)], new=True)]}}, areas=("electrical",))
    rs = dict(h15=(float(reads["hrp15015_jameco"]["price_usd"]), float(reads["hrp15015_mouser"]["price_usd"])),
              s120=float(reads["sdr120_master"]["price_usd"]), h48=float(reads["hrp15048_master"]["price_usd"]),
              s480=float(reads["sdr480_dk"]["price_usd"]))
    rs_low = 2 * rs["h15"][0] + rs["s120"] + rs["h48"] + rs["s480"]
    rs_exp = 2 * rs["h15"][1] + rs["s120"] + rs["h48"] + rs["s480"]
    add(option_id="EL-PSU-RIGHT", area="electrical",
        description="Right-sized PFC supplies in the cabinet: 2 x HRP-150-15 for the head's +-15 V, SDR-120-24 for "
                    "the 24 V control, HRP-150-48 for the stages, SDR-480-24 for the heaters (in place of 2 x "
                    "HDR-150-15, SDR-240-24, the Zaber brick and the HRP-600-24)",
        vendor="Mean Well (distributors)", part_numbers="HRP-150-15 x2, SDR-120-24, HRP-150-48, SDR-480-24", qty=5,
        cost_low_usd=round(rs_low, 2), cost_exp_usd=round(rs_exp, 2), cost_high_usd=round(rs_exp * 1.25, 2),
        lead_days_low=3, lead_days_exp=5, lead_days_high=14, byu_hours=2.0, safety_pass=ok, safety_notes=note,
        function_metrics=metrics(circuits_needed=1, peak_current=f"{cab_right_sdr:.1f} A cabinet nameplate (as drawn "
                                                                 f"{cab_drawn:.1f} A); with the PC and monitor beside "
                                                                 f"it {cab_right_sdr + PC_A + MONITOR_A:.1f} A, over 16 A, "
                                                                 "so they go on the laser's circuit",
                                 nameplate_without_pc=f"{cab_right_sdr:.1f} A",
                                 with_pc_and_monitor=f"{cab_right_sdr + PC_A + MONITOR_A:.1f} A (as drawn "
                                                     f"{cab_drawn + PC_A + MONITOR_A:.1f} A)",
                                 integration_hours="2.0 h over hours.py's panel (estimate): the three HRP-150s are "
                                                   "enclosed supplies, not DIN rail, so they are screwed to the back "
                                                   "panel (drill and tap); and a cable from the 48 V supply's "
                                                   "terminals to the stages' power plug"),
        status="quote", source_url=reads["sdr480_dk"]["url"], read_utc=reads["sdr480_dk"]["read_utc"],
        notes=(f"Prices: HRP-150-15 ${rs['h15'][0]:.2f}-{rs['h15'][1]:.2f} (search results), SDR-120-24 "
               f"${rs['s120']:.2f} (Master Electronics, 1,993 in stock, opened), HRP-150-48 ${rs['h48']:.2f} (Master "
               f"Electronics, 17 in stock, opened), SDR-480-24 ${rs['s480']:.2f} (Digi-Key, 196 in stock, opened). "
               "The SDR-120-24 page shows end-of-life labels and the HRP-150-48 is no longer manufactured: buy now "
               "or pick their successors before ordering. Currents from Mean Well's data sheets. Brings the "
               "cabinet's strict nameplate sum under 16 A, so one 20 A circuit carries it, with the PC and monitor on "
               "the laser's circuit. The HRP-150s are enclosed "
               "supplies: they go on the back panel where the HRP-600-24 was, not on rail A (check the layout in "
               "CAD). EL-PSU-RIGHT-DIN keeps everything on DIN rail, with less margin. The SDR-480-24 goes on rail "
               "B's free end, under rail A's HDR supplies, with the ducts above and below it stopped 5 mm short: "
               "it is 125.2 mm tall and rail B's duct covers are 125.0 mm apart (out/cabinet-fit.md)."))

    # ---------------- FT-1V's pump-purge pump: a 120 V motor load the other rows don't carry ----------------
    PUMP_A, PUMP_TABLE_A = 7.0, 9.8          # McMaster 4396K21 listing (1/2 hp, 7 A at 115 V); NEC Table 430.248, 1/2 hp
    ok_pump, note_pump = gate_eval(G, "EL-PUMP-FT1V", {"electrical": {"circuits": [
        circ("1PA-20 (GFCI counter, general use)", [PUMP_A, PC_A, MONITOR_A], assigned="counter receptacles",
             pending=True)]}}, areas=("electrical",))
    ok_pl, note_pl = gate_eval(G, "EL-PUMP-FT1V-ON-LASER", {"electrical": {"circuits": [
        circ("1PA-12", [8.8, PC_A, MONITOR_A, PUMP_A], assigned=MX120, pending=True)]}}, areas=("electrical",))
    ok_pc, note_pc = gate_eval(G, "EL-PUMP-FT1V-ON-CABINET", {"electrical": {"circuits": [
        circ("new 120 V 20 A (cabinet)", [round(cab_right_sdr, 1), PUMP_A], new=True)]}}, areas=("electrical",))
    add(option_id="EL-PUMP-FT1V", area="electrical",
        description="FT-1V's pump-purge pump (McMaster 4396K21 rotary vane, 1/2 hp, 7 A at 115 V, NEMA 5-15 plug) on "
                    "the counter circuit 1PA-20, with the PC and monitor in plan C; not on the laser's or the "
                    "cabinet's circuit",
        vendor="BYU Facilities (an existing receptacle)", part_numbers="1PA-20 receptacle", qty=1, cost_low_usd=0,
        cost_exp_usd=0, cost_high_usd=0, lead_days_low=4, lead_days_exp=7, lead_days_high=14, byu_hours=0.2,
        safety_pass=ok_pump,
        safety_notes=note_pump + f" (1PA-20: pump {PUMP_A} A + PC {PC_A} A + monitor {MONITOR_A} A). On the laser's "
                                 f"circuit with the PC: {note_pl.split(';')[0]}. On the right-sized cabinet's "
                                 f"circuit: {note_pc.split(';')[0]}.",
        function_metrics=metrics(circuits_needed=0, peak_current=f"{PUMP_A} A running (McMaster); a 1/2 hp motor's "
                                                                 "start draws several times that for a fraction of a "
                                                                 "second (estimate)",
                                 integration_hours="0.2 h (estimate: plug in, label)",
                                 circuit_1PA_20_A=f"{PUMP_A + PC_A + MONITOR_A:.1f} A with the PC and monitor (plan C); "
                                                  f"{PUMP_A} A alone",
                                 if_unmarked_A=f"{PUMP_TABLE_A} A (NEC Table 430.248, 1/2 hp at 115 V): "
                                               f"{PUMP_TABLE_A + PC_A + MONITOR_A:.1f} A on 1PA-20, still under 16 A",
                                 on_laser_circuit=f"{8.8 + PC_A + MONITOR_A + PUMP_A:.1f} A with the PC and monitor: "
                                                  f"{'pass' if ok_pl == 'yes' else 'fails'}; {8.8 + PUMP_A:.1f} A "
                                                  "without them",
                                 on_cabinet_circuit=f"{cab_right_sdr + PUMP_A:.1f} A: "
                                                    f"{'pass' if ok_pc == 'yes' else 'fails'}"),
        status="datasheet", source_url="https://www.mcmaster.com/4396K21/", read_utc="2026-11-17T20:44Z",
        notes="Only if the chamber is the FT-1V vacuum cube (parts.csv E3; the optimizer's pump_circuit flag). The "
              "pump's 7 A is McMaster's listing as recorded in desktop-lpbf/mcmaster-parts.csv (read 2026-11-17), "
              "not re-read today. It runs during pump-purge, before the laser is enabled, but a branch circuit is "
              "sized for what can run at once. The counter circuit is a GFCI: a small motor leaks well under 5 mA, "
              "and a trip there stops the purge or the PC, never the hardware safety chain. Facilities confirms "
              f"the counter circuit has {PUMP_A + PC_A + MONITOR_A:.1f} A to spare.")

    # ---------------- all-DIN-rail variant: keeps the HDR-150-15 pair; the PC must go on the laser's circuit ----------------
    din_cab = round(np_drawn["t3|SDR-480-24"] - PCM - (2.6 - 1.4) - (2.5 - 1.4), 1)   # SDR-240->SDR-120-24, PS14S->SDR-120-48
    ok_din, note_din = gate_eval(G, "EL-PSU-RIGHT-DIN", {"electrical": {"circuits": [
        circ("1PA-12", [round(laser_pc, 1)], assigned=MX120, pending=True),
        circ("new 120 V 20 A (cabinet)", [din_cab], new=True)]}}, areas=("electrical",))
    s48 = float(reads["sdr12048_master"]["price_usd"])
    din_low = rs["s480"] + rs["s120"] + s48
    din_exp = din_low + 15.0                                     # + a 48 V cable to the stages' plug (estimate)
    add(option_id="EL-PSU-RIGHT-DIN", area="electrical",
        description="Right-sized supplies, all on DIN rail: SDR-480-24 for the heaters, SDR-120-24 for the 24 V "
                    "control, SDR-120-48 for the stages (in place of the HRP-600-24, SDR-240-24 and the Zaber "
                    "brick); keeps the 2 x HDR-150-15 and the HDR-60-5. The PC goes on the laser's circuit.",
        vendor="Mean Well (distributors)", part_numbers="SDR-480-24, SDR-120-24, SDR-120-48", qty=3,
        cost_low_usd=round(din_low, 2), cost_exp_usd=round(din_exp, 2), cost_high_usd=round(din_exp * 1.25, 2),
        lead_days_low=3, lead_days_exp=5, lead_days_high=14, byu_hours=0.5, safety_pass=ok_din,
        safety_notes=note_din + f" (cabinet {din_cab} A by nameplate on its own 20 A circuit; laser, PC and monitor "
                                f"{laser_pc:.1f} A on 1PA-12)",
        function_metrics=metrics(circuits_needed=1, peak_current=f"{din_cab} A cabinet nameplate without the PC and "
                                                                 f"monitor (of 16 A); {din_cab + PC_A + MONITOR_A:.1f} "
                                                                 "A with them, which fails",
                                 nameplate_without_pc=f"{din_cab} A",
                                 integration_hours="0.5 h over hours.py's panel (estimate): DIN-rail swaps, and a "
                                                   "cable from the 48 V supply's terminals to the stages' power plug"),
        status="quote", source_url=reads["sdr12048_master"]["url"], read_utc=reads["sdr12048_master"]["read_utc"],
        notes=(f"Prices: SDR-480-24 ${rs['s480']:.2f} (Digi-Key, 196 in stock), SDR-120-24 ${rs['s120']:.2f} "
               f"(Master Electronics, 1,993 in stock), SDR-120-48 ${s48:.2f} (Master Electronics, 229 in stock), all "
               "opened; plus a $15 cable (estimate). Both SDR-120 pages show end-of-life labels: buy now or pick "
               "the successors. Input currents from Mean Well's data sheets (SDR-120: 1.4 A at 115 VAC). The "
               "SDR-120-48 gives 2.5 A at 48 V; the stages draw at most 0.95 + 0.35 A (ftctl/hw/zaber.py). "
               f"Margin is {16 - din_cab:.1f} A against EL-PSU-RIGHT's {16 - cab_right_sdr:.1f} A, so a PC or "
               "monitor plugged into the cabinet's circuit takes it over. Rail space (fast-track/cad/out/electrical.json, "
               "FT-1: rails A and B are 481 mm long, with 443 and 327 mm used): the SDR-480-24 (85.5 x 125.2 x 128.5 "
               "mm, Mean Well's data sheet) fits rail B's 154 mm with Mean Well's 5 mm side gaps, and the SDR-120-24 "
               "(40 mm) frees 23 mm of rail A for the SDR-120-48 (40 mm) with the 38 mm already free. But the "
               "SDR-480-24 is 125.2 mm tall and rail B's duct covers are 125.0 mm apart, so it fits only with the ducts "
               "above and below it stopped 5 mm short. Then it has 53 mm above (under rail A's HDR supplies, not under "
               "an SDR) and 44 mm below, against the 40 and 20 mm that Mean Well's SDR manual asks for; the SDR-120s "
               "on rail A need the same cuts (out/cabinet-fit.md). Its front stands 141 mm off the panel, inside the "
               "187 mm to the door."))

    # ---------------- the process run's air-cooled head (LO-HEAD-08, intelliSCAN III 20): one 48 V supply ----------------
    # SCANLAB's intelliSCAN III 20 takes 30 or 48 V at up to 6 A instead of the hurrySCAN 25's +-15 V (process run,
    # claude/pareto-process-20261212 README, LO-HEAD-08). One HRP-300-48 (7 A) replaces the head's two 15 V supplies.
    rh, rp = reads["meanwell_hrp300_spec"], reads["hrp30048_search"]
    HRP300_IN_A, HRP300_INRUSH_A = 3.5, 35.0      # Mean Well HRP-300 data sheet: 3.5 A/115 VAC; 35 A cold start
    head_right = round(cab_right_sdr - 2 * 1.7 + HRP300_IN_A, 1)   # EL-PSU-RIGHT less its 2 x HRP-150-15
    head_din = round(din_cab - 2 * 3.0 + HRP300_IN_A, 1)           # EL-PSU-RIGHT-DIN less its 2 x HDR-150-15
    ok_h, note_h = gate_eval(G, "EL-PSU-HEAD-48V", {"electrical": {"circuits": [
        circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
        circ("new 120 V 20 A (cabinet)", [head_right], new=True)]}}, areas=("electrical",))
    ok_hd, note_hd = gate_eval(G, "EL-PSU-HEAD-48V (with EL-PSU-RIGHT-DIN)", {"electrical": {"circuits": [
        circ("1PA-12", [8.8, PC_A, MONITOR_A], assigned=MX120, pending=True),
        circ("new 120 V 20 A (cabinet)", [head_din], new=True)]}}, areas=("electrical",))
    assert ok_h == ok_hd == "yes"
    h300 = float(rp["price_usd"])
    add(option_id="EL-PSU-HEAD-48V", area="electrical",
        description="Only if the process run's air-cooled intelliSCAN III 20 (LO-HEAD-08) replaces the hurrySCAN 25: "
                    "one Mean Well HRP-300-48 (48 V, 7 A, PFC) for the head in place of its two 15 V supplies",
        vendor="Mean Well (distributors)", part_numbers="HRP-300-48", qty=1, cost_low_usd=79.80,
        cost_exp_usd=h300, cost_high_usd=120.00, lead_days_low=3, lead_days_exp=7, lead_days_high=14,
        byu_hours=0.5, safety_pass=ok_h,
        safety_notes=note_h + f" (cabinet {head_right} A by nameplate with EL-PSU-RIGHT, or {head_din} A with "
                              f"EL-PSU-RIGHT-DIN, also checked: {'pass' if ok_hd == 'yes' else 'fail'}; laser, PC and "
                              f"monitor {laser_pc:.1f} A on 1PA-12)",
        function_metrics=metrics(circuits_needed=0,
                                 peak_current=f"{head_right} A cabinet nameplate with EL-PSU-RIGHT (was "
                                              f"{round(cab_right_sdr, 1)} A); {head_din} A with EL-PSU-RIGHT-DIN (was "
                                              f"{din_cab} A)",
                                 inrush=f"one {HRP300_INRUSH_A:.0f} A cold start in place of two "
                                        "(Mean Well data sheets)",
                                 head_supply="30 or 48 V, up to 6 A (SCANLAB, through the process run); the "
                                             "HRP-300-48 gives 7 A at 48 V",
                                 integration_hours="0.5 h (estimate: one supply in place of two, and the head's "
                                                   "power cable)"),
        status="datasheet", source_url=rh["url"], read_utc=rh["read_utc"],
        notes=(f"Input current from Mean Well's HRP-300 data sheet (opened). Prices from search results, not opened "
               f"(estimates): Mouser ${h300:.2f} (18 in stock), Jameco $79.80, Avnet $82.80; Digi-Key US no longer "
               f"carries it. It saves the two HRP-150-15 (${2 * rs['h15'][1]:.2f} at Mouser) or HDR-150-15 it "
               "replaces. Enclosed, so it is screwed to the back panel like EL-PSU-RIGHT's HRP-150s (footprint not "
               "checked). The head's card build must match the card (the process run: XY2-100 Enhanced for the "
               "RTC4, SL2-100 for an RTC5); check it before buying. The circuits don't change."))

    # ---------------- cords, plugs, lockout, disconnect, inrush ----------------
    r = reads["masterlock487"]
    add(option_id="EL-LOCKOUT", area="electrical",
        description="Plug lockouts for the laser's and the cabinet's 5-20P plugs (OSHA 1910.147(a)(2)(iii): the "
                    "plug is the disconnect)", vendor="Master Lock (distributors)", part_numbers="487", qty=2,
        cost_low_usd=2 * float(r["price_usd"]), cost_exp_usd=2 * float(r["price_usd"]) + 10,
        cost_high_usd=2 * float(r["price_usd"]) + 20, lead_days_low=2, lead_days_exp=4, lead_days_high=7,
        byu_hours=0.2, safety_pass="yes", safety_notes="meets ELE-05 with isolation = cord_and_plug (the gate's "
                                                       "baseline)",
        function_metrics=metrics(circuits_needed=0, peak_current="0 A", integration_hours="0.2 h (estimate)"),
        status="quote", source_url=r["url"], read_utc=r["read_utc"], notes=f"{r['how']}; lead time an estimate")
    add(option_id="EL-CORD-12AWG", area="electrical",
        description="Cabinet mains cord: 12 AWG SJOOW 12/3 with a 5-20P (NEC 400.5/240.5 on a 20 A breaker) in "
                    "place of the 14 AWG drawn in C6", vendor="McMaster / AutomationDirect",
        part_numbers="SJOOW 12/3, Hubbell HBL5366C (5-20P) or a molded cord", qty=1,
        cost_low_usd=30, cost_exp_usd=50, cost_high_usd=80, lead_days_low=2, lead_days_exp=4, lead_days_high=7,
        byu_hours=0.5, safety_pass="yes", safety_notes="needed for ELE-01's cord-and-plug load on a 20 A circuit (the "
                                                       "gate assumes a 20 A cord); 14 AWG is limited to 15 A",
        function_metrics=metrics(circuits_needed=0, peak_current="20 A cord rating",
                                 integration_hours="0.5 h (estimate)"),
        status="estimate", source_url=PB_URL, read_utc="2026-12-12T07:00Z",
        notes="Field-wired cord and plug not priced (estimate). A bought alternative: a panel-mount IEC C20 inlet on "
              "the cabinet (not priced) and L-com's OWN520C19-20-6F, a 6 ft 5-20P to C19 cord, 12 AWG SJTOW, 20 A "
              f"125 V, ${float(reads['lcom_520c19']['price_usd']):.2f}, 79 available (opened 09:26Z; the page shows "
              "no UL or CSA mark, so check the cord's own marking). The same cord fits the laser if the YLR-300-AC "
              "has a C20 inlet (not confirmed); Tripp Lite's P049-010 is $35.59 (search result).")
    # The gate's ELE-08 route for an assembled machine (baseline: custom_test_data -> the TEST_DATA need): the
    # test record itself, and a tester if BYU has none.
    rt, rf = reads["fluke1507_teq"], reads["fluke1507_fluke"]
    # The gate's baseline already takes acceptance = custom_test_data, so a call would only restate it: marked as
    # passing without a call, like the lockouts and the cord.
    ok, note = "yes", f"no gate call: the gate {G.GATE_VERSION} baseline's own acceptance route (ELE-08 TEST_DATA)"
    add(option_id="EL-TEST-RECORD", area="electrical",
        description="OSHA 1910.399 custom-equipment test record for the assembled machine (the gate's ELE-08 "
                    "TEST_DATA route): protective-bond continuity from each exposed metal part to the cord's ground "
                    "pin, insulation resistance of the 120 V wiring at 500 VDC, and functional tests including the "
                    "interlock chain's proof test; with a Fluke 1507 tester if BYU has none to lend",
        vendor="TEquipment (Fluke 1507), or a tester BYU already has", part_numbers="Fluke 1507", qty=1,
        cost_low_usd=0, cost_exp_usd=float(rt["price_usd"]), cost_high_usd=float(rf["price_usd"]),
        lead_days_low=0, lead_days_exp=7, lead_days_high=10, byu_hours=3, safety_pass=ok,
        safety_notes=note + " (the baseline's acceptance route; this row is the record and the means to make it)",
        function_metrics=metrics(circuits_needed=0, peak_current="0 A (a test, no load)",
                                 integration_hours="3 h (estimate: about 15 bond points, insulation of the mains "
                                                   "wiring, the functional and proof tests, and writing the record)",
                                 tester="Fluke 1507: insulation at 50-1000 V, 0.01 MOhm-10 GOhm; earth-bond "
                                        "continuity at > 200 mA, 0.01 Ohm resolution (Fluke's page)",
                                 gate_need="TEST_DATA, 0.2-1 week after assembly (gate.py NEEDS)"),
        status="quote", source_url=rt["url"], read_utc=rt["read_utc"],
        notes=f"TEquipment ${float(rt['price_usd']):.2f}, '{rt['stock_or_lead']}', free shipping (opened); Fluke "
              f"direct ${float(rf['price_usd']):.2f}, in stock (opened). Lead: ships Dec 14, ground to Utah (estimate); "
              "0 days and $0 if Facilities or a department lends one. NFPA 79 and IEC 60204-1 Clause 18 list these "
              "tests for machine wiring: protective bonding continuity, insulation resistance at 500 VDC of at least "
              "1 MOhm, and functional tests (both standards paywalled; as usually quoted). The safety run's SAF-BOND "
              "is the powder-handling bonding kit, not this test. Not in the bundles' totals: ask BYU first (Day 0).")
    r1, r2 = reads["disc30"], reads["rec_530r"]
    ok, note = gate_eval(G, "EL-DISC30", {"electrical": {"isolation": "lockable_disconnect"}}, areas=("electrical",))
    add(option_id="EL-DISC30", area="electrical",
        description="30 A non-fusible lockable disconnect and a 5-30R for a 500 W 120 V laser (SPI QUBE 500, JPT "
                    "CW-500) on a new 30 A circuit", vendor="Bryant / Hubbell", part_numbers="BRYDS30NK + HBL9308",
        qty=1, cost_low_usd=float(r1["price_usd"]) + float(r2["price_usd"]),
        cost_exp_usd=float(r1["price_usd"]) + float(r2["price_usd"]) + 30,
        cost_high_usd=float(r1["price_usd"]) + float(r2["price_usd"]) + 100, lead_days_low=3, lead_days_exp=7,
        lead_days_high=14, byu_hours=0, safety_pass=ok, safety_notes=note,
        function_metrics=metrics(circuits_needed=1, peak_current="30 A circuit", integration_hours="0 h (Facilities "
                                                                                                  "installs)"),
        status="quote", source_url=r1["url"], read_utc=r1["read_utc"],
        notes=f"{r1['how']}; {r2['how']}. Only for the 500 W 120 V lasers.")
    add(option_id="EL-Q1-DCURVE", area="electrical",
        description="Inrush: a D-curve cabinet breaker (FAZ-D20-2) or Q1-Q4 switched on in turn; every supply "
                    "starting at once draws about 170 A cold-start peak as drawn, 210 A with the right-sized set "
                    "(data sheets; about 30 A more if the PC is on the same circuit, estimate)",
        vendor="Digi-Key", part_numbers="Eaton FAZ-D20/2-NA", qty=1,
        cost_low_usd=float(reads["faz_dk"]["price_usd"]), cost_exp_usd=float(reads["faz_dk"]["price_usd"]),
        cost_high_usd=float(reads["faz_dk"]["price_usd"]) + 20, lead_days_low=3, lead_days_exp=5, lead_days_high=10,
        byu_hours=0.3, safety_pass="na",
        safety_notes="nuisance trips, not a safety rule (the gate doesn't model inrush)",
        function_metrics=metrics(circuits_needed=0,
                                 peak_current=f"{pb['inrush_supplies_as_drawn_A']} A inrush as drawn, "
                                              f"{pb['inrush_right_sized_cabinet_A']} A right-sized, cold start "
                                              f"(+{pb['inrush_pc_A']:.0f} A with the PC, estimate)",
                                 integration_hours="0.3 h (estimate)"),
        status="quote", source_url=reads["faz_dk"]["url"], read_utc=reads["faz_dk"]["read_utc"],
        notes=f"Digi-Key, {reads['faz_dk']['stock_or_lead']} (price agent, opened). Prefer the free procedure, "
              "Q1-Q4 switched on in turn: it also lowers the peak at the panel's 20 A breaker, which a D-curve Q1 "
              "doesn't. US plug-in breakers (QO, BR) are UL 489 with maker-specific curves, so ~200 A for under 1 ms "
              "(~40 A2s) is a credible but not certain nuisance trip (Edison check, edison/wiring-hours-and-fla/; "
              "Collin and Djokic 2024, doi:10.24084/repqj08.503).")

    # ---------------- scan cards ----------------
    h_rtc4 = hours.option_hours("scan_rtc4")
    for oid, key, desc, lead, status in (
            ("CTL-SCAN-RTC4-L5B", "rtc4_picclick_340", "SCANLAB RTC4 PCIe, used (eBay, Sacramento): parts.csv L5b",
             (4, 7, 12), "quote"),
            ("CTL-SCAN-RTC4-L5C", "rtc4_ebay_740", "SCANLAB RTC4, used (eBay): parts.csv L5c", (10, 14, 18), "quote"),
            ("CTL-SCAN-RTC4-DE", "rtc4_ebayde_590", "SCANLAB RTC4 V1.1, used (ebay.de)", (10, 18, 30), "quote")):
        r = reads[key]
        p = float(r["price_usd"]) + (float(r["shipping_usd"]) if r["shipping_usd"] else 0)
        add(option_id=oid, area="controls", description=desc + "; drives the XY2-100 head directly, as drawn",
            vendor="eBay seller", part_numbers=r["part_number"], qty=1, cost_low_usd=p, cost_exp_usd=p + 25,
            cost_high_usd=p + 150, lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2],
            byu_hours=h_rtc4["own"][1], safety_pass="na",
            safety_notes="not in the gate: the interlock chain is hardwired to the laser's interlock and doesn't pass "
                         "through the card (K3 also opens the card's /STOP)",
            function_metrics=metrics(circuits_needed=0, peak_current="0 A (PC slot)",
                                     integration_hours=hrs(h_rtc4["own"]), interface="XY2-100, 16-bit",
                                     software="ftctl/hw/rtc4.py exists", needs="PC with a PCIe slot; Windows; RTC4 DLL"),
            status=status, source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{r['how']}; {r['stock_or_lead']}. {r['notes']} Lead days: estimate from the listing's delivery "
                  "window where shown. High cost adds a return or a second card (estimate).")
    r = reads["rtc5_ebay_1500"]
    h = hours.option_hours("scan_rtc5_conv")
    p = float(r["price_usd"]) + float(r["shipping_usd"])
    add(option_id="CTL-SCAN-RTC5-CONV", area="controls",
        description="SCANLAB RTC5 PCIe, used, with SCANLAB's XY2-100 converter (the RTC5's native output is SL2-100)",
        vendor="eBay seller + SCANLAB", part_numbers="RTC5 PCIe + XY2-100 converter", qty=1,
        cost_low_usd=p + 500, cost_exp_usd=p + 1000, cost_high_usd=p + 2000, lead_days_low=7, lead_days_exp=21,
        lead_days_high=42, byu_hours=h["own"][1], safety_pass="na", safety_notes="not in the gate (as the RTC4)",
        function_metrics=metrics(circuits_needed=0, peak_current="0 A", integration_hours=hrs(h["own"]),
                                 software="ftctl/hw/rtc5.py exists"),
        status="estimate", source_url=r["url"], read_utc=r["read_utc"],
        notes=f"Card ${float(r['price_usd']):.2f} + ${float(r['shipping_usd']):.2f} ({r['how']}; {r['stock_or_lead']}); "
              "the converter is sold by quote (estimate $500-2,000, lead 3-6 weeks).")
    r = reads["teensy41"]
    h = hours.option_hours("scan_opal")
    add(option_id="CTL-SCAN-OPAL", area="controls",
        description="Open XY2-100 controller: Teensy 4.1 + RS-422 line drivers (OPAL-style, firmware pre-alpha "
                    "upstream); the fallback if no RTC card arrives",
        vendor="PJRC + Digi-Key", part_numbers="Teensy 4.1 + 4 x AM26LV31 class drivers + board", qty=1,
        cost_low_usd=float(r["price_usd"]) + 40, cost_exp_usd=float(r["price_usd"]) + 120,
        cost_high_usd=float(r["price_usd"]) + 300, lead_days_low=3, lead_days_exp=10, lead_days_high=21,
        byu_hours=h["own"][1], safety_pass="na", safety_notes="not in the gate (as the RTC4)",
        function_metrics=metrics(circuits_needed=0, peak_current="0 A", integration_hours=hrs(h["own"]),
                                 risk="timing (10 us XY2-100 frame), no laser timing features like the RTC's"),
        status="estimate", source_url=reads["opal"]["url"] or r["url"], read_utc=r["read_utc"],
        notes=f"Teensy {r['how']}; the rest is an estimate.")
    r = reads["jcz_lmcv4"]
    h = hours.option_hours("scan_jcz")
    add(option_id="CTL-SCAN-JCZ", area="controls",
        description="BJJCZ LMCV4 (EZCAD2 USB board) with an open driver: XY2-100 out; its laser port is for pulsed "
                    "fiber markers, so the CW laser's analog power would come from the I/O node",
        vendor="BJJCZ (resellers)", part_numbers="LMCV4-FIBER-M", qty=1, cost_low_usd=float(r["price_usd"]),
        cost_exp_usd=float(r["price_usd"]) + 30, cost_high_usd=float(r["price_usd"]) + 120, lead_days_low=7,
        lead_days_exp=14, lead_days_high=30, byu_hours=h["own"][1], safety_pass="na",
        safety_notes="not in the gate (as the RTC4)",
        function_metrics=metrics(circuits_needed=0, peak_current="0 A", integration_hours=hrs(h["own"])),
        status="quote", source_url=r["url"], read_utc=r["read_utc"], notes=f"{r['how']}; lead an estimate")

    # ---------------- PC ----------------
    h = hours.fixed_rows()["pc"]
    for oid, key, desc, lead in (("CTL-PC-QCT1250", "dell_qct1250_rig", "Dell Pro Tower QCT1250 (i5-14500, 8 GB, "
                                  "256 GB, Windows 11 Pro), as drawn (parts.csv C1)", (28, 31, 38)),
                                 ("CTL-PC-QCT1250-FAST", "dell_qct1250_fast", "Dell Pro Tower QCT1250 (i7-14700, 32 GB, "
                                  "1 TB, Windows 11 Pro): the configuration Dell delivers by Dec 17 if ordered Dec 12", (5, 5, 10))):
        r = reads[key]
        add(option_id=oid, area="controls", description=desc + "; a full-height PCIe slot for the RTC card",
            vendor=r["vendor"], part_numbers=r["part_number"], qty=1, cost_low_usd=float(r["price_usd"]),
            cost_exp_usd=float(r["price_usd"]), cost_high_usd=float(r["price_usd"]) + 150, lead_days_low=lead[0],
            lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=h[1], safety_pass="na",
            safety_notes="not in the gate (supervisor only; the chain is hardwired)",
            function_metrics=metrics(circuits_needed=0, peak_current="3.0 A nameplate (on the laser's circuit)",
                                     integration_hours=hrs(h)),
            status="quote", source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{r['how']}; {r['stock_or_lead']}. {r['notes']}")
    add(option_id="CTL-PC-RETAIL", area="controls",
        description="A retail tower with a free PCIe slot and Windows 11 Pro, picked up locally (e.g. Best Buy's Dell "
                    "Pro Desktop, Core i5, 8 GB, 256 GB)", vendor="Best Buy (or another local store)",
        part_numbers="Dell Pro Desktop i5 (Best Buy SKU 6633214) or similar", qty=1, cost_low_usd=600,
        cost_exp_usd=979.99, cost_high_usd=1320, lead_days_low=0, lead_days_exp=2, lead_days_high=7,
        byu_hours=h[1] + 1, safety_pass="na", safety_notes="not in the gate (supervisor only; the chain is hardwired)",
        function_metrics=metrics(circuits_needed=0, peak_current="~3 A (label to check)",
                                 integration_hours=f"{h[1] + 1} h (estimate: +1 h to check the slot and set up)"),
        status="estimate", source_url="https://www.bestbuy.com/product/dell-pro-desktop-intel-core-i5-8gb-memory-256gb-ssd-black/J3K4L633LL",
        read_utc="2026-12-12T07:40Z",
        notes="$979.99 from a search result (not opened; Best Buy wasn't tried through the rig); local stock and the "
              "free PCIe slot not checked. Range: $600 (a Core i5 tower on sale) to $1,320 (search results). Best "
              "Buy's search page, read at 08:04Z (reads.csv bestbuy_tower_search), lists Windows 11 Pro towers with "
              "same-day pickup and shipping filters, at $1,199-1,899, but the prices couldn't be tied to items and no "
              "store's stock was read. A Windows 11 PC also needs the RTC4 driver check (rtc4_windows).")
    add(option_id="CTL-PC-LAB", area="controls", description="A lab spare PC with a free PCIe slot and Windows 10/11",
        vendor="BYU (on hand)", part_numbers="-", qty=1, cost_low_usd=0, cost_exp_usd=0, cost_high_usd=200,
        lead_days_low=0, lead_days_exp=1, lead_days_high=3, byu_hours=h[1] + 2, safety_pass="na",
        safety_notes="not in the gate",
        function_metrics=metrics(circuits_needed=0, peak_current="~3 A (label to check)",
                                 integration_hours=f"{h[1] + 2} h (estimate: +2 h to clear and set up)"),
        status="estimate", source_url="", read_utc="",
        notes="Whether one exists isn't recorded (estimate). The Newegg OptiPlex 7020 ($1,099.99 in search results) "
              "was out of stock when opened (2026-12-12T07:24Z).")

    # ---------------- I/O ----------------
    io_ok, io_note = gate_eval(G, "CTL-IO-*", {"gas": {"laser_o2_permissive": "software"}})
    h = hours.option_hours("io_pi_node")
    rc2, rc3 = reads["pi_c2"], reads["pinode_c3"]
    add(option_id="CTL-IO-PINODE", area="controls",
        description="Pi I/O node as drawn: Pi 5, MCC 134 (4 TC), MCC 128 (4-20 mA), 8 MOS output modules, 8 relays, "
                    "opto input board, USB-RS485 (parts.csv C2 + C3)",
        vendor="Digilent (MCC) + Digi-Key + Raspberry Pi resellers",
        part_numbers="Raspberry Pi 5 + MCC 134 + MCC 128 + 8 x Weidmuller 8937920000 + 8 x Phoenix 2966171", qty=1,
        cost_low_usd=915, cost_exp_usd=1000, cost_high_usd=1105, lead_days_low=4, lead_days_exp=7,
        lead_days_high=14, byu_hours=h["own"][1], safety_pass=io_ok,
        safety_notes=io_note + "; the O2 permissive is software (gate: laser_o2_permissive = software passes GAS-06); interlocks "
                     "don't pass through it",
        function_metrics=metrics(circuits_needed=0, peak_current="1.2 A nameplate (HDR-60-5)",
                                 integration_hours=hrs(h["own"]), io_points=78, software="ftctl/hw/pinode.py exists"),
        status="quote", source_url=reads["mcc128_digilent"]["url"], read_utc=reads["mcc128_digilent"]["read_utc"],
        notes="C2 $100-140 (estimate) + C3 $815-965 (parts.csv). MCC 128 $199.00: Digi-Key 49 in stock, Mouser, "
              "Newark and element14 0 (Digilent's distributor list, opened through the lab Pi rig 07:22Z; Digi-Key "
              "page opened by the price agent: 49 in stock, 18-week factory lead). Mouser's 52-week figure is a "
              "restock lead. Fallbacks if the 49 go: MCC 118 ($102, 805 at Digi-Key) with 250 ohm shunts, or a "
              "Sequent 8-thermocouple HAT ($120, RobotShop) in place of the MCC 134.")
    click = ["click_c203", "click_thm", "click_ad", "click_nd", "click_tr", "click_tr", "click_ps"]
    p = sum(float(reads[k]["price_usd"]) for k in click) + 4 * float(reads["zl_cbl20"]["price_usd"]) + \
        4 * float(reads["zl_rtb20"]["price_usd"])
    h = hours.option_hours("io_click_ziplink")
    add(option_id="CTL-IO-CLICK", area="controls",
        description="AutomationDirect CLICK PLUS PLC as the I/O node: C2-03CPU-2, 4-ch thermocouple, 4-ch 4-20 mA, "
                    "16 DC inputs, 2 x 8 relay outputs, its 24 V supply, ZIPLink pre-wired cables and feed-through "
                    "blocks; ftctl talks Modbus TCP to it",
        vendor="AutomationDirect", part_numbers="C2-03CPU-2, C0-04THM, C0-04AD-1, C0-16ND3, 2 x C0-08TR, C0-01AC, "
                                                "4 x ZL-C0-CBL20, 4 x ZL-RTB20", qty=1,
        cost_low_usd=round(p, 2), cost_exp_usd=round(p + 60, 2), cost_high_usd=round(p + 200, 2), lead_days_low=3,
        lead_days_exp=8, lead_days_high=14, byu_hours=h["own"][1], safety_pass=io_ok,
        safety_notes=io_note + "; as the Pi node: the O2 permissive in the supervisor and the PLC; the PLC is not a safety "
                     "controller and must not replace the G9SE (see CTL-SAFE-PLC)",
        function_metrics=metrics(circuits_needed=0, peak_current="~0.5 A (C0-01AC, estimate)",
                                 integration_hours=hrs(h["own"]),
                                 software="new Modbus TCP backend for ftctl (estimate 16-40 h)"),
        status="quote", source_url=reads["click_c203"]["url"], read_utc=reads["click_c203"]["read_utc"],
        notes="Prices opened on automationdirect.com 2026-12-12; ZL-C0-CBL20 backordered to 2026-12-18 (sets the "
              "8-day expected lead). Module counts are this run's (estimate); the analog module count assumes 3 "
              "loops (O2 trace, O2 percent, pressure).")
    r = reads["groov_rio"]
    h = hours.option_hours("io_groov_rio")
    add(option_id="CTL-IO-GROOV", area="controls",
        description="Opto 22 groov RIO (2 x MM1001: 10 software-configured channels each; only channels 0-3 take "
                    "thermocouples or 4-20 mA), as remote I/O over Ethernet",
        vendor="Opto 22", part_numbers="GRV-R7-MM1001-10 x2", qty=2, cost_low_usd=2 * float(r["price_usd"]),
        cost_exp_usd=2 * float(r["price_usd"]), cost_high_usd=3 * float(r["price_usd"]), lead_days_low=5,
        lead_days_exp=14, lead_days_high=42, byu_hours=h["own"][1], safety_pass=io_ok,
        safety_notes=io_note + "; software O2 permissive",
        function_metrics=metrics(circuits_needed=0, peak_current="~0.5 A (PoE or 24 V)",
                                 integration_hours=hrs(h["own"])),
        status="quote", source_url=r["url"], read_utc=r["read_utc"],
        notes=f"{r['how']}; {r['stock_or_lead']} (lead an estimate). A third unit may be needed for 8 outputs + 9 "
              "inputs (high cost).")
    r = reads["opta_lite"]
    h = hours.option_hours("io_opta")
    add(option_id="CTL-IO-OPTA", area="controls",
        description="Arduino Opta (micro PLC) + analog and digital expansions as the I/O node",
        vendor="Arduino", part_numbers="Opta Lite + AFX00006/AFX00005 expansions", qty=1,
        cost_low_usd=float(r["price_usd"]) + 250, cost_exp_usd=float(r["price_usd"]) + 400,
        cost_high_usd=float(r["price_usd"]) + 600, lead_days_low=5, lead_days_exp=10, lead_days_high=30,
        byu_hours=h["own"][1], safety_pass=io_ok, safety_notes=io_note + "; software O2 permissive",
        function_metrics=metrics(circuits_needed=0, peak_current="~0.3 A", integration_hours=hrs(h["own"])),
        status="estimate", source_url=r["url"], read_utc=r["read_utc"],
        notes=f"Opta Lite ${r['price_usd']} ({r['how']}); expansions and a thermocouple path not priced (estimate).")
    r = reads["usb2408"]
    add(option_id="CTL-IO-USB2408", area="controls",
        description="MCC USB-2408-2AO (8 TC or voltage inputs, 2 analog outputs) for the thermocouples and 4-20 mA "
                    "loops (with shunts), beside a reduced Pi node for the digital I/O",
        vendor="Digilent (MCC)", part_numbers="USB-2408-2AO", qty=1, cost_low_usd=float(r["price_usd"]),
        cost_exp_usd=float(r["price_usd"]) + 20, cost_high_usd=float(r["price_usd"]) + 60, lead_days_low=4,
        lead_days_exp=7, lead_days_high=14, byu_hours=20, safety_pass=io_ok, safety_notes=io_note + "; software O2 permissive",
        function_metrics=metrics(circuits_needed=0, peak_current="USB powered",
                                 integration_hours="20 h (12-32, estimate: new backend, shunts)"),
        status="quote", source_url=r["url"], read_utc=r["read_utc"],
        notes=f"{r['how']}; {r['stock_or_lead']}. Replaces the MCC 134 + MCC 128 if the MCC 128's lead time holds.")
    rt, rcb = reads["labjack_t7"], reads["labjack_cb37"]
    h = hours.option_hours("io_labjack")
    add(option_id="CTL-IO-LABJACK", area="controls",
        description="LabJack T7 (14 analog inputs, thermocouples with its CJC, 23 digital I/O) + CB37 terminal board + "
                    "an 8-relay DIN board, as the I/O node over Ethernet",
        vendor="LabJack / Digi-Key", part_numbers="T7 + CB37 + 8-ch relay board", qty=1,
        cost_low_usd=float(rt["price_usd"]) + 58 + 60, cost_exp_usd=float(rt["price_usd"]) + float(rcb["price_usd"]) + 90,
        cost_high_usd=float(reads["labjack_t7pro"]["price_usd"]) + float(rcb["price_usd"]) + 150, lead_days_low=4,
        lead_days_exp=7, lead_days_high=14, byu_hours=h["own"][1], safety_pass=io_ok,
        safety_notes=io_note + "; software O2 permissive",
        function_metrics=metrics(circuits_needed=0, peak_current="USB/PoE or 5 V", integration_hours=hrs(h["own"]),
                                 software="new LJM backend (estimate 8-24 h)"),
        status="quote", source_url=rt["url"], read_utc=rt["read_utc"],
        notes=f"T7 ${rt['price_usd']} ({rt['how']}); CB37 ${rcb['price_usd']} (Digi-Key marketplace, "
              f"{rcb['stock_or_lead']}); relay board an estimate. High: T7-Pro. Thermocouples need the T7's "
              "low-level inputs and CJC wiring (or an LJTick-InAmp).")
    rcs, rd, ra = reads["revpi_connect_s"], reads["revpi_dio"], reads["revpi_aio"]
    h = hours.option_hours("io_revpi")
    add(option_id="CTL-IO-REVPI", area="controls",
        description="Revolution Pi (KUNBUS): Connect S + DIO + 2 x AIO (4-20 mA and RTD; no thermocouple module, so "
                    "4 TC-to-4-20 mA transmitters), as a DIN-rail industrial Pi",
        vendor="KUNBUS (revolutionpi.com) / TME", part_numbers="RevPi Connect S + RevPi DIO + 2 x RevPi AIO", qty=1,
        cost_low_usd=1450, cost_exp_usd=1750, cost_high_usd=2200, lead_days_low=7, lead_days_exp=14,
        lead_days_high=28, byu_hours=h["own"][1], safety_pass=io_ok, safety_notes=io_note + "; software O2 permissive",
        function_metrics=metrics(circuits_needed=0, peak_current="24 V, ~0.5 A (estimate)",
                                 integration_hours=hrs(h["own"]),
                                 software="new process-image backend (estimate 12-32 h)"),
        status="estimate", source_url=rcs["url"], read_utc=rcs["read_utc"],
        notes=(f"Shop prices in EUR: Connect S {rcs['price_usd']}, DIO {rd['price_usd']}, AIO {ra['price_usd']} "
               "(price agent; Connect S and AIO 'Ready for dispatch: 5 - 8 working days'). TME's US listings "
               "(search results): Connect S $498.35, DIO about $221.57, AIO $365.15. Cost = those + 4 transmitters "
               "(estimate $50-150 each) + shipping from Europe (estimate). Industrial Shields' Raspberry PLCs were "
               "not added: 0-10 V inputs only, no 4-20 mA or thermocouple, and the 38AR shows 'Not Available For "
               "Sale'."))

    # ---------------- safety logic and devices ----------------
    # the bought chain's check (fast-track/control/ftctl/interlock_bought.py -> out/interlock-bought.json)
    ilk_all = json.loads((OUT / "interlock-bought.json").read_text())
    ilk = ilk_all["results"]
    oi_g, oi_bt = ilk_all["own_inputs"]["glovebox"], ilk_all["own_inputs"]["beam_tube"]
    own_inputs_text = (f"glovebox with the window cover and each cap on its own input: "
                       f"{'PASS' if oi_g['passes'] else 'FAIL'}, {oi_g['single_fault_unsafe']}/{oi_g['single_faults']} "
                       f"single faults unsafe, none masked when the caps (or the cover and caps) come off together; "
                       f"FT-1's beam tube on its own input: "
                       f"{'none' if not oi_bt['own_input_masked'] else ', '.join(oi_bt['own_input_masked'])} masked "
                       f"when it comes off with the lid (in series: both channels masked)")
    ilk_model = {"CTL-SAFE-G9SE": "G9SE-201", "CTL-SAFE-PNOZS4": "PNOZ s4", "CTL-SAFE-LG5924": "LG5924",
                 "CTL-SAFE-LG5925": "LG5925", "CTL-SAFE-SC10": "SC10-2roe"}

    def ilk_res(oid, laser):
        return next(r for r in ilk if r["relay"] == ilk_model[oid] and r["laser"] == laser)

    def ilk_metric(oid):
        if oid not in ilk_model:
            return "not modeled (a programmable safety controller: its logic is BYU's program; check it the same way)"
        return "; ".join(f"{lz}: {ilk_res(oid, lz)['verdict'].split(',')[0]} ({ilk_res(oid, lz)['transitions']:,} "
                         f"transitions)" for lz in ("2 loops", "1 loop + K5", "1 loop"))

    def ilk_note(oid):
        if oid not in ilk_model:
            return ("not in the bought-chain check (interlock_bought.py models fixed-logic relays; a programmable "
                    "controller's logic is BYU's program and needs the same check once written)")
        r2 = ilk_res(oid, "2 loops")
        if not r2["passes"]:
            return (f"bought-chain check (ftctl/interlock_bought.py, out/interlock-bought.txt): with the YLR's two "
                    f"interlock loops, all {r2['transitions']:,} transitions keep emission off with any contact open "
                    f"and no single fault is unsafe, but {len(r2['single_fault_undetected'])} of "
                    f"{r2['single_faults']} go undetected (every stuck contact: no cross-monitoring between the two "
                    f"channels), so a second fault can defeat it")
        return (f"bought-chain check (ftctl/interlock_bought.py, out/interlock-bought.txt): with the YLR's two "
                f"interlock loops, all {r2['transitions']:,} transitions keep emission off with any contact open, "
                f"and all {r2['single_faults']} single faults are safe and detected; a one-loop laser needs K5 with "
                f"feedback and a proof test (a welded first output goes undetected), and fails without K5")

    station = 1000 - 275.29        # S1 less its G9SE-201 (parts.csv S1: G9SE-201 $275.29)
    for oid, key, kind, part, pl, desc, price, lead, hk, extra in (
            ("CTL-SAFE-G9SE", "omron_g9se_dk", "safety_relay", "Omron G9SE-201", "e",
             "Omron G9SE-201 safety relay + IDEC station (box, E-stop, key, reset, lamp) + stack light (parts.csv S1), "
             "as drawn", (252.00, 275.29, 300.36), (3, 5, 10), "safety_g9se",
             "In stock: Digi-Key 218 (+804 at the factory, 17-week lead for more), Newark 924 at $300.36, Heilind 12 "
             "at $252.00 (Findchips through the lab Pi rig, 07:20Z)."),
            ("CTL-SAFE-PNOZS4", "pilz_zoro", "safety_relay", "Pilz PNOZ s4 24VDC 3 n/o 1 n/c (750104)", "e",
             "Pilz PNOZ s4 safety relay in place of the G9SE-201 (same wiring idea; station as S1)",
             (210.00, 449.99, 500.00), (3, 7, 84), "safety_pnoz_s4",
             "Low: an earlier search result ($210); expected: Zoro $449.99 (search result, page 403); element14 SG "
             "250 in stock, 12-week factory lead (search result). Pilz's operating manual 21396-EN-23 (reads.csv "
             "pilz_pnoz_s4_om): set it to two-channel operation with detection of shorts across contacts (p. 9); "
             "after one channel drops briefly, power-up is blocked until both channels are opened together and "
             "closed again (p. 20), the latch the check uses; 3 NO safety contacts and 1 NC auxiliary (p. 7); PL e, "
             "Cat. 4, PFHD 2.31e-9 (p. 34). Shorts in its start/feedback loop aren't detected (p. 10), so wire that "
             "loop inside the cabinet."),
            ("CTL-SAFE-LG5924", "ad_lg5924_sheet", "safety_relay", "Dold LG5924-02-61-24", "e",
             "Dold LG5924, a one-channel E-stop module, in place of the G9SE-201 (station as S1): not for the lid "
             "(shown so the reason is on record)", (112.00, 200.00, 300.00),
             (5, 10, 28), "safety_lg5924", "AutomationDirect's LG5924 sheet ($112.00): 'Single channel operation', 2 "
             "NO outputs; its two-channel E-stop wiring breaks A1(+) and S21(-) with no cross-monitoring between "
             "them, and Dold rates it PL e / Cat. 4 only for an E-stop button in the same cabinet (IEC 60947-5-5). "
             "Expected and high costs are estimates."),
            ("CTL-SAFE-LG5925", "ad_lg5925", "safety_relay", "Dold LG5925-48-61-24", "e",
             "Dold LG5925 safety relay in place of the G9SE-201, the safety run's cheaper pick (station as S1; its "
             "switch S2 set to manual start)", (143.00, 143.00, 160.00), (3, 5, 10), "safety_lg5924",
             "AutomationDirect $143.00, 370 available, can't be backordered (opened). Three NO safety outputs (one per "
             "laser loop, one spare) and an NC monitoring output for the I/O node, like the G9SE-201's. Dold's "
             "instructions: S1 sets cross-fault monitoring, S2 manual or automatic start; PL e / Cat. 4 with manual "
             "start. Wiring hours as the LG5924 (hours.py safety_lg5924)."),
            ("CTL-SAFE-SC10", "banner_dk", "safety_controller", "Banner SC10-2roe", "e",
             "Banner SC10-2roe configurable safety relay (10 inputs): the lid, beam tube, key, E-stop and the two "
             "temperature-switch channels on one module (station as S1)", (594.00, 628.00, 700.00), (3, 5, 10),
             "safety_sc10", "Digi-Key $628, 397 in stock, 4-week factory lead (price agent, opened). Its inputs can "
             "take a guard each, the fix ISO/TR 24119 points to for series fault masking (interlock_run.py own_inputs: "
             "the glovebox's cover and caps, or FT-1's beam tube, each on its own two-channel input). Banner's manual "
             "174868 Rev. P gives each input's latch: a channel that drops and comes back while the other stays "
             "closed is a concurrency fault (code 2.1), cleared only by cycling the input off and on (section "
             "12.5). A two-terminal two-channel input meets up to Category 3 with safety-rated switches (the "
             "manual's note 2 to Figure 15); the glovebox's four inputs take 8 of the 10 input terminals and the "
             "reset button a ninth."),
            ("CTL-SAFE-XS26", "xs26_2", "safety_controller", "Banner XS26-2", "e",
             "Banner XS26-2 programmable safety controller base (station as S1)", (1034.01, 1034.01, 1200.00),
             (5, 14, 42), "safety_xs26", "Base only (search result); expansion modules not priced.")):
        r = reads[key]
        cost = [price[k] + station for k in range(3)]
        h = hours.option_hours(hk)
        ok, note = gate_eval(G, oid, {"interlocks": {"logic": {"part": part, "kind": kind, "pl": pl,
                                                                "manual_reset": True, "response_ms": 20}}})
        if oid in ilk_model and not ilk_res(oid, "2 loops")["passes"]:
            # the gate takes the maker's PL as given and has no field for cross-monitoring
            r2 = ilk_res(oid, "2 loops")
            ok, note = "no", (f"{note}, on the maker's PL {pl}, which the gate takes as given; marked as failing here: "
                              + ("Dold rates it PL e only for an E-stop button in the same cabinet, not for a guard "
                                 "interlock, and " if oid == "CTL-SAFE-LG5924" else "")
                              + f"with no cross-monitoring the interlock check finds "
                                f"{len(r2['single_fault_undetected'])} of {r2['single_faults']} single faults (every "
                                "stuck switch contact) undetected, so the lid's input has no diagnostic coverage and "
                                "can't reach Category 3 (a one-loop laser with K5 leaves only a welded relay output "
                                "to a proof test)")
        add(option_id=oid, area="controls", description=desc, vendor=r["vendor"], part_numbers=part, qty=1,
            cost_low_usd=round(cost[0], 2), cost_exp_usd=round(cost[1], 2), cost_high_usd=round(cost[2], 2),
            lead_days_low=lead[0], lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=h["own"][1],
            safety_pass=ok, safety_notes=note + "; " + ilk_note(oid),
            function_metrics=metrics(circuits_needed=0, peak_current="<0.2 A at 24 V (Class 2 supply)",
                                     integration_hours=hrs(h["own"]), pl=f"PL {pl} (maker)", reset="manual",
                                     interlock_check=ilk_metric(oid),
                                     **({"own_inputs": own_inputs_text} if oid == "CTL-SAFE-SC10" else {})),
            status="quote", source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{extra} Cost adds S1's station and stack light (${station:.2f}, parts.csv S1).")
    ok, note = gate_eval(G, "CTL-SAFE-PLC", {"interlocks": {"logic": {"part": "AutomationDirect CLICK PLUS",
                                                                      "kind": "plc", "pl": "b", "manual_reset": True,
                                                                      "response_ms": 20},
                                                            "achieved_pl": "b"}})
    add(option_id="CTL-SAFE-PLC", area="controls",
        description="A standard PLC (CLICK) as the interlock logic in place of a safety relay: not allowed (shown so "
                    "the reason is on record)", vendor="AutomationDirect", part_numbers="C2-03CPU-2", qty=1,
        cost_low_usd=float(reads["click_c203"]["price_usd"]), cost_exp_usd=float(reads["click_c203"]["price_usd"]),
        cost_high_usd=float(reads["click_c203"]["price_usd"]), lead_days_low=3, lead_days_exp=5, lead_days_high=10,
        byu_hours=12, safety_pass=ok, safety_notes=note,
        function_metrics=metrics(circuits_needed=0, peak_current="-", integration_hours="12 h (estimate)"),
        status="quote", source_url=reads["click_c203"]["url"], read_utc=reads["click_c203"]["read_utc"], notes="")
    rd, rk, rt = reads["d4ns_2cf"], reads["d4ds_k1"], reads["ts67l075"]
    devs = [{"part": "Omron D4NS-2CF", "kind": "tongue_direct_opening", "channels": 2, "on": "lid"},
            {"part": "Omron D4NS-2CF", "kind": "tongue_direct_opening", "channels": 2, "on": "beam tube"}]
    ok, note = gate_eval(G, "CTL-ILK-D4NS", {"interlocks": {"devices": devs}})
    add(option_id="CTL-ILK-D4NS", area="controls",
        description="Interlock devices as drawn: 2 x Omron D4NS-2CF direct-opening tongue switches with keys (lid, "
                    "beam tube) + 4 x 67L075 NC bimetal switches (stray-beam backstop)",
        vendor="Digi-Key", part_numbers="2 x D4NS-2CF + 2 x D4DS-K1 + 4 x 67L075", qty=1,
        cost_low_usd=2 * (float(rd["price_usd"]) + float(rk["price_usd"])) + 4 * float(rt["price_usd"]),
        cost_exp_usd=2 * (float(rd["price_usd"]) + float(rk["price_usd"])) + 4 * float(rt["price_usd"]) + 10,
        cost_high_usd=2 * (float(rd["price_usd"]) + float(rk["price_usd"])) + 4 * float(rt["price_usd"]) + 30,
        lead_days_low=3, lead_days_exp=5, lead_days_high=10, byu_hours=3, safety_pass=ok, safety_notes=note,
        function_metrics=metrics(circuits_needed=0, peak_current="-", integration_hours="3 h (2-5, estimate: mount "
                                                                                        "and align)"),
        status="quote", source_url=rd["url"], read_utc=rd["read_utc"],
        notes=f"D4NS-2CF {rd['stock_or_lead']}; D4DS-K1 {rk['stock_or_lead']}; 67L075 {rt['stock_or_lead']}.")
    ri, rkey = reads["ad_inch3"], reads["ad_140180"]
    inch = 2 * (float(ri["price_usd"]) + float(rkey["price_usd"])) + 4 * float(rt["price_usd"])
    devs = [{"part": "IDEM INCH-3-223001", "kind": "tongue_direct_opening", "channels": 2, "on": "lid"},
            {"part": "IDEM INCH-3-223001", "kind": "tongue_direct_opening", "channels": 2, "on": "beam tube"}]
    ok, note = gate_eval(G, "CTL-ILK-INCH", {"interlocks": {"devices": devs}})
    add(option_id="CTL-ILK-INCH", area="controls",
        description="IDEM INCH-3-223001 tongue switches (2 NC with positive opening, 1 NO) with 140180 keys in place "
                    "of the D4NS-2CF, the safety run's cheaper pick (lid, beam tube) + 4 x 67L075 NC bimetal switches",
        vendor="AutomationDirect", part_numbers="2 x INCH-3-223001 + 2 x 140180 + 4 x 67L075", qty=1,
        cost_low_usd=round(inch, 2), cost_exp_usd=round(inch + 10, 2), cost_high_usd=round(inch + 30, 2),
        lead_days_low=3, lead_days_exp=5, lead_days_high=10, byu_hours=3, safety_pass=ok,
        safety_notes=note + "; the bought-chain check models each door as two NC contacts, one per channel, which "
                            "the INCH-3 has, so its result is unchanged",
        function_metrics=metrics(circuits_needed=0, peak_current="-", integration_hours="3 h (2-5, estimate: mount "
                                                                                        "and align, as the D4NS)",
                                 contacts="2 NC force-guided, positive opening at 6 mm / 12 N, + 1 NO (IDEM spec "
                                          "sheet)"),
        status="quote", source_url=ri["url"], read_utc=ri["read_utc"],
        notes=f"INCH-3-223001 {ri['stock_or_lead']} and 140180 {rkey['stock_or_lead']} at AutomationDirect (opened); "
              f"67L075 as CTL-ILK-D4NS. The two NC contacts take the D4NS-2CF's place one for one in the two-channel "
              "wiring, so only part numbers and terminal labels on FT-1's drawings change. Plastic body with a 316 "
              "stainless head; IP67; 2.5 A at 24 VDC.")
    ok, note = gate_eval(G, "CTL-ILK-REED", {"interlocks": {"devices": [
        {"part": "generic reed switch", "kind": "plain_reed", "channels": 1, "on": "lid"},
        {"part": "generic reed switch", "kind": "plain_reed", "channels": 1, "on": "beam tube"}]}})
    add(option_id="CTL-ILK-REED", area="controls",
        description="Plain magnetic reed switches on the lid and beam tube: not allowed (shown so the reason is on "
                    "record)", vendor="-", part_numbers="-", qty=2, cost_low_usd=10, cost_exp_usd=20,
        cost_high_usd=40, lead_days_low=2, lead_days_exp=4, lead_days_high=7, byu_hours=1, safety_pass=ok,
        safety_notes=note, function_metrics=metrics(circuits_needed=0, peak_current="-",
                                                    integration_hours="1 h (estimate)"),
        status="estimate", source_url="", read_utc="", notes="")

    # The output side of the guard function (pl_estimate.py): the YLR's loops have no published rating, so the gate's
    # achieved_pl "d" (its baseline, the designer's estimate) needs IPG's rating or our own output stage.
    ple = pl_estimate.write()
    pl_note = ("the gate takes interlocks.achieved_pl as the designer's estimate and can't see the output stage; "
               "pl_estimate.py: input (the lid switch) PL d, logic PL e, output = the YLR's loops, which no IPG "
               "document found rates, so the function's PL is unknown until this row (out/pl-estimate.md)")
    # A question, not a part: the gate's baseline already takes achieved_pl = "d", so there is nothing to check.
    ok, note = "na", (f"no gate call: a question for IPG, not a change the gate {G.GATE_VERSION} models (its baseline "
                      "already takes achieved_pl d); the function's PL is d only if IPG rates the loops PL d or better")
    add(option_id="CTL-OUT-IPG", area="controls",
        description="Ask IPG in writing, with the order, for the ISO 13849-1 category and PFHD (or PL) of the "
                    "YLR-300-AC's two interlock loops, and whether cutting its mains at each lid opening is "
                    "acceptable", vendor="IPG Photonics (through the order)", part_numbers="-", qty=1,
        cost_low_usd=0, cost_exp_usd=0, cost_high_usd=0, lead_days_low=3, lead_days_exp=10, lead_days_high=30,
        byu_hours=0.5, safety_pass=ok, safety_notes=note + "; " + pl_note,
        function_metrics=metrics(circuits_needed=0, peak_current="0 A",
                                 integration_hours="0.5 h (estimate: the question with the order, and filing the answer)",
                                 function_pl="d if IPG rates the loops PL d or better; unknown otherwise "
                                             "(pl_estimate.py, IFA Table 6.7)"),
        status="estimate", source_url="", read_utc="",
        notes="The lead is IPG's reply time (estimate). If IPG gives no rating, CTL-OUT-2K makes the output side "
              "independent of the laser. Not in the bundles' totals.")
    rk = reads["dk_lc1d09bd"]
    hk = ple["contactor_stage"]["byu_hours"]
    k = float(rk["price_usd"])
    kk = [r for r in ilk if r["laser"] == "2 loops + 2K" and r["relay"] != "no cross-monitoring"]
    kk_pass = [r["relay"] for r in kk if r["passes"]]
    kk_text = (f"with the YLR's two loops: {', '.join(kk_pass)} PASS ({kk[0]['transitions']:,} transitions; "
               f"{kk[0]['single_faults']} single faults, each safe and detected, welded K5, K6 and output 3 "
               f"included); checked only with relays that have a third safety output (out/interlock-bought.txt)")
    assert len(kk_pass) == len(kk) >= 2
    # The gate's baseline already takes achieved_pl = "d"; this row is what makes it true (pl_estimate.py), so it is
    # marked as passing without a call, like the lockouts and the cord.
    ok, note = "yes", (f"no gate call: the gate {G.GATE_VERSION} baseline's own achieved_pl d, which the gate can't "
                       "see the output stage of; this row is what makes it true")
    add(option_id="CTL-OUT-2K", area="controls",
        description="Two contactors in series in the laser's supply, 120 V (or 208 V in plan C): a small box on its "
                    "cord, with an inlet from the laser's circuit and an outlet for the laser; coils on the safety "
                    "relay's third safety output, "
                    "their mirror contacts in series in its feedback loop, so a welded one blocks the next reset",
        vendor="Digi-Key (contactors); box, inlet and outlet estimated", part_numbers="Schneider LC1D09BD (x2)",
        qty=2, cost_low_usd=round(2 * k + 60, 2), cost_exp_usd=round(2 * k + 100, 2),
        cost_high_usd=round(2 * k + 150, 2),
        lead_days_low=3, lead_days_exp=5, lead_days_high=10, byu_hours=hk[1], safety_pass=ok,
        safety_notes=note + "; output stage Category 3, MTTFD high, DC 99 % by readback: the function reaches PL d "
                            "whatever the laser's loops are rated (pl_estimate.py)",
        function_metrics=metrics(circuits_needed=0,
                                 peak_current="8.8 A at 120 V through the contacts, or 5.1 A at 208 V (the "
                                              "laser's own draw; LC1D09: 9 A AC-3); the laser's inrush and the coil "
                                              "current weren't read: check them against the contactor's making "
                                              "capacity and the relay output",
                                 integration_hours=hrs(hk), function_pl="d (pl_estimate.py)",
                                 interlock_check=kk_text,
                                 mttfd_per_contactor_years=ple["outputs"]["YLR loops + two contactors with mirror "
                                                                          "contacts"]["mttfd_per_contactor_years"],
                                 spare_output="the third NO of the LG5925 or the PNOZ s4, or one of the "
                                              "SC10-2roe's six; the G9SE-201 has none spare"),
        status="estimate", source_url=rk["url"], read_utc=rk["read_utc"],
        notes=f"LC1D09BD ${k:.2f} each, {rk['stock_or_lead']} (Digi-Key, opened); TeSys D contactors have N/C "
              "mirror contacts under IEC 60947-4-1 (Schneider FAQ FA136111, opened; check the terminal on the data "
              "sheet). Box, inlet, outlet and cable $60-150, $100 expected (estimate). The laser restarts after "
              "each lid opening, so ask IPG first (CTL-OUT-IPG). With this stage a one-loop laser's PL no longer "
              "rests on its own loop either, but a welded relay output 1 or 2 then goes undetected "
              "(out/interlock-bought.txt), so it needs a proof test. The mirror contacts' feedback wiring needs a "
              "fault exclusion (run inside the box and cabinet): the PNOZ s4, for one, doesn't detect shorts in its "
              "start/feedback loop (Pilz manual 21396-EN-23, p. 10). Not in the bundles' totals.")

    # ---------------- O2 and pressure ----------------
    r2 = reads["ao3000_picclick_400"]
    AO3000_SECOND = (f" A second used unit ({r2['part_number']}, reads.csv ao3000_picclick_400) was listed at "
                     f"${float(r2['price_usd']):.2f} + ${float(r2['shipping_usd']):.2f} at {r2['read_utc'][11:]}: "
                     "it powers on but wasn't tested further, has 14-day returns, and its supply voltage isn't "
                     "stated.")
    o2 = [("CTL-O2-TRACE-AO3000-USED", "ao3000_picclick_650", "Alpha Omega Series 3000 trace O2 analyzer, used (eBay): "
           "parts.csv G5", True, (5, 8, 14)),
          ("CTL-O2-TRACE-DELTAF-USED", "deltaf_used", "Delta F FA31110A trace O2 analyzer, used, as-is", True,
           (5, 8, 14)),
          ("CTL-O2-TRACE-AO3000-NEW", "ao3000_new", "Alpha Omega Series 3000 trace O2 analyzer, new", True,
           (14, 28, 56)),
          ("CTL-O2-TRACE-PUREAIRE", "pureaire_99097", "PureAire trace O2 analyzer 0-1000 ppm (KF25), new", True,
           (7, 14, 28)),
          ("CTL-O2-PCT-LUMINOX", "luminox_f", "SST LuminOx LOX-O2-F 0-25 % O2 sensor alone (no ppm analyzer)", False,
           (3, 7, 14))]
    for oid, key, desc, trace, lead in o2:
        r = reads[key]
        ok, note = gate_eval(G, oid, {"gas": {"chamber_o2_trace": trace}})
        p = float(r["price_usd"]) + (float(r["shipping_usd"]) if r["shipping_usd"] else 0)
        add(option_id=oid, area="controls", description=desc, vendor=r["vendor"], part_numbers=r["part_number"],
            qty=1, cost_low_usd=p, cost_exp_usd=p + (130 if "used" in oid.lower() else 0),
            cost_high_usd=p + (400 if "used" in oid.lower() else 300), lead_days_low=lead[0], lead_days_exp=lead[1],
            lead_days_high=lead[2], byu_hours=3, safety_pass=ok, safety_notes=note,
            function_metrics=metrics(circuits_needed=0, peak_current="<1 A (estimate)",
                                     integration_hours="3 h (2-6, estimate: plumb the sample line, wire 4-20 mA, "
                                                       "check against air and argon)",
                                     range=("ppm (trace)" if trace else "0-25 % only")),
            status="quote", source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{r['how']}; {r['stock_or_lead']}. Used units: the high cost adds a new sensor cell (estimate)."
                  + (AO3000_SECOND if oid == "CTL-O2-TRACE-AO3000-USED" else ""))
    for oid, key, desc in (("CTL-O2-ROOM-OX6", "ox6_jmac", "Macurco OX-6 fixed room O2 monitor (relays + 4-20 mA), "
                                                           "with its relay closing the argon supply valve"),
                           ("CTL-O2-ROOM-KGD6", "kgd6_o2", "Kele KGD-6-O2 0-25 % O2 transmitter (4-20 mA)")):
        r = reads[key]
        relay = key == "ox6_jmac"
        ok, note = gate_eval(G, oid, {"room": {"o2_monitor": {"fixed": True, "alarm_pct": 19.5, "sensors": 1,
                                                              "entry_alarm": True, "relay_to_supply": relay,
                                                              "part": r["part_number"]}}})
        add(option_id=oid, area="controls", description=desc, vendor=r["vendor"], part_numbers=r["part_number"],
            qty=1, cost_low_usd=float(r["price_usd"]), cost_exp_usd=float(r["price_usd"]) + 40,
            cost_high_usd=float(r["price_usd"]) + 180, lead_days_low=4, lead_days_exp=7, lead_days_high=14,
            byu_hours=2, safety_pass=ok, safety_notes=note + ("" if relay else " (no relay: the supply valve then "
                                                                               "needs the I/O node's output)"),
            function_metrics=metrics(circuits_needed=0, peak_current="<0.2 A at 24 V",
                                     integration_hours="2 h (1-4, estimate)"),
            status="quote", source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{r['how']}; {r['stock_or_lead']}; lead an estimate.")
    for oid, key, desc in (("CTL-P-DWYER616KD", "dwyer_616kd_a02", "Dwyer 616KD-A-02 differential pressure "
                                                                   "transmitter 0-3 in. w.c. (4-20 mA) for the box"),
                           ("CTL-P-SETRA264", "setra264", "Setra 264 0-10 in. w.c. (4-20 mA)"),
                           ("CTL-P-SDP810", "sdp810", "Sensirion SDP810-500Pa (I2C) on the Pi")):
        r = reads[key]
        add(option_id=oid, area="controls", description=desc, vendor=r["vendor"], part_numbers=r["part_number"],
            qty=1, cost_low_usd=float(r["price_usd"]), cost_exp_usd=float(r["price_usd"]) + 15,
            cost_high_usd=float(r["price_usd"]) + 60, lead_days_low=3, lead_days_exp=6, lead_days_high=14,
            byu_hours=1.5 if "SDP" not in oid else 3, safety_pass="na",
            safety_notes="the gate's GAS-05 relies on the rated relief, not on this sensor",
            function_metrics=metrics(circuits_needed=0, peak_current="<0.05 A at 24 V",
                                     integration_hours="1.5 h (estimate)" if "SDP" not in oid else
                                     "3 h (estimate: I2C driver, tubing)"),
            status="quote", source_url=r["url"], read_utc=r["read_utc"],
            notes=f"{r['how']}; {r['stock_or_lead']}; lead an estimate.")

    # ---------------- panels and harnesses ----------------
    harness = (2 * float(reads["db25_lcom"]["price_usd"]) + 4 * float(reads["m12_murr"]["price_usd"]) + 45,
               2 * float(reads["db25_dk"]["price_usd"]) + 4 * float(reads["m12_phoenix"]["price_usd"]) + 50,
               2 * float(reads["db25_dk"]["price_usd"]) + 4 * float(reads["m12_phoenix"]["price_usd"]) + 60 + 60)
    for oid, hk, desc, cost, lead, status, vend, src, note_extra in (
            ("CTL-PANEL-DIY", "panel_diy", "Control cabinet built at BYU as drawn (parts.csv C6: Saginaw 24 x 24 x 8 "
             "in., back panel, rails, duct, Q1-Q4, glands, stand), to UL 508A practice", (1000, 1250, 1500),
             (3, 6, 12), "quote", "AutomationDirect (Saginaw) + Digi-Key + McMaster",
             reads["sce24el2408lp_ad"]["url"], "parts.csv C6 price range. Lead: AutomationDirect's Saginaw "
             f"SCE-24EL2408LP ${reads['sce24el2408lp_ad']['price_usd']} ({reads['sce24el2408lp_ad']['stock_or_lead']}) "
             f"and SCE-24P24 subpanel ${reads['sce24p24_ad']['price_usd']} ({reads['sce24p24_ad']['stock_or_lead']}), "
             "read today; transit to Provo 2-5 days and the rails, duct, terminals and breakers from stock are "
             "estimates. The back panel can be wired on the bench before the box arrives"),
            ("CTL-PANEL-PREMADE", "panel_diy_premade", "As drawn, with bought made-up cables (2 molded DB25, 4 M12 "
             "cordsets, a molded mains cord) in place of 6 of the 14 field cables",
             (1000 + harness[0], 1250 + harness[1], 1500 + harness[2]), (3, 6, 12), "quote",
             "as C6 + Digi-Key (L-com) + Phoenix Contact / Murrelektronik", reads["db25_dk"]["url"],
             f"C6 $1,000-1,500 (parts.csv) + harnesses ${harness[0]:.0f}-{harness[2]:.0f}: DB25 10 ft "
             f"${reads['db25_dk']['price_usd']} (Digi-Key, {reads['db25_dk']['stock_or_lead']}) or "
             f"${reads['db25_lcom']['price_usd']} (L-com, backorder); M12 5-pin 5 m ${reads['m12_murr']['price_usd']}-"
             f"{reads['m12_phoenix']['price_usd']} (search results); 5-20P cord set about $45-60 (search results)"),
            ("CTL-PANEL-SHOP", "panel_shop", "Cabinet built, labeled and tested by a UL 508A panel shop to BYU's "
             "drawings (no catalog UL 508A panel for this machine exists: panel shops quote per job)",
             (4000, 6500, 10000), (21, 32, 45), "estimate", "a UL 508A panel shop (none contacted)", "",
             "Estimate: no quote requested (the rules forbid it); 3-6 weeks typical")):
        h = hours.option_hours(hk)
        cp = "UL508A_listed" if hk == "panel_shop" else "UL508A_practice"
        ok, note = gate_eval(G, oid, {"electrical": {"control_panel": cp}}, areas=("electrical",))
        other = [round(h["design_total"][i] - hours.design_hours()["total"][i] - (h["own"][i] -
                       hours.design_hours()["per_subsystem"]["panel"][i]), 1) for i in range(3)]
        panel_only = hours.design_hours(panel=hk)["per_subsystem"]["panel"]
        add(option_id=oid, area="controls", description=desc, vendor=vend, part_numbers="-", qty=1,
            cost_low_usd=cost[0], cost_exp_usd=cost[1], cost_high_usd=cost[2], lead_days_low=lead[0],
            lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=panel_only[1], safety_pass=ok, safety_notes=note,
            function_metrics=metrics(circuits_needed=1, peak_current="see EL-CIRC-*",
                                     integration_hours=hrs(panel_only),
                                     hours_change_in_other_subsystems=f"{round(h['design_total'][1] - hours.design_hours()['total'][1] - (panel_only[1] - hours.design_hours()['per_subsystem']['panel'][1]), 1)} h "
                                                                      "(expected; negative = saved in the I/O, safety, "
                                                                      "heater, laser and scan rows)",
                                     design_total_hours=hrs(h["design_total"])),
            status=status, source_url=src,
            read_utc="2026-12-12T07:00Z" if hk == "panel_shop" else reads["sce24el2408lp_ad"]["read_utc"],
            notes=f"{note_extra}. Hours: {HOURS_URL}.")

    # ---------------- software: ftctl for each laser and scan card ----------------
    # Laser rows carry the laser's whole interface (hours.py's laser subsystem: wiring, checkout and software; no other
    # row counts it: EL-LASER-* has only the plug-in). Scan-card software is already inside CTL-SCAN-*'s hours, so the
    # CTL-SW scan rows show it with byu_hours 0, so it is not counted twice. Each laser's
    # interface facts come from fast-track/control/ftctl/lasers.py; the YLR-AC driver and its simulated unit are
    # fast-track/control/ftctl/hw/ylr_ac.py with tests/test_ylr_ac.py (114 ftctl tests pass, 16 of them new).
    ctl = HERE.parents[1] / "fast-track" / "control"
    sys.path.insert(0, str(ctl))
    from ftctl import lasers as FL  # noqa: E402
    blob = f"{REPO_URL}/fast-track/control/ftctl"
    sw_lasers = (
        ("CTL-SW-YLR-300-AC", "ylr-300-ac", "laser_ylr_ac", "simulation", f"{blob}/hw/ylr_ac.py",
         "Driver written and tested against its simulated unit (RS-232 and TCP). `python -m ftctl simulate --laser "
         "ylr-300-ac` runs the as-drawn program: its highest power, 255 W, is 85 % of 300 W."),
        ("CTL-SW-YLR-200-AC", "ylr-200-ac", "laser_ylr_ac", "simulation", f"{blob}/hw/ylr_ac.py",
         "Same driver. `simulate --laser ylr-200-ac` refuses the as-drawn program (it needs 255 W), so a 200 W unit "
         "needs the process run's lower-power parameter set first."),
        ("CTL-SW-YLR-500-AC", "ylr-500-ac", "laser_ylr_ac", "simulation", f"{blob}/hw/ylr_ac.py",
         "Same driver; 208/240 V only (IPG data sheet 2/26)."),
        ("CTL-SW-YLR-400-SM-EOS", "ylr-400-sm-eos", "laser_ylr_sm_eos", "simulation", f"{blob}/hw/ipg.py",
         "ftctl's existing IpgYlr backend (the unit bought before Dec 11); the YLR-AC driver's checks apply."),
        ("CTL-SW-YLM-AC", "ylm-ac", "laser_ylm", "estimate", f"{blob}/lasers.py",
         "No backend yet; IPG's YLM interface manual was not read."),
        ("CTL-SW-SPI-QUBE-AC", "spi-qube-ac", "laser_spi", "estimate", f"{blob}/lasers.py",
         "No backend yet; SPI's interface manual was not read."),
        ("CTL-SW-JPT-CW", "jpt-cw", "laser_analog_only", "estimate", f"{blob}/lasers.py",
         "Analog-only lasers need no serial driver, but the supervisor loses the laser's status bits; the I/O node "
         "reads its alarm pin instead."),
        ("CTL-SW-RAYCUS-C", "raycus-c", "laser_analog_only", "estimate", f"{blob}/lasers.py", "As JPT."))
    pb_laser = {x["id"]: x for x in pb["lasers"]}
    pb_id = {"ylr-300-ac": "L1v1", "ylr-200-ac": "L1v3", "ylr-500-ac": "L1e", "ylr-400-sm-eos": "L1",
             "ylm-ac": "L1v6", "spi-qube-ac": "L1v4", "jpt-cw": "L1v8", "raycus-c": "L1v9"}

    def laser_current(lid):
        x = pb_laser[pb_id[lid]]
        if x["A_120"] is not None:
            return f"{x['A_120']} A at 120 V ({x['laser']}; EL-LASER-{x['id']}, power-budget.md)"
        return f"{x['A_208']} A at 208 V ({x['laser']}; EL-LASER-{x['id']}, power-budget.md)"

    for oid, lid, hk, status, url, extra in sw_lasers:
        o = FL.OPTIONS[lid]
        oh = hours.option_hours(hk)
        sh, own = oh["software"], oh["own"]
        one_loop = o["interlock"].startswith("1 loop")
        add(option_id=oid, area="controls",
            description=f"Laser interface for the {o['name']}: ftctl backend ({o['backend']}) and its wiring",
            vendor="BYU (ftctl, this repo)",
            part_numbers=f"ftctl.lasers preset '{lid}'", qty=1, cost_low_usd=0, cost_exp_usd=0, cost_high_usd=0,
            lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=own[1], safety_pass="na",
            safety_notes=("Software only requests emission: the hardware chain (CTL-SAFE-*) opens the laser's "
                          "interlock. " + ("A one-loop laser needs K5 with feedback on the relay's second output "
                                           "(interlock_bought.py: safe on any single fault, but a welded first output "
                                           "goes undetected without a proof test)." if one_loop else
                                           "Two interlock loops, as the bought chain check assumes (confirm on the "
                                           "unit).")),
            function_metrics=metrics(circuits_needed=0, peak_current=laser_current(lid),
                                     integration_hours=hrs(own), software_hours=hrs(sh), backend=o["backend"],
                                     power_path=o["power_path"],
                                     interlock=o["interlock"], supply=o["supply"],
                                     p_max_W=FL.preset(lid).p_max_W),
            status=status, source_url=url, read_utc="2026-12-12T07:34Z",
            notes=f"{extra} Software work: {o['work']}. byu_hours is the laser's whole interface (wiring, checkout "
                  f"and software; hours.py's laser subsystem), all estimates ({HOURS_URL}).")
    sw_scan = (
        ("CTL-SW-RTC4", "scan_rtc4", "simulation", f"{blob}/hw/rtc4.py",
         "ftctl/hw/rtc4.py exists, checked against SCANLAB's RTC4expl.h; on arrival: the card's DLL and firmware "
         "versions, the correction file, and a guide-laser square on the target"),
        ("CTL-SW-RTC5", "scan_rtc5_conv", "simulation", f"{blob}/hw/rtc5.py",
         "ftctl/hw/rtc5.py exists; the XY2-100 converter needs no software"),
        ("CTL-SW-OPAL", "scan_opal", "estimate", "",
         "Open XY2-100 controller: Teensy firmware (pre-alpha upstream), a host protocol and a new ftctl backend, and "
         "timing checks against the 10 us XY2-100 frame; no laser-timing features like the RTC's (delays, sky "
         "writing)"),
        ("CTL-SW-JCZ", "scan_jcz", "estimate", "",
         "BJJCZ-type marking card: a new backend from the open galvo-plotter work, and its laser outputs mapped to a "
         "CW laser's analog power and gate"))
    for oid, hk, status, url, need in sw_scan:
        sh = hours.option_hours(hk)["software"]
        add(option_id=oid, area="controls", description=f"ftctl software for the scan card ({oid[7:]})",
            vendor="BYU (ftctl, this repo)", part_numbers="-", qty=1, cost_low_usd=0, cost_exp_usd=0,
            cost_high_usd=0, lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=0, safety_pass="na",
            safety_notes="The scan card never closes the laser's interlock; the hardware chain does (CTL-SAFE-*).",
            function_metrics=metrics(circuits_needed=0, peak_current="0 A (software; the card is in the PC)",
                                     integration_hours="0 h here: counted in the matching CTL-SCAN-* row",
                                     software_hours=hrs(sh), counted_in="the matching CTL-SCAN-* row's byu_hours",
                                     backend=need.split(";")[0]),
            status=status, source_url=url, read_utc="2026-12-12T07:34Z",
            notes=f"{need}. byu_hours is 0 here because the matching CTL-SCAN-* row's hours already include this "
                  f"software (estimates, {HOURS_URL}).")

    # ---------------- stage software for the bed run's stage options (its BR-Z-* and BR-RS-* rows) ----------------
    bed_rows = ("https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/pareto-bed-recoater-20261212/"
                "desktop-lpbf/pareto/bed-recoater/options.csv")
    sw_stage = (
        ("CTL-SW-STAGE-ZABER", "Zaber X-VSR20A/-E01 piston and X-LSM100B/150B recoater (BR-Z-VSR20*, BR-RS-LSM*)",
         (0.0, 0.0, 0.5), "simulation", f"{blob}/hw/zaber.py", "0 A extra (the PS14S-48V37 is in circuit B already)",
         "ftctl/hw/zaber.py drives both through zaber-motion (ASCII, 115,200 8N1, one daisy chain) and has a "
         "simulated axis. The X-VSR40A (BR-Z-VSR40) needs its name and speed added to DEVICES and SPEC (0.5 h)."),
        ("CTL-SW-STAGE-KDC101", "Thorlabs KMTS50E/M piston: MTS50/M-Z8 with its KDC101 K-Cube DC servo controller "
         "(BR-Z-MTS50)", (4.0, 8.0, 16.0), "estimate", "https://www.thorlabs.com/thorproduct.cfm?partnumber=KDC101",
         "about 1 A more in circuit B: the K-Cube's 15 V wall supply (KPS201, 15 V 2.66 A; input current not read)",
         "A new ftctl Axis over Thorlabs' APT protocol on the KDC101's USB port (home, absolute moves, position, "
         "status and limit bits), with a simulated unit and tests. The hours include 1 h with Kinesis to set the "
         "stage's parameters. The KDC101 drives 15 V/2.5 W brushed motors with encoder feedback, so a stall is seen. Its "
         "wall supply needs an outlet in the cabinet. The low end assumes an existing implementation of the "
         "protocol: thorlabs-apt-device 0.3.8 on PyPI (GPLv3+, which matters if ftctl is shared with it; read "
         "2026-12-12 08:29Z, https://pypi.org/project/thorlabs-apt-device/) or Thorlabs' Kinesis on Windows."),
        ("CTL-SW-STAGE-LX", "MISUMI LX ball-screw actuator(s) with an Oriental Motor class stepper and driver "
         "(BR-Z-LX, BR-RS-LX)", (6.0, 12.0, 24.0), "estimate", bed_rows,
         "-2.5 A if both stages are LX (no Zaber PS14S) plus the stepper supply's rating (not chosen; estimate "
         "about 1.7 A for a 150 W 48 V PFC supply)",
         "A new ftctl Axis for the chosen driver: Modbus RTU on RS-485 for a driver with a built-in controller, or "
         "step and direction from the I/O node. A simulated unit and tests; two LX axes share the class (+2 h). "
         "The bed run's 14 h a stage covers its wiring, limit switches, homing and the driver's own setup, so this "
         "row is ftctl's side only. No encoder unless one is added, so a stall under the seal's drag is not seen."),
    )
    for oid, desc, h3, status, url, amps, need in sw_stage:
        add(option_id=oid, area="controls", description=f"ftctl software for {desc}",
            vendor="BYU (ftctl, this repo)", part_numbers="-", qty=1, cost_low_usd=0, cost_exp_usd=0,
            cost_high_usd=0, lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=h3[1], safety_pass="na",
            safety_notes="Stages are not in the laser's interlock chain; the hardware chain (CTL-SAFE-*) is.",
            function_metrics=metrics(circuits_needed=0, peak_current=amps,
                                     integration_hours=hrs(h3) if h3[1] else "0 h (exists)",
                                     software_hours=hrs(h3) if h3[1] else "0 h (exists)",
                                     stage_rows_in_bed_run=desc[desc.rfind("(") + 1:-1]),
            status=status, source_url=url, read_utc="2026-12-12T08:12Z",
            notes=f"{need} Hours are estimates; the stage's cost, lead and mounting hours are in the bed run's rows "
                  f"({bed_rows}).")

    # estimates with nothing read behind them carry the time the estimate was made
    for r in rows:
        if not r["read_utc"]:
            r["read_utc"] = "2026-12-12T07:00Z"
            r["notes"] = (r["notes"] + " " if r["notes"] else "") + "Estimate: nothing was read for this row."

    # ---------------- parts the safety run's options.csv also prices: count them once ----------------
    station = "SAF-INTERLOCK-STATION (the station and stack light in this row's cost)"
    overlap = {"CTL-SAFE-G9SE": f"SAF-RELAY-G9SE + {station}", "CTL-SAFE-PNOZS4": station,
               "CTL-SAFE-LG5924": f"{station}; its relay is an alternative to SAF-RELAY-DOLD (see CTL-SAFE-LG5925)",
               "CTL-SAFE-LG5925": f"SAF-RELAY-DOLD + {station}",
               "CTL-ILK-INCH": "SAF-SW-INCH (the 67L075 bimetal switches are only here)",
               "CTL-SAFE-SC10": f"SAF-CTRL-SC10 + {station}", "CTL-SAFE-XS26": station,
               "CTL-ILK-D4NS": "SAF-SW-D4NS (the 67L075 bimetal switches are only here)",
               "CTL-O2-ROOM-OX6": "SAF-O2-ROOM", "CTL-O2-TRACE-AO3000-USED": "SAF-O2-TRACE (the same eBay unit)",
               "CTL-O2-TRACE-PUREAIRE": "SAF-O2-TRACE-PUREAIRE"}
    for oid in ("EL-CIRC-A-PC", "EL-CIRC-A", "EL-CIRC-B", "EL-CIRC-C2", "EL-CIRC-D"):
        overlap[oid] = "SAF-CIRCUIT-NEW (the cost of a new circuit)"
    for r in rows:
        if r["option_id"] in overlap:
            fm = json.loads(r["function_metrics"] or "{}")
            fm["same_parts_as_safety_run"] = overlap[r["option_id"]]
            r["function_metrics"] = metrics(**fm)
            r["notes"] = (r["notes"] + " " if r["notes"] else "") + (
                f"The safety run's options.csv (claude/pareto-safety-20261212) also prices "
                f"{overlap[r['option_id']]}: count these parts once.")

    # ---------------- the laser's label: IPG publishes no input current for the YLR-300-AC ----------------
    # 8.8 A is 1,000 W of AC input (GoPhotonics) at a power factor of 0.95. If its label (the nameplate a strict reading
    # uses) shows more than 16 - 3.0 (the Dell's 3 A) - 1.5 (a common 24 in. monitor) = 11.5 A, the PC and monitor leave the
    # laser's circuit.
    label_note = ("The laser's 8.8 A is its 1,000 W AC input (GoPhotonics) at power factor 0.95: IPG's data sheet gives "
                  f"no input current. If the unit's label shows more than {16 - PC_A - MONITOR_A:.1f} A, put the PC and "
                  "monitor on the counter "
                  "circuit 1PA-20 (a PC alone leaks under GFCI's 5 mA trip) and leave the laser alone on its circuit. "
                  f"A lab or retail PC in place of the Dell (3 A) must show at most {16 - 8.8 - MONITOR_A:.1f} A at 115 V "
                  f"here (16 - 8.8 - {MONITOR_A}). Beside the right-sized cabinet it would have to show at most "
                  f"{16 - cab_right_sdr - MONITOR_A:.1f} A (16 - {cab_right_sdr:.1f} - {MONITOR_A}), which "
                  "no tower does: EL-CIRC-C-PCWITHCABINET.")
    for r in rows:
        if r["option_id"] in ("EL-CIRC-A-PC", "EL-CIRC-B", "EL-CIRC-BORROW", "EL-CIRC-D"):
            fm = json.loads(r["function_metrics"] or "{}")
            fm["laser_label_limit_A"] = f"{16 - PC_A - MONITOR_A:.1f} A with the PC and monitor on the same circuit"
            r["function_metrics"] = metrics(**fm)
            r["notes"] = (r["notes"] + " " if r["notes"] else "") + label_note

    rs = reads["scanlab_rtc4_sw"]
    win_note = (f"SCANLAB's current RTC4 package ({rs['read_utc'][:10]} read; release 2023-11-02, DLL 460) lists drivers "
                "for 32- and 64-bit Windows 10 / 8 / 7 / Vista / XP and 2000, not Windows 11. A new PC comes with "
                "Windows 11, whose Memory Integrity (on by default on new PCs) can block an older kernel driver. Install "
                "the RTC4 driver on the PC before relying on it; if Windows 11 refuses it, turn Memory Integrity off "
                "for this offline controller (BYU IT's call) or use a Windows 10 PC.")
    for r in rows:
        if r["option_id"].startswith(("CTL-PC-", "CTL-SCAN-RTC4")):
            fm = json.loads(r["function_metrics"] or "{}")
            fm["rtc4_windows"] = "drivers listed for Windows 10/8/7 (64-bit), not 11 (SCANLAB package 2023-11-02)"
            r["function_metrics"] = metrics(**fm)
            r["notes"] = (r["notes"] + " " if r["notes"] else "") + win_note

    cord_note = ("At 208 V the laser also needs a cord set from its inlet to a NEMA 6-20P (the US 120 V cord won't "
                 "fit a 6-20R; estimate $20-40), and the receptacle marked as the laser's disconnect.")
    for r in rows:
        if r["option_id"] in ("EL-CIRC-C", "EL-CIRC-C2"):
            r["notes"] = (r["notes"] + " " if r["notes"] else "") + cord_note

    # ---------------- the schedule check (schedule.py -> out/controls-schedule.json, from the last run) ----------
    sched_file = OUT / "controls-schedule.json"
    if sched_file.exists():
        res = json.loads(sched_file.read_text())["results"]
        bundle_of = {"CTL-PANEL-DIY": "as drawn, lab spare PC, borrowed circuits",
                     "CTL-PANEL-PREMADE": "premade cables, lab PC, borrowed circuits",
                     "CTL-PANEL-SHOP": "UL 508A panel shop, lab PC, borrowed circuits",
                     "CTL-IO-CLICK": "CLICK I/O, lab PC, borrowed circuits",
                     "CTL-PC-QCT1250": "as drawn, base Dell PC",
                     "CTL-PC-QCT1250-FAST": "as drawn, the 5-day Dell",
                     "CTL-PC-LAB": "as drawn, lab spare PC, borrowed circuits",
                     "EL-CIRC-BORROW": "as drawn, lab spare PC, borrowed circuits",
                     "EL-CIRC-C": "as drawn, lab PC, 1PA-3,5 at 208 V (no new circuit)"}
        for r in rows:
            b = bundle_of.get(r["option_id"])
            if b and b in res:
                x = res[b]["exp/2p"]
                fm = json.loads(r["function_metrics"] or "{}")
                fm["schedule_check"] = (f"bundle '{b}' (expected, 2 people): cabinet ready {x['cabinet_rest_ready']}; "
                                        f"first coupons {x['first_coupons_with_controls']} (parts limit) or "
                                        f"{x['first_coupons_same_crew']} (same crew), against the flat schedule's "
                                        f"{x['first_coupons_schedule']} (out/controls-schedule.md)")
                r["function_metrics"] = metrics(**fm)
    return rows


def main():
    G, gate_src = load_gate()
    pb = power_budget.main() if not (OUT / "power-budget.json").exists() else json.loads(
        (OUT / "power-budget.json").read_text())
    reads = load_reads()
    rows = build(G, gate_src, pb, reads)
    with open(HERE / "options.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    OUT.mkdir(exist_ok=True)
    (OUT / "gate-results.json").write_text(json.dumps(dict(gate_source=gate_src, gate_version=G.GATE_VERSION,
                                                           results=GATE_LOG), indent=1))
    n_fail = sum(1 for r in rows if r["safety_pass"] == "no")
    n_gate = sum(1 for r in rows
                 if r["safety_pass"] == "no" and r["safety_notes"].startswith(f"gate {G.GATE_VERSION}: FAIL"))
    print(f"{len(rows)} rows -> options.csv; gate {G.GATE_VERSION} from {gate_src}; {n_fail} marked as failing, "
          f"{n_gate} of them by the gate")
    return rows


if __name__ == "__main__":
    main()
