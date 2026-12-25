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


def _ramp_cases(n=16, seed=5):
    """Random lists for the frame comparison below, as (limits, where the list is run from, list). Three in four
    fix the position with a JUMP_ABS before anything else, because a list whose first move is a mark is refused
    (rule FIRST_MARK) and would not be run. One of those three jumps to the point the list is run from: no frames
    for the executor, 222 for the walk, which starts at (0, 0). The fourth starts with whatever move comes first."""
    lim = xy2.default_limits()
    lim.on_delay_min = -600                                    # -300 us: 30 frames early
    lim.on_delay_max = 2000
    lim.speed_floor = 1
    b = lim.beds[0]
    cx, cy = (b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2
    R = xy2.rec
    rng = random.Random(seed)
    for trial in range(n):
        recs = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(rng.choice([0.5, 3.7, 9.0]))),
                R(xy2.SCANNER_DELAYS, rng.randrange(0, 20), rng.randrange(0, 50) | (rng.randrange(0, 50) << 16)),
                R(xy2.LASER_DELAYS, rng.randrange(-600, 400), rng.randrange(-200, 600)), R(xy2.POWER, 3000),
                R(xy2.DIGITAL_OUT, 1)]
        lead = rng.randrange(4)
        if lead == 0:
            recs.append(R(xy2.JUMP_ABS, cx, cy))
        elif lead < 3:
            recs.append(R(xy2.JUMP_ABS, cx + rng.randrange(-6000, 6000), cy + rng.randrange(-6000, 6000)))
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
        yield lim, (cx, cy), b"".join(recs)


def test_frames_with_ramps_negative_on_delay_and_overlaps():
    """MARK_RAMP, a negative laser-on delay (the gate opens before the run, which needs the lookahead), a laser-off
    delay shorter than the polygon delays, overlapping windows, long moves past the ring, and a hold at each end."""
    ran = 0
    for lim, start, blob in _ramp_cases():
        if xy2.check_list(blob, lim) is not None:
            continue
        ran += 1
        f, rep, _ = _run_on_core(blob, lim, start=start)
        fr = xy2.render(blob, start=start)
        _same_frames(fr, f)
    assert ran >= 7, ran                                       # as many lists as ran before rule FIRST_MARK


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
    assert card.pong["proto"] == 2 and card.pong["limits_state"] == 0 and card.pong["fw_version"] == 0x00020006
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


# ---------------------------------------------------------------------------------------------------- gate stretch
REPORT_KEYS = ("list", "list_crc", "bed", "end", "fault", "ticks", "gate_frames", "gate_cells", "gate_longest",
               "power_max", "underruns", "permit_drop", "records", "limits_hash")


def _report_from(dev, blob, start):
    """Load, arm and run a list over packets on a device (the C core or the Python fake); its REPORT."""
    seq = [0]

    def req(t, p=b""):
        seq[0] += 1
        dev.write(xy2.make_packet(t, seq[0], p))
        rt, _, rp = xy2.parse_packet(dev.read(4096)[:-1])
        if rt == xy2.R_NAK:
            code, rule, index = xy2.NAK_FMT.unpack(rp)
            raise xy2.Nak(code, where=f"0x{t:02x}", rule=rule, index=index)
        return rp
    req(xy2.GOTO, struct.pack("<hh", *start))
    n = len(blob) // 12
    req(xy2.LIST_BEGIN, struct.pack("<BI", 1, n))
    for first in range(0, n, 84):
        req(xy2.LIST_DATA, struct.pack("<BI", 1, first) + blob[12 * first:12 * min(first + 84, n)])
    req(xy2.LIST_END, struct.pack("<BII", 1, n, zlib.crc32(blob)))
    req(xy2.ARM)
    req(xy2.EXECUTE, b"\x01")
    for _ in range(10000):
        if not xy2.STATUS_FMT.unpack_from(req(xy2.STATUS))[0] & xy2.FL_BUSY:
            break
    return dict(zip(REPORT_KEYS, xy2.REPORT_FMT.unpack(req(xy2.REPORT))))


def _longest(blob, start):
    """The longest gate-on stretch the executor sends for a list, in 0.5 us cells (from render, the reference)."""
    fr = xy2.render(blob, start=start)
    return xy2.report_of(fr, fr["ticks"])["gate_longest"]


