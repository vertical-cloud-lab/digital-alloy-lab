"""P-1 by execution: what PR 510's supervisor does when the bought recoat stage stalls in a spreading stroke.

Like supervisor_as_bought.py this runs the repo's own supervisor in its own simulator (PR 510 bda5bdc), because the
claim is about that code: nothing between the spread and the scan checks where the hopper is. The simulator's
X-LSM150A has no encoder ("pos stays the controller's count; the carriage is lost_um behind it", hw/sim.py). Here
the carriage is made to lose a chosen distance on the spreading stroke of one layer, as a blade that catches would,
and every scan that follows is recorded with how far the hopper then is from where the controller thinks it is.

Usage: python hopper_stall_sim.py <path to PR 510's desktop-lpbf/fast-track/control>
"""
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


def run(lost_mm, at_layer, every_layers, n_layers=9):
    cfg = Config().for_state("FT-1", None).now_set()
    cfg.rehome.every_layers = every_layers
    prog = synthetic(30)
    clock = SimClock(speed=0.0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1, recorder=False)
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="p1-")), clock, "stall"), clock)
    scans = []                                     # (layer, mm the hopper is behind the controller's count)

    spread0 = sup.spread

    def spread(*a, **kw):                          # the stall: on this layer's spreading stroke
        if sup.row is not None and sup.row.get("layer") == at_layer and not m.recoater.lost_um:
            m.recoater.slip_next_um = lost_mm * 1000.0
        return spread0(*a, **kw)

    sup.spread = spread
    load0 = m.scan.load_layer

    def load_layer(layer, laser):                  # the scan is loaded: where is the hopper?
        scans.append((sup.row["layer"], m.recoater.lost_um / 1000.0))
        return load0(layer, laser)

    m.scan.load_layer = load_layer
    summ = sup.run(list(range(n_layers)), startup=True, finish=False)
    wrong = [(k, d) for k, d in scans if abs(d) > 0.05]
    fault = summ.get("faults") or summ.get("fault") or []
    code = fault[0].get("code") if isinstance(fault, list) and fault else (fault.get("code") if isinstance(fault, dict) else None)
    print(f"  stall of {lost_mm:g} mm in layer {at_layer}'s spread, drift check every {every_layers} layers: "
          f"{len(wrong)} scan(s) fired with the hopper out of place "
          f"(layers {', '.join(str(k) for k, _ in wrong) or '-'}; {', '.join(f'{d:.1f}' for _, d in wrong) or '-'} mm); "
          f"then {summ.get('result')}{' ' + str(code) if code else ''} after layer {summ.get('layers_done')}")
    return wrong, summ


cfg = Config().for_state("FT-1", None).now_set()
mo = cfg.motion
print(f"PR 510 bda5bdc, now_set(): recoater {cfg.stages.recoater}; parks x {mo.park_left_x:g} and {mo.park_right_x:g} mm; "
      f"drift check every {cfg.rehome.every_layers} layers, stop at {cfg.rehome.stop_um:g} um")
print("The Ø40 plate is |x| <= 20 mm and the hopper's lasing park is the right one. A hopper that stops 6-7 mm or more "
      "short of it is in the path of a full Ø30 build's outermost vectors (park_margin.py).\n")
print("1. No stall (control):")
run(0.0, 2, cfg.rehome.every_layers)
print("2. The blade catches mid-bed (the carriage ends 30 mm short), as configured:")
run(30.0, 2, cfg.rehome.every_layers)
print("3. The same with the drift check every layer (the stop-gap this audit first proposed):")
run(30.0, 2, 1)
print("4. A small slip (20 full steps, 61 um: the repo's own `recoater_slip` case), as configured:")
run(0.061, 2, cfg.rehome.every_layers)
print("5. A stall in the first layer after a check (layer 5), as configured:")
run(30.0, 5, cfg.rehome.every_layers, n_layers=12)
