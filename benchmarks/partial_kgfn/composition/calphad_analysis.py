"""What CALPHAD gets wrong on the CALPHAD-features problem, and how much composition matters.

For each accuracy level of ``lpbf_calphad``:

1. the optimum (``out/calphad_optimum_<level>.json``);
2. CALPHAD's choice: the composition a method would pick from CALPHAD's features alone, and the
   regret left once its atomization and process are tuned on the truth;
3. a random composition's regret (its best powder, atomization and process tuned);
4. the best regret reachable with only a seed's 16 starting powders (each powder as made, process
   tuned), for the three starting-set plans, 48 seeds;
5. grouped Sobol indices (composition, atomization, process) of the objective over the 13-input
   box, and of the best-process value over the powders;
6. the figure ``figures/calphad_vs_truth.png``.

Writes ``out/calphad_summary.json`` and ``out/calphad_tables.md``. Run from the repo root:
``python -m benchmarks.partial_kgfn.composition.calphad_analysis`` (about 10 minutes on 4 cores).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from benchmarks.partial_kgfn.composition import calphad_powders as CP
from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition.analyze import sobol_groups
from benchmarks.partial_kgfn.lpbf_problem import composition

HERE = Path(__file__).resolve().parent
OUT, FIG = HERE / "out", HERE / "figures"
LEVELS = [k for k in L.ACCURACY if k != "none"]
PG_COARSE = torch.stack(torch.meshgrid(torch.linspace(0, 1, 26), torch.linspace(0, 1, 11), torch.linspace(0, 1, 4),
                                       indexing="ij"), -1).reshape(-1, 3)


def random_compositions(n=1024, seed=7):
    rng = np.random.default_rng(seed)
    w = rng.random((n, 3)) + L.COMP_EPS
    return torch.tensor(w / w.sum(1, keepdims=True))


def composition_regrets(prob, f_star, C):
    """Regret of each composition's best powder (atomization and process on the grids)."""
    V = L.powder_values(prob.truth, C, L._AGRID).max(dim=1).values
    return (f_star - V).clamp_min(0.0)


def start_floor(prob, f_star, plan, seed):
    """Best regret with only the starting powders (each as made, process tuned), and its kind."""
    best = (np.inf, None)
    for p in CP.starting_set(plan, seed):
        a = p.atomization if p.atomization is not None else np.array(CP.vendor_atomization(prob.accuracy, tuple(p.composition)))
        v, _ = L.process_value(prob, p.composition, a, polish=False)
        if f_star - v < best[0]:
            best = (f_star - v, p)
    v, _ = L.process_value(prob, best[1].composition, best[1].atomization if best[1].atomization is not None
                           else np.array(CP.vendor_atomization(prob.accuracy, tuple(best[1].composition))))
    return max(f_star - v, 0.0), best[1].kind


def sobol_tables(prob):
    """Grouped Sobol indices over the 13-input box (objective) and over powders (best-process
    value, composition weights and atomization)."""
    def f_box(X):
        with torch.no_grad():
            return prob.objective_true(X).numpy()

    def f_powder(X5):
        return L.powder_values_rows(prob, composition(X5[:, :3]), X5[:, 3:5], pgrid=PG_COARSE).numpy()

    return {"box": sobol_groups(f_box, 13, n_log2=14), "powders": sobol_groups(f_powder, 5, n_log2=12, n_boot=100)}


def tern(c):
    c = np.asarray(c)
    return c[..., 1] + 0.5 * c[..., 2], np.sqrt(3) / 2 * c[..., 2]


