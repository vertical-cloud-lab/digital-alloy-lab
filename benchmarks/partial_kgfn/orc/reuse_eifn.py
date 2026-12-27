"""EIFN that prints on powders it already has, on the lab's LPBF network (PR 468; finding 7 of the audit).

Issue 464's EIFN baseline makes a new composition and powder at every evaluation, at the full
pass's 1051, while pKGFN prints most of its single tracks on powders it already has. The audit at
``645d0ad`` (finding 7, ``audit/reuse_eifn_rerun.py``) found that a powder buys almost nothing on
this problem, and that on a MAP model an EIFN restricted to the design powders ended 1.4x to 1.6x
lower at equal spend. This file runs the same test on the SAAS arm pKGFN is compared with: issue
464's EIFN with BoTorch's ``sample_around_best`` (``lpbf.run_eifn_noisy`` through ``step3.py run
--family eifn --sample-around-best --sab-sigma 0.025 --refine-rec``, job 16439780), from the same
seeds, C's 16-point design and initial NUTS fits (``results_followup/c_lpbf/init/``), noise,
incumbent, acquisition function (``NetworkQLogEI``, 64 MC samples), NUTS settings and seeds
(``10^5 seed + 100 b + node`` after evaluation ``b``), recommendation rules (C's rule and its
L-BFGS-B refinement, recorded at every evaluation) and total budget, 24 full passes (25,224) after
the design. Only two things change: which powder an evaluation prints on, and what it is charged.

Arms (``--arm``):

- ``reuse`` (the main arm): every evaluation prints on one of the seed's 16 design powders and
  pays 750 (the full pass without CALPHAD, atomization and the powder measurements, 1 + 300), so
  the budget buys 33 evaluations (24,750; a 34th would pass 25,224).
- ``choice``: every evaluation either prints on any powder made so far (the design's, or one this
  run made) for 750, or makes a new composition and powder for 1051, whichever has the higher
  expected improvement per dollar (log EI minus log cost). When less than 1051 is left, only reuse.
- ``new``: a new powder every time, for 1051: the stored arm itself, through this file's loop
  (the check that nothing else changed). It repeats the stored runs up to rounding: this loop
  appends rows to the nodes that got data, so a node's outputs are a contiguous copy where the
  stored loop's are a strided view of the full table, and the fit can round the two differently
  (seeds 0 and 1 matched for 3 evaluations on ORC). With the stored layout it repeats them bit for
  bit (``reuse_repro_check.py``).

**A new powder** is searched exactly as the stored arm searches: ``mcmc_batch.eifn_batch``
(``optimize_acqf`` over all 13 inputs, 128 Sobol raw samples plus 128 ``sample_around_best``
perturbations, 4 L-BFGS-B restarts, 100 iterations, ``torch.manual_seed(1000 seed + b)``).

**A powder already made** is searched over every eligible powder (the 16 design powders, plus,
in ``choice``, those the run made). The candidate is the powder plus the eight process inputs
(power, speed, spot size, hatch, rotation, contour, preheat, dwell), and its value conditions on
the powder's *measured* D50 and apparent density, as pKGFN's lineages do: it is the qLogEI of the
six nodes downstream of the powder (``PowderNetwork``), whose melt-pool GPs take those two
measurements as inputs, with the stored arm's incumbent. (The 13-input network would draw the
powder's CALPHAD and powder outputs again from their GPs, forgetting the measurements; its
training data has the measurements.) For each powder: ``REUSE_SOBOL`` Sobol process points and
``REUSE_SAB`` of BoTorch's ``sample_points_around_best`` perturbations of the best observed points
(by the network's posterior mean, sigma 0.025; their process inputs), all distinct across powders.
The best raw point of every powder, and the ``REUSE_TOP`` best raw points overall besides, start
one L-BFGS-B run of BoTorch's ``optimize_acqf`` (``gen_candidates_scipy``, 100 iterations) over the
process inputs, each start with its own powder held fixed (``FixedPowder``: ``optimize_acqf_mixed``
would run one ``optimize_acqf`` per powder, 16 to 40 times the cost of one).

**An evaluation on a powder already made** observes the six downstream nodes (melt-pool width and
depth, layer quality, residual stress, part density, yield strength) with the problem's noise (a
fixed function of the 13 inputs, as for every EIFN evaluation). The powder's CALPHAD and powder
readings are not drawn or charged again: its record keeps the readings from when the powder was
made, only the six downstream nodes get a training row, and only they are refitted (a node with
no new data keeps its fit, as in pKGFN). A new powder's evaluation adds a row to every node and
refits all ten, as the stored arm does.

**Records and resuming.** Every evaluation appends one line to ``{arm}_seed{S}.steps.jsonl``: the
evaluation, its readings, the NUTS draws and raw parameters (``state_dict``) of every refitted
node and the history entry, so the file is every checkpoint of the run. A run that stops (a time
limit, a node failure) resumes from it: the models are rebuilt exactly from the saved parameters
and the loop carries on, to the same history as a run that never stopped (tested). The
finished run is ``{arm}_seed{S}.json`` (the history in the stored arm's format, the evaluations and
the powders), which ``pkgfn_analyze.value_at`` reads at any budget (``full_cost`` 1051, so cost
counts in full passes of 1051).

Run from the repo root, one process per seed::

    OMP_NUM_THREADS=1 python -m benchmarks.partial_kgfn.orc.reuse_eifn --arm reuse --seed 0 \
        --out benchmarks/partial_kgfn/orc/results_reuse
"""

