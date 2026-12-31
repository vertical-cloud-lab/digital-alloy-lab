"""Raspberry Pi 5 I/O node: relays, opto-isolated 24 V inputs, slow thermocouples, 4-20 mA inputs and the two PID
controllers, served to the supervisor on the PC as JSON lines over TCP.

On the Pi:   python -m ftctl.hw.pinode --host <the Pi's address on the direct PC link> --port 5055
On the PC:   RemoteIoNode(host, 5055) and RemoteZone(node, "plate"), RemoteZone(node, "block")

Hardware (io-list.csv): gpiozero with the lgpio pin factory (the only one that works on a Pi 5, gpiozero docs);
MCC 134 thermocouple HAT (isolated inputs; daqhats returns -9999.0 for an open thermocouple) and MCC 128 analog HAT
(+/-10 V; 4-20 mA through 250 ohm shunts = 1-5 V); the HATs use GPIO 8-11, 12, 13 and 26 (MCC electrical specs),
and the MCC 128 also GPIO 16 and 20 (its reset and interrupt), all of which the pin map below avoids. Two AutomationDirect SOLO SL4848-VR-D PID controllers on RS-485 Modbus RTU: PV at
0x1000 (read only; 0x8002-0x8007 = sensor errors), SV at 0x1001 in 0.1 C, written only with P3-12 CoSH = ON (SOLO user
manual). Stopping a zone writes SV = 0 C (no unconfirmed run/stop register is used); K1 cuts the heater supply anyway.

Watchdog: if the PC sends nothing for watchdog_s, the node drops HEAT_EN (K1), the vibrator, the LEDs and the loop's
blower (#426) on its own. Argon is left as it is: inert gas over hot powder is the safe state. But not with the lid
open (c38-fable-check §4, PR 683's fault campaign): with the PC quiet, a lid open for lid_gas_s without a break shuts
both argon valves and the trace sample, the program's own hold rule (Hold.lid_gas_s), which it can't apply without the
link. A build that ended on a lost link, or a program that has exited, then doesn't leave the idle flow running into
the room for hours. The PC's next request puts its own outputs back.

Issue 490 (control/README.md §14): an 8-channel opto-isolated RS-485 Modbus input module at address 3 on the SOLOs'
bus (io-list P-10), where it is fitted (decision 22; --no-di without it), reads the E-stop's, the beam tube's and the
key's own monitor contacts, K6's NC (K6_RELEASED), the pump contactor's aux (PUMP_ON) and the UPS's on-battery contact
(ON_BATTERY). The joined program keeps PR 675's wire list: K6's third NO (WATER_OK) and the lid's NO (LID_CLOSED) stay
on GPIO 2 and 3, with or without the module, so the room's SHT45 has no I2C1 (PR 510 had moved them to the module for
it; the SHT45 is a later line). The chilled-water loop's SOLO is address 4 (its PV is loop_supply_C). The layer camera (the HQ camera on the CSI port, Picamera2) hands its
frame to the PC binned and compressed (op 'capture'; RemoteCamera on the PC). With --ups-nut, ON_BATTERY,
LOW_BATTERY and UPS_OK come from the UPS's USB through NUT (hw/nut.py) instead of the module's input 8.
"""
from __future__ import annotations

import base64
import json
import math
import pathlib
import socket
import socketserver
import threading
import time
import zlib
from typing import Callable, Dict, List, Optional

from ..modules import ohm_from_volts
from .interfaces import ANALOG, INPUTS, OUTPUTS, TEMPS, Camera, HeaterZone, IoNode

