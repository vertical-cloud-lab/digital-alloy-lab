"""The supervisor's steps for a scan controller that keeps permits and latched faults of its own and checks each list
against rules: the Pico 2 XY2-100 board (issue 549), after the system review of its board (issue 551: findings S3,
S4, S5, S11 and S12).

Each function is one call in the supervisor, and does nothing for a card without such a controller (an RTC card:
ScanCard.controller() returns None), so the supervisor calls them whatever card is fitted:

    check_program(sup, layers)   check_recipe(): before the purge, what the controller lacks that no purge gives it
                                 (a limits block, the host beat), then every layer against its list rules
    require_head(sup)            the head's PowerOK and TempOK, with the status frame's own reason in the fault
    before_emission(sup)         arm(), after the operator's presses and before the laser is touched: the scan head,
                                 the board's RESET and its PERMIT, a fault left from before, the controller's ARM
    laser_mode(sup, sta)         arm(), after configure() and before emission is enabled; and while armed
    load_list(sup, k, layer)     in place of scan.load_layer(): before it, the RESET prompt again if the permit
                                 dropped in the pause, a host watchdog trip of the pause cleared, and any other
                                 latched fault by its name (before_list)
    head_frames(sup, c, where)   at each of these looks and at stand_down(): a warning in the log when the
                                 controller's count of the head's failed status frames has risen
    start_list(sup, k)           in place of scan.start(): a refusal is a fault under its own name
    after_list(sup, k, row)      after each layer's wait: the fault and the end-of-list report
    cut_report(sup, row)         safe_stop(): the report of a list that a fault cut, for the layer's row
    stand_down(sup)              finish(), before the vent shuts the sample valve; and last in safe_stop()

None of this is a safety function. The board's permits and the firmware's checks protect the laser, the optics and
the build. People are protected by the interlock chain, which does not pass through the scan board or this code.
"""
from __future__ import annotations

import json
from typing import Iterable, Optional, Sequence

from .faults import Code, Fault
from .hw.interfaces import ScanCardError
from .states import S

RESET_TIMEOUT_S = 600.0                 # as the other operator prompts
INPUT_TEXT = {"o2": "the O2 analyzer's relay is open (IN1; LED D60)", "valve": "the sample valve is shut (IN2; LED D60)",
              "host": "the host beat is missing (IN4; LED D61)"}
CAUSE_TEXT = {"o2": "the O2 analyzer's relay opened", "valve": "the sample valve shut", "host": "the host beat stopped",
              "latch": "the latch cleared with its inputs true: the board's gate-on time limit, or RESET was never "
                       "pressed"}


def code_for(fault: str, cause: Sequence[str] = ()) -> Code:
    """The supervisor's code for a controller fault or refusal, so that its table's actions apply and the message
    carries the controller's own name for it."""
    if fault == "INTERLOCK":
        return Code.INTERLOCK_OPEN
    if fault in ("HEAD_STATUS", "HEAD"):
        return Code.SCANNER_FAULT
    if fault in ("LIMIT", "TOO_LONG"):           # a list its rules refuse: the code the check before the purge gives
        return Code.FIELD_LIMIT
    if fault == "PERMIT" and "o2" in cause:
        return Code.O2_HIGH
    return Code.RTC_ERROR


def cause_text(cause: Sequence[str]) -> str:
    return "; ".join(CAUSE_TEXT.get(k, k) for k in cause)


def describe(c: dict) -> str:
    """A controller state (or a layer report) in words: its fault, why, and anything else it noted."""
    parts = []
    if c.get("fault"):
        parts.append(f"fault {c['fault']}" + (f" ({cause_text(c['cause'])})" if c.get("cause") else ""))
    if c.get("note"):
        parts.append(c["note"])
    return "; ".join(parts) or "no fault"


def fault_from(c: dict, text: str, t: float, sup=None) -> Fault:
    return Fault(code_for(c.get("fault", ""), c.get("cause", ())), f"{text}: {describe(c)}{_in3_note(sup, c)}", t,
                 dict(controller_fault=c.get("fault", ""), cause=list(c.get("cause", ()))))


