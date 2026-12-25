"""The whole-machine review of the scan board (issue 551, study-rev-a1/review/system): one test for each finding that
this branch fixes, each run on the Python fake and on the firmware's C core.

None of this is a safety function. The scan board's permits and the firmware's checks protect the laser, the optics
and the build; people are protected by the interlock chain, which doesn't pass through this code.
"""
import pathlib
import sys

import pytest

from ftctl.config import Config
from ftctl.hw import xy2
from ftctl.hw.xy2 import FakeXy2Device, Xy2Scan

FW = pathlib.Path(__file__).resolve().parents[1] / "xy2-100" / "firmware" / "test"
sys.path.insert(0, str(FW))
import xy2core  # noqa: E402

HEALTHY = 0x7FBFA                 # control code 0-1-1, the status word 0xFDFD (MSB first), even parity
ALL_ONES = 0xFFFFF                # no head on J2, or the head's side unpowered: the board biases STATUS high


def device(kind: str, **kw):
    kw.setdefault("ticks_per_status", 2000)
    if kind == "core":
        if not xy2core.available():
            pytest.skip("no C compiler")
        return xy2core.CoreDevice(**kw)
    return FakeXy2Device(**kw)


def make(program, kind, dev=None, **kw):
    cfg = Config()
    dev = dev or device(kind)
    kw.setdefault("heartbeat_hz", 0)
    kw.setdefault("reply_timeout_s", 0.02)
    card = Xy2Scan(cfg, program.timing(), link=dev, **kw)
    card.open()
    return card, dev, cfg


BOTH = pytest.mark.parametrize("kind", ["fake", "core"])


# ---------------------------------------------------------------------------------------------------- S2
# Frames that are not a head's, whatever the mask says: a stuck line of either polarity, each fixed bit wrong, and
# the two status bytes differing. (Bit n of the status word is bit n + 1 of the 20-bit frame.)
NOT_A_HEAD = {"all ones": ALL_ONES, "all zeros": 0,
              "bit 9 reads 1": HEALTHY | 1 << 10, "bit 8 reads 0": HEALTHY & ~(1 << 9),
              "bit 1 reads 1": HEALTHY | 1 << 2, "bit 0 reads 0": HEALTHY & ~(1 << 1),
              "the two bytes differ": HEALTHY ^ 1 << 16}


@BOTH
@pytest.mark.parametrize("why", sorted(NOT_A_HEAD))
def test_s2_no_head_is_refused_with_no_mask_set(program, kind, why):
    """S2: with no status mask set anywhere (the state of a new board), ARM is refused while the STATUS frame isn't a
    head's, and "head OK" isn't reported."""
    card, dev, cfg = make(program, kind, status_mask=0)
    assert card.limits.status_mask_min == 0 and dev.cfg["status_mask"] == 0
    dev.set_inputs(head_raw=HEALTHY)
    assert card.status()["flags"] & xy2.FL_HEAD_OK
    card.arm()                                               # a healthy head: accepted
    card.disarm()
    dev.set_inputs(head_raw=NOT_A_HEAD[why])
    assert not card.status()["flags"] & xy2.FL_HEAD_OK
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HEAD
    card.load_layer(program.layer(0), cfg.laser)
    with pytest.raises(xy2.Nak) as e:
        card.start()                                         # start() arms first: the same refusal, and no list runs
    assert e.value.code == xy2.HEAD and not card.busy()
    assert not any(card.head_status().values())              # and the supervisor's own read says nothing is OK


@BOTH
@pytest.mark.parametrize("why", ["all ones", "all zeros", "bit 9 reads 1", "the two bytes differ"])
def test_s2_head_dying_in_a_list_stops_it_with_no_mask_set(program, kind, why):
    """S2: the head dies while a list runs and no mask is set: the controller's own poll stops the list and latches
    HEAD_STATUS, instead of marking on until the supervisor's 0.2 s check."""
    card, dev, cfg = make(program, kind, status_mask=0)
    dev.set_inputs(head_raw=HEALTHY)
    planned = card.load_layer(program.layer(0), cfg.laser)
    card.start()
    card.status()
    assert card.busy()
    dev.set_inputs(head_raw=NOT_A_HEAD[why])                 # the firmware's next 1 ms poll sees it
    st = card.status()
    assert st["fault"] == xy2.F_HEAD_STATUS and not st["flags"] & (xy2.FL_BUSY | xy2.FL_ARMED | xy2.FL_GATE_EN)
    rep = card.report()
    assert rep["end"] == 3 and rep["fault"] == xy2.F_HEAD_STATUS
    assert 0 < rep["ticks"] < card.last_run["ticks"] and planned["t_list"] > 0
    dev.set_inputs(head_raw=HEALTHY)                         # the head is back: a person clears the fault and re-arms
    card.reset_fault()
    card.arm()


