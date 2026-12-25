"""The firmware's C core (xy2-100/firmware/core/xy2_core.c), built for the host and held to the Python reference
(ftctl/hw/xy2.py) rule by rule and frame by frame (issue 549, protocol v2).

These run the C code that will run on the RP2350, through ctypes (xy2-100/firmware/test/xy2core.py). They don't run
the PIO, USB, flash or the two cores at once: those are the Pico platform's, and the bench's (PROTOCOL.md §6).
"""
import pathlib
import random
import struct
import sys
import zlib

import numpy as np
import pytest

from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.xy2 import Xy2Scan

FW = pathlib.Path(__file__).resolve().parents[1] / "xy2-100" / "firmware" / "test"
sys.path.insert(0, str(FW))
import xy2core  # noqa: E402

pytestmark = pytest.mark.skipif(not xy2core.available(), reason="no C compiler")


@pytest.fixture(scope="module")
def L():
    return xy2core.lib()


def blobs(program, layers, **kw):
    cfg = Config()
    card = Xy2Scan(cfg, program.timing(), link=None, **kw)
    card.limits = xy2.default_limits(cfg)
    for i in layers:
        yield i, card.build_records(program.layer(i))[0], card


# ---------------------------------------------------------------------------------------------------- pieces
def test_crc_cobs_and_frames(L):
    rng = random.Random(1)
    out = (xy2core.C.c_uint8 * 4096)()
    for n in [0, 1, 2, 253, 254, 255, 256, 508, 1033] + [rng.randrange(1100) for _ in range(200)]:
        data = bytes(rng.choice([0, 0, rng.randrange(256)]) for _ in range(n))
        assert L.xy2_crc32(data, n) == zlib.crc32(data)
        m = L.xy2_cobs_encode(data, n, out)
        enc = bytes(out[:m])
        assert enc == xy2.cobs_encode(data)
        m2 = L.xy2_cobs_decode(enc, len(enc), out, 4096)
        assert bytes(out[:m2]) == data
    assert L.xy2_cobs_decode(b"\x05\x01", 2, out, 4096) == -1          # a block past the frame's end
    for w in (0, 1, 0x1234, 0x8000, 0xFFFF):
        for pd in (False, True):
            bits = L.xy2_frame_bits(w, pd)
            assert [(bits >> (19 - i)) & 1 for i in range(20)] == xy2.xy2_frame(w, pd)


def test_move_ticks_match(L):
    rng = random.Random(2)
    vec = [(rng.randrange(1, 2 * 65535 ** 2), rng.randrange(1, 4_000_000)) for _ in range(20000)]
    vec += [(k * k, v * 65536) for k in range(1, 200) for v in (1, 2, 3, 5, 7)]      # exact quotients: the 1e-9
    for L2, v in vec:
        assert L.xy2_move_ticks(L2, v) == xy2.move_ticks(L2, v), (L2, v)


def test_limits_decode_matches(L):
    lim = xy2.default_limits()
    raw = lim.pack()
    assert L.t_limits_ok(raw)
    rng = random.Random(3)
    for _ in range(3000):
        b = bytearray(raw)
        i = rng.randrange(124)
        b[i] = rng.randrange(256)
        b[124:128] = struct.pack("<I", zlib.crc32(bytes(b[:124])))       # well framed, maybe out of range
        try:
            xy2.Limits.unpack(bytes(b))
            py = True
        except ValueError:
            py = False
        assert bool(L.t_limits_ok(bytes(b))) == py, i
    bad = bytearray(raw)
    bad[12] ^= 1
    assert not L.t_limits_ok(bytes(bad))                                 # CRC


# ---------------------------------------------------------------------------------------------------- LIST_END
def test_check_list_matches_on_the_program(program):
    """Every layer of the committed program, with and without sky-writing: the same answer, rule and record. (The
    program as committed fails RUN_SLOW on many layers: issue 550's finding, now enforced.)"""
    lim = xy2.default_limits()
    n = min(program.n_layers, 500)
    seen = {}
    for sky in (None, dict(run_in_s=200e-6, run_out_s=200e-6, timelag_s=250e-6)):
        for i, blob, _ in blobs(program, range(n), skywriting=sky):
            want = xy2.check_list(blob, lim)
            assert xy2core.check_list(blob, lim) == want, (i, sky)
            seen[want and xy2.RULE_NAMES[want[0]]] = seen.get(want and xy2.RULE_NAMES[want[0]], 0) + 1
    assert None in seen


