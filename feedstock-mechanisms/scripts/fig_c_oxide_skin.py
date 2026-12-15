#!/usr/bin/env python3
"""Figure C: the oxide skin. Where the powders' oxygen would come from, what the chamber logs show, what
the powder oxygen should be, and the levels at which oxygen mattered in LPBF in the literature.

C1 SIMULATION: oxygen from a native film (falls as 1/d) against in-flight pickup (flat in d), from
   droplet_model.py, with literature powders (hollow) and the lots' measured size ranges.
C2 MEASURED: chamber O2 for every run in PR 286's run table, plus the video readings of the NAB run.
C3 SIMULATION against LITERATURE: predicted oxygen for the three lots with a size distribution.
C4 MEASURED: the low-energy end of the NAB powder EDS spectrum (caliber PR 28; copy on PR 288's branch).

    python fig_c_oxide_skin.py   # figures/fig_c_oxide_skin.png
"""

from __future__ import annotations

import io
import json
import subprocess
import textwrap

import numpy as np
import pandas as pd

from common import C_4047, C_6063, C_NAB, C_OTHER, DATA, INK, INK2, LIT, REPO, plt, save, style

RUNS_SRC = "8320f13623c7961fcce12ee4d5d2033f4d8c9936"  # PR 286 head: atomizer-runs/runs.csv
EDS_SRC = "9ae2c3486b67460fde43d0ec637b87d66ae1f26e"   # PR 288 head
EDS = "preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/eds_20kV_3p2nA.csv"
NAB_PSD = (34.8, 46.9, 71.5)  # PR 226 results/summary.md, number-weighted D10, D50, D90

# Chamber O2 (ppm by volume) as logged in runs.csv; 'pour' readings are from the run notes and the NAB video
# (atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md). Free text from the table is kept in 'as_logged'.
RUNS = [
    ("Oct 2", "u23y78", "4047 in a 6063 cup", C_4047, [20, 23], None, "low 20s after the 500 °C wash"),
    ("Oct 6", "4yghtr", "6063", C_6063, [19], 140, "19 rising to 140"),
    ("Oct 8", "kj0461", "Al, alloy not recorded", C_OTHER, [25, 26], None, "25–26 after three washes"),
    ("Oct 21", "k7m2qx", "4047", C_4047, [13], 15, "13 (15 at the pour)"),
    ("Oct 22", "c3k0n5", "4047", C_4047, [18], None, "18"),
    ("Oct 27", "k7m2q9", "NAB", C_NAB, [22, 24], 240, "24 logged; video: 22–24 before the pour, 240 during it"),
    ("Oct 28", "(failed)", "NAB", C_NAB, [11], None, "11"),
    ("Nov 5", "n05oun", "NAB", C_NAB, [22], None, "22"),
    ("Nov 10", "834try", "NAB", C_NAB, [20], None, "20"),
    ("Nov 13", "(no powder)", "NAB", C_NAB, [1000], 352, "1000 about 15 min before the pour, 352 during it"),
]
LOTS = [("6063 4yghtr", "al6063", "4yghtr", C_6063, 19.0, 140.0),
        ("4047 c3k0n5", "al4047", "c3k0n5", C_4047, 18.0, None),
        ("NAB k7m2q9", "nab_k7m2q9", "k7m2q9", C_NAB, 24.0, 240.0)]
W, H = 12.0, 10.4


def box(x, top, w, h):
    return [x / W, 1 - (top + h) / H, w / W, h / H]


def lot_psd(lot):
    if lot == "k7m2q9":
        return NAB_PSD
    s = json.load(open(DATA / "al-lots-psd" / lot / "summary.json"))["size"]["number"]
    return s["D10"]["value"], s["D50"]["value"], s["D90"]["value"]


def model(dm, key):
    return dm[(dm["alloy_key"] == key) & (dm["v0_m_s"] == 2.0) & (dm["x_o2_ppm"] == 20.0)].sort_values("d_um")


def interp_log(g, col, d):
    return float(np.exp(np.interp(np.log(d), np.log(g["d_um"]), np.log(g[col]))))


