"""The closed-loop envelope (README §12): signed and hashed, narrowed never widened, checked before every layer's release;
proposals logged in mode 0, put to a person in mode 1, applied inside the envelope in mode 2; the /control record."""
import dataclasses
import json
import math

import numpy as np
import pytest

from ftctl.config import Laser
from ftctl.envelope import Envelope, EnvelopeError, Proposal, Region, apply, copy_layer, from_program, part_names
from ftctl.logger import read_h5
from ftctl.scanprog import synthetic
from ftctl.states import S
from ftctl.supervisor import Supervisor

PROG = synthetic(8)                     # one 10 x 10 mm part "S": hatch 250 W at 1200 mm/s, contour 150 W at 804
P_HATCH = PROG.meta["psets"]["syn"]["P_hatch"]


def signed(**kw):
    kw.setdefault("actions", ("power", "speed", "dwell", "respread", "remelt"))
    env = from_program(PROG, margin=0.10, signer="test lead", signed_utc="2026-12-10T16:30Z", **{
        k: v for k, v in kw.items() if k in ("actions", "max_extra_dwell_s", "sensors", "max_mode")})
    regions = dict(env.regions)
    if "max_remelts" in kw:
        r = regions["S/hatch"]
        regions["S/hatch"] = Region(r.P_W, r.v_mm_s, kw["max_remelts"])
    return dataclasses.replace(env, regions=regions, max_remelts_per_layer=kw.get("max_remelts", 0))


def sup_for(r, **kw):
    r.sup = Supervisor(r.m, r.cfg, r.prog, r.log, r.clock, **kw)
    return r.sup


def energies(log):
    return {x["layer"]: x["energy_J"] for x in log.layers if x.get("complete")}


def control(log, kind):
    return [c for c in log.control if c["kind"] == kind]


def holds(sup, reason):
    """(start, length) of each HOLD whose reason contains `reason`."""
    h = sup.sm.history
    return [(h[i][0], h[i + 1][0] - h[i][0]) for i in range(len(h) - 1) if h[i][2] == S.HOLD and reason in h[i][3]]


# ------------------------------------------------------------------ the envelope itself
def test_hash_signature_and_tamper(tmp_path):
    env = signed()
    h = env.save(tmp_path / "env.json")
    assert Envelope.load(tmp_path / "env.json", expect_sha256=h).digest() == h
    txt = (tmp_path / "env.json").read_text().replace('"max_extra_dwell_s": 30.0', '"max_extra_dwell_s": 300.0')
    (tmp_path / "bad.json").write_text(txt)
    with pytest.raises(EnvelopeError, match="does not match"):
        Envelope.load(tmp_path / "bad.json")
    dataclasses.replace(env, signer="").save(tmp_path / "unsigned.json")
    with pytest.raises(EnvelopeError, match="not signed"):
        Envelope.load(tmp_path / "unsigned.json")
    for stored in ("drop", None, 0):                     # a widened file with its hash removed, nulled or not text
        d = json.loads((tmp_path / "env.json").read_text())
        d["regions"]["S/hatch"]["P_W"] = [0.0, 400.0]
        if stored == "drop":
            del d["sha256"]
        else:
            d["sha256"] = stored
        (tmp_path / "nohash.json").write_text(json.dumps(d))
        with pytest.raises(EnvelopeError, match="no sha256"):
            Envelope.load(tmp_path / "nohash.json")
    d = json.loads((tmp_path / "env.json").read_text())
    d["max_extra_dwell_s"] = float("nan")                # Python's json writes and reads NaN
    d["sha256"] = "0" * 64
    (tmp_path / "nan.json").write_text(json.dumps(d))
    with pytest.raises(EnvelopeError, match="max_extra_dwell_s"):
        Envelope.load(tmp_path / "nan.json")


