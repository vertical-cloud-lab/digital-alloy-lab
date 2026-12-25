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
    assert card.pong["proto"] == 2 and card.pong["limits_state"] == 0
    assert card.pong["limits_hash"] == card.limits.hash == xy2.default_limits().hash
    assert dev.cfg["host_timeout_ms"] == 300 and dev.cfg["parity_data_only"] == 1 and dev.cfg["status_mask"] == 0xD8
    assert abs(card.K - Config().scan.K() / 16) < 1e-9       # the RTC4's 16-bit field: same bits on either path
    hs = card.head_status()
    assert hs == dict(pos_x=True, pos_y=True, temp=True, power=True)
    dev.head_raw = xy2.head_frame(0x7D7D)                    # PowerOK (bit 7 of the status word, both copies) low
    assert card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=False)
    dev.head_raw = xy2.head_frame(0xFDFD, control=0)         # the control code isn't part of the check
    assert all(card.head_status().values())
    dev.head_raw = xy2.head_frame()
    for v1 in (struct.pack("<HBBBBBI", 250, 1, 1, 0, 0, 0, 0), struct.pack("<HBBBBBIB", 250, 1, 1, 0, 0, 0, 0, 0)):
        with pytest.raises(xy2.Nak) as e:                    # v1's CONFIG, with its gate-polarity field: refused
            card._req(xy2.CONFIG, v1)
        assert e.value.code == xy2.BAD_ARG
    assert "gate_active_high" not in dev.cfg                 # the polarity is the board's parts (FW-15)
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
    # 16-bit power (the board's DAC8551), laser delays in 0.5 us, scanner delays in 10 us ticks
    tm = program.timing()
    assert card.da(250.0) == round(cfg.laser.analog_V(250.0) / 10.0 * 65535) and card.da(0.0) == 0
    assert card.da(400.0) == 65535 and card.da(250.0) > card.da(150.0)
    (on, off), = [(a, b) for op, _f, a, b in recs if op == xy2.LASER_DELAYS]
    assert (on, off) == (round(tm["laser_on_delay"] / 0.5e-6), round(tm["laser_off_delay"] / 0.5e-6))
    (sd,) = [b for op, _f, a, b in recs if op == xy2.SCANNER_DELAYS]
    assert sd & 0xFFFF == round(tm["mark_delay"] / 10e-6) and sd >> 16 == round(tm["polygon_delay"] / 10e-6)
    powers = [a for op, _f, a, b in recs if op == xy2.POWER]
    assert powers[-1] == 0 and all(0 <= p <= card.limits.power_max for p in powers)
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
    assert dev.pos == card.park()                            # parked in the middle of the bed's box
    tr = card.trace()
    fr = dev.executed[-1]["result"]
    assert tr["marker"][0] == 1 and fr["walk"]["marker"][-1] == (fr["ticks"], 0)   # down as the list ends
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
    flipped = []

    def flip_a_bit(t, seq, p):                                # a bit flipped inside the controller's buffer, once:
        orig(t, seq, p)                                       # at every LIST_DATA, a list sent in an even number of
        if t == xy2.LIST_DATA and 1 in dev.building and not flipped:      # packets got its bit back
            dev.building[1]["data"][20] ^= 0x04
            flipped.append(1)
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
    assert dev.pos == card.park()                            # open() parks the beam where every list starts
    b = card.limits.beds[card.bed]
    with pytest.raises(xy2.Nak) as e:
        card.goto((0.0, cfg.scan.y_offset_mm))               # the lens axis: inside the field, outside the bed's box
    assert (e.value.code, e.value.rule) == (xy2.LIMIT, xy2.R_BOX)
    card._req(xy2.GOTO, struct.pack("<hh", b["x_max"], b["y_min"]))   # the box's corner: inside
    assert dev.pos == (b["x_max"], b["y_min"])
    with pytest.raises(xy2.Nak):
        card._req(xy2.GOTO, struct.pack("<hh", b["x_max"] + 1, b["y_min"]))   # one bit outside (FW-7)
    with pytest.raises(Xy2Error):
        card.goto((200.0, 0.0))                              # outside the 16-bit field: refused before it is sent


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


