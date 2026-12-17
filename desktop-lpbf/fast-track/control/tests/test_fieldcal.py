"""Field correction without correXion (ftctl.fieldcal; xy2-100/calibration.md): the grid, the fit, the table."""
import numpy as np

from ftctl import fieldcal as fc
from ftctl.config import Config
from ftctl.hw.xy2 import FakeXy2Device, MARK_ABS, Xy2Scan, iter_records


def test_grid_inside_field_and_target():
    g = fc.grid_points(5.0, 60.0)
    assert len(g) == 113
    assert np.all(np.abs(g) <= 38.0) and np.all(np.hypot(*g.T) <= 30.0 + 1e-9)
    assert len(fc.grid_points(10.0, 60.0)) == 29


def test_grid_layer_burns_through_the_controller(program):
    cfg = Config()
    g = fc.grid_points(5.0, 60.0)
    lay = fc.grid_layer(g)
    assert len(lay) == 2 * len(g) + 2                       # two strokes a cross, and the L
    dev = FakeXy2Device(ticks_per_status=5000)
    # the grid is burned on S2's calibration plate: its bed in the limits block, so the grid's points pass the box
    card = Xy2Scan(cfg, program.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, bed="s2cal")
    card.open()
    assert card.bed == 3 and dev.cfg["bed"] == 3
    lt = card.load_layer(lay, cfg.laser)
    recs = list(iter_records(dev.lists[card.list_no]))
    assert sum(1 for r in recs if r[0] == MARK_ABS) == len(lay)
    assert lt["t_list_xy2"] < 1.0                            # a fraction of a second at 500 mm/s


def test_round_trip_between_frames():
    sc = Config().scan
    sc.swap_xy, sc.flip_y = True, True
    P = np.array([[1.0, 2.0], [-3.0, 5.5]])
    assert np.allclose(fc.to_machine(sc, fc.to_field(sc, P)), P)


def test_exact_measurements_give_an_exact_correction():
    r = fc.simulate(pitch_mm=5.0, sigma_um=0.0)
    assert r["before"]["max_um"] > 300                       # the made-up head is off by ~0.4 mm
    assert r["after_true"]["rms_um"] < 3.0                   # 16-bit rounding (2.7 um a bit) and the fit's order


def test_simulated_calibration_meets_the_target():
    """113 crosses at 5 mm, measured to +-15 um an axis (a flatbed scan at 2400 dpi against a glass grid): the spot
    lands within ~10 um RMS and under 35 um anywhere in the calibrated field (calibration.md §3)."""
    r = fc.simulate(pitch_mm=5.0, sigma_um=15.0)
    assert r["after_true"]["rms_um"] < 15.0 and r["after_true"]["max_um"] < 35.0
    r10 = fc.simulate(pitch_mm=10.0, sigma_um=15.0)
    assert r10["after_true"]["rms_um"] < 20.0


def test_table_loads_and_corrects_on_the_controller(program):
    cfg = Config()
    K16 = cfg.scan.K() / 16
    g = fc.grid_points(5.0, 60.0)
    C = fc.to_field(cfg.scan, g)
    M = C * 1.002 + np.array([0.3, -0.2]) + 1e-5 * np.c_[C[:, 0] * C[:, 1] ** 2, -C[:, 1] * C[:, 0] ** 2] / 30
    ff = fc.fit(C, M, deg=4)
    assert abs(ff.scale - 1.002) < 2e-3 and np.max(ff.resid_um) < 2.0
    tab = fc.table(ff, K16)
    dev = FakeXy2Device(ticks_per_status=5000)
    card = Xy2Scan(cfg, program.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, correction=tab)
    card.open()
    assert dev.corr_enabled and np.array_equal(dev.corr.dx, tab.dx)
    up = fc.config_update(cfg.scan, ff)
    assert up["K_bits_per_mm"] == cfg.scan.K() / ff.scale   # the cubic term's share of the scale stays in K
    assert abs(up["y_offset_mm"] - (cfg.scan.y_offset_mm - 0.2)) < 0.05
