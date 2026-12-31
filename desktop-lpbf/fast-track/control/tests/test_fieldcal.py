"""Field correction without correXion (ftctl.fieldcal; xy2-100/calibration.md): the grid, the fit, the table."""
import numpy as np
import pytest

from ftctl import backref, fieldcal as fc
from ftctl.config import Config
from ftctl.hw.xy2 import FakeXy2Device, MARK_ABS, Xy2Error, Xy2Scan, iter_records


def test_grid_inside_field_and_target():
    g = fc.grid_points(5.0, 60.0)
    assert len(g) == 101                                    # 113 in the field circle, less 12 at the lens axis
    assert np.all(np.abs(g) <= 38.0) and np.all(np.hypot(*g.T) <= 30.0 + 1e-9)
    assert len(fc.grid_points(10.0, 60.0)) == 25            # 29 less 4
    assert len(fc.grid_points(5.0, 60.0, r_min_mm=0)) == 113 and len(fc.grid_points(10.0, 60.0, r_min_mm=0)) == 29


def test_grid_keeps_out_of_the_back_reflection_keep_out():
    """The Dec 26 audits (optics F14, controls C-26): the grid put a cross on the lens axis, 12 of its 113 crosses
    reached inside the 15 mm keep-out, and the L sat 2.1 mm from the axis."""
    cfg = Config()
    axis, r = backref.axis_xy(cfg.scan), cfg.backref.r_min_mm
    for pitch in (5.0, 10.0):
        for g in (fc.grid_points(pitch, 60.0), fc.grid_points(pitch, 60.0 - pitch, shift_mm=pitch / 2)):   # and the check grid
            lay = fc.grid_layer(g)
            assert backref.axis_distance(lay.segs, axis).min() >= r
            assert backref.check_layer(cfg.backref, axis, lay) == ([], [])     # the supervisor's own rule passes it
            L = np.asarray(lay.segs)[-2:]
            assert backref.axis_distance(L, axis).min() > 50.0                 # the L is on the far side from the axis
            assert np.hypot(*L.reshape(-1, 2).T).max() <= 30.0                 # and inside the Ø60 field
            assert L[0][0] == L[0][2] and L[0][1] - L[0][3] == 3.0             # long leg along +Y, 3 mm
            assert L[1][1] == L[1][3] and L[1][2] - L[1][0] == 1.5             # short leg along +X, 1.5 mm
    old = fc.grid_points(5.0, 60.0, r_min_mm=0)             # the grid as it was
    assert fc.cross_axis_distance(old, axis).min() == 0.0   # a cross centered on the lens axis
    with pytest.raises(ValueError, match="keep-out"):
        fc.grid_layer(old)                                  # a burn layer is refused where it is built


def test_the_driver_refuses_a_layer_inside_the_keep_out(program):
    """load_layer() itself checks the keep-out, so a bench script that skips the supervisor cannot burn the old grid."""
    cfg = Config()
    old = fc.grid_layer(fc.grid_points(5.0, 60.0, r_min_mm=0), r_min_mm=0)     # forced past grid_layer's own check
    dev = FakeXy2Device(ticks_per_status=5000)
    card = Xy2Scan(cfg, program.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, bed="s2cal")
    card.open()
    with pytest.raises(Xy2Error, match="back-reflection keep-out") as e:
        card.load_layer(old, cfg.laser)
    assert e.value.refusal == "BR_RULE"
    assert not any(dev.lists.get(k) for k in (1, 2))        # nothing reached the controller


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
    """101 crosses at 5 mm, measured to +-15 um an axis (a flatbed scan at 2400 dpi against a glass grid): the spot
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