def test_gate_long_holds_the_stretch_across_runs():
    """The second review's F1. Six 61 ms marks end to end on the d40 bed with a POWER record between them, mark delay
    0, the laser-off delay 500 us after the laser-on delay: each run's own window is inside gate_on_max (67.77 ms),
    but each window overlaps the next, so the executor holds the gate on for 368 ms, past the board's own 75.3 ms.
    Both walks now refuse it at the mark whose window takes the stretch past the bed's limit, and so do the core and
    the fake at LIST_END."""
    lim = xy2.default_limits()
    b = lim.beds[0]
    cy = (b["y_min"] + b["y_max"]) // 2
    x0, x1 = b["x_min"] + 100, b["x_max"] - 100
    R = xy2.rec
    head = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(2.6)), R(xy2.SCANNER_DELAYS, 0, 0),
            R(xy2.LASER_DELAYS, 0, 1000), R(xy2.POWER, 1000), R(xy2.JUMP_ABS, x0, cy), R(xy2.WAIT, 30)]

    def marks(n):
        recs = list(head)
        for i in range(n):
            recs += [R(xy2.MARK_ABS, x1 if i % 2 == 0 else x0, cy), R(xy2.POWER, 1000)]
        return b"".join(recs + [R(xy2.POWER, 0), R(xy2.END)])
    limit = xy2.CELLS * b["gate_on_max"]
    one, six = marks(1), marks(6)
    assert 0.9 * limit < _longest(one, (x0, cy)) <= limit            # one run alone is inside the limit, and passes
    assert xy2.check_list(one, lim) is None and xy2core.check_list(one, lim) is None
    assert _longest(six, (x0, cy)) > 5 * limit > xy2.CELLS * lim.board_gate_max   # 368 ms in one stretch
    assert xy2.check_list(six, lim) == xy2core.check_list(six, lim) == (xy2.R_GATE_LONG, 9)   # the second mark
    for dev in (xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()),
                xy2.FakeXy2Device(ticks_per_status=5000, flash=lim.pack())):
        with pytest.raises(xy2.Nak) as e:
            _report_from(dev, six, (x0, cy))
        assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, xy2.R_GATE_LONG, 9)
        rep = _report_from(dev, one, (x0, cy))
        assert rep["end"] == 1 and rep["gate_longest"] == _longest(one, (x0, cy))


def _touching(lim, start, n_marks, ticks_each, on, off, between=None):
    """n marks of ticks_each frames end to end (1 bit a tick, no mark delay), a record between them."""
    R = xy2.rec
    x, y = start
    recs = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(1.0)), R(xy2.SCANNER_DELAYS, 0, 0),
            R(xy2.LASER_DELAYS, on, off), R(xy2.POWER, 1000), R(xy2.JUMP_ABS, x, y), R(xy2.WAIT, 200)]
    for i in range(n_marks):
        x += ticks_each if i % 2 == 0 else -ticks_each
        recs += [R(xy2.MARK_ABS, x, y), between or R(xy2.POWER, 1000)]
    return b"".join(recs + [R(xy2.WAIT, 200), R(xy2.POWER, 0), R(xy2.END)])


@pytest.mark.parametrize("on", [0, 400, -600])
def test_gate_long_is_the_stretch_the_core_reports(on):
    """Windows that touch (laser-off delay = laser-on delay, no mark delay) or overlap are one stretch on the core,
    and that stretch is what GATE_LONG holds to the bed's limit: at the limit it runs and REPORT gives exactly the
    limit, one cell over it is refused at the mark that goes over. One cell of gate-off between the windows (laser-off
    delay one cell shorter) and they are stretches of their own, however many there are."""
    lim = xy2.default_limits()
    lim.speed_floor, lim.on_delay_min = 1, -700
    lim.beds[0]["gate_on_max"] = 400                             # 4 ms
    limit = xy2.CELLS * 400
    b = lim.beds[0]
    start = ((b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2)
    last = 7 + 2 * 3                                             # the fourth mark's record
    for between in (xy2.rec(xy2.POWER, 900), xy2.rec(xy2.NOP), xy2.rec(xy2.WAIT, 0), xy2.rec(xy2.DIGITAL_OUT, 1),
                    xy2.rec(xy2.MARK_SPEED, xy2.q16(1.0)), xy2.rec(xy2.SCANNER_DELAYS, 0, 0)):
        at = _touching(lim, start, 4, 100, on, on, between)      # 4 x 100 frames, touching: 8000 cells
        over = _touching(lim, start, 4, 100, on, on + 1, between)
        assert xy2.check_list(at, lim) is None and xy2core.check_list(at, lim) is None
        assert xy2.check_list(over, lim) == xy2core.check_list(over, lim) == (xy2.R_GATE_LONG, last)
        assert _longest(at, start) == limit and _longest(over, start) == limit + 1
    at = _touching(lim, start, 4, 100, on, on)
    for dev in (xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()),
                xy2.FakeXy2Device(ticks_per_status=5000, flash=lim.pack())):
        rep = _report_from(dev, at, start)
        assert rep["end"] == 1 and rep["fault"] == 0 and rep["gate_longest"] == limit
    apart = _touching(lim, start, 40, 100, on, on - 1)           # 40 marks, the gate off for one cell between them
    assert xy2.check_list(apart, lim) is None and xy2core.check_list(apart, lim) is None
    rep = _report_from(xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()), apart, start)
    assert rep["end"] == 1 and rep["gate_longest"] == _longest(apart, start) == xy2.CELLS * 100 - 1


