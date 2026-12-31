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

The real machine (PR 683; machine.py, ports.example.toml):

  python -m ftctl run --ports ports.toml --now --no-pct --dry-run        # open each device read-only and check it
  python -m ftctl run --ports ports.toml --now --no-pct --program part.npz   # a build
  python -m ftctl run --ports ports.toml --now --resume --name build      # PR 510's resume, on the machine
  python -m ftctl stop --name build [--abort]          # stop a build after the layer under way, or now
  python -m ftctl jog piston --ports ports.toml --now --to level        # one stage, through C-38 and K8's checks
  python -m ftctl jog recoater --ports ports.toml --now --home          # home both stages after STAGES ON
  python -m ftctl valve ARGON VENT --ports ports.toml --now --for 60    # bleed the argon line (PR 505's 08a)
  python -m ftctl vent --ports ports.toml --now --no-pct                # the cool-down and the vent after a stop
  python -m ftctl guide on --ports ports.toml --now                     # the guide beam (ABN), emission off
  python -m ftctl lists grid --ports ports.toml --now --show            # A4's grid, point by point with the guide
  python -m ftctl commission chain-proof --ports ports.toml --now --no-di   # a routine, the console asking
  python -m ftctl limits write --ports ports.toml --board-dwell 0.43   # the limits block, read back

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


def _config(a) -> Config:
    """The configuration a build's flags ask for (simulate, run, and the bench commands)."""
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
    if getattr(a, "no_di", False):      # decision 22 open: no RS-485 input module (the Pi node's --no-di)
        cfg.contacts = replace(cfg.contacts, monitored=False)
        print("no RS-485 input module (decision 22): a trip names the open chain, not which contact")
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
    if getattr(a, "no_vent", False):
        cfg.vent_after_build = False
    if getattr(a, "hold", False):                  # issue 490: hold and resume (off by default)
        cfg.hold.enabled = True
    if getattr(a, "ups", False):
        cfg.ups.fitted = True
    return cfg


def _program(a, cfg):
    """The scan program, checked against the laser preset's power: (program, None), or (None, exit code)."""
    prog = load_program(a.program)
    if getattr(a, "laser", None):
        from .lasers import power_check
        pc = power_check(getattr(prog, "meta", None), cfg.laser)
        if not pc["ok"]:
            print(f"refused: the program asks for {pc['max_W']:.0f} W ({', '.join(pc['over'])}) and "
                  f"{cfg.laser.model} gives {pc['limit_W']:.0f} W", file=sys.stderr)
            return None, 2
        if pc["known"]:
            print(f"highest power in the program {pc['max_W']:.0f} W = {pc['use_pct']} % of the laser's maximum")
        if pc["warn"]:
            print(f"warning: {pc['warn']}", file=sys.stderr)
    return prog, None


def _layers(a, prog):
    n = prog.n_layers
    if a.height:
        a.layers = int(round(a.height / prog.layer_mm))
    layers = list(range(min(a.layers or n, n)))
    if getattr(a, "first_layer", None) is not None:       # resume: what the state file left
        layers = [k for k in layers if k >= a.first_layer] if not getattr(a, "layer_list", None) else a.layer_list
    return layers


def _build(a, cfg, prog, layers, m, clock, operator=None):
    """A build on machine m (simulated or real): the envelope, the simulation's injected faults and resume, the run,
    and its summary printed. Returns the exit code: 0 complete, 2 not."""
    out = pathlib.Path(a.out)
    log = BuildLog(out, clock, a.name)
    env = None
    if a.envelope_sha256 and not a.envelope:
        sys.exit("--envelope-sha256 needs --envelope")
    if a.envelope:
        from .envelope import Envelope
        env = Envelope.load(a.envelope, expect_sha256=a.envelope_sha256)
        print(f"envelope {a.envelope}: sha256 {env.digest()}, signed by {env.signer}")
    sup = Supervisor(m, cfg, prog, log, clock, envelope=env, mode=a.mode, operator=operator)
    if (a.fault or getattr(a, "resume_after", None) is not None) and m.world is None:
        sys.exit("--fault and --resume-after are the simulation's")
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
    if operator is not None:
        sup.operator = lambda kind: operator(sup, kind)
    wall = time.time()
    summ = sup.run(layers, startup=not a.no_startup, finish=not a.no_finish,
                   resume_layer=getattr(a, "resume_layer", None), pickup=getattr(a, "pickup", None))
    wall = time.time() - wall
    summ["wall_clock_s"] = round(wall, 2)
    print(json.dumps(summ, indent=1, default=str))
    return 0 if summ["result"] == "complete" else 2


