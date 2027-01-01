"""The BYU-built screw piston on a step/direction controller (issue 490's follow-up for the $35,000 cap, issue 544).

Under the cap the piston isn't the Zaber X-VSR20A-E01 but issue 435's screw stage (Config.screw; budget-35k adds
A07-A16): an SFU1204 C7 ball screw, a closed-loop NEMA 17 with a 1000-line encoder on a StepperOnline CL42T V4.1
driver, inductive home (bottom) and over-travel (top) switches, and an AS5311 magnetic scale on the platen. A Teensy
4.1 (A11) makes the step and direction pulses, reads the switches, the driver's ALM output and the scale, and stops
the pulses itself on ALM, on the over-travel switch, or when the PC goes quiet during a move. Its firmware is in
control/firmware/steppiston/; this module is the PC's side (StepDirAxis, the same Axis interface as hw/zaber.py) and
a model of the firmware (FakeController) for the tests and the simulation.

The driver's own loop holds the motor on its encoder, so the step count is the motor's position until ALM; the scale
reads the platen, so (pulses - scale) is the drive's lag: the coupler's wind-up and the nut under load, or a stall
the driver hasn't flagged yet. That lag, read while the piston moves, is this axis's stroke check (Config.screw's
warn_um and stop_um; stroke.py). The CL42T reports no current, and its current isn't set from here, so the start-up's
reduced-current margin stroke (stroke.py) doesn't apply: the ALM covers the stall.

Protocol: ASCII lines, 115200 baud, over the Teensy's USB serial; one reply line a request.

    PC -> controller                          controller -> PC
    ?                                         S <pos> <target> <busy> <homed> <alm> <home> <ot> <ena> <scale> <scale_ok> <err>
                                                <stg> <kept> <shift>
    E <0|1>                                   OK                 driver enable (ENA) off / on
    M <target> <rate> <accel>                 OK | ER <why>      absolute move: target in pulses, rate in pulses/s,
                                                                 accel in pulses/s2
    H <fast> <slow> <backoff> [<keep>]        OK | ER <why>      home: down to the switch at fast pulses/s, up by
                                                                 backoff pulses, down again at slow; zero pos, and the
                                                                 scale too unless keep is 1 and its zero still stands
    X                                         OK                 stop the pulses now
    C                                         OK                 clear a latched ALM or over-travel (an ALM still
                                                                 active latches again; the CL42T may need its ENA
                                                                 toggled: E 0, E 1); upward pulses still stop at the
                                                                 over-travel switch
    W <ms>                                    OK                 the watchdog: stop a move if nothing comes for ms

pos and target are pulses from home (signed); busy, homed, alm (latched), home (the switch now), ot (latched), ena
and scale_ok are 0 or 1; scale is the AS5311's counts since home, unwrapped over its 2 mm pole pairs; err is the
firmware's last error code (0 none, 1 ALM, 2 over-travel, 3 watchdog, 4 home not found, 5 not homed, 6 bad request,
7 the stages' power dropped).

stg is STAGES_ON (PR 675's wire list, wiring/README.md §3.10): the stages' contactor K8's aux NO, which the E-stop and
the loss of K8's coil supply drop, read through a 5.1k / 620R divider (1: K8 in). When it falls the firmware stops its
pulses, drops any move or home and clears homed (err 7), and refuses M and H until it is back ("ER stages off"): a
move it held would otherwise run the moment STAGES ON is pressed. After it the piston has no reference (WR) and is
homed again. A firmware without the input sends 11 fields; parse_status then gives stg None.

kept and shift (PR 689, Dec 31): the home switch repeats to 0.10 mm (its spec sheet; Config.screw.home_repeat_um),
three 30 um layers, so a home in the middle of a build must not move the build's zero. The scale repeats to a count
(0.49 um), and it runs off the Teensy's 3.3 V, so it counts on through an E-stop. A home asked for with keep 1 leaves
the scale's zero where the build's first home put it and latches where the switch tripped this time, in scale counts
from that zero (shift), with kept 1. StepDirAxis then works in the first home's frame: its positions and its moves
carry shift, so a move to a layer's height brings the platen back to where it was. kept is 0 after a home that zeroed
the scale: every home without keep, and a home with keep whose zero was lost (the Teensy was reset, or the scale was
unreadable for 20 ms in one go, long enough to slip a pole pair). A firmware from before this sends 12 fields
(kept None): it zeroes the scale at every home.
"""
from __future__ import annotations

