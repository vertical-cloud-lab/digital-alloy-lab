"""Operation data of the LUT FIRI AMB rotor: the 0-300 rpm rotation test and the lift-up test.

Usage:  python -I 01_operation_data.py <download dir>/files <out dir>

Reads (never executes) [LUT_HST]_FIRI_OD_Rotational_test.mat (a MATLAB table, decoded with mat-io),
[LUT_HST]_FIRI_OD_Liftup_test.mat and [LUT_HST]_FIRI_MD_data.mat (for Ks, Ki and the model mass).
Writes operation_summary.json, rotational_1x_per_rev.csv, liftup_metrics.csv,
fig_rotational_test.png and fig_liftup.png.
"""
import json
import os
import sys

import matio
import numpy as np
import pandas as pd
import scipy.io as sio
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _style  # noqa: E402
from _style import CAT, NEUTRAL, TEXT2  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

_style.apply()
FILES, OUT = sys.argv[1], sys.argv[2]
ROT = os.path.join(FILES, "PQ7GV4", "[LUT_HST]_FIRI_OD_Rotational_test.mat")
LIFT = os.path.join(FILES, "PQ7GV4", "[LUT_HST]_FIRI_OD_Liftup_test.mat")
MD = os.path.join(FILES, "YBDYCV", "[LUT_HST]_FIRI_MD_data.mat")
G0 = 9.81

md = sio.loadmat(MD)
Ks, Ki = float(md["Ks"].squeeze()), float(md["Ki"].squeeze())
m_model = float(np.ones(7) @ np.linalg.inv(md["Bm"][14:, :])[0::2, 0::2] @ np.ones(7))
res = {"Ks_N_per_m": Ks, "Ki_N_per_A": Ki, "rotor_mass_model_kg": m_model}

# ---------------------------------------------------------------- rotation test
tab = matio.load_from_mat(ROT)["pyoritys"]
fast = tab.iloc[:, :12]
slow = tab[["Name1", "PositiondX", "PositiondY", "PositionnX", "PositionnY"]].dropna(how="all")
tf = fast["Name"].to_numpy() / 1e3          # the time columns are in ms
ts = slow["Name1"].to_numpy() / 1e3
fs_f, fs_s = 1 / np.median(np.diff(tf)), 1 / np.median(np.diff(ts))
dup = all(np.array_equal(tab[a].dropna().to_numpy(), tab[b].dropna().to_numpy()) for a, b in [
    ("PositionnX", "PositionnXPositionnYX"), ("PositionnY", "PositionnXPositionnYY"),
    ("PositiondX", "PositiondXPositiondYX"), ("PositiondY", "PositiondXPositiondYY")])
pos = {k: slow[f"Position{k[0]}{k[1]}"].to_numpy() for k in ["dX", "dY", "nX", "nY"]}
# Coil currents: the "p" coil is logged positive and the "n" coil negative. Differential drive:
# bias i0 = (Ip - In)/2, control current ic = (Ip + In)/2 (signed values as logged).
ic, i0 = {}, {}
for ax in ["DX", "DY", "NX", "NY", "Z"]:
    p, n = fast[f"Curr{ax}p"].to_numpy(), fast[f"Curr{ax}n"].to_numpy()
    ic[ax], i0[ax] = (p + n) / 2, (p - n) / 2
res["rotation_test"] = {
    "rows_fast": len(tf), "rows_slow": len(ts), "duration_s": float(tf[-1] - tf[0]),
    "fs_currents_Hz": round(fs_f, 3), "fs_positions_Hz": round(fs_s, 3),
    "channels_fast": list(fast.columns), "channels_slow": list(slow.columns),
    "xy_orbit_columns_are_duplicates": bool(dup),
    "bias_current_A": {k: round(float(np.mean(v)), 3) for k, v in i0.items()},
    "mean_control_current_A": {k: round(float(np.mean(v)), 3) for k, v in ic.items()},
}
# Static load check: the vertical (Y) control currents carry the rotor weight.
Fy = Ki * (np.mean(ic["DY"]) + np.mean(ic["NY"]))
res["rotation_test"]["weight_from_Y_currents_N"] = round(Fy, 1)
res["rotation_test"]["mass_from_Y_currents_kg"] = round(Fy / G0, 2)