from __future__ import annotations

import argparse
import json
import math
import os
import resource
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import torch
from botorch.acquisition import AcquisitionFunction

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)
from benchmarks.partial_kgfn import mcmc_network as mn  # noqa: E402
from benchmarks.partial_kgfn.dag import DAG  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import window_objective  # noqa: E402

HERE = Path(__file__).resolve().parent
C_LPBF = HERE / "results_followup" / "c_lpbf"  # C's initial fits and optimum.json
N_INIT, EVALS = 16, 24
FULL = 1051.0  # a full pass: CALPHAD 1, atomization and powder measurements 300, the rest 750
POWDER_COST = 301.0  # CALPHAD (1) and the powder group (atomization 200, PSD 50, flowability 30, density 20)
REUSE_COST = FULL - POWDER_COST  # 750: single tracks, pads, thermal, density cube, tensile test
N_POWDER_INPUTS = 5  # composition (3), atomization (2)
UPSTREAM = (0, 1, 2, 3)  # phase fraction, solidification range, D50, apparent density
DOWNSTREAM = (4, 5, 6, 7, 8, 9)
ARMS = ("reuse", "choice", "new")
# the stored arm's settings (pkgfn_lpbf.sh's EI, step3.py's defaults), and the reuse search's
SETTINGS = {"n_init": N_INIT, "evals": EVALS, "warmup": 128, "samples": 64, "thinning": 8, "n_mc": 64,
            "restarts": 4, "raw": 128, "maxiter": 100, "q": 1, "sample_around_best": True, "sab_sigma": 0.025,
            "refine_rec": True, "rec_starts": 3, "local_starts": False, "local_first": False,
            "fantasy_noise": "1e-06", "reuse_sobol": 32, "reuse_sab": 16, "reuse_top": 4, "chunk": 256}

# The six nodes downstream of a powder as a network of their own. Inputs: [D50, apparent density,
# power, speed, spot size, hatch, rotation, contour, preheat, dwell]; node j is node 4 + j of
# ``LPBFNetwork``, and each node's GP input is in the same order as its training rows
# (``LPBFNetwork.node_input``: active inputs, then parents): the melt-pool nodes take (power, speed,
# spot size, D50, apparent density).
SUB_PARENTS = [[], [], [0, 1], [2, 1], [1, 2, 3], [4]]
SUB_ACTIVE = [[2, 3, 4, 0, 1], [2, 3, 4, 0, 1], [5, 6, 7], [8, 9], [], []]
SUB_HATCH = 5  # input 8 of the full network


