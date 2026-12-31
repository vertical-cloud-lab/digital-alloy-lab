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
"""
from __future__ import annotations

import json
import math
from typing import Callable, Dict, Iterable, Optional

from .clock import Clock
from .config import Config, ppm_at_frost_point
from .envelope import MAX_MODE, Envelope, EnvelopeError, Proposal, apply, copy_layer, part_names
from .faults import Code, Fault
from . import backref, scanctl
from .field import check_layer as field_check_layer, check_program as field_check_program
from .hw.interfaces import Machine, ScanCardError
from .logger import BuildLog
from .scanprog import ScanProgram
from .states import LAYER, S, StateMachine

# IPG YLR STA bits (YLR-series user guide, interface commands): faults the supervisor acts on
STA_FAULT_BITS = {1: "overheat", 6: "module disconnected", 19: "power supply failure", 24: "low temperature",
                  25: "power supply failure (2)", 29: "critical error", 30: "optical interlock active",
                  31: "average power too high"}
STA_BACK_REFLECTION = 3
STA_EMISSION = 2

# The lid and the E-stop, armed or not (the Dec 26 controls audit, finding C-38). A person may be at the box whenever
# its lid is open or the E-stop is in, and neither device takes the stages' 48 V away, so the program is what stops
# them. From the purge to the end of the build the plate is heated and the stages move without warning: an open lid is
# a fault in these states whatever else is true. It is one in any other state too while heat is commanded, the laser
# is armed or a stage is being moved (Supervisor.move). In COOLDOWN and VENT the heaters are off and no stage is
# commanded, so an open lid there is logged as a warning and the gas sequence runs on.
LID_STATES = frozenset({S.PURGE, S.HEAT, S.HOME, S.READY, S.DONE} | LAYER)
K1_PICKUP_S = 1.0       # the heater contactor's feedback (K1_ON) is not asked about for this long after HEAT_EN goes on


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
        self._t_heat = -1e9             # when HEAT_EN last went on (K1_PICKUP_S)
        self._chain_at_move = False     # the safety chain was closed as the stage move under way began (move())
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
        self.m.io.set(name, on)
        if name == "TRACE_SAMPLE" and bool(on) != self.outputs.get(name, False):
            self._trace_t = self.clock.now() if on else None
            self._trace_open_ppm = self._trace_max = None
        self.outputs[name] = bool(on)

    def ask(self, kind: str, message: str, cond: Callable[[], bool], timeout: float) -> None:
        self.log.event("prompt", kind, message)
        self.operator(kind)
        if not self.wait_until(cond, timeout, poll=0.5):
            raise Fault(Code.INTERLOCK_OPEN, f"operator prompt '{kind}' not answered in {timeout:.0f} s")

    def poll(self) -> dict:
        t = self.clock.now()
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
            argon=float(self.outputs.get("ARGON", False)), vibrator=float(self.outputs.get("VIBRATOR", False))))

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
        # a broken 4-20 mA loop reads NaN (below 3.6 mA): never treat a lost O2 signal as a good one
        lost = [(k, c) for k, c in (("room_o2_pct", Code.ROOM_O2_LOW), ("o2_pct", Code.O2_HIGH))
                if s[k] is None or math.isnan(s[k])]
        if self.outputs.get("TRACE_SAMPLE") and (s["o2_ppm"] is None or math.isnan(s["o2_ppm"])):
            lost.append(("o2_ppm", Code.O2_HIGH))
        if lost:
            raise Fault(lost[0][1], f"{lost[0][0]} signal lost (4-20 mA loop below 3.6 mA)", t)
        for k in ("plate_C", "block_C", "window", "beam_tube", "box_air", "stage"):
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
        if not self.chain_test:         # C-38: the lid and the E-stop count before the laser is armed too
            self._check_lid_estop(t, s)
        if self.armed:
            if not s["SAFETY_OK"]:
                raise Fault(Code.INTERLOCK_OPEN, "safety relay open (lid, beam tube, E-stop, key or temperature "
                                                 "switch)", t)
            if not s["LASER_PS_ACTIVE"]:
                raise Fault(Code.LASER_FAULT, "laser power supply dropped with the interlock closed", t)
            if not s["WATER_OK"]:
                raise Fault(Code.COOLING_FAULT, "scan head cooling water flow lost", t)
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

        The lid has its own input. The E-stop has one only where the I/O list carries ESTOP_OK (PR 510); without it
        an E-stop shows as the heater contactor off while heat is commanded (K1_ON: the E-stop's third contact), or,
        in a stage move begun with the safety chain closed, as the chain opening (SAFETY_OK low: the E-stop is in the
        chain, and the safety relay holds it open until SAFETY RESET). An E-stop pressed with the heaters off, the
        laser not armed and the chain open already (never reset, or the key off) is still not seen here.

        Each fault stops both stages, the vibrator and the heaters before it is raised (_halt), so they are stopped
        whoever catches it: run()'s safe stop, a commissioning routine, or a person's own call to move()."""
        state = self.sm.state
        if not s["LID_CLOSED"]:
            if state in LID_STATES or self.armed or self.heating or self.moving or self._stage_busy():
                raise self._halt(Fault(Code.INTERLOCK_OPEN, f"lid open (LID_CLOSED low) in {state.value}: the stages "
                                                            "and the heaters are stopped", t))
            self._warn("LID_OPEN", f"lid open in {state.value}: the heaters are off and no stage is moving")
        if not s.get("ESTOP_OK", True):
            raise self._halt(Fault(Code.INTERLOCK_OPEN, f"E-stop pressed (ESTOP_OK low) in {state.value}: the stages "
                                                        "and the heaters are stopped", t))
        if self.heating and not s["K1_ON"] and t - self._t_heat >= K1_PICKUP_S:
            raise self._halt(Fault(Code.INTERLOCK_OPEN, f"heater contactor K1 is off with heat commanded, in "
                                                        f"{state.value}: the E-stop is pressed (its third contact), "
                                                        "or K1 or its coil supply has failed. The stages and the "
                                                        "heaters are stopped", t))
        if self.moving and self._chain_at_move and not s["SAFETY_OK"] and not self.armed:
            # armed, the block after this check takes it
            raise self._halt(Fault(Code.INTERLOCK_OPEN, f"safety chain opened (SAFETY_OK low) in a stage move in "
                                                        f"{state.value}, the lid closed: the E-stop, the key, the "
                                                        "beam tube or a temperature switch. The stages and the "
                                                        "heaters are stopped", t))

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
        for name, fn in (("piston.stop", self.m.piston.stop), ("recoater.stop", self.m.recoater.stop),
                         ("vibrator off", lambda: self.set_out("VIBRATOR", False)),
                         ("heaters off", lambda: self.heaters(False))):
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "HALT_STEP", f"{name}: {e}")
        return fault

    def _check_sta(self, t, sta: int, ready: bool = True):
        if sta & (1 << STA_BACK_REFLECTION):
            raise Fault(Code.BACK_REFLECTION, f"laser STA {sta:#010x}: high back reflection", t, dict(sta=sta))
        bad = [name for b, name in STA_FAULT_BITS.items() if sta & (1 << b)]
        if bad or not ready:
            raise Fault(Code.LASER_FAULT, f"laser STA {sta:#010x}: {', '.join(bad) or 'Error/Ready low'}", t,
                        dict(sta=sta))

    def _check_axes(self, t):
        for ax in (self.m.piston, self.m.recoater):
            fl = ax.flags()
            bad = sorted(f for f in fl if f.startswith("F"))
            if bad:
                raise Fault(Code.STAGE_FAULT, f"{ax.name}: Zaber flags {bad}", t, dict(flags=bad))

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

    def move(self, ax, target: float, speed: Optional[float] = None, accel: Optional[float] = None) -> float:
        mo = self.cfg.motion
        t0 = self.clock.now()
        v = speed or getattr(ax, "vmax", 50.0)
        a = accel or getattr(ax, "amax", 500.0)
        planned = trapezoid_time(abs(target - ax.position()), v, a)
        self.moving += 1
        try:
            self.poll()                 # C-38: the lid and the E-stop are asked about before the stage is commanded
            self._chain_at_move = bool(self.snap.get("SAFETY_OK"))      # and the chain opening on the way, if closed
            ax.move_abs(target, speed, accel, wait=False)
            if not self.wait_until(lambda: not ax.busy(), planned + mo.move_timeout_margin_s):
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
        try:
            if pulse and mo.dose_s is not None:
                self.after(mo.dose_s, brake)
            if lead > 0:
                self.wait_until(lambda: False, lead)
            if parked and self.outputs.get("VIBRATOR", False):     # never stroke a parked dose with the motor running
                raise Fault(Code.INTERNAL_ERROR, f"parked dose: the vibrator still on {lead:.2f} s after it went on",
                            self.clock.now())
            self.move(self.m.recoater, mo.stage_x(mo.park_right_x), mo.spread_speed)
        finally:
            self._oneshots = [o for o in self._oneshots if o[1] is not brake]
            self.set_out("VIBRATOR", False)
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
        self.log.event("info", "CONNECTED", "scan card, laser, I/O node")

    def startup(self) -> None:
        g, th, mo = self.cfg.gas, self.cfg.thermal, self.cfg.motion
        t0 = self.clock.now()
        self.sm.go(S.PURGE, f"argon on, purge to {g.o2_start_ppm:.0f} ppm")
        self.poll()                     # C-38: an open lid stops the run here, before the argon valve opens
        self.set_out("ARGON", True)
        if g.loop:                      # #426: the blower stirs the loop's 6.7 L into the purge (the vent lets it out)
            self.blower(True)

        def purged():
            pct = self.snap["o2_pct"]
            if not self.outputs.get("TRACE_SAMPLE") and pct < g.trace_open_below_pct:
                self.set_out("TRACE_SAMPLE", True)      # the trace cell sees the box only once it is near its range
                self.log.event("info", "TRACE_SAMPLE", f"trace O2 cell sampling at {pct:.2f} %")
            if self.cfg.overlap_heat_with_purge and not self.heating and pct * 1e4 < g.heat_below_ppm:
                self.heaters(True)
            if not self.outputs.get("TRACE_SAMPLE", False):
                return False
            now = self.clock.now()
            if self._trace_t is None:                   # opened before this purge (run(startup=False) and the like)
                self._trace_t = now
            if self._trace_open_ppm is None:            # the box as the cell opened, by the percent sensor
                self._trace_open_ppm = pct * 1e4
            elif now > self._trace_t:                   # the cell's readings since it opened
                self._trace_max = max(self._trace_max or 0.0, self.snap["o2_ppm"])
            # a cell left sealed in argon reads low at first: its reading counts only after trace_settle_s of sampling
            if now - self._trace_t < g.trace_settle_s:
                return False
            # and it must have shown the box: one that opens on a purge from air (~1.5 %) rises toward its range. If
            # it never rose, it isn't sampling (the valve, its relay, the line): a lost signal, never a good one
            if (self._trace_open_ppm >= 0.5 * g.trace_open_below_pct * 1e4
                    and (self._trace_max or 0.0) < 0.5 * min(self._trace_open_ppm, g.analyzer_range_ppm)):
                raise Fault(Code.O2_HIGH, f"the trace O2 cell read at most {self._trace_max or 0.0:.0f} ppm in the "
                                          f"{now - self._trace_t:.0f} s since its sample valve opened on a box at "
                                          f"{self._trace_open_ppm / 1e4:.2f} % (the percent sensor): it isn't seeing "
                                          "the box (the sample valve, its relay or the sample line)", now)
            return self.snap["o2_ppm"] < g.o2_start_ppm

        if not self.wait_until(purged, g.purge_timeout_s, poll=0.5):
            raise Fault(Code.O2_TIMEOUT, f"purge did not reach {g.o2_start_ppm:.0f} ppm in {g.purge_timeout_s:.0f} s "
                                         f"(at {self.snap['o2_ppm']:.0f} ppm)", self.clock.now())
        self.times["purge_s"] = self.clock.now() - t0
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
        self.sm.go(S.HOME, "home both stages hot, then to the build start")
        self.poll()                     # C-38: the lid and the E-stop are asked about before the stages are commanded
        self.m.piston.home(wait=False)
        self.m.recoater.home(wait=False)
        if not self.wait_until(lambda: not (self.m.piston.busy() or self.m.recoater.busy()), 60.0):
            raise Fault(Code.STAGE_FAULT, "homing overran 60 s", self.clock.now())
        self.move(self.m.recoater, mo.stage_x(mo.park_left_x))
        self.move(self.m.piston, mo.piston_build_start_mm, mo.piston_step_speed)
        self.times["home_s"] = self.clock.now() - t2
        self.arm()
        self.sm.go(S.READY, "armed")
        self.times["startup_s"] = self.clock.now() - t0

    def arm(self) -> None:
        """Operator closes the chain (SAFETY RESET) and starts the laser's supply (LASER START). Then, with the laser
        still off: the scan head, and a scan controller with permits of its own made ready (the board's RESET, its
        PERMIT, a fault left from before: scanctl.before_emission). Then the laser's control mode is set and read
        back, and only then EMON."""
        if not self.snap.get("SAFETY_OK"):
            self.ask("safety_reset", "Close the lid, turn the key on, press SAFETY RESET",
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
        mo, th = self.cfg.motion, self.cfg.thermal
        lm = self.prog.layer_mm
        first = True
        if th.block_offset_K:
            self.m.block.set_sv(th.setpoint_C + th.block_offset_K)
            self.m.block.run(True)
            self.log.event("heaters", "BLOCK_OFFSET", f"block at {th.setpoint_C + th.block_offset_K:.0f} C during the build")
        layers = list(layers)
        self.check_recipe(layers)                          # run() did this before the purge; again if called alone
        for k in layers:
            if self.stop_request == "graceful":
                raise Fault(Code.OPERATOR_STOP, "graceful stop between layers", self.clock.now())
            layer = self.prog.layer(k)
            z = mo.piston_build_start_mm - (k + 1) * lm
            if z < mo.piston_min_mm:
                raise Fault(Code.STAGE_FAULT, f"layer {k}: piston at {z:.3f} mm is out of travel", self.clock.now())
            row = self.row = dict(layer=k, z_mm=(k + 1) * lm, t_start=self.clock.now(), complete=0.0,
                                  n_vectors=len(layer))
            row["hold_s"] = self.preflight()
            t_rc = self.clock.now()
            if not first:
                self.sm.go(S.RECOAT_RETURN)
                self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed)
            self.sm.go(S.PLATE_STEP, f"z = {z:.3f} mm")
            self.move(self.m.piston, z, mo.piston_step_speed)
            self.clock.sleep(mo.settle_s)
            row["vibrator_s"] = self.spread()
            row["t_recoat_end"] = self.clock.now()
            row["recoat_s"] = row["t_recoat_end"] - t_rc
            self._photo("powder", k)
            layer, extras = self.release(k, layer)
            row["n_vectors"] = len(layer)
            if extras["respread"]:                         # a second spread, accepted for this layer
                self.sm.go(S.RECOAT_RETURN, "second spread (closed loop)")
                self.move(self.m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed)
                row["vibrator_s"] += self.spread("second spread (closed loop)")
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
            self.sm.go(S.SCAN)
            planned = scanctl.load_list(self, k, layer)    # the controller ready (its permit, no fault), then the list
            row["planned_scan_s"] = planned["t_list"]
            row["energy_J"] = planned["energy_J"]
            row["plate_C_scan_start"] = self.snap["plate_C"]
            row["o2_ppm_scan_start"] = self.snap["o2_ppm"]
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
            scanctl.after_list(self, k, row)               # "not busy" also follows a list the controller cut short
            self.log.event("list", "END", f"layer {k}", card_s=self.m.scan.list_time())
            if self._low_between():                       # #426: low flow through the recoat
                self.wait_until(lambda: False, self.cfg.scan_hold_s, poll=0.1)
                self.set_out("ARGON_LOW", True)
                self.set_out("ARGON", False)
            row["plate_C_scan_end"] = self.snap["plate_C"]
            self._photo("scanned", k)
            self.sm.go(S.LOG)
            row["complete"] = 1.0
            row["dwell_s"] += self.dwell("after the scan")
            row["t_end"] = self.clock.now()
            self.log.layer(row)
            self.row = None
            first = False
        self.sm.go(S.DONE, "all layers scanned")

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
            return
        self.set_out("LEDS", True)
        self.m.camera.capture(tag, k)
        self.set_out("LEDS", False)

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
        self.sm.go(S.VENT, "argon off, trace cell isolated, air in slowly through the inlet filter")
        if g.loop:                      # #426: the blower off first, so the vent's damp air isn't pumped through the
            self.blower(False)          # dryer and the HEPA
        self.set_out("TRACE_SAMPLE", False)
        self.set_out("ARGON", False)
        self.set_out("ARGON_LOW", False)
        self._makeup = False            # after the argon's writes: if one fails, safe_stop shuts the boost
        self.set_out("VENT", True)
        if not self.wait_until(lambda: self.snap["o2_pct"] * 1e4 >= g.open_o2_ppm, 3 * 3600.0, poll=2.0):
            raise Fault(Code.O2_TIMEOUT, "vent did not reach 19.5 % O2 in 3 h", self.clock.now())
        self.times["vent_s"] = self.clock.now() - t1
        self.sm.go(S.SAFE_TO_OPEN, f"O2 {self.snap['o2_pct']:.1f} %, plate {self.snap['plate_C']:.0f} C")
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
        if fault.code != Code.IO_LINK_LOST:
            steps.append(("heaters off", lambda: self.heaters(False)))
        if fault.code == Code.ROOM_O2_LOW:
            steps += [("argon off", lambda: self.set_out("ARGON", False)),
                      ("argon low off", lambda: self.set_out("ARGON_LOW", False))]
        for name, fn in steps:
            try:
                fn()
            except Exception as e:                               # noqa: BLE001
                self.log.event("error", "SAFE_STOP_STEP", f"{name}: {e}")
        self.armed = False
        if self.row is not None:
            scanctl.cut_report(self, self.row)             # how far a list that was cut got, by the controller's report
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
    def run(self, layers: Optional[Iterable[int]] = None, startup: bool = True, finish: bool = True) -> dict:
        layers = list(range(self.prog.n_layers) if layers is None else layers)
        t0 = self.clock.now()
        try:
            self.connect()
            self.check_recipe(layers)                      # before the purge, the heaters and arming
            if startup:
                self.startup()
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
            self.log.close(self.summary(layers))
            raise
        self.times["total_s"] = self.clock.now() - t0
        return self.log.close(self.summary(layers))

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
        )
        if w is not None:
            out["sim"] = dict(argon_used_L=round(w.argon_used_L, 1), laser_on_s=round(w.laser_on_s, 2),
                              trace_cell_in_air_s=round(w.trace_cell_air_s, 1),
                              final_o2_ppm=round(w.o2, 1), plate_max_C=max((r["plate_C"] for r in self.log.samples),
                                                                           default=None))
            self.log.markers = list(w.markers)
        return out
