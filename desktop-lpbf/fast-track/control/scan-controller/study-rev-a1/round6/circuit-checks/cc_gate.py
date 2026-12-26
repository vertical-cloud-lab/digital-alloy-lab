#!/usr/bin/env python3
"""The repo's gate and permit decks (sim/spice/gate.py, permit.py) on a scratch copy built by cc_scratch.py.

    python3 cc_gate.py <name> [gate] [permit] [analog]        # default: gate

Runs the scratch copies as they are (with cc_scratch.py's substitutions), one ngspice at a time, without drawing the
figures, and writes out/gate_<name>.json and out/permit_<name>.json here. For a design whose optocoupler has a
propagation-delay limit over temperature (Lite-On: 100 ns, -40 to 85 C), gate.py's slowest corner is run once more
with that delay in place of the 25 C limit (75 ns).
analog (sim/spice/analog.py, the laser's analog output) is not a gate deck, but its arm path uses the same optocoupler
model (U21), so a change of optocoupler reaches it: it is run as it is and set against the committed rev A run.

Round 6 (U20 an isolated gate driver; cc_scratch.py's round6_gate): the arm path alone is ARM -> U21 -> NARM -> U27's
IN-, with U20's input held high, and its read-outs have new names (there is no ARM_L). The gate edges are also run
for gate.py's short corner and with other capacitances on GATE_L and GATE_IN (estimates, so their effect is shown).
"""
import json
import os
import pathlib
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r6-circuit-checks"))
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
SC = HERE.parents[2]


def rel(q):
    """A path as the repo names it (no machine paths in out/)."""
    if not q:
        return q
    q = str(q)
    if q.startswith(str(SC) + "/"):
        return q[len(str(SC)) + 1:]
    return "a design folder outside the repository: " + "/".join(pathlib.Path(q).parts[-2:])

# gate.py's slowest corner again with a longer optocoupler delay: the same decks and the same read-outs as gate.main()
EXTRA = r'''
import json, sys
import numpy as np
import common as C, gate as G
otd = float(sys.argv[1])
dly = (otd,) + tuple(G.DLY["long"][1:])
res = {}
nm = "gate_edges_longT"
C.run(nm, G.deck(nm, G.FR["typ"], G.HB["typ"], dly, sync=G.sync_pwl(1e-6, 135e-6), hbp=G.hb_pwl(0.5e-6, 135e-6),
                 greq="VGREQ greq 0 PULSE(0 3.3 20u 2n 2n 20u 40u)", tstop=130e-6, tmax="2n"))
d = C.read_wrdata(f"{nm}.txt"); t = d["time"]; ons, offs = [], []
for k in range(3):
    tr = 20e-6 + k * 40e-6
    a = G.crossing(t, d["v(greq)"], 1.65, +1, tr - 1e-6); b = G.crossing(t, d["v(gpin,gl)"], 6.0, +1, tr - 1e-6)
    c = G.crossing(t, d["v(greq)"], 1.65, -1, tr + 1e-6); e = G.crossing(t, d["v(gpin,gl)"], 6.0, -1, tr + 1e-6)
    ons.append(b - a); offs.append(e - c)
res[nm] = dict(on_delay_ns=round(float(np.mean(ons)) * 1e9, 1), off_delay_ns=round(float(np.mean(offs)) * 1e9, 1),
               pulse_width_change_ns=round(float(np.mean(offs) - np.mean(ons)) * 1e9, 1),
               gate_high_at_laser_V=round(float(np.max(d["v(gpin,gl)"])), 2), label="simulated")
nm = "gate_sync_stop_low_longT"
C.run(nm, G.deck(nm, G.FR["long"], G.HB["typ"], dly, sync=G.sync_pwl(1e-6, 150e-6, t_stall=60e-6, stall="low"),
                 hbp=G.hb_pwl(0.5e-6, 150e-6), greq="VGREQ greq 0 PWL(0 0 2u 0 2.002u 3.3)", tstop=120e-6, tmax="5n"))
d = C.read_wrdata(f"{nm}.txt"); t = d["time"]
t_last = G.last_rise(t, d["v(sync)"]); t_ok = G.crossing(t, d["v(syncok)"], 1.65, -1, t_last)
t_off = G.crossing(t, d["v(gpin,gl)"], 1.0, -1, t_last)
r, c, k = G.FR["long"]
res[nm] = dict(tw_K_R_C_us=round(k * r * c * 1e6, 2), syncok_low_after_last_sync_edge_us=round((t_ok - t_last) * 1e6, 3),
               gate_below_1V_after_last_sync_edge_us=round((t_off - t_last) * 1e6, 3),
               opto_and_driver_delay_ns=round((t_off - t_ok) * 1e9, 1), label="simulated")
for p in C.OUT.glob("gate_*longT.txt"):
    p.unlink()
print("EXTRA_JSON " + json.dumps(res))
'''