def _in3_note(sup, c: Optional[dict]) -> str:
    """The controller says its interlock input (IN3) is open while the supervisor's own SAFETY_OK input reads closed:
    the two come from the same relay, so the fault is in the wire to IN3 or in that input, and the note says so."""
    if sup is None or not c or not (c.get("fault") == "INTERLOCK" or c.get("safety_ok") is False):
        return ""
    try:
        closed = bool(sup.m.io.snapshot().get("SAFETY_OK"))      # read now: the last poll's may be from before
    except Exception:                                            # noqa: BLE001  (a note must not add a fault)
        return ""
    if not closed:
        return ""
    return (". The supervisor's own SAFETY_OK input reads closed, so look at the wire from the safety relay to the "
            "board's IN3, and at that input")


def refused(e: ScanCardError, text: str, c: Optional[dict], t: float) -> Fault:
    """A Fault for a command the controller refused, named by its refusal. A refusal that says only that a fault is
    latched (NAK FAULT, and the driver's own refusal to start a list on one, which has no name) takes the code of
    the fault the controller holds; a PERMIT refusal with no fault latched, that of the input the latch lacks."""
    c = c or {}
    refusal = getattr(e, "refusal", "")
    name = (c.get("fault") or refusal) if refusal in ("", "FAULT") else refusal
    cause = list(c.get("cause") or (c.get("waiting") or () if name == "PERMIT" else ()))
    more = f" ({describe(c)})" if c.get("fault") or c.get("note") else ""
    return Fault(code_for(name, cause), f"{text}: {e}{more}", t, dict(refusal=refusal))


def _refused(sup, e: ScanCardError, text: str, c: Optional[dict]) -> Fault:
    """refused(), with the IN3 note where the refusal is the controller's interlock input."""
    f = refused(e, text, c, sup.clock.now())
    if getattr(e, "refusal", "") == "INTERLOCK" or (c or {}).get("fault") == "INTERLOCK":
        f.message += _in3_note(sup, dict(c or {}, fault="INTERLOCK"))
    return f


def card_error(sup, err, t: float) -> Fault:
    """The periodic check found the card's error word set while a list runs: say what it is."""
    c = sup.m.scan.controller()
    if c is None:
        return Fault(Code.RTC_ERROR, f"RTC5 get_last_error = {err}", t)
    return fault_from(c, "the scan controller stopped the list", t, sup)


# ---------------------------------------------------------------------------------------------------- S12
HOST_BEAT_WAIT_S = 3.0                  # after connect(): the feeder's first feeds, the Pico's first edges, the board


def _untouched(sup) -> str:
    """The sentence a refusal before the purge ends on, and nothing where the run is past that point (build() called
    on a machine that startup() has already purged and heated). It speaks of this run: the machine may be hot and
    under argon from the run before (run(startup=False))."""
    return ". This run purged, heated and marked nothing" if sup.sm.state == S.IDLE else ""


def check_controller(sup, wait_s: float = HOST_BEAT_WAIT_S) -> None:
    """Before the purge, what the controller reports now that no purge will change. Both were named only at arm(),
    after the purge and the heating. No valid limits block in its flash: it will refuse to arm. No host beat on the
    board's IN4 a few seconds after connect(), where the driver started this program's beat: the board's permit
    can't be set. (The O2 relay and the sample valve are expected to be missing here: the purge is what makes
    them.)"""
    scan = sup.m.scan
    c = scan.controller()
    if c is None:
        return
    if c.get("limits_valid") is False:
        raise Fault(Code.RTC_ERROR, "the scan controller has no valid limits block in its flash, so it will refuse to "
                    "arm (NAK LIMITS): write one on the bench, with the board's SERVICE jumper fitted "
                    "(xy2-100/README.md)" + _untouched(sup), sup.clock.now())
    if "host" in c["waiting"] and not sup.wait_until(lambda: "host" not in scan.controller()["waiting"], wait_s,
                                                     poll=0.1):
        raise Fault(Code.RTC_ERROR, f"the scan board reports no host beat on IN4 (LED D61) {wait_s:.0f} s after this "
                    "program connected, so its permit can't be set and a RESET press would not take: check the beat "
                    "Pico, the wire from its pin to IN4, and the beat's settings (xy2-100/host-beat/README.md)"
                    + _untouched(sup), sup.clock.now(), dict(waiting=["host"]))