def test_narrowed_never_widened():
    env = signed()
    r = env.regions["S/hatch"]
    narrow = dataclasses.replace(env, regions=dict(env.regions, **{"S/hatch": Region((P_HATCH, r.P_W[1]), r.v_mm_s)}))
    n = env.narrow(narrow, signer="test lead")
    assert n.parent == env.digest() and n.regions["S/hatch"].P_W[0] == P_HATCH
    wide = dataclasses.replace(env, regions=dict(env.regions, **{"S/hatch": Region((0.0, 400.0), r.v_mm_s)}))
    with pytest.raises(EnvelopeError, match="never widened"):
        env.narrow(wide, signer="test lead")
    with pytest.raises(EnvelopeError, match="actions added"):
        env.narrow(dataclasses.replace(env, actions=env.actions + ("skip_part",)), signer="x")
    with pytest.raises(EnvelopeError, match="mode 3"):
        env.narrow(dataclasses.replace(env, max_mode=3), signer="x")


def test_a_wildcard_cannot_widen():
    """A '*' key that covers a part the old envelope bounded more tightly is a widening, and so is dropping a part's
    own key when a wider '*' key would then reach it."""
    r = signed().regions["S/hatch"]
    old = dataclasses.replace(signed(), regions={"S/hatch": r, "S/contour": Region((135.0, 165.0), (700.0, 900.0)),
                                                 "*/*": Region((0.0, 400.0), (1.0, 5000.0))})
    for regions in ({"*/*": Region((0.0, 400.0), (1.0, 5000.0))},
                    {"S/*": Region((0.0, 400.0), (1.0, 5000.0))},
                    {"S/contour": Region((135.0, 165.0), (700.0, 900.0)), "*/hatch": Region((0.0, 400.0), (1, 5000))}):
        w = old.widenings(dataclasses.replace(old, regions=regions))
        assert any(x.startswith("S/hatch: power") for x in w), (regions, w)
        with pytest.raises(EnvelopeError, match="never widened"):
            old.narrow(dataclasses.replace(old, regions=regions), signer="x")
    tight = dataclasses.replace(signed(), regions={"S/*": Region((140.0, 260.0), (800.0, 1300.0))})
    w = tight.widenings(dataclasses.replace(tight, regions={"S/*": tight.regions["S/*"],
                                                            "*/*": Region((0.0, 400.0), (1.0, 5000.0))}))
    assert w and all("any other part" in x for x in w)                          # a part the old one never allowed
    assert old.widenings(dataclasses.replace(old, regions={"S/hatch": r})) == []  # dropping regions narrows


def test_nan_and_odd_values_are_outside():
    env, names = signed(max_remelts=1), part_names(PROG)
    layer = PROG.layer(0)
    bad = copy_layer(layer)
    bad.power_W[:] = 1000.0
    i0, i1 = np.flatnonzero(bad.kind == 0)[0], np.flatnonzero(bad.kind == 1)[0]
    bad.power_W[[i0, i1]] = np.nan                                              # min() and max() are NaN now
    assert any("power 1000-1000 W and 1 not a number" in w for w in env.check_layer(bad, names))
    only_nan = copy_layer(layer)
    only_nan.speed_mm_s[:] = np.nan
    assert any("speed no number" in w for w in env.check_layer(only_nan, names))
    odd = copy_layer(layer)
    odd.kind[:3] = 2
    odd.power_W[:3] = 400.0
    assert any("kinds [2]" in w for w in env.check_layer(odd, names))
    assert layer.power_W.max() < 1000.0                                         # copy_layer: the recipe is untouched
    nan_prog = synthetic(3)
    nan_prog.meta["psets"]["syn"]["P_hatch"] = float("nan")
    with pytest.raises(EnvelopeError):
        from_program(nan_prog, signer="x")                                      # an envelope from a NaN recipe
    with pytest.raises(EnvelopeError, match="max_extra_dwell_s"):
        dataclasses.replace(env, max_extra_dwell_s=float("nan"))
    with pytest.raises(EnvelopeError, match="band"):
        Region((0.0, float("inf")), (1.0, 2.0))
    props = [Proposal(0, "dwell", value=float("nan")), Proposal(0, "dwell", value=1e6),
             Proposal(0, "power", "S", "hatch", float("nan")), Proposal(0, "remelt", "S", value=float("nan")),
             Proposal(0, "remelt", "S", value=1.5), Proposal(0, "power", "S", "Hatch", P_HATCH),
             Proposal(3, "power", "S", "hatch", P_HATCH), Proposal(0, "power", "S", "hatch", "250"),
             Proposal(0, "dwell", value=True), Proposal(0, "power", ["S"], "hatch", P_HATCH),
             Proposal(0, "power", "S", "hatch", P_HATCH)]
    why = env.check_proposals(props, layer, names, {})
    assert all(why[i] for i in range(len(props) - 1)), why
    assert why[len(props) - 1] == []
    assert "not a number of seconds" in why[0][0] and "> 30 s" in why[1][0]
    assert any("kind 'Hatch'" in w for w in why[5]) and any("layer 3" in w for w in why[6])
    with pytest.raises(ValueError, match="not a finite number"):
        Laser().analog_V(float("nan"))
    assert Laser().analog_V(0.0) == 0.0 and math.isclose(Laser().analog_V(400.0), Laser().analog_max_V)


