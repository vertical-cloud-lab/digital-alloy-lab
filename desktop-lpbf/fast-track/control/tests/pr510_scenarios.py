"""Hold, resume and take-up on the joined control program: PR 510's supervisor with this branch's XY2-100 driver,
controller calls and test rig (the board's permit latch as logic). Run in a process of its own by
tests/test_xy2_pr510.py (it was written for the temporary joined tree of the retired tests/pr510_join.py, whose package
was also called `ftctl`):

    python pr510_scenarios.py <the control folder> <out.json> [fake] [core]

The cases are the system review's (study-rev-a1/review/system/checks/hold_resume.py), with the operator pressing
the board's RESET whenever the supervisor asks for it. No hardware is involved, and none of this is a safety
function.
"""
import json
import pathlib
import sys
import tempfile

dest = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(dest))
sys.path.insert(0, str(dest / "tests"))

import xy2rig  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

PROG = synthetic(80)
LAYERS = [0, 1, 2, 3]


def make(kind, hold, **kw):
    cfg = Config()
    cfg.hold.enabled = hold
    r = xy2rig.XyRig(PROG, pathlib.Path(tempfile.mkdtemp(prefix="pr510_")), kind, cfg=cfg, **kw)
    r.w.auto_resume_s = 200.0                      # the simulated operator asks for the resume 200 s into every hold
    return r


def run(r, layers=LAYERS, **kw):
    sup = r.supervisor()
    r.w.resume_hooks[:] = [sup.request_resume]
    r.summary = sup.run(list(layers), finish=False, **kw)
    return result(r)


def result(r):
    s = r.summary
    f = s.get("fault") or {}
    rows = [[int(x["layer"]), int(bool(x.get("complete"))), int(bool(x.get("held"))), int(bool(x.get("redo"))),
             None if x.get("scan_end") is None else int(x["scan_end"])] for x in r.log.layers]
    frames = [int(len(r.dev.list_frames(i))) for i in range(len(r.dev.executed))] if hasattr(r.dev, "list_frames") \
        else None
    ev = r.log.events               # the heater and hold events from the first hold's fault to its resume
    first = [i for i, e in enumerate(ev) if e["kind"] == "fault" and e.get("data", {}).get("held")]
    last = [i for i, e in enumerate(ev) if (e["kind"], e["code"]) == ("hold", "RESUME")]
    in_hold = ev[first[0]:last[0]] if first and last else []
    return dict(result=s["result"], fault=f.get("code"), message=(f.get("message") or "")[:300] or None,
                layers_done=s.get("layers_done"), final_state=s.get("final_state"),
                holds=[dict(layer=h.get("layer"), code=h.get("code"), message=(h.get("message") or "")[:200],
                            next_layer=h.get("next_layer")) for h in s.get("holds", [])],
                rows=rows, frames_per_list=frames, lists_run=len(r.dev.executed),
                controller_fault=r.controller_fault(), controller_armed=bool(r.dev.armed), latch=bool(r.latch),
                emission=bool(r.w.emission), prompts=list(r.prompts), reset_presses=[bool(t) for _, t in r.presses],
                controller_ready=[e["text"] for e in r.events("scan", "CONTROLLER_READY")],
                reports=[[e["data"].get(key) for key in ("end", "frames", "planned")]
                         for e in r.events("list", "REPORT")],
                hold_events=[[e["kind"], e["code"]] for e in in_hold if e["kind"] in ("heaters", "hold")])


# ---- what happens 0.3 s into layer 1's list
def lid(r):
    """PR 510's own test event: the lid opened while a layer is being marked, shut again a minute later."""
    def open_lid(rig):
        rig.w.lid_closed = False
        rig.w.at(rig.clock.now() + 60.0, lambda w: setattr(w, "lid_closed", True))
    r.in_layer(1, 0.3, open_lid)


def o2(r):
    """A burst of air: the box's O2 set to 5,000 ppm at once. The purge of the resume clears it."""
    r.in_layer(1, 0.3, lambda rig: setattr(rig.w, "o2", max(rig.w.o2, 5000.0)))


def relay(r):
    """The analyzer's relay opens for 5 s with the supervisor's own reading still under its limit."""
    r.in_layer(1, 0.3, lambda rig: rig.open_relay(5.0))


def asked(r):
    """A person asks for a hold while layer 1 is being marked: the layer finishes, the next one is held."""
    r.in_layer(1, 0.3, lambda rig: rig.sup.request_hold("a person asked for a hold"))


