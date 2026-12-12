"""Power and cooling for every configuration (configuration comparison, PR 294, 2026-12-11).

What each machine and each laser candidate asks of the room: which circuits, how many amps on each, whether a chiller
is needed, and how much heat ends up in the room. Nothing is simulated here: these are sums of rated inputs and of the
repo's own estimates, so every record is a "hand calculation", an "estimate" or "from repo".

Sources (all in the repo):
  cad/ft_electrical.py power_budget()   the machine's own 120 V branch per state: every supply's input at 115 VAC with
                                        its power factor, the PC and the Zaber supply at nameplate maximum (imported, not edited)
  control/power-budget.csv              typical watts per load (circuit B), the chiller's class (circuit C)
  analysis/configurations/lasers.py     each laser's supply, rated input and cooling (the three sourcing reports)
  out/configurations/process/results.json  each laser's best process power (AlSi10Mg), for the typical draw
  day0/cb154-facility.md                what CB 154's electrical sheet planned (six 120 V 20 A circuits, all assigned;
                                        one two-pole circuit that may be unused)
  ../analysis/out/electrical/power.md   PR 266's full machine (the copy on this branch)

Rules used:
  - A branch circuit carries 80 % of its breaker's rating continuously (NEC 210.20(A)): 12 A on 15 A, 16 A on 20 A,
    24 A on 30 A. A build runs for hours, so the laser and the chiller are continuous loads.
  - Laser current = rated input / (V x 0.95), as in lasers.py. 208 V is the low end of a 208Y/120 V panel; at 240 V
    the current is 13 % lower.
  - Typical laser input while the beam is on at its best AlSi10Mg point: idle + (rated input - idle) x P_best / P_rated,
    with 150 W idle (control/power-budget.csv's note). An estimate.
  - Heat to remove from a water-cooled laser at full output = rated input - rated output.
  - FT-1V's rotary-vane pump (McMaster 4396K21, 1/2 hp): its nameplate isn't in the repo, so the NEC's full-load
    current for a 1/2 hp single-phase 115 V motor (Table 430.248: 9.8 A) stands in for it.

Run: /tmp/venv/bin/python power_table.py   -> out/configurations/power/{results.json, power_by_laser.csv, power_by_machine.csv}
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
OUT = FT / "analysis" / "out" / "configurations"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FT / "cad"))
import lasers as L  # noqa: E402

SRC = "analysis/configurations/power_table.py"
PF = 0.95
IDLE_W = 150.0
V_MACHINE = 115.0                   # ft_electrical's MAINS_V
CONT = {15: 12.0, 20: 16.0, 30: 24.0}
PUMP_A = 9.8                        # NEC Table 430.248, 1/2 hp, 115 V single-phase
CHILLER = dict(typ_W=570.0, max_W=790.0, max_A=6.7, cooling_W=1400.0,
               src="control/power-budget.csv circuit C (TEYU CW-5200 class: 0.57-0.79 kW, 6.7 A max at 110 V)")
# typical watts on the machine's branch (control/power-budget.csv, circuit B) without the heaters
B_TYP = dict(pc=200.0, head=60.0, ctrl=70.0, zaber=20.0, pi=10.0, monitoring=10.0)
HELD_W = {"t3": 108.5, "d40": 56.8, "ft0": 56.8}   # heat held at 200 C: thermal_t3.md as drawn, thermal.md
HEATER_ETA = {"HRP-600-24": 0.85, "LRS-350-24": 0.88}

MACHINES = [  # config, ft_electrical state, bed, has stages, note
    ("FT-0", "FT-0", None),
    ("FT-1-d40", "FT-1", "d40"),
    ("FT-1T3", "FT-1", "t3"),
    ("FT-1V", "FT-1V", None),
]


def rec(config, metric, value, unit, status, source, note="", **kw):
    return dict(config=config, metric=metric, value=value, unit=unit, status=status, source=source, note=note, **kw)


def best_power():
    p = OUT / "process" / "results.json"
    out = {}
    if p.exists():
        for r in json.loads(p.read_text())["records"]:
            if r.get("metric") == "power_best" and r.get("alloy") == "AlSi10Mg":
                out[r["config"]] = float(r["value"])
    return out


def machine_branch():
    """ft_electrical.power_budget per state. Its module imports the CAD model lazily, so this is quick."""
    import ft_electrical as E

    out = {}
    for cfg, state, bed in MACHINES:
        c = E.contents(state, bed)
        pb = E.power_budget(c)
        out[cfg] = dict(peak_A=pb["mains_A"], held_A=pb["held_mains_A"], psu=E.PSU_NAME.get(c["heater_psu"]),
                        heaters=E.HEATERS[c["bed"]], zaber=c["zaber"], parts=pb["mains_parts"],
                        cabinet_W=pb["cabinet_W"], cabinet_held_W=pb["held_W"])
    return out


def typical_machine_W(cfg, mb):
    """Typical watts on the machine's own branch while building (estimates of control/power-budget.csv)."""
    w = B_TYP["pc"] + B_TYP["head"] + B_TYP["ctrl"] + B_TYP["pi"] + B_TYP["monitoring"]
    if mb["zaber"]:
        w += B_TYP["zaber"]
    held = HELD_W["t3" if cfg == "FT-1T3" else "d40"]
    return w + held / HEATER_ETA[mb["psu"]]


