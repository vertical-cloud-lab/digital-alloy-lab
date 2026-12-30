"""On a joined tree: the 1a case (lid opened 0.3 s into layer 1's list, shut 60 s later), with the times the lid
opened and shut and every heater and hold event, and whether HEAT_EN was on while the lid was open.
hold_heat.py <joined control> [estop]"""
import json, runpy, sys
dest = sys.argv[1]
what = sys.argv[2] if len(sys.argv) > 2 else "lid"
sys.argv = ["pr510_scenarios.py", dest, "/dev/null", "fake"]
g = runpy.run_path(f"{dest}/tests/pr510_scenarios.py", run_name="not_main")
r = g["make"]("fake", hold=True)
marks = {}
attr = "lid_closed" if what == "lid" else "estop_ok"

def open_it(rig):
    setattr(rig.w, attr, False)
    marks["open"] = rig.clock.now()

    def shut(w):
        setattr(w, attr, True)
        marks["shut"] = rig.clock.now()
    rig.w.at(rig.clock.now() + 60.0, shut)
r.in_layer(1, 0.3, open_it)
heat_on = []
io = r.m.io
orig = io.set

def spy(name, on):
    if name == "HEAT_EN":
        heat_on.append((round(r.clock.now(), 2), bool(on)))
    return orig(name, on)
io.set = spy
out = g["run"](r)
print("result", out["result"], out["fault"], "layers", out["layers_done"])
print("opened at", round(marks["open"], 2), "shut at", round(marks.get("shut", -1), 2))
print("HEAT_EN writes:", heat_on)
for e in r.log.events:
    if e["kind"] in ("heaters", "hold", "fault") or e["code"] in ("HOLD",):
        print(round(e["t"], 2), e["kind"], e["code"], (e.get("text") or "")[:110])
k1 = [(round(s["t"], 1), s.get("k1_on"), s.get("safety_ok")) for s in r.log.samples
      if marks["open"] - 1 <= s["t"] <= marks.get("shut", 1e9) + 1]
on_open = [x for x in k1 if x[1] == 1.0 and marks["open"] < x[0] < marks.get("shut", 1e9)]
print("samples with the lid open:", len([x for x in k1 if marks["open"] < x[0] < marks.get("shut", 1e9)]),
      "of them K1_ON (heater supply on):", len(on_open))
