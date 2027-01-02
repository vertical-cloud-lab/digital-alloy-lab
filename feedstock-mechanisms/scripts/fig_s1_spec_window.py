#!/usr/bin/env python3
"""Figure S1: how much the predicted solidification moves within each alloy's composition specification.
SIMULATION throughout (spec_window_scheil.py, 24 Latin-hypercube compositions per alloy).

S1a NAB: Scheil end fractions against Al content (mc_ni; qualitative).
S1b NAB: one element at a time around lot k7m2q9's EDS composition (`spec_window_scheil.py oat`).
S1c 6063: Scheil second-phase total and freezing range against Mg + Si.
S1d 4047: the equilibrium primary phase on a Si-Fe map; Scheil is not used for 4047 because
    its multicomponent runs fail the solute mass balance.

    python fig_s1_spec_window.py   # figures/fig_s1_spec_window.png
"""

from __future__ import annotations

import glob
import json
import textwrap

import numpy as np
import pandas as pd

from common import C_4047, C_6063, C_NAB, DATA, INK, INK2, plt, save, style

OUT = DATA / "spec_window"
SPEC_NAB_LOT = {"AL": 9.2, "NI": 5.33, "FE": 3.42, "MN": 0.14}  # EDS of lot k7m2q9 (caliber PR 28)


def load(alloy: str) -> pd.DataFrame:
    return pd.DataFrame([json.load(open(f)) for f in sorted(glob.glob(str(OUT / f"{alloy}_[0-9]*.json")))])


def primary_4047(d: pd.DataFrame) -> pd.DataFrame:
    """Equilibrium primary phase, 2 K below each sample's liquidus (cached)."""
    cache = OUT / "al4047_primary.csv"
    if cache.exists():
        return pd.read_csv(cache)
    import scheil_powders as sp
    from pycalphad import equilibrium, variables as v
    db = sp.load_db("mc_al")
    rows = []
    for r in d.itertuples():
        wt = {k[3:]: getattr(r, k) for k in d.columns if k.startswith("wt_") and getattr(r, k) > 0}
        comps, phases, x, _ = sp.setup(db, dict(db="mc_al", dep="AL", wt=wt))
        T = r.eq_liquidus_C - 2.0 + 273.15
        eq = equilibrium(db, comps, phases, {v.T: T, v.P: 101325, v.N: 1, **{v.X(e): x[e] for e in x if e != "AL"}})
        ph = [str(p) for p, f in zip(np.squeeze(eq.Phase.values), np.squeeze(eq.NP.values)) if p and f > 1e-4 and str(p) != "LIQUID"]
        rows.append(dict(sample=r.sample, primary="+".join(sorted(sp.phase_label(p, {}) for p in set(ph))) or "none"))
    out = pd.DataFrame(rows)
    out.to_csv(cache, index=False)
    return out


