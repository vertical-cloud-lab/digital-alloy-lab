"""Stitch error budget for the moving-gantry LPBF concept (issue 441).

Where two exposures meet (head to head along the bridge, pass to pass, or a field lased from two gantry
positions), their spot placements must agree. This script adds up the sources of mismatch for a few gantry
set-ups and for a fixed galvo array, and compares the 95 % (2 sigma) mismatch with the measured stitch
tolerances in motion_budget_inputs.csv: no flaws at 10 um of added offset, flaws from about 60 um
(Rindler 2022), and more porosity at a 150 um gap (Marquez et al. 2024).

    python desktop-lpbf/large-format/motion_budget.py

Inputs: motion_budget_inputs.csv (every value has a source or the label "estimate") and the frame FEA in
out/motion/gantry_modal.json (run gantry_modal.py first). Outputs: out/motion/motion_budget.json, .md and
fig_motion_budget.png.

How each term enters (1 sigma per exposure, um; the mismatch of two exposures is sqrt(2) times the root sum
of squares, since the terms are taken as independent between the two):
  fast     floor vibration (FEA spot rms scaled to the floor level), drive ripple (F / k of the first mode),
           leveler drag, on-the-fly timing jitter (v x one clock period), slow speed changes (a / w1^2),
           galvo repeatability. Fiducials can't follow these; an active loop can cancel vibration down to
           2 sin(pi f1 tau) of it (a pure delay tau).
  slow     galvo thermal and long-term drift, bridge bow and growth, plate growth. Each is taken as a ramp
           from 0 to its full swing, so 1 sigma = swing x min(1, T_update / T_swing) / sqrt(3), where
           T_update is the time between corrections (one 8 h calibration without fiducials, one fiducial fix
           per pass with them) and T_swing is the time the swing takes (estimate: 1 h for thermal swings,
           8 h for the galvo's long-term drift).
  static   X-scale error and Abbe error from carriage pitch and yaw. Only their change across one 400 mm field
           matters for a seam (both sides of a seam see nearly the same X), so 0.4 x the value per meter,
           or the residual after mapping.
"""

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "motion"
T_SWING_THERMAL = 3600.0  # s, estimate: time for a thermal swing to run its course
T_SWING_LONGTERM = 8 * 3600.0  # s: galvo long-term drift is specified over 8 h


