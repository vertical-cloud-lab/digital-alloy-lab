"""Animated summary of the issue-323 field tests: what an alloy can and cannot change in a flywheel rotor.

Scenes (each reads the field-test outputs next to it; scenes whose inputs are missing are skipped):
  1 spin-up: Lame hoop stress in the baseline 4340 disk + stored energy per alloy (theory/, materials.json)
  2 Campbell diagrams from ROSS for magnetic and rolling bearings (rotordynamics-ross/)
  3 Jeffcott run-up with rotating (material) damping: steel vs a high-damping alloy (theory/)
  4 charge/discharge fatigue: Paris-law life and Murakami allowable inclusion (theory/)
  5 data and ML: Materials Project specific modulus, NIMS fatigue vs inclusions (datasets-ml/), MLIP check
  6 ranked levers (summary text)
Usage: python make_animation.py [--scenes 1,3] [--preview] [--fps 20]
"""
import argparse
import json
import math
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from scipy.integrate import solve_ivp

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
D = json.loads((FT / "materials.json").read_text())
MAT, ROT = D["materials"], D["baseline_rotor"]

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
ALLOYS = ["AISI 4340 Q&T", "18Ni(300) maraging", "Ti-6Al-4V", "Al 7075-T6", "Fe-TiB2 HMS", "Mn-Cu M2052"]
SHORT = {"AISI 4340 Q&T": "4340 steel", "18Ni(300) maraging": "18Ni(300) maraging", "Ti-6Al-4V": "Ti-6Al-4V",
         "Al 7075-T6": "Al 7075-T6", "Fe-TiB2 HMS": "Fe-TiB2 (HMS)", "Mn-Cu M2052": "Mn-Cu (high damping)"}
COL = dict(zip(ALLOYS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]))
SEQ = LinearSegmentedColormap.from_list("blue_seq", ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])

R, T_DISK = ROT["disk_outer_radius_m"], ROT["disk_thickness_m"]


def style(ax):
    ax.set_facecolor(SURF)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=10)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def disk_limits(name):
    m = MAT[name]
    s = ROT["allowable_stress_fraction_of_yield"] * m["sigma_y"] * 1e6
    w = math.sqrt(8 * s / ((3 + m["nu"]) * m["rho"] * R**2))
    mass = m["rho"] * math.pi * R**2 * T_DISK
    return w, mass


def energy_kwh(name, w):
    _, mass = disk_limits(name)
    return 0.25 * mass * R**2 * w**2 / 3.6e6


def header(fig, num, title, caption):
    fig.text(0.04, 0.945, f"{num}", fontsize=13, color=INK2, va="center", weight="bold")
    fig.text(0.07, 0.945, title, fontsize=17, color=INK, va="center", weight="bold")
    fig.text(0.07, 0.895, caption, fontsize=12, color=INK2, va="center")


def footer(fig, src):
    fig.text(0.04, 0.025, "Flywheel rotor field tests · digital-alloy-lab issue #323 · " + src, fontsize=9, color=INK2)


