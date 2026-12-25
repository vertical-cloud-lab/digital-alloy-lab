"""IPG YLR-AC fibre laser (the 120 V YLR-300-AC) over RS-232 or Ethernet, and a simulated unit for tests and dry runs.

What IPG's public YLR-series data sheet (rev 2/26) says about the AC units:
- single-phase 100-240 VAC for the 200 and 300 W air-cooled units, 200-240 VAC from 400 W (so a 300 W unit runs on a
  120 V branch circuit);
- "standard rear Analog, RS-232 or Ethernet controls";
- CW or modulated up to 50 kHz, power tunable over 10-100 %;
- a 5 mm affixed collimator up to 400 W, 1070 +- 10 nm.
The data sheet gives no pinout, protocol or analog range. This module takes:
- the command set and reply format of IPG's YLR-series user guide (as ftctl.hw.ipg): ASCII and CR-terminated; the
  reply echoes the command and a value follows ': '; an unknown command returns BCMD; errors start with ERR;
- RS-232 at 57,600 baud, 8N1, no flow control (the same guide);
- Ethernet as a raw TCP socket on port 10001, the port used by two independent public drivers for YLR lasers
  (github.com/hirokitanaka-ikz/laser-cooling-app and github.com/rahilm/fiber_laser, both MIT);
- the behavior shown by a public mock of a 300 W YLR (github.com/NathanJGaul/300W-IPG-Controller, mock_laser.ino;
  facts only, no code taken): SDC takes 0 or 10-100 %, else 'ERR: Out of Range'; RNC returns the lowest setpoint
  ('RNC: 12.0' in the mock); EMOD, DMOD, EEC and DEC while emitting return 'ERR: Emission is on'; EMON and EMOFF
  return 'ERR: Keyswitch in remote' when the key switch is not where remote emission is allowed.
To confirm on the unit (control/README arrival checks): the serial port and IP address, which key-switch position
allows EMON over RS-232/Ethernet (the 24-pin guide and the mock disagree; tried at S2, with the G9SE-201 chain wired
and the beam into the dump in the closed box, never with the interlock loops jumpered), the analog input's range (config.Laser
assumes the 24-pin guide's 1-10 V = 10-100 %), the interlock pinout and loop count, and which STA bit shows an open
hardware interlock (the simulated unit shows it as bit 11, power supply off).

Two ways to set power:
- power_source="analog" (as drawn): the scan card's ANALOG OUT drives the laser's analog input (EEC) and LASERON its
  modulation input (EMOD). The software only enables emission and reads status.
- power_source="serial": the setpoint is sent with SDC (DEC), and LASERON still gates the beam (EMOD). For scan cards
  without a usable analog output (an open XY2-100 board, a JCZ board) or for the first low-power tests (at S2, in the
  closed box: day0/safety-equipment.md section 2).
"""
from __future__ import annotations

import socket
import socketserver
import threading
import time
from typing import Callable, Dict, List, Optional

from .ipg import STA_BITS, IpgError, IpgYlr, decode_sta, ylr_mode_faults  # noqa: F401  (re-exported for callers)

TCP_PORT = 10001
BIT = dict(overheat=1, emission=2, back_reflection=3, ext_control=4, guide=8, psu_off=11, modulation=12, startup=15,
           gate_mode=16, hw_emission=18, psu_failure=19, key_rem=21, low_temp=24, critical=29, interlock_bit30=30)
FAULT_BITS = (1, 3, 6, 19, 24, 25, 29, 30, 31)      # the bits Supervisor._check_sta turns into faults


class YlrAcError(IpgError):
    pass


