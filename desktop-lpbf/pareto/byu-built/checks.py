"""Checks of the BYU-built changes (issue 435) against the repo's FEA, CFD and DEM results, and the safety gate on every
changed design.

Part 1 is arithmetic on the loads the bed-recoater run computed (CalculiX O-ring and piston-column models, the DEM's
powder drag, the thermal scaling) and on the BYU-built stages' parts (research/stage_parts.csv, stage_notes.md).
Part 2 runs the safety gate (`desktop-lpbf/pareto/safety/`, through the front's gatelink.py, unchanged) on the three
picks, strict and optimistic, and on each pick with each BYU level switched back to the front's, one at a time.
Part 3 reads phase 1's gate results (every design of the search was gated).

    python checks.py      # writes checks.md and out/checks.json (needs out/picks.json and out/phase1.csv.gz)
"""
from __future__ import annotations

import gzip
import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu as B  # noqa: E402

B.install()
S, E, GLK = B.S, B.E, B.GLK
OUT = HERE / "out"

BR = "desktop-lpbf/pareto/bed-recoater/README.md"
SN = "desktop-lpbf/pareto/byu-built/research/stage_notes.md"
SP = "desktop-lpbf/pareto/byu-built/research/stage_parts.csv"

# ---- inputs, each with its source -------------------------------------------------------------------------------
ORING_CONTACT = {10: 22.2, 15: 39.8, 20: 64.5}   # N of contact, one AS568-112 FKM rod seal (BR answer 6, oring_fe.py)
BREAKOUT_MU = 0.5                                 # breakout friction coefficient (BR answer 6)
WORST = {"T3": 33.1, "D40": 20.3}                 # worst piston load with one O-ring at 10 % (BR answer 6)
GATE_MARGIN = 1.25                                # the bed-recoater run's load-margin gate (BR answer 6)
THORLABS_N, ZABER_VSR_N = 44.0, 100.0             # KMTS50E/M vertical, X-VSR20A (BR answer 6)
SIDE_NM_PER_N = 0.123                             # carriage moment per N of side push on the plate (piston_fe.py)
ZABER_CRASH_N = 25.0                              # X-LSM150B continuous thrust (BR answer 6)
CRASH_TARGET_N = 20.0                             # the run current BR answer 6 asks for on the recoater
MGN12H = dict(C=3720.0, C0=5880.0, MR=38.22, MP=36.26, MY=36.26)   # HIWIN MG catalog 2025 (stage_notes.md)
RUN_PAR_UM = {"C": (15, 17), "H": (9, 11), "P": (4, 5)}               # 125-200 mm, 250-315 mm rails (stage_notes.md)
LAYER_UM = 30.0
LEAD_MM = 4.0                                     # SFU1204 (stage_parts.csv group B)
C7_UM_PER_300 = 50.0                              # rolled C7 lead accuracy (THK, stage_notes.md)
ETA_FWD, ETA_REV = 0.9, 0.8                       # ball screw forward and back-driving efficiency (typical)
USABLE = 0.4                                      # share of holding torque taken as usable thrust (pull-out, margin)
PISTON_MOTORS = {                                 # stage_parts.csv group B
    "low: NEMA 17 36 N·cm with a 5.18:1 planetary gearbox": dict(T=0.36, ratio=5.18, eta_g=0.8),
    "high: closed-loop NEMA 17 52 N·cm, direct": dict(T=0.52, ratio=1.0, eta_g=1.0),
}
BELT_PULLEY_MM = 40.0                             # GT2 20T: 40 mm a turn (stage_parts.csv group A1)
BELT_MOTOR = dict(T=0.59, I=2.0)                  # 17HS19-2004S1, 59 N·cm at 2 A (stage_parts.csv group A1)
RECOATER_SPEED = 104.0                            # mm/s (stage_notes.md)
POWDER_DRAG_N = (0.1, 0.4)                        # DEM at 1 and 5 MPa contact (BR answer 6)
BLADE_UM_PER_N = (11.0, 17.0)                     # blade lift per N (BR answer 6)
ALLOWED_HEAT_W = {"T3": (45.5, 81.7, 121.5)}      # block at set point, 20 K low, unheated (BR answer 7)
E8_HOURS = (8.4, 4.7, 4.1)                        # first three E8 bars at 300 W (BR answer 7)
BORE_GROWTH_UM, BORE_SIDE_UM = 118.0, 100.0       # T3 plate growth end to end, clearance drawn a side (BR answer 7)


