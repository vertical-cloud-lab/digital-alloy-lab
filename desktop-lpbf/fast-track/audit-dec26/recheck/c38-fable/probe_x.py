import sys, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path.cwd()))
from ftctl import commission
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.faults import Fault
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.scanprog import synthetic
from ftctl.supervisor import Supervisor
prog = synthetic(80)
for chain in ("reset (key on)", "open (key off)"):
    cfg = Config(); clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1); w = m.world
    log = BuildLog(tempfile.mkdtemp(), clock); sup = Supervisor(m, cfg, prog, log, clock)
    sup.connect()
    for ax in (m.piston, m.recoater): ax.home(wait=False)
    sup.wait_until(lambda: not (m.piston.busy() or m.recoater.busy()), 60.0)
    if chain.startswith("reset"):
        w.press_reset(); sup.wait_until(lambda: sup.snap["SAFETY_OK"], 5.0)
    n = {"k": 0, "travel": 0.0, "x": None}
    def weigh(k):
        if k == 1:
            w.estop_ok = False            # the person presses the E-stop while weighing the cup, the stage at rest
            n["x"] = m.recoater.position(); n["t"] = clock.now()
        clock.sleep(5.0)
        return 0.1 + 0.001 * k
    try:
        res = commission.dose_spread_test(sup, weigh, cycles=4)
        print(f"chain {chain}: no fault; after the E-stop was pressed the routine ran {4 - 2} more cycles")
    except Fault as f:
        print(f"chain {chain}: fault {f.code.value}: {f.message[:90]} | recoater moved {abs(m.recoater.position() - n['x']):.1f} mm after the E-stop")
