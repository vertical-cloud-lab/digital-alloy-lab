"""A lab calendar for the next benchmark: one atomizer, one printer, and the tests' turnaround.

Time is in working days. Every experiment occupies a machine for a while and its result comes
back some time after the machine is done (``DURATIONS``; ``PLAN.md`` gives the sources):

============  =========  ============  ==========  ==============================================
experiment    machine    machine days  then, days  source
============  =========  ============  ==========  ==============================================
first_run     atomizer   5/3           0.5         6 h a run at up to 3 runs a week
                                                   (``atom_h_run``, ``atom_runs_week_max`` in
                                                   ``custom-ded/compare/twin.py``); PSD, flow and
                                                   apparent density the next half day (estimate)
restock_run   atomizer   5/3           0           the same run, checked for size only
container     none       0             10          a bought container's lead time (estimate)
energy        printer    0.5           1.0         2 builds a day (``lpbf_builds_day``,
scan          printer    0.5           0.5         ``lpbf_h_build`` 2.5 h); then section, polish
thermal       printer    0.5           0.25        and measure: 1.5-3.5 h of hands-on work a
density       printer    0.5           1.0         composition (``char_h``) spread over the days
mech          printer    0.5           3.0         shown (estimates); tensile bars are machined
                                                   and tested (estimate)
============  =========  ============  ==========  ==============================================

Each machine keeps a list of booked intervals. An experiment starts at the first gap on its
machine that is long enough and comes after everything it needs: an experiment on a powder waits
for that powder's booked atomizer runs (or container) to finish, and the experiments of one action
are booked in order. People, the bench and machine faults are not modeled.

``simulate`` is the loop. Whenever a machine is idle, the method is asked for an action whose first
experiment uses an idle machine; it sees what is still running, but not the results. It may book
one or decline, and is asked again until it declines or no machine is idle. Then time moves to the
next event: a machine coming free, a result coming back or a checkpoint. At each checkpoint the
method's recommendation is scored.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

DURATIONS = {  # experiment: (machine, machine days, days until the result is back after the machine)
    "first_run": ("atomizer", 5.0 / 3.0, 0.5),
    "restock_run": ("atomizer", 5.0 / 3.0, 0.0),
    "container": (None, 0.0, 10.0),
    "energy": ("printer", 0.5, 1.0),
    "scan": ("printer", 0.5, 0.5),
    "thermal": ("printer", 0.5, 0.25),
    "density": ("printer", 0.5, 1.0),
    "mech": ("printer", 0.5, 3.0),
}
MACHINES = ("atomizer", "printer")
EPS = 1e-9
MAX_BURST = 20  # actions booked at one moment without filling an idle machine before simulate moves on


@dataclass(order=True)
class Booking:
    done: float  # when the result is back
    seq: int
    what: str = field(compare=False)
    powder: str = field(compare=False)
    start: float = field(compare=False)
    machine_end: float = field(compare=False)
    tag: object = field(compare=False, default=None)  # what the method needs when the result comes back


class Calendar:
    """Booked machine time, the results still out, and the powders' ready times."""

    def __init__(self, durations=None):
        self.durations = dict(DURATIONS if durations is None else durations)
        self.t = 0.0
        self.busy = {m: [] for m in MACHINES}  # sorted (start, end) intervals
        self.out: list[Booking] = []  # a heap of bookings whose results are not back yet
        self.ready = {}  # powder: when its booked material is on hand
        self.history: list[Booking] = []
        self._seq = 0

    # -- machines -------------------------------------------------------------------------------
    def idle(self, machine: str, t: float | None = None) -> bool:
        t = self.t if t is None else t
        return not any(s <= t + EPS < e for s, e in self.busy[machine])

    def idle_machines(self) -> list[str]:
        return [m for m in MACHINES if self.idle(m)]

    def _earliest(self, machine: str, ready: float, days: float) -> float:
        t = max(ready, self.t)
        for s, e in self.busy[machine]:
            if e <= t + EPS:
                continue
            if s >= t + days - EPS:
                break
            t = max(t, e)
        return t

    def next_free(self, machine: str) -> float:
        """When ``machine`` is next idle (now, if it is)."""
        t = self.t
        for s, e in self.busy[machine]:
            if s <= t + EPS < e:
                t = e
        return t

    # -- booking --------------------------------------------------------------------------------
    def book(self, what: str, powder: str, tag=None, after: float = 0.0) -> Booking:
        """Book one experiment (or restock) on ``powder``, no earlier than ``after``."""
        machine, days, lag = self.durations[what]
        makes_material = what in ("first_run", "restock_run", "container")
        ready = max(after, self.t) if makes_material else max(after, self.t, self.ready.get(powder, 0.0))
        start = self._earliest(machine, ready, days) if machine else ready
        end = start + days
        if machine:
            self.busy[machine].append((start, end))
            self.busy[machine].sort()
        if makes_material:
            self.ready[powder] = max(self.ready.get(powder, 0.0), end + (lag if what == "container" else 0.0))
        self._seq += 1
        b = Booking(done=end + lag, seq=self._seq, what=what, powder=powder, start=start, machine_end=end, tag=tag)
        heapq.heappush(self.out, b)
        self.history.append(b)
        return b

    def running(self) -> list[Booking]:
        """Bookings whose results are not back yet."""
        return list(self.out)

    def collect(self) -> list[Booking]:
        """The bookings whose results are back by now, in the order they came back."""
        back = []
        while self.out and self.out[0].done <= self.t + EPS:
            back.append(heapq.heappop(self.out))
        return back

    def next_event(self, checkpoints: list[float]) -> float | None:
        """The next time something changes: a machine comes free, a result comes back, or a
        checkpoint."""
        times = [self.next_free(m) for m in MACHINES if not self.idle(m)]
        times += [b.done for b in self.out]
        times += [c for c in checkpoints if c > self.t + EPS]
        times = [t for t in times if t > self.t + EPS]
        return min(times) if times else None

    def first_machine(self, what: list[str]) -> str | None:
        """The machine of the first experiment of a list that uses one."""
        for w in what:
            if self.durations[w][0]:
                return self.durations[w][0]
        return None


def simulate(method, cal: Calendar, horizon: float, checkpoints: list[float], max_actions: float = math.inf):
    """Run ``method`` on ``cal`` until ``horizon`` working days (or ``max_actions`` actions, or until
    nothing can happen). The method implements ``receive(bookings)``, ``choose(cal) -> bool`` (book
    one action whose first experiment uses an idle machine, or decline) and ``checkpoint(t)``."""
    pending_checks = sorted(c for c in checkpoints if c <= horizon + EPS)
    n_actions = 0
    while True:
        back = cal.collect()
        if back:
            method.receive(back)
        while pending_checks and pending_checks[0] <= cal.t + EPS:
            method.checkpoint(pending_checks.pop(0))
        stuck = 0
        while cal.idle_machines() and n_actions < max_actions:
            idle = cal.idle_machines()
            if not method.choose(cal):
                break
            n_actions += 1
            stuck = stuck + 1 if cal.idle_machines() == idle else 0
            if stuck >= MAX_BURST:
                break  # the method keeps booking work that starts later; let time move on
        t_next = cal.next_event(pending_checks)
        if t_next is None or t_next > horizon + EPS:
            break
        cal.t = t_next
    for c in pending_checks:  # nothing more can happen: the last recommendation stands
        cal.t = max(cal.t, c)
        back = cal.collect()
        if back:
            method.receive(back)
        method.checkpoint(c)
    return n_actions