def main():
    style()
    nab, a63, a47 = load("nab"), load("al6063"), load("al4047")
    oat = pd.read_csv(OUT / "oat_nab.csv")
    W, H = 12.0, 10.3
    fig = plt.figure(figsize=(W, H))

    def box(x, top, w, h):
        return fig.add_axes([x / W, 1 - (top + h) / H, w / W, h / H])

    axa, axb = box(0.75, 1.3, 4.9, 3.0), box(6.85, 1.3, 4.9, 3.0)
    axc, axd = box(0.75, 5.75, 4.9, 3.0), box(6.85, 5.75, 4.9, 3.0)
    alpha, beta, kappa = "scheil_alpha (fcc)", "scheil_beta (Cu-rich bcc)", "scheil_kappa NiAl (B2)"
    lot = SPEC_NAB_LOT
    nom = pd.read_csv(DATA / "scheil" / "nab_k7m2q9_scheil.csv").iloc[-1]
    lot_frac = {alpha: float(nom["cum_alpha (fcc)"]), beta: float(nom["cum_beta (Cu-rich bcc)"]), kappa: float(nom["cum_kappa NiAl (B2)"])}

    # S1a: 24 compositions within the spec, against Al
    ax = axa
    styles = [(beta, "β (Cu-rich bcc)", "o", "#3d3d3d"), (alpha, "α (fcc)", "s", "#8c8c8c"), (kappa, "κ (NiAl)", "^", "#c4c4c4")]
    for col, lab, m, c in styles:
        ax.plot(nab["wt_AL"], nab[col], m, color=c, mec=INK, mew=0.5, ms=6, label=lab)
    for col, lab, m, c in styles:
        ax.plot([lot["AL"]], [lot_frac[col]], "X", color=C_NAB, ms=10, mec="white", mew=0.8,
                label="lot k7m2q9 (EDS)" if col == alpha else None, zorder=5)
    ax.annotate("", xy=(11.08, lot_frac[alpha]), xytext=(8.92, lot_frac[alpha]),
                arrowprops=dict(arrowstyle="<->", color=C_NAB, lw=1.0, shrinkA=0, shrinkB=0))
    ax.text(9.32, lot_frac[alpha] + 0.03, "EDS Al 9.2 ± 2.4 wt %: the ± spans the whole spec",
            fontsize=6.6, color=INK, va="bottom")
    ax.set_xlim(8.9, 11.1)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("Al in the alloy (wt %), within C63000's 9–11")
    ax.set_ylabel("phase fraction at the end of Scheil (mol)")
    ax.legend(loc="center right", fontsize=7, title=f"{len(nab)} compositions in the spec", title_fontsize=6.8)
    ax.set_title("S1a. NAB: across the spec, the Scheil α fraction\nfalls from ~0.15 to ~0 as Al rises (mc_ni)", loc="left")

    # S1b: one element at a time around the lot
    ax = axb
    windows = {"AL": (9.0, 11.0), "MN": (0.0, 1.5), "NI": (4.0, 5.5), "FE": (2.0, 4.0)}
    looks = {"AL": ("#191919", "o"), "MN": ("#555555", "s"), "NI": ("#8c8c8c", "^"), "FE": ("#b8b8b8", "D")}
    for el, (lo, hi) in windows.items():
        g = oat[oat["varied"] == el].sort_values(f"wt_{el}")
        u = (g[f"wt_{el}"] - lo) / (hi - lo)
        c, m = looks[el]
        name = el.capitalize()
        ax.plot(u, g[alpha], "-" + m, color=c, mec=INK, mew=0.5, ms=6, lw=2, label=f"{name} {lo:g} → {hi:g} wt %")
        ax.plot([(lot[el] - lo) / (hi - lo)], [lot_frac[alpha]], "X", color=C_NAB, ms=10, mec="white", mew=0.8, zorder=5)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.02, 0.36)
    ax.set_xlabel("position in the C63000 window of the element moved\n(0 = its minimum, 1 = its maximum; the others at the lot's EDS values)")
    ax.set_ylabel("α (fcc) at the end of Scheil (mol)")
    ax.legend(loc="lower left", fontsize=7, title="element moved", title_fontsize=6.8)
    ax.text(0.99, 0.97, "× = lot k7m2q9's own composition", transform=ax.transAxes, ha="right", va="top", fontsize=6.6, color=INK)
    ax.set_title("S1b. NAB, one element at a time around the lot:\nAl, Mn and Ni each move α by 0.1–0.3; Fe barely", loc="left")

    # S1c: 6063
    ax = axc
    a63 = a63.copy()
    a63["second"] = 1 - a63["scheil_(Al)"]
    ok = a63["balance_ok"].astype(bool)
    x = a63["wt_MG"] + a63["wt_SI"]
    ax.plot(x[ok], 100 * a63.loc[ok, "second"], "o", color=C_6063, mec=INK, mew=0.5, ms=6)
    if (~ok).any():
        ax.plot(x[~ok], 100 * a63.loc[~ok, "second"], "o", mfc="none", mec=C_6063, ms=6, label="mass balance off by >5 %")
        ax.legend(loc="upper left", fontsize=7)
    ax.set_xlabel("Mg + Si in the alloy (wt %), within AA 6063")
    ax.set_ylabel("second phases at the end of Scheil (mol %)")
    rng = a63["scheil_range_K"]
    ax.text(0.98, 0.04, f"Scheil freezing range {rng.min():.0f}–{rng.max():.0f} K\n"
            f"{int(ok.sum())} of {len(a63)} compositions balance within 5 %",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=7, color=INK)
    ax.set_title(f"S1c. 6063: second phases stay at {100 * a63['second'].min():.1f}–{100 * a63['second'].max():.1f} %,\n"
                 f"and the ~95 K freezing range barely moves", loc="left")

    # S1d: 4047, equilibrium only
    ax = axd
    prim = primary_4047(a47)
    d = a47.merge(prim, on="sample")
    groups = [("(Al)", "(Al) first", "o"), ("Si", "Si first", "D"), ("beta-AlFeSi", "β-AlFeSi plates first", "^")]
    for key, lab, m in groups:
        g = d[d["primary"] == key]
        ax.plot(g["wt_SI"], g["wt_FE"], m, color=C_4047, mec=INK, mew=0.5, ms=7, label=f"{lab} ({len(g)})")
    mix = d[~d["primary"].isin([k for k, _, _ in groups])]
    ax.plot(mix["wt_SI"], mix["wt_FE"], "o", mfc="white", mec=C_4047, mew=1.4, ms=7, label=f"2–3 phases within 2 K ({len(mix)})")
    ax.axvline(12.6, color=INK2, lw=0.8, ls=":")
    ax.text(12.58, 1.18, "binary Al-Si\neutectic 12.6 %", fontsize=6.4, color=INK2, ha="right", va="top")
    ax.set_xlim(10.9, 13.1)
    ax.set_ylim(-0.13, 1.22)
    ax.set_xlabel("Si in the alloy (wt %), within AA 4047's 11–13")
    ax.set_ylabel("Fe in the alloy (wt %), spec ≤ 0.8")
    ax.legend(loc="upper left", fontsize=6.8, title="equilibrium, 2 K below the liquidus", title_fontsize=6.6)
    ax.text(0.02, 0.025, f"equilibrium liquidus {d['eq_liquidus_C'].min():.0f}–{d['eq_liquidus_C'].max():.0f} °C",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=7, color=INK)
    ax.set_title("S1d. 4047, equilibrium: the first solid is (Al), Si\nor β-AlFeSi, depending on the lot's Si and Fe", loc="left")

    fig.text(0.75 / W, 1 - 0.3 / H, "S1. How far each alloy's predicted solidification moves within its specification (SIMULATION)",
             ha="left", va="top", fontsize=11, fontweight="bold")
    nab_ok = int(nab["balance_ok"].astype(bool).sum())
    mn_err = float(pd.concat([nab["balance_err_pct_MN"], oat["balance_err_pct_MN"]]).abs().max())
    fig.text(0.75 / W, 0.012, textwrap.fill(
        "spec_window_scheil.py, pycalphad + scheil with the open MatCalc databases. S1a, S1c, S1d: 24 Latin-hypercube compositions per alloy "
        "(seed 456) over C63000 (Al 9–11, Ni 4–5.5, Fe 2–4, Mn 0–1.5 wt %), AA 6063 (Si 0.2–0.6, Mg 0.45–0.9, Fe 0–0.35) and AA 4047 "
        "(Si 11–13, Fe 0–0.8, Mg 0–0.1); other minor elements are left out. S1b: each element at 5 points across its window, the others at "
        f"lot k7m2q9's EDS values (Al 9.2, Ni 5.33, Fe 3.42, Mn 0.14). Every Scheil run is checked for solute mass balance: {nab_ok} of "
        f"{len(nab)} NAB and {int(ok.sum())} of {len(a63)} 6063 runs balance within 5 % for every solute above 0.5 at. % (Mn, below that, "
        f"is off by up to {mn_err:.0f} %); 4047 with Fe and Mg loses 36–70 % of its Si, so S1d uses equilibrium only. At droplet cooling "
        "rates Al-Si's skewed coupled zone favors (Al) dendrites even a little above the eutectic, so S1d marks where Si or β-AlFeSi could "
        "appear, not where they will. mc_ni misses NAB's high-temperature β field and puts the liquidus 26–100 K above the handbook's "
        "1,054 °C, so S1a and S1b give directions, not numbers. The ORC job in orc/ repeats the sweep at 500 compositions per alloy.", 205),
             fontsize=6.6, color=INK2, va="bottom")
    save(fig, "fig_s1_spec_window")


if __name__ == "__main__":
    main()