def test_gate_long_refuses_a_window_that_reaches_back_past_the_last_stretch():
    """The walk keeps the last stretch only. With the laser-on delay stepped down between runs a frame apart, a later
    window can open before the last stretch did and join the one before it: here A (3.95 ms), then B one frame long
    and opening 500 us late, then C opening inside A and running into B, which makes A, C and B one stretch over the
    limit though no window and no pair in list order is. Such a window is refused under GATE_LONG. A window that
    opens before the last stretch without reaching the one before it just lengthens the stretch."""
    lim = xy2.default_limits()
    lim.speed_floor = 1
    lim.beds[0]["gate_on_max"] = 400
    limit = xy2.CELLS * 400
    b = lim.beds[0]
    x, y = (b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2
    R = xy2.rec
    head = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(1.0)), R(xy2.SCANNER_DELAYS, 0, 0),
            R(xy2.POWER, 1000), R(xy2.JUMP_ABS, x, y), R(xy2.WAIT, 200)]
    tail = [R(xy2.WAIT, 200), R(xy2.POWER, 0), R(xy2.END)]
    a = [R(xy2.LASER_DELAYS, 0, 500), R(xy2.MARK_ABS, x + 370, y)]             # A: 7400 cells and 500 more

    def bc(x):
        return [R(xy2.LASER_DELAYS, 1000, 2000), R(xy2.MARK_ABS, x + 1, y),    # B opens 1000 cells after its run
                R(xy2.LASER_DELAYS, 0, 1000), R(xy2.MARK_ABS, x + 2, y)]       # C opens 20 cells after B's run began
    bridged = b"".join(head + a + bc(x + 370) + tail)
    assert _longest(bridged, (x, y)) == 7400 + 2020 > limit                    # A, C and B in one stretch
    k = len(head) + len(a) + 3
    assert xy2.check_list(bridged, lim) == xy2core.check_list(bridged, lim) == (xy2.R_GATE_LONG, k)
    alone = b"".join(head + bc(x) + tail)                                      # no A: C only lengthens B's stretch
    assert xy2.check_list(alone, lim) is None and xy2core.check_list(alone, lim) is None
    rep = _report_from(xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()), alone, (x, y))
    assert rep["end"] == 1 and rep["gate_longest"] == _longest(alone, (x, y)) == 2000


def _joined_list(rng, lim, start, lead=xy2.JUMP_ABS):
    """A random list of the kind the review found: marks end to end, some as polylines and some a frame or two long,
    with POWER, NOP, WAIT, delay, speed and marker records and short jumps between them; laser-off delays from
    shorter than the laser-on delay (the gate drops) to the longest the limits allow, and laser-on delays over the
    limits' whole range, negative ones too. `lead` is the record that takes the list to `start` before its first
    mark: a JUMP_ABS, a MOVE_ABS, or None for a list whose first move is its first mark."""
    R = xy2.rec
    cx, cy = start

    def laser():
        on = rng.choice([0, 0, lim.on_delay_min, lim.on_delay_max,
                         rng.randrange(lim.on_delay_min, lim.on_delay_max + 1)])
        d = rng.choice([0, 0, 1, -1, lim.off_minus_on_max, rng.randrange(-400, lim.off_minus_on_max + 1)])
        return R(xy2.LASER_DELAYS, on, max(on + d, lim.on_delay_min))

    def scanner():
        return R(xy2.SCANNER_DELAYS, rng.choice([0, 0, 3]),
                 rng.choice([0, 0, 0, 0, 1, 7, 60]) | (rng.choice([0, 0, 2, 9]) << 16))

    def speed():
        return R(xy2.MARK_SPEED, xy2.q16(rng.choice([4.0, 9.0, 20.0, 20.0])))
    recs = [R(xy2.JUMP_SPEED, xy2.q16(40.0)), speed(), scanner(), laser(), R(xy2.POWER, 2000)]
    if lead is not None:
        recs.append(R(lead, cx, cy))
    x, y = cx, cy
    for _ in range(rng.randrange(2, 30)):
        if rng.random() < 0.35:                                  # a frame or a few: windows out of list order
            x += rng.choice([-1, 1]) * rng.randrange(1, 60)
        else:
            x, y = cx + rng.randrange(-1500, 1500), cy + rng.randrange(-40, 40)
        recs.append(xy2.rec_ramp(x, y, 500, 1500) if rng.random() < 0.15 else R(xy2.MARK_ABS, x, y))
        for _ in range(rng.choice([0, 0, 1, 1, 1, 2])):
            k = rng.randrange(10)
            if k == 0:
                recs.append(R(xy2.POWER, rng.randrange(lim.power_max)))
            elif k == 1:
                recs.append(R(xy2.NOP))
            elif k == 2:
                recs.append(R(xy2.WAIT, rng.choice([0, 0, 1, 3, 40, 150])))
            elif k == 3:
                recs.append(scanner())
            elif k in (4, 5):
                recs.append(laser())
            elif k == 6:
                recs.append(speed())
            elif k == 7:
                recs.append(R(xy2.JUMP_SPEED, xy2.q16(rng.choice([15.0, 40.0]))))
            elif k == 8:
                recs.append(R(xy2.DIGITAL_OUT, rng.randrange(2)))
            else:
                x += rng.choice([-30, 30])
                recs.append(R(rng.choice([xy2.JUMP_ABS, xy2.MOVE_ABS]), x, y))
    return b"".join(recs + [R(xy2.WAIT, rng.choice([0, 120])), R(xy2.POWER, 0), R(xy2.END)])


