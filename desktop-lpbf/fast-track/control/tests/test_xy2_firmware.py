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
    if layer >= program.n_layers:                             # the synthetic program, on a machine without the
        pytest.skip(f"the scan program has {program.n_layers} layers")           # process worker's build file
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
    for lim, start, blob in _ramp_cases(32):                   # 32 lists, not 16: rule FIRST_MARK refuses more of them
        if xy2.check_list(blob, lim) is not None:              # (a window that opens during the list's first jump)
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
    assert card.pong["proto"] == 2 and card.pong["limits_state"] == 0 and card.pong["fw_version"] == 0x00020008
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
    """Load, arm and run a list over packets on a device (the C core or the Python fake); its REPORT. The list runs
    from `start` (a GOTO), or with start None from wherever the device's mirrors are."""
    seq = [0]

    def req(t, p=b""):
        seq[0] += 1
        dev.write(xy2.make_packet(t, seq[0], p))
        rt, _, rp = xy2.parse_packet(dev.read(4096)[:-1])
        if rt == xy2.R_NAK:
            code, rule, index = xy2.NAK_FMT.unpack(rp)
            raise xy2.Nak(code, where=f"0x{t:02x}", rule=rule, index=index)
        return rp
    if start is not None:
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
        lim.off_minus_on_max = rng.choice([1000, 2500, 200])   # 2500 + 2500: the laser-off delay's ceiling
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
    for trial, (lim, goto, lead, blob) in enumerate(_any_start_cases(3300, 11)):     # 3300, not 3000: FIRST_MARK
        # now also refuses the lists whose first window opens during the first jump, and the counts below are kept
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


# ---------------------------------------------------------------------------------------------------- first window
def _gate_outside(lim, x, y, gate, bed=0):
    """How many frames have the gate on while the commanded point is outside the bed's box."""
    b = lim.beds[bed]
    x, y = np.asarray(x), np.asarray(y)
    inside = (x >= b["x_min"]) & (x <= b["x_max"]) & (y >= b["y_min"]) & (y <= b["y_max"])
    return int(np.count_nonzero((np.asarray(gate) != 0) & ~inside))


def _early_gate(lim, on=-2500, off=-1500, jump_delay=0, wait=None, marks=1, step=3000, then=()):
    """Speeds, delays and power, a JUMP_ABS to (0, y_min + 5) on bed 0 (record 5), a WAIT if asked for, then `marks`
    marks of `step` bits along x as one run at 20 bits a tick, and the records in `then`."""
    y = lim.beds[0]["y_min"] + 5
    R = xy2.rec
    recs = [R(xy2.JUMP_SPEED, xy2.q16(20.0)), R(xy2.MARK_SPEED, xy2.q16(20.0)), R(xy2.SCANNER_DELAYS, jump_delay, 0),
            R(xy2.LASER_DELAYS, on, off), R(xy2.POWER, 2000), R(xy2.JUMP_ABS, 0, y)]
    if wait is not None:
        recs.append(R(xy2.WAIT, wait))
    recs += [R(xy2.MARK_ABS, step * (i + 1), y) for i in range(marks)]
    return b"".join(recs + list(then) + [R(xy2.POWER, 0), R(xy2.END)])


