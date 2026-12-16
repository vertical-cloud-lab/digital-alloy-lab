#!/usr/bin/env python3
"""Figure B: phase selection. What Scheil, equilibrium and a droplet model predict for each powder,
against what has been observed so far.

B1 SIMULATION: Scheil solidification paths (scheil_powders.py; pycalphad + open mc_al / mc_ni).
B2 SIMULATION + LITERATURE + MEASURED: liquid cooling rate against droplet size (droplet_model.py),
   literature thresholds for phase selection, and each lot's measured size range (SEM, number D10-D90).
B3 the predictions next to the observations, as a table.
B4 MEASURED: SEM close-ups of particle surfaces (issue 157 and PR 218 images, copied on PR 288's branch).

    python fig_b_phase_selection.py   # figures/fig_b_phase_selection.png
"""

from __future__ import annotations

import io
import json
import subprocess
import textwrap

import numpy as np
import pandas as pd
from PIL import Image

from common import C_4047, C_6063, C_NAB, C_OTHER, DATA, INK, INK2, LIT, REPO, plt, save, style

SRC = "9ae2c3486b67460fde43d0ec637b87d66ae1f26e"  # PR 288 head
SEM = "preliminary-data/sem-eds-atomized-powders"
CLOSEUPS = [
    # path, um per px of the frame, crop (x0, y0, x1, y1) in px, scale bar (um), caption
    (f"{SEM}/nab-c63000-k7m2q9/sem_2548x_particle.png", 0.0531, None, 20,
     "NAB C63000 (k7m2q9), 2,548×. A bright, patchy surface layer (not identified: oxide or condensate) "
     "over a faceted surface."),
    (f"{SEM}/al-lots-issue-157/c3k0n5/sem-3.png", 414.0 / 3072, (300, 230, 1750, 1680), 50,
     "Al 4047 (c3k0n5), 1,000×, SE 5 kV. Radial growth from one site on the surface of one particle; "
     "cell networks on its neighbors."),
    (f"{SEM}/al-lots-issue-157/abc57t/sem-1.png", 118.0 / 3072, (1050, 0, 3072, 2048), 20,
     "Al lot abc57t (alloy not recorded), 3,500×, SE 5 kV. A coarse particle with a polygonal cell "
     "network; fine particles beside it look smooth."),
    (f"{SEM}/al-lots-issue-157/4yghtr/sem-4.png", 567.0 / 3072, (420, 120, 2340, 2040), 100,
     "Al 6063 (4yghtr), 731×, SE 5 kV. Faceted grains, bright flakes and a few rod-like needles "
     "on a coarse particle; teardrop-shaped particles below."),
]
SCHEIL = [("al4047", "Al 4047 (nominal)", C_4047, "-", (5, 0.99, "left", "top")),
          ("al6063", "Al 6063 (nominal)", C_6063, "-", (99, 0.955, "right", "top")),
          ("nab_k7m2q9", "NAB C63000*", C_NAB, "-", (73, 0.30, "left", "center")),
          ("alsi10mg", "AlSi10Mg (reference)", C_OTHER, "--", (22, 0.55, "left", "center"))]
MODEL = [("al4047", "Al 4047", C_4047), ("al6063", "Al 6063", C_6063), ("nab_k7m2q9", "NAB C63000", C_NAB)]
NAB_PSD = (34.8, 46.9, 71.5)  # PR 226 results/summary.md, number-weighted D10, D50, D90 (5,937 particles)
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")

W, H = 12.0, 12.6  # figure size, inches


def box(x, top, w, h):
    """Axes rectangle from inches measured from the figure's top-left corner."""
    return [x / W, 1 - (top + h) / H, w / W, h / H]


def sci(r: float) -> str:
    e = int(np.floor(np.log10(r)))
    m = r / 10 ** e
    if round(m) == 10:
        m, e = 1.0, e + 1
    return f"{m:.0f}×10{str(e).translate(SUP)}"


def load_png(path: str) -> Image.Image:
    blob = subprocess.run(["git", "-C", str(REPO), "show", f"{SRC}:{path}"], check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(blob)).convert("L")


def lot_psd(lot: str) -> tuple[float, float, float]:
    if lot == "k7m2q9":
        return NAB_PSD
    s = json.load(open(DATA / "al-lots-psd" / lot / "summary.json"))["size"]["number"]
    return s["D10"]["value"], s["D50"]["value"], s["D90"]["value"]


def model_rate(dm: pd.DataFrame, key: str, d: float, v0: float = 2.0) -> float:
    g = dm[(dm["alloy_key"] == key) & (dm["x_o2_ppm"] == 20.0) & (dm["v0_m_s"] == v0)].sort_values("d_um")
    return float(np.exp(np.interp(np.log(d), np.log(g["d_um"]), np.log(g["cooling_rate_at_liquidus_K_s"]))))


