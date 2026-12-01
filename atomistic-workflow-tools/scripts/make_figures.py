"""Figures for the write-up. Static PNGs, light surface.

Colour roles: blue marks what the universal potentials computed here, orange a
second computed series, grey the references (DFT, assessed CALPHAD). Every
value drawn is also in a table in README.md.

Usage: python make_figures.py --results ../results --out ../figures
"""
import argparse
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker  # noqa: F401
import numpy as np

BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": False, "figure.facecolor": "white", "axes.facecolor": "white",
    "legend.frameon": False, "legend.fontsize": 9,
})


def hbar(ax, labels, values, colors, unit, rows, fmt="{:.0f}"):
    """Thin horizontal bars from a zero baseline, a value beside each bar.

    `rows` is the row count of the tallest panel in the figure, so bars keep
    one thickness across panels.
    """
    y = np.arange(len(labels))[::-1] + (rows - len(labels))
    ax.barh(y, values, height=0.36, color=colors, linewidth=0)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.axvline(0, color=AXIS, linewidth=1)
    lo, hi = min(0.0, min(values)), max(values)
    span = hi - lo
    ax.set_xlim(lo - (0.16 * span if lo < 0 else 0), hi + 0.14 * span)
    ax.set_ylim(-0.6, rows - 0.4)
    for yi, v in zip(y, values):
        ha, off = ("left", 0.015 * span) if v >= 0 else ("right", -0.015 * span)
        shown = np.sign(v) * np.floor(abs(v) + 0.5)  # round half away from zero, as the tables do
        ax.text(v + off, yi, fmt.format(shown), va="center", ha=ha, color=INK, fontsize=9)
    ax.set_xlabel(unit)
    ax.spines["left"].set_visible(False)


def gpaw_reference(results):
    """The DFT gap computed in this session with GPAW, densest k-point grid available."""
    path = results / "dft_gpaw_al3zr.json"
    if not path.exists():
        return []
    runs = json.load(open(path))["runs"]
    last = list(runs.values())[-1]
    return [("DFT, PBE (GPAW, this session)", last["L1_2_minus_D0_23_meV_per_atom"])]


