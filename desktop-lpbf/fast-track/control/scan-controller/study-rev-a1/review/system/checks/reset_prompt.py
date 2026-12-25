"""The board's RESET press as the supervisor asks for it: PR 556's supervisor on its simulated machine, with the
board's permit latch modeled between the supervisor and the controller.

    python reset_prompt.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The latch, as `design/spec.md` section 3a describes it (logic only): it starts off, it is set by a press of RESET
while the sample valve is open and the host beat is present, and it clears when either goes away. Here the press
happens only when the supervisor asks for it with its "scan_reset" prompt, and only in the cases that say so.

- case 1: the operator presses when asked. Two builds in a row.
- case 2: the operator never presses.
- case 3: the operator presses when asked, and the host beat is lost for a moment just as layer 0's list ends
  (after its last frame, before the supervisor has read the controller's report).
- case 4: the same loss a moment later, once the supervisor has logged layer 0 as ended.

Each case records the order of the prompts and of the laser's emission command, which is what a procedure has to
match. On PR 556 before its fix for finding S4 (`efac29e0`) there is no such prompt, and case 1 ends at ARM.

Nothing here is measured: it is the project's simulation and its Python model of the controller.
"""
import json
import pathlib
import sys
import tempfile

control = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(control))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

prog = synthetic(80)


def run_case(press: bool, builds: int = 1, drop_after_layer0: bool = False, drop_in_pause: bool = False):
    cfg = Config()
    clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2.FakeXy2Device(clock=clock.now)
    dev.set_inputs(permit=False, valve_open=False)             # power-up: the latch starts off
    state = dict(scan=None)
    _sleep = clock.sleep

    def beat(dt):                                              # the driver's 20 Hz thread, in simulated time
        while dt > 0:
            step = min(dt, 0.1)
            _sleep(step)
            dt -= step
            scan = state["scan"]
            if scan is not None and scan.st is not None and dev.armed:
                scan.status()
    clock.sleep = beat
    results = []
    for b in range(builds):
        order = []
        log = BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="reset_prompt_")), clock)
        m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
        state["scan"] = m.scan
        sup = Supervisor(m, cfg, prog, log, clock)
        world_operator = sup.operator

        def operator(kind, world_operator=world_operator, order=order):
            order.append(f"prompt {kind}")
            if kind == "scan_reset":
                if press and dev.valve_open and dev.host_ok:
                    dev.set_inputs(permit=True)                # the press, with the latch's inputs true
                return
            world_operator(kind)
        sup.operator = operator
        set_out = sup.set_out

        def tied(name, on, set_out=set_out):
            set_out(name, on)
            if name == "TRACE_SAMPLE":
                if on:
                    dev.set_inputs(valve_open=True)            # P1 true; the latch waits for the press
                else:
                    dev.set_inputs(valve_open=False, permit=False)
        sup.set_out = tied
        emission = m.laser.emission

        def emis(on, emission=emission, order=order):
            if on:
                order.append("laser EMON")
            return emission(on)
        m.laser.emission = emis
        busy, start = m.scan.busy, m.scan.start
        seen = dict(starts=0, dropped=False)

        def start2(start=start, seen=seen):
            seen["starts"] += 1
            return start()

        def busy2(busy=busy, seen=seen, order=order):
            r = busy()
            if drop_after_layer0 and not r and seen["starts"] == 1 and not seen["dropped"]:
                seen["dropped"] = True
                dev.set_inputs(host_ok=False, permit=False)    # the beat stops: P2 false, the latch clears
                dev.set_inputs(host_ok=True)                   # and comes back; the latch stays clear
                order.append("host beat lost and back, as layer 0's list ends")
            return r
        m.scan.start, m.scan.busy = start2, busy2
        event = log.event

        def event2(kind, name, text="", *a, event=event, seen=seen, order=order, **kw):
            r = event(kind, name, text, *a, **kw)
            if drop_in_pause and kind == "list" and name == "END" and not seen["dropped"]:
                seen["dropped"] = True                         # layer 0 is logged as ended: the pause before layer 1
                dev.set_inputs(host_ok=False, permit=False)
                dev.set_inputs(host_ok=True)
                order.append("host beat lost and back, in the pause after layer 0")
            return r
        log.event = event2
        t0 = clock.now()
        summary = sup.run([0, 1])
        m.laser.emission = emission
        state["scan"] = None
        f = summary.get("fault") or {}
        results.append(dict(build=b + 1, result=summary["result"], fault=f.get("code"),
                            message=(f.get("message") or "")[:230] or None,
                            layers_done=summary.get("layers_done", summary.get("layers")),
                            order=order, simulated_s=round(clock.now() - t0, 1),
                            reset_prompts=sum(1 for o in order if o == "prompt scan_reset"),
                            emission_switched_on=sum(1 for o in order if o == "laser EMON"),
                            controller_fault_after=xy2.FAULT_NAMES.get(dev.fault, dev.fault)))
    return results


out = {
    "case 1: the operator presses when asked, two builds in a row": run_case(True, builds=2),
    "case 2: the operator never presses": run_case(False),
    "case 3: pressed when asked; the host beat is lost for a moment as layer 0's list ends": run_case(True, drop_after_layer0=True),
    "case 4: pressed when asked; the same loss in the pause after layer 0": run_case(True, drop_in_pause=True),
}
text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
