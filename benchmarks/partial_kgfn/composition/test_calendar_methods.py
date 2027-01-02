"""Tests for the lab calendar (``lab_calendar.py``) and the calendar methods (``cal_eifn.py``,
``cal_pkgfn.py``): machines are never double-booked, results come back after their lag, the ledger
and the calendar agree, and with nothing pending each method makes the choice of its one-at-a-time
version, while a pending step lowers the value of repeating it.

Run from the repo root: ``python -m pytest benchmarks/partial_kgfn/composition/test_calendar_methods.py -q``
(about two minutes: the method tests fit small SAAS models).
"""

from __future__ import annotations

import copy

import pytest
import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

from benchmarks.partial_kgfn.composition import lab_calendar as LC
from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition.cal_common import PendingLogEI, as16
from benchmarks.partial_kgfn.composition.cal_eifn import CalendarEIFN
from benchmarks.partial_kgfn.composition.cal_pkgfn import NODES_OF, CalendarPKGFN

torch.set_default_dtype(torch.double)
TINY = {"warmup": 16, "samples": 16, "thinning": 4, "n_mc": 16, "raw": 16, "local": 8, "restarts": 2, "maxiter": 10,
        "reuse_sobol": 4, "reuse_top": 1, "fantasies": 4, "grid": 16, "inner_local": 8, "n_cand": 4, "window_draws": 4}
BUDGET = 25_224.0
F_STAR = 1.0  # regrets are not checked here


def _no_overlaps(cal):
    for m in LC.MACHINES:
        iv = sorted((b.start, b.machine_end) for b in cal.history if cal.durations[b.what][0] == m)
        for (s0, e0), (s1, e1) in zip(iv, iv[1:]):
            assert s1 >= e0 - 1e-9, (m, (s0, e0), (s1, e1))


# ---------------------------------------------------------------------------
# The calendar
# ---------------------------------------------------------------------------


def test_bookings_fill_gaps_wait_for_powder_and_never_overlap():
    cal = LC.Calendar()
    run = cal.book("first_run", "a")
    assert (run.start, run.machine_end, run.done) == pytest.approx((0.0, 5 / 3, 5 / 3 + 0.5))
    e = cal.book("energy", "a")  # waits for powder a's run, not for its PSD result
    assert e.start == pytest.approx(5 / 3)
    late = cal.book("scan", "b", after=3.0)
    early = cal.book("thermal", "b")  # fits in the printer's gap before the booking at day 3
    assert early.start == pytest.approx(0.0) and late.start == pytest.approx(3.0)
    wedge = cal.book("density", "b")  # the gap from 0.5 (after 'thermal') to 1.67 fits it
    assert wedge.start == pytest.approx(0.5)
    box = cal.book("container", "c")
    assert box.done == pytest.approx(10.0) and cal.book("mech", "c").start == pytest.approx(10.0)
    _no_overlaps(cal)
    for b in cal.history:
        assert b.done == pytest.approx(b.machine_end + cal.durations[b.what][2])


def test_results_come_back_in_order_and_only_when_due():
    cal = LC.Calendar()
    for what in ("energy", "scan", "thermal", "density", "mech"):
        cal.book(what, "a", tag=what)
    assert cal.collect() == [] and not cal.idle("printer") and cal.idle("atomizer")
    cal.t = 1.5  # energy (printer 0-0.5, then 1 day) and scan (0.5-1, then half a day)
    assert [b.tag for b in cal.collect()] == ["energy", "scan"]
    cal.t = 100.0  # thermal at 1.75, density at 3, mech at 5.5
    assert [b.tag for b in cal.collect()] == ["thermal", "density", "mech"] and cal.running() == []


class _Printer:
    """Books one single-track experiment on a powder on hand whenever the printer is idle."""

    def __init__(self):
        self.back, self.checks = [], []

    def receive(self, bookings):
        self.back += [b.tag for b in bookings]

    def checkpoint(self, t):
        self.checks.append((t, len(self.back)))

    def choose(self, cal):
        if not cal.idle("printer"):
            return False
        cal.book("energy", "stock", tag=len(cal.history))
        return True


def test_simulate_keeps_the_printer_busy_and_scores_checkpoints():
    m, cal = _Printer(), LC.Calendar()
    n = LC.simulate(m, cal, horizon=5.0, checkpoints=[0.0, 2.5, 5.0])
    assert n == 11  # at 0, 0.5, ..., 5.0
    assert [t for t, _ in m.checks] == [0.0, 2.5, 5.0]
    assert m.checks[1][1] == 3  # by day 2.5: the ones started at 0, 0.5 and 1 (each back a day after the printer)
    _no_overlaps(cal)


class _Stuck:
    """Keeps booking work that starts later (a container), never filling the idle machines."""

    def __init__(self):
        self.n = 0

    def receive(self, bookings):
        pass

    def checkpoint(self, t):
        pass

    def choose(self, cal):
        self.n += 1
        cal.book("container", f"c{self.n}")
        return self.n < 1000


def test_simulate_moves_on_when_a_method_never_fills_a_machine():
    m = _Stuck()
    LC.simulate(m, LC.Calendar(), horizon=1.0, checkpoints=[])
    assert m.n < 1000


def test_a_new_composition_is_eight_atomizer_runs_and_2800():
    """Random search's first action: the ledger's price and the calendar's atomizer runs agree."""
    prob = L.CalphadLPBFNetwork("medium")
    r = CalendarEIFN(prob, "random", 0, BUDGET, F_STAR, TINY)
    cal = LC.Calendar()
    assert r.choose(cal)
    runs = [b for b in cal.history if b.what in ("first_run", "restock_run")]
    assert len(runs) == 8 and r.led.spent == pytest.approx(2800.0)
    tests = [b for b in cal.history if cal.durations[b.what][0] == "printer"]
    assert [b.what for b in tests] == ["energy", "scan", "thermal", "density", "mech"]
    assert max(b.done for b in cal.history) == pytest.approx(8 * 5 / 3 + 0.5 + 3.0)
    assert not r.choose(cal)  # the atomizer is busy: random search waits for it
    _no_overlaps(cal)


