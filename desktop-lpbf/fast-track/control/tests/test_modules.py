"""Issue 544: FT-1's swappable build modules (ftctl/modules.py; desktop-lpbf/fast-track/build-modules/README.md).

The tall Ø40 (v40) for vertical tensile bars needs the BYU screw drive's 120 mm; every module identifies itself by a
resistor in its plug; a module that isn't the recipe's, or a recipe taller than the module, stops the run before the
purge; the tall module's plate is stroked through its travel in the purge to flush the air under it; the BYU drive homes
up after the recoater; and no scan starts until the frame has settled after the spread."""
import math

import pytest

from ftctl.config import DRIVES, PARKS, Config, scan_field
from ftctl.modules import MODULES, ID_PULLUP_OHM, ID_SUPPLY_V, module_for_ohm, ohm_from_volts, piston_window, powder_plan
from ftctl.scanprog import synthetic


def test_the_tall_module_takes_the_byu_drive_and_the_shallow_ones_keep_their_window():
    v = Config().for_bed("v40")
    mo = v.motion
    assert mo.drive == "byu-screw" and mo.piston_travel_mm == DRIVES["byu-screw"] == 150.0
    assert (mo.piston_build_start_mm, mo.piston_min_mm) == (145.5, 30.3)
    assert mo.piston_build_start_mm - mo.piston_min_mm >= MODULES["v40"].build_mm      # 115.2 mm for a 110 mm build
    assert mo.parks_in_travel() and (mo.park_left_x, mo.park_right_x) == PARKS["v40"]
    assert v.scan_field == scan_field("FT-1", "v40") and v.scan_field.area == ("circle", 39.6)
    for bed in ("d40", "d25", "t3"):                       # unchanged on the X-VSR20A: its whole 20 mm
        m = Config().for_bed(bed).motion
        assert m.drive == "x-vsr20a" and (m.piston_build_start_mm, m.piston_min_mm) == (15.5, 0.3)
    m = Config(motion=Config().motion.__class__(drive="byu-screw")).for_bed("d40").motion
    assert (m.piston_build_start_mm, m.piston_min_mm) == (145.5, 130.3)     # the top 20 mm of the long drive


def test_no_drive_short_of_the_tall_stroke_carries_it():
    with pytest.raises(ValueError, match="120 mm"):
        piston_window(MODULES["v40"], DRIVES["x-vsr20a"])


def test_each_id_resistor_names_its_module_and_nothing_else_does():
    for m in MODULES.values():
        v = m.id_volts()
        assert 0.1 < v < ID_SUPPLY_V - 0.5
        assert module_for_ohm(ohm_from_volts(v)) is m
        assert module_for_ohm(m.id_ohm * 1.02) is m        # 1 % parts and the pull-up's tolerance
    ohms = sorted(m.id_ohm for m in MODULES.values())
    assert all(b > 1.3 * a for a, b in zip(ohms, ohms[1:]))   # far enough apart that no tolerance overlaps
    assert module_for_ohm(ohm_from_volts(ID_SUPPLY_V)) is None                  # open: nothing plugged in
    assert module_for_ohm(0.0) is None and module_for_ohm(float("nan")) is None  # shorted, or not wired
    assert module_for_ohm(ID_PULLUP_OHM * 5) is None                            # not one of ours


def test_powder_plan_against_the_hoppers():
    v = powder_plan(MODULES["v40"], 3567, 0.030)           # three vertical blanks, 107 mm
    assert 300 < v["dosed_g"] < 340 and v["refills"] == 0 and v["lots"] < 1.0
    t = powder_plan(MODULES["t3"], 367, 0.030)              # three flat blanks, 11 mm
    assert t["dosed_g"] < MODULES["t3"].hopper_g and t["refills"] == 0
    d = powder_plan(MODULES["d40"], 500, 0.030)             # a 15 mm build outgrows MK-08's 40 g
    assert d["refills"] == 1 and 0 < d["hopper_dry_after_layer"] < 500


def _fault_code(r):
    return r.summary.get("fault", {}).get("code")


def test_a_wrong_module_stops_the_run_before_anything_moves_or_heats(rig):
    r = rig(Config().for_bed("t3"), prog=synthetic(3, size=10.0))
    r.w.module_ohm = MODULES["d40"].id_ohm                 # the shallow Ø40 is in; the recipe is for T3
    r.run(3)
    assert _fault_code(r) == "MODULE_MISMATCH"
    r.assert_safe()
    assert not r.m.piston.homed and not r.m.recoater.homed
    assert not any(e["code"] == "ON" and e["kind"] == "heaters" for e in r.log.events)
    assert not r.log.layers


