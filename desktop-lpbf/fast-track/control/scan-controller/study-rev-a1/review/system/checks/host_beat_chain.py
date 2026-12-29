"""The host beat chain that PR 556 added for finding S1 (commit a12107f5), tried from the machine's side.

    python host_beat_chain.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The chain: the supervisor's poll() checks in; a feeder sends the spare Pico "F400" every 0.1 s while the last
check-in is younger than 2 s; the Pico beats at 50 Hz while its lease lasts; the board's P2 is true while a falling
edge arrived within its window; the latch needs P2.

This uses PR 556's own test rig (tests/xy2rig.py: its supervisor on the simulated machine, its Python model of the
controller, the Pico's program run on the simulated clock, and the board's latch as logic) for cases its tests do
not have:

- case 1: two program runs in a row on the chain, three layers each.
- case 2: a step in each layer that keeps the supervisor's loop busy for X seconds. Here it is the camera's
  capture(), which the layer loop calls twice a layer and which has no real driver yet; a slow log write or a
  planner would do the same. The operator presses RESET whenever asked.
- case 3: the same with nobody at the machine after the first press.
- case 4: the supervisor's loop hangs 0.3 s into a list (the tests' case), with the board's window at its shortest
  and its longest (162 and 333 ms, simulated on PR 653): how long the list ran on after the hang.
- case 5: the beat Pico is unplugged 0.3 s into a list; then a new program run with it still unplugged.
- case 6: the device on the beat's port is not the beat Pico.

Nothing here is measured. The rig steps time in 0.1 s, so times are good to about that.
"""
import json
import pathlib
import sys
import tempfile

sys.dont_write_bytecode = True
control = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(control))
sys.path.insert(0, str(control / "tests"))

import xy2rig  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

# As PR 556's tests: each list runs about 4 s, and its longest gate (59 ms) is under the round beds' 67.7 ms limit
# (since 2fd579e2 the controller refuses the 20 mm square the tests used before, whose contour holds the gate 99 ms).
prog = synthetic(3, size=12.0, hatch=0.03)


def rig(**kw):
    return xy2rig.XyRig(prog, tempfile.mkdtemp(prefix="host_beat_chain_"), "fake", beat=True, **kw)


def outcome(r, extra=None):
    f = r.summary.get("fault") or {}
    d = dict(result=r.summary.get("result"), layers_logged_complete=sum(1 for row in r.log.layers if row["complete"]),
             fault_code=f.get("code"), fault_message=f.get("message"),
             reset_prompts=r.prompts.count("scan_reset"),
             presses=[dict(t=round(t, 1), took=took) for t, took in r.presses],
             permit_dropped_warnings=len(r.events("warning", "SCAN_PERMIT")),
             pico_leases_run_out=r.pico.beat.expired,
             worst_checkin_gap_s=round(r.beat.worst_checkin_gap_s, 2))
    if hasattr(r.beat, "worst_checkin_gap_armed_s"):             # kept apart since PR 556's 6a848ab6 (F22)
        d["worst_checkin_gap_armed_s"] = round(r.beat.worst_checkin_gap_armed_s, 2)
    d.update(extra or {})
    return d


class SlowCamera:
    """capture() keeps the supervisor's thread for `seconds`: no polls, so no check-ins."""

    def __init__(self, r, seconds):
        self.r, self.seconds, self.calls = r, seconds, 0

    def capture(self, tag, layer):
        self.calls += 1
        self.r.clock.sleep(self.seconds)
        return None


def attempt(fn):
    try:
        return fn()
    except Exception as e:                                         # noqa: BLE001
        return dict(raised=type(e).__name__, text=str(e))


def case1():
    r = rig()
    out = []
    for _ in range(2):
        r.run([0, 1, 2])
        out.append(outcome(r))
        r.clock.sleep(1.0)                                         # the program has not closed the driver: the loop
        out[-1]["beating_1s_after_the_last_poll"] = bool(r.host_beat)   # has only stopped polling
        r.clock.sleep(3.0)
        out[-1]["beating_4s_after_the_last_poll"] = bool(r.host_beat)
    return out


