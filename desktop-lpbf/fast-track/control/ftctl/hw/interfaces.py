"""Small hardware interfaces the supervisor talks to. Each has a simulated backend (sim.py) and a real one."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Optional, Set

# Names of the Pi I/O node's channels (see io-list.csv for the wiring)
OUTPUTS = ("ARGON", "ARGON_LOW", "VENT", "TRACE_SAMPLE", "VIBRATOR", "HEAT_EN", "LEDS", "BEACON", "BLOWER")
INPUTS = ("SAFETY_OK", "WATER_OK", "LID_CLOSED", "LASER_PS_ACTIVE", "LASER_EMISSION", "LASER_READY", "LIMIT_OK",
          "ROOM_O2_OK", "K1_ON", "SIGN_LIT", "LOOP_FLOW_OK", "BOX_P_OK",   # #426: BLOWER and the last two: the
          # recirculating loop (io-list.csv G-10 to G-12); with no loop fitted they read False and nothing reads them
          "ESTOP_OK", "TUBE_CLOSED", "KEY_ON", "K6_RELEASED", "PUMP_ON", "ON_BATTERY", "DI_OK",
          "LOW_BATTERY", "UPS_OK")   # issue 490: the UPS's low-battery flag and whether it answers (NUT, hw/nut.py)
# issue 490: a monitor input per safety contact (the E-stop's fourth block, the beam-tube switch's NO, the key's fourth
# block; LID_CLOSED was already one), K6's NC (the cooling string's relay: WATER_OK is its third NO), the pump
# contactor K7's aux contact and the UPS's on-battery contact. All on an 8-channel RS-485 DI module on the Pi
# (io-list P-10), with WATER_OK and LID_CLOSED moved there so GPIO 2 and 3 are free for the SHT45's I2C. DI_OK is
# False while that module isn't answering (its inputs then read open: never a good reading).
MONITOR_INPUTS = ("ESTOP_OK", "LID_CLOSED", "TUBE_CLOSED", "KEY_ON", "WATER_OK", "K6_RELEASED", "PUMP_ON",
                  "ON_BATTERY")
TEMPS = ("window", "beam_tube", "box_air", "stage")
ANALOG = ("o2_ppm", "o2_pct", "room_o2_pct", "h2o_fp_C",   # h2o_fp_C: the loop's dew-point transmitter (#426); NaN
                                                           # without it
          "room_C", "room_rh_pct", "loop_supply_C")      # issue 490: the SHT45 (room air) and the chilled-water loop
          # SOLO's PV (its supply after the heat exchanger); NaN when not fitted or not answering


class ScanCard(ABC):
    """SCANLAB RTC5 (or its simulation): one list per layer."""

    @abstractmethod
    def open(self) -> None: ...

    @abstractmethod
    def load_layer(self, layer, laser_cfg) -> dict:
        """Write the layer's list (jumps, marks, power, speed, delays, markers). Returns its planned timing."""

    @abstractmethod
    def start(self) -> None: ...

    @abstractmethod
    def busy(self) -> bool: ...

    @abstractmethod
    def stop(self) -> None:
        """stop_execution: laser signals off now, analog out to its default (0 V), marker low."""

    @abstractmethod
    def head_status(self) -> Dict[str, bool]:
        """{'power': ..., 'temp': ..., 'pos_x': ..., 'pos_y': ...} from the XY2-100 status word."""

    @abstractmethod
    def last_error(self) -> int: ...

    def list_time(self) -> Optional[float]:
        """The card's own measurement of the last list (save_and_restart_timer / get_time), if any."""
        return None

    def trace(self) -> Optional[dict]:
        """Signals recorded on the card during the last list (set_trigger4 / get_waveform), if any."""
        return None

    def close(self) -> None:
        pass