# The arm path alone (ARM -> U21 -> NARM -> Q2 -> ARM_L -> U27 IN+), which gate.py does not report by itself because
# the gate path (U20 -> U27 IN-) switches at the same time. gate.py's frames-stop deck with one change: U20's LED is
# fed from +3V3, so the gate driver's IN- stays low and only ARM_L can switch the gate.
ARM = r'''
import json, re, sys
import numpy as np
import common as C, gate as G
res = {}
R6 = len(sys.argv) > 1 and sys.argv[1] == "round6"      # U20 an isolated gate driver: its input is GATE_IN
for corner in ("typ", "long"):
    nm = f"gate_arm_path_{corner}"
    deck = G.deck(nm, G.FR[corner], G.HB["typ"], G.DLY[corner], sync=G.sync_pwl(1e-6, 150e-6, t_stall=60e-6, stall="low"),
                  hbp=G.hb_pwl(0.5e-6, 150e-6), greq="VGREQ greq 0 PWL(0 0 2u 0 2.002u 3.3)", tstop=120e-6, tmax="5n")
    if R6:
        assert len(re.findall(r"^R12 gfin gin ", deck, flags=re.M)) == 1
        C.run(nm, re.sub(r"^R12 gfin gin ", "R12 vcc gin ", deck, flags=re.M))
    else:
        assert deck.count("R12 gfin a20 150") == 1
        C.run(nm, deck.replace("R12 gfin a20 150", "R12 vcc a20 150"))
    d = C.read_wrdata(f"{nm}.txt"); t = d["time"]
    t_arm = G.crossing(t, d["v(arm)"], 1.65, +1, 0.0)
    t_on = G.crossing(t, d["v(gpin,gl)"], 6.0, +1, 0.0)
    t_last = G.last_rise(t, d["v(sync)"])
    t_ok = G.crossing(t, d["v(syncok)"], 1.65, -1, t_last)
    t_off = G.crossing(t, d["v(gpin,gl)"], 1.0, -1, t_last)
    m = (t > 20e-6) & (t < 50e-6)
    res[nm] = dict(arm_high_to_gate_above_6V_ns=round((t_on - t_arm) * 1e9, 1),
                   syncok_low_to_gate_below_1V_ns=round((t_off - t_ok) * 1e9, 1),
                   narm_while_armed_V=round(float(np.max(d["v(narm,gl)"][m])), 3), label="simulated")
    if R6:      # no ARM_L in round 6: U27 reads NARM itself, and GATE_L is U20's output through R31 and R33
        res[nm].update(narm_disarmed_V=round(float(np.min(d["v(narm,gl)"][t > 110e-6])), 3),
                       gate_l_with_u20_high_V=round(float(np.min(d["v(gatel,gl)"][m])), 3))
    else:
        res[nm].update(arml_while_armed_V=round(float(np.min(d["v(arml,gl)"][m])), 3),
                       arml_disarmed_V=round(float(np.max(d["v(arml,gl)"][t > 110e-6])), 4))
    (C.OUT / f"{nm}.txt").unlink()
print("EXTRA_JSON " + json.dumps(res))
'''


