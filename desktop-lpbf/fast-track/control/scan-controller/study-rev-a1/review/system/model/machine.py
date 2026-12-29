"""A small model of FT-1 around the scan controller board: who switches what, and when the laser can give light.

It is a logic-level model, not a circuit simulation. Each rule below is my reading of a file, named beside it. The
parts it does not know (how this laser answers with modulation off, what the head's status line does unpowered) are
switches in `World`, so every result can be rerun under the other answer.

Three questions are put to it (run.py):
  1. Start-up in every order of the ordinary actions: which orders reach marking, which stop, and is there light
     nobody asked for on the way?
  2. Each fault from a running layer or from the armed pause between layers: how long can light last, where is the
     beam, which mechanism ends it, and what is left if that mechanism is taken away?
  3. From each fault's end state: the shortest list of actions that gets the machine marking again.

Sources (branches as fetched 2026-12-25):
  board      control/scan-controller/design/spec.md sections 2, 3, 3a, 4, 5, 6 and sim/spice/README.md (the times)
  firmware   PR 556: control/xy2-100/firmware/core/xy2_core.c (xy2_poll, ARM, RESET_FAULT, idle_frame), pico/main.c
  driver     PR 556: control/ftctl/hw/xy2.py (open, start, arm, _beat, head_status)
  supervisor PR 556: control/ftctl/supervisor.py (connect, startup, arm, build, safe_stop, _check)
  chain      control/ftctl/interlock.py and PR 500's install/safety-pl.md (G9SE-201: outputs off within 15 ms; the
             laser's diode power off within 500 ms of its loops opening; it needs START after they close)
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Dict, List, Optional, Tuple

INF = float("inf")


@dataclass(frozen=True)
class World:
    """What is assumed about parts nobody has tested yet, and which fixes are in."""
    laser_gates: bool = True        # modulation mode is on: light needs the gate input high
    analog_rules: bool = True       # external analog control is on: power follows AOUT
    dark_at_0V: bool = True         # gate high and AOUT at 0 V gives no light (the laser's sheet stops at 1 V = 10 %)
    open_gate_dark: bool = True     # an unplugged gate input reads low
    fw_head: str = "off"            # firmware head check: "off" (mask 0, as PR 556 ships), "stuck" (all ones or all
    #                                 zeros refused whatever the mask), "mask" (the bench has set the mask)
    beat: str = "none"              # host beat on IN4: "none" (no source, as planned today), "loop" (toggled by the
    #                                 supervisor's own loop), "free" (a thread or PWM that runs on when the loop hangs)
    sup_reset_prompt: bool = False  # the supervisor asks for the board's RESET and waits for the permit
    sup_mode_check: bool = False    # the supervisor confirms modulation and analog control before EMON
    jp2: bool = False               # T_max jumper fitted (the long limit)
    sup_clears_faults: bool = False # the supervisor sends RESET_FAULT again once SAFETY RESET and the board's RESET are
    #                                 done (PR 556 sends it only in open(), before the purge), and DISARMs before it vents


@dataclass(frozen=True)
class St:
    # supplies and cables
    v24: bool = False        # the cabinet's 24 V: the board's J1, the field signals, the valves, the G9SE
    host_pwr: bool = False   # the computer that runs the supervisor
    laser_ac: bool = False   # the laser's mains and key
    head_15v: bool = False   # the scan head's +/-15 V
    usb: bool = True         # Pico to host
    j2: bool = True          # DB-25 to the head
    j3: bool = True          # gate and 0-10 V to the laser
    j4: bool = True          # O2, valve, SAFETY_OK and host beat into the board
    # the safety chain and the laser's own supply
    devices: bool = False    # E-stop released, lids closed, key on, temperature switches closed
    g9se: bool = False       # safety outputs closed (both laser interlock loops closed)
    ps: bool = False         # laser main supply active: loops closed, then START
    emon: bool = False       # emission enabled over RS-232
    laser_fault: bool = False
    # gas
    o2_low: bool = False     # box under the analyzer's alarm set point (its relay closed)
    valve: bool = False      # TRACE_SAMPLE open
    # head
    head_fault: bool = False     # the head reports a fault in its status bits (over-temperature, supply out of range)
    link_fault: bool = False     # frames leave the Pico but do not reach the mirrors, and the status word still looks good
    # controller: the Pico's firmware and the board's stored bits
    fw: str = "off"          # off, boot, idle, armed, list, fault, hung0 (core 0 stuck: core 1 runs the list on),
    #                          hung1 (core 1 stuck: the queued blocks run out and the frames stop)
    fw_fault: str = ""       # INTERLOCK, PERMIT, HW, HEAD, HOST, WDT, STOPPED
    gate: bool = False       # the list's gate bit, now
    moving: bool = False     # the list's positions are changing
    sync_ok: bool = False    # U10, frame watchdog
    hb_ok: bool = False      # U12, firmware watchdog
    latch: bool = False      # U56, permit latch
    # supervisor (ftctl)
    sup: str = "none"        # none, purge, heat, arm, ready, scan, hung, stopped
    sup_fault: str = ""
    reset_asked: bool = False
    stale: bool = False      # the host's serial handle is dead (the Pico re-enumerated, or the cable was pulled): the
    #                          driver does not reopen it (xy2.py SerialLink), so only a new run talks to the board again
    beat_dead: bool = False  # the host-beat source or its wire has failed


# ---------------------------------------------------------------------------------------------- derived signals
def logic_on(s: St) -> bool:
    """The Pico and the 3.3 V logic run from the buck OR from USB (spec.md section 1: D3 into VSYS, OR-ed with VBUS)."""
    return s.v24 or (s.usb and s.host_pwr)


def frames(s: St) -> bool:
    """Core 1 sends frames whenever the firmware runs, armed or not (main.c core1_main; idle_frame)."""
    return logic_on(s) and s.fw in ("idle", "armed", "list", "fault", "hung0")


def hb(s: St) -> bool:
    """GP9 toggles only while core 0 runs and core 1's frame count advances (main.c tick)."""
    return logic_on(s) and s.fw in ("idle", "armed", "list", "fault")


