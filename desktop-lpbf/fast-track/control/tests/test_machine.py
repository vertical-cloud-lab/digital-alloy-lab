"""The real machine's commands (ftctl/machine.py; PR 683, requests/1-real-machine.md step 6).

What the request's done-when asks of them:
- `python -m ftctl run --ports ports.example.toml --dry-run` exits 0;
- with a device missing, the dry run exits 1, names the device and switches nothing on;
- `limits write` reads its block back from the firmware core (xy2-100/firmware/test/xy2core.py);
- every one of PR 505's 16 steps that asked for a command has one (pr505-commands.md).
The bench commands run here on the simulation, as `run` does with a ports file of "sim". On the machine they open the
devices the ports file names, and only the dry run's and the limits commands' paths can be run here against stand-ins
(a mock Pi node over TCP, the firmware core).
"""
import pathlib
import re
import shlex
import sys
import threading
from dataclasses import replace

import pytest

from ftctl.__main__ import build_parser, main
from ftctl.config import Config
from ftctl.faults import Code
from ftctl.machine import (Busy, PortsError, bench, guide, is_sim, jog, lists, load_ports, lock_path, valve, vent,
                           commission, LID_OPEN_JOG_MM_S)
from ftctl.runlock import RunLock
from ftctl.scanprog import synthetic

CONTROL = pathlib.Path(__file__).resolve().parents[1]
EXAMPLE = CONTROL / "ports.example.toml"


def now_cfg(pct=False):
    cfg = Config().for_bed("d40").now_set()
    if not pct:
        cfg.gas = replace(cfg.gas, pct_fitted=False)
    return cfg


def session(tmp_path, cfg=None, **kw):
    return bench(load_ports(EXAMPLE), cfg or now_cfg(), synthetic(1), tmp_path, "bench", **kw)


def codes(sup, kind=None):
    return [e["code"] for e in sup.log.events if kind is None or e["kind"] == kind]


# ---------------------------------------------------------------------------------------------- a mock Pi node
class _Zone:
    def __init__(self):
        self.sv, self.on = None, False

    def pv(self):
        return 24.0

    def set_sv(self, c):
        self.sv = c

    def run(self, on):
        self.on = bool(on)


