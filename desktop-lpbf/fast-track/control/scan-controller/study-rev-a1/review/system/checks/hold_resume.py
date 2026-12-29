"""Pause and resume with the board in the machine: PR 510's supervisor (hold, resume, and the take-up of an ended
build from its state file) driving PR 556's XY2-100 driver and the firmware's C core, with the board's permit latch
modeled between them.

    python hold_resume.py <PR 510's .../fast-track/control> <PR 556's .../fast-track/control> [out.json]

The two branches have never been merged: PR 510's `ftctl/` has no XY2-100 driver, and PR 556's supervisor has no
hold. This check copies PR 510's `ftctl/` to a temporary folder, adds PR 556's `ftctl/hw/xy2.py` and its firmware
host build, and runs the result. Neither checkout is touched.

The board, as `design/spec.md` section 3a describes it (logic only, no timing):
- P1 is true while the sample valve is open and the analyzer's alarm relay is closed (taken here as the trace
  reading under 1,500 ppm, the supervisor's own trip point);
- the latch is set by a press of RESET while P1 is true, and cleared whenever P1 goes false;
- the firmware reads the latch as its PERMIT input, the valve as IN2 and the safety relay's X1 as IN3.
P2 (the host beat) is taken as running for as long as the program is.

Who presses RESET is the open question of finding S4, so each case is run with the press modeled three ways:
"with SAFETY RESET" (a contact block on the station's SAFETY RESET button, pressed only when the supervisor asks for
that button), "in arm()" (the supervisor asks for the board's RESET at the end of every arm(), the fix proposed as F4),
and "in arm(), faults cleared" (F4 plus the driver's RESET_FAULT there, the fix proposed as F5).

No hardware is involved. What this shows is what the two branches' code does when joined this way.
"""
import json
import math
import pathlib
import shutil
import sys
import tempfile

