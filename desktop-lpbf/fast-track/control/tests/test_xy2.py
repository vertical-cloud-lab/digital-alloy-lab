"""The Pico 2 XY2-100 controller's driver (ftctl.hw.xy2), against its fake device (issue 549; xy2-100/PROTOCOL.md)."""
import struct
import threading
import time
import zlib

import numpy as np
import pytest

from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.xy2 import (FL_ARMED, FL_BUSY, FL_FAULT, MARK_ABS, MOVE_ABS, CorrectionTable, FakeXy2Device, Xy2Error,
                          Xy2Scan, cobs_decode, cobs_encode, iter_records, make_packet, parse_packet, run_records,
                          xy2_frame, xy2_unframe, xy2_word)
from ftctl.hw.rtc4 import FakeRtc4Dll, Rtc4Scan
from ftctl.scanprog import layer_time


class ManualClock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def make(program, dev=None, **kw):
    cfg = Config()
    dev = dev or FakeXy2Device(ticks_per_status=2000)
    kw.setdefault("heartbeat_hz", 0)
    kw.setdefault("reply_timeout_s", 0.02)
    card = Xy2Scan(cfg, program.timing(), link=dev, **kw)
    card.open()
    return card, dev, cfg


def run_to_end(card, limit=100000):
    for _ in range(limit):
        if not card.busy():
            return
    raise AssertionError("list never ended")


# ---------------------------------------------------------------------------------------------------- the wire
def test_xy2_frames_offset_binary_and_parity():
    assert xy2_word(0) == 0x8000 and xy2_word(-32768) == 0 and xy2_word(32767) == 0xFFFF
    assert xy2_word(-1, offset_binary=False) == 0xFFFF
    f = xy2_frame(0x8000)
    assert f[:3] == [0, 0, 1] and f[3] == 1 and sum(f[4:19]) == 0
    assert sum(f) % 2 == 0 and f[19] == 0                    # header 1 + D15 1: even already
    g = xy2_frame(0x8000, parity_data_only=True)
    assert g[19] == 1                                        # the other convention flips it (xy2-100/README.md)
    for w in (0, 1, 0x1234, 0x8000, 0xFFFF, 0xAAAA):
        for pd in (False, True):
            assert xy2_unframe(xy2_frame(w, pd), pd) == w
    with pytest.raises(ValueError):
        bad = xy2_frame(0x1234)
        bad[10] ^= 1
        xy2_unframe(bad)


@pytest.mark.parametrize("data", [b"", b"\x00", b"\x00\x00", b"\x01\x02\x00\x03", bytes(range(256)) * 3,
                                  b"\x11" * 254, b"\x11" * 255, b"\x11" * 253 + b"\x00"])
def test_cobs_roundtrip(data):
    enc = cobs_encode(data)
    assert 0 not in enc
    assert cobs_decode(enc) == data


def test_packet_crc_and_length_checks():
    pk = make_packet(xy2.STATUS, 7, b"\x01\x02")
    assert pk.endswith(b"\x00") and pk.count(0) == 1
    assert parse_packet(pk[:-1]) == (xy2.STATUS, 7, b"\x01\x02")
    body = bytearray(cobs_decode(pk[:-1]))
    body[5] ^= 0xFF                                          # a flipped payload bit
    with pytest.raises(ValueError):
        parse_packet(cobs_encode(bytes(body)))
    with pytest.raises(Xy2Error):
        make_packet(xy2.LIST_DATA, 1, bytes(1025))