class Laser(ABC):
    """IPG YLR over RS-232 (or its simulation). Power and gate come from the RTC5, not from here."""

    @abstractmethod
    def open(self) -> None: ...

    @abstractmethod
    def configure(self) -> None:
        """External analog control and modulation on, hardware emission control off, guide off."""

    @abstractmethod
    def emission(self, on: bool) -> None: ...

    @abstractmethod
    def status(self) -> int:
        """The 32-bit STA word."""

    @abstractmethod
    def reset_errors(self) -> None: ...

    def guide(self, on: bool) -> None:
        pass

    def close(self) -> None:
        pass


class Axis(ABC):
    """One Zaber stage axis in mm (or its simulation)."""

    name: str = "axis"

    @abstractmethod
    def home(self, wait: bool = True) -> None: ...

    @abstractmethod
    def move_abs(self, pos_mm: float, speed: Optional[float] = None, accel: Optional[float] = None,
                 wait: bool = False) -> None: ...

    @abstractmethod
    def position(self) -> float: ...

    @abstractmethod
    def busy(self) -> bool: ...

    @abstractmethod
    def stop(self) -> None: ...

    @abstractmethod
    def flags(self) -> Set[str]:
        """Zaber warning flags (two letters each; F* are faults)."""

    full_step_um: float = float("nan")      # the motor's full step at the carriage (issue 490: the stroke check)
    count_um: float = float("nan")          # one encoder count at the carriage

    def following_error_um(self) -> Optional[float]:
        """The encoder's following error (Zaber encoder.pos.error = pos - encoder.pos) in um, or None if the axis has
        no encoder. Its size is the stepper's load angle: Config.stroke."""
        return None


class HeaterZone(ABC):
    """One stand-alone PID controller with its SSR (or its simulation)."""

    name: str = "zone"

    @abstractmethod
    def pv(self) -> float:
        """Process value in C; NaN if the thermocouple is open."""

    @abstractmethod
    def set_sv(self, celsius: float) -> None: ...

    @abstractmethod
    def run(self, on: bool) -> None: ...

    def output_pct(self) -> float:
        return float("nan")


class IoNode(ABC):
    """The Raspberry Pi 5 I/O node: relays, opto inputs, slow thermocouples and 4-20 mA inputs."""

    @abstractmethod
    def set(self, name: str, on: bool) -> None: ...

    @abstractmethod
    def get(self, name: str) -> bool: ...

    @abstractmethod
    def temps(self) -> Dict[str, float]: ...

    @abstractmethod
    def analog(self) -> Dict[str, float]: ...

    def snapshot(self) -> Dict[str, float]:
        """All inputs, temperatures and analog values in one request."""
        d = {k: self.get(k) for k in INPUTS}
        d.update(self.temps())
        d.update(self.analog())
        return d

    def heartbeat(self) -> None:
        pass


class Camera(ABC):
    @abstractmethod
    def capture(self, tag: str, layer: int) -> Optional[str]:
        """Take a frame; return where it was saved (or None). A camera that can also hand the frame over returns a
        dict(path=..., image=2-D numpy array binned to Config.spread.px_mm): the spread check reads it (issue 490)."""


class Recorder(ABC):
    """The fast recorder (PicoScope 4824A, hw/picoscope.py; issue 490): one acquisition a layer, on its own clock,
    tied to the supervisor's by the layer marker on channel D."""

    def open(self, path: str) -> None:
        """Where the layers go (the supervisor passes <log dir>/<name>-scope.h5 when it connects)."""

    @abstractmethod
    def arm(self, layer: int, t: float) -> None:
        """Start streaming before the layer's list starts (t: the supervisor's clock)."""

    @abstractmethod
    def stop(self, layer: int, t: float) -> Optional[dict]:
        """Stop after the list ends; store the layer. Returns a short summary (samples, channels, file) or None."""

    def close(self) -> None:
        pass


@dataclass
class Machine:
    scan: ScanCard
    laser: Laser
    piston: Axis
    recoater: Axis
    plate: HeaterZone
    block: HeaterZone
    io: IoNode
    camera: Optional[Camera] = None
    world: object = None        # the simulation, when there is one
    recorder: Optional[Recorder] = None     # issue 490: the PicoScope (None: not fitted)
