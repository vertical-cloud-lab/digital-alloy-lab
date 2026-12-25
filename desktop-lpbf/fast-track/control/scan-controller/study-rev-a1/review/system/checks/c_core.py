"""Second check of findings S2, S4 and S5, and of "a layer the controller aborts looks finished", on the firmware's
own C core (PR 556's `xy2-100/firmware/core/xy2_core.c`), built for the host by that branch's own test harness
(`xy2-100/firmware/test/`), with that branch's host driver (`ftctl/hw/xy2.py`) talking to it.

    python c_core.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The folder is copied to a temporary directory first, so the build leaves nothing in the checkout it was read from.
What this shows is what the C code does with the inputs it is given. It says nothing about the board, the PIO, USB
or timing on the Pico: no hardware is involved. An all-ones status word is what the board hands the firmware when
the head is unplugged or unpowered (the board's spec and PROTOCOL.md section 2.1).
"""
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="ccore_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl")
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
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

ALL_ONES = 0xFFFFF
GOOD = 0xD8                       # the harness's own default "healthy" word
prog = synthetic(80)
out = {}


def make(dev, **kw):
    cfg = Config()
    kw.setdefault("heartbeat_hz", 0)
    kw.setdefault("reply_timeout_s", 0.02)
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, **kw)
    card.open()
    return card, cfg


def name(code):
    return xy2.FAULT_NAMES.get(code, code)


def gate_frames(dev):
    fr = dev.list_frames()
    return int((fr["gate"] > 0).sum()), int(len(fr))


def run_to_end(card, limit=200000):
    for _ in range(limit):
        if not card.busy():
            return True
    return False


# ---- S2: the head check with the mask at its default, 0
def s2_from_start(mask):
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    dev.head_raw = ALL_ONES                       # no head, or head unpowered
    card, cfg = make(dev, status_mask=mask)
    card.load_layer(prog.layer(0), cfg.laser)
    try:
        card.start()
    except xy2.Nak as e:
        return dict(status_mask=hex(mask), arm_and_execute="refused: NAK " + xy2.NAK_NAMES.get(e.code, str(e.code)))
    st = card.status()
    ended = run_to_end(card)
    on, total = gate_frames(dev)
    return dict(status_mask=hex(mask), arm_and_execute="accepted", head_ok_flag=bool(st["flags"] & xy2.FL_HEAD_OK),
                list_ran_to_its_end=ended, frames_in_list=total, frames_with_gate_on=on,
                fault_after=name(card.status()["fault"]))


def s2_mid_list(mask, dead_word):
    dev = xy2core.CoreDevice(ticks_per_status=200)          # 2 ms of frames per status request
    card, cfg = make(dev, status_mask=mask)
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    for _ in range(10):                                     # 20 ms into the list
        card.busy()
    on_before, n_before = gate_frames(dev)
    dev.set_inputs(head_raw=dead_word)                      # the head dies; the firmware's next 1 ms poll sees it
    st = card.status()
    ended = run_to_end(card)
    on_after, n_after = gate_frames(dev)
    return dict(status_mask=hex(mask), status_word_after_the_head_died=hex(dead_word),
                fault_right_after=name(st["fault"]), still_busy_right_after=bool(st["flags"] & xy2.FL_BUSY),
                frames_with_gate_on_after_the_head_died=on_after - on_before, list_frames_after=n_after - n_before,
                fault_at_the_end=name(card.status()["fault"]))


out["S2 head dead from the start"] = [s2_from_start(0), s2_from_start(0xC0)]
out["S2 head dies 20 ms into a list"] = [s2_mid_list(0, ALL_ONES), s2_mid_list(0, 0x00), s2_mid_list(0xC0, ALL_ONES),
                                         s2_mid_list(0xC0, 0x00)]


# ---- S4: nobody presses the board's RESET (the firmware's permit input stays false)
def s4():
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    dev.permit = False
    card, cfg = make(dev)
    card.load_layer(prog.layer(0), cfg.laser)
    try:
        card.start()
        return dict(start="accepted")
    except xy2.Xy2Error as e:
        return dict(start="refused", error=str(e), armed=bool(card.status()["flags"] & xy2.FL_ARMED))


out["S4 no RESET press"] = s4()


