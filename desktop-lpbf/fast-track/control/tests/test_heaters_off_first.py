"""heaters(False) drops the heater supply first (the Dec 31 check of the Dec 26 controls audit's C-38;
audit-dec26/recheck/c38-fable-check.md on PR 294's branch).

It used to tell the plate's controller, then the block's, then drop HEAT_EN. With the plate's SOLO not answering,
the first call raised and HEAT_EN stayed on: K1 in, the supply live and the block's loop running. This branch does
not have C-38 itself (the lid and the E-stop before arming); that comes with the join of the control programs."""
import pytest

from ftctl.faults import Code, Fault


def heating(rig):
    r = rig()
    r.sup.connect()
    r.sup.heaters(True)
    assert r.m.io.out["HEAT_EN"] and r.sup.heating and r.m.plate.running and r.m.block.running
    return r


def dead(*a, **k):
    raise OSError("SOLO plate: no response")


def test_the_heater_supply_goes_off_when_a_controller_does_not_answer(rig):
    r = heating(rig)
    r.m.plate.run = r.m.plate.set_sv = dead
    with pytest.raises(OSError, match="no response"):
        r.sup.heaters(False)                                  # the error still reaches the caller, to be logged
    assert not r.m.io.out["HEAT_EN"] and not r.sup.heating    # the supply is off
    assert not r.m.block.running                              # and the controller that does answer is stopped


def test_a_safe_stop_with_a_dead_heater_controller_leaves_the_supply_off(rig):
    r = heating(rig)
    r.m.plate.run = r.m.plate.set_sv = dead
    r.sup.safe_stop(Fault(Code.INTERNAL_ERROR, "a fault while heating", r.clock.now()))
    assert not r.m.io.out["HEAT_EN"] and not r.sup.heating and not r.m.block.running
    assert any(e["kind"] == "error" and "no response" in str(e) for e in r.log.events)      # and it is logged


def test_heaters_off_with_both_controllers_answering_is_as_before(rig):
    r = heating(rig)
    r.sup.heaters(False)
    assert not r.m.io.out["HEAT_EN"] and not r.sup.heating
    assert not r.m.plate.running and not r.m.block.running
    assert [e for e in r.log.events if e["kind"] == "heaters"][-1]["code"] == "OFF"