def figure_formation(results, out):
    s = json.load(open(results / "formation_energy_summary.json"))
    models = [m for m in s if not m.startswith("_")]
    models.sort(key=lambda m: s[m]["formation_energy_vs_pbe"]["all_compounds"]["mae_meV"])
    labels = models + ["r2SCAN against PBE\n(two DFT functionals)"]
    values = [s[m]["formation_energy_vs_pbe"]["all_compounds"]["mae_meV"] for m in models]
    values.append(s["_r2SCAN_vs_PBE_formation_energy"]["all_compounds"]["mae_meV"])
    colors = [BLUE] * len(models) + [GREY]

    pe = json.load(open(results / "formation_energy_per_entry.json"))
    gap_labels, gap_values, gap_colors = [], [], []
    any_model = next(iter(pe.values()))
    ref = {r["mp_id"]: r for r in any_model}
    refs = [
        ("Calorimetry (Desch, in Clouet 2002)", 23.0),
        *gpaw_reference(results),
        ("DFT, PBE (Materials Project)", 1000 * (ref["mp-569775"]["ef_pbe"] - ref["mp-395"]["ef_pbe"])),
        ("DFT, LDA (Clouet 2002)", 23.3),
        ("DFT, PBE (Huang 2019)", 41.0),
        ("CALPHAD, MatCalc open database", 8.3),
    ]
    for name, v in refs:
        gap_labels.append(name); gap_values.append(v); gap_colors.append(GREY)
    gaps = json.load(open(results / "al3zr_polymorph_gap.json"))
    for m, g in sorted(gaps.items(), key=lambda kv: -kv[1]["L1_2_minus_D0_23_meV_per_atom"]):
        gap_labels.append(m); gap_values.append(g["L1_2_minus_D0_23_meV_per_atom"]); gap_colors.append(BLUE)

    n1, n2 = len(labels), len(gap_labels)
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 0.40 * (n1 + n2) + 2.6),
                             gridspec_kw={"height_ratios": [n1, n2], "hspace": 0.55})
    hbar(axes[0], labels, values, colors, "mean absolute error, meV/atom", n1, fmt="{:.0f}")
    axes[0].set_title("Formation energy error against DFT (PBE),\n120 compounds in Al-Zr-Mn-Cr-Sc-Cu")
    hbar(axes[1], gap_labels, gap_values, gap_colors, "energy of L1\u2082 above D0\u2082\u2083, meV/atom", n2, fmt="{:+.0f}")
    axes[1].set_title("Al\u2083Zr: metastable L1\u2082 against stable D0\u2082\u2083\n(negative means the wrong phase is stable)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GREY)]
    fig.legend(handles, ["universal potential, run here through atomate2", "reference (measurement, DFT or assessed CALPHAD)"],
               loc="lower center", ncol=1, bbox_to_anchor=(0.5, 0.0), handlelength=1.2, handleheight=0.9)
    fig.savefig(out / "formation_energy_and_al3zr_ordering.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def figure_solvus(results, out, model="MACE-MPA-0"):
    """Solvus of Zr and Sc in fcc Al: assessed CALPHAD against energies and phonons from one potential."""
    path = results / "solvus" / f"solvus_{model}.json"
    if not path.exists():
        return
    sv = json.load(open(path))["solvus"]
    cal = json.load(open(results / "calphad_reference.json"))["solvus"]
    panels = [
        ("Zr|Al3Zr_D023", "ZR|AL3ZR", "Zr in Al, against D0\u2082\u2083 Al\u2083Zr (stable)"),
        ("Zr|Al3Zr_L12", "ZR|L12AL3ZR", "Zr in Al, against L1\u2082 Al\u2083Zr (metastable)"),
        ("Sc|Al3Sc_L12", "SC|AL3SC", "Sc in Al, against L1\u2082 Al\u2083Sc"),
    ]
    panels = [pnl for pnl in panels if pnl[0] in sv]
    if not panels:
        return
    fig, axes = plt.subplots(1, len(panels), figsize=(4.3 * len(panels), 4.0), sharey=True, gridspec_kw={"wspace": 0.12})
    axes = np.atleast_1d(axes)
    for ax, (key, ckey, title) in zip(axes, panels):
        t = np.array(sv[key]["T_K"])
        keep = (t >= 600) & (t <= 930)
        pts = [r for r in cal[ckey]["points"] if "x_fcc" in r and r["T"] >= 600]
        series = [
            ("assessed CALPHAD", [r["T"] for r in pts], [100 * r["x_fcc"] for r in pts], GREY),
            (f"{model}, energies only", t[keep], 100 * np.array(sv[key]["x_static"])[keep], ORANGE),
            (f"{model}, energies and phonons", t[keep], 100 * np.array(sv[key]["x_with_vibrations"])[keep], BLUE),
        ]
        for name, x, y, color in series:
            ax.plot(x, y, color=color, linewidth=2, solid_capstyle="round", label=name)
            ax.plot([x[-1]], [y[-1]], "o", color=color, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _pos: f"{v:g}"))
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("temperature, K")
        ax.yaxis.grid(True, color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.set_xlim(600, 960)
    axes[0].set_ylabel("solute dissolved in fcc Al, at.%")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.09))
    fig.savefig(out / "solvus_zr_sc.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def figure_free_energy(results, out):
    """L1_2 minus D0_23 Gibbs energy of Al3Zr against temperature."""
    path = results / "phase_properties.json"
    if not path.exists():
        return
    d = json.load(open(path))["Al3Zr_L12_minus_D023_meV_per_atom"]
    if not d:
        return
    cal = json.load(open(results / "calphad_reference.json"))["Al3Zr_L12_minus_D023"]
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.plot(cal["T_K"], cal["dG_meV_per_atom"], color=GREY, linewidth=2, label="assessed CALPHAD (MatCalc open database)")
    per = json.load(open(results / "formation_energy_per_entry.json"))
    model = "MACE-MPA-0" if "MACE-MPA-0" in d else next(iter(d))
    r = d[model]
    ids = {e["mp_id"]: e for e in per[model]}
    static_model = 1000 * (ids["mp-569775"]["ef_model"] - ids["mp-395"]["ef_model"])
    static_dft = 1000 * (ids["mp-569775"]["ef_pbe"] - ids["mp-395"]["ef_pbe"])
    hybrid = [g - static_model + static_dft for g in r["dG"]]
    for y, color, name in ((r["dG"], BLUE, f"{model} alone, quasi-harmonic"),
                           (hybrid, ORANGE, f"DFT (PBE) energy at 0 K with {model} phonons (unvalidated)")):
        ax.plot(r["T_K"], y, color=color, linewidth=2, label=name)
        ax.plot([r["T_K"][-1]], [y[-1]], "o", color=color, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
    ax.axhline(0, color=AXIS, linewidth=1)
    ax.text(990, 0.6, "below this line L1\u2082 would be the stable phase", ha="right", va="bottom", color=INK2, fontsize=8.5)
    ax.axhline(23.0, color=GREY, linewidth=1)
    ax.text(990, 23.5, "DFT and calorimetry: 23. DFT phonons: no change with temperature", ha="right", va="bottom", color=INK2, fontsize=8.5)
    ax.set_ylim(top=27)
    ax.set_xlabel("temperature, K")
    ax.set_ylabel("G(L1\u2082) \u2212 G(D0\u2082\u2083), meV/atom")
    ax.set_title("Al\u2083Zr: how far the metastable L1\u2082 phase\nsits above the stable D0\u2082\u2083 phase")
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 1000)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.savefig(out / "al3zr_l12_minus_d023.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    results, out = pathlib.Path(args.results), pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    figure_formation(results, out)
    figure_solvus(results, out)
    figure_free_energy(results, out)


if __name__ == "__main__":
    main()
