"""The build supervisor: start-up (purge, heat, home, arm), the layer loop, the end of a build, faults and the safe stop.

Layer loop (study 3.3: scan, return the hopper over the scanned layer, lower the plate, spread forward):
  preflight (interlocks, laser status, O2 < o2_start_ppm, box air)  -> HOLD if needed
  RECOAT_RETURN (not on the first layer) -> PLATE_STEP -> SPREAD (vibrator pulsed: on, braked dose_s later; on the
  Ø40 and Ø25 beds with the hopper parked, the stroke starting choke_s after the brake: #413) -> camera 'powder'
  release: the planner's proposals checked against the signed envelope, applied by mode (README §12) -> the list
  checked against the envelope's bands (a second spread or an extra dwell if accepted)
  the list checked against the state's scan field (config.ScanField; the whole recipe was checked before the purge)
  SCAN (the layer's RTC5 list; O2, laser STA, scanner status polled throughout) -> camera 'scanned'
  LOG -> DWELL while the plate is above setpoint + dwell_band_K -> next layer

Closed-loop modes (README §12): 0 open-loop (proposals are logged, nothing is applied), 1 supervised (each proposal
inside the envelope goes to a person, with the build held; `decide` answers, and the supervisor keeps polling while it
waits), 2 layer to layer (inside the envelope: applied without asking; if any is outside, none is applied, and the
build holds `closed_loop_hold_s` for a person to stop it, then runs the layer on the recipe). Mode 3's in-layer
correction is the MON10 box's; at the layer boundary it acts as mode 2. Nothing outside the envelope is ever applied,
and the envelope can only be narrowed. Every proposal, answer, change, mode change and envelope goes to the build
file's /control.

Issue 490 (the every-step video's chapters 5, 7 and 8; control/README.md §14):
- every safety contact has its own monitor input, so an open chain names the open device (contacts.py), and the
  chilled-water loop's relay K6 and pump contactor K7 are read (COOLING_FAULT says which part of the loop);
- arming refuses a room whose dew point is within Cooling.dew_margin_K of the loop's supply (DEW_POINT);
- each stroke's following error is the stage's load (stroke.py): STROKE_LOAD, and the values in each layer's row;
  the piston's up-stroke after homing runs at Stroke.check_current (its stall margin);
- the camera's frame of each spread is checked for bumps and bare patches (spread.py): a re-spread, then SPREAD_CHECK;
- the PicoScope takes each layer (Machine.recorder; hw/picoscope.py);
- the UPS's on-battery contact is POWER_LOST;
- hold and resume (Config.hold, off by default): a fault in Hold.codes during the layer loop holds the build (HELD)
  instead of ending it; a person clears it and asks for the resume (request_resume(), or `python -m ftctl resume`),
  and the layer is redone from its spread after a purge, a heat-up, a hot home of the recoater (and of a piston
  that lost its reference: home_stages) and arming by hand.
"""
from __future__ import annotations

import json
import math
from typing import Callable, Dict, Iterable, List, Optional

import datetime
import os
import pathlib

import numpy as np

from . import contacts as contacts_mod
from . import spread as spread_mod
from .clock import Clock
from .config import Config, ppm_at_frost_point
from .envelope import MAX_MODE, Envelope, EnvelopeError, Proposal, apply, copy_layer, part_names
from .faults import Code, Fault
from . import backref, scanctl
from .field import check_layer as field_check_layer, check_program as field_check_program
from .hw.interfaces import Machine, ScanCardError
from .logger import BuildLog
from .hw.sht45 import dew_point_C
from .runlock import RunLock, write_durably
from .modules import MODULES, module_for_ohm, powder_plan
from .scanprog import FLOOR_MM, ScanProgram, layer_digest, remainder, whole_cut
from .states import LAYER, S, StateMachine
from .stroke import StrokeWatch

# IPG YLR STA bits (YLR-series user guide, interface commands): faults the supervisor acts on
STA_FAULT_BITS = {1: "overheat", 6: "module disconnected", 19: "power supply failure", 24: "low temperature",
                  25: "power supply failure (2)", 29: "critical error", 30: "optical interlock active",
                  31: "average power too high"}
STA_BACK_REFLECTION = 3
STA_EMISSION = 2

# The lid and the E-stop, armed or not (the Dec 26 controls audit, finding C-38). A person may be at the box whenever
# its lid is open or the E-stop is in. The lid takes nothing away from the stages, so the program is what stops them;
# the E-stop drops their 48 V contactor K8 (PR 675's wire list: K8 is fed from its NC3), and the program must then
# notice that their positions are lost (_stages_lost). In a hold, decision 20 (c) applies instead (_held_lid_estop).
# From the purge to the end of the build the plate is heated and the stages move without warning: an open lid is
# a fault in these states whatever else is true. It is one in any other state too while heat is commanded, the laser
# is armed or a stage is being moved (Supervisor.move). In COOLDOWN and VENT the heaters are off and no stage is
# commanded, so an open lid there is logged as a warning and the gas sequence runs on.
LID_STATES = frozenset({S.PURGE, S.HEAT, S.HOME, S.READY, S.DONE} | LAYER)
K1_PICKUP_S = 1.0       # the heater contactor's feedback (K1_ON) is not asked about for this long after HEAT_EN goes on


# C-01: the monitoring thermocouples that may be marked absent (Thermal.absent_tcs), and what then isn't watched
TC_ABSENT_OK = {"window": "the window ring's temperature (WINDOW_WARM, WINDOW_HOT; its temperature switches stay in "
                          "the chain)",
                "beam_tube": "the beam tube's temperature (STRAY_BEAM; its temperature switches stay in the chain)",
                "box_air": "the box air's temperature (BOX_AIR_HOT: the stages are rated 50 C)",
                "stage": "the recoater stage body's temperature (logged only)"}


MAX_PROPOSALS = 64                                  # more for one layer than a planner should send: none is considered


def laser_floor_W(laser) -> float:
    """The least power the laser gives with its gate on. `Laser.setpoint_pct` never goes below min_setpoint_pct, so
    any power between 0 and this comes out as this; the envelope checks it as such. The calibration (%, W), read
    from % to W."""
    pts = sorted(laser.calibration)
    if len(pts) < 2 or any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(pts, pts[1:])):
        raise ValueError(f"Laser.calibration {laser.calibration}: needs two or more (%, W) points rising in both "
                         "(setpoint_pct and the envelope's power checks assume it)")
    s = laser.min_setpoint_pct
    seg = [(a, b) for a, b in zip(pts, pts[1:]) if a[0] <= s <= b[0]]
    (sa, pa), (sb, pb) = seg[0] if seg else ((pts[0], pts[1]) if s < pts[0][0] else (pts[-2], pts[-1]))
    return pa + (pb - pa) * (s - sa) / (sb - sa)


def trapezoid_time(d: float, v: float, a: float) -> float:
    if d <= 0:
        return 0.0
    return d / v + v / a if d >= v * v / a else 2.0 * math.sqrt(d / a)


def _take_up_rule(f: Fault) -> dict:
    """What `python -m ftctl resume` may do with a build this fault ended (issue 490 review). final: never taken up,
    since HOLD_TIMEOUT means the part sat past Hold.timeout_s. inspect: only with --inspected, once a person has looked
    at the plate and the layer: BACK_REFLECTION (faults.py), a layer that reached Hold.max_per_layer, or a fault that
    says so itself (data inspect: the piston's home in the middle of a build, _piston_rehomed)."""
    final = f.code == Code.HOLD_TIMEOUT
    inspect = f.code == Code.BACK_REFLECTION or "hold_limit" in f.data or bool(f.data.get("inspect"))
    return dict(final=final, inspect=inspect and not final)


