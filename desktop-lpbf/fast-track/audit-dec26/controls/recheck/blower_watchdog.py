"""C-14's fix moves LIMIT_OK and LASER_EMISSION to GPIO 5 and 6, which the gas loop's BLOWER and the door sign's
SIGN_LIT hold as options. This shows what happens if BLOWER leaves OUT_PINS but stays in the I/O node's watchdog
list (pinode.py's `for n in ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER")`): the real PiIoNode class on gpiozero's mock
pins, made-up readers for the HATs, no SOLO zones. Two supervisor sessions that each go quiet; HEAT_EN is read off
its mock pin. Usage: python blower_watchdog.py <control dir> [remove_blower: 0 or 1]"""
import json, sys, threading, time
ctl = sys.argv[1]
remove = len(sys.argv) > 2 and sys.argv[2] == "1"
sys.path.insert(0, ctl)
sys.dont_write_bytecode = True
from gpiozero.pins.mock import MockFactory
from ftctl.hw import pinode as pn
errors = []
threading.excepthook = lambda a: errors.append(f"{a.exc_type.__name__}: {a.exc_value}")
if remove:
    pn.OUT_PINS.pop("BLOWER")
factory = MockFactory()
node = pn.PiIoNode(pin_factory=factory, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, zones={},
                   watchdog_s=0.5)
heat = factory.pin(pn.OUT_PINS["HEAT_EN"])
out = dict(control=ctl, blower_removed_from_OUT_PINS=remove, sessions=[])
for session in (1, 2):
    node.touch()
    node.set("HEAT_EN", True)
    on = heat.state
    time.sleep(1.5)                 # the session goes quiet for 3 watchdog periods
    out["sessions"].append(dict(session=session, heat_en_after_set=bool(on), heat_en_after_quiet=bool(heat.state)))
out["watchdog_thread_alive"] = any(t.name and "_watchdog" in str(getattr(t, "_target", "")) for t in threading.enumerate())
out["thread_errors"] = errors
print(json.dumps(out, indent=1))