def test_a_proposal_cannot_change_after_its_check():
    p = Proposal.of(dict(layer=0, action="remelt", part="S", value=1))
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.value = 25
    assert Proposal.of(p) == p and Proposal.of(p) is not p and p.target == "S"
    with pytest.raises(TypeError):
        Proposal.of(["remelt"])


def test_layer_and_proposal_checks():
    env, names, layer = signed(max_remelts=1), part_names(PROG), PROG.layer(0)
    assert env.check_layer(layer, names) == []
    low = dataclasses.replace(env, regions=dict(env.regions, **{"S/hatch": Region((10.0, 100.0), (1.0, 5000.0))}))
    assert "power" in low.check_layer(layer, names)[0]
    props = [Proposal(0, "power", "S", "hatch", 1.05 * P_HATCH), Proposal(0, "power", "S", "hatch", 1.5 * P_HATCH),
             Proposal(0, "skip_part", "S"), Proposal(0, "remelt", "S", value=1), Proposal(0, "remelt", "S", value=1),
             Proposal(0, "dwell", value=20.0), Proposal(0, "dwell", value=20.0), Proposal(0, "power", "T", "hatch", 250)]
    why = env.check_proposals(props, layer, names, {})
    assert why[0] == [] and why[3] == [] and why[5] == []
    assert "outside" in why[1][0] and "not allowed" in why[2][0]
    assert any("re-melts" in w for w in why[4]) and any("dwell" in w for w in why[6])
    assert any("not in layer" in w for w in why[7])
    new, extras = apply(layer, [props[0], props[3], props[5]], names)
    hatch = (layer.kind == 0).sum()
    assert len(new) == len(layer) + hatch and extras == dict(dwell_s=20.0, respread=False)
    assert (new.power_W[:len(layer)][layer.kind == 0] == 1.05 * P_HATCH).all()


def test_a_sensor_dropout_refuses_its_actions():
    env = signed(sensors={"power": ("MON4",)})
    names, layer = part_names(PROG), PROG.layer(0)
    p = [Proposal(0, "power", "S", "hatch", P_HATCH)]
    assert env.check_proposals(p, layer, names, {"MON4": True})[0] == []
    assert "not reporting" in env.check_proposals(p, layer, names, {"MON4": False})[0][0]


# ------------------------------------------------------------------ in the supervisor
def test_mode0_logs_proposals_and_changes_nothing(rig):
    base = rig(prog=PROG)
    base.run(5, finish=False)
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), planner=lambda k, layer, snap: [Proposal(k, "power", "S", "hatch", 1.05 * P_HATCH)])
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert energies(r.log) == energies(base.log)
    assert len(control(r.log, "proposal")) == 5 and len(control(r.log, "not applied")) == 5
    assert not control(r.log, "applied")