def use_timing(sup) -> None:
    """The program's own mirror timing on the card (its sky-writing, on the XY2-100 controller: ScanCard.use_program),
    before anything moves, heats or arms (check_program) and again before every list (load_list), so a list after a
    hold, or in a take-up, runs on it too. A program without it, or with timing the controller's limits don't allow,
    is refused by name: it never runs on the supervisor's RTC-style delays instead (PR 682 found those leave the
    ends of the lines unmelted)."""
    scan = sup.m.scan
    before = getattr(scan, "sky", None)
    before = dict(before) if isinstance(before, dict) else before
    why = scan.use_program(sup.prog)
    if why:
        raise Fault(Code.FIELD_LIMIT, f"the scan program {sup.prog.source} can't run on the scan controller: {why}"
                    + _untouched(sup), sup.clock.now(), dict(timing=why))
    sky = getattr(scan, "sky", None)
    if sky is not None and sky != before:
        sup.log.event("recipe", "SCAN_TIMING", f"the program's sky-writing: run-in {sky['run_in_s'] * 1e6:g} us, "
                      f"run-out {sky['run_out_s'] * 1e6:g} us, timelag {sky['timelag_s'] * 1e6:g} us (both laser "
                      "delays)", **sky)


def check_program(sup, layers: Iterable[int]) -> None:
    """Every layer of the program, as the supervisor will hand it to the card, against the controller's list rules,
    before the purge (S12). The controller checks each list again when it is loaded; this only moves the refusal
    from the first refused layer of a purged and heated build to the start. The layers are checked with the
    program's own timing (use_timing)."""
    scan = sup.m.scan
    check_controller(sup)
    use_timing(sup)
    bad, n = [], 0
    for k in layers:
        why = scan.layer_check(sup.prog.layer(k))
        n += 1
        if why:
            bad.append((k, why))
    if not bad:
        return
    rules = {}
    for _, why in bad:
        rules[why.split(" ")[0]] = rules.get(why.split(" ")[0], 0) + 1
    counts = ", ".join(f"{r} {c}" for r, c in sorted(rules.items()))
    k0, why0 = bad[0]
    for k, why in bad[:20]:
        sup.log.control_record(k, "scan controller rules", text="would be refused: " + why)
    raise Fault(Code.FIELD_LIMIT, f"the scan controller would refuse {len(bad)} of {n} layers ({counts}); the first is "
                f"layer {k0}: {why0}" + _untouched(sup), sup.clock.now(),
                dict(refused=len(bad), layers=n, first=k0, rules=rules))


# ---------------------------------------------------------------------------------------------------- S3
def require_head(sup, t: Optional[float] = None) -> None:
    """The scan head reports PowerOK and TempOK, in a status frame that is a head's (a missing or unpowered head
    reads nothing OK: hw/xy2.py head_status)."""
    hs = sup.m.scan.head_status()
    if not (hs.get("power") and hs.get("temp")):
        note = sup.m.scan.head_note()
        raise Fault(Code.SCANNER_FAULT, f"scan head status {hs}" + (f" ({note})" if note else ""),
                    sup.clock.now() if t is None else t)


def laser_mode(sup, sta: int, when: str = "before emission is enabled") -> None:
    """The laser's status word must show the control mode configure() asked for: modulation on, and analog power
    control on when the power comes from the scan controller's analog output (S3). Emission is not enabled otherwise."""
    off = sup.m.laser.mode_faults(sta)
    if off:
        raise Fault(Code.LASER_FAULT, f"laser STA {sta:#010x} {when}: " + "; ".join(off), sup.clock.now(),
                    dict(sta=sta))


# ---------------------------------------------------------------------------------------------------- S4, S5
def _prompt(sup, kind: str, text: str, cond, timeout: float) -> bool:
    """A prompt as Supervisor.ask() makes one (logged, handed to the operator, the loop polled while it waits), but
    returning whether the condition came true. Only the wait running out is this step's to name: a fault the poll
    raises meanwhile (the lid, the room's O2 alarm, an operator's stop) goes up under its own code, with that code's
    actions."""
    sup.log.event("prompt", kind, text)
    sup.operator(kind)
    return sup.wait_until(cond, timeout, poll=0.5)