class PowderNetwork(mn.FullyBayesianNetwork):
    """The downstream network of a powder already made, with the window objective appended to its
    samples as one more column (as ``lpbf.WindowNetwork`` does for the full network)."""

    def samples(self, X: torch.Tensor, base_samples: torch.Tensor) -> torch.Tensor:
        s = super().samples(X, base_samples)  # n x batch x C x q x 6
        hatch = X[..., SUB_HATCH].unsqueeze(-2)  # batch x 1 x q
        obj = window_objective(s[..., 5], s[..., 0], s[..., 1], hatch)
        return torch.cat([s, obj.unsqueeze(-1)], dim=-1)


def powder_network(models: list) -> PowderNetwork:
    return PowderNetwork(models[4:], DAG(parent_nodes=SUB_PARENTS), SUB_ACTIVE, mode="aligned")


class FixedPowder(AcquisitionFunction):
    """``acq`` as a function of the eight process inputs, start ``i`` on the powder whose measured
    D50 and apparent density are ``meas[i]``, so one L-BFGS-B run optimizes every start with its
    own powder held fixed."""

    def __init__(self, acq, meas: torch.Tensor):
        super().__init__(model=acq.model)
        self.acq = acq
        self.register_buffer("meas", meas)

    def forward(self, Xp: torch.Tensor) -> torch.Tensor:
        if Xp.shape[:-1] != (self.meas.shape[0], 1):
            raise ValueError(f"expected {self.meas.shape[0]} x 1 x 8 process inputs, got {tuple(Xp.shape)}")
        return self.acq(torch.cat([self.meas.unsqueeze(1), Xp], dim=-1))


def setup() -> None:
    mb.OUT = C_LPBF
    from benchmarks.partial_kgfn.orc.lpbf import install_lpbf

    install_lpbf(window=True)


def affordable(arm: str, cost: float, budget: float) -> tuple[bool, bool]:
    """(a new powder, a powder already made) can still be paid for at cumulative ``cost``."""
    can_new = arm in ("choice", "new") and cost + FULL <= budget + 1e-9
    can_reuse = arm in ("choice", "reuse") and cost + REUSE_COST <= budget + 1e-9
    return can_new, can_reuse


def n_evaluations(arm: str, budget_full: int = EVALS) -> int:
    """Evaluations the budget buys when every one is a reuse (``reuse``) or new (``new``)."""
    per = REUSE_COST if arm == "reuse" else FULL
    return int(math.floor(budget_full * FULL / per + 1e-9))


