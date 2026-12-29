"""What `Supervisor.run(startup=False)` does with the scan board in, on PR 556's simulated machine.

    python no_startup_run.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

`run(startup=False)` is the only way the supervisor offers to carry on a build without a new purge, heat-up and
homing, for example after a spare board has been swapped in. `connect()` shuts the argon and the trace analyzer's
sample valve, and only `startup()` opens the valve again, so this path builds with the valve shut.

Each case runs one layer normally and stops "hot and under argon" (`finish=False`), then starts the program again
for two more layers with `startup=False`, as a person would after a board swap.

Case A: the fake controller's permit is left true whatever the valve does (how PR 556's own tests run it).
Case B: the permit is tied to the sample valve, as the board ties it (P1 needs IN2), with RESET pressed at once
whenever the valve opens.

Nothing here is measured: it is the project's simulation, driven in an order its tests do not try.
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


def case(tag, tie):
    cfg = Config()
    clock = SimClock()
    sleep = clock.sleep
    prog = synthetic(80)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2.FakeXy2Device(clock=clock.now)
    dev.set_inputs(permit=not tie, valve_open=not tie)
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)

    def beat(dt):                      # the driver's heartbeat thread, in simulated time
        while dt > 0:
            step = min(dt, 0.1)
            sleep(step)
            dt -= step
            if m.scan.st is not None and dev.armed:
                m.scan.status()
    clock.sleep = beat
    def new_run(layers, **kw):
        m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
        sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="nostart_")), clock), clock)
        if tie:
            set_out = sup.set_out

            def tied(name, on):
                set_out(name, on)
                if name == "TRACE_SAMPLE":
                    dev.set_inputs(permit=bool(on), valve_open=bool(on))
            sup.set_out = tied
        return sup, sup.run(layers, **kw)

    w = m.world
    sup1, first = new_run([0], finish=False)
    on_before = getattr(w, "laser_on_s", float("nan"))
    sup2, second = new_run([1, 2], startup=False, finish=False)
    f = second.get("fault") or {}
    return dict(case=tag, first_run=first["result"], first_run_layers=first.get("layers_done"),
                second_run=second["result"], second_run_fault=f.get("code"), second_run_message=f.get("message"),
                second_run_layers=second.get("layers_done"),
                sample_valve_open_in_second_run=bool(sup2.outputs.get("TRACE_SAMPLE")),
                argon_on_in_second_run=bool(sup2.outputs.get("ARGON") or sup2.outputs.get("ARGON_LOW")),
                o2_ppm_as_the_supervisor_read_it=sup2.snap.get("o2_ppm"),
                box_o2_ppm_true_at_end=round(getattr(w, "o2", float("nan"))),
                laser_on_s_in_second_run=round(getattr(w, "laser_on_s", float("nan")) - on_before, 3))


out = [case("A: permit not tied to the valve (as PR 556's tests run)", False),
       case("B: permit tied to the sample valve, as on the board", True)]
text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
