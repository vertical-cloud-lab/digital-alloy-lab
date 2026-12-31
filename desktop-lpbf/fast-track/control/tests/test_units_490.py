"""Issue 490's pieces on their own: the load angle, the contact names, the SHT45 and the dew point, the spread check,
the PicoScope's acquisition (a fake driver) and the Pi node's new inputs and camera."""
import ctypes
import math
import threading
import time

import numpy as np
import pytest

from ftctl import contacts, spread, stroke
from ftctl.config import Config
from ftctl.hw import sht45


# ------------------------------------------------------------------------------------------------ the load angle
def test_load_fraction_round_trip_and_limits():
    for load in (0.0, 0.23, 0.5, 0.85, 1.0):
        assert stroke.load_fraction(stroke.error_for_load(load, 6.096), 6.096) == pytest.approx(load, abs=1e-12)
    assert stroke.load_fraction(-3.048, 6.096) == pytest.approx(math.sin(math.pi / 4))      # sign doesn't matter
    assert stroke.load_fraction(20.0, 6.096) == 1.0                                         # past a full step: stalled
    assert math.isnan(stroke.load_fraction(1.0, float("nan")))


def test_stroke_watch_levels():
    cfg = Config().stroke
    w = stroke.StrokeWatch(cfg)
    assert w.judge("piston", "step", 1.219, 6.096)[0] == "ok"                 # 2 counts: 31 %
    lvl, load, text = w.judge("piston", "step", 3.048, 6.096)                 # 5 counts: 71 %: the piston warns
    assert lvl == "warn" and load == pytest.approx(0.707, abs=1e-3) and "gap" in text
    assert w.judge("recoater", "spread", 6.096, 12.192)[0] == "stop"          # 2 counts on the blade: 71 %: stops
    assert w.judge("piston", "step", 5.5, 6.096)[0] == "stop"                 # 99 %
    assert w.judge("recoater", "spread", 3.048, 12.192)[0] == "ok"            # 1 count: 38 %


def test_stroke_watch_rise():
    cfg = Config().stroke
    w = stroke.StrokeWatch(cfg)
    levels = [w.judge("piston", "step", e, 6.096)[0] for e in [0.6096] * 5 + [1.8288] * 5]   # 16 % -> 45 %
    assert levels[:9] == ["ok"] * 9 and levels[9] == "rise"
    s = w.summary()["piston:step"]
    assert s["n"] == 10 and s["baseline_load"] == pytest.approx(0.156, abs=1e-3) and s["warnings"] == 1


# ------------------------------------------------------------------------------------------------ contacts
def _closed():
    return dict(ESTOP_OK=True, LID_CLOSED=True, TUBE_CLOSED=True, KEY_ON=True, WATER_OK=True, K6_RELEASED=False,
                PUMP_ON=True, ON_BATTERY=False, DI_OK=True, window=30.0, beam_tube=25.0, loop_supply_C=22.0)


@pytest.mark.parametrize("key,text", [("ESTOP_OK", "E-stop"), ("LID_CLOSED", "lid"), ("TUBE_CLOSED", "beam tube"),
                                      ("KEY_ON", "key")])
def test_each_device_named(key, text):
    cfg = Config()
    s = _closed()
    s[key] = False
    names = contacts.open_contacts(s, cfg)
    assert len(names) == 1 and text in names[0]


def test_cooling_string_diagnosis():
    cfg = Config()
    s = _closed()
    s.update(WATER_OK=False, K6_RELEASED=True)                    # K6 dropped, cleanly
    assert "flow switch" in contacts.cooling_diagnosis(s, cfg) and contacts.cooling_only(s, cfg)
    s["PUMP_ON"] = False
    assert "pump" in contacts.cooling_diagnosis(s, cfg)
    s.update(PUMP_ON=True, loop_supply_C=26.0)
    assert "26.0 C" in contacts.cooling_diagnosis(s, cfg)
    s.update(loop_supply_C=22.0, K6_RELEASED=False)               # dropped, but its NC didn't close: welded
    assert "disagree" in contacts.cooling_diagnosis(s, cfg)