def test_a_gate_window_that_opens_during_the_lists_first_move_is_refused():
    """The third review's finding. With a limits block that allows a negative laser-on delay, the first mark's gate
    window can open during the list's first JUMP_ABS. That jump runs from wherever the mirrors are, here the
    power-on point (0, 0), which is outside bed 0's box, and both walks take it from (0, 0) without looking at the
    way there: they passed the list, and the core sent 124 frames with the gate on outside the box. Rule 19 now
    refuses a window that opens before the list's first JUMP_ABS or MOVE_ABS has ended its motion, at the last mark
    of the window's run, in C and in Python, and the core and the fake NAK it at LIST_END."""
    lim = xy2.default_limits()
    lim.on_delay_min = -2500                                     # a well-formed block: the floor the firmware allows
    b = lim.beds[0]
    assert not b["y_min"] <= 0 <= b["y_max"]                     # (0, 0) is outside bed 0's box
    blob = _early_gate(lim)
    fr = xy2.render(blob, start=(0, 0))                          # the list as the executor would send it from (0, 0)
    assert _gate_outside(lim, fr["x"], fr["y"], fr["gate"]) == 124
    assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == (19, 6)
    for dev in _devices(lim):
        with pytest.raises(xy2.Nak) as e:
            _report_from(dev, blob, None)                        # no GOTO: from the power-on point
        assert (e.value.code, e.value.rule, e.value.index) == (xy2.LIMIT, 19, 6), type(dev).__name__
        assert str(e.value).startswith("0x12:") and dev.lists[1] is None                   # at LIST_END
    R = xy2.rec
    for kw, want in (
            (dict(jump_delay=124), (19, 6)),                     # one frame short of the jump's end
            (dict(jump_delay=125), None),                        # the window opens as the jump delay starts
            (dict(wait=124), (19, 7)), (dict(wait=125), None),   # the same with a WAIT (the mark is record 7)
            (dict(on=-1, off=0), (19, 6)), (dict(on=0, off=0), None),
            (dict(marks=3, step=2000), (19, 8)),                 # a polyline: at the run's last mark
            (dict(on=-2000, off=-2500, step=20), None),          # a window with no gate-on time is not a window
            (dict(on=0, off=0, step=20, then=[R(xy2.LASER_DELAYS, -2500, -1500), R(xy2.MARK_ABS, 40, b["y_min"] + 5)]),
             (19, 8)),                                           # a later run whose window reaches back that far
            (dict(step=10), (19, 6))):                           # before RUN_SLOW, which this run also fails
        blob = _early_gate(lim, **kw)
        assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == want, kw
    slow = _early_gate(lim, step=10, jump_delay=125)
    assert xy2.check_list(slow, lim) == xy2core.check_list(slow, lim) == (xy2.R_RUN_SLOW, 6)
    # a first MOVE_ABS is held to the same rule
    for wait, want in ((124, (19, 7)), (125, None)):
        y = b["y_min"] + 5
        blob = b"".join([R(xy2.MARK_SPEED, xy2.q16(20.0)), R(xy2.LASER_DELAYS, -2500, -1500), R(xy2.POWER, 2000),
                         R(xy2.MOVE_ABS, 0, y), R(xy2.WAIT, wait), R(xy2.MARK_ABS, 3000, y), R(xy2.POWER, 0),
                         R(xy2.WAIT, 0), R(xy2.END)])
        assert xy2.check_list(blob, lim) == xy2core.check_list(blob, lim) == (want and (19, 5)), wait


def test_a_list_that_passes_has_no_gate_on_frame_outside_the_box_from_any_start():
    """The lists of the test above that pass, run on the core from the power-on point (0, 0), which is outside bed
    0's box, and from GOTO points at the box's corners: the frames are render's from that start, the gate comes on,
    and no frame has the gate on with its point outside the box."""
    lim = xy2.default_limits()
    lim.on_delay_min = -2500
    b = lim.beds[0]
    for kw in (dict(jump_delay=125), dict(wait=125), dict(wait=300, marks=3, step=2000), dict(on=0, off=0)):
        blob = _early_gate(lim, **kw)
        assert xy2.check_list(blob, lim) is None and xy2core.check_list(blob, lim) is None
        for start in (None, (b["x_min"], b["y_max"]), (b["x_max"], b["y_min"]), (0, b["y_min"] + 5)):
            core, fake = _devices(lim)
            for dev in (core, fake):
                rep = _report_from(dev, blob, start)
                assert rep["end"] == 1 and rep["fault"] == 0, (kw, start, type(dev).__name__)
            f = core.list_frames()
            _same_frames(xy2.render(blob, start=start or (0, 0)), f)
            assert np.count_nonzero(f["gate"]) > 100 and _gate_outside(lim, f["x"], f["y"], f["gate"]) == 0


# ---------------------------------------------------------------------------------------------------- far edges
def _well_formed(raw):
    try:
        xy2.Limits.unpack(raw)
        return True
    except ValueError:
        return False