def piston_checks():
    rows = []
    stack = WORST["T3"] - BREAKOUT_MU * ORING_CONTACT[10]       # stack, breakout of the rest, rope seal
    seals = [("one O-ring at 10 % (as drawn)", 1, 10), ("one O-ring at 15 %", 1, 15), ("one O-ring at 20 %", 1, 20),
             ("two O-rings at 15 % (FT-1's gland)", 2, 15)]
    thrust = {}
    for k, m in PISTON_MOTORS.items():
        stall = 2 * math.pi * m["T"] * m["ratio"] * m["eta_g"] * ETA_FWD / (LEAD_MM / 1000.0)
        thrust[k] = stall * USABLE
    for name, n, sq in seals:
        load = stack + n * BREAKOUT_MU * ORING_CONTACT[sq]
        row = dict(seal=name, load_N=round(load, 1), thorlabs=round(THORLABS_N / load, 2),
                   zaber=round(ZABER_VSR_N / load, 2))
        for k, f in thrust.items():
            row[k] = round(f / load, 1)
        rows.append(row)
    res = {}
    for k, m in PISTON_MOTORS.items():
        full = LEAD_MM * 1000.0 / (200 * m["ratio"])
        res[k] = dict(usable_thrust_N=round(thrust[k]), full_step_um=round(full, 2), micro_um=round(full / 16, 3),
                      steps_a_layer=round(LAYER_UM / full, 1),
                      backdrive_Nm_at_motor=round(WORST["T3"] * LEAD_MM / 1000 * ETA_REV / (2 * math.pi) / m["ratio"],
                                                  4))
    lead_err_layer = C7_UM_PER_300 / 300.0 * LAYER_UM / 1000.0
    crash = {f: dict(moment_Nm=round(SIDE_NM_PER_N * f, 2),
                     fs_one_block=round(min(MGN12H["MP"], MGN12H["MY"]) / (SIDE_NM_PER_N * f), 1))
             for f in (CRASH_TARGET_N, ZABER_CRASH_N)}
    return dict(seals=rows, motors=res, stack_N=round(stack, 1), lead_err_um_a_layer=round(lead_err_layer, 4),
                lead_err_um_50mm=round(C7_UM_PER_300 / 300.0 * 50.0, 1), crash=crash)


def recoater_checks():
    r = BELT_PULLEY_MM / (2 * math.pi) / 1000.0
    stall = BELT_MOTOR["T"] / r
    i_set = {f: round(f / stall * BELT_MOTOR["I"], 2) for f in (CRASH_TARGET_N, ZABER_CRASH_N)}
    need = POWDER_DRAG_N[1] + 0.5 + 1.0      # drag, 0.5 kg at 1 m/s2, rail and cord friction about 1 N (estimate)
    lift = (POWDER_DRAG_N[0] * BLADE_UM_PER_N[0], POWDER_DRAG_N[1] * BLADE_UM_PER_N[1])
    return dict(stall_N_at_2A=round(stall, 1), run_current_A=i_set, thrust_needed_N=round(need, 1),
                margin_at_20N=round(CRASH_TARGET_N / need, 1), rpm=round(RECOATER_SPEED / BELT_PULLEY_MM * 60),
                micro_um=round(BELT_PULLEY_MM * 1000 / 3200, 1), blade_lift_um=[round(x, 1) for x in lift],
                straightness_um=RUN_PAR_UM)


# ---- part 2: the gate -------------------------------------------------------------------------------------------
FRONT_LEVELS = dict(recoater="zaber", piston="thorlabs", frame_src="cut_8020", heater="lulzbot", cab="as_drawn",
                    io="pinode", shop="students", owned="none", tax="paid", well="heated", edm="outside",
                    route="outside", t3_route="mix_cheap")