def test_temperature_switches_named_by_their_parts():
    cfg = Config()
    s = _closed()
    s["beam_tube"] = 70.0                                          # within 10 K of the 75 C switches
    names = contacts.open_contacts(s, cfg)
    assert len(names) == 1 and "beam tube's temperature switches" in names[0]
    s["beam_tube"] = 25.0
    assert "failed open" in contacts.describe_open(s, cfg)        # nothing named: the switch itself, a latch, wiring


# ------------------------------------------------------------------------------------------------ SHT45
def test_sht45_crc_and_conversion():
    assert sht45.crc8(bytes([0xBE, 0xEF])) == 0x92                 # Sensirion's worked example
    raw_t, raw_rh = 0x6666, 0x8000                                 # 25.0 C; 56.5 % RH
    b = bytes([raw_t >> 8, raw_t & 0xFF]) + bytes([sht45.crc8(bytes([raw_t >> 8, raw_t & 0xFF]))])
    b += bytes([raw_rh >> 8, raw_rh & 0xFF]) + bytes([sht45.crc8(bytes([raw_rh >> 8, raw_rh & 0xFF]))])
    t, rh = sht45.convert(b)
    assert t == pytest.approx(-45 + 175 * 0x6666 / 65535) and rh == pytest.approx(-6 + 125 * 0x8000 / 65535)
    with pytest.raises(ValueError):
        sht45.convert(b[:2] + bytes([b[2] ^ 1]) + b[3:])           # a bad CRC is never a reading


def test_dew_point_against_the_cooling_table():
    # cooling/README.md §2.4's table: 22 C at 50 % RH -> 11.1 C (Magnus, Sonntag's coefficients)
    assert sht45.dew_point_C(22.0, 50.0) == pytest.approx(11.1, abs=0.05)
    assert sht45.dew_point_C(22.0, 100.0) == pytest.approx(22.0, abs=1e-9)
    assert sht45.margin_K(22.0, 85.0, 20.6) < 2.0 < sht45.margin_K(22.0, 80.0, 20.6)
    assert math.isnan(sht45.margin_K(float("nan"), 50.0, 22.0))


def test_sht45_reader_reads_nan_after_two_failures():
    class Bus:
        def i2c_rdwr(self, *msgs):
            raise OSError("no ack")
    pytest.importorskip("smbus2")
    s = sht45.Sht45(i2c=Bus(), min_period_s=0.0)
    t, rh = s.read()
    assert math.isnan(t) and math.isnan(rh)


# ------------------------------------------------------------------------------------------------ the spread check
@pytest.mark.parametrize("bed", ["d40", "d25", "t3"])
def test_spread_check_clean_bump_bare(bed):
    cfg = Config().for_bed(bed)
    area = cfg.scan_field.area
    for seed in range(3):
        clean = spread.check(spread.synthetic_frame(area, cfg.spread, None, seed), cfg.spread, area)
        assert clean["ok"] and clean["bump_mm2"] == 0.0 and clean["bare_mm2"] == 0.0
        bump = spread.check(spread.synthetic_frame(area, cfg.spread, "bump", seed), cfg.spread, area)
        assert bump["fails"] == ["bumps"] and bump["bump_mm2"] > 1.0 and bump["bare_mm2"] == 0.0
        bare = spread.check(spread.synthetic_frame(area, cfg.spread, "bare", seed), cfg.spread, area)
        assert bare["fails"] == ["bare"] and bare["bare_mm2"] > 3.0 and bare["bump_mm2"] == 0.0


