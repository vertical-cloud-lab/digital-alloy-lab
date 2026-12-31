"""Zaber X-VSR20A-E01 (piston) and X-LSM150B-E03 (recoater) through zaber-motion (ASCII protocol).

FT-1's recoater is the X-LSM150B-E03 (152.4 mm) since 2026-12-09 (PR 339 §5.3); FT-1V keeps the X-LSM100B-E03
(101.6 mm), so it opens the chain with ``open_chain(port, DEVICES_FT1V)``.

Both stages have built-in controllers, daisy-chained on 4-pin M8 Prev/Next cables that carry RS-232 and the 24-48 V
supply (pin 1 power, max 4 A; Zaber X-VSR-E and X-LSM-E manuals); 115,200 baud 8N1 by default. One supply feeds the
chain: the stages draw at most 0.95 A (X-VSR20A-E01) and 0.35 A (X-LSM150B-E03, as the X-LSM100B-E03) (zaber.com specs,
read 2026-11-27 and 2026-12-09).
Warning flags starting with F are faults (FS stalled and stopped, FD driver disabled, FE limit error, FT excessive
twist, FQ encoder error, FM motor temperature, FV over/under voltage, FF critical system error, ...).
"""
from __future__ import annotations

from typing import Dict, Optional, Set

from .interfaces import Axis

DEVICES = {"piston": "X-VSR20A", "recoater": "X-LSM150B"}
DEVICES_FT1V = {"piston": "X-VSR20A", "recoater": "X-LSM100B"}
SPEC = {"piston": (48.0, 200.0), "recoater": (104.0, 1000.0)}     # max speed mm/s (zaber.com), accel mm/s2 (estimate)
THRUST_N = {"piston": 100.0, "recoater": 25.0}                    # continuous thrust (zaber.com, read 2026-11-27)
# issue 490: a full step and an encoder count at the carriage. X-VSR20A-E01: 1.2192 mm a turn, 200 steps, 500 CPR
# quadrature (2,000 states); X-LSM150B-E03 (and -100B-E03): 2.4384 mm a turn, 200 steps, 200 CPR (800 states) (zaber.com)
FULL_STEP_UM = {"piston": 6.096, "recoater": 12.192}
COUNT_UM = {"piston": 0.6096, "recoater": 3.048}
MICROSTEPS = 64                                                    # Zaber's default resolution (microsteps a step)
# issue 544 (the $35,000 cap): the recoater is a used X-LSM150A (eBay; issue 483's option H) and the piston the BYU-built
# screw stage (hw/stepdir.py), so the chain has one stage. X-LSM150A: 0.6096 mm a turn, 200 steps (3.048 um a full
# step), 26 mm/s, 25 N, a Hall home sensor and no encoder (zaber.com, read 2026-12-17)
DEVICES_NOW = {"recoater": "X-LSM150A"}
MODEL_SPEC = {"X-LSM150A": (26.0, 260.0)}       # max speed mm/s (zaber.com), accel mm/s2 (estimate)
MODEL_FULL_STEP_UM = {"X-LSM150A": 3.048}


