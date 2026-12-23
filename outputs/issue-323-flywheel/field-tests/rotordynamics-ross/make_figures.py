"""Figures for the ROSS field test (reads the CSV/JSON written by task1..task3).

Run: /tmp/sci/bin/python make_figures.py
"""
import csv
import json
import os
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DPI = 120
LW = 2 * 72 / DPI  # 2 px lines
MS = 8 * 72 / DPI  # 8 px markers
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
BANDC = "#ececec"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#bdbdbd", "xtick.color": INK2,
    "ytick.color": INK2, "axes.titlecolor": INK, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "font.size": 9, "axes.titlesize": 10, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
})


def load_csv(name):
    with open(os.path.join(HERE, name)) as f:
        return list(csv.DictReader(f))


base = json.load(open(os.path.join(HERE, "baseline_4340.json")))
WMAX_RPM = base["omega_max_rpm"]
BAND = (0.5 * WMAX_RPM, WMAX_RPM)

# ---------------- (i) Campbell diagram -------------------------------------------------
camp = load_csv("campbell_baseline_4340.csv")
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
YMAX = 260.0
titles = {"AMB": "Magnetic bearings (k = 2e7 N/m, c = 2e4 N s/m)",
          "stiff": "Stiff rolling bearings (k = 5e8 N/m, c = 2e3 N s/m)"}
for ax, bname in zip(axes, ["AMB", "stiff"]):
    fam = defaultdict(list)
    for r in camp:
        if r["bearing"] != bname:
            continue
        f = float(r["freq_hz"])
        shape = "tilt" if "tilt" in r["kind"] or "conical" in r["kind"] else "transl"
        sp = float(r["speed_rpm"])
        whirls = ["forward", "backward"] if r["whirl"] == "mixed" else [r["whirl"]]
        for w in whirls:
            fam[(w, shape)].append((sp, f))
    ax.axvspan(*BAND, color=BANDC, lw=0, zorder=0)
    x1 = np.array([0, 1.2 * WMAX_RPM])
    ax.plot(x1, x1 / 60.0, color=INK2, lw=LW, zorder=2)
    for (w, shape), pts in fam.items():
        pts = np.array(sorted(pts))
        # lowest branch of each family at each speed
        sps = np.unique(pts[:, 0])
        low = np.array([pts[pts[:, 0] == s, 1].min() for s in sps])
        col = CAT[0] if w == "forward" else CAT[1]
        ax.plot(sps, low, color=col, lw=LW, zorder=4 if w == "forward" else 3)
    case = base["cases"][bname]
    for c in case["forward_criticals"]:
        ax.plot(c["rpm"], c["rpm"] / 60, "o", ms=MS, mfc="white", mec=INK, mew=1.0, zorder=5)
        ax.annotate(f'{c["rpm"]:.0f} rpm', (c["rpm"], c["rpm"] / 60), xytext=(8, -12),
                    textcoords="offset points", color=INK, fontsize=8.5)
    for c in case["backward_criticals"]:
        ax.plot(c["rpm"], c["rpm"] / 60, "o", ms=MS * 0.8, mfc="white", mec=INK2, mew=0.8, zorder=5)
    ax.set_xlim(0, 1.2 * WMAX_RPM)
    ax.set_ylim(0, YMAX)
    ax.set_xlabel("Rotor speed (rpm)")
    ax.set_title(titles[bname], loc="left")
    ax.text(BAND[0] + 60, YMAX - 10, "operating band\n0.5-1.0 x max speed", va="top", fontsize=8, color=INK2)
    ax.text(0.98 * 1.2 * WMAX_RPM, 1.2 * WMAX_RPM / 60 + 4, "1x", ha="right", va="bottom", color=INK2)
    mb = [m for m in case["modes_at_1rad_s"] if m["wd"] / (2 * np.pi) > YMAX]
    if mb:
        ax.text(60, YMAX - 32, f'next modes off scale: {mb[0]["wd"] / (2 * np.pi):.0f} Hz', fontsize=8, color=INK2, va="top")
axes[0].set_ylabel("Damped natural frequency (Hz)")
# direct labels (positions picked from the data)
A = axes[0]
A.text(1300, 170, "forward conical\n(never meets 1x: Ip/Id = 1.98)", color=INK, fontsize=8.5)
A.text(3300, 9, "backward conical", color=INK, fontsize=8.5)
A.text(2800, 24, "cylindrical, fwd + bwd", color=INK, fontsize=8.5)
B = axes[1]
B.text(4300, 120, "forward tilt\n(shaft + bearing)", color=INK, fontsize=8.5)
B.text(1300, 69, "translational, fwd + bwd (57 % shaft strain energy)", color=INK, fontsize=8.5)
B.text(3300, 30, "backward tilt", color=INK, fontsize=8.5)
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