def _ask_reset(sup, c: dict, where: str, timeout: float, at_arm: bool = False) -> None:
    """The board's permit latch sets only on a RESET press (SW2, or the button on J9) while its inputs hold. Wait
    for the inputs, ask for the press, wait for the PERMIT flag."""
    scan = sup.m.scan
    if c["waiting"]:
        lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"])
        if not _prompt(sup, "scan_permit_inputs", f"{where}: the scan board's permit can't be set yet: {lacking}",
                       lambda: not scan.controller()["waiting"], timeout):
            c = scan.controller()
            lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"])
            code = Code.O2_TIMEOUT if "o2" in c["waiting"] else Code.RTC_ERROR
            raise Fault(code, f"{where}: the scan board's permit can't be set: {lacking}, for {timeout:.0f} s",
                        sup.clock.now(), dict(waiting=list(c["waiting"])))
    # Between layers the prompt says what the permit was lost to. At arming a cause is the last run's (logged at
    # connect as SCAN_OLD_FAULT): no layer of this run has been scanned
    why = (f" The permit was lost since the last layer: {cause_text(c['cause'])}."
           if c.get("cause") and not at_arm else "")
    # The button a person can reach is the station's (the board's own SW2 and its LED D62 are inside its box)
    if not _prompt(sup, "scan_reset", f"{where}: press PERMIT RESET at the station (on the bench: SW2 on the scan "
                   f"controller board).{why} Press it only when you know why the permit is off",
                   lambda: scan.controller()["permit"], timeout):
        c = scan.controller()
        lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"]) or "its inputs are true: RESET was not pressed"
        raise Fault(Code.RTC_ERROR, f"{where}: the scan board's PERMIT did not set ({lacking}); operator prompt "
                    f"'scan_reset' not answered in {timeout:.0f} s", sup.clock.now(), dict(waiting=list(c["waiting"])))


def head_frames(sup, c: Optional[dict], where: str) -> None:
    """Log a rise in the controller's count of the head's status frames that failed its check (the review's F23;
    firmware 2.0.4). The controller stops on the first such frame its 1 ms poll sees, and the poll sees about one
    frame in a hundred, so a count that rises while lists still run to their end is the early sign of a STATUS line
    that will end a build. A warning only: the controller's own fault is what stops a list."""
    if not c or c.get("head_bad_frames") is None:
        return
    last = getattr(sup, "_scan_head_seen", None)
    sup._scan_head_seen = (c["head_frames"], c["head_bad_frames"])
    if last is None:
        return
    bad = (c["head_bad_frames"] - last[1]) & 0xFFFFFFFF
    if bad:
        n = (c["head_frames"] - last[0]) & 0xFFFFFFFF
        sup.log.event("warning", "SCAN_HEAD_FRAMES", f"{where}: {bad} of the {n} status frames the scan controller "
                      f"read from the head since its last look failed its check (the last one: {c['head_last_bad']})."
                      " The controller stops on the first such frame its 1 ms poll sees", failed=bad, frames=n)


