"""Is the new search better? Old vs new acquisition values on saved mid-campaign states.

States are those the *stored* planner visited (saved by replay_old.py, which
reproduces the stored runs bit for bit). On each state, with the fitted model
held fixed:

pKGFN
  * the stored search's best candidate per stage (its node input z) and the new
    search's best per stage are both scored with the same estimator: common
    random numbers, S = 64, inner maximization continuous (one-shot, inner only
    for the stored candidates);
  * outer brute force for the stage the new search picks: a grid over that item's
    continuous settings (101 points in 1-D, 21 x 21 in 2-D, 256 Sobol points
    above), every grid point scored with the same estimator (continuous inner max);
  * inner brute force at the new pick: per fantasy, the best of 50,000 random
    designs, then L-BFGS-B from its 10 best (nested, independent of the one-shot
    solution), against the one-shot KG.
EIFN / EI
  * the stored pick (best of its list) and the new pick scored on the same
    estimator (CRN for network EI, exact for GP EI), and both against the best of
    1,000,000 random designs.

    python check/check_search.py pkgfn 1.0 check/replay check/search_pkgfn_k1.json 0-4 5,15,30 [brute_seeds]
    python check/check_search.py eifn 1.0 check/replay check/search_eifn_k1.json 0-4 5,15
"""

import json
import os
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
import torch  # noqa: E402

torch.set_num_threads(1)
import bofn_alloy as BA  # noqa: E402
import netacq as NA  # noqa: E402
import policies as PO  # noqa: E402
import policies_opt as PX  # noqa: E402
from bofn_alloy import COMP, COSTS, D, GROUPS, IPV, AlloyTruth, Lab, Network, TinyGP, design_of_build  # noqa: E402

NC = len(COMP)


def load_state(path):
    st = torch.load(path, weights_only=False)
    d = BA.Data()
    for n, (X, y) in st["obs"].items():
        d.obs[n] = ([x for x in X] if X is not None else [], [float(v) for v in y])
    d.calphad, d.lots, d.builds, d.full, d.spent, d.log = st["calphad"], st["lots"], st["builds"], st["full"], st["spent"], st["log"]
    return d, st["it"]


def quad_for(group):
    gh_t, gh_w = NA.gauss_hermite(10)
    if group == "C":
        pm = torch.tensor([-1.0, 1.0])
        return torch.cartesian_prod(pm, pm, pm), torch.full((8,), 1 / 8)
    return gh_t.unsqueeze(-1), gh_w


def fixed_family(F, item, theta):
    th = theta.view(1, -1)
    return NA.Family(F.name, F.group, [item], 0,
                     z_of=lambda t, items: F.z_of(th.expand(len(items), -1), items),
                     x_of=lambda t, items, xs: F.x_of(th.expand(len(items), -1), items, xs),
                     cost=F.cost, n_raw=1, n_restarts=1, action=F.action)


def match_old(fams, group, z, d):
    """Map the stored search's chosen node input z to (family, item, theta)."""
    z = torch.tensor(z)
    F = next(f for f in fams if f.name == group)
    if group == "C":
        return F, None, z[:NC]
    if group == "A":
        ii = min(range(len(F.items)), key=lambda i: abs(F.items[i][1]["g"] - float(z[1])))
        return F, F.items[ii], z[:1]
    if group == "L":
        ii = min(range(len(F.items)), key=lambda i: float((torch.tensor([F.items[i][2]["f"], F.items[i][2]["g"], F.items[i][1]["q"]]) - z[2:]).abs().sum()))
        return F, F.items[ii], z[:2]
    ii = min(range(len(F.items)), key=lambda i: float((torch.tensor([F.items[i][2]["s"], F.items[i][1]["rho"]]) - z).abs().sum()))
    return F, F.items[ii], torch.zeros(0)


def kg_discrete(net, group, Z, pools, eps, w, ww, mchunk=128):
    """KG with the inner max over a per-candidate discrete pool [B, M, D] (brute force)."""
    out = []
    with torch.no_grad():
        for b in range(Z.shape[0]):
            vs = []
            for m0 in range(0, pools.shape[1], mchunk):
                P = pools[b : b + 1, m0 : m0 + mchunk]
                vs.append(NA.nu_fantasy(net, group, Z[b : b + 1], P.unsqueeze(1).expand(1, w.shape[0], -1, -1), eps, w))
            v = torch.cat(vs, -1)[0]  # [J, M]
            out.append(float((v.max(-1).values * ww).sum() - (v * ww.view(-1, 1)).sum(0).max()))
    return torch.tensor(out)