def _joined_cases(n, seed):
    rng = random.Random(seed)
    for _ in range(n):
        lim = xy2.default_limits()
        lim.speed_floor = 1
        lim.on_delay_min, lim.on_delay_max = rng.choice([(0, 1000), (-600, 1000), (-2500, 2500)])
        lim.off_minus_on_max = rng.choice([1000, 1000, 2000])
        lim.beds[0]["gate_on_max"] = rng.choice([150, 400, 900])
        b = lim.beds[0]
        start = ((b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2)
        yield lim, start, _joined_list(rng, lim, start)


def test_check_list_matches_on_joined_runs():
    """C and Python give the same rule and record on lists whose gate windows touch, overlap or come out of order."""
    seen = {}
    for trial, (lim, start, blob) in enumerate(_joined_cases(4000, 6)):
        want = xy2.check_list(blob, lim)
        assert xy2core.check_list(blob, lim) == want, trial
        seen[want and want[0]] = seen.get(want and want[0], 0) + 1
    assert seen[None] > 400 and seen[xy2.R_GATE_LONG] > 400, seen


def test_no_accepted_list_holds_the_gate_past_the_beds_limit():
    """The property GATE_LONG is for: whatever list passes LIST_END, the longest gate-on stretch in its REPORT is at
    most the bed's gate_on_max, on the C core, on the Python fake and in render. Many of the lists that pass have
    runs joined into one stretch (a stretch longer than any one window), so the stretch is what is being held.
    Every list here jumps, before its first mark, to the point it is run from. Lists run from anywhere else in the
    box, and lists whose first move is a mark (rule FIRST_MARK), are in
    test_no_accepted_list_holds_the_gate_past_the_limit_from_any_start."""
    ran = joined = near = 0
    for trial, (lim, start, blob) in enumerate(_joined_cases(4000, 7)):
        if xy2.check_list(blob, lim) is not None:
            continue
        assert xy2core.check_list(blob, lim) is None, trial
        limit = xy2.CELLS * lim.beds[0]["gate_on_max"]
        fr = xy2.render(blob, start=start)
        longest = xy2.report_of(fr, fr["ticks"])["gate_longest"]
        assert longest <= limit, trial
        cells = xy2.CELLS * fr["ticks"]
        joined += longest > max([min(b, cells) - max(a, 0) for a, b in fr["walk"]["wins"]], default=0)
        near += longest > 0.8 * limit
        if ran < 250:
            ran += 1
            for dev in (xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()),
                        xy2.FakeXy2Device(ticks_per_status=5000, flash=lim.pack())):
                rep = _report_from(dev, blob, start)
                assert rep["end"] == 1 and rep["fault"] == 0, trial
                assert rep["gate_longest"] == longest <= limit, trial
    assert ran == 250 and joined > 200 and near > 30, (ran, joined, near)