def _mutate(rng, recs, lim):
    """One random change to a list: an op, a value, a record added, dropped or moved, or a field pushed to a
    limit's edge."""
    recs = list(recs)
    k = rng.randrange(len(recs))
    op, fl, a, b = recs[k]
    edge = [lim.power_max, lim.power_max + 1, lim.speed_floor - 1, lim.speed_floor, lim.on_delay_min - 1,
            lim.on_delay_max, lim.on_delay_max + 1, lim.off_minus_on_max + 1, -1, 0, 1, 2 ** 31 - 1, -2 ** 31,
            lim.beds[0]["x_max"] + 1, lim.beds[0]["y_min"] - 1, (lim.poly_delay_max + 1) << 16,
            lim.mark_delay_max + 1, 70000]
    r = rng.random()
    if r < 0.15:
        recs[k] = (rng.choice([0, 14, 99] + list(range(1, 14))), fl, a, b)
    elif r < 0.45:
        recs[k] = (op, fl, rng.choice(edge + [a + rng.randrange(-3000, 3000)]), b)
    elif r < 0.65:
        recs[k] = (op, fl, a, rng.choice(edge + [b + rng.randrange(-3000, 3000)]))
    elif r < 0.75:
        recs.insert(k, recs[rng.randrange(len(recs))])
    elif r < 0.85 and len(recs) > 2:
        del recs[k]
    elif r < 0.92:
        recs.insert(k, (xy2.NOP, 0, 0, 0))
        if rng.random() < 0.3:
            recs[k:k] = [(xy2.NOP, 0, 0, 0)] * xy2.STALL_MAX
    else:
        x, y = (a, b) if op in (xy2.JUMP_ABS, xy2.MARK_ABS, xy2.MOVE_ABS) else (0, 15000)
        recs.insert(k, (xy2.MARK_RAMP, 0, xy2._s32((x & 0xFFFF) | ((y & 0xFFFF) << 16)),
                        xy2._s32(rng.randrange(lim.power_max + 50) | (rng.randrange(lim.power_max + 50) << 16))))
    return recs


def test_check_list_matches_under_fuzz(program):
    lim = xy2.default_limits()
    rng = random.Random(4)
    base = [list(xy2.iter_records(blob)) for _, blob, _ in blobs(program, [0, 1, 3, 7, 19])]
    rules = set()
    for trial in range(2500):
        recs = rng.choice(base)
        for _ in range(rng.choice([1, 1, 2, 3])):
            recs = _mutate(rng, recs, lim)
        blob = b"".join(xy2.REC.pack(op, fl & 0xFF, 0, xy2._s32(a), xy2._s32(b)) for op, fl, a, b in recs)
        want = xy2.check_list(blob, lim)
        assert xy2core.check_list(blob, lim) == want, trial
        rules.add(want[0] if want else 0)
    # the fuzz reached most rules (the rest have their own cases in test_xy2.py)
    assert {0, xy2.R_OP, xy2.R_NO_END, xy2.R_BOX, xy2.R_POWER, xy2.R_STALL, xy2.R_ARG} <= rules


@pytest.mark.parametrize("case", ["op", "end_early", "box", "no_speed", "speed_floor", "zero_mark", "run_slow",
                                  "power", "ramp_power", "on_delay", "off_delay", "poly_delay", "mark_delay",
                                  "neg_wait", "marker_bits"])
def test_check_list_cases(case):
    """test_xy2.py's hand-made refusals, on the C core."""
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import test_xy2 as T
    lim = xy2.default_limits()
    seen = {}

    class Grab(Exception):
        pass

    def fake_check(blob, l, bed=0):
        seen["blob"] = blob
        raise Grab()
    real = xy2.check_list
    T.xy2.check_list = fake_check
    try:
        with pytest.raises(Grab):
            T.test_check_list_refuses(lim, case)
    finally:
        T.xy2.check_list = real
    blob = seen["blob"]
    assert xy2core.check_list(blob, lim) == xy2.check_list(blob, lim) is not None