def panel_mechanisms(ax, strip, dm):
    for key, lab, col in (("al4047", "Al 4047", C_4047), ("nab_k7m2q9", "NAB", C_NAB)):
        g = model(dm, key)
        ax.fill_between(g["d_um"], g["O_film_2nm_ppm"], g["O_film_4nm_ppm"], color=col, alpha=0.22, lw=0)
        ax.plot(g["d_um"], g["O_film_4nm_ppm"], color=col, lw=1.6, ls=(0, (5, 2)), label=f"{lab}: native Al₂O₃ film, 2–4 nm")
        ax.plot(g["d_um"], g["O_film_2nm_ppm"], color=col, lw=1.0, ls=(0, (5, 2)))
        for x, lw in ((20.0, 1.6), (240.0, 1.6)):
            ax.plot(g["d_um"], g["O_inflight_ppm"] * x / 20.0, color=col, lw=lw, ls=(0, (1, 1.3)),
                    label=f"{lab}: in-flight pickup, upper bound" if x == 20.0 else None)
        y20 = float(g["O_inflight_ppm"].iloc[-1])
        ax.text(290, y20 * 1.12, "20 ppm O₂", fontsize=6.2, ha="right", va="bottom", color=INK)
        ax.text(290, y20 * 12 * 1.12, "240 ppm O₂", fontsize=6.2, ha="right", va="bottom", color=INK)
    ax.plot([96], [125], "o", mfc="white", mec=LIT, mew=1.3, ms=7, label="LITERATURE: ultrasonic CuAl9.5Fe at its D50 (Müller 2023)")
    ax.plot([91], [196], "s", mfc="white", mec=LIT, mew=1.3, ms=7, label="LITERATURE: gas-atomized CuAl9.5Fe at its D50 (Müller 2023)")
    ax.text(11, 1.3e3, "film: O ∝ 1/d", fontsize=7.5, color=INK, rotation=-27, fontweight="bold")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 300)
    ax.set_ylim(3, 2e4)
    ax.set_ylabel("oxygen in the powder (ppm by mass)")
    ax.tick_params(labelbottom=False)
    ax.legend(loc="upper right", fontsize=6.3, ncol=1, title="Al 6063 lies within 5 % of Al 4047", title_fontsize=6.3)
    ax.set_title("C1. Two oxygen sources scale differently with size (SIMULATION):\n"
                 "O by sieve class tells a film (slope −1) from in-flight pickup (flat)", loc="left")
    for y, (lab, key, lot, col, *_r) in enumerate(LOTS):
        d10, d50, d90 = lot_psd(lot)
        strip.plot([d10, d90], [y, y], color=col, lw=6, solid_capstyle="butt")
        strip.plot([d50], [y], marker="|", ms=9, color="white", mew=2.2)
        strip.text(d10 / 1.05, y, lab, fontsize=6.6, ha="right", va="center", color=INK)
    strip.text(135, 1.0, "MEASURED (SEM): D10–D90.\nOxygen: not measured in any lot", fontsize=6.6, color=INK, ha="left", va="center")
    strip.set_ylim(-0.7, 2.7)
    strip.set_yticks([])
    strip.set_xscale("log")
    strip.set_xlim(10, 300)
    strip.set_xticks([10, 20, 45, 63, 100, 200, 300])
    strip.set_xticklabels(["10", "20", "45", "63", "100", "200", "300"])
    strip.minorticks_off()
    strip.grid(False)
    for sp in ("left", "right", "top"):
        strip.spines[sp].set_visible(False)
    strip.set_xlabel("particle diameter (µm)")