def panel_scheil(ax, summ):
    for key, lab, col, ls, (tx, ty, ha, va) in SCHEIL:
        s = pd.read_csv(DATA / "scheil" / f"{key}_scheil.csv")
        Tl = summ.loc[key, "scheil_first_solid_C"]
        x = np.clip(np.r_[0.0, Tl - s["T_C"].to_numpy()], 0, None)
        y = np.r_[0.0, s["fraction_solid"].to_numpy()]
        ax.plot(x, y, color=col, ls=ls, lw=2.0 if ls == "-" else 1.5)
        ax.text(tx, ty, lab, color=INK, fontsize=7.5, ha=ha, va=va, fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("degrees below the Scheil liquidus (K)")
    ax.set_ylabel("fraction solid")
    ax.set_title("B1. How each alloy freezes (Scheil, SIMULATION):\n4047 in 3.5 K, AlSi10Mg in 36 K, 6063 in 95 K", loc="left")
    nab_hi = summ.loc["nab_k7m2q9", "eq_liquidus_C"] - 1054.0
    txt = (f"* NAB: the open mc_ni database puts the liquidus {nab_hi:.0f} K above the handbook value (1,054 °C) and has "
           "κ(NiAl) forming first; the handbook freezing range is about 19 K (1,054 to 1,035 °C). Read this curve as a phase sequence, "
           "not as temperatures. Phase amounts: table B3.")
    ax.text(0.30, 0.47, textwrap.fill(txt, 34), transform=ax.transAxes, fontsize=6.6, color=INK2, va="top", ha="left")


def panel_rate(ax, strip, dm):
    for key, lab, col in MODEL:
        g = dm[(dm["alloy_key"] == key) & (dm["x_o2_ppm"] == 20.0)]
        mid, lo, hi = (g[g["v0_m_s"] == v].sort_values("d_um") for v in (2.0, 0.5, 5.0))
        ax.fill_between(mid["d_um"], lo["cooling_rate_at_liquidus_K_s"], hi["cooling_rate_at_liquidus_K_s"], color=col, alpha=0.16, lw=0)
        ax.plot(mid["d_um"], mid["cooling_rate_at_liquidus_K_s"], color=col, ls=(0, (5, 2)), lw=2.0, label=f"{lab}, model")
    ax.legend(title="SIMULATION: droplet model\n(band: ejection 0.5–5 m/s)", loc="upper right", bbox_to_anchor=(1.0, 0.86),
              fontsize=7, title_fontsize=7, alignment="left")
    d = np.geomspace(10, 300, 60)
    ax.plot(d, 2.96e6 * d ** -1.67, color=LIT, lw=1.3, ls=":")
    ax.text(10.6, 4.2e3, "LITERATURE: gas-atomized\nAl-4.5Cu, measured\n(Gianoglio 2021)", fontsize=6.4, color=INK, va="top")
    ax.axhspan(1e2, 1e3, color="#bdbdbd", alpha=0.35, lw=0)
    ax.text(10.6, 3.2e2, "LITERATURE, NAB: β′ martensite above ~10³ K/s; α + κ at ~10²–10³ K/s\n"
            "(cladding and DED; Kuprienko 2025). N2-atomized powder, D50 < 17 µm:\n"
            "α + β′ + κ by XRD (Guerra 2023). No powder-size switch published.", fontsize=6.3, color=INK, va="center")
    for dx, txt, ha, x in ((27, "Al-12.6Si: microcellular (Al)\nbelow ~27 µm", "right", 26), (100, "eutectic-dominant near\n~100 µm (Trivedi 2003)", "left", 104)):
        ax.axvline(dx, ymin=0.2, color=C_4047, lw=1.0, ls=":")
        ax.text(x, 6.5e6, txt, fontsize=6.4, color=INK, va="top", ha=ha)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 300)
    ax.set_ylim(1e2, 1e7)
    ax.set_ylabel("liquid cooling rate at the liquidus (K/s)")
    ax.tick_params(labelbottom=False)
    ax.set_title("B2. Size sets the cooling rate (SIMULATION),\nand the rate selects the phase (LITERATURE)", loc="left")
    # measured size ranges
    for y, (lot, lab, col) in enumerate((("4yghtr", "6063 4yghtr", C_6063), ("c3k0n5", "4047 c3k0n5", C_4047), ("k7m2q9", "NAB k7m2q9", C_NAB))):
        d10, d50, d90 = lot_psd(lot)
        strip.plot([d10, d90], [y, y], color=col, lw=6, solid_capstyle="butt")
        strip.plot([d50], [y], marker="|", ms=9, color="white", mew=2.2)
        strip.text(d10 / 1.05, y, lab, fontsize=6.6, ha="right", va="center", color=INK)
    strip.text(135, 1.0, "MEASURED (SEM): number D10–D90,\nwhite tick at D50", fontsize=6.6, color=INK, ha="left", va="center")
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
    strip.set_xlabel("droplet or particle diameter (µm)")


