"""Analysis of the Dec 4 follow-up runs (issue #274): abandoned runs as per-stage pending points.

Reads results/<cell>/<scenario>/<strategy>_s<seed>.json (the Nov 26 runs and the new ones, matched by
seed) and, if present, pending/rerun/ (keep and viab_node re-run with the failed-row log, used for the
spacing of failures and as a check that the policy edits left the Nov 26 strategies unchanged).

Writes pending/tables_pending.md, pending/summary_pending.json, figures/pending_results.png and
figures/pending_spacing.png.

    python pending/analyze_pending.py
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import analyze as A  # noqa: E402  (the Nov 26 helpers: load, pct, paired, holm, boot_ci)

CELLS = [("al-k1", "mixed"), ("al-k0", "mixed"), ("cu-toy-k1", "mixed"), ("cu-phys-k1", "mixed"), ("al-k1", "edge"), ("al-k1", "mislabel")]
MAIN = CELLS[:4]
CELL_NAME = {("al-k1", "mixed"): "Al, κ=1", ("al-k0", "mixed"): "Al, κ=0", ("cu-toy-k1", "mixed"): "Cu, hand-written",
             ("cu-phys-k1", "mixed"): "Cu, physics", ("al-k1", "edge"): "Al κ=1, boundary at the optimum (edge)",
             ("al-k1", "mislabel"): "Al κ=1, 30 % mislabelled"}
STRATS = ["nofail", "drop", "abandon", "partial", "partial_joint", "keep", "pend_node", "impute", "impute_extreme", "viab_x", "viab_node", "viab_node_mc",
          "viab_node_pend", "viab_node_pend3"]
NEW = ("pend_node", "viab_node_pend", "partial_joint", "viab_node_pend3", "viab_node_mc")
LABEL = {
    "nofail": "no failures (reference)",
    "drop": "drop: all FAILED",
    "abandon": "abandon: all ABANDONED (believer)",
    "partial": "partial: Ax ≥ 1.2.4 (believer)",
    "partial_joint": "partial, joint X_pending",
    "keep": "keep: partial data, nothing pending",
    "pend_node": "pend_node: the Dec 4 lean",
    "impute": "impute the worst value seen",
    "impute_extreme": "impute far below the worst (a made-up penalty)",
    "viab_x": "viab_x: Ax 1.3 AddExecutionViability",
    "viab_node": "viab_node: node-level viability",
    "viab_node_pend": "viab_node + the Dec 4 lists",
    "viab_node_pend3": "viab_node + the lists until it switches on",
    "viab_node_mc": "viab_node, other random numbers (control)",
}
FAMILY = {"nofail": "ref", "drop": "none", "abandon": "none", "partial": "none", "partial_joint": "none", "keep": "none", "pend_node": "none",
          "impute": "impute", "impute_extreme": "impute", "viab_x": "viab", "viab_node": "viab", "viab_node_pend": "viab", "viab_node_pend3": "viab", "viab_node_mc": "viab"}
COLOR = {"none": "#f47230", "impute": "#00b894", "viab": "#257de0", "ref": "#8c8c8c"}
# the comparisons that answer the Dec 4 question (a - b)
CONTRASTS = [
    ("pend_node", "keep", "what the lists add, with no failure model"),
    ("pend_node", "viab_node", "the lists instead of a failure model"),
    ("pend_node", "impute", "the lists instead of worst-value imputation"),
    ("pend_node", "impute_extreme", "the lists instead of a made-up penalty far below the worst"),
    ("viab_node_pend", "viab_node", "the lists on top of node-level viability"),
    ("partial_joint", "partial", "joint X_pending vs the Nov 26 believer (Ax ≥ 1.2.4)"),
    ("viab_node_pend3", "viab_node", "the lists only until the viability model switches on"),
    ("viab_node_mc", "viab_node", "control: the same strategy on other random numbers"),
]
GATE_NODE = {"al": ("L", "rho", ["P", "v", "f", "g", "q"]), "cu": ("M", "rho_m", ["P", "v", "f", "g", "h", "q", "ρ_u"])}
R50, R90 = 0.78, 1.85  # bubble radii from bubble.py (RBF, z = +1), in length scales


def load_all():
    runs = A.load()
    rerun = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    base = HERE / "rerun"
    if base.exists():
        for p in base.glob("*/*/*_s*.json"):
            cell, scen = p.parts[-3], p.parts[-2]
            strat, seed = p.stem.rsplit("_s", 1)
            rerun[cell][scen][strat][int(seed)] = json.loads(p.read_text())
    return runs, rerun


def se(v):
    v = np.asarray(v, float)
    return float(v.std(ddof=1) / math.sqrt(len(v))) if len(v) > 1 else float("nan")


def cell_table(runs, cell, scen):
    R = runs[cell][scen]
    rows = {}
    for st in STRATS:
        if st not in R or not R[st]:
            continue
        seeds = sorted(R[st])
        v = [A.pct(R[st][s], cell, 100_000) for s in seeds]
        v50 = [A.pct(R[st][s], cell, 50_000) for s in seeds]
        inf = [R[st][s].get("input_failures", 0) for s in seeds]
        rep = [R[st][s].get("repeat_input_failures", 0) for s in seeds]
        sf = [R[st][s].get("spent_on_failed_stages", 0.0) / 1000 for s in seeds]
        rows[st] = dict(n=len(seeds), pct=float(np.mean(v)), se=se(v), pct50=float(np.mean(v50)), se50=se(v50),
                        input_failures=float(np.mean(inf)), repeats=float(np.mean(rep)), spent_failed_k=float(np.mean(sf)),
                        scores={s: x for s, x in zip(seeds, v)})
    return rows


def contrasts(tab, cell, scen):
    out = []
    for a, b, what in CONTRASTS:
        if a in tab and b in tab:
            r = A.paired(tab[a]["scores"], tab[b]["scores"])
            out.append(dict(a=a, b=b, what=what, **r))
    if out:
        adj = A.holm([o["p"] for o in out])
        for o, h in zip(out, adj):
            o["holm"] = h
    return out


def pooled(tabs):
    """Each contrast pooled over the four main cells: seed-matched differences, Wilcoxon, bootstrap CI."""
    out = []
    for a, b, what in CONTRASTS:
        d = []
        for key in MAIN:
            t = tabs.get(key, {})
            if a in t and b in t:
                common = sorted(set(t[a]["scores"]) & set(t[b]["scores"]))
                d += [t[a]["scores"][s] - t[b]["scores"][s] for s in common]
        if len(d) < 5:
            continue
        d = np.array(d)
        p = float(wilcoxon(d).pvalue) if np.any(np.abs(d) > 1e-9) else 1.0
        lo, hi = A.boot_ci(d)
        out.append(dict(a=a, b=b, what=what, n=len(d), mean=float(d.mean()), ci=(lo, hi), wins=int((d > 1e-9).sum()),
                        losses=int((d < -1e-9).sum()), p=p))
    adj = A.holm([o["p"] for o in out]) if out else []
    for o, h in zip(out, adj):
        o["holm"] = h
    return out


# --------------------------------------------------------------------------- length scales and spacing
def family_of(cell):
    return "al" if cell.startswith("al") else "cu"


def ls_table(runs, rerun):
    """Median fitted length scales of the print / Mines node over the new runs, at iterations 10, 20, 30."""
    out = {}
    for cell, scen in MAIN:
        fam = family_of(cell)
        st_, node, names = GATE_NODE[fam]
        L = defaultdict(list)
        for strat in ("pend_node", "viab_node_pend", "partial_joint"):
            for r in runs[cell][scen].get(strat, {}).values():
                for it in (10, 20, 30):
                    if it < len(r["curve"]) and "ls" in r["curve"][it]:
                        L[it].append(r["curve"][it]["ls"][node])
        out[f"{cell}/{scen}"] = {"node": node, "inputs": names,
                                 **{str(it): np.median(np.array(v), 0).round(3).tolist() for it, v in L.items() if v}}
    return out


def spacing(r, fam, same_powder=False):
    """For each input-labelled, non-precondition failure of the gated stage after the first: the distance
    to the nearest earlier one in that node's input space, in the length scales fitted when it was chosen.
    With same_powder, instead: 1 if an earlier failure used the same powder (identical non-process inputs,
    i.e. a reprint of a lot that already failed), else 0."""
    st_, node, _ = GATE_NODE[fam]
    rows = [f for f in r.get("failed_rows", []) if f["stage"] == st_ and f["label"] == "input" and not f["pre"] and f["z"]]
    out = []
    for k in range(1, len(rows)):
        it = rows[k]["trial"] + 1
        if it >= len(r["curve"]) or "ls" not in r["curve"][it]:
            continue
        zk = np.array(rows[k]["z"])
        prev = np.array([f["z"] for f in rows[:k]])
        if same_powder:  # the powder's inputs: CALPHAD outputs and q (aluminum f, g, q; copper f, g, h, q)
            hi = 5 if fam == "al" else 6
            out.append(float(np.any(np.all(np.abs(prev[:, 2:hi] - zk[2:hi]) < 1e-6, axis=-1))))
            continue
        ls = np.array(r["curve"][it]["ls"][node])
        d = np.sqrt((((prev - zk) / ls) ** 2).sum(-1)).min()
        out.append(float(d))
    return out


def spacing_table(runs, rerun):
    out = {}
    for cell, scen in [("al-k1", "mixed"), ("al-k1", "edge"), ("cu-toy-k1", "mixed")]:
        fam = family_of(cell)
        res = {}
        for strat in ("keep", "pend_node", "viab_node", "viab_node_pend", "partial_joint"):
            src = rerun[cell][scen].get(strat) or runs[cell][scen].get(strat, {})
            ds, sp = [], []
            for r in src.values():
                ds += spacing(r, fam)
                sp += spacing(r, fam, same_powder=True)
            if ds:
                ds = np.array(ds)
                res[strat] = dict(n=int(ds.size), median=float(np.median(ds)), share_same_powder=float(np.mean(sp)),
                                  share_lt_r50=float((ds < R50).mean()),
                                  share_r50_r90=float(((ds >= R50) & (ds < R90)).mean()), share_ge_r90=float((ds >= R90).mean()),
                                  share_lt_0_1=float((ds < 0.1).mean()), values=ds.round(4).tolist())
        out[f"{cell}/{scen}"] = res
    return out


def rerun_check(runs, rerun):
    """The re-runs of Nov 26 strategies with the edited policy.py: same final best on every seed?"""
    out = {}
    for cell in rerun:
        for scen in rerun[cell]:
            for strat, R in rerun[cell][scen].items():
                old = runs[cell][scen].get(strat, {})
                common = sorted(set(R) & set(old))
                diff = [abs(R[s]["final_best"] - old[s]["final_best"]) for s in common]
                same_curve = [len(R[s]["curve"]) == len(old[s]["curve"]) and all(abs(a["spent"] - b["spent"]) < 1e-9 for a, b in zip(R[s]["curve"], old[s]["curve"])) for s in common]
                out[f"{cell}/{scen}/{strat}"] = dict(n=len(common), max_abs_diff=float(max(diff)) if diff else None, identical_curves=int(sum(same_curve)))
    return out


# --------------------------------------------------------------------------- output
def fmt_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def write_tables(tabs, cons, pool, lst, spc, chk):
    L = ["# Dec 4 follow-up: tables", "",
         "Best alloy demonstrated after $100k (and $50k), % of the optimum, mean ± SE over seeds; mean input-caused "
         "failures, repeats (an input-caused failure within 0.1 of an earlier one in scaled x) and spend on failed "
         "stages per campaign. **Bold**: the strategies added for the Dec 4 question. The other rows are the Nov 26 runs "
         "(same seeds, same failure draws).", ""]
    for key in CELLS:
        t = tabs.get(key)
        if not t:
            continue
        L += [f"## {CELL_NAME[key]} (`{key[0]}/{key[1]}`)", "",
              "| Strategy | n | $100k | $50k | input-caused failures | repeats | spent on failed stages |", "|---|---|---|---|---|---|---|"]
        for st in STRATS:
            if st in t:
                r = t[st]
                name = f"**{LABEL[st]}**" if st in NEW else LABEL[st]
                L.append(f"| {name} | {r['n']} | {r['pct']:.1f} ± {r['se']:.1f} | {r['pct50']:.1f} ± {r['se50']:.1f} | "
                         f"{r['input_failures']:.1f} | {r['repeats']:.1f} | ${r['spent_failed_k']:.0f}k |")
        c = cons.get(key, [])
        if c:
            L += ["", "| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |", "|---|---|---|---|---|---|---|"]
            for o in c:
                L.append(f"| `{o['a']}` − `{o['b']}`: {o['what']} | {o['n']} | {o['mean']:+.1f} | {o['ci'][0]:+.1f} to {o['ci'][1]:+.1f} | "
                         f"{o['wins']} / {o['losses']} | {fmt_p(o['p'])} | {fmt_p(o['holm'])} |")
        L.append("")
    if pool:
        L += ["## Pooled over the four main cells (mixed scenario)", "",
              "| Paired comparison (a − b) | n | mean, points | 90 % CI | wins / losses | p | Holm |", "|---|---|---|---|---|---|---|"]
        for o in pool:
            L.append(f"| `{o['a']}` − `{o['b']}`: {o['what']} | {o['n']} | {o['mean']:+.1f} | {o['ci'][0]:+.1f} to {o['ci'][1]:+.1f} | "
                     f"{o['wins']} / {o['losses']} | {fmt_p(o['p'])} | {fmt_p(o['holm'])} |")
        L.append("")
    if lst:
        L += ["## Fitted length scales of the print / Mines node", "",
              "Median over the new runs, in the node's own input units (each input scaled to about [0, 1]); a pending point's "
              f"bubble reaches about {R50} of these to half strength and {R90} to 90 % (`bubble.py`, RBF).", ""]
        for k, v in lst.items():
            its = [it for it in ("10", "20", "30") if it in v]
            L += [f"**{k}**, node `{v['node']}`", "", "| iteration | " + " | ".join(v["inputs"]) + " |", "|---|" + "---|" * len(v["inputs"])]
            for it in its:
                L.append(f"| {it} | " + " | ".join(f"{x:.3f}" for x in v[it]) + " |")
            L.append("")
    if spc:
        L += ["## How far apart successive failures land", "",
              "For each input-caused failure of the print (Al) or Mines session (Cu) after the first: the distance to the nearest "
              "earlier one in that node's input space, in the length scales fitted when it was chosen. "
              f"Inside {R50} ℓ the pending bubble is above half strength; beyond {R90} ℓ it has faded to under 10 %.", "",
              "| Cell | Strategy | failures | median distance (ℓ) | < 0.1 ℓ | < r50 | r50 to r90 | ≥ r90 | reprint of a powder that already failed |", "|---|---|---|---|---|---|---|---|---|"]
        for k, res in spc.items():
            for st, r in res.items():
                L.append(f"| {k} | {st} | {r['n']} | {r['median']:.2f} | {100 * r['share_lt_0_1']:.0f} % | {100 * r['share_lt_r50']:.0f} % | "
                         f"{100 * r['share_r50_r90']:.0f} % | {100 * r['share_ge_r90']:.0f} % | {100 * r['share_same_powder']:.0f} % |")
        L.append("")
    if chk:
        L += ["## Check: Nov 26 strategies re-run with the edited `policy.py`", "", "| run set | seeds | identical spend curves | max |Δ final best| |", "|---|---|---|---|"]
        for k, v in chk.items():
            L.append(f"| {k} | {v['n']} | {v['identical_curves']} | {v['max_abs_diff']} |")
        L.append("")
    (HERE / "tables_pending.md").write_text("\n".join(L))


def plot_results(tabs):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    keys = [k for k in CELLS if k in tabs]
    fig, axes = plt.subplots(1, len(keys), figsize=(3.1 * len(keys) + 2.6, 4.9), sharey=True)
    axes = np.atleast_1d(axes)
    ys = {st: i for i, st in enumerate(reversed(STRATS))}
    for ax, key in zip(axes, keys):
        t = tabs[key]
        for st in STRATS:
            if st not in t:
                continue
            r = t[st]
            c = COLOR[FAMILY[st]]
            new = st in NEW
            ax.errorbar(r["pct"], ys[st], xerr=r["se"], fmt="o" if new else "o", ms=8 if new else 6,
                        mfc=c if new else "white", mec=c, mew=2, ecolor=c, elinewidth=2 if new else 1.2, capsize=0, zorder=3)
        if "viab_node" in t:
            ax.axvline(t["viab_node"]["pct"], color=COLOR["viab"], lw=0.8, ls=":", zorder=1)
        ax.set_title(CELL_NAME[key], fontsize=9)
        ax.grid(axis="x", alpha=0.3)
        ax.set_xlim(0, 100)
        ax.set_xlabel("% of optimum at $100k")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_yticks([ys[st] for st in STRATS])
    labels = [LABEL[st] for st in STRATS]
    axes[0].set_yticklabels(labels, fontsize=8)
    for tl, st in zip(axes[0].get_yticklabels(), STRATS):
        if st in NEW:
            tl.set_fontweight("bold")
    from matplotlib.lines import Line2D

    handles = [Line2D([], [], marker="o", ls="", mfc=COLOR["none"], mec=COLOR["none"], ms=7, label="no failure model"),
               Line2D([], [], marker="o", ls="", mfc=COLOR["impute"], mec=COLOR["impute"], ms=7, label="imputation"),
               Line2D([], [], marker="o", ls="", mfc=COLOR["viab"], mec=COLOR["viab"], ms=7, label="viability model"),
               Line2D([], [], marker="o", ls="", mfc=COLOR["ref"], mec=COLOR["ref"], ms=7, label="no failures"),
               Line2D([], [], marker="o", ls="", mfc="white", mec="#444444", mew=2, ms=6, label="Nov 26 runs (open)"),
               Line2D([], [], marker="o", ls="", mfc="#444444", mec="#444444", ms=8, label="added Dec 5 (filled, bold)")]
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out = ROOT / "figures" / "pending_results.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("wrote", out)


def plot_spacing(spc):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    show = [("keep", "keep: nothing pending", "#8c8c8c"), ("pend_node", "pend_node: Dec 4 lists, joint X_pending", "#f47230"),
            ("viab_node", "viab_node: node-level viability", "#257de0")]
    keys = [k for k in spc if spc[k]]
    if not keys:
        return
    fig, axes = plt.subplots(1, len(keys), figsize=(4.6 * len(keys), 4.0), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, k in zip(axes, keys):
        for st, lab, c in show:
            r = spc[k].get(st)
            if not r:
                continue
            v = np.sort(np.array(r["values"]))
            v = np.clip(v, 1e-3, None)
            ax.step(v, np.arange(1, v.size + 1) / v.size, where="post", color=c, lw=2, label=f"{lab} (n={v.size})")
        ax.axvspan(1e-3, R50, color="#f47230", alpha=0.07, lw=0)
        ax.axvline(R50, color="#444444", lw=0.8, ls="--")
        ax.axvline(R90, color="#444444", lw=0.8, ls=":")
        ax.text(R50, 1.02, "bubble at half\nstrength", fontsize=7, ha="center", va="bottom")
        ax.text(R90, 1.02, "90 %\nrecovered", fontsize=7, ha="center", va="bottom")
        ax.set_xscale("log")
        ax.set_xlim(1e-2, 30)
        ax.set_ylim(0, 1.15)
        ax.set_title(k, fontsize=9, pad=24)
        ax.set_xlabel("distance to the nearest earlier failure,\nin the failing node's length scales")
        ax.grid(alpha=0.3)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("share of input-caused failures (cumulative)")
    axes[0].legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    out = ROOT / "figures" / "pending_spacing.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("wrote", out)


def main():
    runs, rerun = load_all()
    tabs, cons = {}, {}
    for key in CELLS:
        if key[0] in runs and key[1] in runs[key[0]]:
            tabs[key] = cell_table(runs, *key)
            cons[key] = contrasts(tabs[key], *key)
    pool = pooled(tabs)
    lst = ls_table(runs, rerun)
    spc = spacing_table(runs, rerun)
    chk = rerun_check(runs, rerun)
    write_tables(tabs, cons, pool, lst, spc, chk)
    summary = dict(
        cells={f"{k[0]}/{k[1]}": {st: {kk: vv for kk, vv in r.items() if kk != "scores"} for st, r in t.items()} for k, t in tabs.items()},
        contrasts={f"{k[0]}/{k[1]}": v for k, v in cons.items()}, pooled=pool, length_scales=lst,
        spacing={k: {st: {kk: vv for kk, vv in r.items() if kk != "values"} for st, r in v.items()} for k, v in spc.items()},
        rerun_check=chk)
    (HERE / "summary_pending.json").write_text(json.dumps(summary, indent=1))
    plot_results(tabs)
    plot_spacing(spc)
    for k, t in tabs.items():
        print(k, {st: (round(r["pct"], 1), r["n"]) for st, r in t.items() if st in NEW or st in ("keep", "partial", "viab_node", "impute")})
    for o in pool:
        print("pooled", o["a"], "-", o["b"], round(o["mean"], 1), [round(x, 1) for x in o["ci"]], o["wins"], o["losses"], fmt_p(o["p"]), fmt_p(o["holm"]))


if __name__ == "__main__":
    main()
