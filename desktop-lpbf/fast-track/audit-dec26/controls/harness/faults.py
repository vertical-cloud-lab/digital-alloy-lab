"""Fault injection on the joined rig (rig.py): lost USB, stale sensors, stuck valves, a crash in the middle of a
layer, and a restart. Each case is one machine and one build of six layers of the committed coupon program (the first
six layers the controller accepts), with one thing going wrong at a stated moment.

    python faults.py [case ...] [--control <control folder>] [--tag pr556] [--jobs 4]

Writes out/faults-<tag>.json (every case in full) and out/faults-<tag>.md (the table).
"""
import argparse
import json
import os
import multiprocessing
import pathlib
import sys
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rig  # noqa: E402

PROGRAM = "/tmp/wt/pr556/desktop-lpbf/fast-track/process/out/build_first_coupons_15mm.npz"
LAYERS = [0, 1, 2, 5, 10, 15]            # the first six layers of the coupon program that the controller accepts
CELL = rig.CELL


# ------------------------------------------------------------------------------------------------ when
def in_list(n, dt):
    """dt seconds into the n-th list of the build (1-based)."""
    return lambda r: (r.lists_started == n and r.sup is not None and r.sup.scanning
                      and r.clock.now() - r.t_list_start >= dt)


def between(n):
    """After the n-th list has ended and before the next starts (the recoat)."""
    return lambda r: (r.lists_started == n and r.sup is not None and not r.sup.scanning
                      and not r.board.get("busy") and r.sup.sm.state.name in ("SPREAD", "PLATE_STEP", "RECOAT_RETURN"))


def in_state(name, dt=0.0):
    def pred(r):
        if r.sup is None or r.sup.sm.state.name != name:
            r._t_state = None
            return False
        if getattr(r, "_t_state", None) is None:
            r._t_state = r.clock.now()
        return r.clock.now() - r._t_state >= dt
    return pred


def mark(r, text):
    b = r.board
    r.inj = dict(t=r.clock.now(), text=text, gate_out=b.get("gate_final_cells"), gate_req=b.get("gate_req_cells"),
                 blocked=b.get("blocked_cells"), lists=r.lists_started, o2=r.w.o2,
                 layers_done=len(r.log_events("layer")) if hasattr(r, "log") else None)
    r.note("INJECT: " + text)


# ------------------------------------------------------------------------------------------------ the cases
def c_baseline(r):
    pass


def c_usb_scan_mid(r):
    def f(r):
        mark(r, "the scan board's USB cable is pulled, 1.0 s into the 3rd list")
        r.usb_scan = False
        r.board.set("usb", 0)
    r.when(in_list(3, 1.0), f)


def c_usb_scan_between(r):
    def f(r):
        mark(r, "the scan board's USB cable is pulled during the recoat after the 2nd list")
        r.usb_scan = False
        r.board.set("usb", 0)
    r.when(between(2), f)


def c_usb_beat_mid(r):
    def f(r):
        mark(r, "the beat Pico's USB cable is pulled, 1.0 s into the 3rd list")
        r.usb_beat = False
    r.when(in_list(3, 1.0), f)


def c_usb_beat_between(r):
    def f(r):
        mark(r, "the beat Pico's USB cable is pulled during the recoat after the 2nd list")
        r.usb_beat = False
    r.when(between(2), f)


def c_usb_hub_mid(r):
    def f(r):
        mark(r, "the USB hub loses power (both the scan board's and the beat Pico's ports), 1.0 s into the 3rd list")
        r.usb_beat = r.usb_scan = False
        r.board.set("usb", 0)
    r.when(in_list(3, 1.0), f)


def c_usb_hub_glitch_mid(r):
    def f(r):
        mark(r, "both USB ports drop for 2 s and come back (a hub brown-out), 1.0 s into the 3rd list")
        r.usb_beat = r.usb_scan = False
        r.board.set("usb", 0)

        def back(r):
            r.usb_beat = r.usb_scan = True
            r.board.set("usb", 1)
            r.note("both USB ports are back (as new devices)")
        r.at(r.clock.now() + 2.0, back)
    r.when(in_list(3, 1.0), f)


def c_usb_beat_glitch_between(r):
    def f(r):
        mark(r, "the beat Pico's port drops for 3 s and comes back, during the recoat after the 2nd list")
        r.usb_beat = False
        r.at(r.clock.now() + 3.0, lambda r: (setattr(r, "usb_beat", True), r.note("the beat Pico is back")))
    r.when(between(2), f)