def cmd_simulate(a):
    cfg = _config(a)
    prog, rc = _program(a, cfg)
    if prog is None:
        return rc
    layers = _layers(a, prog)
    clock = SimClock(speed=a.speed)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=a.seed, recorder=getattr(a, "recorder", False))
    m.world.tc_open.update(cfg.thermal.absent_tcs)      # no probe on them: the channel reads open, as on the machine
    return _build(a, cfg, prog, layers, m, clock)


def cmd_resume(a, runner=None):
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
    a.pickup = st.get("pickup")         # where the cut layer's melting stopped: the take-up marks only the rest
    print(f"taking up {sp.name} at layer {k} ({len(st['layers'])} layers left; fault {fault.get('code')}) as "
          f"{a.name}. At the machine: turn the key off and on (unless the chain is open already), then press SAFETY "
          "RESET; nothing moves or heats before that")
    return (runner or cmd_simulate)(a)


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


# ---------------------------------------------------------------------------------------------------- the real machine
def _scan_bed(a) -> str:
    """The scan controller's limits-block bed for the state and bed asked for."""
    return "s2cal" if a.state == "S2" else (a.bed or "d40")


def _ports(a):
    from .machine import load_ports
    return load_ports(a.ports)


def cmd_run(a):
    """A build on the machine the ports file places (machine.py); with every device 'sim', in the simulation.
    --dry-run opens each device read-only and checks it; --resume takes up an ended build, or asks a held one to
    resume, as `resume` does (PR 510)."""
    from .clock import RealClock
    from .machine import Busy, DeviceMissing, PortsError, close_machine, dry_run, is_sim, lock_path, make_machine
    from .machine import _console_prompt
    from .runlock import RunLock
    ports = _ports(a)
    cfg = _config(a)
    if a.dry_run:
        prog, rc = _program(a, cfg)
        if prog is None:
            return rc
        return dry_run(ports, cfg, prog.timing(), bed=_scan_bed(a))
    if a.resume:
        return cmd_resume(a, runner=lambda b: _run_on(ports, b))
    return _run_on(ports, a)


def _run_on(ports, a):
    from .clock import RealClock
    from .machine import DeviceMissing, PortsError, close_machine, is_sim, lock_path, make_machine
    from .machine import _console_prompt
    from .runlock import RunLock
    cfg = _config(a)
    try:
        sim = is_sim(ports, cfg)
    except PortsError as e:
        print(f"the ports file: {e}", file=sys.stderr)
        return 1
    if not sim and (a.program in (None, "synthetic")):
        print("a build on the machine needs --program with the build's NPZ", file=sys.stderr)
        return 1
    prog, rc = _program(a, cfg)
    if prog is None:
        return rc
    layers = _layers(a, prog)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lock = RunLock(lock_path(ports, out, sim))
    if not lock.acquire():
        print(f"the machine is in use: a build or a command holds {lock.path}", file=sys.stderr)
        return 1
    try:
        clock = SimClock(speed=a.speed) if sim else RealClock()
        try:
            m = make_machine(ports, cfg, prog.timing(), clock=clock, seed=a.seed, bed=_scan_bed(a), out_dir=out)
        except (DeviceMissing, PortsError) as e:
            print(f"not started: {e}. Nothing was switched on.", file=sys.stderr)
            return 1
        try:
            return _build(a, cfg, prog, layers, m, clock,
                          operator=None if sim else (lambda sup, kind: _console_prompt(sup, kind, print)))
        finally:
            close_machine(m)
    finally:
        lock.release()


def cmd_stop(a):
    """PR 505's 06e step: stop a running build from the console. It ends after the layer under way (and at once if no
    layer has started); --abort stops it now. A held build is asked to stop, as `resume --stop` does."""
    from .runlock import held_elsewhere, write_durably
    out = pathlib.Path(a.out)
    if not held_elsewhere(out / f"{a.name}.lock"):
        print(f"no build '{a.name}' is running in {out}", file=sys.stderr)
        return 1
    write_durably(out / f"{a.name}-request", "abort\n" if a.abort else "stop\n")
    print(f"asked build '{a.name}' to stop " + ("now" if a.abort else "after the layer under way (now, before its "
                                                                     "first layer)"))
    return 0


def _bench(a, name, **kw):
    from .machine import bench
    cfg = _config(a)
    prog = synthetic(1)
    return bench(_ports(a), cfg, prog, a.out, f"{name}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}",
                 bed=_scan_bed(a), **kw)


def _bench_errors(fn):
    """The bench commands' common failures, as a line and exit code 1."""
    def run(a):
        from .machine import Busy, DeviceMissing, PortsError
        try:
            return fn(a)
        except (Busy, DeviceMissing, PortsError) as e:
            print(f"{a.cmd}: {e}. Nothing was switched on." if not isinstance(e, Busy) else f"{a.cmd}: {e}",
                  file=sys.stderr)
            return 1
    return run