def _make_ready(sup, where: str, at_arm: bool, timeout: float) -> None:
    scan = sup.m.scan
    c = scan.controller()
    if c is None:
        return
    head_frames(sup, c, where)
    now = sup.clock.now
    if c["busy"]:
        raise Fault(Code.RTC_ERROR, f"{where}: the scan controller is still running a list", now())
    if c["fault"] and not at_arm:
        if c["fault"] == "PERMIT" and c["permit"]:
            # The review's F24. As designed the latch sets only on a RESET press, and this program has asked for
            # none since the permit dropped. It can't tell a press nobody asked for from a latch that set itself
            # (the review's case: a button or wire stuck on, and a dip of the field supply), so it says so, in the
            # log and to the operator, and goes on.
            sup.log.event("warning", "SCAN_PERMIT", f"{where}: the scan board's permit dropped in the pause: "
                          f"{describe(c)}. It reads set again, and this program asked for no RESET press",
                          cause=list(c["cause"]), set_again=True)
            sup.log.event("prompt", "scan_permit_no_press", f"{where}: the scan board's permit came back with no "
                          "RESET press asked for; if nobody pressed PERMIT RESET, its button or wire is stuck on. "
                          f"The permit was lost since the last layer: {cause_text(c['cause']) or 'no cause recorded'}."
                          " This program goes on: it clears the controller's fault and arms it again next")
            sup.operator("scan_permit_no_press")
        elif c["fault"] == "PERMIT":
            sup.log.event("warning", "SCAN_PERMIT", f"{where}: the scan board's permit dropped in the pause: "
                          f"{describe(c)}. The board's RESET is needed again", cause=list(c["cause"]))
        elif c["fault"] == "HOST_TIMEOUT":
            # Its cause is over by now (this program is talking to the controller), no list was running, and the
            # board's own permit for the host is the beat on IN4, not this watchdog. In a list the same stall cuts
            # the layer, and after_list() ends the build on it.
            sup.log.event("warning", "SCAN_HOST_TIMEOUT", f"{where}: the scan controller's host watchdog tripped in "
                          "the pause (fault HOST_TIMEOUT): this program or its link sent it nothing for longer than "
                          "the watchdog's time while it was armed and idle. No list was running. The fault is "
                          "cleared and the controller armed again; in a list the same stall cuts the layer short")
        else:
            raise fault_from(c, f"{where}: the scan controller latched a fault in the pause", now(), sup)
    if not c["permit"]:
        _ask_reset(sup, c, where, timeout, at_arm)
        c = scan.controller()
    did = []
    if c["fault"]:
        try:
            scan.reset_fault()
        except ScanCardError as e:
            raise _refused(sup, e, f"{where}: the scan controller will not clear its {c['fault']} fault, whose "
                           "cause is still there", c) from None
        did.append(f"cleared its {describe(c)}")
        c = scan.controller()
    if not c["armed"]:
        try:
            scan.arm()
        except ScanCardError as e:
            raise _refused(sup, e, f"{where}: the scan controller refused to arm", scan.controller()) from None
        did.append("armed")
    if did:
        sup.log.event("scan", "CONTROLLER_READY", f"{where}: scan controller {', '.join(did)}; PERMIT set")


def before_emission(sup, timeout: float = RESET_TIMEOUT_S) -> None:
    """arm(), after the operator's SAFETY RESET and LASER START and before the laser is configured or emission
    enabled: the scan head first (S3), then the board's RESET and PERMIT (S4), a fault left by the last run or the
    last hold cleared, and the controller armed (S5). A refusal is reported here, by name, with the laser still off."""
    require_head(sup)
    _make_ready(sup, "arming", True, timeout)


def before_list(sup, k: int, timeout: float = RESET_TIMEOUT_S) -> None:
    """Before a layer's list is loaded: if the board's permit dropped in the pause since the last layer (an O2 rise
    the supervisor waited out, the valve, the host beat), ask for RESET again and re-arm; if it dropped and reads
    set again with no press asked for, say so and go on (the review's F24); if only the controller's host watchdog
    tripped (this program stalled with no list running), log it, clear it and re-arm; any other fault the
    controller latched in the pause is raised by its name (S4, S5)."""
    _make_ready(sup, f"layer {k}", False, timeout)


def load_list(sup, k: int, layer) -> dict:
    """before_list(), then the layer's list loaded, on the program's own timing (use_timing); a refusal by the card
    is a fault under its own name."""
    before_list(sup, k)
    use_timing(sup)
    try:
        return sup.m.scan.load_layer(layer, sup.cfg.laser)
    except ScanCardError as e:
        raise _refused(sup, e, f"layer {k}: the scan card did not take the list", _state(sup)) from None


def start_list(sup, k: int) -> None:
    try:
        sup.m.scan.start()
    except ScanCardError as e:
        raise _refused(sup, e, f"layer {k}: the scan card did not start the list", _state(sup)) from None


def _state(sup) -> Optional[dict]:
    """The controller's state for a refusal's message, or None if it can't be read (the refusal was a dead link)."""
    try:
        return sup.m.scan.controller()
    except ScanCardError:
        return None