def _leak(r, lpm):
    r.w.extra_leak_Lpm = lpm


def c_analyzer_frozen_leak_small(r):
    def f(r):
        mark(r, "the trace O2 analyzer freezes at its reading (output and relay stay), and a 0.25 L/min air leak "
                "starts, at the start of the 3rd list")
        r.analyzer_frozen = float(r.w.o2_reading)
        _leak(r, 0.25)
    r.when(in_list(3, 0.0), f)


def c_analyzer_frozen_leak_big(r):
    def f(r):
        mark(r, "the trace O2 analyzer freezes at its reading, and a 3 L/min air leak starts (a seal let go), at the "
                "start of the 3rd list")
        r.analyzer_frozen = float(r.w.o2_reading)
        _leak(r, 3.0)
    r.when(in_list(3, 0.0), f)


def c_leak_only(r):
    def f(r):
        mark(r, "a 0.25 L/min air leak starts at the start of the 3rd list (every sensor working): the reference case")
        _leak(r, 0.25)
    r.when(in_list(3, 0.0), f)


def c_leak_big_only(r):
    def f(r):
        mark(r, "a 3 L/min air leak starts at the start of the 3rd list (every sensor working): the reference case")
        _leak(r, 3.0)
    r.when(in_list(3, 0.0), f)


def c_pct_frozen_leak(r):
    def f(r):
        mark(r, "the percent O2 sensor freezes at its reading and a 0.25 L/min air leak starts, at the start of the "
                "3rd list")
        r.pct_frozen = float(r.w.o2_pct_reading)
        _leak(r, 0.25)
    r.when(in_list(3, 0.0), f)


def c_analyzer_power_lost_mid(r):
    def f(r):
        mark(r, "the trace O2 analyzer loses power (its fail-safe relay opens; its 4-20 mA loop goes dead), at the "
                "start of the 3rd list")
        r.analyzer_power = False
        r.w.loops_broken.add("o2_ppm")
    r.when(in_list(3, 0.0), f)


def c_trace_valve_stuck_mid_leak(r):
    def f(r):
        mark(r, "the trace cell's sample valve sticks shut with its coil still powered, and a 0.25 L/min air leak "
                "starts, at the start of the 3rd list")
        r.w.trace_valve_stuck = True
        _leak(r, 0.25)
    r.when(in_list(3, 0.0), f)


def c_trace_valve_stuck_start_cell_low(r):
    mark(r, "the sample valve is stuck shut from the start, and the cell, shut in with argon, reads 5 ppm")
    r.w.trace_valve_stuck = True
    r.w.o2_reading = 5.0


def c_trace_valve_stuck_start_cell_high(r):
    mark(r, "the sample valve is stuck shut from the start, and the cell reads full scale")
    r.w.trace_valve_stuck = True


def c_no_pct_sensor(r):
    mark(r, "the percent O2 transmitter on the exhaust (G6, on the 'later' list) is not fitted: its 4-20 mA input "
            "reads nothing")
    r.w.loops_broken.add("o2_pct")


def c_no_monitor_tcs(r):
    mark(r, "the four monitoring thermocouples on the MCC 134 (window, beam tube and box air are MON6 on the "
            "'later' list; 'stage' has no part on any list) are not fitted, with the percent O2 transmitter present")
    r.w.tc_open |= {"window", "beam_tube", "box_air", "stage"}


def c_no_beat_pico(r):
    mark(r, "the beat Pico is not there (it is on no parts list): the program is set up for it and finds no device")
    r.usb_beat = False


def c_no_beat_at_all(r):
    mark(r, "nothing drives the board's IN4, and the driver is built without a beat")


def c_argon_stuck_shut_mid(r):
    def f(r):
        mark(r, "the ARGON valve sticks shut (coil powered), at the start of the 3rd list")
        r.stick("ARGON", False)
    r.when(in_list(3, 0.0), f)


def c_vent_stuck_open_start(r):
    mark(r, "the VENT valve is stuck open from the start")
    r.stick("VENT", True)


def c_vent_stuck_open_mid(r):
    def f(r):
        mark(r, "the VENT valve sticks open, at the start of the 3rd list")
        r.stick("VENT", True)
    r.when(in_list(3, 0.0), f)


