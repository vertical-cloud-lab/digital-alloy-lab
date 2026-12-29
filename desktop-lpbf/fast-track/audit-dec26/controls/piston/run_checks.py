"""The audit's own checks of PR 510's screw piston (issue 666): steppiston.ino built with g++ against shim/Arduino.h
(rig.cpp) and driven by its own host driver, ftctl/hw/stepdir.py, over a pseudo-terminal.

Rerun:  /tmp/venv/bin/python run_checks.py [--pr510 /tmp/wt/pr510] [--build /tmp/audit/piston-build]
It writes out/results.json beside this file (about 2 minutes; the pty cases run in real time, so their times move by
a few ms from run to run). Nothing from PR 510 is copied here: the sketch and the driver are read from its checkout.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import signal
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--pr510", default="/tmp/wt/pr510")
ap.add_argument("--build", default="/tmp/audit/piston-build")
ap.add_argument("--only", default="")
A = ap.parse_args()
CONTROL = pathlib.Path(A.pr510) / "desktop-lpbf/fast-track/control"
SKETCH = CONTROL / "firmware/steppiston/steppiston.ino"
BUILD = pathlib.Path(A.build)
RIG = BUILD / "rig"
sys.path.insert(0, str(CONTROL))

from ftctl.config import Config  # noqa: E402
from ftctl.hw import stepdir  # noqa: E402

CFG = Config().now_set()
SC = CFG.screw
R: dict = {"sketch": str(SKETCH), "commit": subprocess.run(["git", "-C", A.pr510, "rev-parse", "--short", "HEAD"],
                                                          capture_output=True, text=True).stdout.strip()}


def build() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    cmd = ["g++", "-O2", "-std=gnu++17", "-Wall", "-Wextra", "-Wno-unused-parameter", "-I", str(HERE / "shim"),
           f'-DSKETCH="{SKETCH}"', "-x", "c++", str(HERE / "rig.cpp"), "-o", str(RIG)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    R["build"] = dict(ok=p.returncode == 0, warnings=p.stderr.count("warning"), stderr=p.stderr[-2000:])
    if p.returncode:
        raise SystemExit(p.stderr)


def script(lines, **world):
    """Script mode: returns (replies, stats, notes) in order."""
    args = [str(RIG)]
    for k, v in world.items():
        args += [f"--{k}", str(int(v))]
    p = subprocess.run(args, input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=600)
    replies, stats, notes = [], [], []
    for ln in p.stdout.splitlines():
        if ln.startswith("< "):
            replies.append(ln[2:])
        elif ln.startswith("# {"):
            stats.append(json.loads(ln[2:]))
        elif ln.startswith("# "):
            notes.append(ln[2:])
    return replies, stats, notes


START = ["> W 2000", "> E 1", "run 1000"]
HOME = [f"> H {SC.home_speed * 1000:.0f} {SC.home_slow * 1000:.0f} {SC.home_backoff_mm * 1000:.0f}",
        "poll 50000 120000000"]


class Recorder:
    """Stands in for the link: keeps the lines the real StepDirAxis writes, answers what the firmware would."""

    def __init__(self):
        self.lines = []

    def request(self, line):
        self.lines.append(line)
        return "S 0 0 0 1 0 0 0 1 0 1 0" if line.strip() == "?" else "OK"


def host_lines():
    """Every line the host driver writes, from the driver itself."""
    rec = Recorder()
    ax = stepdir.StepDirAxis(rec, SC)
    ax.flags(); ax.home(wait=False); ax.move_abs(15.5, CFG.motion.piston_step_speed)
    ax.position(); ax.busy(); ax.following_error_um(); ax.stop(); ax.clear_flags(); ax.close()
    return rec.lines


def check_boot():
    rep, stats, notes = script(["boot", "> ?", "run 1000", "stats", "> M 100 1000 10000", "run 1000",
                                "> H 2000 200 1000", "run 1000", "> E 1", "run 1000", "> M 100 1000 10000", "run 1000",
                                "stats"])
    R["boot"] = dict(after_setup=notes[0], status=rep[0], move_disabled=rep[1], home_disabled=rep[2], enable=rep[3],
                     move_not_homed=rep[4], steps=stats[-1]["steps_up"] + stats[-1]["steps_dn"] + stats[-1]["lost_disabled"])


def check_protocol():
    cases = [("?", "> ?"), ("E 1", "> E 1"), ("E1 (no space)", "> E1"), ("e 1 (lower case)", "> e 1"),
             ("W 2000", "> W 2000"), ("X", "> X"), ("C", "> C"), ("line ended CR LF", ">crlf ?"),
             ("line ended CR only", ">cr ?"), ("(empty line)", ">"), ("M 100 1000 (two numbers)", "> M 100 1000"),
             ("M 1.5 1000 1000 (a decimal)", "> M 1.5 1000 1000"), ("M 100 1000 10000 before a home", "> M 100 1000 10000"),
             ("I (an identity query)", "> I"), ("V", "> V"), ("F400 (the beat Pico's feed)", "> F400")]
    out = []
    for name, line in cases:
        rep, _, _ = script(["> E 1", "run 500", "quiet 0", line, "run 2000"])
        out.append(dict(sent=name, reply=rep[1] if len(rep) > 1 else None))
    R["protocol_cases"] = out
    R["host_lines"] = host_lines()


def check_500_layers():
    rec = Recorder()
    ax = stepdir.StepDirAxis(rec, SC)
    mo = CFG.motion
    zs = [mo.piston_build_start_mm] + [mo.piston_build_start_mm - (k + 1) * mo.layer_mm for k in range(500)]
    rec.lines.clear()
    for z in zs:
        ax.move_abs(z, mo.piston_step_speed)
    targets = [int(l.split()[1]) for l in rec.lines]
    lines = START + HOME + ["quiet 1"]
    for l in rec.lines:
        lines += ["> " + l, "poll 50000 20000000", "run 100000", "stats"]
    rep, stats, notes = script(lines, phys=3000)
    fw = [s["fw_pos"] for s in stats]
    ph = [s["phys"] for s in stats]
    steps = sorted(set(a - b for a, b in zip(targets, targets[1:])))
    R["layers_500"] = dict(first_line=rec.lines[0], second_line=rec.lines[1], targets_first=targets[:3], target_last=targets[-1],
                           layer_pulses=steps, firmware_pos_equals_target=fw == targets, screw_equals_target=ph == targets,
                           final_firmware_pos=fw[-1], final_screw=ph[-1], final_mm=fw[-1] * ax.um_per_pulse / 1000.0,
                           scale_last=stats[-1]["scale"], lag_um_last=fw[-1] * ax.um_per_pulse - stats[-1]["scale"] * SC.scale_count_um,
                           polls_timed_out=sum("TIMEOUT" in n for n in notes), min_high_ns=stats[-1]["min_high_ns"],
                           min_low_ns=stats[-1]["min_low_ns"], min_dir_setup_ns=stats[-1]["min_dir_setup_ns"],
                           min_period_ns=stats[-1]["min_period_ns"], sim_time_s=stats[-1]["t_us"] / 1e6)
    # the host's rounding alone, for other pulses-a-turn settings (no firmware): a layer's error and the build's
    alt = []
    for ppr in (800, 1000, 1600, 2000, 3200, 4000, 5000, 6400, 8000, 10000):
        upp = SC.lead_mm * 1000.0 / ppr
        t = [int(round(z * 1000.0 / upp)) for z in zs]
        layer_um = [(a - b) * upp for a, b in zip(t, t[1:])]
        alt.append(dict(pulses_per_rev=ppr, um_per_pulse=upp, layer_um_min=min(layer_um), layer_um_max=max(layer_um),
                        total_um=(t[0] - t[-1]) * upp, max_abs_pos_err_um=max(abs(p * upp - z * 1000.0) for p, z in zip(t, zs))))
    R["rounding_by_setting"] = alt
    # 32-bit and float limits at the travels in the files
    R["limits"] = dict(pulses_at_20mm=ax._pulses(20.0), pulses_at_85mm=int(round(85.0 * 1000 / ax.um_per_pulse)),
                       int32_max=2 ** 31 - 1, float_exact_to=2 ** 24, rate_vmax=ax._rate(SC.vmax), accel_amax=ax._rate(SC.amax),
                       brake_pulses_at_vmax=ax._rate(SC.vmax) ** 2 / (2.0 * ax._rate(SC.amax)))


def check_timing():
    out = {}
    for name, m in (("config vmax 10 mm/s", "> M 20000 10000 100000"), ("asked 50,000 pulses/s", "> M 20000 50000 5000000"),
                    ("asked 100,000 pulses/s", "> M 20000 100000 5000000"), ("asked 200,000 pulses/s", "> M 20000 200000 50000000")):
        rep, stats, notes = script(START + HOME + ["zero", m, "poll 50000 30000000", "> ?", "run 1000", "stats"], phys=500)
        s = stats[-1]
        out[name] = dict(min_high_ns=s["min_high_ns"], min_low_ns=s["min_low_ns"], min_dir_setup_ns=s["min_dir_setup_ns"],
                         min_period_ns=s["min_period_ns"], max_rate_hz=1e9 / s["min_period_ns"], fw_pos=s["fw_pos"],
                         screw=s["phys"], move_s=float(notes[-1].split()[-1]) / 1e6)
    R["timing"] = out
    # a reversal: down then at once up, and a new target sent during a move, at 200 different instants
    worst, bad = None, 0
    for i in range(200):
        rep, stats, _ = script(START + HOME + ["quiet 1", "> M 10000 10000 100000", f"run {150000 + i * 37}", "zero",
                                               "> M 0 10000 100000", "poll 50000 30000000", "stats"], phys=500)
        s = stats[-1]
        if s["fw_pos"] != s["phys"]:
            bad += 1
        if worst is None or s["min_dir_setup_ns"] < worst["min_dir_setup_ns"]:
            worst = dict(i=i, min_dir_setup_ns=s["min_dir_setup_ns"], fw_pos=s["fw_pos"], screw=s["phys"])
    R["new_target_during_move"] = dict(runs=200, count_differs_from_screw=bad, worst=worst)


def check_faults():
    F = {}
    up = "> M 15500 5000 100000"
    # 1 over-travel, normally open, as the sketch expects
    rep, st, no = script(START + HOME + ["> M 20600 5000 100000", "poll 50000 30000000", "> ?", "run 1000", "> M 20000 5000 100000",
                                         "run 1000", "> C", "run 1000", "> M 20700 5000 100000", "poll 50000 5000000", "> ?",
                                         "run 1000", "> C", "> M 20000 5000 100000", "poll 50000 5000000", "> ?", "run 1000", "stats"], phys=500)
    F["ot_normally_open"] = dict(replies=rep[3:], screw=st[-1]["phys"])
    # 2 over-travel, normally closed (the Jan 4 list's DW-AS-624-M8-001), sketch as written
    rep, st, no = script(START + HOME + ["> ?", "run 1000", up, "run 1000", "stats"], phys=500, ot_nc=1)
    F["ot_normally_closed_part"] = dict(replies=rep[2:], notes=no, homed=st[-1]["homed"], err=st[-1]["err"], screw=st[-1]["phys"])
    # 3 over-travel wire broken (normally open): the move runs on to the hard stop
    rep, st, no = script(START + HOME + ["> M 30000 5000 100000", "poll 50000 30000000", "> ?", "run 1000", "stats"],
                         phys=500, ot_broken=1, ceil=22000, alm_after=4000)
    F["ot_wire_broken"] = dict(replies=rep[2:], screw=st[-1]["phys"], pulses_into_stop=st[-1]["into_stop"], err=st[-1]["err"])
    # 4 home wire broken: with the driver's alarm, and without it (ALM wire broken too), the host stopping at its 50 s
    t_host = 2.0 * SC.travel_mm / SC.home_speed + 30.0
    for name, kw in (("home_wire_broken_alm_works", dict(alm_after=4000)), ("home_wire_broken_no_alm", dict(alm_broken=1))):
        rep, st, no = script(START + [HOME[0], f"poll 50000 {int(t_host * 1e6)}", "> X", "run 1000", "> ?", "run 1000", "stats"],
                             phys=3000, home_broken=1, floor=-500, **kw)
        F[name] = dict(replies=rep[2:], notes=no, screw=st[-1]["phys"], pulses_into_stop=st[-1]["into_stop"],
                       err=st[-1]["err"], host_timeout_s=t_host)
    # 4b the sketch's own search length with nobody stopping it
    rep, st, no = script(START + [HOME[0], "poll 50000 200000000", "> ?", "run 1000", "stats"], phys=3000, home_broken=1)
    F["home_never_found"] = dict(replies=rep[2:], notes=no, screw=st[-1]["phys"], err=st[-1]["err"])
    # 5 ALM during a move
    rep, st, no = script(START + HOME + [up, "run 500000", "set alm 1", "run 100", "stats", "run 100000", "> ?", "run 1000", up, "run 1000",
                                         "set alm 0", "> C", "run 1000", up, "poll 50000 30000000", "> ?", "run 1000", "stats"], phys=500)
    F["alm_in_move"] = dict(replies=rep[3:], us_from_alm_to_last_step=st[0]["t_us"] - 100 - st[0]["t_last_step_us"],
                            pos_kept=st[0]["fw_pos"] == st[0]["phys"], final=st[-1]["fw_pos"])
    # 5b ALM wire broken: the alarm is never seen
    rep, st, no = script(START + HOME + [up, "run 500000", "set alm 1", "run 100000", "> ?", "run 1000", "stats"], phys=500, alm_broken=1)
    F["alm_wire_broken"] = dict(replies=rep[3:], moving=st[-1]["moving"])
    # 6 the PC goes quiet in a move: a long slow move, and the longest move at the config's speed
    for name, m in (("quiet_slow_move", "> M 20000 1000 100000"), ("quiet_full_stroke_at_vmax", "> M 20000 10000 100000"),
                    ("quiet_layer_step", "> M 30 5000 100000")):
        rep, st, no = script(START + HOME + ["zero", m, "run 6000000", "> ?", "run 1000", "stats"], phys=500)
        s = st[-1]
        F[name] = dict(status=rep[-1], ran_on_s=(s["t_last_step_us"] - s["t_first_step_us"]) / 1e6,
                       s_from_last_line_to_last_step=(s["t_last_step_us"] - (s["t_us"] - 6001000)) / 1e6, screw=s["phys"],
                       err=s["err"], homed=s["homed"])
    # 6b the watchdog switched off by the host (W 0), and fed by any line at all
    rep, st, no = script(["> W 0", "> E 1", "run 1000"] + HOME + ["> M 20000 1000 100000", "run 6000000", "> ?", "run 1000"], phys=500)
    F["watchdog_off_W0"] = dict(status=rep[-1])
    lines = START + HOME + ["quiet 1", "> M 20000 1000 100000"]
    for _ in range(12):
        lines += ["run 500000", ">hex 00ff0a"]          # not a request: three bytes ending in a newline
    rep, st, no = script(lines + ["quiet 0", "> ?", "run 1000"], phys=500)
    F["watchdog_fed_by_noise"] = dict(status=rep[-1])
    # 7 E 0 in a move, then E 1: is a home asked for?
    rep, st, no = script(START + HOME + [up, "run 500000", "> E 0", "run 1000", "stats", "set phys 0", "> E 1", "run 1000", "> ?", "run 1000",
                                         "> M 3000 5000 100000", "poll 50000 30000000", "> ?", "run 1000", "stats"], phys=500)
    F["disable_then_enable"] = dict(replies=rep[3:], homed_after=st[-1]["homed"], fw_pos=st[-1]["fw_pos"], screw=st[-1]["phys"],
                                    note="the rig moved the freed screw to 0 while disabled (set phys 0)")
    # 8 a home that starts well inside the switch's zone
    rep, st, no = script(START + HOME + ["> ?", "run 1000", "stats"], phys=-3000)
    F["home_from_3mm_below_edge"] = dict(status=rep[-1], screw_at_zero=st[-1]["phys"], homed=st[-1]["homed"], err=st[-1]["err"])
    # 9 no soft limits in the sketch: a target below home, and above the travel with the switch out
    rep, st, no = script(START + HOME + ["> M -4000 5000 100000", "poll 50000 30000000", "> ?", "run 1000", "stats"], phys=500)
    F["target_below_home"] = dict(replies=rep[3:], screw=st[-1]["phys"])
    # 10 the driver's ALM output as its data sheet gives the default: closed while healthy, open on a fault
    rep, st, no = script(START + ["quiet 0"] + [HOME[0], "run 2000", "> ?", "run 1000", "stats"], phys=500, alm_nc=1)
    F["alm_closed_while_healthy"] = dict(replies=rep[2:], homed=st[-1]["homed"], steps=st[-1]["steps_up"] + st[-1]["steps_dn"])
    # 11 one bad frame from the scale at the moment of a status request
    rep, st, no = script(START + HOME + ["set scale_glitch 1", "> ?", "run 1000", "> ?", "run 1000"], phys=500)

    class One:
        def __init__(self, r):
            self.r = r

        def request(self, line):
            return self.r if line == "?" else "OK"

    F["one_bad_scale_frame"] = dict(status_with_bad_frame=rep[-2], next_status=rep[-1],
                                    driver_flags=sorted(stepdir.StepDirAxis(One(rep[-2]), SC).flags()),
                                    driver_flags_next=sorted(stepdir.StepDirAxis(One(rep[-1]), SC).flags()))
    # 12 the first home with the motor turning the other way: the platen rises while the sketch believes it goes down
    rep, st, no = script(START + [HOME[0], "poll 50000 60000000", "> ?", "run 1000", "stats"], phys=3000, dir_rev=1, ceil=22000,
                         alm_after=4000)
    F["home_with_direction_reversed"] = dict(status=rep[-1], screw=st[-1]["phys"], ot_switch_at=20500, hard_stop_at=22000,
                                             pulses_into_stop=st[-1]["into_stop"], ot_latched=st[-1]["ot_latched"], err=st[-1]["err"])
    R["faults"] = F


# ---------------------------------------------------------------------------------------------- the real driver, over a pty
def start_rig(log, seconds=120, **world):
    args = [str(RIG), "--pty", "--log", str(log), "--seconds", str(seconds)]
    for k, v in world.items():
        args += [f"--{k}", str(int(v))]
    p = subprocess.Popen(args, stdout=subprocess.PIPE, text=True)
    return p, p.stdout.readline().strip()


def end_rig(p):
    p.send_signal(signal.SIGTERM)
    out = p.communicate(timeout=10)[0]
    return [json.loads(l[2:]) for l in out.splitlines() if l.startswith("# {")][-1]


def check_driver_pty():
    log = BUILD / "pty-driver.log"
    p, port = start_rig(log, phys=1500)
    D = {}
    try:
        link = stepdir.SerialLink(port)
        seen = []
        raw = link.request

        def rec(line):
            r = raw(line)
            if (line, r.split()[0]) not in [(a, b.split()[0]) for a, b in seen]:
                seen.append((line, r))
            return r

        link.request = rec
        ax = stepdir.StepDirAxis(link, SC)
        D["flags_before_home"] = sorted(ax.flags())
        try:
            ax.move_abs(1.0)
            D["move_before_home"] = "accepted"
        except RuntimeError as e:
            D["move_before_home"] = str(e)
        t0 = time.monotonic()
        ax.home()
        D["home_s"] = round(time.monotonic() - t0, 2)
        D["flags_after_home"] = sorted(ax.flags())
        D["position_after_home_mm"] = ax.position()
        mo = CFG.motion
        t0 = time.monotonic()
        ax.move_abs(mo.piston_build_start_mm, mo.piston_step_speed, wait=True)
        D["to_build_start_s"] = round(time.monotonic() - t0, 2)
        lag = []
        for k in range(20):
            ax.move_abs(mo.piston_build_start_mm - (k + 1) * mo.layer_mm, mo.piston_step_speed, wait=True)
            lag.append(ax.following_error_um())
        D["position_after_20_layers_mm"] = ax.position()
        D["lag_um_min_max"] = [min(lag), max(lag)]
        ax.stop()
        D["cleared"] = sorted(ax.clear_flags())
        ax.close()
        D["lines_and_replies"] = seen
    finally:
        D["rig"] = end_rig(p)
    R["driver_over_pty"] = D


CHILD = r"""
import sys, time
sys.path.insert(0, sys.argv[1])
from ftctl.config import Config
from ftctl.hw import stepdir
sc = Config().now_set().screw
ax = stepdir.StepDirAxis(stepdir.SerialLink(sys.argv[2]), sc)
if sys.argv[3] == "home":
    if not ax.status()["homed"]:
        ax.home()
    print("homed", ax.status(), flush=True)