# Round 6 only: gate.py's edge deck for its short, typical and long corners, with other capacitances on GATE_L (R31
# and R33 with U27's pin and the track) and on GATE_IN (R12 and R39 with U20's pin). Same deck and read-out as
# gate.main()'s gate_edges; the capacitances are module constants of the scratch gate.py.
CAPS = r'''
import json
import numpy as np
import common as C, gate as G
res = {}
def edges(nm, corner):
    C.run(nm, G.deck(nm, G.FR["typ"], G.HB["typ"], G.DLY[corner], sync=G.sync_pwl(1e-6, 135e-6), hbp=G.hb_pwl(0.5e-6, 135e-6),
                     greq="VGREQ greq 0 PULSE(0 3.3 20u 2n 2n 20u 40u)", tstop=130e-6, tmax="2n"))
    d = C.read_wrdata(f"{nm}.txt"); t = d["time"]; ons, offs, p1, p2, p3 = [], [], [], [], []
    for k in range(3):
        tr = 20e-6 + k * 40e-6
        a = G.crossing(t, d["v(greq)"], 1.65, +1, tr - 1e-6); b = G.crossing(t, d["v(gpin,gl)"], 6.0, +1, tr - 1e-6)
        c = G.crossing(t, d["v(greq)"], 1.65, -1, tr + 1e-6); e = G.crossing(t, d["v(gpin,gl)"], 6.0, -1, tr + 1e-6)
        ons.append(b - a); offs.append(e - c)
    (C.OUT / f"{nm}.txt").unlink()
    return dict(on_delay_ns=round(float(np.mean(ons)) * 1e9, 1), off_delay_ns=round(float(np.mean(offs)) * 1e9, 1),
                pulse_width_change_ns=round(float(np.mean(offs) - np.mean(ons)) * 1e9, 1),
                gate_high_at_laser_V=round(float(np.max(d["v(gpin,gl)"])), 2),
                gate_l_high_V=round(float(np.max(d["v(gatel,gl)"])), 3))
for cgl, cgin in (("10p", "5p"), ("5p", "5p"), ("20p", "5p"), ("10p", "2p"), ("10p", "10p"), ("5p", "2p"), ("20p", "10p")):
    G.CGATEL, G.CGIN = cgl, cgin
    for corner in ("short", "typ", "long"):
        res[f"GATE_L {cgl}F, GATE_IN {cgin}F, {corner} corner"] = dict(edges(f"gate_edges_caps_{corner}", corner), gate_l_pF=float(cgl[:-1]),
                                                                      gate_in_pF=float(cgin[:-1]), corner=corner, label="simulated")
print("EXTRA_JSON " + json.dumps(res))
'''


def sub_once(path, old, new, count=1):
    t = path.read_text()
    if new in t and old not in t.replace(new, ""):
        return                                                  # already done on an earlier call
    assert t.count(old) == count, (path.name, old, t.count(old))
    path.write_text(t.replace(old, new))


