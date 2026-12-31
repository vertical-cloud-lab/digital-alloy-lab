"""The lid opened, or the E-stop pressed, while the laser is not armed (the Dec 26 controls audit, finding C-38).

Before the fix the supervisor asked about the chain only while armed and nothing read LID_CLOSED: with either one
during the home both stages finished their moves, and a lid opened in the heat-up left the plate heating. Neither
device takes the stages' 48 V away, so the program is what stops them."""
import pytest

from ftctl import commission
from ftctl.config import Config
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


def no_module():
    """FT-1 as bought, decision 22 open: no RS-485 input module, so no ESTOP_OK input (the Pi node's --no-di). The
    E-stop tests below were written for this (PR 556 had no ESTOP_OK); the joined program reads ESTOP_OK where the
    module is fitted (Config().contacts.monitored, PR 510's default), and each has a variant for that."""
    cfg = Config()
    cfg.contacts.monitored = False
    return cfg


@pytest.mark.parametrize("what, fn, words, module", [
    ("lid", open_lid, ("lid open", "LID_CLOSED", "the lid is open"), True),
    ("estop", press_estop, ("K1", "E-stop"), False),
    ("estop, module", press_estop, ("E-stop pressed (ESTOP_OK low)", "K1", "K8", "the E-stop is pressed"), True)])
def test_stops_while_the_stages_home(rig, what, fn, words, module):
    r = rig(None if module else no_module())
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
    r = rig(no_module())
    seen = when_state(r, S.HEAT, 60.0, press_estop)
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "K1" in f["message"] and "E-stop" in f["message"]
    assert f["t"] - seen["t"] <= 1.0
    assert S.HOME.value not in r.summary["states"]


def test_estop_in_the_heat_up_with_the_input_module_is_named(rig):
    """The same with the input module (decision 22): ESTOP_OK names it at the next poll, with no K1 pickup wait."""
    r = rig()
    seen = when_state(r, S.HEAT, 60.0, press_estop)
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "ESTOP_OK low" in f["message"] and "HEAT" in f["message"]
    assert "the E-stop is pressed" in f["message"]
    assert f["t"] - seen["t"] <= 0.5 + 1e-6
    assert S.HOME.value not in r.summary["states"]


def test_the_input_module_down_is_not_an_estop(rig):
    """With the module fitted but not answering (DI_OK False), ESTOP_OK reads open like all its inputs: that is the
    DI_LINK warning, not an E-stop, and the build runs on the lid's and the chain's own inputs."""
    r = rig()
    when_state(r, S.HEAT, 30.0, lambda w: setattr(w, "di_ok", False))
    s = r.run(3, finish=True)
    assert s["result"] == "complete", s["fault"]
    assert any(e["code"] == "DI_LINK" for e in r.log.events if e["kind"] == "warning")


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


# ---------------------------------------------------------------------------------------------- the Dec 30 recheck
# Found by checking the fix from the code (audit-dec26/recheck/c38-recheck.md): places where the stages or the heaters
# still went on with the lid open or the E-stop in.

def ready(rig):
    r = rig()
    r.sup.connect()
    r.sup.startup()
    return r


def on_move(r, n, fn):
    """fn(world) 50 ms into the supervisor's n-th stage move from now (1 = the next)."""
    move = r.sup.move
    count = {"n": 0}

    def counted(ax, *a, **k):
        count["n"] += 1
        if count["n"] == n:
            r.w.at(r.clock.now() + 0.05, fn)
        return move(ax, *a, **k)
    r.sup.move = counted


@pytest.mark.parametrize("fn", [open_lid, press_estop], ids=["lid", "estop"])
def test_the_stall_margin_test_does_not_take_the_lid_or_the_estop_for_a_stall(rig, fn):
    """hot_piston_test caught every fault in its stall-margin strokes as a stall: with the lid opened (or the E-stop
    pressed) on the first of them it returned a result (no current moved the piston) and left the heaters on."""
    r = ready(rig)
    on_move(r, 21, fn)                                # after the 10 full strokes (20 moves): the first at 100 %
    with pytest.raises(Fault) as e:
        commission.hot_piston_test(r.sup)
    assert e.value.code == Code.INTERLOCK_OPEN
    assert not r.m.io.out["HEAT_EN"] and not r.m.plate.running and not r.sup.heating
    assert not r.m.piston.busy() and r.m.piston.run_current == 1.0
    assert r.sup.sm.state == S.STOPPED and r.sup.fault.code == Code.INTERLOCK_OPEN