# Speed from the D-end orbit angle (the orbit is dominated by a forward 1x component).
b, a = signal.butter(4, 20 / (fs_s / 2))
xf = {k: signal.filtfilt(b, a, v - v.mean()) for k, v in pos.items()}
theta = np.unwrap(np.arctan2(xf["dY"], xf["dX"]))
theta_n = np.unwrap(np.arctan2(xf["nY"], xf["nX"]))
w = int(0.25 * fs_s)
speed_hz = signal.savgol_filter(theta, w | 1, 2, deriv=1, delta=1 / fs_s) / (2 * np.pi)
speed_hz_n = signal.savgol_filter(theta_n, w | 1, 2, deriv=1, delta=1 / fs_s) / (2 * np.pi)

# Per-revolution 1x (and 2x) phasors, using the D-end orbit angle as a tachometer.
rev = np.floor((theta - theta[0]) / (2 * np.pi)).astype(int)
th_fast = np.interp(tf, ts, theta)
rev_fast = np.floor((th_fast - theta[0]) / (2 * np.pi)).astype(int)
rows = []
for r in range(rev.max()):
    s = rev == r
    sf = rev_fast == r
    if s.sum() < 20:
        continue
    row = {"rev": r, "t_mid_s": float(ts[s].mean()), "speed_rpm": float(60 * speed_hz[s].mean())}
    e1, e2 = np.exp(-1j * theta[s]), np.exp(-2j * theta[s])
    for k, v in pos.items():
        v = v[s] - v[s].mean()
        row[f"{k}_1x_um"] = float(np.abs(2 * np.mean(v * e1)))
        row[f"{k}_1x_deg"] = float(np.degrees(np.angle(2 * np.mean(v * e1))))
        row[f"{k}_2x_um"] = float(np.abs(2 * np.mean(v * e2)))
    ef = np.exp(-1j * th_fast[sf])
    for k in ["DX", "DY", "NX", "NY"]:
        v = ic[k][sf] - ic[k][sf].mean()
        ph = 2 * np.mean(v * ef)
        row[f"ic{k}_1x_A"] = float(np.abs(ph))
        row[f"ic{k}_1x_deg"] = float(np.degrees(np.angle(ph)))
    rows.append(row)
rv = pd.DataFrame(rows)
rv.to_csv(os.path.join(OUT, "rotational_1x_per_rev.csv"), index=False, float_format="%.4g")

steady = ts > 4.0
st_rev = rv[rv.t_mid_s > 4.0]
rt = res["rotation_test"]
rt["speed_start_rpm"] = round(float(60 * np.median(speed_hz[ts < 0.25])), 1)
rt["speed_steady_rpm_median"] = round(float(60 * np.median(speed_hz[steady])), 1)
rt["speed_steady_rpm_p5_p95"] = [round(float(60 * np.percentile(speed_hz[steady], q)), 1) for q in (5, 95)]
rt["speed_D_vs_N_orbit_median_abs_diff_rpm"] = round(float(60 * np.median(np.abs(speed_hz - speed_hz_n))), 2)
rt["revolutions_tracked"] = int(len(rv))
rt["ramp_end_s"] = round(float(ts[np.argmax(speed_hz > 0.97 * np.median(speed_hz[steady]))]), 2)
# 1x amplitudes at steady speed, and the current needed to cancel the negative stiffness at 1x.
ss = {}
for k, kc in [("dX", "DX"), ("dY", "DY"), ("nX", "NX"), ("nY", "NY")]:
    a_um = float(st_rev[f"{k}_1x_um"].median())
    a_ic = float(st_rev[f"ic{kc}_1x_A"].median())
    dphi = float(np.median((st_rev[f"ic{kc}_1x_deg"] - st_rev[f"{k}_1x_deg"] + 180) % 360 - 180))
    ss[k] = {"pos_1x_um": round(a_um, 2), "pos_2x_um": round(float(st_rev[f"{k}_2x_um"].median()), 2),
             "ic_1x_A": round(a_ic, 3), "Ks_over_Ki_times_pos_1x_A": round(Ks / Ki * a_um * 1e-6, 3),
             "Ki_ic_1x_N": round(Ki * a_ic, 2), "Ks_pos_1x_N": round(Ks * a_um * 1e-6, 2),
             "phase_ic_minus_pos_deg": round(dphi, 1)}