# ---------------------------------------------------------------------------------------------------- frames
def _run_on_core(blob, lim=None, start=(0, 11058), corr=None, cfg=None):
    """Load a list into the core over packets, ARM, EXECUTE, run it to its end; the list frames it sent."""
    lim = lim or xy2.default_limits()
    dev = xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack())
    seq = [0]

    def req(t, p=b""):
        seq[0] += 1
        dev.write(xy2.make_packet(t, seq[0], p))
        rt, _, rp = xy2.parse_packet(dev.read(4096)[:-1])
        if rt == xy2.R_NAK:
            raise xy2.Nak(*xy2.NAK_FMT.unpack(rp)[:1], where=f"0x{t:02x}", rule=xy2.NAK_FMT.unpack(rp)[1],
                          index=xy2.NAK_FMT.unpack(rp)[2])
        return rp
    if cfg:
        req(xy2.CONFIG, cfg)
    if corr is not None:
        req(xy2.CORR_BEGIN, struct.pack("<HH", corr.n, corr.step))
        cb = corr.blob()
        for first in range(0, corr.n * corr.n, 255):
            req(xy2.CORR_DATA, struct.pack("<I", first) + cb[4 * first:4 * min(first + 255, corr.n ** 2)])
        req(xy2.CORR_END, struct.pack("<IB", zlib.crc32(cb), 1))
    req(xy2.GOTO, struct.pack("<hh", *start))
    n = len(blob) // 12
    req(xy2.LIST_BEGIN, struct.pack("<BI", 1, n))
    for first in range(0, n, 84):
        req(xy2.LIST_DATA, struct.pack("<BI", 1, first) + blob[12 * first:12 * min(first + 84, n)])
    req(xy2.LIST_END, struct.pack("<BII", 1, n, zlib.crc32(blob)))
    req(xy2.ARM)
    req(xy2.EXECUTE, b"\x01")
    for _ in range(10000):
        st = req(xy2.STATUS)
        if not xy2.STATUS_FMT.unpack_from(st)[0] & xy2.FL_BUSY:
            break
    rep = dict(zip(("list", "list_crc", "bed", "end", "fault", "ticks", "gate_frames", "gate_cells", "gate_longest",
                    "power_max", "underruns", "permit_drop", "records", "limits_hash"),
                   xy2.REPORT_FMT.unpack(req(xy2.REPORT))))
    return dev.list_frames(), rep, dev


def _same_frames(fr, f):
    assert len(f) == fr["ticks"]
    assert np.array_equal(f["x"], fr["x"]) and np.array_equal(f["y"], fr["y"])
    assert np.array_equal(f["power"], fr["power"]) and np.array_equal(f["marker"], fr["marker"])
    assert np.array_equal(f["gate"], fr["gate"])


@pytest.mark.parametrize("layer, sky", [(0, False), (5, False), (60, False), (0, True), (21, True), (333, True)])
def test_frames_match_render(program, layer, sky):
    """A layer run by the C executor gives exactly render()'s frames: position, gate (per 0.5 us cell), power and
    marker, frame by frame; and REPORT matches report_of."""
    lim = xy2.default_limits()
    kw = dict(skywriting=dict(run_in_s=200e-6, run_out_s=200e-6, timelag_s=250e-6)) if sky else {}
    (_, blob, card), = blobs(program, [layer], **kw)
    if xy2.check_list(blob, lim) is not None:                 # the committed program's RUN_SLOW layers: loosen
        lim = xy2.Limits.unpack(lim.pack())
        lim.speed_floor = 1
        lim.mark_len_min = 1
        if xy2.check_list(blob, lim) is not None:
            pytest.skip("this layer has a zero-length mark")
    start = card.park()
    f, rep, _ = _run_on_core(blob, lim, start=start)
    fr = xy2.render(blob, start=start)
    _same_frames(fr, f)
    want = xy2.report_of(fr, fr["ticks"])
    assert rep["end"] == 1 and rep["records"] == len(blob) // 12
    for k in want:
        assert rep[k] == want[k], k


