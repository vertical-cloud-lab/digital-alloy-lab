#!/usr/bin/env python3
"""Figure E: evidence map. For each quantity and each powder, is there a measurement, a simulation,
only literature, or nothing? Also writes data/evidence_map.csv, which README.md's evidence table follows.

    python fig_e_evidence_map.py   # figures/fig_e_evidence_map.png, data/evidence_map.csv
"""

from __future__ import annotations

import textwrap

import pandas as pd
from matplotlib.patches import Rectangle

from common import DATA, INK, INK2, plt, save, style

COLS = ["NAB C63000\nlot k7m2q9 (Oct 27)", "Al 4047\nlot c3k0n5 (Oct 22)", "Al 6063\nlot 4yghtr (Oct 6)",
        "Al, alloy not recorded\n5 lots", "AlSi10Mg, commercial\n(Utah coupons)"]
# status: M measured, S simulation, L literature only, G gap, N not applicable
ROWS = [
    ("Size distribution (SEM)",
     [("M", "5,937 particles, 9 fields (PR 226)"), ("M", "725 particles, 2 fields"), ("M", "1,101 particles, 2 fields"),
      ("M", "3,426 particles; 3 lots have burned-in labels"), ("G", "not sized here")]),
    ("Shape and satellites by size class",
     [("M", "satellite odds ×5.0 per doubling (fig. A)"), ("M", "no trend, ×0.7 (fig. A)"), ("M", "×2.7 per doubling (fig. A)"),
      ("M", "×1.7 and ×3.1 in 2 clean lots"), ("G", "")]),
    ("Surface morphology (SEM close-ups)",
     [("M", "patchy surface layer (fig. B4)"), ("M", "radial growth from one site (B4)"), ("M", "faceted grains, needles (B4)"),
      ("M", "cell network, abc57t (B4)"), ("G", "")]),
    ("Bulk composition",
     [("M", "EDS 10–20 kV: in C63000 spec (caliber PR 28)"), ("G", "no EDS; nominal used"), ("M", "EDS spectrum screenshot, not quantified"),
      ("M", "spectrum screenshots for 4 lots"), ("M", "coupon EDS: 1 valid run of 17; vendor certificate")]),
    ("Composition by sieve class",
     [("G", "ICP on sieve cuts planned"), ("G", ""), ("G", ""), ("G", ""), ("G", "")]),
    ("Phases (XRD, EBSD, cross-section)",
     [("L", "β′ + α + κ expected (Guerra 2023)"), ("L", "eutectic vs cellular by size (Trivedi 2003)"), ("G", "no powder literature checked"),
      ("G", ""), ("G", "")]),
    ("Solidification path (Scheil, equilibrium)",
     [("S", "mc_ni, qualitative (fig. B1)"), ("S", "mc_al (fig. B1)"), ("S", "mc_al (fig. B1)"), ("G", "alloy unknown"),
      ("S", "mc_al (fig. B1)")]),
    ("Cooling rate against size",
     [("S", "4×10⁴–1×10⁵ K/s over D10–D90 (B2)"), ("S", "7×10³–3×10⁴ K/s (B2)"), ("S", "1×10⁴–1×10⁵ K/s (B2)"),
      ("G", ""), ("N", "")]),
    ("Chamber O₂ during the pour",
     [("M", "24 ppm logged, 240 during the pour (video)"), ("M", "18 ppm, before the pour only"), ("M", "19 rising to 140 ppm"),
      ("G", "lots not matched to runs"), ("N", "")]),
    ("Powder oxygen (inert gas fusion)",
     [("G", "planned; UA CuAl9.5Fe 125 ppm (Müller 2023)"), ("G", "planned"), ("G", "planned"), ("G", ""),
      ("L", "GA powder ~500 ppm (Raza 2021)")]),
    ("Oxide thickness by size class",
     [("S", "film and in-flight bounds (fig. C1)"), ("S", "film and in-flight bounds (C1)"), ("S", "film and in-flight bounds (C1)"),
      ("G", ""), ("L", "~4 nm on virgin GA powder (Raza 2021)")]),
    ("Yield, weighed",
     [("M", "91 % <250 µm, ~17 % <63 µm (fig. D1)"), ("G", "not weighed"), ("G", "not weighed"), ("G", "not weighed"), ("N", "bought")]),
    ("Flow and packing (Hall, tap density)",
     [("G", ""), ("G", ""), ("G", ""), ("G", ""), ("M", "26 tilt-flow trials (powder-doser repo)")]),
    ("LPBF parts from the powder",
     [("G", ""), ("G", ""), ("G", ""), ("G", ""), ("M", "tensile n = 4 valid of 5: UTS 376 ± 10 MPa (PR 288); no high-T")]),
]
STYLE = {"M": ("#3d3d3d", "white", "● measured"), "S": ("#9a9a9a", INK, "◐ simulation"), "L": ("#dedede", INK, "○ literature only"),
         "G": ("white", INK2, "× gap"), "N": ("white", "#b0b0b0", "n/a")}