# ---------------------------------------------------------------------------------------------------- the ScanCard
def test_open_ping_and_config(program):
    card, dev, _ = make(program, host_timeout_ms=300, parity_data_only=True, status_mask=0xD8)
    assert card.pong["proto"] == 1
    assert dev.cfg["host_timeout_ms"] == 300 and dev.cfg["parity_data_only"] == 1 and dev.cfg["status_mask"] == 0xD8
    assert abs(card.K - Config().scan.K() / 16) < 1e-9       # the RTC4's 16-bit field: same bits on either path
    hs = card.head_status()
    assert hs == dict(pos_x=True, pos_y=True, temp=True, power=True)
    dev.head_raw = 0x58                                      # PowerOK (bit 7) low
    assert not card.head_status()["power"]
    with pytest.raises(xy2.Nak):                             # the gate's polarity is not the firmware's to flip
        card._req(xy2.CONFIG, xy2.CONFIG_FMT.pack(250, 1, 0, 0, 0, 0, 0, 0))
    for stuck in (0xFFFFF, 0):                               # head unplugged or unpowered: a stuck STATUS line
        dev.head_raw = stuck
        assert not any(card.head_status().values())
        assert not card.status()["flags"] & xy2.FL_HEAD_OK


def test_layer_list_matches_rtc4_units(program):
    card, dev, cfg = make(program)
    lay = program.layer(0)
    lt = card.load_layer(lay, cfg.laser)
    recs = list(iter_records(dev.lists[card.list_no]))
    assert dev.lists[card.list_no] == card.last_records      # CRC-checked copy on the device
    ops = [r[0] for r in recs]
    assert recs[0] == (xy2.DIGITAL_OUT, 0, 1, 0) and recs[-2] == (xy2.DIGITAL_OUT, 0, 0, 0) and ops[-1] == xy2.END
    assert ops.count(MARK_ABS) == len(lay) == lt["n_mark_list"]
    # the same coordinates as the RTC4's list for this layer
    d4 = FakeRtc4Dll()
    c4 = Rtc4Scan(cfg, program.timing(), dll=d4)
    c4.open()
    d4.calls.clear()
    c4.load_layer(lay, cfg.laser)
    marks4 = [a for n, a in d4.calls if n == "mark_abs"]
    marks = [(a, b) for op, _f, a, b in recs if op == MARK_ABS]
    assert marks == marks4
    # 12-bit power (0.1 W steps at 400 W), laser delays in 0.5 us, scanner delays in 10 us ticks
    tm = program.timing()
    assert card.da(250.0) == 2559 and card.da(150.0) == 1536 and card.da(0.0) == 0
    (on, off), = [(a, b) for op, _f, a, b in recs if op == xy2.LASER_DELAYS]
    assert (on, off) == (round(tm["laser_on_delay"] / 0.5e-6), round(tm["laser_off_delay"] / 0.5e-6))
    (sd,) = [b for op, _f, a, b in recs if op == xy2.SCANNER_DELAYS]
    assert sd & 0xFFFF == round(tm["mark_delay"] / 10e-6) and sd >> 16 == round(tm["polygon_delay"] / 10e-6)
    powers = [a for op, _f, a, b in recs if op == xy2.POWER]
    assert powers[-1] == 0 and all(0 <= p <= 4095 for p in powers)
    assert all(abs(a) <= 32767 and abs(b) <= 32767 for op, _f, a, b in recs if op in (xy2.JUMP_ABS, MARK_ABS))


def test_list_time_matches_layer_time(program):
    """The controller's list rules are the RTC4's, so scanprog.layer_time predicts the controller's time."""
    card, dev, cfg = make(program)
    lay = program.layer(0)
    lt = layer_time(lay, program.timing())
    card.load_layer(lay, cfg.laser)
    r = card.last_run
    t_model = lt["t_list"] - program.timing()["list_overhead"]
    # rounding to whole bits and ticks: at most a tick or two a move, and the end jump's target differs slightly
    tol = 2 * (r["n_mark"] + r["n_jump"]) * xy2.TICK + 2e-3
    assert abs(r["t_list"] - t_model) < tol
    assert abs(r["t_laser_on"] - lt["t_laser_on"]) < 2 * r["n_mark"] * xy2.TICK + 1e-4


