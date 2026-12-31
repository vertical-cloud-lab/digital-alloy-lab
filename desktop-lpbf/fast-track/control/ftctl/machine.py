"""FT-1's real machine (PR 683; audit-dec26 fixes, requests/1-real-machine.md step 6). make_machine() opens every
device the supervisor drives, from a ports file. The commands a person runs at the machine use it (python -m ftctl
run, stop, jog, vent, valve, guide, lists, commission and limits; README, "The real machine").

A ports file (TOML; ../ports.example.toml has every key) says where each device is:

    [pi]       host, port      the Pi I/O node on the direct PC link (python -m ftctl.hw.pinode serves it)
    [beat]     port            the host beat's Pico (hw/beat.py). "none" is refused on the machine unless driven_by
                               says, in words, what drives the board's IN4 instead (PR 689: see make_machine)
    [scan]     port, bed       the XY2-100 scan controller's USB (hw/xy2.py)
    [laser]    port, baud      the laser's RS-232 (hw/ipg.py); driver = "ylr-ac" (and host) for the YLR-AC (hw/ylr_ac.py)
    [stages]   port            the Zaber chain (hw/zaber.py): the recoater, and the X-VSR20A piston on the full FT-1
    [piston]   port            the screw piston's Teensy (hw/stepdir.py), FT-1 as bought (--now)
    [camera]   fitted          the layer camera, through the Pi node
    [recorder] fitted          the PicoScope (hw/picoscope.py)
    [machine]  lock            the file every command locks, so that one at a time drives the machine

"sim" for a device is its simulation. It is all of them or none, since the simulation is one world. "core" for the
scan controller is its firmware core compiled on this computer (xy2-100/firmware/test/xy2core.py, with [scan] service
and flash). It is for the limits commands, a dry run and the tests, never for a build.

The devices are opened in this order: the Pi node and the two heater controllers behind it, the beat Pico, the scan
controller, the laser, the Zaber chain, the screw piston, the camera and the PicoScope. The first one that doesn't
answer is a DeviceMissing that names it, raised after everything opened before it has been closed again. Opening a
device only reads it:
- the Pi node: its snapshot and the zones' temperatures (no output is written);
- the beat Pico: its name (no feed);
- the scan controller: its PING, limits block and STATUS (no CONFIG, no GOTO, not armed);
- the laser: its identity and status word (no EMON, no guide beam);
- the Zaber chain: its devices (nothing moves);
- the screw piston: its status.
The one exception is the screw piston's driver. It is enabled ("E 1") when the machine is opened for a command that
moves it, as hw/stepdir.open_piston always did. A dry run and the commands that don't move it leave it off. The
supervisor's connect() then does the rest.

None of this is a safety function. The hard-wired chain is (README, "Safety"). The commands go through the
supervisor's checks (C-38's lid and E-stop, K8's lost positions, the room O2), which stop what they can.
"""
from __future__ import annotations

import contextlib
import math
import pathlib
import sys
import tempfile
import tomllib
from dataclasses import replace
from typing import Callable, Dict, List, Optional, Tuple

from .config import Config
from .faults import Code, Fault
from .hw.interfaces import TEMPS, Machine
from .states import S

SIM, CORE, NONE = "sim", "core", "none"
CONTROL = pathlib.Path(__file__).resolve().parents[1]
NAMES = {
    "pi": "the Pi I/O node",
    "plate": "the plate's heater controller (its SOLO, through the Pi node)",
    "block": "the block's heater controller (its SOLO, through the Pi node)",
    "beat": "the host beat's Pico",
    "scan": "the XY2-100 scan controller",
    "laser": "the laser",
    "stages": "the Zaber chain",
    "piston": "the screw piston's Teensy",
    "camera": "the layer camera",
    "recorder": "the PicoScope",
}
JOG_SPEED_MM_S = 5.0         # a jog's default speed (estimate: slow enough to watch; the stage caps it too)
LID_OPEN_JOG_MM_S = 2.0      # the fastest a jog may run with the lid open (estimate; jog(), lid_open)
VALVES = ("ARGON", "ARGON_LOW", "VENT", "TRACE_SAMPLE")
VALVE_MAX_S = 600.0          # the longest the valve command holds a valve open (estimate: a line bleeds in a minute)


class PortsError(ValueError):
    """The ports file can't drive this machine. Examples: a device it doesn't place, 'sim' mixed with real devices,
    the firmware core for a build, or a drive the real backend can't run."""


class DeviceMissing(RuntimeError):
    """A device that didn't answer when the machine was opened. Everything opened before it has been closed again."""

    def __init__(self, device: str, where: str, why: str):
        self.device, self.where, self.why = device, where, why
        super().__init__(f"{NAMES.get(device, device)} ({where}) didn't answer: {why}")


class Busy(RuntimeError):
    """Another command or a build holds the machine's lock."""


# ---------------------------------------------------------------------------------------------------- the ports file
def load_ports(path) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def _sec(ports: dict, name: str) -> dict:
    v = ports.get(name) or {}
    if not isinstance(v, dict):
        raise PortsError(f"[{name}] in the ports file is not a table")
    return v


def where(ports: dict, cfg: Config) -> Dict[str, str]:
    """Where each device this configuration needs is, as the ports file says: {device: port or host}."""
    lz = _sec(ports, "laser")
    need = {"pi": _sec(ports, "pi").get("host"), "scan": _sec(ports, "scan").get("port"),
            "laser": lz.get("port") or lz.get("host"), "stages": _sec(ports, "stages").get("port")}
    if cfg.stages.piston == "screw":
        need["piston"] = _sec(ports, "piston").get("port")
    beat = _sec(ports, "beat").get("port", NONE)
    if beat != NONE:
        need["beat"] = beat
    missing = [k for k, v in need.items() if not v]
    if missing:
        raise PortsError("the ports file doesn't say where " + ", ".join(f"{NAMES[k]} ([{k}])" for k in missing)
                         + (" is" if len(missing) == 1 else " are"))
    return {k: str(v) for k, v in need.items()}