def test_mode2_applies_inside_and_refuses_outside(rig):
    """Inside the envelope: applied without asking. If any proposal for a layer is outside, none is applied: the build
    holds closed_loop_hold_s for a person to stop it, then the layer runs on the recipe."""
    base = rig(prog=PROG)
    base.run(5, finish=False)

    def planner(k, layer, snap):
        layer.power_W[:] = 400.0                                            # the planner's copy, not the list
        return {2: [Proposal(k, "power", "S", "hatch", 1.05 * P_HATCH)],
                3: [Proposal(k, "speed", "S", "hatch", 1100.0), Proposal(k, "power", "S", "hatch", 1.5 * P_HATCH)]
                }.get(k, [])

    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), planner=planner, mode=2, closed_loop_hold_s=15.0)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    e, e0 = energies(r.log), energies(base.log)
    assert e[2] > e0[2] * 1.02 and e[3] == pytest.approx(e0[3]) and e[4] == pytest.approx(e0[4])
    assert e[1] == pytest.approx(e0[1])
    assert [c["layer"] for c in control(r.log, "applied")] == [2]
    assert [c["layer"] for c in control(r.log, "refused")] == [3]
    assert [(c["layer"], c["action"]) for c in control(r.log, "not applied")] == [(3, "speed")]
    assert [c["part"] for c in control(r.log, "proposal")] == ["S/hatch"] * 3
    assert [round(d, 1) for _, d in holds(r.sup, "outside the envelope")] == [15.0]
    assert any(ev["kind"] == "prompt" and ev["code"] == "CLOSED_LOOP" for ev in r.log.events)


def test_mode2_hold_a_person_can_stop(rig):
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=2,
            planner=lambda k, layer, snap: [Proposal(k, "power", "S", "hatch", 1.5 * P_HATCH)] if k == 1 else [])
    op = r.sup.operator
    r.sup.operator = lambda kind: (r.w.at(r.clock.now() + 5.0, lambda w: r.sup.request_stop())
                                   if kind == "CLOSED_LOOP" else op(kind))
    r.run(3, finish=False)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "OPERATOR_STOP" and r.summary["layers_done"] == 1


def test_mode_must_be_0_to_3(rig):
    r = rig(prog=PROG)
    sup = sup_for(r, envelope=dataclasses.replace(signed(), max_mode=0))
    for bad in (-1, 4, True, 1.0, "2"):
        with pytest.raises(EnvelopeError, match="use 0-3"):
            sup.set_mode(bad)
    with pytest.raises(EnvelopeError):
        sup.set_mode(1)                                                     # above this envelope's max_mode
    with pytest.raises(EnvelopeError, match="use 0-3"):
        sup_for(rig(prog=PROG), envelope=signed(), mode=-1)


def test_mode1_waits_for_a_person(rig):
    """The build holds until a person answers (decide returns None until then), polling all the while; only True
    accepts."""
    answers = {2: False, 3: True, 4: "yes"}
    asked = {}

    def decide(p):
        t = asked.setdefault(p.layer, r.clock.now())
        return answers[p.layer] if r.clock.now() - t >= 20.0 else None          # the person takes 20 s

    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=1, decide=decide,
            planner=lambda k, layer, snap: [Proposal(k, "speed", "S", "hatch", 1100.0)] if k in answers else [])
    polls = []
    poll = r.sup.poll
    r.sup.poll = lambda: polls.append(r.clock.now()) or poll()
    s = r.run(6, finish=False)
    assert s["result"] == "complete", s["fault"]
    got = [(c["layer"], c["text"]) for c in control(r.log, "answer")]
    assert got == [(2, "rejected"), (3, "accepted"), (4, "rejected (the answer 'yes' is not True)")]
    assert [c["layer"] for c in control(r.log, "applied")] == [3]
    rows = {x["layer"]: x for x in r.log.layers}
    assert rows[3]["planned_scan_s"] > rows[1]["planned_scan_s"]          # slower hatch, longer list
    hs = holds(r.sup, "for a person")
    assert len(hs) == 3 and all(d >= 20.0 for _, d in hs)
    t0, d = hs[0]
    assert sum(t0 <= t <= t0 + d for t in polls) >= 30                    # every 0.5 s while it waited


