"""PR 510's monthly interlock_monitor_check on a joined tree, after startup (READY, heaters on): does C-38 end it?
monthly.py <joined control>"""
import runpy, sys
dest = sys.argv[1]
sys.argv = ["pr510_scenarios.py", dest, "/dev/null", "fake"]
g = runpy.run_path(f"{dest}/tests/pr510_scenarios.py", run_name="not_main")
from ftctl import commission
from ftctl.faults import Fault
r = g["make"]("fake", hold=False)
sup = r.supervisor()
sup.connect()
sup.startup()
attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
try:
    out = commission.interlock_monitor_check(sup, operate=lambda d, o: setattr(r.w, attr[d], not o),
                                             devices=("estop", "key", "lid", "beam_tube"))
    print("ran:", [(o["device"], o["passed"]) for o in out])
except Fault as e:
    print("ended by", e.code.value, e.message[:140], "| state", sup.sm.state.value, "heating", sup.heating)