elif sys.argv[3] == "status":
    print("status", ax.status(), sorted(ax.flags()), flush=True)
    ax.move_abs(float(sys.argv[4]), 5.0, wait=True)
    print("moved", ax.status(), flush=True)
else:
    ax.move_abs(float(sys.argv[4]), float(sys.argv[5]), wait=False)
    print("moving", flush=True)
    while True:
        ax.busy(); time.sleep(0.05)
"""


def child(port, *args):
    return subprocess.Popen([sys.executable, "-c", CHILD, str(CONTROL), port, *map(str, args)], stdout=subprocess.PIPE, text=True)


def read_log(log):
    rows = [tuple(int(x) for x in l.split()) for l in pathlib.Path(log).read_text().splitlines() if l.strip()]
    return rows       # ms, screw, fw pos, moving, err, ena pin, homed, steps


def check_kill_host():
    K = {}
    for name, target, speed, kill_after in (("slow 20 mm move at 1 mm/s", 20.0, 1.0, 1.5), ("20 mm move at 10 mm/s", 20.0, 10.0, 0.3),
                                            ("homing with the home wire broken", None, None, 1.0)):
        log = BUILD / "pty-kill.log"
        world = dict(phys=300)
        if target is None:
            world = dict(phys=8000, home_broken=1)
        p, port = start_rig(log, **world)
        try:
            if target is not None:
                c = child(port, "home")
                c.stdout.readline(); c.wait(timeout=30)
                c = child(port, "move", target, speed)
                c.stdout.readline()
            else:
                c = child(port, "home")
            time.sleep(kill_after)
            c.kill(); c.wait()
            time.sleep(4.0)
            rows = read_log(log)
            s_mid = None
            # a second program start on the same port: is a home asked for, does a move go?
            c2 = child(port, "status", 1.0)
            second = [c2.stdout.readline().strip(), c2.stdout.readline().strip()]
            c2.wait(timeout=30)
        finally:
            s = end_rig(p)
        ran_on_ms = s["t_last_step_us"] / 1000.0 - s["t_last_rx_us"] / 1000.0
        K[name] = dict(killed_s_after_start=kill_after, rig=dict(screw=s["phys"], fw_pos=s["fw_pos"], err=s["err"], homed=s["homed"]),
                       second_start=second)
        # from the log: when the last step came after the host's last byte (before the second start)
        moving = [r for r in rows if r[3]]
        K[name]["last_moving_log_ms"] = moving[-1][0] if moving else None
        K[name]["screw_when_stopped"] = moving[-1][1] if moving else None
    R["host_killed"] = K


def check_port_gone():
    log = BUILD / "pty-gone.log"
    p, port = start_rig(log, phys=300)
    G = {}
    link = stepdir.SerialLink(port)
    ax = stepdir.StepDirAxis(link, SC)
    ax.status()
    os.kill(p.pid, signal.SIGKILL)           # the board is gone (the cable pulled: its 5 V is the USB's)
    p.wait()
    time.sleep(0.2)
    t0 = time.monotonic()
    try:
        ax.status()
        G["after_port_gone"] = "no error"
    except Exception as e:                   # noqa: BLE001
        G["after_port_gone"] = f"{type(e).__module__}.{type(e).__name__}: {e}"[:200]
    G["s_to_error"] = round(time.monotonic() - t0, 2)
    p2, port2 = start_rig(log, phys=300)     # it comes back (a fresh board: not homed, disabled)
    try:
        try:
            ax.status()
            G["after_port_back"] = "the old driver object works again"
        except Exception as e:               # noqa: BLE001
            G["after_port_back"] = f"{type(e).__module__}.{type(e).__name__}: {e}"[:200]
        G["port_name_changed"] = port2 != port
        ax2 = stepdir.StepDirAxis(stepdir.SerialLink(port2), SC)
        G["fresh_board_flags"] = sorted(ax2.flags())
        G["fresh_board_status"] = ax2.status()
    finally:
        end_rig(p2)
    R["port_gone_and_back"] = G


def check_wrong_device():
    """The driver opened on a port that isn't the piston's: a silent board (the scan controller answers nothing to
    ASCII without its framing), and one that answers only '?' as the host-beat Pico does."""
    import pty
    import threading
    W = {}
    for name, answer in (("silent board (as the scan controller's COBS link)", None),
                         ("beat Pico ('?' only)", b"ft-beat 1 beating=0 lease_ms=0 edges=0 feeds=0 expired=0 bad=0\r\n")):
        m, s = pty.openpty()
        got = bytearray()
        stop = threading.Event()

        def pump():
            buf = b""
            while not stop.is_set():
                try:
                    b = os.read(m, 256)
                except OSError:
                    break
                got.extend(b)
                buf += b
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if answer and line.strip() == b"?":
                        os.write(m, answer)

        th = threading.Thread(target=pump, daemon=True)
        th.start()
        t0 = time.monotonic()
        try:
            stepdir.StepDirAxis(stepdir.SerialLink(os.ttyname(s)), SC)
            res = "opened with no error"
        except Exception as e:               # noqa: BLE001
            res = f"{type(e).__name__}: {e}"
        W[name] = dict(result=res, s=round(time.monotonic() - t0, 2), bytes_written_to_it=bytes(got).decode("ascii", "replace"))
        stop.set()
        os.close(s); os.close(m)
    R["wrong_device"] = W


CHECKS = dict(boot=check_boot, protocol=check_protocol, layers=check_500_layers, timing=check_timing, faults=check_faults,
              driver=check_driver_pty, kill=check_kill_host, gone=check_port_gone, wrong=check_wrong_device)

if __name__ == "__main__":
    build()
    for name, fn in CHECKS.items():
        if A.only and name not in A.only.split(","):
            continue
        t0 = time.monotonic()
        try:
            fn()
        except Exception as e:               # noqa: BLE001
            R.setdefault("errors", {})[name] = f"{type(e).__name__}: {e}"
        print(f"{name}: {time.monotonic() - t0:.1f} s", flush=True)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    if A.only and (out / "results.json").exists():       # a part rerun: the other parts stay as they were
        old = json.loads((out / "results.json").read_text())
        old.update(R)
        R = old
    (out / "results.json").write_text(json.dumps(R, indent=1, default=str) + "\n")
    print("wrote", out / "results.json")
