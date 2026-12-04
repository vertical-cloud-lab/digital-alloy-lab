"""Rotor-AMB model shared in the LUT FIRI collection: modes, closed loop with the published PID, Campbell.

Usage:  python -I 02_rotor_model.py <download dir>/files <out dir>

Reads [LUT_HST]_FIRI_MD_data.mat (SEREP-reduced Timoshenko-beam rotor: Am, Bm, Gm, Ca, Cs, Ta, Ks, Ki,
wb) and the two axial-AMB identification tables. The PID parameters are typed in from the text of
[LUT_HST]_FIRI_DF_PIDcontrol.mlx (no integral time is given there, so the loop is closed without the
integral term). Writes rotor_model_summary.json, campbell_pid.csv, amb_effective_coeffs.csv,
fig_rotor_model.png and fig_axial_id.png.
"""
import json
import os
import sys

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
md = sio.loadmat(os.path.join(FILES, "YBDYCV", "[LUT_HST]_FIRI_MD_data.mat"))
Am, Bm, Gm = md["Am"], md["Bm"], md["Gm"]
Ca, Cs, Ta = md["Ca"].astype(float), md["Cs"].astype(float), md["Ta"].astype(float)
Ks, Ki, wb = float(md["Ks"].squeeze()), float(md["Ki"].squeeze()), float(md["wb"].squeeze())
n = Am.shape[0] // 2
Minv = Bm[n:, :]
M = np.linalg.inv(Minv)
K = -M @ Am[n:, :n]
C = -M @ Am[n:, n:]
Gb = Gm[n:, n:]          # this block is M^-1 G (M @ Gb is skew-symmetric), so it enters as -Omega*Gb
Gr = M @ Gb
DOF = ["a1", "a2", "s1", "s2", "b1", "b2", "u"]          # x, y at each (order of the delta vector)
NODE = {"a1": 8, "a2": 41, "s1": 10, "s2": 38, "b1": 5, "b2": 44, "u": 33}
ones = np.zeros(n)
ones[0::2] = 1
res = {"n_dof": n, "dof_order": [f"{d}_{c}" for d in DOF for c in "xy"], "nodes": NODE,
       "Ks_N_per_m": Ks, "Ki_N_per_A": Ki, "actuator_bandwidth_rad_s": wb,
       "actuator_bandwidth_Hz": wb / 2 / np.pi,
       "rotor_mass_kg": float(ones @ M @ ones),
       "M_symmetric": bool(np.allclose(M, M.T, rtol=1e-9, atol=1e-12)),
       "K_rigid_body_residual": float(np.abs(K @ ones).max() / np.abs(K).max()),
       "Gm_block_is_Minv_G": bool(np.allclose(Gr, -Gr.T, atol=1e-9 * np.abs(Gr).max())),
       "Gm_block_itself_skew": bool(np.allclose(Gb, -Gb.T, atol=1e-9 * np.abs(Gb).max()))}
# damping in the beam model: proportional to K?
beta = np.linalg.lstsq(K.ravel()[:, None], C.ravel(), rcond=None)[0][0]
res["C_vs_K_proportional_beta_s"] = float(beta)
res["C_minus_betaK_rel"] = float(np.abs(C - beta * K).max() / np.abs(C).max())

# Free-free modes (no bearings)
lam = np.linalg.eigvals(Am)
ff = np.unique(np.round(np.abs(lam.imag) / 2 / np.pi, 2))
res["free_free_bending_Hz"] = [float(x) for x in ff if x > 1]
# Mode shape of the first bending mode at the 7 stations (x plane), real part
w2, V = np.linalg.eig(np.linalg.solve(M[0::2, 0::2], K[0::2, 0::2]))
o = np.argsort(w2.real)
res["free_free_bending_Hz_undamped_x"] = [float(np.sqrt(max(w, 0)) / 2 / np.pi) for w in w2.real[o]][:7]
v1 = V[:, o[2]].real
res["bending1_shape_x_at"] = {d: round(float(v1[i] / np.abs(v1).max()), 3) for i, d in enumerate(DOF)}

