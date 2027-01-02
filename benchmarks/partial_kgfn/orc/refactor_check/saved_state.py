"""Saved-state check of PR 468's refactor of benchmarks/partial_kgfn (2027-01-02).

At step b of a stored run, the old code (f1db2f28) or the new code rebuilds the state and computes:
the node models' NUTS draws (refitted where the run refitted them), posterior samples of the network at
8 fixed points (EIFN) or plug-in means and variances at the inner set (pKGFN), acquisition values at 64
fixed candidates (EIFN) or the best knowledge gradient per group (pKGFN), and the next step(s). Run it once
per code version with that version on PYTHONPATH, and compare the two JSON files (compare_states.py).

    python saved_state.py --code old|new --method eifn_new|reuse|choice|pk_a|pk_d --seed S --b B \
        --stored STORED_RESULT --out OUT.json [--steps K] [--threads N]
"""

import argparse
import gzip
import json
import time
import warnings
from pathlib import Path
from types import SimpleNamespace

import torch

warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples  # noqa: E402

import benchmarks.partial_kgfn as pkg  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--code", choices=["old", "new"], required=True)
p.add_argument("--method", choices=["eifn_new", "reuse", "choice", "pk_a", "pk_d"], required=True)
p.add_argument("--seed", type=int, required=True)
p.add_argument("--b", type=int, required=True)
p.add_argument("--stored", required=True)
p.add_argument("--steps", type=int, default=1)
p.add_argument("--out", required=True)
p.add_argument("--threads", type=int, default=1, help="torch threads (the stored pKGFN (a) runs used 2)")
a = p.parse_args()
torch.set_num_threads(a.threads)
OLD, S, B = a.code == "old", a.seed, a.b
C_LPBF = Path(pkg.__file__).resolve().parent / "orc" / "results_followup" / "c_lpbf"
t_start = time.time()
prob = LPBFNetwork()
Xt = draw_sobol_samples(bounds=prob.bounds, n=8, q=1, seed=777)  # 8 x 1 x 13 test points
Xc = draw_sobol_samples(bounds=prob.bounds, n=64, q=1, seed=778)  # 64 x 1 x 13 candidates
z10 = draw_sobol_normal_samples(d=10, n=64, seed=779).reshape(64, 1, 1, 10)
z6 = draw_sobol_normal_samples(d=6, n=64, seed=780).reshape(64, 1, 1, 6)
out = {"code": a.code, "method": a.method, "seed": S, "b": B}