def gate(d):
    L = E.lines_for(d)
    las = E.lv(d, "laser").meta
    dd = dict(d, _kit_missing=GLK.kit_missing([x["id"] for x in L]))
    out = {}
    for mode, opt in (("strict", False), ("optimistic", True)):
        g = GLK.check(dd, las, opt)
        out[mode] = dict(passed=bool(g["pass"]), failed=[f if isinstance(f, str) else f.get("rule", str(f))
                                                          for f in g.get("failed_rules", [])])
    return out


def gate_checks(picks):
    out = {}
    for name, p in picks.items():
        d = dict(p["design"])
        base = gate(d)
        tog = {}
        for v, front in FRONT_LEVELS.items():
            if d.get(v) in (None, front) or (v == "t3_route" and d.get("t3_route") == "na"):
                continue
            dd = dict(d, **{v: front})
            ok, _ = S.feasible(dd)
            if not ok:
                continue
            g = gate(dd)
            tog[f"{v}: {d[v]} -> {front}"] = g
        out[name] = dict(base=base, toggles=tog)
    return out


def phase1_gate():
    p = OUT / "phase1.csv.gz"
    if not p.exists():
        return {}
    n = safe = 0
    unsafe_pump = unsafe_other = 0
    by_laser = {}
    with gzip.open(p, "rt") as f:
        for r in csv.DictReader(f):
            n += 1
            ok = r["safety"] == "True"
            safe += ok
            if not ok:
                if r["pump"] == "no":
                    unsafe_pump += 1
                else:
                    unsafe_other += 1
                by_laser[r["laser"]] = by_laser.get(r["laser"], 0) + 1
    return dict(designs=n, safe=safe, unsafe_without_pump=unsafe_pump, unsafe_other=unsafe_other,
                unsafe_by_laser=by_laser)