# ---------------------------------------------------------------- controller (DF_PIDcontrol.mlx table)
PID = {"DE": dict(Kp=23116, Kd=94, Tf=0.0010, wLP=1335, zLP=0.12, wn=1922, zn=0.32, wd=1608, zd=0.29),
       "NDE": dict(Kp=23408, Kd=95, Tf=0.0009, wLP=1838, zLP=0.11, wn=989, zn=0.23, wd=1360, zd=0.59)}


def ctrl_tf(p, scale=1.0):
    """PD with filtered derivative x 2nd-order low-pass x 2nd-order lead/lag (frequencies x scale)."""
    wLP, wn, wd = p["wLP"] * scale, p["wn"] * scale, p["wd"] * scale
    num = np.polymul([p["Kp"] * p["Tf"] + p["Kd"], p["Kp"]], [wLP ** 2])
    den = np.polymul([p["Tf"], 1.0], [1.0, 2 * p["zLP"] * wLP, wLP ** 2])
    num = np.polymul(num, [1 / wn ** 2, 2 * p["zn"] / wn, 1.0])
    den = np.polymul(den, [1 / wd ** 2, 2 * p["zd"] / wd, 1.0])
    return num, den


def closed_loop_A(Omega, scale=1.0):
    """States: q (n), qdot (n), coil currents (4), controller states (4 axes)."""
    Kt = K - Ta @ (Ks * np.eye(4)) @ Ca           # AMB negative stiffness at the actuator nodes
    blocks = []
    for side in ["DE", "DE", "NDE", "NDE"]:        # axis order: a1x, a1y, a2x, a2y (a1 = DE, a2 = NDE)
        a, b, c, d = signal.tf2ss(*ctrl_tf(PID[side], scale))
        blocks.append((a, b, c, d))
    nc = sum(bl[0].shape[0] for bl in blocks)
    N = 2 * n + 4 + nc
    A = np.zeros((N, N))
    A[:n, n:2 * n] = np.eye(n)
    A[n:2 * n, :n] = -Minv @ Kt
    A[n:2 * n, n:2 * n] = -Minv @ C - Omega * Gb
    A[n:2 * n, 2 * n:2 * n + 4] = -Minv @ Ta * Ki   # F = Ks*delta - Ki*i
    A[2 * n:2 * n + 4, 2 * n:2 * n + 4] = -wb * np.eye(4)
    k0 = 2 * n + 4
    for j, (a, b, c, d) in enumerate(blocks):
        m = a.shape[0]
        sl = slice(k0, k0 + m)
        y_row = Cs[j]                               # sensor displacement for this axis
        A[sl, sl] = a
        A[sl, :n] += np.outer(b[:, 0], y_row)
        # u = +(c xc + d y): the minus sign is already in F = Ks*delta - Ki*u (eq. 1.3 of the .mlx)
        A[2 * n + j, sl] += wb * c[0]
        A[2 * n + j, :n] += wb * d[0, 0] * y_row
        k0 += m
    return A


def modes(A):
    lam = np.linalg.eigvals(A)
    lam = lam[lam.imag > 1e-6]
    f = lam.imag / 2 / np.pi
    z = -lam.real / np.abs(lam)
    o = np.argsort(f)
    return f[o], z[o]


for scale, lab in [(1.0, "rad/s"), (2 * np.pi, "Hz")]:
    lam = np.linalg.eigvals(closed_loop_A(0.0, scale))
    res[f"closed_loop_stable_at_0rpm_if_filter_freqs_in_{lab.replace('/', '_per_')}"] = bool(lam.real.max() < 0)
    res[f"max_real_eig_if_{lab.replace('/', '_per_')}"] = float(lam.real.max())
SCALE = 1.0  # rad/s (see the two flags above)

# Campbell / damping vs speed
speeds = np.linspace(0, 40000, 161)
rows = []
for rpm in speeds:
    f, z = modes(closed_loop_A(rpm * 2 * np.pi / 60, SCALE))
    for i, (fi, zi) in enumerate(zip(f, z)):
        if fi < 3000:
            rows.append({"rpm": rpm, "mode_index": i, "f_Hz": fi, "zeta": zi})
