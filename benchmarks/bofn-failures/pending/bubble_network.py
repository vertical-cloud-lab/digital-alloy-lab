"""The soft bubble inside the BOFN campaigns: how much a pending list changes each candidate's value.

Replays `pend_node` (and `viab_node_pend`) campaigns on the aluminum network (the campaigns are
deterministic, so the replay is the same run as in results/) and, every few iterations, scores the
whole candidate pool twice from the same Monte Carlo samples: with the pending runs' sampled bar
(what the strategy uses) and without it. For each candidate it records the ratio of the two values and its distance to the
nearest pending run in the print node's input space (P, v, f, g, q; posterior means), in the print
node's fitted length scales. It also records the pending runs' share of the Monte Carlo samples in
which they set the bar (their best sampled improvement), and, for viab_node_pend, how often the
viability model gates them off.

    python pending/bubble_network.py --seeds 0-7      # writes pending/bubble_network.json, figures/pending_bubble_network.png
    python pending/bubble_network.py --scenario edge --strategies viab_node_pend --seeds 0-5
                                                      # writes pending/bubble_network_edge.json (no figure)
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import torch

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
torch.set_num_threads(1)

from netload import load  # noqa: E402

net = load("al")
import policy as PO  # noqa: E402

EVERY = 5
RECORDS = []
_orig = PO.gated_ei


def _diag(fl, model, P, is_new, eps, best, it):
    if model.joint is None or it % EVERY:
        return
    with torch.no_grad():
        # the same Monte Carlo samples with and without the pending runs' bar, so the ratio is the pending effect alone
        g_with, g_without = _orig(fl, model, P, is_new, eps, best, it, want_both=True)
        Xp, miss = model.joint
        # distance to the nearest pending run in the print node's input space, in its length scales
        vals_c, inps_c = model._mean_path(P)
        vals_p, inps_p = model._mean_path(Xp)
        gp = model.network.gp["rho"]
        zc, zp = inps_c["rho"] / gp.ls, inps_p["rho"][miss["rho"]] / gp.ls
        dist = torch.cdist(zc, zp).min(-1).values if zp.shape[0] else torch.full((P.shape[0],), float("inf"))
        # how often the pending runs set the bar, and their gates
        e = eps
        vals, obj, vp, op = PO.joint_node_samples(fl, model.network, P[:1], {n: v[:1] for n, v in e.items()}, Xp, miss, model.eps_p)
        wp = PO._pending_gate(fl, model, Xp, vp) if model.vnode else torch.ones_like(op)
        ip = ((op - best).clamp_min(0) * wp).max(0).values
    ok = g_without > 1e-12
    RECORDS.append(dict(
        strategy=model.strategy, seed=SEED, it=it, n_pending=int(Xp.shape[0]), n_pool=int(P.shape[0]),
        ratio=(g_with[ok] / g_without[ok]).tolist(), dist=dist[ok].tolist(), new=is_new[ok].tolist(),
        chosen_with=int(g_with.argmax()), chosen_without=int(g_without.argmax()),
        same_choice=bool(int(g_with.argmax()) == int(g_without.argmax())),
        pend_bar_mean=float(ip.mean()), pend_bar_share=float((ip > 1e-6).double().mean()),
        gate_mean=float(wp.mean()) if model.vnode else None,
        ls_rho=[round(float(v), 4) for v in gp.ls],
    ))


def patched(fl, model, P, is_new, eps, best, it, chunk=8192, want_gates=False, want_both=False):
    _diag(fl, model, P, is_new, eps, best, it)
    return _orig(fl, model, P, is_new, eps, best, it, chunk=chunk, want_gates=want_gates, want_both=want_both)


PO.gated_ei = patched
SEED = 0


def main():
    global SEED
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="0-7")
    ap.add_argument("--strategies", nargs="+", default=["pend_node", "viab_node_pend"])
    ap.add_argument("--scenario", default="mixed", help="failure scenario of the aluminum (kappa = 1) cell")
    ap.add_argument("--plot-only", action="store_true", help="redo the summary and figure from bubble_network.json")
    a = ap.parse_args()
    global OUT
    OUT = HERE / ("bubble_network.json" if a.scenario == "mixed" else f"bubble_network_{a.scenario}.json")
    if a.plot_only:
        summarize(json.loads(OUT.read_text()), figure=a.scenario == "mixed")
        return
    lo, hi = (int(v) for v in a.seeds.split("-"))
    finals = {}
    for strategy in a.strategies:
        for SEED in range(lo, hi + 1):
            r = PO.run(net, strategy, a.scenario, 1.0, SEED)
            ref = ROOT / "results" / "al-k1" / a.scenario / f"{strategy}_s{SEED}.json"
            same = None
            if ref.exists():
                same = abs(json.loads(ref.read_text())["final_best"] - r["final_best"]) < 1e-12
            finals[f"{strategy}_s{SEED}"] = dict(final_best=r["final_best"], same_as_results=same)
            print(strategy, SEED, round(r["final_best"], 4), "same as results/:", same, flush=True)
    out = dict(scenario=a.scenario, every=EVERY, finals=finals, records=RECORDS)
    summarize(out, figure=a.scenario == "mixed")


OUT = HERE / "bubble_network.json"


def summarize(out, figure=True):
    recs = out["records"]
    for r in recs:  # 4 decimals is plenty for a ratio and a distance, and keeps the file small
        r["ratio"] = [round(v, 4) for v in r["ratio"]]
        r["dist"] = [round(v, 4) if np.isfinite(v) else None for v in r["dist"]]
    bins = [0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, np.inf]
    res = {}
    for strategy in sorted({r["strategy"] for r in recs}):
        R = [r for r in recs if r["strategy"] == strategy]
        d = np.concatenate([np.array([np.inf if v is None else v for v in r["dist"]]) for r in R])
        q = np.concatenate([np.array(r["ratio"]) for r in R])
        prof = []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (d >= b0) & (d < b1)
            if m.sum() >= 20:
                prof.append(dict(lo=b0, hi=b1 if np.isfinite(b1) else None, n=int(m.sum()), median=float(np.median(q[m])),
                                 q25=float(np.percentile(q[m], 25)), q75=float(np.percentile(q[m], 75))))
        by_np = []
        for r in R:
            far = np.array(r["ratio"])[np.array([np.inf if v is None else v for v in r["dist"]]) >= 3.0]
            by_np.append(dict(n_pending=r["n_pending"], far_median=float(np.median(far)) if far.size else None,
                              same_choice=r["same_choice"], gate_mean=r["gate_mean"], pend_bar_share=r["pend_bar_share"]))
        off = [r for r in R if r["gate_mean"] is None]
        on = [r for r in R if r["gate_mean"] is not None]
        res[strategy] = dict(profile=prof, by_iteration=by_np,
                             same_choice_share=float(np.mean([r["same_choice"] for r in R])),
                             # viab_node_pend: before and after the print's viability model switches on
                             model_off=dict(scored=len(off), changed=int(sum(not r["same_choice"] for r in off))),
                             model_on=dict(scored=len(on), changed=int(sum(not r["same_choice"] for r in on)),
                                           max_gate=max((r["gate_mean"] for r in on), default=None),
                                           mean_bar_share=float(np.mean([r["pend_bar_share"] for r in on])) if on else None))
    out["summary"] = res
    OUT.write_text(json.dumps(out))
    if figure:
        plot(out)
    for s, v in res.items():
        print(s, "choice unchanged in", round(100 * v["same_choice_share"]), "% of scored iterations;",
              "viability model off:", v["model_off"], "on:", v["model_on"])
        for p in v["profile"]:
            print(f"  d in [{p['lo']}, {p['hi']}): n={p['n']:6d} median ratio {p['median']:.3f} (IQR {p['q25']:.2f}-{p['q75']:.2f})")


def plot(out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    res = out["summary"]
    color = {"pend_node": "#f47230", "viab_node_pend": "#257de0"}
    label = {"pend_node": "pend_node (Dec 4 lists alone)", "viab_node_pend": "viab_node + the lists"}
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax = axes[0]
    for s, v in res.items():
        p = v["profile"]
        x = [(q["lo"] + (q["hi"] if q["hi"] is not None else 7.0)) / 2 for q in p]
        ax.plot(x, [q["median"] for q in p], "o-", color=color.get(s, "#666"), lw=2, ms=6, label=label.get(s, s))
        ax.fill_between(x, [q["q25"] for q in p], [q["q75"] for q in p], color=color.get(s, "#666"), alpha=0.15, lw=0)
    ax.axvline(0.78, color="#444444", lw=0.8, ls="--")
    ax.axvline(1.85, color="#444444", lw=0.8, ls=":")
    ax.text(0.80, 0.30, "BoTorch bubble,\nhalf strength\n(0.78 ℓ)", fontsize=7, color="#444444", ha="left")
    ax.text(1.88, 0.30, "90 % faded\n(1.85 ℓ)", fontsize=7, color="#444444", ha="left")
    ax.set_xlabel("candidate's distance to the nearest pending run,\nin the print node's length scales")
    ax.set_ylabel("candidate's value with the pending list / without")
    ax.set_title("the bubble in the aluminum campaigns (median, IQR)", fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax = axes[1]
    bins = [(0, 5), (5, 10), (10, 15), (15, 40)]
    xs = np.arange(len(bins))
    for k, (s, v) in enumerate(res.items()):
        b = v["by_iteration"]
        changed = [1 - np.mean([q["same_choice"] for q in b if lo <= q["n_pending"] < hi]) if any(lo <= q["n_pending"] < hi for q in b) else np.nan
                   for lo, hi in bins]
        ax.bar(xs + (k - 0.5) * 0.36, changed, width=0.34, color=color.get(s, "#666"), label=f"{label.get(s, s)}: decision changed")
        for xi, c in zip(xs + (k - 0.5) * 0.36, changed):
            if np.isfinite(c) and c < 0.005:
                ax.text(xi, 0.01, "0", ha="center", va="bottom", fontsize=8, color="#444444")
        if s == "pend_node":
            bar = [np.mean([q["pend_bar_share"] for q in b if lo <= q["n_pending"] < hi]) if any(lo <= q["n_pending"] < hi for q in b) else np.nan
                   for lo, hi in bins]
            ax.plot(xs, bar, "o-", color="#191919", lw=2, ms=6, label="pend_node: samples where a pending run sets the bar")
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{lo}-{hi - 1}" if hi < 40 else f"{lo}+" for lo, hi in bins])
    ax.set_xlabel("runs on the pending list")
    ax.set_ylabel("share")
    ax.set_title("pile-up: the list sets the bar as it grows", fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper left")
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    fig.tight_layout()
    path = ROOT / "figures" / "pending_bubble_network.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    main()
