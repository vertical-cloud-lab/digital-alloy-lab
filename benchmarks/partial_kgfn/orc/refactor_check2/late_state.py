"""pKGFN at a saved state of a stored run, for comparing two versions of ``pkgfn_lpbf.py``.

Rebuilds the state after step ``B`` of a stored pKGFN run: the stored evaluations, and each node
refitted as the run last refitted it (same rows, same seed). It then writes what the next step
computes:

- the inner set, with every node's plug-in mean and the window nodes' variances there;
- every group's candidates, and the knowledge gradient per unit cost of each (``lpbf_group_kg``);
- the fantasies each group's nodes are conditioned on, for its first candidates
  (``mixture_fantasy_condition``);
- the step ``pkgfn_step`` chooses, the refit that follows it (``fit_group``), and the next refined
  recommendation.

Run it once with each version's folder as the working directory, and compare the two files with
``compare.py``. From a checkout's root::

    OMP_NUM_THREADS=2 python benchmarks/partial_kgfn/orc/refactor_check2/late_state.py \\
        --stored RUN.json.gz --b B --out OUT.json [--chunk 1]
"""

import argparse
import gzip
import json
import os
import sys
import time
import warnings
from pathlib import Path
from types import SimpleNamespace

import torch

sys.path.insert(0, os.getcwd())  # the version under test: the checkout this is run from
warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))

from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn import pkgfn_lpbf as pl  # noqa: E402
from benchmarks.partial_kgfn import saas_network as sn  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402

C_LPBF = Path(sn.__file__).resolve().parent / "orc" / "results_followup" / "c_lpbf"

p = argparse.ArgumentParser()
p.add_argument("--stored", required=True)
p.add_argument("--b", type=int, required=True)
p.add_argument("--out", required=True)
p.add_argument("--chunk", type=int, default=None, help="candidates scored at once (memory only)")
a = p.parse_args()
t_start = time.time()
run = json.loads(gzip.decompress(Path(a.stored).read_bytes()))
S, B = run["seed"], a.b
args = SimpleNamespace(**{**getattr(pl, "SETTINGS", {}), **run["settings"]})
if a.chunk:
    args.chunk = a.chunk
point = args.nodes == "point"


def L(t):
    return t.detach().tolist()


def draws(model):
    return {k: L(v) for k, v in sn.draws_of(model).items()}


prob = LPBFNetwork(window=True)
X0, Y0, models, _ = sn.initial_fit(prob, S, C_LPBF, 16)
if point:
    models = [sn.median_node(m) for m in models]
tX, tY = sn.node_data(prob, X0, Y0)
lin = pl.Lineages.from_design(prob, X0, Y0)
last_fit, n_rows = {}, {}  # node -> step of its latest refit, and its row count then
for rc in run["records"][len(lin):]:
    if rc["batch"] > B:
        break
    g, parent, inputs = pl.GROUPS.index(rc["group"]), rc["parent"], torch.tensor(rc["inputs"], dtype=torch.double)
    own = inputs if parent < 0 else inputs[pl.END[g - 1]:]
    obs = {int(k): v for k, v in rc["obs"].items()}
    for k in pl.GROUP_NODES[g]:
        tX[k] = torch.cat([tX[k], lin.node_input(k, parent, own).reshape(1, -1)])
        tY[k] = torch.cat([tY[k], torch.tensor(obs[k], dtype=torch.double).reshape(1, 1)])
        last_fit[k], n_rows[k] = rc["batch"], tX[k].shape[0]
    lin.add(g, parent, inputs, obs, {int(k): v for k, v in rc["true"].items()}, rc["batch"])
t0 = time.time()
for k, bk in sorted(last_fit.items()):
    models[k] = sn.fit_node(tX[k][:n_rows[k]].clone(), tY[k][:n_rows[k]].clone(), seed=10_000_000 * S + 100 * bk + k,
                            warmup=args.warmup, samples=args.samples, thinning=args.thinning)
    if point:
        models[k] = sn.median_node(models[k])
out = {"seed": S, "b": B, "nodes": args.nodes, "chunk": args.chunk, "threads": torch.get_num_threads(),
       "rebuild_seconds": time.time() - t0, "refit": {str(k): v for k, v in last_fit.items()},
       "draws": [draws(m) for m in models]}