def figure(summary, path, show_level):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, LogNorm
    from matplotlib.ticker import FuncFormatter, NullLocator

    blues = LinearSegmentedColormap.from_list("blues", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    ink, ink2 = "#191919", "#666666"
    G = L._simplex_grid(0.01)
    x, y = tern(G.numpy())
    fr_c, ss_c = L.calphad(G)
    prob = L.CalphadLPBFNetwork(show_level)
    fr_t, ss_t = prob.truth(G)
    err = L.error_scale(G)

    fig, axes = plt.subplots(2, 4, figsize=(17, 8.6))

    def simplex_axes(ax, title):
        ax.plot([0, 1, 0.5, 0], [0, 0, np.sqrt(3) / 2, 0], color=ink2, lw=0.8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10, color=ink, loc="left")
        ax.text(-0.03, -0.06, "1 eutectic\nformer", fontsize=7.5, color=ink2, ha="left", va="top")
        ax.text(1.03, -0.06, "2 solute", fontsize=7.5, color=ink2, ha="right", va="top")
        ax.text(0.46, np.sqrt(3) / 2 - 0.01, "3 exotic\naddition", fontsize=7.5, color=ink2, ha="right", va="top")

    fr_ticks, ss_ticks = [0.3, 0.5, 0.7, 0.9], [0.0, 0.25, 0.5, 0.75, 1.0]
    panels = [(axes[0, 0], fr_c, "a  CALPHAD's freezing range", (0.3, 1.0), fr_ticks),
              (axes[0, 1], fr_t, f"b  True freezing range ({show_level} error)", (0.3, 1.0), fr_ticks),
              (axes[0, 2], ss_c, "c  CALPHAD's strengthening", (0.0, 1.0), ss_ticks),
              (axes[0, 3], ss_t, f"d  True strengthening ({show_level} error)", (0.0, 1.0), ss_ticks)]
    for ax, v, title, (lo, hi), ticks in panels:
        simplex_axes(ax, title)
        cs = ax.tricontourf(x, y, v.numpy(), levels=np.linspace(lo, hi, 15), cmap=blues, extend="both")
        if title.startswith("b"):  # the error's scale depends on the exotic addition only
            ce = ax.tricontour(x, y, err.numpy(), levels=[0.3, 0.6, 0.9], colors=[ink2], linewidths=0.7,
                               linestyles="--")
            ax.clabel(ce, fmt="%.1f", fontsize=6.5, inline=True)
            ax.plot([], [], color=ink2, lw=0.7, ls="--", label="scale of CALPHAD's error")
        cb = fig.colorbar(cs, ax=ax, shrink=0.7, pad=0.02, ticks=ticks)
        cb.ax.tick_params(labelsize=7, colors=ink2)
    # crack onset (freezing range where cracking is half on) as a line on a and b
    for ax, v in ((axes[0, 0], fr_c), (axes[0, 1], fr_t)):
        ax.tricontour(x, y, v.numpy(), levels=[L.CRACK_FR], colors=["#ec4647"], linewidths=1.2)
    for ax in (axes[0, 0], axes[0, 1]):
        ax.plot([], [], color="#ec4647", lw=1.2, label="half the cracking sets in")
        ax.legend(loc="upper right", fontsize=7, frameon=False, bbox_to_anchor=(1.03, 1.0))

    norm = LogNorm(vmin=1e-3, vmax=0.3)
    C = L._simplex_grid(0.02)
    xc, yc = tern(C.numpy())
    for j, lvl in enumerate(LEVELS):
        ax = axes[1, j]
        s = summary["levels"][lvl]
        reg = np.array(s["composition_regret_grid"])
        simplex_axes(ax, f"{'efg'[j]}  Regret of each composition, {lvl} error")
        cs = ax.tricontourf(xc, yc, np.clip(reg, 1e-3, 0.3), levels=np.logspace(-3, np.log10(0.3), 16), cmap=blues.reversed(),
                            norm=norm)
        ox, oy = tern(s["optimum_composition"])
        cx, cy = tern(s["calphad_choice"]["composition"])
        ax.plot(ox, oy, marker="*", ms=13, color="#f47230", mec="white", mew=1.2, ls="none", label="true optimum")
        ax.plot(cx, cy, marker="X", ms=9, color=ink, mec="white", mew=1.0, ls="none", label="CALPHAD's choice")
        oem = np.stack([CP.OEM[k] for k in CP.OEM])
        ex, ey = tern(oem)
        ax.plot(ex, ey, marker="s", ms=5, color="#00b894", mec="white", mew=0.8, ls="none", label="OEM alloys")
        if j == 0:
            ax.legend(loc="upper right", fontsize=7, frameon=False, bbox_to_anchor=(1.03, 1.0))
        cb = fig.colorbar(cs, ax=ax, shrink=0.7, pad=0.02, ticks=[1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1],
                          format=FuncFormatter(lambda v, _: f"{v:g}"))
        cb.ax.yaxis.set_minor_locator(NullLocator())
        cb.ax.tick_params(labelsize=7, colors=ink2)
        cb.set_label("regret (darker is better)", fontsize=7, color=ink2)

    ax = axes[1, 3]
    rows = [("CALPHAD's choice", "#191919", lambda s: (s["calphad_choice"]["regret"],) * 3),
            ("best of the 16 starting powders (baseline, 48 seeds)", "#257de0",
             lambda s: tuple(s["start_floor"]["baseline"][k] for k in ("q10", "median", "q90"))),
            ("a random composition (1,024)", "#f47230",
             lambda s: tuple(s["random_composition"][k] for k in ("q10", "median", "q90")))]
    for i, (name, col, get) in enumerate(rows):
        for j, lvl in enumerate(LEVELS):
            lo, mid, hi = get(summary["levels"][lvl])
            xj = j + (i - 1) * 0.22
            ax.plot([xj, xj], [max(lo, 1e-4), max(hi, 1e-4)], color=col, lw=2, solid_capstyle="round")
            ax.plot(xj, max(mid, 1e-4), "o", ms=8, color=col, mec="white", mew=1.5, label=name if j == 0 else None)
    ax.set_yscale("log")
    ax.set_xticks(range(len(LEVELS)), [f"{lvl} error" for lvl in LEVELS], fontsize=8, color=ink2)
    ax.set_ylabel("regret with the best process (dot: median; bar: 10th-90th percentile)", fontsize=8, color=ink2)
    ax.tick_params(axis="y", labelsize=7, colors=ink2)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color="#efefef", lw=0.8)
    ax.set_title("h  What CALPHAD alone leaves", fontsize=10, color=ink, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.suptitle("Synthetic LPBF problem: CALPHAD as free features that are wrong in places (no real alloy data)",
                 fontsize=11, color=ink, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=48)
    ap.add_argument("--show", default="medium")
    ap.add_argument("--no-sobol", action="store_true")
    ap.add_argument("--figure-only", action="store_true", help="redraw the figure from out/calphad_summary.json")
    args = ap.parse_args(argv)
    if args.figure_only:
        figure(json.loads((OUT / "calphad_summary.json").read_text()), FIG / "calphad_vs_truth.png", args.show)
        return
    torch.set_num_threads(4)
    summary = {"levels": {}, "settings": {"accuracy": L.ACCURACY, "crack": L.CRACK, "strength": L.STRENGTH,
                                          "packing": L.PACKING, "error_min": L.ERROR_MIN, "exotic_full": L.EXOTIC_FULL,
                                          "bias": L.BIAS, "seeds": args.seeds}}
    Crand = random_compositions()
    Cgrid = L._simplex_grid(0.02)
    c_cal = torch.tensor(L.calphad_choice(L.CalphadLPBFNetwork("none"), step=0.025)["composition"])
    for lvl in ["none"] + LEVELS:
        prob = L.CalphadLPBFNetwork(lvl)
        opt = L.optimum(prob, OUT / f"calphad_optimum_{lvl}.json", step=0.025)
        f_star = opt["f"]
        v_cal, x_cal = L.composition_value(prob, c_cal)
        s = {"f_star": f_star, "optimum_composition": opt["composition"],
             "calphad_choice": {"composition": c_cal.tolist(), "regret": max(f_star - v_cal, 0.0), "x": x_cal.tolist()}}
        rr = composition_regrets(prob, f_star, Crand).numpy()
        s["random_composition"] = {"median": float(np.median(rr)), "q10": float(np.quantile(rr, 0.1)),
                                   "q90": float(np.quantile(rr, 0.9)), "share_below_calphad": float((rr < s["calphad_choice"]["regret"]).mean())}
        s["composition_regret_grid"] = composition_regrets(prob, f_star, Cgrid).tolist()
        s["start_floor"] = {}
        for plan in CP.PLANS:
            fl = [start_floor(prob, f_star, plan, seed) for seed in range(args.seeds)]
            regs = np.array([r for r, _ in fl])
            kinds = [k for _, k in fl]
            s["start_floor"][plan] = {"median": float(np.median(regs)), "q10": float(np.quantile(regs, 0.1)),
                                      "q90": float(np.quantile(regs, 0.9)), "per_seed": regs.tolist(),
                                      "best_kind": {k: kinds.count(k) for k in CP.KINDS}}
        if not args.no_sobol:
            s["sobol"] = sobol_tables(prob)
        summary["levels"][lvl] = s
        print(lvl, f"f* {f_star:.4f}", f"calphad choice {s['calphad_choice']['regret'] * 1e3:.2f}e-3",
              f"random median {s['random_composition']['median'] * 1e3:.1f}e-3",
              f"baseline floor {s['start_floor']['baseline']['median'] * 1e3:.2f}e-3", flush=True)
    OUT.mkdir(exist_ok=True)
    (OUT / "calphad_summary.json").write_text(json.dumps(summary))
    write_tables(summary)
    FIG.mkdir(exist_ok=True)
    figure(summary, FIG / "calphad_vs_truth.png", args.show)


def write_tables(summary):
    e3 = lambda v: f"{v * 1e3:.2f}"  # noqa: E731
    lines = ["# CALPHAD-features problem: tables (`calphad_analysis.py`)", "",
             "Regrets x 1e-3, on the noiseless network. Starting-set floors: median [10th, 90th percentile] over "
             f"{summary['settings']['seeds']} seeds.", "",
             "| error level | amplitude | optimum | its composition | CALPHAD's choice: regret | random composition: median [10th, 90th] | "
             "random compositions below CALPHAD's choice | best starting powder: baseline | balanced | discovery |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for lvl, s in summary["levels"].items():
        fl = s["start_floor"]
        cell = lambda p: f"{e3(fl[p]['median'])} [{e3(fl[p]['q10'])}, {e3(fl[p]['q90'])}]"  # noqa: E731
        rc = s["random_composition"]
        lines.append(f"| {lvl} | {summary['settings']['accuracy'][lvl]} | {s['f_star']:.4f} | "
                     f"{', '.join(f'{v:.3f}' for v in s['optimum_composition'])} | {e3(s['calphad_choice']['regret'])} | "
                     f"{e3(rc['median'])} [{e3(rc['q10'])}, {e3(rc['q90'])}] | {100 * rc['share_below_calphad']:.1f}% | "
                     f"{cell('baseline')} | {cell('balanced')} | {cell('discovery')} |")
    lines += ["", "**Which kind of starting powder is the best of a seed's 16** (baseline plan, seeds):", "",
              "| error level | " + " | ".join(CP.KINDS) + " |", "|---|" + "---|" * len(CP.KINDS)]
    for lvl, s in summary["levels"].items():
        bk = s["start_floor"]["baseline"]["best_kind"]
        lines.append(f"| {lvl} | " + " | ".join(str(bk.get(k, 0)) for k in CP.KINDS) + " |")
    if all("sobol" in s for s in summary["levels"].values()):
        lines += ["", "**Grouped Sobol indices, total effect [95% bootstrap interval]** (first-order in parentheses):", "",
                  "| error level | box: composition | box: atomization | box: process | powders: composition | powders: atomization |",
                  "|---|---|---|---|---|---|"]
        for lvl, s in summary["levels"].items():
            b, p = s["sobol"]["box"], s["sobol"]["powders"]
            cell = lambda d, g: f"{d[g]['total']:.3f} [{d[g]['total_ci'][0]:.3f}, {d[g]['total_ci'][1]:.3f}] ({d[g]['first']:.3f})"  # noqa: E731
            lines.append(f"| {lvl} | {cell(b, 'composition')} | {cell(b, 'atomization')} | {cell(b, 'process')} | "
                         f"{cell(p, 'composition')} | {cell(p, 'atomization')} |")
    (OUT / "calphad_tables.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
