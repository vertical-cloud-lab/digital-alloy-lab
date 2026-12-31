"""The UPS read over NUT (hw/nut.py), the low battery in a hold, and taking a build up again after its supervisor died
(runlock.py; issue 490, control/README.md §14.2)."""
import json
import socketserver
import subprocess
import sys
import threading

import pytest

from ftctl.config import Config
from ftctl.hw.nut import NutUps
from ftctl.runlock import RunLock, held_elsewhere

from test_hold import ended_safely, held_cfg


# ------------------------------------------------------------------------------------------------ NUT
class FakeUpsd(socketserver.ThreadingTCPServer):
    """Answers NUT's GET VAR as upsd does, from a dict that the test changes."""
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self):
        self.vars = {"ups.status": "OL CHRG", "battery.runtime": "2460"}
        self.stale = False
        self.requests = 0

        class Handler(socketserver.StreamRequestHandler):
            def handle(h):
                for raw in h.rfile:
                    words = raw.decode().split()
                    if words[:1] == ["LOGOUT"]:
                        h.wfile.write(b"OK Goodbye\n")
                        return
                    self.requests += 1
                    if words[:2] != ["GET", "VAR"] or len(words) != 4:
                        h.wfile.write(b"ERR UNKNOWN-COMMAND\n")
                    elif words[2] != "eaton":
                        h.wfile.write(b"ERR UNKNOWN-UPS\n")
                    elif self.stale:
                        h.wfile.write(b"ERR DATA-STALE\n")
                    elif words[3] not in self.vars:
                        h.wfile.write(b"ERR VAR-NOT-SUPPORTED\n")
                    else:
                        h.wfile.write(f'VAR eaton {words[3]} "{self.vars[words[3]]}"\n'.encode())

        super().__init__(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.serve_forever, daemon=True).start()


@pytest.fixture
def upsd():
    srv = FakeUpsd()
    yield srv
    srv.shutdown()
    srv.server_close()


def test_nut_reads_on_line_on_battery_and_low_battery(upsd):
    port = upsd.server_address[1]
    ups = NutUps.from_spec(f"eaton@127.0.0.1:{port}", min_period_s=1.0)
    r = ups.read(now=0.0)
    assert r["ok"] and not r["on_battery"] and not r["low_battery"] and r["runtime_s"] == 2460.0
    upsd.vars["ups.status"] = "OB DISCHRG"
    assert not ups.read(now=0.5)["on_battery"]                 # read at most once a second: the cached answer
    assert ups.read(now=1.0)["on_battery"]
    upsd.vars["ups.status"] = "OB DISCHRG LB"
    upsd.vars.pop("battery.runtime")                           # a driver without it: NaN, still ok
    r = ups.read(now=2.0)
    assert r["ok"] and r["on_battery"] and r["low_battery"] and r["runtime_s"] != r["runtime_s"]
    upsd.stale = True                                          # the driver lost the UPS (its USB lead)
    r = ups.read(now=3.0)
    assert not r["ok"] and not r["on_battery"] and "DATA-STALE" in r["status"]
    upsd.stale = False
    assert ups.read(now=4.0)["ok"]                             # reconnects on the next read
    ups.close()


def test_nut_with_nobody_listening_is_not_ok():
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()                                                  # a port nobody listens on
    r = NutUps(port=port, timeout_s=0.5).read(now=0.0)
    assert r == {**r, "ok": False, "on_battery": False, "low_battery": False}
    assert NutUps.from_spec("eaton").port == 3493 and NutUps.from_spec("ups2@10.0.0.2").host == "10.0.0.2"


def test_pi_node_takes_the_ups_from_nut():
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import MODBUS_DI, PiIoNode
    bits = [True] * 8
    bits[MODBUS_DI["ON_BATTERY"]] = False
    ups = {"ok": True, "on_battery": True, "low_battery": False}

    def reader():
        if ups is None:
            raise OSError("gone")
        return dict(ups)

    node = PiIoNode(pin_factory=MockFactory(), tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0,
                    di_reader=lambda: bits, ups_reader=reader)
    try:
        assert node.get("ON_BATTERY") is True and node.get("UPS_OK") is True and node.get("LOW_BATTERY") is False
        ups["low_battery"] = True
        assert node.get("LOW_BATTERY") is True
        ups["ok"], ups["on_battery"], ups["low_battery"] = False, False, False
        assert node.get("UPS_OK") is False and node.get("ON_BATTERY") is False
    finally:
        node.close()
    node = PiIoNode(pin_factory=MockFactory(), tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0,
                    di_reader=lambda: bits)                    # the relay card on the module's input 8
    try:
        assert node.get("ON_BATTERY") is False and node.get("UPS_OK") is True and node.get("LOW_BATTERY") is False
        bits[MODBUS_DI["ON_BATTERY"]] = True
        assert node.get("ON_BATTERY") is True
    finally:
        node.close()