def test_frames_with_ramps_negative_on_delay_and_overlaps():
    """MARK_RAMP, a negative laser-on delay (the gate opens before the run, which needs the lookahead), a laser-off
    delay shorter than the polygon delays, overlapping windows, long moves past the ring, and a hold at each end."""
    lim = xy2.default_limits()
    lim.on_delay_min = -600                                    # -300 us: 30 frames early
    lim.on_delay_max = 2000
    lim.speed_floor = 1
    b = lim.beds[0]
    cx, cy = (b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2
    R = xy2.rec
    rng = random.Random(5)
    for trial in range(12):
        recs = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(rng.choice([0.5, 3.7, 9.0]))),
                R(xy2.SCANNER_DELAYS, rng.randrange(0, 20), rng.randrange(0, 50) | (rng.randrange(0, 50) << 16)),
                R(xy2.LASER_DELAYS, rng.randrange(-600, 400), rng.randrange(-200, 600)), R(xy2.POWER, 3000),
                R(xy2.DIGITAL_OUT, 1)]
        for _ in range(rng.randrange(3, 30)):
            p = (cx + rng.randrange(-6000, 6000), cy + rng.randrange(-6000, 6000))
            k = rng.random()
            if k < 0.25:
                recs.append(R(xy2.JUMP_ABS, *p))
            elif k < 0.55:
                recs.append(R(xy2.MARK_ABS, *p))
            elif k < 0.7:
                recs.append(xy2.rec_ramp(p[0], p[1], rng.randrange(lim.power_max), rng.randrange(lim.power_max)))
            elif k < 0.8:
                recs.append(R(xy2.MOVE_ABS, *p))
            elif k < 0.9:
                recs.append(R(xy2.WAIT, rng.randrange(0, 40)))
            else:
                recs.append(R(xy2.LASER_DELAYS, rng.randrange(-600, 400), rng.randrange(-200, 600)))
        recs += [R(xy2.POWER, 0), R(xy2.DIGITAL_OUT, 0), R(xy2.END)]
        blob = b"".join(recs)
        chk = xy2.check_list(blob, lim)
        if chk is not None:
            continue
        f, rep, _ = _run_on_core(blob, lim, start=(cx, cy))
        fr = xy2.render(blob, start=(cx, cy))
        _same_frames(fr, f)


def test_wire_words_with_correction_and_mounting(L):
    """The words on the wire: the correction table (bilinear in integers), then swap and flips, then offset binary;
    and the PIO's 20 cell bytes, against CorrectionTable.apply and pack_cells."""
    n, step = 65, 1024
    g = -32768 + step * np.arange(n)
    X, Y = np.meshgrid(g, g)
    rng = np.random.default_rng(6)
    tab = xy2.CorrectionTable(np.rint(0.002 * X + rng.normal(0, 20, X.shape)),
                              np.rint(-0.001 * Y + 0.0005 * X + rng.normal(0, 20, X.shape)), step)
    lim = xy2.default_limits()
    for swap, fx, fy, ob, pd in [(0, 0, 0, 1, 0), (1, 1, 0, 1, 1), (0, 1, 1, 0, 0)]:
        cfg = xy2.CONFIG_FMT.pack(2, 250, ob, swap, fx, fy, 0, pd, 0)
        b = lim.beds[0]
        blob = b"".join([xy2.rec(xy2.JUMP_SPEED, xy2.q16(40.0)), xy2.rec(xy2.MARK_SPEED, xy2.q16(7.0)),
                         xy2.rec(xy2.LASER_DELAYS, 0, 10), xy2.rec(xy2.POWER, 1000),
                         xy2.rec(xy2.JUMP_ABS, b["x_min"], b["y_min"]), xy2.rec(xy2.MARK_ABS, b["x_max"], b["y_max"]),
                         xy2.rec(xy2.MARK_ABS, b["x_max"], b["y_min"]), xy2.rec(xy2.END)])
        f, _, dev = _run_on_core(blob, lim, start=(0, 11058), corr=tab, cfg=cfg)
        xc, yc = tab.apply(f["x"], f["y"])
        u, v = (yc, xc) if swap else (xc, yc)
        u = np.where(u == -32768, 32767, -u) if fx else u
        v = np.where(v == -32768, 32767, -v) if fy else v
        enc = (lambda w: (w + 32768) & 0xFFFF) if ob else (lambda w: w & 0xFFFF)
        assert np.array_equal(f["xw"], enc(np.asarray(u))) and np.array_equal(f["yw"], enc(np.asarray(v)))
        # the PIO words of one frame
        fr = xy2core.Frame()
        words = (xy2core.C.c_uint32 * 5)()
        L.t_frame_words(dev.c, xy2core.C.byref(fr), words)
        cells = xy2.pack_cells(fr.xw, fr.yw, fr.gate, bool(pd))
        assert list(struct.pack("<5I", *words)) == cells


