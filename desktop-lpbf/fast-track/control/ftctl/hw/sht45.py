"""Sensirion SHT45 room temperature and humidity sensor on the Pi's I2C (issue 490; parts-loop.csv W29, the Adafruit
5665 breakout; io-list W-03), and the dew point the supervisor checks at arming.

Wiring: the breakout's STEMMA QT lead to the Pi's header: 3.3 V (pin 1), SDA GPIO 2 (pin 3), SCL GPIO 3 (pin 5), GND
(pin 6). GPIO 2 and 3 were WATER_OK and LID_CLOSED, which move to the RS-485 DI module (io-list P-10) so I2C1 is free.
The sensor sits on the cabinet's outside, away from the heater supply and the laser's exhaust, at bench height.

Protocol (Sensirion SHT4x datasheet): write 0xFD (measure, high repeatability), wait at least 8.3 ms, read 6 bytes:
T msb, T lsb, CRC, RH msb, RH lsb, CRC. CRC-8: polynomial 0x31, initial 0xFF. T = -45 + 175 x S_T / 65535 (C);
RH = -6 + 125 x S_RH / 65535 (%), clipped to 0-100. Address 0x44.

Dew point: the Magnus formula with Sonntag's coefficients (a = 17.62, b = 243.12 C), the one cooling/README.md §2.4's
table uses (22 C at 50 % RH: 11.1 C).
"""
from __future__ import annotations

import math
import time
from typing import Optional, Tuple

ADDRESS = 0x44
CMD_MEASURE_HIGH = 0xFD


def crc8(data: bytes) -> int:
    crc = 0xFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x31) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def convert(raw: bytes) -> Tuple[float, float]:
    """6 bytes from the sensor -> (T in C, RH in %). A CRC error raises ValueError: never a wrong reading."""
    if len(raw) != 6:
        raise ValueError(f"SHT45: {len(raw)} bytes, want 6")
    for i in (0, 3):
        if crc8(raw[i:i + 2]) != raw[i + 2]:
            raise ValueError(f"SHT45: CRC error in bytes {i}-{i + 2}")
    st = raw[0] << 8 | raw[1]
    srh = raw[3] << 8 | raw[4]
    t = -45.0 + 175.0 * st / 65535.0
    rh = min(max(-6.0 + 125.0 * srh / 65535.0, 0.0), 100.0)
    return t, rh


def dew_point_C(t_C: float, rh_pct: float) -> float:
    """Dew point over water (Magnus, Sonntag 1990: a = 17.62, b = 243.12 C)."""
    if not (math.isfinite(t_C) and math.isfinite(rh_pct)) or rh_pct <= 0:
        return float("nan")
    a, b = 17.62, 243.12
    g = math.log(rh_pct / 100.0) + a * t_C / (b + t_C)
    return b * g / (a - g)


class Sht45:
    """The sensor through smbus2 (pip install smbus2 on the Pi). read() -> (T, RH); NaN, NaN after two failures in a
    row, so the supervisor sees a lost sensor as a lost signal, never as a good reading."""

    def __init__(self, bus: int = 1, address: int = ADDRESS, i2c=None, min_period_s: float = 1.0):
        if i2c is None:
            from smbus2 import SMBus
            i2c = SMBus(bus)
        self.i2c = i2c
        self.address = address
        self.min_period_s = min_period_s
        self._t = -1e9
        self._last = (float("nan"), float("nan"))

    def _measure(self) -> Tuple[float, float]:
        from smbus2 import i2c_msg
        self.i2c.i2c_rdwr(i2c_msg.write(self.address, [CMD_MEASURE_HIGH]))
        time.sleep(0.010)
        msg = i2c_msg.read(self.address, 6)
        self.i2c.i2c_rdwr(msg)
        return convert(bytes(list(msg)))

    def read(self) -> Tuple[float, float]:
        now = time.monotonic()
        if now - self._t < self.min_period_s:
            return self._last
        self._t = now
        for _ in range(2):
            try:
                self._last = self._measure()
                return self._last
            except (OSError, ValueError):
                continue
        self._last = (float("nan"), float("nan"))
        return self._last


def margin_K(room_C: float, room_rh_pct: float, supply_C: Optional[float]) -> float:
    """The loop's supply less the room's dew point, in K (NaN if either is unknown)."""
    td = dew_point_C(room_C, room_rh_pct)
    if supply_C is None or not math.isfinite(supply_C) or not math.isfinite(td):
        return float("nan")
    return supply_C - td