camp = pd.DataFrame(rows)
camp.to_csv(os.path.join(OUT, "campbell_pid.csv"), index=False, float_format="%.5g")
f0, z0 = modes(closed_loop_A(0.0, SCALE))
lowm = [(round(float(a), 1), round(float(b), 3)) for a, b in zip(f0, z0) if a < 1500]
res["closed_loop_modes_0rpm_f_Hz_zeta"] = lowm
# min damping vs speed and the first speed where any mode goes unstable
zmin = camp.groupby("rpm").zeta.min()
res["min_damping_ratio_vs_rpm"] = {int(k): round(float(v), 4) for k, v in zmin.iloc[::10].items()}
uns = zmin[zmin < 0]
res["first_unstable_rpm_on_grid"] = float(uns.index[0]) if len(uns) else None
# synchronous crossings (1x line): modes are sorted by frequency at each speed, so a crossing is a
# sign change of f_i - rpm/60 between neighbouring grid speeds for the same index; keep zeta < 0.3.
cross = []
for i in sorted(camp.mode_index.unique()):
    s_ = camp[camp.mode_index == i].sort_values("rpm")
    d = s_.f_Hz.to_numpy() - s_.rpm.to_numpy() / 60
    for kk in np.where(np.sign(d[:-1]) != np.sign(d[1:]))[0]:
        r = float(np.interp(0, [d[kk], d[kk + 1]], s_.rpm.to_numpy()[kk:kk + 2]))
        z = float(np.interp(r, s_.rpm, s_.zeta))
        if z < 0.3 and not any(abs(c["rpm"] - r) < 400 for c in cross):
            cross.append({"rpm": round(r), "f_Hz": round(r / 60, 1), "zeta": round(z, 3)})
res["synchronous_crossings_zeta_below_0p3"] = sorted(cross, key=lambda c: c["rpm"])
rig = [(f, z) for f, z in lowm if f < 100]
res["rigid_body_modes_0rpm"] = rig
res["rigid_body_critical_rpm_approx"] = [round(60 * f) for f, _ in rig[::2]]

# Effective AMB stiffness and damping per bearing vs frequency (what a ROSS bearing element needs)
fr = np.logspace(0, np.log10(2000), 400)
eff = {"f_Hz": fr}
for side in ["DE", "NDE"]:
    num, den = ctrl_tf(PID[side], SCALE)
    s = 2j * np.pi * fr
    H = np.polyval(num, s) / np.polyval(den, s) * wb / (s + wb) * Ki     # N/m
    eff[f"k_eff_{side}_N_per_m"] = H.real - Ks
    eff[f"c_eff_{side}_Ns_per_m"] = H.imag / (2 * np.pi * fr)
effd = pd.DataFrame(eff)
effd.to_csv(os.path.join(OUT, "amb_effective_coeffs.csv"), index=False, float_format="%.5g")
for side in ["DE", "NDE"]:
    for fq in [5.0, 30.0, 100.0, 250.0]:
        j = np.argmin(np.abs(fr - fq))
        res.setdefault("amb_effective", {})[f"{side}_{fq:g}Hz"] = {
            "k_N_per_m": round(float(eff[f"k_eff_{side}_N_per_m"][j])),
            "c_Ns_per_m": round(float(eff[f"c_eff_{side}_Ns_per_m"][j]), 1)}