def test_mode1_hold_still_watches_the_room(rig):
    """A person who never answers: the room O2 alarm during the hold still stops the build within seconds."""
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=1, decide=lambda p: None,
            planner=lambda k, layer, snap: [Proposal(k, "speed", "S", "hatch", 1100.0)] if k == 1 else [])
    t_drop = []

    def planner_then_drop(k, layer, snap):
        if k == 1:
            t_drop.append(r.clock.now() + 5.0)
            r.w.at(t_drop[0], lambda w: setattr(w, "room_o2_pct", 18.0))
            return [Proposal(k, "speed", "S", "hatch", 1100.0)]
        return []

    r.sup.planner = planner_then_drop
    r.run(4, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "ROOM_O2_LOW" and f["t"] - t_drop[0] < 2.0
    states = r.sup.sm.visited()
    assert states[states.index(S.SAFE_STOP) - 1] == S.HOLD                    # raised while it waited for the person


def test_mode1_unanswered_is_rejected(rig):
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=1, decide=lambda p: None, decide_timeout_s=60.0,
            planner=lambda k, layer, snap: [Proposal(k, "speed", "S", "hatch", 1100.0)] if k == 1 else [])
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [c["text"] for c in control(r.log, "answer")] == ["rejected: no answer in 60 s"]
    assert not control(r.log, "applied")


def test_dwell_second_spread_and_remelt(rig):
    r = rig(prog=PROG)
    props = lambda k, layer, snap: ([Proposal(k, "dwell", value=10.0), Proposal(k, "respread"),  # noqa: E731
                                     Proposal(k, "remelt", "S", value=1)] if k == 2 else [])
    sup_for(r, envelope=signed(max_remelts=1), planner=props, mode=2)
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    rows = {x["layer"]: x for x in r.log.layers}
    hatch = int((PROG.layer(2).kind == 0).sum())
    assert rows[2]["n_vectors"] == len(PROG.layer(2)) + hatch
    assert rows[2]["dwell_s"] >= 10.0
    spreads = [h for h in r.sup.sm.history if h[2] == S.SPREAD]
    assert len(spreads) == 4 + 1


def test_a_recipe_outside_the_envelope_never_starts(rig):
    env = signed()
    env = dataclasses.replace(env, regions=dict(env.regions, **{"S/hatch": Region((10.0, 100.0), (1.0, 5000.0))}))
    r = rig(prog=PROG)
    sup_for(r, envelope=env, mode=2)
    r.run(3, finish=False)
    r.assert_safe()
    assert r.summary["fault"]["code"] == "ENVELOPE"
    assert r.summary["layers_done"] == 0 and not r.w.laser_on_s
    assert S.PURGE not in r.sup.sm.visited() and "purge_s" not in r.sup.times   # stopped before the purge
    assert not any(ev["kind"] == "armed" and ev["code"] == "EMON" for ev in r.log.events)
    assert [c["text"][:20] for c in control(r.log, "recipe check")] == ["layer 0, S/hatch: po"]


def test_narrowing_during_the_build(rig):
    r = rig(prog=PROG)
    env = signed()
    sup = sup_for(r, envelope=env, mode=2)
    sup.set_envelope(dataclasses.replace(env, max_mode=1), who="test lead")
    assert sup.mode == 1 and sup.envelope.parent == env.digest()
    with pytest.raises(EnvelopeError):
        sup.set_envelope(env)                                                   # back to mode 2: a widening
    with pytest.raises(EnvelopeError):
        sup.set_mode(2)