def test_spread_check_takes_rgb_and_refuses_a_frame_off_the_bed():
    cfg = Config()
    area = cfg.scan_field.area
    img = spread.synthetic_frame(area, cfg.spread, None, 1)
    assert spread.check(np.stack([img] * 3, axis=2), cfg.spread, area)["ok"]
    with pytest.raises(ValueError):
        spread.check(np.ones((8, 8)), cfg.spread, area)


# ------------------------------------------------------------------------------------------------ PicoScope
class FakePs:
    """The parts of picosdk.ps4000a the recorder calls, streaming a ramp."""

    def __init__(self):
        self.PS4000A_CHANNEL = {f"PS4000A_CHANNEL_{c}": i for i, c in enumerate("ABCDEFGH")}
        self.PS4000A_COUPLING = {"PS4000A_AC": 0, "PS4000A_DC": 1}
        self.PS4000A_RANGE = {f"PS4000A_{k}": i for i, k in enumerate(
            ["10MV", "20MV", "50MV", "100MV", "200MV", "500MV", "1V", "2V", "5V", "10V", "20V", "50V"])}
        self.PS4000A_TIME_UNITS = {"PS4000A_US": 3}
        self.PS4000A_RATIO_MODE = {"PS4000A_RATIO_MODE_NONE": 0}
        self.StreamingReadyType = lambda f: f
        self.bufs = {}
        self.calls = []
        self.running = False
        self.next = 0

    def ps4000aOpenUnit(self, h, serial):
        self.calls.append("open")
        return 0

    def ps4000aMaximumValue(self, h, p):
        ctypes.cast(p, ctypes.POINTER(ctypes.c_int16))[0] = 32767
        return 0

    def ps4000aSetChannel(self, h, ch, en, coupling, rng, off):
        self.calls.append(("channel", ch, coupling, rng))
        return 0

    def ps4000aSetDataBuffer(self, h, ch, ptr, n, seg, mode):
        self.bufs[ch] = (ptr, n)
        return 0

    def ps4000aRunStreaming(self, h, interval, units, pre, post, autostop, ratio, mode, n):
        self.running = True
        self.calls.append(("run", interval._obj.value if hasattr(interval, "_obj") else None))
        return 0

    def ps4000aGetStreamingLatestValues(self, h, cb, param):
        if not self.running:
            return 0
        n = 1000
        for ch, (ptr, size) in self.bufs.items():
            for i in range(n):
                ptr[i] = (self.next + i) % 1000 + ch
        self.next += n
        cb(h, n, 0, 0, 0, 0, 0, None)
        return 0

    def ps4000aStop(self, h):
        self.running = False
        self.calls.append("stop")
        return 0

    def ps4000aCloseUnit(self, h):
        self.calls.append("close")
        return 0


class FakeFunctions:
    @staticmethod
    def assert_pico_ok(status):
        assert status == 0


def test_picoscope_streams_a_layer_into_its_group(tmp_path):
    h5py = pytest.importorskip("h5py")
    from ftctl.hw.picoscope import PicoScope4824A, range_key
    assert range_key(10.0) == "PS4000A_10V" and range_key(2.0) == "PS4000A_2V" and range_key(3.0) == "PS4000A_5V"
    ps = FakePs()
    rec = PicoScope4824A(Config().recorder, ps=ps, functions=FakeFunctions(), buffer_samples=4096)
    rec.open(str(tmp_path / "b-scope.h5"))
    assert [c for c in ps.calls if c[0] == "channel"][1][2] == 0               # B, the AE sensor, AC-coupled
    rec.arm(3, 12.5)
    time.sleep(0.05)
    out = rec.stop(3, 13.0)
    rec.arm(3, 20.0)                                                             # the layer again, after a hold
    time.sleep(0.02)
    rec.stop(3, 20.5)
    rec.close()
    assert ps.calls[-1] == "close" and out["samples"] > 0
    with h5py.File(tmp_path / "b-scope.h5", "r") as f:
        g = f["layer_00003"]
        assert g.attrs["t0"] == 12.5 and g.attrs["dt"] == pytest.approx(1e-6)
        assert sorted(g) == sorted(c[1] for c in Config().recorder.channels)
        assert len({g[k].shape[0] for k in g}) == 1                              # one clock: equal lengths
        assert g["photodiode"].attrs["volts_per_count"] == pytest.approx(10.0 / 32767)
        assert "layer_00003_redo1" in f