import math
import random
import time
from typing import Callable, Dict, Optional, Set

from .interfaces import Axis

ERRORS = {0: "none", 1: "the driver's alarm (ALM)", 2: "the over-travel switch", 3: "the watchdog (the PC went quiet)",
          4: "home switch not found", 5: "not homed", 6: "bad request", 7: "the stages' power dropped (STAGES_ON)"}
FLAG_TEXT = {"FA": "the CL42T's alarm: a position error its loop couldn't correct (a jam, or a stall)",
             "FE": "the over-travel switch at the top of the stroke",
             "FQ": "the AS5311 scale's status: magnet out of range or a bad read",
             "FW": "the controller's watchdog stopped a move (the PC went quiet)",
             "FH": "the home switch wasn't found",
             "FP": "the stages' power is off (STAGES_ON low: K8 out, after the E-stop or a lost 24 V): its position is "
                   "lost; press STAGES ON, then home both stages"}


class SerialLink:
    """The Teensy's USB serial (pyserial). request() sends one line and returns the reply line."""

    def __init__(self, port: str, baud: int = 115200, timeout: float = 0.5):
        import serial
        self.ser = serial.Serial(port, baud, timeout=timeout)
        self.ser.reset_input_buffer()

    def request(self, line: str) -> str:
        """A late reply to a request that timed out would answer the next one (issue 490 review): the input is
        flushed first, and a reply of the wrong kind (S for ?, else OK or ER) is skipped."""
        self.ser.reset_input_buffer()
        self.ser.write((line + "\n").encode("ascii"))
        want = ("S ",) if line.strip() == "?" else ("OK", "ER")
        for _ in range(3):
            reply = self.ser.readline().decode("ascii", "replace").strip()
            if not reply:
                break
            if reply.startswith(want):
                return reply
        raise TimeoutError(f"step/direction controller: no reply to {line!r}")

    def close(self) -> None:
        self.ser.close()


def parse_status(reply: str) -> Dict[str, Optional[int]]:
    parts = reply.split()
    keys = ("pos", "target", "busy", "homed", "alm", "home", "ot", "ena", "scale", "scale_ok", "err", "stg", "kept",
            "shift")
    if not parts or parts[0] != "S" or len(parts) - 1 not in (11, 12, 14):
        raise ValueError(f"step/direction controller: bad status {reply!r}")
    out: Dict[str, Optional[int]] = dict(zip(keys, (int(p) for p in parts[1:])))
    out.setdefault("stg", None)         # a firmware from before STAGES_ON (PR 510's)
    out.setdefault("kept", None)        # ... and from before the kept zero (PR 689): it zeroes the scale at every home
    out.setdefault("shift", 0)
    return out


