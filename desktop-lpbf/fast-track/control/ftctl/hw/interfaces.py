"""Small hardware interfaces the supervisor talks to. Each has a simulated backend (sim.py) and a real one."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Set

# Names of the Pi I/O node's channels (see io-list.csv for the wiring)
OUTPUTS = ("ARGON", "ARGON_LOW", "VENT", "TRACE_SAMPLE", "VIBRATOR", "HEAT_EN", "LEDS", "BEACON", "BLOWER")
INPUTS = ("SAFETY_OK", "WATER_OK", "LID_CLOSED", "LASER_PS_ACTIVE", "LASER_EMISSION", "LASER_READY", "LIMIT_OK",
          "ROOM_O2_OK", "K1_ON", "SIGN_LIT", "LOOP_FLOW_OK", "BOX_P_OK")   # #426: BLOWER and the last two: the
          # recirculating loop (io-list.csv G-10 to G-12); with no loop fitted they read False and nothing reads them
TEMPS = ("window", "beam_tube", "box_air", "stage")
ANALOG = ("o2_ppm", "o2_pct", "room_o2_pct", "h2o_fp_C")   # h2o_fp_C: the loop's dew-point transmitter (#426); NaN
                                                           # without it


class ScanCardError(RuntimeError):
    """A scan card or controller failed or refused a command. `refusal` is the controller's own name for a refusal,
    when it gives one (the XY2-100 controller's NAK names: INTERLOCK, PERMIT, HEAD, FAULT, HW, LIMITS ...)."""
    refusal = ""


class ScanCard(ABC):
    """SCANLAB RTC5 (or its simulation): one list per layer.

    The methods after close() are for a controller that keeps permits and latched faults of its own and checks each list
    against rules (the Pico 2 XY2-100 board, hw/xy2.py). An RTC card has none of that: their defaults say so, and the
    supervisor's steps built on them (ftctl/scanctl.py) then do nothing."""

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

    def head_note(self) -> str:
        """More about the last head status read, for a fault's message (the raw frame and what is wrong with it)."""
        return ""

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

    def checkin(self) -> None:
        """The supervisor's loop is alive: called on every poll. A controller whose board wants a host beat that
        stops when the control program does (the XY2-100 board's IN4) passes it on (hw/beat.py)."""

    def controller(self) -> Optional[dict]:
        """None for a card with no permits or latched faults of its own. Otherwise its state now:
        permit (the board's gate-permit latch is set), waiting (which of "o2", "valve", "host" the latch's inputs
        lack now, so a RESET press would not take), safety_ok, armed, busy, fault (the controller's name for its
        latched fault, "" if none), cause (what was missing when the latch opened: "o2", "valve", "host", or "latch"
        for the latch alone), and note (anything else worth a line in a fault's message). limits_valid, where given,
        is False if the controller has no valid limits to arm under. A controller that counts the head's status
        frames adds head_frames, head_bad_frames (both wrap at 2**32) and head_last_bad (the last frame that failed
        its check, in words)."""
        return None

    def reset_fault(self) -> None:
        """Clear the controller's latched fault. ScanCardError if it refuses (the cause is still there)."""

    def arm(self) -> None:
        """Arm the controller. ScanCardError, with its refusal named, if it refuses."""

    def disarm(self) -> None:
        """Disarm the controller: with it disarmed, a permit that drops (the sample valve shut for the vent) latches
        no fault."""

    def layer_report(self) -> Optional[dict]:
        """What the controller says the last list did, or None if the card keeps no such report: end ("END", "STOP",
        "FAULT" or "RUNNING", or "NONE" with no frames if the list loaded last never ran), fault and cause (as
        controller()), frames (sent) and planned, gate_frames, gate_longest_s."""
        return None

    def layer_check(self, layer) -> Optional[str]:
        """The controller's own rules for a list, run on this layer before anything is sent: None if it passes (or
        the card has no rules), otherwise the rule broken and the record."""
        return None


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

    def mode_faults(self, sta: int) -> List[str]:
        """What this status word says is wrong with the control mode configure() asked for (an empty list: nothing).
        The supervisor reads it after configure() and before it enables emission, and again while armed: a laser
        that isn't in modulation mode emits without the gate."""
        return []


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


# A camera's capture() is called from the layer loop. It must return within about 1 s, or do its work off the loop:
# with the scan board's host beat tied to the supervisor's loop (hw/beat.py), a call that keeps the loop for more
# than about 2 s lets the board's permit latch clear, and a person has to press its RESET again.
class Camera(ABC):
    @abstractmethod
    def capture(self, tag: str, layer: int) -> Optional[str]: ...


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