def arm_hw(s: St) -> bool:
    return logic_on(s) and s.sync_ok and s.hb_ok


def p1(s: St) -> bool:
    return s.v24 and s.j4 and s.o2_low and s.valve


def sup_alive(s: St) -> bool:
    return s.host_pwr and s.sup in ("purge", "heat", "arm", "ready", "scan")


def beat(s: St, w: World) -> bool:
    if w.beat == "none" or s.beat_dead or not (s.j4 and s.host_pwr):
        return False
    if w.beat == "free":
        return s.sup in ("purge", "heat", "arm", "ready", "scan", "hung")
    return sup_alive(s)


def in3(s: St) -> bool:
    """SAFETY_OK into the board: the G9SE's auxiliary output through J4."""
    return s.v24 and s.j4 and s.g9se


def laser_pg(s: St) -> bool:
    return s.v24            # the LASER and HEAD domains hang on the buck's +5V, not on USB


def head_word(s: St) -> str:
    """What the firmware reads on STATUS. Unplugged, unpowered or with the board's head side dead it is all ones
    (design.py R21, R22, U32); a head that reports a fault clears its bits."""
    if not (s.v24 and s.j2 and s.head_15v):
        return "stuck"
    return "bad" if s.head_fault else "ok"


def head_ok_fw(s: St, w: World) -> bool:
    hw_ = head_word(s)
    return True if w.fw_head == "off" else (hw_ != "stuck" if w.fw_head == "stuck" else hw_ == "ok")


def usb_ok(s: St) -> bool:
    return (s.usb and s.host_pwr and logic_on(s) and not s.stale
            and s.fw in ("idle", "armed", "list", "fault", "hung1"))


def usb_packets(s: St) -> bool:
    """The driver's heartbeat thread is a daemon: it keeps sending STATUS while the process lives, loop hung or not."""
    return usb_ok(s) and s.sup in ("purge", "heat", "arm", "ready", "scan", "hung")


def in_list(s: St) -> bool:
    """A list's frames are (or were last) on the pins. With core 0 stuck, core 1 runs the list on (xy2_next_frame is
    core 1's); with core 1 stuck the pins hold the last block's levels until the board's watchdogs act."""
    return s.fw in ("list", "hung0", "hung1") and s.gate


def gate_out(s: St) -> bool:
    return s.v24 and arm_hw(s) and s.latch and in_list(s)


def aout_on(s: St) -> bool:
    """0-10 V above zero: only inside a list (idle_frame sends code 0), and only while ARM holds the clamp open."""
    return s.v24 and arm_hw(s) and (s.fw == "list" or in_list(s))