# BCM numbers. Outputs drive a ULN2803A into 24 V DIN-rail interface relays (active high); inputs come from an
# opto-isolated 24 V input board whose outputs pull the pin low when the 24 V signal is present (active low).
#
# Pins the HATs own, which no field signal may use: the ID EEPROM (0, 1), SPI (8-11), the board address (12, 13, 26)
# and, for the MCC 128, GPIO 16 and 20. MCC's library drives 16 as that board's reset and reads 20 as its interrupt
# (daqhats lib/mcc128.c: RESET_GPIO 16, IRQ_GPIO 20). LASER_EMISSION and LIMIT_OK used to sit on those two, where a
# field input pulled high can hold the HAT in reset (FT-1 audit 7 C-14, audit 6 E2). They now take GPIO 5 and 6.
#
# That uses the last two pins. FT-1 as bought has neither option that had them: the lit door sign (#412, SIGN_LIT, was
# GPIO 5) and the gas loop's blower (#426, BLOWER, was GPIO 6). So neither has a pin here: SIGN_LIT reads False and
# BLOWER can only be switched off. To fit the lit sign, bring its relay contact to MCC 128 channel 6 (PR 675's wire
# 610-1) through a 33k/10k divider and add "SIGN_LIT": 6 to DI_CHANNELS below (channel 7 is the build module's ID
# resistor, ID_CHANNEL, from PR 562). The blower's relay needs
# an output from somewhere else (a relay board on I2C, say) before the loop can be fitted.
HAT_PINS = frozenset({0, 1, 8, 9, 10, 11, 12, 13, 16, 20, 26})
OUT_PINS = {"ARGON": 17, "ARGON_LOW": 27, "VENT": 22, "TRACE_SAMPLE": 23, "VIBRATOR": 24, "HEAT_EN": 25, "LEDS": 4,
            "BEACON": 18}
IN_PINS = {"SAFETY_OK": 14, "LASER_PS_ACTIVE": 15, "LASER_EMISSION": 5, "LASER_READY": 19, "LIMIT_OK": 6,
           "ROOM_O2_OK": 21, "WATER_OK": 2, "LID_CLOSED": 3, "K1_ON": 7}   # GPIO 7 needs dtoverlay=spi0-1cs
WATCHDOG_OFF = ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER")   # dropped by the node itself when the PC goes quiet
WATCHDOG_GAS = ("ARGON", "ARGON_LOW", "TRACE_SAMPLE")       # and these, with the PC quiet and the lid open lid_gas_s
LID_GAS_S = 120.0                                           # Hold.lid_gas_s (config.py)
# The joined program takes its pins from PR 675's wire list (wiring/out/pi-pins-check.md there): the GPIOs above, and
# LID_CLOSED and WATER_OK stay on GPIO 3 and 2 whether or not the input module below is fitted. PR 510 had moved them
# to the module to free GPIO 2 and 3 for the room SHT45's I2C1; with them on the GPIOs the SHT45 has no I2C1 (it is a
# later line: Cooling.room_sensor stays False, and pinode refuses it on I2C1).
#
# Issue 490 (PR 510): the RS-485 input module (io-list P-10), address 3 on the SOLOs' bus, when it is fitted (decision
# 22: C15-MODBUS, or run with --no-di): the devices' own monitor contacts. PR 675 reserves its wires 811-1 (the
# E-stop's NO block: ESTOP_OK, input 1), 810-1 (the beam tube's: TUBE_CLOSED, input 3) and 812-1 (the key's: KEY_ON,
# input 4). Inputs 1-8 are Modbus discrete inputs 0-7; inputs 2 and 5 (PR 510's LID_CLOSED and WATER_OK) are spare.
MODBUS_DI = {"ESTOP_OK": 0, "TUBE_CLOSED": 2, "KEY_ON": 3, "K6_RELEASED": 5, "PUMP_ON": 6, "ON_BATTERY": 7}
DI_ADDRESS = 3
LOOP_SOLO_ADDRESS = 4
_BUS = threading.Lock()     # the SOLOs and the input module share one RS-485 port
TC_CHANNELS = {"window": 0, "beam_tube": 1, "box_air": 2, "stage": 3}      # MCC 134, type K
MA_CHANNELS = {"o2_ppm": (0, 0.0, 10_000.0), "o2_pct": (1, 0.0, 25.0), "room_o2_pct": (2, 0.0, 25.0),  # MCC 128
               "h2o_fp_C": (5, -80.0, 20.0)}   # #426: the loop's dew-point transmitter, 4-20 mA = -80 to +20 C frost
                                               # point (io-list G-13); NaN (an open loop) when it isn't fitted
