"""The YLR-300-AC driver against the simulated unit, over the in-process link and over TCP, and the laser presets."""
import pytest

from ftctl import lasers
from ftctl.hw import ylr_ac


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def make(**kw):
    clk = Clock()
    sim = ylr_ac.YlrAcSim(clock=clk, **kw)
    las = ylr_ac.IpgYlrAc(serial_obj=sim, **{k: v for k, v in kw.items() if k == "p_max_W"})
    return sim, las, clk


def test_open_reads_identity_and_floor():
    sim, las, _ = make(rnc_pct=12.0)
    las.open()
    assert las.identity["firmware"] == "SIM-YLR-AC"
    assert las.min_setpoint_pct == 12.0                    # RNC raises the data sheet's 10 %
    assert sim.log[:4] == ["RFV", "RSN", "RET", "RNC"]


def test_analog_mode_configure_emission_and_power():
    sim, las, clk = make()
    las.open()
    with pytest.raises(ylr_ac.YlrAcError):
        las.emission(True)                                 # hardware emission control still on: EMON starts nothing
    las.configure()
    assert sim.log[-5:] == ["EEC", "EMOD", "DGM", "DLE", "ABF"]
    las.emission(True)
    r = las.readiness()
    assert r["emission"] and r["startup"] and r["ext_control"] and r["modulation"]
    sim.analog_V, sim.gate = 5.0, True                     # the scan card: 5 V and LASERON
    assert sim.power_W() == 0.0                            # still in the 3 s start-up
    clk.t = 3.1
    assert not las.readiness()["startup"]
    assert sim.power_W() == pytest.approx(150.0)
    assert las.query("ROP") == "150.0"
    sim.gate = False
    assert las.query("ROP") == "Off"
    las.emission(False)
    assert not las.emitting()


def test_mode_changes_refused_while_emitting():
    sim, las, _ = make()
    las.open()
    las.configure()
    las.emission(True)
    with pytest.raises(ylr_ac.YlrAcError, match="emission is on"):
        las.configure()                                    # the driver checks first
    with pytest.raises(ylr_ac.YlrAcError, match="Emission is on"):
        las.command("DEC")                                 # and the unit refuses too
    las.emission(False)
    las.configure()


def test_serial_mode_setpoint_floor_and_range():
    sim = ylr_ac.YlrAcSim(rnc_pct=12.0, clock=Clock())
    las = ylr_ac.IpgYlrAc(serial_obj=sim, power_source="serial")
    las.open()
    las.configure()
    i = sim.log.index("DEC")
    assert sim.log[i:i + 6] == ["DEC", "EMOD", "DGM", "DLE", "ABF", "SDC 0.0"] and "EEC" not in sim.log
    assert las.set_setpoint_pct(50.0) == 50.0
    with pytest.raises(ValueError):
        las.set_setpoint_pct(11.0)                         # below RNC (12 %)
    with pytest.raises(ValueError):
        las.set_setpoint_pct(101.0)
    with pytest.raises(ValueError):
        las.set_setpoint_pct(float("nan"))
    with pytest.raises(ylr_ac.YlrAcError, match="Out of Range"):
        las.command("SDC 5.0")                             # the unit's own check
    cfg = lasers.preset("ylr-300-ac")
    assert las.set_power_W(150.0, cfg) == pytest.approx(50.0)
    with pytest.raises(ValueError, match="below the laser's minimum"):
        las.set_power_W(5.0, cfg)                          # config's 10 % floor is under this unit's 12 %: refuse
    cfg.min_setpoint_pct = las.min_setpoint_pct            # the arrival check copies RNC into the config
    assert las.set_power_W(5.0, cfg) == pytest.approx(12.0)
    analog = ylr_ac.IpgYlrAc(serial_obj=ylr_ac.YlrAcSim())
    with pytest.raises(ylr_ac.YlrAcError):
        analog.set_power_W(100.0, cfg)                     # analog mode: the scan card sets power


def test_open_interlock_drops_emission_and_blocks_emon():
    sim, las, clk = make()
    las.open()
    las.configure()
    las.emission(True)
    sim.open_interlock()                                   # the safety relay opens the laser's interlock
    r = las.readiness()
    assert r["psu_off"] and not r["emission"]
    with pytest.raises(ylr_ac.YlrAcError, match="emission is off"):
        las.emission(True)                                 # EMON is accepted, nothing starts
    sim.close_interlock()
    las.emission(True)
    assert las.emitting()
    assert not las.status() & sum(1 << b for b in ylr_ac.FAULT_BITS)   # no supervisor fault bits in normal use