# ---------------------------------------------------------------------------------------------------- S11
def _report(sup, k: int, row: Optional[dict]) -> Optional[dict]:
    """The controller's end-of-list report, into the layer's row and the log."""
    rep = sup.m.scan.layer_report()
    if rep is None:
        return None
    if row is not None:
        row["scan_end"] = 1.0 if rep["end"] == "END" else 0.0
        row["scan_frames"] = float(rep["frames"])
        row["scan_frames_planned"] = float(rep["planned"])
    text = (f"layer {k}: the controller's report: {rep['end']}, {rep['frames']} of {rep['planned']} frames, "
            f"gate on in {rep['gate_frames']}, longest gate {rep['gate_longest_s'] * 1e3:.2f} ms")
    sup.log.event("list", "REPORT", text, **{key: rep[key] for key in ("end", "fault", "cause", "frames", "planned",
                                                                       "gate_frames", "gate_longest_s", "underruns")})
    return rep


def cut_report(sup, row: dict) -> None:
    """safe_stop(), for a layer whose list was started and whose report was not read, because a fault ended the wait
    (the supervisor's own 0.2 s check, or any other fault while the list ran): how far the list got goes in the
    layer's row and the log as it does for every other layer. Never raises: it runs in the path that must finish."""
    if "t_scan_start" not in row or "scan_end" in row:
        return
    try:
        stop_again(sup)                  # first: the report of a list that still runs would say RUNNING
        _report(sup, int(row["layer"]), row)
    except Exception as e:               # noqa: BLE001  (a dead link: the row is logged without the report)
        sup.log.event("warning", "SCAN_REPORT", f"layer {row['layer']}: the scan controller's report of the list "
                      f"that was cut was not read: {e!r}")


def after_list(sup, k: int, row: Optional[dict] = None) -> Optional[dict]:
    """After a layer's wait: the controller's end-of-list report (S11). "Not busy" also follows a list the
    controller cut short, so the layer counts as scanned only if its report says END, with every planned frame sent
    and no fault of its own. The report goes in the layer's row and the log.

    A fault the controller latched after the list's last frame (a permit lost in the moment before this read) is
    not the layer's: the layer is complete, the fault is logged here, and the next layer's start deals with it as
    with any fault of the pause (before_list: the RESET prompt for a lost permit, the fault's own name otherwise)."""
    scan = sup.m.scan
    rep = _report(sup, k, row)
    if rep is None:
        return None
    c = scan.controller()
    head_frames(sup, c, f"layer {k}")
    if rep["end"] == "END" and rep["frames"] == rep["planned"] and not rep["fault"]:
        if c["fault"]:
            sup.log.event("warning", "SCAN_FAULT_AFTER_END", f"layer {k}: the list ran to its END, and the controller "
                          f"has latched a fault since: {describe(c)}. The layer is complete", fault=c["fault"],
                          cause=list(c["cause"]))
        return rep
    what = dict(fault=rep["fault"] or c["fault"], cause=rep["cause"] or c["cause"], note=c.get("note", ""),
                safety_ok=c.get("safety_ok", True))
    raise fault_from(what, f"layer {k}: the scan controller cut the list short ({rep['end']} after {rep['frames']} of "
                     f"{rep['planned']} frames); the layer is not complete", sup.clock.now(), sup)


