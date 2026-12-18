"""Collects the structure stream's modal runs (results/structure/modal_json/<case>.json) into
results/structure/structure_results.csv and the figures (issue 558). Run: python build_results.py"""
import csv, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import random_response as RR

RES = HERE.parent.parent / "results" / "structure"
JS = RES / "modal_json"
JOB = "16499270"
CASES = [l.strip() for l in (HERE / "cases.txt").read_text().split() if l.strip()]
EXTRA = {"baseline_h9_18": "16499473"}
SPOT_FT1, SPOT_ALT = 76.0, 110.0
LIMIT_FRAC = 0.5       # assumed acceptance: peak (3 sigma) head-to-bed error <= half the spot (repo: coupled/README Q4 flags 37 um = half a spot)
FLOORS = (("VC-A", 0.050), ("office", 0.400))
# ablation id, variant label, case
ROWS = [
    ("baseline", "baseline", "baseline"), ("baseline", "baseline_fine_mesh_9_18mm", "baseline_h9_18"),
    ("S1", "no_braces", "S1_no_braces"), ("S1", "no_base_knee_braces_only", "S1a_no_base_knee"),
    ("S1", "no_front_knee_braces_only", "S1b_no_front_knee"),
    ("S2", "no_foot_plates", "S2_no_foot_plates"),
    ("S4", "relax_60Hz", "baseline"),
    ("S6", "generic_bench", "S6_generic_bench"), ("S6", "generic_bench_unanchored", "S6b_generic_bench_unanchored"),
    ("F1", "fewer_screws", "F1_half_screws"), ("F1", "fewer_screws_quarter_stiffness", "F1b_quarter_stiffness"),
    ("F2", "welded_frame", "F2_welded_steel_2in_plate"), ("F2", "welded_frame_no_plate", "F2b_welded_steel_no_plate"),
    ("S4ref", "welded_steel_rigid_base", "S4ref_welded_steel_rigid_base"),
]


def metrics(case):
    r = RR.load(JS / f"{case}.json")
    f1, sh1 = RR.first_head_bed_mode(r["modes"])
    f04, _ = RR.first_head_bed_mode(r["modes"], half=0.4)
    out = dict(first=f1, share=sh1, first04=f04, f1=r["freqs_hz"][0], nodes=r["nodes"])
    for nm, v in FLOORS:
        q = RR.response(r["modes"], v)
        out[nm] = q["rms_um"]
        for z in (0.01, 0.04):
            out[f"{nm}_z{z}"] = RR.response(r["modes"], v, zeta=z)["rms_um"]
    out["h1"] = RR.harmonic_band_peak(r["modes"], 23.0, 40.0)
    out["h2"] = RR.harmonic_band_peak(r["modes"], 46.0, 72.0)
    q = RR.response(r["modes"], 0.05)
    c = sorted(q["contrib"], key=lambda t: -t[1])[:3]
    out["top_modes"] = ", ".join(f"{f:.1f} Hz ({100 * v / sum(x[1] for x in q['contrib']):.0f}%)" for f, v in c)
    out["modes"] = r["modes"]
    out["mass_t"] = r["modes"][0]["modal"]["m_total_t"]
    # effective mass check, x and y, over the modes returned
    out["meff_x"] = sum(md["modal"]["gamma"][0] ** 2 for md in r["modes"]) / out["mass_t"]
    out["meff_y"] = sum(md["modal"]["gamma"][1] ** 2 for md in r["modes"]) / out["mass_t"]
    out["fmax"] = r["freqs_hz"][-1]
    return out