def test_execute_runs_and_reports_time(program):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    st = card.st
    assert dev.armed and dev.run is not None
    assert card.busy()
    run_to_end(card)
    assert card.list_time() == pytest.approx(card.last_run["t_list"])
    assert dev.pos == (0, 0)                                 # parked at the field center, as the RTC4 list
    tr = card.trace()
    assert tr["marker"][0] == 1 and dev.executed[-1]["result"]["marker"][-1][1] == 0   # down as the list ends
    assert tr["gate"].any() and not tr["gate"][-1]
    on_s = tr["gate"].sum() * xy2.TICK
    assert on_s == pytest.approx(card.last_run["t_laser_on"], abs=len(card.last_run["gates_us"]) * xy2.TICK)
    assert st is not None


def test_double_buffer_loads_while_running(program):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    first = card.list_no
    card.start()
    assert card.busy()
    card.load_layer(program.layer(1), cfg.laser)             # into the other list while the first runs
    assert card.list_no != first and dev.lists[card.list_no] is not None
    run_to_end(card)
    card.start()
    assert dev.executed[-1]["list"] == card.list_no


def test_damaged_packets_are_resent(program):
    card, dev, cfg = make(program)
    dev.corrupt_next = 3
    card.load_layer(program.layer(0), cfg.laser)
    assert dev.rx_errors == 3 and card.retried == 3
    assert dev.lists[card.list_no] == card.last_records


def test_lost_replies_resend_safely(program):
    card, dev, cfg = make(program)
    blob, _ = card.build_records(program.layer(0))
    n = len(blob) // 12
    # lose the ACK of LIST_END: the resend finds the list valid and is ACKed
    card.seq_before = card.seq
    dev.drop_replies = 0
    orig = dev._handle

    def lose_list_end(t, seq, p):
        if t == xy2.LIST_END and not getattr(dev, "_lost", False):
            dev._lost = True
            dev.drop_replies = 1
        orig(t, seq, p)
    dev._handle = lose_list_end
    card.upload(1, blob)
    assert dev.lists[1] == blob and card.retried == 1
    card.list_no = 1
    # lose the ACK of EXECUTE: the resend gets BUSY, and STATUS shows our list running
    dev._handle = orig
    orig2 = dev._handle

    def lose_execute(t, seq, p):
        if t == xy2.EXECUTE and not getattr(dev, "_lost2", False):
            dev._lost2 = True
            dev.drop_replies = 1
        orig2(t, seq, p)
    dev._handle = lose_execute
    card.start()
    assert card.busy() and len(dev.executed) == 1 and n > 0


def test_list_crc_mismatch_refused(program):
    card, dev, cfg = make(program)
    blob, _ = card.build_records(program.layer(0))
    orig = dev._handle

    def flip_a_bit(t, seq, p):                                # a bit flipped inside the controller's buffer
        orig(t, seq, p)
        if t == xy2.LIST_DATA and 1 in dev.building:
            dev.building[1]["data"][20] ^= 0x04
    dev._handle = flip_a_bit
    with pytest.raises(xy2.Nak) as e:
        card.upload(1, blob)
    assert e.value.code == xy2.LIST_CRC and dev.lists[1] is None
    dev._handle = orig
    card.list_no = 1
    with pytest.raises(xy2.Nak) as e:
        card.start()
    assert e.value.code == xy2.LIST_INVALID


def test_host_watchdog_drops_the_gate(program):
    clk = ManualClock()
    dev = FakeXy2Device(clock=clk)
    card, dev, cfg = make(program, dev=dev, host_timeout_ms=250)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    clk.t += 0.10
    assert card.busy()                                       # a packet every 100 ms keeps it alive
    clk.t += 0.30                                            # then 300 ms of silence (the Pi hung)
    st = card.status()
    assert not st["flags"] & FL_BUSY and not st["flags"] & FL_ARMED
    assert st["fault"] == xy2.F_HOST_TIMEOUT and st["flags"] & FL_FAULT
    assert st["ticks"] == round((0.10 + 0.25) / xy2.TICK)    # stopped at the timeout, not when the host came back
    assert dev.lists == {1: None, 2: None}
    with pytest.raises(Xy2Error):
        card.start()                                         # a latched fault needs reset_fault() and a fresh list
    card.reset_fault()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    assert card.busy()