rt["steady_1x"] = ss
first = rv.iloc[:3]
rt["first_revs_1x_um"] = {k: round(float(first[f"{k}_1x_um"].mean()), 2) for k in ["dX", "dY", "nX", "nY"]}
rt["first_revs_speed_rpm"] = round(float(first.speed_rpm.mean()), 1)
# amplitude vs speed exponent over the ramp (log-log fit, revolutions before the ramp ends)
ramp = rv[rv.t_mid_s < rt["ramp_end_s"]]
rt["ramp_amp_speed_exponent"] = {k: round(float(np.polyfit(np.log(ramp.speed_rpm), np.log(ramp[f"{k}_1x_um"]), 1)[0]), 2)
                                 for k in ["dX", "dY", "nX", "nY"]}
# time constant check: 1x amplitude keeps growing at constant speed after the ramp?
post = rv[(rv.t_mid_s > rt["ramp_end_s"]) & (rv.t_mid_s < rt["ramp_end_s"] + 1.5)]
rt["dY_1x_um_first_rev_after_ramp"] = round(float(post["dY_1x_um"].iloc[0]), 1) if len(post) else None
rt["dY_1x_um_steady"] = ss["dY"]["pos_1x_um"]

# Steady-state spectra
def asd(x, fs, nper):
    f, p = signal.welch(x - x.mean(), fs=fs, nperseg=nper, window="hann")
    return f, np.sqrt(p)

f_s, A_dY = asd(pos["dY"][steady], fs_s, 2 ** 13)
_, A_nY = asd(pos["nY"][steady], fs_s, 2 ** 13)
f_f, A_icDY = asd(ic["DY"][tf > 4.0], fs_f, 2 ** 16)
f1 = rt["speed_steady_rpm_median"] / 60
rt["f_1x_Hz"] = round(f1, 3)


def top_peaks(f, A, fmin=1.0, fmax=None, n=8):
    m = (f >= fmin) & (f <= (fmax or f[-1]))
    idx, _ = signal.find_peaks(A[m], prominence=np.median(A[m]) * 3)
    idx = idx[np.argsort(A[m][idx])[::-1][:n]]
    return [{"f_Hz": round(float(f[m][i]), 2), "order": round(float(f[m][i] / f1), 2),
             "asd": float(f"{A[m][i]:.4g}")} for i in sorted(idx, key=lambda i: f[m][i])]


rt["spectrum_peaks_dY_um_per_rtHz"] = top_peaks(f_s, A_dY, fmax=990)
rt["spectrum_peaks_icDY_A_per_rtHz"] = top_peaks(f_f, A_icDY, fmax=5000)
rt["pos_rms_steady_um"] = {k: round(float(np.std(v[steady])), 2) for k, v in pos.items()}
rt["pos_rms_steady_minus_1x2x_um"] = {}
for k, v in pos.items():   # remove 1x and 2x per revolution, what is left is noise/non-synchronous
    vv = v[steady] - v[steady].mean()
    th = theta[steady]
    X = np.column_stack([np.cos(th), np.sin(th), np.cos(2 * th), np.sin(2 * th)])
    coef, *_ = np.linalg.lstsq(X, vv, rcond=None)
    rt["pos_rms_steady_minus_1x2x_um"][k] = round(float(np.std(vv - X @ coef)), 2)