# ------------------------------------------------------------------------------------------------ the supervisor
def ups_cfg(**kw):
    cfg = held_cfg(**kw)
    cfg.ups.fitted = True
    return cfg


def test_low_battery_ends_a_hold_before_the_shutdown_time(rig):
    cfg = ups_cfg()
    cfg.ups.shutdown_after_s = 3600.0

    def cut(w):                                                # the mains off; the battery low 2 min later
        w.mains = False
        w.at(w.clock.now() + 120.0, lambda w: setattr(w, "ups_low", True))

    r = rig(cfg)
    r.w.on_layer(2, cut)
    r.run(5, finish=False)
    ended_safely(r, "POWER_LOST")
    assert "battery is low" in r.summary["fault"]["message"]
    assert r.summary["holds"][0]["s"] < 600.0
    st = json.loads(r.sup.state_path.read_text())
    assert st["status"] == "ended" and st["next_layer"] == 2


def test_a_ups_that_does_not_answer_is_a_warning(rig):
    cfg = Config()
    cfg.ups.fitted = True
    r = rig(cfg)
    r.w.ups_ok = False
    s = r.run(3, finish=False)
    assert s["result"] == "complete" and "UPS_LINK" in s["warnings"]


def test_relay_card_signal_needs_the_input_module(rig):
    cfg = Config()
    cfg.ups.fitted, cfg.ups.signal = True, "relay"
    r = rig(cfg)
    assert r.m.io.get("UPS_OK") is True and r.m.io.get("LOW_BATTERY") is False
    r.w.mains = False
    assert r.m.io.get("ON_BATTERY") is True
    r.w.di_ok = False
    assert r.m.io.get("ON_BATTERY") is False and r.m.io.get("UPS_OK") is False


# ------------------------------------------------------------------------------------------------ the run lock
def test_the_lock_goes_with_the_process(tmp_path):
    path = tmp_path / "b.lock"
    code = ("import sys, time; sys.path.insert(0, sys.argv[2]); from ftctl.runlock import RunLock; "
            "l = RunLock(sys.argv[1]); assert l.acquire(); print('held', flush=True); time.sleep(60)")
    from conftest import CONTROL
    p = subprocess.Popen([sys.executable, "-c", code, str(path), str(CONTROL)], stdout=subprocess.PIPE, text=True)
    try:
        assert p.stdout.readline().strip() == "held"
        assert held_elsewhere(path)
        p.kill()                                               # a crash, or the PC losing power
        p.wait(timeout=10)
        assert not held_elsewhere(path)
    finally:
        if p.poll() is None:
            p.kill()


def test_a_second_run_of_the_same_build_is_refused(rig):
    r = rig()
    other = RunLock(r.sup.lock_path)
    assert other.acquire()
    try:
        with pytest.raises(RuntimeError, match="is running"):
            r.run(3, finish=False)
        assert not r.m.piston.busy() and not r.m.io.out["ARGON"] and not r.m.io.out["HEAT_EN"]
    finally:
        other.release()
    assert r.run(2, finish=False)["result"] == "complete"


def test_resume_after_the_pc_died_mid_build(tmp_path, capsys):
    """The PC lost power on layer 2 with no UPS: the state file still says 'running' and nobody holds the lock."""
    from ftctl.__main__ import main
    out = str(tmp_path)
    assert main(["simulate", "--layers", "5", "--program", "synthetic", "--out", out, "--name", "b3",
                 "--no-finish"]) == 0
    st = json.loads((tmp_path / "b3-state.json").read_text())
    st.update(status="running", layers=[2, 3, 4], next_layer=2, layers_done=2)
    (tmp_path / "b3-state.json").write_text(json.dumps(st))
    lock = RunLock(tmp_path / "b3.lock")                       # a supervisor still running: not taken up
    assert lock.acquire()
    try:
        assert main(["resume", "--out", out, "--name", "b3"]) == 0
        assert "is running" in capsys.readouterr().out
        assert not (tmp_path / "b3-r1-state.json").exists()
        st["status"] = "held"                                  # held by a live supervisor: the request file
        (tmp_path / "b3-state.json").write_text(json.dumps(st))
        assert main(["resume", "--out", out, "--name", "b3"]) == 0
        assert (tmp_path / "b3-request").read_text().strip() == "resume"
        (tmp_path / "b3-request").unlink()
    finally:
        lock.release()
    st["status"] = "running"                                   # the lock is gone with the PC
    (tmp_path / "b3-state.json").write_text(json.dumps(st))
    assert main(["resume", "--out", out, "--name", "b3"]) == 0
    assert "when its supervisor stopped" in capsys.readouterr().out
    st1 = json.loads((tmp_path / "b3-r1-state.json").read_text())
    assert st1["status"] == "done" and st1["layers_done"] == 3