def _yes(q: str) -> bool:
    return input(q + "[y/N] ").strip().lower() in ("y", "yes")


@_bench_errors
def cmd_jog(a):
    from .machine import jog
    with _bench(a, "jog", enable_piston=True) as sup:
        return jog(sup, a.axis, to=a.to, by=a.by, home=a.home, speed=a.speed, lid_open=a.lid_open, dose=a.dose,
                   confirm=_yes)


@_bench_errors
def cmd_valve(a):
    from .machine import valve
    with _bench(a, "valve") as sup:
        return valve(sup, a.names, a.seconds)


@_bench_errors
def cmd_vent(a):
    from .machine import vent
    a.no_vent = False
    with _bench(a, "vent") as sup:
        return vent(sup)


@_bench_errors
def cmd_guide(a):
    from .machine import guide
    with _bench(a, "guide", connect=False) as sup:
        return guide(sup, a.state_ == "on")


@_bench_errors
def cmd_lists(a):
    from .machine import lists
    with _bench(a, "lists") as sup:
        return lists(sup, a.figure, half_mm=a.half, n=a.n, center=tuple(a.center), show=a.show)


@_bench_errors
def cmd_commission(a):
    from .machine import commission, routines
    if a.routine not in routines():
        print(f"commission: no routine {a.routine!r}; they are {', '.join(routines())}", file=sys.stderr)
        return 1
    with _bench(a, f"commission-{a.routine}", enable_piston=True) as sup:
        return commission(sup, a.routine)


@_bench_errors
def cmd_limits(a):
    from .machine import limits_read, limits_write
    cfg = _config(a)
    timing = synthetic(1).timing()
    if a.action == "read":
        return limits_read(_ports(a), cfg, timing)
    if a.board_dwell is None:
        print("limits write needs --board-dwell S: the board's own gate-on time limit as measured (bring-up step 8)",
              file=sys.stderr)
        return 1
    return limits_write(_ports(a), cfg, timing, a.board_dwell)


def _machine_args(s, ports_required=True):
    """The flags every command on the machine takes: where the devices are, and which machine it is."""
    s.add_argument("--ports", required=ports_required, help="the ports file (TOML; ports.example.toml)")
    s.add_argument("--state", default="FT-1", choices=("S2", "FT-0", "FT-1", "FT-1V"))
    s.add_argument("--bed", default=None, choices=("t3", "d40", "d25", "v40"))
    s.add_argument("--now", action="store_true", help="FT-1 as bought under the $35,000 cap (Config.now_set)")
    s.add_argument("--no-pct", action="store_true", help="no percent O2 sensor (decision 5 open): a timed vent")
    s.add_argument("--no-di", action="store_true", help="no RS-485 input module (decision 22 open)")
    s.add_argument("--absent-tc", action="append", choices=("window", "beam_tube", "box_air", "stage"),
                   help="a monitoring thermocouple with no probe yet (C-01). Repeat for more")
    s.add_argument("--out", default="/tmp/ft-control/machine", help="where the logs go")


def _hold_args(s):
    s.add_argument("--hold", action="store_true", help="hold and resume on (issue 490; Config.hold, off by default)")
    s.add_argument("--resume-after", type=float, default=None,
                   help="the simulated operator clears the injected faults and resumes this many s into each hold")
    s.add_argument("--ups", action="store_true", help="the controls on a UPS: its on-battery contact is POWER_LOST")
    s.add_argument("--recorder", action="store_true", help="the simulated PicoScope: <name>-scope.h5")
    s.add_argument("--now", action="store_true", help="FT-1 as bought under the $35,000 cap (issue 544; "
                                                     "Config.now_set): the screw piston and the used X-LSM150A")