# --------------------------------------------------------------------------------------------------------------------
# Transport: a TCP socket with the three calls the driver uses from pyserial
# --------------------------------------------------------------------------------------------------------------------
class TcpLink:
    """The laser's Ethernet port as a byte stream (TCP 10001), with pyserial's reset_input_buffer/write/read_until."""

    def __init__(self, host: str, port: int = TCP_PORT, timeout: float = 0.5):
        self.timeout = timeout
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = b""

    def reset_input_buffer(self):
        self._buf = b""
        self.sock.setblocking(False)
        try:
            while self.sock.recv(4096):
                pass
        except (BlockingIOError, OSError):
            pass
        finally:
            self.sock.settimeout(self.timeout)

    def write(self, data: bytes):
        self.sock.sendall(data)

    def read_until(self, term: bytes = b"\r") -> bytes:
        deadline = time.monotonic() + self.timeout
        while term not in self._buf and time.monotonic() < deadline:
            try:
                chunk = self.sock.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            self._buf += chunk
        if term in self._buf:
            i = self._buf.index(term) + len(term)
            out, self._buf = self._buf[:i], self._buf[i:]
            return out
        out, self._buf = self._buf, b""
        return out

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


# --------------------------------------------------------------------------------------------------------------------
# The driver
# --------------------------------------------------------------------------------------------------------------------
class IpgYlrAc(IpgYlr):
    """ftctl's Laser for the YLR-AC series. RS-232 by default; give host= for Ethernet."""

    def __init__(self, port: str = "COM3", baud: int = 57600, timeout: float = 0.5, serial_obj=None,
                 host: Optional[str] = None, tcp_port: int = TCP_PORT, power_source: str = "analog",
                 p_max_W: float = 300.0):
        if power_source not in ("analog", "serial"):
            raise ValueError("power_source is 'analog' or 'serial'")
        super().__init__(port=port, baud=baud, timeout=timeout, serial_obj=serial_obj)
        self.host, self.tcp_port = host, tcp_port
        self.power_source = power_source
        self.p_max_W = p_max_W
        self.min_setpoint_pct = 10.0            # data sheet: power tunability 10-100 %; RNC replaces it on open()

    def open(self) -> None:
        if self.ser is None and self.host:
            self.ser = TcpLink(self.host, self.tcp_port, self.timeout)
        super().open()                          # pyserial if still None; identity from RFV, RSN, RET
        try:
            self.min_setpoint_pct = max(self.min_setpoint_pct, float(self.query("RNC")))
        except (IpgError, ValueError):
            pass                                # keep the data sheet's 10 %

    def command(self, cmd: str) -> str:
        try:
            return super().command(cmd)
        except YlrAcError:
            raise
        except IpgError as e:
            raise YlrAcError(str(e)) from None

    # ---- state
    def emitting(self, sta: Optional[int] = None) -> bool:
        sta = self.status() if sta is None else sta
        return bool(sta & (1 << BIT["emission"]))

    def readiness(self) -> Dict[str, bool]:
        """The STA bits that decide whether emission can be enabled, by name."""
        sta = self.status()
        return {k: bool(sta & (1 << b)) for k, b in BIT.items()}

    # ---- Laser interface
    def configure(self) -> None:
        """Set the control mode with emission off (the laser refuses mode changes while emitting).

        analog: EEC (analog power input), EMOD (gate from LASERON), DGM (no internal pulse generator), DLE (emission
        switched over the link, not by the hardware input), ABF (guide off).
        serial: DEC (setpoint from SDC), then the same, and the setpoint parked at 0."""
        if self.emitting():
            raise YlrAcError("configure: emission is on; switch it off first")
        first = "EEC" if self.power_source == "analog" else "DEC"
        for c in (first, "EMOD", "DGM", "DLE", "ABF"):
            self.command(c)
        if self.power_source == "serial":
            self.set_setpoint_pct(0.0)

    def mode_faults(self, sta: int) -> List[str]:
        return ylr_mode_faults(sta, analog=self.power_source == "analog")

    def emission(self, on: bool) -> None:
        """EMON/EMOFF, then read STA back: EMON must leave the emission bit set (a laser whose supply is off, e.g. an
        open interlock, can accept EMON and still not emit)."""
        self.command("EMON" if on else "EMOFF")
        sta = self.status()
        if on and not self.emitting(sta):
            why = ", ".join(decode_sta(sta)) or "no status bits"
            raise YlrAcError(f"EMON accepted but emission is off ({why})")
        if not on and self.emitting(sta):
            raise YlrAcError("EMOFF accepted but the emission bit is still set")

    def set_setpoint_pct(self, pct: float) -> float:
        """Diode current setpoint in % (SDC). 0 parks it; otherwise it must be within [RNC, 100]. Returns RCS."""
        if pct != pct or pct < 0 or pct > 100:
            raise ValueError(f"setpoint {pct!r} % outside 0-100")
        if 0 < pct < self.min_setpoint_pct:
            raise ValueError(f"setpoint {pct:.1f} % is below the laser's minimum {self.min_setpoint_pct:.1f} %")
        self.command(f"SDC {pct:.1f}")
        got = float(self.query("RCS"))
        if abs(got - pct) > 0.15:
            raise YlrAcError(f"SDC {pct:.1f} read back as {got:.1f}")
        return got

    def set_power_W(self, P: float, laser_cfg) -> float:
        """Serial power control: P watts through config.Laser's calibration (setpoint clamped to its floor)."""
        if self.power_source != "serial":
            raise YlrAcError("set_power_W is for power_source='serial'; in analog mode the scan card sets power")
        return self.set_setpoint_pct(laser_cfg.setpoint_pct(P))

    def readings(self) -> Dict[str, str]:
        r = super().readings()
        r["min_setpoint_pct"] = f"{self.min_setpoint_pct:.1f}"
        return r


