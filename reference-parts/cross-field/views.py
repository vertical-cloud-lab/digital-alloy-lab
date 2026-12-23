"""Summary views of the cross-field catalog (issue 569): each a CSV and a PNG in views/.

    python views.py

Counting rule: a part cataloged in two fields (`fields_all` names both) counts once in each field's row, so a
field's row matches its own catalog; the `all fields` row counts every part once.
"""
from __future__ import annotations

import csv
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import normalize as N  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "views"
csv.field_size_limit(10**9)

FIELDS = ["aerospace", "maritime", "defense-land", "nuclear-fission", "fusion", "energy", "medical-implants",
          "medical-instruments"]
LABEL = {"aerospace": "Aerospace", "maritime": "Maritime and Navy", "defense-land": "Defense, land",
         "nuclear-fission": "Nuclear fission", "fusion": "Fusion", "energy": "Energy",
         "medical-implants": "Medical implants", "medical-instruments": "Medical instruments, dental"}

# reference palette (dataviz skill, references/palette.md): blue sequential ramp, light chrome
RAMP = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
        "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": AXIS,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})


def load():
    return list(csv.DictReader((HERE / "cross_field_catalog.csv").open(newline="")))


def crosstab(rows, key, cats):
    tab = {f: {c: 0 for c in cats} for f in FIELDS}
    tot = {c: 0 for c in cats}
    for r in rows:
        v = key(r)
        for f in r["fields_all"].split("; "):
            tab[f][v] += 1
        tot[v] += 1
    return tab, tot


