"""The supervisor's steps for a scan controller that keeps permits and latched faults of its own and checks each list
against rules: the Pico 2 XY2-100 board (issue 549), after the system review of its board (issue 551: findings S3,
S4, S5, S11 and S12).

Each function is one call in the supervisor, and does nothing for a card without such a controller (an RTC card:
ScanCard.controller() returns None), so the supervisor calls them whatever card is fitted:

    check_program(sup, layers)   check_recipe(): every layer against the controller's list rules, before the purge
    require_head(sup)            the head's PowerOK and TempOK, with the status frame's own reason in the fault
    before_emission(sup)         arm(), after the operator's presses and before the laser is touched: the scan head,
                                 the board's RESET and its PERMIT, a fault left from before, the controller's ARM
    laser_mode(sup, sta)         arm(), after configure() and before emission is enabled; and while armed
    load_list(sup, k, layer)     in place of scan.load_layer(): before it, the RESET prompt again if the permit
                                 dropped in the pause, and any other latched fault by its name (before_list)
    start_list(sup, k)           in place of scan.start(): a refusal is a fault under its own name
    after_list(sup, k, row)      after each layer's wait: the fault and the end-of-list report
    stand_down(sup)              finish(), before the vent shuts the sample valve; and safe_stop()

None of this is a safety function. The board's permits and the firmware's checks protect the laser, the optics and
the build. People are protected by the interlock chain, which does not pass through the scan board or this code.
"""
from __future__ import annotations

from typing import Iterable, Optional, Sequence

from .faults import Code, Fault
from .hw.interfaces import ScanCardError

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


def fault_from(c: dict, text: str, t: float) -> Fault:
    return Fault(code_for(c.get("fault", ""), c.get("cause", ())), f"{text}: {describe(c)}", t,
                 dict(controller_fault=c.get("fault", ""), cause=list(c.get("cause", ()))))


def refused(e: ScanCardError, text: str, c: Optional[dict], t: float) -> Fault:
    """A Fault for a command the controller refused, named by its refusal."""
    more = f" ({describe(c)})" if c and (c.get("fault") or c.get("note")) else ""
    return Fault(code_for(getattr(e, "refusal", ""), (c or {}).get("cause", ())), f"{text}: {e}{more}", t,
                 dict(refusal=getattr(e, "refusal", "")))


def card_error(sup, err, t: float) -> Fault:
    """The periodic check found the card's error word set while a list runs: say what it is."""
    c = sup.m.scan.controller()
    if c is None:
        return Fault(Code.RTC_ERROR, f"RTC5 get_last_error = {err}", t)
    return fault_from(c, "the scan controller stopped the list", t)


# ---------------------------------------------------------------------------------------------------- S12
def check_program(sup, layers: Iterable[int]) -> None:
    """Every layer of the program, as the supervisor will hand it to the card, against the controller's list rules,
    before the purge (S12). The controller checks each list again when it is loaded; this only moves the refusal
    from the first refused layer of a purged and heated build to the start."""
    scan = sup.m.scan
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
                f"layer {k0}: {why0}. Nothing was purged, heated or marked", sup.clock.now(),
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
def _ask_reset(sup, c: dict, where: str, timeout: float) -> None:
    """The board's permit latch sets only on a RESET press (SW2, or the button on J9) while its inputs hold. Wait
    for the inputs, ask for the press, wait for the PERMIT flag."""
    scan = sup.m.scan
    if c["waiting"]:
        lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"])
        sup.log.event("prompt", "scan_permit_inputs", f"{where}: the scan board's permit can't be set yet: {lacking}")
        if not sup.wait_until(lambda: not scan.controller()["waiting"], timeout, poll=0.5):
            c = scan.controller()
            lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"])
            code = Code.O2_TIMEOUT if "o2" in c["waiting"] else Code.RTC_ERROR
            raise Fault(code, f"{where}: the scan board's permit can't be set: {lacking}, for {timeout:.0f} s",
                        sup.clock.now(), dict(waiting=list(c["waiting"])))
    try:
        sup.ask("scan_reset", "Press RESET on the scan controller board (its PERMIT LED, D62, is off)",
                lambda: scan.controller()["permit"], timeout)
    except Fault as f:
        c = scan.controller()
        lacking = "; ".join(INPUT_TEXT.get(k, k) for k in c["waiting"]) or "its inputs are true: RESET was not pressed"
        raise Fault(Code.RTC_ERROR, f"{where}: the scan board's PERMIT did not set ({lacking}); {f.message}",
                    sup.clock.now(), dict(waiting=list(c["waiting"]))) from None


