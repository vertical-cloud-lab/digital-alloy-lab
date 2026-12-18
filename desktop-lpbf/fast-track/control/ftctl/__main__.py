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
    if getattr(a, "low_between_scans", False):
        cfg.argon_low_between_scans = True
    if getattr(a, "laser", None):
        from .lasers import preset
        cfg.laser = preset(a.laser)
        print(f"laser preset: {cfg.laser.model}, {cfg.laser.p_max_W:.0f} W")
    print(f"scan field {cfg.scan_field.describe()}; vibrator pulse {cfg.motion.dose_s} s")
    if a.no_vent:
        cfg.vent_after_build = False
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
    clock = SimClock(speed=a.speed)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=a.seed)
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
    wall = time.time()
    summ = sup.run(layers, startup=not a.no_startup, finish=not a.no_finish)
    wall = time.time() - wall
    summ["wall_clock_s"] = round(wall, 2)
    print(json.dumps(summ, indent=1, default=str))
    return 0 if summ["result"] == "complete" else 2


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
    s.set_defaults(fn=cmd_simulate)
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