# ------------------------------------------------------------------ scene 1
def scene1(fig, u):
    """u in [0,1]: speed ramps 0 -> 7,100 rpm over u in [0, 0.8], then holds."""
    rpm_max = 7100.0
    rpm = rpm_max * min(u / 0.8, 1.0)
    w = rpm * 2 * math.pi / 60
    header(fig, "1", "Strength sets the stored energy",
           "Same disk, six alloys: each stops at its own allowable speed (centre stress = 0.6 × yield).")
    footer(fig, "Lamé plane-stress solution, theory/ and materials.json")
    # left: 4340 disk hoop stress
    ax = fig.add_axes([0.05, 0.17, 0.33, 0.62], projection="polar")
    w43, _ = disk_limits("AISI 4340 Q&T")
    wd = min(w, w43)
    nu, rho = MAT["AISI 4340 Q&T"]["nu"], MAT["AISI 4340 Q&T"]["rho"]
    r = np.linspace(0, R, 60)
    th = np.linspace(0, 2 * np.pi, 121)
    Rg, Tg = np.meshgrid(r, th)
    sig = ((3 + nu) / 8 * rho * wd**2 * R**2 - (1 + 3 * nu) / 8 * rho * wd**2 * Rg**2) / 1e6
    ax.pcolormesh(Tg, Rg, sig, cmap=SEQ, vmin=0, vmax=600, shading="auto")
    ang = (u * 40.0) % (2 * np.pi)  # slowed visual rotation
    ax.plot([ang, ang], [0, R], color="#ffffff", lw=2.5)
    ax.plot([ang + np.pi, ang + np.pi], [0, R], color="#ffffff", lw=1.0, alpha=0.6)
    ax.set_ylim(0, R)
    ax.set_xticks([]); ax.set_yticks([])
    ax.spines["polar"].set_color("#bdbdbd")
    rpm43 = wd * 60 / 2 / math.pi
    ax.set_title("4340 steel disk, Ø 1.6 m × 0.15 m, 2.4 t\nhoop stress", fontsize=11, color=INK, pad=6)
    cax = fig.add_axes([0.07, 0.105, 0.29, 0.018])
    sm = plt.cm.ScalarMappable(cmap=SEQ, norm=plt.Normalize(0, 600))
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cb.set_label("hoop stress (MPa); 600 MPa = allowable", fontsize=9, color=INK2)
    cb.ax.tick_params(labelsize=8, colors=INK2)
    lim = "\n(4340 limit)" if w >= w43 else ""
    fig.text(0.395, 0.74, f"{rpm43:,.0f} rpm{lim}\ntip {wd*R:,.0f} m/s\n{energy_kwh('AISI 4340 Q&T', wd):.1f} kWh",
             fontsize=11, color=INK, va="top", ha="left")
    # right: energy vs speed for each alloy
    ax2 = fig.add_axes([0.53, 0.13, 0.44, 0.70])
    style(ax2)
    for name in ALLOYS:
        wm, _ = disk_limits(name)
        top = min(w, wm)
        ws = np.linspace(0, top, 80)
        ax2.plot(ws * 60 / 2 / np.pi, [energy_kwh(name, x) for x in ws], color=COL[name], lw=2, label=SHORT[name])
        if w >= wm:
            e = energy_kwh(name, wm)
            ax2.plot([wm * 60 / 2 / np.pi], [e], "o", ms=8, color=COL[name], mec=SURF, mew=2)
            ax2.text(wm * 60 / 2 / np.pi + 120, e, f"{e:.0f} kWh", fontsize=10, color=INK, va="center")
    ax2.set_xlim(0, 8000); ax2.set_ylim(0, 65)
    ax2.set_xlabel("speed (rpm)"); ax2.set_ylabel("stored energy (kWh)")
    ax2.legend(loc="upper left", fontsize=9.5, frameon=False, labelcolor=INK)


# ------------------------------------------------------------------ scene 2
def load_campbell():
    f = FT / "rotordynamics-ross" / "campbell_baseline_4340.csv"
    if not f.exists():
        return None
    import pandas as pd
    return pd.read_csv(f)


