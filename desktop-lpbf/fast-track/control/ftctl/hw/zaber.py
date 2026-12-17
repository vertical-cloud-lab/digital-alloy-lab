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


class ZaberAxis(Axis):
    def __init__(self, axis, name: str, vmax: float, amax: float):
        from zaber_motion import Units
        self.ax = axis
        self.name = name
        self.vmax = vmax
        self.amax = amax
        self.thrust_N = THRUST_N.get(name, float("nan"))
        self.full_step_um = FULL_STEP_UM.get(name, float("nan"))
        self.count_um = COUNT_UM.get(name, float("nan"))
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

    def set_run_current(self, fraction: float) -> None:
        """Scale the motor's run current (and so its thrust) for the hot piston stall-margin test (commission.py)."""
        st = self.ax.settings
        if not hasattr(self, "_i_run0"):
            self._i_run0 = st.get("driver.current.run")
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

    def diagnostics(self) -> Dict[str, float]:
        st = self.ax.device.settings
        return dict(voltage_V=st.get("system.voltage"), temperature_C=st.get("system.temperature"))


def open_chain(port: str, devices_by_role: Optional[Dict[str, str]] = None):
    """Open the daisy chain on a serial port and return {'piston': ZaberAxis, 'recoater': ZaberAxis}.
    devices_by_role: the model each role must be (default DEVICES, FT-1's; DEVICES_FT1V for FT-1V)."""
    from zaber_motion.ascii import Connection
    want = devices_by_role or DEVICES
    conn = Connection.open_serial_port(port)
    devices = conn.detect_devices()
    found: Dict[str, ZaberAxis] = {}
    for dev in devices:
        for role, model in want.items():
            if model in dev.name:
                found[role] = ZaberAxis(dev.get_axis(1), role, *SPEC[role])
    missing = set(want) - set(found)
    if missing:
        conn.close()
        raise RuntimeError(f"Zaber chain on {port}: no {', '.join(sorted(missing))} among {[d.name for d in devices]}")
    found["_connection"] = conn
    return found
