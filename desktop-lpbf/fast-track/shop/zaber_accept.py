"""zaber_accept.py: the used X-LSM150A's acceptance test, inside its eBay return window (rubber-duck section 7).

Written Dec 19, 2026 for the rubber-duck; so far it has run only with --sim (no stage in hand yet).

It runs on any firmware the stage may have. PR 484's zaber_bench.py and ftctl's ZaberAxis pass a speed and an
acceleration with every move, which the ASCII protocol accepts only from firmware 7.25 ("Introduced in 7.25", Zaber
ASCII protocol manual, read 2026-12-19). Below 7.25 this script sets the maxspeed and accel settings instead. The
drift check (`tools gotolimit home neg 1 0`, the stage's stand-in for an encoder) needs firmware 7.07 or later (PR 510).

    python zaber_accept.py --port COM5                       # Windows: X-USBDC's port
    python zaber_accept.py --port /dev/ttyUSB0 --cap 0.36    # also the capped-current strokes (step 4)
    python zaber_accept.py --sim                             # no stage: checks the script

Steps (rows go to zaber_accept.csv, settings to zaber_settings.csv; nothing is changed on the stage except speed,
accel and, with --cap, the run current, which is put back at the end):
  1. identify: model, serial, firmware, supply voltage, temperature, warning flags; save the settings below
  2. home --homes times; after each, the sensor edge as the controller sees it (firmware 7.07+)
  3. --strokes full strokes (1 mm to travel-1 mm) at --speed, then the drift check
  4. with --cap F: the run current at F x the stage's own, the same strokes (hang the 5 N drag first), the drift check
PASS needs no fault flag (F...), every home to complete, and drift under 12 um after each stroke set: a stalled
stepper loses whole electrical cycles, 4 full steps = 12.2 um on this 0.6096 mm lead (model).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import random

VMAX, TRAVEL, STALL_UM = 26.0, 152.4, 12.0          # X-LSM150A: 26 mm/s, 152.4 mm (zaber.com, read 2026-12-19)
SETTINGS = ["maxspeed", "accel", "limit.min", "limit.max", "limit.home.preset", "driver.current.run",
            "driver.current.hold", "knob.enable", "knob.mode", "comm.alert", "system.voltage", "system.temperature"]


class Sim:
    """Stands in for the stage: firmware 6.25 by default, so the settings path is exercised."""
    name, serial, fw = "X-LSM150A (sim)", 0, (6, 25)

    def __init__(self):
        self.pos, self.s = 0.0, {k: 1.0 for k in SETTINGS}

    def home(self): self.pos = 0.0
    def move(self, mm, v=None, a=None): self.pos = mm
    def position_um(self): return self.pos * 1000.0
    def flags(self): return set()
    def get(self, k): return self.s.get(k, float("nan"))
    def set(self, k, v): self.s[k] = v
    def edge_um(self): return random.gauss(0.0, 0.8) if self.fw >= (7, 7) else None


class Stage:
    def __init__(self, port):
        from zaber_motion import Units
        from zaber_motion.ascii import Connection
        self.U, self.conn = Units, Connection.open_serial_port(port)
        devs = self.conn.detect_devices()
        dev = next((d for d in devs if "LSM150" in d.name), None)
        if dev is None:
            raise SystemExit(f"no X-LSM150 on {port}: {[d.name for d in devs]}")
        self.ax, self.name, self.serial = dev.get_axis(1), dev.name, dev.serial_number
        fv = dev.firmware_version
        self.fw = (fv.major, fv.minor)

    def home(self): self.ax.home()

    def move(self, mm, v=None, a=None):
        U = self.U
        if self.fw >= (7, 25):
            self.ax.move_absolute(mm, U.LENGTH_MILLIMETRES, velocity=v or 0,
                                  velocity_unit=U.VELOCITY_MILLIMETRES_PER_SECOND, acceleration=a or 0,
                                  acceleration_unit=U.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED)
        else:                       # older firmware rejects 'move abs <pos> <speed> <accel>': set the settings instead
            if v:
                self.ax.settings.set("maxspeed", v, U.VELOCITY_MILLIMETRES_PER_SECOND)
            if a:
                self.ax.settings.set("accel", a, U.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED)
            self.ax.move_absolute(mm, U.LENGTH_MILLIMETRES)

    def position_um(self): return self.ax.get_position(self.U.LENGTH_MICROMETRES)
    def flags(self): return set(self.ax.warnings.get_flags())
    def get(self, k):
        try:
            return self.ax.settings.get(k)
        except Exception:                                # noqa: BLE001 (a device-scope setting: system.*, comm.*)
            return self.ax.device.settings.get(k)

    def set(self, k, v): self.ax.settings.set(k, v)

    def edge_um(self):
        """The home sensor's edge less where the last home put it (um); None below firmware 7.07."""
        if self.fw < (7, 7):
            return None
        self.ax.generic_command("tools gotolimit home neg 1 0")
        self.ax.wait_until_idle()
        return self.position_um() - self.ax.settings.get("limit.home.preset", self.U.LENGTH_MICROMETRES)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port")
    ap.add_argument("--sim", action="store_true")
    ap.add_argument("--sim-fw", default="6.25", help="the simulated stage's firmware, e.g. 7.30")
    ap.add_argument("--homes", type=int, default=20)
    ap.add_argument("--strokes", type=int, default=50)
    ap.add_argument("--speed", type=float, default=VMAX)
    ap.add_argument("--accel", type=float, default=260.0, help="mm/s2 (PR 510's estimate for this stage)")
    ap.add_argument("--cap", type=float, default=0.0, help="run current as a fraction of the stage's own (step 4)")
    ap.add_argument("--out", default="zaber_accept.csv")
    a = ap.parse_args()
    if not (a.sim or a.port):
        ap.error("give --port, or --sim")
    st = Sim() if a.sim else Stage(a.port)
    if a.sim:
        st.fw = tuple(int(x) for x in a.sim_fw.split("."))
    rows, fails = [], []
    now = lambda: dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log = lambda step, n, what, val: rows.append([now(), st.name, st.serial, "%d.%02d" % st.fw, step, n, what, val])

    # 1. identify, and save the last owner's settings before anything changes them
    with open(os.path.join(os.path.dirname(os.path.abspath(a.out)), "zaber_settings.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["setting", "value"])
        for k in SETTINGS:
            try:
                w.writerow([k, st.get(k)])
            except Exception as e:                       # noqa: BLE001 (a setting this firmware lacks)
                w.writerow([k, f"n/a: {e}"])
    print(f"{st.name}, serial {st.serial}, firmware {st.fw[0]}.{st.fw[1]:02d}")
    if st.fw < (7, 25):
        print("firmware below 7.25: speed and accel go through the settings (zaber_bench.py and ftctl need this too)")
    if st.fw < (7, 7):
        print("firmware below 7.07: no drift check on the home sensor (FT-1 would rely on full re-homes)")
    log(1, 0, "flags", " ".join(sorted(st.flags())))

    def check_flags(step, n):
        bad = {f for f in st.flags() if f.startswith("F")}
        if bad:
            fails.append(f"step {step}, {n}: fault flags {sorted(bad)}")
            log(step, n, "fault", " ".join(sorted(bad)))

    # 2. homes, each from a different place (home once first: an unhomed stage moves only toward its sensor)
    st.home()
    for n in range(1, a.homes + 1):
        st.move(random.uniform(5.0, TRAVEL - 5.0), a.speed, a.accel)
        st.home()
        e = st.edge_um()
        log(2, n, "home_edge_um", "" if e is None else round(e, 2))
        check_flags(2, n)

    def strokes(step):
        st.home()
        for n in range(1, a.strokes + 1):
            st.move(TRAVEL - 1.0, a.speed, a.accel)
            st.move(1.0, a.speed, a.accel)
            check_flags(step, n)
        e = st.edge_um()
        log(step, a.strokes, "drift_um", "" if e is None else round(e, 2))
        if e is not None and abs(e) >= STALL_UM:
            fails.append(f"step {step}: drift {e:.1f} um after {a.strokes} strokes (lost steps)")

    strokes(3)
    if a.cap:
        i0 = st.get("driver.current.run")
        st.set("driver.current.run", int(round(i0 * a.cap)))      # an integer setting in the stage's own units
        input("Step 4: hang the 5 N drag on the carriage, then press Enter ") if not a.sim else None
        try:
            strokes(4)
        finally:
            st.set("driver.current.run", i0)
    new = not os.path.exists(a.out)
    with open(a.out, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "model", "serial", "firmware", "step", "n", "what", "value"])
        w.writerows(rows)
    print("PASS" if not fails else "FAIL:\n  " + "\n  ".join(fails))
    print(f"{len(rows)} rows -> {a.out}; settings -> zaber_settings.csv. Then PR 484's T1 at point C with the indicator.")


if __name__ == "__main__":
    main()