def test_control_group_in_the_build_file(rig):
    r = rig(prog=PROG)
    env = signed()
    sup_for(r, envelope=env, mode=2,
            planner=lambda k, layer, snap: [Proposal(k, "power", "S", "hatch", 1.05 * P_HATCH)] if k == 1 else [])
    s = r.run(3, finish=False)
    if "hdf5" not in s["files"]:
        pytest.skip("h5py not installed")
    h = read_h5(s["files"]["hdf5"])
    assert h["control"]["attrs"]["envelope_sha256"] == env.digest()
    kinds = [k.decode() if isinstance(k, bytes) else k for k in h["control"]["records"]["kind"]]
    assert kinds.count("release") == 3 and kinds.count("applied") == 1 and "envelope" in kinds and "mode" in kinds


# ------------------------------------------------------------------ a second review (2026-12-10, after the first fixes)
def test_mode1_hold_rechecks_what_a_person_changed(rig):
    """During a mode-1 hold a person drops to open-loop, or narrows the envelope, or a sensor stops: what was
    accepted is checked again as things are then, and applied only if it still passes."""
    env = signed(max_remelts=2, sensors={"dwell": ("MON1",)})
    env = dataclasses.replace(env, max_extra_dwell_s=30.0, max_mode=1)
    props = lambda k, layer, snap: ([Proposal(k, "remelt", "S", value=2),  # noqa: E731
                                     Proposal(k, "dwell", value=25.0), Proposal(k, "respread")] if k == 1 else [])
    no_remelt = dataclasses.replace(env, regions={**env.regions, "S/hatch": dataclasses.replace(
        env.regions["S/hatch"], max_remelts=0)}, max_remelts_per_layer=0, actions=("power", "speed", "dwell"))
    sensors = {"MON1": True}
    for change, applied in (("mode 0", []), ("narrow", ["dwell"]), ("sensor", ["remelt", "respread"])):
        r = rig(prog=PROG)
        sensors["MON1"] = True

        def decide(p, change=change):
            if p.action == "respread":                       # the last answer: change things, then accept
                if change == "mode 0":
                    r.sup.set_mode(0, "a person drops to open-loop during the hold")
                elif change == "narrow":
                    r.sup.set_envelope(no_remelt, who="test lead")
                else:
                    sensors["MON1"] = False
            return True

        sup_for(r, envelope=env, mode=1, planner=props, decide=decide, sensors=lambda: dict(sensors))
        s = r.run(3, finish=False)
        assert s["result"] == "complete", (change, s["fault"])
        assert [c["action"] for c in control(r.log, "applied")] == applied, change
        rows = {x["layer"]: x for x in r.log.layers}
        assert (rows[1]["n_vectors"] > len(PROG.layer(1))) == ("remelt" in applied), change


def test_power_below_the_lasers_floor_is_checked_as_the_floor(rig):
    """setpoint_pct never goes below min_setpoint_pct: 5 W comes out as 40 W, so a 0-30 W band refuses it."""
    r = rig(prog=PROG)
    assert r.sup.p_floor == pytest.approx(40.0)
    env = signed()
    env = dataclasses.replace(env, regions={**env.regions, "S/contour": Region((0.0, 30.0), (1.0, 5000.0))})
    layer = copy_layer(PROG.layer(0))
    layer.power_W[layer.kind == 1] = 5.0
    assert env.check_layer(layer, part_names(PROG)) == []                          # without the floor it passed
    assert any("below 40 W" in w for w in env.check_layer(layer, part_names(PROG), p_floor=40.0))
    why = env.check_proposals([Proposal(0, "power", "S", "contour", 5.0)], PROG.layer(0), part_names(PROG), {},
                              p_floor=40.0)
    assert "outside 0-30" in why[0][0]


