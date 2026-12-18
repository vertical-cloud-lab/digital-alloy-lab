"""A UPS for FT-1's controls (issue 494; the every-step video's beat 8.0084): what it carries, the load, the runtime,
the transfer against the supplies' hold-up, and what it adds to circuit B.

Every input carries its basis: 'source' (a datasheet or a vendor page, named), 'model' (another repo calculation,
named) or 'estimate'.

Run:  python desktop-lpbf/fast-track/install/ups_calc.py        # writes install/out/ups.json, prints the tables
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
V_MAINS = 115.0          # the repo's mains currents are at 115 VAC (cad/out/electrical.md)

UPS = dict(
    model="Eaton 5PX1500RTG2", va=1440, w=1440, topology="line-interactive, pure sine wave on battery",
    plug="NEMA 5-15P, 10 ft cord", outlets="8 x 5-15R: 4 primary, 2 in load group 1, 2 in load group 2",
    transfer_ms=(1.0, 4.0), transfer_abnormal_ms=10.0, battery="48 VDC VRLA, internal, hot-swappable",
    recharge="to 90 % in under 3 h", inverter_isc_a=56.0, eff_line=0.98, mass_kg=23.0, temp_c=(0, 40),
    signals="one programmable relay output (dry contact; default: battery fault) and two optocoupler outputs on the "
            "DB9 (pin 8 on battery, pin 1 low battery; 48 VDC, 25 mA max; pin 5 common is tied to the chassis); USB HID",
    price_usd=1137.99, price_list_usd=1367.10,
    basis="source: Eaton 5PX G2 datasheet (assets.tripplite.com/product-pdfs/en/5px1500rtg2.pdf) and the 5PX Advanced "
          "User Guide 614-40095-00 (transfer time, signal outputs, inverter current limit, recharge), read 2026-12-17; "
          "price: CDW $1,137.99 and eaton.com list $1,367.10 (desktop-lpbf/electrical-bom.csv E9-12, read 2026-11-22)",
)

# Eaton's runtime curve for the 5PX1500RTG2 on its internal batteries: (load W, minutes). Typical values, which Eaton
# says may vary +/-15 %. Source: eg.eaton.com/ups-battery-runtime/en-us/5PX1500RTG2 (the graph's data), read 2026-12-17.
RUNTIME = [(75, 215.0), (100, 155.0), (125, 121.0), (150, 98.0), (175, 83.0), (200, 71.0), (225, 62.0), (250, 55.0),
           (275, 49.0), (300, 45.0), (325, 41.0), (350, 37.0), (375, 34.0), (400, 32.0), (425, 30.0), (450, 28.0),
           (475, 26.0), (500, 24.0), (525, 23.0), (550, 22.0), (575, 21.0), (600, 20.0), (625, 19.0), (650, 17.0),
           (675, 16.0), (725, 15.0), (750, 14.0), (800, 13.0), (825, 12.0), (850, 11.0), (900, 10.0), (1000, 9.0),
           (1100, 7.0), (1300, 6.0), (1500, 5.0)]
DERATE = dict(tolerance=0.85, aged=0.80,
              basis="estimate: Eaton's -15 % band on its typical runtimes, times 0.80 for a battery at the end of its "
                    "life (the usual replace-at-80 %-of-capacity rule, as in IEEE Std 1188 for VRLA)")
NEED_MIN = dict(hold=10.0, shutdown=2.0,
                basis="model + estimate: ftctl holds on battery for Ups.shutdown_after_s = 600 s (PR 510's "
                      "config.py), then writes its state file and shuts the PC down (2 min, estimate)")

# The loads on the UPS, in W at its output. running: typical during a build; budget: control/power-budget.csv's max_W
# (over the supply's efficiency); max: the supply's maximum input, the conservative sum the repo uses for circuit B (a
# nameplate bound: the stages and PC never draw it on battery); battery: held on battery (laser and heaters off, stages
# holding, argon at the idle flow, the room O2 monitor live).
LOADS = [
    dict(load="PC with the RTC4 (180 W supply)", group="primary", running=150, budget=360, max=345, battery=100,
         basis="max: model, cad/out/electrical.md (3.0 A at 115 V); running: estimate (control/power-budget.csv gives "
               "200 W typical with the monitor); battery: estimate, the PC near idle with ftctl holding"),
    dict(load="Monitor", group="primary", running=25, budget=40, max=40, battery=25,
         basis="estimate (the budget's 400 W for the PC and monitor split 360 + 40)"),
    dict(load="24 V CTRL, Mean Well SDR-240-24 (G9SE, SOLOs, CN708, K1-K4, AO3000, both OX-6, valves, lamps, box "
              "fan, LEDs, vibrator, I/O boards)", group="primary", running=80, budget=159, max=87, battery=80,
         basis="running and battery: control/power-budget.csv's 70 W typical over 0.88 efficiency (estimate); on "
               "battery the LEDs and vibrator are off and K1 drops, the argon's low-flow valve stays open; max: model, "
               "cad/out/electrical.md (0.76 A at 115 V)"),
    dict(load="Zaber stages, PS14S-48V37", group="primary", running=20, budget=70, max=288, battery=15,
         basis="running: control/power-budget.csv (typical); max: model, cad/out/electrical.md (2.5 A at 115 V, "
               "the supply's maximum input); battery: estimate, both stages stopped and holding"),
    dict(load="Raspberry Pi 5, HATs and camera, HDR-60-5", group="primary", running=12, budget=32, max=48, battery=12,
         basis="running and battery: control/power-budget.csv 10 W over 0.85 (estimate); max: model, "
               "cad/out/electrical.md (0.42 A at 115 V)"),
    dict(load="Photodiode (LDS12B) and AE decoupler adapters", group="load group 1 (shed after 60 s on battery)",
         running=10, budget=15, max=15, battery=0,
         basis="control/power-budget.csv (typical, max); shed on battery: nothing records while the build is held"),
]

# Supplies on the UPS: hold-up at 115 VAC and full load, against the UPS's transfer time
HOLDUP = [
    dict(unit="Mean Well SDR-240-24", holdup_ms=20.0, basis="source: SDR-240-SPEC, read 2026-12-17"),
    dict(unit="Mean Well HDR-60-5", holdup_ms=12.0, basis="source: HDR-60-SPEC, read 2026-12-17"),
    dict(unit="PC's 180 W ATX-type supply", holdup_ms=16.0,
         basis="estimate: Intel's ATX design guide asks 16-17 ms at full load; not published for this PC"),
    dict(unit="Zaber PS14S-48V37", holdup_ms=None, basis="not published; at the stages' 15-20 W it runs far below "
                                                       "its 180 W rating, so its hold-up is long (estimate)"),
]

# Circuit B, from install/power.md section 2 and cad/out/electrical.md (FT-1, 115 VAC)
CIRCUIT_B = dict(peak_a=14.0, held_a=10.8, basis="model: cad/out/electrical.md, FT-1 (every heater on / held), the "
                                                  "PC's and the Zaber supply's maximum inputs counted")
CHARGER_W = (100.0, 150.0)       # estimate: a 48 V string to 90 % in under 3 h (source: the guide) at 2-3 A
UPS_LEAK_MA = 0.5                # estimate: a 1.5 kVA UPS's own filter; the loads' leakage passes through it
LEAK_MOVED_MA = dict(PC=0.75, monitor=0.25, zaber=0.25, sdr240=0.50, hdr60=0.0)   # install/power.md section 4
LEAK_WALL_MA = dict(hrp600=0.60, hdr150=0.0)
GFCI_MIN_MA = 4.0                # source: UL 943 Class A trips at 4-6 mA
TOUCH_LIMIT_MA = 3.5             # source: IEC 61010-1 6.3.2, single fault (PE open), per cord-connected unit


def runtime_min(w: float) -> float:
    """Linear interpolation in Eaton's table (typical minutes)."""
    pts = RUNTIME
    if w <= pts[0][0]:
        return pts[0][1]
    for (w0, t0), (w1, t1) in zip(pts, pts[1:]):
        if w0 <= w <= w1:
            return t0 + (t1 - t0) * (w - w0) / (w1 - w0)
    return pts[-1][1]