# ---------------------------------------------------------------------------------------------------- the driver
def make(program, dev=None, **kw):
    cfg = Config()
    dev = dev or xy2core.CoreDevice(ticks_per_status=2000)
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


def test_driver_runs_a_layer_on_the_core(program):
    card, dev, cfg = make(program)
    assert card.pong["proto"] == 2 and card.pong["limits_state"] == 0 and card.pong["fw_version"] == 0x00020004
    assert dev.pos == card.park()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    assert dev.gate_allowed == 1
    run_to_end(card)
    rep = card.report()
    fr = xy2.render(card.last_records, start=card.park())
    _same_frames(fr, dev.list_frames())
    assert rep["end"] == 1 and rep["ticks"] == card.last_run["ticks"] == fr["ticks"]
    assert card.list_time() == pytest.approx(card.last_run["t_list"])
    assert rep["list_crc"] == zlib.crc32(card.last_records) and rep["limits_hash"] == card.limits.hash
    # double buffering: load the other list while this one runs
    card.load_layer(program.layer(1), cfg.laser)
    first = card.list_no
    card.start()
    card.load_layer(program.layer(2), cfg.laser)
    assert card.list_no != first and dev.lists[card.list_no] is not None
    run_to_end(card)
    card.close()
    assert not dev.armed and dev.gate_allowed == 0


def test_core_refuses_a_slow_run_at_list_end(program):
    """FW-5 on the C core: a layer the Python check refuses is NAKed at LIST_END with the same rule and record."""
    card, dev, cfg = make(program)
    for i in range(3, 40):
        blob, _ = card.build_records(program.layer(i))
        bad = xy2.check_list(blob, card.limits)
        if bad:
            break
    else:
        pytest.skip("no refused layer in this program")
    with pytest.raises(xy2.Nak) as e:
        card.upload(1, blob)
    assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, *bad)
    assert dev.lists[1] is None


def test_core_fw15_limits_and_service(program):
    card, dev, cfg = make(program)
    card.arm()
    for t, p in ((xy2.CONFIG, xy2.CONFIG_FMT.pack(2, 250, 1, 0, 0, 0, 0, 0, 0)),
                 (xy2.CORR_BEGIN, struct.pack("<HH", 65, 1024))):
        with pytest.raises(xy2.Nak) as e:
            card._req(t, p)
        assert e.value.code == xy2.ARMED
    card.disarm()
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.power_max //= 2
    with pytest.raises(xy2.Nak) as e:
        card.write_limits(new)
    assert e.value.code == xy2.SERVICE
    dev.service = True
    got = card.write_limits(new)
    assert dev.flash == got.pack() and card.ping()["limits_hash"] == got.hash
    with pytest.raises(xy2.Nak) as e:
        card._req(xy2.LIMITS_WRITE, new.pack())                 # the stale count of writes
    assert e.value.code == xy2.BAD_ARG
    for v1 in (struct.pack("<HBBBBBI", 250, 1, 1, 0, 0, 0, 0), struct.pack("<HBBBBBIB", 250, 1, 1, 0, 0, 0, 0, 0)):
        with pytest.raises(xy2.Nak) as e:
            card._req(xy2.CONFIG, v1)
        assert e.value.code == xy2.BAD_ARG
    card2, dev2, _ = make(program, dev=xy2core.CoreDevice(ticks_per_status=2000, flash=None))
    assert card2.pong["limits_state"] == 1
    with pytest.raises(xy2.Nak) as e:
        card2.arm()
    assert e.value.code == xy2.LIMITS