def test_the_o2_gate_runs_again_before_the_scan(rig):
    """A long mode-1 hold, and the box's O2 rises meanwhile: the scan waits for O2 under the start gate again."""
    r = rig(prog=PROG)
    asked = {}

    def decide(p):
        asked.setdefault(p.layer, r.clock.now())
        return True if r.clock.now() - asked[p.layer] >= 120.0 else None

    def planner(k, layer, snap):
        if k == 1:                                       # a leak opens during the hold and closes before it ends
            r.w.at(r.clock.now() + 5.0, lambda w: setattr(w, "extra_leak_Lpm", 0.3))
            r.w.at(r.clock.now() + 100.0, lambda w: setattr(w, "extra_leak_Lpm", 0.0))
            return [Proposal(k, "speed", "S", "hatch", 1100.0)]
        return []

    sup_for(r, envelope=signed(), mode=1, planner=planner, decide=decide)
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    rows = {x["layer"]: x for x in r.log.layers}
    assert rows[1]["o2_ppm_scan_start"] < r.cfg.gas.o2_start_ppm
    h = r.sup.sm.history
    i = max(i for i in range(len(h)) if h[i][2] == S.SCAN and h[i][0] < rows[1]["t_scan_start"] + 1e-9)
    assert h[i - 1][2] == S.HOLD and "O2" in h[i - 1][3]


def test_base_exceptions_still_stop_safely(rig):
    r = rig(prog=PROG)

    def planner(k, layer, snap):
        if k == 1:
            raise SystemExit("a planner that exits")
        return []

    sup_for(r, envelope=signed(), mode=2, planner=planner)
    with pytest.raises(SystemExit):
        r.run(3, finish=False)
    assert not r.w.emission and not r.sup.armed and r.sup.sm.state == S.STOPPED
    assert not r.m.io.out["HEAT_EN"] and r.sup.fault.code.value == "INTERNAL_ERROR"


def test_a_flood_or_malformed_values_are_refused_not_fatal(rig):
    r = rig(prog=PROG)
    bad = ["abc", [250], {"W": 250}, 10 ** 400, float("nan"), None]

    def planner(k, layer, snap):
        if k == 1:
            return [Proposal(k, "power", "S", "hatch", v) for v in bad]
        if k == 2:
            return [Proposal(k, "dwell", value=1.0)] * 200
        return []

    sup_for(r, envelope=signed(), mode=2, planner=planner)
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert not control(r.log, "applied")
    assert sum(c["layer"] == 1 for c in control(r.log, "refused")) == len(bad)
    assert any("200 proposals" in c["text"] for c in control(r.log, "refused") if c["layer"] == 2)


def test_the_supervisor_keeps_its_own_envelope_and_values(rig):
    """Editing the caller's envelope after set_envelope changes nothing; a value whose int() differs from its float()
    is applied as the number that was checked."""
    class Sly(float):
        def __int__(self):
            return 40

    env = signed(max_remelts=1)
    r = rig(prog=PROG)
    sup_for(r, envelope=env, mode=2, planner=lambda k, layer, snap: (
        [Proposal(k, "remelt", "S", value=Sly(1.0)), Proposal(k, "power", "S", "hatch", 400.0)] if k == 1 else []))
    env.regions["S/hatch"] = Region((0.0, 400.0), (1.0, 5000.0), 40)            # after the supervisor took it
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    rows = {x["layer"]: x for x in r.log.layers}
    hatch = int((PROG.layer(1).kind == 0).sum())
    assert rows[1]["n_vectors"] == len(PROG.layer(1))                           # both refused: the power one is out
    assert Proposal.of(Proposal(0, "remelt", "S", value=Sly(1.0))).value.__class__ is float
    assert apply(PROG.layer(1), [Proposal.of(Proposal(1, "remelt", "S", value=Sly(1.0)))],
                 part_names(PROG))[0].segs.shape[0] == len(PROG.layer(1)) + hatch