def main() -> dict:
    tot = {k: sum(x[k] for x in LOADS) for k in ("running", "budget", "max", "battery")}
    shed = sum(x["budget"] for x in LOADS if x["battery"] == 0)
    need = NEED_MIN["hold"] + NEED_MIN["shutdown"]
    cases = []
    for name, w in (("on battery, held (estimate)", tot["battery"]),
                    ("on battery, nothing shed and every primary load at its running value", tot["running"]),
                    ("on battery at the power budget's maximum (group 1 shed)", tot["budget"] - shed),
                    ("nameplate bound: every supply at its maximum input (can't occur on battery)", tot["max"])):
        t = runtime_min(w)
        t_low = t * DERATE["tolerance"] * DERATE["aged"]
        cases.append(dict(case=name, load_w=round(w, 1), typical_min=round(t, 1), derated_min=round(t_low, 1),
                          need_min=need, margin=round(t_low / need, 2)))
    line = dict(max_va=tot["max"], rating_va=UPS["va"], use=round(tot["max"] / UPS["va"], 2))
    hold = [dict(h, margin_over_transfer=(round(h["holdup_ms"] / UPS["transfer_ms"][1], 1) if h["holdup_ms"] else None))
            for h in HOLDUP]

    # circuit B with the UPS on it: its own loss at the running load, and its charger after an outage
    loss_a = tot["running"] * (1 / UPS["eff_line"] - 1) / V_MAINS
    chg_a = [w / V_MAINS / 0.9 for w in CHARGER_W]
    circ = dict(
        peak_a=round(CIRCUIT_B["peak_a"] + loss_a, 2),
        peak_recharging_a=[round(CIRCUIT_B["peak_a"] + loss_a + c, 2) for c in chg_a],
        held_a=round(CIRCUIT_B["held_a"] + loss_a, 2),
        held_recharging_a=[round(CIRCUIT_B["held_a"] + loss_a + c, 2) for c in chg_a],
        basis="CIRCUIT_B plus the UPS's loss at 0.98 efficiency and its charger (100-150 W at 0.9, estimate)")
    leak_ups = sum(LEAK_MOVED_MA.values()) + UPS_LEAK_MA
    leak_wall = sum(LEAK_WALL_MA.values())
    leak = dict(ups_cord_ma=round(leak_ups, 2), wall_cord_ma=round(leak_wall, 2),
                circuit_b_ma=round(leak_ups + leak_wall, 2),
                ups_cord_vs_touch_limit=round(leak_ups / TOUCH_LIMIT_MA, 2),
                circuit_b_vs_gfci=round((leak_ups + leak_wall) / GFCI_MIN_MA, 2))
    R = dict(ups=UPS, loads=LOADS, totals_w=tot, runtime_cases=cases, derate=DERATE, need=NEED_MIN,
             line_mode=line, holdup=hold, circuit_b=circ, leakage=leak)
    OUT.mkdir(exist_ok=True)
    (OUT / "ups.json").write_text(json.dumps(R, indent=1))

    print(f"Loads on the UPS (W): running {tot['running']}, budget max {tot['budget']}, nameplate {tot['max']}, "
          f"held on battery {tot['battery']}")
    print(f"Line mode: {tot['max']} VA of {UPS['va']} VA at the worst ({line['use']:.0%})")
    for c in cases:
        print(f"  {c['case']}: {c['load_w']} W -> {c['typical_min']} min typical, {c['derated_min']} min derated, "
              f"need {c['need_min']} -> margin {c['margin']}")
    for h in hold:
        print(f"  hold-up {h['unit']}: {h['holdup_ms']} ms vs transfer {UPS['transfer_ms'][1]} ms")
    print(f"Circuit B: peak {circ['peak_a']} A ({circ['peak_recharging_a']} recharging), held {circ['held_a']} A "
          f"({circ['held_recharging_a']} recharging)")
    print(f"Leakage: UPS cord {leak['ups_cord_ma']} mA, wall cord {leak['wall_cord_ma']} mA, circuit B "
          f"{leak['circuit_b_ma']} mA ({leak['circuit_b_vs_gfci']:.0%} of a GFCI's 4 mA)")
    return R


if __name__ == "__main__":
    main()