handles = [Line2D([], [], color=CAT[0], lw=LW, label="forward whirl"),
           Line2D([], [], color=CAT[1], lw=LW, label="backward whirl"),
           Line2D([], [], color=INK2, lw=LW, label="1x (unbalance)"),
           Line2D([], [], ls="", marker="o", ms=MS, mfc="white", mec=INK, label="forward critical"),
           Patch(color=BANDC, label="operating band")]
fig.legend(handles=handles, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.01))
fig.suptitle("ROSS 3.0 Campbell diagram, AISI 4340 solid-disk flywheel (R 0.80 m, t 0.15 m, shaft 0.20 m, span 1.0 m)",
             x=0.01, ha="left", fontsize=10.5)
fig.tight_layout(rect=(0, 0.06, 1, 0.96))
fig.savefig(os.path.join(HERE, "fig1_campbell_baseline_4340.png"), dpi=DPI)
plt.close(fig)

# ---------------- (ii) critical speeds vs alloy ----------------------------------------
sw = json.load(open(os.path.join(HERE, "material_swap.json")))
alloys = sorted(sw["alloys"], key=lambda a: sw["alloys"][a]["E_over_rho_MJ_per_kg"])
short = {"AISI 4340 Q&T": "4340", "18Ni(300) maraging": "18Ni(300)", "Ti-6Al-4V": "Ti-6Al-4V",
         "Al 7075-T6": "Al 7075", "Fe-TiB2 HMS": "Fe-TiB2", "Mn-Cu M2052": "Mn-Cu M2052"}
ref_rpm = sw["omega_ref_4340_rad_s"] * 60 / (2 * np.pi)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
x = np.arange(len(alloys))
for ax, bname in zip(axes, ["AMB", "stiff"]):
    for i, a in enumerate(alloys):
        d = sw["alloys"][a]
        wmax = d["omega_max_rpm"]
        ax.plot([i, i], [0.5 * wmax, wmax], color="#cfcfcf", lw=9, solid_capstyle="butt", zorder=1)
    ax.axhline(ref_rpm, color=INK2, lw=LW * 0.6, zorder=1)
    first = [sw["alloys"][a][bname]["forward_criticals"][0]["rpm"] for a in alloys]
    bend = [sw["alloys"][a][bname]["first_bending_forward_critical"]["rpm"] for a in alloys]
    if bname == "AMB":
        ax.plot(x, first, "o", ms=MS, color=CAT[0], zorder=4, label="1st forward critical (cylindrical, rigid-body)")
    ax.plot(x - (0 if bname == "stiff" else 0), bend, "D", ms=MS * 0.9, color=CAT[1], zorder=4,
            label="1st shaft-bending forward critical")
    ax.set_yscale("log")
    ax.set_ylim(800, 60000)
    ax.set_xticks(x)
    ax.set_xticklabels([f'{short[a]}\n{sw["alloys"][a]["E_over_rho_MJ_per_kg"]:.1f} MJ/kg' for a in alloys], fontsize=8)
    ax.set_title(titles[bname], loc="left")
    ax.text(len(alloys) - 0.45, ref_rpm * 1.04, "4340 max speed", ha="right", va="bottom",
            fontsize=8, color=INK2)
axes[0].set_ylabel("Speed (rpm, log scale)")
for ax in axes:
    ax.grid(axis="x", visible=False)
hs = [Line2D([], [], ls="", marker="o", ms=MS, color=CAT[0], label="1st forward critical (rigid-body cylindrical)"),
      Line2D([], [], ls="", marker="D", ms=MS * 0.9, color=CAT[1], label="1st shaft-bending forward critical"),
      Line2D([], [], color="#cfcfcf", lw=7, label="own operating band (0.5-1.0 x own max speed)")]
fig.legend(handles=hs, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01))
fig.suptitle("Critical speeds vs alloy (fixed geometry; alloys ordered by E/rho)", x=0.01, ha="left", fontsize=10.5)
fig.tight_layout(rect=(0, 0.06, 1, 0.96))
fig.savefig(os.path.join(HERE, "fig2_critical_speeds_vs_alloy.png"), dpi=DPI)
plt.close(fig)