def reuse_search(models, prob, best_f: float, P: torch.Tensor, M: torch.Tensor, X_obs: torch.Tensor,
                 args, seed: int) -> dict:
    """The best evaluation on a powder already made: powders ``P`` (``n x 5``: composition and
    atomization) with measured D50 and apparent density ``M`` (``n x 2``)."""
    from botorch.optim import optimize_acqf
    from botorch.optim.initializers import sample_points_around_best
    from botorch.utils.sampling import draw_sobol_samples

    n_p, pb = P.shape[0], prob.bounds[:, N_POWDER_INPUTS:]
    acq = mb.NetworkQLogEI(powder_network(models), best_f=best_f, n_mc=args.n_mc, seed=seed)
    U = draw_sobol_samples(bounds=pb, n=n_p * args.reuse_sobol, q=1, seed=seed).squeeze(-2)
    parts = [U.reshape(n_p, args.reuse_sobol, -1)]
    if args.reuse_sab > 0:
        # BoTorch's own ranking and perturbations (as the stored arm's raw samples): the best 5% of the
        # observed points by the full network's posterior mean, perturbed with sigma 0.025; process inputs
        net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
        acq_full = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed, X_baseline=X_obs)
        torch.manual_seed(seed)
        V = sample_points_around_best(acq_full, n_discrete_points=n_p * args.reuse_sab, sigma=args.sab_sigma,
                                      bounds=prob.bounds)
        parts.append(V[:, N_POWDER_INPUTS:].reshape(n_p, args.reuse_sab, -1))
    proc = torch.cat(parts, dim=1)  # n_p x r x 8
    r = proc.shape[1]
    cand = torch.cat([M.unsqueeze(1).expand(-1, r, -1), proc], dim=-1).reshape(n_p * r, 1, -1)
    with torch.no_grad():
        v = torch.cat([acq(cand[i:i + args.chunk]) for i in range(0, cand.shape[0], args.chunk)]).reshape(n_p, r)
    starts = [(j, int(v[j].argmax())) for j in range(n_p)]
    seen = set(starts)
    for idx in v.reshape(-1).argsort(descending=True).tolist():
        if len(starts) >= n_p + args.reuse_top:
            break
        if (jj := divmod(idx, r)) not in seen:
            starts.append(jj)
            seen.add(jj)
    pw = torch.tensor([j for j, _ in starts])
    x0 = torch.stack([proc[j, i] for j, i in starts]).unsqueeze(1)
    fixed = FixedPowder(acq, M[pw])
    xp, vals = optimize_acqf(fixed, bounds=pb, q=1, num_restarts=len(starts), raw_samples=None,
                             batch_initial_conditions=x0, return_best_only=False,
                             options={"maxiter": args.maxiter, "batch_limit": len(starts)})
    xp, vals = xp.detach().reshape(len(starts), -1), vals.detach().reshape(-1)
    raw_best = [float(v[j, i]) for j, i in starts]
    i_best = int(vals.argmax())
    j_best, best_v, x_proc = int(pw[i_best]), float(vals[i_best]), xp[i_best]
    if max(raw_best) > best_v:  # L-BFGS-B never left a start worse in the runs; kept as a guard
        i_raw = max(range(len(starts)), key=lambda i: raw_best[i])
        j_best, best_v, x_proc = int(pw[i_raw]), raw_best[i_raw], x0[i_raw, 0]
    with torch.no_grad():  # the value of the chosen point, recomputed on its own
        v_chk = float(acq(torch.cat([M[j_best], x_proc]).reshape(1, 1, -1)))
    per_powder = [max([float(vals[i]) for i in range(len(starts)) if int(pw[i]) == j]) for j in range(n_p)]
    return {"powder": j_best, "x": torch.cat([P[j_best], x_proc]), "log_ei": best_v, "log_ei_check": v_chk,
            "per_powder": per_powder, "raw_best_per_powder": [float(v[j].max()) for j in range(n_p)],
            "n_starts": len(starts)}


def new_search(models, prob, best_f: float, X: torch.Tensor, Y: torch.Tensor, args, seed: int) -> dict:
    """The stored arm's step: ``eifn_batch`` over all 13 inputs, and the value of its choice."""
    Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
    Xb = mb.eifn_batch(models, prob, best_f, "pending", args, seed=seed, diag=None, X_obs=X, Y_obs=Y_obj)
    net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
    acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=args.n_mc, seed=seed, X_baseline=X)
    with torch.no_grad():
        v = float(acq(Xb.unsqueeze(0)))
    return {"x": Xb[0], "log_ei": v}


def draws_of(model) -> dict:
    return {k: v.tolist() for k, v in mn.get_mcmc_samples(model).items()}


def state_of(model) -> dict:
    """The model's raw parameters and transforms: rebuilding from these is exact (from the draws
    alone it is not, in the last bits, and the noise is a function of the inputs' bytes)."""
    return {k: v.tolist() for k, v in model.state_dict().items()}


def rebuild(train_X: torch.Tensor, train_Y: torch.Tensor, draws: dict, state: dict):
    from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws

    m = saas_from_draws(train_X, train_Y, {k: torch.tensor(v, dtype=torch.double) for k, v in draws.items()})
    m.load_state_dict({k: torch.tensor(v) for k, v in state.items()})
    m.eval()
    return m


