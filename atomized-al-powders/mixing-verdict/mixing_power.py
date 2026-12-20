#!/usr/bin/env python3
"""Can the 5 kV EDS data tell whether the Oct 2 mixed charge (u23y78) homogenized? (issue 159)

Uses the per-spectrum Si Ka/Al Ka and Mg Ka/Al Ka ratios already fitted in ../data/box-2026-12-19/edx_sessions.csv
(three sessions: Oct 26, Oct 28, Dec 17) and the weighed charge:

- the 6063 cup read 35.885 g on the balance in the Sep 30 doser video (https://youtu.be/QXSj0j1OqL8?t=1240;
  powder-doser data/opt/production-al4047-atomizer-cups/README.md @ 5252021 calls it "probably the cup that took
  the 09-30 dose")
- 8.0010 g of lot 9fxeqt dosed straight into it (powder-doser PR 166, comment 5920106530)
- the 6063 plug was never weighed; 4.995 g computed from its dimensions (byu-vcl PR 232)
So 16.4 wt % powder if 35.885 g is the bare cup, and 18.2 % if it already included the plug.

It compares the shift the straight line predicts for u23y78 with two noise levels:
1. the scatter between areas and sessions of the same stub (what the earlier sections used), and
2. the scatter between the means of different lots that read as the same alloy (4yghtr, lo7ty1, by02uy).

    python mixing_power.py                       # tables and figures/mixing_power.png
    python mixing_power.py --box-dir /tmp/files  # also figures/eds_areas_dec17.jpg, from the Dec 17 TIFFs on Box

Writes data/lot_means.csv and data/mixing_test.csv next to this script.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SESSIONS = ROOT / "data" / "box-2026-12-19" / "edx_sessions.csv"
OUT = HERE / "data"
FIG = ROOT / "figures"

CUP_G, POWDER_G, PLUG_G = 35.885, 8.0010, 4.995
F_CHARGED = POWDER_G / (CUP_G + POWDER_G + PLUG_G)  # 0.164: 35.885 g is the bare cup
F_RANGE = (F_CHARGED, POWDER_G / (CUP_G + POWDER_G))  # up to 0.182 if 35.885 g included the plug

PACKED, BASE, MIX = "9fxeqt", "4yghtr", "u23y78"
SAME_ALLOY_LOTS = ["4yghtr", "lo7ty1", "by02uy"]  # read like 6063 (lo7ty1 and by02uy: alloy not recorded)
LOT_ORDER = ["4yghtr", "lo7ty1", "by02uy", "u23y78", "9fxeqt", "c3k0n5"]
LOT_LABEL = {"4yghtr": "4yghtr\n6063\n(Oct 6)", "lo7ty1": "lo7ty1\nreads as\n6063", "by02uy": "by02uy\nreads as\n6063",
             "u23y78": "u23y78\nmixed charge\n(Oct 2)", "9fxeqt": "9fxeqt\npacked powder\n(logged 4047)",
             "c3k0n5": "c3k0n5\n4047 rods\n(Oct 22)"}
# Same session colors as figures/edx_sessions.png (validated light-mode categorical palette), plus a marker per session
SESSION_STYLE = {"2026-10-26": ("#257de0", "o", "Oct 26"), "2026-10-28": ("#f47230", "s", "Oct 28"),
                 "2026-12-17": ("#00b894", "D", "Dec 17")}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def load() -> pd.DataFrame:
    d = pd.read_csv(SESSIONS)
    d = d[~d.lot.isin(["AlSi10Mg", "Al standard"])].copy()
    # one single-particle spot (4yghtr, Oct 26) is not an area scan; it is plotted but left out of the lot means
    d["area_scan"] = d.area != "spot"
    return d


def lot_means(d: pd.DataFrame) -> pd.DataFrame:
    a = d[d.area_scan]
    g = a.groupby("lot").agg(n=("Si_over_Al", "size"), si=("Si_over_Al", "mean"), si_sd=("Si_over_Al", "std"),
                             mg=("Mg_over_Al", "mean"), mg_sd=("Mg_over_Al", "std"),
                             si_count_err=("d_Si_over_Al", lambda s: float(np.sqrt((s ** 2).sum()) / len(s))),
                             mg_count_err=("d_Mg_over_Al", lambda s: float(np.sqrt((s ** 2).sum()) / len(s))))
    # Standard error of the mean from the scatter between a lot's areas and sessions, as in the earlier sections. The
    # per-spectrum fit errors are scaled by the fit's reduced chi-square (8-14), so they include model mismatch and
    # overstate the random error about threefold; they are used only for lots with a single spectrum.
    g["si_se"] = (g.si_sd / np.sqrt(g.n)).fillna(g.si_count_err)
    g["mg_se"] = (g.mg_sd / np.sqrt(g.n)).fillna(g.mg_count_err)
    return g.reindex([l for l in LOT_ORDER + sorted(set(g.index) - set(LOT_ORDER)) if l in g.index])


def mixing_test(g: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for el in ("si", "mg"):
        r4, r6, rm = g.loc[PACKED, el], g.loc[BASE, el], g.loc[MIX, el]
        s4, s6, sm = g.loc[PACKED, f"{el}_se"], g.loc[BASE, f"{el}_se"], g.loc[MIX, f"{el}_se"]
        span = r4 - r6
        f_hat = (rm - r6) / span
        # 1) within-stub scatter only
        se1 = np.sqrt((sm ** 2 + s6 ** 2) / span ** 2 + (f_hat * np.sqrt(s4 ** 2 + s6 ** 2) / span) ** 2)
        # 2) plus a lot-to-lot term for every lot (each lot is one run, with its own offset)
        lots = g.loc[SAME_ALLOY_LOTS, el]
        s_lot = float(lots.std(ddof=1))
        se2 = np.sqrt((sm ** 2 + s6 ** 2 + 2 * s_lot ** 2) / span ** 2
                      + (f_hat * np.sqrt(s4 ** 2 + s6 ** 2 + 2 * s_lot ** 2) / span) ** 2)
        shift = F_CHARGED * span
        shift_hi = F_RANGE[1] * span
        # lots per group to see that shift at 80 % power, two-sided alpha 0.05, with lot-to-lot scatter s_lot
        n_needed = 2 * (1.959964 + 0.841621) ** 2 * (s_lot / shift) ** 2
        rows.append(dict(ratio=f"{el.capitalize()} Ka/Al Ka", packed_9fxeqt=r4, base_4yghtr=r6, mixture_u23y78=rm,
                         f_charged=F_CHARGED, f_charged_lo=F_RANGE[0], f_charged_hi=F_RANGE[1],
                         predicted_mixture=r6 + shift, expected_shift=shift, measured_shift=rm - r6,
                         sd_between_same_alloy_lots=s_lot, f_implied=f_hat,
                         f_se_within_stub=se1, sigma_below_charged_within_stub=(F_CHARGED - f_hat) / se1,
                         f_se_with_lot_scatter=se2, sigma_below_charged_with_lot_scatter=(F_CHARGED - f_hat) / se2,
                         sigma_below_charged_hi_with_lot_scatter=(F_RANGE[1] - f_hat) / se2,
                         expected_shift_if_plug_included=shift_hi,
                         shift_over_lot_sd=shift / s_lot, lots_per_group_for_80pct_power=n_needed))
    return pd.DataFrame(rows)


def figure(d: pd.DataFrame, g: pd.DataFrame, t: pd.DataFrame, out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw={"width_ratios": [1.65, 1]})
    x = {lot: i for i, lot in enumerate(LOT_ORDER)}
    si = t.set_index("ratio").loc["Si Ka/Al Ka"]
    # predicted band for the mixture at the charged fraction, with the lot-to-lot scatter around it
    xm = x[MIX]
    a.axhspan(si.base_4yghtr - si.sd_between_same_alloy_lots, si.base_4yghtr + si.sd_between_same_alloy_lots,
              color="#f2f2f2", zorder=0, lw=0)
    a.axhline(si.base_4yghtr, color=INK2, lw=1, ls=":", zorder=1)
    a.text(-0.45, 0.0006, "gray band: the 6063 lot (dotted) ± the SD between the means of the three lots that read as 6063",
           ha="left", va="bottom", fontsize=7.5, color=INK2)
    a.plot([xm - 0.3, xm + 0.3], [si.predicted_mixture] * 2, color=INK, lw=2, zorder=3)
    a.annotate(f"straight line from 4yghtr to 9fxeqt\nat the charged {F_CHARGED:.1%} powder\n(+{si.expected_shift:.4f} over 6063)",
               xy=(xm - 0.05, si.predicted_mixture + 0.0001), xytext=(xm - 1.45, si.predicted_mixture + 0.0040),
               fontsize=7.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    for _, r in d.iterrows():
        if r.lot not in x:
            continue
        col, mk, _ = SESSION_STYLE[r.date]
        jitter = {"broad": -0.12, "cluster": 0.12, "area": 0.0, "spot": 0.0}.get(r.area, 0.0)
        a.errorbar(x[r.lot] + jitter, r.Si_over_Al, yerr=r.d_Si_over_Al, fmt=mk, ms=7 if r.area_scan else 5,
                   mfc=col if r.area_scan else "white", mec="white" if r.area_scan else col, mew=1.5 if r.area_scan else 1.2,
                   ecolor=col, elinewidth=1, capsize=0, zorder=4)
    for lot in LOT_ORDER:
        a.plot([x[lot] - 0.25, x[lot] + 0.25], [g.loc[lot, "si"]] * 2, color=INK2, lw=1, zorder=2)
    a.set_xticks(range(len(LOT_ORDER)), [LOT_LABEL[l] for l in LOT_ORDER], fontsize=7.5)
    a.set_ylabel("Si Kα / Al Kα (net counts, 5 kV)")
    a.set_ylim(0.0, 0.0165)
    a.grid(axis="y", color=GRID, lw=0.6)
    a.set_axisbelow(True)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    handles = [plt.Line2D([], [], ls="", marker=m, mfc=c, mec="white", ms=7, label=lab)
               for c, m, lab in SESSION_STYLE.values()]
    handles.append(plt.Line2D([], [], ls="", marker="o", mfc="white", mec="#257de0", ms=5, label="single particle"))
    handles.append(plt.Line2D([], [], color=INK2, lw=1, label="lot mean (area scans)"))
    a.legend(handles=handles, loc="upper left", fontsize=7.5, frameon=False, ncol=2)
    a.set_title("A. Lots on the 5 kV Si/Al scale; bar: where full mixing puts u23y78", loc="left", fontsize=9)

    # B: implied powder fraction under the two noise models
    rows = [("Si/Al, scatter within a stub", si.f_implied, si.f_se_within_stub),
            ("Si/Al, + scatter between lots", si.f_implied, si.f_se_with_lot_scatter)]
    mg = t.set_index("ratio").loc["Mg Ka/Al Ka"]
    rows += [("Mg/Al, scatter within a stub", mg.f_implied, mg.f_se_within_stub),
             ("Mg/Al, + scatter between lots", mg.f_implied, mg.f_se_with_lot_scatter)]
    for i, (lab, f, se) in enumerate(rows):
        yv = len(rows) - 1 - i
        b.errorbar(f, yv, xerr=1.96 * se, fmt="o", color=INK, ms=7, mec="white", mew=1.5, elinewidth=1.2, capsize=0)
        b.text(-0.95, yv + 0.22, lab, fontsize=7.5, color=INK, va="bottom")
    b.axvline(0, color=INK2, lw=1, ls=":")
    b.axvspan(F_RANGE[0], F_RANGE[1], color="#bdbdbd", lw=0)
    b.text(0.0, len(rows) - 0.25, "no powder\nin product", fontsize=7.5, color=INK2, ha="right")
    b.text(F_RANGE[1] + 0.02, len(rows) - 0.25, f"charged\n{F_RANGE[0]:.3f}–{F_RANGE[1]:.3f}", fontsize=7.5, color=INK,
           ha="left")
    b.set_xlim(-1.0, 1.0)
    b.set_ylim(-0.6, len(rows) + 0.2)
    b.set_yticks([])
    b.set_xlabel("4047-powder fraction implied by the mixture (95 % interval)")
    b.grid(axis="x", color=GRID, lw=0.6)
    b.set_axisbelow(True)
    for s in ("top", "right", "left"):
        b.spines[s].set_visible(False)
    b.set_title("B. Implied fraction: within-stub vs between-lot noise", loc="left", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=170)
    plt.close(fig)


def eds_area_figure(box_dir: Path, out: Path) -> pd.DataFrame:
    """Montage of the SEM image Ronnie saved for each Dec 17 EDX area, with the SEM's own record of each."""
    from PIL import Image, ImageDraw, ImageFont
    Image.MAX_IMAGE_PIXELS = None
    files = {("9fxeqt", "cluster"): "9fxeqt edx area.tif", ("9fxeqt", "broad"): "9fxeqt edx broader area_003.tif",
             ("c3k0n5", "cluster"): "c3k0n5 edx area_001.tif", ("c3k0n5", "broad"): "c3k0n5 edx broader area_002.tif",
             ("u23y78", "cluster"): "u23y78 edx area.tif", ("u23y78", "broad"): "u23y78 edx broader area_001.tif",
             ("4yghtr", "cluster"): "4yghtr edx scanned area.tif", ("4yghtr", "broad"): "4yghtr edx scanned broader area.tif"}
    order = ["9fxeqt", "c3k0n5", "u23y78", "4yghtr"]
    title = {"9fxeqt": "9fxeqt (packed powder, logged 4047)", "c3k0n5": "c3k0n5 (4047 rods)",
             "u23y78": "u23y78 (mixed charge)", "4yghtr": "4yghtr (6063)"}
    W, BAR, HEAD = 700, 0, 34
    rows, meta = [], []
    tiles = {}
    for (lot, area), name in files.items():
        hits = [p for p in box_dir.iterdir() if p.name.endswith("__" + name)]
        if not hits:
            raise SystemExit(f"missing {name} in {box_dir}")
        im = Image.open(hits[0])
        raw = im.tag_v2.get(34682)
        s = raw if isinstance(raw, str) else (raw or b"").decode("latin-1", "replace")
        get = lambda k: (re.search(rf"^{k}=(.*)$", s, re.M) or [None, ""])[1].strip()
        meta.append(dict(lot=lot, area=area, file=name, date=get("Date"), time=get("Time"), hv_V=get("HV"),
                         beam_current_A=get("BeamCurrent"), hfw_m=get("HFW"), pixel_m=get("PixelWidth"),
                         wd_m=get("WD")))
        g = im.convert("L")
        g = g.resize((W, int(W * g.size[1] / g.size[0])), Image.LANCZOS)
        tiles[(lot, area)] = g
    th = tiles[("9fxeqt", "cluster")].size[1]
    sheet = Image.new("L", (W * 4, HEAD + th * 2 + 26), 255)
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
        small = ImageFont.truetype("DejaVuSans.ttf", 14)
    except OSError:
        font = small = ImageFont.load_default()
    for c, lot in enumerate(order):
        dr.text((c * W + 8, 8), title[lot], fill=25, font=font)
        for r, area in enumerate(["cluster", "broad"]):
            sheet.paste(tiles[(lot, area)], (c * W, HEAD + r * th))
    dr.text((8, HEAD + 2 * th + 5), "Top: the dense \"cluster\" area of each lot; bottom: the low-magnification \"broad\" "
            "area. Ronnie's images of each EDX field, Dec 17, 2026 (data bars: the SEM's own record).", fill=60, font=small)
    sheet.save(out, quality=82, optimize=True)
    return pd.DataFrame(meta)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--box-dir", type=Path, help="folder with the Dec 17 EDX-area TIFFs downloaded from the Box copy")
    a = ap.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    d = load()
    g = lot_means(d)
    g.to_csv(OUT / "lot_means.csv", float_format="%.5f")
    t = mixing_test(g)
    t.to_csv(OUT / "mixing_test.csv", index=False, float_format="%.5f")
    print(g[["n", "si", "si_sd", "si_se", "mg", "mg_sd", "mg_se"]].round(5).to_string())
    print(t.T.to_string())
    figure(d, g, t, FIG / "mixing_power.png")
    if a.box_dir:
        m = eds_area_figure(a.box_dir, FIG / "eds_areas_dec17.jpg")
        m.to_csv(OUT / "eds_area_images.csv", index=False)
        print(m.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