def _short_runs(lim, n_runs, lead_wait):
    """n runs of one frame each (1100 bits at 1200 bits a tick, a NOP between them) on bed 0, with the latest
    laser-off delay the block allows, after a WAIT of lead_wait frames. Returns the point to run it from and the
    list."""
    b = lim.beds[0]
    cx, cy = -550, (b["y_min"] + b["y_max"]) // 2
    R = xy2.rec
    on = lim.on_delay_max
    recs = [R(xy2.JUMP_SPEED, xy2.q16(40.0)), R(xy2.MARK_SPEED, xy2.q16(1200.0)), R(xy2.SCANNER_DELAYS, 0, 0),
            R(xy2.LASER_DELAYS, on, on + lim.off_minus_on_max), R(xy2.POWER, 2000), R(xy2.JUMP_ABS, cx, cy),
            R(xy2.WAIT, lead_wait)]
    for i in range(n_runs):
        recs += [R(xy2.MARK_ABS, cx + (1100 if i % 2 == 0 else 0), cy), R(xy2.NOP)]
    return (cx, cy), b"".join(recs + [R(xy2.WAIT, 2000), R(xy2.POWER, 0), R(xy2.END)])


@pytest.mark.parametrize("on_max, off_max", [(1000, 1000), (1000, 4000), (2500, 2500), (0, 5000), (1000, 4001),
                                             (1000, 6000), (1000, 32767), (2500, 32767)])
def test_no_list_a_well_formed_block_accepts_ends_in_list_error(L, on_max, off_max):
    """The third review's second finding. The executor keeps a gate edge that lands beyond its 512-frame ring in a
    list of 8 (XY2_FAR). A limits block could allow a laser-off delay of up to 35,267 (17.6 ms), and with it runs a
    frame long left more than 8 edges waiting: both walks passed the list, the fake ran it to END and the core
    ended it with fault LIST_ERROR. A block is now well formed only if on_delay_max + off_minus_on_max, the latest
    laser-off delay a list can set, is at most 5000 (250 frames); the C core and Python decide it alike. Under every
    well-formed block here, lists of 12 and of 300 one-frame runs at that latest delay run to END on the core and on
    the fake, with render's frames."""
    lim = xy2.default_limits()
    lim.on_delay_max, lim.off_minus_on_max = on_max, off_max
    raw = lim.pack()
    ok = _well_formed(raw)
    assert bool(L.t_limits_ok(raw)) == ok
    if ok:
        for n_runs, lead_wait in ((12, 0), (12, 250), (300, 0), (300, 250)):
            start, blob = _short_runs(lim, n_runs, lead_wait)
            assert xy2.check_list(blob, lim) is None and xy2core.check_list(blob, lim) is None
            fr = xy2.render(blob, start=start)
            core, fake = _devices(lim)
            for dev in (core, fake):
                rep = _report_from(dev, blob, start)
                assert (rep["end"], xy2.FAULT_NAMES[rep["fault"]], rep["ticks"]) == (1, "none", fr["ticks"]), \
                    (n_runs, lead_wait, type(dev).__name__)
            _same_frames(fr, core.list_frames())
    assert ok == (on_max + off_max <= 5000)


def test_limits_laser_off_delay_has_a_ceiling_in_c_and_python(L):
    """on_delay_max + off_minus_on_max at most 5000 (2.5 ms), in C and in Python alike: 5000 is well formed, 5001 is
    not, wherever the two fields put it. The core and the fake refuse to store a block over it. The default block
    has 2000."""
    d = xy2.default_limits()
    assert d.on_delay_max + d.off_minus_on_max == 2000 and L.t_limits_ok(d.pack()) and _well_formed(d.pack())
    for on_min, on_max, off_max, ok in ((0, 1000, 4000, True), (0, 1000, 4001, False), (-2500, 2500, 2500, True),
                                        (-2500, 2500, 2501, False), (0, 0, 5000, True), (0, 0, 5001, False),
                                        (-200, -100, 5100, True), (-200, -100, 5101, False), (0, 1000, 6000, False),
                                        (0, 1000, 32767, False), (-2500, -2500, 7500, True), (0, 2500, 0, True)):
        lim = xy2.default_limits()
        lim.on_delay_min, lim.on_delay_max, lim.off_minus_on_max = on_min, on_max, off_max
        raw = lim.pack()
        assert bool(L.t_limits_ok(raw)) == _well_formed(raw) == ok, (on_min, on_max, off_max)
    rng = random.Random(12)
    seen = {True: 0, False: 0}
    for _ in range(3000):                                        # and they agree wherever the fields land
        lim = xy2.default_limits()
        lim.on_delay_min = rng.choice([0, -600, -2500])
        lim.on_delay_max = rng.randrange(lim.on_delay_min, 2501)
        lim.off_minus_on_max = rng.choice([rng.randrange(0, 32768), 5000 - lim.on_delay_max + rng.randrange(-2, 3)])
        raw = lim.pack()
        ok = lim.off_minus_on_max >= 0 and lim.on_delay_max + lim.off_minus_on_max <= 5000
        assert bool(L.t_limits_ok(raw)) == _well_formed(raw) == ok
        seen[ok] += 1
    assert min(seen.values()) > 500, seen
    for dev in (xy2core.CoreDevice(flash=None), xy2.FakeXy2Device(flash=None)):
        for off_max, code in ((4001, xy2.BAD_ARG), (4000, None)):
            lim = xy2.default_limits()
            lim.off_minus_on_max, lim.writes = off_max, 1
            dev.set_inputs(service=True)
            dev.write(xy2.make_packet(xy2.LIMITS_WRITE, 5, lim.pack()))
            rt, _, rp = xy2.parse_packet(dev.read(4096)[:-1])
            assert (xy2.NAK_FMT.unpack(rp)[0] if rt == xy2.R_NAK else None) == code, (type(dev).__name__, off_max)
    assert xy2.OFF_DELAY_CEIL == 5000