GLYPH = {"M": "●", "S": "◐", "L": "○", "G": "×", "N": ""}


def main():
    style()
    W, H = 12.0, 8.9
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.set_axis_off()
    x0, lab_w, col_w, top, row_h = 0.45, 2.45, 1.8, 1.55, 0.47
    ax.text(x0, 0.32, "E. Evidence map: what has been measured, simulated or only read about, for each powder",
            fontsize=11.5, fontweight="bold", va="top")
    for k, (code, (fc, tc, lab)) in enumerate(STYLE.items()):
        if code == "N":
            continue
        bx = x0 + k * 1.75
        ax.add_patch(Rectangle((bx, 0.72), 0.32, 0.22, fc=fc, ec="#9c9c9c", lw=0.8, ls="--" if code == "G" else "-"))
        ax.text(bx + 0.4, 0.83, lab, fontsize=8, va="center", color=INK)
    for j, c in enumerate(COLS):
        ax.text(x0 + lab_w + j * col_w + col_w / 2, top - 0.08, c, fontsize=7.6, fontweight="bold", ha="center", va="bottom", color=INK)
    counts = {k: 0 for k in STYLE}
    rows_out = []
    for i, (q, cells) in enumerate(ROWS):
        y = top + i * row_h
        ax.text(x0, y + row_h / 2, q, fontsize=7.6, va="center", color=INK, fontweight="bold")
        for j, (code, txt) in enumerate(cells):
            fc, tc, _ = STYLE[code]
            bx = x0 + lab_w + j * col_w
            ax.add_patch(Rectangle((bx + 0.03, y + 0.03), col_w - 0.06, row_h - 0.06, fc=fc,
                                   ec="#9c9c9c" if code in ("G", "N") else fc, lw=0.8, ls="--" if code == "G" else "-"))
            body = txt if txt else {"G": "gap", "N": "n/a"}.get(code, "")
            text = f"{GLYPH[code]} {body}".strip()
            ax.text(bx + 0.1, y + row_h / 2, textwrap.fill(text, 31), fontsize=6.3, va="center", ha="left", color=tc, linespacing=1.15)
            counts[code] += 1
            rows_out.append(dict(quantity=q, powder=COLS[j].replace("\n", ", "), status={"M": "measured", "S": "simulation",
                                 "L": "literature only", "G": "gap", "N": "not applicable"}[code], note=txt))
    yb = top + len(ROWS) * row_h + 0.2
    n_all = sum(counts.values()) - counts["N"]
    ax.text(x0, yb, textwrap.fill(
        f"Of {n_all} applicable cells, {counts['M']} hold a measurement, {counts['S']} a simulation only, {counts['L']} literature only, and "
        f"{counts['G']} nothing. The measurements are almost all of size, shape and surface; nothing yet ties a powder's chemistry, phases or "
        "oxygen to its size class, and no part has been printed from the lab's own powder. Sources: PR 226 (NAB size and shape), PR 286 "
        "(run table), PR 288 (Al SEM, Utah coupons and EDS), caliber PR 28 (NAB EDS), this folder (segmentation of the Al lots, Scheil, the "
        "droplet model). Everything from this repo is on unmerged PR branches.", 200), fontsize=7, color=INK2, va="top")
    pd.DataFrame(rows_out).to_csv(DATA / "evidence_map.csv", index=False)
    save(fig, "fig_e_evidence_map")
    print(counts)


if __name__ == "__main__":
    main()