# ---------------------------------------------------------------------------------------------------- protocol v2
# Issue 550's firmware requirements (custom-control/firmware-requirements.md): each rule of PROTOCOL.md §3.2 refuses a
# list at LIST_END, naming the rule and the record, and the list stays invalid. The firmware's xy2_check_list is held
# to the same answers (xy2-100/firmware/test/).
def _base(lim, extra=(), speed_mm_s=800.0, K16=None):
    """A small valid list inside bed 0's box: speeds, delays, power, one run of two marks, END."""
    K16 = K16 or Config().scan.K() / 16
    b = lim.beds[0]
    cx, cy = (b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2
    R = xy2.rec
    v = xy2.q16(speed_mm_s * K16 * xy2.TICK)
    head = [R(xy2.JUMP_SPEED, xy2.q16(2000 * K16 * xy2.TICK)), R(xy2.MARK_SPEED, v),
            R(xy2.SCANNER_DELAYS, 5, 10 | (5 << 16)), R(xy2.LASER_DELAYS, 100, 200), R(xy2.POWER, 1000),
            R(xy2.JUMP_ABS, cx, cy), R(MARK_ABS, cx + 2000, cy), R(MARK_ABS, cx + 2000, cy + 2000)]
    return head + list(extra), (cx, cy)


def _blob(recs):
    return b"".join(recs) + xy2.rec(xy2.END)


@pytest.fixture()
def lim():
    return xy2.default_limits()


def test_check_list_passes_the_base_list(lim):
    recs, _ = _base(lim)
    assert xy2.check_list(_blob(recs), lim) is None


@pytest.mark.parametrize("case", [
    "op", "end_early", "no_end", "box", "no_speed", "speed_floor", "zero_mark", "short_mark", "run_slow", "power",
    "ramp_power", "on_delay", "off_delay", "poly_delay", "mark_delay", "gate_long", "neg_wait", "marker_bits"])
def test_check_list_refuses(lim, case):
    """FW-5, FW-6, FW-7, FW-14 and the record checks: refused at LIST_END with the rule and the record's index,
    never clamped. The cases are issue 550's bench tests where it names one."""
    K16 = Config().scan.K() / 16
    R = xy2.rec
    recs, (cx, cy) = _base(lim)
    b = lim.beds[0]
    n0 = len(recs)
    if case == "op":
        recs.append(R(99)); want = (xy2.R_OP, n0)
    elif case == "end_early":
        recs.insert(3, R(xy2.END)); want = (xy2.R_NO_END, 3)
    elif case == "no_end":
        blob = b"".join(recs)
        assert xy2.check_list(blob, lim) == (xy2.R_NO_END, n0 - 1)
        return
    elif case == "box":
        recs.append(R(xy2.JUMP_ABS, b["x_max"] + 1, cy)); want = (xy2.R_BOX, n0)        # one bit outside (FW-7)
    elif case == "no_speed":
        recs = [r for r in recs if xy2.REC.unpack(r)[0] != xy2.MARK_SPEED]; want = (xy2.R_NO_SPEED, 5)
    elif case == "speed_floor":
        recs[1] = R(xy2.MARK_SPEED, xy2.q16(1.0 * K16 * xy2.TICK)); want = (xy2.R_SPEED_FLOOR, 1)   # 1 mm/s
    elif case == "zero_mark":
        recs.append(R(MARK_ABS, cx + 2000, cy + 2000)); want = (xy2.R_MARK_SHORT, n0)   # zero length
    elif case == "short_mark":
        L = xy2.Limits.unpack(lim.pack())                    # a 20-bit floor on mark length
        L.mark_len_min = 20
        recs.append(R(MARK_ABS, cx + 2000, cy + 2019))       # 19 bits
        assert xy2.check_list(_blob(recs), L) == (xy2.R_MARK_SHORT, n0)
        return
    elif case == "run_slow":
        # a 20 um mark at 800 mm/s with the RTC-style delays (on 250 us, off 500 us): 270 us lit for 20 um
        recs[3] = R(xy2.LASER_DELAYS, 500, 1000)
        recs += [R(xy2.JUMP_ABS, cx, cy + 3000), R(MARK_ABS, cx + round(0.020 * K16), cy + 3000)]
        want = (xy2.R_RUN_SLOW, n0 + 1)
    elif case == "power":
        recs[4] = R(xy2.POWER, 65535); want = (xy2.R_POWER, 4)                       # 100 % against 300 W (FW-6)
    elif case == "ramp_power":
        recs.append(xy2.rec_ramp(cx, cy + 2000, 1000, lim.power_max + 1)); want = (xy2.R_POWER, n0)
    elif case == "on_delay":
        recs[3] = R(xy2.LASER_DELAYS, -2, 200); want = (xy2.R_ON_DELAY, 3)
    elif case == "off_delay":
        recs[3] = R(xy2.LASER_DELAYS, 0, 20000); want = (xy2.R_OFF_DELAY, 3)           # a 10 ms laser-off delay
    elif case == "poly_delay":
        recs[2] = R(xy2.SCANNER_DELAYS, 5, 10 | (10000 << 16)); want = (xy2.R_POLY_DELAY, 2)   # 100 ms
    elif case == "mark_delay":
        recs[2] = R(xy2.SCANNER_DELAYS, 5, (lim.mark_delay_max + 1) | (5 << 16)); want = (xy2.R_MARK_DELAY, 2)
    elif case == "gate_long":
        # a long run of marks, each fast enough, whose gate stays on past the bed's 100 ms
        pts = [(cx - 2000, cy), (cx + 2000, cy)] * 80
        recs += [R(MARK_ABS, *p) for p in pts]
        L2 = xy2.Limits.unpack(lim.pack())
        L2.speed_floor = 1
        blob = _blob(recs)
        rule = xy2.check_list(blob, L2)
        assert rule is not None and rule[0] == xy2.R_GATE_LONG and rule[1] == len(recs) - 1
        return
    elif case == "neg_wait":
        recs.append(R(xy2.WAIT, -1)); want = (xy2.R_ARG, n0)
    elif case == "marker_bits":
        recs.append(R(xy2.DIGITAL_OUT, 2)); want = (xy2.R_ARG, n0)
    blob = _blob(recs)
    assert xy2.check_list(blob, lim) == want
    # the fake controller refuses it the same way at LIST_END, and the list stays invalid
    dev = FakeXy2Device()
    seq = 0
    def req(t, p=b""):
        nonlocal seq
        seq += 1
        dev.write(make_packet(t, seq, p))
        rt, rs, rp = parse_packet(dev.read(4096)[:-1])
        return rt, rp
    n = len(blob) // 12
    assert req(xy2.LIST_BEGIN, struct.pack("<BI", 1, n))[0] == xy2.R_ACK
    assert req(xy2.LIST_DATA, struct.pack("<BI", 1, 0) + blob)[0] == xy2.R_ACK
    rt, rp = req(xy2.LIST_END, struct.pack("<BII", 1, n, zlib.crc32(blob)))
    assert rt == xy2.R_NAK and xy2.NAK_FMT.unpack(rp) == (xy2.LIMIT, *want)
    assert dev.lists[1] is None


def test_nothing_that_moves_the_beam_changes_while_armed(program):
    """FW-15: CONFIG, the correction table and the limits are refused while armed or busy."""
    card, dev, cfg = make(program)
    card.arm()
    with pytest.raises(xy2.Nak) as e:
        card.configure()
    assert e.value.code == xy2.ARMED
    for t, p in ((xy2.CORR_BEGIN, struct.pack("<HH", 65, 1024)), (xy2.CORR_DATA, struct.pack("<I", 0) + bytes(8)),
                 (xy2.CORR_END, struct.pack("<IB", 0, 1))):
        with pytest.raises(xy2.Nak) as e:
            card._req(t, p)
        assert e.value.code == xy2.ARMED
    dev.service = True                                       # even with the jumper fitted
    with pytest.raises(xy2.Nak) as e:
        card._req(xy2.LIMITS_WRITE, card.limits.pack())
    assert e.value.code == xy2.ARMED
    card.disarm()
    card.configure()                                         # disarmed and idle: accepted


def test_limits_block_needs_the_service_jumper(program):
    """FW-8 and FW-13: the host reads the limits and their hash; only the SERVICE jumper (disarmed) lets it write
    them, with the count of writes going up by one; a new board with no block refuses ARM."""
    card, dev, cfg = make(program)
    lim = card.read_limits()
    assert card.status()["limits_hash"] == lim.hash == card.ping()["limits_hash"]
    new = xy2.Limits.unpack(lim.pack())
    new.power_max = lim.power_max // 2
    with pytest.raises(xy2.Nak) as e:
        card.write_limits(new)                               # no jumper
    assert e.value.code == xy2.SERVICE
    dev.service = True
    card.load_layer(program.layer(0), cfg.laser)
    got = card.write_limits(new)
    assert got.power_max == lim.power_max // 2 and got.writes == lim.writes + 1
    assert card.ping()["limits_hash"] == got.hash != lim.hash
    assert dev.lists == {1: None, 2: None}                   # lists checked against the old block are dropped
    with pytest.raises(xy2.Nak) as e:                        # a stale count of writes (a replayed block)
        card._req(xy2.LIMITS_WRITE, new.pack())
    assert e.value.code == xy2.BAD_ARG
    bad = bytearray(got.pack())
    bad[12] ^= 1                                             # power_max changed, CRC not
    with pytest.raises(xy2.Nak) as e:
        card._req(xy2.LIMITS_WRITE, bytes(bad))
    assert e.value.code == xy2.BAD_ARG
    # a new board: no valid block in flash; it runs the built-in defaults, says so, and refuses ARM
    card2, dev2, _ = make(program, dev=FakeXy2Device(ticks_per_status=2000, flash=None))
    assert card2.pong["limits_state"] == 1 and not card2.status()["flags"] & xy2.FL_LIMITS_VALID
    with pytest.raises(xy2.Nak) as e:
        card2.arm()
    assert e.value.code == xy2.LIMITS


def test_head_status_floor_in_the_limits(program):
    """FW-9: status_mask_min in the limits block is ORed into CONFIG's mask, so a host mask of 0 can't turn the check
    off; a failing head refuses ARM and stops a running list."""
    card, dev, cfg = make(program, status_mask=0)
    dev.service = True
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.status_mask_min = 0x100                              # PowerOK (the low copy), set on the bench
    card.write_limits(new)
    dev.service = False
    card.configure()                                         # status_mask 0 from the host
    assert dev.cfg["status_mask"] == 0
    low = xy2.head_frame(0x7D7D)                             # PowerOK low in both copies: a live head with a fault
    dev.head_raw = low
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HEAD
    dev.head_raw = xy2.head_frame()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    dev.set_inputs(head_raw=low)
    assert card.status()["fault"] == xy2.F_HEAD_STATUS


@pytest.mark.parametrize("drop, bits", [(dict(o2_ok=False), xy2.PD_O2), (dict(valve_open=False), xy2.PD_VALVE),
                                        (dict(host_ok=False), xy2.PD_HOST), (dict(), xy2.PD_LATCH)])
def test_gate_permit_drop(program, drop, bits):
    """The board's gate permit (spec.md §3a): GP0 is the latch, which the RP2350 can only read. When it opens while a
    list runs, the firmware stops the list and latches PERMIT with what was missing; ARM, EXECUTE and RESET_FAULT are
    refused while it stays open."""
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    assert card.busy()
    dev.set_inputs(permit=False, **drop)
    st = card.status()
    assert st["fault"] == xy2.F_PERMIT and not st["flags"] & FL_BUSY and st["permit_drop"] == bits
    assert not st["flags"] & xy2.FL_PERMIT and not st["flags"] & xy2.FL_GATE_EN
    rep = card.report()
    assert rep["end"] == 3 and rep["fault"] == xy2.F_PERMIT and rep["permit_drop"] == bits
    with pytest.raises(xy2.Nak) as e:
        card.reset_fault()
    assert e.value.code == xy2.PERMIT
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code in (xy2.PERMIT, xy2.INTERLOCK, xy2.FAULT)
    dev.set_inputs(permit=True, o2_ok=True, valve_open=True, host_ok=True)    # a person pressed RESET on the board
    card.reset_fault()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    assert card.busy()


def test_hardware_chain_down(program):
    """GP14 (SYNC_OK AND HB_OK) or GP12 (the laser side's power) low: ARM refused (HW); while running, fault HW."""
    card, dev, cfg = make(program)
    dev.hw_arm = False
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HW
    dev.hw_arm = True
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    dev.set_inputs(laser_pg=False)
    assert card.status()["fault"] == xy2.F_HW


def test_mark_ramp_one_record_a_vector(program):
    """MARK_RAMP: a mark whose power goes from p0 to p1 along it, a step each frame, in one record; it stays at p1."""
    lim = xy2.default_limits()
    recs, (cx, cy) = _base(lim)
    recs.append(xy2.rec_ramp(cx, cy + 3000 + 2000, 2000, 8000))       # 3000 bits at 800 mm/s
    blob = _blob(recs)
    assert xy2.check_list(blob, lim) is None
    fr = xy2.render(blob)
    w = fr["walk"]
    t0, n, *_ = [s for s in w["segs"] if s[4] == "mark"][-1]
    p = fr["power"][t0:t0 + n]
    assert p[0] == 2000 + xy2.rhu_div(6000, n) and p[-1] == 8000 and np.all(np.diff(p) >= 0)
    assert fr["power"][t0 - 1] == 1000 and np.all(fr["power"][t0 + n:] == 8000)
    # the ScanCard writes one per ramped vector
    card, dev, cfg = make(program)
    lay = program.layer(0)
    blob2, info = card.build_records(lay, ramps={0: (100.0, 200.0), 1: (200.0, 100.0)})
    ops = [r[0] for r in iter_records(blob2)]
    assert ops.count(xy2.MARK_RAMP) == 2 and info["n_mark_list"] == len(lay)


def test_report_says_what_ran(program):
    """FW-12: REPORT after a list: frames, gate frames and cells, the longest gate-on stretch, the highest power code,
    the list's CRC and the limits hash it ran under, all matching the plan."""
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    run_to_end(card)
    rep = card.report()
    fr = xy2.render(card.last_records, start=card.park())
    want = xy2.report_of(fr, fr["ticks"])
    assert rep["end"] == 1 and rep["fault"] == 0 and rep["list"] == card.list_no
    assert rep["list_crc"] == zlib.crc32(card.last_records) and rep["limits_hash"] == card.limits.hash
    assert rep["records"] == len(card.last_records) // 12
    for k in ("ticks", "gate_frames", "gate_cells", "gate_longest", "power_max"):
        assert rep[k] == want[k], k
    assert rep["ticks"] == card.last_run["ticks"]
    assert rep["gate_cells"] * 0.5e-6 == pytest.approx(card.last_run["t_laser_on"], abs=1e-9)


def test_firmware_built_in_limits_are_the_drivers():
    """xy2-100/firmware/pico/limits_default.h (gen_limits_default.py) is default_limits() byte for byte: the limits
    the firmware runs on with no valid block in flash (it refuses ARM until one is written)."""
    import pathlib
    import re

    h = pathlib.Path(__file__).resolve().parents[1] / "xy2-100" / "firmware" / "pico" / "limits_default.h"
    body = h.read_text().split("{", 1)[1]
    assert bytes(int(b, 16) for b in re.findall(r"0x([0-9a-f]{2})", body)) == xy2.default_limits().pack()


def test_build_file_records_the_controller(rig):
    """FW-13: connect() puts the controller's firmware version, build id and limits hash in the build file."""
    import json

    r = rig()
    dev = FakeXy2Device(ticks_per_status=2000)
    r.m.scan = Xy2Scan(r.cfg, r.prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    r.sup.connect()
    rec = json.loads(r.log.attrs["scan_controller"])
    assert rec["controller"] == "xy2-100" and rec["proto"] == xy2.PROTO
    assert rec["fw_version"] == r.m.scan.pong["fw_version"] and rec["build_id"] == r.m.scan.pong["build_id"]
    assert rec["limits_hash"] == r.m.scan.limits.hash == r.m.scan.pong["limits_hash"]
    assert rec["limits"]["beds"][rec["bed"]]["name"] == "d40"