src510 = pathlib.Path(sys.argv[1]).resolve()
src556 = pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="hold_")) / "control"
shutil.copytree(src510 / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy(src556 / "ftctl" / "hw" / "xy2.py", work / "ftctl" / "hw" / "xy2.py")
shutil.copytree(src556 / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

RELAY_PPM = 1500.0
prog = synthetic(80)
out = {}


def fname(code):
    return xy2.FAULT_NAMES.get(code, code)


class Rig:
    """One machine: the simulated world, the C core as the controller, and the board's latch between them."""

    def __init__(self, cfg, press, dev=None, clock=None, m=None, name="build"):
        self.cfg = cfg
        self.press_model = press
        self.clock = clock or SimClock()
        self.m = m or make_sim_machine(cfg, self.clock, prog.timing(), seed=1)
        self.w = self.m.world
        self.dev = dev or xy2core.CoreDevice(clock=self.clock.now)
        self.latch = False
        self.presses = []
        self.latch_log = []
        self.scan = None
        self.logdir = pathlib.Path(tempfile.mkdtemp(prefix="hold_log_"))
        self.name = name
        self.hooks = {}                    # layer -> what happens 0.3 s into that layer's first marking
        self.relay_open_until = -1.0       # the analyzer's relay held open by an event, whatever the reading
        if not hasattr(self.clock, "_plain_sleep"):
            self.clock._plain_sleep = self.clock.sleep
        plain = self.clock._plain_sleep

        def tick(dt):
            while dt > 0:
                step = min(dt, 0.1)
                plain(step)
                dt -= step
                self.step()
        self.clock.sleep = tick
        self.step()

    # ---- the board
    def p1(self):
        valve = bool(self.m.io.out.get("TRACE_SAMPLE"))
        try:
            ppm = float(self.m.io.snapshot()["o2_ppm"])
        except Exception:                                    # noqa: BLE001
            ppm = math.nan
        relay = (not math.isnan(ppm)) and ppm < RELAY_PPM and self.clock.now() >= self.relay_open_until
        return valve, relay

    def step(self):
        valve, relay = self.p1()
        if self.latch and not (valve and relay):
            self.latch = False
            self.latch_log.append((round(self.clock.now(), 1), "cleared: " + ("valve shut" if not valve else "O2 relay open")))
        self.dev.set_inputs(permit=self.latch, valve_open=valve, o2_ok=relay, safety_ok=bool(self.w.g9se))
        s = self.scan
        if s is not None and s.st is not None and self.dev.armed:
            try:
                s.status()                                   # the driver's 20 Hz STATUS thread, in simulated time
            except Exception:                                # noqa: BLE001
                pass

    def press(self, who):
        valve, relay = self.p1()
        took = valve and relay
        self.presses.append((round(self.clock.now(), 1), who, "latch set" if took else
                             "no effect: " + ("valve shut" if not valve else "O2 relay open")))
        if took and not self.latch:
            self.latch = True
            self.latch_log.append((round(self.clock.now(), 1), "set by " + who))
        self.step()

    # ---- the supervisor
    def supervisor(self, name=None):
        self.scan = self.m.scan = xy2.Xy2Scan(self.cfg, prog.timing(), link=self.dev, heartbeat_hz=0,
                                              reply_timeout_s=0.02)
        log = BuildLog(self.logdir, self.clock, name=name or self.name) if "name" in BuildLog.__init__.__code__.co_varnames \
            else BuildLog(self.logdir, self.clock)
        sup = Supervisor(self.m, self.cfg, prog, log, self.clock)
        self.sup, self.log = sup, log
        start = self.scan.start

        def started():                     # the simulated world's own layer hooks hang on its simulated scan card
            start()
            k = (sup.row or {}).get("layer")
            fn = self.hooks.pop(k, None)
            if fn is not None:
                self.w.at(self.clock.now() + 0.3, fn)
        self.scan.start = started
        if self.press_model == "with SAFETY RESET":
            press_reset = self.w.press_reset

            def pressed():
                press_reset()
                self.press("the SAFETY RESET button")
            self.w.press_reset = pressed
        elif self.press_model.startswith("in arm()"):
            arm = sup.arm

            def armed():
                arm()
                self.press("the prompt at the end of arm()")
                if self.press_model.endswith("faults cleared"):
                    try:
                        self.scan.reset_fault()
                    except xy2.Xy2Error as e:
                        self.presses.append((round(self.clock.now(), 1), "RESET_FAULT", "refused: %s" % e))
            sup.arm = armed
        return sup

    def result(self, s):
        f = s.get("fault") or {}
        rows = [(int(r["layer"]), int(bool(r.get("complete"))), int(bool(r.get("held"))), int(bool(r.get("redo"))))
                for r in self.log.layers]
        return dict(result=s["result"], fault=f.get("code"), message=(f.get("message") or "")[:230] or None,
                    layers_done=s.get("layers_done"), final_state=s.get("final_state"),
                    holds=[dict(layer=h.get("layer"), code=h.get("code"), message=(h.get("message") or "")[:160],
                                held_s=h.get("s")) for h in s.get("holds", [])],
                    layer_rows_layer_complete_held_redo=rows,
                    frames_run_in_each_list_executed=[int(len(self.dev.list_frames(i)))
                                                      for i in range(len(self.dev.executed))],
                    controller_fault_at_the_end=fname(self.dev.fault), controller_armed_at_the_end=bool(self.dev.armed),
                    latch_at_the_end=self.latch, resets=self.presses, latch=self.latch_log,
                    emission_at_the_end=bool(self.w.emission))


def lid(rig, layer=1, shut_after=60.0):
    """PR 510's own test event: the lid opened while a layer is being marked, shut again a minute later."""
    def open_lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + shut_after, lambda w2: setattr(w2, "lid_closed", True))
    rig.hooks[layer] = open_lid


def o2(rig, layer=1, ppm=5000.0):
    """A burst of air while a layer is being marked: the box's O2 set to 5,000 ppm at once; the purge then clears it."""
    def burst(w):
        w.o2 = max(w.o2, ppm)
    rig.hooks[layer] = burst


def relay(rig, layer=1, for_s=5.0):
    """The analyzer's relay opens for 5 s while a layer is being marked, with the supervisor's own reading still under
    its limit: the relay's set point a little under the supervisor's, or a reading that differs between the two."""
    def trip(w):
        rig.relay_open_until = w.clock.now() + for_s
    rig.hooks[layer] = trip


def asked(rig, layer=1):
    """A person asks for a hold while layer 1 is being marked (PR 510's request_hold()): the layer finishes, and the
    build is held as the next one starts. Nothing is wrong with the machine."""
    def ask(w):
        rig.sup.request_hold("a person asked for a hold")
    rig.hooks[layer] = ask


PRESSES = ("with SAFETY RESET", "in arm()", "in arm(), faults cleared")


def guarded(fn):
    try:
        return fn()
    except Exception as e:                                   # noqa: BLE001
        return "did not run: %r" % (e,)


# ---- 0. no fault: does the joined code build at all?
def plain(press):
    rig = Rig(Config(), press)
    sup = rig.supervisor()
    return rig.result(sup.run([0, 1, 2], finish=False))


out["0. three layers, no event"] = {p: guarded(lambda p=p: plain(p)) for p in PRESSES}


# ---- 1. hold and resume in one run (Config.hold.enabled)
def held(press, event):
    cfg = Config()
    cfg.hold.enabled = True
    rig = Rig(cfg, press)
    sup = rig.supervisor()
    event(rig)
    rig.w.auto_resume_s = 200.0                    # the simulated operator asks for the resume 200 s into every hold
    rig.w.resume_hooks.append(sup.request_resume)
    return rig.result(sup.run([0, 1, 2, 3], finish=False))


out["1a. hold on; the lid opened in layer 1, shut after 60 s; a resume asked 200 s into each hold"] = {
    p: guarded(lambda p=p: held(p, lid)) for p in PRESSES}
out["1b. hold on; O2 jumps to 5,000 ppm in layer 1; a resume asked 200 s into each hold"] = {
    p: guarded(lambda p=p: held(p, o2)) for p in PRESSES}


out["1c. hold on; the board's O2 relay opens for 5 s in layer 1; a resume asked 200 s into each hold"] = {
    p: guarded(lambda p=p: held(p, relay)) for p in PRESSES}


out["1d. hold on; a person asks for a hold during layer 1; a resume asked 200 s into each hold"] = {
    p: guarded(lambda p=p: held(p, asked)) for p in PRESSES}


# ---- 2. hold off (the default): the build ends; then `python -m ftctl resume` takes it up from the state file
def taken_up(press, event, new_board):
    cfg = Config()
    rig = Rig(cfg, press, name="b")
    sup = rig.supervisor("b")
    event(rig)
    first = rig.result(sup.run([0, 1, 2, 3], finish=False))
    sp = sup.state_path
    state = json.loads(sp.read_text()) if sp.exists() else None
    if not state or state.get("next_layer") is None:
        return dict(first_run=first, state_file=state and {k: state.get(k) for k in ("status", "next_layer", "fault")},
                    take_up="nothing to take up")
    # the cause is cleared by hand before the take-up
    rig.w.lid_closed = True
    rig.clock.sleep(120.0)
    dev = xy2core.CoreDevice(clock=rig.clock.now) if new_board else rig.dev
    rig2 = Rig(cfg, press, dev=dev, clock=rig.clock, m=rig.m, name="b-r1")
    rig2.latch = False if new_board else rig.latch
    sup2 = rig2.supervisor("b-r1")
    k = int(state["next_layer"])
    second = rig2.result(sup2.run([int(x) for x in state["layers"]], finish=False, resume_layer=k))
    return dict(first_run=first, state_file={k2: state.get(k2) for k2 in ("status", "next_layer", "layers", "fault")},
                take_up=second)


for tag, new_board in (("the same board, not restarted", False), ("a spare board fitted first", True)):
    out[f"2a. hold off; the lid opened in layer 1; then taken up from the state file, {tag}"] = {
        p: guarded(lambda p=p: taken_up(p, lid, new_board)) for p in PRESSES}
out["2b. hold off; O2 jumps to 5,000 ppm in layer 1; then taken up from the state file, the same board"] = {
    p: guarded(lambda p=p: taken_up(p, o2, False)) for p in PRESSES}

text = json.dumps(out, indent=1, default=str)
for case, by_press in out.items():
    print(case)
    for press, r in by_press.items():
        if isinstance(r, str):
            print("   %-26s %s" % (press, r))
            continue
        for tag, x in (("", r),) if "result" in r else (("first run: ", r["first_run"]), ("take-up: ", r["take_up"])):
            if isinstance(x, str):
                print("   %-26s %s%s" % (press, tag, x))
                continue
            print("   %-26s %s%s, %s layers done, fault %s, holds %s, controller fault %s, latch %s" % (
                press, tag, x["result"], x["layers_done"], x["fault"], [(h["layer"], h["code"]) for h in x["holds"]],
                x["controller_fault_at_the_end"], x["latch_at_the_end"]))
            print("   %-26s    rows (layer, complete, held, redo) %s; frames per list %s" % (
                "", x["layer_rows_layer_complete_held_redo"], x["frames_run_in_each_list_executed"]))
            if x.get("message"):
                print("   %-26s    %s" % ("", x["message"]))
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(text + "\n")