def load(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as f:
        return json.load(f) if not str(path).endswith((".jsonl", ".jsonl.gz")) else [json.loads(x) for x in f if x.strip()]


def T(v):
    return torch.tensor(v, dtype=torch.double)


def L(t):
    return t.detach().tolist()


if OLD:
    from benchmarks.partial_kgfn import mcmc_batch as mb
    from benchmarks.partial_kgfn import mcmc_network as mn
    from benchmarks.partial_kgfn.orc import lpbf as lo

    mb.OUT = C_LPBF
    lo.install_lpbf(window=True)
else:
    from benchmarks.partial_kgfn import saas_network as sn


def draws_all(models):
    f = mn.get_mcmc_samples if OLD else sn.draws_of
    return [{k: L(v) for k, v in f(m).items()} for m in models]


def network_out(models, X, best_f, seed):
    """Node and objective samples at the test points, the incumbent's log EI at the candidates."""
    if OLD:
        net = lo.WindowNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
        s = net.samples(Xt, z10)
        nodes, obj = s[..., :10], s[..., 10]
        acq = mn.NetworkQLogEI(net, best_f=best_f, n_mc=64, seed=seed)
    else:
        from benchmarks.partial_kgfn.eifn_lpbf import full_network

        net = full_network(models, prob)
        nodes = sn.sample_nodes(models, prob.parent_nodes, prob.active_input_indices, Xt, z10)
        obj = net.objective_samples(Xt, z10)
        acq = sn.NetworkLogEI(net, best_f, n_mc=64, seed=seed)
    with torch.no_grad():
        return {"node_samples": L(nodes), "objective_samples": L(obj), "log_ei_candidates": L(acq(Xc))}


def recs(models, X):
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    Xr = torch.cat([grid, X])
    if OLD:
        return {"incumbent": lo.incumbent(models, prob, X), "recommended": L(lo.recommend(models, prob, Xr)),
                "refined": L(lo.refine_recommendation_obj(models, prob, Xr, n_starts=3))}
    return {"incumbent": sn.incumbent(models, prob, X), "recommended": L(sn.recommend(models, prob, Xr)),
            "refined": L(sn.refine_recommendation(models, prob, Xr, n_starts=3))}


SETTINGS = {"n_init": 16, "evals": 24, "warmup": 128, "samples": 64, "thinning": 8, "n_mc": 64, "restarts": 4,
            "raw": 128, "maxiter": 100, "q": 1, "sample_around_best": True, "sab_sigma": 0.025, "refine_rec": True,
            "rec_starts": 3, "local_starts": False, "local_first": False, "fantasy_noise": "1e-06",
            "reuse_sobol": 32, "reuse_sab": 16, "reuse_top": 4, "chunk": 256}
args = SimpleNamespace(**SETTINGS)
s_next = 1000 * S + B + 1  # the acquisition seed of the next evaluation

# ----------------------------------------------------------------------------------------- EIFN, new powder
if a.method == "eifn_new":
    st = load(a.stored)
    X = draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=S).squeeze(-2)
    X = torch.cat([X] + [T(st["history"][i]["X"]) for i in range(1, B + 1)])
    # one row at a time after the design, as the run evaluated them: a batched evaluation can differ
    # in the last bit, and NUTS turns that into different draws
    Y = torch.cat([prob.evaluate(X[:16])] + [prob.evaluate(X[i:i + 1]) for i in range(16, X.shape[0])])
    t0 = time.time()
    if B == 0:
        models = mb.initial_fit(mb.problem(), S, args)[2] if OLD else sn.initial_fit(prob, S, C_LPBF, 16)[2]
    elif OLD:
        models = [None] * 10
        mb.fit_nodes(mb.NodeData(prob, X, Y), range(10), models, args, S, batch=B)
    else:
        tX, tY = sn.node_data(prob, X, Y)
        models = [sn.fit_node(tX[k], tY[k], seed=100000 * S + 100 * B + k) for k in range(10)]
    out["fit_seconds"] = time.time() - t0
    out["draws"] = draws_all(models)
    r = recs(models, X)
    out.update(r)
    out.update(network_out(models, X, r["incumbent"], s_next))
    t0 = time.time()
    if OLD:
        Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
        x = mb.eifn_batch(models, prob, r["incumbent"], "pending", args, seed=s_next, diag=None, X_obs=X, Y_obs=Y_obj)[0]
    else:
        from benchmarks.partial_kgfn.eifn_lpbf import search_new

        x = search_new(models, prob, r["incumbent"], X, s_next, args)[0]
    out["next_x"] = L(x)
    out["search_seconds"] = time.time() - t0
    if B + 1 < len(st["history"]):
        out["stored_next_x"] = st["history"][B + 1]["X"][0]

