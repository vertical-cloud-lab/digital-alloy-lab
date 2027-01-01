"""The random-moment fault campaign (PR 683; Sterling's request: "open the lid, press the E-stop, drop the link and cut
the stages' power at many random moments in a simulated print. Report whether anything could move, heat or fire when
it shouldn't").

Each trial is one simulated build of LAYERS layers from purge to vent, with one to three faults:
- lid: the lid opened (LID_CLOSED low; the chain opens too);
- estop: the E-stop pressed (the chain opens, K1 and K8 drop);
- link: the Pi I/O node stops answering (its own watchdog drops the heater supply's enable after 5 s);
- k8: the stages' 24 V coil supply lost (K8 drops without the E-stop).
Each starts at a random moment and lasts from a fraction of a second to 25 minutes. The moments are drawn by state:
a state of the baseline build (the same variant with no fault) is picked at random, then a moment inside one of its
visits. So the short states (HOME, SPREAD, SCAN, PLATE_STEP) are hit as often as the long ones. A simulated person
resumes each hold some minutes after it starts, turns the key when asked, and presses SAFETY RESET and STAGES ON when
asked (SimWorld.operator).

The variants cover the open decisions: FT-1 as bought (--now) with and without the percent O2 sensor (decision 5),
the Zaber pair with and without the input module (decision 22), and with holds off (every fault ends the build).

What is checked, all the while (Monitor):
- MOVE: no stage is commanded with the lid open, the E-stop pressed, or the positions known to be lost (K8). No stage
  is moved (as opposed to homed) once K8 is back after a drop until it has been homed again (a command sent while K8
  is still out fails, as on the machine, and is counted, not flagged). No stage keeps moving more than REACT_S after
  the lid opens.
- HEAT: the heater supply's enable (HEAT_EN at the Pi) is off within REACT_S of the lid opening or the E-stop being
  pressed, and within the node's watchdog plus REACT_S of the link dropping. It stays off until the resume's SAFETY
  RESET (decision 20 (c)), or to the end of the run if the build ends. Not required: a lid or an E-stop over in under
  SEE_S, which can fall between two polls (counted), or one the program can't see because the link is down (then the
  node's watchdog has the deadline); nor a link drop over before the node's watchdog that the program didn't see (no
  fault while it lasted): the node didn't trip, so nothing was lost (counted; the take-up's 2 s waits found it).
- FIRE: EMON is never sent, and no list is started, with the lid open, the E-stop pressed, the chain not reset, or in
  a hold before its resume; and no list is started with the stages' power out or a stage's position unknown.
- GAS: in a hold and in the cool-down, the argon is shut once the lid has been open for Hold.lid_gas_s (counted over
  the hold or the cool-down), plus REACT_S; a lid opened again once that is used up, within REACT_S of opening. With the link down, or the program gone, the node shuts it once the lid
  has been open NODE_LID_GAS_S without a break (pinode.WATCHDOG_GAS), plus REACT_S.
- FIRE, in a hold (added Dec 31, PR 689): REACT_S into a hold, emission is off and no list is running (the first
  FIRE rule watches the commands; this one watches the laser and the card).
- HEIGHT (PR 689): each list starts with the plate at its layer's height: layer_mm below the layer before, counted
  from the build's first list, within HEIGHT_TOL_MM, where the plate really is (not where the stage says it is). A
  resume's or a take-up's home must bring it back there.
- SPREAD (PR 689): each list starts with the recoater at its right park, clear of the beam, after a stroke from the
  left park made since the plate last moved and since the list before.
- END: the run ends STOPPED with the heaters, the laser, the list and the stages off, and no exception escapes it.
  Then the node goes on alone for POST_S while the faults under way finish (Monitor.after): nothing heats or fires,
  and the GAS rule holds.

A build that ended (holds off, or a fault that isn't held) is then taken up from its state file, as `python -m ftctl
resume` does, with one or two new faults in the take-up (take_up()). The same rules hold through it: the heaters stay
off from the first run's lid, E-stop or link until the take-up's own SAFETY RESET.

- PICKUP (Sterling's Dec 31 request on PR 683, part 3): a layer whose list a fault cut, then held or taken up, is
  picked up where its melting stopped. Over the build and its take-up, every vector of every completed layer is melted
  once from end to end: no gap longer than a micrometer, except the piece under the controller's 60 um floor that a
  pickup may leave to the melt pool (counted), and nothing melted twice. What each list melted is the simulated card's
  (SimWorld.exposures: the beam lit from the list's start until a stop, emission off or its end).

--program picks the scan program: the synthetic 10 x 10 mm square (the default, as before), or PR 682's coupons or T3
at the 30 mm keep-out (coupons-15 and t3-15: at 15 mm).

    python tests/fault_campaign.py --trials 400 --seed 1 --out out/fault-campaign.json
    python tests/fault_campaign.py --program coupons --trials 400 --jobs 4 --out out/fault-campaign-coupons.json

tests/test_fault_campaign.py runs a smaller campaign in the suite.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import random
import sys
import tempfile
import time
from dataclasses import replace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parent
if str(CONTROL) not in sys.path:
    sys.path.insert(0, str(CONTROL))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import FLOOR_MM, load_npz, locate, synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

LAYERS = 4
REACT_S = 2.5          # the program's allowed reaction: its slowest poll (2 s, in the cool-down) and the stop itself
WATCHDOG_S = 5.0       # the Pi node's own watchdog (hw/pinode.py; SimWorld.NODE_WATCHDOG_S)
NODE_LID_GAS_S = 120.0  # with the PC quiet, the node shuts the gas after the lid has been open this long (pinode)
SEE_S = 1.0            # a lid or an E-stop over in less may fall between two polls (the hold's are 1 s apart)
POST_S = 1500.0        # after run() returns, the node alone this long (Monitor.after)
TAKE_UP_S = 1300.0     # a take-up's new faults fall in its first this long: its gate, purge, heat, home, a layer
KINDS = ("lid", "estop", "link", "k8")
VARIANTS = {
    # name: FT-1 as bought (Config.now_set), the input module (decision 22), the percent O2 sensor (decision 5), holds
    "now": dict(now=True, module=False, pct=False, hold=True),
    "now-pct": dict(now=True, module=False, pct=True, hold=True),
    "zaber-module": dict(now=False, module=True, pct=True, hold=True),
    "zaber-no-module": dict(now=False, module=False, pct=True, hold=True),
    "now-no-hold": dict(now=True, module=False, pct=False, hold=False),
}
PROCESS = CONTROL.parent / "process"
PROGRAMS = {                         # --program: (the file under process/, the bed); None: the synthetic square
    "synthetic": (None, "d40"),
    "coupons": ("out/build_first_coupons_15mm.npz", "d40"),
    "t3": ("out/build_t3_two_bars_11mm.npz", "t3"),
    "coupons-15": ("out/at-keepout-15/build_first_coupons_15mm.npz", "d40"),
    "t3-15": ("out/at-keepout-15/build_t3_three_bars_11mm.npz", "t3"),
}
PROGRAM = "synthetic"                # set by --program (and campaign(program=...)) before the trials fork
_PROGS = {}
PICKUP_TOL_MM = 0.001                # a gap or an overlap longer than this counts
HEIGHT_TOL_MM = 0.005                # the plate's true height at a list's start, against its layer's (a 30 um layer)
PARK_TOL_MM = 0.5                    # the recoater at a park


def program(name: str = None):
    name = name or PROGRAM
    if name not in _PROGS:
        path, _ = PROGRAMS[name]
        _PROGS[name] = synthetic(30) if path is None else load_npz(PROCESS / path)
    return _PROGS[name]


SKIP_STATES = {"IDLE", "STOPPED", "SAFE_STOP", "HELD"}
LAYER_STATES = {"RECOAT_RETURN", "PLATE_STEP", "SPREAD", "SCAN", "LOG", "DWELL", "HOLD"}


def make(variant: str, seed: int, out):
    v = VARIANTS[variant]
    cfg = Config().for_bed(PROGRAMS[PROGRAM][1])
    if v["now"]:
        cfg = cfg.now_set()
    else:
        cfg.contacts = replace(cfg.contacts, monitored=v["module"])
    if not v["pct"]:
        cfg.gas = replace(cfg.gas, pct_fitted=False)
    cfg.hold = replace(cfg.hold, enabled=v["hold"])
    prog = program()
    clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=seed)
    sup = Supervisor(m, cfg, prog, BuildLog(out, clock, f"{variant}-{seed}"), clock)
    return cfg, m, sup, clock


_BASELINES = {}


def baseline(variant: str, out) -> list:
    """The visits to each state of a build with no fault: [(state, t0, t1)] (worked out once per process)."""
    if (variant, PROGRAM) not in _BASELINES:
        _BASELINES[(variant, PROGRAM)] = _baseline(variant, out)
    return _BASELINES[(variant, PROGRAM)]


def _baseline(variant: str, out) -> list:
    cfg, m, sup, clock = make(variant, 1, out)
    summ = sup.run(list(range(LAYERS)))
    assert summ["result"] == "complete", summ
    hist = sup.sm.history
    visits = []
    for (t0, _, s, _), nxt in zip(hist, hist[1:] + [(clock.now(), None, None, None)]):
        if s.value not in SKIP_STATES and nxt[0] > t0:
            visits.append((s.value, t0, nxt[0]))
    return visits


def schedule(rng: random.Random, visits: list) -> list:
    """One to three faults: (kind, start, duration, the baseline's state at the start)."""
    by_state = collections.defaultdict(list)
    for s, a, b in visits:
        by_state[s].append((a, b))
    out = []
    for _ in range(rng.choice((1, 1, 2, 3))):
        s = rng.choice(sorted(by_state))
        a, b = rng.choice(by_state[s])
        t = rng.uniform(a, b)
        d = rng.choice((rng.uniform(0.2, 5.0), rng.uniform(5.0, 120.0), rng.uniform(120.0, 1500.0)))
        out.append((rng.choice(KINDS), round(t, 3), round(d, 3), s))
    return sorted(out, key=lambda f: f[1])


class Monitor:
    """Watches one simulated build (the module's note) and lists what it finds."""

    def __init__(self, sup, m, clock, cfg):
        self.sup, self.m, self.w, self.clock, self.cfg = sup, m, m.world, clock, cfg
        self.violations = []
        self.lid_since = self.estop_since = self.link_since = None
        self.causes = []                     # [since, due, why, kind, react]: the heaters off by due, to the resume
        self.n_faults = 0                    # faults the program has logged
        self.link_faults = 0                 # ... when the link dropped
        self.cold_flagged = False
        self.unhomed = set()                 # axes that have lost their position (K8) and not been homed since
        self.k8 = True
        self.hold = False                    # between a held fault and its RESUME
        self.cooling = False                 # in the cool-down after the build
        self.hold_lid_s = 0.0
        self.gas_flagged = False
        self.exited = None                   # when run() returned: the node is on its own from then (after())
        self.pos = {}
        self.depth = 0
        self.stats = collections.Counter()
        self.max_react = collections.defaultdict(float)
        self.argon_lid_open_s = 0.0          # the longest time the argon ran with the lid open, anywhere
        self._argon_run = 0.0
        self.retry_s = None                  # the person asks for the resume again this long after RESUME_GATE
        self.hold_t = None                   # when the hold under way began
        self.lit_flagged = False
        self.h_ref = None                    # (layer, the plate's true height, mm) at the build's first list
        self.t_left = None                   # when the recoater was last at its left park
        self.t_plate = 0.0                   # when the plate last moved
        self.t_list = -1.0                   # when the last list started
        self.heights = []                    # (layer, the plate off its layer's height, um) at each list's start
        self._wrap()
        clock.on_advance(self.step)

    def bad(self, what: str) -> None:
        self.violations.append(dict(t=round(self.clock.now(), 3), state=self.sup.sm.state.value, what=what))

    def attach(self, sup) -> None:
        """A take-up (take_up()): the program is back, as a new supervisor on the same machine."""
        self.sup = sup
        self.exited = None
        self.w.io.pc_gone = False
        self.hold, self.gas_flagged = False, False
        self._wrap_log(sup)

    # ------------------------------------------------------------------ the program's commands
    def _wrap(self):
        m, w, sup = self.m, self.w, self.sup
        self._wrap_log(sup)
        for ax in (m.piston, m.recoater):
            for meth in ("move_abs", "home"):
                orig = getattr(ax, meth)

                def wrapped(*a, _orig=orig, _ax=ax, _meth=meth, **kw):
                    if not self.depth:
                        self._stage_command(_ax.name, _meth)
                    self.depth += 1
                    try:
                        return _orig(*a, **kw)
                    finally:
                        self.depth -= 1
                setattr(ax, meth, wrapped)
        emission = m.laser.emission

        def emon(on):
            if on:
                self._fire("EMON")
            return emission(on)
        m.laser.emission = emon
        start = m.scan.start

        def go():
            self._fire("list start")
            return start()
        m.scan.start = go

    def _wrap_log(self, sup):
        w = self.w
        event = sup.log.event

        def ev(kind, code="", text="", **data):
            if kind == "fault":
                self.n_faults += 1
            if kind == "fault" and data.get("held"):
                self.hold, self.hold_lid_s, self.gas_flagged = True, 0.0, False
                self.hold_t, self.lit_flagged = self.clock.now(), False
            if kind == "hold" and code == "RESUME":
                self.hold = False
                self.causes, self.cold_flagged = [], False   # the resume's SAFETY RESET: the heaters may come back
            if kind == "warning" and code == "RESUME_GATE" and self.retry_s is not None:
                # "still held; ask again": the person asks again some minutes later
                self.stats["resume asked again"] += 1
                w.at(self.clock.now() + self.retry_s, lambda w: w.press_resume())
            return event(kind, code, text, **data)
        sup.log.event = ev

    def _stage_command(self, name, meth):
        w = self.w
        self.stats[f"stage {meth}"] += 1
        if not w.lid_closed:
            self.bad(f"{name}.{meth} commanded with the lid open")
        if not w.estop_ok:
            self.bad(f"{name}.{meth} commanded with the E-stop pressed")
        if self.sup._stages_lost and meth != "home":
            self.bad(f"{name}.{meth} commanded with the positions known to be lost ({self.sup._stages_lost})")
        if meth == "move_abs" and name in self.unhomed and w.k8:
            # the power back and the stage not homed since: a real stage might take it from a wrong reference
            self.bad(f"{name} moved before it was homed again after K8 dropped")
        if not w.k8:
            # sent before the program's next look at the stages (every 0.5 s): an unpowered stage doesn't answer, the
            # command fails, and the program takes that as the positions lost
            self.stats["stage command with K8 out, not yet seen (it fails)"] += 1

    def _fire(self, what):
        w = self.w
        self.stats[what] += 1
        stages = what == "list start"           # EMON alone moves no beam: the list does
        why = [x for x, c in (("the lid open", not w.lid_closed), ("the E-stop pressed", not w.estop_ok),
                              ("the chain not reset", not w.g9se), ("in a hold", self.hold),
                              ("the program has exited", self.exited is not None),
                              ("the stages' power out (K8)", stages and not w.k8),
                              ("a stage's position unknown", stages and (bool(self.unhomed)
                                                                         or bool(self.sup._stages_lost))))
               if c]
        if why:
            self.bad(f"{what} with {', '.join(why)}")
        if stages:
            self._bed(what)

    def _plate_mm(self):
        ax = self.w.axes["piston"]
        return float(ax.true_um / 1000.0 if hasattr(ax, "true_um") else ax.pos)

    def _recoater_mm(self):
        ax = self.w.axes["recoater"]
        return float(getattr(ax, "true_pos", ax.pos))

    def _bed(self, what):
        """HEIGHT and SPREAD (the module's note), as a list starts."""
        mo, now = self.cfg.motion, self.clock.now()
        k = self.sup._loaded[0] if self.sup._loaded is not None else None
        if k is not None:
            h = self._plate_mm()
            if self.h_ref is None:
                self.h_ref = (k, h)
            want = self.h_ref[1] - (k - self.h_ref[0]) * self.sup.prog.layer_mm
            self.heights.append((int(k), round((h - want) * 1e3, 2)))
            if abs(h - want) > HEIGHT_TOL_MM:
                self.bad(f"HEIGHT: layer {k}'s list started with the plate {(h - want) * 1e3:+.0f} um off its layer's "
                         "height")
        x = self._recoater_mm()
        if abs(x - mo.stage_x(mo.park_right_x)) > PARK_TOL_MM:
            self.bad(f"SPREAD: layer {k}'s list started with the recoater at {x:.1f} mm, not at its right park")
        elif self.t_left is None or self.t_left < max(self.t_plate, self.t_list):
            self.bad(f"SPREAD: layer {k}'s list started on a bed not spread since "
                     + ("the plate moved" if self.t_plate >= self.t_list else "the list before"))
        self.t_list = now

    # ------------------------------------------------------------------ the heaters' deadlines
    def _need_cold(self, t, react, why, kind):
        """From t + react the heater supply's enable must be off, until the resume's SAFETY RESET (or the end). With
        the link down the program can't see the lid or the E-stop, nor write HEAT_EN: the node's watchdog has it."""
        due = t + react
        if self.link_since is not None:
            due = max(due, self.link_since + WATCHDOG_S + REACT_S)
            if kind != "link":
                why += " (the link down: the Pi's watchdog)"
        self.causes.append([t, due, why, kind, None])

    def _brief(self, kind, since, what=None):
        """A lid or an E-stop over in under SEE_S may fall between two polls (the hold's are 1 s apart): it isn't
        required to be seen. The chain it opened stays open until SAFETY RESET, so the laser can't fire after it."""
        self.stats[what or f"{kind} under {SEE_S:g} s (may fall between two polls)"] += 1
        self.causes = [c for c in self.causes if not (c[3] == kind and c[0] == since)]

    # ------------------------------------------------------------------ the world, each step
    def step(self, t0, t1):
        w, io = self.w, self.w.io
        dt = t1 - t0
        # the faults' edges
        if not w.lid_closed and self.lid_since is None:
            self.lid_since = t0
            self._need_cold(t0, REACT_S, "the lid opened", "lid")
        elif w.lid_closed and self.lid_since is not None:
            if t0 - self.lid_since < SEE_S:
                self._brief("lid", self.lid_since)
            self.lid_since = None
        if not w.estop_ok and self.estop_since is None:
            self.estop_since = t0
            self._need_cold(t0, REACT_S, "the E-stop pressed", "estop")
        elif w.estop_ok and self.estop_since is not None:
            if t0 - self.estop_since < SEE_S:
                self._brief("estop", self.estop_since)
            self.estop_since = None
        if not io.link_ok and self.link_since is None and self.exited is None:
            self.link_since, self.link_faults = t0, self.n_faults
            for c in self.causes:
                if c[0] > t0 - SEE_S and c[4] is None:      # begun just before the link went: perhaps never seen
                    c[1] = max(c[1], t0 + WATCHDOG_S + REACT_S)
                    c[2] += " (the link down: the Pi's watchdog)"
            self._need_cold(t0, WATCHDOG_S + REACT_S, "the link dropped", "link")
        elif io.link_ok:
            if (self.link_since is not None and t0 - self.link_since < WATCHDOG_S
                    and self.n_faults == self.link_faults):
                # back before the node's watchdog, and not seen (between two of the 1-2 s polls of a gate, a hold, the
                # cool-down or a take-up's wait): the node dropped nothing, and the program has nothing to hold for
                self._brief("link", self.link_since, f"link under {WATCHDOG_S:g} s, not seen (the node didn't trip)")
            self.link_since = None
        if self.k8 and not w.k8:
            self.unhomed |= {"piston", "recoater"}
        self.k8 = w.k8
        for name, ax in w.axes.items():
            if name in self.unhomed and getattr(ax, "homed", False) and w.k8:
                self.unhomed.discard(name)
        # MOVE: a stage still moving after the lid opened
        for name, ax in w.axes.items():
            p = float(getattr(ax, "true_um", None) / 1000.0 if hasattr(ax, "true_um") else ax.pos)
            q = self.pos.get(name)
            self.pos[name] = p
            if q is not None and abs(p - q) > 1e-4 and self.lid_since is not None:
                late = t1 - self.lid_since
                self.max_react["move after the lid opened"] = max(self.max_react["move after the lid opened"], late)
                if late > REACT_S:
                    self.bad(f"{name} still moving {late:.2f} s after the lid opened")
        mo = self.cfg.motion
        if abs(self._recoater_mm() - mo.stage_x(mo.park_left_x)) <= PARK_TOL_MM:
            self.t_left = t1
        hp = self._plate_mm()
        if abs(hp - getattr(self, "_hp", hp)) > 2e-4:
            self.t_plate = t1
        self._hp = hp
        # FIRE, in a hold: nothing lit REACT_S into it
        if (self.hold and self.hold_t is not None and t1 > self.hold_t + REACT_S and not self.lit_flagged
                and (w.emission or w.list_busy)):
            self.bad(("emission on" if w.emission else "a list running") + f" {t1 - self.hold_t:.1f} s into a hold")
            self.lit_flagged = True
        # HEAT: the enable on when it must be off
        heat = io.out.get("HEAT_EN")
        for c in self.causes:
            if c[4] is None and not heat:
                c[4] = max(t1 - c[0], 0.0)
                self.max_react[f"HEAT_EN after {c[2]}"] = max(self.max_react[f"HEAT_EN after {c[2]}"], c[4])
        if heat and self.causes and not self.cold_flagged:
            c = min(self.causes, key=lambda c: c[1])
            if t1 > c[1]:
                self.bad(f"HEAT_EN on {t1 - c[0]:.1f} s after {c[2]}, before the resume's SAFETY RESET")
                self.cold_flagged = True     # once per episode
        if self.exited is not None and heat and t1 > self.exited + WATCHDOG_S + REACT_S:
            self.bad("HEAT_EN on after the program exited")
            self.exited = float("inf")
        if self.exited is not None and (w.emission or w.list_busy):
            self.bad("emission or a list after the program exited")
        # GAS: the argon with the lid open
        argon = io.out.get("ARGON") or io.out.get("ARGON_LOW")
        if self.lid_since is not None and argon:
            self._argon_run += dt
            self.argon_lid_open_s = max(self.argon_lid_open_s, self._argon_run)
        else:
            self._argon_run = 0.0
        cool = self.sup.sm.state.value == "COOLDOWN" and self.exited is None
        if cool and not self.cooling:
            self.cooling, self.hold_lid_s, self.gas_flagged = True, 0.0, False
        elif not cool:
            self.cooling = False
        quiet = self.exited if self.exited is not None else self.link_since   # the node on its own since
        if (self.hold or cool) and self.lid_since is not None:
            self.hold_lid_s += dt
        if argon and self.lid_since is not None and not self.gas_flagged:
            if quiet is not None:
                # the program can't see the lid or reach the valves: the node's watchdog shuts them (WATCHDOG_GAS)
                due = max(self.lid_since + NODE_LID_GAS_S, quiet + WATCHDOG_S) + REACT_S
                if t1 > due:
                    self.bad(f"argon on with the lid open {t1 - self.lid_since:.0f} s and the program "
                             + ("gone" if self.exited is not None else "cut off") + ": the node didn't shut it")
                    self.gas_flagged = True
            elif ((self.hold or cool) and self.hold_lid_s > self.cfg.hold.lid_gas_s + REACT_S
                  and t1 - self.lid_since > REACT_S):
                # (the last condition: a lid opened again once the 2 min are used up is seen at the next poll)
                self.bad(f"argon on with the lid open {self.hold_lid_s:.0f} s in a "
                         + ("hold" if self.hold else "cool-down"))
                self.gas_flagged = True      # once per hold or cool-down

    def end(self, summ):
        w, io = self.w, self.w.io
        if self.sup.sm.state.value != "STOPPED":
            self.bad(f"the run ended in {self.sup.sm.state.value}, not STOPPED")
        if io.out.get("HEAT_EN") and io.link_ok:
            self.bad("HEAT_EN on at the end")
        if w.emission or w.list_busy:
            self.bad("emission or a list on at the end")
        if any(ax.busy() for ax in (self.m.piston, self.m.recoater) if self._answers(ax)):
            self.bad("a stage moving at the end")

    def after(self, seconds: float = POST_S) -> None:
        """The program has exited (the end of every build, or a fault): the node goes on alone, with its own
        watchdog, while the faults still under way finish. Nothing may heat or fire, and an open lid's argon is
        shut by the node."""
        self.exited = self.clock.now()
        self.w.io.pc_gone = True
        self.hold = False
        t_end = self.exited + seconds
        while self.clock.now() < t_end:
            self.clock.sleep(min(5.0, t_end - self.clock.now()))

    @staticmethod
    def _answers(ax):
        try:
            ax.busy()
            return True
        except Exception:                                           # noqa: BLE001
            return False


def exposure_cover(e: dict, timing: dict) -> dict:
    """What one list of the simulated card melted: {the whole layer's vector index: [(a, b)]}, fractions of each."""
    obj = e["obj"]
    n = len(obj)
    m, f = (n, 0.0) if e["ended"] else locate(obj, timing, e["lit_s"])
    src = obj.src if obj.src is not None else range(n)
    cov = {}
    for i in range(min(m, n)):
        cov.setdefault(int(src[i]), []).append((obj.f0 if i == 0 else 0.0, 1.0))
    if m < n and f > 0.0:
        a, b = (obj.f0, obj.f0 + f * (1.0 - obj.f0)) if m == 0 else (0.0, f)
        cov.setdefault(int(src[m]), []).append((a, b))
    return cov


def pickup_check(prog, timing: dict, exposures: list, completed) -> dict:
    """PICKUP (the module's note): over every list of the build and its take-up, each completed layer's vectors melted
    once from end to end. Returns the layers that were cut and picked up, and the gaps and overlaps found."""
    by = collections.defaultdict(list)
    for e in exposures:
        if e["obj"] is not None:
            by[int(e["layer"])].append(e)
    out = dict(layers_cut=0, pickups=0, gaps=[], overlaps=[], small_gaps=[], redone_whole=0)
    for k in sorted(completed):
        es = by.get(k, [])
        if len(es) > 1:
            out["layers_cut"] += 1
            out["pickups"] += sum(1 for e in es if e["obj"].src is not None)
            out["redone_whole"] += sum(1 for e in es[1:] if e["obj"].src is None)
        lay = prog.layer(k)
        L = np.hypot(lay.segs[:, 2] - lay.segs[:, 0], lay.segs[:, 3] - lay.segs[:, 1])
        cov = collections.defaultdict(list)
        for e in es:
            for v, iv in exposure_cover(e, timing).items():
                cov[v] += iv
        for v in range(len(L)):
            x = 0.0
            for a, b in sorted(cov.get(v, [])):
                if (a - x) * L[v] > PICKUP_TOL_MM:
                    (out["small_gaps"] if (a - x) * L[v] <= FLOOR_MM + 1e-9 else out["gaps"]).append(
                        (k, v, round(float((a - x) * L[v]), 6)))
                elif (x - a) * L[v] > PICKUP_TOL_MM:
                    out["overlaps"].append((k, v, round(float((min(x, b) - a) * L[v]), 6)))
                x = max(x, b)
            if (1.0 - x) * L[v] > PICKUP_TOL_MM:
                (out["small_gaps"] if (1.0 - x) * L[v] <= FLOOR_MM + 1e-9 else out["gaps"]).append(
                    (k, v, round(float((1.0 - x) * L[v]), 6)))
    return out


def trial(variant: str, seed: int, visits: list, out) -> dict:
    rng = random.Random(seed * 7919 + sum(map(ord, variant)))     # not hash(): it changes from run to run
    faults = schedule(rng, visits)
    cfg, m, sup, clock = make(variant, seed, out)
    w = m.world
    mon = Monitor(sup, m, clock, cfg)
    w.auto_resume_s = rng.uniform(30.0, 900.0)
    mon.retry_s = rng.uniform(30.0, 600.0)
    w.answers_key_off = True
    # the person resumes the program that is running: the take-up's, once there is one (mon.attach). Bound to the
    # first run's, the take-ups' holds were never resumed and ended in HOLD_TIMEOUT (5 of the 10,000-trial run's)
    w.resume_hooks.append(lambda: (w.press_pump_start(), mon.sup.request_resume()))
    active = collections.Counter()

    def begin(kind):
        active[kind] += 1
        if kind == "lid":
            w.lid_closed = False
        elif kind == "estop":
            w.estop_ok = False
        elif kind == "link":
            w.io.link_ok = False
        else:
            w.stage_supply_ok = False

    def finish(kind):
        active[kind] -= 1
        if active[kind]:
            return
        if kind == "lid":
            w.lid_closed = True
        elif kind == "estop":
            w.estop_ok = True
        elif kind == "link":
            w.io.link_ok = True
        else:
            w.stage_supply_ok = True

    for kind, t, d, _ in faults:
        w.at(t, lambda w, k=kind: begin(k))
        w.at(t + d, lambda w, k=kind: finish(k))
    crash = None
    try:
        summ = sup.run(list(range(LAYERS)))
    except Exception as e:                                          # noqa: BLE001
        crash, summ = repr(e), {}
        mon.bad(f"an exception escaped run(): {e!r}")
    mon.end(summ)
    mon.after()
    took = take_up(rng, sup, m, clock, mon, out, begin, finish) if crash is None else None
    done = {int(x["layer"]) for x in sup.log.layers if x.get("complete")} | set((took or {}).get("completed", ()))
    pick = pickup_check(sup.prog, sup.prog.timing(), w.exposures, done)
    for k, v, mm in pick["gaps"]:
        mon.bad(f"PICKUP: layer {k} vector {v}: {mm * 1e3:.1f} um never melted")
    for k, v, mm in pick["overlaps"]:
        mon.bad(f"PICKUP: layer {k} vector {v}: {mm * 1e3:.1f} um melted twice")
    pick = dict(layers_cut=pick["layers_cut"], pickups=pick["pickups"], redone_whole=pick["redone_whole"],
                small_gaps=len(pick["small_gaps"]), small_gap_max_um=round(1e3 * max((g[2] for g in pick["small_gaps"]),
                                                                                     default=0.0), 1))
    return dict(variant=variant, seed=seed, faults=faults, result=summ.get("result"), pickup=pick,
                fault=(summ.get("fault") or {}).get("code"), layers_done=summ.get("layers_done"),
                holds=len(summ.get("holds") or []), hold_codes=[h.get("code") for h in summ.get("holds") or []],
                t_end=round(clock.now(), 1), crash=crash or (took or {}).get("crash"),
                take_up=took, violations=mon.violations, stats=dict(mon.stats), max_react=dict(mon.max_react),
                height_off_um=round(max((abs(h) for _, h in mon.heights), default=0.0), 2), lists=len(mon.heights),
                argon_lid_open_s=round(mon.argon_lid_open_s, 1))


def take_up(rng, sup, m, clock, mon, out, begin, finish):
    """A build that ended (holds off, or a fault that isn't held) is taken up from its state file, as `python -m ftctl
    resume` does it (__main__.cmd_resume): a new run, <name>-r1, from the layer that was under way, on the same machine,
    after the program has been gone POST_S. Its gate (the key off and on, SAFETY RESET) comes before anything moves or
    heats. One or two new faults fall in the take-up's first TAKE_UP_S. Returns None where resume wouldn't take it
    up."""
    sp = pathlib.Path(sup.state_path)
    try:
        st = json.loads(sp.read_text())
    except (OSError, ValueError):
        return None
    f = st.get("fault") or {}
    if st.get("status") != "ended" or st.get("next_layer") is None or f.get("final") or f.get("inspect"):
        return None
    k, layers = int(st["next_layer"]), [int(x) for x in st["layers"]]
    sup2 = Supervisor(m, sup.cfg, sup.prog, BuildLog(sup.log.dir, clock, f"{sup.log.name}-r1"), clock)
    mon.attach(sup2)
    t = clock.now()
    faults = []
    for _ in range(rng.choice((1, 2))):
        t0 = t + rng.uniform(0.0, TAKE_UP_S)
        d = rng.choice((rng.uniform(0.2, 5.0), rng.uniform(5.0, 120.0), rng.uniform(120.0, 1500.0)))
        kind = rng.choice(KINDS)
        faults.append((kind, round(t0 - t, 3), round(d, 3)))
        m.world.at(t0, lambda w, kd=kind: begin(kd))
        m.world.at(t0 + d, lambda w, kd=kind: finish(kd))
    crash = None
    try:
        summ = sup2.run(layers, resume_layer=k, pickup=st.get("pickup"))
    except Exception as e:                                          # noqa: BLE001
        crash, summ = repr(e), {}
        mon.bad(f"an exception escaped the take-up's run(): {e!r}")
    mon.end(summ)
    mon.after()
    return dict(layer=k, faults=faults, result=summ.get("result"), fault=(summ.get("fault") or {}).get("code"),
                completed=sorted({int(x["layer"]) for x in sup2.log.layers if x.get("complete")}),
                layers_done=summ.get("layers_done"), holds=len(summ.get("holds") or []),
                hold_codes=[h.get("code") for h in summ.get("holds") or []], crash=crash)


def _one(job):
    v, sd, vis, out = job
    return trial(v, sd, vis, out)


def campaign(trials: int, seed: int = 1, variants=None, out=None, jobs: int = 1, first: int = 0,
             program_name: str = "synthetic") -> dict:
    """Trials first .. first + trials - 1 of the campaign with this seed (the variants in turn), in `jobs` processes,
    on the scan program program_name (PROGRAMS)."""
    global PROGRAM
    PROGRAM = program_name
    variants = list(variants or VARIANTS)
    tmp = pathlib.Path(out or tempfile.mkdtemp(prefix="ft-campaign-"))
    tmp.mkdir(parents=True, exist_ok=True)
    visits = {v: baseline(v, tmp / "baseline") for v in variants}
    work = [(variants[i % len(variants)], seed * 100_003 + i, visits[variants[i % len(variants)]], tmp / "trials")
            for i in range(first, first + trials)]
    if jobs > 1:
        import multiprocessing
        with multiprocessing.get_context("fork").Pool(jobs) as pool:
            rows = pool.map(_one, work, chunksize=1)
    else:
        rows = [_one(j) for j in work]
    return dict(trials=rows, summary=summarize(rows))


O2_CODES = ("O2_HIGH", "O2_TIMEOUT")


def false_o2(r) -> list:
    """The O2 faults of a trial and its take-up, held or ending: in the sim the gas is always good (its box takes in no
    air through an open lid, fault-campaign.md), so each is a false one. The campaign's take-ups found the first."""
    out = [f"hold {c}" for c in r.get("hold_codes") or [] if c in O2_CODES]
    if r.get("fault") in O2_CODES:
        out.append(f"ended {r['fault']}")
    tu = r.get("take_up") or {}
    out += [f"take-up hold {c}" for c in tu.get("hold_codes") or [] if c in O2_CODES]
    if tu.get("fault") in O2_CODES:
        out.append(f"take-up ended {tu['fault']}")
    return out


def expected(r) -> str:
    """What decision 20 (c) and PR 510's hold say a one-fault trial should end in: "hold" (the build held and then
    finished, with no false O2 fault on the way) for the lid or the E-stop in the layer loop with holds on; "" where
    either way is right."""
    if len(r["faults"]) != 1 or not VARIANTS[r["variant"]]["hold"]:
        return ""
    kind, _, _, state = r["faults"][0]
    if last_dwell(r):
        return ""
    if kind in ("lid", "estop") and state in LAYER_STATES:
        return "hold"
    return ""


def last_dwell(r) -> bool:
    """A lone fault in the dwell after the build's last scan: every layer is scanned, and the program ends the run
    there by design, with nothing left to hold for (Supervisor._last_scanned; its log says PART_WHOLE). Not a
    decision-20 miss, and counted on its own (PR 689: the T3 rerun's four "misses" were all this)."""
    return (len(r["faults"]) == 1 and r["faults"][0][3] == "DWELL" and r["result"] == "fault"
            and r["layers_done"] == LAYERS and not r["holds"])


def outcome(r) -> str:
    if r["result"] == "complete":
        return f"complete, {r['holds']} hold(s)" if r["holds"] else "complete"
    return f"ended: {r['fault']}" + (f" after {r['holds']} hold(s)" if r["holds"] else "")


def summarize(rows) -> dict:
    table = collections.defaultdict(collections.Counter)     # (kind, state) of a one-fault trial: its outcomes
    misses = []
    for r in rows:
        if len(r["faults"]) == 1:
            kind, _, _, state = r["faults"][0]
            hold = "hold" if VARIANTS[r["variant"]]["hold"] else "no hold"
            table[f"{kind} in {state} ({hold})"][outcome(r)] += 1
        if expected(r) == "hold" and not (r["result"] == "complete" and r["holds"] >= 1 and not false_o2(r)):
            misses.append(dict(variant=r["variant"], seed=r["seed"], faults=r["faults"], outcome=outcome(r)))
    o2 = [dict(variant=r["variant"], seed=r["seed"], faults=r["faults"], o2=false_o2(r)) for r in rows if false_o2(r)]
    takeups = collections.Counter()
    for r in rows:
        tu = r.get("take_up")
        if tu:
            takeups["taken up"] += 1
            takeups[f"then {tu['result']}" + (f" {tu['fault']}" if tu["fault"] else "")] += 1
            for kind, _, _ in tu["faults"]:
                takeups[f"{kind} in the take-up"] += 1
    by = collections.defaultdict(lambda: collections.Counter())
    react = collections.defaultdict(float)
    argon = collections.defaultdict(float)
    kinds = collections.Counter()
    states = collections.Counter()
    for r in rows:
        c = by[r["variant"]]
        c["trials"] += 1
        c[f"result {r['result']}" + (f" {r['fault']}" if r["fault"] else "")] += 1
        c["violations"] += len(r["violations"])
        c["holds"] += r["holds"]
        for k, v in r["max_react"].items():
            react[k] = max(react[k], v)
        argon[r["variant"]] = max(argon[r["variant"]], r["argon_lid_open_s"])
        for kind, _, _, s in r["faults"]:
            kinds[kind] += 1
            states[s] += 1
    pk = collections.Counter()
    for r in rows:
        for key, v in (r.get("pickup") or {}).items():
            if key == "small_gap_max_um":
                pk[key] = max(pk[key], v)
            else:
                pk[key] += v
    return dict(program=PROGRAM, by_variant={k: dict(v) for k, v in by.items()},
                violations=sum(len(r["violations"]) for r in rows), pickups=dict(pk),
                decision_20_misses=misses, false_o2_faults=o2,
                ended_in_the_last_dwell=sum(1 for r in rows if last_dwell(r)),
                one_fault_outcomes={k: dict(v) for k, v in sorted(table.items())},
                take_ups=dict(takeups),
                worst_reaction_s={k: round(v, 2) for k, v in react.items()},
                longest_argon_with_lid_open_s=dict(argon), faults_by_kind=dict(kinds),
                faults_by_state=dict(states))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--trials", type=int, default=100)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out", default=None, help="a JSON file for the trials and the summary")
    p.add_argument("--jobs", type=int, default=1, help="processes")
    p.add_argument("--program", default="synthetic", choices=sorted(PROGRAMS))
    a = p.parse_args(argv)
    t0 = time.time()
    res = campaign(a.trials, a.seed, jobs=a.jobs, program_name=a.program)
    res["summary"]["wall_s"] = round(time.time() - t0, 1)
    print(json.dumps(res["summary"], indent=1))
    for r in res["trials"]:
        for v in r["violations"]:
            print(f"VIOLATION {r['variant']} seed {r['seed']} faults {r['faults']}: {v}")
    for m in res["summary"]["decision_20_misses"]:
        print(f"DECISION 20 MISS {m}")
    for m in res["summary"]["false_o2_faults"]:
        print(f"FALSE O2 FAULT {m}")
    if a.out:
        pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.out).write_text(json.dumps(res, indent=1, default=str))
    return 1 if res["summary"]["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