def test_a_commissioning_routine_stops_everything_on_a_lid_fault(rig):
    """A routine runs outside run(), so nothing made the safe stop: the lid opened during a focus-ladder line left the
    heaters on and the list running. Now each routine runs safe_stop before the fault reaches the caller."""
    r = ready(rig)
    start = r.m.scan.start
    count = {"n": 0}

    def start_then_open():
        count["n"] += 1
        start()
        if count["n"] == 2:
            r.w.at(r.clock.now() + 0.002, open_lid)
    r.m.scan.start = start_then_open
    with pytest.raises(Fault) as e:
        commission.focus_ladder(r.sup)
    assert e.value.code == Code.INTERLOCK_OPEN and "lid open" in e.value.message
    assert not r.m.io.out["HEAT_EN"] and not r.m.plate.running and not r.m.block.running
    assert not r.w.list_busy and not r.sup.scanning and not r.sup.armed
    assert not r.m.piston.busy() and not r.m.recoater.busy()
    assert r.sup.sm.state == S.STOPPED
    assert [ev["code"] for ev in r.log.events if ev["kind"] == "fault"] == ["INTERLOCK_OPEN"]


def test_a_move_of_ones_own_stops_the_heaters_too(rig):
    """A person's own call to move() (a jog from a shell) has no safe stop around it: the move stopped its stage, and
    the heaters stayed on although the fault said they were stopped. The check now stops them before it raises."""
    r = homed(rig())
    r.sup.heaters(True)
    r.sup.wait_until(lambda: False, 2 * K1_PICKUP_S)
    x0 = r.m.recoater.position()
    r.w.at(r.clock.now() + 0.3, open_lid)
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)
    assert e.value.code == Code.INTERLOCK_OPEN and "heaters are stopped" in e.value.message
    assert not r.m.io.out["HEAT_EN"] and not r.m.plate.running and not r.sup.heating
    assert not r.m.recoater.busy() and not r.m.piston.busy()


def reset_chain(r):
    r.w.press_reset()
    r.sup.poll()
    assert r.sup.snap["SAFETY_OK"] and not r.sup.heating and not r.sup.armed


def test_an_estop_in_a_cold_bench_move_stops_the_stage_once_the_chain_is_reset(rig):
    """The heaters off and the laser not armed, so neither K1 nor the armed check sees the E-stop, and FT-1 has no
    ESTOP_OK input: the recoater ran all 60 mm. The E-stop is in the safety chain, and the safety relay holds it open:
    a move begun with the chain closed now stops when it opens."""
    r = homed(rig(no_module()))
    reset_chain(r)
    x0 = r.m.recoater.position()
    r.w.at(r.clock.now() + 0.3, press_estop)
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)
    assert e.value.code == Code.INTERLOCK_OPEN and "safety chain opened" in e.value.message
    assert not r.m.recoater.busy() and abs(r.m.recoater.position() - x0) < 12.0
    assert r.sup.moving == 0 and r.sup._chain_at_move is False


def test_an_estop_in_a_cold_bench_move_with_the_input_module_stops_it(rig):
    """The same move with the input module fitted (decision 22): ESTOP_OK names the E-stop at the move's next poll,
    whether the chain was closed or not."""
    r = homed(rig())
    x0 = r.m.recoater.position()
    r.w.at(r.clock.now() + 0.3, press_estop)
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)
    assert e.value.code == Code.INTERLOCK_OPEN and "ESTOP_OK low" in e.value.message
    assert e.value.data["open"] == ["the E-stop is pressed"]
    assert not r.m.recoater.busy() and abs(r.m.recoater.position() - x0) < 12.0
    assert r.sup.moving == 0


def test_a_lid_opened_and_shut_inside_one_poll_of_a_move_is_still_seen(rig):
    """LID_CLOSED is read at each poll and not latched, so a lid open for less than a poll is missed on its own input.
    With the chain closed the safety relay latches it, and the move stops on that."""
    r = homed(rig())
    reset_chain(r)
    x0 = r.m.recoater.position()

    def bounce(w):                                    # the relay drops in its own response time (G9SE: tens of ms),
        w.lid_closed = False                          # inside the simulator's step, which runs the chain only once
        w._safety()
        w.lid_closed = True
    r.w.at(r.clock.now() + 0.31, bounce)              # between two of the move's 50 ms polls
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)
    assert "safety chain opened" in e.value.message and not r.m.recoater.busy()


def test_a_move_begun_with_the_chain_open_is_not_stopped_by_it(rig):
    """The other side of that rule: a powder test with the key off, the chain open before the move, or turned off
    between two moves, is not an E-stop."""
    r = homed(rig())
    reset_chain(r)
    r.w.key_on = False
    r.clock.sleep(0.1)                                # nothing polls while the key goes off
    x0 = r.m.recoater.position()
    r.sup.move(r.m.recoater, x0 + 20.0, 20.0)
    assert abs(r.m.recoater.position() - (x0 + 20.0)) < 0.05


