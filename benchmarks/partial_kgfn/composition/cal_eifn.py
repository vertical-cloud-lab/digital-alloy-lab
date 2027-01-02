"""EIFN and random search on the lab calendar, with the CALPHAD-features problem and the ledger.

Arms (issue 464, 2027-01-02):

- ``new``: every evaluation makes a new composition: its first atomizer run, the five downstream
  experiments and the restock runs their loads need (2,800 at 25 g a run). It is chosen whenever the
  atomizer is idle.
- ``choice``: every evaluation either makes a new composition or prints on a powder on hand (made
  or bought), whichever adds the larger expected improvement per dollar at the ledger's prices. A
  new composition can be chosen when the atomizer is idle, a powder on hand when the machine of its
  first booking is (the printer, or the atomizer for a restock).
- ``random``: as ``new``, at points drawn uniformly in the 13-input box (``torch.rand`` seeded
  ``RANDOM_BASE + seed``); the nodes are fitted only at the checkpoints, to score it.

**Pending evaluations.** An evaluation is pending until its last result is back. Its experiments'
results are used as they come back: each node gets its row once the node and its parents are
observed, and the nodes with new rows are refitted before the next choice. The expected improvement
takes the pending evaluations as BoTorch's pending points (``cal_common.PendingLogEI``): each is
sampled jointly with the candidate, with its powder's measured D50 and density if they are back. A
choice between a new composition and a powder on hand compares what each candidate adds to the
pending points, per dollar (``PendingLogEI.marginal``). With nothing pending, both are the
one-at-a-time expected improvement.

The budget counts dollars spent after the starting set, and an evaluation is chosen only if the
ledger's price for it, restocks included, fits in what is left.
"""

from __future__ import annotations

import math
import time

import numpy as np
import torch
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction
from botorch.optim import optimize_acqf
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn.composition import calphad_powders as CP
from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition.cal_common import (
    EXPERIMENTS,
    FLAG,
    KNOWN,
    NODES_OF,
    NodeData,
    PendingLogEI,
    Recorder,
    as16,
    book_experiment,
    can_start_now,
    first_machine,
    incumbent,
    log_cost,
    plugin_objective,
)

RANDOM_BASE = 464_100
SETTINGS = {
    "warmup": 128, "samples": 64, "thinning": 8,  # NUTS: 8 draws per node
    "n_mc": 64,  # Sobol normals of the expected improvement
    "restarts": 4, "raw": 128, "local": 64, "maxiter": 100, "sigma": 0.025,  # the new-composition search
    "reuse_sobol": 32, "reuse_top": 4,  # the search over powders on hand
    "rec_starts": 3,
}


class Powder:
    """A powder on hand: its composition, atomization (None if bought) and measured D50 and
    density."""

    def __init__(self, key, composition, atomization, measured=None, bought=False):
        self.key, self.composition, self.atomization = key, np.asarray(composition), atomization
        self.measured, self.bought = measured, bought

    def weights(self):
        return np.clip(self.composition * (1 + 3 * L.COMP_EPS) - L.COMP_EPS, 0.0, 1.0)


class Evaluation:
    """One full evaluation: its inputs (with the atomization the method knows: a placeholder for a
    bought powder), the true inputs, the noisy observations and which experiments are back."""

    def __init__(self, idx, x13, x13_true, y, powder, new):
        self.idx, self.x13, self.x13_true, self.y, self.powder, self.new = idx, x13, x13_true, y, powder, new
        self.back = set()
        self.rows_added = set()

    def complete(self):
        return len(self.back) == (6 if self.new else 5)