# Output sensitivity (ISO 14839-3 style): S = (I + P K)^-1 from current command to sensor
fs_ = np.logspace(0, np.log10(3000), 600)
Kt = K - Ta @ (Ks * np.eye(4)) @ Ca
Smax, Sdiag = [], []
TF = {sd: ctrl_tf(PID[sd], SCALE) for sd in PID}
for fq in fs_:
    s = 2j * np.pi * fq
    Z = -(2 * np.pi * fq) ** 2 * M + s * C + Kt                 # Omega = 0
    P = Cs @ np.linalg.solve(Z, -Ta * Ki) * (wb / (s + wb))     # 4x4, i_cmd -> sensor displacement
    Kc = np.diag([np.polyval(TF[sd][0], s) / np.polyval(TF[sd][1], s) for sd in ["DE", "DE", "NDE", "NDE"]])
    S = np.linalg.inv(np.eye(4) - P @ Kc)       # u = +K y and P carries the -Ki
    Smax.append(np.linalg.svd(S, compute_uv=False)[0])
    Sdiag.append(np.abs(np.diag(S)))
Smax, Sdiag = np.array(Smax), np.array(Sdiag)
res["sensitivity_peak_dB_maxsv"] = round(float(20 * np.log10(Smax.max())), 2)
res["sensitivity_peak_f_Hz"] = round(float(fs_[np.argmax(Smax)]), 1)
res["sensitivity_peak_dB_diag"] = [round(float(20 * np.log10(Sdiag[:, j].max())), 2) for j in range(4)]
res["iso14839_3_zone_limits_dB"] = {"A/B": 9.5, "B/C": 12.0, "C/D": 14.0}

# Axial identification tables (CC0)
ax_id = {}
for key, p in [("FIRI", os.path.join(FILES, "OJ2WDL", "LUT_HST_FIRI_AXIAL_ID.csv")),
               ("3AMB", os.path.join(FILES, "EFBYV1", "LUT_HST_3AMB_AXIAL_ID.csv"))]:
    d = pd.read_csv(p)
    d.columns = ["f_Hz", "mag", "phase_rad"]
    ax_id[key] = d
    res.setdefault("axial_id", {})[key] = {
        "rows": int(len(d)), "f_range_Hz": [float(d.f_Hz.min()), float(d.f_Hz.max())],
        "mag_range": [float(d.mag.min()), float(d.mag.max())],
        "f_at_phase_minus_pi_over_2_or_peak_Hz": float(d.f_Hz[np.argmax(d.mag.to_numpy())]),
        "units": "not stated in the file or the dataset description"}

# The shared LQG controller is a MATLAB ss object (MCOS); mat-io's raw mode exposes its matrices.
import matio  # noqa: E402


def _mstring(v):
    """Decode a MATLAB string array as saved in MAT v5 (uint64 header + UTF-16 payload)."""
    a = np.asarray(v.properties["any"]).ravel().astype(np.uint64)
    nd = int(a[1])
    cnt = int(np.prod([int(x) for x in a[2:2 + nd]]))
    lens = [int(x) for x in a[2 + nd:2 + nd + cnt]]
    chars = a[2 + nd + cnt:].tobytes().decode("utf-16-le", "replace")
    out, k = [], 0
    for ln in lens:
        out.append(chars[k:k + ln])
        k += ln
    return out


L = matio.load_from_mat(os.path.join(FILES, "UMYVZJ", "[LUT_HST]_FIRI_CD_LQGdata.mat"), raw_data=True)["LQG"]
Ld = L.properties["Data_"].properties
Ts = float(Ld["Ts"][0, 0])
zl = np.linalg.eigvals(Ld["a"])
fl = np.unique(np.round(np.abs(np.log(zl.astype(complex)).imag) / Ts / 2 / np.pi))
res["lqg_controller"] = {"class": L.classname, "Ts_s": Ts, "n_states": int(Ld["a"].shape[0]),
                         "inputs": _mstring(L.properties["InputName_"]),
                         "outputs": _mstring(L.properties["OutputName_"]),
                         "max_abs_discrete_pole": float(np.abs(zl).max()),
                         "pole_frequencies_Hz": [float(x) for x in fl]}

with open(os.path.join(OUT, "rotor_model_summary.json"), "w") as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1))

# ---------------------------------------------------------------- figure: model
fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.3))
ax = axs[0]
camp_l = camp[camp.f_Hz < 700]
groups = [(camp_l.zeta >= 0.3, NEUTRAL, "ζ ≥ 0.3"), ((camp_l.zeta >= 0.05) & (camp_l.zeta < 0.3), CAT[0], "0.05 ≤ ζ < 0.3"),
          (camp_l.zeta < 0.05, CAT[1], "ζ < 0.05")]