def is_sim(ports: dict, cfg: Config) -> bool:
    w = where(ports, cfg)
    sims = sorted(k for k, v in w.items() if v == SIM)
    if sims and len(sims) != len(w):
        raise PortsError(f"'sim' for {', '.join(sims)} but not for {', '.join(sorted(set(w) - set(sims)))}: the "
                         "simulation is one world, so every device is simulated or none is")
    return bool(sims)


def lock_path(ports: dict, out, sim: bool) -> pathlib.Path:
    """The machine's lock: [machine] lock if given; else <out>/machine.lock for the simulation, and one file per
    computer for the real machine, so that every command on it takes the same lock whatever its --out."""
    p = _sec(ports, "machine").get("lock")
    if p:
        return pathlib.Path(p)
    return pathlib.Path(out) / "machine.lock" if sim else pathlib.Path(tempfile.gettempdir()) / "ftctl-machine.lock"


def chain_models(cfg: Config) -> Dict[str, str]:
    """The Zaber model each role must be (hw/zaber.DEVICES and its siblings), from the configuration."""
    rec = cfg.stages.recoater
    if rec == "X-LSM150B" and cfg.motion.recoater_travel_mm < 150.0:     # FT-1V (Config.for_state): the X-LSM100B
        rec = "X-LSM100B"
    want = {"recoater": rec}
    if cfg.stages.piston != "screw":
        want["piston"] = cfg.stages.piston
    return want


def core_device(sec: dict):
    """The scan controller's firmware core on this computer (xy2-100/firmware/test/xy2core.py). Its flash comes from
    [scan] flash if that file exists, and its SERVICE input from [scan] service (the board's jumper)."""
    d = CONTROL / "xy2-100" / "firmware" / "test"
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    import xy2core
    if not xy2core.available():
        raise PortsError("the scan controller's firmware core is compiled here, and that needs cc and make")
    flash = sec.get("flash")
    kw = {}
    if flash and pathlib.Path(flash).exists():
        kw["flash"] = pathlib.Path(flash).read_bytes()
    dev = xy2core.CoreDevice(ticks_per_status=2000, **kw)
    dev.service = bool(sec.get("service", False))
    return dev


# ---------------------------------------------------------------------------------------------------- the machine
def make_machine(ports: dict, cfg: Config, timing: dict, *, clock=None, dry_run: bool = False, seed: int = 1,
                 bed: Optional[str] = None, out_dir=".", found: Optional[dict] = None,
                 enable_piston: bool = True) -> Machine:
    """The machine the ports file places (the module's note). found, a dict, is filled with what each device said as
    it was opened. enable_piston=False opens the screw piston without enabling its driver, as a dry run does."""
    found = {} if found is None else found
    if is_sim(ports, cfg):
        from .clock import SimClock
        from .hw.sim import make_sim_machine
        m = make_sim_machine(cfg, clock or SimClock(), timing, seed=seed)
        m.world.tc_open.update(cfg.thermal.absent_tcs)  # no probe on them: the channel reads open, as on the machine
        m.closers = []
        for k in where(ports, cfg):
            found[k] = "simulated"
        found["pi"] = m.io.snapshot()                    # the simulated node's, checked as the real one's is
        found["plate"], found["block"] = m.plate.pv(), m.block.pv()
        return m
    w = where(ports, cfg)
    if "beat" not in w and not str(_sec(ports, "beat").get("driven_by", "")).strip():
        # PR 689's trace of the laser's off path. The driver's own 20 Hz STATUS thread keeps the controller's host
        # watchdog fed while this program's loop hangs, so the beat, which is fed only while the loop checks in, is
        # the one thing that cuts a running list then (within 3 s). With no beat Pico the board's IN4 must be held by
        # something that knows nothing of this program (the bring-up kit's bench beat, a jumper), and a hung
        # program's list runs to its end
        raise PortsError('[beat] port is "none" (or there is no [beat]): the machine needs the host beat\'s Pico '
                         "(xy2-100/host-beat). It is what stops a running list within 3 s when this program hangs; "
                         "the scan controller's own host watchdog doesn't, because the driver's STATUS thread keeps "
                         "feeding it. To go without it on purpose, add driven_by = \"...\" to [beat], saying what "
                         "drives the board's IN4 instead")
    if "beat" not in w:
        found["beat"] = f"none: IN4 driven by {str(_sec(ports, 'beat')['driven_by']).strip()}"
    if cfg.motion.drive == "byu-screw":
        raise PortsError("PR 562's BYU screw drive (150 mm, for the tall Ø40's module) homes up to a switch at its top, "
                         "and the screw piston's Teensy firmware (PR 510's firmware/steppiston) homes down: the real "
                         "backend can't run it yet. Use a bed whose module fits the drive, or simulate it")
    if w["scan"] == CORE and not dry_run:
        raise PortsError("the scan controller's firmware core ('core') is for the bench and the tests: a command that "
                         "drives the machine needs the controller")
    closers: List[Callable[[], None]] = []

    def step(dev: str, at: str, fn):
        try:
            return fn()
        except (PortsError, DeviceMissing):
            raise
        except Exception as e:                                      # noqa: BLE001 (pyserial's, a socket's, Zaber's)
            raise DeviceMissing(dev, at, f"{type(e).__name__}: {e}") from None

    try:
        from .hw.pinode import RemoteCamera, RemoteIoNode, RemoteZone
        pi = _sec(ports, "pi")
        host, port = w["pi"], int(pi.get("port", 5055))
        at = f"{host}:{port}"
        io = RemoteIoNode(host, port, timeout=float(pi.get("timeout_s", 1.0)))
        closers.append(io.close)
        found["pi"] = step("pi", at, io.snapshot)
        plate, block = RemoteZone(io, "plate"), RemoteZone(io, "block")
        found["plate"] = step("plate", at, plate.pv)
        found["block"] = step("block", at, block.pv)
        beat = None
        if "beat" in w:
            from .hw.beat import HostBeat
            beat = HostBeat(port=w["beat"])
            found["beat"] = step("beat", w["beat"], beat.open)
            closers.append(beat.close)
        scan = _scan(ports, cfg, timing, w, beat, bed or _sec(ports, "scan").get("bed") or "d40")
        closers.append(lambda: _close_scan(scan, dry_run))
        found["scan"] = step("scan", w["scan"], lambda: _probe_scan(scan))
        laser = _laser(ports, cfg, w)
        closers.append(lambda: _close_laser(laser, dry_run))
        found["laser"] = step("laser", w["laser"], lambda: _probe_laser(laser))
        from .hw.zaber import open_chain
        want = chain_models(cfg)
        chain = step("stages", w["stages"], lambda: open_chain(w["stages"], want))
        closers.append(chain["_connection"].close)
        found["stages"] = dict(want)
        recoater = chain["recoater"]
        if cfg.stages.piston == "screw":
            from .hw.stepdir import open_piston
            sc = replace(cfg.screw, travel_mm=cfg.motion.piston_travel_mm)
            piston = step("piston", w["piston"],
                          lambda: open_piston(sc, w["piston"], enable=enable_piston and not dry_run))
            closers.append(piston.close)
            found["piston"] = step("piston", w["piston"], piston.status)
        else:
            piston = chain["piston"]
        found["stages_powered"] = _powered(piston, recoater)
        camera = None
        if cfg.camera:
            if not _sec(ports, "camera").get("fitted", False):
                raise PortsError("this configuration has the layer camera (Config.camera), and the ports file doesn't "
                                 "fit one: set [camera] fitted = true, or run with --now")
            camera = RemoteCamera(host, port, out_dir=out_dir)
            closers.append(camera.node.close)
            found["camera"] = step("camera", at, camera.node.heartbeat)
        recorder = None
        if cfg.recorder.fitted and _sec(ports, "recorder").get("fitted", False):
            from .hw.picoscope import PicoScope4824A
            recorder = step("recorder", "USB", lambda: PicoScope4824A(cfg.recorder))
            found["recorder"] = "fitted"
    except BaseException:
        close_all(closers)
        raise
    m = Machine(scan=scan, laser=laser, piston=piston, recoater=recoater, plate=plate, block=block, io=io,
                camera=camera, recorder=recorder)
    m.closers = closers
    return m