x_rec = torch.tensor(run["history"][B]["x_refined"], dtype=torch.double)
costs = pl.group_costs(args.atomization_cost)
seed = 1000 * S + B + 1  # the next step's seed

# what pkgfn_step fixes from its seed, computed here as the stored code computes it
F, C = args.fantasies, models[0].batch_shape[0]
zz = draw_sobol_normal_samples(d=prob.n_nodes, n=F, dtype=torch.double, seed=seed + 31)
z = {k: zz[:, k:k + 1] for k in range(prob.n_nodes)}
cf = torch.arange(F) % C
xi = draw_sobol_normal_samples(d=2, n=args.window_draws, dtype=torch.double, seed=seed + 41)
X_base = lin.completions(x_rec)
score = sn.plugin_objective(models, prob, X_base)
X_inner = pl.inner_set(models, prob, X_base, x_rec, args.grid, args.inner_local, args.sab_sigma, seed + 17)
with torch.no_grad():
    m, v = pl.propagate_mean_var(models, prob, X_inner, batch_ndim=1)
out.update({"inner_set": L(X_inner), "inner_means": L(m), "inner_var4": L(v[4]), "inner_var5": L(v[5])})

t0 = time.time()
gen = torch.Generator().manual_seed(seed)
groups = {}
for g, name in enumerate(pl.GROUPS):
    cands = pl.group_candidates(lin, g, x_rec, score, args.n_cand, args.sab_sigma, gen, sobol_seed=seed + 1 + g)
    if not cands:
        groups[name] = {"n": 0}
        continue
    inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in pl.GROUP_NODES[g]}
    kg = pl.lpbf_group_kg(models, prob, pl.GROUP_NODES[g], inputs, X_inner, z, cf, args.chunk, xi)
    fant = {}
    for k in pl.GROUP_NODES[g]:
        res = pl.mixture_fantasy_condition(models[k], inputs[k][:2].unsqueeze(-2), z[k], cf)
        fm = res[0] if isinstance(res, tuple) else res  # the old version also returned log densities
        fant[str(k)] = L(fm.train_targets[..., -1])  # the fantasies: 2 x F x C
    groups[name] = {"n": len(cands), "parents": [r for r, _, _ in cands], "own": [L(u) for _, u, _ in cands],
                    "kinds": [kd for _, _, kd in cands], "kg_per_cost": L(kg / costs[g]), "fantasies": fant}
out["groups"] = groups
out["groups_seconds"] = time.time() - t0

t0 = time.time()
step = pl.pkgfn_step(models, lin, x_rec, costs, args, seed=seed)
out["step_seconds"] = time.time() - t0
g, r, u = step["group"], step["parent"], step["own"]
out["step"] = {"group": pl.GROUPS[g], "parent": r, "own": L(u), "kind": step["kind"], "value": step["value"],
               "inputs": {str(k): L(x) for k, x in step["inputs"].items()}, "by_group": step["by_group"],
               "n_inner": step["n_inner"]}
obs, true = lin.evaluate(g, r, u)
lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=B + 1)
for k in pl.GROUP_NODES[g]:
    tX[k] = torch.cat([tX[k], step["inputs"][k].reshape(1, -1)])
    tY[k] = torch.cat([tY[k], torch.tensor(obs[k], dtype=torch.double).reshape(1, 1)])
out["fit_seconds"] = pl.fit_group(models, tX, tY, pl.GROUP_NODES[g], args, S, B + 1)
out["refit_draws"] = {str(k): draws(models[k]) for k in pl.GROUP_NODES[g]}
grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
starts = torch.cat([grid, lin.complete_inputs(), x_rec.unsqueeze(0)])
out["x_refined"] = L(sn.refine_recommendation(models, prob, starts, n_starts=args.rec_starts))
if B + 1 < len(run["history"]):
    h = run["history"][B + 1]
    out["stored_next"] = {k: h.get(k) for k in ("group", "parent", "own", "kind", "kg_per_cost", "x_refined")}
out["seconds"] = time.time() - t_start
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text(json.dumps(out))
print(f"seed {S} state {B} ({args.nodes}): next step {pl.GROUPS[g]} kg/cost {step['value']:.6g}; "
      f"{out['seconds']:.0f} s", flush=True)
