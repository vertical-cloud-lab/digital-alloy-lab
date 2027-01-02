"""pKGFN (a) on the lab calendar, with the CALPHAD-features problem and the ledger.

``pkgfn_lpbf.py`` without its CALPHAD step: CALPHAD's features are inputs known for every
composition, so the first group is the powder. Each step runs the one experiment with the largest
knowledge gradient per dollar, among the experiments whose first booking can start on an idle
machine now:

========  ===========================  ======================  ==================  =========
group     experiment                   new inputs              nodes observed      machine
========  ===========================  ======================  ==================  =========
powder    atomize a composition;       composition (3),        0 D50,              atomizer
          PSD, flow, density           atomization (2)         1 density
energy    single tracks                power, speed, spot      2 width, 3 depth    printer
scan      multi-track pads             hatch, rotation,        4 layer quality     printer
                                       contour
thermal   thermal monitoring           preheat, dwell          5 residual stress   printer
density   density cube                 none                    6 part density      printer
mech      tensile test                 none                    7 yield strength    printer
========  ===========================  ======================  ==================  =========

A step's price is its experiment's plus the restock runs (or container) the ledger says its powder
needs for the load; a restock run is booked on the atomizer before the experiment, so a step that
needs one can start only when the atomizer is idle.

**Lineages.** As in ``pkgfn_lpbf.Lineages``: every result is a record whose parent is the record
that made its material, and a candidate is a parent record (whose results are back) plus the
group's new inputs. A bought powder is a powder record with measured D50 and density and no
atomization inputs: it trains nodes 2-7, not 0-1.

**Pending steps (Kriging believer).** A step that is running is data the model will soon have but
doesn't know yet. Before scoring candidates, pKGFN conditions each running step's nodes on the
model's own prediction at that step's inputs (the posterior mean of each configuration, with
observation noise): the predictions don't move, but the uncertainty the running step will resolve
is removed. A candidate that would only repeat a running experiment then has little uncertainty
left to resolve, and little knowledge gradient. With nothing running, the models are unchanged and
the step is the one-at-a-time step. (Sampling the running steps' outcomes instead, and averaging
the knowledge gradient over them, is the exact version; it costs one knowledge gradient per sample.)
"""

from __future__ import annotations

import math
import time
from types import SimpleNamespace

import numpy as np
import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.optim.initializers import sample_points_around_best
from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples

from benchmarks.partial_kgfn.composition import calphad_powders as CP
from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition.cal_common import (
    INPUTS_OF,
    NODES_OF,
    NodeData,
    Recorder,
    book_experiment,
    can_start_now,
    first_machine,
    plugin_objective,
)
from benchmarks.partial_kgfn.lpbf_problem import PENALTY, _noise, violation
from benchmarks.partial_kgfn.pkgfn_lpbf import _perturb, descendants, mixture_fantasy_condition

GROUPS = ["powder", "energy", "scan", "thermal", "density", "mech"]
END = {"powder": 5, "energy": 8, "scan": 11, "thermal": 13, "density": 13, "mech": 13}
SETTINGS = {
    "warmup": 128, "samples": 64, "thinning": 8,
    "fantasies": 8, "window_draws": 16, "grid": 128, "inner_local": 128, "sigma": 0.025, "n_cand": 16,
    "chunk": 2, "rec_starts": 3,
}


class Record(SimpleNamespace):
    """One result: group, parent record, inputs known to the method (``prefix``) and true inputs
    (``prefix_true``: a bought powder's vendor atomization), observations, powder key."""


class Lineages:
    def __init__(self):
        self.recs: list[Record] = []

    def add(self, **kw):
        r = Record(idx=len(self.recs), children=[], **kw)
        self.recs.append(r)
        if r.parent >= 0:
            self.recs[r.parent].children.append(r.idx)
        return r

    def of_group(self, g):
        return [r for r in self.recs if r.group == g]

    def lineage_obs(self, i):
        out = {}
        while i >= 0:
            out.update(self.recs[i].obs)
            i = self.recs[i].parent
        return out

    def completion(self, i, x_rec):
        r = self.recs[i]
        return torch.cat([r.prefix, x_rec[END[r.group]:]])


def pad13(prefix):
    return torch.cat([prefix, torch.zeros(13 - prefix.shape[0], dtype=torch.double)])