def build_parser() -> argparse.ArgumentParser:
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
    # the real machine (PR 683; machine.py)
    from .machine import VALVE_MAX_S, VALVES, routines
    r = sub.add_parser("run", help="a build on the machine the ports file places; --dry-run opens and checks each "
                                   "device and switches nothing on")
    _machine_args(r)
    r.add_argument("--dry-run", action="store_true", help="open every device read-only and check it as the start "
                                                          "would; exit 1 naming a device that doesn't answer")
    r.add_argument("--resume", action="store_true", help="take up an ended build from its state file, or ask a held "
                                                         "one to resume (PR 510's resume)")
    r.add_argument("--inspected", action="store_true", help="with --resume: the plate and the layer were inspected")
    r.add_argument("--program", default=None, help="the build's NPZ ('synthetic' only in the simulation)")
    r.add_argument("--layers", type=int, default=0, help="the first N layers (0: all)")
    r.add_argument("--height", type=float, default=0.0, help="build height in mm (overrides --layers)")
    r.add_argument("--name", default="build")
    r.add_argument("--speed", type=float, default=0.0, help="the simulation's speed, with 'sim' ports")
    r.add_argument("--seed", type=int, default=1, help="the simulation's seed, with 'sim' ports")
    r.add_argument("--no-vent", action="store_true")
    r.add_argument("--hold", action="store_true", help="hold and resume on (Config.hold)")
    r.add_argument("--ups", action="store_true", help="the controls on a UPS")
    r.add_argument("--envelope", default=None)
    r.add_argument("--envelope-sha256", default=None)
    r.add_argument("--mode", type=int, default=0, choices=(0, 1, 2))
    r.add_argument("--laser", default=None, help="a laser preset from ftctl.lasers")
    r.set_defaults(fn=cmd_run, stop=False, no_startup=False, no_finish=False, loop=False, low_between_scans=False,
                   fault=None, resume_after=None, recorder=False)
    st = sub.add_parser("stop", help="stop a running build: after the layer under way, or now with --abort")
    st.add_argument("--out", default="/tmp/ft-control/machine")
    st.add_argument("--name", default="build")
    st.add_argument("--abort", action="store_true", help="now, not after the layer under way")
    st.set_defaults(fn=cmd_stop)
    j = sub.add_parser("jog", help="move one stage through the supervisor's checks (C-38, K8)")
    _machine_args(j)
    j.add_argument("axis", choices=("piston", "recoater"))
    jg = j.add_mutually_exclusive_group()
    jg.add_argument("--to", help="mm in the stage's frame, or a name: the piston's bottom, level or top; the "
                                 "recoater's left (the hopper's fill position) or right")
    jg.add_argument("--by", type=float, help="mm from where it is")
    jg.add_argument("--home", action="store_true", help="home both stages (after STAGES ON); the lid closed")
    jg.add_argument("--dose", action="store_true", help="the recoater: a manual dosing stroke from the left park")
    j.add_argument("--speed", type=float, default=None, help="mm/s (default 5; the stage caps it)")
    j.add_argument("--lid-open", action="store_true",
                   help="PR 505's 07a, 07c, 07d and 07e steps: move with the lid open, from IDLE and cold, at 2 mm/s "
                        "at most, after a yes to 'hands out of the box?' (an exception to C-38, for Sterling)")
    j.set_defaults(fn=cmd_jog)
    v = sub.add_parser("valve", help="open gas valves for a time, then shut them (PR 505's 08a and 06f bleed)")
    _machine_args(v)
    v.add_argument("names", nargs="+", choices=VALVES)
    v.add_argument("--for", dest="seconds", type=float, required=True, help=f"seconds (at most {VALVE_MAX_S:g})")
    v.set_defaults(fn=cmd_valve)
    ve = sub.add_parser("vent", help="the cool-down and the vent after a safe stop (PR 505's 06a)")
    _machine_args(ve)
    ve.set_defaults(fn=cmd_vent)
    gu = sub.add_parser("guide", help="the guide beam on or off, the laser's emission off (PR 505's 06d)")
    _machine_args(gu)
    gu.add_argument("state_", metavar="on|off", choices=("on", "off"))
    gu.set_defaults(fn=cmd_guide)
    li = sub.add_parser("lists", help="A4's guide-beam square and grid (PR 505's 06d): checked as lists; --show puts "
                                      "the guide beam on each point in turn")
    _machine_args(li)
    li.add_argument("figure", choices=("square", "grid"))
    li.add_argument("--half", type=float, default=20.0, help="half the figure's width, mm (A4: +-20)")
    li.add_argument("--n", type=int, default=5, help="the grid's nodes a side (A4: 5)")
    li.add_argument("--center", type=float, nargs=2, default=(0.0, 0.0), metavar=("X", "Y"))
    li.add_argument("--show", action="store_true", help="GOTO each point with the guide beam on (the laser's "
                                                        "emission off, the controller not armed)")
    li.set_defaults(fn=cmd_lists)
    co = sub.add_parser("commission", help="a commissioning routine, with the console for what it asks")
    _machine_args(co)
    co.add_argument("routine", help=", ".join(routines()))
    co.set_defaults(fn=cmd_commission)
    lm = sub.add_parser("limits", help="the scan controller's limits block: read it, or write it with the board's "
                                       "measured gate-on time limit (the SERVICE jumper fitted)")
    _machine_args(lm)
    lm.add_argument("action", choices=("read", "write"))
    lm.add_argument("--board-dwell", type=float, default=None,
                    help="the board's own gate-on time limit, s, as measured with JP2 as fitted (bring-up step 8)")
    lm.set_defaults(fn=cmd_limits)
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