def _answers(dev, steps):
    """Send each step's packet to a device and name what came back; a callable step is run on the device instead."""
    out = []
    for seq, s in enumerate(steps, 1):
        if callable(s):
            s(dev)
            continue
        t, p = s
        try:
            dev.write(xy2.make_packet(t, seq, p))
        except Exception as e:                                     # the model raised where the firmware answers
            out.append(f"raises {type(e).__name__}")
            continue
        raw = dev.read(4096)
        if not raw:
            out.append("no reply")
            continue
        rt, rseq, rp = xy2.parse_packet(raw[:-1])
        assert rseq == seq
        if rt == xy2.R_NAK:
            code, rule, index = xy2.NAK_FMT.unpack(rp)
            out.append(f"NAK {xy2.NAK_NAMES.get(code, code)} rule {rule} index {index}")
        else:
            out.append("ACK" if rt == xy2.R_ACK else f"reply 0x{rt:02x} {rp.hex()}")
    return out


def _malformed_cases():
    """(label, steps) for packets a correct host never sends: wrong payload lengths, a list number that is not 1 or
    2, a bed the limits block no longer has, and a correction table's CRC after a new load has begun."""
    P = struct.pack
    one = xy2.rec(xy2.END)
    end1 = (xy2.LIST_END, P("<BII", 1, 1, zlib.crc32(one)))
    load1 = [(xy2.LIST_BEGIN, P("<BI", 1, 1)), (xy2.LIST_DATA, P("<BI", 1, 0) + one), end1]
    hold = b"".join([xy2.rec(xy2.WAIT, 60000), xy2.rec(xy2.END)])  # a list that is still running after one frame
    run_hold = [(xy2.LIST_BEGIN, P("<BI", 1, 2)), (xy2.LIST_DATA, P("<BI", 1, 0) + hold),
                (xy2.LIST_END, P("<BII", 1, 2, zlib.crc32(hold))), (xy2.ARM, b""), (xy2.EXECUTE, b"\x01")]
    lim1 = xy2.default_limits()
    lim1.beds = lim1.beds[:1]
    lim1.writes = 1
    cfg3 = xy2.CONFIG_FMT.pack(xy2.PROTO, 250, 1, 0, 0, 0, 0, 0, 3)
    one_bed = [(xy2.CONFIG, cfg3), lambda d: d.set_inputs(service=True), (xy2.LIMITS_WRITE, lim1.pack())]
    dx = (np.arange(65 * 65).reshape(65, 65) % 7).astype(np.int16)
    tab = xy2.CorrectionTable(dx, -dx, 1024)                       # not all zero: stale cells would show in a CRC
    cb = tab.blob()
    cells = tab.n ** 2
    begin = (xy2.CORR_BEGIN, P("<HH", tab.n, tab.step))
    table = [begin] + [(xy2.CORR_DATA, P("<I", f) + cb[4 * f:4 * min(f + 255, cells)]) for f in range(0, cells, 255)]
    old_crc = (xy2.CORR_END, P("<IB", zlib.crc32(cb), 1))
    zero_crc = (xy2.CORR_END, P("<IB", zlib.crc32(xy2.CorrectionTable.zero().blob()), 1))
    cases = []
    for name, t, sizes in (("CONFIG", xy2.CONFIG, (0, 12, 14)), ("LIST_BEGIN", xy2.LIST_BEGIN, (0, 4, 6)),
                           ("LIST_DATA", xy2.LIST_DATA, (0, 2, 4)), ("LIST_END", xy2.LIST_END, (0, 8, 10)),
                           ("EXECUTE", xy2.EXECUTE, (0, 2)), ("GOTO", xy2.GOTO, (0, 3, 5)),
                           ("CORR_BEGIN", xy2.CORR_BEGIN, (0, 3, 5)), ("CORR_DATA", xy2.CORR_DATA, (0, 3)),
                           ("CORR_END", xy2.CORR_END, (0, 4, 6))):
        for n in sizes:
            body = (b"\x01" + bytes(n))[:n]
            cases.append((f"{name} with {n} bytes", [(t, body)]))
            cases.append((f"{name} with {n} bytes, armed", [(xy2.ARM, b""), (t, body)]))
    cases += [
        ("LIMITS_WRITE with 127 bytes", [lambda d: d.set_inputs(service=True), (xy2.LIMITS_WRITE, lim1.pack()[:-1])]),
        ("LIST_DATA and LIST_END with wrong lengths while a list is being loaded",
         load1[:2] + [(xy2.LIST_DATA, b"\x01\x00"), (xy2.LIST_END, b"\x01" + bytes(7)), end1]),
        ("GOTO with 3 bytes, then 4, while a list runs",
         run_hold + [(xy2.GOTO, bytes(3)), (xy2.GOTO, P("<hh", 0, 11058))]),
        ("CORR_END with 4 bytes while a table is being loaded", table + [(xy2.CORR_END, bytes(4)), old_crc]),
    ]
    for lst in (0, 3):
        cases += [(f"LIST_BEGIN for list {lst}", [(xy2.LIST_BEGIN, P("<BI", lst, 1))]),
                  (f"LIST_DATA for list {lst}", load1[:1] + [(xy2.LIST_DATA, P("<BI", lst, 0) + one)]),
                  (f"LIST_END for list {lst}", [(xy2.LIST_END, P("<BII", lst, 0, 0))]),
                  (f"LIST_END for list {lst} with list 1 loaded", load1 + [(xy2.LIST_END, P("<BII", lst, 1, zlib.crc32(one)))]),
                  (f"EXECUTE for list {lst}", load1 + [(xy2.ARM, b""), (xy2.EXECUTE, bytes([lst]))])]
    cases += [
        ("CONFIG bed 3, a one-bed limits block, then GOTO", one_bed + [(xy2.GOTO, P("<hh", 0, 11058))]),
        ("CONFIG bed 3, a one-bed limits block, then a list", one_bed + load1),
        ("a table loaded, CORR_BEGIN, a bad CRC, then the old table's CRC",
         table + [old_crc, begin, (xy2.CORR_END, P("<IB", 1, 1)), old_crc]),
        ("a table loaded, a refused CORR_BEGIN, then the old table's CRC",
         table + [old_crc, (xy2.CORR_BEGIN, P("<HH", 64, 1024)), old_crc]),
        # the table's memory is not cleared by CORR_BEGIN: cells a load does not send keep what they held
        ("a table loaded, CORR_BEGIN, then the old table's CRC over no new data", table + [old_crc, begin, old_crc]),
        ("a table loaded, CORR_BEGIN, then a zero table's CRC over no new data", table + [old_crc, begin, zero_crc]),
        ("half a table, then the whole table's CRC", table[:6] + [old_crc]),
        ("a 33 x 33 load over a 65 x 65 table with no new data",
         table + [old_crc, (xy2.CORR_BEGIN, P("<HH", 33, 2048)),
                  (xy2.CORR_END, P("<IB", zlib.crc32(cb[:4 * 33 * 33]), 1))]),
        ("a table loaded twice, the second with its ACK lost and CORR_END sent again",
         table + [old_crc] + table + [old_crc, old_crc]),
    ]
    return cases