# ------------------------------------------------------------------------------------------------ the Pi node
def test_pi_node_monitor_inputs_room_loop_and_camera():
    from gpiozero.pins.mock import MockFactory
    from ftctl.hw.pinode import MODBUS_DI, IN_PINS, PiCamera, PiIoNode, RemoteCamera, RemoteIoNode, serve
    # PR 675's wire list: WATER_OK and LID_CLOSED on GPIO 2 and 3, with or without the module (PR 510 had moved them
    # to the module for the SHT45's I2C1)
    assert IN_PINS["WATER_OK"] == 2 and IN_PINS["LID_CLOSED"] == 3
    assert not {"WATER_OK", "LID_CLOSED"} & set(MODBUS_DI)
    bits = [True] * 8
    bits[MODBUS_DI["TUBE_CLOSED"]] = False
    state = {"di": True}

    def di():
        if not state["di"]:
            raise IOError("no answer")
        return bits

    class Cam:
        def capture_array(self, name):
            return np.full((60, 90, 3), 128, dtype=np.uint8)

    f = MockFactory()
    node = PiIoNode(pin_factory=f, tc_reader=lambda ch: 25.0, volt_reader=lambda ch: 1.0, watchdog_s=5.0,
                    di_reader=di, room_reader=lambda: (22.5, 48.0), loop_pv=lambda: 21.9,
                    camera=PiCamera(cam=Cam(), binning=3))
    srv = serve(node, "127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        pc = RemoteIoNode("127.0.0.1", port)
        f.pin(2).drive_low()                          # 24 V on both: the cooling string closed, the lid closed
        f.pin(3).drive_low()
        s = pc.snapshot()
        assert s["DI_OK"] is True and s["ESTOP_OK"] is True and s["TUBE_CLOSED"] is False
        assert s["WATER_OK"] is True and s["LID_CLOSED"] is True
        assert s["room_C"] == 22.5 and s["room_rh_pct"] == 48.0 and s["loop_supply_C"] == 21.9
        state["di"] = False                                                      # the module stops answering
        s = pc.snapshot()
        assert s["DI_OK"] is False and s["ESTOP_OK"] is False                 # the module's inputs read open
        assert s["WATER_OK"] is True and s["LID_CLOSED"] is True              # the GPIO ones don't depend on it
        cam = RemoteCamera("127.0.0.1", port, out_dir=f"/tmp/ftctl-cam-{port}")
        shot = cam.capture("powder", 7)
        assert shot["image"].shape == (20, 30) and abs(float(shot["image"].mean()) - 128 / 255) < 1e-6
        assert shot["path"].endswith("00007-powder.npy")
    finally:
        srv.shutdown()
        node.close()


def test_zaber_following_error_in_um():
    from ftctl.hw.zaber import ZaberAxis
    pytest.importorskip("zaber_motion")

    class Settings:
        def __init__(self, unit_ok):
            self.unit_ok = unit_ok

        def get(self, name, unit=None):
            assert name == "encoder.pos.error"
            if unit is not None and not self.unit_ok:
                raise RuntimeError("no conversion")
            return 1.5 if unit is not None else 32.0          # 32 microsteps = half a full step

    class Ax:
        def __init__(self, ok):
            self.settings = Settings(ok)

    a = ZaberAxis(Ax(True), "piston", 48.0, 200.0)
    assert a.following_error_um() == 1.5
    b = ZaberAxis(Ax(False), "piston", 48.0, 200.0)
    assert b.following_error_um() == pytest.approx(6.096 / 2)