def close_all(closers) -> None:
    for close in reversed(list(closers)):
        try:
            close()
        except Exception:                                           # noqa: BLE001 (closing: nothing more to do)
            pass


def close_machine(m: Machine) -> None:
    close_all(getattr(m, "closers", []))
    m.closers = []


def _scan(ports, cfg, timing, w, beat, bed):
    from .hw.xy2 import Xy2Scan
    sec = _sec(ports, "scan")
    link = core_device(sec) if w["scan"] == CORE else None
    return Xy2Scan(cfg, timing, link=link, port=w["scan"], bed=bed, beat=beat,
                   heartbeat_hz=float(sec.get("heartbeat_hz", 20.0)))


def _probe_scan(scan) -> dict:
    from .hw import xy2
    if scan.link is None:
        scan.link = xy2.SerialLink(scan.port)
    pong = scan.ping()
    lim = scan.read_limits()
    st = scan.status()
    names = [b["name"] for b in lim.beds]
    bed = scan.bed if isinstance(scan.bed, str) else names[scan.bed] if 0 <= scan.bed < len(names) else scan.bed
    if isinstance(scan.bed, str) and scan.bed in names:
        scan.bed = names.index(scan.bed)                # as open() resolves it, with nothing sent
    return dict(firmware=xy2.fw_text(pong["fw_version"]), build_id=pong["build_id"], limits_hash=f"{lim.hash:08x}",
                limits_writes=lim.writes, beds=names, bed=bed,
                board_gate_max_ms=round(lim.board_gate_max * xy2.TICK * 1e3, 2),
                armed=bool(st["flags"] & xy2.FL_ARMED), busy=bool(st["flags"] & xy2.FL_BUSY),
                fault=xy2.FAULT_NAMES.get(st["fault"], str(st["fault"])) if st["fault"] else "")


def _close_scan(scan, dry_run: bool) -> None:
    if dry_run:                     # read only: not even a DISARM
        if scan.link is not None:
            scan.link.close()
        return
    scan.close()


def _laser(ports, cfg, w):
    sec = _sec(ports, "laser")
    drv = sec.get("driver", "ylr")
    baud = int(sec.get("baud", cfg.laser.baud))
    if drv == "ylr":
        from .hw.ipg import IpgYlr
        return IpgYlr(w["laser"], baud=baud)
    if drv == "ylr-ac":
        from .hw.ylr_ac import IpgYlrAc
        return IpgYlrAc(sec.get("port") or "COM3", baud=baud, host=sec.get("host"),
                        power_source=sec.get("power_source", "analog"), p_max_W=cfg.laser.p_max_W)
    raise PortsError(f"[laser] driver {drv!r}: 'ylr' (hw/ipg.py) or 'ylr-ac' (hw/ylr_ac.py)")


def _probe_laser(laser) -> dict:
    from .hw.ipg import decode_sta
    laser.open()
    sta = laser.status()
    return dict(getattr(laser, "identity", {}), sta=sta, bits=decode_sta(sta))


def _close_laser(laser, dry_run: bool) -> None:
    if dry_run:                     # read only: not even an EMOFF
        if getattr(laser, "ser", None) is not None:
            laser.ser.close()
        return
    laser.close()


def _powered(*axes) -> Optional[bool]:
    """Whether the stages have their power (K8), as far as they say: None where none can say."""
    vals = []
    for ax in axes:
        f = getattr(ax, "powered_now", None)
        try:
            v = f() if f is not None else None
        except Exception:                                           # noqa: BLE001
            v = False
        if v is not None:
            vals.append(bool(v))
    return all(vals) if vals else None


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > -100.0