def test_no_accepted_list_is_over_the_limit_with_windows_out_of_list_order():
    """The same property where it is hardest to hold: marks a frame or a few long with the laser delays changed
    after most of them, over the limits' whole range, so windows open before earlier ones and reach back over them,
    and a limit of the same size as the delays. C and Python agree on every list, and no list that passes holds the
    gate past the bed's limit (without the refusal of a window that reaches back past the last stretch, about one
    passing list in fifty here did)."""
    rng = random.Random(9)
    R = xy2.rec
    passed = joined = 0
    for trial in range(3000):
        lim = xy2.default_limits()
        lim.speed_floor = 1
        lim.on_delay_min, lim.on_delay_max = rng.choice([(-2500, 2500), (0, 1000), (-600, 2000)])
        lim.off_minus_on_max = rng.choice([1000, 3000, 200])
        lim.beds[0]["gate_on_max"] = rng.choice([20, 60, 150, 300])
        b = lim.beds[0]
        cx, cy = (b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2

        def laser():
            on = rng.randrange(lim.on_delay_min, lim.on_delay_max + 1)
            return R(xy2.LASER_DELAYS, on, rng.randrange(max(lim.on_delay_min, on - 600),
                                                         on + lim.off_minus_on_max + 1))
        recs = [R(xy2.JUMP_SPEED, xy2.q16(40.0)), R(xy2.MARK_SPEED, xy2.q16(1.0)), R(xy2.SCANNER_DELAYS, 0, 0),
                laser(), R(xy2.POWER, 2000), R(xy2.JUMP_ABS, cx, cy), R(xy2.WAIT, 130)]
        x = cx
        for _ in range(rng.randrange(2, 25)):
            x += rng.choice([-1, 1]) * rng.choice([1, 1, 2, 3, 5, 12, 40])
            recs.append(R(xy2.MARK_ABS, x, cy))
            k = rng.random()
            if k < 0.6:
                recs.append(laser())
            elif k < 0.75:
                recs.append(R(xy2.WAIT, rng.choice([0, 1, 2, 10, 60])))
            elif k < 0.85:
                recs.append(R(xy2.SCANNER_DELAYS, 0, rng.choice([0, 1, 5])))
        blob = b"".join(recs + [R(xy2.WAIT, 200), R(xy2.END)])
        want = xy2.check_list(blob, lim)
        assert xy2core.check_list(blob, lim) == want, trial
        if want is None:
            passed += 1
            fr = xy2.render(blob, start=(cx, cy))
            longest = xy2.report_of(fr, fr["ticks"])["gate_longest"]
            assert longest <= xy2.CELLS * b["gate_on_max"], trial
            joined += longest > max([c - max(a, 0) for a, c in fr["walk"]["wins"]], default=0)
    assert passed > 600 and joined > 300, (passed, joined)


# ---------------------------------------------------------------------------------------------------- board time
@pytest.mark.parametrize("bad", [430, 75.3, 43, 1.0001, 0.0499, 0, 0.0, -0.1, True, False, float("nan"),
                                 float("inf"), "0.43", b"0.43", [0.43], 0.43j])
def test_board_dwell_must_be_a_time_in_seconds(bad):
    """The second review's F2: default_limits(board_dwell_s=430), milliseconds typed as seconds, made a block whose
    board_gate_max was 43,000,000 ticks, which rule 18 can never reach. The board's time is a real number of seconds
    from 0.05 to 1.0, and anything else is a ValueError that says so."""
    for make in (lambda: xy2.default_limits(board_dwell_s=bad), lambda: xy2.gate_limit_ticks(bad)):
        with pytest.raises(ValueError) as e:
            make()
        assert "seconds" in str(e.value) and repr(bad) in str(e.value)


def test_board_dwell_in_range_makes_a_well_formed_block(L):
    with pytest.raises(ValueError):
        xy2.gate_limit_ticks(None)
    for good, ticks in ((0.05, 5000), (0.0753, 7530), (0.43, 43000), (np.float64(0.5744), 57440), (1, 100000),
                        (1.0, 100000)):
        lim = xy2.default_limits(board_dwell_s=good)
        assert lim.board_gate_max == ticks <= xy2.BOARD_GATE_CEIL
        assert xy2.gate_limit_ticks(good) == ticks * 9 // 10
        assert all(b["gate_on_max"] <= xy2.gate_limit_ticks(good) < lim.board_gate_max for b in lim.beds)
        assert L.t_limits_ok(lim.pack()) and xy2.Limits.unpack(lim.pack()).board_gate_max == ticks
    assert xy2.default_limits().board_gate_max == xy2.BOARD_GATE_DEFAULT == 7530


def test_limits_board_gate_max_has_a_ceiling_in_c_and_python(L):
    """A block whose board_gate_max is over 100,000 ticks (1 s) is not well formed, for the C core and for Python
    alike: 100,000 is, 100,001 is not. (0 was already not.) The core and the fake also refuse to store one."""
    def well_formed(raw):
        try:
            xy2.Limits.unpack(raw)
            return True
        except ValueError:
            return False
    assert xy2.BOARD_GATE_CEIL == 100000
    for ticks, ok in ((0, False), (1, True), (7530, True), (99999, True), (100000, True), (100001, False),
                      (43000000, False), (0x7FFFFFFF, False), (0xFFFFFFFF, False)):
        lim = xy2.default_limits()
        lim.board_gate_max = ticks
        raw = lim.pack()
        assert bool(L.t_limits_ok(raw)) == well_formed(raw) == ok, ticks
    rng = random.Random(8)
    for _ in range(2000):                                        # and they agree wherever the field lands
        lim = xy2.default_limits()
        lim.board_gate_max = rng.choice([rng.randrange(0, 200002), rng.randrange(2 ** 32),
                                         100000 + rng.randrange(-2, 3)])
        raw = lim.pack()
        assert bool(L.t_limits_ok(raw)) == well_formed(raw) == (1 <= lim.board_gate_max <= 100000)
    for dev in (xy2core.CoreDevice(flash=None), xy2.FakeXy2Device(flash=None)):
        for ticks, code in ((100001, xy2.BAD_ARG), (100000, None)):
            lim = xy2.default_limits()
            lim.board_gate_max, lim.writes = ticks, 1
            dev.set_inputs(service=True)
            dev.write(xy2.make_packet(xy2.LIMITS_WRITE, 5, lim.pack()))
            rt, _, rp = xy2.parse_packet(dev.read(4096)[:-1])
            assert (xy2.NAK_FMT.unpack(rp)[0] if rt == xy2.R_NAK else None) == code, (type(dev).__name__, ticks)


# ---------------------------------------------------------------------------------------------------- first mark
def _one_mark(lim, v, lead=()):
    """Speeds, delays (none) and power, the records in `lead`, then one MARK_ABS to (x_max - 100, cy) on bed 0 at
    v bits a tick. With no lead the mark is record 5 and the list's first move."""
    b = lim.beds[0]
    R = xy2.rec
    head = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.MARK_SPEED, xy2.q16(v)), R(xy2.SCANNER_DELAYS, 0, 0),
            R(xy2.LASER_DELAYS, 0, 0), R(xy2.POWER, 1000)]
    mark = R(xy2.MARK_ABS, b["x_max"] - 100, (b["y_min"] + b["y_max"]) // 2)
    return b"".join(head + list(lead) + [mark, R(xy2.POWER, 0), R(xy2.END)])


def _devices(lim):
    return (xy2core.CoreDevice(ticks_per_status=5000, flash=lim.pack()),
            xy2.FakeXy2Device(ticks_per_status=5000, flash=lim.pack()))


def test_a_mark_before_the_lists_first_jump_is_refused():
    """Both walks start every list at (0, 0); the executor starts it where the mirrors are. On the d40 bed with the
    default limits, a list whose first move is a mark to (x_max - 100, cy) at 2.013 bits a tick is 13,633 bits long
    from (0, 0): 67.73 ms of gate, inside the bed's 67.77 ms, so both walks passed it. After a GOTO to
    (x_min + 100, cy) the same mark is 15,946 bits long, and the core held the gate on for 79.22 ms: past the bed's
    limit and past the board's own 75.30 ms. Rule 19, FIRST_MARK, refuses a mark that comes before the list's first
    JUMP_ABS or MOVE_ABS: both walks give (19, the mark's record), and the core and the fake NAK it at LIST_END."""
    lim = xy2.default_limits()
    b = lim.beds[0]
    goto = (b["x_min"] + 100, (b["y_min"] + b["y_max"]) // 2)
    limit = xy2.CELLS * b["gate_on_max"]
    blob = _one_mark(lim, 2.013)
    # the mark as the walk took it, and as the executor makes it from the GOTO point (render is its reference)
    assert 0.99 * limit < _longest(blob, (0, 0)) <= limit
    assert _longest(blob, goto) == 158440 > xy2.CELLS * lim.board_gate_max > limit         # 79.22 ms
    assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == (19, 5)
    assert xy2.R_FIRST_MARK == 19 and xy2.RULE_NAMES[19] == "FIRST_MARK"
    for dev in _devices(lim):
        with pytest.raises(xy2.Nak) as e:
            _report_from(dev, blob, goto)
        assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, 19, 5), type(dev).__name__
        assert str(e.value).startswith("0x12:") and dev.lists[1] is None                   # at LIST_END
    # whatever its length from (0, 0), whatever records that do not move the mirrors come before it, and as a ramp
    R = xy2.rec
    for v, lead in ((2.6, ()), (20.0, ()), (2.013, [R(xy2.WAIT, 50)]), (2.013, [R(xy2.NOP), R(xy2.DIGITAL_OUT, 1)])):
        blob = _one_mark(lim, v, lead)
        assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == (19, 5 + len(lead)), (v, lead)
    ramp = _one_mark(lim, 2.013, [xy2.rec_ramp(b["x_min"] + 100, goto[1], 500, 1500)])
    assert xy2.check_list(ramp, lim) == xy2core.check_list(ramp, lim) == (19, 5)


@pytest.mark.parametrize("lead", [xy2.JUMP_ABS, xy2.MOVE_ABS])
def test_a_leading_jump_puts_the_first_mark_on_its_own_length(lead):
    """The same list with a JUMP_ABS (or a MOVE_ABS) to (x_min + 100, cy) before the mark. The mark is then 15,946
    bits long wherever the mirrors were, and that is the length both walks check: at 2.013 bits a tick it is 79.22 ms
    of gate, refused as GATE_LONG at the mark by both walks and by the core and the fake at LIST_END; at 2.6 bits a
    tick it is 61.34 ms, passes, and the core reports 61.34 ms from wherever it starts. Without the leading record
    both lists are FIRST_MARK."""
    lim = xy2.default_limits()
    b = lim.beds[0]
    cy = (b["y_min"] + b["y_max"]) // 2
    first = [xy2.rec(lead, b["x_min"] + 100, cy)]
    limit = xy2.CELLS * b["gate_on_max"]
    slow, fast = _one_mark(lim, 2.013, first), _one_mark(lim, 2.6, first)
    for v in (2.013, 2.6):
        assert xy2.check_list(_one_mark(lim, v), lim) == xy2core.check_list(_one_mark(lim, v), lim) == (19, 5)
    assert xy2.check_list(slow, lim) == xy2core.check_list(slow, lim) == (xy2.R_GATE_LONG, 6)
    assert xy2.check_list(fast, lim) is None and xy2core.check_list(fast, lim) is None
    for start in ((b["x_min"] + 100, cy), (0, cy), (b["x_max"], b["y_max"]), (b["x_min"], b["y_min"])):
        assert _longest(slow, start) == 158440 > limit >= _longest(fast, start) == 122680
        for dev in _devices(lim):
            with pytest.raises(xy2.Nak) as e:
                _report_from(dev, slow, start)
            assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, xy2.R_GATE_LONG, 6)
            assert str(e.value).startswith("0x12:")
        for dev in _devices(lim):
            rep = _report_from(dev, fast, start)
            assert rep["end"] == 1 and rep["fault"] == 0 and rep["gate_longest"] == 122680, (start, type(dev).__name__)