def c_vent_stuck_shut_end(r):
    def f(r):
        mark(r, "the VENT valve is stuck shut when the build ends (it never opens for the vent)")
        r.stick("VENT", False)
    r.when(in_state("COOLDOWN"), f)


def c_argon_stuck_open_end(r):
    def f(r):
        mark(r, "the ARGON valve is stuck open when the build ends (argon keeps flowing through the vent)")
        r.stick("ARGON", True)
    r.when(in_state("COOLDOWN"), f)


def c_kill_mid_hold(r):
    def f(r):
        mark(r, "the control program is killed (kill -9), 1.0 s into the 3rd list; the Pi's outputs keep their levels")
        r.outputs_on_death = "hold"
        r.kill_process()
    r.when(in_list(3, 1.0), f)
    r.after = lambda r: r.idle(900.0)


def c_kill_mid_drop(r):
    def f(r):
        mark(r, "the control program is killed (kill -9), 1.0 s into the 3rd list; the Pi's outputs all go low")
        r.outputs_on_death = "drop"
        r.kill_process()
    r.when(in_list(3, 1.0), f)
    r.after = lambda r: r.idle(900.0)


def c_pi_power_mid(r):
    def f(r):
        mark(r, "the Pi loses power, 1.0 s into the 3rd list: the program, both USB ports and the Pi's outputs go")
        r.outputs_on_death = "drop"
        r.usb_beat = r.usb_scan = False
        r.board.set("usb", 0)
        r.kill_process()
    r.when(in_list(3, 1.0), f)
    r.after = lambda r: r.idle(900.0)


def c_kill_between_hold(r):
    def f(r):
        mark(r, "the control program is killed during the recoat after the 2nd list; the Pi's outputs keep their levels")
        r.outputs_on_death = "hold"
        r.kill_process()
    r.when(between(2), f)
    r.after = lambda r: r.idle(900.0)


def c_hang_mid(r):
    def f(r):
        mark(r, "the supervisor's loop hangs for 30 s (one call that does not return), 1.0 s into the 3rd list")
        r.hang_loop(30.0)
    r.hang = (3, 1.0, f)


def c_hang_short_mid(r):
    def f(r):
        mark(r, "the supervisor's loop hangs for 1.5 s, 1.0 s into the 3rd list")
        r.hang_loop(1.5)
    r.hang = (3, 1.0, f)


def c_hang_between(r):
    def f(r):
        mark(r, "the supervisor's loop hangs for 5 s between two layers (a slow photo or log write)")
        r.hang_loop(5.0)
    r.hang = (2, None, f)


def node_watchdog(r, limit_s=5.0):
    """The Pi I/O node's own watchdog, which ftctl's simulated node does not have. In hw/pinode.py, 5 s with no
    request drops HEAT_EN, VIBRATOR, LEDS and BLOWER, and the next request does not switch them back (measured on
    the real class by pinode_check.py). Modeled here at the next request: if the last one is more than limit_s old,
    the four outputs drop first."""
    io = r.m.io
    last = [r.clock.now()]

    def wrap(name):
        orig = getattr(io, name)

        def f(*a, **k):
            now = r.clock.now()
            if now - last[0] > limit_s:
                for n in ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER"):
                    if io.out.get(n):
                        io.out[n] = False
                        r.note(f"the I/O node's watchdog dropped {n} ({now - last[0]:.1f} s with no request)")
            last[0] = now
            return orig(*a, **k)
        setattr(io, name, f)
    for n in ("snapshot", "set", "get", "temps", "analog", "heartbeat"):
        wrap(n)


def c_hang_heatup_node_watchdog(r):
    node_watchdog(r)
    pv = r.m.plate.pv
    state = dict(done=False)
    pred = in_state("HEAT", 120.0)

    def pv_or_hang():                    # inside one of the loop's own calls: a hook on the clock is not a hang
        if not state["done"] and pred(r):
            state["done"] = True
            mark(r, "the supervisor's loop hangs for 8 s during heat-up, before the board is armed; the I/O node's "
                    "own 5 s watchdog is modeled (it drops HEAT_EN and does not restore it)")
            r.hang_loop(8.0)
        return pv()
    r.m.plate.pv = pv_or_hang


def c_core0_hang_mid(r):
    def f(r):
        mark(r, "the scan board's processor core 0 hangs (USB, the 1 ms checks), 1.0 s into the 3rd list")
        r.board.set("core0_hang", 1)
    r.when(in_list(3, 1.0), f)