# ---------------------------------------------------------------------------------------------------- the dry run
def check_found(found: dict, cfg: Config) -> Tuple[List[str], List[str]]:
    """What the start-up would refuse, from what the devices said as they were opened (bad), and what a person
    should know before the run (notes)."""
    bad, notes = [], []
    s = found.get("pi")
    if isinstance(s, dict):
        di = bool(s.get("DI_OK"))
        if cfg.contacts.monitored and not di:
            bad.append("the RS-485 input module (io-list P-10) isn't answering (DI_OK low), and this run is set for "
                       "one (decision 22): fit it and start the Pi node without --no-di, or run with --no-di")
        elif not cfg.contacts.monitored and di:
            notes.append("the input module answers, but this run is set for none (--no-di or --now): its inputs "
                         "aren't read")
        absent = set(cfg.thermal.absent_tcs)
        for k in TEMPS:
            v = s.get(k)
            if k in absent:
                notes.append(f"thermocouple '{k}' is marked absent (C-01), so it isn't read"
                             + (f", but it reads {v:.1f} C: is a probe fitted?" if _num(v) else ""))
            elif not _num(v):
                bad.append(f"thermocouple '{k}' reads open: fit its probe, or mark it absent with --absent-tc {k} "
                           "(C-01)")
        o2 = s.get("o2_pct")
        if cfg.gas.pct_fitted and not _num(o2):
            bad.append("the percent O2 sensor's 4-20 mA loop reads nothing: fit it, or run with --no-pct (decision 5)")
        elif not cfg.gas.pct_fitted and _num(o2):
            notes.append("a percent O2 sensor answers, but this run is set for none (--no-pct): it isn't read")
        if not _num(s.get("room_o2_pct")) or not s.get("ROOM_O2_OK"):
            bad.append("the room O2 monitor is in alarm or reads nothing (ROOM_O2_OK, room_o2_pct)")
        if s.get("LASER_EMISSION"):
            bad.append("the laser's EMISSION output is high, and nothing has armed it")
        if not s.get("SAFETY_OK"):
            notes.append("the safety chain is open (SAFETY_OK low): the start asks for SAFETY RESET once it's closed")
        if not s.get("LID_CLOSED"):
            notes.append("the lid is open (LID_CLOSED low): close it before the run")
        if not s.get("WATER_OK"):
            notes.append("the cooling string is open (WATER_OK low): the chiller, its flow switch, K6")
    for z in ("plate", "block"):
        if z in found and not _num(found[z]):
            bad.append(f"the {z}'s thermocouple, on its heater controller, reads open")
    sc = found.get("scan")
    if isinstance(sc, dict):
        if isinstance(sc.get("bed"), str) and sc["bed"] not in sc["beds"]:
            bad.append(f"the scan controller's limits block has no bed {sc['bed']!r} (it has {sc['beds']}): write "
                       "the block for this machine (limits write)")
        if sc.get("armed") or sc.get("busy"):
            notes.append("the scan controller was found armed or running a list: another program has its port, or "
                         "one ended a moment ago")
        if sc.get("fault"):
            notes.append(f"the scan controller holds fault {sc['fault']} from before: connect() clears it where its "
                         "cause is gone")
    la = found.get("laser")
    if isinstance(la, dict) and la.get("sta") is not None and la["sta"] & (1 << 2):
        bad.append("the laser's status word says emission is on or starting (STA bit 2)")
    if found.get("stages_powered") is False:
        notes.append("the stages are dark (K8 open): turn the E-stop out and press STAGES ON in the stages box's lid "
                     "(the start asks for it)")
    return bad, notes


def _brief(v) -> str:
    if isinstance(v, dict):
        keep = {k: x for k, x in v.items() if k not in ("bits",)}
        if "SAFETY_OK" in v:                # the Pi's snapshot: the few that say most
            keep = {k: v.get(k) for k in ("SAFETY_OK", "LID_CLOSED", "WATER_OK", "K1_ON", "DI_OK", "o2_ppm",
                                          "room_o2_pct") if k in v}
        return ", ".join(f"{k}={x}" for k, x in keep.items())
    if isinstance(v, float):
        return f"{v:.1f}"
    return str(v)


def dry_run(ports: dict, cfg: Config, timing: dict, *, bed: Optional[str] = None, echo=print) -> int:
    """Open every device read-only, say what each said, check it as the start would, and close them again. 0: every
    device answered and nothing would stop the start; 1: a device is missing (named) or a check failed."""
    found: dict = {}
    try:
        m = make_machine(ports, cfg, timing, dry_run=True, found=found, bed=bed)
    except DeviceMissing as e:
        for k, v in found.items():
            echo(f"  ok       {NAMES.get(k, k)}: {_brief(v)}")
        echo(f"  MISSING  {e}")
        echo(f"dry run: {NAMES.get(e.device, e.device)} is missing. Nothing was switched on.")
        return 1
    except PortsError as e:
        echo(f"dry run: the ports file: {e}")
        return 1
    try:
        for k, v in found.items():
            echo(f"  ok       {NAMES.get(k, k)}: {_brief(v)}")
        bad, notes = check_found(found, cfg)
        for n in notes:
            echo(f"  note     {n}")
        for b in bad:
            echo(f"  FAIL     {b}")
    finally:
        close_machine(m)
    echo("dry run: " + ("every device answered. " if not bad else f"{len(bad)} check(s) failed. ")
         + "Nothing was switched on.")
    return 1 if bad else 0