@BOTH
def test_s2_default_mask_requires_power_and_temperature(program, kind):
    """S2: unless told otherwise the driver's CONFIG asks the controller for PowerOK and TempOK (both copies), the
    bits the supervisor itself requires, so the controller stops within its 1 ms poll when either drops. A frame with
    its fixed bits right and PowerOK low is a live head reporting a fault."""
    card, dev, cfg = make(program, kind)
    want = sum(1 << (b + 1) | 1 << (b + 9) for b in (card.status_bits["power"], card.status_bits["temp"]))
    assert dev.cfg["status_mask"] == want == card.status_mask
    for bit, key in ((7, "power"), (6, "temp")):
        low = HEALTHY & ~(1 << (bit + 1)) & ~(1 << (bit + 9))        # both copies low: the fixed bits still fit
        dev.set_inputs(head_raw=HEALTHY)
        assert card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=True)
        card.load_layer(program.layer(0), cfg.laser)
        card.start()
        card.status()
        assert card.busy()
        dev.set_inputs(head_raw=low)
        st = card.status()
        assert st["fault"] == xy2.F_HEAD_STATUS and not st["flags"] & xy2.FL_BUSY
        hs = card.head_status()
        assert not hs[key] and hs["pos_x"] and hs["pos_y"]
        dev.set_inputs(head_raw=HEALTHY)
        card.reset_fault()


@BOTH
def test_s2_where_the_status_word_sits_is_the_limits_blocks(program, kind):
    """The word's place in the 20-bit frame (status_shift) lives in the limits block, beside the mask the bench
    sets: a head whose frame differs from the documented one is a limits write with the SERVICE jumper, not a new
    firmware build. A value past 4 isn't a frame's, and the block is refused."""
    card, dev, cfg = make(program, kind, status_mask=0)
    assert card.limits.status_shift == 1 and card.limits.as_dict()["status_shift"] == 1
    new = xy2.Limits.unpack(card.limits.pack())
    new.status_shift = 0                                     # this head's word starts one bit later
    dev.service = True
    got = card.write_limits(new)
    dev.service = False
    assert got.status_shift == 0
    dev.set_inputs(head_raw=HEALTHY)                         # the documented frame no longer fits
    with pytest.raises(xy2.Nak) as e:
        card.arm()
    assert e.value.code == xy2.HEAD
    dev.set_inputs(head_raw=HEALTHY >> 1)
    card.arm()
    assert card.head_status() == dict(pos_x=True, pos_y=True, temp=True, power=True)
    bad = bytearray(xy2.default_limits().pack())
    bad[37] = 5
    bad[124:128] = xy2.struct.pack("<I", xy2.zlib.crc32(bytes(bad[:124])))
    with pytest.raises(ValueError):
        xy2.Limits.unpack(bytes(bad))
    if kind == "core":
        assert not xy2core.lib().t_limits_ok(bytes(bad))


def test_s2_c_and_python_agree_on_what_a_heads_frame_is():
    """The firmware's xy2_head_frame_ok() and the driver's head_frame_ok() decide alike, over every frame that has the
    fixed bits somewhere and a spread of others; and no place for the word lets a stuck line pass."""
    if not xy2core.available():
        pytest.skip("no C compiler")
    L = xy2core.lib()
    import random
    rng = random.Random(7)
    frames = [0, ALL_ONES, HEALTHY] + [xy2.head_frame(w << 8 | w, sh, c) for w in range(256) for sh in range(5)
                                       for c in (0, 0b011, 0b111)]
    frames += [rng.randrange(1 << 20) for _ in range(20000)]
    frames += [HEALTHY ^ 1 << b for b in range(20)]
    for sh in range(xy2.STATUS_SHIFT_MAX + 1):
        for raw in frames:
            assert bool(L.xy2_head_frame_ok(raw, sh)) == xy2.head_frame_ok(raw, sh), (hex(raw), sh)
        assert not xy2.head_frame_ok(ALL_ONES, sh) and not xy2.head_frame_ok(0, sh)
    assert xy2.head_frame() == HEALTHY and xy2.head_word(HEALTHY) == xy2.HEAD_OK_WORD
    # one flipped bit anywhere in the status word is caught (the control code and the parity slot aren't checked:
    # only Novanta's manual gives them)
    assert [b for b in range(20) if xy2.head_frame_ok(HEALTHY ^ 1 << b)] == [0, 17, 18, 19]