def scene2(fig, u, df):
    w43, _ = disk_limits("AISI 4340 Q&T")
    rpm_top = 1.2 * w43 * 60 / 2 / np.pi
    rpm = rpm_top * min(u / 0.85, 1.0)
    header(fig, "2", "Bearings, not alloys, place the critical speeds",
           "Steel, titanium and aluminium share E/ρ ≈ 25–26 MJ/kg, so swapping them barely moves the rotor's modes.")
    footer(fig, "ROSS 3.0 finite-element rotor model, rotordynamics-ross/")
    for i, (bear, label) in enumerate([("AMB", "active magnetic bearings (k = 2×10⁷ N/m)"),
                                       ("stiff", "rolling bearings (k = 5×10⁸ N/m)")]):
        ax = fig.add_axes([0.06 + i * 0.49, 0.13, 0.42, 0.68])
        style(ax)
        d = df[df["bearing"] == bear]
        ylim = 130.0
        for mode, g in d.groupby("mode"):
            g = g.sort_values("speed_rpm")
            g = g[g["speed_rpm"] <= rpm + 1e-9]
            if g.empty or g["freq_hz"].min() > ylim:
                continue
            ax.plot(g["speed_rpm"], g["freq_hz"], "-", color="#9dc8f7", lw=1.5, zorder=2)
            fw = g[g["whirl"] == "forward"]
            bw = g[g["whirl"] == "backward"]
            ax.plot(fw["speed_rpm"], fw["freq_hz"], "o", ms=4.5, color="#257de0", mec="#257de0", zorder=3)
            ax.plot(bw["speed_rpm"], bw["freq_hz"], "o", ms=4.5, mfc=SURF, mec="#257de0", mew=1.2, zorder=3)
        x = np.linspace(0, rpm_top, 10)
        ax.plot(x, x / 60, color=INK2, lw=1.2)
        ax.text(rpm_top * 0.98, rpm_top / 60 * 0.98 - 4, "1× (unbalance)", ha="right", va="top", fontsize=9, color=INK2)
        ax.axvspan(0.5 * w43 * 60 / 2 / np.pi, w43 * 60 / 2 / np.pi, color="#efefef", zorder=0)
        ax.text(0.75 * w43 * 60 / 2 / np.pi, ylim * 0.97, "operating band", ha="center", va="top", fontsize=9, color=INK2)
        ax.axvline(rpm, color=INK, lw=1.2)
        # forward modes crossing 1x below the cursor: critical speeds
        crit = []
        for mode, g in d[d["whirl"] == "forward"].groupby("mode"):
            g = g.sort_values("speed_rpm")
            diff = g["freq_hz"].values - g["speed_rpm"].values / 60
            idx = np.where(np.sign(diff[:-1]) != np.sign(diff[1:]))[0]
            for j in idx:
                x0, x1 = g["speed_rpm"].values[j], g["speed_rpm"].values[j + 1]
                f0, f1 = diff[j], diff[j + 1]
                crit.append(x0 - f0 * (x1 - x0) / (f1 - f0))
        for c in sorted(set(round(c, -1) for c in crit)):
            if c <= rpm and c / 60 < ylim:
                ax.plot([c], [c / 60], "D", ms=9, color=INK, mec=SURF, mew=1.5, zorder=4)
                ax.text(c + 120, c / 60 + 3, f"critical {c:,.0f} rpm", fontsize=10, color=INK, zorder=5)
        z0 = d[(d["speed_rpm"] == d["speed_rpm"].min()) & (d["freq_hz"] > ylim)]
        nxt = f" · next mode {z0['freq_hz'].min():.0f} Hz" if not z0.empty else ""
        ax.set_xlim(0, rpm_top); ax.set_ylim(0, ylim)
        ax.set_xlabel("speed (rpm)"); ax.set_ylabel("natural frequency (Hz)")
        ax.set_title(label + nxt, fontsize=11, color=INK, loc="left")
        ax.plot([], [], "o", ms=5, color="#257de0", label="forward whirl")
        ax.plot([], [], "o", ms=5, mfc=SURF, mec="#257de0", label="backward whirl")
        ax.legend(loc="upper left", fontsize=9, frameon=False, labelcolor=INK, bbox_to_anchor=(0.0, 0.93))


# ------------------------------------------------------------------ scene 3
def jeffcott(eta, zeta_e=0.01, Om_max=3.0, ramp=0.0015, clip=60.0):
    ce, ci = 2 * zeta_e, eta
    T = Om_max / ramp

    def rhs(t, y):
        x, yy, vx, vy, phi = y
        Om = min(ramp * t, Om_max)
        dOm = ramp if ramp * t < Om_max else 0.0
        z, v = x + 1j * yy, vx + 1j * vy
        f = (Om**2 - 1j * dOm) * np.exp(1j * phi)
        a = f - (ce + ci) * v - (1.0 - 1j * Om * ci) * z
        return [vx, vy, a.real, a.imag, Om]

    def hit(t, y):
        return np.hypot(y[0], y[1]) - clip
    hit.terminal = True
    return solve_ivp(rhs, (0, T), [0, 0, 0, 0, 0], dense_output=True, rtol=1e-7, atol=1e-9, max_step=0.2, events=hit), T, ramp


