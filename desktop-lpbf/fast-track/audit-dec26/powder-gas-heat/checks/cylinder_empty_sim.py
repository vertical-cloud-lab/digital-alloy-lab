"""G-3 by execution: what PR 510's supervisor does when the argon cylinder runs out in the middle of a build.

Runs the repo's own supervisor in its own simulator (PR 510 bda5bdc, now_set(), once-through gas as bought). The
simulated box gets its own copy of the configuration; at one layer every argon flow in that copy is set to zero,
which is what an empty cylinder is: the valves stay open and nothing comes out. The supervisor keeps its own
settings and is not told.

What this can and cannot show. It shows which of the supervisor's checks notices, and how many layers are scanned
with no cross-flow first. The time to the oxygen trip is the simulator's, from its leak model (a floor of
`floor_ppm` at the build flow), and the simulated analyzer goes on reading the box with no gas pushing a sample
through it; on the machine that sample comes from the box's own pressure (O-2), so the real reading would lag or
stand still, and the real delay is longer than the one printed here.

The last section asks a related question: after a safe stop (here the repo's own `stage_stall` fault, in layer 3),
which argon valve is left open? In once-through mode the safe stop leaves the valves as they were
(supervisor.py, safe_stop(): "the valves stay as they are, as once-through leaves them").

Usage: python cylinder_empty_sim.py <path to PR 510's desktop-lpbf/fast-track/control>
"""
import copy
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve()))

from ftctl.clock import SimClock            # noqa: E402
from ftctl.config import Config             # noqa: E402
from ftctl.hw.sim import make_sim_machine   # noqa: E402
from ftctl.logger import BuildLog           # noqa: E402
from ftctl.scanprog import synthetic        # noqa: E402
from ftctl.supervisor import Supervisor     # noqa: E402


def run(bed, empty_at, n_layers):
    cfg = Config().for_state("FT-1", bed).now_set()
    wcfg = copy.deepcopy(cfg)
    prog = synthetic(n_layers)
    clock = SimClock(speed=0.0)
    m = make_sim_machine(wcfg, clock, prog.timing(), seed=1, recorder=False)
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="g3-")), clock, "empty"), clock)
    seen = {"t_empty": None, "scans": 0, "o2_at_scan": []}

    def empty(w):
        g = w.cfg.gas
        g.build_flow_Lpm = g.purge_flow_Lpm = g.idle_flow_Lpm = 0.0
        seen["t_empty"] = clock.now()

    if empty_at is not None:
        m.world.on_layer(empty_at, empty)
    load0 = m.scan.load_layer

    def load_layer(layer, laser):
        if seen["t_empty"] is not None:
            seen["scans"] += 1
            seen["o2_at_scan"].append(m.world.o2)
        return load0(layer, laser)

    m.scan.load_layer = load_layer
    t_last = {"t": None}
    exec0 = m.scan.load_layer

    def load_and_stamp(layer, laser):
        t_last["t"] = clock.now()
        return exec0(layer, laser)

    m.scan.load_layer = load_and_stamp
    summ = sup.run(list(range(n_layers)), startup=True, finish=False)
    fault = summ.get("faults") or summ.get("fault") or {}
    f = fault[0] if isinstance(fault, list) and fault else (fault if isinstance(fault, dict) else {})
    label = {None: "Ø40", "t3": "T3"}[bed]
    if empty_at is None:
        print(f"  {label}: control, no fault injected: {summ.get('result')}, {summ.get('layers_done')} layers")
        return
    dt = (f.get("t", clock.now()) - seen["t_empty"]) / 60.0 if seen["t_empty"] is not None else float("nan")
    ds = (t_last["t"] - seen["t_empty"]) / 60.0 if seen["t_empty"] is not None and t_last["t"] else float("nan")
    print(f"  {label}: cylinder empty from layer {empty_at}: {seen['scans']} more layers scanned with no argon flowing, "
          f"over {ds:.1f} min; then {summ.get('result')} {f.get('code', '')} at {dt:.1f} min "
          f"(\"{str(f.get('message', ''))[:90]}\"); simulated box oxygen at the last scan "
          f"{seen['o2_at_scan'][-1] if seen['o2_at_scan'] else float('nan'):.0f} ppm")


c = Config().for_state("FT-1", None).now_set()
print(f"PR 510 bda5bdc, now_set(), once-through gas (loop {c.gas.loop}); oxygen start {c.gas.o2_start_ppm:g} ppm, "
      f"trip {c.gas.o2_trip_ppm:g} ppm; the simulator's leak floor {c.gas.floor_ppm:g} ppm at the build flow")
print("The scan program is the repo's synthetic 10 x 10 mm square (about a second of laser a layer), so the layers "
      "are short: read the minutes, not the layer counts, across to a real build.\n")
for bed in (None, "t3"):
    run(bed, None, 12)
    run(bed, 5, 400)


print("\nAfter a safe stop (the piston stalls in layer 3), the outputs the supervisor leaves:")
for bed in (None, "t3"):
    cfg = Config().for_state("FT-1", bed).now_set()
    prog = synthetic(12)
    clock = SimClock(speed=0.0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1, recorder=False)
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="g3-")), clock, "stop"), clock)
    m.world.on_layer(3, lambda w: setattr(w.axes["piston"], "stall_next", True))
    summ = sup.run(list(range(12)), startup=True, finish=True)
    f = summ.get("fault") or {}
    outs = {k: bool(sup.outputs.get(k)) for k in ("ARGON", "ARGON_LOW", "VENT")}
    q = cfg.gas.build_flow_Lpm if outs["ARGON"] else (cfg.gas.idle_flow_Lpm if outs["ARGON_LOW"] else 0.0)
    label = {None: "Ø40", "t3": "T3"}[bed]
    print(f"  {label}: {summ.get('result')} {f.get('code', '') if isinstance(f, dict) else f}; {outs}: "
          f"{q:g} L/min keeps flowing until someone shuts it at the panel "
          f"(a full cylinder lasts {8790.0 / (q * 85.6 / 101.325 * 293.15 / 294.3) / 60.0:.1f} h at that flow)" if q else
          f"  {bed}: argon off")