def test_first_mark_comes_after_box_and_before_the_rules_that_use_the_length():
    """Where FIRST_MARK sits among a record's checks, the same in C and in Python: after BOX (the point alone), and
    before NO_SPEED, MARK_SHORT, POWER for a ramp's codes and the run's rules, so that none of them is decided on a
    length taken from (0, 0)."""
    lim = xy2.default_limits()
    lim.beds[0]["y_min"] = -10                                   # a box with (0, 0) in it
    b = lim.beds[0]
    R = xy2.rec
    head = [R(xy2.JUMP_SPEED, xy2.q16(50.0)), R(xy2.SCANNER_DELAYS, 0, 0), R(xy2.LASER_DELAYS, 0, 0)]
    speed = R(xy2.MARK_SPEED, xy2.q16(20.0))
    end = [R(xy2.END)]
    for recs, want in (
            (head + [speed, R(xy2.MARK_ABS, b["x_max"] + 1, 0)], (xy2.R_BOX, 4)),            # outside the box: BOX
            (head + [R(xy2.MARK_ABS, 500, 500)], (19, 3)),                                   # no mark speed set
            (head + [speed, R(xy2.MARK_ABS, 0, 0)], (19, 4)),                                # no length from (0, 0)
            (head + [speed, xy2.rec_ramp(500, 500, 0, lim.power_max + 1)], (19, 4)),         # a ramp over power_max
            (head + [speed, R(xy2.MARK_ABS, 500, 500), R(xy2.JUMP_ABS, 0, 0)], (19, 4)),     # a jump after it
            (head + [speed, R(xy2.JUMP_ABS, 0, 0), R(xy2.MARK_ABS, 0, 0)], (xy2.R_MARK_SHORT, 5)),
            (head + [speed, R(xy2.MOVE_ABS, 0, 0), xy2.rec_ramp(500, 500, 0, lim.power_max + 1)], (xy2.R_POWER, 5)),
            (head + [speed, R(xy2.JUMP_ABS, 0, 0), R(xy2.MARK_ABS, 500, 500)], None)):
        blob = b"".join(recs + end)
        assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == want, want