# ---------------------------------------------------------------------------------- EIFN, reuse and choice
elif a.method in ("reuse", "choice"):
    lines = load(a.stored)[:B + 1]
    if OLD:
        from benchmarks.partial_kgfn.orc import reuse_eifn as R

        R.setup()
        run = R.Run(a.method, S, args, None)
        if B > 0:
            run.resume(lines)
        models, X, Y, P, M = run.models, run.X, run.Y, run.P, run.Mfull
    else:
        from benchmarks.partial_kgfn import eifn_lpbf as E

        X, Y, models, _ = sn.initial_fit(prob, S, E.C_LPBF, 16)
        tX, tY = sn.node_data(prob, X, Y)
        P, M = X[:, :5].clone(), Y[:, :4].clone()
        for ln in lines[1:]:  # as eifn_lpbf.run's resume branch
            x, y, kind = T(ln["x"]), T(ln["y"]), ln["kind"]
            X, Y = torch.cat([X, x.unsqueeze(0)]), torch.cat([Y, y.unsqueeze(0)])
            nodes = list(range(10)) if kind == "new" else list(E.DOWNSTREAM)
            for k in nodes:
                tX[k] = torch.cat([tX[k], prob.node_input(k, x, y).reshape(1, -1)])
                tY[k] = torch.cat([tY[k], y[k].reshape(1, 1)])
            if kind == "new":
                P, M = torch.cat([P, x[:5].unsqueeze(0)]), torch.cat([M, y[:4].unsqueeze(0)])
            for k in nodes:
                models[k] = sn.node_from_draws(tX[k], tY[k], {n: T(v) for n, v in ln["draws"][str(k)].items()})
                models[k].load_state_dict({n: torch.tensor(v) for n, v in ln["state"][str(k)].items()})
                models[k].eval()
    out["draws"] = draws_all(models)
    r = recs(models, X)
    out.update(r)
    out.update(network_out(models, X, r["incumbent"], s_next))
    # the downstream network of a powder already made: samples and log EI
    Xp = torch.cat([M[:8, 2:4], Xt[:, 0, 5:]], dim=-1).unsqueeze(1)  # 8 x 1 x 10
    Xpc = torch.cat([M[torch.arange(64) % M.shape[0], 2:4], Xc[:, 0, 5:]], dim=-1).unsqueeze(1)
    if OLD:
        pnet = R.powder_network(models)
        ps = pnet.samples(Xp, z6)
        pacq = mb.NetworkQLogEI(pnet, best_f=r["incumbent"], n_mc=64, seed=500_000 + s_next)
        p_nodes, p_obj = ps[..., :6], ps[..., 6]
    else:
        pnet = E.powder_network(models)
        p_nodes = sn.sample_nodes(pnet.models, pnet.parents, pnet.active, Xp, z6)
        p_obj = pnet.objective_samples(Xp, z6)
        pacq = sn.NetworkLogEI(pnet, r["incumbent"], n_mc=64, seed=500_000 + s_next)
    with torch.no_grad():
        out.update({"powder_node_samples": L(p_nodes), "powder_objective_samples": L(p_obj),
                    "powder_log_ei_candidates": L(pacq(Xpc))})
    n_e = 16 if a.method == "reuse" else P.shape[0]
    t0 = time.time()
    if OLD:
        rs = R.reuse_search(models, prob, r["incumbent"], P[:n_e], M[:n_e, 2:4], X, args, 500_000 + s_next)
    else:
        rs = E.search_reuse(models, prob, r["incumbent"], P[:n_e], M[:n_e, 2:4], X, 500_000 + s_next, args)
    out["next_reuse"] = {k: (L(v) if torch.is_tensor(v) else v) for k, v in rs.items()}
    if a.method == "choice":
        if OLD:
            ns = R.new_search(models, prob, r["incumbent"], X, Y, args, s_next)
            out["next_new"] = {"x": L(ns["x"]), "log_ei": ns["log_ei"]}
        else:
            x, v = E.search_new(models, prob, r["incumbent"], X, s_next, args)
            out["next_new"] = {"x": L(x), "log_ei": v}
    out["search_seconds"] = time.time() - t0
    full = load(a.stored)
    if B + 1 < len(full):
        out["stored_next"] = {k: full[B + 1][k] for k in ("kind", "powder", "x")}

