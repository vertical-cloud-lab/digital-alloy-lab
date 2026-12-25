"""Brute-force check of the single-GP EI searches (standard BO, tiered screening) on the
new runs' own saved states.

    python check/check_gp_ei.py 1.0 0-2 check/gp_ei_k1.json

A checkpoint itNNN.pt holds the data after iteration NNN, so iteration NNN+1 chose its
purchase on exactly that state; its logged log-EI is the optimized search's maximum. Here
the GP is refit on the same data (deterministic) and log-EI is maximized by brute force:

  standard BO   1,000,000 uniform random designs in [0, 1]^7, then L-BFGS-B from the best 32
  tiered        every reprint option (each lot of a shortlisted alloy): a 101 x 101 grid
                over power and speed; every new-lot option (each shortlisted alloy): a
                41 x 41 x 41 grid over atomizer setting, power and speed, plus 200,000
                random points; then L-BFGS-B from the best 16 of each option

It reports brute-force max minus the run's logged max (log scale; > 0 means the run's
search missed something), and whether each argmax sits at a bound of the box.
"""

import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
import torch  # noqa: E402

torch.set_num_threads(1)
import netacq as NA  # noqa: E402
import policies_opt as PX  # noqa: E402
from bofn_alloy import COMP, COSTS, D, AlloyTruth, TinyGP  # noqa: E402
from policies import calphad_shortlist, initial_data  # noqa: E402

NC = len(COMP)
ROOT = HERE.parent


def parse(s):
    out = []
    for part in s.split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def at_bound(x, dims):
    x = torch.as_tensor(x, dtype=torch.float64)[dims]
    return int(((x < 1e-4) | (x > 1 - 1e-4)).sum())


def brute_max(f, cand, k, n_polish):
    with torch.no_grad():
        v = torch.cat([f(cand[i : i + 20_000]) for i in range(0, cand.shape[0], 20_000)])
    top = cand[v.topk(min(n_polish, len(v))).indices]
    xs, vs, _ = NA.maximize(f, top)
    j = int(vs.argmax())
    vb = float(max(vs.max(), v.max()))
    xb = xs[j] if float(vs.max()) >= float(v.max()) else cand[int(v.argmax())]
    return vb, xb


def check(kind, kappa, seed):
    base = kind.replace("_nofloor", "")
    GP = PX.TinyGPNoFloor if kind.endswith("_nofloor") else TinyGP
    r = json.loads((ROOT / "results-opt" / f"k{kappa:g}" / f"{kind}_s{seed}.json").read_text())
    by_it = {e["it"]: e for e in r["iters"]}
    out = []
    shortlist = None
    if base == "tiered":
        d0, lab0 = initial_data(AlloyTruth(kappa), seed)
        shortlist = calphad_shortlist(d0, lab0, seed)
    gen = torch.Generator().manual_seed(1234 + seed)
    for ck in sorted((ROOT / "ckpt" / f"k{kappa:g}" / f"{kind}_s{seed}").glob("it*.pt")):
        st = torch.load(ck, weights_only=False)
        e = by_it.get(st["it"] + 1)
        if e is None or "ei" not in e or 100_000 - st["spent"] < COSTS["A"] + COSTS["L"] + COSTS["T"]:
            continue
        X = torch.stack([x for x, _ in st["full"]])
        y = torch.tensor([float(v) for _, v in st["full"]])
        gp = GP(X, y)
        best = y.max()
        if base == "ei":
            f = lambda Z: PX.log_ei(gp, Z, best)
            vb, xb = brute_max(f, torch.rand(1_000_000, D, generator=gen), D, 32)
            dims = list(range(D))
        else:
            opts = []
            g1 = torch.linspace(0, 1, 101)
            pv_grid = torch.cartesian_prod(g1, g1)
            g3 = torch.linspace(0, 1, 41)
            apv = torch.cat([torch.cartesian_prod(g3, g3, g3), torch.rand(200_000, 3, generator=gen)])
            for c in shortlist:
                for L in st["lots"]:
                    if torch.allclose(L["c"], c):
                        f = lambda th, L=L: PX.log_ei(gp, torch.cat([L["c"].expand(th.shape[0], NC), torch.full((th.shape[0], 1), L["a"]), th], -1), best)
                        vb_, th = brute_max(f, pv_grid, 2, 16)
                        opts.append((vb_, torch.cat([c, torch.tensor([L["a"]]), th])))
                f = lambda th, c=c: PX.log_ei(gp, torch.cat([c.expand(th.shape[0], NC), th], -1), best)
                vb_, th = brute_max(f, apv, 3, 16)
                opts.append((vb_, torch.cat([c, th])))
            vb, xb = max(opts, key=lambda o: o[0])
            dims = list(range(NC, D))
        out.append({"seed": seed, "state_after_it": st["it"], "spent": st["spent"], "logged_log_ei": e["ei"], "brute_log_ei": vb,
                    "brute_minus_logged": vb - e["ei"], "logged_old_list_log_ei": e.get("ei_old_list"),
                    "logged_pick_coords_at_bound": at_bound(e["x"], dims), "brute_pick_coords_at_bound": at_bound(xb, dims),
                    "n_dims_checked": len(dims), "brute_x": [round(float(v), 4) for v in xb], "logged_x": [round(float(v), 4) for v in e["x"]],
                    "gp_output_scale": float(gp.ys), "y_std": float(y.std())})
        print(kind, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[-1].items() if k not in ("brute_x", "logged_x")}), flush=True)
    return out


if __name__ == "__main__":
    kappa, seeds, dest = float(sys.argv[1]), parse(sys.argv[2]), Path(sys.argv[3])
    kinds = sys.argv[4].split(",") if len(sys.argv) > 4 else ["ei", "tiered", "ei_nofloor", "tiered_nofloor"]
    res = {k: [row for s in seeds if (ROOT / "results-opt" / f"k{kappa:g}" / f"{k}_s{s}.json").exists() for row in check(k, kappa, s)] for k in kinds}
    dest.write_text(json.dumps(res, indent=1))