def test_armed_and_idle_also_times_out(program):
    clk = ManualClock()
    card, dev, cfg = make(program, dev=FakeXy2Device(clock=clk), host_timeout_ms=100)
    card.arm()
    clk.t += 0.2
    assert card.status()["fault"] == xy2.F_HOST_TIMEOUT


def test_heartbeat_thread_keeps_it_armed(program):
    dev = FakeXy2Device()                                    # real time
    card, dev, cfg = make(program, dev=dev, heartbeat_hz=50.0, host_timeout_ms=100, reply_timeout_s=0.05)
    card.arm()
    time.sleep(0.4)
    st = card.status()
    assert st["fault"] == 0 and st["flags"] & FL_ARMED
    card._stop_heartbeat()
    time.sleep(0.2)
    assert card.status()["fault"] == xy2.F_HOST_TIMEOUT
    card.close()


def test_safety_ok_low(program):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    dev.safety_ok = False
    with pytest.raises(xy2.Nak) as e:
        card.start()                                         # ARM refused while the G9SE's X1 is low
    assert e.value.code == xy2.INTERLOCK
    dev.safety_ok = True
    card.start()
    assert card.busy()
    dev.set_safety(False)                                    # a door opened mid-layer
    st = card.status()
    assert st["fault"] == xy2.F_INTERLOCK and not st["flags"] & FL_BUSY
    with pytest.raises(xy2.Nak):
        card.reset_fault()                                   # not while it is still low
    dev.safety_ok = True
    card.reset_fault()
    assert card.status()["fault"] == 0


def test_stop_invalidates_lists(program):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    card.stop()
    st = card.status()
    assert not st["flags"] & FL_BUSY and st["fault"] == xy2.F_STOPPED
    assert dev.lists == {1: None, 2: None}


def test_too_long_a_list_is_refused(program):
    card, dev, cfg = make(program, dev=FakeXy2Device(ticks_per_status=1000, max_records=20))
    with pytest.raises(xy2.Nak) as e:
        card.load_layer(program.layer(0), cfg.laser)
    assert e.value.code == xy2.TOO_LONG


# ---------------------------------------------------------------------------------------------------- sky-writing
def test_skywriting_brackets_each_run(program):
    tm = program.timing()
    card, dev, cfg = make(program, skywriting=dict(run_in_s=200e-6, run_out_s=200e-6, timelag_s=150e-6))
    lay = program.layer(0)
    card.load_layer(lay, cfg.laser)
    recs = list(iter_records(dev.lists[card.list_no]))
    ops = [r[0] for r in recs]
    n_runs = sum(1 for i, op in enumerate(ops) if op == MARK_ABS and ops[i - 1] != MARK_ABS)
    assert ops.count(MOVE_ABS) == 2 * n_runs
    for i, op in enumerate(ops):                             # every run: MOVE_ABS, MARK_ABS..., MOVE_ABS
        if op == MARK_ABS and ops[i - 1] != MARK_ABS:
            assert ops[i - 1] == MOVE_ABS
        if op == MARK_ABS and ops[i + 1] != MARK_ABS:
            assert ops[i + 1] == MOVE_ABS
    (sd,) = [b for op, _f, a, b in recs if op == xy2.SCANNER_DELAYS]
    assert sd & 0xFFFF == 0                                  # no mark delay: the run-out replaces it
    (on, off), = [(a, b) for op, _f, a, b in recs if op == xy2.LASER_DELAYS]
    assert on == off == 300                                  # 150 us in 0.5 us
    # the run-in is long enough to be at speed: v * 200 us
    v = lay.speed_mm_s[0]
    i0 = ops.index(MOVE_ABS)
    j = max(k for k in range(i0) if ops[k] == xy2.JUMP_ABS)
    d = np.hypot(recs[i0][2] - recs[j][2], recs[i0][3] - recs[j][3]) / card.K
    assert d == pytest.approx(v * 200e-6, abs=2 / card.K)
    assert tm["mark_delay"] > 0


