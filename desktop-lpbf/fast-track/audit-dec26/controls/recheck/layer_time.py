"""Layer time on FT-1 as bought with the drift check every 5 layers (PR 510's default) and every layer."""
import sys, json, importlib, pathlib, tempfile
ctl = sys.argv[1]
sys.path.insert(0, ctl); sys.dont_write_bytecode = True
from dataclasses import replace
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor
main = importlib.import_module("ftctl.__main__")
res = {}
for every in (5, 1):
    cfg = Config().now_set()
    cfg = replace(cfg, rehome=replace(cfg.rehome, every_layers=every))
    prog = main.load_program("synthetic")
    clock = SimClock(speed=0.0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="lt-")), clock, "lt")
    sup = Supervisor(m, cfg, prog, log, clock)
    t = {}
    orig = sup._layer
    def lay(k, first, _o=orig, _t=t):
        t0 = clock.now(); r = _o(k, first); _t[k] = clock.now() - t0; return r
    sup._layer = lay
    s = sup.run(list(range(20)), startup=True, finish=False)
    ks = sorted(t)[1:]
    res[every] = dict(result=s.get("result"), mean_layer_s=round(sum(t[k] for k in ks) / len(ks), 2),
                      max_layer_s=round(max(t[k] for k in ks), 2), min_layer_s=round(min(t[k] for k in ks), 2))
print(json.dumps(res, indent=1))
