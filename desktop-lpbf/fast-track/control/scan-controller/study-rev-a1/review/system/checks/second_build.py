"""Second check of finding S5 with PR 556's own code: its supervisor, its host driver and its Python copy of the
firmware (FakeXy2Device), on its simulated machine.

    python second_build.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The fake controller's `permit` input is tied to the sample valve the way the board ties it (P1 false with
TRACE_SAMPLE shut, spec.md section 3a), and an operator is assumed who presses the board's RESET the moment the
valve opens, which is the best case. Two builds are then run one after the other without restarting the
controller. Nothing here is measured: it is the project's simulation, driven in an order its tests do not try.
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


def one_build(m, cfg, prog, clock, dev, tag, layers=2):
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(prefix=f"s5_{tag}_")), clock)
    # A new program run. The driver's 20 Hz heartbeat is a real-time thread, which simulated time cannot feed, so the
    # simulated clock sends the same STATUS request every 0.1 s of simulated time while the program runs (beat below).
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    BEAT["scan"] = m.scan
    sup = Supervisor(m, cfg, prog, log, clock)
    set_out = sup.set_out

    def tied(name, on):
        set_out(name, on)
        if name == "TRACE_SAMPLE":
            dev.set_inputs(permit=bool(on), valve_open=bool(on))   # valve shut: latch clears. Open: RESET pressed at once
    sup.set_out = tied
    before = xy2.FAULT_NAMES.get(dev.fault, dev.fault)
    summary = sup.run(list(range(layers)))
    BEAT["scan"] = None                                            # the program has ended: its heartbeat thread too
    return dict(build=tag, controller_fault_before=before, result=summary["result"],
                fault=(summary.get("fault") or {}).get("code"), message=(summary.get("fault") or {}).get("message"),
                layers_done=summary.get("layers_done", summary.get("layers")),
                controller_fault_after=xy2.FAULT_NAMES.get(dev.fault, dev.fault), controller_armed_after=bool(dev.armed))


BEAT = {"scan": None}
cfg = Config()
clock = SimClock()
_sleep = clock.sleep


def beat(dt):
    """The driver's heartbeat thread, in simulated time: a STATUS request at least every 0.1 s while armed."""
    while dt > 0:
        step = min(dt, 0.1)
        _sleep(step)
        dt -= step
        scan = BEAT["scan"]
        if scan is not None and scan.st is not None and dev.armed:
            scan.status()


clock.sleep = beat
prog = synthetic(80)
m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
dev = xy2.FakeXy2Device(clock=clock.now)                 # the controller's time is the simulated machine's time
dev.set_inputs(permit=False, valve_open=False)        # power-up: the latch starts off
out = [one_build(m, cfg, prog, clock, dev, "first"), one_build(m, cfg, prog, clock, dev, "second, controller not restarted")]
text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