def test_the_fake_answers_malformed_packets_as_the_core_does():
    """The C core and FakeXy2Device give the same reply to every packet here, step by step: payloads of the wrong
    length (NAK BAD_ARG, and the fake does not raise), lists 0 and 3, a bed that a new limits block no longer has
    (both go back to bed 0), and the old correction table's CRC after CORR_BEGIN (no table is loaded then, and the
    table's memory keeps the cells a new load does not send)."""
    differ = []
    for label, steps in _malformed_cases():
        core = _answers(xy2core.CoreDevice(ticks_per_status=100), steps)
        fake = _answers(xy2.FakeXy2Device(ticks_per_status=100), steps)
        if core != fake:
            differ.append(f"{label}: C core {core}, fake {fake}")
    assert not differ, "\n".join(differ)
    # the cases reach what they are meant to: the reviewer's four findings, as the C core answers them
    cases = dict(_malformed_cases())
    core = lambda label: _answers(xy2core.CoreDevice(ticks_per_status=100), cases[label])    # noqa: E731
    bad_arg = "NAK BAD_ARG rule 0 index 0"
    assert core("GOTO with 3 bytes") == [bad_arg] and core("LIST_END for list 3") == [bad_arg]
    assert core("GOTO with 3 bytes, then 4, while a list runs")[-3:] == ["ACK", bad_arg, "NAK BUSY rule 0 index 0"]
    assert core("CONFIG bed 3, a one-bed limits block, then GOTO") == ["ACK"] * 3
    assert core("CONFIG bed 3, a one-bed limits block, then a list") == ["ACK"] * 5
    assert core("a table loaded, CORR_BEGIN, a bad CRC, then the old table's CRC")[-3:] == \
        ["ACK", "NAK CORR_CRC rule 0 index 0", "NAK CORR_CRC rule 0 index 0"]
    assert core("a table loaded, CORR_BEGIN, then a zero table's CRC over no new data")[-1] == \
        "NAK CORR_CRC rule 0 index 0"