# ---------------- (iii) unbalance response --------------------------------------------
unb = load_csv("unbalance_baseline_4340.csv")
fig, axes = plt.subplots(2, 2, figsize=(10, 6.2), sharex=True)
for j, bname in enumerate(["AMB", "stiff"]):
    for g, col in (("G2.5", CAT[0]), ("G1", CAT[1])):
        rr = [r for r in unb if r["bearing"] == bname and r["grade"] == g]
        sp = np.array([float(r["speed_rpm"]) for r in rr])
        amp = np.array([float(r["disk_amp_um"]) for r in rr])
        frc = np.maximum([float(r["brg_A_force_N"]) for r in rr], [float(r["brg_B_force_N"]) for r in rr])
        axes[0, j].plot(sp, amp, color=col, lw=LW, label=g)
        axes[1, j].plot(sp, frc, color=col, lw=LW, label=g)
        k = int(np.argmax(amp))
        axes[0, j].annotate(f"{g}: {amp[k]:.3g} um", (sp[k], amp[k]), xytext=(8, -2 if g == "G2.5" else -14),
                            textcoords="offset points", fontsize=8.5, color=INK)
        km = int(np.argmin(abs(sp - WMAX_RPM)))
        axes[1, j].plot(sp[km], frc[km], "o", ms=MS * 0.7, mfc="white", mec=col, mew=1.0, zorder=5)
        axes[1, j].annotate(f"{g} @ max speed: {frc[km]:.3g} N", (sp[km], frc[km]),
                            xytext=(4080, frc[km] * (3.0 if g == "G2.5" else 1 / 3.4)), textcoords="data",
                            fontsize=8, color=INK, ha="left", va="center")
    for i in range(2):
        axes[i, j].axvspan(*BAND, color=BANDC, lw=0, zorder=0)
        axes[i, j].set_yscale("log")
    axes[0, j].set_title(titles[bname], loc="left")
    axes[1, j].set_xlabel("Rotor speed (rpm)")
    axes[1, j].set_xlim(0, 1.2 * WMAX_RPM)
axes[0, 0].set_ylabel("Disk amplitude, 0-pk (um)")
axes[1, 0].set_ylabel("Force per bearing, 0-pk (N)")
axes[0, 0].legend(loc="upper right")
fig.suptitle("Unbalance response, ISO 21940-11 grades (e_per = G / max speed, static unbalance at the disk), AISI 4340",
             x=0.01, ha="left", fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(os.path.join(HERE, "fig3_unbalance_G2p5_vs_G1.png"), dpi=DPI)
plt.close(fig)

# ---------------- (iv) internal damping --------------------------------------------------
idp = load_csv("internal_damping_logdec.csv")
idj = json.load(open(os.path.join(HERE, "internal_damping.json")))
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ax = axes[0]
for case, col in (("beta=0", CAT[0]), ("eta=3e-4 (4340)", CAT[1]), ("eta=0.03 (M2052-level)", CAT[2])):
    rr = [r for r in idp if r["model"] == "A_builtin_beta_stiff_brg" and r["case"] == case]
    ax.plot([float(r["speed_over_omega1"]) for r in rr], [float(r["log_dec"]) for r in rr], color=col, lw=LW, label=case)
ax.axvline(1.0, color=INK2, lw=LW * 0.6)
ax.text(1.03, 0.045, "1st critical", fontsize=8, color=INK2, va="top")
ax.set_xlabel("Speed / first forward critical")
ax.set_ylabel("Log decrement, forward translational mode")
ax.set_title("A. ROSS built-in ShaftElement(beta): stationary damping", loc="left", fontsize=9.5)
ax.legend(loc="center right", title="shaft damping", title_fontsize=8)
ax = axes[1]
# the physical sign is the one whose FORWARD mode loses stability (backward stays stable)
cases = idj["B_rotating_damper_emulation"]["cases"]
sgn = next(c["sign"] for c in cases if c["threshold_ross_forward_rad_s"] is not None
           and c["threshold_ross_backward_rad_s"] is None)
for (ratio, col) in ((0.25, CAT[0]), (0.5, CAT[1]), (1.0, CAT[2])):
    rr = [r for r in idp if r["model"] == f"B_jeffcott_sign{sgn:+d}" and r["case"] == f"c_e/c_i={ratio}"]
    ax.plot([float(r["speed_over_omega1"]) for r in rr], [float(r["log_dec"]) for r in rr], color=col, lw=LW,
            label=f"c_e/c_i = {ratio:g}")
    ax.axvline(1 + ratio, color=col, lw=LW * 0.5, alpha=0.8)
ax.axhline(0, color=INK, lw=0.8)
ax.set_xlabel("Speed / omega_n")
ax.set_title("B. Rotating damper added by hand (kxy = -kyx = c_i x speed)", loc="left", fontsize=9.5)
ax.text(0.02, 0.04, "thin verticals: theory  omega_n (1 + c_e/c_i)", transform=ax.transAxes, fontsize=8, color=INK2)
ax.legend(loc="upper right")
fig.suptitle("Internal (rotating) shaft damping: ROSS's built-in model vs the circulatory term it lacks",
             x=0.01, ha="left", fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(os.path.join(HERE, "fig4_internal_damping_logdec.png"), dpi=DPI)
plt.close(fig)
print("figures written")