# ---------------------------------------------------------------------------------------------------- S5
def at_connect(sup) -> None:
    """connect(), after the driver's open(): the fault the controller held from before this run, in the log. open()
    clears it where its cause is gone (it has to, to configure the controller and park the beam), and a HEAD_STATUS,
    UNDERRUN, WATCHDOG_RESET or HW fault of the last run then left no trace anywhere. One whose cause is still there
    (PERMIT before the purge, INTERLOCK) stays latched, and arming deals with it by name."""
    boot = getattr(sup.m.scan, "boot", None)
    if not boot:
        return
    if boot.get("armed") or boot.get("busy"):
        # Its host watchdog disarms a controller that hears nothing for its timeout (250 ms), so one found armed was
        # sent a packet a moment ago: by another program that has its port, or by one that ended just before this
        sup.log.event("warning", "SCAN_FOUND_ARMED", "the scan controller was found "
                      + ("running a list" if boot.get("busy") else "armed") + " at connect. Its host watchdog "
                      "disarms it when no packet comes, so something sent it one within that time: another program "
                      "that has its port open, or one that ended a moment ago without its stop sequence. This "
                      "program stopped and disarmed it")
    # STOPPED is the mark of a STOP command (every stop sequence sends one), not a fault of the controller's own
    if not boot.get("fault") or boot["fault"] == "STOPPED":
        return
    then = ("Its cause is gone: cleared at connect" if boot.get("cleared") else
            "Its cause is still there, so it stays latched: arming clears it, or names it with the laser still off")
    sup.log.event("warning", "SCAN_OLD_FAULT", f"the scan controller held a fault from before this run: "
                  f"{describe(boot)}. {then}", fault=boot["fault"], cause=list(boot.get("cause") or ()),
                  cleared=bool(boot.get("cleared")))


def stop_list(sup) -> None:
    """safe_stop()'s first step: STOP to the scan card. To a controller with a driver that can, one try only: a
    controller that has stopped answering would otherwise hold EMOFF, the stages and the heaters back for all of the
    driver's retries (1.0 s by default). If that one try is not answered, STOP is owed: stop_again() sends it with
    every retry once the other steps are done."""
    scan = sup.m.scan
    once = getattr(scan, "stop_once", None)
    if once is None:
        scan.stop()
        return
    try:
        once()
    except Exception:
        sup._scan_stop_owed = True
        raise


def stop_again(sup) -> None:
    """The STOP that stop_list() owes, with the driver's retries: before the cut layer's report is read, and before
    the controller is disarmed. Without it STOP went out once in the whole stop sequence, and a controller that
    missed that one packet was left running its list, armed, at the end of the run."""
    if getattr(sup, "_scan_stop_owed", False):
        sup._scan_stop_owed = False
        sup.m.scan.stop()


def stand_down(sup) -> None:
    """Disarm the controller: before finish() shuts the sample valve for the vent, and in safe_stop(). Disarmed, a
    permit that drops latches no fault, so the next run does not start on one (S5). Never raises: it runs in the
    paths that must finish."""
    scan = sup.m.scan
    try:
        stop_again(sup)                  # owed by safe_stop()'s one-try STOP, if no layer's report asked for it first
        c = scan.controller()
        if c is None:
            return
        head_frames(sup, c, "at the end of the run")
        if c["busy"]:                    # a list still runs all the same
            scan.stop()
        scan.disarm()
    except Exception as e:               # noqa: BLE001  (safe_stop goes on whatever a dead link raises)
        sup.log.event("warning", "SCAN_DISARM", f"the scan controller was not disarmed: {e!r}")
    try:
        record(sup)
    except Exception as e:               # noqa: BLE001
        sup.log.event("warning", "SCAN_RECORD", f"the scan controller's record was not written again: {e!r}")


def record(sup) -> None:
    """The build file's record of the controller, written again as the armed time ends. connect() writes it before
    the host beat's first feed, so the beat's counts and worst gaps over the build are only known here. They are
    also logged, with the figure to read before choosing a shorter stale_s. Nothing is asked of the controller."""
    prov = getattr(sup.m.scan, "provenance", None)
    if prov is None or "scan_controller" not in sup.log.attrs:      # no such record, or connect() never wrote one
        return
    p = prov()
    sup.log.attrs["scan_controller"] = json.dumps(p, default=str)
    hb = p.get("host_beat")
    if hb:
        sup.log.event("scan", "HOST_BEAT", f"the host beat up to here: {hb.get('fed')} feeds, {hb.get('withheld')} "
                      f"periods withheld, {hb.get('errors')} not sent; the longest gap between two check-ins with the "
                      f"controller armed {hb.get('worst_checkin_gap_armed_s', 0.0):.2f} s (feeds stop after "
                      f"{hb.get('stale_s', 0.0):.1f} s), between two feeds {hb.get('worst_feed_gap_s', 0.0):.2f} s "
                      f"(the lease is {hb.get('lease_ms')} ms)",
                      **{k: v for k, v in hb.items() if isinstance(v, (int, float))})