# --------------------------------------------------------------------------------------------------------------------
# A simulated YLR-300-AC (serial-like object; serve it over TCP with SimServer)
# --------------------------------------------------------------------------------------------------------------------
class YlrAcSim:
    """A YLR-AC that answers like the guide and the 300 W mock, with state the tests can change.

    key: "OFF" | "ON" | "REM"; emon_key: the key position that allows EMON over the link ("REM" as ftctl.hw.ipg's
    fake and the 24-pin guide's STA bit 21; the 300 W mock allows it in "ON" instead).
    interlock_closed: the hardware interlock; opening it drops the diode supply (STA bit 11) and emission, and EMON
    then starts nothing until it is closed again.
    analog_V and gate stand for the scan card's ANALOG OUT and LASERON."""

    STARTUP_S = 3.0                    # STA bit 15: 'emission in 3 s start-up' (guide)

    def __init__(self, p_max_W: float = 300.0, rnc_pct: float = 10.0, key: str = "REM", emon_key: str = "REM",
                 clock: Optional[Callable[[], float]] = None):
        self.p_max_W, self.rnc_pct = p_max_W, rnc_pct
        self.key, self.emon_key = key, emon_key
        self.clock = clock or time.monotonic
        self.interlock_closed = True
        self.emission_on = False
        self.t_emon = None
        self.ext_control = self.modulation = self.gate_mode = self.guide = False
        self.hw_emission = True
        self.setpoint = 0.0
        self.analog_V = 0.0
        self.gate = False
        self.extra_bits = 0
        self.temp_C = 31.5
        self.log = []
        self.out = b""
        self.lock = threading.Lock()

    # ---- the physics the tests look at
    def power_W(self) -> float:
        """Optical output now: 0 unless emitting, past start-up and gated."""
        if not (self.emission_on and self.interlock_closed and self.key != "OFF") or self._starting():
            return 0.0
        if self.modulation and not self.gate:
            return 0.0
        pct = (self.analog_V * 10.0) if self.ext_control else self.setpoint
        pct = 0.0 if pct < self.rnc_pct else min(pct, 100.0)
        return self.p_max_W * pct / 100.0

    def open_interlock(self):
        self.interlock_closed = False
        self.emission_on = False

    def close_interlock(self):
        self.interlock_closed = True

    def _starting(self) -> bool:
        return self.t_emon is not None and self.clock() - self.t_emon < self.STARTUP_S

    def sta(self) -> int:
        w = self.extra_bits
        psu_on = self.interlock_closed and self.key != "OFF"
        if self.emission_on and psu_on:
            w |= 1 << BIT["emission"]
            if self._starting():
                w |= 1 << BIT["startup"]
        if self.ext_control:
            w |= 1 << BIT["ext_control"]
        if self.guide:
            w |= 1 << BIT["guide"]
        if not psu_on:
            w |= 1 << BIT["psu_off"]
        if self.modulation:
            w |= 1 << BIT["modulation"]
        if self.gate_mode:
            w |= 1 << BIT["gate_mode"]
        if self.hw_emission:
            w |= 1 << BIT["hw_emission"]
        if self.key == "REM":
            w |= 1 << BIT["key_rem"]
        return w

    # ---- the serial-like interface
    def reset_input_buffer(self):
        self.out = b""

    def write(self, data: bytes):
        with self.lock:
            cmd = data.decode("ascii", "replace").strip()
            self.log.append(cmd)
            self.out = (self.reply(cmd) + "\r").encode("ascii")

    def read_until(self, term=b"\r"):
        o, self.out = self.out, b""
        return o

    def close(self):
        pass

    def reply(self, cmd: str) -> str:
        parts = cmd.split()
        if not parts:
            return "BCMD"
        name, arg = parts[0].upper(), (parts[1] if len(parts) > 1 else None)
        emitting = self.emission_on and self.interlock_closed
        if name == "STA":
            return f"STA: {self.sta()}"
        if name in ("EMON", "EMOFF"):
            if self.key != self.emon_key:
                return "ERR: Keyswitch in remote" if self.key == "REM" else "ERR: Keyswitch not in remote"
            if name == "EMON":
                if self.interlock_closed and self.key != "OFF" and not self.hw_emission:
                    if not self.emission_on:
                        self.t_emon = self.clock()
                    self.emission_on = True
            else:
                self.emission_on, self.t_emon = False, None
            return name
        if name in ("EEC", "DEC", "EMOD", "DMOD", "EGM", "DGM"):
            if emitting:
                return "ERR: Emission is on"
            if name in ("EEC", "DEC"):
                self.ext_control = name == "EEC"
            elif name in ("EMOD", "DMOD"):
                self.modulation = name == "EMOD"
            else:
                self.gate_mode = name == "EGM"
            return name
        if name in ("ELE", "DLE"):
            self.hw_emission = name == "ELE"
            return name
        if name in ("ABN", "ABF"):
            self.guide = name == "ABN"
            return name
        if name == "SDC":
            try:
                v = float(arg)
            except (TypeError, ValueError):
                return "BCMD"
            if v == 0.0 or 10.0 <= v <= 100.0:
                self.setpoint = v
                return f"SDC: {v:.1f}"
            return "ERR: Out of Range"
        if name == "RCS":
            return f"RCS: {self.setpoint:.1f}"
        if name == "RNC":
            return f"RNC: {self.rnc_pct:.1f}"
        if name == "ROP":
            p = self.power_W()
            if p <= 0:
                return "ROP: Off"
            return "ROP: Low" if p < 0.05 * self.p_max_W else f"ROP: {p:.1f}"
        if name == "RCT":
            return f"RCT: {self.temp_C:.1f}"
        if name == "RFV":
            return "RFV: SIM-YLR-AC"
        if name == "RSN":
            return "RSN: SIM0001"
        if name == "RET":
            return "RET: 0"
        if name == "RMEC":
            return "RMEC: 0"
        if name == "RERR":
            self.extra_bits = 0
            return "RERR"
        return f"BCMD {cmd}"


class SimServer:
    """Serve a YlrAcSim on 127.0.0.1 over TCP, as the laser's Ethernet port would (one client at a time)."""

    def __init__(self, sim: YlrAcSim, port: int = 0):
        self.sim = sim
        outer = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                buf = b""
                while True:
                    try:
                        chunk = self.request.recv(4096)
                    except OSError:
                        return
                    if not chunk:
                        return
                    buf += chunk
                    while b"\r" in buf:
                        line, buf = buf.split(b"\r", 1)
                        outer.sim.write(line + b"\r")
                        self.request.sendall(outer.sim.read_until())

        socketserver.ThreadingTCPServer.allow_reuse_address = True
        self.server = socketserver.ThreadingTCPServer(("127.0.0.1", port), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