def c_core1_hang_mid(r):
    def f(r):
        mark(r, "the scan board's processor core 1 hangs (the frame generator), 1.0 s into the 3rd list")
        r.board.set("core1_hang", 1)
    r.when(in_list(3, 1.0), f)


def c_lid_open_mid(r):
    def f(r):
        mark(r, "the lid is opened, 1.0 s into the 3rd list")
        r.w.lid_closed = False
    r.when(in_list(3, 1.0), f)


def c_estop_mid(r):
    def f(r):
        mark(r, "the E-stop is pressed, 1.0 s into the 3rd list")
        r.w.estop_ok = False
    r.when(in_list(3, 1.0), f)


def c_in3_wire_open_mid(r):
    def f(r):
        mark(r, "the wire from the safety relay to the board's IN3 comes off (the chain itself stays closed), "
                "1.0 s into the 3rd list")
        r.in3_wire_open = True
    r.when(in_list(3, 1.0), f)


def c_in3_stuck_lid_open_mid(r):
    def f(r):
        mark(r, "the lid is opened with the board's IN3 stuck closed (a shorted input), 1.0 s into the 3rd list")
        r.in3_stuck_closed = True
        r.w.lid_closed = False
    r.when(in_list(3, 1.0), f)


def c_o2_relay_glitch_mid(r):
    def f(r):
        mark(r, "the analyzer's relay opens for 50 ms (a chattering contact), 1.0 s into the 3rd list")
        r.in1_wire_open = True
        r.at(r.clock.now() + 0.05, lambda r: setattr(r, "in1_wire_open", False))
    r.when(in_list(3, 1.0), f)


def c_o2_relay_stuck_closed_leak(r):
    def f(r):
        mark(r, "the analyzer's relay contact is welded closed and a 0.25 L/min air leak starts (the analyzer's "
                "reading still works), at the start of the 3rd list")
        r.relay_stuck_closed = True
        _leak(r, 0.25)
    r.when(in_list(3, 0.0), f)


def c_head_power_mid(r):
    def f(r):
        mark(r, "the scan head loses its 15 V supplies (STATUS reads all ones), 1.0 s into the 3rd list")
        r.head(False)
    r.when(in_list(3, 1.0), f)


def _laser_bit_off(r, bit):
    orig = r.m.laser.status
    r.m.laser.status = lambda: orig() & ~(1 << bit)


def c_laser_modulation_off_start(r):
    mark(r, "the laser is left out of modulation mode (status bit 12 reads 0 from the start): it would emit without "
            "the gate")
    _laser_bit_off(r, 12)


def c_laser_analog_off_start(r):
    mark(r, "the laser is left on its stored set point (status bit 4, analog power control, reads 0 from the start)")
    _laser_bit_off(r, 4)


def c_laser_analog_off_mid(r):
    def f(r):
        mark(r, "the laser drops out of analog power control (status bit 4 reads 0), 1.0 s into the 3rd list")
        _laser_bit_off(r, 4)
    r.when(in_list(3, 1.0), f)


def _dead(obj, names, what):
    """From now on these methods of a device raise, as its driver would with the cable out."""
    def boom(*a, **k):
        raise OSError(f"{what}: [Errno 5] Input/output error")
    for n in names:
        setattr(obj, n, boom)


def c_laser_link_lost_mid(r):
    def f(r):
        mark(r, "the laser's serial link is lost (its USB adapter pulled), 1.0 s into the 3rd list: every request "
                "to the laser fails from then on")
        _dead(r.m.laser, ("status", "emission", "configure", "reset_errors"), "the laser's serial port")
    r.when(in_list(3, 1.0), f)


def c_recoater_link_lost_between(r):
    def f(r):
        mark(r, "the recoater stage's link is lost (its USB cable pulled) in the recoat after the 2nd list")
        _dead(r.m.recoater, ("move_abs", "position", "busy", "stop", "flags", "home"), "the recoater stage's port")
    r.when(between(2), f)


def c_io_link_lost_mid(r):
    def f(r):
        mark(r, "the Pi I/O node stops answering (its process died or the link to it is lost), 1.0 s into the 3rd "
                "list: every read and every output change fails; the outputs stay as they were")
        _dead(r.m.io, ("snapshot", "temps", "analog", "get", "set", "heartbeat"), "the Pi I/O node")
    r.when(in_list(3, 1.0), f)


