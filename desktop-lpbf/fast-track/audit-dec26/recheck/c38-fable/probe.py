import sys, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path.cwd()))
from ftctl import commission
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.faults import Fault
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.scanprog import synthetic
from ftctl.states import S
from ftctl.supervisor import Supervisor
prog = synthetic(80)
def rig(cfg=None):
    cfg = cfg or Config(); clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    log = BuildLog(tempfile.mkdtemp(), clock)
    return cfg, clock, m, log, Supervisor(m, cfg, prog, log, clock)
def on_state(sup, w, clock, state, delay, fn):
    prev = sup.sm.on_change; done = {}
    def hook(old, new, why):
        if prev: prev(old, new, why)
        if new == state and not done:
            done[1] = 1; w.at(clock.now() + delay, fn)
    sup.sm.on_change = hook

print("A. lid opened in the heat-up while the plate's controller does not answer")
cfg, clock, m, log, sup = rig(); w = m.world
def a(w):
    w.lid_closed = False
    def dead(*a, **k): raise OSError("SOLO plate: no response")
    m.plate.run = dead; m.plate.set_sv = dead
on_state(sup, w, clock, S.HEAT, 60.0, a)
s = sup.run([0], finish=False)
print("   result", s["result"], (s["fault"] or {}).get("code"), "| HEAT_EN", m.io.out["HEAT_EN"], "| plate PID running", m.plate.running, "block", m.block.running,
      "| sup.heating", sup.heating)
print("   errors logged:", [e.get("message", e.get("text", ""))[:60] for e in log.events if e["kind"] == "error"])

print("B. the chain proof test run hot (after start-up): heaters while the lid is open")
cfg, clock, m, log, sup = rig(); w = m.world
sup.connect(); sup.startup()
obs = []
def operate(dev, op):
    if dev == "lid": w.lid_closed = not op
    elif dev == "estop": w.estop_ok = not op
    elif dev == "key": w.key_on = not op
    else: w.tube_closed = not op
    if not op:
        obs.append((dev, bool(m.io.out["HEAT_EN"]), bool(m.plate.running), round(w.Tp, 1)))
        w.at(clock.now() + 1.0, lambda w: setattr(w, "reset_pressed", True) if hasattr(w, "reset_pressed") else None)
try:
    rows = commission.chain_proof_test(sup, devices=("lid",), operate=operate, timeout=30.0)
    print("   rows", rows)
except Fault as f:
    print("   fault", f.code, f.message[:80])
print("   at the moment the lid was shut again (device, HEAT_EN, PID running, plate C):", obs)

print("C. E-stop in a cold bench move with the chain open (the case the notes leave open)")
cfg, clock, m, log, sup = rig(); w = m.world
sup.connect()
for ax in (m.piston, m.recoater): ax.home(wait=False)
sup.wait_until(lambda: not (m.piston.busy() or m.recoater.busy()), 60.0)
print("   chain closed at the start:", bool(sup.snap["SAFETY_OK"]))
x0 = m.recoater.position()
w.at(clock.now() + 0.2, lambda w: setattr(w, "estop_ok", False))
try:
    sup.move(m.recoater, x0 + 60.0, 30.0)
    print("   no fault; the recoater went %.1f mm with the E-stop in" % (m.recoater.position() - x0))
except Fault as f:
    print("   fault", f.code, "after %.1f mm" % (m.recoater.position() - x0))

print("K. the lid opened while both stages home cold (no build running, as on a commissioning bench)")
cfg, clock, m, log, sup = rig(); w = m.world
sup.connect()
w.axes["piston"].pos = 20.0; w.axes["recoater"].pos = 100.0
p0, r0 = w.axes["piston"].pos, w.axes["recoater"].pos
for ax in (m.piston, m.recoater): ax.home(wait=False)
w.at(clock.now() + 0.2, lambda w: setattr(w, "lid_closed", False))
seen = {}
w.at(clock.now() + 0.4, lambda w: seen.update(p=w.axes["piston"].pos, r=w.axes["recoater"].pos))
try:
    sup.wait_until(lambda: not (m.piston.busy() or m.recoater.busy()), 60.0)
    print("   no fault; after the lid opened the piston went %.1f mm and the recoater %.1f mm; warnings %s" % (abs(w.axes["piston"].pos - seen["p"]), abs(w.axes["recoater"].pos - seen["r"]), sorted(sup.warned)))
except Fault as f:
    print("   fault", f.code, f.message[:70])

print("H. the lid opened while the vibrator doses at the park, cold, outside a build")
cfg, clock, m, log, sup = rig(); w = m.world
sup.connect()
for ax in (m.piston, m.recoater): ax.home(wait=False)
sup.wait_until(lambda: not (m.piston.busy() or m.recoater.busy()), 60.0)
sup.move(m.recoater, cfg.motion.stage_x(cfg.motion.park_left_x))
w.lid_closed = False
x0 = m.recoater.position()
try:
    sup.spread("probe", state=False)
    print("   no fault")
except Fault as f:
    on = [e for e in log.events if e["kind"] == "info"]
    print("   fault", f.code, "| recoater moved %.2f mm | vibrator now %s" % (m.recoater.position() - x0, m.io.out["VIBRATOR"]))