def light(s: St, w: World) -> bool:
    if not (s.laser_ac and s.ps and s.emon) or s.laser_fault:
        return False
    if w.laser_gates:
        g = gate_out(s) if s.j3 else (not w.open_gate_dark)
    else:
        g = True
    if w.analog_rules:
        p = (aout_on(s) and s.j3) or not w.dark_at_0V
    else:
        p = True             # a stored set point, worst case
    return g and p


def mirrors_follow(s: St) -> bool:
    return s.v24 and s.j2 and s.head_15v and not s.head_fault and not s.link_fault and frames(s)


def beam(s: St) -> str:
    if not (s.v24 and s.j2 and s.head_15v) or s.head_fault:
        return "loose"                   # the mirrors are not held: where they point is not known
    if s.link_fault or not frames(s):
        return "still"
    return "moving" if (s.fw in ("list", "hung0") and s.moving) else "still"


def asked(s: St) -> bool:
    """Light the supervisor and the firmware both mean to give right now."""
    return s.sup == "scan" and in_list(s)


# ---------------------------------------------------------------------------------------------- automatic reactions
# name, group, worst-case delay in seconds, condition, effect. Times: sim/spice/README.md (simulated) for the board;
# xy2_core.c and main.c for the firmware (1 ms poll, 250 ms host timeout, 100 ms watchdog); interlock.py for the
# G9SE (15 ms); supervisor.py and config.py for the supervisor (0.05 s poll, 0.2 s status reads, 3 x 0.25 s retries).
@dataclass(frozen=True)
class Mech:
    name: str
    group: str
    delay: float
    cond: Callable[[St, World], bool]
    act: Callable[[St, World], St]


def _fault(s: St, why: str) -> St:
    return replace(s, fw="fault", fw_fault=s.fw_fault or why, gate=False, moving=False)


def _safe_stop(s: St, why: str) -> St:
    """supervisor.safe_stop: scan.stop, then EMOFF, then the rest. Each step is tried even if one fails."""
    t = replace(s, sup="stopped", sup_fault=s.sup_fault or why)
    if usb_ok(t) and t.fw in ("armed", "list"):
        t = _fault(t, "STOPPED")
    if t.laser_ac:
        t = replace(t, emon=False)
    return t


def _wdt(s: St, w: World) -> St:
    """The RP2350 watchdog resets the chip: it comes back disarmed with WATCHDOG_RESET latched, and USB re-enumerates."""
    return replace(s, fw="fault", fw_fault="WDT", gate=False, moving=False, stale=s.sup != "none")


def restart(s: St) -> St:
    """The Pico restarts (a glitch on RUN, its 3.3 V regulator browning out, a reflash). Its pins float, the frames
    and the heartbeat stop, and USB re-enumerates. The board's permit latch is not tied to the Pico's reset: it keeps
    its state."""
    return replace(s, fw="boot", fw_fault="", gate=False, moving=False, stale=s.sup != "none")


def _armed(s: St) -> bool:
    return s.sup in ("ready", "scan")


