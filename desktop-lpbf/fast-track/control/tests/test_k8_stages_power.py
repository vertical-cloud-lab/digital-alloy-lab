"""The stages' power, K8 (PR 675's wire list, wiring/README.md §3.10; Sterling's request for PR 683).

K8's coil is fed from the E-stop's NC3 and latched by its own contact after STAGES ON, a button in the stages box's
lid. So the E-stop, or the loss of the coil's 24 V, takes the power away from both stages, and it comes back only when
STAGES ON is pressed with the E-stop turned out. The recoater (a Zaber with its own controller) runs on a few
millimeters, goes silent, and wakes with no reference (WR). The screw piston's Teensy is on USB and keeps answering:
it reads K8's aux contact (STAGES_ON), stops its pulses, drops the move and clears homed. The program must notice,
treat both positions as unknown, and home both before anything moves again. None of this is a safety function: K8
is what takes the power away.
"""
import pytest

from ftctl import commission
from ftctl.config import Config
from ftctl.faults import Code, Fault
from ftctl.hw.stepdir import FakeController, StepDirAxis, FakeLink, parse_status


def held_cfg(module=True, now=False):
    cfg = Config().now_set() if now else Config()
    cfg.hold.enabled = True
    if not now:
        cfg.contacts.monitored = module
    return cfg


def record_stage_commands(r):
    """Every move and home the supervisor sends to a stage: (t, axis, what). A simulated home's own move inside it
    isn't counted."""
    sent = []
    depth = [0]
    for ax in (r.m.piston, r.m.recoater):
        for meth in ("move_abs", "home"):
            orig = getattr(ax, meth)

            def wrapped(*a, _orig=orig, _ax=ax, _meth=meth, **kw):
                if not depth[0]:
                    sent.append((r.clock.now(), _ax.name, _meth))
                depth[0] += 1
                try:
                    return _orig(*a, **kw)
                finally:
                    depth[0] -= 1
            setattr(ax, meth, wrapped)
    return sent


def codes(r, kind):
    return [e["code"] for e in r.log.events if e["kind"] == kind]


# ---------------------------------------------------------------------------------------------- the firmware's model
def test_the_piston_firmware_reads_stages_on():
    """FakeController (the Teensy's model): STAGES_ON falling stops the move, clears homed and reports it; M and H are
    refused until it is back; then the piston must be homed again."""
    t = [0.0]
    fc = FakeController(Config().screw, lambda: t[0])
    ax = StepDirAxis(FakeLink(fc), Config().screw, sleep=lambda dt: t.__setitem__(0, t[0] + dt))
    ax.home(wait=True)
    ax.move_abs(5.0)
    t[0] += 0.2
    assert ax.busy() and ax.powered_now() is True
    fc.power_lost(t[0])
    s = ax.status()
    assert s["stg"] == 0 and s["busy"] == 0 and s["homed"] == 0 and s["err"] == 7
    assert "FP" in ax.flags() and "WR" in ax.flags() and ax.powered_now() is False
    with pytest.raises(RuntimeError, match="stages off"):
        ax.move_abs(6.0)
    with pytest.raises(RuntimeError, match="stages off"):
        ax.home(wait=False)
    fc.power_back()
    assert ax.powered_now() is True and "FP" not in ax.flags() and "WR" in ax.flags()
    with pytest.raises(RuntimeError, match="not homed"):
        ax.move_abs(6.0)
    ax.home(wait=True)
    ax.move_abs(6.0, wait=True)
    assert abs(ax.position() - 6.0) < 0.01


def test_a_firmware_from_before_stages_on_still_parses():
    s = parse_status("S 0 0 0 1 0 1 0 1 0 1 0")
    assert s["stg"] is None and s["homed"] == 1
    assert parse_status("S 0 0 0 1 0 1 0 1 0 1 7 0")["stg"] == 0
    with pytest.raises(ValueError):
        parse_status("S 0 0 0 1")