def test_key_switch_position_for_remote_emission():
    sim, las, _ = make(key="REM", emon_key="ON")           # the 300 W mock's reading of the key switch
    las.open()
    las.configure()
    with pytest.raises(ylr_ac.YlrAcError, match="Keyswitch in remote"):
        las.emission(True)
    sim.key = "ON"
    las.emission(True)
    assert las.emitting()


def test_tcp_link_against_the_simulated_unit():
    sim = ylr_ac.YlrAcSim()
    with ylr_ac.SimServer(sim) as srv:
        las = ylr_ac.IpgYlrAc(host="127.0.0.1", tcp_port=srv.port, timeout=1.0)
        las.open()
        las.configure()
        las.emission(True)
        assert las.emitting()
        assert las.readings()["min_setpoint_pct"] == "10.0"
        with pytest.raises(ylr_ac.YlrAcError):
            las.command("XYZ")                             # BCMD
        las.close()                                        # EMOFF, then the socket
        assert not sim.emission_on


def test_presets_and_option_table():
    L = lasers.preset("ylr-300-ac")
    assert L.p_max_W == 300.0 and L.setpoint_pct(300.0) == 100.0 and L.setpoint_pct(30.0) == pytest.approx(10.0)
    assert L.analog_V(150.0) == pytest.approx(5.0)
    assert lasers.preset("ylr-400-sm-eos").p_max_W == 400.0          # config.Laser's default unchanged
    ids = [r["id"] for r in lasers.table()]
    assert "ylr-300-ac" in ids and len(ids) == len(lasers.OPTIONS)
    assert "ylr_ac" in lasers.OPTIONS["ylr-300-ac"]["backend"]


def test_power_check_against_the_scan_program():
    meta = {"psets": {"nominal": {"P_hatch": 255.0, "P_contour": 150.0}}}
    ok = lasers.power_check(meta, lasers.preset("ylr-300-ac"))
    assert ok["ok"] and ok["use_pct"] == 85.0
    small = lasers.power_check(meta, lasers.preset("ylr-200-ac"))
    assert not small["ok"] and small["over"] == ["nominal.P_hatch"]
    assert lasers.power_check({}, lasers.preset("ylr-200-ac"))["known"] is False
    assert ok["warn"] is None


def test_power_check_warns_on_thin_headroom_and_uses_the_measured_maximum():
    # The process run's AlSi10Mg set: 297 W at the laser, 99 % of a YLR-300-AC with the optics as drawn.
    meta = {"psets": {"fast": {"P_hatch": 297.0, "P_contour": 150.0}}}
    nominal = lasers.preset("ylr-300-ac")
    pc = lasers.power_check(meta, nominal)
    assert pc["ok"] and pc["use_pct"] == 99.0 and pc["warn"] and "headroom" in pc["warn"]
    # A used unit measured on arrival at 285 W at 100 %: the same program is refused, not clamped to 285 W.
    used = lasers.preset("ylr-300-ac")
    used.calibration = ((10.0, 27.0), (50.0, 140.0), (100.0, 285.0))
    pc = lasers.power_check(meta, used)
    assert not pc["ok"] and pc["over"] == ["fast.P_hatch"] and pc["limit_W"] == 285.0
    assert used.setpoint_pct(297.0) == 100.0     # what would have happened without the check
    # A measured table above the rating doesn't raise the limit: the rating still caps it.
    hot = lasers.preset("ylr-300-ac")
    hot.calibration = ((10.0, 31.0), (100.0, 310.0))
    assert lasers.power_check(meta, hot)["limit_W"] == 300.0


def test_simulate_refuses_a_laser_too_small_for_the_program(tmp_path):
    from ftctl.__main__ import main
    from ftctl.scanprog import find_program
    if find_program() is None:
        pytest.skip("the process worker's scan program is not on this machine")
    assert main(["simulate", "--layers", "1", "--laser", "ylr-200-ac", "--out", str(tmp_path)]) == 2


def test_simulate_warns_when_the_program_leaves_little_headroom(tmp_path, monkeypatch, capsys):
    from ftctl.__main__ import main
    from ftctl.scanprog import find_program
    if find_program() is None:
        pytest.skip("the process worker's scan program is not on this machine")
    # The as-drawn program's 255 W is 85 % of a YLR-300-AC: below the 95 % line, so lower the line to see the warning.
    monkeypatch.setattr(lasers, "HEADROOM_WARN_PCT", 80.0)
    assert main(["simulate", "--layers", "1", "--laser", "ylr-300-ac", "--out", str(tmp_path)]) == 0
    err = capsys.readouterr().err
    assert "warning:" in err and "headroom" in err