# ---- S5 at the driver: a layer ends, the valve shuts for the vent, the next program starts
def s5_driver():
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    card, cfg = make(dev)
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    run_to_end(card)
    r = dict(armed_after_the_last_layer=bool(card.status()["flags"] & xy2.FL_ARMED))
    dev.set_inputs(permit=False, valve_open=False)          # finish(): the sample valve shuts, the latch clears
    r["fault_after_the_valve_shut"] = name(card.status()["fault"])
    try:
        card.reset_fault()
        r["reset_fault_with_the_valve_shut"] = "accepted"
    except xy2.Nak as e:
        r["reset_fault_with_the_valve_shut"] = "refused: NAK " + xy2.NAK_NAMES.get(e.code, str(e.code))
    card2 = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card2.open()                                            # the next run's connect(), valve still shut
    r["fault_after_the_next_open"] = name(card2.status()["fault"])
    dev.set_inputs(permit=True, valve_open=True)            # purge done, valve open, RESET pressed
    card2.load_layer(prog.layer(0), cfg.laser)
    try:
        card2.start()
        r["first_layer_of_the_next_run"] = "started"
    except xy2.Xy2Error as e:
        r["first_layer_of_the_next_run"] = "refused: " + str(e)
    return r


out["S5 at the driver"] = s5_driver()


# ---- a list the controller aborts: what the host's "not busy" test sees
def aborted_layer():
    dev = xy2core.CoreDevice(ticks_per_status=200)
    card, cfg = make(dev)
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    for _ in range(10):
        card.busy()
    dev.set_inputs(permit=False)                            # an O2 trip, a host-beat gap or a dwell trip
    busy = card.busy()
    rep = card.report()
    return dict(busy_right_after_the_abort=busy, fault=name(card.status()["fault"]), report_end_code=rep["end"],
                report_end_code_of_a_normal_end=1, frames_run=rep.get("ticks"), frames_planned=card.last_run["ticks"])


out["aborted layer"] = aborted_layer()


# ---- S5 with the whole supervisor: two builds back to back, the permit tied to the sample valve
def two_builds():
    cfg = Config()
    clock = SimClock()
    sleep = clock.sleep
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2core.CoreDevice(clock=clock.now)
    dev.set_inputs(permit=False, valve_open=False)
    beat = {"scan": None}

    def tick(dt):                                           # the driver's 20 Hz STATUS thread, in simulated time
        while dt > 0:
            step = min(dt, 0.1)
            sleep(step)
            dt -= step
            s = beat["scan"]
            if s is not None and s.st is not None and dev.armed:
                s.status()
    clock.sleep = tick
    res = []
    for tag in ("first", "second, controller not restarted"):
        m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
        beat["scan"] = m.scan
        sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="s5c_")), clock), clock)
        set_out = sup.set_out

        def tied(n, on, set_out=set_out):
            set_out(n, on)
            if n == "TRACE_SAMPLE":
                dev.set_inputs(permit=bool(on), valve_open=bool(on))
        sup.set_out = tied
        before = name(dev.fault)
        s = sup.run([0, 1])
        beat["scan"] = None
        f = s.get("fault") or {}
        res.append(dict(build=tag, controller_fault_before=before, result=s["result"], fault=f.get("code"),
                        message=f.get("message"), layers_done=s.get("layers_done"),
                        controller_fault_after=name(dev.fault)))
    return res


try:
    out["S5 with the supervisor, on the C core"] = two_builds()
except Exception as e:                                       # noqa: BLE001
    out["S5 with the supervisor, on the C core"] = "did not run: %r" % (e,)

# ---- a layer the controller aborts, seen by the whole supervisor: is it logged as finished?
def aborted_layer_supervisor(k, layer_to_hit=0, layers=(0, 1)):
    """Drop the permit k supervisor steps (50 ms each) after layer `layer_to_hit` starts scanning."""
    cfg = Config()
    clock = SimClock()
    sleep = clock.sleep
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2core.CoreDevice(clock=clock.now)
    dev.set_inputs(permit=False, valve_open=False)
    state = dict(scan=None, lists_seen=0, was_running=False, steps=0, dropped_at=None)

    def tick(dt):
        while dt > 0:
            step = min(dt, 0.05)
            sleep(step)
            dt -= step
            s_ = state["scan"]
            if s_ is not None and s_.st is not None and dev.armed:
                s_.status()
            running = dev.run_list != 0
            if running and not state["was_running"]:
                state["lists_seen"] += 1
                state["steps"] = 0
            state["was_running"] = running
            if running and state["dropped_at"] is None and state["lists_seen"] == layer_to_hit + 1:
                state["steps"] += 1
                if state["steps"] == k:
                    dev.set_inputs(permit=False)             # the board's latch clears: O2, the host beat or the dwell limit
                    state["dropped_at"] = clock.now()
    clock.sleep = tick
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    state["scan"] = m.scan
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="abort_")), clock), clock)
    set_out = sup.set_out

    def tied(n, on):
        set_out(n, on)
        if n == "TRACE_SAMPLE" and state["dropped_at"] is None:
            dev.set_inputs(permit=bool(on), valve_open=bool(on))
    sup.set_out = tied
    s_ = sup.run(list(layers))
    f = s_.get("fault") or {}
    rows = [dict(layer=r.get("layer"), complete=bool(r.get("complete"))) for r in sup.log.layers]
    return dict(permit_dropped_steps_into_the_scan=k, layer_hit=layer_to_hit, dropped=state["dropped_at"] is not None,
                result=s_["result"], fault=f.get("code"), message=f.get("message"), layers_logged_complete=s_.get("layers_done"),
                layer_rows=rows)