# ---------------------------------------------------------------------------------------------- outside a hold
@pytest.mark.parametrize("module", [True, False], ids=["module", "no module"])
def test_the_estop_drops_the_stages_and_nothing_moves_until_they_are_homed(rig, module):
    """The E-stop in a bench move, both stages homed: the move stops (C-38: ESTOP_OK with the module, the chain opening
    without it), K8 is out and the recoater runs on at most its coast; both positions are unknown. With the E-stop
    turned out a move is still refused; STAGES ON and a home make them usable again."""
    cfg = Config()
    cfg.contacts.monitored = module
    r = rig(cfg)
    r.sup.connect()
    r.sup.home_stages()
    r.w.press_reset()
    r.sup.poll()
    x0 = r.m.recoater.position()
    where = {}

    def press(w):
        where["x"] = w.axes["recoater"]._pos_at(w.clock.now()) if w.axes["recoater"].move else w.axes["recoater"].pos
        w.estop_ok = False
    r.w.at(r.clock.now() + 0.3, press)
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, x0 + 60.0, 20.0)
    assert e.value.code == Code.INTERLOCK_OPEN
    assert ("ESTOP_OK low" if module else "safety chain opened") in e.value.message
    assert not r.w.k8 and r.sup._stages_lost and "STAGES_LOST" in codes(r, "warning")
    rec = r.w.axes["recoater"]
    assert not rec.powered and not rec.homed and rec.move is None
    assert 0.0 <= rec.pos - where["x"] <= rec.coast_mm + 1e-9
    r.w.estop_ok = True
    r.w.press_reset()
    with pytest.raises(Fault) as e:
        r.sup.move(r.m.recoater, 50.0)
    assert e.value.code == Code.STAGE_FAULT and "positions are unknown" in e.value.message
    assert "STAGES ON" in e.value.message
    r.w.press_stages_on()
    assert r.w.k8 and r.sup._stages_powered()
    r.sup.home_stages()
    assert r.sup._stages_lost is None and "STAGES_HOMED" in codes(r, "info")
    r.sup.move(r.m.recoater, 50.0)
    assert abs(r.m.recoater.position() - 50.0) < 0.05


def test_stages_on_needs_the_estop_turned_out(rig):
    """K8 latches out: turning the E-stop out alone doesn't bring the power back, and STAGES ON does nothing while the
    E-stop is in."""
    r = rig()
    r.w.estop_ok = False
    r.clock.sleep(0.1)
    assert not r.w.k8
    r.w.press_stages_on()
    assert not r.w.k8
    r.w.estop_ok = True
    r.clock.sleep(0.1)
    assert not r.w.k8
    r.w.press_stages_on()
    assert r.w.k8


@pytest.mark.parametrize("now", [False, True], ids=["zaber piston", "screw piston"])
def test_the_stages_power_lost_without_the_estop_ends_the_build_by_name(rig, now):
    """K8's coil supply lost mid-layer (F7 open): no E-stop, K1 still in. The stage check finds the stages dark (the
    Zaber doesn't answer; the screw piston's Teensy reports STAGES_ON low) and ends the build with STAGE_FAULT."""
    cfg = Config().now_set() if now else Config()
    r = rig(cfg)
    r.w.on_layer(1, lambda w: w.at(w.clock.now() + 0.4, lambda w2: setattr(w2, "stage_supply_ok", False)))
    r.run(3, finish=False)
    r.assert_safe()
    f = r.summary["fault"]
    assert f["code"] == "STAGE_FAULT" and ("K8" in f["message"]), f
    assert r.sup._stages_lost


def test_the_start_up_asks_for_stages_on(rig):
    """At power-up K8 is out until STAGES ON is pressed: the start-up asks for it before anything else, and the build
    then runs."""
    r = rig()
    r.w.k8 = False
    for ax in r.w.axes.values():
        ax.power_lost(0.0)
    s = r.run(2, finish=False)
    assert s["result"] == "complete", s["fault"]
    prompts = codes(r, "prompt")
    assert prompts[0] == "stages_on" and r.w.k8