def scene3(fig, u, sims):
    header(fig, "3", "Damping inside the rotor destabilises it",
           "Jeffcott rotor on lightly damped bearings (ζ = 0.01). Rotating damping drives forward whirl above Ω_th = ω_n(1 + 2ζ/η).")
    footer(fig, "Jeffcott rotor with internal damping (Kimball 1924, Crandall 1980), theory/jeffcott_internal_damping.py")
    T = sims["steel"][1]
    t_now = max(u / 0.9, 1e-3) * T if u < 0.9 else T
    ax = fig.add_axes([0.05, 0.12, 0.38, 0.70])
    style(ax)
    clip = 60.0
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(clip * np.cos(th), clip * np.sin(th), color=INK2, lw=1.2, ls=":")
    ax.text(0, clip * 1.04, "touchdown-bearing clearance", ha="center", va="bottom", fontsize=9, color=INK2)
    ax2 = fig.add_axes([0.53, 0.12, 0.44, 0.70])
    style(ax2)
    for key, name, eta in [("steel", "AISI 4340 Q&T", MAT["AISI 4340 Q&T"]["eta"]), ("mncu", "Mn-Cu M2052", MAT["Mn-Cu M2052"]["eta"])]:
        sol, Tk, ramp = sims[key]
        t_end = min(t_now, sol.t[-1])
        Om = max(ramp * t_end, 0.05)
        tt = np.linspace(max(0, t_end - 3 * 2 * np.pi / Om), t_end, 300)
        y = sol.sol(tt)
        ax.plot(y[0], y[1], color=COL[name], lw=2, alpha=0.9)
        ax.plot([y[0][-1]], [y[1][-1]], "o", ms=8, color=COL[name], mec=SURF, mew=2)
        ts = np.linspace(0, t_end, 1500)
        ys = sol.sol(ts)
        rr = np.hypot(ys[0], ys[1])
        # envelope: running max over ~1 revolution
        ax2.plot(ramp * ts, rr, color=COL[name], lw=1.3, alpha=0.6)
        thr = 1 + 2 * 0.01 / eta
        lab = f"{SHORT[name]}, η = {eta:g}: Ω_th = {thr:.3g} ω_n"
        ax2.plot([], [], color=COL[name], lw=2, label=lab)
        if sol.status == 1 and t_now >= sol.t[-1]:
            ax2.plot([ramp * sol.t[-1]], [clip], "o", ms=9, color=COL[name], mec=SURF, mew=2)
            ax2.text(ramp * sol.t[-1] + 0.05, clip, "  hits clearance", fontsize=10, color=INK, va="center")
    ax.set_xlim(-75, 75); ax.set_ylim(-75, 75)
    ax.set_aspect("equal")
    ax.set_xlabel("x / unbalance eccentricity"); ax.set_ylabel("y / unbalance eccentricity")
    ax.set_title(f"orbit at Ω = {min(t_now, T) * sims['steel'][2]:.2f} ω_n", fontsize=11, color=INK, loc="left")
    ax2.axvline(1 + 2 * 0.01 / MAT["Mn-Cu M2052"]["eta"], color=COL["Mn-Cu M2052"], lw=1.2, ls="--")
    ax2.axvline(1.0, color=INK2, lw=1.0, ls=":")
    ax2.text(1.02, 1.5, "critical", fontsize=9, color=INK2)
    ax2.text(1 + 2 * 0.01 / MAT["Mn-Cu M2052"]["eta"] + 0.02, 1.5, "Mn-Cu threshold", fontsize=9, color=INK2)
    ax2.set_xlim(0, 3.0); ax2.set_ylim(0, 70)
    ax2.set_xlabel("speed / first critical speed  (Ω/ω_n)"); ax2.set_ylabel("orbit radius / eccentricity")
    ax2.legend(loc="upper left", fontsize=9.5, frameon=False, labelcolor=INK, bbox_to_anchor=(0.0, 0.93))