# ---------------------------------------------------------------------------------------------------- bench sessions
@contextlib.contextmanager
def bench(ports: dict, cfg: Config, prog, out, name: str, *, clock=None, bed: Optional[str] = None, operator=None,
          connect: bool = True, enable_piston: bool = False, echo=print):
    """A supervisor on the machine for one command (jog, valve, vent, guide, lists, commission). It:
    - takes the machine's lock, and refuses (Busy) if a build or another command holds it;
    - opens the devices (make_machine) and starts a log of its own (<out>/<name>-events.jsonl);
    - with connect, runs Supervisor.connect(): the laser's emission off and every output off;
    - reads the snapshot once.
    On the way out, whatever happened, the laser's emission goes off, both stages stop, the vibrator, the valves and
    the heaters go off, and the devices are closed. The guide beam is left as it is (guide())."""
    from .clock import RealClock, SimClock
    from .logger import BuildLog
    from .runlock import RunLock
    from .supervisor import Supervisor
    sim = is_sim(ports, cfg)
    clock = clock or (SimClock() if sim else RealClock())
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lock = RunLock(lock_path(ports, out, sim))
    if not lock.acquire():
        raise Busy(f"the machine is in use: a build or another command holds {lock.path}")
    m = sup = None
    result = dict(command=name, result="ok")
    try:
        m = make_machine(ports, cfg, prog.timing(), clock=clock, bed=bed, out_dir=out, enable_piston=enable_piston)
        sup = Supervisor(m, cfg, prog, BuildLog(out, clock, name), clock, operator=operator)
        if operator is None and not sim:
            sup.operator = lambda kind: _console_prompt(sup, kind, echo)
        if connect:
            sup.connect()
        sup.poll()
        yield sup
    except BaseException as e:
        result.update(result="fault", error=repr(e))
        raise
    finally:
        try:
            if sup is not None:
                bench_off(sup)
                sup.log.close(result)
        finally:
            if m is not None:
                close_machine(m)
            lock.release()


def _console_prompt(sup, kind: str, echo) -> None:
    msg = next((e["text"] for e in reversed(sup.log.events) if e["kind"] == "prompt" and e["code"] == kind), "")
    echo(f"[at the machine] {kind}: {msg}")


def bench_off(sup) -> None:
    """Everything a command may have switched on, off. Each step is tried and logged; nothing here raises."""
    def tryit(code, fn):
        try:
            fn()
        except Exception as e:                                      # noqa: BLE001
            sup.log.event("error", code, repr(e))
    tryit("BENCH_EMOFF", lambda: sup.m.laser.emission(False))
    sup.armed = False
    sup._stop_stages("BENCH_STOP")
    for name in ("VIBRATOR",) + VALVES:
        tryit("BENCH_OFF", lambda n=name: sup.set_out(n, False))
    if sup.heating or sup.outputs.get("HEAT_EN"):
        tryit("BENCH_HEAT_OFF", lambda: sup.heaters(False))
    sup.log.event("info", "BENCH_OFF", "the bench command's end: emission, stages, vibrator, valves and heaters off")


def _fault_text(f: Fault) -> str:
    return f"{f.code.value}: {f.message}"


# ---------------------------------------------------------------------------------------------------- jog
def named_target(cfg: Config, axis: str, name: str) -> float:
    """A named position, in the stage's frame (mm): the recoater's left and right parks (left is the hopper's fill
    position, PR 505's 07a); the piston's bottom (its home), level (the plate's face level with the well top: the
    build start), and top."""
    mo = cfg.motion
    names = (dict(left=mo.stage_x(mo.park_left_x), right=mo.stage_x(mo.park_right_x)) if axis == "recoater" else
             dict(bottom=0.0, level=mo.piston_build_start_mm, top=mo.piston_travel_mm))
    if name not in names:
        raise ValueError(f"the {axis}'s named positions are {', '.join(names)}")
    return float(names[name])


