"""Open the lid or press the E-stop at many moments of a simulated build; 2 s later, is anything moving or heating?"""
import sys, pathlib, tempfile, json
sys.path.insert(0, str(pathlib.Path.cwd()))
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.scanprog import synthetic
from ftctl.supervisor import Supervisor

prog = synthetic(80)

def rig():
    cfg = Config(); clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    log = BuildLog(tempfile.mkdtemp(), clock)
    return cfg, clock, m, log, Supervisor(m, cfg, prog, log, clock)

cfg, clock, m, log, sup = rig()
summ = sup.run([0, 1, 2])
hist = [(t, new.value) for t, old, new, why in sup.sm.history]
print("clean run:", summ["result"], "total %.0f s" % clock.now())
bounds = {}
for (t, s), (t2, _) in zip(hist, hist[1:] + [(clock.now(), None)]):
    bounds.setdefault(s, []).append((t, t2))
times = []
for s, spans in bounds.items():
    for a, b in spans[:3]:
        for f in (0.02, 0.5, 0.98):
            times.append((s, a + f*(b - a)))
print(len(times), "moments in", len(bounds), "states")
bad = []
rows = []
for what in ("lid", "estop"):
    for s, t in times:
        cfg, clock, m, log, sup = rig()
        w = m.world
        seen = {}
        def inject(w, what=what, seen=seen, sup=sup, m=m):
            seen.update(state=sup.sm.state.value, armed=sup.armed, heating=sup.heating, p=w.axes["piston"].pos, r=w.axes["recoater"].pos,
                        heat_en=bool(m.io.out["HEAT_EN"]), busy=[n for n, ax in w.axes.items() if ax.move is not None])
            if what == "lid": w.lid_closed = False
            else: w.estop_ok = False
        def later(w, seen=seen, sup=sup, m=m):
            seen.update(state2=sup.sm.state.value, p2=w.axes["piston"].pos, r2=w.axes["recoater"].pos, heat_en2=bool(m.io.out["HEAT_EN"]),
                        running2=bool(m.plate.running or m.block.running), busy2=[n for n, ax in w.axes.items() if ax.move is not None],
                        k1=bool(m.io.out["HEAT_EN"] and w.estop_ok))
        w.at(t, inject); w.at(t + 2.0, later)
        summ = sup.run([0, 1, 2])
        if "state2" not in seen:      # the run ended within 2 s of the event
            later(w)
        moved = abs(seen["p2"] - seen["p"]) + abs(seen["r2"] - seen["r"])
        row = dict(what=what, at=s, t=round(t, 1), result=summ["result"], fault=(summ["fault"] or {}).get("code"), state2=seen["state2"],
                   moving_after_2s=seen["busy2"], heat_en_after_2s=seen["heat_en2"], pid_running_after_2s=seen["running2"], k1_after_2s=seen["k1"], travel_mm=round(moved, 2),
                   final=summ["final_state"])
        rows.append(row)
        if seen["busy2"] or seen["k1"] or (what == "lid" and seen["heat_en2"]):
            bad.append(row)
json.dump(rows, open(pathlib.Path(__file__).with_name("sweep.json"), "w"), indent=0)
print("runs:", len(rows), " still moving or heating 2 s after:", len(bad))
for b in bad: print(b)
import collections
c = collections.Counter((r["what"], r["at"], r["result"], r["fault"]) for r in rows)
for k, v in sorted(c.items()): print(v, k)
print("max travel after the event, mm:", max(r["travel_mm"] for r in rows))