def laser_power(la, pbest):
    """Supply, amps, breaker and typical input of one laser candidate."""
    on120 = la["amps_120V"] not in ("", None)
    maybe120 = "only if the label says 100-240 V" in la["circuit"]
    inW = float(la["input_W"])
    a120 = float(la["amps_120V"]) if on120 else None
    a208 = float(la["amps_208V"])
    a240 = round(inW / (240 * PF), 1)
    if on120:
        v, amps = 120, a120
        breaker = 20 if amps <= CONT[20] else 30       # CB 154's 120 V receptacles are NEMA 5-20, so 20 A is the base case
        supply = "120 V"
        circuit = f"120 V, {breaker} A breaker, the laser alone"
    else:
        v, amps, breaker = 208, a208, 15
        supply = "208/240 V" + (" (120 V if its label reads 100-240 V)" if maybe120 else "")
        circuit = "208/240 V two-pole, 15 A breaker"
    pb = pbest.get(la["laser_id"], float(la["power_W"]))
    typ = IDLE_W + (inW - IDLE_W) * min(pb, la["power_W"]) / la["power_W"]
    fits15 = "n/a" if not on120 else ("yes" if amps <= CONT[15] else "no")
    return dict(on120=on120, maybe120=maybe120, v=v, amps=amps, a208=a208, a240=a240, breaker=breaker, supply=supply, fits15=fits15,
                a120_if_label=round(inW / (120 * PF), 1) if maybe120 else None,
                circuit=circuit, load_pct=round(100 * amps / CONT[breaker]), typ_W=typ, max_VA=amps * v, pbest=pb)


def chiller_for(la):
    need = la["chiller"]                     # yes / probably / no
    if need == "no":
        return dict(need="no", duty_W=0.0, cls="none", typ_W=0.0, max_W=0.0, max_A=0.0, price="")
    duty = float(la["input_W"]) - float(la["power_W"])
    if duty <= CHILLER["cooling_W"]:
        cls = "1.4 kW class (TEYU CW-5200 or a used ThermoFlex 1400)"
        price = "1,000-2,500 (parts.csv L10)"
    else:
        cls = "1.8 kW class (TEYU CWFL-500; its current draw wasn't read)"
        price = "1,500 (parts.csv L10p1)"
    return dict(need=need, duty_W=duty, cls=cls, typ_W=CHILLER["typ_W"], max_W=CHILLER["max_W"], max_A=CHILLER["max_A"], price=price)