def check_pkgfn(kappa, replay_dir, seeds, its, brute_seeds, free_comp=False):
    kind = "pkgfn_free" if free_comp else "pkgfn"
    S = PX.S_KG[kind]
    truth = AlloyTruth(kappa)
    res = []
    for seed in seeds:
        rep = json.loads((replay_dir / f"k{kappa:g}" / f"{kind}_s{seed}.json").read_text())
        for it in its:
            sp = replay_dir / f"k{kappa:g}" / "states" / f"{kind}_s{seed}_it{it:03d}.pt"
            if not sp.exists():
                continue
            t0 = time.time()
            d, _ = load_state(sp)
            lab = Lab(truth, d)
            net = Network(d)
            left = 100_000 - d.spent
            old = rep["iters"][it - 1]
            eps = NA.crn_eps(S, 8_000_000 + 1000 * seed + it)
            xstar, nustar, Xloc, vloc, _ = NA.posterior_max(net, d, eps, seed=9000 + it + 100 * seed)
            gen = torch.Generator().manual_seed(5000 + seed)
            Xb = torch.stack([design_of_build(d, j) for j in range(len(d.builds))])
            with torch.no_grad():
                nb = NA.nu_mean(net, Xb, eps)
            shared = torch.cat([Xloc, NA.local_ball(xstar, 10, 0.2, gen), Xb[nb.topk(min(8, len(nb))).indices]])
            quad = {g: quad_for(g) for g in GROUPS}
            fams = [F for F in PX.build_families(net, d, lab, xstar, free_comp) if F.items]
            rows = NA.best_per_item(NA.kg_optimize(net, fams, eps, quad, shared, xstar, nustar, seed=100_000 * seed + 1000 * it))
            rows = [r for r in rows if r["cost"] <= left]
            new_best = {}
            for r in rows:
                r["ratio"] = r["kg"] / r["cost"]
                if r["family"] not in new_best or r["ratio"] > new_best[r["family"]]["ratio"]:
                    new_best[r["family"]] = r
            t_new = time.time() - t0
            # stored search's per-stage best candidates, scored with the new estimator
            old_scored = {}
            for g, v in old["kg"].items():
                if "+" in g or g not in ("C", "A", "L", "T"):
                    continue
                F, item, th = match_old(fams, g, v["z"], d)
                rr = NA.kg_optimize(net, [fixed_family(F, item, th)], eps, quad, shared, xstar, nustar, seed=1)
                old_scored[g] = {"kg_old_estimator": v["kg"], "kg_new_estimator": rr[0]["kg"], "kg_new_disc_inner": rr[0]["kg_disc_inner"],
                                 "cost": rr[0]["cost"], "n_zero_old": v["n_zero"], "n_cand_old": v["n_cand"]}
            old_stage = old["action"]
            new_stage = max(new_best.values(), key=lambda r: r["ratio"])["family"]
            entry = {"seed": seed, "it": it, "spent": d.spent, "old_choice": old_stage, "old_fallback": old.get("fallback", False), "new_choice": new_stage,
                     "new": {g: {"kg": r["kg"], "kg_disc_inner": r["kg_disc_inner"], "cost": r["cost"], "theta": r["theta"].tolist()} for g, r in new_best.items()},
                     "old": old_scored, "t_new_search_s": t_new}
            # per-stage gain: new best KG per $ over the stored candidate's KG per $ (same estimator)
            entry["stage_ratio_new_over_old"] = {g: (new_best[g]["kg"] / max(old_scored[g]["kg_new_estimator"], 1e-12)) for g in old_scored if g in new_best}
            chosen_old_val = old_scored.get(old_stage, {}).get("kg_new_estimator", 0.0) / COSTS.get(old_stage, 1.0) if old_stage in old_scored else None
            entry["chosen_kg_per_k"] = {"old": None if chosen_old_val is None else 1000 * chosen_old_val, "new": 1000 * new_best[new_stage]["ratio"]}
            if seed in brute_seeds:
                tb = time.time()
                r = new_best[new_stage]
                F = next(f for f in fams if f.name == new_stage)
                item = F.items[r["item"]]
                w, ww = quad[F.group]
                # (1) outer brute force: a grid over the item's settings, every grid point
                # scored with the same estimator (inner max continuous, one-shot, inner only)
                if F.k == 0:
                    thetas = torch.zeros(1, 0)
                elif F.k == 1:
                    thetas = torch.linspace(0, 1, 101).unsqueeze(-1)
                elif F.k == 2:
                    g1 = torch.linspace(0, 1, 21)
                    thetas = torch.cartesian_prod(g1, g1)
                else:
                    thetas = NA.sobol(256, F.k, 77)
                if F.k:
                    grid = NA.Family(F.name, F.group, [(item, th) for th in thetas], 0,
                                     z_of=lambda t, its: F.z_of(torch.stack([i[1] for i in its]), [i[0] for i in its]),
                                     x_of=lambda t, its, xs: F.x_of(torch.stack([i[1] for i in its]), [i[0] for i in its], xs),
                                     cost=lambda it: 1.0, n_raw=1, n_restarts=1, action=F.action)
                    gr = NA.kg_optimize(net, [grid], eps, quad, shared, xstar, nustar, seed=3)
                    kg_grid = torch.tensor([g["kg"] for g in gr])
                    jb = int(kg_grid.argmax())
                    grid_max, theta_b = float(kg_grid[jb]), thetas[jb].tolist()
                else:
                    grid_max, theta_b = r["kg"], []
                # (2) inner brute force at the new pick, per fantasy: best of 50,000 random designs,
                # then L-BFGS-B from its 10 best (nested, independent of the one-shot solution)
                Zs = F.z_of(r["theta"].view(1, -1), [item])
                own = F.x_of(r["theta"].view(1, -1), [item], xstar)
                rnd = torch.rand(50_000, D, generator=torch.Generator().manual_seed(99))
                with torch.no_grad():
                    vin = torch.cat([NA.nu_fantasy(net, F.group, Zs, rnd[i : i + 1000].view(1, 1, -1, D).expand(1, w.shape[0], -1, -1), eps, w)
                                     for i in range(0, 50_000, 1000)], -1)[0]  # [J, 50000]
                best_j = []
                for j in range(w.shape[0]):
                    starts = torch.cat([rnd[vin[j].topk(10).indices], shared, own])
                    fj = lambda Xc, j=j: NA.nu_fantasy(net, F.group, Zs.expand(Xc.shape[0], -1), Xc.view(-1, 1, 1, D), eps, w[j : j + 1]).view(-1)
                    _, vj, _ = NA.maximize(fj, starts)
                    best_j.append(float(vj.max()))
                best_j = torch.tensor(best_j)
                # one-shot inner maximizers at the new pick (re-derived with theta fixed)
                rr = NA.kg_optimize(net, [fixed_family(F, item, r["theta"])], eps, quad, shared, xstar, nustar, seed=2)
                base = float(rr[0]["kg"])  # placeholder overwritten below
                with torch.no_grad():
                    pool = torch.cat([shared, own])
                    vpool = NA.nu_fantasy_pool(net, F.group, Zs, pool.unsqueeze(0), eps, w)[0]  # [J, M]
                    base = float((vpool * ww.view(-1, 1)).sum(0).max())
                entry["brute"] = {"stage": new_stage, "item": r["item"], "grid_points": int(thetas.shape[0]),
                                  "kg_new": r["kg"], "kg_new_rederived": rr[0]["kg"], "kg_grid_max_same_estimator": grid_max, "theta_grid_best": theta_b,
                                  "theta_new": r["theta"].tolist(),
                                  "inner_first_term_rand50k": float((vin.max(-1).values * ww).sum()),
                                  "inner_first_term_nested_lbfgs": float((best_j * ww).sum()),
                                  "kg_nested_inner_vs_pool_base": float((best_j * ww).sum()) - base,
                                  "seconds": time.time() - tb}
            res.append(entry)
            print(json.dumps({k: entry[k] for k in ("seed", "it", "old_choice", "new_choice", "chosen_kg_per_k", "stage_ratio_new_over_old")}), flush=True)
            if "brute" in entry:
                print("   brute:", json.dumps(entry["brute"]), flush=True)
    return res