# ------------------------------------------------------------------ scene 4
def scene4(fig, u):
    F = json.loads((FT / "theory" / "damping_fatigue_thermal.json").read_text())["fatigue_cycled_disk"]
    header(fig, "4", "Using more strength needs cleaner metal",
           "Cycling 50 %↔100 % speed (R = 0.25). Paris-law life of a centre flaw, and Murakami's allowable inclusion size.")
    footer(fig, "Paris law (Barsom constants, ΔK_th = 5 MPa√m) and Murakami √area model, theory/damping_fatigue_thermal.py")
    ax = fig.add_axes([0.07, 0.13, 0.40, 0.68])
    style(ax)
    C, m, dKth = 1.36e-10, 2.25, 5.0
    show = [("AISI 4340 Q&T", 600.0, 100.0), ("18Ni(300) maraging", 1140.0, 70.0)]
    a0s = np.geomspace(0.03e-3, 3e-3, 60)
    k = max(2, int(len(a0s) * min(u / 0.6, 1.0)))
    for name, smax, KIC in show:
        dS = 0.75 * smax
        Y = (2 / math.pi) * dS * math.sqrt(math.pi)
        a_th = (dKth / Y) ** 2
        a_c = math.pi * (KIC / (2 * smax)) ** 2
        Ns = []
        for a0 in a0s:
            if a0 <= a_th or a0 >= a_c:
                Ns.append(np.nan)
                continue
            a = np.geomspace(a0, a_c, 2000)
            Ns.append(np.trapezoid(1 / (C * ((Y * np.sqrt(a)) ** m - dKth**m)), a))
        Ns = np.array(Ns)
        ax.plot(a0s[:k] * 1e3, Ns[:k], color=COL[name], lw=2, label=f"{SHORT[name]}, peak {smax:.0f} MPa")
        ax.axvline(a_th * 1e3, color=COL[name], lw=1, ls=":")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.02, 3); ax.set_ylim(1e3, 1e7)
    ax.set_xlabel("initial flaw radius at disk centre (mm)"); ax.set_ylabel("charge/discharge cycles to burst")
    ax.text(0.031, 1.3e3, "dotted: flaws smaller than this never grow", fontsize=9, color=INK2)
    ax.legend(loc="upper right", fontsize=9.5, frameon=False, labelcolor=INK)
    # right: Murakami allowable sqrt(area) vs peak design stress
    ax2 = fig.add_axes([0.57, 0.13, 0.40, 0.68])
    style(ax2)
    s = np.linspace(300, 1300, 200)
    R_ = 0.25
    for name, HV in [("AISI 4340 Q&T", 350), ("18Ni(300) maraging", 560)]:
        alpha = 0.226 + HV * 1e-4
        sa = s * (1 - R_) / 2
        sq = (1.56 * (HV + 120) * ((1 - R_) / 2) ** alpha / sa) ** 6
        kk = max(2, int(len(s) * min(max(u - 0.3, 0) / 0.5, 1.0)))
        ax2.plot(s[:kk], sq[:kk], color=COL[name], lw=2, label=f"{SHORT[name]} (HV {HV})")
    for rec in F:
        if rec["K_IC_MPa_sqrt_m"] in (100.0, 70.0) and u > 0.8:
            nm = rec["material"]
            ax2.plot([rec["sigma_max_MPa"]], [rec["murakami_sqrt_area_allow_interior_um"]], "o", ms=9, color=COL[nm], mec=SURF, mew=2)
            ax2.text(rec["sigma_max_MPa"] + 25, rec["murakami_sqrt_area_allow_interior_um"] * 1.15,
                     f"{rec['murakami_sqrt_area_allow_interior_um']:.0f} µm", fontsize=10, color=INK)
    ax2.set_yscale("log"); ax2.set_xlim(300, 1300); ax2.set_ylim(5, 5000)
    ax2.set_xlabel("peak design stress at disk centre (MPa)"); ax2.set_ylabel("largest tolerable inclusion √area (µm)")
    ax2.legend(loc="upper right", fontsize=9.5, frameon=False, labelcolor=INK)


SCENES = {1: (14, scene1), 2: (14, scene2), 3: (15, scene3), 4: (13, scene4)}


def render(scenes, fps, preview, out_stem):
    df = load_campbell()
    sims = None
    if 3 in scenes:
        sims = {"steel": jeffcott(MAT["AISI 4340 Q&T"]["eta"]), "mncu": jeffcott(MAT["Mn-Cu M2052"]["eta"])}
    plan = []
    for s in scenes:
        if s == 2 and df is None:
            print("scene 2 skipped: no ROSS Campbell CSV yet")
            continue
        if s in SCENES:
            plan.append(s)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=SURF)

    def draw(s, u):
        fig.clf()
        fig.patch.set_facecolor(SURF)
        fn = SCENES[s][1]
        if s == 2:
            fn(fig, u, df)
        elif s == 3:
            fn(fig, u, sims)
        else:
            fn(fig, u)

    if preview:
        for s in plan:
            for u in (0.35, 1.0):
                draw(s, u)
                fig.savefig(HERE / f"preview_scene{s}_{int(u*100)}.png", dpi=60)
        return
    import imageio_ffmpeg
    import subprocess
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    mp4 = HERE / f"{out_stem}.mp4"
    proc = subprocess.Popen([exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1280x720",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
                             "-preset", "medium", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for s in plan:
        n = int(SCENES[s][0] * fps)
        for i in range(n):
            draw(s, i / (n - 1))
            fig.canvas.draw()
            proc.stdin.write(np.asarray(fig.canvas.buffer_rgba()).tobytes())
        print("scene", s, "done", flush=True)
    proc.stdin.close()
    proc.wait()
    print("wrote", mp4)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", default="1,2,3,4")
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", default="flywheel_field_tests")
    a = ap.parse_args()
    render([int(x) for x in a.scenes.split(",")], a.fps, a.preview, a.out)