class ZaberAxis(Axis):
    def __init__(self, axis, name: str, vmax: float, amax: float, model: str = ""):
        from zaber_motion import Units
        self.ax = axis
        self.name = name
        self.vmax = vmax
        self.amax = amax
        self.thrust_N = THRUST_N.get(name, float("nan"))
        self.full_step_um = MODEL_FULL_STEP_UM.get(model, FULL_STEP_UM.get(name, float("nan")))
        self.count_um = float("nan") if model in MODEL_FULL_STEP_UM else COUNT_UM.get(name, float("nan"))
        self.U = Units

    def home(self, wait: bool = True) -> None:
        self.ax.home(wait_until_idle=wait)

    def move_abs(self, pos_mm: float, speed: Optional[float] = None, accel: Optional[float] = None,
                 wait: bool = False) -> None:
        U = self.U
        self.ax.move_absolute(pos_mm, U.LENGTH_MILLIMETRES, wait_until_idle=wait,
                              velocity=min(speed or self.vmax, self.vmax), velocity_unit=U.VELOCITY_MILLIMETRES_PER_SECOND,
                              acceleration=accel or self.amax, acceleration_unit=U.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED)

    def position(self) -> float:
        return self.ax.get_position(self.U.LENGTH_MILLIMETRES)

    def busy(self) -> bool:
        return self.ax.is_busy()

    def stop(self) -> None:
        self.ax.stop(wait_until_idle=False)

    def flags(self) -> Set[str]:
        return set(self.ax.warnings.get_flags())

    def clear_flags(self) -> Set[str]:
        return set(self.ax.warnings.clear_flags())

    def powered_now(self) -> bool:
        """Whether its controller answers: it doesn't while K8 is out (PR 675's wire list, wiring/README.md §3.10), and
        once it does again it has no reference (WR) until homed."""
        try:
            self.ax.warnings.get_flags()
            return True
        except Exception:                                # noqa: BLE001 (zaber_motion's timeout or connection error)
            return False

    def set_run_current(self, fraction: float) -> None:
        """Scale the motor's run current (and so its thrust) for the hot piston stall-margin test (commission.py) and
        the X-LSM150A's cap. A fraction of the stage's factory default (get_default), not of what it holds now: the
        setting survives a power cycle, so a cap from the last run would compound (issue 490 review). With no default
        to read, the value now."""
        st = self.ax.settings
        if not hasattr(self, "_i_run0"):
            try:
                self._i_run0 = float(st.get_default("driver.current.run"))
            except Exception:                            # noqa: BLE001 (no default in the device database)
                self._i_run0 = float(st.get("driver.current.run"))
        st.set("driver.current.run", self._i_run0 * fraction)

    def following_error_um(self) -> Optional[float]:
        """encoder.pos.error (= pos - encoder.pos, read-only; Zaber ASCII protocol manual) in um: the load angle the
        stroke check reads (issue 490). In native units (microsteps) if the library can't convert the setting."""
        st = self.ax.settings
        try:
            return float(st.get("encoder.pos.error", self.U.LENGTH_MICROMETRES))
        except Exception:                                # noqa: BLE001
            try:
                return float(st.get("encoder.pos.error")) * self.full_step_um / MICROSTEPS
            except Exception:                            # noqa: BLE001 (no encoder: the check is skipped)
                return None

    # issue 544: the used X-LSM150A (no encoder): a capped run current and speed, and the drift check on its home sensor
    def cap(self, run_current: float, vmax: float) -> None:
        """Cap the run current (a fraction of the stage's own) and the speed (mm/s, also as the stage's maxspeed)."""
        self.set_run_current(run_current)
        self.vmax = min(self.vmax, vmax)
        try:
            self.ax.settings.set("maxspeed", self.vmax, self.U.VELOCITY_MILLIMETRES_PER_SECOND)
        except Exception:                                # noqa: BLE001 (move_abs caps the speed anyway)
            pass

    def seek_home_sensor(self) -> bool:
        """Start a move to the home sensor's edge that leaves the position alone: `tools gotolimit home neg 1 0`
        (action 1, retract to the sensor's side, no position update; update 0, limit.min left alone; Zaber ASCII
        protocol manual, firmware 7.07 and later). False if the controller refuses it (older firmware)."""
        try:
            self.ax.generic_command("tools gotolimit home neg 1 0")
            return True
        except Exception:                                # noqa: BLE001 (RJ BADCOMMAND on older firmware)
            return False

    def drift_um(self) -> float:
        """After seek_home_sensor: where the controller thinks the sensor's edge is, less where the last home put it
        (limit.home.preset), in um. Positive: steps lost moving away from home (the blade held back)."""
        U = self.U
        pos = float(self.ax.get_position(U.LENGTH_MICROMETRES))
        try:
            preset = float(self.ax.settings.get("limit.home.preset", U.LENGTH_MICROMETRES))
        except Exception:                                # noqa: BLE001
            preset = 0.0
        return pos - preset

    def diagnostics(self) -> Dict[str, float]:
        st = self.ax.device.settings
        return dict(voltage_V=st.get("system.voltage"), temperature_C=st.get("system.temperature"))


def open_chain(port: str, devices_by_role: Optional[Dict[str, str]] = None):
    """Open the daisy chain on a serial port and return {'piston': ZaberAxis, 'recoater': ZaberAxis}.
    devices_by_role: the model each role must be (default DEVICES, FT-1's; DEVICES_FT1V for FT-1V; DEVICES_NOW for
    FT-1 under the $35,000 cap, whose piston comes from hw/stepdir.open_piston)."""
    from zaber_motion.ascii import Connection
    want = devices_by_role or DEVICES
    conn = Connection.open_serial_port(port)
    devices = conn.detect_devices()
    found: Dict[str, ZaberAxis] = {}
    for dev in devices:
        for role, model in want.items():
            if model in dev.name:
                found[role] = ZaberAxis(dev.get_axis(1), role, *MODEL_SPEC.get(model, SPEC[role]), model=model)
    missing = set(want) - set(found)
    if missing:
        conn.close()
        raise RuntimeError(f"Zaber chain on {port}: no {', '.join(sorted(missing))} among {[d.name for d in devices]}")
    found["_connection"] = conn
    return found