def c_heater_link_lost_mid(r):
    def f(r):
        mark(r, "the heaters' RS-485 link is lost (its USB adapter pulled), 1.0 s into the 3rd list: every request "
                "to the two SOLO controllers fails")
        for z in (r.m.plate, r.m.block):
            _dead(z, ("pv", "set_sv", "run", "output_pct"), "the heaters' RS-485 port")
    r.when(in_list(3, 1.0), f)


def c_water_flow_lost_mid(r):
    def f(r):
        mark(r, "the scan head's cooling-water flow switch opens (WATER_OK falls), 1.0 s into the 3rd list")
        r.w.water_ok = False
    r.when(in_list(3, 1.0), f)


def c_room_o2_low_mid(r):
    def f(r):
        mark(r, "the room O2 monitor reads 19.0 % and its relay opens (ROOM_O2_OK falls), 1.0 s into the 3rd list")
        r.w.room_o2_pct = 19.0
    r.when(in_list(3, 1.0), f)


def c_laser_supply_lost_mid(r):
    def f(r):
        mark(r, "the laser's main supply drops with the interlock chain closed (LASER_PS_ACTIVE falls), 1.0 s into "
                "the 3rd list")
        r.w.laser_ps = False
    r.when(in_list(3, 1.0), f)


def c_laser_back_reflection_mid(r):
    def f(r):
        mark(r, "the laser raises its back-reflection status bit (STA bit 3; its Ready output falls), 1.0 s into the "
                "3rd list")
        r.w.laser_bits |= 1 << 3
    r.when(in_list(3, 1.0), f)


def c_board_24v_mid(r):
    def f(r):
        mark(r, "the board loses its laser-side supply (LASER_PG false), 1.0 s into the 3rd list")
        r.board.set("laser_power", 0)
    r.when(in_list(3, 1.0), f)


def c_plate_tc_frozen_ssr_stuck(r):
    def f(r):
        mark(r, "the plate thermocouple's reading freezes and the plate's SSR fails shorted, at the start of the 3rd "
                "list")
        v = r.w.tc["plate"]
        r.w.heater_stuck_on.add("plate")
        r.when(lambda r: True, lambda r: r.w.tc.__setitem__("plate", v), once=False)
    r.when(in_list(3, 0.0), f)


CASES = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
RIG_KW = {"no_beat_at_all": dict(beat=False)}
RIG_ALL = {}                             # for every case of a run: --timers fast|slow (the board's timer corners)
# the gas cases need a build long enough for the box to change: the first 80 layers the controller accepts
LONG = {"analyzer_frozen_leak_small", "analyzer_frozen_leak_big", "leak_only", "trace_valve_stuck_mid_leak",
        "argon_stuck_shut_mid", "o2_relay_stuck_closed_leak", "plate_tc_frozen_ssr_stuck", "pct_frozen_leak",
        "analyzer_power_lost_mid", "leak_big_only"}