# #426: the loop's two switches have no GPIO left, so each 24 V contact reaches a spare MCC 128 channel through a
# 33k/10k divider (24 V -> 5.6 V; open -> 0 V): high = closed (io-list G-11, G-12)
DI_CHANNELS = {"LOOP_FLOW_OK": 3, "BOX_P_OK": 4}
# Issue 544: the build module's ID resistor (modules.py), from the drive carriage's plug: the Pi's 3.3 V through 10 kOhm
# to the ID pin, the module's 1 % resistor to ground, read on the MCC 128's spare channel 7 (io-list M-29). PR 562 had
# channel 6, which PR 669 and PR 675's wire list (610-1) keep for the optional lit door sign (SIGN_LIT)
ID_CHANNEL = 7
DI_THRESHOLD_V = 2.5
OPEN_TC = -9999.0


def ma_to_value(volts: float, lo: float, hi: float, shunt: float = 250.0) -> float:
    """4-20 mA through a shunt -> engineering value; NaN below 3.6 mA (open loop or a failed transmitter)."""
    ma = volts / shunt * 1000.0
    if ma < 3.6:
        return float("nan")
    return lo + (hi - lo) * (min(ma, 20.5) - 4.0) / 16.0


class SoloPid(HeaterZone):
    """AutomationDirect SOLO over Modbus RTU (minimalmodbus)."""

    PV, SV = 0x1000, 0x1001

    def __init__(self, port: str, address: int, name: str, instrument=None):
        if instrument is None:
            import minimalmodbus
            instrument = minimalmodbus.Instrument(port, address)
            instrument.serial.baudrate = 9600
            instrument.serial.timeout = 0.2
        self.ins = instrument
        self.name = name
        self.sv = 0.0

    def pv(self) -> float:
        with _BUS:
            raw = self.ins.read_register(self.PV, 0, functioncode=3, signed=False)
        if 0x8002 <= raw <= 0x8007:
            return float("nan")
        if raw >= 0x8000:
            raw -= 0x10000
        return raw / 10.0

    def set_sv(self, celsius: float) -> None:
        self.sv = celsius

    def run(self, on: bool) -> None:
        with _BUS:
            self.ins.write_register(self.SV, int(round((self.sv if on else 0.0) * 10)), 0, functioncode=6)


class DiModule:
    """The 8-channel opto-isolated RS-485 Modbus RTU input module (io-list P-10): read() -> 8 bools (True = 24 V on
    the input, the contact closed). One request for all eight, at most every min_period_s. A failed request is kept
    for min_period_s too, and raised again without touching the bus: a dead module cost its 0.2 s timeout once per
    input in a snapshot, about 2 s, and the snapshot came back as IO_LINK_LOST (issue 490 review)."""

    def __init__(self, port: str, address: int = DI_ADDRESS, instrument=None, min_period_s: float = 0.1,
                 clock: Callable[[], float] = time.monotonic):
        if instrument is None:
            import minimalmodbus
            instrument = minimalmodbus.Instrument(port, address)
            instrument.serial.baudrate = 9600
            instrument.serial.timeout = 0.2
        self.ins = instrument
        self.min_period_s = min_period_s
        self.clock = clock
        self._t = -1e9
        self._bits: List[bool] = [False] * 8
        self._err: Optional[Exception] = None

    def read(self) -> List[bool]:
        if self.clock() - self._t < self.min_period_s:
            if self._err is not None:
                raise self._err
            return self._bits
        try:
            with _BUS:
                bits = [bool(b) for b in self.ins.read_bits(0, 8, functioncode=2)]
        except Exception as e:                           # noqa: BLE001 (kept, and raised again until min_period_s)
            self._t, self._err = self.clock(), e         # from the end of the failed request
            raise
        self._t, self._err, self._bits = self.clock(), None, bits
        return bits