def test_the_chain_proof_test_finds_a_stuck_lid_input(rig):
    """C-38 rests on LID_CLOSED, and the daily proof test only watched the chain: with the lid's input stuck closed it
    passed, and an open lid would then stop nothing before arming. Its lid row now says whether the input followed."""
    r = ready(rig)
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    out = commission.chain_proof_test(r.sup, operate=lambda dev, o: setattr(r.w, attr[dev], not o))
    assert [o.get("lid_input") for o in out] == [None, None, True, None]
    snapshot = r.m.io.snapshot
    r.m.io.snapshot = lambda: dict(snapshot(), LID_CLOSED=True)
    out = commission.chain_proof_test(r.sup, operate=lambda dev, o: setattr(r.w, attr[dev], not o))
    assert all(o["opened_chain"] for o in out)       # the chain's own test still passes
    assert [o.get("lid_input") for o in out] == [None, None, False, None]
    assert [ev["code"] for ev in r.log.events if ev["kind"] == "warning"].count("LID_INPUT") == 1


# ---------------------------------------------------------------------------------------------- the Dec 31 check
# A third pass over the fix, from the code (audit-dec26/recheck/c38-fable-check.md): two more places where the heaters
# or the stages went on with the lid open, the proof test run hot, and the E-stop case that still needs an input.

def test_the_heater_supply_goes_off_when_a_controller_does_not_answer(rig):
    """heaters(False) told the plate's controller first, then the block's, then dropped HEAT_EN. With the plate's
    SOLO silent the first call raised, so a lid fault left HEAT_EN on (K1 in, the supply live) and both loops
    running. HEAT_EN now goes off first, and each controller is told on its own."""
    r = rig()

    def lid_and_a_dead_controller(w):
        w.lid_closed = False

        def dead(*a, **k):
            raise OSError("SOLO plate: no response")
        r.m.plate.run = r.m.plate.set_sv = dead
    when_state(r, S.HEAT, 60.0, lid_and_a_dead_controller)
    r.run(1, finish=False)
    assert r.summary["fault"]["code"] == "INTERLOCK_OPEN" and r.summary["final_state"] == "STOPPED"
    assert not r.m.io.out["HEAT_EN"] and not r.sup.heating        # the supply is off
    assert not r.m.block.running                                  # and the controller that does answer is stopped
    assert any(e["kind"] == "error" and "no response" in str(e) for e in r.log.events)          # and it is logged


def test_a_lid_opened_while_the_stages_home_on_a_bench_stops_them(rig):
    """A cold homing sent straight to the axes, as homed() above does it, is not a move() and not a build state: an
    open lid was only a warning ("no stage is commanded") and the stages ran on, the recoater 80 mm. An open lid now
    stops any stage that is moving."""
    r = rig()
    r.sup.connect()
    r.w.axes["piston"].pos, r.w.axes["recoater"].pos = 20.0, 100.0
    for ax in (r.m.piston, r.m.recoater):
        ax.home(wait=False)
    seen = {}

    def lid(w):
        seen.update(piston=w.axes["piston"].pos, recoater=w.axes["recoater"].pos)
        w.lid_closed = False
    r.w.at(r.clock.now() + 0.2, lid)
    with pytest.raises(Fault) as e:
        r.sup.wait_until(lambda: not (r.m.piston.busy() or r.m.recoater.busy()), 60.0)
    assert e.value.code == Code.INTERLOCK_OPEN and "lid open" in e.value.message and "IDLE" in e.value.message
    assert not r.m.piston.busy() and not r.m.recoater.busy()
    dp, dr = travel(r, seen)
    assert dp < 2.0 and dr < 5.0                      # one or two 50 ms polls; unfixed, 11.8 mm and 80.6 mm


def test_a_lid_open_with_nothing_moving_is_still_only_a_warning(rig):
    """The other side: a bench with the lid open and both stages at rest polls without a fault."""
    r = homed(rig())
    r.w.lid_closed = False
    r.sup.wait_until(lambda: False, 1.0)
    assert "LID_OPEN" in r.sup.warned


def test_the_chain_proof_test_switches_the_heaters_off_first(rig):
    """The proof test opens the lid on purpose and is exempt from the lid check. Run after start-up it left the plate
    heating at 200 C with the lid open."""
    r = ready(rig)
    assert r.m.io.out["HEAT_EN"] and r.sup.heating
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    seen = []

    def operate(dev, opened):
        setattr(r.w, attr[dev], not opened)
        seen.append((dev, opened, bool(r.m.io.out["HEAT_EN"]), r.m.plate.running or r.m.block.running))
    out = commission.chain_proof_test(r.sup, operate=operate)
    assert all(o["opened_chain"] for o in out)
    assert seen and not any(heat_en or running for _, _, heat_en, running in seen)
    assert not r.sup.heating and not r.m.io.out["HEAT_EN"]        # and they stay off: heat again afterwards