def run_gate(name):
    root = SCRATCH / name
    sp = root / "sim" / "spice"
    setup = json.loads((root / "setup.json").read_text())
    sub_once(sp / "gate.py", "    plots(keep, res)\n", "    pass    # figures not drawn in the scratch run (circuit-checks)\n")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", "gate.py"], cwd=sp, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise SystemExit("gate.py failed:\n" + (r.stdout + r.stderr)[-3000:])
    J = json.loads((sp / "out" / "gate.json").read_text())
    out = dict(about="sim/spice/gate.py run from the scratch copy (circuit-checks/cc_gate.py). Simulated (ngspice 45.2, "
                     "behavioral models) and Monte Carlo; not measured.",
               design=rel(setup["design"]), substitutions=[s for s in setup["substitutions"]
                                                      if s["file"] in ("sim/spice/gate.py", "sim/spice/models.py")],
               corners=J["corners"], results=J["results"], run_time_s=round(time.time() - t0, 1))
    sys.path.insert(0, str(HERE))
    import cc_scratch
    p = cc_scratch.load_design(root / "kicad" / "design.py", "cc_gate_design")
    P = {q.ref: q for q in p.PARTS}
    r6 = P["U20"].value in cc_scratch.ISOLATORS           # round 6: U20 is an isolated gate driver, U21 the one optocoupler
    opto = cc_scratch.OPTOS.get(P["U21" if r6 else "U20"].value)
    if opto and opto.get("tp_max_m40_85C"):
        t1 = time.time()
        r = subprocess.run([sys.executable, "-B", "-c", EXTRA, str(opto["tp_max_m40_85C"])], cwd=sp, capture_output=True,
                           text=True, env=ENV)
        line = [x for x in r.stdout.splitlines() if x.startswith("EXTRA_JSON ")]
        if r.returncode != 0 or not line:
            out["slowest_corner_with_the_optocoupler_delay_over_temperature"] = dict(
                not_run=(r.stdout + r.stderr)[-400:])
        else:
            out["slowest_corner_with_the_optocoupler_delay_over_temperature"] = dict(
                optocoupler_delay_ns=opto["tp_max_m40_85C"] * 1e9, source=opto["source"],
                results=json.loads(line[0][11:]), run_time_s=round(time.time() - t1, 1))
    t1 = time.time()
    r = subprocess.run([sys.executable, "-B", "-c", ARM, "round6" if r6 else "-"], cwd=sp, capture_output=True, text=True, env=ENV)
    line = [x for x in r.stdout.splitlines() if x.startswith("EXTRA_JSON ")]
    what = ("gate.py's frames-stop deck with U20's input divider fed from +3V3, so U20's output stays high and only NARM "
            "(U27's IN-) switches the gate: ARM high to gate on, and SYNC_OK low to gate off, through U21 alone (round 6 "
            "has no Q2 and no ARM_L; narm_disarmed_V and gate_l_with_u20_high_V are new read-outs in place of the "
            "ARM_L levels)" if r6 else
            "gate.py's frames-stop deck with U20's LED fed from +3V3, so only ARM_L switches "
            "the gate: ARM high to gate on, and SYNC_OK low to gate off, through U21 and Q2")
    out["arm_path_alone"] = (dict(not_run=(r.stdout + r.stderr)[-400:]) if r.returncode != 0 or not line else
                             dict(what=what, results=json.loads(line[0][11:]), run_time_s=round(time.time() - t1, 1)))
    if r6:
        t1 = time.time()
        r = subprocess.run([sys.executable, "-B", "-c", CAPS], cwd=sp, capture_output=True, text=True, env=ENV)
        line = [x for x in r.stdout.splitlines() if x.startswith("EXTRA_JSON ")]
        out["gate_edges_by_capacitance"] = (dict(not_run=(r.stdout + r.stderr)[-400:]) if r.returncode != 0 or not line else dict(
            what="gate.py's edge deck (GATE_REQ at 1.65 V to the gate at the laser input at 6 V, mean of three pulses) "
                 "for its short, typical and long delay corners, with the capacitance on GATE_L at 5, 10 and 20 pF and on "
                 "GATE_IN at 2, 5 and 10 pF. Both are estimates: 10 pF on GATE_L (35 mm of 0.2 mm track over a pour, two "
                 "vias, U27's pin) and 5 pF on GATE_IN (U20's pin and a short track; its input capacitance is not among "
                 "the data sheet numbers in hand). U20's delay: 0 (1 ns in the model) / 28 ns / 40 ns; its pulse-width "
                 "distortion (5.5 ns maximum) is not in the deck",
            results=json.loads(line[0][11:]), run_time_s=round(time.time() - t1, 1)))
    (HERE / "out" / f"gate_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f"gate {name}: {out['run_time_s']} s", {k: v for k, v in J["results"].items() if k in
                                                   ("gate_edges_typ", "gate_edges_long", "gate_sync_stop_low_long",
                                                    "gate_power_up_logic", "gate_power_up_laser")}, flush=True)
    return out