class PiCamera:
    """The layer camera (the HQ camera on the Pi 5's CSI port; Picamera2). grab() -> a gray uint8 frame binned by
    `binning` (the mean of each binning x binning block), the frame the spread check reads (Config.spread.px_mm is the
    binned pixel)."""

    def __init__(self, size=(4056, 3040), binning: int = 6, cam=None):
        if cam is None:
            from picamera2 import Picamera2
            cam = Picamera2()
            cam.configure(cam.create_still_configuration(main={"size": tuple(size), "format": "RGB888"}))
            cam.start()
        self.cam = cam
        self.binning = binning

    def grab(self):
        import numpy as np
        a = np.asarray(self.cam.capture_array("main"), dtype=np.float32)
        g = a[..., :3].mean(axis=2) if a.ndim == 3 else a          # the channels' mean: no B/G/R order to assume
        b = max(1, int(self.binning))
        h, w = (g.shape[0] // b) * b, (g.shape[1] // b) * b
        g = g[:h, :w].reshape(h // b, b, w // b, b).mean(axis=(1, 3))
        return np.clip(np.round(g), 0, 255).astype(np.uint8)


def encode_frame(img) -> dict:
    return dict(shape=list(img.shape), data=base64.b64encode(zlib.compress(img.tobytes(), 1)).decode("ascii"))


def decode_frame(d: dict):
    import numpy as np
    return np.frombuffer(zlib.decompress(base64.b64decode(d["data"])), dtype=np.uint8).reshape(d["shape"])


class PiIoNode(IoNode):
    def __init__(self, pin_factory=None, tc_reader: Optional[Callable[[int], float]] = None,
                 volt_reader: Optional[Callable[[int], float]] = None, zones: Optional[Dict[str, HeaterZone]] = None,
                 watchdog_s: float = 5.0, di_reader: Optional[Callable[[], List[bool]]] = None,
                 room_reader: Optional[Callable[[], tuple]] = None, loop_pv: Optional[Callable[[], float]] = None,
                 camera: Optional[PiCamera] = None, ups_reader: Optional[Callable[[], dict]] = None,
                 legacy_inputs: bool = False, lid_gas_s: Optional[float] = LID_GAS_S):
        """Issue 490: di_reader (DiModule.read), room_reader (Sht45.read), loop_pv (the loop SOLO's pv) and camera are
        optional: without them the monitor inputs read open with DI_OK False, and the room and the loop read NaN.
        ups_reader (NutUps.read, hw/nut.py) gives ON_BATTERY, LOW_BATTERY and UPS_OK from the UPS's USB; without it
        ON_BATTERY is the input module's input 8 (the relay card's contact) and LOW_BATTERY reads False.
        legacy_inputs (issue 544, no input module, --no-di): the monitor inputs read open with DI_OK False. WATER_OK and
        LID_CLOSED are on GPIO 2 and 3 either way (PR 675's wire list), so the SHT45 can't be on I2C1: a room_reader
        is for a sensor on another bus, and without the module none is accepted (as on PR 510). lid_gas_s (None: never)
        is how long the lid stays open, with the PC quiet, before the node shuts the gas itself (the module's note)."""
        if legacy_inputs and room_reader is not None:
            raise ValueError("GPIO 2 and 3 carry WATER_OK and LID_CLOSED (PR 675's wire list): no SHT45 on I2C1, and "
                             "none without the input module")
        self.legacy = legacy_inputs
        self.di_reader = di_reader
        self.ups_reader = ups_reader
        self.room_reader = room_reader
        self.loop_pv = loop_pv
        self.camera = camera
        from gpiozero import DigitalInputDevice, OutputDevice
        kw = {"pin_factory": pin_factory} if pin_factory is not None else {}
        self.outs = {n: OutputDevice(p, active_high=True, initial_value=False, **kw) for n, p in OUT_PINS.items()}
        self.ins = {n: DigitalInputDevice(p, pull_up=True, **kw) for n, p in IN_PINS.items()}
        self.tc_reader = tc_reader or self._mcc134()
        self.volt_reader = volt_reader or self._mcc128()
        self.zones = zones or {}
        self.watchdog_s = watchdog_s
        self.lid_gas_s = lid_gas_s
        self.last_request = time.monotonic()
        self.tripped = False
        self.lid_open_since: Optional[float] = None
        self.gas_shut = False
        self._lock = threading.Lock()   # the watchdog's look against a request's touch(): no off after the PC is back
        self._stop = threading.Event()
        threading.Thread(target=self._watchdog, daemon=True).start()

    @staticmethod
    def _mcc134():
        from daqhats import TcTypes, mcc134
        hat = mcc134(0)
        for ch in TC_CHANNELS.values():
            hat.tc_type_write(ch, TcTypes.TYPE_K)
        return hat.t_in_read

    @staticmethod
    def _mcc128():
        from daqhats import AnalogInputMode, AnalogInputRange, mcc128
        hat = mcc128(1)
        hat.a_in_mode_write(AnalogInputMode.SE)
        hat.a_in_range_write(AnalogInputRange.BIP_10V)
        return lambda ch: hat.a_in_read(ch)

    def _watchdog(self):
        while not self._stop.wait(0.2):
            self.watch(time.monotonic())

    def watch(self, now: float) -> None:
        """One look by the watchdog (every 0.2 s on its thread): the PC quiet for watchdog_s drops WATCHDOG_OFF; with it
        quiet, the lid open for lid_gas_s without a break shuts WATCHDOG_GAS too (the module's note)."""
        with self._lock:
            self._watch(now)

    def _watch(self, now: float) -> None:
        if now - self.last_request > self.watchdog_s and not self.tripped:
            for n in WATCHDOG_OFF:              # BLOWER (#426, the loop at rest) only where it has a pin
                if n in self.outs:
                    self.outs[n].off()
            self.tripped = True
        try:
            lid_open = not self.get("LID_CLOSED")
        except Exception:                                # noqa: BLE001 (a pin that can't be read is no reading)
            lid_open = False
        if not lid_open:
            self.lid_open_since = None
        elif self.lid_open_since is None:
            self.lid_open_since = now
        if (self.tripped and lid_open and not self.gas_shut and self.lid_gas_s is not None
                and now - self.lid_open_since >= self.lid_gas_s):
            for n in WATCHDOG_GAS:
                if n in self.outs:
                    self.outs[n].off()
            self.gas_shut = True

    def touch(self):
        with self._lock:
            self.last_request = time.monotonic()
            self.tripped = False
            self.gas_shut = False

    def set(self, name, on):
        if name not in self.outs:                       # an option with no pin on this build (BLOWER)
            if name not in OUTPUTS:
                raise KeyError(name)
            if on:
                raise ValueError(f"{name} has no pin on this Pi (pinode.OUT_PINS): it cannot be switched on")
            return
        self.outs[name].on() if on else self.outs[name].off()

    def _di(self):
        """The input module's eight inputs and whether it answered: (bits, ok). Not answering, all read open."""
        if self.di_reader is None:
            return [False] * 8, False
        try:
            return list(self.di_reader()), True
        except Exception:                                # noqa: BLE001 (a lost module is never a good reading)
            return [False] * 8, False

    def _ups(self) -> dict:
        try:
            return dict(self.ups_reader())
        except Exception:                                # noqa: BLE001
            return dict(ok=False, on_battery=False, low_battery=False)

    def get(self, name):
        if name in DI_CHANNELS:
            return self.volt_reader(DI_CHANNELS[name]) > DI_THRESHOLD_V
        if name == "DI_OK":
            return self._di()[1]
        if name in ("ON_BATTERY", "LOW_BATTERY", "UPS_OK") and self.ups_reader is not None:
            u = self._ups()
            return bool(u.get({"ON_BATTERY": "on_battery", "LOW_BATTERY": "low_battery", "UPS_OK": "ok"}[name]))
        if name == "LOW_BATTERY":
            return False
        if name == "UPS_OK":
            return self._di()[1]
        if name in MODBUS_DI:
            bits, ok = self._di()
            return ok and bits[MODBUS_DI[name]]
        if name not in self.ins:                        # an option with no pin on this build (SIGN_LIT): never made
            if name not in INPUTS:
                raise KeyError(name)
            return False
        return bool(self.ins[name].value)               # pull_up=True: gpiozero reads a low pin (24 V present) as 1

    def temps(self):
        out = {}
        for k, ch in TC_CHANNELS.items():
            v = self.tc_reader(ch)
            out[k] = float("nan") if v <= OPEN_TC + 1 else float(v)
        return out

    def analog(self):
        out = {k: ma_to_value(self.volt_reader(ch), lo, hi) for k, (ch, lo, hi) in MA_CHANNELS.items()}
        nan = float("nan")
        try:
            room = self.room_reader() if self.room_reader else (nan, nan)
        except Exception:                                # noqa: BLE001
            room = (nan, nan)
        try:
            sup = float(self.loop_pv()) if self.loop_pv else nan
        except Exception:                                # noqa: BLE001
            sup = nan
        out.update(room_C=float(room[0]), room_rh_pct=float(room[1]), loop_supply_C=sup)
        out["module_ohm"] = ohm_from_volts(self.volt_reader(ID_CHANNEL))
        return out

    def capture(self, binning=None):
        if self.camera is None:
            raise RuntimeError("no camera on this node")
        if binning:
            self.camera.binning = int(binning)
        return encode_frame(self.camera.grab())

    def close(self):
        self._stop.set()
        for d in list(self.outs.values()) + list(self.ins.values()):
            d.close()


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        node: PiIoNode = self.server.node
        for line in self.rfile:
            try:
                req = json.loads(line)
                node.touch()
                op = req["op"]
                if op == "set":
                    node.set(req["name"], bool(req["on"]))
                    data = None
                elif op == "get":
                    data = node.get(req["name"])
                elif op == "snapshot":
                    data = node.snapshot()
                elif op == "zone":
                    z = node.zones[req["zone"]]
                    cmd = req["cmd"]
                    if cmd == "pv":
                        data = z.pv()
                    elif cmd == "sv":
                        z.set_sv(float(req["value"]))
                        data = None
                    elif cmd == "run":
                        z.run(bool(req["on"]))
                        data = None
                    else:
                        raise ValueError(cmd)
                elif op == "capture":                    # issue 490: the layer camera's frame
                    data = node.capture(req.get("binning"))
                elif op == "ping":
                    data = "pong"
                else:
                    raise ValueError(op)
                rep = {"ok": True, "data": data}
            except Exception as e:                       # noqa: BLE001
                rep = {"ok": False, "error": repr(e)}
            self.wfile.write((json.dumps(rep, allow_nan=True) + "\n").encode())


def serve(node: PiIoNode, host: str = "127.0.0.1", port: int = 5055):
    """Serve the node. Bind to the direct PC link's address, never to an open network: whoever can connect can switch
    the heater contactor and the gas valves."""
    srv = socketserver.ThreadingTCPServer((host, port), _Handler)
    srv.daemon_threads = True
    srv.node = node
    return srv


class RemoteIoNode(IoNode):
    """The PC side of the link."""

    def __init__(self, host: str, port: int = 5055, timeout: float = 1.0):
        self.addr = (host, port)
        self.timeout = timeout
        self.sock = None
        self.f = None

    def _call(self, **req):
        for attempt in (1, 2):
            try:
                if self.sock is None:
                    self.sock = socket.create_connection(self.addr, timeout=self.timeout)
                    self.f = self.sock.makefile("rwb")
                self.f.write((json.dumps(req) + "\n").encode())
                self.f.flush()
                line = self.f.readline()
                if not line:
                    raise ConnectionError("I/O node closed the link")
                rep = json.loads(line)
                if not rep["ok"]:
                    raise RuntimeError(rep["error"])
                return rep["data"]
            except (OSError, ConnectionError):
                self.close()
                if attempt == 2:
                    raise ConnectionError(f"I/O node at {self.addr[0]}:{self.addr[1]} not answering")

    def set(self, name, on):
        self._call(op="set", name=name, on=bool(on))

    def get(self, name):
        return self._call(op="get", name=name)

    def snapshot(self):
        d = self._call(op="snapshot")
        return {k: (float("nan") if v is None else v) for k, v in d.items()}

    def temps(self):
        s = self.snapshot()
        return {k: s[k] for k in TEMPS}

    def analog(self):
        s = self.snapshot()
        return {k: s[k] for k in ANALOG}

    def heartbeat(self):
        self._call(op="ping")

    def close(self):
        try:
            if self.sock:
                self.sock.close()
        finally:
            self.sock = self.f = None


class RemoteCamera(Camera):
    """The layer camera through the Pi node (issue 490), on a connection of its own with a longer timeout. Each frame
    is saved as <out_dir>/frames/<layer>-<tag>.npy and handed over as dict(path, image) for the spread check."""

    def __init__(self, host: str, port: int = 5055, out_dir=".", timeout: float = 5.0, binning: Optional[int] = None):
        self.node = RemoteIoNode(host, port, timeout=timeout)
        self.dir = pathlib.Path(out_dir) / "frames"
        self.binning = binning

    def capture(self, tag, layer):
        import numpy as np
        img = decode_frame(self.node._call(op="capture", binning=self.binning))
        self.dir.mkdir(parents=True, exist_ok=True)
        path = self.dir / f"{int(layer):05d}-{tag}.npy"
        np.save(path, img)
        return dict(path=str(path), image=img.astype(np.float32) / 255.0)


class RemoteZone(HeaterZone):
    def __init__(self, node: RemoteIoNode, name: str):
        self.node = node
        self.name = name

    def pv(self):
        v = self.node._call(op="zone", zone=self.name, cmd="pv")
        return float("nan") if v is None or (isinstance(v, float) and math.isnan(v)) else float(v)

    def set_sv(self, celsius):
        self.node._call(op="zone", zone=self.name, cmd="sv", value=celsius)

    def run(self, on):
        self.node._call(op="zone", zone=self.name, cmd="run", on=bool(on))


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(prog="ftctl.hw.pinode")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=5055)
    p.add_argument("--rs485", default="/dev/ttyUSB0")
    p.add_argument("--no-di", action="store_true", help="no RS-485 input module (io-list P-10; decision 22): the monitor "
                                                        "inputs read open with DI_OK False (needs --no-sht45)")
    p.add_argument("--no-sht45", action="store_true", help="no room sensor on I2C1")
    p.add_argument("--no-loop-solo", action="store_true", help="no chilled-water loop SOLO at address 4")
    p.add_argument("--no-camera", action="store_true")
    p.add_argument("--ups-nut", default=None, metavar="UPS[@HOST[:PORT]]",
                   help="read the UPS through NUT's upsd (e.g. eaton@127.0.0.1; control/recovery.md §7.1); without it "
                        "ON_BATTERY is the input module's input 8")
    p.add_argument("--lid-gas-s", type=float, default=LID_GAS_S, metavar="SECONDS",
                   help="with the PC quiet, a lid open this long shuts the argon and the trace sample (Hold.lid_gas_s; "
                        "a negative value: never)")
    a = p.parse_args(argv)
    if not a.no_sht45:
        p.error("GPIO 2 and 3 carry WATER_OK and LID_CLOSED (PR 675's wire list), not the SHT45's I2C1: add --no-sht45 "
                "(the room sensor is a later line)")
    zones = {"plate": SoloPid(a.rs485, 1, "plate"), "block": SoloPid(a.rs485, 2, "block")}
    di = None if a.no_di else DiModule(a.rs485).read
    room = None                 # the SHT45 has no I2C1 on PR 675's pins (refused above)
    loop = None if a.no_loop_solo else SoloPid(a.rs485, LOOP_SOLO_ADDRESS, "loop").pv
    cam = None if a.no_camera else PiCamera()
    ups = None
    if a.ups_nut:
        from .nut import NutUps
        ups = NutUps.from_spec(a.ups_nut).read
    node = PiIoNode(zones=zones, di_reader=di, room_reader=room, loop_pv=loop, camera=cam, ups_reader=ups,
                    legacy_inputs=a.no_di, lid_gas_s=a.lid_gas_s if a.lid_gas_s >= 0 else None)
    srv = serve(node, a.host, a.port)
    try:
        srv.serve_forever()
    finally:
        node.close()


if __name__ == "__main__":
    main()


__all__ = ["PiIoNode", "RemoteIoNode", "RemoteZone", "RemoteCamera", "SoloPid", "DiModule", "PiCamera", "serve",
           "OUT_PINS", "IN_PINS", "HAT_PINS", "MODBUS_DI", "INPUTS", "OUTPUTS"]