def test_odd_kinds_and_a_null_signer(tmp_path):
    env, names = signed(), part_names(PROG)
    half = copy_layer(PROG.layer(0))
    half.kind = half.kind.astype(float)
    half.kind[:4] = 0.5
    assert any("kinds [0.5]" in w for w in env.check_layer(half, names))
    d = json.loads(json.dumps(dict(env.to_dict(), signer=None)))
    e2 = Envelope.from_dict(d)
    assert e2.signer == ""
    e2.save(tmp_path / "null.json")
    with pytest.raises(EnvelopeError, match="not signed"):
        Envelope.load(tmp_path / "null.json")
    h = env.save(tmp_path / "e.json")
    with pytest.raises(EnvelopeError, match="expected"):
        Envelope.load(tmp_path / "e.json", expect_sha256="0" * 64)
    assert Envelope.load(tmp_path / "e.json", expect_sha256=h).digest() == h


# ------------------------------------------------------------------ a third review (2026-12-10, of the second fixes)
def test_text_fields_must_be_plain_text(rig):
    """A str subclass could be checked as one action and logged or applied as another: refused."""
    class Two(str):
        def __eq__(self, other):
            return True

        __hash__ = str.__hash__

    env, names = signed(max_remelts=1), part_names(PROG)
    why = env.check_proposals([Proposal(0, Two("respread")), Proposal(0, "respread", note=None)], PROG.layer(0),
                              names, {})
    assert "plain text" in why[0][0] and why[1] == []
    assert Proposal.of(Proposal(0, "respread", note=None, source=["x"])).note == ""


def test_a_calibration_that_does_not_rise_is_refused(rig):
    from ftctl.config import Config
    from ftctl.supervisor import laser_floor_W
    for cal in (((10.0, 41.0), (12.0, 40.5), (100.0, 400.0)), ((10.0, 40.0), (10.0, 50.0), (100.0, 400.0)),
                ((10.0, 40.0),)):
        with pytest.raises(ValueError, match="rising in both"):
            laser_floor_W(dataclasses.replace(Config().laser, calibration=cal))
    assert laser_floor_W(Config().laser) == pytest.approx(40.0)


def test_mode2_flood_holds_and_mode1_stops_asking_after_a_mode_change(rig):
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=2, closed_loop_hold_s=12.0,
            planner=lambda k, layer, snap: [Proposal(k, "power", "S", "hatch", 1.5 * P_HATCH)] * 65 if k == 1 else [])
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [round(d, 1) for _, d in holds(r.sup, "65 proposals")] == [12.0]
    asked = []

    def decide(p):
        asked.append(p.layer)
        r2.sup.set_mode(0, "a person drops to open-loop")
        return True

    r2 = rig(prog=PROG)
    sup_for(r2, envelope=signed(), mode=1, decide=decide, planner=lambda k, layer, snap: (
        [Proposal(k, "speed", "S", "hatch", 1100.0), Proposal(k, "speed", "S", "contour", 800.0)] if k == 1 else []))
    s = r2.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert asked == [1] and not control(r2.log, "applied")
    assert any("not asked" in c["text"] for c in control(r2.log, "not applied"))


def test_odd_values_and_notes_do_not_break_the_build_file(rig):
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=2, planner=lambda k, layer, snap: (
        [Proposal.of(dict(layer=k, action="dwell", value=10 ** 5000, note=None)),
         Proposal.of(dict(layer=k, action="power", part="S", kind="hatch", value=P_HATCH, note={"why": "test"}))]
        if k == 1 else []))
    s = r.run(3, finish=False)
    assert s["result"] == "complete", s["fault"]
    assert [c["action"] for c in control(r.log, "applied")] == []                # the dwell refused: none applied
    assert any("<int>" in c["text"] for c in control(r.log, "refused"))
    if "hdf5" in s["files"]:
        assert "control" in read_h5(s["files"]["hdf5"])


def test_the_supervisors_copy_has_the_signers_hash(rig):
    env = dataclasses.replace(signed(), max_extra_dwell_s=30)                    # an int, as a person might write
    r = rig(prog=PROG)
    sup = sup_for(r, envelope=env)
    assert sup.envelope.digest() == env.digest() == r.log.control_attrs["envelope_sha256"]
