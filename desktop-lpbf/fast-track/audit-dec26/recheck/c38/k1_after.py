"""On a joined tree: the E-stop pressed 0.3 s into layer 1's list and released 60 s later, the hold left waiting
(no resume asked for, ended by a 400 s hold timeout). Prints K1_ON, SAFETY_OK and the plate every ~20 s, to show
whether the heaters come back with the chain still open. k1_after.py <joined control>"""
import runpy, sys
dest = sys.argv[1]
sys.argv = ["pr510_scenarios.py", dest, "/dev/null", "fake"]
g = runpy.run_path(f"{dest}/tests/pr510_scenarios.py", run_name="not_main")
r = g["make"]("fake", hold=True)
r.w.auto_resume_s = 1e9            # nobody asks for the resume: the hold just waits
m = {}
def press(rig):
    rig.w.estop_ok = False; m["in"] = rig.clock.now()
    def out(w):
        w.estop_ok = True; m["out"] = rig.clock.now()
    rig.w.at(rig.clock.now() + 60.0, out)
r.in_layer(1, 0.3, press)
sup = r.supervisor()
sup.cfg.hold.timeout_s = 400.0
r.summary = sup.run([0, 1, 2, 3], finish=False)
print("E-stop in", round(m["in"], 1), "out", round(m["out"], 1), "result", r.summary["result"], r.summary["fault"])
sa = [(round(s["t"]), s["k1_on"], s["safety_ok"], round(s["plate_C"])) for s in r.log.samples if s["t"] > m["in"] - 2]
print("t, K1_ON, SAFETY_OK, plate_C every ~20 s:", sa[::20][:16])