def jog(sup, axis: str, to=None, by: Optional[float] = None, home: bool = False, speed: Optional[float] = None,
        lid_open: bool = False, dose: bool = False, confirm: Callable[[str], bool] = lambda q: False,
        echo=print) -> int:
    """PR 505's six jog steps (06f, 07a, 07c, 07d twice, 07e): move one stage through Supervisor.move, so C-38's lid
    and E-stop check and K8's lost positions apply. Returns 0 if it moved, 1 if it was refused or stopped.

    - home: home both stages (Supervisor.home_stages), as after STAGES ON. The lid must be closed.
    - to: a number (mm, the stage's frame) or a named position (named_target); by: relative, mm.
    - dose (the recoater): a manual dosing stroke from the left park, the vibrator pulsed and braked
      (Supervisor.spread, PR 505's 07c).
    - lid_open: PR 505's 07a, 07c, 07d and 07e move the stages with the lid open and hands out of the box, which C-38
      forbids. With lid_open the lid alone doesn't stop the move, and only if all of these hold: the supervisor is
      IDLE, nothing is armed or heating, the laser's EMISSION output is low, the plate and the block are under
      open_plate_C, and a person answers yes to "hands out of the box?" before the move. The speed is then capped at
      LID_OPEN_JOG_MM_S. The E-stop still drops K8, and a fault still stops both stages. This is an exception to
      C-38 for Sterling to keep or remove (README, "The real machine")."""
    m, cfg = sup.m, sup.cfg
    if axis not in ("piston", "recoater"):
        echo(f"jog: no axis {axis!r} (piston or recoater)")
        return 1
    ax = m.piston if axis == "piston" else m.recoater
    s = sup.snap
    if home:
        if not s.get("LID_CLOSED"):
            echo("jog --home: close the lid first (homing runs the stages to their ends)")
            return 1
        try:
            sup.home_stages()
        except Fault as f:
            echo(f"jog --home stopped: {_fault_text(f)}")
            return 1
        echo(f"homed: piston at {m.piston.position():.3f} mm, recoater at {m.recoater.position():.3f} mm")
        return 0
    if sup._stages_lost:
        echo(f"jog: the stages' positions are unknown ({sup._stages_lost}). Turn the E-stop out, press STAGES ON, "
             "then jog --home")
        return 1
    try:
        fl = set(ax.flags())
    except Exception as e:                                          # noqa: BLE001
        echo(f"jog: the {axis} doesn't answer ({e}): its power (K8) or its cable")
        return 1
    if "WR" in fl:
        echo(f"jog: the {axis} isn't homed (WR): jog --home first, with the lid closed")
        return 1
    travel = cfg.motion.piston_travel_mm if axis == "piston" else cfg.motion.recoater_travel_mm
    if dose:
        if axis != "recoater":
            echo("jog --dose is the recoater's (a manual dosing stroke)")
            return 1
        target = named_target(cfg, "recoater", "left")
    elif by is not None:
        target = ax.position() + float(by)
    elif to is not None:
        try:
            target = float(to)
        except (TypeError, ValueError):
            try:
                target = named_target(cfg, axis, str(to))
            except ValueError as e:
                echo(f"jog: {e}")
                return 1
    else:
        echo(f"{axis} at {ax.position():.3f} mm (flags: {', '.join(sorted(fl)) or 'none'})")
        return 0
    if not 0.0 <= target <= travel:
        echo(f"jog: {target:.3f} mm is outside the {axis}'s travel, 0 to {travel:g} mm")
        return 1
    v = min(float(speed or JOG_SPEED_MM_S), getattr(ax, "vmax", JOG_SPEED_MM_S))
    lid_jog = False
    if not s.get("LID_CLOSED"):
        if not lid_open:
            echo("jog: the lid is open, so the stages don't move (C-38). Close it, or, for PR 505's 07a, 07c, 07d and "
                 "07e steps with hands out of the box, add --lid-open")
            return 1
        th = cfg.thermal
        why = []
        if sup.sm.state is not S.IDLE:
            why.append(f"the supervisor is in {sup.sm.state.value}, not IDLE")
        if sup.armed or sup.heating or sup.outputs.get("HEAT_EN"):
            why.append("something is armed or heating")
        if s.get("LASER_EMISSION"):
            why.append("the laser's EMISSION output is high")
        hot = [f"{k} {s.get(k, float('nan')):.0f} C" for k in ("plate_C", "block_C")
               if not s.get(k, float("nan")) < th.open_plate_C]
        if hot:
            why.append(f"{' and '.join(hot)}, not under {th.open_plate_C:g} C")
        if why:
            echo("jog --lid-open refused: " + "; ".join(why))
            return 1
        if not confirm(f"the lid is open: hands out of the box, and the {axis} free to move to {target:.2f} mm? "):
            echo("jog: not confirmed, nothing moved")
            return 1
        v = min(v, LID_OPEN_JOG_MM_S)
        lid_jog = True
        sup.log.event("warning", "LID_OPEN_JOG", f"{axis} to {target:.3f} mm at {v:g} mm/s with the lid open, hands "
                                                 "out of the box confirmed at the console")
    sup.lid_jog = lid_jog
    try:
        sup.move(ax, target, v)
        if dose:
            sup.spread("manual dosing stroke (jog --dose)", state=False)
    except Fault as f:
        echo(f"jog stopped: {_fault_text(f)}")
        return 1
    finally:
        sup.lid_jog = False
    echo(f"{axis} at {ax.position():.3f} mm" + (" after a dosing stroke" if dose else ""))
    return 0


# ---------------------------------------------------------------------------------------------------- valve, vent, guide
def valve(sup, names, seconds: float, echo=print) -> int:
    """PR 505's 08a and 06f bleed: open the named gas valves for `seconds` (at most VALVE_MAX_S), then shut them.
    The supervisor's checks run all the while (the room O2 and its relay among them): any fault, a Ctrl-C or the time's
    end shuts them. Gas valves only."""
    bad = [n for n in names if n not in VALVES]
    if bad or not names:
        echo(f"valve: {', '.join(bad) or 'none named'}: the valves are {', '.join(VALVES)}")
        return 1
    seconds = min(float(seconds), VALVE_MAX_S)
    rc = 0
    try:
        for n in names:
            sup.set_out(n, True)
        sup.log.event("info", "VALVE_OPEN", f"{', '.join(names)} open for {seconds:.0f} s (the valve command)")
        echo(f"{', '.join(names)} open for {seconds:.0f} s; Ctrl-C shuts them")
        sup.wait_until(lambda: False, seconds, poll=0.5)
    except Fault as f:
        echo(f"valve: stopped early: {_fault_text(f)}")
        rc = 1
    except KeyboardInterrupt:
        echo("valve: Ctrl-C")
        rc = 1
    finally:
        for n in names:
            try:
                sup.set_out(n, False)
            except Exception as e:                                  # noqa: BLE001
                sup.log.event("error", "VALVE_SHUT", f"{n}: {e!r} (the Pi's watchdog drops it)")
        sup.log.event("info", "VALVE_SHUT", ", ".join(names))
    echo(f"{', '.join(names)} shut")
    return rc


def vent(sup, echo=print) -> int:
    """PR 505's 06a step at line 200: after a safe stop, the box still closed and under argon, the cool-down and the
    vent as finish() runs them at the end of a build. The heaters go off and argon runs at the idle flow until the
    plate and the block are under open_plate_C. Then the box vents (timed without the percent sensor, decision 5),
    and the run ends at SAFE_TO_OPEN with the beacon lit."""
    if not sup.snap.get("LID_CLOSED"):
        echo("vent: the lid is open, so the box is in air already: nothing to vent")
        return 1
    sup.cfg.vent_after_build = True
    try:
        sup.sm.go(S.SAFE_STOP, "the vent command: a safe stop left the box under argon")
        sup.finish()
    except Fault as f:
        echo(f"vent stopped: {_fault_text(f)}")
        try:
            sup.safe_stop(f)
        except Exception:                                           # noqa: BLE001
            pass
        return 1
    echo(f"vent: {sup.sm.state.value}; plate {sup.snap['plate_C']:.0f} C" + (
        f", O2 {sup.snap['o2_pct']:.1f} %" if sup.cfg.gas.pct_fitted else ", a timed vent (no percent sensor)"))
    return 0


