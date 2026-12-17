"""Markdown summary tables from process_windows.csv (pasted into README.md)."""
from __future__ import annotations

import os

import pandas as pd

from materials import ORDER

HERE = os.path.dirname(os.path.abspath(__file__))
SHORT = {"Cu": "Pure Cu", "CuCrZr": "CuCrZr", "CuNi90": "CuNi 90/10", "CuNi70": "CuNi 70/30", "NAB": "NAB",
         "AlSi10Mg": "AlSi10Mg", "Al6061": "Al 6061"}
MACHINES = [("IR1070", 500), ("IR1070", 1000), ("IR1070", 1500), ("IR1070", 2000),
            ("B450", 200), ("B450", 500), ("B450", 1000)]


def kw(x):
    return f"{x/1000:.1f}" if x >= 1000 else f"{x/1000:.2f}"


def min_power_table(df, v=5):
    srcs = ["IR1070", "G515", "B450", "GTAW", "PTA"]
    lines = ["| Alloy | " + " | ".join(f"{s} wall / plate" for s in srcs) + " |",
             "|---|" + "---|" * len(srcs)]
    for a in ORDER:
        cells = []
        for s in srcs:
            vv = v if s in ("IR1070", "G515", "B450") else 3
            r = df[(df.alloy == a) & (df.source == s) & (df.T0_C == 25) & (df.v_mm_s == vv)].iloc[0]
            cells.append(f"{kw(r.P_fusion_wall)} / {kw(r.P_fusion_thick)} "
                         f"({kw(r.P_fusion_wall_highA)} / {kw(r.P_fusion_thick_highA)})")
        lines.append(f"| {SHORT[a]} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def verdict(df, a, s, P, col="P_fusion", vmin=3, vmax=20):
    out = []
    for geo, name in (("wall", "wall"), ("thick", "plate")):
        for T0 in (25, 200, 400):
            d = df[(df.alloy == a) & (df.source == s) & (df.T0_C == T0) & (df.v_mm_s >= vmin) & (df.v_mm_s <= vmax)]
            fus = d[f"{col}_{geo}"] if col == "P_fusion" else d[f"P_fusion_{geo}_highA"]
            upper = d[[f"P_overmelt_{geo}", f"P_keyhole_{geo}"]].min(axis=1)
            if col != "P_fusion":
                upper = upper * d["A_pool_base"] / d["A_pool_high"]
            ok = (fus <= P) & (upper >= P)
            if ok.any():
                out.append(f"{name} {T0} C")
                break
    return ", ".join(out) if out else "no"


def machine_table(df, col="P_fusion"):
    lines = ["| Alloy | " + " | ".join(f"{'IR' if s == 'IR1070' else 'Blue'} {P/1000:g} kW" for s, P in MACHINES) + " |",
             "|---|" + "---|" * len(MACHINES)]
    for a in ORDER:
        lines.append(f"| {SHORT[a]} | " + " | ".join(verdict(df, a, s, P, col) for s, P in MACHINES) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    df = pd.read_csv(os.path.join(HERE, "process_windows.csv"))
    txt = ["### Minimum delivered power (kW) for a fused bead, 25 C, lasers 5 mm/s, arcs 3 mm/s",
           "Base pool absorptance, with the powder-assisted (high) absorptance in parentheses.", "",
           min_power_table(df), "",
           "### Can a given laser make a fused deposit? (base absorptance, any speed 3-20 mm/s inside the window)",
           "Lowest preheat (25, 200 or 400 C) that works, for a 1 mm thin wall and for a thick plate.", "",
           machine_table(df), "",
           "### Same, with the powder-assisted (high) absorptance", "",
           machine_table(df, col="high")]
    s = "\n".join(txt)
    open(os.path.join(HERE, "summary_tables.md"), "w").write(s + "\n")
    print(s)
