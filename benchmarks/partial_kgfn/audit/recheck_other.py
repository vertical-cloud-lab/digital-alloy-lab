"""Independent recheck of AUDIT.md finding 8 (Manu: pKGFN against EIFN at equal cost), finding 12
(EIFN's plug-in incumbent on the LPBF network) and six of the "Smaller points", written to try to
disprove them.

It reads the raw result files under ``orc/results*/`` only, with its own loaders and statistics
(no import from ``orc/`` or from the other audit scripts). The one exception is section A6, which
imports the Manu problem to evaluate the true final node at recommended and evaluated points.

Statistics, as in the published analysis: per seed the final regret, floored at 1e-6, log10;
paired differences by seed; the mean; a percentile bootstrap 95% interval (10,000 resamples of the
seeds, fixed seed); a two-sided sign-flip p (100,000 random flips, fixed seed). "Nx" is a ratio of
geometric means.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.recheck_other
Writes ``recheck_other_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORC = HERE.parent / "orc"
STEP3 = ORC / "results" / "step3"
HD8 = ORC / "results" / "step3_hd8"
FOLLOW = ORC / "results_followup"
PKL = ORC / "results_pkgfn"
FLOOR = 1e-6
N_BOOT, N_FLIP, SEED = 10_000, 100_000, 20261225
CHECK = list(range(560, 2241, 280))


# ---------------------------------------------------------------------------
# loaders and statistics
# ---------------------------------------------------------------------------


def jload(path: Path) -> dict:
    b = Path(path).read_bytes()
    return json.loads(gzip.decompress(b) if str(path).endswith(".gz") else b)


def seed_of(path: Path) -> int:
    return int(re.search(r"_seed(\d+)\.json", path.name).group(1))


def load_dir(folder: Path, name: str) -> dict[int, dict]:
    """``{name}_seed{S}.json`` or ``.json.gz`` in ``folder``, by seed."""
    out = {}
    for f in sorted(folder.glob(f"{name}_seed*.json*")):
        if re.fullmatch(re.escape(name) + r"_seed\d+\.json(\.gz)?", f.name):
            out[seed_of(f)] = jload(f)
    return dict(sorted(out.items()))


def lg(a) -> np.ndarray:
    return np.log10(np.maximum(np.asarray(a, float), FLOOR))


def geo(a) -> float:
    return float(10 ** lg(a).mean())


_IDX: dict[int, np.ndarray] = {}
_SGN: dict[int, np.ndarray] = {}


def boot_idx(n: int) -> np.ndarray:
    if n not in _IDX:
        _IDX[n] = np.random.default_rng(SEED).integers(0, n, (N_BOOT, n))
    return _IDX[n]


def boot_ci(d) -> tuple[float, float]:
    d = np.asarray(d, float)
    m = d[boot_idx(len(d))].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def flip_p(d) -> float:
    d = np.asarray(d, float)
    n = len(d)
    if n not in _SGN:
        _SGN[n] = (np.random.default_rng(SEED + 1).integers(0, 2, (N_FLIP, n), dtype=np.int8) * 2 - 1).astype(np.float64)
    m = np.abs(_SGN[n] @ d) / n
    return float(((m >= abs(d.mean()) - 1e-12).sum() + 1) / (N_FLIP + 1))


def paired(a, b) -> dict:
    """log10 a - log10 b by seed (positive: a is worse)."""
    d = lg(a) - lg(b)
    lo, hi = boot_ci(d)
    return {"n": len(d), "d": float(d.mean()), "lo": lo, "hi": hi, "p": flip_p(d), "x": float(10 ** d.mean()),
            "a_better": int((d < 0).sum()), "b_better": int((d > 0).sum()), "med": float(np.median(d)), "dv": d,
            "ga": geo(a), "gb": geo(b)}


def fmt(c: dict) -> str:
    return f"{c['d']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]"


def fp(p: float) -> str:
    return "< 0.001" if p < 0.001 else (f"{p:.3f}" if p < 0.1 else f"{p:.2f}")


def peq(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {fp(p)}"


def ratio(d: float) -> str:
    """A log10 difference as a factor, said the way the audit says it."""
    return f"{10 ** abs(d):.1f}x {'behind' if d > 0 else 'ahead'}"


def corr_ci(x, y) -> tuple[float, float, float]:
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = float(np.corrcoef(x, y)[0, 1])
    idx = boot_idx(len(x))
    xc, yc = x[idx] - x[idx].mean(1, keepdims=True), y[idx] - y[idx].mean(1, keepdims=True)
    den = np.sqrt((xc ** 2).sum(1) * (yc ** 2).sum(1))
    rr = (xc * yc).sum(1) / np.where(den > 0, den, np.nan)
    return r, float(np.nanpercentile(rr, 2.5)), float(np.nanpercentile(rr, 97.5))


def group_diff(d: np.ndarray, mask: np.ndarray) -> dict:
    """Mean of d where mask minus mean where not: stratified bootstrap interval and a label
    permutation p (both with fixed seeds)."""
    g1, g0 = d[mask], d[~mask]
    rng = np.random.default_rng(SEED + 2)
    b = (g1[rng.integers(0, len(g1), (N_BOOT, len(g1)))].mean(1)
         - g0[rng.integers(0, len(g0), (N_BOOT, len(g0)))].mean(1))
    obs = float(g1.mean() - g0.mean())
    rng = np.random.default_rng(SEED + 3)
    n, k, cnt = len(d), int(mask.sum()), 0
    for _ in range(10):
        first = np.argsort(rng.random((N_FLIP // 10, n)), axis=1)[:, :k]
        s1 = d[first].sum(1)
        cnt += int((np.abs(s1 / k - (d.sum() - s1) / (n - k)) >= abs(obs) - 1e-12).sum())
    return {"obs": obs, "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
            "se": float(b.std()), "p": (cnt + 1) / (N_FLIP + 1)}


def eifn_at(runs: dict[int, dict], cost: float, key: str = "regret_best_observed") -> np.ndarray:
    out = []
    for s in sorted(runs):
        by = {e["cost"]: e[key] for e in runs[s]["history"]}
        out.append(by[cost])
    return np.array(out)


def rec_at(runs: dict[int, dict], cost: int, key: str = "regret") -> np.ndarray:
    return np.array([[c[key] for c in runs[s]["checkpoints"] if c["cost_target"] == cost][0] for s in sorted(runs)])


# ---------------------------------------------------------------------------
# A. finding 8
# ---------------------------------------------------------------------------


def section_a(L: list) -> None:
    names = {"(a)": "pending", "(d)": "pending_point", "MAP": "pending_map"}
    E = {k: load_dir(STEP3 / "eifn" / "q1", v) for k, v in names.items()}
    E["local"] = load_dir(STEP3 / "eifn" / "q1", "pending_local")
    P = {k: load_dir(STEP3 / "pkgfn_rec" / "q1", v) for k, v in names.items()}
    R = load_dir(STEP3 / "pkgfn" / "q1", "pending")
    seeds = sorted(R)
    f_star = R[0]["f_star"]

    L += ["## A. Finding 8: pKGFN against EIFN at equal cost on Manu", "",
          "Files: `orc/results/step3/{eifn,pkgfn,pkgfn_rec}/q1/pending*_seed{0..47}.json` and "
          "`orc/results/step3_hd8/` (the 20-input Manu, seeds 0-23). pKGFN's score is `pkgfn_rec`'s `regret` "
          "(the refined posterior-mean maximizer); EIFN's is `regret_best_observed` or `regret_recommended`.", ""]

    # A1. the same seeds, start and budget
    assert all(sorted(v) == seeds for v in list(E.values()) + list(P.values()))
    same0 = sum(E["(a)"][s]["history"][0]["regret_recommended"] == R[s]["history"][0]["regret_recommended"]
                and E["(a)"][s]["history"][0]["cost"] == R[s]["history"][0]["cost"] == 560
                and E["(a)"][s]["f_star"] == R[s]["f_star"] == f_star for s in seeds)
    diff_keys = sorted({k for s in seeds for k in set(E["(a)"][s]["settings"]) | set(R[s]["settings"])
                        if E["(a)"][s]["settings"].get(k) != R[s]["settings"].get(k)})
    e_end = Counter((len(E["(a)"][s]["history"]) - 1, E["(a)"][s]["history"][-1]["cost"]) for s in seeds)
    ck = np.array([[c["cost"] for c in P["(a)"][s]["checkpoints"] if c["cost_target"] == 2240][0] for s in seeds])
    fin = np.array([R[s]["history"][-1]["cost"] for s in seeds])
    gm = Counter(P["(a)"][s]["grid_match"] for s in seeds)
    n3 = np.array([[c["n_per_node"][3] for c in P["(a)"][s]["checkpoints"] if c["cost_target"] == 2240][0] for s in seeds]) - 8
    L += ["### A1. Same seeds, starting state and budget", "",
          f"- {len(seeds)} seeds in every arm. The step-0 record (cost 560, the recommendation of the shared initial fit, "
          f"f* = {f_star:.4f}) is identical in the two families on {same0} of {len(seeds)} seeds, so the design and the "
          f"initial fit are shared. Settings that differ between the two files: {', '.join(f'`{k}`' for k in diff_keys)}.",
          f"- EIFN (steps, final cost): {dict(e_end)}. pKGFN is scored at the last state with cost <= 2240: cost "
          f"{ck.min()} to {ck.max()}, median {np.median(ck):.0f}, exactly 2240 on {int((ck == 2240).sum())} of {len(seeds)} "
          f"seeds. Its runs end at {fin.min()} to {fin.max()} ({int((fin > 2240).sum())} of {len(seeds)} past the budget; "
          "the state past it is not scored). pKGFN is scored up to 35 short, 2% of the 1,680 spent after the design.",
          f"- `pkgfn_rec` reproduces the run's own grid recommendation at 7 of 7 checkpoints on {gm.get(7, 0)} of "
          f"{len(seeds)} seeds. Final-node evaluations pKGFN (a) completed after the design, at the scored state: "
          f"{n3.min()} to {n3.max()}, median {np.median(n3):.0f} (quoted: a median of 15); EIFN completed 24.", ""]

    # A2. the end of the budget
    pk = rec_at(P["(a)"], 2240)
    rows = [("EIFN (a), default starts, best evaluated point", eifn_at(E["(a)"], 2240), "2.85e-5; +1.10 [+0.84, +1.34], 12.5x; 8 of 48"),
            ("EIFN (a), default starts, its recommendation", eifn_at(E["(a)"], 2240, "regret_recommended"), "3.19e-5; +1.05 [+0.79, +1.29], 11.2x; 8 of 48"),
            ("EIFN (a), local starts, best evaluated point", eifn_at(E["local"], 2240), "2.97e-5; +1.08 [+0.72, +1.40], 12.0x; 9 of 48"),
            ("EIFN (a), local starts, its recommendation", eifn_at(E["local"], 2240, "regret_recommended"), "not in the audit")]
    L += ["### A2. The end of the budget (cost 2240)", "",
          f"pKGFN (a), refined recommendation: geometric mean {geo(pk):.2e} (quoted 3.57e-4); smallest regret {pk.min():.2e}, "
          f"largest {pk.max():.2e}.", "",
          "| EIFN arm and score | geometric mean | pKGFN minus EIFN, d | factor | p | pKGFN better | median d | regrets under 1e-6 | quoted in finding 8 |",
          "|---|---|---|---|---|---|---|---|---|"]
    main = None
    for name, e, quoted in rows:
        c = paired(pk, e)
        main = main or (c, e)
        L.append(f"| {name} | {geo(e):.2e} | {fmt(c)} | {c['x']:.1f}x | {fp(c['p'])} | {c['a_better']} of {c['n']} | "
                 f"{c['med']:+.2f} | {int((e < FLOOR).sum())} | {quoted} |")
    c, e = main
    ds = np.sort(c["dv"])
    er = eifn_at(E["(a)"], 2240, "regret_recommended")
    L += ["",
          f"- **Not driven by a few seeds.** Median d {c['med']:+.2f} ({10 ** c['med']:.0f}x); mean without the 2 largest and "
          f"2 smallest {ds[2:-2].mean():+.2f} ({10 ** ds[2:-2].mean():.1f}x), without 5 and 5 {ds[5:-5].mean():+.2f} "
          f"({10 ** ds[5:-5].mean():.1f}x), without the 5 largest {ds[:-5].mean():+.2f} ({10 ** ds[:-5].mean():.1f}x). "
          f"Ratio of median regrets {np.median(pk) / np.median(e):.0f}x ({np.median(pk):.2e} against {np.median(e):.2e}). "
          f"The {c['a_better']} seeds where pKGFN is better pull the mean down: d runs from {ds[0]:+.2f} to {ds[-1]:+.2f}.",
          f"- **The arithmetic mean goes the other way.** Mean regret {pk.mean():.2e} (pKGFN) against {e.mean():.2e} (EIFN): "
          f"pKGFN's largest final regret is {pk.max():.2e}, EIFN's is {e.max():.2e}. Seeds ending above 1e-3: "
          f"{int((pk > 1e-3).sum())} (pKGFN), {int((e > 1e-3).sum())} (EIFN); EIFN ends above pKGFN's corner-point regret "
          f"(5.14e-4) on {int((e > 5.14e-4).sum())} seeds.",
          f"- **EIFN's `regret_recommended` is not the rule pKGFN is scored by.** It is the best of 1,024 Sobol points and "
          f"EIFN's own evaluated points by posterior mean (`mcmc_batch.py:345`), with no L-BFGS-B step. At 2240 it is the "
          f"best evaluated point on {int((er == e).sum())} of 48 seeds and a worse point on {int((er > e).sum())}; it is "
          f"never better. A refined recommendation from EIFN's models is not in the files.",
          f"- \"No regret in this comparison is under the 1e-6 floor\" holds for the default-starts rows; the local-starts "
          f"row has {int((eifn_at(E['local'], 2240) < FLOOR).sum())} "
          f"(smallest {eifn_at(E['local'], 2240).min():.2e}; unfloored d differs in the third decimal).", ""]

    # A3. at the shared start, what the score alone is worth
    p0, e0b, e0r = rec_at(P["(a)"], 560), eifn_at(E["(a)"], 560), eifn_at(E["(a)"], 560, "regret_recommended")
    c_b, c_r = paired(p0, e0b), paired(p0, e0r)
    L += ["### A3. What the score alone is worth, at the shared starting state (cost 560, the same models)", "",
          f"Refined recommendation {geo(p0):.3f}, EIFN's recorded recommendation {geo(e0r):.3f}, best evaluated point "
          f"{geo(e0b):.3f}. Refined minus recorded recommendation {fmt(c_r)}; refined minus best evaluated {fmt(c_b)} "
          f"({ratio(c_b['d'])}) with no difference in data.", ""]

    # A4. by cost, same node model on both sides
    L += ["### A4. By cost, with the same node model on both sides", "",
          "d = log10 regret (pKGFN, refined) - log10 regret (EIFN, best evaluated point), at pKGFN's last state within the "
          "cost. Negative: pKGFN ahead.", ""]

    def by_cost(title, PP, EE):
        n = len(PP)
        L.extend([f"**{title}** ({n} seeds)", "",
                  "| cost | pKGFN | EIFN | d | factor | p | pKGFN better |", "|---|---|---|---|---|---|---|"])
        for cost in CHECK[1:]:
            cc = paired(rec_at(PP, cost), eifn_at(EE, cost))
            L.append(f"| {cost} | {cc['ga']:.2e} | {cc['gb']:.2e} | {fmt(cc)} | {ratio(cc['d'])} | {fp(cc['p'])} | "
                     f"{cc['a_better']} of {n} |")
        cr = paired(rec_at(PP, 2240), eifn_at(EE, 2240, "regret_recommended"))
        L.extend([f"| 2240, EIFN by its recommendation | {cr['ga']:.2e} | {cr['gb']:.2e} | {fmt(cr)} | {ratio(cr['d'])} | "
                  f"{fp(cr['p'])} | {cr['a_better']} of {n} |", ""])

    for k in names:
        by_cost(f"Manu, 4 inputs, {k} on both sides", P[k], E[k])
    for k, v in names.items():
        by_cost(f"Manu, 20 inputs, {k} on both sides", load_dir(HD8 / "pkgfn_rec" / "q1", v), load_dir(HD8 / "eifn" / "q1", v))
    half = [paired(rec_at({s: P["(a)"][s] for s in ss}, 2240), eifn_at({s: E["(a)"][s] for s in ss}, 2240))
            for ss in (range(24), range(24, 48))]
    L += [f"The two halves of the 4-input seeds at 2240, (a): seeds 0-23 {fmt(half[0])} ({half[0]['x']:.1f}x; EIFN "
          f"{half[0]['gb']:.2e}, the 2.11e-05 of the options table), seeds 24-47 {fmt(half[1])} ({half[1]['x']:.1f}x; EIFN "
          f"{half[1]['gb']:.2e}).", ""]

    # A5. where the recommendations sit
    L += ["### A5. Where pKGFN's final recommendations sit (`x` of the 2240 checkpoint)", "",
          "| node model | x3 on its bound (+1) | x4 on its bound (-1) | regret of those | the others: x4 range | their regret (geometric mean) |",
          "|---|---|---|---|---|---|"]
    for k in names:
        X = np.array([[c["x"] for c in P[k][s]["checkpoints"] if c["cost_target"] == 2240][0] for s in seeds])
        r = rec_at(P[k], 2240)
        on = X[:, 3] <= -1 + 1e-9
        L.append(f"| {k} | {int((X[:, 2] >= 1 - 1e-9).sum())} of 48 | {int(on.sum())} of 48 | {r[on].min():.2e} to "
                 f"{r[on].max():.2e} (median {np.median(r[on]):.2e}) | {X[~on, 3].min():.3f} to {X[~on, 3].max():.3f} | "
                 f"{geo(r[~on]):.2e} |")
    L.append("")

    # A6. the true function: is Manu noiseless, and which coordinate carries pKGFN's regret
    try:
        import torch

        torch.set_num_threads(1)
        from benchmarks.partial_kgfn import mcmc_batch as mb

        prob = mb.problem()

        def f(X):
            return mb.true_final(prob, torch.tensor(np.atleast_2d(np.asarray(X, float)), dtype=torch.double)).numpy()

        opt = np.array(jload(STEP3 / "optimum.json")["x"])
        Xe = np.array([e["X"][0] for s in seeds for e in E["(a)"][s]["history"][1:]])
        ye = np.array([e["y_final"][0] for s in seeds for e in E["(a)"][s]["history"][1:]])
        noise = float(np.abs(f(Xe) - ye).max())
        corner = opt.copy()
        corner[3] = -1.0
        Xp = np.array([[c["x"] for c in P["(a)"][s]["checkpoints"] if c["cost_target"] == 2240][0] for s in seeds])
        r_file = rec_at(P["(a)"], 2240)
        r_here = f_star - f(Xp)
        x4_fixed = Xp.copy()
        x4_fixed[:, 3] = opt[3]
        only_x4 = np.tile(opt, (len(seeds), 1))
        only_x4[:, 3] = Xp[:, 3]
        r_fixed, r_only = f_star - f(x4_fixed), f_star - f(only_x4)
        # EIFN's best evaluated point, where it is one of the 24 chosen points
        bx = []
        for s in seeds:
            h = E["(a)"][s]["history"]
            ys = np.array([e["y_final"][0] for e in h[1:]])
            if abs((f_star - ys.max()) - h[-1]["regret_best_observed"]) < 1e-12:
                bx.append(h[1 + int(ys.argmax())]["X"][0])
        bx = np.array(bx)
        bx_fixed = bx.copy()
        bx_fixed[:, 3] = opt[3]
        e_fixed = f_star - f(bx_fixed)
        L += ["### A6. The true function (the one section that imports the problem)", "",
              f"- **Manu is noiseless here.** The largest |true final node - recorded `y_final`| over EIFN (a)'s "
              f"{len(ye)} evaluations is {noise:.1e}, so the best evaluated value is a number the experimenter has. "
              f"f(optimum.json's x) - f* = {float(f(opt)[0]) - f_star:+.1e}.",
              f"- The optimum is at x = ({', '.join(f'{v:.3f}' for v in opt)}). The same point with x4 = -1 has regret "
              f"{f_star - float(f(corner)[0]):.2e} (published: 5.14e-4).",
              f"- pKGFN (a)'s recorded regrets are reproduced from its recorded `x` to {np.abs(r_file - r_here).max():.1e}.",
              f"- **pKGFN's regret is in x4.** Moving only x4 of each final recommendation to the optimum's "
              f"{opt[3]:.3f} leaves a regret of {geo(np.maximum(r_fixed, 0)):.2e} (geometric mean, floored at 1e-6; "
              f"median {np.median(r_fixed):.1e}, largest {r_fixed.max():.1e}) against {geo(r_file):.2e} as recommended. "
              f"The optimum with only x4 replaced by the recommended x4 has regret {geo(r_only):.2e}. EIFN's regret at "
              f"2240 is {geo(eifn_at(E['(a)'], 2240)):.2e}.",
              f"- EIFN (a)'s best evaluated point is one of its 24 chosen points on {len(bx)} of 48 seeds; its x4 is "
              f"{bx[:, 3].min():.3f} to {bx[:, 3].max():.3f} (median {np.median(bx[:, 3]):.3f}), on the bound on "
              f"{int((bx[:, 3] <= -1 + 1e-9).sum())}. With only its x4 moved to the optimum's, its regret is "
              f"{geo(np.maximum(e_fixed, 0)):.2e} (median {np.median(e_fixed):.1e}): in x1, x2 and x3 pKGFN's recommendation "
              "is the closer of the two.", ""]
    except Exception as exc:  # the rest of the file does not need the problem
        L += ["### A6. The true function", "", f"Skipped: importing the problem failed ({type(exc).__name__}: {exc}).", ""]


# ---------------------------------------------------------------------------
# B. finding 12
# ---------------------------------------------------------------------------


def section_b(L: list) -> None:
    arms = {"(a)": "pending", "(d)": "pending_point", "MAP": "pending_map"}
    H = {k: load_dir(FOLLOW / "c_lpbf" / "eifn" / "q1", v) for k, v in arms.items()}
    seeds = sorted(H["(a)"])
    fs = H["(a)"][0]["f_star"]

    def arr(k, key, sl=slice(None), first=False):
        return np.array([[(e[key][0] if first else e[key]) for e in H[k][s]["history"][sl]] for s in seeds])

    reg = {k: arr(k, "regret_best_observed") for k in arms}  # 48 x 25: after step b
    bf = {k: arr(k, "best_f", slice(1, None)) for k in arms}  # 48 x 24: the incumbent step b used
    nb = {k: arr(k, "best_noisy_observation") for k in arms}
    yt = {k: arr(k, "y_final_true", slice(1, None), first=True) for k in arms}
    before = {k: fs - reg[k][:, :24] for k in arms}  # the best true evaluated value before step b
    infl = {k: bf[k] - before[k] for k in arms}
    Lr = {k: lg(reg[k][:, 24]) for k in arms}

    L += ["## B. Finding 12: EIFN's plug-in incumbent on the LPBF network", "",
          "Files: `orc/results_followup/c_lpbf/eifn/q1/{pending,pending_point,pending_map}_seed{0..47}.json`. `best_f` in "
          "the record of step b is the incumbent that step used, so it is compared with the best true evaluated value "
          f"before the step (f* minus the previous record's `regret_best_observed`). f* = {fs:.5f}.", "",
          "### B1. The table's two rows from the files", "",
          "| | (a) | (d) | MAP | quoted |", "|---|---|---|---|---|",
          "| `best_f` minus the best true evaluated value, all 1,152 steps | "
          + " | ".join(f"{infl[k].mean():+.4f}" for k in arms) + " | +0.0006, +0.0037, +0.0100 |",
          "| share of steps with `best_f` above f* | " + " | ".join(f"{(bf[k] > fs).mean():.0%}" for k in arms)
          + " | 18%, 21%, 22% |",
          "| final regret, geometric mean | " + " | ".join(f"{geo(reg[k][:, 24]):.4f}" for k in arms)
          + " | 0.0020, 0.0031, 0.0098 |"]
    row = []
    for k in arms:
        m = infl[k].mean(1)
        lo, hi = boot_ci(m)
        row.append(f"{m.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")
    L += ["| the first row with a bootstrap interval over seeds (per-seed means) | " + " | ".join(row) + " | not in the audit |",
          "| share of steps with `best_f` above the best true evaluated value | "
          + " | ".join(f"{(infl[k] > 0).mean():.0%}" for k in arms) + " | not in the audit |",
          "| sd of `best_f` minus the best true evaluated value over steps | "
          + " | ".join(f"{infl[k].std():.4f}" for k in arms) + " | not in the audit |", ""]

    # B2. against the incumbent a noisy problem usually gets
    L += ["### B2. Is the best true evaluated value the right yardstick? The best noisy observation, for comparison", "",
          "Each record has `best_noisy_observation`, the largest objective of the noisy node observations so far: the "
          "incumbent of plain EI on observed values. Same steps, same yardstick:", "",
          "| | (a) | (d) | MAP |", "|---|---|---|---|",
          "| best noisy observation minus the best true evaluated value | "
          + " | ".join(f"{(nb[k][:, :24] - before[k]).mean():+.4f}" for k in arms) + " |",
          "| share of steps with the best noisy observation above f* | "
          + " | ".join(f"{(nb[k][:, :24] > fs).mean():.0%}" for k in arms) + " |",
          "| `best_f` minus the best noisy observation | "
          + " | ".join(f"{(bf[k] - nb[k][:, :24]).mean():+.4f}" for k in arms) + " |",
          "| correlation of `best_f` with the best noisy observation over steps | "
          + " | ".join(f"{np.corrcoef(bf[k].ravel(), nb[k][:, :24].ravel())[0, 1]:+.2f}" for k in arms) + " |",
          "| sd of a new point's noisy objective minus its true objective | "
          + " | ".join(f"{(arr(k, 'y_final', slice(1, None), first=True) - yt[k]).std():.3f}" for k in arms) + " |", ""]
    d1, m1 = bf["(d)"][:, 0] - bf["(a)"][:, 0], bf["MAP"][:, 0] - bf["(a)"][:, 0]
    h = group_diff(infl["(a)"][:, 0], np.arange(len(seeds)) < 24)
    shared = sum(reg["(a)"][i, 0] == reg["(d)"][i, 0] == reg["MAP"][i, 0] for i in range(len(seeds)))
    L += [f"Step 1 uses the shared starting data in every arm (the best true evaluated value before it is the same in the "
          f"three arms on {shared} of {len(seeds)} seeds): (d)'s `best_f` minus (a)'s is {d1.mean():+.4f} [{boot_ci(d1)[0]:+.4f}, "
          f"{boot_ci(d1)[1]:+.4f}] over the 48 seeds ({d1[:24].mean():+.4f} on seeds 0-23; quoted \"0.0015 to 0.003\"), "
          f"and MAP's minus (a)'s is {m1.mean():+.4f}. Step-1 `best_f` minus the best true evaluated value, seeds 0-23 "
          "against seeds 24-47: "
          + "; ".join(f"{k} {infl[k][:24, 0].mean():+.4f} against {infl[k][24:, 0].mean():+.4f}" for k in arms)
          + f" (the finding's first table row uses 24 starting states; for (a) the difference between the halves is "
          f"{h['obs']:+.4f} [{h['lo']:+.4f}, {h['hi']:+.4f}], permutation {peq(h['p'])}).", ""]

    # B3. the disproof attempt
    L += ["### B3. The split that \"tried to disprove that it matters\"", "",
          "d = log10 final regret (a) - log10 final regret (other arm), best evaluated point, split by whether the other "
          "arm's `best_f` was above f* at any step.", "",
          "| other arm | all 48 | never above | above at least once | above minus never | permutation p | smallest difference the split would detect (80% power) | the other arm's own final regret: never, above |",
          "|---|---|---|---|---|---|---|---|"]
    for o, quoted in (("(d)", "-0.26 [-0.41, -0.11] on 18 against -0.16 [-0.32, -0.01] on 30"), ("MAP", "-0.59 against -0.82")):
        ever = (bf[o] > fs).any(1)
        d = Lr["(a)"] - Lr[o]
        g = group_diff(d, ever)
        c0, c1 = boot_ci(d[~ever]), boot_ci(d[ever])
        L.append(f"| {o} | {d.mean():+.2f} [{boot_ci(d)[0]:+.2f}, {boot_ci(d)[1]:+.2f}] | {d[~ever].mean():+.2f} "
                 f"[{c0[0]:+.2f}, {c0[1]:+.2f}] (n = {int((~ever).sum())}) | {d[ever].mean():+.2f} [{c1[0]:+.2f}, {c1[1]:+.2f}] "
                 f"(n = {int(ever.sum())}) | {g['obs']:+.2f} [{g['lo']:+.2f}, {g['hi']:+.2f}] | {fp(g['p'])} | "
                 f"{2.8 * g['se']:.2f} | {geo(reg[o][~ever, 24]):.4f}, {geo(reg[o][ever, 24]):.4f} |")
        L.append(f"| quoted | | {quoted} | | | | | |")
    L += ["", "Correlation with d over the 48 seeds [bootstrap 95% interval], for five per-seed measures of the other arm's "
          "incumbent:", "",
          "| other arm | share of steps above f* (the audit's) | mean `best_f` minus best true value, all steps | the same, minus (a)'s | the same, steps 1-8 | step 1 only (shared data) | d predicted at zero mean inflation (least squares) |",
          "|---|---|---|---|---|---|---|"]
    for o in ("(d)", "MAP"):
        d = Lr["(a)"] - Lr[o]
        m = infl[o].mean(1)
        cs = [corr_ci((bf[o][:, 1:] > fs).mean(1), d), corr_ci(m, d), corr_ci(m - infl["(a)"].mean(1), d),
              corr_ci(infl[o][:, :8].mean(1), d), corr_ci(infl[o][:, 0], d)]
        slope, inter = np.polyfit(m, d, 1)
        L.append(f"| {o} | " + " | ".join(f"{r:+.2f} [{lo:+.2f}, {hi:+.2f}]" for r, lo, hi in cs)
                 + f" | {inter:+.2f} (all seeds: {d.mean():+.2f}) |")
    L += ["", "Quoted correlations with the share of steps above f*: +0.03 for (d), -0.23 for MAP.", "",
          "Picks that beat the best true evaluated value (steps 2-24), by whether `best_f` was above f* at that step, "
          "within bands of the regret before the step (the audit gives the pooled rates and calls them confounded with "
          "closeness):", "",
          "| arm | pooled: above f*, not above | regret before under 0.004 | 0.004 to 0.008 | 0.008 and over |",
          "|---|---|---|---|---|"]
    for k in arms:
        rb = reg[k][:, 1:24]
        improved, above = yt[k][:, 1:] > fs - rb, bf[k][:, 1:] > fs

        def cell(m):
            a1, a0 = improved[m & above], improved[m & ~above]
            return f"{int(a1.sum())} of {a1.size}, {int(a0.sum())} of {a0.size}"

        L.append(f"| {k} | {improved[above].mean():.1%} (n = {int(above.sum())}), {improved[~above].mean():.1%} "
                 f"(n = {int((~above).sum())}) | {cell(rb < 0.004)} | {cell((rb >= 0.004) & (rb < 0.008))} | {cell(rb >= 0.008)} |")
    L.append("")


# ---------------------------------------------------------------------------
# C. smaller points
# ---------------------------------------------------------------------------


def final(runs: dict[int, dict]) -> np.ndarray:
    assert all(r["history"][-1]["cost"] == 2240 for r in runs.values())
    return np.array([runs[s]["history"][-1]["regret_best_observed"] for s in sorted(runs)])


def without_largest(d: np.ndarray, k: int = 3) -> str:
    t = np.sort(d)[:-k]
    return f"{t.mean():+.2f}, {peq(flip_p(t))}"


def section_c(L: list) -> None:
    L += ["## C. Smaller points", "", "### C1. Fragile rows in issue 343", ""]
    a, m = load_dir(HD8 / "eifn" / "q1", "pending"), load_dir(HD8 / "eifn" / "q1", "pending_map")
    c = paired(final(m), final(a))
    raw = np.log10(final(m)) - np.log10(final(a))
    L += [f"- **20-input Manu, EIFN, MAP minus (a)** ({c['n']} seeds): {fmt(c)}, {c['x']:.1f}x, {peq(c['p'])}; largest "
          f"difference {c['dv'].max():+.2f} with the 1e-6 floor and {raw.max():+.2f} without it (seed "
          f"{int(raw.argmax())}: (a) ends at {final(a)[int(raw.argmax())]:.2e}, under the floor); MAP worse on "
          f"{c['b_better']} of {c['n']}; median {c['med']:+.2f}; without the three largest differences "
          f"{without_largest(c['dv'])}. Quoted: +0.90 [+0.28, +1.54], one seed at +5.18, 16 of 24, p = 0.08."]
    a, m = load_dir(HD8 / "pkgfn_rec" / "q1", "pending"), load_dir(HD8 / "pkgfn_rec" / "q1", "pending_map")
    c = paired(rec_at(m, 2240), rec_at(a, 2240))
    L += [f"- **20-input Manu, pKGFN, MAP minus (a)** ({c['n']} seeds): {fmt(c)}, {c['x']:.1f}x; MAP worse on "
          f"{c['b_better']} of {c['n']}; median {c['med']:+.2f}. Quoted: \"16 times\", 23 of 24."]
    for q, quoted in ((12, "+0.29, 27 of 48, median +0.08, p = 0.057 without three seeds"), (24, "solid")):
        p_, f_ = (load_dir(FOLLOW / "b_qlarge" / "eifn" / f"q{q}", n) for n in ("pending_local", "fantasy_local"))
        c = paired(final(p_), final(f_))
        L += [f"- **Item B, q = {q}, MC pending points minus fantasy models** ({c['n']} seeds): {fmt(c)}, {c['x']:.1f}x, "
              f"{peq(c['p'])}; fantasy better on {c['b_better']} of {c['n']}; median {c['med']:+.2f}; without the three "
              f"largest differences {without_largest(c['dv'])}. Quoted: {quoted}."]
    p_, f_ = (load_dir(STEP3 / "pkgfn_rec" / "q4", n) for n in ("pending", "fantasy"))
    c = paired(rec_at(p_, 2240), rec_at(f_, 2240))
    L += [f"- **Manu, pKGFN, q = 4, MC pending points minus fantasy models** ({c['n']} seeds): {fmt(c)}, {peq(c['p'])}; "
          f"median {c['med']:+.3f}; pending better on {c['a_better']}, fantasy on {c['b_better']}, "
          f"{int((np.abs(c['dv']) < 0.01).sum())} seeds within 0.01. Quoted: -0.12, median 0.00.", ""]

    L += ["### C2. Item D's \"level with (a)\": (a) minus (d) on Manu with more draws", ""]
    dd = {}
    for M in (32, 64):
        a, d = (load_dir(FOLLOW / f"d_m{M}" / "eifn" / "q1", n) for n in ("pending", "pending_point"))
        c = paired(final(a), final(d))
        dd[M] = c["dv"]
        L.append(f"- M = {M} ({c['n']} seeds): {fmt(c)}, {peq(c['p'])}; (a) better on {c['a_better']}, (d) on {c['b_better']}.")
    avg = (dd[32] + dd[64]) / 2
    L += [f"- The two averaged per seed: {avg.mean():+.2f} [{boot_ci(avg)[0]:+.2f}, {boot_ci(avg)[1]:+.2f}], "
          f"{peq(flip_p(avg))}; correlation of the two differences across seeds {np.corrcoef(dd[32], dd[64])[0, 1]:+.2f}.",
          "- Quoted: -0.20 (p = 0.21), -0.22 (p = 0.075), -0.21 (p = 0.035).", ""]

    L += ["### C3. Item E's \"default starts\" arm: `sample_around_best` minus default starts", "",
          "| q | against the first session's `pending` (as published) | against `pending_logmax` (like for like) | "
          "`pending_logmax` minus `pending` |", "|---|---|---|---|"]
    for q in (2, 4, 8):
        s_ = load_dir(FOLLOW / "e_sab" / "eifn" / f"q{q}", "pending_sab_s025")
        o_, n_ = (load_dir(STEP3 / "eifn" / f"q{q}", n) for n in ("pending", "pending_logmax"))
        co, cn, cx = paired(final(s_), final(o_)), paired(final(s_), final(n_)), paired(final(n_), final(o_))
        L.append(f"| {q} | {fmt(co)}, {10 ** -co['d']:.1f}x | {fmt(cn)}, {10 ** -cn['d']:.1f}x | {fmt(cx)} |")
    L += ["", "Quoted: published -1.09, -1.21, -0.65 (4.5x to 16x); like for like -1.00, -1.44, -0.83 (7x to 28x).", ""]

    L += ["### C4. The atomization-20 arm's budget axis (arithmetic only; its regrets were not recomputed)", ""]
    at = load_dir(PKL / "pk_lpbf" / "pkgfn" / "q1", "pending_atom20")
    fc, bud = Counter(r["full_cost"] for r in at.values()), Counter(r["budget"] for r in at.values())
    L += [f"- {len(at)} `pending_atom20` files record `full_cost` {dict(fc)} and `budget` {dict(bud)} (40 passes of 871); the "
          f"base arm's files record 1051 and 42040. At equal numbers of own full passes the atomization-20 arm has spent "
          f"{1 - 871 / 1051:.1%} less after the design (quoted 17%).", ""]

    L += ["### C5. Budget reading on Manu", "",
          "Cost of the state `pkgfn_rec` scores at the 2240 checkpoint, every pKGFN arm:", "",
          "| folder | q | arm | runs | smallest | median | largest | exactly 2240 |", "|---|---|---|---|---|---|---|---|"]
    lo, n_all = {"q up to 8": 2240, "q = 12 and 24": 2240}, 0
    for root in (STEP3, HD8):
        for qd in sorted((root / "pkgfn_rec").glob("q*"), key=lambda p: int(p.name[1:])):
            for name in sorted({re.sub(r"_seed\d+\.json$", "", f.name) for f in qd.glob("*_seed*.json")}):
                runs = load_dir(qd, name)
                ck = np.array([[c["cost"] for c in r["checkpoints"] if c["cost_target"] == 2240][0] for r in runs.values()])
                grp = "q up to 8" if int(qd.name[1:]) <= 8 else "q = 12 and 24"
                lo[grp], n_all = min(lo[grp], int(ck.min())), n_all + len(ck)
                L.append(f"| {root.name} | {qd.name[1:]} | {name} | {len(ck)} | {ck.min()} | {np.median(ck):.0f} | {ck.max()} | "
                         f"{int((ck == 2240).sum())} |")
    n_e, n_e2240 = 0, 0
    for root in (STEP3, HD8):
        for f in (root / "eifn").glob("q*/*_seed*.json"):
            n_e += 1
            n_e2240 += jload(f)["history"][-1]["cost"] == 2240
    L += ["", f"Over the {n_all} scored pKGFN runs the smallest scored cost is {lo['q up to 8']} for q up to 8 (quoted: between "
          f"2010 and 2240) and {lo['q = 12 and 24']} for q = 12 and 24, whose batches are large against what is left of the "
          f"budget. EIFN: {n_e2240} of {n_e} run files in the two folders end at exactly 2240.", ""]

    L += ["### C6. pKGFN's loop on the LPBF network starts a step whenever any budget is left", ""]
    long_ = load_dir(PKL / "pk_lpbf" / "pkgfn" / "q1", "pending_long")
    long4 = load_dir(PKL / "resume" / "pk_lpbf" / "pkgfn" / "q1", "pending_long4")
    merged = {**long_, **long4}
    over = np.array([merged[s]["history"][-1]["cost"] - merged[s]["budget"] for s in sorted(merged)])
    dl = load_dir(PKL / "pk_lpbf" / "pkgfn" / "q1", "pending_point_long")
    over_d = np.array([r["history"][-1]["cost"] - r["budget"] for r in dl.values()])
    L += [f"- pKGFN (a), 48 h cap: {len(long_)} `pending_long` files and {len(long4)} resumed `pending_long4` files, "
          f"{len(set(long_) & set(long4))} seeds in both, {len(merged)} seeds in all; none is marked truncated "
          f"({sum(bool(r.get('truncated')) for r in merged.values())}). Final cost minus the budget (42040): "
          f"{over.min():.0f} to {over.max():.0f}, median {np.median(over):.0f} (the two middle values are "
          f"{np.sort(over)[len(over) // 2 - 1]:.0f} and {np.sort(over)[len(over) // 2]:.0f}); past the budget on "
          f"{int((over > 0).sum())} of {len(over)}. Quoted: 1 to 272, median 73.",
          f"- pKGFN (d), 9 h cap ({len(dl)} files, {sum(bool(r.get('truncated')) for r in dl.values())} truncated): "
          f"{over_d.min():.0f} to {over_d.max():.0f}, median {np.median(over_d):.0f}; past the budget on "
          f"{int((over_d > 0).sum())}, exactly on it on {int((over_d == 0).sum())}.", ""]


def main() -> None:
    L = ["Independent recheck of AUDIT.md findings 8 and 12 and six of its smaller points, recomputed from the raw result "
         "files to try to disprove them; written by `audit/recheck_other.py`.", "",
         f"Statistics: final regret floored at {FLOOR:g}, log10, paired by seed; percentile bootstrap 95% intervals "
         f"({N_BOOT:,} resamples) and two-sided sign-flip p ({N_FLIP:,} flips), both with fixed seeds. Factors are ratios "
         "of geometric means.", ""]
    section_a(L)
    section_b(L)
    section_c(L)
    (HERE / "recheck_other_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
