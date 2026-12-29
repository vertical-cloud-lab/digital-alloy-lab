"""The lid opened, or the E-stop pressed, while the laser is not armed (the Dec 26 controls audit, finding C-38).

Before the fix the supervisor asked about the chain only while armed and nothing read LID_CLOSED: with either one
during the home both stages finished their moves, and a lid opened in the heat-up left the plate heating. Neither
device takes the stages' 48 V away, so the program is what stops them."""
import pytest

from ftctl import commission
from ftctl.faults import Code, Fault
from ftctl.states import S
from ftctl.supervisor import K1_PICKUP_S


def when_state(r, state, delay_s, fn):
    """Run fn(world) delay_s after the supervisor enters `state`, and note where the machine was just before."""
    seen = {}
    prev = r.sup.sm.on_change

    def inject(w):
        seen.update(t=w.clock.now(), armed=r.sup.armed, piston=w.axes["piston"].pos, recoater=w.axes["recoater"].pos,
                    plate=w.Tp, busy=[n for n, ax in w.axes.items() if ax.move is not None])
        fn(w)

    def hook(old, new, reason):
        if prev:
            prev(old, new, reason)
        if new == state and not seen.get("armed_hook"):
            seen["armed_hook"] = True
            r.w.at(r.clock.now() + delay_s, inject)

    r.sup.sm.on_change = hook
    return seen


def travel(r, seen):
    return (abs(r.w.axes["piston"].pos - seen["piston"]), abs(r.w.axes["recoater"].pos - seen["recoater"]))


def homed(r):
    """Connected and both stages homed, with nothing armed and nothing heating: a commissioning bench."""
    r.sup.connect()
    for ax in (r.m.piston, r.m.recoater):
        ax.home(wait=False)
    assert r.sup.wait_until(lambda: not (r.m.piston.busy() or r.m.recoater.busy()), 60.0)
    return r


def open_lid(w):
    w.lid_closed = False


def press_estop(w):
    w.estop_ok = False


@pytest.mark.parametrize("what, fn, words", [("lid", open_lid, ("lid open", "LID_CLOSED")),
                                             ("estop", press_estop, ("K1", "E-stop"))])
def test_stops_while_the_stages_home(rig, what, fn, words):
    r = rig()
    seen = when_state(r, S.HOME, 0.5, fn)
    r.run(3, finish=False)
    r.assert_safe()                                   # nothing moving, heaters off, STOPPED
    f = r.summary["fault"]
    assert seen["armed"] is False and seen["busy"]    # it happened before arming, with a stage on its way
    assert f["code"] == "INTERLOCK_OPEN" and "HOME" in f["message"]
    assert all(w in f["message"] for w in words)      # the log says which device
    assert f["t"] - seen["t"] <= 2 * r.cfg.poll_s + 1e-6
    dp, dr = travel(r, seen)
    assert dp < 1.0 and dr < 5.0                      # unfixed: the piston 7.75 mm and the recoater 53 mm (audit 7)
    assert S.READY.value not in r.summary["states"]   # never armed


def test_lid_opened_in_the_heat_up_stops_the_heaters(rig):
    r = rig()
    seen = when_state(r, S.HEAT, 60.0, open_lid)
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "lid open" in f["message"] and "HEAT" in f["message"]
    assert f["t"] - seen["t"] <= 1.0                  # the heat-up polls every 0.5 s
    assert S.HOME.value not in r.summary["states"]    # unfixed: the plate went on to 200 C and the stages then homed


def test_estop_in_the_heat_up_is_seen_on_the_heater_contactor(rig):
    r = rig()
    seen = when_state(r, S.HEAT, 60.0, press_estop)
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "K1" in f["message"] and "E-stop" in f["message"]
    assert f["t"] - seen["t"] <= 1.0
    assert S.HOME.value not in r.summary["states"]


def test_lid_open_at_the_start_stops_before_the_argon_valve_opens(rig):
    r = rig()
    r.w.lid_closed = False
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "lid open" in f["message"] and "PURGE" in f["message"]
    assert not r.m.io.out["ARGON"] and r.w.argon_used_L == 0.0


def test_lid_opened_in_the_cooldown_is_a_warning_and_the_vent_runs_on(rig):
    r = rig()
    when_state(r, S.COOLDOWN, 30.0, open_lid)
    s = r.run(2, finish=True)
    assert s["result"] == "complete", s["fault"]
    assert S.SAFE_TO_OPEN.value in s["states"]
    warned = [e for e in r.log.events if e["kind"] == "warning" and e["code"] == "LID_OPEN"]
    assert len(warned) == 1 and "COOLDOWN" in warned[0]["text"]


def test_a_move_outside_a_build_is_refused_with_the_lid_open(rig):
    """A commissioning move from IDLE: nothing is armed and nothing heats, and the lid is still asked about before
    the stage is commanded."""
    r = homed(rig())
    x0 = r.m.piston.position()
    r.sup.move(r.m.piston, x0 + 1.0)                  # lid closed: the move runs
    assert abs(r.m.piston.position() - (x0 + 1.0)) < 0.05
    r.w.lid_closed = False
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.piston, x0 + 3.0)
    assert e.value.code == Code.INTERLOCK_OPEN and "lid open" in e.value.message
    assert abs(r.m.piston.position() - (x0 + 1.0)) < 1e-9 and not r.m.piston.busy()
    assert r.sup.moving == 0


def test_a_move_stops_its_stage_when_the_lid_opens_on_the_way(rig):
    r = homed(rig())
    x0 = r.m.recoater.position()
    r.w.at(r.clock.now() + 0.3, open_lid)
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)     # 3 s of travel
    assert e.value.code == Code.INTERLOCK_OPEN
    assert not r.m.recoater.busy()                    # move() stopped it, with no run() around it to do so
    assert abs(r.m.recoater.position() - x0) < 12.0


def test_k1_feedback_has_a_pickup_time_and_then_counts(rig):
    """The contactor's feedback lags HEAT_EN: no fault inside K1_PICKUP_S, a fault once it has stayed off longer."""
    r = rig()
    snapshot = r.m.io.snapshot
    stuck = {"on": False}

    def lagging():
        s = dict(snapshot())
        if stuck["on"]:
            s["K1_ON"] = False
        return s

    r.m.io.snapshot = lagging
    r.sup.connect()
    r.sup.heaters(True)
    stuck["on"] = True
    t0 = r.clock.now()
    r.sup.wait_until(lambda: False, 0.8 * K1_PICKUP_S)                     # still inside the pickup time
    with pytest.raises(Fault) as e:
        r.sup.wait_until(lambda: False, K1_PICKUP_S)
    assert e.value.code == Code.INTERLOCK_OPEN and "K1" in e.value.message
    assert K1_PICKUP_S <= r.clock.now() - t0 <= K1_PICKUP_S + 2 * r.cfg.poll_s


def test_the_chain_proof_test_still_opens_each_device(rig):
    r = rig()
    r.sup.connect()
    r.sup.startup()
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    out = commission.chain_proof_test(r.sup, operate=lambda dev, opened: setattr(r.w, attr[dev], not opened))
    assert [o["opened_chain"] for o in out] == [True] * 4
    assert r.sup.chain_test is False                  # the exemption ends with the test