def panel_table(ax, summ, dm, h_in):
    rates = {}
    for key, lot in (("al4047", "c3k0n5"), ("al6063", "4yghtr"), ("nab_k7m2q9", "k7m2q9")):
        ds = lot_psd(lot)
        rates[key] = " / ".join(sci(model_rate(dm, key, x)) for x in ds) + " K/s at " + " / ".join(f"{x:.0f}" for x in ds) + " µm"
    head = ["Powder (lot)", "Scheil: no diffusion in the solid (SIMULATION)", "Equilibrium: slow cooling (SIMULATION)",
            "Droplet model at the lot's D10 / D50 / D90 (SIMULATION)", "What that rate should select (LITERATURE)", "Observed so far (MEASURED)"]
    rows = [
        ["Al 4047, lot c3k0n5 (nominal Al-12Si; lot chemistry not measured)",
         "(Al) from 581 °C, then the (Al) + Si eutectic at 577.5 °C: a 3.5 K range. Ends (Al) 0.90, Si 0.10.",
         "(Al) 0.89, Si 0.11 at 450 °C.",
         rates["al4047"],
         "Al-12.6Si drops: microcellular (Al) below ~27 µm, eutectic-dominant near 100 µm; nucleation undercooling "
         "~80 K at 27 µm, ~120 K at 15 µm (Trivedi 2003). This lot (55–115 µm) sits between the two, mostly on the eutectic side.",
         "One particle with radial growth from a single surface site; cell networks on others (SE). "
         "No cross-section, XRD or EDS by size class."],
        ["Al 6063, lot 4yghtr (nominal; lot chemistry not measured)",
         "(Al) from 654 °C to fs 0.89; then Al13Fe4 (627 °C), α-AlFeSi (617), Mg2Si and β-AlFeSi (588), π-AlFeMgSi (566) "
         "and Si (559): a 95 K range. Second phases total 0.9 %.",
         "(Al) 0.991, α-Al(Fe,Mn)Si 0.006, Mg2Si 0.004 at 450 °C.",
         rates["al6063"],
         "No 6063 powder data in this PR's literature checks.",
         "Faceted grains, bright flakes and rod-like needles on one coarse particle (SE). Needles not identified; "
         "no EDS on them."],
        ["NAB C63000, lot k7m2q9 (EDS: Al 9.2, Ni 5.3, Fe 3.4, Mn 0.1 wt %; inside the C63000 limits)",
         "κ(NiAl) trace from 1,109 °C*, bcc from 1,102; most liquid freezes near 1,038 °C as bcc (β), then α. "
         "Ends β 0.72, α 0.24, κ 0.04 at 1,026 °C (83 K*). Scheil sums all bcc, so β includes any Fe-rich bcc.",
         "α 0.86, κ(NiAl) 0.10, Fe-rich bcc 0.05 at 550 °C; no Cu-rich β at any temperature*. The real alloy freezes "
         "as β, then forms α below ~1,010 °C (Kuprienko 2025).",
         rates["nab_k7m2q9"] + ": 40–100× above the β′ threshold.",
         "β′ martensite plus α and κ, as in N2-atomized NAB (Guerra 2023). If the model is 12× high, particles above "
         "~130 µm cool below 10³ K/s, so α + κ could appear at the coarse end of the 64–250 µm cut and above it.",
         "A bright, patchy surface layer on a faceted surface (2,548×). Bulk EDS within spec (caliber PR 28). "
         "No XRD, so β′ against α + κ is open."],
    ]
    widths = [0.12, 0.20, 0.17, 0.13, 0.20, 0.18]
    chars = [int(w * 205) for w in widths]
    x = np.r_[0, np.cumsum(widths)]
    lh = 6.6 * 1.25 / 72 / h_in * 1.04  # line height, axes fraction
    y = 1.0
    for j, h in enumerate(head):
        ax.text(x[j] + 0.004, y, textwrap.fill(h, int(chars[j] * 0.8)), fontsize=6.8, fontweight="bold", va="top", color=INK, transform=ax.transAxes)
    y -= 3 * lh + 0.02
    ax.plot([0, 1], [y + 0.01, y + 0.01], color=INK, lw=0.8, transform=ax.transAxes, clip_on=False)
    cols = [C_4047, C_6063, C_NAB]
    for r, row in enumerate(rows):
        cells = [textwrap.fill(c, chars[j]) for j, c in enumerate(row)]
        n = max(c.count("\n") + 1 for c in cells)
        ax.plot([0.0005, 0.0005], [y - 0.005, y - n * lh + 0.005], color=cols[r], lw=4, transform=ax.transAxes, solid_capstyle="butt", clip_on=False)
        for j, c in enumerate(cells):
            ax.text(x[j] + 0.006, y - 0.005, c, fontsize=6.6, va="top", color=INK, transform=ax.transAxes, linespacing=1.25,
                    fontweight="bold" if j == 0 else "normal")
        y -= n * lh + 0.035
        ax.plot([0, 1], [y + 0.012, y + 0.012], color="#d0d0d0", lw=0.6, transform=ax.transAxes, clip_on=False)
    ax.text(0.0, y - 0.005, textwrap.fill(
        "Phase amounts are mole fractions. * mc_ni places the NAB liquidus about 56 K above the handbook value and misses the "
        "high-temperature β field, so read the NAB columns as a sequence (PR 238). Rates come from the droplet model in B2 "
        "at 2 m/s ejection. Not measured in any lot: phase fractions (XRD), microstructure in cross-section (SEM, EBSD), "
        "composition by sieve class (EDS).", 230), fontsize=6.4, va="top", color=INK2, transform=ax.transAxes)
    ax.set_axis_off()
    ax.set_title("B3. Predicted phases next to what has been observed: the gap is the observation column", loc="left")