def write_csv(name, cats, tab, tot, extra_note=""):
    with (OUT / f"{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["field"] + cats + ["total"])
        for f in FIELDS:
            w.writerow([f] + [tab[f][c] for c in cats] + [sum(tab[f].values())])
        w.writerow(["all fields (each part once)"] + [tot[c] for c in cats] + [sum(tot.values())])


def heatmap(name, title, subtitle, cats, tab, tot, col_labels=None):
    data = np.array([[tab[f][c] for c in cats] for f in FIELDS] + [[tot[c] for c in cats]], dtype=float)
    rows_lab = [f"{LABEL[f]} ({sum(tab[f].values())})" for f in FIELDS] + [f"All fields, each part once ({sum(tot.values())})"]
    fig, ax = plt.subplots(figsize=(1.05 * len(cats) + 3.4, 5.4), dpi=150)
    vmax = data[:-1].max()
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            v = data[i, j]
            share = v / max(1, data[i].sum())
            if v == 0:
                face = "#ffffff"
            else:
                k = int(round((len(RAMP) - 1) * min(1.0, (v / vmax) ** 0.5))) if i < len(FIELDS) else \
                    int(round((len(RAMP) - 1) * min(1.0, (v / data[-1].max()) ** 0.5)))
                face = RAMP[k]
            y = i + (0.35 if i == len(FIELDS) else 0)
            ax.add_patch(plt.Rectangle((j + 0.03, y + 0.03), 0.94, 0.94, facecolor=face, edgecolor=GRID if v == 0 else face,
                                       lw=0.6))
            dark = face in RAMP[5:]
            if v:
                ax.text(j + 0.5, y + 0.42, f"{int(v)}", ha="center", va="center", fontsize=9.5, fontweight="bold",
                        color="#ffffff" if dark else INK)
                ax.text(j + 0.5, y + 0.74, f"{100 * share:.0f} %", ha="center", va="center", fontsize=7,
                        color="#ffffff" if dark else INK)
            else:
                ax.text(j + 0.5, y + 0.5, "0", ha="center", va="center", fontsize=8, color="#9c9c9c")
    ax.set_xlim(0, len(cats))
    ax.set_ylim(len(FIELDS) + 1.35, 0)
    ax.set_xticks(np.arange(len(cats)) + 0.5)
    ax.set_xticklabels(col_labels or cats, rotation=0, fontsize=8.5, color=INK)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.5 for i in range(len(FIELDS))] + [len(FIELDS) + 0.85])
    ax.set_yticklabels(rows_lab, fontsize=8.5, color=INK)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=11.5, color=INK, fontweight="bold", y=0.995)
    fig.text(0.01, 0.94, "\n".join(textwrap.wrap(subtitle.replace("`", ""), 150)), ha="left", va="top", fontsize=8,
             color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def stacked(name, title, subtitle, cats, colors, tab, tot, ink_on):
    keep = [j for j, c in enumerate(cats) if tot[c] > 0]
    cats, colors, ink_on = [cats[j] for j in keep], [colors[j] for j in keep], [ink_on[j] for j in keep]
    rows_lab = [LABEL[f] for f in FIELDS] + ["All fields, each part once"]
    data = np.array([[tab[f][c] for c in cats] for f in FIELDS] + [[tot[c] for c in cats]], dtype=float)
    share = data / data.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(9.6, 4.9), dpi=150)
    ys = list(range(len(FIELDS))) + [len(FIELDS) + 0.4]
    for i, y in enumerate(ys):
        left = 0.0
        for j, c in enumerate(cats):
            w = share[i, j]
            if w <= 0:
                continue
            ax.barh(y, w - 0.004, left=left + 0.002, height=0.68, color=colors[j], edgecolor="none")
            if w >= 0.055:
                ax.text(left + w / 2, y, f"{int(data[i, j])}", ha="center", va="center", fontsize=8,
                        color=ink_on[j], fontweight="bold")
            left += w
        ax.text(1.01, y, f"{int(data[i].sum())}", ha="left", va="center", fontsize=8, color=INK2)
    ax.set_yticks(ys)
    ax.set_yticklabels(rows_lab, fontsize=8.5, color=INK)
    ax.set_ylim(ys[-1] + 0.6, -0.6)
    ax.set_xlim(0, 1.06)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0 %", "25 %", "50 %", "75 %", "100 %"])
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.text(1.01, -0.75, "parts", ha="left", va="center", fontsize=7.5, color=INK2)
    handles = [plt.Rectangle((0, 0), 1, 1, color=colors[j]) for j in range(len(cats))]
    ax.legend(handles, cats, ncol=len(cats), loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8,
              handlelength=1.2, columnspacing=1.2)
    fig.suptitle(title, x=0.01, ha="left", fontsize=11.5, color=INK, fontweight="bold", y=0.995)
    fig.text(0.01, 0.935, "\n".join(textwrap.wrap(subtitle.replace("`", ""), 135)), ha="left", va="top", fontsize=8,
             color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    rows = load()
    n = len(rows)
    note = (f"{n} parts. A part cataloged in two fields counts in both rows; the bottom row counts each part once. "
            "Source: cross_field_catalog.csv")

    fams = N.FAMILIES
    tab, tot = crosstab(rows, lambda r: r["material_family"], fams)
    write_csv("field_x_material_family", fams, tab, tot)
    heatmap("field_x_material_family", "Parts by field and material family (primary alloy)",
            note + "; family of the primary alloy (`material_family`).", fams, tab, tot,
            col_labels=["aluminum", "steel", "nickel", "titanium", "copper", "refractory", "cobalt", "other",
                        "not\nstated"])

    procs = N.PROCESS_FAMILIES
    tab, tot = crosstab(rows, lambda r: r["process_family"], procs)
    write_csv("field_x_process", procs, tab, tot)
    heatmap("field_x_process", "Parts by field and process",
            note + "; `process_family`. DED and WAAM builds that repair or clad a part are counted as "
            "cladding repair; cold-spray repairs stay under cold spray.", procs, tab, tot,
            col_labels=["LPBF", "EB-PBF", "DED", "WAAM", "binder\njet", "cold\nspray", "cladding\nrepair",
                        "other /\nnot stated"])

    grades = ["A", "B", "C", "D", "not reconstructed"]
    tab, tot = crosstab(rows, lambda r: r["grade"], grades)
    write_csv("grades_by_field", grades, tab, tot)
    stacked("grades_by_field", "Reconstruction grade by field",
            note + ". Grades are each repo's A-D rules (B: most dimensions sourced; D: generic shape). No part "
            "reached A, so A is left out of the chart (it is in the CSV).", grades, ["#0e3d7e", "#1757ac", "#338ced", "#9dc8f7", "#dedede"], tab, tot,
            ["#ffffff", "#ffffff", "#ffffff", INK, INK])

    ft = ["whole part at full size", "full-size piece cut", "scaled whole part only", "not reconstructed"]
    tab, tot = crosstab(rows, lambda r: r["ft1_class"], ft)
    write_csv("ft1_fit_by_field", ft, tab, tot)
    stacked("ft1_fit_by_field", "How the parts fit the FT-1, by field",
            note + ". Whole: fits a T3, D40 or D25 plate at full size. Piece: a full-size slab or section is cut "
            "in the part's print/ folder. Scaled: only a scaled whole part.", ft,
            ["#1757ac", "#519ced", "#b6d5f8", "#dedede"], tab, tot, ["#ffffff", "#ffffff", INK, INK])
    print("views written:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