class CalendarPKGFN:
    def __init__(self, prob, seed, budget, f_star, settings=None, plan="baseline", grams_per_run=CP.GRAMS_PER_RUN,
                 one_at_a_time=False, pending="believer"):
        self.prob, self.seed, self.budget = prob, seed, budget
        self.s = dict(SETTINGS, **(settings or {}))
        self.one_at_a_time, self.pending_mode = one_at_a_time, pending
        start, led = CP.start(plan, seed, grams_per_run)
        led.spent = 0.0
        self.led = led
        self.data = NodeData(prob, self.s, seed)
        self.lin = Lineages()
        self.rec = Recorder(prob, f_star, self.s["rec_starts"])
        self.bought = set()
        self.steps, self.running = [], {}
        self.n_lots = 0
        self.acq_seconds = 0.0
        self.spend = {g: 0.0 for g in GROUPS}
        for p in start:
            bought = p.atomization is None
            a_true = np.array(CP.vendor_atomization(prob.accuracy, tuple(p.composition))) if bought else p.atomization
            x_true = torch.tensor(np.concatenate([p.weights, a_true, p.process]))
            x_known = torch.tensor(np.concatenate([p.weights, [0.5, 0.5] if bought else a_true, p.process]))
            Y = prob.evaluate(x_true.unsqueeze(0))[0]
            Yt = prob.evaluate_true(x_true.unsqueeze(0))[0]
            if bought:
                self.bought.add(p.key)
            parent = -1
            for g in GROUPS:
                e = END[g]
                nodes = NODES_OF[g]
                rec = self.lin.add(group=g, parent=parent, prefix=x_known[:e].clone(), prefix_true=x_true[:e].clone(),
                                   obs={k: float(Y[k]) for k in nodes}, true={k: float(Yt[k]) for k in nodes},
                                   powder=p.key, t=0.0)
                if not (g == "powder" and bought):
                    for k in nodes:
                        self.data.add(k, self.node_input(k, rec.parent, x_known[:e]), Y[k])
                parent = rec.idx

    # -- inputs and observations ------------------------------------------------------------------
    def node_input(self, k, parent, prefix):
        """GP input of node ``k`` for a record with these inputs and parent."""
        Z = L.augment(pad13(prefix).unsqueeze(0))[0]
        par = self.lin.lineage_obs(parent) if parent >= 0 else {}
        return torch.cat([Z[self.prob.active_input_indices[k]],
                          torch.tensor([par[j] for j in self.prob.parent_nodes[k]], dtype=torch.double)])

    def observe(self, g, parent, prefix_true):
        """True values and noisy observations of group ``g``'s nodes (true chain: every node
        upstream at its true value), the noise a fixed function of the true inputs and group."""
        with torch.no_grad():
            yt = self.prob.evaluate_true(pad13(prefix_true).unsqueeze(0))[0]
        nodes = NODES_OF[g]
        eps = _noise(prefix_true.unsqueeze(0), len(nodes), self.prob.noise_salt + b"-pkgfn-" + g.encode())[0]
        return ({k: float(yt[k] + self.prob.noise_sd[k] * eps[i]) for i, k in enumerate(nodes)},
                {k: float(yt[k]) for k in nodes})

    def receive(self, bookings):
        for b in bookings:
            if b.tag is None:
                continue
            st = self.running.pop(b.tag)
            rec = self.lin.add(group=st["group"], parent=st["parent"], prefix=st["prefix"], prefix_true=st["prefix_true"],
                               obs=st["obs"], true=st["true"], powder=st["powder"], t=b.done)
            for k in NODES_OF[st["group"]]:
                self.data.add(k, st["inputs"][k], st["obs"][k])

    # -- models with the running steps believed ---------------------------------------------------
    def believed_models(self):
        models = list(self.data.models)
        if self.pending_mode != "believer" or not self.running:
            return models
        by_node = {}
        for st in self.running.values():
            for k in NODES_OF[st["group"]]:
                by_node.setdefault(k, []).append(st["inputs"][k])
        for k, xs in by_node.items():
            X = torch.stack(xs)  # m x d
            m = models[k]
            C = m.batch_shape[0]
            with torch.no_grad():
                mean = BatchedMultiOutputGPyTorchModel.posterior(m, X.unsqueeze(0)).mean  # C x m x 1
            models[k] = m.condition_on_observations(X=X.unsqueeze(0).expand(C, -1, -1), Y=mean)
        return models

    # -- the knowledge gradient -------------------------------------------------------------------
    def propagate(self, models, X, batch_ndim, known=None):
        """``pkgfn_lpbf.propagate_mean_var`` on this network: plug-in means of every node at the
        points ``X`` (``G x 13``) and the variance of the window's nodes."""
        prob = self.prob
        Z = L.augment(X)
        known = known or {}
        outs, var = [], {}
        for k, model in enumerate(models):
            if k in known:
                mk, v = known[k]
                pad = (1,) * (batch_ndim + 1 - mk.dim())
                outs.append(mk.reshape(pad + mk.shape))
                if k in (L.WIDTH, L.DEPTH):
                    var[k] = v.reshape(pad + v.shape)
                continue
            act = prob.active_input_indices[k]
            x = Z[..., act].reshape((1,) * batch_ndim + (X.shape[-2], len(act)))
            if prob.parent_nodes[k]:
                par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in prob.parent_nodes[k]]), dim=-1)
                x = torch.cat([x.expand(par.shape[:-1] + (len(act),)), par], dim=-1) if act else par
            x1 = x.movedim(-2, 0).unsqueeze(-2)
            post = BatchedMultiOutputGPyTorchModel.posterior(model, x1)
            outs.append(post.mean[..., 0, 0].movedim(0, -1))
            if k in (L.WIDTH, L.DEPTH):
                var[k] = post.variance[..., 0, 0].movedim(0, -1)
        return torch.stack(torch.broadcast_tensors(*outs), dim=-1), var

    def expected_objective(self, m, var, X, xi):
        """Yield strength minus the window violation in expectation over width and depth
        (``pkgfn_lpbf.expected_objective``)."""
        sw = var[L.WIDTH].clamp_min(0).sqrt().unsqueeze(-1)
        sd = var[L.DEPTH].clamp_min(0).sqrt().unsqueeze(-1)
        w = m[..., L.WIDTH].unsqueeze(-1) + sw * xi[:, 0]
        d = m[..., L.DEPTH].unsqueeze(-1) + sd * xi[:, 1]
        h = X[..., L.HATCH].unsqueeze(-1).expand(w.shape)
        return m[..., L.YS] - PENALTY * violation(w, d, h).mean(dim=-1)

    def group_kg(self, models, nodes, inputs, X_inner, z, cf, xi):
        """``pkgfn_lpbf.lpbf_group_kg``: the fantasy-averaged inner maximum minus the current one."""
        with torch.no_grad():
            m0, v0 = self.propagate(models, X_inner, batch_ndim=1)
            base = self.expected_objective(m0, v0, X_inner, xi).mean(dim=-2).max(dim=-1).values
            changed = descendants(self.prob.parent_nodes, nodes)
            known = {k: (m0[..., k], v0.get(k)) for k in range(self.prob.n_nodes) if k not in changed}
            vals = []
            n = inputs[nodes[0]].shape[0]
            for i in range(0, n, self.s["chunk"]):
                mods = list(models)
                for k in nodes:
                    mods[k] = mixture_fantasy_condition(models[k], inputs[k][i:i + self.s["chunk"]].unsqueeze(-2), z[k], cf)
                m, v = self.propagate(mods, X_inner, batch_ndim=3, known=known)
                vals.append(self.expected_objective(m, v, X_inner, xi).mean(dim=-2).max(dim=-1).values.mean(dim=-1))
            return torch.cat(vals) - base

    # -- candidates -------------------------------------------------------------------------------
    def inner_set(self, models, x_rec, seed):
        X_base = self.completions(x_rec)
        sob = draw_sobol_samples(bounds=self.prob.bounds, n=self.s["grid"], q=1, seed=seed).squeeze(-2)
        parts = [sob, x_rec.unsqueeze(0)]
        if self.s["inner_local"] > 0 and X_base.shape[0]:
            def posterior(X):
                return SimpleNamespace(mean=plugin_objective(models, self.prob, X).unsqueeze(-1))

            acq = SimpleNamespace(X_baseline=X_base, model=SimpleNamespace(posterior=posterior))
            with torch.random.fork_rng(), torch.no_grad():
                torch.manual_seed(seed)
                loc = sample_points_around_best(acq, n_discrete_points=self.s["inner_local"], sigma=self.s["sigma"],
                                                bounds=self.prob.bounds)
            if loc is not None:
                parts.insert(1, loc)
        return torch.cat(parts)

    def completions(self, x_rec):
        """Completions of the records of powders the lab made (a bought powder's atomization is
        unknown)."""
        rows = [self.lin.completion(r.idx, x_rec) for r in self.lin.recs if r.powder not in self.bought]
        return torch.stack(rows)

    def scores(self, models, x_rec):
        """Each record's plug-in objective, completed with the recommendation's later inputs and
        with its powder's measured D50 and density."""
        X = torch.stack([self.lin.completion(r.idx, x_rec) for r in self.lin.recs])
        obs = [self.lin.lineage_obs(r.idx) for r in self.lin.recs]
        vals = torch.tensor([[o[0], o[1]] for o in obs], dtype=torch.double)
        with torch.no_grad():
            return plugin_objective(models, self.prob, X, (vals, torch.ones(X.shape[0])))

    def _taken(self, g, prefix):
        same = lambda a: a.shape == prefix.shape and torch.equal(a, prefix)  # noqa: E731
        return any(r.group == g and same(r.prefix) for r in self.lin.recs) or any(
            st["group"] == g and same(st["prefix"]) for st in self.running.values())

    def usable(self, cal, g, r):
        """Whether a step of group ``g`` on record ``r``'s powder can start now, and is affordable."""
        key = self.lin.recs[r].powder
        bought = key in self.bought
        m = first_machine(self.led, key, g, bought)
        what = g if m == "printer" else "restock_run"
        if m is not None and (not cal.idle(m) or not can_start_now(cal, m, what)):
            return False
        return self.price(g, key) <= self.budget - self.led.spent + 1e-9

    def price(self, g, key=None):
        if g == "powder":
            return self.led.prices["first_run"]
        return self.led.price(key, g)

    def candidates(self, cal, g, x_rec, score, gen, seed):
        """Up to ``n_cand`` candidates (parent record, new inputs) of group ``g`` that can start now:
        half global and half local, as ``pkgfn_lpbf.group_candidates``."""
        n_cand, sd = self.s["n_cand"], self.s["sigma"]
        ins = INPUTS_OF[g]
        if g == "powder":
            if not (cal.idle("atomizer") and can_start_now(cal, "atomizer", "first_run")):
                return []
            if self.price("powder") > self.budget - self.led.spent + 1e-9:
                return []
            lo, hi = self.prob.bounds[0, ins], self.prob.bounds[1, ins]
            n_glob = n_cand // 2
            sob = draw_sobol_samples(bounds=self.prob.bounds[:, ins], n=n_glob, q=1, seed=seed).squeeze(-2)
            cents = [x_rec[ins]]
            for i in score.argsort(descending=True).tolist():
                r = self.lin.recs[i]
                if r.powder in self.bought:
                    continue
                c = self.lin.completion(i, x_rec)[ins]
                if all(not torch.equal(c, cc) for cc in cents):
                    cents.append(c)
                if len(cents) >= 4:
                    break
            loc = torch.cat([x_rec[ins].unsqueeze(0), _perturb(torch.stack(cents), n_cand - n_glob - 1, sd, lo, hi, gen)])
            cand = [(-1, u) for u in torch.cat([sob, loc])]
        else:
            prev = GROUPS[GROUPS.index(g) - 1]
            parents = [r.idx for r in self.lin.of_group(prev) if self.usable(cal, g, r.idx)]
            if not ins:
                parents = [i for i in parents if not any(self.lin.recs[c].group == g for c in self.lin.recs[i].children)
                           and not any(st["parent"] == i and st["group"] == g for st in self.running.values())]
                parents.sort(key=lambda i: -float(score[i]))
                return [(i, torch.zeros(0, dtype=torch.double)) for i in parents[:n_cand]]
            if not parents:
                return []
            lo, hi = self.prob.bounds[0, ins], self.prob.bounds[1, ins]
            n_glob = n_cand // 2
            sob = draw_sobol_samples(bounds=self.prob.bounds[:, ins], n=n_glob, q=1, seed=seed).squeeze(-2)
            top = sorted(parents, key=lambda i: -float(score[i]))[:4]
            cand = [(parents[int(torch.randint(len(parents), (1,), generator=gen))], sob[i]) for i in range(n_glob)]
            pert = _perturb(x_rec[ins].unsqueeze(0), n_cand - n_glob, sd, lo, hi, gen)
            for i in range(n_cand - n_glob):
                cand.append((top[i % len(top)], x_rec[ins].clone() if i < len(top) else pert[i]))
        out = []
        for r, u in cand:
            prefix = u.clone() if r < 0 else torch.cat([self.lin.recs[r].prefix, u])
            if not self._taken(g, prefix):
                out.append((r, u))
        return out

    # -- one step ---------------------------------------------------------------------------------
    def choose(self, cal):
        if self.one_at_a_time and self.running:
            return False
        if self.budget - self.led.spent < min(self.led.prices[g] for g in ("energy", "scan", "thermal")) - 1e-9:
            return False
        self.data.refit()  # timed separately, in NodeData.fit_seconds
        t0 = time.perf_counter()
        models = self.believed_models()
        b = len(self.steps) + 1
        seed = 1000 * self.seed + b
        x_rec = self.rec.x_last if self.rec.x_last is not None else self._initial_rec()
        score = self.scores(models, x_rec)
        gen = torch.Generator().manual_seed(seed)
        F, C = self.s["fantasies"], models[0].batch_shape[0]
        zz = draw_sobol_normal_samples(d=self.prob.n_nodes, n=F, dtype=torch.double, seed=seed + 31)
        z = {k: zz[:, k:k + 1] for k in range(self.prob.n_nodes)}
        cf = torch.arange(F) % C
        xi = draw_sobol_normal_samples(d=2, n=self.s["window_draws"], dtype=torch.double, seed=seed + 41)
        X_inner = self.inner_set(models, x_rec, seed + 17)
        best, by_group = None, {}
        for gi, g in enumerate(GROUPS):
            cands = self.candidates(cal, g, x_rec, score, gen, seed + 1 + gi)
            if not cands:
                by_group[g] = {"n": 0}
                continue
            nodes = NODES_OF[g]
            inputs = {k: torch.stack([self.node_input(k, r, u if r < 0 else torch.cat([self.lin.recs[r].prefix, u]))
                                      for r, u in cands]) for k in nodes}
            prices = torch.tensor([self.price(g, None if r < 0 else self.lin.recs[r].powder) for r, _ in cands])
            kg = self.group_kg(models, nodes, inputs, X_inner, z, cf, xi)
            v = kg / prices
            j = int(v.argmax())
            by_group[g] = {"n": len(cands), "kg_per_cost": float(v[j]), "kg": float(kg[j]), "price": float(prices[j])}
            if best is None or float(v[j]) > best["value"]:
                best = {"value": float(v[j]), "group": g, "parent": cands[j][0], "own": cands[j][1],
                        "inputs": {k: inputs[k][j] for k in nodes}}
        if best is None:
            return False
        self.acq_seconds += time.perf_counter() - t0
        self._book(cal, best, b, by_group, time.perf_counter() - t0)
        return True

    def _initial_rec(self):
        self.data.refit()
        X = self.completions(torch.full((13,), 0.5, dtype=torch.double))
        return X[plugin_objective(self.data.models, self.prob, X).argmax()]

    def _book(self, cal, best, b, by_group, acq_s):
        g, r, u = best["group"], best["parent"], best["own"]
        spent0 = self.led.spent
        if g == "powder":
            self.n_lots += 1
            key = f"lot{self.n_lots}"
            prefix = prefix_true = u.clone()
            self.led.make(key)
            tag = ("step", b)
            cal.book("first_run", key, tag=tag)
        else:
            rec = self.lin.recs[r]
            key = rec.powder
            prefix, prefix_true = torch.cat([rec.prefix, u]), torch.cat([rec.prefix_true, u])
            tag = ("step", b)
            book_experiment(cal, self.led, key, g, tag=tag, bought=key in self.bought)
        obs, true = self.observe(g, r, prefix_true)
        self.running[tag] = {"group": g, "parent": r, "prefix": prefix, "prefix_true": prefix_true, "obs": obs,
                             "true": true, "powder": key, "inputs": best["inputs"]}
        price = self.led.spent - spent0
        self.spend[g] += price
        self.steps.append({"b": b, "t": cal.t, "group": g, "parent": r, "own": u.tolist(), "powder": key, "price": price,
                           "kg_per_cost": best["value"], "by_group": by_group, "acq_seconds": acq_s,
                           "running": len(self.running) - 1, "spent": self.led.spent})

    def checkpoint(self, t):
        self.data.refit()
        X_made = torch.stack([r.prefix for r in self.lin.recs if r.group == "mech" and r.powder not in self.bought])
        groups = [s["group"] for s in self.steps]
        self.rec.record(t, self.data.models, X_made, self.led.spent,
                        {"n_steps": len(self.steps), "n_by_group": {g: groups.count(g) for g in GROUPS},
                         "running": len(self.running), "fit_seconds": self.data.fit_seconds,
                         "acq_seconds": self.acq_seconds, "n_fits": self.data.n_fits, "spend": dict(self.spend)})

    def result(self):
        return {"arm": "pkgfn", "seed": self.seed, "checkpoints": self.rec.rows, "steps": self.steps,
                "spent": self.led.spent, "ledger": [list(e) for e in self.led.log], "n_fits": self.data.n_fits,
                "fit_seconds": self.data.fit_seconds, "acq_seconds": self.acq_seconds,
                "records": [{"group": r.group, "parent": r.parent, "powder": r.powder, "t": r.t,
                             "prefix": r.prefix.tolist(), "obs": {str(k): v for k, v in r.obs.items()}}
                            for r in self.lin.recs]}