zf = fast["POS_Z_SCALED"].to_numpy()
rt["axial_POS_Z_SCALED_std"] = round(float(np.std(zf[tf > 4])), 2)

# ---------------------------------------------------------------- figure: rotation test
fig, axs = plt.subplots(2, 2, figsize=(10.5, 7.6))
ax = axs[0, 0]
ax.plot(ts, 60 * speed_hz, color=CAT[0], label="from D-end orbit")
ax.plot(ts, 60 * speed_hz_n, color=CAT[1], lw=1.2, ls="--", label="from N-end orbit")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Rotor speed (rpm)")
ax.set_title("Speed: the only run-up in the collection", loc="left")
ax.set_ylim(0, 340)
ax.legend(loc="lower right")
ax = axs[0, 1]
for i, k in enumerate(["dX", "dY", "nX", "nY"]):
    ax.plot(rv.speed_rpm, rv[f"{k}_1x_um"], ".", ms=4, color=CAT[i], label=k)
ax.set_xlabel("Rotor speed (rpm)")
ax.set_ylabel("1× amplitude per revolution (µm)")
ax.set_title("1× amplitude per revolution vs speed", loc="left")
ax.legend(title="sensor axis", ncol=2, loc="upper left")
ax = axs[1, 0]
win = ts > 8.0
win &= ts < 8.0 + 1 / f1 * 2
for i, k in enumerate(["d", "n"]):
    ax.plot(pos[k + "X"][win] - pos[k + "X"][steady].mean(), pos[k + "Y"][win] - pos[k + "Y"][steady].mean(),
            color=CAT[i], lw=1.2, label={"d": "D-end sensor", "n": "N-end sensor"}[k])
w0 = (ts > 0.0) & (ts < 0.6)
ax.plot(pos["dX"][w0] - pos["dX"][w0].mean(), pos["dY"][w0] - pos["dY"][w0].mean(), color=NEUTRAL, lw=1.0,
        label=f"D-end, first 0.6 s ({60 * speed_hz[w0].min():.0f}-{60 * speed_hz[w0].max():.0f} rpm)")
ax.set_aspect("equal")
ax.set_xlabel("x (µm, mean removed)")
ax.set_ylabel("y (µm, mean removed)")
ax.set_title(f"Orbits, 2 revolutions at {rt['speed_steady_rpm_median']:.0f} rpm", loc="left")
ax.legend(loc="upper left", fontsize=8)
lim = 1.25 * max(np.abs(ax.get_xlim()).max(), np.abs(ax.get_ylim()).max())
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim * 1.35)
ax = axs[1, 1]
ax.semilogy(f_s, A_dY, color=CAT[0], lw=1.2, label="D-end y")
ax.semilogy(f_s, A_nY, color=CAT[1], lw=1.2, label="N-end y")
ax.set_xlim(0, 200)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Displacement ASD (µm/√Hz)")
ax.set_title(f"Spectrum at steady speed (1× = {f1:.2f} Hz)", loc="left")
ax.legend(loc="upper right")
fig.text(0.01, 0.005, "LUT FIRI rotor (Harvard Dataverse doi:10.7910/DVN/PQ7GV4, CC BY 4.0). Positions 2 kHz, "
         "currents 20 kHz. Speed has no tachometer channel; it is taken from the orbit angle.",
         color=TEXT2, fontsize=8)
fig.tight_layout(rect=(0, 0.025, 1, 1))
fig.savefig(os.path.join(OUT, "fig_rotational_test.png"))
plt.close(fig)

# ---------------------------------------------------------------- lift-up test
lm = sio.loadmat(LIFT)
E, S = lm["Exp_DATA"], lm["Sim_DATA"]
E = E[~np.isnan(E).any(axis=1)]
SHIFT = 1.4145  # time shift applied to Sim_DATA in the depositors' own plotting script
lift = {"exp_rows": int(len(E)), "sim_rows": int(len(S)),
        "exp_dt_s": float(np.median(np.diff(E[:, 0]))), "sim_dt_s": float(np.median(np.diff(S[:, 0]))),
        "columns": ["time_s", "z1_um (horizontal, sensor 1)", "y1_um (vertical, sensor 1)",
                    "z2_um (horizontal, sensor 2)", "y2_um (vertical, sensor 2)"], "sim_time_shift_s": SHIFT}