def _make_ready(sup, where: str, at_arm: bool, timeout: float) -> None:
    scan = sup.m.scan
    c = scan.controller()
    if c is None:
        return
    now = sup.clock.now
    if c["busy"]:
        raise Fault(Code.RTC_ERROR, f"{where}: the scan controller is still running a list", now())
    if c["fault"] and not at_arm:
        if c["fault"] != "PERMIT":
            raise fault_from(c, f"{where}: the scan controller latched a fault in the pause", now())
        sup.log.event("warning", "SCAN_PERMIT", f"{where}: the scan board's permit dropped in the pause: "
                      f"{describe(c)}. The board's RESET is needed again", cause=list(c["cause"]))
    if not c["permit"]:
        _ask_reset(sup, c, where, timeout)
        c = scan.controller()
    did = []
    if c["fault"]:
        try:
            scan.reset_fault()
        except ScanCardError as e:
            raise refused(e, f"{where}: the scan controller will not clear its {c['fault']} fault, whose cause is "
                          "still there", c, now()) from None
        did.append(f"cleared its {describe(c)}")
        c = scan.controller()
    if not c["armed"]:
        try:
            scan.arm()
        except ScanCardError as e:
            raise refused(e, f"{where}: the scan controller refused to arm", scan.controller(), now()) from None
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
    the supervisor waited out, the valve, the host beat), ask for RESET again and re-arm; any other fault the
    controller latched in the pause is raised by its name (S4, S5)."""
    _make_ready(sup, f"layer {k}", False, timeout)


def load_list(sup, k: int, layer) -> dict:
    """before_list(), then the layer's list loaded; a refusal by the card is a fault under its own name."""
    before_list(sup, k)
    try:
        return sup.m.scan.load_layer(layer, sup.cfg.laser)
    except ScanCardError as e:
        raise refused(e, f"layer {k}: the scan card did not take the list", sup.m.scan.controller(),
                      sup.clock.now()) from None


def start_list(sup, k: int) -> None:
    try:
        sup.m.scan.start()
    except ScanCardError as e:
        raise refused(e, f"layer {k}: the scan card did not start the list", sup.m.scan.controller(),
                      sup.clock.now()) from None


# ---------------------------------------------------------------------------------------------------- S11
def after_list(sup, k: int, row: Optional[dict] = None) -> Optional[dict]:
    """After a layer's wait: the controller's fault and its end-of-list report (S11). "Not busy" also follows a list
    the controller cut short, so the layer counts as scanned only if the report says END, with every planned frame
    sent and no fault latched. The report goes in the layer's row and the log."""
    scan = sup.m.scan
    rep = scan.layer_report()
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
    c = scan.controller()
    if rep["end"] == "END" and rep["frames"] == rep["planned"] and not rep["fault"] and not c["fault"]:
        return rep
    what = dict(fault=rep["fault"] or c["fault"], cause=rep["cause"] or c["cause"], note=c.get("note", ""))
    raise fault_from(what, f"layer {k}: the scan controller cut the list short ({rep['end']} after {rep['frames']} of "
                     f"{rep['planned']} frames); the layer is not complete", sup.clock.now())


# ---------------------------------------------------------------------------------------------------- S5
def stand_down(sup) -> None:
    """Disarm the controller: before finish() shuts the sample valve for the vent, and in safe_stop(). Disarmed, a
    permit that drops latches no fault, so the next run does not start on one (S5). Never raises: it runs in the
    paths that must finish."""
    scan = sup.m.scan
    try:
        if scan.controller() is None:
            return
        scan.disarm()
    except Exception as e:               # noqa: BLE001  (safe_stop goes on whatever a dead link raises)
        sup.log.event("warning", "SCAN_DISARM", f"the scan controller was not disarmed: {e!r}")