def dwell(r):
    """The board's own gate-on time limit trips in layer 1: the latch clears with its inputs true."""
    r.in_layer(1, 0.3, lambda rig: rig.trip_dwell())


def lost_reply(r):
    """One STATUS reply from the controller is lost while layer 1 is being marked (the driver raises)."""
    def lose(rig):
        busy = rig.scan.busy

        def once():
            rig.scan.busy = busy
            raise xy2.Xy2Error("no reply to STATUS (a lost packet, made by this test)")
        rig.scan.busy = once
    r.in_layer(1, 0.3, lose)


def plain(kind):
    return run(make(kind, hold=False), [0, 1, 2])


def held(kind, event, **kw):
    r = make(kind, hold=True, **kw)
    event(r)
    out = run(r)
    if r.beat is not None:                         # the real beat chain: how it fared through the hold
        st = r.beat.stats()
        out["beat"] = dict(expired=r.pico.beat.expired, fed=st["fed"], withheld=st["withheld"],
                           worst_checkin_gap_s=st["worst_checkin_gap_s"])
    return out


def taken_up(kind, event, new_board):
    """Hold off (the default): the build ends on the event; then it is taken up from its state file, on the same
    board as it was left or on a spare one (a controller that has never run, its latch clear)."""
    r = make(kind, hold=False)
    event(r)
    first = run(r)
    sp = r.sup.state_path
    state = json.loads(sp.read_text()) if sp.exists() else None
    if not state or state.get("next_layer") is None:
        return dict(first_run=first, state_file=state and {k: state.get(k) for k in ("status", "next_layer")},
                    take_up=None)
    r.w.lid_closed = True                          # the cause cleared by hand before the take-up
    r.clock.sleep(120.0)
    if new_board:
        r.dev = xy2rig.device(kind, clock=r.clock.now)
        r.latch = False
        r.step()
    k = int(state["next_layer"])
    second = run(r, [int(x) for x in state["layers"]], resume_layer=k)
    return dict(first_run=first, state_file={k2: state.get(k2) for k2 in ("status", "next_layer", "layers")},
                take_up=second)


def monthly(kind):
    """C-38 recheck: PR 510's monthly interlock check, run hot from READY as a person would after startup. It opens
    each device on purpose; C-38's lid and E-stop check must leave it alone (join rule: EXTRA, commission.py)."""
    from ftctl import commission
    from ftctl.faults import Fault
    r = make(kind, hold=False)
    sup = r.supervisor()
    sup.connect()
    sup.startup()
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    try:
        out = commission.interlock_monitor_check(sup, operate=lambda d, o: setattr(r.w, attr[d], not o),
                                                 devices=tuple(attr))
    except Fault as e:
        return dict(fault=e.code.value, message=e.message[:300], chain_test=sup.chain_test)
    return dict(fault=None, rows=[[o["device"], bool(o["opened_chain"]), bool(o["named"]), bool(o["passed"])]
                                  for o in out], chain_test=sup.chain_test, heating=sup.heating,
                heat_en=bool(r.m.io.out["HEAT_EN"]))


CASES = {
    "0 plain": plain,
    "1a hold, lid": lambda kind: held(kind, lid),
    "1b hold, o2": lambda kind: held(kind, o2),
    "1c hold, relay": lambda kind: held(kind, relay),
    "1d hold, asked": lambda kind: held(kind, asked),
    "1e hold, gate-on limit": lambda kind: held(kind, dwell),
    "1f hold, lost reply": lambda kind: held(kind, lost_reply),
    "1g hold, asked, the real host beat": lambda kind: held(kind, asked, beat=True),
    "2a take-up, lid, same board": lambda kind: taken_up(kind, lid, False),
    "2a take-up, lid, spare board": lambda kind: taken_up(kind, lid, True),
    "2b take-up, relay, same board": lambda kind: taken_up(kind, relay, False),
    "3 monthly interlock check, hot": monthly,
}

if __name__ == "__main__":
    kinds = sys.argv[3:] or ["fake", "core"]
    out = {}
    for kind in kinds:
        if kind == "core" and not xy2rig.xy2core.available():
            out[kind] = None
            continue
        out[kind] = {}
        for name, fn in CASES.items():
            try:
                out[kind][name] = fn(kind)
            except Exception as e:                           # noqa: BLE001  (the test reports it by case)
                import traceback
                out[kind][name] = dict(error=repr(e), traceback=traceback.format_exc()[-1500:])
    pathlib.Path(sys.argv[2]).write_text(json.dumps(out, indent=1, default=str) + "\n")
