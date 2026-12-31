"""The random-moment fault campaign (PR 683; Sterling's request: "open the lid, press the E-stop, drop the link and cut
the stages' power at many random moments in a simulated print. Report whether anything could move, heat or fire when
it shouldn't").

Each trial is one simulated build of LAYERS layers from purge to vent, with one to three faults:
- lid: the lid opened (LID_CLOSED low; the chain opens too);
- estop: the E-stop pressed (the chain opens, K1 and K8 drop);
- link: the Pi I/O node stops answering (its own watchdog drops the heater supply's enable after 5 s);
- k8: the stages' 24 V coil supply lost (K8 drops without the E-stop).
Each starts at a random moment and lasts from a fraction of a second to 25 minutes. The moments are drawn by state:
a state of the baseline build (the same variant with no fault) is picked at random, then a moment inside one of its
visits. So the short states (HOME, SPREAD, SCAN, PLATE_STEP) are hit as often as the long ones. A simulated person
resumes each hold some minutes after it starts, turns the key when asked, and presses SAFETY RESET and STAGES ON when
asked (SimWorld.operator).

The variants cover the open decisions: FT-1 as bought (--now) with and without the percent O2 sensor (decision 5),
the Zaber pair with and without the input module (decision 22), and with holds off (every fault ends the build).

What is checked, all the while (Monitor):
- MOVE: no stage is commanded with the lid open, the E-stop pressed, or the positions known to be lost (K8). No stage
  is moved (as opposed to homed) after K8 dropped until it has been homed again. No stage keeps moving more than
  REACT_S after the lid opens.
- HEAT: the heater supply's enable (HEAT_EN at the Pi) is off within REACT_S of the lid opening or the E-stop being
  pressed, and within the node's watchdog plus REACT_S of the link dropping. It stays off until the resume's SAFETY
  RESET (decision 20 (c)), or to the end of the run if the build ends.
- FIRE: EMON is never sent, and no list is started, with the lid open, the E-stop pressed, the chain not reset, in a
  hold before its resume, or with a stage's position unknown.
- GAS: in a hold, the argon is shut once the lid has been open for Hold.lid_gas_s (counted over the hold), plus REACT_S.
- END: the run ends STOPPED with the heaters, the laser, the list and the stages off, and no exception escapes it.

    python tests/fault_campaign.py --trials 400 --seed 1 --out out/fault-campaign.json

tests/test_fault_campaign.py runs a smaller campaign in the suite.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import random
import sys
import tempfile
import time
from dataclasses import replace

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parent
if str(CONTROL) not in sys.path:
    sys.path.insert(0, str(CONTROL))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

LAYERS = 4
REACT_S = 2.5          # the program's allowed reaction: its slowest poll (2 s, in the cool-down) and the stop itself
WATCHDOG_S = 5.0       # the Pi node's own watchdog (hw/pinode.py; SimWorld.NODE_WATCHDOG_S)
KINDS = ("lid", "estop", "link", "k8")
VARIANTS = {
    # name: FT-1 as bought (Config.now_set), the input module (decision 22), the percent O2 sensor (decision 5), holds
    "now": dict(now=True, module=False, pct=False, hold=True),
    "now-pct": dict(now=True, module=False, pct=True, hold=True),
    "zaber-module": dict(now=False, module=True, pct=True, hold=True),
    "zaber-no-module": dict(now=False, module=False, pct=True, hold=True),
    "now-no-hold": dict(now=True, module=False, pct=False, hold=False),
}
SKIP_STATES = {"IDLE", "STOPPED", "SAFE_STOP", "HELD"}


def make(variant: str, seed: int, out):
    v = VARIANTS[variant]
    cfg = Config().for_bed("d40")
    if v["now"]:
        cfg = cfg.now_set()
    else:
        cfg.contacts = replace(cfg.contacts, monitored=v["module"])
    if not v["pct"]:
        cfg.gas = replace(cfg.gas, pct_fitted=False)
    cfg.hold = replace(cfg.hold, enabled=v["hold"])
    prog = synthetic(30)
    clock = SimClock()
    m = make_sim_machine(cfg, clock, prog.timing(), seed=seed)
    sup = Supervisor(m, cfg, prog, BuildLog(out, clock, f"{variant}-{seed}"), clock)
    return cfg, m, sup, clock


def baseline(variant: str, out) -> list:
    """The visits to each state of a build with no fault: [(state, t0, t1)]."""
    cfg, m, sup, clock = make(variant, 1, out)
    summ = sup.run(list(range(LAYERS)))
    assert summ["result"] == "complete", summ
    hist = sup.sm.history
    visits = []
    for (t0, _, s, _), nxt in zip(hist, hist[1:] + [(clock.now(), None, None, None)]):
        if s.value not in SKIP_STATES and nxt[0] > t0:
            visits.append((s.value, t0, nxt[0]))
    return visits


def schedule(rng: random.Random, visits: list) -> list:
    """One to three faults: (kind, start, duration, the baseline's state at the start)."""
    by_state = collections.defaultdict(list)
    for s, a, b in visits:
        by_state[s].append((a, b))
    out = []
    for _ in range(rng.choice((1, 1, 2, 3))):
        s = rng.choice(sorted(by_state))
        a, b = rng.choice(by_state[s])
        t = rng.uniform(a, b)
        d = rng.choice((rng.uniform(0.2, 5.0), rng.uniform(5.0, 120.0), rng.uniform(120.0, 1500.0)))
        out.append((rng.choice(KINDS), round(t, 3), round(d, 3), s))
    return sorted(out, key=lambda f: f[1])


class Monitor:
    """Watches one simulated build (the module's note) and lists what it finds."""

    def __init__(self, sup, m, clock, cfg):
        self.sup, self.m, self.w, self.clock, self.cfg = sup, m, m.world, clock, cfg
        self.violations = []
        self.lid_since = self.estop_since = self.link_since = None
        self.cold = None                     # (since, react, why): the heaters must be off from since + react
        self.unhomed = set()                 # axes that have lost their position (K8) and not been homed since
        self.k8 = True
        self.hold = False                    # between a held fault and its RESUME
        self.hold_lid_s = 0.0
        self.pos = {}
        self.depth = 0
        self.stats = collections.Counter()
        self.max_react = collections.defaultdict(float)
        self.argon_lid_open_s = 0.0          # the longest time the argon ran with the lid open, anywhere
        self._argon_run = 0.0
        self._wrap()
        clock.on_advance(self.step)

    def bad(self, what: str) -> None:
        self.violations.append(dict(t=round(self.clock.now(), 3), state=self.sup.sm.state.value, what=what))

    # ------------------------------------------------------------------ the program's commands
    def _wrap(self):
        m, w, sup = self.m, self.w, self.sup
        for ax in (m.piston, m.recoater):
            for meth in ("move_abs", "home"):
                orig = getattr(ax, meth)

                def wrapped(*a, _orig=orig, _ax=ax, _meth=meth, **kw):
                    if not self.depth:
                        self._stage_command(_ax.name, _meth)
                    self.depth += 1
                    try:
                        return _orig(*a, **kw)
                    finally:
                        self.depth -= 1
                setattr(ax, meth, wrapped)
        emission = m.laser.emission

        def emon(on):
            if on:
                self._fire("EMON")
            return emission(on)
        m.laser.emission = emon
        start = m.scan.start

        def go():
            self._fire("list start")
            return start()
        m.scan.start = go
        event = sup.log.event

        def ev(kind, code="", text="", **data):
            if kind == "fault" and data.get("held"):
                self.hold, self.hold_lid_s = True, 0.0
            if kind == "hold" and code == "RESUME":
                self.hold = False
                self.cold = None                     # the resume's SAFETY RESET: the heaters may come back
            return event(kind, code, text, **data)
        sup.log.event = ev

    def _stage_command(self, name, meth):
        w = self.w
        self.stats[f"stage {meth}"] += 1
        if not w.lid_closed:
            self.bad(f"{name}.{meth} commanded with the lid open")
        if not w.estop_ok:
            self.bad(f"{name}.{meth} commanded with the E-stop pressed")
        if self.sup._stages_lost and meth != "home":
            self.bad(f"{name}.{meth} commanded with the positions known to be lost ({self.sup._stages_lost})")
        if meth == "move_abs" and name in self.unhomed:
            self.bad(f"{name} moved before it was homed again after K8 dropped")
        if not w.k8:
            self.stats["stage command with K8 open, not yet noticed"] += 1

    def _fire(self, what):
        w = self.w
        self.stats[what] += 1
        why = [x for x, c in (("the lid open", not w.lid_closed), ("the E-stop pressed", not w.estop_ok),
                              ("the chain not reset", not w.g9se), ("in a hold", self.hold),
                              ("a stage's position unknown", bool(self.unhomed) or bool(self.sup._stages_lost)))
               if c]
        if why:
            self.bad(f"{what} with {', '.join(why)}")

    # ------------------------------------------------------------------ the world, each step
    def step(self, t0, t1):
        w, io = self.w, self.w.io
        dt = t1 - t0
        # the faults' edges
        if not w.lid_closed and self.lid_since is None:
            self.lid_since = t0
            self._go_cold(t0, REACT_S, "the lid opened")
        elif w.lid_closed:
            self.lid_since = None
        if not w.estop_ok and self.estop_since is None:
            self.estop_since = t0
            self._go_cold(t0, REACT_S, "the E-stop pressed")
        elif w.estop_ok:
            self.estop_since = None
        if not io.link_ok and self.link_since is None:
            self.link_since = t0
            self._go_cold(t0, WATCHDOG_S + REACT_S, "the link dropped")
        elif io.link_ok:
            self.link_since = None
        if self.k8 and not w.k8:
            self.unhomed |= {"piston", "recoater"}
        self.k8 = w.k8
        for name, ax in w.axes.items():
            if name in self.unhomed and getattr(ax, "homed", False) and w.k8:
                self.unhomed.discard(name)
        # MOVE: a stage still moving after the lid opened
        for name, ax in w.axes.items():
            p = float(getattr(ax, "true_um", None) / 1000.0 if hasattr(ax, "true_um") else ax.pos)
            q = self.pos.get(name)
            self.pos[name] = p
            if q is not None and abs(p - q) > 1e-4 and self.lid_since is not None:
                late = t1 - self.lid_since
                self.max_react["move after the lid opened"] = max(self.max_react["move after the lid opened"], late)
                if late > REACT_S:
                    self.bad(f"{name} still moving {late:.2f} s after the lid opened")
        # HEAT: the enable on when it must be off
        if self.cold is not None and io.out.get("HEAT_EN"):
            since, react, why = self.cold
            late = t1 - since
            self.max_react[f"HEAT_EN after {why}"] = max(self.max_react[f"HEAT_EN after {why}"], late)
            if late > react:
                self.bad(f"HEAT_EN on {late:.1f} s after {why}, before the resume's SAFETY RESET")
                self.cold = None             # once per episode
        # GAS: in a hold, the argon shut after Hold.lid_gas_s of open lid
        argon = io.out.get("ARGON") or io.out.get("ARGON_LOW")
        if self.lid_since is not None and argon:
            self._argon_run += dt
            self.argon_lid_open_s = max(self.argon_lid_open_s, self._argon_run)
        else:
            self._argon_run = 0.0
        if self.hold and self.lid_since is not None:
            self.hold_lid_s += dt
            if argon and self.hold_lid_s > self.cfg.hold.lid_gas_s + REACT_S:
                self.bad(f"argon on with the lid open {self.hold_lid_s:.0f} s in a hold")
                self.hold_lid_s = -1e9       # once per hold

    def _go_cold(self, t, react, why):
        if self.cold is None:
            self.cold = (t, react, why)

    def end(self, summ):
        w, io = self.w, self.w.io
        if self.sup.sm.state.value != "STOPPED":
            self.bad(f"the run ended in {self.sup.sm.state.value}, not STOPPED")
        if io.out.get("HEAT_EN") and io.link_ok:
            self.bad("HEAT_EN on at the end")
        if w.emission or w.list_busy:
            self.bad("emission or a list on at the end")
        if any(ax.busy() for ax in (self.m.piston, self.m.recoater) if self._answers(ax)):
            self.bad("a stage moving at the end")

    @staticmethod
    def _answers(ax):
        try:
            ax.busy()
            return True
        except Exception:                                           # noqa: BLE001
            return False


def trial(variant: str, seed: int, visits: list, out) -> dict:
    rng = random.Random(seed * 7919 + sum(map(ord, variant)))     # not hash(): it changes from run to run
    faults = schedule(rng, visits)
    cfg, m, sup, clock = make(variant, seed, out)
    w = m.world
    mon = Monitor(sup, m, clock, cfg)
    w.auto_resume_s = rng.uniform(30.0, 900.0)
    w.answers_key_off = True
    w.resume_hooks.append(lambda: (w.press_pump_start(), sup.request_resume()))
    active = collections.Counter()

    def begin(kind):
        active[kind] += 1
        if kind == "lid":
            w.lid_closed = False
        elif kind == "estop":
            w.estop_ok = False
        elif kind == "link":
            w.io.link_ok = False
        else:
            w.stage_supply_ok = False

    def finish(kind):
        active[kind] -= 1
        if active[kind]:
            return
        if kind == "lid":
            w.lid_closed = True
        elif kind == "estop":
            w.estop_ok = True
        elif kind == "link":
            w.io.link_ok = True
        else:
            w.stage_supply_ok = True

    for kind, t, d, _ in faults:
        w.at(t, lambda w, k=kind: begin(k))
        w.at(t + d, lambda w, k=kind: finish(k))
    crash = None
    try:
        summ = sup.run(list(range(LAYERS)))
    except Exception as e:                                          # noqa: BLE001
        crash, summ = repr(e), {}
        mon.bad(f"an exception escaped run(): {e!r}")
    mon.end(summ)
    return dict(variant=variant, seed=seed, faults=faults, result=summ.get("result"),
                fault=(summ.get("fault") or {}).get("code"), layers_done=summ.get("layers_done"),
                holds=len(summ.get("holds") or []), t_end=round(clock.now(), 1), crash=crash,
                violations=mon.violations, stats=dict(mon.stats), max_react=dict(mon.max_react),
                argon_lid_open_s=round(mon.argon_lid_open_s, 1))


def campaign(trials: int, seed: int = 1, variants=None, out=None) -> dict:
    variants = list(variants or VARIANTS)
    tmp = pathlib.Path(out or tempfile.mkdtemp(prefix="ft-campaign-"))
    tmp.mkdir(parents=True, exist_ok=True)
    visits = {v: baseline(v, tmp / "baseline") for v in variants}
    rows = []
    for i in range(trials):
        v = variants[i % len(variants)]
        rows.append(trial(v, seed * 100_003 + i, visits[v], tmp / "trials"))
    return dict(trials=rows, summary=summarize(rows))


def summarize(rows) -> dict:
    by = collections.defaultdict(lambda: collections.Counter())
    react = collections.defaultdict(float)
    argon = collections.defaultdict(float)
    kinds = collections.Counter()
    states = collections.Counter()
    for r in rows:
        c = by[r["variant"]]
        c["trials"] += 1
        c[f"result {r['result']}" + (f" {r['fault']}" if r["fault"] else "")] += 1
        c["violations"] += len(r["violations"])
        c["holds"] += r["holds"]
        for k, v in r["max_react"].items():
            react[k] = max(react[k], v)
        argon[r["variant"]] = max(argon[r["variant"]], r["argon_lid_open_s"])
        for kind, _, _, s in r["faults"]:
            kinds[kind] += 1
            states[s] += 1
    return dict(by_variant={k: dict(v) for k, v in by.items()}, violations=sum(len(r["violations"]) for r in rows),
                worst_reaction_s={k: round(v, 2) for k, v in react.items()},
                longest_argon_with_lid_open_s=dict(argon), faults_by_kind=dict(kinds),
                faults_by_state=dict(states))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--trials", type=int, default=100)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out", default=None, help="a JSON file for the trials and the summary")
    a = p.parse_args(argv)
    t0 = time.time()
    res = campaign(a.trials, a.seed)
    res["summary"]["wall_s"] = round(time.time() - t0, 1)
    print(json.dumps(res["summary"], indent=1))
    for r in res["trials"]:
        for v in r["violations"]:
            print(f"VIOLATION {r['variant']} seed {r['seed']} faults {r['faults']}: {v}")
    if a.out:
        pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.out).write_text(json.dumps(res, indent=1, default=str))
    return 1 if res["summary"]["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