class StepDirAxis(Axis):
    """The screw piston as an Axis (mm, from home at the bottom of the stroke, up positive)."""

    # the flags the controller latches until C (or, for FW and FH, a home): the supervisor clears them before a home
    # with a person at the machine (Supervisor._clear_latches; issue 490 review)
    LATCHES = frozenset({"FA", "FE", "FW", "FH"})

    def __init__(self, link, cfg, name: str = "piston", sleep: Callable[[float], None] = time.sleep,
                 enable: bool = True):
        """enable=False (machine.py's dry run): only open the link. The watchdog isn't set and the driver isn't
        enabled ("E 1"), so the motor isn't energized; status() and flags() still read the controller."""
        self.link = link
        self.cfg = cfg
        self.name = name
        self.sleep = sleep
        self.um_per_pulse = cfg.lead_mm * 1000.0 / cfg.pulses_per_rev
        self.vmax = cfg.vmax
        self.amax = cfg.amax
        self.thrust_N = cfg.thrust_N
        self.full_step_um = cfg.lead_mm * 1000.0 / 200.0         # a 1.8 deg motor: 20 um at the platen
        self.count_um = cfg.scale_count_um if cfg.scale else float("nan")
        self.err_limits_um = (cfg.warn_um, cfg.stop_um) if cfg.scale else None
        self.enabled = bool(enable)
        if enable:
            self._req(f"W {int(cfg.watchdog_s * 1000)}")
            self._req("E 1")

    # ------------------------------------------------------------------ protocol
    def _req(self, line: str) -> str:
        reply = self.link.request(line)
        if reply.startswith("ER"):
            raise RuntimeError(f"{self.name}: controller refused {line!r}: {reply[2:].strip()}")
        return reply

    def status(self) -> Dict[str, int]:
        return parse_status(self.link.request("?"))

    def _pulses(self, mm: float) -> int:
        return int(round(mm * 1000.0 / self.um_per_pulse))

    def _shift_um(self, s) -> float:
        """Where pos 0 (the last home's switch edge) is in the build's frame, in um: the home's shift by the scale
        when the home kept the scale's zero, else 0 (that home is the frame)."""
        return s["shift"] * self.cfg.scale_count_um if (self.cfg.scale and s.get("kept")) else 0.0

    def home_reference(self) -> dict:
        """After a home asked for with keep=True: kept True if the scale's zero from the build's first home still
        stands, with shift_um, where the switch tripped this time against it (moves and positions carry it); kept
        False if that home zeroed the scale (the zero was lost: the platen's height is known only as well as the
        switch repeats); None from a firmware that can't keep it, or without the scale."""
        s = self.status()
        if not self.cfg.scale or s.get("kept") is None:
            return dict(kept=None, shift_um=0.0)
        return dict(kept=bool(s["kept"]), shift_um=self._shift_um(s))

    def _rate(self, mm_s: float) -> int:
        return max(1, int(round(mm_s * 1000.0 / self.um_per_pulse)))

    # ------------------------------------------------------------------ Axis
    def home(self, wait: bool = True, keep: bool = False) -> None:
        """keep: a home in the middle of a build. The scale's zero stays where the build's first home put it, and
        positions stay in that frame (the module's note on kept and shift; home_reference() says whether it held)."""
        c = self.cfg
        if keep and c.scale:
            # the middle of a build: a part is on the platen, and a home with its switch stuck on would lift it by the
            # backoff, into the recoater's path, before giving up. The scale says where the platen is against the
            # build's zero, so a switch that reads on well above it is refused before anything moves (PR 689)
            s = self.status()
            up_um = s["scale"] * c.scale_count_um
            if s["home"] and s["scale_ok"] and up_um > c.home_backoff_mm * 1000.0:
                raise RuntimeError(f"{self.name}: its home switch reads on with the platen {up_um / 1000.0:.2f} mm "
                                   "above the build's zero by the scale: the switch or its wire. Not homed, and "
                                   "nothing moved")
        self._req(f"H {self._rate(c.home_speed)} {self._rate(c.home_slow)} {self._pulses(c.home_backoff_mm)}"
                  + (" 1" if keep and c.scale else ""))
        if wait:
            t_end = time.monotonic() + 2.0 * c.travel_mm / c.home_speed + 30.0
            while self.busy():
                if time.monotonic() > t_end:
                    self.stop()
                    raise TimeoutError(f"{self.name}: homing overran")
                self.sleep(0.05)

    def move_abs(self, pos_mm: float, speed: Optional[float] = None, accel: Optional[float] = None,
                 wait: bool = False) -> None:
        pos_mm = min(max(pos_mm, 0.0), self.cfg.travel_mm)            # the soft limits: home to the travel
        v = min(speed or self.vmax, self.vmax)
        a = accel or self.amax
        shift = self._shift_um(self.status())                       # the build's frame (a home that kept the zero)
        self._req(f"M {self._pulses(pos_mm - shift / 1000.0)} {self._rate(v)} {self._rate(a)}")
        if wait:
            while self.busy():
                self.sleep(0.05)

    def position(self) -> float:
        s = self.status()
        return (s["pos"] * self.um_per_pulse + self._shift_um(s)) / 1000.0

    def busy(self) -> bool:
        return bool(self.status()["busy"])

    def stop(self) -> None:
        self.link.request("X")

    def flags(self) -> Set[str]:
        s = self.status()
        out: Set[str] = set()
        if not s["homed"]:
            out.add("WR")
        if s["alm"]:
            out.add("FA")
        if s["ot"]:
            out.add("FE")
        if self.cfg.scale and not s["scale_ok"]:
            out.add("FQ")
        if s["err"] == 3:
            out.add("FW")
        if s["err"] == 4:
            out.add("FH")
        if s.get("stg") == 0:
            out.add("FP")
        return out

    def powered_now(self) -> Optional[bool]:
        """STAGES_ON (K8 in), or None from a firmware that doesn't report it."""
        stg = self.status().get("stg")
        return None if stg is None else bool(stg)

    def clear_flags(self) -> Set[str]:
        f = self.flags()
        self._req("E 0")
        self._req("C")
        self._req("E 1")
        return f

    @staticmethod
    def describe_flags(bad) -> str:
        return "; ".join(f"{f}: {FLAG_TEXT.get(f, f)}" for f in bad)

    def following_error_um(self) -> Optional[float]:
        """The pulses sent less the scale's reading, in um (positive: the platen behind the motor going up), or None
        without the scale."""
        if not self.cfg.scale:
            return None
        s = self.status()
        return s["pos"] * self.um_per_pulse + self._shift_um(s) - s["scale"] * self.cfg.scale_count_um

    def close(self) -> None:
        try:
            if self.enabled:            # opened read-only (enable=False): nothing was switched on, nothing is sent
                self._req("E 0")
        finally:
            if hasattr(self.link, "close"):
                self.link.close()