def _any_start_cases(n, seed):
    """Random lists as _joined_cases', run from anywhere: the GOTO point is a random point of the bed's box, the
    list's marks lie around another, and the list gets there by a JUMP_ABS (half of the lists), by a MOVE_ABS (one in
    six) or not at all (one in three: its first move is its first mark). Yields limits, GOTO point, lead and list."""
    rng = random.Random(seed)
    for _ in range(n):
        lim = xy2.default_limits()
        lim.speed_floor = 1
        lim.on_delay_min, lim.on_delay_max = rng.choice([(0, 1000), (-600, 1000), (-2500, 2500)])
        lim.off_minus_on_max = rng.choice([1000, 1000, 2000])
        lim.beds[0]["gate_on_max"] = rng.choice([150, 400, 900])
        b = lim.beds[0]
        goto = (rng.randrange(b["x_min"], b["x_max"] + 1), rng.randrange(b["y_min"], b["y_max"] + 1))
        at = (rng.randrange(b["x_min"] + 3500, b["x_max"] - 3499), rng.randrange(b["y_min"] + 100, b["y_max"] - 99))
        lead = rng.choice([xy2.JUMP_ABS, xy2.JUMP_ABS, xy2.JUMP_ABS, xy2.MOVE_ABS, None, None])
        yield lim, goto, lead, _joined_list(rng, lim, at, lead)