def run_permit(name):
    root = SCRATCH / name
    sp = root / "sim" / "spice"
    setup = json.loads((root / "setup.json").read_text())
    sub_once(sp / "permit.py", "    plots(keep, res, summ)\n", "    pass    # figures not drawn in the scratch run\n", 2)
    sub_once(sp / "permit.py", "max_workers=3", "max_workers=1")
    sub_once(sp / "permit.py", 'PLOTDATA = "/tmp/permit_plotdata.pkl"', f'PLOTDATA = "{root}/permit_plotdata.pkl"')
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", "permit.py"], cwd=sp, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise SystemExit("permit.py failed:\n" + (r.stdout + r.stderr)[-3000:])
    J = json.loads((sp / "out" / "permit.json").read_text())
    keep = {}
    for k, v in J["results"].items():
        keep[k] = {a: b for a, b in v.items() if not isinstance(b, (list, dict))}
    out = dict(about="sim/spice/permit.py run from the scratch copy (circuit-checks/cc_gate.py), one ngspice at a time. "
                     "Simulated (ngspice 45.2, behavioral models); not measured.",
               design=rel(setup["design"]), substitutions=[s for s in setup["substitutions"] if s["file"] == "sim/spice/models.py"],
               summary=J["summary"], results=keep, run_time_s=round(time.time() - t0, 1))
    (HERE / "out" / f"permit_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f"permit {name}: {out['run_time_s']} s", json.dumps(J["summary"])[:600], flush=True)
    return out


def run_analog(name):
    root = SCRATCH / name
    sp = root / "sim" / "spice"
    setup = json.loads((root / "setup.json").read_text())
    sub_once(sp / "analog.py", "    plots(keep, res)\n", "    pass    # figures not drawn in the scratch run\n")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", "analog.py"], cwd=sp, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise SystemExit("analog.py failed:\n" + (r.stdout + r.stderr)[-3000:])
    J = json.loads((sp / "out" / "analog.json").read_text())
    com = json.loads((SC / "sim" / "spice" / "out" / "analog.json").read_text())
    diff = {}
    for k, v in J["results"].items():
        c = com["results"].get(k, {})
        d = {f2: dict(rev_a_committed=c.get(f2), this=w) for f2, w in v.items() if c.get(f2) != w}
        if d:
            diff[k] = d
    out = dict(about="sim/spice/analog.py run from the scratch copy (circuit-checks/cc_gate.py). Simulated (ngspice 45.2). "
                     "U21 comes from models.py, so the substituted LED and switching threshold are in it. The deck's own "
                     "typed-in parts are left as they are: Q1 (2N7002, the same part in every design so far) and 30 pF "
                     "for Q2's gate on /ARM (a BSS138P has 34 pF: 4 pF more on a 1 kohm node, 4 ns, calculated). In a "
                     "design without Q2 (round 6) cc_scratch.py takes that 30 pF out and puts U27's IN- pull-up there.",
               design=rel(setup["design"]), substitutions=[s for s in setup["substitutions"]
                                                      if s["file"] in ("sim/spice/models.py", "sim/spice/analog.py")],
               cases=len(J["results"]), cases_that_differ_from_the_committed_rev_a_run=len(diff),
               differs_from_the_committed_rev_a_run=diff, results=J["results"], run_time_s=round(time.time() - t0, 1))
    (HERE / "out" / f"analog_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(f"analog {name}: {out['run_time_s']} s; {len(diff)} of {len(J['results'])} cases differ from the committed rev A run",
          json.dumps(diff)[:1500], flush=True)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    what = sys.argv[2:] or ["gate"]
    (HERE / "out").mkdir(exist_ok=True)
    if "gate" in what:
        run_gate(sys.argv[1])
    if "permit" in what:
        run_permit(sys.argv[1])
    if "analog" in what:
        run_analog(sys.argv[1])