class CalendarEIFN:
    """EIFN (``new``, ``choice``) or random search on the calendar. ``simulate`` calls
    ``receive``, ``choose`` and ``checkpoint``."""

    def __init__(self, prob, arm, seed, budget, f_star, settings=None, plan="baseline", grams_per_run=CP.GRAMS_PER_RUN,
                 one_at_a_time=False):
        self.prob, self.arm, self.seed, self.budget = prob, arm, seed, budget
        self.s = dict(SETTINGS, **(settings or {}))
        self.one_at_a_time = one_at_a_time
        start, led = CP.start(plan, seed, grams_per_run)
        led.spent = 0.0  # the starting set is sunk, the same for every method
        self.led = led
        self.data = NodeData(prob, self.s, seed)
        self.powders: dict[str, Powder] = {}
        self.evals: list[Evaluation] = []
        self.rec = Recorder(prob, f_star, self.s["rec_starts"])
        self.gen = torch.Generator().manual_seed(RANDOM_BASE + seed)
        self.log = []
        self.n_new = 0
        self.acq_seconds = 0.0
        for p in start:  # the starting set's full evaluations, all back at time 0
            bought = p.atomization is None
            a_true = np.array(CP.vendor_atomization(prob.accuracy, tuple(p.composition))) if bought else p.atomization
            x_true = torch.tensor(np.concatenate([p.weights, a_true, p.process]))
            x_known = torch.tensor(np.concatenate([p.weights, [0.5, 0.5] if bought else a_true, p.process]))
            y = prob.evaluate(x_true.unsqueeze(0))[0]
            self.powders[p.key] = Powder(p.key, p.composition, None if bought else a_true, (float(y[0]), float(y[1])), bought)
            ev = Evaluation(len(self.evals), x_known, x_true, y, p.key, new=not bought)
            ev.back = {"powder", *EXPERIMENTS} if not bought else set(EXPERIMENTS)
            self.evals.append(ev)
            self._add_rows(ev)

    # -- data -----------------------------------------------------------------------------------
    def _add_rows(self, ev):
        """Rows for every node of ``ev`` whose experiment and parents' experiments are back. A
        bought powder's D50 and density train nothing (no atomization inputs)."""
        p = self.powders[ev.powder]
        y = ev.y.clone()
        if not ev.new:  # a reuse or a bought powder: downstream nodes see the powder's measured values
            y[0], y[1] = p.measured
        Z = L.augment(ev.x13.unsqueeze(0))[0]
        obs_nodes = {k for g in ev.back for k in NODES_OF[g]}
        if not ev.new:
            obs_nodes |= {0, 1}  # a reuse or a bought powder: measured when it was made or bought
        for k in range(self.prob.n_nodes):
            if k in ev.rows_added or k not in obs_nodes:
                continue
            if k in (0, 1) and not ev.new:
                continue
            if not all(j in obs_nodes for j in self.prob.parent_nodes[k]):
                continue
            self.data.add(k, self.prob.node_input(k, Z, y), y[k])
            ev.rows_added.add(k)

    def receive(self, bookings):
        for b in bookings:
            if b.tag is None:
                continue
            idx, group = b.tag
            ev = self.evals[idx]
            ev.back.add(group)
            if group == "powder":
                self.powders[ev.powder].measured = (float(ev.y[0]), float(ev.y[1]))
            self._add_rows(ev)

    # -- helpers --------------------------------------------------------------------------------
    def _x16(self, ev):
        p = self.powders[ev.powder]
        known = p.measured if (p.measured is not None and ("powder" in ev.back or not ev.new)) else None
        return as16(ev.x13, known)[0]

    def pending16(self):
        rows = [self._x16(ev) for ev in self.evals if not ev.complete()]
        return torch.stack(rows) if rows else None

    def completed16(self):
        return torch.stack([self._x16(ev) for ev in self.evals if ev.complete()])

    def made13(self):
        """Evaluated points on powders the lab made (candidates for the recommendation)."""
        rows = [ev.x13 for ev in self.evals if not self.powders[ev.powder].bought]
        return torch.stack(rows) if rows else torch.zeros(0, 13)

    def checkpoint(self, t):
        self.data.refit()
        kinds = [e["kind"] for e in self.log]
        self.rec.record(t, self.data.models, self.made13(), self.led.spent,
                        {"n_evals": len(self.log), "n_new": kinds.count("new"), "n_reuse": kinds.count("reuse"),
                         "pending": sum(not ev.complete() for ev in self.evals), "fit_seconds": self.data.fit_seconds,
                         "acq_seconds": self.acq_seconds, "n_fits": self.data.n_fits})

    # -- the searches ---------------------------------------------------------------------------
    def _acq(self, seed):
        best_f = incumbent(self.data.models, self.prob, self.completed16())
        return PendingLogEI(self.data.models, self.prob, best_f, n_mc=self.s["n_mc"], seed=seed,
                            X_pending=self.pending16()), best_f

    def search_new(self, acq, seed):
        """The best new composition: raw Sobol points and perturbations of the best completed
        points, then L-BFGS-B from the best few, over the 13 inputs (the measured columns held at
        'not measured' by BoTorch's ``FixedFeatureAcquisitionFunction``)."""
        s = self.s
        fixed = FixedFeatureAcquisitionFunction(acq, d=16, columns=[13, 14, 15], values=[0.0, 0.0, 0.0])
        bounds = self.prob.bounds
        raw = draw_sobol_samples(bounds=bounds, n=s["raw"], q=1, seed=seed).squeeze(-2)
        done = self.completed16()
        with torch.no_grad():
            score = plugin_objective(self.data.models, self.prob, done[:, :13], (done[:, KNOWN], done[:, FLAG]))
        top = done[score.topk(min(5, done.shape[0])).indices, :13]
        g = torch.Generator().manual_seed(seed)
        loc = (top[torch.arange(s["local"]) % top.shape[0]] + s["sigma"] * torch.randn(s["local"], 13, generator=g)).clamp(0, 1)
        cand = torch.cat([raw, loc])
        with torch.no_grad():
            v = torch.cat([fixed(cand[i:i + 64].unsqueeze(1)) for i in range(0, cand.shape[0], 64)])
        x0 = cand[v.topk(s["restarts"]).indices].unsqueeze(1)
        x, val = optimize_acqf(fixed, bounds=bounds, q=1, num_restarts=s["restarts"], raw_samples=None,
                               batch_initial_conditions=x0, options={"maxiter": s["maxiter"]})
        x = x.detach().reshape(-1)
        if float(val) < float(v.max()):  # L-BFGS-B ended below the best raw point
            x = cand[v.argmax()]
        x16 = as16(x)
        return x, float(acq(x16.unsqueeze(0))), float(acq.marginal(x16.unsqueeze(0)))

    def search_powders(self, acq, keys, seed):
        """The best evaluation on each powder of ``keys`` (on hand, measured): raw process points,
        then L-BFGS-B over the process from each powder's best and the ``reuse_top`` best others,
        with the powder held fixed. Returns {key: (x13, log EI, marginal log EI)}."""
        s = self.s
        n_p = len(keys)
        pb = self.prob.bounds[:, 5:13]
        U = draw_sobol_samples(bounds=pb, n=n_p * s["reuse_sobol"], q=1, seed=seed).squeeze(-2).reshape(n_p, s["reuse_sobol"], 8)
        fixed_vals = []
        for key in keys:
            p = self.powders[key]
            a = p.atomization if p.atomization is not None else np.array([0.5, 0.5])
            fixed_vals.append(torch.tensor(np.concatenate([p.weights(), a, p.measured, [1.0]])))
        FV = torch.stack(fixed_vals)  # n_p x 8: weights, atomization, D50, density, flag
        cols = [0, 1, 2, 3, 4, 13, 14, 15]
        full = torch.zeros(n_p, s["reuse_sobol"], 16)
        full[..., cols] = FV.unsqueeze(1).expand(-1, s["reuse_sobol"], -1)
        full[..., 5:13] = U
        with torch.no_grad():
            v = torch.cat([acq(full[i].unsqueeze(1)) for i in range(n_p)]).reshape(n_p, -1)
        starts = [(j, int(v[j].argmax())) for j in range(n_p)]
        for idx in v.reshape(-1).argsort(descending=True).tolist():
            if len(starts) >= n_p + s["reuse_top"]:
                break
            if divmod(idx, v.shape[1]) not in starts:
                starts.append(divmod(idx, v.shape[1]))
        pw = torch.tensor([j for j, _ in starts])
        x0 = torch.stack([U[j, i] for j, i in starts]).unsqueeze(1)
        fixed = FixedFeatureAcquisitionFunction(acq, d=16, columns=cols, values=FV[pw].unsqueeze(1))
        xp, vals = optimize_acqf(fixed, bounds=pb, q=1, num_restarts=len(starts), raw_samples=None,
                                 batch_initial_conditions=x0, return_best_only=False,
                                 options={"maxiter": s["maxiter"], "batch_limit": len(starts)})
        xp, vals = xp.detach().reshape(len(starts), -1), vals.detach().reshape(-1)
        out = {}
        for i, (j, r) in enumerate(starts):
            proc, val = (xp[i], float(vals[i])) if float(vals[i]) >= float(v[j, r]) else (U[j, r], float(v[j, r]))
            if keys[j] not in out or val > out[keys[j]][1]:
                out[keys[j]] = (proc, val)
        res = {}
        for j, key in enumerate(keys):
            proc, _ = out[key]
            x16 = torch.zeros(16)
            x16[cols] = FV[j]
            x16[5:13] = proc
            res[key] = (x16[:13].clone(), float(acq(x16.reshape(1, 1, -1))), float(acq.marginal(x16.reshape(1, 1, -1))))
        return res

    # -- one choice -----------------------------------------------------------------------------
    def choose(self, cal):
        if self.one_at_a_time and any(not ev.complete() for ev in self.evals):
            return False
        idle, left = cal.idle_machines(), self.budget - self.led.spent
        can_new = (self.arm in ("new", "choice", "random") and "atomizer" in idle
                   and can_start_now(cal, "atomizer", "first_run") and self.led.new_lot_price() <= left + 1e-9)
        reuse_keys = []
        if self.arm == "choice":
            for key, p in self.powders.items():
                if p.measured is None:
                    continue  # its first run or measurements are not back yet
                m = first_machine(self.led, key, "energy", p.bought)
                what = "energy" if m == "printer" else "restock_run"
                if (m is None or m in idle) and can_start_now(cal, m, what) and self.led.full_pass_price(key) <= left + 1e-9:
                    reuse_keys.append(key)
        if not can_new and not reuse_keys:
            return False
        if self.arm != "random":
            self.data.refit()  # timed separately, in NodeData.fit_seconds
        t0 = time.perf_counter()
        b = len(self.log) + 1
        seed = 1000 * self.seed + b
        info = {"t": cal.t, "b": b, "pending": sum(not ev.complete() for ev in self.evals)}
        if self.arm == "random":
            x = torch.rand(13, generator=self.gen, dtype=torch.double)
            kind, key = "new", None
        else:
            acq, info["best_f"] = self._acq(seed)
            options = []
            if can_new:
                x, lei, marg = self.search_new(acq, seed)
                info.update(log_ei_new=lei, marginal_new=marg)
                options.append((marg - log_cost(self.led.new_lot_price()), "new", None, x))
            if reuse_keys:
                res = self.search_powders(acq, reuse_keys, 500_000 + seed)
                for key, (x13, lei, marg) in res.items():
                    options.append((marg - log_cost(self.led.full_pass_price(key)), "reuse", key, x13))
                info["best_reuse"] = max(o[0] for o in options if o[1] == "reuse")
            _, kind, key, x = max(options, key=lambda o: o[0])
        self.acq_seconds += time.perf_counter() - t0
        info["acq_seconds"] = time.perf_counter() - t0
        self._book(cal, kind, key, x, info)
        return True

    def _book(self, cal, kind, key, x, info):
        idx = len(self.evals)
        price0 = self.led.spent
        if kind == "new":
            self.n_new += 1
            key = f"new{self.n_new}"
            c = L.composition(x[:3])
            self.powders[key] = Powder(key, c.numpy(), x[3:5].numpy(), None, False)
            x_true = x
            self.led.make(key)
            cal.book("first_run", key, tag=(idx, "powder"))
        else:
            p = self.powders[key]
            x_true = x.clone()
            if p.bought:
                x_true[3:5] = torch.tensor(CP.vendor_atomization(self.prob.accuracy, tuple(p.composition)))
        y = self.prob.evaluate(x_true.unsqueeze(0))[0]
        ev = Evaluation(idx, x.clone(), x_true, y, key, new=(kind == "new"))
        self.evals.append(ev)
        for g in EXPERIMENTS:
            book_experiment(cal, self.led, key, g, tag=(idx, g), bought=self.powders[key].bought)
        info.update(kind=kind, powder=key, x=x.tolist(), price=self.led.spent - price0, spent=self.led.spent)
        self.log.append(info)

    def result(self):
        return {"arm": self.arm, "seed": self.seed, "checkpoints": self.rec.rows, "steps": self.log,
                "spent": self.led.spent, "ledger": [list(e) for e in self.led.log], "n_fits": self.data.n_fits,
                "fit_seconds": self.data.fit_seconds, "acq_seconds": self.acq_seconds}
