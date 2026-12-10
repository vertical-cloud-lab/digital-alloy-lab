"""The closed-loop envelope (README §12): signed and hashed, narrowed never widened, checked before every layer's release;
proposals logged in mode 0, put to a person in mode 1, applied inside the envelope in mode 2; the /control record."""
import dataclasses

import pytest

from ftctl.envelope import Envelope, EnvelopeError, Proposal, Region, apply, from_program, part_names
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
    base = rig(prog=PROG)
    base.run(5, finish=False)

    def planner(k, layer, snap):
        return {2: [Proposal(k, "power", "S", "hatch", 1.05 * P_HATCH)],
                3: [Proposal(k, "power", "S", "hatch", 1.5 * P_HATCH)]}.get(k, [])

    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), planner=planner, mode=2)
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    e, e0 = energies(r.log), energies(base.log)
    assert e[2] > e0[2] * 1.02 and e[3] == pytest.approx(e0[3]) and e[4] == pytest.approx(e0[4])
    assert [c["layer"] for c in control(r.log, "applied")] == [2]
    assert [c["layer"] for c in control(r.log, "refused")] == [3]
    assert S.HOLD.value in s["states"]
    assert any(ev["kind"] == "prompt" and ev["code"] == "CLOSED_LOOP" for ev in r.log.events)


def test_mode1_waits_for_a_person(rig):
    answers = {2: False, 3: True}
    r = rig(prog=PROG)
    sup_for(r, envelope=signed(), mode=1, decide=lambda p: answers[p.layer],
            planner=lambda k, layer, snap: [Proposal(k, "speed", "S", "hatch", 1100.0)] if k in answers else [])
    s = r.run(5, finish=False)
    assert s["result"] == "complete", s["fault"]
    got = [(c["layer"], c["text"]) for c in control(r.log, "answer")]
    assert got == [(2, "rejected"), (3, "accepted")]
    assert [c["layer"] for c in control(r.log, "applied")] == [3]
    rows = {x["layer"]: x for x in r.log.layers}
    assert rows[3]["planned_scan_s"] > rows[1]["planned_scan_s"]          # slower hatch, longer list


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