def test_a_new_limits_block_unloads_the_correction_table():
    """A correction table is checked against `corr_max` only at CORR_END (rule 14), so a table loaded under one
    limits block must not stay in force under a block that forbids it. Before firmware 2.0.8, a 900-bit table loaded
    under the default block (`corr_max` 1024) stayed loaded and enabled after a block with `corr_max` 10 was written,
    and a repeated CORR_END for it got ACK, on the core and on the fake alike. Now an accepted LIMITS_WRITE unloads
    and disables the table, as it invalidates the lists: STATUS has no CORR flag, the old table's CORR_END alone finds
    no table (NAK CORR_CRC), a repeated LIMITS_WRITE (stale count, NAK BAD_ARG) changes nothing, a fresh load of the
    old table is refused against the new block (NAK LIMIT, rule CORR), and a table within the new `corr_max` loads
    and stays loaded when a LIMITS_WRITE is refused. A load in progress is left alone: its CORR_END is checked
    against the block in force then."""
    def load(bits):
        """The packets that send a 65 x 65 table with every entry `bits`, and its CORR_END (enable)."""
        tab = xy2.CorrectionTable(np.full((65, 65), bits, np.int16), np.full((65, 65), bits, np.int16), 1024)
        cb = tab.blob()
        data = [(xy2.CORR_DATA, struct.pack("<I", f) + cb[4 * f:4 * (f + 255)]) for f in range(0, 65 * 65, 255)]
        end = (xy2.CORR_END, struct.pack("<IB", zlib.crc32(cb), 1))
        return [(xy2.CORR_BEGIN, struct.pack("<HH", 65, 1024))] + data, end

    def block(corr_max, writes):
        lim = xy2.default_limits()
        lim.corr_max, lim.writes = corr_max, writes
        return xy2.LIMITS_WRITE, lim.pack()

    old, old_end = load(900)
    small, small_end = load(10)
    sent = len(old)                                                # CORR_BEGIN and the CORR_DATA packets of one table
    crc, bad_arg = "NAK CORR_CRC rule 0 index 0", "NAK BAD_ARG rule 0 index 0"
    limit = f"NAK LIMIT rule {xy2.R_CORR} index 0"                 # every entry is the same size: grid point 0
    want =(["ACK"] * sent + ["ACK"]                               # the 900-bit table loads under corr_max 1024
            + ["ACK", crc, bad_arg]                                # the new block; the old CORR_END; the block again
            + ["ACK"] * sent + [limit]                             # the old table sent again: over the new corr_max
            + ["ACK"] * sent + ["ACK", bad_arg]                    # a 10-bit table loads; a refused block leaves it
            + ["ACK"] * sent + ["ACK", limit])                     # a load in progress, corr_max 5, then its CORR_END
    want_on = [True, False, False, False, False, True, True, False, False]
    for dev in (xy2core.CoreDevice(ticks_per_status=100), xy2.FakeXy2Device(ticks_per_status=100)):
        on = []

        def flag(d):                                               # is the table enabled (STATUS's CORR flag)?
            d.write(xy2.make_packet(xy2.STATUS, 0, b""))
            on.append(bool(xy2.STATUS_FMT.unpack_from(xy2.parse_packet(d.read(4096)[:-1])[2])[0] & xy2.FL_CORR))

        got = _answers(dev, old + [old_end, flag, lambda d: d.set_inputs(service=True),
                                   block(10, 1), flag, old_end, flag, block(10, 1), flag]
                       + old + [old_end, flag] + small + [small_end, flag, block(10, 1), flag]
                       + small + [block(5, 2), flag, small_end, flag])
        name = type(dev).__name__
        assert got == want, f"{name}: {[(i, g, w) for i, (g, w) in enumerate(zip(got, want)) if g != w]}"
        assert on == want_on, f"{name}: the CORR flag after each step {on}"
        dev.write(xy2.make_packet(xy2.LIMITS_READ, 0, b""))
        assert xy2.Limits.unpack(xy2.parse_packet(dev.read(4096)[:-1])[2][:xy2.LIMITS_SIZE]).corr_max == 5