def test_the_start_up_names_an_estop_still_in(rig):
    """The same with the E-stop still in and the input module fitted: the wait for STAGES ON names the E-stop."""
    r = rig()
    r.w.estop_ok = False
    r.clock.sleep(0.1)
    r.run(2, finish=False)
    f = r.summary["fault"]
    assert f["code"] == "INTERLOCK_OPEN" and "ESTOP_OK low" in f["message"]
    assert not r.m.io.out["ARGON"] and r.w.argon_used_L == 0.0


# ---------------------------------------------------------------------------------------------- in a hold
@pytest.mark.parametrize("module", [True, False], ids=["module", "no module"])
def test_an_estop_in_a_hold_waits_for_stages_on_and_homes_before_moving(rig, module):
    """Decision 20 (c) with K8: the E-stop in layer 2 holds the build cold. The E-stop is turned out a minute later and
    the resume asked for: the gate asks for STAGES ON before SAFETY RESET, no stage is commanded until the resume homes
    both, and the layer is redone."""
    r = rig(held_cfg(module))
    sent = record_stage_commands(r)
    t_in = {}

    def press(w):
        t_in["t"] = w.clock.now()
        w.estop_ok = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(2, lambda w: w.at(w.clock.now() + 0.4, press))
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 5, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN"] and s["holds"][0]["layer"] == 2
    prompts = codes(r, "prompt")
    i = prompts.index("HOLD")
    assert prompts.index("STAGES_ON", i) < prompts.index("RESUME_RESET", i)
    # no stage commanded from the E-stop until the resume's home, and that home is both stages'
    after = [x for x in sent if x[0] >= t_in["t"]]
    assert after[0][2] == "home" and {a for _, a, m in after[:2] if m == "home"} == {"piston", "recoater"}, after[:4]
    assert "STAGES_LOST" in codes(r, "warning") and "STAGES_HOMED" in codes(r, "info")
    assert r.sup._stages_lost is None
    held = [(e["kind"], e["code"]) for e in r.log.events if e["kind"] in ("heaters", "hold")]
    j = held.index(("hold", "HEAT_OFF"))
    k = held.index(("hold", "RESUME"))
    assert ("heaters", "ON") not in held[j:k]


def test_an_estop_in_a_hold_on_the_screw_piston(rig):
    """The same on the now set (the screw piston on its Teensy, the used X-LSM150A, no input module): the Teensy
    reports STAGES_ON low and clears homed, the hold keeps the build, and the resume homes both again. A piston that
    sank 3 mm while unpowered is found by that home: the redone layer is at its height."""
    r = rig(held_cfg(now=True))
    r.w.piston_sink_mm = 3.0

    def press(w):
        w.estop_ok = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "estop_ok", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())

    r.w.on_layer(2, lambda w: w.at(w.clock.now() + 0.4, press))
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 5, s["fault"]
    fc = r.w.axes["piston"]
    assert fc.stages_on and fc.homed
    rows = [x for x in r.log.layers if x["layer"] == 2]
    assert rows[0]["held"] == 1.0 and rows[-1]["complete"] == 1.0
    assert abs(r.m.piston.position() - r.sup.layer_z(4)) < 0.01


def test_the_chain_proof_test_leaves_the_stages_to_be_homed(rig):
    """The chain proof test presses the E-stop on purpose: K8 drops, which the test doesn't count as a fault, and
    afterwards no move runs until STAGES ON and a home."""
    r = rig()
    r.sup.connect()
    r.sup.startup()
    attr = {"estop": "estop_ok", "key": "key_on", "lid": "lid_closed", "beam_tube": "tube_closed"}
    out = commission.chain_proof_test(r.sup, operate=lambda dev, opened: setattr(r.w, attr[dev], not opened))
    assert [o["opened_chain"] for o in out] == [True] * 4
    assert r.sup._stages_lost and not r.w.k8
    with pytest.raises(Fault, match="positions are unknown"):
        r.sup.move(r.m.recoater, 40.0)
    r.w.press_stages_on()
    r.sup.home_stages()
    r.sup.move(r.m.recoater, 40.0)
