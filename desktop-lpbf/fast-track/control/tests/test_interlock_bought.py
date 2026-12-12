"""The bought-parts chain: every safety relay with the YLR's two loops passes the same 1,048,576-transition check."""
import pytest

from ftctl import interlock_bought as ib


@pytest.mark.parametrize("relay", ["G9SE-201", "PNOZ s4", "LG5924", "LG5925", "SC10-2roe"])
def test_each_relay_with_two_laser_loops(relay):
    r = ib.reachability(relay, "2 loops")
    assert r["transitions"] == 1_048_576
    assert r["emission_reachable"] and r["emission_with_a_contact_open"] == 0
    assert r["outputs_closed_without_reset"] == 0
    sf = ib.single_faults(relay, "2 loops")
    assert all(x["unsafe_demands"] == 0 for x in sf)
    assert all(x["detected_when_operated_alone"] for x in sf)


def test_one_loop_laser_needs_k5_on_the_second_output():
    with_k5 = {x["fault"]: x for x in ib.single_faults("G9SE-201", "1 loop + K5")}
    without = {x["fault"]: x for x in ib.single_faults("G9SE-201", "1 loop")}
    assert all(x["unsafe_demands"] == 0 for x in with_k5.values())
    assert with_k5["welded:K5"]["detected_when_operated_alone"]          # K5's feedback blocks re-arming
    assert not with_k5["welded:relay output 1"]["detected_when_operated_alone"]   # needs a proof test
    assert without["welded:relay output 1"]["unsafe_demands"] > 0       # output 1 welded: the beam stays on


def test_a_relay_without_cross_monitoring_hides_stuck_contacts():
    sf = ib.single_faults("no cross-monitoring", "2 loops")
    assert all(x["unsafe_demands"] == 0 for x in sf)                    # still stops on each demand...
    assert not any(x["detected_when_operated_alone"] for x in sf if x["fault"].startswith("stuck_closed"))


def test_glovebox_switches_keep_every_single_fault_safe_but_caps_opened_together_mask_each_other():
    """The chamber run's glovebox adds a window cover and two glove-port caps to the series chain (10 devices)."""
    sf = ib.single_faults("G9SE-201", "2 loops", devices=ib.GLOVEBOX_DEVICES,
                          cycles={"cap_cycle": ("glove_cap_1", "glove_cap_2")})
    assert len(sf) == 22 and all(x["unsafe_demands"] == 0 for x in sf)
    assert all(x["detected_when_operated_alone"] for x in sf)
    caps = [x for x in sf if "glove_cap" in x["fault"]]
    assert len(caps) == 4 and not any(x["detected_by_cap_cycle"] for x in caps)   # caps off together: masked