@pytest.mark.parametrize("dev_type", [xy2core.CoreDevice, xy2.FakeXy2Device])
def test_the_driver_loads_its_correction_table_again_after_a_limits_write(program, dev_type):
    """The driver's side of the test above. Firmware 2.0.8 unloads the table at LIMITS_WRITE, and the driver's
    model of what a list does (last_run) is rendered with the driver's table. Before this, write_limits() left the
    controller with no table and the driver with one. Now it loads the table again: one the new block allows is in
    force afterwards, and one it forbids is refused by name, with the block written and no table on either side."""
    tab = xy2.CorrectionTable(np.full((65, 65), 900, np.int16), np.full((65, 65), -900, np.int16), 1024)
    card, dev, cfg = make(program, dev=dev_type(ticks_per_status=2000), correction=tab)
    assert card.status()["flags"] & xy2.FL_CORR
    dev.service = True
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.power_max -= 1                                             # a block that still allows the table
    card.write_limits(new)
    assert card.status()["flags"] & xy2.FL_CORR and card.correction is tab
    new.corr_max = 10                                              # and one that forbids it
    with pytest.raises(xy2.Nak) as e:
        card.write_limits(new)
    assert (e.value.code, e.value.rule) == (xy2.LIMIT, xy2.R_CORR)
    assert card.read_limits().corr_max == 10                       # the block is written all the same
    assert not card.status()["flags"] & xy2.FL_CORR and card.correction is None


class _LosesTheAck:
    """A link that loses the reply to the first LIMITS_WRITE. The controller acts on the packet all the same."""

    def __init__(self, dev):
        self.dev, self.lost, self.writes = dev, False, 0

    def write(self, data):
        self.dev.write(data)
        if xy2.parse_packet(bytes(data).rstrip(b"\0"))[0] == xy2.LIMITS_WRITE:
            self.writes += 1
            if not self.lost:
                self.lost = True
                self.dev.read(4096)

    def read(self, n):
        return self.dev.read(n)

    def __getattr__(self, name):
        return getattr(self.dev, name)