# ------------------------------------------------------------------------------------------------ pKGFN
else:
    point = a.method == "pk_d"
    st = load(a.stored)
    pargs = SimpleNamespace(q=1, n_init=16, evals=24, fantasies=8, chunk=2 if not point else 8, grid=128,
                            inner_local=128, sab_sigma=0.025, n_cand=16, window_draws=16, warmup=128, samples=64,
                            thinning=8, rec_starts=3, atomization_cost=200.0, kg_reweight=False,
                            nodes="point" if point else "saas", window=True)
    if OLD:
        from benchmarks.partial_kgfn import pkgfn_lpbf as pl
        from benchmarks.partial_kgfn.orc import step3

        step3.install_node_variant(pargs.nodes, 64)
        X0, Y0, models, _ = mb.initial_fit(mb.problem(), S, pargs)
        data = mb.NodeData(prob, X0, Y0)
        tX, tY = data.tX, data.tY
        median = mn.point_estimate_model
        fit1 = mb.fit_saas_node
    else:
        from benchmarks.partial_kgfn import pkgfn_lpbf as pl

        X0, Y0, models, _ = sn.initial_fit(prob, S, C_LPBF, 16)
        if point:
            models = [sn.median_node(m) for m in models]
        tX, tY = sn.node_data(prob, X0, Y0)
    lin = pl.Lineages.from_design(prob, X0, Y0)
    n0 = len(lin)
    new_recs = [rc for rc in st["records"][n0:] if rc["batch"] <= B]
    last_fit, n_rows = {}, {}  # node -> step of its latest refit, and its row count then
    for rc in new_recs:
        g, parent, prefix = pl.GROUPS.index(rc["group"]), rc["parent"], T(rc["inputs"])
        own = prefix if parent < 0 else prefix[pl.END[g - 1]:]
        obs = {int(k): v for k, v in rc["obs"].items()}
        for k in pl.GROUP_NODES[g]:
            row = lin.node_input(k, parent, own)
            tX[k] = torch.cat([tX[k], row.reshape(1, -1)])
            tY[k] = torch.cat([tY[k], torch.tensor(obs[k], dtype=torch.double).reshape(1, 1)])
            last_fit[k], n_rows[k] = rc["batch"], tX[k].shape[0]
        lin.add(g, parent, prefix, obs, {int(k): v for k, v in rc["true"].items()}, rc["batch"])
    t0 = time.time()
    for k, bk in sorted(last_fit.items()):
        sx, sy = tX[k][:n_rows[k]].clone(), tY[k][:n_rows[k]].clone()
        seed_k = 10_000_000 * S + 100 * bk + k
        if OLD:
            models[k] = fit1(sx, sy, warmup_steps=128, num_samples=64, thinning=8, seed=seed_k)
        else:
            models[k] = sn.fit_node(sx, sy, seed=seed_k)
            if point:
                models[k] = sn.median_node(models[k])
    out["fit_seconds"] = time.time() - t0
    out["refit"] = {str(k): v for k, v in last_fit.items()}
    out["draws"] = draws_all(models)
    x_rec = T(st["history"][B]["x_refined"]) if B > 0 else None
    costs = pl.group_costs(200.0)
    if x_rec is None:  # the state before the first step: the run's first record computes it
        grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
        Xr = torch.cat([grid, lin.complete_inputs()])
        x_rec = (lo.refine_recommendation_obj if OLD else sn.refine_recommendation)(models, prob, Xr, n_starts=3)
    out["x_rec"] = L(x_rec)
    # plug-in means and variances at the inner set of the next step
    seed1 = 1000 * S + B + 1
    X_base = lin.completions(x_rec)
    X_inner = pl.inner_set(models, prob, X_base, x_rec, 128, 128, 0.025, seed1 + 17)
    with torch.no_grad():
        m, v = pl.propagate_mean_var(models, prob, X_inner, batch_ndim=1)
    out.update({"inner_set": L(X_inner), "inner_means": L(m), "inner_var4": L(v[4]), "inner_var5": L(v[5])})
    # the next steps, continued from the state
    steps = []
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    for i in range(a.steps):
        b = B + 1 + i
        t0 = time.time()
        step = pl.pkgfn_step(models, lin, x_rec, costs, pargs, seed=1000 * S + b)
        acq_s = time.time() - t0
        g, r, u = step["group"], step["parent"], step["own"]
        obs, true = lin.evaluate(g, r, u)
        lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=b)
        for k in pl.GROUP_NODES[g]:
            tX[k] = torch.cat([tX[k], step["inputs"][k].reshape(1, -1)])
            tY[k] = torch.cat([tY[k], torch.tensor(obs[k], dtype=torch.double).reshape(1, 1)])
        t0 = time.time()
        for k in pl.GROUP_NODES[g]:
            if OLD:
                models[k] = fit1(tX[k], tY[k], warmup_steps=128, num_samples=64, thinning=8,
                                 seed=10_000_000 * S + 100 * b + k)
            else:
                models[k] = sn.fit_node(tX[k], tY[k], seed=10_000_000 * S + 100 * b + k)
                if point:
                    models[k] = sn.median_node(models[k])
        fit_s = time.time() - t0
        Xcpl = lin.complete_inputs()
        Xr = torch.cat([grid, Xcpl, x_rec.unsqueeze(0)])
        x_rec = (lo.refine_recommendation_obj if OLD else sn.refine_recommendation)(models, prob, Xr, n_starts=3)
        steps.append({"b": b, "group": pl.GROUPS[g], "parent": r, "own": L(u), "kind": step["kind"],
                      "kg_per_cost": step["value"], "by_group": step["by_group"], "n_inner": step["n_inner"],
                      "obs": {str(k): v for k, v in obs.items()}, "x_refined": L(x_rec),
                      "draws": {str(k): draws_all([models[k]])[0] for k in pl.GROUP_NODES[g]},
                      "acq_seconds": acq_s, "fit_seconds": fit_s})
        if b < len(st["history"]):
            h = st["history"][b]
            steps[-1]["stored"] = {k: h.get(k) for k in ("group", "parent", "own", "kind", "kg_per_cost")}
    out["steps"] = steps
out["seconds"] = time.time() - t_start
Path(a.out).write_text(json.dumps(out))
print(a.code, a.method, S, B, "done", round(out["seconds"]), "s")
