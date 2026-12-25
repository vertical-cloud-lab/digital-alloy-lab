"""Lines in the supervisor's scan steps (ftctl/scanctl.py) that a mutation run found no test guarding: each test
here fails with its line removed. They use a stub scan card whose layer_report() and controller() return crafted
values, so no simulated build is needed. None of this is a safety function."""
import types

import pytest

from ftctl import scanctl
from ftctl.faults import Fault
from ftctl.hw.interfaces import ScanCardError

REPORT = dict(end="END", fault="", cause=[], frames=1000, planned=1000, gate_frames=400, gate_longest_s=0.001,
              underruns=0)
CONTROLLER = dict(permit=True, waiting=[], safety_ok=True, armed=True, busy=False, limits_valid=True, fault="",
                  cause=[], note="", head_frames=None, head_bad_frames=None, head_last_bad="")


class Log:
    def __init__(self):
        self.events = []

    def event(self, kind, code, text="", **kw):
        self.events.append(dict(kind=kind, code=code, text=text, **kw))


class Card:
    """A scan card that answers with what the test gives it, and counts the reports read."""

    def __init__(self, rep, c, dead=False):
        self.rep, self.c, self.dead, self.reports = rep, c, dead, 0

    def layer_report(self):
        self.reports += 1
        return dict(self.rep)

    def controller(self):
        if self.dead:
            raise ScanCardError("no reply from the scan controller")
        return dict(self.c)


def stub(rep=None, c=None, dead=False):
    card = Card(dict(REPORT, **(rep or {})), dict(CONTROLLER, **(c or {})), dead)
    sup = types.SimpleNamespace(m=types.SimpleNamespace(scan=card), log=Log(),
                                clock=types.SimpleNamespace(now=lambda: 12.0))
    return sup, card


def said(err) -> str:
    return " ".join(str(a) for a in err.value.args) + " " + str(getattr(err.value, "text", ""))


def test_after_list_takes_a_report_that_says_end_with_every_frame_and_no_fault():
    sup, _ = stub()
    row = {}
    assert scanctl.after_list(sup, 3, row)["frames"] == 1000 and row["scan_end"] == 1.0


@pytest.mark.parametrize("rep, text", [
    (dict(frames=999), "END after 999 of 1000 frames"),               # END, with a frame short of the plan
    (dict(end="STOPPED"), "STOPPED after 1000 of 1000 frames"),       # every frame, and not END
    (dict(fault="PERMIT", cause=["o2"]), "END after 1000 of 1000 frames"),   # END, every frame, a fault of its own
])
def test_after_list_refuses_a_report_that_fails_one_of_its_three_terms(rep, text):
    """A layer counts as scanned only if its report says END, with every planned frame, and no fault. Each report
    here fails one of the three and passes the other two."""
    sup, _ = stub(rep=rep)
    with pytest.raises(Fault) as err:
        scanctl.after_list(sup, 3, {})
    assert "cut the list short" in said(err) and text in said(err)


def test_make_ready_refuses_a_controller_that_is_still_running_a_list():
    sup, _ = stub(c=dict(busy=True))
    with pytest.raises(Fault) as err:
        scanctl._make_ready(sup, "before layer 3", False, 1.0)
    assert "before layer 3: the scan controller is still running a list" in said(err)


def test_cut_report_reads_no_report_for_a_layer_whose_list_never_started():
    """safe_stop() reads the report of a list that was started and not reported. A row with no t_scan_start is a
    layer whose list never started: no report is read and the row is left as it is."""
    sup, card = stub(rep=dict(end="FAULT", frames=10))
    row = dict(layer=3)
    scanctl.cut_report(sup, row)
    assert card.reports == 0 and row == dict(layer=3) and sup.log.events == []
    row = dict(layer=3, t_scan_start=5.0)                    # started, not reported: read once
    scanctl.cut_report(sup, row)
    assert card.reports == 1 and row["scan_end"] == 0.0 and row["scan_frames"] == 10.0
    scanctl.cut_report(sup, row)                             # already reported: not read again
    assert card.reports == 1


def test_state_is_none_when_the_link_is_dead():
    """_state() is read for a refusal's message. A dead link gives None there, and no exception."""
    sup, _ = stub(dead=True)
    assert scanctl._state(sup) is None
    sup, _ = stub()
    assert scanctl._state(sup)["permit"] is True


# ---------------------------------------------------------------------------------------------------- the driver
def driver(program, dev):
    from ftctl.config import Config
    from ftctl.hw import xy2

    return xy2.Xy2Scan(Config(), program.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)


def test_open_stops_a_controller_it_finds_armed(program):
    """A run before this one left the controller armed. CONFIG is refused while armed, so open() stops it first:
    open() goes through, and the controller is disarmed with the stop's fault cleared."""
    from ftctl.hw import xy2

    dev = xy2.FakeXy2Device(clock=lambda: 5.0, ticks_per_status=100)
    dev.armed = True
    card = driver(program, dev)
    card.open()
    assert not dev.armed and dev.fault == 0 and card.boot_fault == xy2.F_STOPPED
    assert xy2.STOP in [t for t, _ in dev.log] and xy2.CONFIG in [t for t, _ in dev.log]


def test_stop_reads_the_status_again(program):
    """After stop() the driver's cached status is the controller's after the stop (disarmed, STOPPED), with no
    status request from the caller: checkin() and last_error() read the cache."""
    from ftctl.hw import xy2

    dev = xy2.FakeXy2Device(clock=lambda: 5.0, ticks_per_status=100)
    card = driver(program, dev)
    card.open()
    card.arm()
    assert card.status()["flags"] & xy2.FL_ARMED and card.last_error() == 0
    card.stop()
    assert not card.st["flags"] & xy2.FL_ARMED and card.last_error() == xy2.F_STOPPED


def test_controller_names_a_cause_only_for_a_permit_fault(program):
    """The status keeps the last permit drop's bits until the next list starts. controller() gives them as the
    cause of a PERMIT fault, and gives no cause for a fault of another kind latched after it."""
    from ftctl.hw import xy2

    dev = xy2.FakeXy2Device(clock=lambda: 5.0, ticks_per_status=100)
    card = driver(program, dev)
    card.open()
    card.arm()
    dev.set_inputs(permit=False, o2_ok=False)                # the latch clears with the O2 relay open
    c = card.controller()
    assert c["fault"] == "PERMIT" and c["cause"] == [k for bit, k in xy2.PD_KEYS if bit & xy2.PD_O2] != []
    dev.set_inputs(permit=True, o2_ok=True)
    card.reset_fault()
    card.stop()                                              # another fault, with the drop's bits still in the status
    c = card.controller()
    assert dev.permit_drop == xy2.PD_O2 and c["fault"] == "STOPPED" and c["cause"] == []