def read_inputs(path):
    vals, srcs = {}, {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("#") or row[0] == "key":
                continue
            vals[row[0]] = float(row[1])
            srcs[row[0]] = row[3] if len(row) > 3 else ""
    return vals, srcs


def fea_case(fea, span, z, mat, heads):
    for r in fea:
        if (r["span_m"], r["z_bridge_m"], r["bridge_material"], r["heads"]) == (span, z, mat, heads):
            return r
    raise KeyError((span, z, mat, heads))


def ramp(swing, t_update, t_swing):
    """1 sigma of a drift left uncorrected for t_update, when its full swing takes t_swing."""
    return swing * min(1.0, t_update / t_swing) / math.sqrt(3)


def sdof_floor_rms(fn, zeta, v_band, fmin=4.0, fmax=100.0):
    """RMS relative displacement (um) of a single mode at fn under the same broadband floor input as
    gantry_modal.floor_response (v_band rms per 1/3-octave band, m/s); translation only."""
    f = np.geomspace(fmin, fmax, 4000)
    w = 2 * math.pi * f
    S_a = (v_band**2 / (0.2316 * f)) * w**2
    wn = 2 * math.pi * fn
    H = 1.0 / (wn**2 - w**2 + 2j * zeta * wn * w)
    return math.sqrt(float(np.trapezoid(np.abs(H) ** 2 * S_a, f))) * 1e6


def budget(V, fea, cfg):
    """Per-exposure 1 sigma terms (um) for one configuration."""
    terms = {}
    floor = V[cfg["floor"]]
    if cfg["kind"] == "gantry":
        r = fea_case(fea, cfg["span"], cfg["z"], cfg["mat"], cfg["heads"])
        f1 = r["f1_hz"]
        vib = max(r["floor_100um_s_spot_rms_um_x"], r["floor_100um_s_spot_rms_um_y"]) * floor / V["floor_fea_um_s"]
    else:  # fixed scanner frame on the machine base: one stiff mode (estimate)
        f1 = V["fixed_f1_hz"]
        vib = sdof_floor_rms(f1, V["zeta"], floor * 1e-6)
    w1 = 2 * math.pi * f1
    if cfg.get("active"):
        vib *= 2 * math.sin(math.pi * f1 * V["active_delay_ms"] * 1e-3)
    terms["floor vibration"] = ("fast", vib)
    if cfg["kind"] == "gantry":
        k1 = r["moving_mass_kg"] * w1**2  # N/m, first-mode stiffness (lumped)
        terms["X drive ripple"] = ("fast", V["ripple_n"] / k1 * 1e6 / math.sqrt(2))
        terms["leveler drag"] = ("fast", V["drag_spot_um"] / 2)
        terms["on-the-fly timing"] = ("fast", V["v_lase_mm_s"] * 1e3 * V["otf_jitter_us"] * 1e-6 / math.sqrt(3))
        terms["speed changes"] = ("fast", V["a_slow_m_s2"] / w1**2 * 1e6)
    terms["galvo repeatability"] = ("fast", V["galvo_repeat_urad"] * V["throw_m"])
    fid = cfg["fiducials"]
    t_upd = V["fid_interval_s"] if fid else V["free_interval_s"]
    ctrl = cfg["controlled"]
    dTh = V["dT_head_ctrl_K"] if ctrl else V["dT_head_free_K"]
    g_th = V["galvo_offset_urad_K"] * V["throw_m"] + V["galvo_gain_ppm_K"] * 1e-6 * V["half_field_mm"] * 1e3
    terms["galvo thermal drift"] = ("slow", ramp(g_th * dTh, t_upd, T_SWING_THERMAL))
    g_lt = V["galvo_longterm_urad_8h"] * V["throw_m"] + V["galvo_longterm_ppm_8h"] * 1e-6 * V["half_field_mm"] * 1e3
    terms["galvo long-term drift"] = ("slow", ramp(g_lt, t_upd, T_SWING_LONGTERM))
    if cfg["kind"] == "gantry":
        mat = cfg["mat"]
        bow = V["bow_cfrp_um_K"] if mat == "cfrp" else V["bow_steel_um_K"]
        growth = V["growth_cfrp_um_K"] if mat == "cfrp" else V["growth_steel_um_K"]
        dG = V["dG_ctrl_K"] if ctrl else V["dG_free_K"]
        dTd = V["dTdiff_ctrl_K"] if ctrl else V["dTdiff_free_K"]
        terms["bridge bow (gradient)"] = ("slow", ramp(bow * dG, t_upd, T_SWING_THERMAL))
        terms["bridge growth vs bed"] = ("slow", ramp(growth * dTd * 0.5, t_upd, T_SWING_THERMAL))
        if cfg["mapped"]:
            terms["X scale"] = ("static", V["enc_mapped_um"])
            terms["Abbe (pitch, yaw)"] = ("static", V["abbe_mapped_um"])
        else:
            terms["X scale"] = ("static", V["enc_uncal_um"] * 0.4 / math.sqrt(3))
            terms["Abbe (pitch, yaw)"] = ("static", V["abbe_urad"] * V["abbe_arm_m"] * 0.4 / math.sqrt(3))
    plate = V["plate_cte_um_m_K"] * V["plate_arm_m"] * V["dT_plate_K"]
    if fid:
        plate *= V["plate_scale_fit"]
    terms["plate growth"] = ("slow", plate / math.sqrt(3))
    if fid:
        terms["fiducial fix"] = ("fiducial", V["fid_um"])
    one = math.sqrt(sum(s**2 for _, s in terms.values()))
    mismatch_2s = 2 * math.sqrt(2) * one
    # settling after the turn at the end of a pass (lasing paused): a / w1^2 ringing down to 1 um
    a0 = V["a_turn_m_s2"] / w1**2 * 1e6
    settle = max(0.0, math.log(max(a0, 1.0) / 1.0) / (V["zeta"] * w1)) if cfg["kind"] == "gantry" else 0.0
    return {"terms": {k: round(s, 2) for k, (_, s) in terms.items()},
            "kinds": {k: kind for k, (kind, _) in terms.items()},
            "one_sigma_um": round(one, 2), "mismatch_2sigma_um": round(mismatch_2s, 1),
            "f1_hz": f1, "turn_deflection_um": round(a0, 1) if cfg["kind"] == "gantry" else None,
            "settle_s": round(settle, 2) if cfg["kind"] == "gantry" else None}


CONFIGS = [
    dict(id="G0", label="Gantry as first drawn: 2 m steel bridge 1.4 m above the carriages (Z on the gantry), 8 heads, "
         "calibrated once per 8 h, scale not mapped, no temperature control", kind="gantry", span=2.0, z=1.4,
         mat="steel", heads=8, fiducials=False, controlled=False, mapped=False),
    dict(id="G1", label="G0 with a fiducial fix every pass, a mapped scale and a conditioned enclosure",
         kind="gantry", span=2.0, z=1.4, mat="steel", heads=8, fiducials=True, controlled=True, mapped=True),
    dict(id="G2", label="G1 with the bridge 0.6 m above the carriages (Z moved to the bed)",
         kind="gantry", span=2.0, z=0.6, mat="steel", heads=8, fiducials=True, controlled=True, mapped=True),
    dict(id="G3", label="G1 (tall bridge) with active galvo correction of measured head-to-bed vibration",
         kind="gantry", span=2.0, z=1.4, mat="steel", heads=8, fiducials=True, controlled=True, mapped=True, active=True),
    dict(id="G4", label="CFRP bridge 0.6 m up, conditioned, but no fiducials (calibrated once per 8 h)",
         kind="gantry", span=2.0, z=0.6, mat="cfrp", heads=8, fiducials=False, controlled=True, mapped=True),
    dict(id="F0", label="Fixed galvo array on a stiff frame (one mode at 80 Hz), water-cooled scanners, calibrated once per build",
         kind="fixed", fiducials=False, controlled=True, mapped=True),
    dict(id="F1", label="F0 with a fiducial fix every 5 min", kind="fixed", fiducials=True, controlled=True, mapped=True),
]
FLOORS = (("office", "floor_office_um_s"), ("quiet", "floor_quiet_um_s"))


def floor_sweep(V, fea):
    """2 sigma mismatch against floor level for steel bridges at three heights, with fiducials (as G1)."""
    levels = np.geomspace(25, 1000, 25)
    out = {}
    for z in (0.3, 0.6, 1.4):
        vals = []
        for lv in levels:
            V2 = dict(V)
            V2["floor_x"] = lv
            cfg = dict(kind="gantry", span=2.0, z=z, mat="steel", heads=8, floor="floor_x", fiducials=True,
                       controlled=True, mapped=True)
            vals.append(budget(V2, fea, cfg)["mismatch_2sigma_um"])
        out[z] = vals
    return levels, out


def figure(V, results, levels, sweep, path):
    """Two panels. Colors: the dataviz skill's validated categorical palette (light), slots 1-4 in order; text in
    text inks; thresholds as neutral dashed lines, labeled directly. The data are in motion_budget.md."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
    groups = [("fast (vibration, ripple, drag, timing, galvo noise)",
               ["floor vibration", "X drive ripple", "leveler drag", "on-the-fly timing", "speed changes",
                "galvo repeatability"], "#257de0"),
              ("slow (galvo drift, bridge and plate heat)",
               ["galvo thermal drift", "galvo long-term drift", "bridge bow (gradient)", "bridge growth vs bed",
                "plate growth"], "#f47230"),
              ("static (scale, Abbe)", ["X scale", "Abbe (pitch, yaw)"], "#00b894"),
              ("fiducial fix", ["fiducial fix"], "#f2a600")]
    plt.rcParams.update({"font.size": 9, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.edgecolor": TEXT2})
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6), gridspec_kw=dict(width_ratios=[1.3, 1]))
    ax = axes[0]
    ids = [r["id"] for r in results]
    for i, r in enumerate(results):
        var = {g: sum(r["terms"].get(k, 0.0) ** 2 for k in keys) for g, keys, _ in groups}
        tot = sum(var.values())
        left = 0.0
        for g, _, col in groups:
            w = r["mismatch_2sigma_um"] * var[g] / tot if tot else 0
            ax.barh(i, w, left=left, height=0.62, color=col, edgecolor="white", linewidth=1.5,
                    label=g if i == 0 else None)
            left += w
        q = r["quiet"]["mismatch_2sigma_um"]
        ax.plot([q], [i], marker="D", color=TEXT, ms=5, ls="none", label="total on a quiet floor" if i == 0 else None)
        ax.text(max(left, q) + 2, i, f"{r['mismatch_2sigma_um']:.0f} um (quiet floor {q:.0f})", va="center",
                fontsize=8.5, color=TEXT)
    for x, txt, ls in ((V["tol_target_um"], "10 um: no flaws", "--"), (V["tol_onset_um"], "60 um: flaws start", ":")):
        ax.axvline(x, color=TEXT, lw=1, ls=ls)
        ax.text(x + 1, -0.75, txt, fontsize=8, color=TEXT, va="bottom")
    ax.set_yticks(range(len(ids)), ids)
    ax.set_ylim(len(ids) - 0.4, -1.1)
    ax.set_xlim(0, max(r["mismatch_2sigma_um"] for r in results) * 1.45)
    ax.set_xlabel("stitch mismatch, 95 % (um), office floor; each bar split by share of variance")
    ax.set_title("Stitch error budget by set-up (motion_budget.md has the terms)", fontsize=10, loc="left", color=TEXT)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, -0.13), ncol=3)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax = axes[1]
    cols = {0.3: "#257de0", 0.6: "#f47230", 1.4: "#00b894"}
    for z, vals in sweep.items():
        ax.plot(levels, vals, color=cols[z], lw=2)
        ax.text(levels[-1] * 1.05, vals[-1], f"bridge {z} m up", color=TEXT, fontsize=8.5, va="center")
    for key, name in (("floor_quiet_um_s", "ISO operating\ntheater"), ("floor_office_um_s", "ISO office"),
                      ("floor_workshop_um_s", "ISO workshop")):
        ax.axvline(V[key], color=GRID, lw=1.2)
        ax.text(V[key], 3.2, name, fontsize=7.5, ha="center", color=TEXT2)
    for y, txt, ls, k in ((V["tol_target_um"], "10 um: no flaws", "--", 0.86), (V["tol_onset_um"], "60 um: flaws start", ":", 1.06)):
        ax.axhline(y, color=TEXT, lw=1, ls=ls)
        ax.text(levels[0] * 1.05, y * k, txt, fontsize=8, color=TEXT)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(levels[0], levels[-1] * 2.6)
    ax.set_ylim(3, 300)
    ax.set_xlabel("floor vibration, rms velocity per 1/3-octave band (um/s)")
    ax.set_ylabel("stitch mismatch, 95 % (um)")
    ax.set_title("2 m steel bridge, fiducial fix every pass", fontsize=10, loc="left", color=TEXT)
    ax.grid(color=GRID, lw=0.6, which="major")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    V, S = read_inputs(HERE / "motion_budget_inputs.csv")
    fea = json.load(open(OUT / "gantry_modal.json"))
    results = []
    for cfg in CONFIGS:
        b = budget(V, fea, dict(cfg, floor="floor_office_um_s"))
        q = budget(V, fea, dict(cfg, floor="floor_quiet_um_s"))
        b.update(id=cfg["id"], label=cfg["label"], config={k: v for k, v in cfg.items() if k not in ("id", "label")},
                 quiet=q)
        results.append(b)
        print(f"{cfg['id']}: 2 sigma mismatch, office floor {b['mismatch_2sigma_um']:6.1f} um, quiet floor "
              f"{q['mismatch_2sigma_um']:6.1f} um")
    levels, sweep = floor_sweep(V, fea)
    active = {f: round(2 * math.sin(math.pi * f * V["active_delay_ms"] * 1e-3), 3) for f in (15, 40, 80)}
    json.dump({"inputs": V, "sources": S, "results": results,
               "floor_sweep": {"levels_um_s": [round(x, 1) for x in levels],
                               "mismatch_2sigma_um": {str(z): v for z, v in sweep.items()}},
               "active_residual_fraction": active},
              open(OUT / "motion_budget.json", "w"), indent=1)
    figure(V, results, levels, sweep, OUT / "fig_motion_budget.png")
    # markdown
    keys = list(dict.fromkeys(k for r in results for k in r["terms"]))
    hdr = "| term (1 sigma per exposure, um; office floor) | kind | " + " | ".join(r["id"] for r in results) + " |"
    lines = ["Set-ups:", ""] + [f"- **{r['id']}**: {r['label']}" for r in results] + ["", hdr,
             "|---|---|" + "---|" * len(results)]
    for k in keys:
        kind = next(r["kinds"][k] for r in results if k in r["kinds"])
        lines.append(f"| {k} | {kind} | " + " | ".join(
            (f"{r['terms'][k]:.2f}" if k in r["terms"] else "-") for r in results) + " |")
    lines.append("| **1 sigma per exposure** | | " + " | ".join(f"**{r['one_sigma_um']:.1f}**" for r in results) + " |")
    lines.append("| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | " + " | ".join(f"**{r['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    lines.append("| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | " + " | ".join(f"**{r['quiet']['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    lines.append("| first mode (Hz) | | " + " | ".join(f"{r['f1_hz']:.0f}" for r in results) + " |")
    lines.append("| turn deflection / settle to 1 um (um / s) | | " + " | ".join(
        (f"{r['turn_deflection_um']:.0f} / {r['settle_s']:.1f}" if r["turn_deflection_um"] is not None else "-")
        for r in results) + " |")
    # sensitivity of the best gantry set-up (G2) and the fixed array with fiducials (F1) to the fiducial fix
    for cid in (2, 6):
        sens = []
        for fu in (1.0, 3.0, 5.0, 8.0, 10.0):
            V2 = dict(V, fid_um=fu)
            o = budget(V2, fea, dict(CONFIGS[cid], floor="floor_office_um_s"))["mismatch_2sigma_um"]
            q = budget(V2, fea, dict(CONFIGS[cid], floor="floor_quiet_um_s"))["mismatch_2sigma_um"]
            sens.append(f"{fu:.0f} um: {o:.0f} / {q:.0f} um")
        lines += ["", f"{CONFIGS[cid]['id']}'s 2 sigma mismatch (office / quiet floor) against the fiducial fix (1 sigma): "
                  + ", ".join(sens) + "."]
    lines += ["", f"Tolerances: {V['tol_target_um']:.0f} um (no flaws), {V['tol_onset_um']:.0f} um (flaws start), "
              f"{V['tol_gap_um']:.0f} um gap (porosity up tenfold in angled IN718 walls). Active-correction residual 2 sin(pi f tau) at "
              f"tau = {V['active_delay_ms']} ms: " + ", ".join(f"{f} Hz: {v}" for f, v in active.items()) + "."]
    (OUT / "motion_budget.md").write_text("\n".join(lines) + "\n")
    print("wrote", OUT / "motion_budget.md")


if __name__ == "__main__":
    main()