def open_piston(cfg, port: Optional[str] = None, enable: bool = True) -> StepDirAxis:
    """The screw piston on its Teensy's USB serial (Config.screw.port by default). enable=False: read it only (the
    driver stays off; StepDirAxis)."""
    link = SerialLink(port or cfg.port)
    try:
        return StepDirAxis(link, cfg, enable=enable)
    except BaseException:
        link.close()                    # a controller that refused W or E 1: the port isn't left open
        raise


# ---------------------------------------------------------------------------------------------------------------------
HOME_BACK_TRIES = 5     # the firmware's: backoffs before a home switch that is still on counts as no home


class FakeController:
    """The firmware's behavior, on a clock (now()): trapezoidal moves, the two-pass home, ALM, the over-travel switch,
    the watchdog and a scale that lags the pulses by load / stiffness. The simulation registers it as the world's
    "piston" axis, so the fault injections that set load_N, bump_next_N and stall_next work on it as on SimAxis."""

    def __init__(self, cfg, now: Callable[[], float], rng: Optional[random.Random] = None, pos_mm: float = 8.0,
                 load_N: float = 23.0):
        self.cfg = cfg
        self.now = now
        self.rng = rng or random.Random(1)
        self.upp = cfg.lead_mm * 1000.0 / cfg.pulses_per_rev        # um a pulse
        self.true_um = pos_mm * 1000.0      # where the platen is, from the home switch's edge
        self.zero_um = 0.0                  # the switch edge as the last home found it (pos 0)
        self.posf = pos_mm * 1000.0 / self.upp      # pulses (float; pos is its round): unknown until homed
        self.pos = int(round(self.posf))
        self.target = self.pos
        self.homed = False
        self.alm = False
        self.ot = False
        self.ena = False
        self.err = 0
        self.scale0_um = 0.0
        self.scale_ref = False              # the scale has a zero from a home (the firmware's scaleRef)
        self.scale_slip = False             # ... and was unreadable long enough to have slipped since (scaleSlip)
        self.kept = False                   # the last home kept that zero
        self.shift = 0                      # where its switch tripped against it, scale counts
        self.home_keep = False
        self.keeps = True                   # False: a firmware from before PR 689 (12 status fields, H's keep ignored)
        self.switch_stuck = False           # the home switch reads on wherever the platen is (a failed switch, its wire)
        self.home_backs = 0
        self.move = None                    # (t0, p0, p1, rate, accel, T)
        self.home_phase = None
        self.watchdog_ms = 2000
        self.t_last = now()
        self.thrust_N = cfg.thrust_N
        self.load_N = load_N                # the O-rings' hot drag and the plate (estimate, as SimAxis)
        self.bump_next_N = 0.0
        self.stall_next = False
        self.run_current = 1.0
        self.scale_fault = False
        self.top_um = cfg.travel_mm * 1000.0 + 500.0     # the over-travel switch, 0.5 mm over the travel
        self.name = "piston"
        self.stages_on = True               # STAGES_ON: K8 in (PR 675 §3.10), so the CL42T has its 24 V
        self.sink_mm = 0.0                  # how far the platen sinks unpowered (the world's piston_sink_mm)
        self.world = None                   # the SimWorld, when the simulation registers it (piston_sink_mm)

    # K8 ---------------------------------------------------------------------------------------------------------------
    def power_lost(self, t) -> None:
        """K8 dropped: STAGES_ON falls, and the firmware stops its pulses, drops the move or home and clears homed. The
        CL42T has no torque: the platen may sink (PR 675: most likely it stays)."""
        self._update(t)
        self.stages_on = False
        self._halt(t, 7)
        self.home_phase = None
        self.homed = False
        sink = self.sink_mm + (self.world.piston_sink_mm if self.world is not None else 0.0)
        if sink:
            self.true_um = max(self.true_um - sink * 1000.0, 0.0)
            self.posf = self.pos = int(round(self.posf))    # the pulse count doesn't see it; the scale does

    def power_back(self) -> None:
        self.stages_on = True

    # the motion -------------------------------------------------------------------------------------------------------
    @staticmethod
    def _duration(d, v, a):
        if d <= 0:
            return 0.0
        return d / v + v / a if d >= v * v / a else 2.0 * math.sqrt(d / a)

    def _p_at(self, t):
        t0, p0, p1, v, a, T = self.move
        d = abs(p1 - p0)
        s = 1.0 if p1 >= p0 else -1.0
        tau = min(max(t - t0, 0.0), T)
        if d >= v * v / a:
            ta = v / a
            dd = (0.5 * a * tau * tau if tau < ta else
                  0.5 * a * ta * ta + v * (tau - ta) if tau < T - ta else d - 0.5 * a * (T - tau) ** 2)
        else:
            dd = 0.5 * a * tau * tau if tau < T / 2.0 else d - 0.5 * a * (T - tau) ** 2
        return p0 + s * dd

    def _start(self, p1, rate, accel):
        if self.stall_next:                 # the screw jams half way: the driver's loop can't correct it, ALM
            self.stall_next = False
            p_jam = self.posf + 0.5 * (p1 - self.posf)
            T = self._duration(abs(p_jam - self.posf), rate, accel)
            self.move = (self.now(), self.posf, p_jam, rate, accel, T)
            self._alm_at = self.now() + T
            return
        self._alm_at = None
        self.move = (self.now(), self.posf, p1, rate, accel, self._duration(abs(p1 - self.posf), rate, accel))

    def _update(self, t):
        if self.move is None:
            if self.home_phase is not None:
                self._home_next()
            return
        if self.watchdog_ms and t - self.t_last > self.watchdog_ms / 1000.0:
            self._halt(t, 3)
            return
        p_now = self._p_at(t) if t < self.move[0] + self.move[5] else self.move[2]
        self.true_um += (p_now - self.posf) * self.upp
        self.posf = p_now
        self.pos = int(round(p_now))
        if getattr(self, "_alm_at", None) is not None and t >= self._alm_at:
            self.alm = True
            self._halt(t, 1)
            return
        if self.thrust_N * self.run_current < self.load_N + self.bump_next_N:
            self.alm = True
            self._halt(t, 1)
            return
        if self.true_um >= self.top_um and self.move is not None and self.move[2] > self.move[1]:
            self.ot = True
            self._halt(t, 2)
            return
        if self.home_phase in ("fast", "slow") and self._home_on():
            self._halt(t, 0)
            self._home_next(hit=True)
            return
        if t >= self.move[0] + self.move[5]:
            self.move = None
            self.bump_next_N = 0.0
            if self.home_phase is not None:
                self._home_next()

    def _halt(self, t, err):
        self.move = None
        self._alm_at = None
        self.target = self.pos
        if err:
            self.err = err
            self.home_phase = None

    def _home_next(self, hit=False):
        """The two-pass home: down fast to the switch, up by the backoff, down slow, zero."""
        ph = self.home_phase
        fast, slow, back = self._home_args
        if ph == "fast" and hit:
            self.home_phase = "back"
            self._start(self.posf + back, fast, fast * 10)
        elif ph == "fast":                  # ran its whole length without the switch
            self.err = 4
            self.home_phase = None
        elif ph == "back" and self._home_on():
            # still on the switch: the slow approach would "trip" with no edge (the firmware's HOME_BACK_TRIES)
            self.home_backs += 1
            if self.home_backs >= HOME_BACK_TRIES:
                self.err = 4
                self.home_phase = None
            else:
                self._start(self.posf + back, fast, fast * 10)
        elif ph == "back":
            self.home_phase = "slow"
            self._start(self.posf - 2 * back, slow, slow * 10)
        elif ph == "slow" and hit:
            # the switch trips anywhere in the band it repeats to: Config.screw.home_repeat_um, 0.10 mm by its spec
            # sheet. (Until PR 689 this drew from +-1 um, an estimate, and so did every simulated resume: the program
            # and its simulation agreed that a home is exact.)
            r = 0.5 * float(getattr(self.cfg, "home_repeat_um", 2.0))
            self.true_um = self.rng.uniform(-r, r)
            self.posf = 0.0
            self.pos = 0
            self.target = 0
            self.zero_um = self.true_um
            if self.keeps and self.home_keep and self.scale_ref and not self.scale_slip and not self.scale_fault:
                self.shift = int(round((self.true_um - self.scale0_um) / self.cfg.scale_count_um))
                self.kept = True
            else:
                self.scale0_um = self.true_um
                self.shift = 0
                self.kept = False
                self.scale_ref = not self.scale_fault
                self.scale_slip = False
            self.homed = True
            self.home_phase = None
            self.err = 0
        elif ph == "slow":
            self.err = 4
            self.home_phase = None

    def _home_on(self) -> bool:
        return self.switch_stuck or self.true_um <= 0.0

    # the scale --------------------------------------------------------------------------------------------------------
    def scale_counts(self) -> int:
        """The platen behind the motor by the drive's wind-up under its load while moving (load / stiffness), with
        a count of noise."""
        lag = 0.0
        if self.move is not None:
            f = self.load_N + self.bump_next_N
            lag = f / self.cfg.stiffness_N_um * (1.0 if self.move[2] >= self.move[1] else -1.0)
        um = self.true_um - self.scale0_um - lag
        return int(round(um / self.cfg.scale_count_um + self.rng.uniform(-0.5, 0.5)))

    # the protocol -----------------------------------------------------------------------------------------------------
    def handle(self, line: str) -> str:
        t = self.now()
        self._update(t)
        self.t_last = t
        p = line.split()
        if not p:
            return "ER 6"
        op = p[0]
        if op == "?":
            return (f"S {self.pos} {self.target} {int(self.move is not None or self.home_phase is not None)} "
                    f"{int(self.homed)} {int(self.alm)} {int(self._home_on())} {int(self.ot)} {int(self.ena)} "
                    f"{self.scale_counts()} {int(not self.scale_fault)} {self.err} {int(self.stages_on)}"
                    + (f" {int(self.kept)} {self.shift}" if self.keeps else ""))
        if op == "E":
            self.ena = p[1] == "1"
            if not self.ena:
                self._halt(t, 0)
            return "OK"
        if op == "W":
            self.watchdog_ms = int(p[1])
            return "OK"
        if op == "X":
            self._halt(t, 0)
            self.home_phase = None
            return "OK"
        if op == "C":                      # clears the latches; the over-travel switch still stops upward moves
            self.alm = self.ot = False
            self.err = 0
            return "OK"
        if self.alm or self.ot:
            return "ER alarm latched: clear it first"
        if not self.ena:
            return "ER driver disabled"
        if op in ("M", "H") and not self.stages_on:
            self.err = 7
            return "ER stages off"
        if op == "M":
            if not self.homed:
                self.err = 5
                return "ER not homed"
            self.target = int(p[1])
            self._start(self.target, float(p[2]), float(p[3]))
            return "OK"
        if op == "H":
            self._home_args = (float(p[1]), float(p[2]), int(p[3]))
            self.home_keep = len(p) > 4 and p[4] != "0"
            self.home_backs = 0
            self.homed = False
            self.err = 0                    # a stale watchdog or home-not-found code (issue 490 review)
            self.home_phase = "fast"
            self._start(self.posf - 1.5 * self.top_um / self.upp, float(p[1]), float(p[1]) * 10)
            return "OK"
        return "ER 6"


class FakeLink:
    def __init__(self, controller: FakeController):
        self.c = controller

    def request(self, line: str) -> str:
        return self.c.handle(line)