# ---------------------------------------------------------------------------------------------------- correction
def test_correction_table_upload_and_bilinear(program):
    n, step = 65, 1024
    g = -32768 + step * np.arange(n)
    X, Y = np.meshgrid(g, g)                                 # [j, i]: rows along Y
    dx = np.rint(0.002 * X).astype(int)                      # a 0.2 % scale error in X
    dy = np.rint(-0.001 * Y + 0.0005 * X).astype(int)
    tab = CorrectionTable(dx, dy, step)
    card, dev, cfg = make(program, correction=tab)
    assert dev.corr_enabled and np.array_equal(dev.corr.dx, tab.dx) and np.array_equal(dev.corr.dy, tab.dy)
    assert card.status()["flags"] & xy2.FL_CORR
    xc, yc = tab.apply(10000, -5000)
    assert xc == round(10000 + 0.002 * 10000) and yc == round(-5000 + 0.001 * 5000 + 0.0005 * 10000)
    # bilinear between grid points: a long line stays straight after a linear correction
    xs = np.linspace(-20000, 20000, 401)
    xc, yc = tab.apply(xs, np.full_like(xs, 3000.0))
    fit = np.polyfit(xs, yc, 1)
    assert np.max(np.abs(np.polyval(fit, xs) - yc)) <= 1.0
    # a damaged table is refused
    blob = tab.blob()
    card._req(xy2.CORR_BEGIN, struct.pack("<HH", n, step))
    card._req(xy2.CORR_DATA, struct.pack("<I", 0) + blob[:1020])
    with pytest.raises(xy2.Nak) as e:
        card._req(xy2.CORR_END, struct.pack("<IB", zlib.crc32(blob) ^ 1, 1))
    assert e.value.code == xy2.CORR_CRC


def test_run_records_rules():
    """PROTOCOL.md §3 on a hand-made list: moves take ceil(L / v) ticks, delays are whole ticks, the gate edges sit
    at the laser delays from the run's start and end."""
    R = xy2.rec
    q = lambda v: int(v * 65536)                             # noqa: E731
    blob = b"".join([
        R(xy2.JUMP_SPEED, q(100)), R(xy2.MARK_SPEED, q(10)),
        R(xy2.SCANNER_DELAYS, 3, 5 | (2 << 16)), R(xy2.LASER_DELAYS, 20, 40),   # on 10 us, off 20 us
        R(xy2.JUMP_ABS, 1000, 0),                            # 10 ticks + 3
        R(MARK_ABS, 1100, 0), R(MARK_ABS, 1100, 55),         # 10 ticks, polygon 2, 6 ticks (5.5 -> 6), mark delay 5
        R(xy2.WAIT, 7), R(xy2.END)])
    r = run_records(blob)
    assert r["ticks"] == 10 + 3 + 10 + 2 + 6 + 5 + 7
    (on, off), = r["gates_us"]
    assert on == 13 * 10 + 10 and off == (13 + 10 + 2 + 6) * 10 + 20
    assert r["end"] == (1100, 55) and r["n_mark"] == 2 and r["n_jump"] == 1
    tr = run_records(blob, want_trace=True)["trace"]
    assert tr["x_bits"][9] == 1000 and tr["x_bits"][22] == 1100 and tr["y_bits"][30] == 55
    assert tr["gate"].sum() == 19                            # 140 to 330 us: 190 us of gate, frame by frame


def test_goto_and_field_limits(program):
    card, dev, cfg = make(program)
    card.goto((0.0, cfg.scan.y_offset_mm))                   # the lens axis
    assert dev.pos == (0, 0)
    with pytest.raises(Xy2Error):
        card.goto((200.0, 0.0))                              # outside the 16-bit field


def test_supervisor_api_shape(program):
    """Every ScanCard method the supervisor calls exists and answers like the RTC4's."""
    card, dev, cfg = make(program)
    lt = card.load_layer(program.layer(0), cfg.laser)
    assert {"t_list", "t_laser_on", "energy_J", "n_mark_list", "n_records"} <= set(lt)
    card.start()
    run_to_end(card)
    assert card.last_error() == 0 and set(card.head_status()) == {"pos_x", "pos_y", "temp", "power"}
    card.close()
    assert not dev.armed