def main():
    M = {c: metrics(c) for c in CASES + list(EXTRA) if (JS / f"{c}.json").exists()}
    base = M["baseline"]
    rows = []
    jobid = {c: f"{JOB}_{i}" for i, c in enumerate(CASES)}
    jobid.update(EXTRA)

    def add(aid, var, metric, val, unit, bval, label, source, job, notes=""):
        d = "" if bval in ("", None) or val in ("", None) else round(val - bval, 4)
        rows.append(dict(ablation_id=aid, variant=var, metric=metric, value=round(val, 4) if val not in ("", None) else "", unit=unit,
                         baseline_value=round(bval, 4) if bval not in ("", None) else "", delta=d, label=label, source=source,
                         job_id=job, notes=notes))
    ref = M.get("S4ref_welded_steel_rigid_base")
    for aid, var, case in ROWS:
        if case not in M:
            continue
        m = M[case]
        src = f"CalculiX 2.24 modal, ft_fixture.py model ({case}), modal superposition, zeta 2 %"
        j = jobid[case]
        if aid == "S4":
            # relax_60Hz: the as-drawn frame, compared with the 60 Hz-compliant frame (welded steel on a rigid base)
            if ref is None:
                continue
            b = ref
            nb = "baseline_value is the 60 Hz-compliant reference (welded steel frame on a rigid base, 66.9 Hz); delta = what relaxing the rule costs"
        elif aid in ("baseline", "S4ref"):
            b = base
            nb = "" if aid == "baseline" else "the 60 Hz-compliant reference frame (welded steel, rigid bench top: an upper bound for the 60 Hz rule)"
        else:
            b = base
            nb = ""
        add(aid, var, "first_head_vs_bed_mode_Hz", m["first"], "Hz", b["first"], "simulated", src, j,
            f"first mode with spot share >= 0.5 and the machine taking part; first mode of all {m['f1']:.1f} Hz; share {m['share']:.2f}. " + nb)
        add(aid, var, "first_head_vs_bed_mode_share0p4_Hz", m["first04"], "Hz", b["first04"], "simulated", src, j,
            "the same with the share threshold at 0.4 (the threshold-fragile cases have modes at 0.4-0.5); the repo's own line is 0.5")
        for key, band in (("h1", "23-40 Hz (pump 28.75 Hz and fans 33.3 Hz, +-20 %)"), ("h2", "46-72 Hz (chiller and pump 57.5 Hz, mains 60 Hz, +-20 %)")):
            add(aid, var, f"spot_error_um_per_mg_floor_{band[:5].strip().replace(' ', '')}Hz_band", m[key], "um", b[key], "model", src, j,
                f"largest in-plane head-to-bed amplitude in the band {band} for a 1 mg (9.81 mm/s2) harmonic floor acceleration on the worst axis, zeta 2 %. The repo gives the forcing frequencies (fixturing.md FORCING) but no amplitudes, so this is a transfer figure, not a prediction")
        for nm, _ in FLOORS:
            rms, pk = m[nm], 3 * m[nm]
            add(aid, var, f"spot_error_rms_um_{nm}", rms, "um", b[nm], "model", src + f"; floor {nm}", j,
                f"in-plane head-to-bed at the build plate's center; zeta 1 % -> {m[nm + '_z0.01']:.2f}, 4 % -> {m[nm + '_z0.04']:.2f}; largest modes at VC-A: {m['top_modes']}. " + nb)
            add(aid, var, f"spot_error_peak3sigma_um_{nm}", pk, "um", 3 * b[nm], "model", src + f"; floor {nm}", j,
                f"3 sigma of the in-plane error; limit {LIMIT_FRAC * SPOT_FT1:.0f} um (half of the 76 um spot), {LIMIT_FRAC * SPOT_ALT:.0f} um (half of the 110 um spot); fraction of the 76 um spot {pk / SPOT_FT1:.2f}")
    # H1 from issue 503
    H1 = dict(T25=dict(curl=19.057921, rise=14.12939, bow=884.1696, bar=614.84, job="16478897"),
              T200=dict(curl=14.316076, rise=11.1004, bow=665.8838, bar=475.399, job="16478898"),
              T500=dict(curl=2.464071, rise=1.695102, bow=None, bar=None, job="16478899"))
    s503 = "issue 503 CalculiX thermo-elasto-plastic, T3 bars on a 6061 plate (claude/hifi-orc-503: desktop-lpbf/analysis/hifi/distortion/out/<case>-h1-l1/results.json)"
    for var, d in (("T25_no_heater", H1["T25"]), ("T200_heater_baseline", H1["T200"]), ("T500_reserve", H1["T500"])):
        bl = H1["T200"]
        add("H1", var, "max_inbuild_curl_at_bar_ends_um", d["curl"], "um", bl["curl"], "simulated", s503, d["job"],
            f"limit: 30 um layer as a recoater-strike bound; curl is {d['curl'] / 30:.2f} of a layer (substrate held down)")
        add("H1", var, "max_inbuild_end_rise_um", d["rise"], "um", bl["rise"], "simulated", s503, d["job"], "absolute rise of the bar ends above nominal")
        if d["bow"] is not None:
            add("H1", var, "plate_bow_after_release_um", d["bow"], "um", bl["bow"], "simulated", s503, d["job"], "corner height after release from the platen")
            add("H1", var, "bar_curl_after_release_um", d["bar"], "um", bl["bar"], "simulated", s503, d["job"], "end to center, center bar")
    fields = "ablation_id,variant,metric,value,unit,baseline_value,delta,label,source,job_id,notes".split(",")
    h2 = RES / "h2" / "h2_rows.csv"
    if h2.exists():
        for rr in csv.DictReader(open(h2)):
            rows.append(rr)
    with open(RES / "structure_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)
    json.dump({c: {k: v for k, v in m.items() if k != "modes"} for c, m in M.items()}, open(RES / "summary.json", "w"), indent=1)
    for c, m in M.items():
        print(f"{c:34s} h1 {m['h1']:.2f} h2 {m['h2']:.2f} first {m['first']} f1 {m['f1']:.1f} VC-A {m['VC-A']:.2f} office {m['office']:.1f} meff x/y {m['meff_x']:.2f}/{m['meff_y']:.2f} fmax {m['fmax']:.0f}")




def figures(M):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, GRID, C1, C2 = "#222222", "#e4e4e4", "#2a6f97", "#c8553d"
    order = [("baseline", "baseline (as drawn)"), ("S1_no_braces", "S1 no 45-deg braces"), ("S1a_no_base_knee", "S1a no base knee braces"),
             ("S1b_no_front_knee", "S1b no front knee braces"), ("S2_no_foot_plates", "S2 no foot plates"),
             ("S6_generic_bench", "S6 generic bench (soft top)"), ("S6b_generic_bench_unanchored", "S6b generic bench, unanchored"),
             ("F1_half_screws", "F1 half the screws (x0.5)"), ("F1b_quarter_stiffness", "F1b x0.25 joints"),
             ("F2b_welded_steel_no_plate", "F2b welded steel, bench top"), ("F2_welded_steel_2in_plate", "F2 welded steel + 2 in. plate"),
             ("S4ref_welded_steel_rigid_base", "S4 ref: welded steel, rigid base")]
    order = [(c, l) for c, l in order if c in M]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=110)
    y = np.arange(len(order))
    ax.barh(y - 0.2, [3 * M[c]["VC-A"] for c, _ in order], 0.38, color=C1, label="VC-A floor (50 um/s)")
    ax.barh(y + 0.2, [3 * M[c]["office"] for c, _ in order], 0.38, color=C2, label="ISO office floor (400 um/s)")
    for xv, t in ((38, "half the 76 um spot"), (76, "76 um spot"), (110, "110 um spot")):
        ax.axvline(xv, color=INK, lw=1.0, ls=(0, (4, 3)))
        ax.text(xv + 1, -0.75, t, fontsize=7.5, color=INK, va="center")
    ax.set_yticks(y)
    ax.set_yticklabels([l for _, l in order], fontsize=8.5)
    ax.set_ylim(len(order) - 0.5, -1.2)
    ax.set_xlabel("peak (3 sigma) head-to-bed spot error, in plane (um)")
    ax.set_xlim(0, 125)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.set_title("Floor vibration to spot error, modal superposition (zeta 2 %)", fontsize=10, loc="left", pad=12)
    fig.tight_layout()
    fig.savefig(RES / "fig1_spot_error.png")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=110)
    for i, (c, l) in enumerate(order):
        ms = [md for md in M[c]["modes"] if md["f_hz"] <= 100]
        ax.scatter([md["f_hz"] for md in ms], [i] * len(ms), s=[30 + 60 * min(md["spot_rel_share"], 1.5) for md in ms],
                   c=[min(md["spot_rel_share"], 1.2) for md in ms], cmap="Blues", vmin=0, vmax=1.2, edgecolors="#555555", linewidths=0.4)
        if M[c]["first"]:
            ax.scatter([M[c]["first"]], [i], s=190, facecolors="none", edgecolors=C2, linewidths=1.4)
    ax.axvline(60, color=INK, lw=1.2)
    ax.text(60.8, -0.6, "60 Hz rule", fontsize=8, color=INK)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([l for _, l in order], fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("mode frequency (Hz): dark, large = spot moves against the bed; ring = first such mode")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(RES / "fig2_modes.png")
    plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.2), dpi=110)
    names = ["T25 (no heater)", "T200 (baseline)", "T500"]
    curl = [19.06, 14.32, 2.46]
    axs[0].bar(names, curl, color=[C2, C1, "#7a7a7a"])
    axs[0].axhline(30, color=INK, ls=(0, (4, 3)), lw=1)
    axs[0].text(2.4, 30.8, "30 um layer", ha="right", fontsize=8)
    axs[0].set_ylabel("max in-build curl at bar ends (um)")
    axs[0].set_ylim(0, 36)
    axs[1].bar(names[:2], [884.17, 665.88], 0.5, color=[C2, C1], label="plate corner bow")
    axs[1].set_ylabel("after release from the platen (um)")
    for i, (a, b) in enumerate(((884.17, 614.84), (665.88, 475.40))):
        axs[1].text(i, a + 15, f"bow {a:.0f}", ha="center", fontsize=8)
        axs[1].text(i, a - 80, f"bar curl {b:.0f}", ha="center", fontsize=8, color="white")
    axs[1].set_ylim(0, 1000)
    for a in axs:
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
        a.tick_params(axis="x", labelsize=8)
    fig.suptitle("H1: plate distortion, issue 503 CalculiX (T3 bars on 6061)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(RES / "fig3_h1_distortion.png")
    plt.close(fig)


_main = main


def main2():
    _main()
    M = {c: metrics(c) for c in CASES if (JS / f"{c}.json").exists()}
    figures(M)


if __name__ == "__main__":
    main2()