class Supervisor:
    def __init__(self, machine: Machine, cfg: Config, program: ScanProgram, log: BuildLog, clock: Clock,
                 operator: Optional[Callable[[str], None]] = None, envelope: Optional[Envelope] = None,
                 planner: Optional[Callable[[int, object, dict], Iterable[Proposal]]] = None, mode: int = 0,
                 decide: Optional[Callable[[Proposal], Optional[bool]]] = None,
                 sensors: Optional[Callable[[], Dict[str, bool]]] = None,
                 closed_loop_hold_s: float = 30.0, decide_timeout_s: float = 600.0):
        self.m = machine
        self.cfg = cfg
        self.prog = program
        self._br_turned = None
        if cfg.backref.direction == "inward":
            # issue 451: every hatch vector runs toward the lens axis (backref.inward_program); logged in check_recipe
            self.prog, self._br_turned = backref.inward_program(program, backref.axis_xy(cfg.scan),
                                                                cfg.backref.min_angle_deg)
        self.log = log
        self.clock = clock
        self.sm = StateMachine(clock, on_change=lambda a, b, r: log.event("state", b.value, r))
        if operator is None:
            operator = machine.world.operator if machine.world is not None else self._console_operator
        self.operator = operator
        self.armed = False
        self.heating = False
        self.scanning = False
        self.moving = 0                 # stage moves this supervisor has commanded and is waiting on (move())
        self.chain_test = False         # commission.chain_proof_test: the lid and the E-stop are opened on purpose
        self.lid_jog = False            # machine.jog --lid-open: a person's jog from IDLE, cold, the lid open on purpose
        self._t_req = -1e9              # when the request file was last read outside a hold (_read_stop_file)
        self._t_heat = -1e9             # when HEAT_EN last went on (K1_PICKUP_S)
        self._chain_at_move = False     # the safety chain was closed as the stage move under way began (move())
        self._hold_cold = False         # decision 20 (c): in this hold the heaters stay off until SAFETY RESET
        self._hold_lid = False          # the lid is open in this hold: the argon and the trace sample are shut
        self._lid_open_s = 0.0          # how long the lid has been open in this hold, all its openings together
        self._stages_lost: Optional[str] = None     # why the stages' positions are unknown (K8: _lose_stages), or None
        self._stages_homed = False      # home_stages() homed both, and nothing has lost them since
        self._piston_suspect: Optional[str] = None   # the piston's latches were cleared since its home (_clear_latches)
        self._awaiting_stages = False   # the start-up waits for STAGES ON (_await_stages_power)
        self._homing = set()            # the stages being homed on purpose: no reference (WR) is expected meanwhile
        self._lid_seen_t = None         # the last poll that saw it open
        self._t_poll = self._t_poll_prev = None     # this poll's time and the one before's (_hold_gas)
        self.snap: dict = {}
        self.outputs = {}
        self.stop_request: Optional[str] = None
        self.fault: Optional[Fault] = None
        self.warned = set()
        self.row: Optional[dict] = None
        self.times = {}
        self._t_sample = -1e9
        self._t_sta = -1e9
        self._t_head = -1e9
        self._t_flags = -1e9
        self._t_pv = -1e9
        self._pv = {}
        self._makeup = False            # #426: the loop's make-up control is running (after the purge)
        self._trace_t = None            # when TRACE_SAMPLE last opened (None while it is shut)
        self._trace_open_ppm = None     # the percent sensor's O2 as it opened, and the cell's highest reading since
        self._trace_max = None
        self._blower_t = None           # when BLOWER was last switched on
        self._boost_t = None            # when the make-up control last switched the boost (ARGON)
        self._boost_carried = False     # the boost is the purge's flow, carried on past the purge
        self._flow_bad_since = None
        self._ready_since = None
        # issue 490
        self.strokes = StrokeWatch(cfg.stroke)
        self.drift: List[float] = []        # issue 544: the X-LSM150A's drift readings (um)
        self._recoater_homed = False
        self.hold_request: Optional[str] = None
        self.resume_request = False
        self._chain_watch = False       # a resume's chain, closed by hand, must stay closed until armed (_check)
        self._gating = False            # a take-up's gate (_await_gate): latched stage flags only warn
        self.held = False
        self.holds = []                 # one dict a hold: layer, code, message, t_start, t_end, s
        self._holds_on: Dict[int, int] = {}
        self._in_build = False
        self._t_dew = -1e9
        self._battery_since = None
        self._rec_armed = False
        self._rec_ok = machine.recorder is not None
        self._plan = None               # the layers of the build, for the state file
        # A layer whose list a fault cut short is picked up where its melting stopped (_note_cut, _pick_up): layer ->
        # dict(m, f, n, digest), the vectors before m melted and vector m to the fraction f, of the whole layer as
        # released (n vectors, its layer_digest). The state file carries the next layer's, for a take-up.
        self._pickup: Dict[int, dict] = {}
        self._loaded = None             # (layer, the Layer object) of the list loaded last
        self.state_path = pathlib.Path(log.dir) / f"{log.name}-state.json"
        self.request_path = pathlib.Path(log.dir) / f"{log.name}-request"
        self.lock_path = pathlib.Path(log.dir) / f"{log.name}.lock"   # held for the run (runlock.py)
        self._lock = None
        log.attrs["config"] = cfg.to_json()
        log.attrs["program"] = program.source
        # closed loop (README §12): open-loop unless an envelope is signed and a person turns a mode on
        self.envelope: Optional[Envelope] = None
        self.planner = planner
        # decide(p): True accepts, False rejects, None means no answer yet (asked again while the supervisor polls).
        # It must not block. Anything but True is a rejection.
        self.decide = decide or (lambda p: False)               # no person on the line: nothing is accepted
        self.sensors = sensors or (lambda: {})
        self.closed_loop_hold_s = float(closed_loop_hold_s)     # mode 2: a person's window to stop after a refusal
        self.decide_timeout_s = float(decide_timeout_s)         # mode 1: unanswered this long is a rejection
        self.names = part_names(program)
        self.p_floor = laser_floor_W(cfg.laser)
        self.mode = 0
        self._recipe_checked = None
        self._field_checked = None
        self._br_checked = None
        self._rules_checked = None
        self._module_checked = None
        self._oneshots = []                                     # [(t, fn)]: after()
        self.log.control_attrs["envelopes"] = "[]"
        self.log.control_attrs["mode"] = "0"
        if envelope is not None:
            self.set_envelope(envelope)
        if mode:
            self.set_mode(mode)

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _console_operator(kind: str) -> None:
        print(f"[operator] {kind}: see the prompt in the log")

    def set_out(self, name: str, on: bool) -> None:
        """Write one of the Pi's outputs. An off is recorded before the write: if it doesn't reach the Pi (its watchdog
        drops the outputs it owns), the record still says off, so _reassert_outputs never turns it back on."""
        on = bool(on)
        was = self.outputs.get(name, False)
        if not on:
            self.outputs[name] = False
        try:
            self.m.io.set(name, on)
        except OSError as e:
            # the Pi isn't answering (ConnectionError): the lost link by its name, as poll() names it. The fault
            # campaign: a write at the start of a state, between two polls, ended builds as INTERNAL_ERROR, and a hold
            # begun by one didn't start cold
            raise Fault(Code.IO_LINK_LOST, f"Pi I/O node: {name} {'on' if on else 'off'} not written ({e})",
                        self.clock.now()) from e
        if name == "TRACE_SAMPLE" and on != was:
            self._trace_t = self.clock.now() if on else None
            self._trace_open_ppm = self._trace_max = None
        self.outputs[name] = on

    def ask(self, kind: str, message: str, cond: Callable[[], bool], timeout: float) -> None:
        self.log.event("prompt", kind, message)
        self.operator(kind)
        if not self.wait_until(cond, timeout, poll=0.5):
            raise Fault(Code.INTERLOCK_OPEN, f"operator prompt '{kind}' not answered in {timeout:.0f} s")

    def poll(self) -> dict:
        t = self.clock.now()
        self._t_poll_prev, self._t_poll = self._t_poll, t
        self.m.scan.checkin()           # this loop is alive: the scan board's host beat runs only while it says so
        try:
            s = dict(self.m.io.snapshot())
        except Exception as e:                                   # noqa: BLE001
            raise Fault(Code.IO_LINK_LOST, f"Pi I/O node: {e}", t)
        if t - self._t_pv >= 0.25 or not self._pv:
            self._t_pv = t
            self._pv = dict(plate_C=self.m.plate.pv(), block_C=self.m.block.pv())
        s.update(self._pv)
        self.snap = s
        if not self.held and t - self._t_req >= 1.0:
            self._t_req = t
            self._read_stop_file()
        if t - self._t_sample >= self.cfg.sample_s:
            self._sample(t, s)
        self._check(t, s)
        self._loop(t, s)
        return s

    def _loop(self, t, s):
        """#426, the recirculating loop (Gas.loop). While the laser is armed and the blower is on, the flow across the
        nozzle (LOOP_FLOW_OK) and the box's pressure (BOX_P_OK) must hold, or GAS_FLOW_LOST stops the build (the
        box pressure switch also stops the blower itself, in its relay's coil). After the purge, the bleed
        (ARGON_LOW) runs all the time and the boost (ARGON) holds O2 between boost_off_ppm and boost_on_ppm. The
        boost holds each state for boost_min_s, and a boost that runs past boost_warn_s is a warning (the purge's
        flow, carried on down to boost_off_ppm, gets as long again as the purge took first). After the purge, O2 over
        o2_trip_ppm with the blower on is O2_HIGH whether or not the laser is scanning. The trace O2 sample is taken
        from the blower's outlet and returned to its inlet, so a loop that loses its flow in the purge is GAS_FLOW_LOST
        too (after purge_flow_wait_s): the purge could never be confirmed. Between the purge and arming, and in the
        cool-down, it is a warning, and the make-up rests on the bleed until the flow is back: the cell's reading is
        frozen."""
        g = self.cfg.gas
        if not g.loop:
            return
        if self._makeup and self.outputs.get("TRACE_SAMPLE"):
            o2, on = s["o2_ppm"], bool(self.outputs.get("ARGON"))
            if o2 > g.o2_trip_ppm and self.outputs.get("BLOWER"):
                # between scans too: a hose off on the blower's suction side leaves the box above +2 mbar and the
                # nozzle's flow on, so neither switch sees it, while the blower pumps room air over the hot bed
                raise Fault(Code.O2_HIGH, f"O2 {o2:.0f} ppm with the blower on: air is getting into the loop (a hose "
                                          "off on the blower's suction side, a joint, the box open)", t)
            if not s["LOOP_FLOW_OK"]:
                # the blower moves the sample through the cell, so with no flow its reading is frozen: the make-up
                # rests on the bleed until the flow is back (LOOP_FLOW warns; armed, GAS_FLOW_LOST stops the build)
                if on:
                    self.set_out("ARGON", False)
                    self._boost_t, self._boost_carried = t, False
                    self.log.event("info", "BOOST_OFF", "no flow through the loop, so the trace sample is still: "
                                                        "make-up boost off, the bleed alone")
            else:
                if self._boost_t is None:           # the first look after the purge: no hold on what it hands over
                    self._boost_t, self._boost_carried = t, True
                held = not self._boost_carried and t - self._boost_t < g.boost_min_s
                limit = g.boost_warn_s + (self.times.get("purge_s", 0.0) if self._boost_carried else 0.0)
                if o2 > g.boost_on_ppm and not on and not held:
                    self.set_out("ARGON", True)
                    self._boost_t, self._boost_carried = t, False
                    self.log.event("info", "BOOST", f"O2 {o2:.0f} ppm: make-up boost on")
                elif o2 < g.boost_off_ppm and on and not held:
                    self.set_out("ARGON", False)
                    self._boost_t, self._boost_carried = t, False
                    self.log.event("info", "BOOST_OFF", f"O2 {o2:.0f} ppm: make-up boost off, the bleed alone")
                elif on and t - self._boost_t > limit:
                    self._warn("BOOST_LONG", f"the make-up boost has run {t - self._boost_t:.0f} s and O2 is still "
                                             f"{o2:.0f} ppm: a leak (a lid, a loop joint) or the trace O2 cell")
        if self._makeup and self.armed:        # the dryer: a warning, not an interlock (Gas.h2o_warn_fp_C)
            fp = s.get("h2o_fp_C", float("nan"))
            if fp != fp:
                self._warn("H2O_SIGNAL", "the dew-point transmitter reads nothing (its 4-20 mA loop below 3.6 mA)")
            elif fp > g.h2o_warn_fp_C:
                self._warn("H2O_HIGH", f"box frost point {fp:.1f} C, over {g.h2o_warn_fp_C:.1f} C (about "
                                       f"{ppm_at_frost_point(fp):.0f} ppm of water): the dryer may be spent")
        if not self.outputs.get("BLOWER") or self._blower_t is None or t - self._blower_t < g.blower_spinup_s:
            self._flow_bad_since = None
            return
        bad = []
        if not s["BOX_P_OK"]:
            bad.append("box under +2 mbar (BOX_P_OK open, which also stops the blower): a loop hose off or the box open")
        if not s["LOOP_FLOW_OK"]:
            bad.append("no flow across the nozzle (LOOP_FLOW_OK open): the blower stopped or the loop is blocked")
        if not bad:
            self._flow_bad_since = None
            return
        if self._flow_bad_since is None:
            self._flow_bad_since = t
        purging = self.sm.state == S.PURGE
        if not (self.armed or purging):
            self._warn("LOOP_FLOW", "; ".join(bad) + " (not armed)")
            return
        if t - self._flow_bad_since >= (g.purge_flow_wait_s if purging else g.flow_lost_s):
            # in the purge too: the blower drives the trace O2 sample, so without it the purge can never be confirmed.
            # The purge allows purge_flow_wait_s: the blower starts only once the argon has the box over +2 mbar
            raise Fault(Code.GAS_FLOW_LOST, "; ".join(bad) + (" in the purge: the trace O2 sample, which the blower "
                                                              "drives, can't confirm it" if purging else ""), t)

    def blower(self, on: bool) -> None:
        if on and not self.outputs.get("BLOWER"):
            self._blower_t = self.clock.now()
        self.set_out("BLOWER", on)

    def _loop_rest(self) -> None:
        """#426: the loop at rest, as after a fault: the make-up control and the blower off, the boost shut, the box
        under argon on the bleed. The flag is cleared after the writes: if one fails, safe_stop still shuts the boost
        and opens the bleed."""
        self.blower(False)
        self.set_out("ARGON", False)
        self.set_out("ARGON_LOW", True)
        self._makeup = False

    def _sample(self, t, s):
        self._t_sample = t
        self.log.sample(dict(
            t=t, state=self.sm.state.value, plate_C=s["plate_C"], block_C=s["block_C"],
            plate_out_pct=self.m.plate.output_pct(), block_out_pct=self.m.block.output_pct(), o2_ppm=s["o2_ppm"],
            o2_pct=s["o2_pct"], h2o_fp_C=s.get("h2o_fp_C", float("nan")),
            room_o2_pct=s["room_o2_pct"], box_air_C=s["box_air"], window_C=s["window"], beam_tube_C=s["beam_tube"],
            stage_C=s["stage"], piston_mm=self.m.piston.position(), recoater_mm=self.m.recoater.position(),
            safety_ok=float(s["SAFETY_OK"]), laser_ps=float(s["LASER_PS_ACTIVE"]),
            laser_emission=float(s["LASER_EMISSION"]), limit_ok=float(s["LIMIT_OK"]), k1_on=float(s["K1_ON"]),
            argon=float(self.outputs.get("ARGON", False)), vibrator=float(self.outputs.get("VIBRATOR", False)),
            room_C=s.get("room_C", float("nan")), room_rh_pct=s.get("room_rh_pct", float("nan")),
            loop_supply_C=s.get("loop_supply_C", float("nan"))))

    def _warn(self, key, text):
        if key not in self.warned:
            self.warned.add(key)
            self.log.event("warning", key, text)

    def _check(self, t, s):
        th, g = self.cfg.thermal, self.cfg.gas
        if self.stop_request == "abort":
            raise Fault(Code.OPERATOR_STOP, "abort requested", t)
        if not s["ROOM_O2_OK"] or s["room_o2_pct"] < g.room_alarm_pct:
            raise Fault(Code.ROOM_O2_LOW, f"room O2 {s['room_o2_pct']:.1f} %", t)
        # a broken 4-20 mA loop reads NaN (below 3.6 mA): never treat a lost O2 signal as a good one. Without the
        # percent sensor (Gas.pct_fitted False, issue 544) its channel is open by design: the trace cell stands in
        lost = [(k, c) for k, c in (("room_o2_pct", Code.ROOM_O2_LOW), ("o2_pct", Code.O2_HIGH))
                if (k != "o2_pct" or g.pct_fitted) and (s[k] is None or math.isnan(s[k]))]
        if self.outputs.get("TRACE_SAMPLE") and (s["o2_ppm"] is None or math.isnan(s["o2_ppm"])):
            lost.append(("o2_ppm", Code.O2_HIGH))
        if lost:
            raise Fault(lost[0][1], f"{lost[0][0]} signal lost (4-20 mA loop below 3.6 mA)", t)
        for k in ("plate_C", "block_C", "window", "beam_tube", "box_air", "stage"):
            if k in th.absent_tcs:          # C-01: no probe on that channel yet (Thermal.absent_tcs)
                continue
            if s[k] is None or math.isnan(s[k]):
                raise Fault(Code.TC_OPEN, f"thermocouple '{k}' open", t)
        hot = max(s["plate_C"], s["block_C"])
        if hot > th.soft_limit_C:
            raise Fault(Code.PLATE_OVERTEMP, f"plate {s['plate_C']:.1f} C, block {s['block_C']:.1f} C", t)
        if self.heating and not s["LIMIT_OK"]:
            raise Fault(Code.LIMIT_TRIPPED, "CN708 limit opened K2", t)
        if s["window"] > th.window_fault_C:
            raise Fault(Code.WINDOW_HOT, f"window ring {s['window']:.1f} C: check the cover slide", t)
        if s["window"] > th.window_warn_C:
            self._warn("WINDOW_WARM", f"window ring {s['window']:.1f} C")
        if s["beam_tube"] > th.beam_tube_fault_C:
            raise Fault(Code.STRAY_BEAM, f"beam tube {s['beam_tube']:.1f} C", t)
        if s["box_air"] > th.box_air_fault_C:
            raise Fault(Code.BOX_AIR_HOT, f"box air {s['box_air']:.1f} C (stages rated 50 C)", t)
        if self.cfg.ups.fitted and s.get("ON_BATTERY"):          # issue 490: before the faults a power cut causes
            if self._battery_since is None:
                self._battery_since = t
                self.log.event("warning", "ON_BATTERY", "the UPS is on battery: the mains are off")
            if not self.held:
                raise Fault(Code.POWER_LOST, "the UPS is on battery: the mains are off, and with them the laser, the "
                                             "heater supply and the loop's pump", t)
        elif self._battery_since is not None:
            self._battery_since = None
            self.log.event("info", "MAINS_BACK", "the UPS is off battery")
        if self._chain_watch and not self.armed and not s["SAFETY_OK"]:
            # issue 490 review: a resume closed the chain by hand before anything moved, and it stays closed until
            # the laser is armed again: the box opened in the resume's purge, heat or home holds the build again
            raise self._chain_fault(t, s)
        if t - self._t_dew >= 10.0:
            self._t_dew = t
            self._dew(t, s, arming=False)
        if self.cfg.ups.fitted and s.get("UPS_OK") is False:
            self._warn("UPS_LINK", "the UPS isn't answering (NUT on the Pi, or the input module for the relay card): "
                                   "a power cut would go unseen until the controls lose power; the state file still "
                                   "has the layer to resume from")
        if self.cfg.contacts.monitored and s.get("DI_OK") is False:
            self._warn("DI_LINK", "the RS-485 input module (io-list P-10) isn't answering: its inputs read open, so "
                                  "the E-stop, the beam tube and the key can't be named (the lid and WATER_OK are on "
                                  "the Pi's own GPIO 3 and 2)")
        if not self.chain_test:         # C-38: the lid and the E-stop count before the laser is armed too
            self._check_lid_estop(t, s)
        if self.armed:
            if not s["SAFETY_OK"]:
                raise self._chain_fault(t, s)
            if not s["LASER_PS_ACTIVE"]:
                raise Fault(Code.LASER_FAULT, "laser power supply dropped with the interlock closed", t)
            if not s["WATER_OK"]:
                raise Fault(Code.COOLING_FAULT, "cooling: " + (contacts_mod.cooling_diagnosis(s, self.cfg)
                                                               if self.cfg.cooling.water_loop else
                                                               "scan head cooling water flow lost"), t)
            if self.cfg.door_sign and s["SAFETY_OK"] and not s["SIGN_LIT"]:
                raise Fault(Code.DOOR_SIGN_DARK, "the lit door sign went dark (SIGN_LIT low, SAFETY_OK high)", t)
            period = 0.2 if self.scanning else 1.0
            if not s["LASER_READY"] or t - self._t_sta >= period:
                self._t_sta = t
                sta = self.m.laser.status()
                self._check_sta(t, sta, ready=s["LASER_READY"])
                scanctl.laser_mode(self, sta, "while armed")     # S3: the mode must not change under a live gate
        if self.scanning:
            if s["o2_ppm"] > g.o2_trip_ppm:
                raise Fault(Code.O2_HIGH, f"O2 {s['o2_ppm']:.0f} ppm during the scan", t)
            if t - self._t_head >= 0.2:
                self._t_head = t
                scanctl.require_head(self, t)
                err = self.m.scan.last_error()
                if err:
                    raise scanctl.card_error(self, err, t)
        if t - self._t_flags >= 0.5:
            self._t_flags = t
            self._check_axes(t)

    def _check_lid_estop(self, t, s):
        """C-38: stop the stages and the heaters, and say which device did it, in every state in which the program
        heats or moves anything (LID_STATES and the comment above it). Before this the chain was first asked about in
        arm(), after the heat-up and the homing, and nothing read LID_CLOSED.

        The lid has its own input (GPIO 3 in PR 675's wire list). The E-stop has one only where the RS-485 input
        module is fitted and answering (ESTOP_OK, _estop_input; decision 22); without it an E-stop shows as the heater
        contactor off while heat is commanded (K1_ON: the E-stop's third contact), or, in a stage move begun with the
        safety chain closed, as the chain opening (SAFETY_OK low: the E-stop is in the chain, and the safety relay
        holds it open until SAFETY RESET). An E-stop pressed with the heaters off, the laser not armed and the chain
        open already (never reset, or the key off) is still not seen here without the module.

        Each fault stops both stages, the vibrator and the heaters before it is raised (_halt), so they are stopped
        whoever catches it: run()'s safe stop, a commissioning routine, or a person's own call to move(). It names the
        open devices in PR 510's words (contacts.py) and carries them in its data, with cold=True: a hold it begins
        starts with the heaters off (decision 20 (c)). In a hold, and in a take-up's gate, nothing is raised here
        (_held_lid_estop)."""
        if self.held or self._gating:
            self._held_lid_estop(t, s)
            return
        state = self.sm.state
        if state is S.COOLDOWN:
            self._hold_gas(t, not s["LID_CLOSED"], where="cool-down")

        def fault(text, k8=True):
            names = contacts_mod.open_contacts(s, self.cfg)
            if k8:                      # it may be the E-stop, which drops the stages' power: positions unknown
                self._lose_stages(text.split(" in ")[0])
            return self._halt(Fault(Code.INTERLOCK_OPEN, text + (". Open: " + "; ".join(names) if names else ""), t,
                                    dict(open=names, cold=True)))
        if not s["LID_CLOSED"]:
            if self.lid_jog and state is S.IDLE and not (self.armed or self.heating or self.outputs.get("HEAT_EN")):
                # machine.jog(lid_open=True): the lid open on purpose for PR 505's steps, hands out of the box
                # confirmed, cold, nothing armed; the E-stop's and the chain's checks below still apply
                self._warn("LID_OPEN_JOG", "a jog with the lid open (jog --lid-open), from IDLE and cold")
            elif state in LID_STATES or self.armed or self.heating or self.moving or self._stage_busy():
                raise fault(f"lid open (LID_CLOSED low) in {state.value}: the stages and the heaters are stopped",
                            k8=False)
            self._warn("LID_OPEN", f"lid open in {state.value}: the heaters are off and no stage is moving")
        if self._estop_input(s) is False:
            raise fault(f"E-stop pressed (ESTOP_OK low) in {state.value}: it drops the heater contactor K1 and the "
                        "stages' contactor K8 itself; the stages and the heaters are stopped")
        if self.heating and not s["K1_ON"] and t - self._t_heat >= K1_PICKUP_S:
            raise fault(f"heater contactor K1 is off with heat commanded, in {state.value}: the E-stop is pressed (its "
                        "third contact), or K1 or its coil supply has failed. The stages and the heaters are stopped")
        if self.moving and self._chain_at_move and not s["SAFETY_OK"] and not self.armed:
            # armed, the block after this check takes it
            raise fault(f"safety chain opened (SAFETY_OK low) in a stage move in {state.value}, the lid closed: the "
                        "E-stop, the key, the beam tube or a temperature switch. The stages and the heaters are "
                        "stopped")

    def _estop_input(self, s) -> Optional[bool]:
        """ESTOP_OK where it can be read: False pressed, True released, None with no input to read. It is on the RS-485
        input module (io-list P-10; wire 811-1 in PR 675's list), which is optional (Contacts.monitored: decision 22,
        --no-di on the Pi node) and can stop answering (DI_OK False: its inputs then all read open, which is the
        DI_LINK warning and not an E-stop)."""
        if not self.cfg.contacts.monitored or s.get("DI_OK") is False or "ESTOP_OK" not in s:
            return None
        return bool(s["ESTOP_OK"])

    def _held_lid_estop(self, t, s) -> None:
        """Decision 20, option (c) (Sterling, 2026-12-31; audit-dec26/recheck/c38-fable-check.md §4). In a hold the
        lid, the E-stop and K1 don't end the build: the hold keeps it, and the heaters go off and stay off until the
        resume's SAFETY RESET (_hold_cold), whatever the box's O2. What switches them off: the lid open; ESTOP_OK low;
        K1 off with heat commanded past its pickup time (K1_PICKUP_S, as in the main check); and, with no E-stop
        input, the safety chain open while the heaters are off (K1 can't show an E-stop then, and the safety relay
        holds the chain open until SAFETY RESET, so one pressed and released is still seen). A stage on its way is
        stopped. With the lid open long enough the argon and the trace sample are shut (_hold_gas). In a take-up's gate
        (_await_gate) nothing heats: a stage on its way is stopped, and the gate waits for SAFETY RESET."""
        lid_open = not s["LID_CLOSED"]
        estop = self._estop_input(s)
        if (lid_open or estop is False) and self._stage_busy():
            self._stop_stages()
        if not self.held:
            return
        why = []
        if lid_open:
            why.append("the lid is open")
        if estop is False:
            why.append("the E-stop is pressed")
            self._lose_stages("the E-stop is pressed (ESTOP_OK low) in the hold")
        if self.heating and not s["K1_ON"] and t - self._t_heat >= K1_PICKUP_S:
            why.append("K1 is off with heat commanded (the E-stop, or K1 or its coil supply)")
            self._lose_stages("K1 dropped with heat commanded in the hold (the E-stop's third contact)")
        if estop is None and not self.heating and not s["SAFETY_OK"]:
            why.append("the safety chain is open and there is no E-stop input to say whether the E-stop is in")
        if why or (self._hold_cold and (self.heating or self.outputs.get("HEAT_EN"))):
            self._go_cold("; ".join(why) or "an earlier off didn't reach the heaters")
        self._hold_gas(t, lid_open)

    def _lose_stages(self, why: str) -> None:
        """The stages' positions are unknown (PR 675's K8: the E-stop takes their power away, and a Zaber wakes with no
        reference while the screw piston's Teensy clears homed): no move is commanded until home_stages() has homed
        both again. The resume homes them anyway, after its gate has asked for STAGES ON."""
        self._recoater_homed = False
        self._stages_homed = False
        if not self._stages_lost:
            self._stages_lost = why
            self.log.event("warning", "STAGES_LOST", f"{why}: the stages' positions are unknown, and they are homed "
                                                     "again before anything moves")

    def _await_stages_power(self, why: str) -> None:
        """K8 latches out after the E-stop and at power-up (PR 675's wire list, wiring/README.md §3.10): with a stage
        that doesn't answer, the start-up asks for STAGES ON before anything else, and the positions are marked lost
        (its HOME finds them). The E-stop still pressed is named by C-38's check in the wait, where the module reads
        it; without the module the wait ends after Hold.gate_timeout_s."""
        if self._stages_powered():
            return
        self._lose_stages(f"the stages' power is off at {why}")
        self._awaiting_stages = True
        try:
            self.ask("stages_on", "the stages' power is off (K8 is out after the E-stop, a lost 24 V or a power-up): "
                                  "turn the E-stop out and press STAGES ON", self._stages_powered,
                     self.cfg.hold.gate_timeout_s)
        finally:
            self._awaiting_stages = False

    def _stages_powered(self) -> bool:
        """Both stages answer with their power on (K8 in): Axis.powered_now() where the backend has it (the Zabers
        answer at all; the screw piston's STAGES_ON)."""
        for ax in (self.m.piston, self.m.recoater):
            fn = getattr(ax, "powered_now", None)
            if fn is None:
                continue
            try:
                if fn() is False:
                    return False
            except Exception:                                    # noqa: BLE001
                return False
        return True

    def _go_cold(self, why: str) -> None:
        """Decision 20 (c): the heaters off now, and kept off in this hold until the resume's SAFETY RESET (HEAT_EN
        first: heaters(False)). An off that doesn't land is tried again at the next poll (_held_lid_estop)."""
        if not self._hold_cold:
            self._hold_cold = True
            self.log.event("hold", "HEAT_OFF", f"{why}: heaters off until the resume's SAFETY RESET")
        if self.heating or self.outputs.get("HEAT_EN"):
            try:
                self.heaters(False)
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "HOLD_STEP", f"heaters off: {e}")

    def _hold_gas(self, t, lid_open: bool, where: str = "hold") -> None:
        """c38-fable-check §4: the hold's idle flow is not left running into the room for up to Hold.timeout_s while
        the lid is open. Once it has been open for Hold.lid_gas_s in this hold (all its openings together), both argon
        valves and the trace sample shut while it is open (the room O2 monitor still watches); once it is closed again
        the idle flow comes back (the bleed, or the loop at rest), and the trace cell stays shut until the resume's
        purge opens it: the box has had air in it. (Without the percent sensor the resume vents the box first,
        _air_first: by then the idle flow may have made it inert again.) A lid lifted for less than that keeps the box
        inert, and the scan board's permit, which needs the sample valve open, stays latched.

        where="cool-down": the same rule in the cool-down after a build (up to 4 h until the plate is under
        open_plate_C), where the lid is not a fault (the fault campaign: a lid opened there ran the idle flow into the
        room until it was closed). The trace cell then stays shut to the end: the vent shuts it anyway."""
        if lid_open:
            if self._lid_seen_t is not None:
                self._lid_open_s += t - self._lid_seen_t
            elif self._t_poll_prev is not None:
                # first seen open: it may have opened just after the poll before (2 s apart in the cool-down), so that
                # time counts too and a poll's lag doesn't stretch the 2 min (the fault campaign's 10,000 trials: 123 s)
                self._lid_open_s += min(max(t - self._t_poll_prev, 0.0), 2.0)
            self._lid_seen_t = t
        else:
            if self._lid_seen_t is not None:        # and the time since the last poll that saw it open, likewise
                self._lid_open_s += min(max(t - self._lid_seen_t, 0.0), 2.0)
            self._lid_seen_t = None
        if lid_open and not self._hold_lid and self._lid_open_s >= self.cfg.hold.lid_gas_s:
            self._hold_lid = True
            for name in ("ARGON", "ARGON_LOW", "TRACE_SAMPLE"):
                try:
                    self.set_out(name, False)
                except Exception as e:                           # noqa: BLE001
                    self.log.event("error", "HOLD_STEP", f"{name} off: {e}")
            self.log.event("hold" if where == "hold" else "info", "ARGON_OFF",
                           f"the lid has been open {self._lid_open_s:.0f} s in this {where}: the argon and the trace "
                           "sample are shut until it is closed again")
        elif not lid_open and self._hold_lid:
            self._hold_lid = False
            self.set_out("ARGON", False)
            self.set_out("ARGON_LOW", True)
            self.log.event("hold" if where == "hold" else "info", "ARGON_IDLE",
                           "the lid is closed again: the idle flow is back on; the trace cell "
                           + ("opens in the resume's purge" if where == "hold" else "stays shut (the vent shuts it)"))

    def _stage_busy(self) -> bool:
        """A stage on its way that move() did not start: a homing or a jog sent straight to the axis, as on a
        commissioning bench (the Dec 31 check: with the lid opened while both stages homed cold, only a warning was
        logged and they ran on). Asked only while the lid is open outside LID_STATES. A stage that does not answer
        can't be stopped either, so it is a warning and not a fault here."""
        for ax in (self.m.piston, self.m.recoater):
            try:
                if ax.busy():
                    return True
            except Exception as e:                               # noqa: BLE001
                self._warn("STAGE_LINK", f"{getattr(ax, 'name', 'stage')}: no answer with the lid open: {e}")
        return False

    def _halt(self, fault: Fault) -> Fault:
        """C-38 recheck: the stages, the vibrator and the heaters stopped now, for a lid or E-stop fault about to be
        raised; the state and the log are left to whoever catches it. Returns the fault."""
        self._stop_stages("HALT_STEP")
        for name, fn in (("vibrator off", lambda: self.set_out("VIBRATOR", False)),
                         ("heaters off", lambda: self.heaters(False))):
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "HALT_STEP", f"{name}: {e}")
        return fault

    def _stop_stages(self, code: str = "HOLD_STEP") -> None:
        for name, fn in (("piston.stop", self.m.piston.stop), ("recoater.stop", self.m.recoater.stop)):
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", code, f"{name}: {e}")

    def _check_sta(self, t, sta: int, ready: bool = True):
        if sta & (1 << STA_BACK_REFLECTION):
            raise Fault(Code.BACK_REFLECTION, f"laser STA {sta:#010x}: high back reflection", t, dict(sta=sta))
        bad = [name for b, name in STA_FAULT_BITS.items() if sta & (1 << b)]
        if bad or not ready:
            raise Fault(Code.LASER_FAULT, f"laser STA {sta:#010x}: {', '.join(bad) or 'Error/Ready low'}", t,
                        dict(sta=sta))

    def _check_axes(self, t):
        # a stage gone dark doesn't end a hold, a take-up's gate, the wait for STAGES ON, or a commissioning check that
        # presses the E-stop on purpose (chain_test): it is marked lost (_lose_stages) and homed before it moves
        quiet = self.held or self._gating or self._awaiting_stages or self.chain_test
        for ax in (self.m.piston, self.m.recoater):
            try:
                fl = ax.flags()
            except Exception as e:                               # noqa: BLE001 (zaber_motion's own, or a timeout)
                text = (f"{ax.name}: no answer ({e}): its power is off (K8 drops with the E-stop or a lost 24 V; "
                        "STAGES ON brings it back) or its cable is out")
                self._lose_stages(f"{ax.name} doesn't answer")
                if quiet:
                    self._warn("STAGE_LINK", text + ". Both stages are homed again before anything moves")
                    continue
                raise Fault(Code.STAGE_FAULT, text, t)
            if "FP" in fl:                  # the screw piston's Teensy: STAGES_ON low, K8 out
                self._lose_stages(f"{ax.name}: STAGES_ON low (K8 out)")
                if quiet:
                    fl = fl - {"FP"}
            elif "WR" in fl and self._stages_homed and ax.name not in self._homing:
                self._lose_stages(f"{ax.name} has lost its reference (WR): its power was off")
                if not quiet:
                    raise Fault(Code.STAGE_FAULT, f"{ax.name}: no reference (WR) after it was homed: its power was off "
                                                  "(K8). Both stages are homed again before anything moves", t)
            bad = sorted(f for f in fl if f.startswith("F"))
            if bad and (self.held or self._gating):
                # the stages are stopped: a latched flag (the screw piston's ALM, say) waits for startup's clear with a
                # person at the machine, instead of ending the hold or the take-up (issue 490 review)
                latched = [f for f in bad if f in getattr(ax, "LATCHES", ())]
                if latched:
                    self._warn("STAGE_LATCHED", f"{ax.name}: {', '.join(latched)} latched; cleared when the resume "
                                                "starts up")
                bad = [f for f in bad if f not in latched]
            if bad:
                what = ax.describe_flags(bad) if hasattr(ax, "describe_flags") else f"Zaber flags {bad}"
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: {what}", t, dict(flags=bad))

    # ------------------------------------------------------------------ issue 490: contacts, dew point, strokes
    def _chain_fault(self, t, s) -> Fault:
        """The chain opened: name the open device from the monitor inputs (contacts.py)."""
        names = contacts_mod.open_contacts(s, self.cfg)
        if contacts_mod.cooling_only(s, self.cfg):
            return Fault(Code.COOLING_FAULT, "safety relay open: " + names[0], t, dict(open=names))
        return Fault(Code.INTERLOCK_OPEN, "safety relay open: " + contacts_mod.describe_open(s, self.cfg), t,
                     dict(open=names))

    def _dew(self, t, s, arming: bool) -> None:
        """The room's dew point against the loop's supply (cooling/README.md §2.4), or the chiller's set point (issue
        544). Arming: refused within dew_margin_K (and with no reading); while armed: DEW_POINT once the dew point
        reaches the supply, a warning within the margin. With no room sensor, a warning at arming."""
        co = self.cfg.cooling
        if not (co.water_loop or co.chiller):
            return
        if not co.room_sensor:                   # issue 544: the SHT45 is a later line under the $35,000 cap
            if arming:
                self._warn("DEW_POINT_UNCHECKED", "no room sensor (the SHT45 is a later line): the room's dew point "
                                                  "against the cooling water isn't checked. Read the room's "
                                                  "hygrometer before a build in humid weather")
            return
        src = "the loop's supply"
        if co.chiller and not co.water_loop:     # issue 544: the chiller in constant-temperature mode
            sup, src = co.chiller_C, "the chiller's set point"
        else:
            sup = s.get("loop_supply_C", float("nan"))
        if co.water_loop and (not co.supply_from_solo or sup is None or not math.isfinite(sup)):
            if co.supply_from_solo:
                self._warn("LOOP_SUPPLY_SIGNAL", "the loop SOLO's PV isn't answering: the dew-point check takes the "
                                                 f"low trip, {co.low_trip_C:.1f} C")
            sup = co.low_trip_C                  # the coldest the supply can run without opening K6
        room, rh = s.get("room_C", float("nan")), s.get("room_rh_pct", float("nan"))
        td = dew_point_C(room, rh) if room is not None and rh is not None else float("nan")
        if not math.isfinite(td):
            if arming:
                raise Fault(Code.DEW_POINT, "the room's temperature and humidity sensor (SHT45) reads nothing: the "
                                            "dew point can't be checked", t)
            self._warn("ROOM_SENSOR", "the room's SHT45 reads nothing: the dew point isn't being watched")
            return
        margin = sup - td
        if arming and margin < co.dew_margin_K:
            raise Fault(Code.DEW_POINT, f"the room's dew point is {td:.1f} C ({room:.1f} C, {rh:.0f} % RH), within "
                                        f"{co.dew_margin_K:g} K of {src} at {sup:.1f} C: water would "
                                        "condense on the laser's and the head's cooled parts. Dry the room or raise the "
                                        "water's set point", t, dict(dew_point_C=round(td, 2), supply_C=sup))
        if arming:
            self.log.event("info", "DEW_POINT", f"dew point {td:.1f} C, supply {sup:.1f} C: {margin:.1f} K margin")
            return
        if self.armed and margin <= co.dew_stop_K:
            raise Fault(Code.DEW_POINT, f"the room's dew point, {td:.1f} C, reached {src} at {sup:.1f} C",
                        t, dict(dew_point_C=round(td, 2), supply_C=sup))
        if margin < co.dew_margin_K:
            rel = f"within {margin:.1f} K of" if margin >= 0 else f"{-margin:.1f} K above"
            self._warn("DEW_NEAR", f"the room's dew point, {td:.1f} C, is {rel} {src} ({sup:.1f} C)")

    def _stroke(self, ax, kind: str, err_um: float) -> None:
        """One stroke's largest following error against Config.stroke (stroke.py); into the layer's row."""
        level, load, text = self.strokes.judge(ax.name, kind, err_um, getattr(ax, "full_step_um", float("nan")),
                                               getattr(ax, "err_limits_um", None))
        col = {"step": "piston", "spread": "spread", "return": "return"}.get(kind)
        if col and self.row is not None:
            self.row[col + "_err_um"] = max(self.row.get(col + "_err_um", 0.0), err_um)
            self.row[col + "_load"] = max(self.row.get(col + "_load", 0.0), load if math.isfinite(load) else 0.0)
        if kind == "start":
            self.times["piston_start_load"] = round(load, 3) if math.isfinite(load) else None
        if level == "stop":
            raise Fault(Code.STROKE_LOAD, text, self.clock.now(), dict(axis=ax.name, stroke=kind, err_um=err_um,
                                                                       load=round(load, 3)))
        if level in ("warn", "rise"):
            self._warn(f"STROKE_{ax.name.upper()}_{kind.upper()}" + ("_RISE" if level == "rise" else ""), text)

    # ------------------------------------------------------------------ issue 544: the used X-LSM150A's drift check
    def _drift_api(self) -> bool:
        ax = self.m.recoater
        return (self.cfg.stages.recoater == "X-LSM150A" and hasattr(ax, "seek_home_sensor")
                and hasattr(ax, "drift_um"))

    def _recoater_drift(self, why: str, judge: bool = True) -> Optional[float]:
        """The X-LSM150A has no encoder (Config.rehome): send it to its home sensor's edge without resetting its
        position, and read where the controller thinks the sensor is against where the last home put it: the steps
        it lost since. Over Rehome.stop_um that is STROKE_LOAD (the blade slipped on something: a curled edge,
        spatter), over warn_um a warning. judge=False only logs it (a resume: the hold's cause is already known).
        The caller homes it next."""
        ax, rh = self.m.recoater, self.cfg.rehome
        if not ax.seek_home_sensor():
            self._warn("REHOME_NO_DRIFT", "the recoater refused `tools gotolimit` (Zaber firmware 7.07 or later "
                                          "needs it): it is re-homed without a drift reading")
            return None
        if not self.wait_until(lambda: not ax.busy(), 60.0):
            ax.stop()
            raise Fault(Code.STAGE_FAULT, "the recoater didn't reach its home sensor in 60 s", self.clock.now())
        self._check_axes(self.clock.now())
        d = float(ax.drift_um())
        self.drift.append(d)
        if self.row is not None:
            self.row["recoater_drift_um"] = round(d, 2)
        steps = d / rh.full_step_um
        text = (f"the recoater lost {d:+.1f} um ({steps:+.1f} full steps) since its last home ({why})")
        self.log.event("info", "REHOME", text, drift_um=round(d, 2))
        if judge and abs(d) >= rh.stop_um:
            raise Fault(Code.STROKE_LOAD, text + f": over {rh.stop_um:g} um. The blade slipped on something (a curled "
                                                 "edge, spatter, a part standing proud): look at the bed",
                        self.clock.now(), dict(axis="recoater", stroke="rehome", drift_um=round(d, 2)))
        if judge and abs(d) >= rh.warn_um:
            self._warn("RECOATER_DRIFT", text + f": over {rh.warn_um:g} um")
        return d

    def _rehome_due(self, k: int) -> None:
        """Every Rehome.every_layers layers: the drift check, a home, and back to the left park."""
        rh, mo = self.cfg.rehome, self.cfg.motion
        if not self._drift_api() or rh.every_layers <= 0 or k % rh.every_layers:
            return
        self._recoater_drift(f"layer {k}")
        self._homing.add(self.m.recoater.name)
        try:
            self.m.recoater.home(wait=False)
            if not self.wait_until(lambda: not self.m.recoater.busy(), 60.0):
                self.m.recoater.stop()
                raise Fault(Code.STAGE_FAULT, "the recoater's re-home overran 60 s", self.clock.now())
        finally:
            self._homing.discard(self.m.recoater.name)
        self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed)

    def after(self, dt: float, fn: Callable[[], None]) -> None:
        """Call fn() once, dt s from now, from inside whichever wait is running then: the wait wakes for it instead of
        at its next poll (the vibrator's brake in a spread, 0.15 s after it went on, against a 0.05 s poll)."""
        self._oneshots.append((self.clock.now() + dt, fn))

    def _run_due(self) -> None:
        now = self.clock.now()
        for item in [o for o in self._oneshots if o[0] <= now + 1e-9]:
            self._oneshots.remove(item)
            item[1]()

    def wait_until(self, cond: Callable[[], bool], timeout: float, poll: Optional[float] = None) -> bool:
        t_end = self.clock.now() + timeout
        while True:
            self.poll()
            self._run_due()
            if cond():
                return True
            now = self.clock.now()
            if now >= t_end:
                return False
            dt = poll or self.cfg.poll_s
            if self._oneshots:
                dt = min(dt, max(min(t for t, _ in self._oneshots) - now, 1e-6))   # SimClock ignores < 1e-12 s
            self.clock.sleep(dt)

    def move(self, ax, target: float, speed: Optional[float] = None, accel: Optional[float] = None,
             watch: Optional[str] = None) -> float:
        """watch: the stroke's kind ('step', 'spread', 'return', 'start'): its largest following error while it moves
        is judged by Config.stroke (issue 490)."""
        mo = self.cfg.motion
        t0 = self.clock.now()
        if self._stages_lost:
            raise Fault(Code.STAGE_FAULT, f"{ax.name}: not moved: the stages' positions are unknown "
                                          f"({self._stages_lost}). Turn the E-stop out, press STAGES ON, then home both "
                                          "stages", t0)
        vmax = getattr(ax, "vmax", 50.0)
        v = min(speed or vmax, vmax)          # the stage caps it (issue 544: the X-LSM150A's 26 mm/s)
        a = accel or getattr(ax, "amax", 500.0)
        try:
            planned = trapezoid_time(abs(target - ax.position()), v, a)
        except Exception as e:                                   # noqa: BLE001
            self._lose_stages(f"{ax.name} doesn't answer")
            raise Fault(Code.STAGE_FAULT, f"{ax.name}: no answer ({e}): its power (K8) or its cable", t0) from e
        self.moving += 1
        try:
            self.poll()                 # C-38: the lid and the E-stop are asked about before the stage is commanded
            self._chain_at_move = bool(self.snap.get("SAFETY_OK"))      # and the chain opening on the way, if closed
            try:
                ax.move_abs(target, speed, accel, wait=False)
            except RuntimeError as e:   # the controller refused it (not homed, a latched fault): as before
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: {e}", self.clock.now()) from e
            except Exception as e:                               # noqa: BLE001
                self._lose_stages(f"{ax.name} doesn't answer")
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: no answer ({e}): its power (K8) or its cable",
                            self.clock.now()) from e
            peak = []
            sample = watch is not None and self.cfg.stroke.enabled

            def done():
                if sample:
                    e = ax.following_error_um()
                    if e is not None and math.isfinite(e):
                        peak.append(abs(e))
                return not ax.busy()

            if not self.wait_until(done, planned + mo.move_timeout_margin_s):
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: move to {target:.3f} mm overran {planned:.2f} s",
                            self.clock.now())
        except Fault:                   # an overrun, or a fault raised inside the wait: this stage stops here,
            try:                        # whoever catches the fault (run()'s safe stop, or a commissioning routine)
                ax.stop()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "MOVE_STOP", f"{ax.name}.stop: {e}")
            raise
        finally:
            self.moving -= 1
            self._chain_at_move = False
        self._check_axes(self.clock.now())
        err = ax.position() - target
        if abs(err) > 0.05:
            raise Fault(Code.STAGE_FAULT, f"{ax.name}: at {ax.position():.3f} mm, wanted {target:.3f} mm",
                        self.clock.now())
        if peak:
            self._stroke(ax, watch, max(peak))
        return self.clock.now() - t0

    def spread(self, why: str = "", state: bool = True) -> float:
        """One forward stroke that lays a layer, the vibrator pulsed and braked (#355; desktop-lpbf/powder-deposit.md
        section 8): on at the left park, the stage starts dose_lead_s later, and the vibrator goes off dose_s after it
        went on, as a one-shot inside the move's wait; the relay's NC contact then shorts the motor (README §4). With
        dose_s None it stays on for the whole stroke.

        Parked dosing (#413, Motion.choke_s set: the Ø40 and Ø25 beds): the stage waits at the park for the pulse and
        then choke_s more, while the heap under the slit chokes it, and the stroke runs with the vibrator off. The
        shutter (parts.csv M3s), if fitted, is wired across the motor, so it opens and closes with it. dose_s 0 doses
        nothing: the stroke alone (dose_calibration's free-flow check).

        The finally switches the vibrator off whatever happens. Returns the time it was on (s). state=False leaves the
        state machine alone (commissioning runs it from READY)."""
        mo = self.cfg.motion
        if state:
            self.sm.go(S.SPREAD, why)
        parked = mo.choke_s is not None and mo.dose_s is not None
        lead = mo.dose_s + mo.choke_s if parked else mo.dose_lead_s
        t_on = self.clock.now()
        off = {}

        def brake():
            self.set_out("VIBRATOR", False)
            off["t"] = self.clock.now()

        pulse = mo.dose_s is None or mo.dose_s > 0
        if pulse:
            self.set_out("VIBRATOR", True)
        else:
            off["t"] = t_on
        done = False
        try:
            if pulse and mo.dose_s is not None:
                self.after(mo.dose_s, brake)
            if lead > 0:
                self.wait_until(lambda: False, lead)
            if parked and self.outputs.get("VIBRATOR", False):     # never stroke a parked dose with the motor running
                raise Fault(Code.INTERNAL_ERROR, f"parked dose: the vibrator still on {lead:.2f} s after it went on",
                            self.clock.now())
            self.move(self.m.recoater, mo.stage_x(mo.park_right_x), mo.spread_speed, watch="spread")
            done = True
        finally:
            self._oneshots = [o for o in self._oneshots if o[1] is not brake]
            try:
                self.set_out("VIBRATOR", False)
            except Exception as e:                               # noqa: BLE001
                # the Pi isn't answering (its watchdog drops the vibrator). Raised only if nothing else is: the fault
                # already on its way out (IO_LINK_LOST, say) is the one to hold or stop on (issue 490 review)
                if done:
                    raise Fault(Code.IO_LINK_LOST, f"the vibrator's off didn't reach the Pi: {e}",
                                self.clock.now()) from e
                self.log.event("error", "VIBRATOR_OFF", f"the vibrator's off didn't reach the Pi ({e!r}); its "
                                                        "watchdog drops it")
        return off.get("t", self.clock.now()) - t_on

    def heaters(self, on: bool) -> None:
        sp = self.cfg.thermal.setpoint_C
        if not on:
            # Off: HEAT_EN first. It drops K1 and with it the heater supply, whatever the two controllers do. Then
            # each controller on its own, so one that does not answer cannot keep the supply or the other one on
            # (the Dec 31 check: with the plate's SOLO silent, a lid fault left HEAT_EN on and both loops running).
            # The first error is raised again once everything has been tried, for the caller to log.
            first = None
            try:
                self.set_out("HEAT_EN", False)
                self.heating = False
            except Exception as e:                               # noqa: BLE001
                first = e
            for z in (self.m.plate, self.m.block):
                try:
                    z.run(False)
                    z.set_sv(sp)
                except Exception as e:                           # noqa: BLE001
                    first = first or e
            self.log.event("heaters", "OFF" if not self.heating else "OFF_FAILED")
            if first is not None:
                raise first
            return
        for z in (self.m.plate, self.m.block):
            z.set_sv(sp)
            z.run(on)
        self.set_out("HEAT_EN", on)
        if not self.heating:
            self._t_heat = self.clock.now()
        self.heating = on
        self.log.event("heaters", "ON")

    # ------------------------------------------------------------------ start-up
    def connect(self) -> None:
        # The laser first, and EMOFF before the scan controller is opened. A run started after a crash must not purge
        # and heat with emission enabled, and must not end "stopped" with it enabled because the controller's port,
        # its firmware version or its host beat ended the run at open(): safe_stop()'s own EMOFF can't reach a laser
        # whose port was never opened.
        self.m.laser.open()
        self.m.laser.emission(False)
        try:
            self.m.scan.open()
        finally:                        # the fault the controller held from before this run, in the log: also when
            scanctl.at_connect(self)    # open() raises after it has cleared that fault (its table or its park move)
        prov = getattr(self.m.scan, "provenance", None)
        if prov is not None:            # FW-13: the scan controller's firmware version, build id and limits hash
            self.log.attrs["scan_controller"] = json.dumps(prov(), default=str)
        for name in ("ARGON", "ARGON_LOW", "VENT", "TRACE_SAMPLE", "VIBRATOR", "HEAT_EN", "LEDS", "BEACON", "BLOWER"):
            self.set_out(name, False)
        rh = self.cfg.rehome
        if self.cfg.stages.recoater == "X-LSM150A" and hasattr(self.m.recoater, "cap"):     # issue 544
            self.m.recoater.cap(rh.run_current, rh.vmax)
            self.log.event("info", "RECOATER_CAP", f"the X-LSM150A at {rh.run_current:.0%} of its run current and "
                                                   f"{rh.vmax:g} mm/s; drift check every {rh.every_layers} layers")
        if self.m.recorder is not None:                  # issue 490: the PicoScope, one group a layer
            try:
                self.m.recorder.open(str(pathlib.Path(self.log.dir) / f"{self.log.name}-scope.h5"))
            except Exception as e:                                # noqa: BLE001 (a monitor, not a safeguard)
                self._rec_ok = False
                self._warn("RECORDER", f"the PicoScope didn't open ({e!r}): the build goes on without it")
        self.log.event("info", "CONNECTED", "scan card, laser, I/O node"
                       + (", PicoScope" if self.m.recorder is not None and self._rec_ok else ""))

    def _air_first(self) -> float:
        """No percent sensor (decision 5 open), a resume or a take-up whose trace cell is shut. In the purge the cell
        opens on time and must then read high (the check that it is sampling at all), which holds only for a purge
        that starts from air (Gas.timed_trace_open_s). Here the box may still be inert: a build ended under its idle
        flow and taken up minutes later, or a hold that shut the cell for an open lid and then ran its idle flow for
        an hour. The fault campaign's take-ups from an inert box all ended O2_HIGH, "it isn't seeing the box". Without
        the percent sensor an inert box and a blind cell read the same, so the box is shown air first, as at a first
        start: the heaters off, the cell shut, the plate and the block let cool under open_plate_C on the idle flow
        (the end-of-build vent's rule: hot fresh condensate meets air slowly), then the argon shut and air in through
        the inlet filter for Gas.air_first_s (about 7 min). Returns the seconds it took."""
        g, th = self.cfg.gas, self.cfg.thermal
        t0 = self.clock.now()
        vent_s = g.air_first_s()
        self.log.event("info", "AIR_FIRST", f"no percent sensor and the trace cell shut: the box may still be inert, "
                                            "which the cell can't tell from a cell that isn't sampling, so the box is "
                                            f"vented {vent_s / 60:.0f} min (under {th.open_plate_C:.0f} C) and the "
                                            "purge starts from air")
        self.heaters(False)
        self.set_out("TRACE_SAMPLE", False)
        if g.loop:
            self._loop_rest()
        else:
            self.set_out("ARGON", False)
            self.set_out("ARGON_LOW", True)

        def hot():
            return max(self.snap["plate_C"], self.snap["block_C"]) >= th.open_plate_C
        if hot():
            self.log.event("info", "AIR_FIRST_COOL", f"plate {self.snap['plate_C']:.0f} C, block "
                                                     f"{self.snap['block_C']:.0f} C: on the idle flow until both are "
                                                     f"under {th.open_plate_C:.0f} C")
            if not self.wait_until(lambda: not hot(), 4 * 3600.0, poll=2.0):
                raise Fault(Code.PLATE_OVERTEMP, "plate still hot after 4 h of cooling, before the resume's vent",
                            self.clock.now())
        self.set_out("ARGON", False)
        self.set_out("ARGON_LOW", False)
        self._makeup = False
        self.set_out("VENT", True)
        try:
            self.wait_until(lambda: False, vent_s, poll=2.0)          # the faults are still checked while it runs
        finally:
            try:
                self.set_out("VENT", False)
            except Exception as e:                               # noqa: BLE001 (the fault on its way out stands)
                self.log.event("error", "AIR_FIRST_STEP", f"VENT off: {e}")
        took = self.clock.now() - t0
        self.times["air_first_s"] = took
        return took

    def _absent_tcs(self) -> None:
        """C-01: a monitoring thermocouple marked absent is named in the log at each start, with what isn't watched."""
        absent = tuple(self.cfg.thermal.absent_tcs)
        bad = [k for k in absent if k not in TC_ABSENT_OK]
        if bad:
            raise Fault(Code.TC_OPEN, f"thermocouple(s) {bad} can't be marked absent: only {sorted(TC_ABSENT_OK)} "
                                      "(the plate's and the block's are the heater controllers')", self.clock.now())
        for k in absent:
            self._warn(f"TC_ABSENT_{k.upper()}", f"thermocouple '{k}' marked absent (Thermal.absent_tcs, C-01): "
                                                 f"{TC_ABSENT_OK[k]} isn't watched")

    def startup(self, resume_layer: Optional[int] = None) -> None:
        """Purge, heat, home hot, arm. resume_layer k (issue 490): after a hold, or from the state file, the piston
        goes to layer k's height instead of the build start (never above it: a part is on the plate)."""
        g, th, mo = self.cfg.gas, self.cfg.thermal, self.cfg.motion
        t0 = self.clock.now()
        why = "start-up" if resume_layer is None else f"the resume of layer {resume_layer}"
        self._absent_tcs()
        self._await_stages_power(why)   # PR 675's K8: out after an E-stop and at power-up until STAGES ON
        # before the first poll, whose stage check would fault on them (issue 490 review)
        self._clear_latches(why)
        self.sm.go(S.PURGE, f"argon on, purge to {g.o2_start_ppm:.0f} ppm")
        self.poll()                     # C-38: an open lid stops the run here, before the argon valve opens
        aired = 0.0
        if resume_layer is not None and not g.pct_fitted and not self.outputs.get("TRACE_SAMPLE"):
            aired = self._air_first()
        t_purge = self.clock.now()      # the cell's time to open counts from here, not from before STAGES ON or a vent
        self.set_out("ARGON", True)
        if resume_layer is not None and not g.loop:     # a resume: the purge's flow replaces the hold's idle flow
            self.set_out("ARGON_LOW", False)
        if g.loop:                      # #426: the blower stirs the loop's 6.7 L into the purge (the vent lets it out)
            self.blower(True)
        # issue 544: without the percent sensor (Gas.pct_fitted False, G6 later) the trace cell opens on time
        t_open = None if g.pct_fitted else t_purge + g.timed_trace_open_s()
        opened = {"here": False}

        def box_pct():
            """The box's O2 in %: the percent sensor's, or without it the trace cell's once it has sampled for
            trace_settle_s (NaN before that; inf at the top of its range, which only says 'at least that')."""
            if g.pct_fitted:
                return self.snap["o2_pct"]
            if self._trace_t is None or self.clock.now() - self._trace_t < g.trace_settle_s:
                return math.nan
            ppm = self.snap["o2_ppm"]
            return math.inf if ppm >= 0.99 * g.analyzer_range_ppm else ppm / 1e4

        def purged():
            now = self.clock.now()
            pct = box_pct()
            if not self.outputs.get("TRACE_SAMPLE") and (pct < g.trace_open_below_pct if g.pct_fitted
                                                         else now >= t_open):
                self.set_out("TRACE_SAMPLE", True)      # the trace cell sees the box only once it is near its range
                opened["here"] = True
                self.log.event("info", "TRACE_SAMPLE", f"trace O2 cell sampling at {pct:.2f} %" if g.pct_fitted else
                               f"trace O2 cell sampling {now - t_purge:.0f} s into the purge "
                               "(no percent sensor: on time)")
            if self.cfg.overlap_heat_with_purge and not self.heating and pct * 1e4 < g.heat_below_ppm:
                self.heaters(True)
            if not self.outputs.get("TRACE_SAMPLE", False):
                return False
            if self._trace_t is None:                   # opened before this purge (run(startup=False) and the like)
                self._trace_t = now
            if self._trace_open_ppm is None:            # the box as the cell opened: by the percent sensor, or
                # without it the least the fastest purge leaves then (the top of the cell's range)
                self._trace_open_ppm = pct * 1e4 if g.pct_fitted else g.analyzer_range_ppm
            elif now > self._trace_t:                   # the cell's readings since it opened
                self._trace_max = max(self._trace_max or 0.0, self.snap["o2_ppm"])
            # a cell left sealed in argon reads low at first: its reading counts only after trace_settle_s of sampling
            if now - self._trace_t < g.trace_settle_s:
                return False
            # and it must have shown the box: one that opens on a purge from air (~1.5 %) rises toward its range. If
            # it never rose, it isn't sampling (the valve, its relay, the line): a lost signal, never a good one
            if g.pct_fitted:
                blind = (self._trace_open_ppm >= 0.5 * g.trace_open_below_pct * 1e4
                         and (self._trace_max or 0.0) < 0.5 * min(self._trace_open_ppm, g.analyzer_range_ppm))
                seen = f"on a box at {self._trace_open_ppm / 1e4:.2f} % (the percent sensor)"
            else:                                       # opened on time, when the box is surely at its range or above
                blind = opened["here"] and (self._trace_max or 0.0) < g.trace_rise_ppm
                seen = (f"{t_open - t_purge:.0f} s into the purge, when even the fastest purge leaves the box at about "
                        f"{g.analyzer_range_ppm / 1e4:.1f} % (no percent sensor)")
            if blind:
                f = Fault(Code.O2_HIGH, f"the trace O2 cell read at most {self._trace_max or 0.0:.0f} ppm in the "
                                        f"{now - self._trace_t:.0f} s since its sample valve opened {seen}: it "
                                        "isn't seeing the box (the sample valve, its relay or the sample line)", now)
                if not g.pct_fitted:
                    # the verdict must outlive this purge: shut, the cell is opened on time again by the next resume's
                    # purge, after its vent (_air_first), and checked again. Left open, a resume after this fault's
                    # hold skipped the check (it wasn't opened there) and printed on the cell's stale reading (PR 683)
                    try:
                        self.set_out("TRACE_SAMPLE", False)
                    except Fault as e:
                        self.log.event("error", "TRACE_SHUT", f"the trace cell's valve not shut: {e.message}")
                raise f
            return self.snap["o2_ppm"] < g.o2_start_ppm

        mod = self.module()
        if mod is not None and mod.deadleg_strokes:     # issue 544: the tall Ø40's tube, while the plate is bare
            # once the box is mostly argon: each up-stroke then draws the box's argon under the plate. Stroked at
            # the start of the purge, the tube would end near the box's O2 of that moment (about 10 % after 30 s).
            # purged() runs meanwhile: it opens the trace cell, which tells the box's O2 without the percent sensor
            if not self.wait_until(lambda: purged() or box_pct() < g.deadleg_below_pct, g.purge_timeout_s, poll=0.5):
                pct = box_pct()
                at = f"at {pct:.2f} %" if math.isfinite(pct) else "the trace cell not yet in its range"
                raise Fault(Code.O2_TIMEOUT, f"purge did not reach {g.deadleg_below_pct:.1f} % for the tall module's "
                                             f"flush in {g.purge_timeout_s:.0f} s ({at})", self.clock.now())
            self.flush_deadleg(mod)

        if not self.wait_until(purged, g.purge_timeout_s, poll=0.5):
            raise Fault(Code.O2_TIMEOUT, f"purge did not reach {g.o2_start_ppm:.0f} ppm in {g.purge_timeout_s:.0f} s "
                                         f"(at {self.snap['o2_ppm']:.0f} ppm)", self.clock.now())
        self.times["purge_s"] = self.clock.now() - t0 - aired
        if g.loop:                      # #426: from here the bleed runs and the boost follows O2
            self.set_out("ARGON_LOW", True)
            self._makeup, self._boost_t = True, None
        t1 = self.clock.now()
        self.sm.go(S.HEAT, f"plate and block to {th.setpoint_C:.0f} C")
        if not self.heating:
            self.heaters(True)

        def hot():
            s = self.snap
            ok = abs(s["plate_C"] - th.setpoint_C) <= th.ready_band_K and abs(s["block_C"] - th.setpoint_C) <= th.ready_band_K
            now = self.clock.now()
            if not ok:
                self._ready_since = None
                return False
            if self._ready_since is None:
                self._ready_since = now
            return now - self._ready_since >= th.ready_hold_s

        if not self.wait_until(hot, th.heat_timeout_s, poll=0.5):
            raise Fault(Code.HEAT_TIMEOUT, f"plate {self.snap['plate_C']:.1f} C, block {self.snap['block_C']:.1f} C "
                                           f"after {th.heat_timeout_s:.0f} s", self.clock.now())
        self.times["heat_s"] = self.clock.now() - t1
        self.times["ready_from_start_s"] = self.clock.now() - t0
        t2 = self.clock.now()
        z0 = mo.piston_build_start_mm if resume_layer is None else self.layer_z(resume_layer)
        self.sm.go(S.HOME, "home both stages hot, then to the build start" if resume_layer is None else
                   f"home both stages hot, then the piston to layer {resume_layer}'s height, {z0:.3f} mm")
        self.poll()                     # C-38: the lid and the E-stop are asked about before the stages are commanded
        if resume_layer is not None and self._drift_api() and self._recoater_homed:
            self._recoater_drift("before the resume's home", judge=False)
        self.home_stages(mid_build=resume_layer is not None)
        self.move(self.m.recoater, mo.stage_x(mo.park_left_x))
        self._piston_up(z0)
        self.times["home_s"] = self.clock.now() - t2
        self.arm()
        self.sm.go(S.READY, "armed")
        self.times["startup_s"] = self.clock.now() - t0

    def _clear_latches(self, why: str) -> None:
        """A stage's latched faults (Axis.LATCHES: the screw piston's FA, FE, FW, FH) would refuse or fault its home
        (issue 490 review). They are cleared where a person is at the machine: at start-up, or in a resume whose chain
        was closed by hand. A cause still there latches again at once (the CL42T's ALM), and the home fails on it."""
        for ax in (self.m.piston, self.m.recoater):
            latches = getattr(ax, "LATCHES", ())
            if not latches or not hasattr(ax, "clear_flags"):
                continue
            try:
                fl = ax.flags()
            except Exception as e:                               # noqa: BLE001
                self._lose_stages(f"{ax.name} doesn't answer")
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: no answer at {why} ({e}): its power is off (press STAGES "
                                              "ON with the E-stop out) or its cable is out", self.clock.now()) from e
            bad = sorted(f for f in fl if f in latches)
            if bad:
                ax.clear_flags()
                if ax is self.m.piston:
                    # an alarm, a watchdog stop or the over-travel switch, and its driver switched off and on to
                    # clear it: the pulse count may no longer be the platen's place. The next home_stages homes it
                    # (in a build, with the scale's zero kept) even though the controller still says "homed" (PR 689)
                    self._piston_suspect = ", ".join(bad)
                self.log.event("warning", "STAGE_LATCH_CLEARED", f"{ax.name}: {', '.join(bad)} cleared at {why} "
                               f"({ax.describe_flags(bad) if hasattr(ax, 'describe_flags') else bad})")

    def layer_z(self, k: int) -> float:
        return self.cfg.motion.piston_build_start_mm - (k + 1) * self.prog.layer_mm

    def _piston_up(self, z: float) -> None:
        """The piston's up-stroke from home to z, at Stroke.check_current of its run current when the stage reports its
        following error (issue 490): a stall here is STROKE_LOAD, with the drag over that share of its thrust."""
        st, mo, ax = self.cfg.stroke, self.cfg.motion, self.m.piston
        check = st.enabled and ax.following_error_um() is not None and hasattr(ax, "set_run_current")
        scale = st.enabled and getattr(ax, "err_limits_um", None) is not None   # issue 544: the screw piston
        if check:
            ax.set_run_current(st.check_current)
        try:
            self.move(ax, z, mo.piston_step_speed, watch="start" if (check or scale) else None)
        except Fault as f:
            # a stage that stopped answering (K8 out: the fault campaign) is a lost stage, not drag: STAGE_FAULT stands
            if check and f.code == Code.STAGE_FAULT and not self._stages_lost:
                raise Fault(Code.STROKE_LOAD, f"the piston's up-stroke at {st.check_current:.0%} of its run current "
                                              f"stalled ({f.message}): its drag is over {st.check_current:.0%} of its "
                                              "thrust. Vacuum the gap, check the wiper and the O-rings",
                            f.t, dict(f.data)) from None
            raise
        finally:
            if check:
                ax.set_run_current(1.0)

    def _piston_referenced(self) -> bool:
        """The piston still has the reference its last home gave it: this program homed it, its power hasn't dropped
        since (_lose_stages), no latched fault of its was cleared since (_clear_latches), and the stage itself says so
        (no WR)."""
        if self._stages_lost or not self._stages_homed or self._piston_suspect:
            return False
        try:
            return "WR" not in self.m.piston.flags()
        except Exception:                                        # noqa: BLE001
            return False

    def home_stages(self, mid_build: bool = False) -> None:
        """Both stages to their home switches. The BYU screw drive (issue 544) homes up, to a switch at the top of its
        150 mm: at its bottom a shallow module's plate would be 130 mm under its well and the tall Ø40's in its gland
        cap. Homing up lifts the plate 5 mm over the powder plane, so the recoater homes first and is clear of it.

        mid_build (a resume or a take-up: layers are down, and the next spread must be at the height the last one was;
        PR 689). A home puts the plate back only as well as its switch repeats, and the screw piston's repeats to
        0.10 mm by its spec sheet: three 30 um layers. So:
        - a piston that still has its reference isn't homed (the recoater is: its place doesn't set a layer's height).
          The plate stays where it is, and the bed isn't run down its stroke and back;
        - one that lost it (K8 dropped with the E-stop, or a take-up by a new run) is homed with keep=True where the
          stage offers it (hw/stepdir.py): the scale's zero from the build's first home stands, the home's shift
          against it is read, and the stage's moves carry it (_piston_rehomed judges it);
        - a stage that can't tell (the Zabers) is homed as before, on its own sensor's repeatability."""
        keep = mid_build and getattr(self.m.piston, "home_reference", None) is not None
        skip_piston = mid_build and self.cfg.motion.drive != "byu-screw" and self._piston_referenced()

        def home(ax):
            try:
                if ax is self.m.piston and keep:
                    ax.home(wait=False, keep=True)
                else:
                    ax.home(wait=False)
            except RuntimeError as e:                   # the controller refused the home (hw/stepdir.py: ER ...)
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: {e}", self.clock.now()) from e
            except Exception as e:                      # noqa: BLE001 (no answer: K8 out, after the E-stop)
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: no answer to its home ({e}): its power is off (press "
                                              "STAGES ON with the E-stop out) or its cable is out", self.clock.now()) from e

        def idle(*axes):
            try:
                return not any(ax.busy() for ax in axes)
            except Exception as e:                      # noqa: BLE001
                raise Fault(Code.STAGE_FAULT, f"no answer while homing ({e}): the stages' power (K8) or a cable",
                            self.clock.now()) from e

        names = {self.m.piston.name, self.m.recoater.name}
        self._homing |= names
        try:
            if self.cfg.motion.drive == "byu-screw":
                home(self.m.recoater)
                if not self.wait_until(lambda: idle(self.m.recoater), 60.0):
                    raise Fault(Code.STAGE_FAULT, "recoater homing overran 60 s", self.clock.now())
                home(self.m.piston)
            else:
                if skip_piston:
                    self.log.event("info", "PISTON_KEPT", "the piston still has its reference, so it isn't homed again: "
                                                         "the plate stays at the height the layers were spread at")
                else:
                    home(self.m.piston)
                home(self.m.recoater)
            self._recoater_homed = True
            if not self.wait_until(lambda: idle(self.m.piston, self.m.recoater), 60.0):
                raise Fault(Code.STAGE_FAULT, "homing overran 60 s", self.clock.now())
        finally:
            self._homing -= names
        # a home that was cut short leaves the stage idle too (K8's 24 V lost in it: the Teensy drops the home and
        # answers "not busy"; PR 689's E-stop trace). Idle is not homed: each stage must say it has its reference
        for ax in (self.m.recoater,) if skip_piston else (self.m.piston, self.m.recoater):
            try:
                fl = set(ax.flags())
            except Exception as e:                               # noqa: BLE001
                self._lose_stages(f"{ax.name} doesn't answer after its home")
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: no answer after its home ({e}): its power (K8) or its cable",
                            self.clock.now()) from e
            if "WR" in fl:
                self._lose_stages(f"{ax.name}'s home didn't finish")
                more = ax.describe_flags(sorted(fl - {"WR"})) if hasattr(ax, "describe_flags") and fl - {"WR"} else ""
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: its home didn't finish (it is idle with no reference"
                                              + (f"; {more}" if more else "") + "): the stages' power (K8: press "
                                              "STAGES ON with the E-stop out), its home switch or its cable",
                            self.clock.now(), dict(flags=sorted(fl)))
        if keep and not skip_piston:
            self._piston_rehomed()
        if self._stages_lost:
            self.log.event("info", "STAGES_HOMED", f"both stages homed again after: {self._stages_lost}")
        self._stages_lost = None
        self._stages_homed = True
        self._piston_suspect = None

    def _piston_rehomed(self) -> None:
        """The piston was homed in the middle of a build with keep=True (home_stages): did the scale's zero stand?
        Kept: the shift is logged (the stage's moves carry it), and one over ScrewPiston.shift_max_um ends the build.
        Lost: the plate's height is known only as well as the switch repeats (ScrewPiston.home_repeat_um), and the
        build goes on only if that is within ScrewPiston.rehome_blind_um."""
        sc, now = self.cfg.screw, self.clock.now()
        try:
            ref = self.m.piston.home_reference()
        except Exception as e:                                   # noqa: BLE001
            raise Fault(Code.STAGE_FAULT, f"piston: no answer after its home ({e})", now) from e
        lm = self.prog.layer_mm * 1e3
        if ref["kept"]:
            sh = ref["shift_um"]
            self.log.event("info", "PISTON_REHOMED", f"the piston's home switch tripped {sh:+.1f} um from where the "
                           "build's first home found it, by the scale: its moves carry that, so the plate comes back "
                           "to the height the layers were spread at", shift_um=round(sh, 2))
            if abs(sh) > sc.shift_max_um:
                raise Fault(Code.STAGE_FAULT, f"piston: its home switch tripped {sh:+.0f} um from where the build's "
                                              f"first home found it, by the scale (over {sc.shift_max_um:.0f} um): the "
                                              "switch or its target has moved, or the scale has slipped a pole. Look "
                                              "before going on", now, dict(shift_um=sh, inspect=True))
            return
        why = ("its controller's firmware zeroes the scale at every home (flash control/firmware/steppiston)"
               if ref["kept"] is None else
               "the scale's zero from the build's first home was lost (the Teensy was reset or lost its power, or "
               "the scale stopped reading)")
        if sc.home_repeat_um <= sc.rehome_blind_um:
            self._warn("PISTON_REHOMED", f"the piston was homed in the middle of the build and {why}: the plate is "
                                         f"back to within the home switch's {sc.home_repeat_um:.0f} um")
            return
        raise Fault(Code.STAGE_FAULT, f"piston: homed in the middle of the build, and {why}. The plate's height is "
                                      f"then known only as well as the home switch repeats, {sc.home_repeat_um:.0f} um "
                                      f"(Config.screw.home_repeat_um), against a layer of {lm:.0f} um: the next spread "
                                      "could be that much too thick, or the blade that much into the part. The build "
                                      f"ends here. (It would go on if the switch were measured to repeat within "
                                      f"{sc.rehome_blind_um:.0f} um.)", now, dict(inspect=True))

    def module(self):
        """The build module the recipe's bed needs (modules.MODULES), or None (S2: no bed)."""
        return MODULES.get(self.cfg.scan_field.bed or "")

    def check_module(self) -> None:
        """Issue 544: the module in the machine is the recipe's, by its plug's ID resistor, before anything moves or
        heats. A node without the ID wired reads NaN: trusted on the X-VSR20A (20 mm, every module's whole stroke),
        refused on the BYU screw drive, whose piston window depends on knowing the module."""
        want = self.module()
        if want is None:
            return
        t = self.clock.now()
        try:                            # the I/O node alone, not poll(): its stage check would fault on a latch that
            s = dict(self.m.io.snapshot())      # startup() clears first (PR 510's issue 490 review), and the lid and the
        except Exception as e:                  # rest are asked about at startup's first poll, before anything moves
            raise Fault(Code.IO_LINK_LOST, f"Pi I/O node: {e}", t)               # noqa: BLE001
        ohm = s.get("module_ohm", float("nan"))
        if ohm is None or math.isnan(ohm):
            if self.cfg.motion.drive == "byu-screw":
                raise Fault(Code.MODULE_MISMATCH, f"no module ID reading (MCC 128 channel 7): on the BYU drive the "
                                                  f"{want.name} must identify itself", t)
            self.log.event("warning", "MODULE_ID", f"module ID not wired: trusting the recipe's bed ({want.bed})")
            return
        got = module_for_ohm(ohm)
        if got is None:
            raise Fault(Code.MODULE_MISMATCH, "no module plugged in: the ID reads open" if math.isinf(ohm) else
                        f"module ID {ohm:.0f} ohm is no known module", t)
        if got.bed != want.bed:
            raise Fault(Code.MODULE_MISMATCH, f"the {got.name} is in the machine; the recipe is for the {want.name}", t)
        self.log.event("info", "MODULE", f"{got.name} (ID {ohm:.0f} ohm)")

    def flush_deadleg(self, mod) -> None:
        """Issue 544 (modules.py): in the purge, with the plate bare and the box below Gas.deadleg_below_pct, stroke
        it through its whole travel so the air left in the tall module's tube under it after a swap goes out through
        the rope wiper into the box being purged. The stages home first (HOME homes them again hot), and the recoater
        parks clear of the plate."""
        mo = self.cfg.motion
        t0 = self.clock.now()
        self.log.event("info", "DEADLEG", f"{mod.deadleg_strokes} flush strokes of the {mod.name}'s plate, "
                                          f"{mo.piston_min_mm:.1f}-{mo.piston_build_start_mm - 1.0:.1f} mm")
        self.home_stages()
        self.move(self.m.recoater, mo.stage_x(mo.park_left_x))
        for _ in range(mod.deadleg_strokes):
            self.move(self.m.piston, mo.piston_min_mm, mo.deadleg_speed)
            self.move(self.m.piston, mo.piston_build_start_mm - 1.0, mo.deadleg_speed)
        self.times["deadleg_s"] = self.clock.now() - t0

    def arm(self) -> None:
        """Operator closes the chain (SAFETY RESET) and starts the laser's supply (LASER START); then EMON. Issue 490:
        the room's dew point first, the loop's pump and K6 (the cooling string's relay), and a prompt that names the
        open contacts."""
        self.poll()
        s = self.snap
        co = self.cfg.cooling
        self._dew(self.clock.now(), s, arming=True)
        if co.water_loop and self.cfg.contacts.monitored and s.get("DI_OK", True):
            if not s.get("PUMP_ON"):
                self.ask("pump_start", "Start the chilled-water loop: press the pump's START (look in the drip tray "
                                       "first if it dropped)", lambda: bool(self.snap.get("PUMP_ON")), 600.0)
                self.wait_until(lambda: bool(self.snap.get("WATER_OK")), 30.0, poll=0.5)   # the flow switches
            s = self.snap
            if bool(s.get("WATER_OK")) == bool(s.get("K6_RELEASED")):
                raise Fault(Code.COOLING_FAULT, "cooling: " + contacts_mod.cooling_diagnosis(s, self.cfg),
                            self.clock.now())
        if not self.snap.get("SAFETY_OK"):
            names = contacts_mod.open_contacts(self.snap, self.cfg)
            self.ask("safety_reset", ("Open: " + "; ".join(names) + ". Close them, then press SAFETY RESET") if names
                     else "Close the lid, turn the key on, press SAFETY RESET",
                     lambda: self.snap["SAFETY_OK"], 600.0)
        if self.cfg.door_sign and not self.snap.get("SIGN_LIT"):     # #412: never arm with the door sign dark
            raise Fault(Code.DOOR_SIGN_DARK, "the lit door sign is dark with the chain closed (SIGN_LIT low)",
                        self.clock.now())
        if not self.snap.get("LASER_PS_ACTIVE"):
            self.ask("laser_start", "Press LASER START", lambda: self.snap["LASER_PS_ACTIVE"], 600.0)
        scanctl.before_emission(self)                        # the head, the board's RESET and PERMIT, old faults
        self.m.laser.configure()
        sta = self.m.laser.status()
        if sta & (1 << STA_BACK_REFLECTION):                 # issue 451: never arm on a standing back-reflection alarm
            raise Fault(Code.BACK_REFLECTION, f"STA bit 3 (high back reflection) already set before arming "
                        f"(STA {sta:#010x}): inspect the plate and the optics, then reset the laser's errors",
                        self.clock.now(), dict(sta=sta))
        scanctl.laser_mode(self, sta)                        # modulation and analog control on, or no emission
        self.m.laser.emission(True)
        if not self.wait_until(lambda: bool(self.m.laser.status() & (1 << STA_EMISSION)), 5.0, poll=0.2):
            raise Fault(Code.LASER_FAULT, f"EMON not acknowledged (STA {self.m.laser.status():#010x})",
                        self.clock.now())
        scanctl.require_head(self)
        self.armed = True
        self._chain_watch = False
        self.log.event("armed", "EMON", "emission enabled; the scan card's gate (LASERON) switches the beam")

    # ------------------------------------------------------------------ the layer loop
    def preflight(self) -> float:
        g, th = self.cfg.gas, self.cfg.thermal
        self.poll()
        s = self.snap
        if s["o2_ppm"] < g.o2_start_ppm and s["box_air"] < th.box_air_hold_C:
            return 0.0
        t0 = self.clock.now()
        self.sm.go(S.HOLD, f"O2 {s['o2_ppm']:.0f} ppm, box air {s['box_air']:.1f} C")
        full = self._low_between() and not self.outputs.get("ARGON")
        if full:                        # #426: hold on the full flow: on the low flow a leaky box may never get back
            self.set_out("ARGON", True)                              # under the start threshold
            self.set_out("ARGON_LOW", False)
        ok = self.wait_until(lambda: self.snap["o2_ppm"] < g.o2_start_ppm and self.snap["box_air"] < th.box_air_resume_C,
                             g.o2_hold_timeout_s, poll=0.5)
        if not ok:
            code = Code.O2_TIMEOUT if self.snap["o2_ppm"] >= g.o2_start_ppm else Code.BOX_AIR_HOT
            raise Fault(code, f"hold timed out: O2 {self.snap['o2_ppm']:.0f} ppm, box air {self.snap['box_air']:.1f} C",
                        self.clock.now())
        if full:                        # and the sheet back over the bed, as build() waits after its own switch
            self.wait_until(lambda: False, self.cfg.layer_settle_s - (self.clock.now() - t0), poll=0.1)
        return self.clock.now() - t0

    # ------------------------------------------------------------------ closed loop (README §12)
    def set_envelope(self, env: Envelope, who: str = "") -> None:
        """The signed envelope at the start; afterwards only a narrower one (EnvelopeError otherwise). The supervisor
        keeps its own copy, so changing the caller's object afterwards changes nothing here."""
        env = Envelope.from_dict(env.to_dict())
        if self.envelope is None:
            if not env.signer:
                raise EnvelopeError("the envelope is not signed")
            new = env
        else:
            new = self.envelope.narrow(env, who or env.signer, env.signed_utc)
        self.envelope = new
        h = new.digest()
        hist = json.loads(self.log.control_attrs["envelopes"])
        hist.append(dict(sha256=h, signer=new.signer, signed_utc=new.signed_utc, parent=new.parent,
                         t=self.clock.now()))
        self.log.control_attrs.update(envelope=new.canonical(), envelope_sha256=h, signer=new.signer,
                                      envelopes=json.dumps(hist))
        self.log.control_record(-1, "envelope", text=f"sha256 {h}, signed by {new.signer}"
                                + (f", narrowing {new.parent[:12]}" if new.parent else ""))
        if self.mode > new.max_mode:
            self.set_mode(new.max_mode, "the narrowed envelope allows no more")

    def set_mode(self, mode: int, why: str = "") -> None:
        """A person turns a mode on or off (one at a time). Turning one off never stops the build."""
        if isinstance(mode, bool) or not isinstance(mode, int) or not 0 <= mode <= MAX_MODE:
            raise EnvelopeError(f"mode {mode!r}: use 0-{MAX_MODE}")
        if mode and self.envelope is None:
            raise EnvelopeError("closed-loop modes need a signed envelope")
        if self.envelope is not None and mode > self.envelope.max_mode:
            raise EnvelopeError(f"mode {mode} > the envelope's {self.envelope.max_mode}")
        self.mode = int(mode)
        self.log.control_attrs["mode"] = str(self.mode)
        self.log.control_record(-1, "mode", value=self.mode, text=why)

    def _ask(self, p: Proposal):
        """Mode 1: a person's answer to one proposal, polling (O2, interlocks, temperatures) while waiting. Returns
        (accepted, text). Only True accepts; no answer within decide_timeout_s, or a stop request, rejects."""
        t_end = self.clock.now() + self.decide_timeout_s
        while True:
            self.poll()
            if self.stop_request:
                return False, "rejected: stop requested"
            ans = self.decide(p)
            if ans is not None:
                break
            if self.clock.now() >= t_end:
                return False, f"rejected: no answer in {self.decide_timeout_s:.0f} s"
            self.clock.sleep(0.5)
        if ans is True:
            return True, "accepted"
        return False, "rejected" if ans is False else f"rejected (the answer {ans!r} is not True)"

    def _recheck(self, k: int, accepted, layer):
        """After a mode-1 hold: a person may have dropped the mode or narrowed the envelope, and a sensor may have
        stopped, while waiting. What was accepted is applied only if it still passes as things are now."""
        if self.mode == 0 or self.envelope is None:
            for p in accepted:
                self.log.control_record(k, "not applied", p.action, p.target, p.value,
                                        "the mode went to 0 during the hold")
            return []
        why = self.envelope.check_proposals(accepted, layer, self.names, self.sensors(), self.p_floor)
        for i, p in enumerate(accepted):
            if why[i]:
                self.log.control_record(k, "refused", p.action, p.target, p.value,
                                        "after the hold: " + "; ".join(why[i]))
        return [p for i, p in enumerate(accepted) if not why[i]]

    def release(self, k: int, layer):
        """The layer's list as it will be released, after the planner's proposals and the envelope check. Returns
        (layer, extras) with extras the accepted dwell and second spread."""
        if self.envelope is None and self.planner is None:
            return layer, dict(dwell_s=0.0, respread=False)
        props = ([Proposal.of(p) for p in self.planner(k, copy_layer(layer), dict(self.snap))]
                 if self.planner is not None else [])           # the planner gets a copy; we keep frozen copies
        self.poll()                                             # anything that happened while the planner ran
        if len(props) > MAX_PROPOSALS:
            n, props = len(props), []
            self.log.control_record(k, "refused", text=f"{n} proposals, more than {MAX_PROPOSALS}: none considered")
            if self.mode >= 2:                                  # as for a refusal: a person gets the chance to stop
                self.sm.go(S.HOLD, f"layer {k}: the planner sent {n} proposals")
                self.log.event("prompt", "CLOSED_LOOP", f"layer {k}: the planner sent {n} proposals, more than "
                               f"{MAX_PROPOSALS}; none is applied, and the layer runs on the recipe in "
                               f"{self.closed_loop_hold_s:.0f} s unless you stop")
                self.operator("CLOSED_LOOP")
                self.wait_until(lambda: self.stop_request is not None, self.closed_loop_hold_s, poll=0.5)
                if self.stop_request:
                    raise Fault(Code.OPERATOR_STOP, f"stop during layer {k}'s closed-loop hold", self.clock.now())
        accepted = []
        mode, env = self.mode, self.envelope                     # as they stood when the proposals were checked
        if props:
            why = (env.check_proposals(props, layer, self.names, self.sensors(), self.p_floor)
                   if env is not None else {i: ["no envelope"] for i in range(len(props))})
            for p in props:
                self.log.control_record(k, "proposal", p.action, p.target, p.value, p.note, kind_=p.kind,
                                        source=p.source)
            refused = [i for i in range(len(props)) if why[i]]
            if mode == 0:
                for p in props:
                    self.log.control_record(k, "not applied", p.action, p.target, p.value, "mode 0 (open-loop)")
            elif refused and mode >= 2:
                for i, p in enumerate(props):
                    self.log.control_record(k, "refused" if why[i] else "not applied", p.action, p.target, p.value,
                                            "; ".join(why[i]) or "another proposal was refused: the recipe runs")
                p = props[refused[0]]
                self.sm.go(S.HOLD, f"layer {k}: a proposal outside the envelope")
                self.log.event("prompt", "CLOSED_LOOP", f"layer {k}: {p.action} on {p.target} refused "
                               f"({'; '.join(why[refused[0]])}); nothing proposed for this layer is applied, and it "
                               f"runs on the recipe in {self.closed_loop_hold_s:.0f} s unless you stop")
                self.operator("CLOSED_LOOP")
                self.wait_until(lambda: self.stop_request is not None, self.closed_loop_hold_s, poll=0.5)
            else:
                held = False
                for i, p in enumerate(props):
                    if why[i]:
                        self.log.control_record(k, "refused", p.action, p.target, p.value, "; ".join(why[i]))
                        continue
                    if mode == 1 and self.mode != mode:         # a person changed the mode during the hold
                        self.log.control_record(k, "not applied", p.action, p.target, p.value,
                                                f"the mode went to {self.mode} during the hold: not asked")
                        continue
                    if mode == 1:
                        if not held:
                            held = True
                            self.sm.go(S.HOLD, f"layer {k}: proposals for a person")
                        ok, text = self._ask(p)
                        self.log.control_record(k, "answer", p.action, p.target, p.value, text)
                        if not ok:
                            continue
                    accepted.append(p)
                if held and accepted:                           # the hold took time: check again, as things are now
                    accepted = self._recheck(k, accepted, layer)
                for p in accepted:
                    self.log.control_record(k, "applied", p.action, p.target, p.value, f"mode {mode}")
            if self.stop_request:
                raise Fault(Code.OPERATOR_STOP, f"stop during layer {k}'s closed-loop hold", self.clock.now())
        new, extras = apply(layer, accepted, self.names) if accepted else (layer, dict(dwell_s=0.0, respread=False))
        if self.envelope is not None:
            bad = self.envelope.check_layer(new, self.names, self.p_floor)
            if bad:
                self.log.control_record(k, "release", text="NOT released: " + "; ".join(bad[:4]))
                raise Fault(Code.ENVELOPE, "; ".join(bad[:4]), self.clock.now())
        self.log.control_record(k, "release", value=len(new), text=f"{len(accepted)} change(s), mode {self.mode}")
        return new, extras

    def build(self, layers: Iterable[int]) -> None:
        """The layer loop. Issue 490: with Config.hold.enabled, a fault in Hold.codes holds the build (_hold) and the
        interrupted layer is redone from its spread after the resume (_resume); any other fault, a third hold on the
        same layer, or one in the hold ends it as before."""
        layers = list(layers)
        self.check_recipe(layers)                          # run() did this before the purge; again if called alone
        self._block_offset()
        self._plan = layers
        first, resume, i = True, False, 0
        self._in_build = True
        try:
            while i < len(layers):
                k = layers[i]
                try:
                    if resume:
                        self._resume(k)
                        resume, first = False, True        # the hopper is at the left park again
                    self._layer(k, first)
                except Fault as f:
                    if self._last_scanned(k, i, len(layers)):
                        self._part_whole(f)
                    if self._last_scanned(k, i, len(layers)) or not self._holdable(f, k):
                        raise
                    if self._scanned(k):                     # only the dwell after k's scan was cut: on with k + 1
                        i += 1
                    self._hold(f, k, layers[i:])
                    resume = True
                    continue
                except Exception as e:                       # noqa: BLE001 (a device's own exception)
                    f = (scanctl.refused(e, f"layer {k}: scan card", None, self.clock.now())
                         if isinstance(e, ScanCardError) else
                         Fault(Code.INTERNAL_ERROR, f"unexpected: {e!r}", self.clock.now()))
                    if self._last_scanned(k, i, len(layers)) or not self._holdable(f, k):
                        raise
                    if self._scanned(k):
                        i += 1
                    self._hold(f, k, layers[i:])
                    resume = True
                    continue
                first = False
                i += 1
                self._save_state("running", layers[i:])
        finally:
            self._in_build = False
        self.sm.go(S.DONE, "all layers scanned")

    def _scanned(self, k: int) -> bool:
        """Layer k's scan has finished (its row is complete): a fault now is in the dwell after it."""
        return self.row is not None and self.row.get("layer") == k and bool(self.row.get("complete"))

    def _last_scanned(self, k: int, i: int, n: int) -> bool:
        """The build's last layer is scanned: a fault in the dwell after it ends the build, with no layer left to hold
        for (HELD only goes on to PURGE). A held build otherwise goes on with k's next layer once k is scanned (issue
        490 review: a fault in the dwell after a scan made the resume scan the whole layer again)."""
        return self._scanned(k) and i + 1 >= n

    def _part_whole(self, f: Fault) -> None:
        """A fault in the dwell after the build's last scan ends the run as a fault, with nothing left to hold for
        (_last_scanned). The log should say that the part is whole, or the person reads a failed build (PR 689: the
        fault campaign on T3, whose layers have a dwell, counted four of these as builds that should have held)."""
        self.log.event("info", "PART_WHOLE", f"every layer was scanned before this fault ({f.code.value}, in the dwell "
                       "after the last one): the part is whole, and no layer is left to redo. Clear the fault, then "
                       "`python -m ftctl vent` for the cool-down and the vent")

    def _block_offset(self) -> None:
        th = self.cfg.thermal
        if th.block_offset_K:
            self.m.block.set_sv(th.setpoint_C + th.block_offset_K)
            self.m.block.run(True)
            self.log.event("heaters", "BLOCK_OFFSET", f"block at {th.setpoint_C + th.block_offset_K:.0f} C during the build")

    def _layer(self, k: int, first: bool) -> None:
        """One layer: preflight, recoat, the checks of the spread, the release, the scan, the dwell."""
        mo = self.cfg.motion
        lm = self.prog.layer_mm
        if self.stop_request == "graceful":
            raise Fault(Code.OPERATOR_STOP, "graceful stop between layers", self.clock.now())
        if self.hold_request and not self.held:          # issue 490: a person's hold, at the layer boundary
            why, self.hold_request = self.hold_request, None
            raise Fault(Code.OPERATOR_HOLD, why, self.clock.now())
        layer = self.prog.layer(k)
        z = self.layer_z(k)
        if z < mo.piston_min_mm:
            raise Fault(Code.STAGE_FAULT, f"layer {k}: piston at {z:.3f} mm is out of travel", self.clock.now())
        p = self._pickup.get(k)
        if p is not None and p["m"] >= p["n"]:          # cut after its last mark: nothing to spread or mark again
            self._pickup.pop(k)
            self.log.event("hold", "PICKUP", f"layer {k}: its list had marked every vector when it was cut, so the "
                           "layer is complete: no spread, nothing marked again", m=p["m"], f=p["f"], n=p["n"])
            self.log.layer(dict(layer=k, z_mm=(k + 1) * lm, t_start=self.clock.now(), t_end=self.clock.now(),
                                complete=1.0, n_vectors=0, redo=1.0))
            return
        row = self.row = dict(layer=k, z_mm=(k + 1) * lm, t_start=self.clock.now(), complete=0.0,
                              n_vectors=len(layer), redo=float(self._holds_on.get(k, 0) > 0))
        row["hold_s"] = self.preflight()
        t_rc = self.clock.now()
        if not first:
            self.sm.go(S.RECOAT_RETURN)
            self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed, watch="return")
            self._rehome_due(k)
        self.sm.go(S.PLATE_STEP, f"z = {z:.3f} mm")
        self.move(self.m.piston, z, mo.piston_step_speed, watch="step")
        self.clock.sleep(mo.settle_s)
        row["vibrator_s"] = self.spread()
        row["t_recoat_end"] = t_still = self.clock.now()
        row["recoat_s"] = row["t_recoat_end"] - t_rc
        self._spread_check(k, self._photo("powder", k))
        layer, extras = self.release(k, layer)
        layer = self._pick_up(k, layer)               # a layer cut short: only what its melting didn't reach
        row["n_vectors"] = len(layer)
        if not len(layer):
            self._pickup.pop(k, None)
            row.update(complete=1.0, t_end=self.clock.now())
            self.log.layer(row)
            self.row = None
            return
        if extras["respread"]:                         # a second spread, accepted for this layer
            self.sm.go(S.RECOAT_RETURN, "second spread (closed loop)")
            self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed)
            row["vibrator_s"] += self.spread("second spread (closed loop)")
            t_still = self.clock.now()
        if extras["dwell_s"] > 0:
            self.sm.go(S.DWELL, f"{extras['dwell_s']:.1f} s extra (closed loop)")
            self.wait_until(lambda: False, extras["dwell_s"], poll=0.5)
        row["dwell_s"] = extras["dwell_s"] + self.dwell("before the scan")
        row["hold_s"] += self.preflight()               # the start gate again: a hold or a dwell can be long
        bad = field_check_layer(self.cfg.scan_field, layer)   # as released: after any closed-loop change
        if bad:
            self.log.control_record(k, "field check", text="NOT loaded: " + bad[0])
            raise Fault(Code.FIELD_LIMIT, bad[0], self.clock.now())
        bad, warn = backref.check_layer(self.cfg.backref, backref.axis_xy(self.cfg.scan), layer)
        for w in warn:
            self.log.event("warning", "BR_RULE", w)
        if bad:
            self.log.control_record(k, "back-reflection rules", text="NOT loaded: " + bad[0])
            raise Fault(Code.BR_RULE, bad[0], self.clock.now())
        if self._low_between() and not self.outputs.get("ARGON"):   # #426: the sheet back before the scan
            self.set_out("ARGON", True)
            self.set_out("ARGON_LOW", False)
            self.wait_until(lambda: False, self.cfg.layer_settle_s, poll=0.1)
        settle = self.cfg.scan_settle_s - (self.clock.now() - t_still)
        if settle > 0:                                # issue 544: the frame's ring from the recoater's stop
            self.wait_until(lambda: False, settle, poll=0.05)
        row["settle_s"] = max(settle, 0.0)
        self.sm.go(S.SCAN)
        self._loaded = (k, layer)
        planned = scanctl.load_list(self, k, layer)
        row["planned_scan_s"] = planned["t_list"]
        row["energy_J"] = planned["energy_J"]
        row["plate_C_scan_start"] = self.snap["plate_C"]
        row["o2_ppm_scan_start"] = self.snap["o2_ppm"]
        # the stages asked about just before the list starts, not up to 0.5 s before (the fault campaign: K8 dropped
        # 0.1 s before a list started). The poll asks about the lid and the chain first, so an E-stop is still a hold
        self._t_flags = -1e9
        self.poll()
        self._rec_arm(k)
        self.scanning = True
        row["t_scan_start"] = self.clock.now()
        scanctl.start_list(self, k)
        self.log.event("list", "START", f"layer {k}", planned_s=planned["t_list"])
        ok = self.wait_until(lambda: not self.m.scan.busy(), planned["t_list"] + 1.0)
        self.scanning = False
        if not ok:
            self.m.scan.stop()
            raise Fault(Code.RTC_ERROR, f"layer {k}: list still busy {planned['t_list'] + 1.0:.2f} s after start",
                        self.clock.now())
        row["t_scan_end"] = self.clock.now()
        row["scan_s"] = row["t_scan_end"] - row["t_scan_start"]
        scanctl.after_list(self, k, row)
        self.log.event("list", "END", f"layer {k}", card_s=self.m.scan.list_time())
        self._rec_stop(k)
        if self._low_between():                       # #426: low flow through the recoat
            self.wait_until(lambda: False, self.cfg.scan_hold_s, poll=0.1)
            self.set_out("ARGON_LOW", True)
            self.set_out("ARGON", False)
        row["plate_C_scan_end"] = self.snap["plate_C"]
        self._photo("scanned", k)
        self.sm.go(S.LOG)
        row["complete"] = 1.0
        self._pickup.pop(k, None)
        row["dwell_s"] += self.dwell("after the scan")
        row["t_end"] = self.clock.now()
        self.log.layer(row)
        self.row = None

    def _note_cut(self, k: int) -> None:
        """Layer k's list was cut short by a fault and the layer will be redone: where its melting stopped
        (ScanCard.cut_point: from the controller's report of the frames it sent, and the beam a timelag behind the
        commands), as a cut of the whole layer, so that the redo marks only what the beam didn't reach (_pick_up)
        and nothing twice. A card that can't tell leaves the layer to be marked whole again, and the log says so."""
        if self._loaded is None or self._loaded[0] != k:
            return
        layer = self._loaded[1]
        prev = self._pickup.get(k)
        try:
            cut = self.m.scan.cut_point()
        except Exception:                                    # noqa: BLE001 (a dead link: not known)
            cut = None
        if cut is not None and layer.src is not None and prev is None:
            cut = None                                        # a remainder whose whole layer isn't known
        if cut is None:
            self._pickup.pop(k, None)
            self.log.event("warning", "PICKUP", f"layer {k}: where its list was cut isn't known, so the layer will be "
                           "marked whole again: what was melted before the cut will be melted twice")
            return
        m, f = whole_cut(layer, *cut)
        n = prev["n"] if prev is not None else len(layer)
        digest = prev["digest"] if prev is not None else layer_digest(layer)
        self._pickup[k] = dict(m=int(m), f=round(float(f), 9), n=int(n), digest=digest)
        self.log.event("hold", "CUT", f"layer {k}: the beam stopped on vector {m} of {n}, {f:.1%} along it",
                       m=int(m), f=float(f), n=int(n))

    def _pick_up(self, k: int, layer):
        """Layer k as released, less what a list that was cut had melted (_note_cut): the vector it stopped on from
        that point, and every vector after it (scanprog.remainder). The layer was spread again first, at the same
        height: the thin film that leaves on the melted part is melted with the next layer. A layer that isn't the one
        that was cut (a change accepted meanwhile) is marked whole, and the log says what is melted twice."""
        p = self._pickup.get(k)
        if p is None:
            return layer
        if len(layer) != p["n"] or layer_digest(layer) != p["digest"]:
            self._pickup.pop(k, None)
            self.log.event("warning", "PICKUP", f"layer {k} as released isn't the layer whose list was cut, so it is "
                           f"marked whole: vectors 0 to {p['m']} were melted before the cut and are melted twice")
            return layer
        rest, dropped = remainder(layer, p["m"], p["f"])
        self.log.event("hold", "PICKUP", f"layer {k} picks up where its list was cut: vector {p['m']} of {p['n']} "
                       f"from {p['f']:.1%} along it, {len(rest)} vectors to mark"
                       + (f"; the last {dropped * 1e3:.0f} um of that vector, under the {FLOOR_MM * 1e3:.0f} um "
                          "floor, is left to the melt pool" if dropped else ""),
                       m=p["m"], f=p["f"], n=p["n"], dropped_mm=round(dropped, 6))
        return rest

    def _low_between(self) -> bool:
        """#426: once-through, low flow whenever the laser is off (Config.argon_low_between_scans)."""
        return self.cfg.argon_low_between_scans and not self.cfg.gas.loop

    def dwell(self, why: str) -> float:
        """Wait until the plate is back under setpoint + dwell_band_K. Checked after each scan and again just before
        the next one (the thermocouple lags, so the reading can still be rising after the scan)."""
        th = self.cfg.thermal
        band = th.setpoint_C + th.dwell_band_K
        t0 = self.clock.now()
        self.poll()
        if self.snap["plate_C"] <= band:
            return 0.0
        self.sm.go(S.DWELL, f"plate {self.snap['plate_C']:.1f} C, {why}")
        save = self.cfg.argon_low_in_dwell and self.outputs.get("ARGON") and not self.cfg.gas.loop
        if save:
            self.set_out("ARGON_LOW", True)
            self.set_out("ARGON", False)
        try:
            if not self.wait_until(lambda: self.snap["plate_C"] <= band, th.dwell_max_s, poll=0.5):
                raise Fault(Code.DWELL_TIMEOUT, f"plate {self.snap['plate_C']:.1f} C after {th.dwell_max_s:.0f} s",
                            self.clock.now())
        finally:
            if save:
                self.set_out("ARGON", True)
                self.set_out("ARGON_LOW", False)
        if save and why == "before the scan":
            self.wait_until(lambda: False, self.cfg.flow_settle_s, poll=0.5)
        return self.clock.now() - t0

    def _photo(self, tag, k):
        if self.m.camera is None:
            return None
        self.set_out("LEDS", True)
        try:
            return self.m.camera.capture(tag, k)
        finally:
            self.set_out("LEDS", False)

    # ------------------------------------------------------------------ issue 490: the spread check and the recorder
    def _spread_check(self, k: int, shot) -> None:
        """The frame of the fresh spread (spread.py): bumps hold or end the build at once (SPREAD_CHECK: the blade
        would hit them again); bare patches get SpreadCheck.respreads more strokes (the plate not stepped), then
        SPREAD_CHECK."""
        sc, mo = self.cfg.spread, self.cfg.motion
        area = self.cfg.scan_field.area
        n = 0
        while sc.enabled and area is not None and isinstance(shot, dict) and shot.get("image") is not None:
            try:
                res = spread_mod.check(shot["image"], sc, area, skip=self._melted_mask(k, shot["image"]))
            except ValueError as e:                     # a frame that doesn't fit the bed: the camera isn't set up
                self._warn("SPREAD_FRAME", f"layer {k}: {e}")
                return
            if self.row is not None:
                self.row["spread_bump_mm2"] = res["bump_mm2"]
                self.row["spread_bare_mm2"] = res["bare_mm2"]
                self.row["respreads"] = float(n)
            self.log.event("spread", "OK" if res["ok"] else "+".join(res["fails"]).upper(),
                           f"layer {k}: bumps {res['bump_mm2']:.2f} mm2, bare {res['bare_mm2']:.2f} mm2",
                           path=shot.get("path"), respread=n)
            if res["ok"]:
                return
            now = self.clock.now()
            if "bumps" in res["fails"]:
                raise Fault(Code.SPREAD_CHECK, f"layer {k}: {res['bump_mm2']:.2f} mm2 of bumps on the fresh layer (over "
                                               f"{sc.bump_max_mm2:g} mm2): a curled edge, a part standing proud or "
                                               "spatter. Look at the frame before the blade runs again", now,
                            dict(res, path=shot.get("path")))
            if n >= sc.respreads:
                raise Fault(Code.SPREAD_CHECK, f"layer {k}: {res['bare_mm2']:.2f} mm2 bare (over {sc.bare_max_mm2:g} "
                                               f"mm2) after {n} re-spread(s): the hopper running low, a short dose or "
                                               "a nicked blade", now, dict(res, path=shot.get("path")))
            n += 1
            self.sm.go(S.RECOAT_RETURN, f"re-spread {n}: {res['bare_mm2']:.2f} mm2 bare")
            self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed, watch="return")
            if self.row is not None:
                self.row["vibrator_s"] = self.row.get("vibrator_s", 0.0) + self.spread(f"re-spread {n}: bare patches")
            else:
                self.spread(f"re-spread {n}: bare patches")
            shot = self._photo("powder", k)

    def _melted_mask(self, k: int, image):
        """For a layer picked up after its list was cut (_pickup): the frame's pixels within SpreadCheck.melted_mm of
        what was melted before the cut, which the spread check leaves out (spread.check's note: spread again at the
        same height, that part stays bare, and it isn't a short dose). None for any other layer."""
        p = self._pickup.get(k)
        sc = self.cfg.spread
        if p is None or p["m"] <= 0 and p["f"] <= 0.0:
            return None
        layer = self.prog.layer(k)
        if len(layer) != p["n"]:
            return None
        m = min(int(p["m"]), len(layer))
        segs = np.array(layer.segs[:m + 1], float) if m < len(layer) else np.array(layer.segs, float)
        if m < len(layer):
            segs[m, 2:] = segs[m, :2] + p["f"] * (segs[m, 2:] - segs[m, :2])
        shape = np.asarray(image).shape[:2]
        return spread_mod.segs_mask(shape, sc.px_mm, self.cfg.scan_field.area, segs, sc.melted_mm, sc.center_px)

    def _rec_arm(self, k: int) -> None:
        rec = self.m.recorder
        if rec is None or not self._rec_ok:
            return
        try:
            rec.arm(k, self.clock.now())
            self._rec_armed = True
        except Exception as e:                                    # noqa: BLE001 (a monitor, not a safeguard)
            self._warn("RECORDER", f"layer {k}: the PicoScope didn't arm ({e!r})")
            return
        if self.cfg.recorder.pre_s > 0:
            self.wait_until(lambda: False, self.cfg.recorder.pre_s, poll=self.cfg.recorder.pre_s)

    def _rec_stop(self, k: int) -> None:
        rec = self.m.recorder
        if rec is None or not self._rec_armed:
            return
        if self.cfg.recorder.post_s > 0:
            self.wait_until(lambda: False, self.cfg.recorder.post_s, poll=self.cfg.recorder.post_s)
        self._rec_armed = False
        try:
            r = rec.stop(k, self.clock.now())
        except Exception as e:                                    # noqa: BLE001
            self._warn("RECORDER", f"layer {k}: the PicoScope didn't stop cleanly ({e!r})")
            return
        if r and self.row is not None:
            self.row["scope_samples"] = float(r.get("samples", 0))

    def _rec_abort(self, k: int) -> None:
        """A hold or a safe stop: stop the PicoScope's stream now, without _rec_stop's post_s wait (issue 490 review:
        that wait polls, the poll raised the same fault again, and the stream was left running through the hold)."""
        rec = self.m.recorder
        if rec is None or not self._rec_armed:
            return
        self._rec_armed = False
        try:
            rec.stop(k, self.clock.now())
        except Exception as e:                                    # noqa: BLE001
            self._warn("RECORDER", f"layer {k}: the PicoScope didn't stop cleanly ({e!r})")

    # ------------------------------------------------------------------ issue 490: hold and resume
    def request_hold(self, why: str = "a person asked for a hold") -> None:
        """Hold the build between layers (OPERATOR_HOLD, raised as the next layer starts, so a scan under way
        finishes), as a fault in Hold.codes would. Ignored (with a warning) when Config.hold is off: use
        request_stop."""
        if not self.cfg.hold.enabled:
            self.log.event("warning", "HOLD_OFF", "a hold was asked for, but Config.hold.enabled is False")
            return
        self.hold_request = why

    def request_resume(self) -> None:
        self.resume_request = True

    def _read_stop_file(self) -> None:
        """`python -m ftctl stop` while the build runs outside a hold (_take_request reads the file in one). 'stop'
        ends the build between layers; before the first layer there is no layer under way to finish, so it stops it
        now, as 'abort' always does. A 'resume' is left for the hold it is meant for."""
        try:
            text = self.request_path.read_text().strip().lower()
        except OSError:
            return
        if text not in ("stop", "abort"):
            return
        try:
            self.request_path.unlink()
        except OSError:
            pass
        graceful = text == "stop" and self.sm.state not in (S.IDLE, S.PURGE, S.HEAT, S.HOME, S.READY)
        self.log.event("info", "STOP_REQUEST", f"'{text}' in the request file (python -m ftctl stop): "
                       + ("the build ends after this layer" if graceful else "the build stops now"))
        self.request_stop(graceful=graceful)

    def _take_request(self) -> Optional[str]:
        """A person's answer in a hold: request_resume()/request_stop(), or the request file written by `python -m
        ftctl resume` ('resume' or 'stop')."""
        if self.resume_request:
            self.resume_request = False
            return "resume"
        if self.stop_request:
            return "stop"
        try:
            text = self.request_path.read_text().strip().lower()
        except OSError:
            return None
        try:
            self.request_path.unlink()
        except OSError:
            pass
        return "stop" if text == "abort" else text if text in ("resume", "stop") else None

    def _holdable(self, f: Fault, k: int) -> bool:
        h = self.cfg.hold
        if not h.enabled or f.code.value not in h.codes:
            return False
        if self._holds_on.get(k, 0) >= h.max_per_layer:
            self.log.event("warning", "HOLD_LIMIT", f"layer {k} has been held {self._holds_on[k]} time(s): "
                                                    f"{f.code.value} ends the build")
            f.data["hold_limit"] = k            # the state file marks it: `resume` takes it up only once inspected
            return False
        return True

    def _hold(self, f: Fault, k: int, remaining) -> None:
        """Hold: the beam off and the list stopped, the stages and the vibrator stopped, the PicoScope stopped, the argon
        at the idle flow (the loop at rest), the heaters on while O2 < Hold.heat_max_ppm; then wait for a person.

        Decision 20 (c): the lid open, the E-stop pressed or K1 off with heat commanded switch the heaters off for the
        rest of the hold, until the resume's SAFETY RESET (_held_lid_estop), and a hold one of them began starts that
        way, HEAT_EN never written on (c38-fable-check §4). So does one the Pi's link began, and the Pi lost in a hold:
        the lid and the E-stop can't be seen without it. A lid left open past Hold.lid_gas_s shuts the argon and the
        trace sample (_hold_gas).

        Returns once a resume has been asked for (`python -m ftctl resume`, or request_resume()) and finished by hand at
        the machine: the key turned off, so SAFETY_OK and LASER_PS_ACTIVE both read low, then the chain closed again
        with SAFETY RESET (_gate_step). Only then does anything move, heat up or emit again; arm() then asks for LASER
        START. Raises (ending the build) on a stop, a fault in the hold, Hold.timeout_s, the UPS's shutdown_after_s on
        battery, or an EMOFF the laser didn't take. remaining starts at the layer to do next: k itself, or the one
        after it when k's scan had finished and only the dwell after it was cut short (build())."""
        h, g, ups = self.cfg.hold, self.cfg.gas, self.cfg.ups
        t0 = self.clock.now()
        f.t = f.t or t0
        nxt = int(remaining[0]) if len(remaining) else None
        self._holds_on[k] = self._holds_on.get(k, 0) + 1
        self.fault = None
        self._chain_watch = False
        self.log.event("fault", f.code.value, f.message, held=True, layer=k, **f.data)
        self.scanning = False
        self.resume_request = False
        self._read_stop_file()                     # a stop written just before the hold still stops the build
        self._clear_request_file()                 # a request written before this hold is stale (issue 490 review)
        emoff = {}

        def emission_off():
            try:
                self.m.laser.emission(False)
            except Exception as e:                               # noqa: BLE001
                emoff["error"] = e
                raise

        steps = [("scan.stop", self.m.scan.stop), ("laser.emission(False)", emission_off),
                 ("piston.stop", self.m.piston.stop), ("recoater.stop", self.m.recoater.stop),
                 ("vibrator off", lambda: self.set_out("VIBRATOR", False)), ("recorder.stop", lambda: self._rec_abort(k))]
        if g.loop:
            steps.append(("the loop at rest", self._loop_rest))
        else:
            steps += [("argon low on", lambda: self.set_out("ARGON_LOW", True)),
                      ("argon off", lambda: self.set_out("ARGON", False))]
        for name, fn in steps:
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "HOLD_STEP", f"{name}: {e}")
        self.armed = False
        if self.row is not None:
            if nxt == k and self.row.get("layer") == k and "t_scan_start" in self.row:
                self._note_cut(k)                    # the list was stopped above: where its melting got to
            self.row.update(t_end=self.clock.now(), held=1.0)
            self.log.layer(self.row)
            self.row = None
        if "error" in emoff:
            # never hold for hours with emission perhaps still on: end the build (safe_stop sends EMOFF again)
            raise Fault(Code.LASER_FAULT, f"the EMOFF of a hold on layer {k} didn't reach the laser "
                                          f"({emoff['error']!r}), so the build ends instead ({f.code.value}: "
                                          f"{f.message})", self.clock.now())
        self.held = True
        self._hold_cold = self._hold_lid = False
        self._lid_open_s, self._lid_seen_t = 0.0, None
        names = f.data.get("open") or []
        if f.data.get("cold") or "the lid is open" in names or "the E-stop is pressed" in names:
            self._go_cold(f"{f.code.value} (the lid, the E-stop or K1) began the hold")
        elif f.code == Code.IO_LINK_LOST:
            self._go_cold("the Pi isn't answering, so the lid and the E-stop can't be seen")
        if self.sm.state != S.HELD:
            self.sm.go(S.HELD, f"{f.code.value} on layer {k}")
        rec = dict(layer=k, code=f.code.value, message=f.message, t_start=round(t0, 3), next_layer=nxt)
        self.holds.append(rec)
        self._save_state("held", remaining, fault=f)
        then = (("the layer is spread again and picked up where its list was cut" if k in self._pickup else
                 "the layer is redone from its spread") if nxt == k else
                f"layer {k} was scanned, so the build goes on with layer {nxt}")
        self.log.event("prompt", "HOLD", f"build held on layer {k}: {f.message}. Clear the cause, look at the last "
                       "frame, then resume (python -m ftctl resume; then, at the machine, the key off and on and SAFETY "
                       f"RESET) or stop; {then}. The hold ends the build after {h.timeout_s / 3600:.1f} h")
        self.operator("hold")
        lost_since = None
        gate = None
        try:
            while True:
                now = self.clock.now()
                try:
                    self.poll()
                    if lost_since is not None:
                        lost_since = None
                        self._reassert_outputs()
                        self.log.event("info", "IO_LINK_BACK", "the Pi answers again: outputs written again")
                    self._hold_heaters()
                except Fault as e2:
                    if e2.code != Code.IO_LINK_LOST:
                        raise
                    if lost_since is None:          # the lid and the E-stop can't be seen: heaters off at its start
                        lost_since = now
                        self._go_cold("the Pi isn't answering, so the lid and the E-stop can't be seen")
                        if self._lid_seen_t is None:
                            # a lid found open when the Pi is back counts as open all along (_hold_gas): the node
                            # may have shut the gas meanwhile (pinode WATCHDOG_GAS), and the idle flow mustn't come
                            # back on for another Hold.lid_gas_s into an open box
                            self._lid_seen_t = now
                    if now - lost_since > h.link_wait_s:
                        raise
                self._run_due()
                if lost_since is not None:
                    # the Pi isn't answering: a stop is taken, a resume waits for the link (issue 490 review: one
                    # taken with the link down failed in its first output write and ended the build)
                    if self.stop_request:
                        raise Fault(Code.OPERATOR_STOP, f"stopped in the hold on layer {k}", now)
                    if gate is not None:
                        self.log.event("warning", "RESUME_GATE", "the Pi stopped answering during the resume: once "
                                                                 "it is back, ask for the resume again")
                        gate = None
                else:
                    req = self._take_request()
                    if req == "stop":
                        raise Fault(Code.OPERATOR_STOP, f"stopped in the hold on layer {k}", now)
                    if req == "resume" and gate is None:
                        gate = self._gate_start(k)
                    if gate is not None:
                        if self._gate_step(gate):
                            break
                        if now - gate["t"] > h.gate_timeout_s:
                            self.log.event("warning", "RESUME_GATE", f"the resume wasn't finished at the machine in "
                                                                     f"{h.gate_timeout_s:.0f} s (the key off and on, "
                                                                     "then SAFETY RESET): still held; ask again")
                            gate = None
                if (ups.fitted and self._battery_since is not None
                        and now - self._battery_since >= ups.shutdown_after_s):
                    raise Fault(Code.POWER_LOST, f"on battery for {now - self._battery_since:.0f} s: the build ends "
                                                 "so the computer can shut down cleanly; resume from the state file",
                                now)
                if ups.fitted and self._battery_since is not None and self.snap.get("LOW_BATTERY"):
                    raise Fault(Code.POWER_LOST, f"the UPS's battery is low after {now - self._battery_since:.0f} s "
                                                 "on it: the build ends so the computer can shut down cleanly; resume "
                                                 "from the state file", now)
                if now - t0 >= h.timeout_s:
                    raise Fault(Code.HOLD_TIMEOUT, f"held {now - t0:.0f} s on layer {k} ({f.code.value}): past "
                                                   f"{h.timeout_s / 3600:.1f} h the part's properties may change "
                                                   "(Moser et al. 2024)", now)
                self.clock.sleep(h.poll_s)
        finally:
            rec["t_end"] = round(self.clock.now(), 3)
            rec["s"] = round(rec["t_end"] - t0, 3)
        self.held = False
        self._hold_cold = self._hold_lid = False        # the chain closed by hand: SAFETY RESET (_gate_step)
        self._chain_watch = True
        self._clear_request_file()
        self._save_state("resuming", remaining, fault=f)
        self.log.event("hold", "RESUME", f"layer {k}: resumed after {rec['s']:.0f} s, the chain closed by hand")

    def _clear_request_file(self) -> None:
        try:
            self.request_path.unlink()
        except OSError:
            pass

    def _gate_start(self, k: int) -> dict:
        """A resume asked for: the person at the machine turns the key off and on (unless the chain is open already, as
        after the lid or the E-stop), then presses SAFETY RESET (_gate_step)."""
        return dict(t=self.clock.now(), k=k, off=False, asked=False)

    def _gate_step(self, gate: dict) -> bool:
        """The resume's gate, on the last poll (issue 490 review): True once SAFETY_OK and LASER_PS_ACTIVE have both read
        low (the key off, or the chain already open) and SAFETY_OK has then read high again (SAFETY RESET with the
        lid, the beam tube, the E-stop and the key all closed). With the chilled-water loop, K6 is in the chain, so the
        loop's pump runs first (its START, after a power cut). A remote resume alone moves nothing."""
        s = self.snap
        if not gate["off"]:
            if s.get("SAFETY_OK") or s.get("LASER_PS_ACTIVE"):
                if not gate["asked"]:
                    gate["asked"] = True
                    self.log.event("prompt", "RESUME_KEY_OFF", f"resume of layer {gate['k']}: at the machine, turn the "
                                                               "key off (the chain and the laser's supply drop) and on "
                                                               "again")
                    self.operator("resume_key_off")
                return False
            gate["off"] = True
        co = self.cfg.cooling
        if co.water_loop and self.cfg.contacts.monitored and s.get("DI_OK", True):
            if not s.get("PUMP_ON"):
                if not gate.get("pump"):
                    gate["pump"] = True
                    self.log.event("prompt", "pump_start", "Start the chilled-water loop: press the pump's START (look "
                                                           "in the drip tray first if it dropped)")
                    self.operator("pump_start")
                return False
            if not s.get("WATER_OK") and self.clock.now() - gate.setdefault("t_pump", self.clock.now()) < 30.0:
                return False                         # the flow switches, as in arm()
        if self._stages_lost and not self._stages_powered():
            # PR 675 §3.10: K8 latches out after the E-stop; STAGES ON (with the E-stop turned out) brings it back
            if not gate.get("stages"):
                gate["stages"] = True
                self.log.event("prompt", "STAGES_ON", "the stages' power is off (K8 dropped with the E-stop): turn the "
                                                      "E-stop out and press STAGES ON. Both stages are homed again "
                                                      "before anything moves")
                self.operator("stages_on")
            return False
        if not gate.get("reset"):
            gate["reset"] = True
            names = contacts_mod.open_contacts(s, self.cfg)
            self.log.event("prompt", "RESUME_RESET", ("Open: " + "; ".join(names) + ". " if names else "")
                           + "Close the lid and the beam tube, turn the key on, press SAFETY RESET")
            self.operator("safety_reset")
            return False
        return bool(s.get("SAFETY_OK"))

    def _await_gate(self, k: int) -> None:
        """A build taken up from its state file (run(resume_layer=k)): the same gate, before anything moves or heats."""
        h = self.cfg.hold
        gate = self._gate_start(k)
        self._gating = True
        try:
            while True:
                self.poll()
                if self._gate_step(gate):
                    break
                if self.clock.now() - gate["t"] > h.gate_timeout_s:
                    raise Fault(Code.INTERLOCK_OPEN, f"the take-up of layer {k} wasn't finished at the machine in "
                                                     f"{h.gate_timeout_s:.0f} s (the key off and on, then SAFETY "
                                                     "RESET)", self.clock.now())
                self.clock.sleep(h.poll_s)
        finally:
            self._gating = False
        self._chain_watch = True
        self.log.event("hold", "RESUME", f"layer {k}: the chain closed by hand at the machine")

    def _hold_heaters(self) -> None:
        """In a hold: the heaters on only while the box's O2 is under Hold.heat_max_ppm (_hold_o2_ppm), and never after
        the lid, the E-stop, K1 or a lost Pi until the resume's SAFETY RESET (decision 20 (c): _hold_cold)."""
        if self._hold_cold:
            return
        ppm = self._hold_o2_ppm()
        lim = self.cfg.hold.heat_max_ppm
        if self.heating and ppm > lim:
            self.heaters(False)
            self.log.event("hold", "HEAT_OFF", f"O2 {ppm:.0f} ppm in the hold: heaters off")
        elif not self.heating and ppm < 0.8 * lim:
            self.heaters(True)
            self._block_offset()
            self.log.event("hold", "HEAT_ON", f"O2 {ppm:.0f} ppm in the hold: heaters on")

    def _hold_o2_ppm(self) -> float:
        """The box's O2 in a hold, in ppm: the percent sensor's; without it (Gas.pct_fitted False: decision 5 is open)
        the trace cell's while it samples, has settled and reads under the top of its range. Otherwise unknown (inf),
        and the heaters stay off. (PR 510's hold read the percent sensor alone: on --no-pct its open channel, NaN,
        kept the heaters off in every hold.)"""
        g = self.cfg.gas
        if g.pct_fitted:
            o2 = self.snap.get("o2_pct", float("nan"))
            return o2 * 1e4 if o2 is not None and math.isfinite(o2) else float("inf")
        ppm = self.snap.get("o2_ppm", float("nan"))
        if (not self.outputs.get("TRACE_SAMPLE") or self._trace_t is None
                or self.clock.now() - self._trace_t < g.trace_settle_s
                or ppm is None or not math.isfinite(ppm) or ppm >= 0.99 * g.analyzer_range_ppm):
            return float("inf")
        return ppm

    def _reassert_outputs(self) -> None:
        """The Pi is back after a link loss in a hold: write each output as last set. The vibrator only ever goes off
        here: its stroke ended with the hold, whatever the record says (issue 490 review)."""
        self.outputs["VIBRATOR"] = False
        for name, on in list(self.outputs.items()):
            try:
                self.m.io.set(name, on)
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "REASSERT", f"{name}: {e}")

    def _resume(self, k: int) -> None:
        """After a hold whose resume was finished by hand (_hold): purge back under o2_start_ppm, heat, home both stages
        hot, the piston to layer k's height, LASER START by hand (arm: the key's turn dropped the laser's supply),
        READY; then the layer from its spread. The chain is watched until the laser is armed (_chain_watch). The
        purge's flow replaces the hold's idle flow in startup(), after the state has left HELD. Without the percent
        sensor, a trace cell the hold shut means a vent first (_air_first)."""
        saved = dict(self.times)
        t0 = self.clock.now()
        self.log.event("hold", "RESUMING", f"layer {k}: purge, heat, home hot, LASER START by hand, then the layer")
        self.startup(resume_layer=k)
        self._block_offset()
        self.times = saved
        self.holds[-1]["resume_s"] = round(self.clock.now() - t0, 3)

    def _save_state(self, status: str, remaining, fault: Optional[Fault] = None) -> None:
        """<name>-state.json: where the build is, so `python -m ftctl resume` can go on from it (issue 490)."""
        if not self.cfg.hold.state_file:
            return
        rem = [int(x) for x in remaining]
        n_done = sum(1 for r in self.log.layers if r.get("complete"))
        if self.row is not None and self.row.get("complete") and not any(r is self.row for r in self.log.layers):
            n_done += 1                 # scanned, and its row not yet logged (a fault in the dwell after it)
        d = dict(status=status, program=self.prog.source, layer_mm=self.prog.layer_mm, layers=rem,
                 next_layer=rem[0] if rem else None, layers_done=n_done,
                 holds=self.holds, t=round(self.clock.now(), 3),
                 utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                 log_dir=str(self.log.dir), name=self.log.name,
                 pickup=self._pickup.get(rem[0]) if rem else None,
                 fault=None if fault is None else dict(code=fault.code.value, message=fault.message,
                                                       **_take_up_rule(fault)))
        try:
            write_durably(self.state_path, json.dumps(d, indent=1, default=str))
        except OSError as e:
            self._warn("STATE_FILE", f"the state file wasn't written: {e}")

    # ------------------------------------------------------------------ end of a build
    def finish(self) -> None:
        g, th = self.cfg.gas, self.cfg.thermal
        self.m.laser.emission(False)
        self.armed = False
        scanctl.stand_down(self)        # disarmed before the vent shuts the sample valve: no fault left for the next run
        self.log.event("armed", "EMOFF", "build done")
        if not self.cfg.vent_after_build:
            if g.loop:                  # #426: nobody watches the loop from here: the blower off, the box on the bleed
                self._loop_rest()
            self.sm.go(S.STOPPED, "no vent requested")
            return
        t0 = self.clock.now()
        self._hold_lid = False          # the lid-open argon rule (_hold_gas), counted afresh in the cool-down
        self._lid_open_s, self._lid_seen_t = 0.0, None
        self.sm.go(S.COOLDOWN, f"heaters off, argon at the idle flow until the plate < {th.open_plate_C:.0f} C")
        self.heaters(False)
        if g.loop:                      # #426: the blower runs on, since it drives the trace sample through the cell,
            self.set_out("ARGON_LOW", True)     # and the make-up with it: the bleed, and the boost as O2 needs it
        else:
            self.set_out("ARGON_LOW", True)
            self.set_out("ARGON", False)
        if not self.wait_until(lambda: max(self.snap["plate_C"], self.snap["block_C"]) < th.open_plate_C, 4 * 3600.0,
                               poll=2.0):
            raise Fault(Code.PLATE_OVERTEMP, "plate still hot after 4 h of cooling", self.clock.now())
        self.times["cooldown_s"] = self.clock.now() - t0
        t1 = self.clock.now()
        self._hold_lid = False          # the vent shuts both argon valves and the trace sample itself
        self.sm.go(S.VENT, "argon off, trace cell isolated, air in slowly through the inlet filter")
        if g.loop:                      # #426: the blower off first, so the vent's damp air isn't pumped through the
            self.blower(False)          # dryer and the HEPA
        self.set_out("TRACE_SAMPLE", False)
        self.set_out("ARGON", False)
        self.set_out("ARGON_LOW", False)
        self._makeup = False            # after the argon's writes: if one fails, safe_stop shuts the boost
        self.set_out("VENT", True)
        if g.pct_fitted:
            if not self.wait_until(lambda: self.snap["o2_pct"] * 1e4 >= g.open_o2_ppm, 3 * 3600.0, poll=2.0):
                raise Fault(Code.O2_TIMEOUT, "vent did not reach 19.5 % O2 in 3 h", self.clock.now())
            why = f"O2 {self.snap['o2_pct']:.1f} %"
        else:       # issue 544: no percent sensor (G6 later): budget-35k's timed air purge, the trace cell isolated
            vent_s = g.timed_vent_s()
            self.log.event("info", "TIMED_VENT", f"no percent sensor: venting {vent_s / 60:.0f} min, {g.vent_margin:g} x "
                                                 f"the slow-mixing time to {g.open_o2_ppm / 1e4:.1f} % at "
                                                 f"{g.vent_flow_Lpm:g} L/min")
            self.wait_until(lambda: False, vent_s, poll=2.0)     # the faults are still checked while it runs
            why = f"timed vent, {vent_s / 60:.0f} min (no percent sensor)"
        self.times["vent_s"] = self.clock.now() - t1
        self.sm.go(S.SAFE_TO_OPEN, f"{why}, plate {self.snap['plate_C']:.0f} C")
        self.set_out("BEACON", True)
        self.sm.go(S.STOPPED)

    # ------------------------------------------------------------------ faults
    def safe_stop(self, fault: Fault) -> None:
        self.fault = fault
        self.log.event("fault", fault.code.value, fault.message, **fault.data)
        self.scanning = False
        steps = [("scan.stop", lambda: scanctl.stop_list(self)),
                 ("laser.emission(False)", lambda: self.m.laser.emission(False)),
                 ("piston.stop", self.m.piston.stop), ("recoater.stop", self.m.recoater.stop),
                 ("vibrator off", lambda: self.set_out("VIBRATOR", False))]
        if self.cfg.gas.loop:
            # #426: the blower off. After the purge, the boost shut and the bleed on: the box at rest under argon.
            # Before the purge and in the vent, the valves stay as they are, as once-through leaves them.
            makeup = self._makeup
            steps += [("blower off", lambda: self.blower(False)),
                      ("make-up off", lambda: setattr(self, "_makeup", False))]
            if makeup and fault.code != Code.ROOM_O2_LOW:
                steps += [("boost off", lambda: self.set_out("ARGON", False)),
                          ("bleed on", lambda: self.set_out("ARGON_LOW", True))]
        # the heaters off on a lost link too: HEAT_EN's write may fail (the Pi's watchdog drops it), but the two
        # controllers are on the PC's own port and stop their loops
        steps.append(("heaters off", lambda: self.heaters(False)))
        if fault.code == Code.ROOM_O2_LOW:
            steps += [("argon off", lambda: self.set_out("ARGON", False)),
                      ("argon low off", lambda: self.set_out("ARGON_LOW", False))]
        if self._rec_armed:            # at once: _rec_stop's post_s wait polls, and the poll would raise again
            steps.insert(5, ("recorder.stop", lambda: self._rec_abort(-1 if self.row is None else self.row["layer"])))
        for name, fn in steps:
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "SAFE_STOP_STEP", f"{name}: {e}")
        self.armed = False
        self.held = False
        self._hold_cold = self._hold_lid = False
        self._chain_watch = False
        if self._plan is not None and self.sm.state not in (S.DONE, S.COOLDOWN, S.VENT, S.SAFE_TO_OPEN):
            # issue 490: mid-build, so the state file says which layer to redo (python -m ftctl resume). A layer
            # whose scan finished counts as done: only the dwell after it was cut (issue 490 review)
            k = self.row["layer"] if self.row is not None else None
            done = {int(r["layer"]) for r in self.log.layers if r.get("complete")}
            if k is not None and self.row.get("complete"):
                done.add(int(k))
                k = None
            rem = [x for x in self._plan if x not in done] if k is None else self._plan[self._plan.index(k):]
            self._save_state("ended", rem, fault=fault)
        else:
            rem = None
        if self.row is not None:
            scanctl.cut_report(self, self.row)             # how far a list that was cut got, by the controller's report
            k = self.row.get("layer")
            if rem and k == rem[0] and "t_scan_start" in self.row and not self.row.get("complete"):
                self._note_cut(int(k))                     # where the take-up picks the layer up: in the state file
                self._save_state("ended", rem, fault=fault)
            self.row["t_end"] = self.clock.now()
            self.log.layer(self.row)
            self.row = None
        # The scan controller disarmed, after every step above: on a dead link each request to it waits out its
        # retries, and the stages, the heaters and the argon should not wait for that. scan.stop has ended the list
        # and the gate (if its one try got no answer, stand_down() sends STOP again first); disarming only keeps a
        # fault from latching for the next run.
        scanctl.stand_down(self)
        if self.sm.state not in (S.SAFE_STOP, S.STOPPED):
            self.sm.go(S.SAFE_STOP, fault.code.value)
        if self.sm.state != S.STOPPED:
            self.sm.go(S.STOPPED, "safe")

    def request_stop(self, graceful: bool = True) -> None:
        self.stop_request = "graceful" if graceful else "abort"

    def check_recipe(self, layers) -> None:
        """The recipe itself, every layer to be built, against the state's scan field and then the signed envelope:
        run() does it before the purge, so a recipe outside either stops the build before anything moves or heats."""
        fkey = (self.cfg.scan_field, tuple(layers))
        if self._field_checked != fkey:
            bad = field_check_program(self.cfg.scan_field, self.prog, fkey[1])
            self.log.event("recipe", "FIELD", "; ".join(bad[:4]) if bad else
                           f"every vector inside {self.cfg.scan_field.describe()}")
            if bad:
                raise Fault(Code.FIELD_LIMIT, f"{len(bad)} layer(s) of the recipe outside the scan field: "
                            + "; ".join(bad[:4]), self.clock.now())
            self._field_checked = fkey
        bkey = (repr(self.cfg.backref), backref.axis_xy(self.cfg.scan), tuple(layers))
        if self._br_checked != bkey and self._br_turned is not None:
            self.log.event("recipe", "BR_RULE", f"hatch turned toward the lens axis: {self._br_turned} vector(s) "
                           f"reversed or split (direction 'inward'; the melted area is unchanged)")
        if self._br_checked != bkey:
            bad, warn = backref.check_program(self.cfg.backref, bkey[1], self.prog, bkey[2])
            self.log.event("recipe", "BR_RULE", "; ".join((bad + warn)[:4]) if bad or warn else
                           f"every vector passes the back-reflection rules ({self.cfg.backref.r_min_mm:g} mm keep-out, "
                           f"no parked beam, direction {self.cfg.backref.direction})")
            if bad:
                raise Fault(Code.BR_RULE, f"{len(bad)} back-reflection rule(s) broken by the recipe: "
                            + "; ".join(bad[:4]), self.clock.now())
            self._br_checked = bkey
        if self._rules_checked != tuple(layers):               # the scan controller's own list rules, if it has any
            scanctl.check_program(self, layers)
            self._rules_checked = tuple(layers)
        mod = self.module()
        mkey = (mod, self.cfg.motion.piston_build_start_mm, self.cfg.motion.piston_min_mm, tuple(layers))
        if mod is not None and layers and self._module_checked != mkey:
            mo, n = self.cfg.motion, max(layers) + 1
            room = min(mod.build_mm, mo.piston_build_start_mm - mo.piston_min_mm)
            if n * self.prog.layer_mm > room + 1e-9:
                raise Fault(Code.MODULE_MISMATCH, f"the recipe is {n * self.prog.layer_mm:.2f} mm tall ({n} layers); "
                            f"the {mod.name} builds at most {room:.1f} mm", self.clock.now())
            th = self.cfg.thermal
            well = th.setpoint_C + max(0.0, th.block_offset_K)
            if well > mod.max_setpoint_C + 1e-9:
                raise Fault(Code.MODULE_MISMATCH, f"the recipe runs the {mod.name}'s well at {well:.0f} C; its FKM "
                            f"seals (port plate T, the gland cap) allow {mod.max_setpoint_C:.0f} C", self.clock.now())
            pp = powder_plan(mod, len(layers), self.prog.layer_mm)
            self.log.event("recipe", "POWDER", f"{pp['dosed_g']:.0f} g dosed over {len(layers)} layers "
                           f"({pp['lots']:.2f} of a 0.5 kg lot); the hopper holds {mod.hopper_g:.0f} g" +
                           ("" if pp["hopper_dry_after_layer"] is None else
                            f": it runs dry after layer {pp['hopper_dry_after_layer']}, so plan "
                            f"{pp['refills']} refill pause(s) in a grip, not the gauge"))
            self._module_checked = mkey
        if self.envelope is None:
            return
        key = (self.envelope.digest(), tuple(layers))
        if self._recipe_checked == key:
            return
        bad = self.envelope.check_program(self.prog, layers, self.p_floor)
        self.log.control_record(-1, "recipe check", value=len(key[1]),
                                text="; ".join(bad[:4]) if bad else "the recipe is inside the envelope")
        if bad:
            raise Fault(Code.ENVELOPE, "the recipe is outside the signed envelope: " + "; ".join(bad[:4]),
                        self.clock.now())
        self._recipe_checked = key

    # ------------------------------------------------------------------ the whole run
    def run(self, layers: Optional[Iterable[int]] = None, startup: bool = True, finish: bool = True,
            resume_layer: Optional[int] = None, pickup: Optional[dict] = None) -> dict:
        """resume_layer (issue 490): a build taken up again from its state file, layers being what was left; the piston
        goes to that layer's height after homing instead of the build start. With the state file on, the run holds an
        OS lock on <name>.lock (runlock.py), so `ftctl resume` can tell this run from a state file a crash or a power
        cut left behind; a second run of the same build is refused before anything moves. pickup: the state file's,
        where the cut layer resume_layer is picked up (_pick_up)."""
        if resume_layer is not None and pickup:
            self._pickup[int(resume_layer)] = dict(pickup)
        if self.cfg.hold.state_file:
            self._lock = RunLock(self.lock_path)
            if not self._lock.acquire():
                self._lock = None
                raise RuntimeError(f"another supervisor holds {self.lock_path}: build '{self.log.name}' is running")
        try:
            return self._run(layers, startup, finish, resume_layer)
        finally:
            if self._lock is not None:
                self._lock.release()
                self._lock = None

    def _run(self, layers, startup, finish, resume_layer) -> dict:
        layers = list(range(self.prog.n_layers) if layers is None else layers)
        t0 = self.clock.now()
        self._save_state("starting", layers)
        if resume_layer is not None:
            self.log.event("hold", "RESUME_FROM_STATE", f"layers {layers[0]}-{layers[-1]} from the state file; layer "
                                                         f"{resume_layer} is redone from its spread")
            self._holds_on[resume_layer] = self._holds_on.get(resume_layer, 0) + 1
        try:
            self.connect()
            self.check_module()                            # issue 544: the module in the machine is the recipe's
            self.check_recipe(layers)                      # before the purge, the heaters and arming
            if startup and resume_layer is not None:
                self._await_gate(resume_layer)             # a take-up: the key off and on and SAFETY RESET first
            if startup:
                self.startup(resume_layer=resume_layer)
            t_b = self.clock.now()
            self.build(layers)
            self.times["build_s"] = self.clock.now() - t_b
            if finish:
                self.finish()
            else:
                self.m.laser.emission(False)
                self.armed = False
                scanctl.stand_down(self)
                if self.cfg.gas.loop:      # #426: nobody watches the loop from here: the blower off, the box on the bleed
                    self._loop_rest()
                self.sm.go(S.STOPPED, "left hot and under argon")
        except Fault as f:
            f.t = f.t or self.clock.now()
            self.safe_stop(f)
        except KeyboardInterrupt:
            self.safe_stop(Fault(Code.OPERATOR_STOP, "Ctrl-C", self.clock.now()))
        except ScanCardError as e:                               # a refusal or a dead link, under its own name
            self.safe_stop(scanctl.refused(e, "scan card", None, self.clock.now()))
        except Exception as e:                                   # noqa: BLE001
            self.safe_stop(Fault(Code.INTERNAL_ERROR, f"unexpected: {e!r}", self.clock.now()))
        except BaseException as e:                               # SystemExit, GeneratorExit: safe first, then go on
            self.safe_stop(Fault(Code.INTERNAL_ERROR, f"unexpected: {e!r}", self.clock.now()))
            self.times["total_s"] = self.clock.now() - t0
            self._rec_close()
            self.log.close(self.summary(layers))
            raise
        self.times["total_s"] = self.clock.now() - t0
        self._rec_close()
        if self.fault is None:
            self._save_state("done", [])
        return self.log.close(self.summary(layers))

    def _rec_close(self) -> None:
        if self.m.recorder is not None:
            try:
                self.m.recorder.close()
            except Exception as e:                                # noqa: BLE001
                self.log.event("warning", "RECORDER", f"close: {e!r}")

    def summary(self, layers) -> dict:
        rows = [r for r in self.log.layers if r.get("complete")]
        w = self.m.world

        def stat(key):
            v = [r[key] for r in rows if key in r]
            return dict(mean=sum(v) / len(v), min=min(v), max=max(v), total=sum(v)) if v else None

        periods = [b["t_start"] - a["t_start"] for a, b in zip(rows, rows[1:])]
        out = dict(
            result="fault" if self.fault else "complete",
            fault=None if not self.fault else dict(code=self.fault.code.value, message=self.fault.message,
                                                     t=self.fault.t),
            final_state=self.sm.state.value,
            program=self.prog.source,
            layers_requested=len(list(layers)),
            layers_done=len(rows),
            height_mm=round(len(rows) * self.prog.layer_mm, 4),
            times_s=self.times,
            layer_period_s=dict(mean=sum(periods) / len(periods), min=min(periods), max=max(periods)) if periods else None,
            scan_s=stat("scan_s"), recoat_s=stat("recoat_s"), dwell_s=stat("dwell_s"), hold_s=stat("hold_s"),
            energy_J=stat("energy_J"),
            warnings=sorted(self.warned),
            states=[s.value for s in dict.fromkeys(self.sm.visited())],
            holds=self.holds,              # issue 490: keep held builds out of fatigue tests unless the mark is
            #                                machined away (reliability/maintenance-plan.md)
            strokes=self.strokes.summary(),
            recoater_drift_um=dict(n=len(self.drift), max_abs=round(max(abs(d) for d in self.drift), 2),
                                   readings=[round(d, 2) for d in self.drift]) if self.drift else None,
        )
        if w is not None:
            out["sim"] = dict(argon_used_L=round(w.argon_used_L, 1), laser_on_s=round(w.laser_on_s, 2),
                              trace_cell_in_air_s=round(w.trace_cell_air_s, 1),
                              final_o2_ppm=round(w.o2, 1), plate_max_C=max((r["plate_C"] for r in self.log.samples),
                                                                           default=None))
            self.log.markers = list(w.markers)
        return out