def main():
    recs = []
    pbest = best_power()
    mb = machine_branch()
    lasers = {la["laser_id"]: la for la in L.lasers()}
    l1 = lasers["L1"]
    l1p = laser_power(l1, pbest)
    l1c = chiller_for(l1)

    # ------------------------------------------------------------------------------------------------ machines
    mrows = []
    for cfg, state, bed in MACHINES:
        m = mb[cfg]
        n, w = m["heaters"]
        fits15 = m["peak_A"] <= 15.0 and m["held_A"] <= 12.0
        typ_m = typical_machine_W(cfg, m)
        note_b = ("warm-up, every heater on, the PC" + (" and the Zaber supply" if m["zaber"] else "") + " at nameplate maximum; "
                  + ", ".join(f"{k} {v} A" for k, v in m["parts"]))
        if cfg == "FT-0":
            note_b += (". ft_electrical counts six cartridges for FT-0; parts.csv H1 gives FT-0 the plate's two, which would make the peak "
                       "about 8.7 A (12.3 - 5.39 + 2 x 50 W / 0.88 / (115 V x 0.55))")
        recs += [
            rec(cfg, "machine_branch_peak", m["peak_A"], "A", "hand calculation", "cad/ft_electrical.py power_budget()", note_b),
            rec(cfg, "machine_branch_held", m["held_A"], "A", "hand calculation", "cad/ft_electrical.py power_budget()",
                "the same with the heaters at their held load; the limit for a continuous load on a 15 A branch is 12 A"),
            rec(cfg, "machine_branch_fits_15A_outlet", "yes" if fits15 else "no", "", "hand calculation", SRC,
                "peak at or under 15 A and held at or under 12 A at 115 V. control/power-budget.csv's older sum of rated inputs for the "
                "T3 bed is 15.2 A (it adds the monitoring adapters and a larger PC), which would ask for a 20 A branch"),
            rec(cfg, "heater_supply", m["psu"], "", "from repo", "cad/ft_electrical.py contents()", f"{n} x {w:.0f} W cartridges at 24 V"),
            rec(cfg, "machine_branch_typical", round(typ_m), "W", "estimate", "control/power-budget.csv (circuit B) + analysis/out/fea",
                "typical watts while building: PC 200, scan head 60, 24 V control 70, Pi 10, instruments 10"
                + (", stages 20" if m["zaber"] else "") + f", heaters {HELD_W['t3' if cfg == 'FT-1T3' else 'd40']:.0f} W held / supply efficiency"),
            rec(cfg, "laser_circuit_planned", "208/240 V two-pole 15 A: 10 A on the planned laser's label (L1)", "", "from repo",
                "control/README.md section 3", "IPG asks for a breaker of no more than 20 A and a disconnect within reach"),
            rec(cfg, "chiller_planned", "probably: the planned laser looks water-cooled (parts.csv L10)", "", "from repo", "parts.csv L10",
                "a 1.4 kW class recirculating chiller on a 120 V circuit of its own, 6.7 A at most"),
        ]
        circuits = "3: 208/240 V two-pole for the laser, 120 V for the machine, 120 V for the chiller"
        extra_note = ""
        if cfg == "FT-1V":
            circuits = "4: as FT-1, plus an outlet on another 120 V circuit for the vacuum pump"
            extra_note = (f"the 1/2 hp rotary-vane pump's full-load current is about {PUMP_A} A (NEC Table 430.248; its nameplate isn't in "
                          f"the repo): with the machine's {m['peak_A']} A in warm-up that is {m['peak_A'] + PUMP_A:.1f} A, over any 15 or 20 A branch, "
                          f"and {m['held_A'] + PUMP_A:.1f} A with the heaters held. The pump runs only during the pump-purge cycles")
            recs.append(rec(cfg, "vacuum_pump_current", PUMP_A, "A", "hand calculation", "NEC Table 430.248 (1/2 hp, 115 V single-phase)", extra_note))
        recs.append(rec(cfg, "circuits_with_planned_laser", circuits, "", "hand calculation", SRC, extra_note))
        typ_total = typ_m + l1p["typ_W"] + l1c["typ_W"]
        max_total = m["peak_A"] * V_MACHINE + l1p["max_VA"] + l1c["max_W"] + (PUMP_A * V_MACHINE if cfg == "FT-1V" else 0)
        recs += [
            rec(cfg, "total_typical_planned_laser", round(typ_total, -1), "W", "estimate", SRC,
                f"while building AlSi10Mg at the planned laser's best point ({l1p['pbest']:.0f} W of beam): machine {typ_m:.0f} W + laser "
                f"{l1p['typ_W']:.0f} W + chiller {l1c['typ_W']:.0f} W. FT-0 spreads by hand, so its beam-on share is lower"),
            rec(cfg, "total_max_planned_laser", round(max_total, -1), "VA", "hand calculation", SRC,
                "every circuit at its rated input at once: the size of the electrical service, not a running state"),
            rec(cfg, "heat_to_room_typical_planned_laser", round(typ_total, -1), "W", "estimate", SRC,
                "nearly all of the electrical input ends as heat in the room: the chiller moves the laser's losses into the room air, and "
                "the beam's power ends in the bed, the box walls and the argon"),
        ]
        mrows.append(dict(config=cfg, heater_supply=m["psu"], branch_peak_A=m["peak_A"], branch_held_A=m["held_A"],
                          fits_15A_outlet="yes" if fits15 else "no", branch_typical_W=round(typ_m),
                          total_typical_W=round(typ_total, -1), total_max_VA=round(max_total, -1), circuits=circuits))

    # PR 266's full machine, from its own power budget (the copy on this branch)
    p266 = "desktop-lpbf/analysis/out/electrical/power.md (this branch's copy of PR 266's file)"
    recs += [
        rec("PR266", "circuits_with_planned_laser", "1: a 208Y/120 V 30 A feed to the dock (24 A continuous); air-cooled laser, no chiller", "",
            "from repo", p266, "laser and pump across the two legs, UPS, heater supply and blower leg to neutral"),
        rec("PR266", "total_typical_planned_laser", 1519, "W", "from repo", p266, "'building, typical'"),
        rec("PR266", "total_max_planned_laser", 3186, "W", "from repo", p266, "'building, worst (500 W CW, blower at its AC upper bound, UPS recharging)': 17.7 A on the fuller leg"),
        rec("PR266", "heat_to_room_typical_planned_laser", 1519, "W", "from repo", p266, "the typical input; all of it ends as heat"),
        rec("PR266", "chiller_planned", "no: the planned laser is air-cooled", "", "from repo", p266),
        rec("PR266", "laser_circuit_planned", "208 V across the dock's two legs (IPG YLR-500-U3-SM-AC)", "", "from repo", p266),
    ]

    # ------------------------------------------------------------------------------------------------ lasers (on FT-1 with the T3 bed)
    mT3 = mb["FT-1T3"]
    typ_m = typical_machine_W("FT-1T3", mT3)
    lrows = []
    for lid, la in lasers.items():
        lp = laser_power(la, pbest)
        ch = chiller_for(la)
        # can the laser share the machine's own 20 A branch? no: the machine alone peaks at 14.0 A of the 16 A continuous
        left20 = CONT[20] - mT3["peak_A"]
        two_pole = "no" if lp["on120"] else ("yes, unless its label reads 100-240 V" if lp["maybe120"] else "yes")
        n_circ = 2 + (0 if ch["need"] == "no" else 1)
        if lp["on120"]:
            room = f"a 120 V {lp['breaker']} A circuit for the laser alone" + (" (NEMA 5-30)" if lp["breaker"] == 30 else " (NEMA 5-20)")
        else:
            room = "a two-pole 208/240 V 15 A circuit for the laser (new, or 1PA-3,5 if it is unused)"
            if lp["maybe120"]:
                room += f"; or a 120 V 20 A circuit if the label reads 100-240 V ({lp['a120_if_label']} A)"
        room += "; a 120 V circuit for the machine"
        if ch["need"] != "no":
            room += "; a 120 V circuit for the chiller" + (" (if it is water-cooled)" if ch["need"] == "probably" else "")
        v208 = "n/a (120 V)" if lp["on120"] else la["mains"]
        typ_total = typ_m + lp["typ_W"] + ch["typ_W"]
        max_total = mT3["peak_A"] * V_MACHINE + lp["max_VA"] + ch["max_W"]
        st = "hand calculation"
        recs += [
            rec(lid, "laser_supply", lp["supply"], "", "from repo", "analysis/configurations/lasers.py", la["mains"]),
            rec(lid, "laser_current", lp["amps"], "A", st, SRC, f"rated input {la['input_W']} W at {lp['v']} V, power factor {PF}"
                + ("" if lp["on120"] else f"; {lp['a240']} A at 240 V")),
            rec(lid, "laser_breaker", f"{'two-pole ' if not lp['on120'] else ''}{lp['breaker']} A at {'120' if lp['on120'] else '208/240'} V", "", st, SRC,
                "the smallest standard breaker whose 80 % continuous limit covers the laser alone"),
            rec(lid, "laser_share_of_continuous_limit", lp["load_pct"], "%", st, SRC,
                f"laser current over the breaker's continuous limit ({CONT[lp['breaker']]:.0f} A)"),
            rec(lid, "laser_fits_120V_15A_circuit", lp["fits15"], "", st, SRC,
                "would the laser alone also fit an ordinary 15 A, 120 V circuit (12 A continuous)? n/a = it cannot run on 120 V"),
            rec(lid, "two_pole_circuit_needed", two_pole, "", st, SRC, "a two-pole 208/240 V circuit is the one CB 154's sheet did not plan"),
            rec(lid, "can_share_machine_branch", "no", "", st, SRC,
                f"the machine alone peaks at {mT3['peak_A']} A on a 20 A branch ({left20:.1f} A left of the 16 A continuous limit)"),
            rec(lid, "chiller_needed", ch["need"], "", "from repo", "analysis/configurations/lasers.py", la["cooling"]),
            rec(lid, "chiller_duty_full_output", round(ch["duty_W"]) if ch["need"] != "no" else "", "W", st, SRC,
                "rated input minus rated output: the heat a water-cooled laser gives its water at full output"),
            rec(lid, "chiller_class", ch["cls"], "", "estimate", SRC, CHILLER["src"]),
            rec(lid, "chiller_current_max", ch["max_A"] if ch["need"] != "no" else "", "A", "from repo", "control/power-budget.csv",
                "the 1.4 kW class's maximum at 110 V; the 1.8 kW class's draw wasn't read"),
            rec(lid, "chiller_price", ch["price"], "USD", "from repo", "parts.csv L10, L10p1", "list price read earlier; nearest $500"),
            rec(lid, "circuits_total", n_circ, "circuits", st, SRC, "the laser's, the machine's own 120 V branch, and the chiller's if it has one"),
            rec(lid, "what_the_room_provides", room, "", st, SRC,
                "CB 154's sheet gives the room six 120 V 20 A circuits, all assigned to other instruments, and one two-pole circuit "
                "(1PA-3,5) that may be unused (day0/cb154-facility.md)"),
            rec(lid, "laser_typical_input", round(lp["typ_W"], -1), "W", "estimate", SRC,
                f"beam on at this laser's best AlSi10Mg point ({lp['pbest']:.0f} W): {IDLE_W:.0f} W idle + the rest in proportion to the beam's power"),
            rec(lid, "total_typical", round(typ_total, -1), "W", "estimate", SRC,
                f"FT-1 with the T3 bed: machine {typ_m:.0f} W + laser {lp['typ_W']:.0f} W + chiller {ch['typ_W']:.0f} W"),
            rec(lid, "total_max", round(max_total, -1), "VA", st, SRC, "every circuit at its rated input at once"),
            rec(lid, "heat_to_room_typical", round(typ_total, -1), "W", "estimate", SRC, "the typical input; nearly all of it ends as heat in the room"),
        ]
        lrows.append(dict(laser_id=lid, name=la["name"], power_W=la["power_W"], cooling=la["cooling"], supply=lp["supply"],
                          laser_A=lp["amps"], breaker=f"{lp['breaker']} A", share_of_continuous_pct=lp["load_pct"],
                          two_pole_needed=two_pole, chiller=ch["need"], chiller_duty_W=round(ch["duty_W"]) if ch["need"] != "no" else "",
                          circuits_total=n_circ, laser_typical_W=round(lp["typ_W"], -1), total_typical_W=round(typ_total, -1),
                          total_max_VA=round(max_total, -1), what_the_room_provides=room))

    out = OUT / "power"
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "results.json.tmp"
    tmp.write_text(json.dumps(dict(records=recs, meta=dict(
        rules="80 % continuous rule; laser amps = rated input / (V x 0.95); see power_table.py's docstring",
        machine_branch_voltage=V_MACHINE, idle_W=IDLE_W, pump_A=PUMP_A, chiller=CHILLER)), indent=1))
    os.replace(tmp, out / "results.json")
    for name, rows in (("power_by_laser.csv", lrows), ("power_by_machine.csv", mrows)):
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"power: {len(recs)} records")
    for r in mrows:
        print(f"  {r['config']:9s} branch {r['branch_peak_A']:5.1f} A peak, {r['branch_held_A']:5.1f} held, 15 A outlet {r['fits_15A_outlet']:3s}  "
              f"typ {r['total_typical_W']:.0f} W  max {r['total_max_VA']:.0f} VA")
    for r in lrows:
        print(f"  {r['laser_id']:5s} {r['power_W']:4d} W {r['supply'][:10]:10s} {r['laser_A']:5.1f} A on {r['breaker']:5s} ({r['share_of_continuous_pct']:3d} %)  "
              f"chiller {r['chiller']:8s} circuits {r['circuits_total']}  typ {r['total_typical_W']:.0f} W")


if __name__ == "__main__":
    main()
