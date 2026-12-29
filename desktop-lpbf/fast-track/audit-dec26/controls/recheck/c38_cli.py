"""C-38 second check, independent of the audit's rig: the repository's own simulator and its own named faults
(ftctl/__main__.py FAULTS 'lid_open' and 'estop'), driven the way `python -m ftctl simulate` drives them.
Usage: python c38_cli.py <control dir> <fault name> <time s> [--minutes N]
Records the stages' positions, the plate temperature and the supervisor's state every 0.5 s of simulated time."""
import sys, json, math, importlib
ctl, fault, t_f = sys.argv[1], sys.argv[2], float(sys.argv[3])
sys.path.insert(0, ctl)
sys.dont_write_bytecode = True
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor
main = importlib.import_module("ftctl.__main__")
import pathlib, tempfile
cfg = Config().for_state("FT-1", None)
prog = main.load_program("synthetic")
clock = SimClock(speed=0.0)
m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
out = pathlib.Path(tempfile.mkdtemp(prefix="c38-"))
log = BuildLog(out, clock, "c38")
sup = Supervisor(m, cfg, prog, log, clock)
desc, fn = main.FAULTS[fault]
w = m.world
w.at(t_f, fn)
trace = []
last = [-1.0]
def advance(t0, t1):
    if t1 - last[0] >= 0.5:
        last[0] = t1
        ax = w.axes
        trace.append(dict(t=round(t1, 2), piston=round(ax["piston"].pos, 3), recoater=round(ax["recoater"].pos, 3),
                          p_busy=ax["piston"].move is not None, r_busy=ax["recoater"].move is not None,
                          plate=round(w.Tp, 1),
                          chain=w.chain_closed(), heat_en=bool(w.io and w.io.out.get("HEAT_EN")),
                          state=str(getattr(sup.sm, "state", ""))))
clock.on_advance(advance)   # after the world's own listener
summ = sup.run(list(range(2)), startup=True, finish=True)
# what happened after the fault
after = [r for r in trace if r["t"] >= t_f]
at = after[0] if after else None
moved_p = max((abs(r["piston"] - at["piston"]) for r in after if r["t"] <= t_f + 120), default=0)
moved_r = max((abs(r["recoater"] - at["recoater"]) for r in after if r["t"] <= t_f + 120), default=0)
events = [json.loads(l) for l in open(next(out.glob("*-events.jsonl")))]
post = [(round(e.get("t", 0), 1), e.get("kind"), e.get("code") or e.get("name") or "", str(e.get("text", ""))[:80])
        for e in events if e.get("t", 0) >= t_f and e.get("kind") in ("state", "ask", "fault", "armed", "warning")][:12]
plate_max_open = max((r["plate"] for r in after if not r["chain"] and r["plate"] is not None), default=None)
first_stop = next(((tt, k, c) for tt, k, c, _ in post if k == "fault" or "STOP" in str(c) or k == "ask"), None)
print(json.dumps(dict(control=ctl, fault=fault, desc=desc, t_fault=t_f, at_fault=at,
                      stage_travel_after_fault_120s=dict(piston_mm=round(moved_p, 3), recoater_mm=round(moved_r, 3)),
                      plate_max_while_chain_open_C=plate_max_open, first_reaction=first_stop,
                      result=summ.get("result"), fault_code=(summ.get("fault") or {}).get("code") if isinstance(summ.get("fault"), dict) else summ.get("fault"),
                      events_after=post), indent=1, default=str))