def panel_sem(fig, top):
    w, gap = 2.55, (W - 0.55 - 0.25 - 4 * 2.55) / 3
    for i, (path, um_px, crop, bar_um, cap) in enumerate(CLOSEUPS):
        ax = fig.add_axes(box(0.55 + i * (w + gap), top + 0.62, w, w))
        im = load_png(path)
        if im.size[1] > 2100:
            im = im.crop((0, 0, im.size[0], 2048))
        if crop:
            im = im.crop(crop)
        a = np.asarray(im)
        ax.imshow(a, cmap="gray", vmin=0, vmax=255)
        h, wpx = a.shape
        L = bar_um / um_px
        x0, y0 = wpx * 0.06, h * 0.93
        ax.plot([x0, x0 + L], [y0, y0], color="white", lw=3, solid_capstyle="butt")
        ax.text(x0 + L / 2, y0 - h * 0.03, f"{bar_um} µm", color="white", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.text(0, 1.02, textwrap.fill(cap, 50), transform=ax.transAxes, fontsize=6.6, color=INK, va="bottom", ha="left")
    fig.text(0.55 / W, 1 - top / H, "B4. What the SEM shows so far (MEASURED): particle surfaces only; no cross-sections, XRD or EBSD yet",
             fontsize=9.5, fontweight="bold", ha="left", va="top")


def main():
    style()
    summ = pd.read_csv(DATA / "scheil" / "summary.csv").set_index("key")
    dm = pd.read_csv(DATA / "droplet_model.csv")
    fig = plt.figure(figsize=(W, H))
    fig.text(0.55 / W, 1 - 0.15 / H, "B. Phase selection: what each powder should contain, and how little of it has been observed",
             fontsize=11.5, fontweight="bold", ha="left", va="top")
    panel_scheil(fig.add_axes(box(0.55, 0.95, 5.0, 3.45)), summ)
    panel_rate(fig.add_axes(box(6.55, 0.95, 5.2, 2.95)), fig.add_axes(box(6.55, 4.0, 5.2, 0.45)), dm)
    panel_table(fig.add_axes(box(0.55, 5.45, 11.2, 2.95)), summ, dm, 2.95)
    panel_sem(fig, 8.55)
    fig.text(0.55 / W, 1 - 11.95 / H, textwrap.fill(
        "Simulation: pycalphad 0.12 and scheil 0.3 with MatCalc's open mc_al v2.032 and mc_ni v2.036 (SHA-256 checked against PR 238). "
        "4047 and 6063 use nominal compositions, since no lot chemistry exists; NAB uses the EDS composition (caliber PR 28). "
        "A solute mass-balance check passes for binary 4047, 6063 and NAB (main solutes within 3 %) but fails for AlSi10Mg (17 % of its Si missing), so its curve is a temperature reference only. "
        "Droplet model: a lumped droplet in still argon with Ranz-Marshall convection, radiation and Scheil latent heat; no "
        "nucleation undercooling. A heat-transfer model of this kind overpredicted measured rates by 10–12× over 20–200 µm "
        "(Gianoglio 2021, doi:10.1007/s11661-021-06325-2). Literature: Trivedi 2003, doi:10.1016/S1359-6454(02)00226-4; "
        "Guerra 2023, doi:10.3390/met13030459; Kuprienko 2025 is a review found by Edison (no DOI reported). "
        "SEM: issue 157 and PR 218 images, copied on PR 288's branch.", 235),
             fontsize=6.3, color=INK2, ha="left", va="top")
    save(fig, "fig_b_phase_selection")


if __name__ == "__main__":
    main()