metrics = []
for name, D, tshift in [("experiment", E, 0.0), ("simulation", S, SHIFT)]:
    t = D[:, 0] + tshift
    for j, lab in [(2, "y1 (sensor 1)"), (4, "y2 (sensor 2)")]:
        y = D[:, j]
        y_rest = float(np.median(y[t < t[0] + 0.05]))
        y_end = float(np.median(y[-int(0.1 / np.median(np.diff(t))):]))
        step = y_end - y_rest
        t10 = t[np.argmax(y > y_rest + 0.1 * step)]
        t90 = t[np.argmax(y > y_rest + 0.9 * step)]
        pk = float(y.max())
        band = 0.05 * abs(step)
        outside = np.where(np.abs(y - y_end) > band)[0]
        t_settle = float(t[outside[-1]] - t10) if len(outside) else 0.0
        metrics.append({"data": name, "signal": lab, "rest_position_um": round(y_rest, 1),
                        "final_position_um": round(y_end, 2), "step_um": round(step, 1),
                        "rise_10_90_ms": round(1e3 * (t90 - t10), 2), "t10_s": round(float(t10), 4),
                        "peak_um": round(pk, 1), "overshoot_pct": round(100 * (pk - y_end) / abs(step), 1),
                        "settling_5pct_ms_after_t10": round(1e3 * t_settle, 1),
                        "final_std_um": round(float(np.std(y[-int(0.1 / np.median(np.diff(t))):])), 2)})
lmet = pd.DataFrame(metrics)
lmet.to_csv(os.path.join(OUT, "liftup_metrics.csv"), index=False)
# simulation vs experiment on the experiment's time base (2.1-2.4 s, the authors' plotting window)
te = E[:, 0]
wv = (te >= 2.1) & (te <= 2.4)
for j, lab in [(2, "y1"), (4, "y2")]:
    ys = np.interp(te[wv], S[:, 0] + SHIFT, S[:, j])
    lift[f"rmse_sim_vs_exp_{lab}_um"] = round(float(np.sqrt(np.mean((ys - E[wv, j]) ** 2))), 1)
lift["horizontal_rest_offsets_um"] = {"z1": round(float(np.median(E[:50, 1])), 1), "z2": round(float(np.median(E[:50, 3])), 1)}
lift["metrics"] = metrics
res["liftup_test"] = lift

fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw={"width_ratios": [1.0, 1.25]})
for ax, xl in zip(axs, [(E[0, 0], E[-1, 0]), (2.1, 2.4)]):
    ax.plot(E[:, 0], E[:, 2], color=CAT[0], label="Sensor 1, experiment")
    ax.plot(S[:, 0] + SHIFT, S[:, 2], color=CAT[1], lw=1.4, ls="--", label="Sensor 1, simulation")
    ax.plot(E[:, 0], E[:, 4], color=CAT[2], label="Sensor 2, experiment")
    ax.plot(S[:, 0] + SHIFT, S[:, 4], color=CAT[3], lw=1.4, ls="--", label="Sensor 2, simulation")
    ax.set_xlim(*xl)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Vertical displacement (µm)")
axs[0].set_title("Lift-up from the touchdown bearings", loc="left")
axs[1].set_title("Zoom (the depositors' plotting window)", loc="left")
axs[1].legend(loc="lower right", fontsize=8)
fig.text(0.01, 0.01, f"Simulation shifted by +{SHIFT} s as in the depositors' script. Experiment sampled at "
         f"{1/lift['exp_dt_s']:.0f} Hz, simulation at {1/lift['sim_dt_s']:.0f} Hz.", color=TEXT2, fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "fig_liftup.png"))
plt.close(fig)

with open(os.path.join(OUT, "operation_summary.json"), "w") as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1)[:6000])
