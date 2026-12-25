"""Second check of finding S3 with PR 556's own code: does anything notice a laser that is not in modulation mode?

    python laser_mode.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Part 1 runs a two-layer build on the project's simulated machine with a laser on which the mode commands did not
take: `configure()` returns normally, but the status word's bit 12 (modulation enabled) and bit 4 (analog control
enabled) stay clear. That is one way a used unit built for another machine maker could answer; nobody knows yet how
this one does.

Part 2 asks the project's own model of the laser (`YlrAcSim`, written from IPG's guide and a 300 W mock) what it
emits with the gate low in each mode. It is a model, not the laser.

Nothing here is measured.
"""
import json
import pathlib
import sys
import tempfile

control = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(control))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.hw.ylr_ac import YlrAcSim  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402


def build_with(modes_that_took):
    cfg = Config()
    clock = SimClock()
    prog = synthetic(80)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    w = m.world
    seen = {}
    m.laser.configure = lambda: setattr(w, "laser_cfg", set(modes_that_took))
    emission = m.laser.emission

    def emon(on):
        if on and "sta_before_emon" not in seen:
            seen["sta_before_emon"] = m.laser.status()
        emission(on)
    m.laser.emission = emon
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="s3_")), clock), clock)
    s = sup.run([0, 1])
    f = s.get("fault") or {}
    sta = seen.get("sta_before_emon")
    return dict(modes_that_took=sorted(modes_that_took), result=s["result"], fault=f.get("code"),
                message=f.get("message"), layers_done=s.get("layers_done"),
                emission_was_switched_on=sta is not None,
                sta_bit_12_modulation_before_emon=None if sta is None else bool(sta & (1 << 12)),
                sta_bit_4_analog_control_before_emon=None if sta is None else bool(sta & (1 << 4)))


def laser_model(modulation, ext_control, analog_V, setpoint_pct, gate):
    t = [0.0]
    L = YlrAcSim(p_max_W=400.0, clock=lambda: t[0])
    L.modulation, L.ext_control, L.analog_V, L.setpoint, L.gate = modulation, ext_control, analog_V, setpoint_pct, gate
    L.emission_on, L.t_emon = True, 0.0
    t[0] = L.STARTUP_S + 1.0                      # past the start-up delay
    return dict(modulation_mode=modulation, analog_control=ext_control, analog_V=analog_V,
                stored_setpoint_pct=setpoint_pct, gate=gate, model_output_W=L.power_W())


out = {
    "part 1: the supervisor, on the simulated machine": [
        build_with({"EEC", "EMOD", "DLE", "ABF"}),
        build_with({"EEC", "DLE", "ABF"}),
        build_with({"DLE", "ABF"}),
    ],
    "part 2: the project's laser model, emission on, gate low": [
        laser_model(True, True, 10.0, 0.0, False),
        laser_model(False, True, 10.0, 0.0, False),
        laser_model(False, True, 0.0, 0.0, False),
        laser_model(False, False, 0.0, 50.0, False),
    ],
}
text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