for m_, col, lab in groups:
    ax.scatter(camp_l.rpm[m_] / 1000, camp_l.f_Hz[m_], color=col, s=4, label=lab)
r = np.linspace(0, 40000, 10)
ax.plot(r / 1000, r / 60, color=TEXT2, lw=1.2, ls="--", label="1× line")
ax.set_ylim(0, 700)
ax.set_xlabel("Rotor speed (1000 rpm)")
ax.set_ylabel("Closed-loop natural frequency (Hz)")
ax.set_title("Campbell diagram, published PID", loc="left")
ax.legend(loc="upper left", markerscale=3, fontsize=8)
ax = axs[1]
for j, (side, col) in enumerate([("DE", CAT[0]), ("NDE", CAT[1])]):
    ax.semilogx(fr, effd[f"k_eff_{side}_N_per_m"] / 1e3, color=col, label=f"k_eff, {side}")
    ax.semilogx(fr, effd[f"c_eff_{side}_Ns_per_m"] * 2 * np.pi * fr / 1e3, color=col, lw=1.2, ls="--",
                label=f"ω·c_eff, {side}")
ax.axhline(0, color=NEUTRAL, lw=1)
ax.set_ylim(-1500, 2500)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Bearing stiffness (kN/m)")
ax.set_title("AMB stiffness and damping per bearing", loc="left")
ax.legend(fontsize=8, loc="upper left")
ax = axs[2]
ax.semilogx(fs_, 20 * np.log10(Smax), color=CAT[0], label="max singular value")
for j, lab in enumerate(["DE x", "DE y", "NDE x", "NDE y"][::2]):
    ax.semilogx(fs_, 20 * np.log10(Sdiag[:, 2 * j]), color=CAT[1 + j], lw=1.2, label=f"S, {lab}")
for lim, lab in [(9.5, "A/B"), (12.0, "B/C"), (14.0, "C/D")]:
    ax.axhline(lim, color=NEUTRAL, lw=1, ls=":")
    ax.text(9500, lim + 0.25, f"ISO 14839-3 {lab}", color=TEXT2, fontsize=7, ha="right")
ax.set_ylim(-6, 16)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("Output sensitivity (dB)")
ax.set_title("Stability margin at standstill", loc="left")
ax.set_xlim(0.8, 1e4)
ax.legend(fontsize=8, loc="lower right")
fig.text(0.01, 0.01, "FIRI SEREP model (doi:10.7910/DVN/YBDYCV) closed with the PID of DF_PIDcontrol.mlx, "
         "no integral term, actuator wb/(s+wb). Our reconstruction, not a result in the collection.",
         color=TEXT2, fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(os.path.join(OUT, "fig_rotor_model.png"))
plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
for i, (k, d) in enumerate(ax_id.items()):
    axs[0].semilogy(d.f_Hz, d.mag, color=CAT[i], marker="o", ms=3, label=f"{k} axial AMB")
    axs[1].plot(d.f_Hz, np.degrees(np.unwrap(d.phase_rad)), color=CAT[i], marker="o", ms=3, label=f"{k} axial AMB")
axs[0].set_ylabel("Magnitude (units not stated)")
axs[1].set_ylabel("Phase (deg, unwrapped)")
for ax in axs:
    ax.set_xlabel("Frequency (Hz)")
    ax.legend()
axs[0].set_title("Axial-AMB identification data (CC0)", loc="left")
axs[1].set_title("Phase", loc="left")
fig.text(0.01, 0.01, "doi:10.7910/DVN/OJ2WDL (FIRI) and doi:10.7910/DVN/EFBYV1 (3AMB). The only two "
         "identification tables published; the radial ones described in DF_ID_metadata.mlx are not.",
         color=TEXT2, fontsize=8)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(os.path.join(OUT, "fig_axial_id.png"))
plt.close(fig)