try:
    cases = [aborted_layer_supervisor(k) for k in range(1, 9)]
    last = [aborted_layer_supervisor(k, layer_to_hit=1) for k in range(1, 9)]
    out["aborted layer, whole supervisor: first of two layers"] = cases
    out["aborted layer, whole supervisor: last layer"] = last
    out["aborted layer, counts"] = dict(
        first_layer_logged_complete=sum(1 for c in cases if c["layer_rows"] and c["layer_rows"][0]["complete"]),
        first_layer_cases=len(cases),
        last_layer_build_reported_complete=sum(1 for c in last if c["result"] == "complete"),
        last_layer_cases=len(last))
except Exception as e:                                       # noqa: BLE001
    import traceback
    out["aborted layer, whole supervisor"] = "did not run: %r\n%s" % (e, traceback.format_exc()[-600:])


# ---- S2 with the whole supervisor: the head dies k steps into a layer, mask 0. How long does the gate stay on?
def head_dies_supervisor(k, mask=0):
    cfg = Config()
    clock = SimClock()
    sleep = clock.sleep
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2core.CoreDevice(clock=clock.now)
    dev.set_inputs(permit=False, valve_open=False)
    state = dict(scan=None, was_running=False, steps=0, died_at=None, on_at_death=None, lists=0)

    def tick(dt):
        while dt > 0:
            step = min(dt, 0.05)
            sleep(step)
            dt -= step
            s_ = state["scan"]
            if s_ is not None and s_.st is not None and dev.armed:
                s_.status()
            running = dev.run_list != 0
            if running and not state["was_running"]:
                state["lists"] += 1
                state["steps"] = 0
            state["was_running"] = running
            if running and state["died_at"] is None and state["lists"] == 1:
                state["steps"] += 1
                if state["steps"] == k:
                    state["on_at_death"] = gate_frames(dev)[0]
                    dev.set_inputs(head_raw=ALL_ONES)
                    state["died_at"] = clock.now()
    clock.sleep = tick
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, status_mask=mask)
    state["scan"] = m.scan
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="head_")), clock), clock)
    set_out = sup.set_out

    def tied(n, on):
        set_out(n, on)
        if n == "TRACE_SAMPLE":
            dev.set_inputs(permit=bool(on), valve_open=bool(on))
    sup.set_out = tied
    s_ = sup.run([0, 1])
    f = s_.get("fault") or {}
    on_end = gate_frames(dev)[0]
    more = None if state["on_at_death"] is None else on_end - state["on_at_death"]
    return dict(head_died_steps_into_the_scan=k, status_mask=hex(mask), result=s_["result"], fault=f.get("code"),
                message=(f.get("message") or "")[:120], gate_on_frames_after_the_head_died=more,
                gate_on_ms_after_the_head_died=None if more is None else round(more * xy2.TICK * 1000, 1))


try:
    a_ = [head_dies_supervisor(k) for k in range(1, 9)]
    b_ = [head_dies_supervisor(k, mask=0xC0) for k in (1, 4)]
    out["S2 with the supervisor: head dies mid-layer, mask 0"] = a_
    out["S2 with the supervisor: head dies mid-layer, mask 0xC0"] = b_
    ms = [c["gate_on_ms_after_the_head_died"] for c in a_ if c["gate_on_ms_after_the_head_died"] is not None]
    out["S2 with the supervisor, gate-on time after the head died, mask 0 (ms)"] = dict(min=min(ms), max=max(ms))
except Exception as e:                                       # noqa: BLE001
    import traceback
    out["S2 with the supervisor"] = "did not run: %r\n%s" % (e, traceback.format_exc()[-600:])


text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