@pytest.fixture
def mock_pi():
    """The real Pi node's code (PiIoNode) on gpiozero's mock pins, served over TCP on 127.0.0.1, with every set()
    recorded. The thermocouples read 25 C, the analog inputs 1 V, and there is no input module (as under the cap)."""
    pytest.importorskip("gpiozero")
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import PiIoNode, serve
    f = MockFactory()
    zones = {"plate": _Zone(), "block": _Zone()}
    node = PiIoNode(pin_factory=f, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, watchdog_s=5.0,
                    zones=zones, legacy_inputs=True)
    sets = []
    real_set = node.set

    def rec(name, on):
        sets.append((name, bool(on)))
        return real_set(name, on)
    node.set = rec
    srv = serve(node, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    f.pin(2).drive_low()                    # WATER_OK and LID_CLOSED closed (PR 675's GPIO 2 and 3)
    f.pin(3).drive_low()
    try:
        yield dict(port=srv.server_address[1], node=node, sets=sets, zones=zones)
    finally:
        srv.shutdown()
        node.close()


def real_ports(tmp_path, pi_port, **over):
    """A ports file with the Pi at pi_port and every serial device at a path that doesn't exist."""
    sec = dict(scan='"/dev/ftctl-test-missing-scan"', laser='"/dev/ftctl-test-missing-laser"',
               stages='"/dev/ftctl-test-missing-zaber"', piston='"/dev/ftctl-test-missing-teensy"')
    sec.update(over)
    text = f'[pi]\nhost = "127.0.0.1"\nport = {pi_port}\n' + "".join(f"[{k}]\nport = {v}\n" for k, v in sec.items())
    if "beat" not in sec:               # no beat Pico in these: said on purpose, as the machine now asks (PR 689)
        text += '[beat]\nport = "none"\ndriven_by = "a test"\n'
    p = tmp_path / "ports.toml"
    p.write_text(text)
    return p


# ---------------------------------------------------------------------------------------------- the dry run
def test_the_dry_run_with_the_example_ports_exits_0(tmp_path, capsys):
    assert main(["run", "--ports", str(EXAMPLE), "--dry-run", "--out", str(tmp_path)]) == 0
    assert main(["run", "--ports", str(EXAMPLE), "--dry-run", "--now", "--no-pct", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "every device answered" in out and "Nothing was switched on" in out


def test_a_missing_scan_controller_is_named_and_nothing_is_switched_on(tmp_path, capsys, mock_pi):
    p = real_ports(tmp_path, mock_pi["port"])
    rc = main(["run", "--ports", str(p), "--dry-run", "--now", "--no-pct", "--out", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 1
    assert "MISSING  the XY2-100 scan controller (/dev/ftctl-test-missing-scan)" in out
    assert "the XY2-100 scan controller is missing. Nothing was switched on." in out
    assert "ok       the Pi I/O node" in out                     # read, before the scan controller
    assert mock_pi["sets"] == []                                 # no output written
    assert not any(d.value for d in mock_pi["node"].outs.values())
    assert mock_pi["zones"]["plate"].sv is None and not mock_pi["zones"]["plate"].on


def test_a_pi_node_that_doesnt_answer_is_named(tmp_path, capsys, mock_pi):
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    dead = s.getsockname()[1]
    s.close()                                                    # nothing listens there now
    p = real_ports(tmp_path, dead)
    assert main(["run", "--ports", str(p), "--dry-run", "--now", "--out", str(tmp_path)]) == 1
    assert "MISSING  the Pi I/O node (127.0.0.1:" in capsys.readouterr().out


def test_the_dry_run_reads_the_scan_controller_and_names_the_next_device(tmp_path, capsys, mock_pi):
    """The firmware core stands in for the scan controller: PING, the limits block and STATUS are read (its firmware
    and limits hash are printed), and the laser, missing, is the device named. Nothing is written to the Pi."""
    sys.path.insert(0, str(CONTROL / "xy2-100" / "firmware" / "test"))
    import xy2core
    if not xy2core.available():
        pytest.skip("the firmware core needs cc and make")
    p = real_ports(tmp_path, mock_pi["port"], scan='"core"')
    rc = main(["run", "--ports", str(p), "--dry-run", "--now", "--no-pct", "--out", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 1
    assert re.search(r"ok       the XY2-100 scan controller: firmware=[0-9.]+, .*limits_hash=[0-9a-f]{8}", out)
    assert "MISSING  the laser (/dev/ftctl-test-missing-laser)" in out
    assert mock_pi["sets"] == []


def test_the_machine_is_refused_without_the_host_beat(tmp_path, capsys, mock_pi):
    """PR 689, the laser's off path: with no beat Pico nothing cuts a running list when this program hangs (the
    driver's STATUS thread keeps the controller's own host watchdog fed). The example file's "none" is for the
    simulation; on the machine it is refused before any device is opened, in the dry run too, unless the file says
    what drives the board's IN4 instead."""
    p = real_ports(tmp_path, mock_pi["port"])
    text = p.read_text()
    assert 'driven_by = "a test"' in text
    for cut in ('driven_by = "a test"\n', '[beat]\nport = "none"\ndriven_by = "a test"\n'):   # "none", and no [beat]
        p.write_text(text.replace(cut, ""))
        rc = main(["run", "--ports", str(p), "--dry-run", "--now", "--no-pct", "--out", str(tmp_path)])
        out = capsys.readouterr().out
        assert rc == 1 and "the machine needs the host beat's Pico" in out and "within 3 s" in out
        assert "ok       the Pi I/O node" not in out and mock_pi["sets"] == []       # nothing opened
    p.write_text(text.replace('driven_by = "a test"', 'driven_by = "  "'))           # blank says nothing
    assert main(["run", "--ports", str(p), "--dry-run", "--now", "--no-pct", "--out", str(tmp_path)]) == 1
    assert "the machine needs the host beat's Pico" in capsys.readouterr().out


def test_ports_that_mix_sim_and_real_devices_are_refused(tmp_path, capsys):
    p = tmp_path / "mixed.toml"
    p.write_text(EXAMPLE.read_text().replace('host = "sim"', 'host = "127.0.0.1"'))
    assert main(["run", "--ports", str(p), "--dry-run", "--out", str(tmp_path)]) == 1
    assert "every device is simulated or none is" in capsys.readouterr().out


def test_the_byu_screw_drive_is_refused_on_the_machine(tmp_path, capsys, mock_pi):
    """PR 562's BYU screw drive homes up, and PR 510's Teensy firmware homes down (the joined branch's open conflict):
    the simulation keeps PR 562's model, the machine refuses it before any device is opened."""
    p = real_ports(tmp_path, mock_pi["port"])
    assert main(["run", "--ports", str(p), "--dry-run", "--now", "--bed", "v40", "--out", str(tmp_path)]) == 1
    assert "homes up to a switch at its top" in capsys.readouterr().out
    assert mock_pi["sets"] == []


def test_the_dry_run_checks_what_the_start_would(tmp_path):
    """On the simulation: a thermocouple marked absent is a note, and one that reads open and isn't marked is a
    failure (C-01); the input module asked for and not there is a failure (decision 22)."""
    from ftctl.machine import check_found, dry_run
    ports = load_ports(EXAMPLE)
    cfg = now_cfg()
    lines = []
    assert dry_run(ports, cfg, synthetic(1).timing(), echo=lines.append) == 0
    found = {"pi": dict(DI_OK=False, SAFETY_OK=True, LID_CLOSED=True, WATER_OK=True, ROOM_O2_OK=True,
                        room_o2_pct=20.9, o2_pct=float("nan"), window=25.0, beam_tube=25.0, box_air=25.0,
                        stage=float("nan")), "plate": 25.0, "block": 25.0}
    bad, notes = check_found(found, cfg)
    assert any("'stage' reads open" in b and "--absent-tc stage" in b for b in bad)
    cfg.thermal = replace(cfg.thermal, absent_tcs=("stage",))
    bad, notes = check_found(found, cfg)
    assert not bad and any("'stage' is marked absent" in n for n in notes)
    cfg.contacts = replace(cfg.contacts, monitored=True)
    bad, _ = check_found(found, cfg)
    assert any("input module" in b for b in bad)
    cfg.gas = replace(cfg.gas, pct_fitted=True)                       # decision 5: the sensor asked for, none there
    bad, _ = check_found(found, cfg)
    assert any("percent O2 sensor" in b for b in bad)


# ---------------------------------------------------------------------------------------------- limits
def test_limits_write_reads_its_block_back_from_the_firmware_core(tmp_path, capsys):
    sys.path.insert(0, str(CONTROL / "xy2-100" / "firmware" / "test"))
    import xy2core
    from ftctl.hw import xy2
    if not xy2core.available():
        pytest.skip("the firmware core needs cc and make")
    flash = tmp_path / "flash.bin"
    p = tmp_path / "core.toml"
    p.write_text(EXAMPLE.read_text().replace('port = "sim"         # e.g. "/dev/serial/by-id/usb-...-if00"; "core"',
                                             'port = "core"\nservice = false\nflash = "' + str(flash) + '"\n#'))
    args = ["limits", "write", "--ports", str(p), "--now", "--board-dwell", "0.43", "--out", str(tmp_path)]
    assert main(args) == 1                                         # no SERVICE jumper: refused by the core itself
    assert "NAK SERVICE" in capsys.readouterr().out
    p.write_text(p.read_text().replace("service = false", "service = true"))
    assert main(args) == 0
    out = capsys.readouterr().out
    assert "board_gate_max 430.00 ms" in out and "bed t3: gate_on_max 300.00 ms" in out
    got = xy2.Limits.unpack(flash.read_bytes())
    want = xy2.default_limits(now_cfg(), board_dwell_s=0.43)
    assert got.writes == 1 and got.board_gate_max == want.board_gate_max
    assert re.search(rf"read back: hash {got.hash:08x}, the block written", out)
    # a new core started from that flash reads the same block (limits read, another process's view)
    assert main(["limits", "read", "--ports", str(p), "--now", "--out", str(tmp_path)]) == 0
    assert f"hash {got.hash:08x}, writes 1" in capsys.readouterr().out
    assert main(["limits", "write", "--ports", str(p), "--board-dwell", "430", "--out", str(tmp_path)]) == 1
    assert "0.43 for 430 ms" in capsys.readouterr().out                     # a time in ms, not s: refused


# ---------------------------------------------------------------------------------------------- run and stop
def test_run_on_sim_ports_builds_from_purge_to_vent(tmp_path, capsys):
    rc = main(["run", "--ports", str(EXAMPLE), "--now", "--no-pct", "--absent-tc", "stage", "--program", "synthetic",
               "--layers", "3", "--out", str(tmp_path), "--name", "b"])
    assert rc == 0
    ev = (tmp_path / "b-events.jsonl").read_text()
    for s in ("PURGE", "HEAT", "HOME", "SCAN", "COOLDOWN", "VENT", "SAFE_TO_OPEN"):
        assert f'"code": "{s}"' in ev


def test_a_real_run_needs_its_program(tmp_path, capsys, mock_pi):
    p = real_ports(tmp_path, mock_pi["port"])
    assert main(["run", "--ports", str(p), "--now", "--out", str(tmp_path)]) == 1
    assert "needs --program" in capsys.readouterr().err
    assert mock_pi["sets"] == []


def _sim_build(tmp_path, name="b"):
    from ftctl.clock import SimClock
    from ftctl.hw.sim import make_sim_machine
    from ftctl.logger import BuildLog
    from ftctl.supervisor import Supervisor
    cfg = now_cfg()
    prog = synthetic(30)
    clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing())
    sup = Supervisor(m, cfg, prog, BuildLog(tmp_path, clock, name), clock)
    return sup, m


@pytest.mark.parametrize("abort", [False, True])
def test_the_stop_command_stops_a_running_build(tmp_path, abort):
    """PR 505's 06e step: `stop` ends the build after the layer under way; --abort ends it in that layer."""
    sup, m = _sim_build(tmp_path)
    m.world.on_layer(2, lambda w: main(["stop", "--out", str(tmp_path), "--name", "b"] + (["--abort"] if abort else [])))
    summ = sup.run(list(range(8)))
    assert summ["result"] == "fault" and summ["fault"]["code"] == Code.OPERATOR_STOP.value
    assert "STOP_REQUEST" in codes(sup)
    assert summ["layers_done"] == (2 if abort else 3)
    assert not sup.heating and not sup.m.world.emission


def test_a_stop_before_the_first_layer_stops_at_once(tmp_path):
    sup, m = _sim_build(tmp_path)
    m.world.at(20.0, lambda w: main(["stop", "--out", str(tmp_path), "--name", "b"]))
    summ = sup.run(list(range(8)))
    assert summ["fault"]["code"] == Code.OPERATOR_STOP.value and summ["layers_done"] == 0
    assert "SCAN" not in summ["states"]


def test_stop_with_no_build_running(tmp_path, capsys):
    assert main(["stop", "--out", str(tmp_path), "--name", "b"]) == 1
    assert "no build 'b' is running" in capsys.readouterr().err


# ---------------------------------------------------------------------------------------------- bench sessions
def test_a_bench_command_is_refused_while_the_machine_is_in_use(tmp_path):
    lock = RunLock(lock_path(load_ports(EXAMPLE), tmp_path, True))
    assert lock.acquire()
    try:
        with pytest.raises(Busy):
            with session(tmp_path):
                pass
    finally:
        lock.release()


def test_jog_homes_moves_and_keeps_to_the_travel(tmp_path):
    cfg = now_cfg()
    with session(tmp_path, cfg, enable_piston=True) as sup:
        out = []
        assert jog(sup, "piston", to="level", echo=out.append) == 1 and "isn't homed" in out[-1]
        assert jog(sup, "recoater", home=True, echo=out.append) == 0
        assert jog(sup, "piston", to="level", echo=out.append) == 0
        assert sup.m.piston.position() == pytest.approx(cfg.motion.piston_build_start_mm, abs=0.05)
        assert jog(sup, "piston", by=-0.05, echo=out.append) == 0
        assert sup.m.piston.position() == pytest.approx(cfg.motion.piston_build_start_mm - 0.05, abs=0.02)
        assert jog(sup, "piston", to=99, echo=out.append) == 1 and "outside" in out[-1]
        assert jog(sup, "recoater", to="left", echo=out.append) == 0
        assert sup.m.recoater.position() == pytest.approx(cfg.motion.stage_x(-31.1), abs=0.05)   # PR 505's 07a
        vib = []
        sup.m.world.on_change = None
        orig = sup.set_out
        sup.set_out = lambda n, on: (vib.append((n, on)) if n == "VIBRATOR" else None, orig(n, on))[1]
        assert jog(sup, "recoater", dose=True, echo=out.append) == 0                              # 07c's stroke
        assert ("VIBRATOR", True) in vib and vib[-1] == ("VIBRATOR", False)
        assert sup.m.recoater.position() == pytest.approx(cfg.motion.stage_x(cfg.motion.park_right_x), abs=0.05)


def test_jog_with_the_lid_open(tmp_path):
    """C-38 by default: the lid open, the stage doesn't move. --lid-open (PR 505's 07a, 07c, 07d, 07e) only from IDLE,
    cold, the laser not emitting, after a yes, and at LID_OPEN_JOG_MM_S at most."""
    with session(tmp_path, enable_piston=True) as sup:
        out = []
        assert jog(sup, "recoater", home=True, echo=out.append) == 0
        w = sup.m.world
        w.lid_closed = False
        sup.poll()
        before = sup.m.piston.position()
        assert jog(sup, "piston", to="top", echo=out.append) == 1 and "C-38" in out[-1]
        assert jog(sup, "piston", to="top", lid_open=True, echo=out.append) == 1 and "not confirmed" in out[-1]
        assert sup.m.piston.position() == before
        speeds = []
        orig = sup.m.piston.move_abs
        sup.m.piston.move_abs = lambda t, v=None, a=None, wait=True: (speeds.append(v), orig(t, v, a, wait=wait))[1]
        asked = []
        assert jog(sup, "piston", to="top", lid_open=True, speed=20.0,
                   confirm=lambda q: asked.append(q) or True, echo=out.append) == 0
        assert speeds and max(speeds) <= LID_OPEN_JOG_MM_S and "hands out of the box" in asked[0]
        assert "LID_OPEN_JOG" in codes(sup)
        w.Tp = w.tc["plate"] = 150.0                                  # hot: refused
        sup._pv = {}
        sup.poll()
        assert jog(sup, "piston", to="level", lid_open=True, confirm=lambda q: True, echo=out.append) == 1
        assert "not under 60 C" in out[-1]


def test_an_estop_in_a_jog_drops_the_stages_and_the_next_jog_waits_for_a_home(tmp_path):
    """K8: the E-stop takes the stages' power; the jog stops, both positions are unknown, and nothing moves again
    until STAGES ON and a home."""
    with session(tmp_path, enable_piston=True) as sup:
        out = []
        assert jog(sup, "recoater", home=True, echo=out.append) == 0
        w = sup.m.world
        w.at(sup.clock.now() + 1.0, lambda w: setattr(w, "estop_ok", False))
        assert jog(sup, "recoater", to="right", speed=5.0, echo=out.append) == 1
        assert sup._stages_lost
        assert jog(sup, "piston", to="level", echo=out.append) == 1 and "unknown" in out[-1]
        w.estop_ok = True
        w.press_reset()
        w.press_stages_on()
        sup.poll()
        assert jog(sup, "recoater", home=True, echo=out.append) == 0
        assert not sup._stages_lost
        assert jog(sup, "piston", to="level", echo=out.append) == 0


def test_valve_opens_for_its_time_and_shuts(tmp_path):
    with session(tmp_path) as sup:
        seen = []
        t0 = sup.clock.now()
        sup.m.world.at(t0 + 5.0, lambda w: seen.append(dict(sup.outputs)))
        assert valve(sup, ["ARGON", "VENT"], 30.0, echo=lambda s: None) == 0
        assert seen and seen[0]["ARGON"] and seen[0]["VENT"]
        assert sup.clock.now() - t0 == pytest.approx(30.0, abs=1.0)
        assert not sup.outputs["ARGON"] and not sup.outputs["VENT"]
        assert valve(sup, ["HEAT_EN"], 5.0, echo=lambda s: None) == 1              # gas valves only
        t1 = sup.clock.now()
        sup.m.world.at(t1 + 5.0, lambda w: setattr(w, "room_o2_pct", 18.0))       # the room's O2 alarm
        assert valve(sup, ["ARGON"], 120.0, echo=lambda s: None) == 1
        assert sup.clock.now() - t1 < 10.0 and not sup.outputs["ARGON"]


def test_vent_cools_and_vents_a_closed_box(tmp_path):
    with session(tmp_path) as sup:
        out = []
        assert vent(sup, echo=out.append) == 0
        states = codes(sup, "state")
        assert states[-4:] == ["COOLDOWN", "VENT", "SAFE_TO_OPEN", "STOPPED"]
        assert "TIMED_VENT" in codes(sup)                                          # no percent sensor (decision 5)
    with session(tmp_path) as sup:
        sup.m.world.lid_closed = False
        sup.poll()
        assert vent(sup, echo=out.append) == 1 and "in air already" in out[-1]


def test_guide_on_and_off_with_emission_off(tmp_path):
    with session(tmp_path, connect=False) as sup:
        w = sup.m.world
        assert guide(sup, True, echo=lambda s: None) == 0 and w.guide and not w.emission
        assert guide(sup, False, echo=lambda s: None) == 0 and not w.guide


def test_lists_shows_the_square_point_by_point_with_the_guide_beam(tmp_path):
    with session(tmp_path) as sup:
        w = sup.m.world
        steps = []
        assert lists(sup, "square", show=True, step=steps.append, echo=lambda s: None) == 0
        assert w.gotos == [(-20.0, -20.0), (20.0, -20.0), (20.0, 20.0), (-20.0, 20.0)] and len(steps) == 4
        assert not w.guide and w.galvo_xy is None                                  # the guide off, the beam parked
        lines = []
        assert lists(sup, "grid", echo=lines.append) == 0
        assert "25 points" in lines[0] and "within 15 mm of the lens axis" in lines[1]
        w.laser_ps = True
        w.emission = True
        sup.poll()
        assert lists(sup, "grid", show=True, step=steps.append, echo=lines.append) == 1
        assert "emitting" in lines[-1]


def test_commission_runs_the_chain_proof_test_with_the_console(tmp_path):
    """PR 505's 06a and 06b daily proof test, from the command: each device opened and closed when the console asks.
    Here the console's answers operate the simulated devices."""
    def ask_for(w):
        attr = dict(estop="estop_ok", key="key_on", lid="lid_closed", beam_tube="tube_closed")

        def ask(q):
            m = re.match(r"(open|close) the (\w+) alone", q)
            setattr(w, attr[m.group(2)], m.group(1) == "close")
            return ""
        return ask
    with session(tmp_path) as sup:
        sup.m.world.press_reset()
        sup.poll()
        out = []
        assert commission(sup, "chain-proof", ask=ask_for(sup.m.world), echo=out.append) == 0
        assert "'opened_chain': True" in out[-1] and "'lid_input': True" in out[-1]
        assert commission(sup, "no-such-routine", echo=out.append) == 1


# ---------------------------------------------------------------------------------------------- PR 505's 16 steps
def test_every_pr505_step_has_a_command_that_parses():
    """pr505-commands.md's table: each of the 16 steps audit 7 found asking for a command names one, and each command
    line in it parses."""
    doc = (CONTROL / "pr505-commands.md").read_text()
    rows = [r for r in doc.splitlines() if r.startswith("| `0")]
    assert len(rows) == 16
    p = build_parser()
    for r in rows:
        cmds = re.findall(r"`python -m ftctl ([^`]+)`", r)
        assert cmds, r
        for c in cmds:
            argv = shlex.split(c.replace("\\|", "|").replace("on|off", "on"))    # a table cell's escaped pipe
            a = p.parse_args(argv)
            assert callable(a.fn), c