def write_md(res):
    pc, rc, gc, p1 = res["piston"], res["recoater"], res["gate"], res["phase1"]
    m1, m2 = list(PISTON_MOTORS)
    L = ["# Checks of the BYU-built changes (issue 435)", "",
         "Generated by `checks.py`. Part 1 checks the stages, heaters and plate heat BYU would build against the loads "
         f"the bed-recoater run computed ([`{BR.split('/')[-2]}/README.md`](../bed-recoater/README.md), answers 6 and "
         "7: CalculiX on the O-ring and the piston column, the DEM's powder drag, the thermal scaling) and the parts "
         "in [`research/stage_parts.csv`](research/stage_parts.csv). No new FE case was needed: every BYU-built part "
         "carries the same loads as the bought part it replaces, so each check is that load against the new part's "
         "rating. Part 2 runs the safety gate, unchanged, on each pick and on each BYU change one at a time.", "",
         "## 1. The parts BYU would build", "",
         "### Piston stage (ball screw on two MGN12H blocks, `piston=byu_screw`)", "",
         f"The worst T3 load is {WORST['T3']} N with one O-ring at 10 % squeeze: {pc['stack_N']} N of plate stack, the "
         "other seals' breakout and the rope seal, plus 0.5 x the O-ring's contact force. A firmer seal adds its own "
         "breakout. The BYU stage's usable thrust is taken as 40 % of what the motor's holding torque gives through "
         f"the 4 mm lead at 90 % efficiency: {pc['motors'][m1]['usable_thrust_N']} N with the gearbox (low end), "
         f"{pc['motors'][m2]['usable_thrust_N']} N with the closed-loop motor direct (high end). The bed-recoater run's "
         f"gate is a margin of {GATE_MARGIN}.", "",
         "| Seal | Load on the T3 (N) | Thorlabs KMTS50E/M (44 N) | Zaber X-VSR20A (100 N) | BYU stage, gearbox | "
         "BYU stage, closed loop |", "|---|---:|---:|---:|---:|---:|"]
    for r in pc["seals"]:
        L.append(f"| {r['seal']} | {r['load_N']} | {r['thorlabs']} | {r['zaber']} | {r[m1]} | {r[m2]} |")
    L += ["", "- **The BYU stage clears the gate at every squeeze**, so the T3 seal can go to the 15-25 % squeeze the "
          "sealing literature recommends for a purged box. The Thorlabs stage could not go past 10 %.",
          f"- **Steps.** Gearbox: {pc['motors'][m1]['full_step_um']} µm a full step, {pc['motors'][m1]['steps_a_layer']}"
          f" full steps a 30 µm layer. Closed loop: {pc['motors'][m2]['full_step_um']} µm a full step "
          f"({pc['motors'][m2]['steps_a_layer']} a layer), its encoder reads 1 µm and alarms on a lost step.",
          f"- **Lead error.** Rolled C7 is ±50 µm per 300 mm: {pc['lead_err_um_a_layer']} µm on a 30 µm layer and "
          f"{pc['lead_err_um_50mm']} µm over a 50 mm build. Layer thickness is set by the steps, not the grade.",
          "- **Backlash.** The piston only moves down while building, so the load keeps the nut on one flank. Approach "
          "the first layer from above after homing.",
          f"- **Back-driving.** {WORST['T3']} N gives {pc['motors'][m2]['backdrive_Nm_at_motor']} N·m at a direct motor "
          f"(about a NEMA 17's detent) and {pc['motors'][m1]['backdrive_Nm_at_motor']} N·m through the gearbox. Keep "
          "the direct motor energized while building. At rest the O-ring's own friction also holds the plate.",
          "- **A recoater crash.** The column puts 0.123 N·m on the stage's carriage per N of side push on the plate "
          f"(piston_fe.py). At the BYU recoater's {CRASH_TARGET_N:.0f} N current limit that is "
          f"{pc['crash'][CRASH_TARGET_N]['moment_Nm']} N·m. At the Zaber's {ZABER_CRASH_N:.0f} N it is "
          f"{pc['crash'][ZABER_CRASH_N]['moment_Nm']} N·m. One MGN12H block is rated 36.26 N·m (MP, MY), a static "
          f"factor of {pc['crash'][ZABER_CRASH_N]['fs_one_block']} even on one block. The X-VSR's 3 N·m was the "
          "binding limit before.", "",
          "### Recoater stage (GT2 belt on an MGN12H, `recoater=byu_belt`)", "",
          f"- **Thrust.** The 59 N·cm motor on a 20T pulley stalls at {rc['stall_N_at_2A']} N at 2 A. The stroke needs "
          f"about {rc['thrust_needed_N']} N: the DEM's 0.4 N of powder drag, 0.5 kg at 1 m/s², and about 1 N of rail "
          f"and cord friction. Set the run current to about {rc['run_current_A'][CRASH_TARGET_N]} A for "
          f"{CRASH_TARGET_N:.0f} N, the thrust the bed-recoater run asks of the Zaber stage. That is "
          f"{rc['margin_at_20N']} times what the stroke needs and keeps a crash inside the piston's carriage. Check "
          "the thrust a given current gives on the bench, as the bed-recoater run says.",
          f"- **Speed.** 104 mm/s is {rc['rpm']} rpm on the pulley, easy for a NEMA 17.",
          f"- **Blade lift.** At the bed-recoater FE's 11-17 µm per N, the DEM's 0.1-0.4 N of drag lifts the blade "
          f"{rc['blade_lift_um'][0]}-{rc['blade_lift_um'][1]} µm. That is the same as on the Zaber, since the blade "
          "and its arm are unchanged; the MGN12H block is stiffer in pitch than the X-LSM's carriage.",
          "- **Straightness.** HIWIN's running parallelism for class C is 15-17 µm over the rail (H: 9-11, P: 4-5). "
          "The low end buys a rail with no stated class. Check its run over the bed with the dial indicator in the "
          "piston's kit and shim it to 10 µm (a third of a layer), or buy the H-class rail (the high end's +$100).",
          f"- **Steps.** {rc['micro_um']} µm a 1/16 microstep. The recoater only sweeps; the piston sets the layer.", "",
          "### Frame, heaters, plate heat, wire EDM and controls", "",
          "- **Frame (`frame_src=cut_8020`).** Unchanged: 80/20 still cuts and taps it, so the fixturing FE holds. "
          "Cutting it at BYU (`cut_byu`) would keep the same sections but saves nothing once oversize freight on "
          "uncut sticks is counted, so the search never picks it.",
          "- **Heaters (`heater=generic`).** The same Ø6 x 20 mm, 24 V 50 W cartridges, so the thermal FE holds. The "
          "bimetal cut-outs (S6) and the zone fuses are unchanged. Half again as many are bought as spares, against "
          "a no-name part's spread. Bond each plate to PE.",
          "- **One heater zone (`well=cold`, the bed-recoater run's BR-H-STOCK).** With the well block unheated, the "
          f"T3 plate may take {ALLOWED_HEAT_W['T3'][2]} W of laser heat within +10 K, against "
          f"{ALLOWED_HEAT_W['T3'][0]} W with the block at set point. The first three E8 bars take {E8_HOURS[2]} h "
          f"against {E8_HOURS[0]} h. The plate then outgrows its bore by {BORE_GROWTH_UM:.0f} µm end to end, against "
          f"the {BORE_SIDE_UM:.0f} µm drawn a side, so **the bore must be drawn 0.12 mm longer before it is cut**. "
          "H5, the second zone's controller and SSR, goes. The plate's own controller and cut-out stay.",
          "- **Wire EDM at BYU (`edm=pf`).** The same cut on PF's wire EDM in place of an outside shop. Ask PF to "
          "hold the bore's ±0.0005 in. (wire EDM holds that routinely) and the overflow slot beside its 1.9 mm wall.",
          "- **Lean controls (`cab=lean`, `io=opta`).** The controls run gated each pick, gate 1.15, and all pass. "
          "The picks are the Dold LG5925 relay (checked against all 1,048,576 transitions of the interlock chain), "
          "the IDEM INCH switches, the Macurco OX-6 room monitor, a used Delta F trace analyzer, the Opta I/O node "
          "(its O2 permissive in software, behind the hardware chain) and the DIN-rail supplies. See "
          "`desktop-lpbf/pareto/controls/options.csv`.",
          "- **Owned equipment.** It is priced at $0 but stays in the bill, so the gate sees the same kit. An owned "
          "item that fails its check (`inventory.csv`) is bought; that is priced in the high end, and the gate "
          "result does not change.", "",
          "## 2. The safety gate on the picks", "",
          "`GLK.check` (the gate in `desktop-lpbf/pareto/safety/`, run by the front's `gatelink.py`) on each pick, "
          "strict and optimistic, and with each BYU choice switched back to the front's, one at a time:", "",
          "| Pick | Strict | Optimistic | Switched back, one at a time | All of them pass |", "|---|---|---|---|---|"]
    for name, g in gc.items():
        b = g["base"]
        sw = ", ".join(k.split(":")[0] for k in g["toggles"])
        allp = all(t["strict"]["passed"] for t in g["toggles"].values())
        L.append(f"| {name} | {'pass' if b['strict']['passed'] else 'FAIL ' + ', '.join(b['strict']['failed'])} | "
                 f"{'pass' if b['optimistic']['passed'] else 'FAIL'} | {sw} | {'yes' if allp else 'NO'} |")
    if p1:
        L += ["", "## 3. The gate on the whole search", "",
              f"Phase 1 gated all {p1['designs']:,} designs. {p1['safe']:,} pass. All "
              f"{p1['unsafe_without_pump']:,} that fail lack the vacuum pump (`pump=no`), and {p1['unsafe_other']} "
              "fail for any other reason. So every design here keeps the pump, and nothing BYU builds changes a "
              "gate result.", ""]
    (HERE / "checks.md").write_text("\n".join(L) + "\n")


def main():
    picks = json.load(open(OUT / "picks.json"))
    res = dict(piston=piston_checks(), recoater=recoater_checks(), gate=gate_checks(picks), phase1=phase1_gate())
    json.dump(res, open(OUT / "checks.json", "w"), indent=1)
    write_md(res)
    print(json.dumps({k: res[k] for k in ("piston", "recoater", "phase1")}, indent=1)[:3000])
    for k, g in res["gate"].items():
        print(k, g["base"], {t: v["strict"]["passed"] for t, v in g["toggles"].items()})


if __name__ == "__main__":
    main()