def guide(sup, on: bool, echo=print) -> int:
    """PR 505's 06d step at line 211: the guide beam on or off over the laser's link (ABN, ABF), with the laser's
    emission sent off first. The guide stays as set after the command ends."""
    from .hw.ipg import decode_sta
    lz = sup.m.laser
    lz.open()
    lz.emission(False)
    lz.guide(bool(on))
    sup.log.event("info", "GUIDE", "on" if on else "off")
    try:
        bits = decode_sta(lz.status())
    except Exception as e:                                          # noqa: BLE001
        bits = [f"status not read: {e!r}"]
    echo(f"guide beam {'on' if on else 'off'}; laser status: {', '.join(bits) or 'no bits set'}")
    return 0


# ---------------------------------------------------------------------------------------------------- lists
def list_points(what: str, half_mm: float = 20.0, n: int = 5, center=(0.0, 0.0)):
    """A4's figures (PR 505's 06d): the square's four corners, or an n x n grid over +-half_mm, about center."""
    import numpy as np
    cx, cy = center
    if what == "square":
        return np.array([(cx - half_mm, cy - half_mm), (cx + half_mm, cy - half_mm), (cx + half_mm, cy + half_mm),
                         (cx - half_mm, cy + half_mm)])
    g = np.linspace(-half_mm, half_mm, int(n))
    X, Y = np.meshgrid(g, g)
    return np.c_[X.ravel() + cx, Y.ravel() + cy]


def list_layer(what: str, pts):
    """The figure as a list: the square's four sides, or a cross at each grid node (no orientation mark)."""
    import numpy as np
    from .fieldcal import grid_layer
    from .scanprog import Layer
    if what == "square":
        segs = np.array([(*pts[i], *pts[(i + 1) % 4]) for i in range(4)], float)
        n = len(segs)
        return Layer(index=0, z_mm=0.0, segs=segs, power_W=np.full(n, 40.0), speed_mm_s=np.full(n, 500.0),
                     kind=np.ones(n, np.uint8), part=np.zeros(n, np.uint8))
    return grid_layer(pts, mark_origin=False, r_min_mm=0.0)


def lists(sup, what: str, half_mm: float = 20.0, n: int = 5, center=(0.0, 0.0), show: bool = False,
          step: Callable[[str], object] = input, echo=print) -> int:
    """PR 505's 06d A4 (the guide-laser field): the square (corners at +-half_mm) or the n x n grid, checked as a
    list against the scan field, the back-reflection keep-out and the controller's limits block. With show, the guide
    beam is put on each corner or node in turn with GOTO (the gate off, the controller never armed, the laser's
    emission off), and step(text) waits for the person, who marks the spot on the target, before the next."""
    from .backref import axis_xy, keepout_error
    from .fieldcal import cross_axis_distance
    import numpy as np
    pts = list_points(what, half_mm, n, center)
    lay = list_layer(what, pts)
    echo(f"{what}: {len(pts)} points over +-{half_mm:g} mm about ({center[0]:g}, {center[1]:g}); {len(lay.segs)} "
         f"vectors")
    ax = axis_xy(sup.cfg.scan)
    near = int((cross_axis_distance(np.asarray(pts, float), ax, 0.0) < sup.cfg.backref.r_min_mm).sum())
    br = keepout_error(sup.cfg.backref, ax, lay)
    if near or br:
        echo(f"  {near} point(s) within {sup.cfg.backref.r_min_mm:g} mm of the lens axis at ({ax[0]:g}, {ax[1]:g}): "
             "fine for the guide beam (no emission), and never a list to burn (a burned grid leaves them out: "
             "fieldcal.grid_points)")
    chk = getattr(sup.m.scan, "layer_check", None)
    if chk is not None and getattr(sup.m.scan, "limits", None) is not None:
        why = chk(lay)
        echo("  the controller's limits block " + ("takes it as a list" if why is None else f"refuses it: {why}"))
    if not show:
        return 0
    s = sup.poll()
    from .hw.ipg import decode_sta
    try:
        sta = sup.m.laser.status()
    except Exception as e:                                          # noqa: BLE001
        echo(f"lists --show: the laser's status isn't read ({e!r}), so the guide beam isn't used")
        return 1
    if s.get("LASER_EMISSION") or sta & (1 << 2):
        echo("lists --show refused: the laser says it is emitting (" + ", ".join(decode_sta(sta)) + ")")
        return 1
    goto = getattr(sup.m.scan, "goto", None)
    if goto is None:
        echo("lists --show: this scan card has no GOTO")
        return 1
    sup.m.laser.guide(True)
    shown = 0
    try:
        for i, (x, y) in enumerate(pts):
            goto((float(x), float(y)))
            sup.log.event("info", "LIST_POINT", f"{what} point {i + 1}/{len(pts)} at ({x:.2f}, {y:.2f}) mm")
            step(f"guide beam on point {i + 1} of {len(pts)} at ({x:.2f}, {y:.2f}) mm: mark it, then press Enter ")
            shown += 1
    except (EOFError, KeyboardInterrupt):
        echo(f"lists --show: stopped after {shown} of {len(pts)} points")
        return 1
    finally:
        try:
            park = getattr(sup.m.scan, "park_beam", None)
            if park is not None:
                park()
        finally:
            sup.m.laser.guide(False)
    echo(f"{what}: {len(pts)} points shown; the guide beam is off")
    return 0


# ---------------------------------------------------------------------------------------------------- commission
def _ask_float(ask, text: str) -> float:
    while True:
        a = ask(text)
        try:
            return float(a)
        except (TypeError, ValueError):
            print(f"  a number, please (got {a!r})")


