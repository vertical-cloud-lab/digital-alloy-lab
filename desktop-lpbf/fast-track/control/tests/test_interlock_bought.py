"""The bought-parts chain: each two-channel safety relay with the YLR's two loops passes the same 1,048,576-transition
check; the LG5924, a one-channel E-stop module, has no cross-monitoring and doesn't."""
import pytest

from ftctl import interlock_bought as ib


@pytest.mark.parametrize("relay", ["G9SE-201", "PNOZ s4", "LG5925", "SC10-2roe"])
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


@pytest.mark.parametrize("relay", ["no cross-monitoring", "LG5924"])
def test_a_relay_without_cross_monitoring_hides_stuck_contacts(relay):
    sf = ib.single_faults(relay, "2 loops")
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


GLOVEBOX_INPUTS = [list(ib.DEVICES), ["window_cover"], ["glove_cap_1"], ["glove_cap_2"]]


def test_own_inputs_on_a_configurable_controller_catch_caps_opened_together():
    """ISO/TR 24119's fix for series fault masking: the window cover and each cap on its own two-channel input."""
    r = ib.reachability_inputs("SC10-2roe", "2 loops", GLOVEBOX_INPUTS)
    assert r["emission_reachable"] and r["emission_with_a_contact_open"] == 0
    assert r["outputs_closed_without_reset"] == 0
    sf = ib.single_faults_inputs("SC10-2roe", "2 loops", GLOVEBOX_INPUTS,
                                 cycles={"caps": ("glove_cap_1", "glove_cap_2"),
                                         "cover_and_caps": ("window_cover", "glove_cap_1", "glove_cap_2")})
    assert len(sf) == 22 and all(x["unsafe_demands"] == 0 for x in sf)
    assert all(x["detected_when_operated_alone"] for x in sf)
    caps = [x for x in sf if "glove_cap" in x["fault"]]
    assert len(caps) == 4 and all(x["detected_by_caps"] and x["detected_by_cover_and_caps"] for x in caps)
    cover = [x for x in sf if "window_cover" in x["fault"]]
    assert len(cover) == 2 and all(x["detected_by_cover_and_caps"] for x in cover)


def test_input_level_enumeration_matches_the_contact_level_one():
    """The controller sees only each input's two channel ANDs, so enumerating input channel states is exact."""
    groups = [["estop", "lid_a"], ["glove_cap_1"], ["glove_cap_2"]]
    a = ib.reachability_inputs("SC10-2roe", "2 loops", groups)
    b = ib.reachability_inputs("SC10-2roe", "2 loops", groups, contact_level=True)
    assert b["transitions"] == 4 * a["transitions"]                     # 2^8 contact states vs 4^3 input states
    for k in ("states", "emission_reachable", "emission_with_a_contact_open", "outputs_closed_without_reset"):
        assert a[k] == b[k]


def test_beam_tube_opened_with_the_lid_is_masked_in_series_but_not_on_its_own_input():
    service = {"service": ("lid_a", "beam_tube")}
    series = ib.single_faults("G9SE-201", "2 loops", cycles=service)
    own = ib.single_faults_inputs("SC10-2roe", "2 loops",
                                  [[d for d in ib.DEVICES if d != "beam_tube"], ["beam_tube"]], cycles=service)
    tube = lambda rows: [x for x in rows if ":beam_tube:" in x["fault"]]
    assert len(tube(series)) == 2 and not any(x["detected_by_service"] for x in tube(series))
    assert len(tube(own)) == 2 and all(x["detected_by_service"] for x in tube(own))
    assert all(x["unsafe_demands"] == 0 for x in own)


@pytest.mark.parametrize("relay", ["LG5925", "SC10-2roe"])
def test_two_contactors_in_the_laser_supply_pass_and_catch_their_own_welds(relay):
    r = ib.reachability(relay, "2 loops + 2K")
    assert r["transitions"] == 1_048_576
    assert r["emission_reachable"] and r["emission_with_a_contact_open"] == 0
    assert r["outputs_closed_without_reset"] == 0
    sf = {x["fault"]: x for x in ib.single_faults(relay, "2 loops + 2K")}
    assert {"welded:K5", "welded:K6", "welded:relay output 3"} <= set(sf)
    assert all(x["unsafe_demands"] == 0 and x["detected_when_operated_alone"] for x in sf.values())


def test_two_contactor_stage_needs_a_third_safety_output():
    assert not ib.applies("G9SE-201", "2 loops + 2K")          # 13-14 and 23-24 both drive the laser's loops
    assert ib.applies("LG5925", "2 loops + 2K") and ib.applies("G9SE-201", "2 loops")
    with pytest.raises(NotImplementedError):
        ib.step_inputs(ib.StM(), ((True, True),), False, False, False, False, ib.RELAYS["SC10-2roe"],
                       ib.LASERS["2 loops + 2K"])


def test_one_loop_laser_with_two_contactors_is_safe_on_any_single_fault():
    sf = {x["fault"]: x for x in ib.single_faults("LG5925", "1 loop + 2K")}
    assert all(x["unsafe_demands"] == 0 for x in sf.values())
    assert sf["welded:K5"]["detected_when_operated_alone"] and sf["welded:K6"]["detected_when_operated_alone"]
    assert not sf["welded:relay output 1"]["detected_when_operated_alone"]   # the loop isn't credited; K5/K6 are