# ---------------------------------------------------------------------------
# EIFN: nothing pending = one at a time; a pending point lowers repeating it
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def eifn():
    prob = L.CalphadLPBFNetwork("medium")
    m = CalendarEIFN(prob, "choice", 0, BUDGET, F_STAR, TINY)
    m.data.refit()
    return m


def test_eifn_with_nothing_pending_is_the_one_at_a_time_acquisition(eifn):
    acq, _ = eifn._acq(seed=7)
    assert acq.X_pending is None
    X = as16(torch.rand(5, 13, generator=torch.Generator().manual_seed(1))).unsqueeze(1)
    with torch.no_grad():
        joint, direct = acq(X), acq.log_ei(X)
    assert torch.allclose(joint, direct) and torch.allclose(acq.marginal(X), direct)


def test_eifn_first_choice_is_the_same_in_both_modes(eifn):
    par, one = copy.deepcopy(eifn), copy.deepcopy(eifn)
    one.one_at_a_time = True
    assert par.choose(LC.Calendar()) and one.choose(LC.Calendar())
    a, b = par.log[0], one.log[0]
    assert (a["kind"], a["powder"]) == (b["kind"], b["powder"])
    assert torch.allclose(torch.tensor(a["x"]), torch.tensor(b["x"]))
    assert not one.choose(LC.Calendar())  # one at a time: waits for the results


def test_eifn_pending_point_lowers_the_value_of_repeating_it(eifn):
    m = copy.deepcopy(eifn)
    cal = LC.Calendar()
    assert m.choose(cal)
    x16 = m._x16(m.evals[-1]).reshape(1, 1, -1)
    acq, best_f = m._acq(seed=11)
    assert acq.X_pending is not None and acq.X_pending.shape[0] == 1
    alone = PendingLogEI(m.data.models, m.prob, best_f, n_mc=m.s["n_mc"], seed=11)
    with torch.no_grad():
        assert float(acq.marginal(x16)) < float(alone(x16)) - 1.0  # repeating it adds little


# ---------------------------------------------------------------------------
# pKGFN: nothing running = one at a time; a running step is believed
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def pkgfn():
    prob = L.CalphadLPBFNetwork("medium")
    m = CalendarPKGFN(prob, 0, BUDGET, F_STAR, TINY)
    m.data.refit()
    return m


def test_pkgfn_with_nothing_running_uses_the_fitted_models(pkgfn):
    assert not pkgfn.running
    assert all(a is b for a, b in zip(pkgfn.believed_models(), pkgfn.data.models))


def test_pkgfn_first_choice_is_the_same_in_both_modes(pkgfn):
    par, one = copy.deepcopy(pkgfn), copy.deepcopy(pkgfn)
    one.one_at_a_time = True
    assert par.choose(LC.Calendar()) and one.choose(LC.Calendar())
    a, b = par.steps[0], one.steps[0]
    assert (a["group"], a["parent"], a["powder"]) == (b["group"], b["parent"], b["powder"])
    assert torch.allclose(torch.tensor(a["own"]), torch.tensor(b["own"]))
    assert a["kg_per_cost"] == pytest.approx(b["kg_per_cost"], rel=1e-9)
    assert not one.choose(LC.Calendar())  # one at a time: waits for the results


def test_pkgfn_believer_keeps_the_mean_and_removes_the_uncertainty(pkgfn):
    m = copy.deepcopy(pkgfn)
    cal = LC.Calendar()
    assert m.choose(cal)
    (st,) = m.running.values()
    believed = m.believed_models()
    for k in NODES_OF[st["group"]]:
        x = st["inputs"][k].reshape(1, 1, -1)
        with torch.no_grad():
            p0 = BatchedMultiOutputGPyTorchModel.posterior(m.data.models[k], x)
            p1 = BatchedMultiOutputGPyTorchModel.posterior(believed[k], x)
        assert torch.allclose(p0.mean, p1.mean, atol=1e-3 * float(p0.variance.sqrt().max()) + 1e-6)
        assert bool((p1.variance < p0.variance).all())
    for k in set(range(m.prob.n_nodes)) - set(NODES_OF[st["group"]]):
        assert believed[k] is m.data.models[k]


def test_pkgfn_running_step_lowers_the_value_of_repeating_it(pkgfn):
    m = copy.deepcopy(pkgfn)
    cal = LC.Calendar()
    assert m.choose(cal)
    (st,) = m.running.values()
    nodes = NODES_OF[st["group"]]
    inputs = {k: st["inputs"][k].unsqueeze(0) for k in nodes}
    F, C = m.s["fantasies"], m.data.models[0].batch_shape[0]
    from botorch.utils.sampling import draw_sobol_normal_samples

    zz = draw_sobol_normal_samples(d=m.prob.n_nodes, n=F, dtype=torch.double, seed=5)
    z = {k: zz[:, k:k + 1] for k in range(m.prob.n_nodes)}
    cf = torch.arange(F) % C
    xi = draw_sobol_normal_samples(d=2, n=m.s["window_draws"], dtype=torch.double, seed=6)
    X_inner = m.inner_set(m.data.models, m._initial_rec(), 17)
    plain = float(m.group_kg(m.data.models, nodes, inputs, X_inner, z, cf, xi)[0])
    believed = float(m.group_kg(m.believed_models(), nodes, inputs, X_inner, z, cf, xi)[0])
    assert believed < plain