def test_no_accepted_list_holds_the_gate_past_the_limit_from_any_start():
    """The property GATE_LONG is for, with the list started anywhere in the bed's box (after a GOTO; a list after a
    STOP or a fault starts where the mirrors stopped): whatever list passes LIST_END, the longest gate-on stretch the
    core reports is at most the bed's gate_on_max. C and Python agree on every list. One list in three here has a
    mark as its first move: all of those are refused as FIRST_MARK at that mark. Before that rule the walks took
    such a mark from (0, 0), and some of those lists passed and held the gate on past the limit when run."""
    ran = 0
    passed = {xy2.JUMP_ABS: 0, xy2.MOVE_ABS: 0, None: 0}
    unplaced = refused = 0
    for trial, (lim, goto, lead, blob) in enumerate(_any_start_cases(3000, 11)):
        want = xy2.check_list(blob, lim)
        assert xy2core.check_list(blob, lim) == want, trial
        unplaced += lead is None
        refused += want == (19, 5)                               # record 5: the first mark of a list with no lead
        if want is not None:
            continue
        passed[lead] += 1
        limit = xy2.CELLS * lim.beds[0]["gate_on_max"]
        longest = _longest(blob, goto)
        if ran < 300:
            ran += 1
            for dev in _devices(lim):
                rep = _report_from(dev, blob, goto)
                assert rep["end"] == 1 and rep["fault"] == 0, (trial, type(dev).__name__)
                assert rep["gate_longest"] == longest, (trial, type(dev).__name__)
        assert longest <= limit, (trial, lead, goto, longest, limit)
    assert unplaced > 900 and refused == unplaced and passed[None] == 0, (unplaced, refused, passed)
    assert ran == 300 and passed[xy2.JUMP_ABS] > 450 and passed[xy2.MOVE_ABS] > 150, (ran, passed)


def test_the_lists_first_move_needs_its_speed_whatever_length_the_walk_gives_it():
    """A list's first JUMP_ABS or MOVE_ABS is walked from (0, 0) and run from where the mirrors are. On a bed whose
    box holds (0, 0), a first JUMP_ABS to (0, 0) with no JUMP_SPEED had no length for the walk and passed; run from
    a GOTO point 9000 bits away it stepped the mirrors to the origin in no frames, with the next mark's gate on in
    the list's first frame. NO_SPEED now refuses it, in C and in Python; with a speed, or as a later move of no
    length, it is as before."""
    lim = xy2.default_limits()
    bed = [b["name"] for b in lim.beds].index("s2cal")
    B = lim.beds[bed]
    assert B["x_min"] <= 0 <= B["x_max"] and B["y_min"] <= 0 <= B["y_max"]
    v = xy2.q16(2.0)
    tail = [xy2.rec(xy2.MARK_SPEED, v), xy2.rec(xy2.MARK_ABS, 2000, 0), xy2.rec(xy2.END)]
    for op in (xy2.JUMP_ABS, xy2.MOVE_ABS):
        no_speed = b"".join([xy2.rec(op, 0, 0)] + tail)          # neither JUMP_SPEED nor MARK_SPEED before it
        want = (xy2.R_NO_SPEED, 0)
        assert xy2.check_list(no_speed, lim, bed) == want, op
        assert xy2core.check_list(no_speed, lim, bed) == want, op
    with_speed = b"".join([xy2.rec(xy2.JUMP_SPEED, v), xy2.rec(xy2.JUMP_ABS, 0, 0)] + tail)
    assert xy2.check_list(with_speed, lim, bed) is None and xy2core.check_list(with_speed, lim, bed) is None
    later = b"".join([xy2.rec(xy2.JUMP_SPEED, v), xy2.rec(xy2.JUMP_ABS, 500, 0), xy2.rec(xy2.JUMP_SPEED, v),
                      xy2.rec(xy2.MOVE_ABS, 500, 0)] + tail)       # a later move of no length with mark speed unset
    assert xy2.check_list(later, lim, bed) is None and xy2core.check_list(later, lim, bed) is None