def routines(ask: Callable[[str], str] = input):
    """The commissioning routines a command can run, each with what it asks at the console (commission.py). Each
    entry is (needs, fn(sup) -> result): needs is 'cold' (from IDLE, no start-up), 'hot' (after the start-up's purge,
    heat and home) or 'armed' (after the start-up and arm(): the laser emits)."""
    from . import commission as c

    def operate(dev, opened):
        ask(f"{'open' if opened else 'close'} the {dev} alone, then press Enter ")

    def gas(on):
        ask(("put the bump kit's gas on the room O2 sensor" if on else "take the gas off") + ", then press Enter ")

    return {
        "chain-proof": ("cold", lambda sup: c.chain_proof_test(sup, operate=operate)),
        "interlocks": ("cold", lambda sup: c.interlock_monitor_check(sup, operate)),
        "room-o2-bump": ("cold", lambda sup: c.room_o2_bump_test(sup, gas)),
        "leak": ("cold", lambda sup: c.leak_test(sup, lambda: _ask_float(ask, "the box's gauge pressure, mbar: "))),
        "thermocouples": ("cold", lambda sup: c.thermocouple_check(
            sup, lambda ch: _ask_float(ask, f"the reference thermometer at {ch}, C: "))),
        "dose-calibration": ("cold", lambda sup: c.dose_calibration(
            sup, lambda p, k: _ask_float(ask, f"the cup's gain after stroke {k + 1} at a {p:.2f} s pulse, g: "),
            c.layer_mass_g())),
        "dose-spread": ("cold", lambda sup: c.dose_spread_test(
            sup, lambda k: _ask_float(ask, f"the cup's gain after cycle {k + 1}, g: "))),
        "hot-piston": ("hot", lambda sup: c.hot_piston_test(sup)),
        "focus-ladder": ("armed", lambda sup: c.focus_ladder(sup)),
        "laser-power": ("armed", lambda sup: c.laser_power_check(
            sup, lambda P: _ask_float(ask, f"the dump's reading at the {P:.0f} W setting, W: "))),
    }


def commission(sup, routine: str, ask: Callable[[str], str] = input, echo=print) -> int:
    """PR 505's 06d step at line 193 (A7 to A16) and PR 505's 06a and 06b proof tests: one routine, with the console
    for what it asks a person. A fault, an exception or Ctrl-C inside it ends in a safe stop."""
    table = routines(ask)
    if routine not in table:
        echo(f"commission: no routine {routine!r}; they are {', '.join(table)}")
        return 1
    needs, fn = table[routine]
    try:
        if needs in ("hot", "armed"):
            sup.startup()
        if needs == "armed":
            sup.arm()
        res = fn(sup)
        if needs in ("hot", "armed"):
            sup.finish()
    except Fault as f:
        if sup.sm.state is not S.STOPPED and sup.fault is None:
            sup.safe_stop(f)
        echo(f"commission {routine} stopped: {_fault_text(f)}")
        return 1
    except KeyboardInterrupt:
        sup.safe_stop(Fault(Code.OPERATOR_STOP, f"Ctrl-C in commission {routine}", sup.clock.now()))
        echo(f"commission {routine}: Ctrl-C")
        return 1
    echo(f"commission {routine}: {res}")
    return 0


# ---------------------------------------------------------------------------------------------------- limits
def open_scan(ports: dict, cfg: Config, timing: dict):
    """The scan controller alone, read-only (PING and the limits block): for the limits commands."""
    w = {"scan": _sec(ports, "scan").get("port")}
    if not w["scan"] or w["scan"] == SIM:
        raise PortsError("the limits commands need the scan controller, or its firmware core ([scan] port = "
                         "'core'): the simulation has no limits block")
    scan = _scan(ports, cfg, timing, w, None, _sec(ports, "scan").get("bed") or "d40")
    try:
        _probe_scan(scan)
    except Exception as e:                                          # noqa: BLE001
        _close_scan(scan, True)
        raise DeviceMissing("scan", w["scan"], f"{type(e).__name__}: {e}") from None
    return scan


def show_limits(lim, echo=print) -> None:
    from .hw.xy2 import TICK
    echo(f"limits block: hash {lim.hash:08x}, writes {lim.writes}, power_max {lim.power_max}, board_gate_max "
         f"{lim.board_gate_max * TICK * 1e3:.2f} ms")
    for b in lim.beds:
        echo(f"  bed {b['name']}: gate_on_max {b['gate_on_max'] * TICK * 1e3:.2f} ms")


def limits_read(ports: dict, cfg: Config, timing: dict, echo=print) -> int:
    scan = open_scan(ports, cfg, timing)
    try:
        show_limits(scan.limits, echo)
    finally:
        _close_scan(scan, True)
    return 0


def limits_write(ports: dict, cfg: Config, timing: dict, board_dwell_s: float, echo=print) -> int:
    """The limits block for this machine (xy2.default_limits), with the board's own gate-on time limit as measured
    (bring-up step 8), written to the controller and read back. Needs the board's SERVICE jumper fitted and the
    controller disarmed; the controller refuses it otherwise (NAK SERVICE). With the firmware core ([scan] port =
    'core'), its flash is kept in [scan] flash if that is given."""
    from .hw.xy2 import BoardDwellError, Nak, default_limits
    try:
        lim = default_limits(cfg, board_dwell_s=board_dwell_s)
    except BoardDwellError as e:            # 430 typed for 0.43 s: refused before the controller is opened
        echo(f"limits write: {e}")
        return 1
    scan = open_scan(ports, cfg, timing)
    try:
        echo(f"writing the default block with the board's gate-on time limit at {board_dwell_s:g} s")
        try:
            got = scan.write_limits(lim)
        except Nak as e:
            echo(f"limits write refused by the controller: {e}" + (" (fit the SERVICE jumper, disarmed)"
                                                                     if "SERVICE" in str(e) else ""))
            return 1
        back = scan.read_limits()
        if back.hash != got.hash:
            echo("limits write: the block read back again differs")
            return 1
        show_limits(back, echo)
        echo(f"read back: hash {back.hash:08x}, the block written")
        sec = _sec(ports, "scan")
        if sec.get("port") == CORE and sec.get("flash"):
            pathlib.Path(sec["flash"]).write_bytes(bytes(scan.link.flash))
    finally:
        _close_scan(scan, True)
    return 0