def case2(seconds, press_once=False):
    r = rig()
    cam = SlowCamera(r, seconds)
    r.m.camera = cam
    if press_once:
        plain = r.operator

        def operator(kind):
            plain(kind)
            if kind == "scan_reset":
                r.press_reset = False                              # nobody there for the next one
        r.operator = operator
    t0 = r.clock.now()
    r.run([0, 1, 2])
    return outcome(r, dict(blocking_step_s=seconds, blocking_calls=cam.calls, run_took_s=round(r.clock.now() - t0, 1)))


def case4(window_s):
    xy2rig.P2_WINDOW_S = window_s
    try:
        r = rig()
        r.hang_in_layer(1, 0.3, 8.0)
        r.run([0, 1])
        rep = r.scan.layer_report()
        ran = rep["frames"] * xy2.TICK
        return outcome(r, dict(board_window_s=window_s, list_end=rep["end"], list_planned_s=round(rep["planned"] * xy2.TICK, 2),
                               list_ran_s=round(ran, 2), ran_on_after_the_hang_s=round(ran - 0.3, 2)))
    finally:
        xy2rig.P2_WINDOW_S = 0.162


def case5():
    r = rig()
    r.in_layer(1, 0.3, lambda rg: setattr(rg.pico, "unplugged", True))
    r.run([0, 1])
    rep = r.scan.layer_report()
    ran = rep["frames"] * xy2.TICK
    first = outcome(r, dict(list_end=rep["end"], list_ran_s=round(ran, 2), ran_on_after_the_unplug_s=round(ran - 0.3, 2),
                            feeder_write_errors=r.beat.errors))
    second = attempt(lambda: (r.run([0]), outcome(r))[1])
    return dict(unplugged_0_3_s_into_layer_1=first, next_program_run_still_unplugged=second)


def case6():
    class Other:
        def write(self, data):
            pass

        def readline(self):
            return b""

        def close(self):
            pass
    r = rig()
    r.beat.link = Other()
    return attempt(lambda: (r.run([0]), outcome(r))[1])


def case7():
    """Something else drives IN4 from before the program starts: the bring-up kit's bench beat left on J4, or a
    shorted input. The rig has had a switch for that since PR 556's 6a848ab6 (the review's F17)."""
    r = rig()
    if not hasattr(r, "other_beat"):
        return dict(not_run="this head's rig has no other source for IN4")
    r.other_beat = True
    r.step()
    r.run([0, 1])
    return outcome(r, dict(purge_started="PURGE" in [e["code"] for e in r.events("state")],
                           feeds_sent=r.beat.fed, lists_run=len(r.dev.executed), prompts=list(r.prompts)))


def case8():
    """What that check is for: the other source appears after the program's start-up check (so the check cannot see
    it), and the supervisor's loop then hangs 0.3 s into layer 1's list."""
    r = rig()
    if not hasattr(r, "other_beat"):
        return dict(not_run="this head's rig has no other source for IN4")
    r.in_layer(0, 0.3, lambda rg: setattr(rg, "other_beat", True))
    r.hang_in_layer(1, 0.3, 8.0)
    r.run([0, 1])
    rep = r.scan.layer_report()
    ran = rep["frames"] * xy2.TICK
    return outcome(r, dict(list_end=rep["end"], list_planned_s=round(rep["planned"] * xy2.TICK, 2),
                           list_ran_s=round(ran, 2), ran_on_after_the_hang_s=round(ran - 0.3, 2)))


res = {
    "case 1: two runs in a row": attempt(case1),
    "case 2: a step that blocks the loop in each layer, RESET pressed whenever asked":
        [attempt(lambda s=s: case2(s)) for s in (0.5, 1.0, 1.5, 2.0, 2.3, 2.6, 3.0, 5.0)],
    "case 3: the same, nobody there after the first press":
        [attempt(lambda s=s: case2(s, press_once=True)) for s in (2.0, 3.0)],
    "case 4: the loop hangs 0.3 s into a list": [attempt(lambda w=w: case4(w)) for w in (0.162, 0.333)],
    "case 5: the beat Pico unplugged": attempt(case5),
    "case 6: another device on the beat's port": attempt(case6),
    "case 7: something else drives IN4 from before the start": attempt(case7),
    "case 8: something else drives IN4 from layer 0 on, and the loop hangs 0.3 s into layer 1's list": attempt(case8),
}
text = json.dumps(res, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