MECHS: List[Mech] = [
    # the board, in hardware
    Mech("board: logic unpowered", "board", 0.0,
         lambda s, w: not logic_on(s) and (s.sync_ok or s.hb_ok or s.latch or s.fw != "off"),
         lambda s, w: replace(s, sync_ok=False, hb_ok=False, latch=False, fw="off", fw_fault="", gate=False,
                              moving=False, stale=s.sup != "none")),
    Mech("board: frame watchdog", "board", 38e-6, lambda s, w: s.sync_ok and not frames(s),
         lambda s, w: replace(s, sync_ok=False)),
    Mech("board: firmware watchdog", "board", 6.1e-3, lambda s, w: s.hb_ok and not hb(s),
         lambda s, w: replace(s, hb_ok=False)),
    Mech("board: frames seen again", "board", 20e-6, lambda s, w: not s.sync_ok and frames(s),
         lambda s, w: replace(s, sync_ok=True)),
    Mech("board: heartbeat seen again", "board", 2e-3, lambda s, w: not s.hb_ok and hb(s),
         lambda s, w: replace(s, hb_ok=True)),
    Mech("board: O2 and valve permit", "board", 201e-6, lambda s, w: s.latch and not p1(s),
         lambda s, w: replace(s, latch=False)),
    Mech("board: host-beat permit", "board", 0.333, lambda s, w: s.latch and not beat(s, w),
         lambda s, w: replace(s, latch=False)),
    Mech("board: dwell limit", "board", 0.134, lambda s, w: s.latch and not w.jp2 and gate_out(s) and not s.moving,
         lambda s, w: replace(s, latch=False)),
    Mech("board: dwell limit (JP2 fitted)", "board", 0.574,
         lambda s, w: s.latch and w.jp2 and gate_out(s) and not s.moving, lambda s, w: replace(s, latch=False)),
    # the firmware, PR 556 (xy2_poll runs only while armed or running a list)
    Mech("firmware: SAFETY_OK low", "firmware", 2e-3,
         lambda s, w: s.fw in ("armed", "list") and logic_on(s) and not in3(s), lambda s, w: _fault(s, "INTERLOCK")),
    Mech("firmware: permit low", "firmware", 2e-3,
         lambda s, w: s.fw in ("armed", "list") and logic_on(s) and not s.latch, lambda s, w: _fault(s, "PERMIT")),
    Mech("firmware: ARM or laser side low", "firmware", 2e-3,
         lambda s, w: s.fw in ("armed", "list") and logic_on(s) and not (arm_hw(s) and laser_pg(s)),
         lambda s, w: _fault(s, "HW")),
    Mech("firmware: head status", "firmware", 2e-3,
         lambda s, w: s.fw in ("armed", "list") and logic_on(s) and not head_ok_fw(s, w), lambda s, w: _fault(s, "HEAD")),
    Mech("firmware: host silent", "firmware", 0.252,
         lambda s, w: s.fw in ("armed", "list") and logic_on(s) and not usb_packets(s), lambda s, w: _fault(s, "HOST")),
    Mech("firmware: chip watchdog", "firmware", 0.1, lambda s, w: s.fw in ("hung0", "hung1") and logic_on(s), _wdt),
    Mech("firmware: started again", "firmware", 1.0, lambda s, w: s.fw == "boot" and logic_on(s),
         lambda s, w: replace(s, fw="idle")),
    # the safety chain: nothing here passes through the board
    Mech("chain: safety relay opens", "chain", 0.015, lambda s, w: s.g9se and not (s.devices and s.v24),
         lambda s, w: replace(s, g9se=False)),
    # PR 500's install/safety-pl.md section 1: relay off within 15 ms, then the laser's diode power off within 500 ms
    # of its loops opening (1,000 ms with one loop failed)
    Mech("chain: laser's interlock loops open", "chain", 0.5, lambda s, w: s.ps and not (s.g9se and s.laser_ac),
         lambda s, w: replace(s, ps=False, emon=False)),
    # the supervisor
    Mech("supervisor: SAFETY_OK low", "supervisor", 0.05, lambda s, w: sup_alive(s) and _armed(s) and not s.g9se,
         lambda s, w: _safe_stop(s, "INTERLOCK_OPEN")),
    Mech("supervisor: laser supply dropped", "supervisor", 0.05, lambda s, w: sup_alive(s) and _armed(s) and not s.ps,
         lambda s, w: _safe_stop(s, "LASER_FAULT")),
    Mech("supervisor: laser status", "supervisor", 0.2, lambda s, w: sup_alive(s) and _armed(s) and s.laser_fault,
         lambda s, w: _safe_stop(s, "LASER_FAULT")),
    Mech("supervisor: O2 reading", "supervisor", 0.05, lambda s, w: sup_alive(s) and s.sup == "scan" and not s.o2_low,
         lambda s, w: _safe_stop(s, "O2_HIGH")),
    Mech("supervisor: head status", "supervisor", 0.25,
         lambda s, w: sup_alive(s) and s.sup == "scan" and usb_ok(s) and head_word(s) != "ok",
         lambda s, w: _safe_stop(s, "SCANNER_FAULT")),
    # supervisor.wait_until tests "not busy" every 0.05 s and reads the controller's fault only every 0.2 s, so about
    # three aborts in four are taken for the end of the layer and found at the next layer's start(), one recoat later
    # (10 s here: an estimate)
    Mech("supervisor: controller fault, found at the next layer's start", "supervisor", 10.0,
         lambda s, w: sup_alive(s) and s.sup == "scan" and usb_ok(s) and s.fw == "fault",
         lambda s, w: _safe_stop(s, "CONTROLLER_FAULT")),
    Mech("supervisor: controller silent", "supervisor", 1.0,
         lambda s, w: sup_alive(s) and s.sup == "scan" and not usb_ok(s), lambda s, w: _safe_stop(s, "LINK_LOST")),
]
LIST_END = Mech("(the list runs out: not a protection)", "program", 60.0, lambda s, w: s.fw == "list" and logic_on(s),
                lambda s, w: replace(s, fw="armed", gate=False, moving=False,
                                     sup="ready" if s.sup == "scan" and sup_alive(s) else s.sup))