@pytest.mark.parametrize("ohm, bed, ok", [(math.inf, "d40", False),          # nothing plugged in
                                          (3.3e3, "d40", False),             # not one of ours
                                          (math.nan, "d40", True),           # not wired, on the X-VSR20A: trusted
                                          (math.nan, "v40", False)])         # not wired, on the BYU drive: refused
def test_the_id_reading(rig, ohm, bed, ok):
    r = rig(Config().for_bed(bed), prog=synthetic(2, size=10.0))
    r.w.module_ohm = ohm
    s = r.run(2, finish=False)
    if ok:
        assert s["result"] == "complete", s.get("fault")
        assert any(e["code"] == "MODULE_ID" for e in r.log.events)
    else:
        assert _fault_code(r) == "MODULE_MISMATCH"
        assert not r.m.piston.homed


def test_a_recipe_taller_than_its_module_is_refused_before_the_purge(rig):
    prog = synthetic(510, size=4.0)                        # 15.3 mm: over the shallow Ø40's 15 mm
    r = rig(Config().for_bed("d40"), prog=prog)
    r.run(510)
    assert _fault_code(r) == "MODULE_MISMATCH"
    assert "15.30 mm tall" in r.summary["fault"]["message"]
    assert not r.m.piston.homed and not r.log.layers
    r2 = rig(Config().for_bed("v40"), prog=prog)            # the tall Ø40 takes it: checked, then built
    r2.sup.check_module()
    r2.sup.check_recipe(list(range(510)))
    assert any(e["code"] == "POWDER" for e in r2.log.events)


def test_the_tall_module_refuses_a_well_hotter_than_its_seals(rig):
    from dataclasses import replace
    prog = synthetic(20, size=4.0)
    for bed, setpoint, offset, refused in (("v40", 250.0, 0.0, True), ("v40", 200.0, 10.0, True),
                                           ("v40", 200.0, 0.0, False), ("v40", 210.0, -20.0, True),
                                           ("d40", 250.0, 0.0, False)):
        cfg = Config().for_bed(bed)
        cfg.thermal = replace(cfg.thermal, setpoint_C=setpoint, block_offset_K=offset)
        r = rig(cfg, prog=prog)
        if refused:
            r.run(20)
            assert _fault_code(r) == "MODULE_MISMATCH"
            assert "FKM" in r.summary["fault"]["message"]
            assert not r.m.piston.homed and not r.log.layers
        else:
            r.sup.check_module()
            r.sup.check_recipe(list(range(20)))


def test_the_tall_module_flushes_its_tube_homes_up_and_settles_before_each_scan(rig):
    cfg = Config().for_bed("v40")
    r = rig(cfg, prog=synthetic(3, size=10.0))
    mo = cfg.motion
    homes, lows = [], []
    for ax in (r.m.piston, r.m.recoater):
        h = ax.home

        def home(wait=True, _ax=ax, _h=h):
            homes.append((r.clock.now(), _ax.name))
            return _h(wait)
        ax.home = home
    mv = r.m.piston.move_abs

    def move_abs(pos, *a, **k):
        if abs(pos - mo.piston_min_mm) < 1e-9:
            lows.append(r.sup.sm.state.value if hasattr(r.sup.sm, "state") else "")
            pcts.append(r.sup.snap["o2_pct"])
        return mv(pos, *a, **k)
    pcts = []
    r.m.piston.move_abs = move_abs
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s.get("fault")
    assert len(lows) == MODULES["v40"].deadleg_strokes                     # three strokes to the bottom ...
    assert all(x in ("PURGE", "") for x in lows)                            # ... all in the purge, the plate bare
    assert all(p < cfg.gas.deadleg_below_pct for p in pcts)                 # ... once the box is mostly argon
    assert any(e["code"] == "DEADLEG" for e in r.log.events) and r.sup.times["deadleg_s"] > 0
    # every homing: the recoater first, the piston only once it's done; the piston homes up, to the drive's top
    names = [n for _, n in homes]
    assert names == ["recoater", "piston", "recoater", "piston"]
    assert r.m.piston.home_pos == mo.piston_travel_mm
    for row in r.log.layers:                                                 # the frame's ring from the stop
        assert row["t_scan_start"] - row["t_recoat_end"] >= cfg.scan_settle_s - 1e-6
    assert r.m.piston.position() < mo.piston_build_start_mm


def test_the_shallow_modules_dont_flush(rig):
    r = rig(Config().for_bed("d40"), prog=synthetic(2, size=10.0))
    s = r.run(2, finish=False)
    assert s["result"] == "complete", s.get("fault")
    assert not any(e["code"] == "DEADLEG" for e in r.log.events)
    assert any(e["code"] == "MODULE" for e in r.log.events)