class Run:
    """One seed of one arm: the state, the loop and the per-evaluation log."""

    def __init__(self, arm: str, seed: int, args, steps_path: Path | None):
        from botorch.utils.sampling import draw_sobol_samples

        self.arm, self.seed, self.args, self.steps_path = arm, seed, args, steps_path
        self.prob = mb.problem()
        self.f_star = mb.optimum(self.prob)["f"]
        X0, Y0, self.models, self.fit0 = mb.initial_fit(self.prob, seed, args)
        self.X, self.Y = X0.clone(), Y0.clone()
        self.data = mb.NodeData(self.prob, X0, Y0)
        self.P, self.Mfull = X0[:, :N_POWDER_INPUTS].clone(), Y0[:, list(UPSTREAM)].clone()  # powders and readings
        self.row_powder = list(range(N_INIT))  # the powder of every evaluated point
        self.grid = draw_sobol_samples(bounds=self.prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
        self.cost, self.wall, self.b = N_INIT * FULL, self.fit0, 0
        self.budget = (N_INIT + args.evals) * FULL
        self.history: list[dict] = []
        self.steps: list[dict] = []

    # -- records -------------------------------------------------------------------------------
    def record(self, fit_s: float, acq_s: float, step: dict | None = None) -> dict:
        from benchmarks.partial_kgfn.orc.lpbf import refine_recommendation_obj, true_final

        prob, X, Y = self.prob, self.X, self.Y
        x_rec = mb.recommend(self.models, prob, torch.cat([self.grid, X]))
        y_true = true_final(prob, X)
        e = {"batch": self.b, "cost": self.cost, "wall": self.wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
             "regret_best_observed": self.f_star - float(y_true.max()),
             "regret_recommended": self.f_star - float(true_final(prob, x_rec.unsqueeze(0))),
             "regret_best_noisy": self.f_star - float(y_true[prob.objective(Y, X).argmax()]),
             "best_noisy_observation": float(prob.objective(Y, X).max()),
             "feasible_evaluated": int((prob.objective_true(X) == prob.evaluate_true(X)[:, 9]).sum())}
        x_ref = refine_recommendation_obj(self.models, prob, torch.cat([self.grid, X]), n_starts=self.args.rec_starts)
        e["regret_refined"] = self.f_star - float(true_final(prob, x_ref.unsqueeze(0)))
        e["x_refined"] = x_ref.tolist()
        if step is not None:
            e.update(step)
        return e

    def log_line(self, line: dict) -> None:
        if self.steps_path is None:
            return
        with open(self.steps_path, "a") as f:
            f.write(json.dumps(line) + "\n")
            f.flush()
            os.fsync(f.fileno())

    # -- one evaluation ------------------------------------------------------------------------
    def apply(self, kind: str, j: int, x: torch.Tensor, y: torch.Tensor) -> list[int]:
        """Add the evaluation of ``x`` (readings ``y``, all ten nodes; for a reuse, the first four
        are the powder's own) and return the nodes that got data."""
        prob = self.prob
        nodes = list(range(prob.n_nodes)) if kind == "new" else list(DOWNSTREAM)
        for k in nodes:
            self.data.add(k, prob.node_input(k, x, y), y[k])
        self.X, self.Y = torch.cat([self.X, x.unsqueeze(0)]), torch.cat([self.Y, y.unsqueeze(0)])
        if kind == "new":
            self.P = torch.cat([self.P, x[:N_POWDER_INPUTS].unsqueeze(0)])
            self.Mfull = torch.cat([self.Mfull, y[list(UPSTREAM)].unsqueeze(0)])
        self.row_powder.append(j)
        self.cost += FULL if kind == "new" else REUSE_COST
        return nodes

    def eligible(self) -> int:
        """How many powders an evaluation can print on: the design's (``reuse``), or all made so far."""
        return N_INIT if self.arm == "reuse" else self.P.shape[0]

    def step(self) -> None:
        from benchmarks.partial_kgfn.orc.lpbf import incumbent

        args, prob, seed = self.args, self.prob, self.seed
        can_new, can_reuse = affordable(self.arm, self.cost, self.budget)
        self.b += 1
        b, s = self.b, 1000 * self.seed + self.b
        best_f = incumbent(self.models, prob, self.X)
        t0 = time.perf_counter()
        info: dict = {"best_f": best_f}
        new = reuse = None
        if can_new:
            new = new_search(self.models, prob, best_f, self.X, self.Y, args, s)
            info["log_ei_new"] = new["log_ei"]
        if can_reuse:
            n_e = self.eligible()
            reuse = reuse_search(self.models, prob, best_f, self.P[:n_e], self.Mfull[:n_e, 2:4], self.X, args,
                                 500_000 + s)
            info.update({"log_ei_reuse": reuse["log_ei"], "log_ei_reuse_check": reuse["log_ei_check"],
                         "per_powder": reuse["per_powder"], "raw_best_per_powder": reuse["raw_best_per_powder"],
                         "n_powders": n_e, "n_starts": reuse["n_starts"]})
        if new is not None and reuse is not None:  # expected improvement per dollar
            kind = "new" if new["log_ei"] - math.log(FULL) > reuse["log_ei"] - math.log(REUSE_COST) else "reuse"
        else:
            kind = "new" if new is not None else "reuse"
        acq_s = time.perf_counter() - t0
        if kind == "new":
            x, j = new["x"], self.P.shape[0]
            y = prob.evaluate(x.unsqueeze(0))[0]
        else:
            x, j = reuse["x"], reuse["powder"]
            y_new = prob.evaluate(x.unsqueeze(0))[0]
            y = torch.cat([self.Mfull[j], y_new[len(UPSTREAM):]])  # the powder's own readings, not new ones
        nodes = self.apply(kind, j, x, y)
        t0 = time.perf_counter()
        for k in nodes:
            self.models[k] = mn.fit_saas_node(self.data.tX[k], self.data.tY[k], warmup_steps=args.warmup,
                                              num_samples=args.samples, thinning=args.thinning,
                                              seed=100000 * seed + 100 * b + k)
        fit_s = time.perf_counter() - t0
        self.wall += acq_s + fit_s
        st = {"kind": kind, "powder": j, "x": x.tolist(), "y": y.tolist(), "refit": nodes}
        info.update({"X": [x.tolist()], "y_final": [float(y[9])],
                     "y_final_true": [float(self.prob.objective_true(x.unsqueeze(0))[0])],
                     "kind": kind, "powder": j, "log_ei": new["log_ei"] if kind == "new" else reuse["log_ei"]})
        e = self.record(fit_s, acq_s, info)
        self.history.append(e)
        self.steps.append(st)
        self.log_line({"b": b, **st, "draws": {str(k): draws_of(self.models[k]) for k in nodes},
                       "state": {str(k): state_of(self.models[k]) for k in nodes}, "record": e})
        print(f"  lpbf eifn-{self.arm} seed {seed} eval {b}: {kind} powder {j}, cost {self.cost:.0f}, "
              f"regret {e['regret_best_observed']:.4f} (rec {e['regret_recommended']:.4f}, "
              f"refined {e['regret_refined']:.4f}), acq {acq_s:.1f} s, fit {fit_s:.1f} s", flush=True)

    def resume(self, lines: list[dict]) -> None:
        """Rebuild the state from a steps file's lines (line 0 is the start, then one per evaluation)."""
        self.history = [lines[0]["record"]]
        for ln in lines[1:]:
            x, y = torch.tensor(ln["x"], dtype=torch.double), torch.tensor(ln["y"], dtype=torch.double)
            nodes = self.apply(ln["kind"], ln["powder"], x, y)
            if sorted(nodes) != sorted(ln["refit"]):
                raise RuntimeError(f"evaluation {ln['b']}: refitted nodes {ln['refit']}, expected {nodes}")
            for k in nodes:
                self.models[k] = rebuild(self.data.tX[k], self.data.tY[k], ln["draws"][str(k)], ln["state"][str(k)])
            self.b = ln["b"]
            self.wall = ln["record"]["wall"]
            self.history.append(ln["record"])
            self.steps.append({kk: ln[kk] for kk in ("kind", "powder", "x", "y", "refit")})
            if abs(self.cost - ln["record"]["cost"]) > 1e-6:
                raise RuntimeError(f"evaluation {ln['b']}: cost {self.cost}, logged {ln['record']['cost']}")

    def run(self) -> dict:
        lines = []
        if self.steps_path is not None and self.steps_path.exists():
            raws = self.steps_path.read_text().splitlines()
            for raw in raws:
                try:
                    lines.append(json.loads(raw))
                except json.JSONDecodeError:  # a line cut off when the run stopped
                    break
            if len(lines) < len(raws):  # drop it, and anything after it, before appending
                tmp = self.steps_path.with_suffix(".cut")
                tmp.write_text("".join(json.dumps(ln) + "\n" for ln in lines))
                tmp.replace(self.steps_path)
        if lines:
            self.resume(lines)
            print(f"  resumed seed {self.seed} ({self.arm}) after evaluation {self.b}, cost {self.cost:.0f}", flush=True)
        else:
            e0 = self.record(self.fit0, 0.0)
            self.history.append(e0)
            self.log_line({"b": 0, "record": e0})
        while any(affordable(self.arm, self.cost, self.budget)):
            self.step()
        kinds = [s["kind"] for s in self.steps]
        return {"history": self.history, "steps": self.steps, "arm": self.arm, "problem": "lpbf",
                "window": True, "full_cost": FULL, "reuse_cost": REUSE_COST, "budget": self.budget,
                "powders": self.P.tolist(), "powder_readings": self.Mfull.tolist(), "row_powder": self.row_powder,
                "n_new": kinds.count("new"), "n_reuse": kinds.count("reuse"),
                "powders_printed": sorted({s["powder"] for s in self.steps}),
                "noise_sd": self.prob.noise_sd.tolist(), "truncated": False, "resumed": bool(lines)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", choices=ARMS, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--out", default=str(HERE / "results_reuse"))
    p.add_argument("--evals", type=int, default=EVALS, help="budget in full passes after the design")
    p.add_argument("--max-evals", type=int, default=None, help="stop after this many evaluations (pilots)")
    p.add_argument("--tag", default="")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    args = SimpleNamespace(**{**SETTINGS, "evals": a.evals})
    folder = Path(a.out) / "reuse" / "q1"
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{a.arm}{a.tag}_seed{a.seed}"
    path, steps_path = folder / f"{name}.json", folder / f"{name}.steps.jsonl"
    if path.exists() and not a.force:
        print(f"skip {path.name} (exists)")
        return
    setup()
    t0 = time.perf_counter()
    run = Run(a.arm, a.seed, args, steps_path)
    if a.max_evals is not None:  # a pilot: the same loop, stopped early
        orig = run.step

        def capped():
            if run.b >= a.max_evals:
                run.budget = run.cost  # nothing more is affordable
                return
            orig()

        run.step = capped
    res = run.run()
    res.update({"seed": a.seed, "family": "eifn_reuse", "settings": {**SETTINGS, "evals": a.evals, "arm": a.arm,
                "tag": a.tag, "max_evals": a.max_evals}, "f_star": run.f_star,
                "total_seconds": time.perf_counter() - t0, "threads": torch.get_num_threads(),
                "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
                "truncated": a.max_evals is not None and any(affordable(a.arm, run.cost, (N_INIT + a.evals) * FULL))})
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.replace(path)
    print(f"wrote {path.name} in {res['total_seconds']:.0f} s (peak RSS {res['peak_rss_mb']:.0f} MB)", flush=True)


if __name__ == "__main__":
    main()