MECHS.append(LIST_END)
MECH_NAMES = [m.name for m in MECHS]


def settle(s: St, w: World, off: Tuple[str, ...] = (), watch: Optional[Callable[[St, World], bool]] = None,
           horizon: float = 3600.0):
    """Let the automatic reactions run, earliest first. Returns the end state, the trace [(t, name)], and how long
    `watch` stayed true from t = 0 (INF if it is still true at the end)."""
    t = 0.0
    pending: Dict[str, float] = {}
    trace: List[Tuple[float, str]] = []
    bad_until = 0.0 if (watch and not watch(s, w)) else None
    for _ in range(200):
        for m in MECHS:
            if m.name in off:
                continue
            if m.cond(s, w):
                pending.setdefault(m.name, t + m.delay)
            else:
                pending.pop(m.name, None)
        if not pending:
            break
        name = min(pending, key=lambda k: (pending[k], MECH_NAMES.index(k)))
        t = pending.pop(name)
        if t > horizon:
            break
        m = MECHS[MECH_NAMES.index(name)]
        s = m.act(s, w)
        trace.append((t, name))
        if watch and bad_until is None and not watch(s, w):
            bad_until = t
    else:
        raise RuntimeError("the reactions did not settle")
    if watch and bad_until is None:
        bad_until = INF
    return s, trace, bad_until


# ---------------------------------------------------------------------------------------------- ordinary actions
def _boot(s: St) -> St:
    """Firmware start: disarmed, gate forced low, frames and heartbeat running (main.c main)."""
    return replace(s, fw="idle", fw_fault="", gate=False, moving=False) if logic_on(s) and s.fw == "off" else s


def a_cab_on(s, w):
    return _boot(replace(s, v24=True)) if not s.v24 else None


def a_cab_off(s, w):
    return replace(s, v24=False) if s.v24 else None


def a_host_on(s, w):
    return _boot(replace(s, host_pwr=True)) if not s.host_pwr else None


def a_host_off(s, w):
    return replace(s, host_pwr=False, sup="none", sup_fault="", reset_asked=False) if s.host_pwr else None


def a_laser_on(s, w):
    return replace(s, laser_ac=True) if not s.laser_ac else None


def a_laser_off(s, w):
    return replace(s, laser_ac=False) if s.laser_ac else None


def a_head_on(s, w):
    return replace(s, head_15v=True) if not s.head_15v else None


def a_head_off(s, w):
    return replace(s, head_15v=False) if s.head_15v else None


def a_close(s, w):
    return replace(s, devices=True) if not s.devices else None


def a_open(s, w):
    return replace(s, devices=False) if s.devices else None


def a_safety_reset(s, w):
    return replace(s, g9se=True) if (s.devices and s.v24 and not s.g9se) else None


def a_laser_start(s, w):
    return replace(s, ps=True) if (s.g9se and s.laser_ac and not s.ps) else None


def a_board_reset(s, w):
    """U56 sets only while every permit holds (spec.md 3a)."""
    return replace(s, latch=True) if (logic_on(s) and p1(s) and beat(s, w) and not s.latch) else None


def _clearable(s: St) -> bool:
    """RESET_FAULT is refused for INTERLOCK while SAFETY_OK is low and for PERMIT while the permit is low
    (xy2_core.c, case XY2_RESET_FAULT)."""
    return not (s.fw_fault == "INTERLOCK" and not in3(s)) and not (s.fw_fault == "PERMIT" and not s.latch)


def a_prog_start(s, w):
    """supervisor.run: connect(), then the purge. connect() needs the controller and the laser to answer, stops and
    clears the controller, and switches every output off, TRACE_SAMPLE included."""
    if not s.host_pwr or s.sup not in ("none", "stopped"):
        return None
    t = replace(s, sup="purge", sup_fault="", reset_asked=False, stale=False)
    if not usb_ok(t):
        return replace(t, sup="stopped", sup_fault="controller not answering at connect")
    if t.fw in ("armed", "list"):
        t = _fault(t, "STOPPED")
    if t.fw == "fault" and _clearable(t):
        t = replace(t, fw="idle", fw_fault="")
    if not t.laser_ac:
        return replace(t, sup="stopped", sup_fault="laser not answering at connect")
    return replace(t, valve=False, o2_low=t.o2_low)