@pytest.mark.parametrize("drop, bits", [(dict(o2_ok=False), xy2.PD_O2), (dict(host_ok=False), xy2.PD_HOST),
                                        (dict(), xy2.PD_LATCH)])
def test_core_permit_drop(program, drop, bits):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    card.status()
    assert card.busy()
    dev.set_inputs(permit=False, **drop)
    st = card.status()
    assert st["fault"] == xy2.F_PERMIT and not st["flags"] & xy2.FL_BUSY and st["permit_drop"] == bits
    assert dev.gate_allowed == 0
    rep = card.report()
    assert rep["end"] == 3 and rep["fault"] == xy2.F_PERMIT and rep["permit_drop"] == bits
    # the frames it sent before the drop are render()'s first frames
    f = dev.list_frames()
    fr = xy2.render(card.last_records, start=card.park())
    assert 0 < len(f) < fr["ticks"] and np.array_equal(f["gate"], fr["gate"][:len(f)])
    with pytest.raises(xy2.Nak) as e:
        card.reset_fault()
    assert e.value.code == xy2.PERMIT
    with pytest.raises(xy2.Nak):
        card.arm()
    dev.set_inputs(permit=True, o2_ok=True, host_ok=True)
    card.reset_fault()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    assert card.busy()


def test_core_interlock_hw_head_and_stop(program):
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    dev.safety_ok = False
    with pytest.raises(xy2.Nak) as e:
        card.start()
    assert e.value.code == xy2.INTERLOCK
    dev.safety_ok = True
    card.start()
    dev.set_safety(False)
    assert card.status()["fault"] == xy2.F_INTERLOCK and dev.lists == {1: None, 2: None}
    dev.safety_ok = True
    card.reset_fault()
    dev.hw_arm = False
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HW
    dev.hw_arm = True
    card.configure()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    with pytest.raises(xy2.Nak) as e:
        card.disarm()                                       # a running list is stopped, not run dark
    assert e.value.code == xy2.BUSY
    card.stop()
    st = card.status()
    assert st["fault"] == xy2.F_STOPPED and not st["flags"] & xy2.FL_BUSY and card.report()["end"] == 2


def test_core_platform_underrun(program):
    """The platform's frame blocks ran out (main.c: the DMA stopped, the PIO stalled). Inside a list: the list ends
    UNDERRUN, the fault latches and the core disarms. After the generator finished a list but before its last frames
    went out: its report turns from END to UNDERRUN. Between lists: only counted."""
    card, dev, cfg = make(program)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    card.status()
    assert card.busy()
    dev.L.xy2_underrun(dev.c, True)
    st = card.status()
    assert st["fault"] == xy2.F_UNDERRUN and not st["flags"] & (xy2.FL_BUSY | xy2.FL_ARMED)
    assert dev.gate_allowed == 0
    rep = card.report()
    assert rep["end"] == 3 and rep["fault"] == xy2.F_UNDERRUN and rep["underruns"] == 1
    card.reset_fault()
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    run_to_end(card)
    assert card.report()["end"] == 1
    dev.L.xy2_underrun(dev.c, True)
    rep = card.report()
    assert card.status()["fault"] == xy2.F_UNDERRUN
    assert rep["end"] == 3 and rep["fault"] == xy2.F_UNDERRUN and rep["records"] == 0 and rep["underruns"] == 1
    card.reset_fault()
    dev.L.xy2_underrun(dev.c, False)
    assert card.status()["fault"] == 0


def test_core_host_watchdog(program):
    """No packet for host_timeout_ms while a list runs: the core's 1 ms poll stops it at the timeout."""
    class Clock:
        t = 1000.0

        def __call__(self):
            return self.t
    clk = Clock()
    card, dev, cfg = make(program, dev=xy2core.CoreDevice(clock=clk), host_timeout_ms=250)
    card.load_layer(program.layer(0), cfg.laser)
    card.start()
    clk.t += 0.10
    assert card.busy()
    clk.t += 0.30
    st = card.status()
    assert st["fault"] == xy2.F_HOST_TIMEOUT and not st["flags"] & xy2.FL_BUSY
    # stopped at the timeout (to the 1 ms poll), not when the host came back; the list started after its prefill
    assert abs(st["ticks"] - round(0.35 / xy2.TICK)) < 150