def check_ei(kind, kappa, replay_dir, seeds, its):
    """EIFN (network EI) or EI (GP EI): stored list pick vs new optimized pick vs 1e6 random designs."""
    truth = AlloyTruth(kappa)
    res = []
    for seed in seeds:
        for it in its:
            sp = replay_dir / f"k{kappa:g}" / "states" / f"{kind}_s{seed}_it{it:03d}.pt"
            if not sp.exists():
                continue
            d, _ = load_state(sp)
            net = Network(d)
            X = torch.stack([x for x, _ in d.full])
            y = torch.tensor([v for _, v in d.full])
            best = float(y.max())
            g = torch.Generator().manual_seed(3000 + seed)
            rnd = torch.rand(1_000_000, D, generator=torch.Generator().manual_seed(123))
            t0 = time.time()
            if kind == "eifn":
                eps = NA.crn_eps(64, 7_000_000 + 1000 * seed + it)
                f = lambda Z: NA.net_ei(net, Z, eps, best)
                P = torch.cat([PO.sobol(1024, D, seed=it + 50 * seed), PO.local_perturb(X, 16, 0.05, g)])
                ei_old_est, _ = PO.network_ei_pool(net, d, P, PO.eps_for(P.shape[0], 64, it), best)  # stored estimator (independent draws per row)
                Q = PO.local_perturb(P[ei_old_est.topk(8).indices], 32, 0.03, g)
                eq, _ = PO.network_ei_pool(net, d, Q, PO.eps_for(Q.shape[0], 64, it), best)
                P2, e2 = torch.cat([P, Q]), torch.cat([ei_old_est, eq])
                x_old = P2[e2.argmax()]
                xstar, *_ = NA.posterior_max(net, d, eps, seed=9000 + it + 50 * seed)
                x_new, v_new, _ = PX.optimize_over(f, D, 70, 700, seed=10_000 * seed + it, extra=torch.stack([xstar, x_old] + [x for x in X]))
                with torch.no_grad():
                    v_old = float(f(x_old.unsqueeze(0)))
                    v_rnd = torch.cat([f(rnd[i : i + 20_000]) for i in range(0, rnd.shape[0], 20_000)])
            else:
                gp = TinyGP(X, y)
                f = lambda Z: PX.log_ei(gp, Z, y.max())
                P = torch.cat([PO.sobol(2048, D, seed=it + 50 * seed), PO.local_perturb(X[y.topk(min(5, len(y))).indices], 64, 0.05, g)])
                x_old = P[PO.expected_improvement(gp, P, y.max()).argmax()]
                x_new, v_new, _ = PX.optimize_over(f, D, 70, 700, seed=10_000 * seed + it, extra=torch.cat([x_old.unsqueeze(0), X]))
                with torch.no_grad():
                    v_old = float(f(x_old.unsqueeze(0)).exp())
                    v_new = float(torch.tensor(v_new).exp())
                    v_rnd = torch.cat([f(rnd[i : i + 50_000]) for i in range(0, rnd.shape[0], 50_000)]).exp()
            entry = {"seed": seed, "it": it, "spent": d.spent, "acq_old_pick": v_old, "acq_new_pick": float(v_new), "acq_best_of_1e6_random": float(v_rnd.max()),
                     "new_over_old": float(v_new) / max(v_old, 1e-300), "new_over_brute": float(v_new) / max(float(v_rnd.max()), 1e-300), "seconds": time.time() - t0,
                     "true_obj_old_pick": float(truth.objective(x_old)), "true_obj_new_pick": float(truth.objective(x_new))}
            res.append(entry)
            print(json.dumps(entry), flush=True)
    return res


def parse(s):
    out = []
    for part in s.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


if __name__ == "__main__":
    kind, kappa, rdir, out, seeds, its = sys.argv[1], float(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), parse(sys.argv[5]), parse(sys.argv[6])
    brute = parse(sys.argv[7]) if len(sys.argv) > 7 else []
    t0 = time.time()
    if kind in ("pkgfn", "pkgfn_free"):
        res = check_pkgfn(kappa, rdir, seeds, its, brute, free_comp=kind == "pkgfn_free")
    else:
        res = check_ei(kind, kappa, rdir, seeds, its)
    out.write_text(json.dumps({"kind": kind, "kappa": kappa, "states": res, "wall_s": time.time() - t0}, indent=1))