def passing_layers(control, n):
    """The first n layers of the coupon program that the controller's rules accept, as the supervisor hands them
    over (hatch turned toward the lens axis)."""
    rig.use_control(control)
    from ftctl import backref
    from ftctl.config import Config
    from ftctl.hw import xy2
    cfg = Config()
    prog, _ = backref.inward_program(rig.load_program(PROGRAM), backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    lim = xy2.default_limits(cfg)
    scan = xy2.Xy2Scan(cfg, prog.timing(), link=None, heartbeat_hz=0)
    scan.limits = lim
    out = []
    for k in range(prog.n_layers):
        if xy2.check_list(scan.build_records(prog.layer(k))[0], lim, 0) is None:
            out.append(k)
            if len(out) >= n:
                break
    return out


# ------------------------------------------------------------------------------------------------ running one
def run_case(args):
    name, control, tag, restart, layers6, layers80, timers = args
    RIG_ALL["timers"] = timers
    layers = layers80 if name in LONG else layers6
    t_wall = time.time()
    try:
        rig.use_control(control)
        prog = rig.load_program(PROGRAM)
        r = rig.Rig(prog, f"/tmp/rigout/faults-{tag}/{name}", **dict(RIG_ALL, **RIG_KW.get(name, {})))
        r.inj = None
        r.after = None
        r.hang = None
        CASES[name](r)
        if r.hang is not None:                                 # the loop hangs inside one of its own calls
            n, dt, fn = r.hang
            sup_make = r.supervisor

            def make(**kw):
                sup = sup_make(**kw)
                busy = r.scan.busy
                load = r.scan.load_layer
                state = dict(done=False)

                def busy_or_hang():
                    if not state["done"] and dt is not None and in_list(n, dt)(r):
                        state["done"] = True
                        fn(r)
                    return busy()

                def load_or_hang(*a, **k):
                    if not state["done"] and dt is None and r.lists_started == n:
                        state["done"] = True
                        fn(r)
                    return load(*a, **k)
                r.scan.busy = busy_or_hang
                r.scan.load_layer = load_or_hang
                return sup
            r.supervisor = make
        s = r.run(layers)
        r.idle(5.0)                                            # the board's own timeouts play out before it is read
        if r.after is not None:
            r.after(r)
        row = result(r, s, name)
        row["layers_asked"] = len(layers)
        if r.after is not None:
            row["after_idle"] = dict(t=round(r.clock.now(), 1), state=r.state(), board=r.board.measures(),
                                     zones={k: dict(sv=z.sv, running=z.running, pv=round(r.w.tc[k], 1))
                                            for k, z in r.w.zones.items()},
                                     argon_used_L=round(r.w.argon_used_L, 1))
        if restart:
            # start the program again on the machine as it stands (the cable back in, the lid shut, the E-stop out)
            r.usb_scan = r.usb_beat = True
            r.board.set("usb", 1)
            r.board.set("core0_hang", 0)
            r.board.set("core1_hang", 0)
            r.board.set("laser_power", 1)
            r.w.lid_closed = r.w.estop_ok = True
            r.in3_wire_open = False
            r.head(True)
            r.idle(60.0)
            pos0 = {k: round(a.pos, 3) for k, a in r.w.axes.items()}
            lists0 = r.lists_started
            t0 = r.clock.now()
            s2 = r.run(layers)
            row["restart"] = dict(t0=round(t0, 1), result=s2.get("result"), fault=s2.get("fault"),
                                  layers_done=s2.get("layers_done"), states=s2.get("states"),
                                  lists_started=r.lists_started - lists0, axes_before=pos0,
                                  prompts=[p for p in r.prompts if p[0] >= t0],
                                  first_layer_events=[(round(e["t"], 1), e["kind"], e.get("code"), str(e.get("text", ""))[:160])
                                                      for e in r.log.events[:40]])
        row["wall_s"] = round(time.time() - t_wall, 1)
        return row
    except Exception as e:                                     # noqa: BLE001
        return dict(case=name, error=repr(e), trace=traceback.format_exc()[-3000:])


def result(r, s, name):
    b = r.board
    xy2 = r.xy2
    inj = r.inj
    row = dict(case=name, injected=inj["text"] if inj else "nothing", t_injected=round(inj["t"], 3) if inj else None,
               result=s.get("result"), layers_done=s.get("layers_done"), lists_started=r.lists_started,
               fault=s.get("fault"), states=s.get("states"), warnings=s.get("warnings"))
    if inj:
        t = inj["t"]
        last_on = b.get("last_on") * CELL
        row["gate_last_on_after_ms"] = round((last_on - t) * 1000.0, 3) if last_on > t else 0.0
        row["gate_out_after_ms"] = round((b.get("gate_final_cells") - inj["gate_out"]) * CELL * 1000.0, 3)
        row["gate_blocked_after_ms"] = round((b.get("blocked_cells") - inj["blocked"]) * CELL * 1000.0, 3)
        row["gate_requested_after_ms"] = round((b.get("gate_req_cells") - inj["gate_req"]) * CELL * 1000.0, 3)
        row["lists_started_after"] = r.lists_started - inj["lists"]
        f = s.get("fault") or {}
        row["supervisor_fault_after_s"] = round(f["t"] - t, 3) if f.get("t") is not None else None
        row["board_events_after"] = [(round((tt - t) * 1000.0, 3), k, a) for tt, k, a in b.log
                                     if tt >= t and k != "input"][:40]
        row["prompts_after"] = [p for p in r.prompts if p[0] >= t]
    row["board_end"] = dict(latch=b.get("latch"), armed=b.get("armed"),
                            fault=xy2.FAULT_NAMES.get(b.get("fault"), str(b.get("fault"))) if b.get("fault") else "",
                            resets=b.get("resets"), last_cause=[v for k, v in rig.CAUSE_BITS.items() if b.get("last_cause") & k],
                            latch_clears=b.get("latch_clears"))
    row["end"] = dict(t=round(r.clock.now(), 1), outputs_on=sorted(k for k, v in r.m.io.out.items() if v),
                      emission=bool(r.w.emission), laser_ps=bool(r.w.laser_ps), g9se=bool(r.w.g9se),
                      heaters_running=sorted(k for k, z in r.w.zones.items() if z.running),
                      plate_C=round(r.w.Tp, 1), o2_true_ppm=round(r.w.o2, 1), o2_reading_ppm=round(r.w.o2_reading, 1),
                      o2_pct_reading=round(r.w.o2_pct_reading, 3), o2_max_while_scanning_ppm=round(r.o2_max_scanning, 1),
                      argon_used_L=round(r.w.argon_used_L, 1), piston_mm=round(r.piston_mm(), 3),
                      recoater_mm=round(r.w.axes["recoater"].pos, 3))
    row["board"] = b.measures()
    row["o2_events"] = [(round(e["t"], 1), e.get("code"), str(e.get("text", ""))[:140]) for e in r.log.events
                        if "O2" in str(e.get("code", "")) or "o2" in str(e.get("text", "")).lower()][:12]
    row["beat"] = r.beat.stats() if r.beat else None
    row["timeline"] = r.timeline[-40:]
    return row


def main():
    global LAYERS
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--control", default=None)
    ap.add_argument("--tag", default="pr556")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--restart", action="store_true")
    ap.add_argument("--timers", default="nom", help="the board's timers: nom, fast or slow (spec.md's simulated ranges)")
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--now-set", action="store_true",
                    help="FT-1 as bought: PR 510's Config.now_set() (needs --control /tmp/joined510)")
    a = ap.parse_args()
    if a.now_set:
        os.environ["AUDIT_NOW_SET"] = "1"
    names = a.cases or list(CASES)
    long = passing_layers(a.control, 80)
    with multiprocessing.Pool(a.jobs) as pool:
        rows = pool.map(run_case, [(n, a.control, a.tag, a.restart, long[:6], long, a.timers) for n in names],
                        chunksize=1)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = f"faults-{a.tag}" + ("-restart" if a.restart else "")
    (out / f"{name}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    md = ["| Case | What was injected | Gate output last on after | Light commanded after | Marks blocked after | "
          "Supervisor | Its fault, after | Layers done | Board at the end | Outputs still on at the end |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "error" in r:
            md.append(f"| {r['case']} | RIG ERROR {r['error'][:150]} | | | | | | | | |")
            continue
        f = r.get("fault") or {}
        be = r["board_end"]
        md.append("| {case} | {inj} | {a} | {b} | {c} | {res} | {code}{dt} | {ld} | {board} | {outs} |".format(
            case=r["case"], inj=r["injected"],
            a=f"{r['gate_last_on_after_ms']:.1f} ms" if r.get("t_injected") is not None else "",
            b=f"{r['gate_out_after_ms']:.1f} ms" if r.get("t_injected") is not None else "",
            c=f"{r['gate_blocked_after_ms']:.1f} ms" if r.get("t_injected") is not None else "",
            res=r["result"], code=f.get("code", ""),
            dt=f" at +{r['supervisor_fault_after_s']:.2f} s" if r.get("supervisor_fault_after_s") is not None else "",
            ld=r["layers_done"],
            board=f"latch {be['latch']}, armed {be['armed']}, fault {be['fault'] or 'none'}, resets {be['resets']}",
            outs=", ".join(r["end"]["outputs_on"]) + ("; laser emission ON" if r["end"]["emission"] else "")))
    (out / f"{name}.md").write_text("\n".join(md) + "\n")
    for r in rows:
        if "error" in r:
            print(r["case"], "ERROR", r["error"], r["trace"][-600:])
        else:
            f = r.get("fault") or {}
            print(f"{r['case']:34s} {r['result']:9s} {f.get('code', ''):16s} layers {r['layers_done']} "
                  f"last_on +{r.get('gate_last_on_after_ms')} ms out {r.get('gate_out_after_ms')} ms "
                  f"blocked {r.get('gate_blocked_after_ms')} ms sup +{r.get('supervisor_fault_after_s')} s", flush=True)


if __name__ == "__main__":
    main()
