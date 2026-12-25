"""A second way to item 2's fault rows: the same events on PR 556's own supervisor, driver and test rig, after its
fixes of Dec 25, instead of on this review's model.

    python sequences_on_the_rig.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Each event happens 0.3 s into layer 1's list of a three-layer build, with the host beat made by PR 556's chain
(tests/xy2rig.py, beat=True) and the board's latch as logic. For each event this records how long the list ran on,
what the supervisor reported, how the laser and the controller were left, and what a new program run then needs
once the cause is put right (which prompts it gives, and whether it completes).

Events: E-stop pressed; the lid opened; the analyzer's relay opens for 5 s; the board's gate-on timer trips; the
wire from the safety relay to IN3 breaks while the relay itself stays closed.

The rig steps time in 0.1 s, so the times are good to about that: it cannot show the firmware's millisecond stops
(checks/c_core.py and checks/host_stops.py do, on the C code). In the simulation the laser's supply drops in the
same step as the safety relay; the real laser takes up to 500 ms (item 4). Nothing here is measured.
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

prog = synthetic(3, size=12.0, hatch=0.03)      # each list runs about 5 s; its longest gate is under the beds' limit

EVENTS = {
    "E-stop pressed": (lambda r: setattr(r.w, "estop_ok", False), lambda r: setattr(r.w, "estop_ok", True)),
    "the lid opened": (lambda r: setattr(r.w, "lid_closed", False), lambda r: setattr(r.w, "lid_closed", True)),
    "the analyzer's relay opens for 5 s": (lambda r: r.open_relay(5.0), lambda r: None),
    "the board's gate-on timer trips": (lambda r: r.trip_dwell(), lambda r: None),
    "the wire from the safety relay to IN3 breaks": (lambda r: setattr(r, "in3_broken", True),
                                                     lambda r: setattr(r, "in3_broken", False)),
}


def one(name, cause, mend):
    r = xy2rig.XyRig(prog, tempfile.mkdtemp(prefix="sequences_"), "fake", beat=True)
    seen = {}

    def event(rg):
        cause(rg)
        rg.step()
        seen["emission_when_it_happened"] = bool(rg.w.emission)
    r.in_layer(1, 0.3, event)
    r.run([0, 1, 2])
    f = r.summary.get("fault") or {}
    rep = r.scan.layer_report()
    ran = rep["frames"] * xy2.TICK
    first = dict(result=r.summary.get("result"), fault_code=f.get("code"), fault_message=f.get("message"),
                 layers_logged_complete=sum(1 for row in r.log.layers if row["complete"]),
                 list_end=rep["end"], list_planned_s=round(rep["planned"] * xy2.TICK, 2), list_ran_s=round(ran, 2),
                 list_ran_on_after_the_event_s=round(ran - 0.3, 2),
                 controller_fault_left=r.controller_fault() or "none", controller_left_armed=bool(r.dev.armed),
                 board_latch_left_set=bool(r.latch), safety_relay_closed=bool(r.w.g9se),
                 laser_supply_on=bool(r.w.laser_ps), laser_emission_on=bool(r.w.emission),
                 last_states=[e["code"] for e in r.events("state")][-3:], prompts=list(r.prompts))
    mend(r)
    r.clock.sleep(10.0)
    n = len(r.prompts)
    try:
        r.run([0, 1, 2])
        f2 = r.summary.get("fault") or {}
        second = dict(result=r.summary.get("result"), fault_code=f2.get("code"), fault_message=f2.get("message"),
                      layers_logged_complete=sum(1 for row in r.log.layers if row["complete"]),
                      prompts=r.prompts[n:])
    except Exception as e:                                         # noqa: BLE001
        second = dict(raised=type(e).__name__, text=str(e))
    return dict(first_run=first, next_run_with_the_cause_put_right=second, **seen)


res = {name: one(name, *fns) for name, fns in EVENTS.items()}
text = json.dumps(res, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
