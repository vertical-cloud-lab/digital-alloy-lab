"""A rig for testing the supervisor on the Pico 2 XY2-100 controller: the simulated machine, this branch's driver,
the controller (the Python fake or the firmware's C core) and, between them, the scan board's permit section as
logic (scan-controller/design/spec.md §3a). It follows the whole-machine review's own rigs
(study-rev-a1/review/system/checks/).

The board, logic only (no timing):
- P1 is true while the sample valve is open (the Pi's TRACE_SAMPLE output) and the O2 analyzer's alarm relay is
  closed (taken as the trace reading under RELAY_PPM, unless a test holds it open);
- P2, the host beat on IN4, is true unless a test stops it;
- the latch (the firmware's PERMIT input) is set by a RESET press while P1 and P2 hold, and cleared the moment
  either drops, or when a test trips the board's gate-on time limit;
- IN3 follows the safety relay.

The driver's 20 Hz STATUS thread runs in real time, which simulated time can't feed, so the clock's sleep sends the
same request at least every 0.1 s of simulated time while the controller is armed.
"""
import math
import pathlib
import sys

from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog

FW = pathlib.Path(__file__).resolve().parents[1] / "xy2-100" / "firmware" / "test"
sys.path.insert(0, str(FW))
import xy2core  # noqa: E402

RELAY_PPM = 1500.0                # the analyzer relay's set point, taken as the supervisor's own trip point


def device(kind: str, **kw):
    """The controller: "fake" (ftctl.hw.xy2.FakeXy2Device) or "core" (the firmware's C core, built for the host)."""
    if kind == "core":
        return xy2core.CoreDevice(**kw)
    return xy2.FakeXy2Device(**kw)


class XyRig:
    def __init__(self, program, out_dir, kind="fake", cfg=None, supervisor_cls=None, press_reset=True, flash=b"default",
                 scan_kw=None):
        if supervisor_cls is None:
            from ftctl.supervisor import Supervisor as supervisor_cls
        self.Supervisor = supervisor_cls
        self.cfg = cfg or Config()
        self.prog = program
        self.out_dir = pathlib.Path(out_dir)
        self.clock = SimClock()
        self.m = make_sim_machine(self.cfg, self.clock, program.timing(), seed=1)
        self.w = self.m.world
        self.dev = device(kind, clock=self.clock.now, flash=flash)
        self.scan_kw = dict(scan_kw or {})
        self.press_reset = press_reset     # does the operator press the board's RESET when asked?
        self.latch = False
        self.host_beat = True              # P2
        self.relay_open_until = -1.0       # the analyzer's relay held open, whatever the reading
        self.relay_stuck_open = False
        self.in3_broken = False            # the wire from the safety relay to IN3 is open
        self.presses = []                  # (t, took)
        self.prompts = []                  # every operator prompt, in order
        self.scan = None
        self.sup = None
        self.n_runs = 0
        self._start_hooks = {}             # layer -> [(dt, fn)]: fn(rig) dt seconds into that layer's list
        plain = self.clock.sleep

        def tick(dt):
            while dt > 1e-12:
                step = min(dt, 0.1)
                plain(step)
                dt -= step
                self.step()
        self.clock.sleep = tick
        self.step()

    # ------------------------------------------------------------------ the board
    def p1(self):
        valve = bool(self.m.io.out.get("TRACE_SAMPLE"))
        ppm = float(self.m.io.snapshot()["o2_ppm"])
        relay = (not math.isnan(ppm) and ppm < RELAY_PPM and self.clock.now() >= self.relay_open_until
                 and not self.relay_stuck_open)
        return valve, relay

    def step(self):
        valve, relay = self.p1()
        if self.latch and not (valve and relay and self.host_beat):
            self.latch = False
        self.dev.set_inputs(permit=self.latch, valve_open=valve, o2_ok=relay, host_ok=self.host_beat,
                            safety_ok=bool(self.w.g9se) and not self.in3_broken)
        s = self.scan
        if s is not None and s.st is not None and self.dev.armed:
            try:
                s.status()                 # the driver's 20 Hz STATUS thread, in simulated time
            except xy2.Xy2Error:
                pass

    def press(self):
        """A press of the board's RESET: it takes only while P1 and P2 hold."""
        valve, relay = self.p1()
        took = valve and relay and self.host_beat
        self.presses.append((self.clock.now(), took))
        if took:
            self.latch = True
        self.step()

    def trip_dwell(self):
        """The board's gate-on time limit trips: the latch clears with both permits true."""
        self.latch = False
        self.step()

    def open_relay(self, seconds: float):
        self.relay_open_until = self.clock.now() + seconds
        self.step()

    # ------------------------------------------------------------------ the operator
    def operator(self, kind: str) -> None:
        self.prompts.append(kind)
        if kind == "scan_reset":
            if self.press_reset:
                self.w.at(self.clock.now() + self.w.operator_delay_s, lambda w: self.press())
        else:
            self.w.operator(kind)

    # ------------------------------------------------------------------ a program run
    def supervisor(self, **kw):
        """A new program run on the same machine and the same controller: a new driver object and a new supervisor."""
        self.n_runs += 1
        self.scan = self.m.scan = xy2.Xy2Scan(self.cfg, self.prog.timing(), link=self.dev, heartbeat_hz=0,
                                              reply_timeout_s=0.02, **self.scan_kw)
        out = self.out_dir / f"run{self.n_runs}"
        out.mkdir(parents=True, exist_ok=True)
        self.log = BuildLog(out, self.clock)
        self.sup = self.Supervisor(self.m, self.cfg, self.prog, self.log, self.clock, operator=self.operator, **kw)
        start = self.scan.start

        def started():
            start()
            k = (self.sup.row or {}).get("layer")
            for dt, fn in self._start_hooks.pop(k, []):
                self.w.at(self.clock.now() + dt, lambda w, fn=fn: fn(self))
        self.scan.start = started
        return self.sup

    def in_layer(self, k: int, dt: float, fn) -> None:
        """Call fn(rig) dt seconds after layer k's list starts."""
        self._start_hooks.setdefault(k, []).append((dt, fn))

    def run(self, layers, **kw):
        self.supervisor()
        self.summary = self.sup.run(list(layers), **kw)
        return self.summary

    # ------------------------------------------------------------------ reading the result
    def events(self, kind=None, code=None):
        return [e for e in self.log.events if (kind is None or e["kind"] == kind) and (code is None or e["code"] == code)]

    def fault(self):
        return self.summary.get("fault") or {}

    def controller_fault(self) -> str:
        return xy2.FAULT_NAMES.get(self.dev.fault, str(self.dev.fault)) if self.dev.fault else ""
