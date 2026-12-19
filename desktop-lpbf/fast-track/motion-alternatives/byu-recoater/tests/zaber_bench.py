"""zaber_bench.py: T1's stroke pattern on the used Zaber X-LSM150A, from a PC (Python 3, pip install zaber-motion).

The same pattern as bench_stroke.py on the BYU stage: a warm-up, then per point the master read before and after,
and 20 strokes that stop at the point (approached from the left), wait 1 s, take the indicator reading (typed here,
or Enter to write it on paper), then finish to the right park and come back. It logs the stage's own position after
each stop (the X-LSM150A has no encoder, so this is where it was told to be) and any warning flags, and appends the
rows to data/t1_blade.csv in the shared format.

    python zaber_bench.py --port COM5 --run zaber-26 --operator JS            # Windows
    python zaber_bench.py --port /dev/ttyUSB0 --run zaber-26 --points C        # one point
    python zaber_bench.py --sim --run test --n 3 --warm 2                      # no stage: checks the script
    python zaber_bench.py --port COM5 --park 0                                 # T1b: home, stop at x = 0, hold

The Zaber goes back to eBay if the BYU stage wins, so keep it returnable: no powder near it, ever; its own mounting
holes only; no cover off; keep the box. Its top speed is 26 mm/s, so spread and return both run at 26.
"""
from __future__ import annotations

import argparse
import atexit
import csv
import datetime as dt
import os
import time

PARK_L, PARK_R = -64.0, 76.5                 # T3 hopper parks, machine x (ftctl config.py PARKS["t3"])
OFFSET = 69.95                               # stage mm = machine x + this (config.py Motion.recoater_offset_mm)
POINTS = {"L": -45.0, "C": 0.0, "R": 45.0, "E1": 0.0, "E2": 0.0}
VMAX = 26.0                                  # X-LSM150A top speed, mm/s (zaber.com, read 2026-12-17)
TRAVEL = 152.4
HEADER = ["test", "stage", "run", "point", "kind", "stroke", "reading_um", "stop_mm", "time", "operator", "notes"]


class SimAxis:
    """Stands in for zaber_motion's Axis: prints nothing, just keeps the position."""
    def __init__(self):
        self.pos = 0.0

    def restore(self):
        pass

    def home(self):
        self.pos = 0.0

    def move_absolute(self, mm, *a, **k):
        time.sleep(0.01)
        self.pos = mm

    def get_position(self, *a):
        return self.pos

    def flags(self):
        return set()


