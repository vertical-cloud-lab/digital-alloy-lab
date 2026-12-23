"""Figures for the process-trial plan (issue 513): light and dark PNGs in out/.

    python custom-ded/trials/figures.py

fig_windows_*.png  the PR 471 model's published-IR band (0.44-0.76 x the base fusion power) against speed, on a
                   cold plate and on a 400 C plate, for the X2 and the MX, with the coarse ladders, each machine's
                   maximum and the power that would mean 1 kW is enough on CuDED-1 (decision map row 1).
fig_decision_*.png the effective absorptance CuDED-1 needs for a 1 or 1.5 kW laser, against the published band.

Table views: out/plan_summary.md sections 1, 2 and 10, and out/decision_thresholds.csv.
Colors: the dataviz skill's reference palette, slots 1 and 2 (validated light and dark).
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import plan  # noqa: E402

THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  s1="#257de0", s2="#f47230", dots="#666666"),
    "dark": dict(surface="#191919", ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                 s1="#338ced", s2="#e76624", dots="#9c9c9c"),
}
SPEEDS = np.linspace(4.0, 16.0, 13)
ALLOY_NAME = {"NAB": "NAB", "CuNi90": "CuNi 90/10"}


def style(ax, t):
    ax.set_facecolor(t["surface"])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(t["axis"])
        ax.spines[side].set_linewidth(1.0)
    ax.tick_params(colors=t["ink2"], labelsize=9, length=0)
    ax.grid(True, color=t["grid"], linewidth=0.8, linestyle="-")
    ax.set_axisbelow(True)


def band_curves(mkey, akey, T0):
    m = plan.MACHINES[mkey]
    lo, hi, cut = [], [], []
    for v in SPEEDS:
        th = plan.thresholds(akey, m["spot"] / 4, m["w"], m["h_levels"][0], T0, v)
        lo.append(th["P_band_lo_plate"])
        hi.append(th["P_band_hi_plate"])
        # the delivered power on this machine that means CuDED-1 makes the same case at 1 kW (decision map row 1)
        ref = plan.thresholds(akey, plan.REF["spot"] / 4, plan.REF["w"], plan.REF["h"], T0, v)
        eta = plan.MARGIN * ref["P_fusion_plate"] * ref["A_pool_base"] / plan.DELIVERED_W["1 kW"]
        cut.append(th["P_fusion_plate"] * ref["A_pool_base"] / eta)
    return np.array(lo), np.array(hi), np.array(cut)


def fig_windows(theme):
    t = THEMES[theme]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.4), dpi=200, facecolor=t["surface"])
    for i, mkey in enumerate(("X2", "MX")):
        m = plan.MACHINES[mkey]
        for j, akey in enumerate(("NAB", "CuNi90")):
            ax = axes[i, j]
            style(ax, t)
            ytop = 1750 if mkey == "X2" else 700
            lo25, hi25, cut = band_curves(mkey, akey, 25)
            lo400, hi400, _ = band_curves(mkey, akey, 400)
            ax.fill_between(SPEEDS, lo25, hi25, color=t["s1"], alpha=0.10, linewidth=0)
            ax.plot(SPEEDS, lo25, color=t["s1"], lw=2, solid_capstyle="round")
            ax.plot(SPEEDS, hi25, color=t["s1"], lw=2, solid_capstyle="round", label="published-IR band, cold plate")
            ax.fill_between(SPEEDS, lo400, hi400, color=t["s2"], alpha=0.10, linewidth=0)
            ax.plot(SPEEDS, lo400, color=t["s2"], lw=2, solid_capstyle="round")
            ax.plot(SPEEDS, hi400, color=t["s2"], lw=2, solid_capstyle="round", label="published-IR band, 400 °C plate")
            vv = [v for v in m["speeds"] for _ in m["ladder"]]
            pp = [P for _ in m["speeds"] for P in m["ladder"]]
            ax.scatter(vv, pp, s=22, color=t["dots"], edgecolors=t["surface"], linewidths=1.0, zorder=4,
                       label="planned tracks (coarse ladder, cold plate)")
            ax.axhline(m["P_max"], color=t["ink2"], lw=1.5, ls=(0, (6, 4)), zorder=3)
            ax.plot(SPEEDS, cut, color=t["ink2"], lw=1.5, ls=(0, (2, 3)), zorder=3)
            ax.set_ylim(0, ytop)
            ax.set_xlim(3.5, 19.5)
            ax.set_xticks([5, 10, 15])
            dy = 0.015 * ytop
            ax.text(16.3, m["P_max"] + dy, f"machine maximum,\n{m['P_max']:,.0f} W", color=t["ink2"], fontsize=8,
                    va="bottom")
            c10 = float(np.interp(10.0, SPEEDS, cut))
            ax.text(16.3, cut[-1] - dy, f"fused at or below\nthis line: 1 kW is\nenough on CuDED-1\n"
                    f"({c10:,.0f} W at 10 mm/s)", color=t["ink2"], fontsize=8, va="top")
            spot = f"{m['spot'] * 1e3:g} mm spot"
            ax.set_title(f"{m['label'].split(' ', 1)[1]} ({spot}), {ALLOY_NAME[akey]}", color=t["ink"], fontsize=10,
                         loc="left", pad=6)
            if i == 1:
                ax.set_xlabel("Scan speed (mm/s)", color=t["ink2"], fontsize=9)
            if j == 0:
                ax.set_ylabel("Delivered laser power (W)", color=t["ink2"], fontsize=9)
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    h, lab = axes[0, 0].get_legend_handles_labels()
    leg = fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.055, 0.952), ncol=3, frameon=False, fontsize=9)
    for txt in leg.get_texts():
        txt.set_color(t["ink2"])
    fig.suptitle("The MX's ladder spans most of the cold-plate band; the X2's reaches only its bottom, "
                 "or most of the 400 °C band", x=0.06, ha="left", y=0.995, color=t["ink"], fontsize=11)
    fig.text(0.06, 0.957, "Delivered power at which a track first fuses (PR 471 model, published-IR absorptance); "
             "layers 0.4 mm on the X2, 0.12 mm on the MX", color=t["ink2"], fontsize=9, ha="left")
    fig.text(0.06, 0.012, "Model: PR 471 melt-pool model via plan.py; band = 0.44–0.76 × the fusion power at the base "
             "liquid-pool absorptance. Table view: out/plan_summary.md, sections 1, 2 and 10.",
             color=t["ink2"], fontsize=7.5, ha="left")
    fig.tight_layout(rect=(0.02, 0.03, 1, 0.925))
    out = os.path.join(plan.OUT, f"fig_windows_{theme}.png")
    fig.savefig(out, facecolor=t["surface"])
    plt.close(fig)
    return out


def fig_decision(theme):
    t = THEMES[theme]
    dec = plan.decision_thresholds()
    rows = []
    for akey in ("NAB", "CuNi90"):
        for case, label in (("plate, 25 C", "pads, cold plate"), ("plate, 400 C", "pads, 400 °C plate"),
                            ("wall, 25 C", "one-bead walls, cold")):
            d = {r["laser"]: r for r in dec if r["alloy"] == akey and r["v_mm_s"] == 10.0 and r["case"] == case}
            band = [float(x) for x in d["1 kW"]["published_band_eta"].split("-")]
            rows.append((f"{ALLOY_NAME[akey]}: {label}", band, d["1 kW"]["eta_needed"], d["1.5 kW"]["eta_needed"]))
    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=200, facecolor=t["surface"])
    style(ax, t)
    ax.grid(True, axis="x", color=t["grid"], linewidth=0.8)
    ax.grid(False, axis="y")
    ys = np.arange(len(rows))[::-1]
    for y, (label, band, e10, e15) in zip(ys, rows):
        ax.plot(band, [y, y], color=t["ink2"], lw=8, alpha=0.18, solid_capstyle="round", zorder=1)
        ax.scatter([e15], [y], s=70, color=t["s2"], edgecolors=t["surface"], linewidths=2, zorder=3,
                   label="needed for 1.5 kW" if y == ys[0] else None)
        ax.scatter([e10], [y], s=70, color=t["s1"], edgecolors=t["surface"], linewidths=2, zorder=4,
                   label="needed for 1 kW" if y == ys[0] else None)
    ax.plot([], [], color=t["ink2"], lw=8, alpha=0.18, label="published-IR band")
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], color=t["ink"], fontsize=9)
    ax.set_xlim(0, 0.5)
    ax.set_xlabel("Effective absorptance (delivered to absorbed power)", color=t["ink2"], fontsize=9)
    ax.spines["left"].set_visible(False)
    leg = ax.legend(loc="lower left", bbox_to_anchor=(-0.01, 1.01), ncol=3, frameon=False, fontsize=9)
    for txt in leg.get_texts():
        txt.set_color(t["ink2"])
    fig.suptitle("1 kW makes walls anywhere in the published band; pads need 1.5 kW, or 1 kW on a 400 °C plate "
                 "if the absorptance is at least 0.31",
                 x=0.02, ha="left", y=0.985, color=t["ink"], fontsize=11)
    fig.text(0.02, 0.915, "Effective absorptance CuDED-1 needs at 10 mm/s with a 1.3× margin (dots), against the "
             "published-IR band (gray bar)", color=t["ink2"], fontsize=9, ha="left")
    fig.text(0.02, 0.012, "Absorptance at or right of a dot: that laser makes the case. Model: plan.py "
             "decision_thresholds(), with 900 W and 1,350 W at the work (estimate).\nTable view: "
             "out/decision_thresholds.csv.", color=t["ink2"], fontsize=7.5, ha="left")
    fig.subplots_adjust(left=0.25, right=0.97, top=0.79, bottom=0.2)
    out = os.path.join(plan.OUT, f"fig_decision_{theme}.png")
    fig.savefig(out, facecolor=t["surface"])
    plt.close(fig)
    return out


if __name__ == "__main__":
    for theme in THEMES:
        print(fig_windows(theme))
        print(fig_decision(theme))