def t_purge(s, w):
    """Time passes in the purge: the sample valve opens, the box falls under the analyzer's set point and then the
    start threshold. Needs the cabinet's 24 V (valves, analyzer)."""
    if s.sup != "purge" or not sup_alive(s) or not s.v24:
        return None
    return replace(s, valve=True, o2_low=True, sup="heat")


def t_heat(s, w):
    """Heat and home finish; arm() begins."""
    return replace(s, sup="arm") if (s.sup == "heat" and sup_alive(s)) else None


def t_arm(s, w):
    """supervisor.arm: waits for SAFETY RESET and LASER START, then configure(), EMON, the head check."""
    if s.sup != "arm" or not sup_alive(s):
        return None
    if not (s.g9se and s.ps):
        return None                          # still at a prompt
    if w.sup_mode_check and not (w.laser_gates and w.analog_rules):
        return _safe_stop(s, "laser not in modulation and analog mode")
    t = replace(s, emon=True)
    if not usb_ok(t):
        return _safe_stop(t, "controller not answering at arm")
    if head_word(t) != "ok":
        return _safe_stop(t, "SCANNER_FAULT at arm")
    if w.sup_reset_prompt and not t.latch:
        return replace(t, reset_asked=True) if not t.reset_asked else None     # waits at the new prompt, laser enabled
    if w.sup_clears_faults and t.fw == "fault" and _clearable(t):
        t = replace(t, fw="idle", fw_fault="")
    return replace(t, sup="ready")


def t_prompt_timeout(s, w):
    if s.sup == "arm" and sup_alive(s) and (not (s.g9se and s.ps) or (w.sup_reset_prompt and s.reset_asked and not s.latch)):
        return _safe_stop(s, "operator prompt not answered")
    return None


def t_layer(s, w):
    """The next layer's scan: driver.start() refuses on a latched fault, sends ARM if needed, then EXECUTE."""
    if s.sup != "ready" or not sup_alive(s):
        return None
    if not usb_ok(s):
        return _safe_stop(s, "controller not answering at start")
    if s.fw == "fault":
        return _safe_stop(s, f"controller fault {s.fw_fault} at start")
    if s.fw == "idle":
        why = ("INTERLOCK" if not in3(s) else "PERMIT" if not s.latch else "HEAD" if not head_ok_fw(s, w) else
               "HW" if not (arm_hw(s) and laser_pg(s)) else "")
        if why:
            return _safe_stop(s, f"ARM refused: {why}")
    return replace(s, fw="list", gate=True, moving=True, sup="scan")


def t_list_end(s, w):
    if s.sup == "scan" and s.fw == "list" and sup_alive(s):
        return replace(s, fw="armed", gate=False, moving=False, sup="ready")
    return None


def t_finish(s, w):
    """supervisor.finish with vent_after_build (the default): EMOFF, cool down, then TRACE_SAMPLE shut and the box
    vented to air. PR 556 never disarms the controller; the fix sends DISARM first."""
    if s.sup != "ready" or not sup_alive(s):
        return None
    t = replace(s, emon=False, sup="stopped", sup_fault="")
    if w.sup_clears_faults and usb_ok(t) and t.fw == "armed":
        t = replace(t, fw="idle")
    return replace(t, valve=False, o2_low=False)


def a_pico_restart(s, w):
    """Unplug the Pico's USB and switch the cabinet's 24 V off and on (or press RUN inside the box): clears any fault."""
    return replace(restart(s), fw="idle") if (logic_on(s) and s.fw == "fault") else None


STARTUP_ACTIONS = {
    "cabinet 24 V on": a_cab_on, "host on": a_host_on, "laser mains and key on": a_laser_on,
    "head +/-15 V on": a_head_on, "lid closed, key on": a_close, "SAFETY RESET": a_safety_reset,
    "LASER START": a_laser_start, "board RESET": a_board_reset, "start the program": a_prog_start,
    "(time) purge done": t_purge, "(time) heat and home done": t_heat, "(time) arming steps run": t_arm,
    "(time) first scan starts": t_layer, "(time) a prompt times out": t_prompt_timeout,
}
RECOVERY_ACTIONS = dict(STARTUP_ACTIONS, **{"restart the Pico": a_pico_restart})