def panel_runs(ax):
    n = len(RUNS)
    for i, (date, lot, alloy, col, logged, pour, _) in enumerate(RUNS):
        y = n - 1 - i
        lo, hi = min(logged), max(logged)
        if hi > lo:
            ax.plot([lo, hi], [y, y], color=col, lw=5, solid_capstyle="round")
        else:
            ax.plot([lo], [y], "o", color=col, ms=7)
        if pour is not None:
            ax.annotate("", xy=(pour, y), xytext=(hi if pour > hi else lo, y),
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.0, shrinkA=4, shrinkB=0))
            ax.plot([pour], [y], "D", mfc="white", mec=col, mew=1.6, ms=6.5)
    labels = [f"{d}  {lot}  ({alloy})" for d, lot, alloy, *_ in RUNS][::-1]
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=6.8)
    ax.set_xscale("log")
    ax.set_xlim(8, 2000)
    ax.set_ylim(-0.7, n - 0.3)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("chamber O₂ (ppm by volume)")
    ax.plot([], [], "o", color=INK2, ms=6, label="logged in the run table")
    ax.plot([], [], "D", mfc="white", mec=INK2, mew=1.6, ms=6, label="read during the pour (notes, video)")
    ax.legend(loc="lower right", fontsize=6.6, bbox_to_anchor=(1.0, 0.1))
    ax.text(230, n - 2.2, "Read at the pour:\nOct 6 and Oct 27 rose 7–10×,\nOct 21 by 15 %;\nNov 13 fell, 1,000 → 352", fontsize=6.6, color=INK, va="center")
    ax.text(600, 0.3, "leak or sensor not settled", fontsize=6.2, color=INK2, va="bottom", ha="center")
    ax.set_title("C2. Chamber O₂ by run (MEASURED, run table):\nusually one reading, taken before the pour", loc="left")


def panel_predicted(ax, side, dm):
    rows = []
    for x, (lab, key, lot, col, o2_lo, o2_hi) in enumerate(LOTS):
        g = model(dm, key)
        d10, d50, d90 = lot_psd(lot)
        film = (interp_log(g, "O_film_2nm_ppm", d90), interp_log(g, "O_film_4nm_ppm", d10), interp_log(g, "O_film_4nm_ppm", d50))
        per = float(g["O_inflight_ppm"].mean()) / 20.0
        fl = (per * o2_lo, per * (o2_hi or o2_lo))
        ax.plot([x - 0.13] * 2, [film[0], film[1]], color=col, lw=9, solid_capstyle="butt", alpha=0.5)
        if fl[1] > fl[0]:
            ax.plot([x + 0.13] * 2, [fl[0], fl[1]], color=col, lw=9, solid_capstyle="butt")
        else:
            ax.plot([x + 0.13], [fl[0]], "o", color=col, ms=8)
            ax.text(x + 0.13, fl[0] / 1.35, "no reading\nduring the pour", fontsize=5.9, color=INK2, va="top", ha="center")
        rows.append(dict(lot=lab, d10=d10, d50=d50, d90=d90, film_lo_ppm=film[0], film_hi_ppm=film[1], film_4nm_at_d50=film[2],
                         inflight_per_ppm_O2=per, o2_logged=o2_lo, o2_pour=o2_hi, inflight_lo_ppm=fl[0], inflight_hi_ppm=fl[1]))
    ax.set_xticks(range(len(LOTS)))
    ax.set_xticklabels([l[0].replace(" ", "\n") for l in LOTS], fontsize=7)
    ax.grid(axis="x", visible=False)
    ax.set_xlim(-0.55, len(LOTS) - 0.45)
    ax.set_yscale("log")
    ax.set_ylim(5, 5000)
    ax.set_ylabel("oxygen in the powder (ppm by mass)")
    ax.plot([], [], color=INK2, lw=7, alpha=0.5, label="native film, 2–4 nm, D90 to D10")
    ax.plot([], [], color=INK2, lw=7, label="in-flight bound, logged to pour O₂")
    ax.legend(loc="upper left", fontsize=6.3)
    ax.set_title("C3. Predicted powder oxygen for the three lots (SIMULATION),\nagainst levels that mattered in LPBF (LITERATURE)", loc="left")
    lit = [(125, "ultrasonic CuAl9.5Fe from a rePOWDER\n(Müller 2023)"),
           (235, "pure Cu: Cu₂O cracking in EB-PBF\n(Sharabian 2022)"),
           (500, "virgin gas-atomized AlSi10Mg\n(Raza 2021)"),
           (1250, "the same after 30 months of reuse:\npoorer wetting, lack of fusion (Raza 2021)")]
    side.set_ylim(*ax.get_ylim())
    side.set_yscale("log")
    side.set_xlim(0, 1)
    side.set_axis_off()
    for y, txt in lit:
        ax.axhline(y, color=LIT, lw=0.9, ls=":", zorder=0)
        side.plot([0, 0.06], [y, y], color=LIT, lw=0.9, ls=":")
        side.text(0.08, y, f"{y:,} ppm: " + txt, fontsize=6.0, color=INK, va="center", ha="left")
    side.text(0.0, 4000, "LITERATURE", fontsize=6.6, color=INK, fontweight="bold", va="center")
    return pd.DataFrame(rows)