class ZaberAxis:
    def __init__(self, port: str):
        from zaber_motion import Units
        from zaber_motion.ascii import Connection
        self.U = Units
        self.conn = Connection.open_serial_port(port)
        self.conn.enable_alerts()
        devs = self.conn.detect_devices()
        named = [d for d in devs if "LSM150" in d.name]
        if not named:
            raise SystemExit("no X-LSM150 found on %s (found: %s)" % (port, [d.name for d in devs]))
        self.dev = named[0]
        self.ax = self.dev.get_axis(1)
        fw = self.dev.firmware_version
        print("found %s, serial %s, firmware %s" % (self.dev.name, self.dev.serial_number, fw))
        # A speed and an acceleration with each move need firmware 7.25 or later ("Introduced in 7.25", Zaber's ASCII
        # protocol manual, as the base branch's shop/rubber-duck-dec18.md section 7 read it on Dec 19). A used stage
        # may be older: then set the maxspeed and accel settings before the moves instead, and put them back at the end.
        self.per_move = (fw.major, fw.minor) >= (7, 25)
        self.units = {"maxspeed": self.U.VELOCITY_MILLIMETRES_PER_SECOND,
                      "accel": self.U.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED}
        self.saved, self.now = {}, {}
        if not self.per_move:
            self.saved = {k: self.ax.settings.get(k, u) for k, u in self.units.items()}
            print("firmware below 7.25: speed and accel go through the maxspeed and accel settings (was %s); "
                  "they are put back at the end" % ", ".join("%s %g" % kv for kv in self.saved.items()))

    def home(self):
        self.ax.home()

    def _set(self, k, v):
        if self.now.get(k) != v:
            self.ax.settings.set(k, v, self.units[k])
            self.now[k] = v

    def move_absolute(self, mm, speed, accel):
        U = self.U
        if self.per_move:
            kw = dict(velocity=speed, velocity_unit=U.VELOCITY_MILLIMETRES_PER_SECOND)
            if accel > 0:
                kw.update(acceleration=accel, acceleration_unit=U.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED)
            self.ax.move_absolute(mm, U.LENGTH_MILLIMETRES, wait_until_idle=True, **kw)
            return
        self._set("maxspeed", speed)
        if accel > 0:
            self._set("accel", accel)
        self.ax.move_absolute(mm, U.LENGTH_MILLIMETRES, wait_until_idle=True)

    def restore(self):
        """Put back the speed and accel settings changed on firmware below 7.25."""
        for k, v in self.saved.items():
            self.ax.settings.set(k, v, self.units[k])

    def get_position(self):
        return self.ax.get_position(self.U.LENGTH_MILLIMETRES)

    def flags(self):
        return set(self.ax.warnings.get_flags())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", help="serial port of the X-USBDC (COM5, /dev/ttyUSB0)")
    ap.add_argument("--sim", action="store_true", help="no stage: check the script")
    ap.add_argument("--run", help="run name, e.g. zaber-26 (starts with a letter); not needed with --park")
    ap.add_argument("--park", type=float, help="T1b: home, move to this machine x (mm), stop and hold there; no rows")
    ap.add_argument("--points", default="L C R E1 E2")
    ap.add_argument("--n", type=int, default=20, help="strokes per point")
    ap.add_argument("--warm", type=int, default=50, help="warm-up strokes")
    ap.add_argument("--masters", type=int, default=3, help="master reads before and after each point")
    ap.add_argument("--speed", type=float, default=VMAX, help="spread speed, mm/s")
    ap.add_argument("--ret", type=float, default=VMAX, help="return speed, mm/s")
    ap.add_argument("--accel", type=float, default=1000.0, help="mm/s2 (config.py's estimate); 0 = the stage's own")
    ap.add_argument("--settle", type=float, default=1.0)
    ap.add_argument("--operator", default="--")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "t1_blade.csv"))
    a = ap.parse_args()
    if a.speed > VMAX or a.ret > VMAX:
        print("the X-LSM150A tops out at %g mm/s: clamping" % VMAX)
        a.speed, a.ret = min(a.speed, VMAX), min(a.ret, VMAX)
    for x in (PARK_L, PARK_R, *POINTS.values()):
        assert 1.0 <= x + OFFSET <= TRAVEL - 1.0, x
    if not (a.sim or a.port):
        ap.error("give --port, or --sim")
    if not a.run and a.park is None:
        ap.error("give --run (T1), or --park X (T1b)")
    ax = SimAxis() if a.sim else ZaberAxis(a.port)
    atexit.register(ax.restore)              # also after a fault, a q or Ctrl-C
    if a.park is not None:
        assert 1.0 <= a.park + OFFSET <= TRAVEL - 1.0, a.park
        ax.home()
        pos = a.park + OFFSET
        if a.sim:
            ax.move_absolute(pos)
        else:
            ax.move_absolute(pos, min(a.speed, VMAX), a.accel)
        print("parked at machine x %+.2f (stage %.2f mm). The stage holds it while powered; run T1b's stiffness "
              "check now." % (a.park, ax.get_position()))
        return
    new = not os.path.exists(a.out) or os.path.getsize(a.out) == 0
    f = open(a.out, "a", newline="")
    w = csv.writer(f)
    if new:
        w.writerow(HEADER)

    def go(x, v):
        if a.sim:
            ax.move_absolute(x + OFFSET)
        else:
            ax.move_absolute(x + OFFSET, v, a.accel)
        fl = ax.flags()
        if any(s.startswith("F") for s in fl):
            raise SystemExit("fault flags %s at x %+.2f: stop, read them in Zaber Launcher" % (sorted(fl), x))
        return fl

    def row(p, kind, k, r, stop, notes=""):
        w.writerow(["T1", "zaber", a.run, p, kind, k, r, stop, dt.datetime.now().strftime("%H:%M:%S"),
                    a.operator, notes])
        f.flush()

    def ask(prompt):
        while True:
            s = input(prompt + " > ").strip()
            if s.lower() == "q":
                raise SystemExit("stopped by the operator (rows so far are saved)")
            if s == "":
                return ""
            try:
                return "%g" % float(s)
            except ValueError:
                print("type a number in um, Enter (reading on paper), or q")

    ax.home()
    go(PARK_L, a.ret)
    print("warm-up: %d strokes at %g/%g mm/s" % (a.warm, a.speed, a.ret))
    for k in range(a.warm):
        go(PARK_R, a.speed)
        go(PARK_L, a.ret)
    for p in a.points.split():
        x = POINTS[p]
        go(PARK_L, a.ret)
        input("\nPOINT %s (x = %+.1f): set the indicator under it, then press Enter" % (p, x))
        for k in range(a.masters):
            row(p, "master", 0, ask("  master %s before, read %d/%d (um)" % (p, k + 1, a.masters)), "")
        input("  remove the master and retract the tip, then press Enter: the strokes start")
        for k in range(1, a.n + 1):
            fl = go(x, a.speed)
            time.sleep(a.settle)
            stop = ax.get_position()
            r = ask("  %s stroke %d/%d at x %+.1f: tip onto the target, read, retract (um)" % (p, k, a.n, x))
            row(p, "target", k, r, "%.4f" % stop, "%g/%g mm/s%s" % (a.speed, a.ret, (" flags " + " ".join(sorted(fl)))
                                                                    if fl else ""))
            go(PARK_R, a.speed)
            go(PARK_L, a.ret)
        for k in range(a.masters):
            row(p, "master", a.n, ask("  master %s after, read %d/%d (um)" % (p, k + 1, a.masters)), "")
    f.close()
    print("done: rows appended to", a.out)


if __name__ == "__main__":
    main()
