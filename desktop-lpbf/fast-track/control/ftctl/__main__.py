"""Command line.

  python -m ftctl simulate --layers 20                 # simulated build of the first 20 layers of the scan program
  python -m ftctl simulate --height 2 --no-vent        # a 2 mm build, left hot under argon at the end
  python -m ftctl simulate --layers 20 --fault o2_leak@layer5
  python -m ftctl simulate --layers 5 --state FT-1 --bed t3   # the T3 bed's field, parks and pulse
  python -m ftctl info                                 # the scan program's layers and planned list times
  python -m ftctl interlock                            # exhaustive check of the hard-wired safety chain model
  python -m ftctl interlock --bought                   # the same for each bought safety relay and laser interlock
  python -m ftctl lasers                               # laser options and what each needs (issue #392)
  python -m ftctl simulate --layers 5 --laser ylr-300-ac   # a simulated build with a laser preset
  python -m ftctl envelope --signer "NAME" --out env.json   # a starting closed-loop envelope: the recipe +- 10 %
  python -m ftctl simulate --layers 20 --envelope env.json  # the recipe checked against it before every layer
  python -m ftctl simulate --layers 8 --hold --resume-after 300 --fault lid_open@layer3   # held, cleared, resumed
  python -m ftctl simulate --layers 8 --ups --fault power_cut@layer3     # the UPS's on-battery contact: POWER_LOST
  python -m ftctl resume --out /tmp/ft-control/sim --name build   # a held build: ask it to resume; an ended one:
                                                                  # take it up again from its state file (issue 490)

Run from desktop-lpbf/fast-track/control (or put that folder on PYTHONPATH).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
from dataclasses import replace

from .clock import SimClock
from .config import Config
from .hw.sim import make_sim_machine
from .logger import BuildLog
from .scanprog import find_program, layer_time, load_npz, synthetic
from .supervisor import Supervisor

FAULTS = {
    # name: (description, function(world))
    "o2_leak": ("lid gasket leak of 0.5 L/min of air", lambda w: setattr(w, "extra_leak_Lpm", 0.5)),
    "lid_open": ("lid opened (both lid-switch channels)", lambda w: setattr(w, "lid_closed", False)),
    "estop": ("E-stop pressed", lambda w: setattr(w, "estop_ok", False)),
    "stage_stall": ("piston stalls on its next move (Zaber FS)", lambda w: setattr(w.axes["piston"], "stall_next", True)),
    "tc_open": ("plate thermocouple open", lambda w: w.tc_open.add("plate")),
    "ssr_short": ("plate SSR fails shorted (heaters full on)", lambda w: w.heater_stuck_on.add("plate")),
    "back_reflection": ("laser reports high back reflection (STA bit 3)", lambda w: setattr(w, "laser_bits", 1 << 3)),
    "cover_slide": ("cover slide fouled: 8 % of the beam absorbed at the window", lambda w: setattr(w, "cover_slide_fouling", 0.08)),
    "room_o2": ("room O2 falls to 19.0 %", lambda w: setattr(w, "room_o2_pct", 19.0)),
    # #426, with --loop
    "blower": ("the loop's blower stops (--loop)", lambda w: setattr(w, "blower_failed", True)),
    "loop_blocked": ("no flow across the nozzle with the blower on (--loop)", lambda w: setattr(w, "loop_blocked", True)),
    "hose_off": ("a loop hose comes off: the box open to the room (--loop)", lambda w: setattr(w, "hose_off", True)),
    "dryer": ("the loop's dryer is spent: water climbs, H2O_HIGH warns (--loop)",
              lambda w: setattr(w, "dryer_spent", True)),
    "suction": ("a hose off on the blower's suction side: the blower pumps room air in, O2_HIGH (--loop)",
                lambda w: setattr(w, "suction_open", True)),
    # issue 490
    "tube_off": ("the beam tube taken off (its switch)", lambda w: setattr(w, "tube_closed", False)),
    "key_off": ("the key turned off", lambda w: setattr(w, "key_on", False)),
    "water": ("the loop's flow lost (a flow switch opens K6)", lambda w: setattr(w, "water_ok", False)),
    "leak": ("water in the drip tray: the leak detector opens K6 and drops the pump", lambda w: setattr(w, "leak", True)),
    "loop_warm": ("the loop's supply at 26 C (the loop SOLO's high alarm)", lambda w: setattr(w, "loop_supply_C", 26.0)),
    "humid": ("the room at 95 % RH: its dew point over the loop's supply",
              lambda w: (setattr(w, "room_rh_pct", 95.0), setattr(w, "loop_supply_C", 20.6))),
    "power_cut": ("the mains off (with --ups: the controls on the UPS)", lambda w: setattr(w, "mains", False)),
    "piston_drag": ("the piston's drag up to 70 N (fines in the gap)", lambda w: setattr(w.axes["piston"], "load_N", 70.0)),
    "piston_jam": ("the piston's drag up to 95 N", lambda w: setattr(w.axes["piston"], "load_N", 95.0)),
    "blade_hit": ("the blade hits a part on its next stroke (+12 N)",
                  lambda w: setattr(w.axes["recoater"], "bump_next_N", 12.0)),
    "spread_bump": ("the next spread's frame shows a bump", lambda w: setattr(w, "spread_defect", ("bump", 1))),
    "spread_bare": ("the next two spreads' frames show a bare patch", lambda w: setattr(w, "spread_defect", ("bare", 2))),
    # issue 544, with --now (the screw piston and the used X-LSM150A)
    "piston_bind": ("the screw piston's drag up to 220 N: the scale lags past its stop (--now)",
                    lambda w: setattr(w.axes["piston"], "load_N", 220.0)),
    "recoater_slip": ("the X-LSM150A slips 20 full steps on its next stroke: the drift check finds it (--now)",
                      lambda w: setattr(w.axes["recoater"], "slip_next_um", 61.0)),
}
# What the simulated operator undoes before a resume (simulate --hold --resume-after S)
CLEAR = {
    "lid_open": lambda w: setattr(w, "lid_closed", True), "estop": lambda w: setattr(w, "estop_ok", True),
    "tube_off": lambda w: setattr(w, "tube_closed", True), "key_off": lambda w: setattr(w, "key_on", True),
    "water": lambda w: setattr(w, "water_ok", True), "leak": lambda w: setattr(w, "leak", False),
    "loop_warm": lambda w: setattr(w, "loop_supply_C", 22.0), "o2_leak": lambda w: setattr(w, "extra_leak_Lpm", 0.0),
    "humid": lambda w: setattr(w, "room_rh_pct", 45.0), "power_cut": lambda w: setattr(w, "mains", True),
    "piston_jam": lambda w: setattr(w.axes["piston"], "load_N", 23.0),
    "piston_drag": lambda w: setattr(w.axes["piston"], "load_N", 23.0),
    "piston_bind": lambda w: setattr(w.axes["piston"], "load_N", 23.0),
    "back_reflection": lambda w: setattr(w, "laser_bits", 0),
}


def load_program(arg):
    if arg == "synthetic":
        return synthetic(30)
    p = find_program(arg)
    if p is None:
        print("no scan program found; using a synthetic 10 x 10 mm square", file=sys.stderr)
        return synthetic(100)
    return load_npz(p)


def cmd_simulate(a):
    cfg = Config().for_state(a.state, a.bed)
    if getattr(a, "now", False):                   # issue 544: FT-1 as bought under the $35,000 cap
        cfg = cfg.now_set()
        print("the $35,000 cap's FT-1: the BYU-built screw piston, the used X-LSM150A (26 mm/s, drift check every "
              f"{cfg.rehome.every_layers} layers), no layer camera, no PicoScope, the chiller")
    if getattr(a, "loop", False):
        cfg = cfg.with_loop()
        g = cfg.gas
        print(f"recirculating loop: bleed {g.bleed_Lpm:g} L/min, boost {g.purge_flow_Lpm:g} L/min above "
              f"{g.boost_on_ppm:g} ppm O2")
    if getattr(a, "no_pct", False):     # issue 544: G6 waits under the $35,000 cap
        cfg.gas = replace(cfg.gas, pct_fitted=False)
        g = cfg.gas
        print(f"no percent O2 sensor: the trace cell opens {g.timed_trace_open_s():.0f} s into the purge; "
              f"the vent is timed, {g.timed_vent_s() / 60:.0f} min")
    if getattr(a, "absent_tc", None):  # C-01: channels with no probe yet; the simulated ones read open too
        cfg.thermal = replace(cfg.thermal, absent_tcs=tuple(a.absent_tc))
        print(f"thermocouple(s) marked absent: {', '.join(a.absent_tc)} (their channels read open)")
    if getattr(a, "low_between_scans", False):
        cfg.argon_low_between_scans = True
    if getattr(a, "laser", None):
        from .lasers import preset
        cfg.laser = preset(a.laser)
        print(f"laser preset: {cfg.laser.model}, {cfg.laser.p_max_W:.0f} W")
    print(f"scan field {cfg.scan_field.describe()}; vibrator pulse {cfg.motion.dose_s} s")
    if a.no_vent:
        cfg.vent_after_build = False
    if getattr(a, "hold", False):                  # issue 490: hold and resume (off by default)
        cfg.hold.enabled = True
    if getattr(a, "ups", False):
        cfg.ups.fitted = True
    prog = load_program(a.program)
    if getattr(a, "laser", None):
        from .lasers import power_check
        pc = power_check(getattr(prog, "meta", None), cfg.laser)
        if not pc["ok"]:
            print(f"refused: the program asks for {pc['max_W']:.0f} W ({', '.join(pc['over'])}) and "
                  f"{cfg.laser.model} gives {pc['limit_W']:.0f} W", file=sys.stderr)
            return 2
        if pc["known"]:
            print(f"highest power in the program {pc['max_W']:.0f} W = {pc['use_pct']} % of the laser's maximum")
        if pc["warn"]:
            print(f"warning: {pc['warn']}", file=sys.stderr)
    n = prog.n_layers
    if a.height:
        a.layers = int(round(a.height / prog.layer_mm))
    layers = list(range(min(a.layers or n, n)))
    if getattr(a, "first_layer", None) is not None:       # resume: what the state file left
        layers = [k for k in layers if k >= a.first_layer] if not getattr(a, "layer_list", None) else a.layer_list
    clock = SimClock(speed=a.speed)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=a.seed, recorder=getattr(a, "recorder", False))
    m.world.tc_open.update(cfg.thermal.absent_tcs)      # no probe on them: the channel reads open, as on the machine
    out = pathlib.Path(a.out)
    log = BuildLog(out, clock, a.name)
    env = None
    if a.envelope_sha256 and not a.envelope:
        sys.exit("--envelope-sha256 needs --envelope")
    if a.envelope:
        from .envelope import Envelope
        env = Envelope.load(a.envelope, expect_sha256=a.envelope_sha256)
        print(f"envelope {a.envelope}: sha256 {env.digest()}, signed by {env.signer}")
    sup = Supervisor(m, cfg, prog, log, clock, envelope=env, mode=a.mode)
    for spec in a.fault or []:
        name, _, when = spec.partition("@")
        desc, fn = FAULTS[name]
        if when.startswith("layer"):
            m.world.on_layer(int(when[5:]), fn)
        else:
            m.world.at(float(when or 0), fn)
        print(f"fault scheduled: {desc} at {when}")
    if getattr(a, "resume_after", None) is not None:
        names = [spec.partition("@")[0] for spec in a.fault or []]

        def resume():
            for n in names:
                if n in CLEAR:
                    CLEAR[n](m.world)
            m.world.press_pump_start()
            sup.request_resume()

        m.world.resume_hooks.append(resume)
        m.world.auto_resume_s = a.resume_after
    wall = time.time()
    summ = sup.run(layers, startup=not a.no_startup, finish=not a.no_finish,
                   resume_layer=getattr(a, "resume_layer", None))
    wall = time.time() - wall
    summ["wall_clock_s"] = round(wall, 2)
    print(json.dumps(summ, indent=1, default=str))
    return 0 if summ["result"] == "complete" else 2


def cmd_resume(a):
    """Issue 490. A build held (its state file says 'held') by a supervisor that is still running: write 'resume' (or
    'stop') to its request file, which that supervisor reads in its hold; the resume is then finished at the machine
    (the key off and on, SAFETY RESET). A build whose supervisor is gone ('ended'; or 'running', 'held' or 'starting'
    with nobody holding its <name>.lock: a crash, or a power cut that took the computer down, runlock.py): take it up
    again from the layer it was on, in a new run named <name>-r<N> (here in the simulation; on the machine the same
    Supervisor.run(layers, resume_layer=k)), once: the state file is marked taken_up_by under the build's lock, so a
    second resume refuses (issue 490 review). HOLD_TIMEOUT ends are never taken up; BACK_REFLECTION ends and a layer
    that reached Hold.max_per_layer only with --inspected."""
    from .runlock import RunLock, held_elsewhere, write_durably
    out = pathlib.Path(a.out)
    sp = out / f"{a.name}-state.json"
    if not sp.exists():
        print(f"no state file {sp}", file=sys.stderr)
        return 2
    st = json.loads(sp.read_text())
    status = st.get("status")
    if held_elsewhere(out / f"{a.name}.lock"):
        if status == "held":
            write_durably(out / f"{a.name}-request", "stop\n" if a.stop else "resume\n")
            print(f"asked the supervisor holding layer {st['next_layer']} to {'stop' if a.stop else 'resume'}" +
                  ("" if a.stop else ". At the machine: turn the key off and on (unless the chain is open already), "
                   "then press SAFETY RESET; it then purges, heats and homes, and asks for LASER START"))
        else:
            print(f"build '{a.name}' is running ({status}): nothing to resume")
        return 0
    lock = RunLock(out / f"{a.name}.lock")
    if not lock.acquire():
        print(f"build '{a.name}' is being taken up by another command", file=sys.stderr)
        return 1
    try:
        st = json.loads(sp.read_text())                  # again, under the lock
        status = st.get("status")
        if st.get("taken_up_by"):
            print(f"build '{a.name}' was taken up already, as {st['taken_up_by']} (python -m ftctl resume --name "
                  f"{st['taken_up_by']})", file=sys.stderr)
            return 1
        if status in ("running", "held", "starting"):
            print(f"build '{a.name}' was {status} when its supervisor stopped (a crash, or a power cut that took the "
                  "computer down)" + (": it never reached its first layer" if status == "starting" else ""))
            status = "ended"
        if status != "ended" or st.get("next_layer") is None:
            print(f"the build's state is '{status}': nothing to resume")
            return 0
        if a.stop:
            print("the build has already ended")
            return 0
        fault = st.get("fault") or {}
        if fault.get("final"):
            print(f"build '{a.name}' ended on {fault.get('code')} ({fault.get('message')}): it isn't taken up; "
                  "start a new build", file=sys.stderr)
            return 1
        if fault.get("inspect") and not a.inspected:
            print(f"build '{a.name}' ended on {fault.get('code')} ({fault.get('message')}): inspect the plate and "
                  "the layer first, then resume with --inspected", file=sys.stderr)
            return 1
        k = int(st["next_layer"])
        n = 1
        while (out / f"{a.name}-r{n}-state.json").exists():
            n += 1
        st["taken_up_by"] = f"{a.name}-r{n}"
        st["taken_up_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        write_durably(sp, json.dumps(st, indent=1, default=str))
    finally:
        lock.release()
    src = pathlib.Path(str(st.get("program", "")))
    a.program = a.program or (str(src) if src.suffix == ".npz" and src.exists() else "synthetic")
    a.name, a.layers, a.height = f"{a.name}-r{n}", max(st["layers"]) + 1, 0.0
    a.first_layer, a.layer_list, a.resume_layer = k, [int(x) for x in st["layers"]], k
    print(f"taking up {sp.name} at layer {k} ({len(st['layers'])} layers left; fault {fault.get('code')}) as "
          f"{a.name}. At the machine: turn the key off and on (unless the chain is open already), then press SAFETY "
          "RESET; nothing moves or heats before that")
    return cmd_simulate(a)


def cmd_envelope(a):
    """A starting envelope from the recipe (each part's power and speed +- margin, per kind), for a person to edit
    and sign: a signer is required, and the file carries its sha256."""
    from .envelope import from_program
    prog = load_program(a.program)
    env = from_program(prog, margin=a.margin, actions=tuple(a.actions.split(",")) if a.actions else (),
                       max_extra_dwell_s=a.max_dwell, max_mode=a.max_mode, signer=a.signer,
                       signed_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()))
    h = env.save(a.out)
    print(f"wrote {a.out}: {len(env.regions)} regions, actions {list(env.actions)}, mode <= {env.max_mode}, "
          f"signed by {env.signer}, sha256 {h}")
    return 0


def cmd_info(a):
    prog = load_program(a.program)
    tm = prog.timing()
    print(f"{prog.source}: {prog.n_layers} layers of {prog.layer_mm * 1000:.0f} um, {len(prog.segs)} vectors")
    tot = 0.0
    for k in list(range(min(prog.n_layers, a.layers))):
        lt = layer_time(prog.layer(k), tm)
        tot += lt["t_list"]
        print(f"layer {k:4d}: {lt['n_mark']:4d} marks, {lt['n_jump']:4d} jumps, list {lt['t_list']:.3f} s, laser on "
              f"{lt['t_laser_on']:.3f} s, {lt['energy_J']:.0f} J")
    print(f"total list time of the first {a.layers} layers: {tot:.1f} s")


def cmd_study_dwell(a):
    from .studies import dwell_study, dwell_at_conductance
    prog = load_program(a.program)
    if a.g_pb is not None:
        out = a.out.replace("dwell-study.csv", "dwell-study-fe.csv") if a.out.endswith("dwell-study.csv") else a.out
        rows = dwell_at_conductance(prog, a.g_pb, out, a.layers)
    else:
        rows = dwell_study(prog, a.out, a.layers)
    keys = ["band_K", "plate_block_WK", "absorptivity", "block_offset_K", "argon_low_in_dwell", "result", "period_s",
            "dwell_share", "plate_max_C", "mean_absorbed_W", "build_10mm_h", "build_15mm_h", "argon_15mm_m3"]
    print(" | ".join(keys))
    for r in rows:
        print(" | ".join(str(r.get(k, "")) for k in keys))


def cmd_plot(a):
    from .plots import figure
    prog = load_program(a.program)
    n = int(round(a.height / prog.layer_mm))
    s = figure(prog, n, a.out)
    print(f"wrote {a.out}: {s['layers_done']} layers, {s['times_s']['total_s'] / 3600:.2f} h")


def cmd_interlock(a):
    if getattr(a, "bought", False):
        from .interlock_bought import report
    else:
        from .interlock import report
    print(report())


def cmd_lasers(a):
    from .lasers import report
    print(report())


def _hold_args(s):
    s.add_argument("--hold", action="store_true", help="hold and resume on (issue 490; Config.hold, off by default)")
    s.add_argument("--resume-after", type=float, default=None,
                   help="the simulated operator clears the injected faults and resumes this many s into each hold")
    s.add_argument("--ups", action="store_true", help="the controls on a UPS: its on-battery contact is POWER_LOST")
    s.add_argument("--recorder", action="store_true", help="the simulated PicoScope: <name>-scope.h5")
    s.add_argument("--now", action="store_true", help="FT-1 as bought under the $35,000 cap (issue 544; "
                                                     "Config.now_set): the screw piston and the used X-LSM150A")


def main(argv=None):
    p = argparse.ArgumentParser(prog="ftctl")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("simulate")
    s.add_argument("--layers", type=int, default=20)
    s.add_argument("--state", default="FT-1", choices=("S2", "FT-0", "FT-1", "FT-1V"),
                   help="sets the scan field (and FT-1V's stage); the recipe must lie inside it")
    s.add_argument("--bed", default=None, choices=("t3", "d40", "d25", "v40"), help="FT-1's bed (default d40; v40: the tall Ø40, issue 544)")
    s.add_argument("--height", type=float, default=0.0, help="build height in mm (overrides --layers)")
    s.add_argument("--program", default=None, help="NPZ path, or 'synthetic'; default: the process worker's file")
    s.add_argument("--out", default="/tmp/ft-control/sim")
    s.add_argument("--name", default="build")
    s.add_argument("--speed", type=float, default=0.0, help="0 = as fast as possible, N = N x real time")
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--no-startup", action="store_true")
    s.add_argument("--no-finish", action="store_true", help="stop hot under argon after the last layer")
    s.add_argument("--no-vent", action="store_true")
    s.add_argument("--loop", action="store_true", help="the recirculating loop fitted (#426): blower, bleed and boost")
    s.add_argument("--no-pct", action="store_true",
                   help="no percent O2 sensor on the exhaust (G6 waits under the $35,000 cap, issue 544): the trace "
                        "cell opens on time and the vent is timed")
    s.add_argument("--absent-tc", action="append", choices=("window", "beam_tube", "box_air", "stage"),
                   help="a monitoring thermocouple with no probe yet (C-01; Thermal.absent_tcs): not read, and its "
                        "simulated channel reads open. Repeat for more")
    s.add_argument("--low-between-scans", action="store_true",
                   help="once-through: low argon flow whenever the laser is off (#426)")
    s.add_argument("--fault", action="append", help=f"NAME@T or NAME@layerK; names: {', '.join(FAULTS)}")
    s.add_argument("--envelope", default=None, help="a signed envelope (JSON): the recipe is checked against it")
    s.add_argument("--envelope-sha256", default=None,
                   help="the envelope's sha256 as the signer recorded it elsewhere; a file that differs is refused")
    s.add_argument("--mode", type=int, default=0, choices=(0, 1, 2),
                   help="closed-loop mode 0-2 (needs --envelope; no planner here)")
    s.add_argument("--laser", default=None,
                   help="a laser preset from ftctl.lasers (e.g. ylr-300-ac); default: config.Laser (YLR-400-SM-EOS)")
    _hold_args(s)
    s.set_defaults(fn=cmd_simulate)
    rs = sub.add_parser("resume", help="ask a held build to resume (or stop), or take an ended one up again")
    rs.add_argument("--out", default="/tmp/ft-control/sim")
    rs.add_argument("--name", default="build")
    rs.add_argument("--stop", action="store_true", help="end a held build instead")
    rs.add_argument("--inspected", action="store_true",
                    help="the plate and the layer were inspected: take up a build that ended on BACK_REFLECTION or "
                         "on a layer held Hold.max_per_layer times")
    rs.add_argument("--program", default=None, help="the build's NPZ (default: the one in the state file)")
    for k, v in dict(state="FT-1", bed=None, speed=0.0, seed=1, no_startup=False, no_finish=True, no_vent=False,
                     loop=False, low_between_scans=False, fault=None, envelope=None, envelope_sha256=None, mode=0,
                     laser=None).items():
        rs.set_defaults(**{k: v})
    _hold_args(rs)
    rs.set_defaults(fn=cmd_resume)
    e = sub.add_parser("envelope", help="write a starting closed-loop envelope from the recipe")
    e.add_argument("--program", default=None)
    e.add_argument("--signer", required=True, help="the person who sets the envelope")
    e.add_argument("--margin", type=float, default=0.10, help="power and speed bands: the recipe +- this fraction")
    e.add_argument("--actions", default="", help="comma list of power,speed,remelt,dwell,respread,skip_part")
    e.add_argument("--max-dwell", type=float, default=0.0, help="the longest extra dwell a planner may add, s")
    e.add_argument("--max-mode", type=int, default=0, choices=(0, 1, 2, 3))
    e.add_argument("--out", default="envelope.json")
    e.set_defaults(fn=cmd_envelope)
    i = sub.add_parser("info")
    i.add_argument("--program", default=None)
    i.add_argument("--layers", type=int, default=5)
    i.set_defaults(fn=cmd_info)
    d = sub.add_parser("study-dwell", help="sweep the dwell band, plate-block conductance and absorptivity")
    d.add_argument("--program", default=None)
    d.add_argument("--layers", type=int, default=67)
    d.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parents[1] / "out" / "dwell-study.csv"))
    d.add_argument("--g-pb", type=float, default=None,
                   help="run the bands and block offsets at this plate-to-block conductance (W/K), e.g. the thermal FEA's; "
                        "writes out/dwell-study-fe.csv")
    d.set_defaults(fn=cmd_study_dwell)
    pl = sub.add_parser("plot", help="figure of one simulated build")
    pl.add_argument("--program", default=None)
    pl.add_argument("--height", type=float, default=2.0)
    pl.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parents[1] / "img" / "sim-build-2mm.png"))
    pl.set_defaults(fn=cmd_plot)
    il = sub.add_parser("interlock")
    il.add_argument("--bought", action="store_true", help="each bought safety relay with each laser interlock type")
    il.set_defaults(fn=cmd_interlock)
    la = sub.add_parser("lasers", help="laser options, their presets and what ftctl needs for each")
    la.set_defaults(fn=cmd_lasers)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