@pytest.mark.parametrize("dev_type", [xy2core.CoreDevice, xy2.FakeXy2Device])
def test_a_limits_write_whose_ack_is_lost_still_loads_the_table_again(program, dev_type):
    """What the fourth review found in the test above's fix. When the ACK to LIMITS_WRITE is lost, the resend is
    refused for its stale count of writes (NAK BAD_ARG), and write_limits() raised that before it loaded the table
    again: the block was written, the controller had no table, and the driver still modeled one. Now the block read
    back says whether BAD_ARG was a refusal or a lost ACK. A block the controller really refuses still raises, and
    leaves the table in force on both sides."""
    tab = xy2.CorrectionTable(np.full((65, 65), 9, np.int16), np.full((65, 65), -9, np.int16), 1024)
    link = _LosesTheAck(dev_type(ticks_per_status=2000))
    card, dev, cfg = make(program, dev=link, correction=tab)
    link.dev.service = True
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.power_max -= 1
    got = card.write_limits(new)                                   # the first reply is lost; the resend gets BAD_ARG
    assert link.writes == 2 and got.power_max == new.power_max == card.read_limits().power_max
    assert card.status()["flags"] & xy2.FL_CORR and card.correction is tab
    bad = xy2.Limits.unpack(got.pack())
    bad.on_delay_max, bad.off_minus_on_max = 4000, 4000            # not well formed (2.0.7): refused, nothing written
    with pytest.raises(xy2.Nak) as e:
        card.write_limits(bad)
    assert e.value.code == xy2.BAD_ARG and card.read_limits().hash == got.hash
    assert card.status()["flags"] & xy2.FL_CORR and card.correction is tab


@pytest.mark.parametrize("dev_type", [xy2core.CoreDevice, xy2.FakeXy2Device])
def test_a_table_loaded_switched_off_is_not_switched_on_by_a_limits_write(program, dev_type):
    """Also from the fourth review: write_limits() loaded the driver's table again with enable on, so a table
    loaded with enable=False was switched on by a limits write. The driver's `correction` is now the table in
    force: a table loaded switched off is not it, is not modeled in last_run, and is not loaded again."""
    tab = xy2.CorrectionTable(np.full((65, 65), 9, np.int16), np.full((65, 65), -9, np.int16), 1024)
    card, dev, cfg = make(program, dev=dev_type(ticks_per_status=2000))
    card.load_correction(tab, enable=False)
    assert not card.status()["flags"] & xy2.FL_CORR and card.correction is None
    dev.service = True
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.power_max -= 1
    card.write_limits(new)
    assert not card.status()["flags"] & xy2.FL_CORR and card.correction is None
    card.load_correction(tab)
    assert card.status()["flags"] & xy2.FL_CORR and card.correction is tab


@pytest.mark.parametrize("dev_type", [xy2core.CoreDevice, xy2.FakeXy2Device])
def test_a_limits_write_that_fails_after_the_write_keeps_the_drivers_table(program, dev_type):
    """What the fifth review found in the fix above: it dropped the driver's table as soon as the block was
    written, so when the read back then got no reply, write_limits() raised with the table gone, and the next
    open() loaded none: later lists would have run uncorrected with nothing said. The driver drops its table only
    when the controller refuses it for the new block. After any other failure it keeps it, and open() loads it."""
    tab = xy2.CorrectionTable(np.full((65, 65), 9, np.int16), np.full((65, 65), -9, np.int16), 1024)
    inner = dev_type(ticks_per_status=2000)

    class DeafAfterTheWrite:
        """The link dies once LIMITS_WRITE has been answered."""
        dead = False

        def write(self, data):
            if not self.dead:
                inner.write(data)

        def read(self, n):
            return b"" if self.dead else inner.read(n)

    link = DeafAfterTheWrite()
    card, dev, cfg = make(program, dev=link, correction=tab)
    inner.service = True
    new = xy2.Limits.unpack(card.read_limits().pack())
    new.power_max -= 1
    req = card._req

    def req_then_dead(ptype, *a, **kw):
        out = req(ptype, *a, **kw)
        if ptype == xy2.LIMITS_WRITE:
            link.dead = True
        return out
    card._req = req_then_dead
    with pytest.raises(xy2.NoReply):
        card.write_limits(new)                                     # written; the read back gets no reply
    assert card.correction is tab
    link.dead, card._req = False, req
    assert card.read_limits().power_max == new.power_max and not card.status()["flags"] & xy2.FL_CORR
    card.open()                                                    # the next open() loads the table again
    assert card.status()["flags"] & xy2.FL_CORR and card.correction is tab
