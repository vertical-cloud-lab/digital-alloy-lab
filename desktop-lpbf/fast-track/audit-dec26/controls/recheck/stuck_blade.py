"""A recoater blade held by a curled part on FT-1 as bought (PR 510's now_set(): the used X-LSM150A, no encoder, no
camera), on PR 510 joined with PR 556. From layer K0 on, every spread loses the rest of its stroke: the carriage
stops at the curl and the controller counts on to the right park (PR 510's own slip model, SimNoEncoderAxis
.slip_next_um). Counts the lists that start while the blade sits at the curl, and when the build stops.
Usage: python stuck_blade.py <control dir> <K0> <lost_mm> <layers> [every_layers]"""
import sys, json, importlib, pathlib, tempfile
ctl, K0, lost_mm, n_layers = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
every = int(sys.argv[5]) if len(sys.argv) > 5 else None
sys.path.insert(0, ctl)
sys.dont_write_bytecode = True
from dataclasses import replace
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor
main = importlib.import_module("ftctl.__main__")
cfg = Config().now_set()
if every is not None:
    cfg = replace(cfg, rehome=replace(cfg.rehome, every_layers=every))
assert cfg.stages.recoater == "X-LSM150A", cfg.stages
prog = main.load_program("synthetic")
clock = SimClock(speed=0.0)
m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
out = pathlib.Path(tempfile.mkdtemp(prefix="stuck-"))
log = BuildLog(out, clock, "stuck")
sup = Supervisor(m, cfg, prog, log, clock)
w = m.world
rec = w.axes["recoater"]
held = {}                       # layer -> True when its spread was held at the curl
orig_spread = sup.spread
def spread(*a, **kw):
    k = (sup.row or {}).get("layer")
    if k is not None and k >= K0:
        rec.slip_next_um = lost_mm * 1000.0
        held[k] = True
    return orig_spread(*a, **kw)
sup.spread = spread
lists = []
orig_start = m.scan.start
def start(*a, **kw):
    k = (sup.row or {}).get("layer")
    lists.append(dict(layer=k, t=round(clock.now(), 1), blade_at_curl=bool(held.get(k)),
                      count_mm=round(rec.pos, 3), lost_mm=round(rec.lost_um / 1000.0, 3)))
    return orig_start(*a, **kw)
m.scan.start = start
summ = sup.run(list(range(n_layers)), startup=True, finish=False)
f = summ.get("fault") or {}
res = dict(control=ctl, every_layers=cfg.rehome.every_layers, run_current=cfg.rehome.run_current, K0=K0,
           lost_mm_per_held_spread=lost_mm, result=summ.get("result"),
           fault=(f.get("code"), str(f.get("message", ""))[:160]) if isinstance(f, dict) else f,
           layers_scanned=sorted({l["layer"] for l in lists}),
           lists_with_blade_at_curl=sum(l["blade_at_curl"] for l in lists),
           layers_scanned_with_blade_at_curl=sorted({l["layer"] for l in lists if l["blade_at_curl"]}),
           drift_readings_um=[round(d, 1) for d in getattr(sup, "drift", [])])
print(json.dumps(res, indent=1, default=str))