def panel_eds(ax):
    blob = subprocess.run(["git", "-C", str(REPO), "show", f"{EDS_SRC}:{EDS}"], check=True, capture_output=True).stdout
    a = np.loadtxt(io.BytesIO(blob), delimiter=",")
    e, c = a[:, 0], a[:, 1]
    m = (e >= 0.15) & (e <= 1.7)
    ax.fill_between(e[m], c[m], color=C_NAB, alpha=0.25, lw=0, step="mid")
    ax.plot(e[m], c[m], color=C_NAB, lw=1.0, drawstyle="steps-mid")
    for x, lab in ((0.277, "C K\n(tape)"), (0.525, "O K"), (0.705, "Fe L"), (0.851, "Ni L"), (0.930, "Cu L"), (1.487, "Al K")):
        y = c[(e > x - 0.04) & (e < x + 0.04)].max()
        ax.text(x, y * 1.08 + 150, lab, ha="center", va="bottom", fontsize=6.6, color=INK, fontweight="bold" if lab == "O K" else "normal")
    ax.set_xlim(0.15, 1.7)
    ax.set_ylim(0, 18500)
    ax.set_xlabel("energy (keV)")
    ax.set_ylabel("counts per 5 eV channel")
    ax.text(0.98, 0.62, textwrap.fill("Oxygen is present, but at 20 kV the beam samples about 1 µm, so EDS cannot tell a "
                                      "nanometer film from bulk oxide, and O was not quantified.", 46),
            transform=ax.transAxes, fontsize=6.6, color=INK, ha="right", va="top")
    ax.set_title("C4. NAB powder EDS, 20 kV area scan (MEASURED):\nan O K peak, not quantified", loc="left")


def main():
    style()
    dm = pd.read_csv(DATA / "droplet_model.csv")
    fig = plt.figure(figsize=(W, H))
    fig.text(0.55 / W, 1 - 0.15 / H, "C. The oxide skin: where the oxygen would come from, what the chamber logs show, and why it matters for LPBF",
             fontsize=11.5, fontweight="bold", ha="left", va="top")
    panel_mechanisms(fig.add_axes(box(0.75, 0.95, 5.0, 3.0)), fig.add_axes(box(0.75, 4.05, 5.0, 0.45)), dm)
    panel_runs(fig.add_axes(box(8.15, 0.95, 3.6, 3.55)))
    tab = panel_predicted(fig.add_axes(box(0.75, 5.65, 2.55, 2.75)), fig.add_axes(box(3.35, 5.65, 2.6, 2.75)), dm)
    panel_eds(fig.add_axes(box(7.0, 5.65, 4.75, 2.75)))
    tab.round(2).to_csv(DATA / "fig_c_predicted_oxygen.csv", index=False)
    fig.text(0.55 / W, 1 - 9.05 / H, textwrap.fill(
        "Not measured yet in any lot: O, N and H by inert gas fusion (an outside lab; first batch planned for January 2027), oxide "
        "thickness by XPS or Auger depth profiles by sieve class, and any LPBF build from these powders. Simulation: droplet_model.py; "
        "the in-flight bound assumes every O₂ molecule reaching the droplet reacts, until it is fully solid; the film is a uniform "
        "Al₂O₃ shell (NAB's skin is patchy, figure B4). A film need not be uniform in size either: in gas-atomized Fe-Cr-Al powder the "
        "oxide grew from 9 to 32 nm between 13 and 68 µm (Spicher 2014, doi:10.31274/etd-180810-649), which would flatten the 1/d "
        "slope. Literature: Müller 2023, doi:10.1088/1757-899X/1296/1/012036; Raza 2021, doi:10.1016/j.matdes.2020.109358; "
        "Sharabian 2022, doi:10.1007/s00170-022-09922-6 (pure Cu, where O forms Cu₂O; NAB's aluminum should hold O as Al₂O₃). "
        "Run table: PR 286, atomizer-runs/runs.csv.", 232),
             fontsize=6.3, color=INK2, ha="left", va="top")
    save(fig, "fig_c_oxide_skin")


if __name__ == "__main__":
    main()
