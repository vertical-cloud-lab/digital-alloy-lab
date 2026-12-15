"""Can a hammer test or ring-down resolve a steel's loss factor? Field test of pyEMA (LSCF modal
identification), a Hilbert-envelope ring-down fit and classic half-power peak picking on synthetic
impulse responses with known damping.

Three free-free modes (600, 1250, 2100 Hz) of a rotor component; loss factor eta = 2*zeta:
  steel   eta = 3e-4  (zeta = 1.5e-4; ring-down time constant 1/(zeta*w) = 0.85 s at 1250 Hz)
  Mn-Cu   eta = 3e-2  (zeta = 1.5e-2)
Sampled at 25.6 kHz with white noise at 1e-4 of the peak; record lengths 0.25, 1, 4 and 16 s.
Writes ema_results.json and ema_results.csv next to this script.
"""
import json
import pathlib

import numpy as np
import pandas as pd
import pyEMA
from scipy.signal import butter, hilbert, sosfiltfilt

HERE = pathlib.Path(__file__).resolve().parent
FS = 25600.0
F0 = np.array([600.0, 1250.0, 2100.0])
AMP = np.array([1.0, 0.7, 0.5])
rng = np.random.default_rng(0)


def impulse_response(zeta, T):
    t = np.arange(int(T * FS)) / FS
    w = 2 * np.pi * F0
    wd = w * np.sqrt(1 - zeta**2)
    h = sum(a * np.exp(-zeta * wi * t) * np.sin(wdi * t) for a, wi, wdi in zip(AMP, w, wd))
    return t, h + 1e-4 * np.abs(h).max() * rng.standard_normal(t.size)


def ringdown_zeta(t, h, f0):
    """Band-pass around the mode, Hilbert envelope, straight-line fit of log envelope over the
    span where it stays 20 dB above the noise floor."""
    sos = butter(4, [0.9 * f0, 1.1 * f0], btype="bandpass", fs=FS, output="sos")
    x = sosfiltfilt(sos, h)
    env = np.abs(hilbert(x))
    n = len(t)
    i0, i1 = int(5 / f0 * FS), int(0.95 * n)          # skip filter transients at both ends
    floor = np.median(env[int(0.97 * n):])
    m = np.arange(i0, i1)
    if env[i0] / floor > 20:                           # signal decays into the noise: fit only above it
        m = m[env[m] > 10 * floor]
    if len(m) < 50:
        return np.nan
    slope = np.polyfit(t[m], np.log(env[m]), 1)[0]
    return -slope / (2 * np.pi * f0)


def halfpower_zeta(t, h, f0):
    """Classic peak-picking: half-power (-3 dB) bandwidth of |H| on the discrete spectrum, with
    linear interpolation between bins. Resolution-limited when 1/T exceeds the bandwidth."""
    H = np.abs(np.fft.rfft(h))
    f = np.fft.rfftfreq(t.size, 1 / FS)
    band = np.where((f > 0.9 * f0) & (f < 1.1 * f0))[0]
    k = band[np.argmax(H[band])]
    half = H[k] / np.sqrt(2)
    i = k
    while i > band[0] and H[i] > half:
        i -= 1
    j = k
    while j < band[-1] and H[j] > half:
        j += 1
    f1 = f[i] + (half - H[i]) * (f[i + 1] - f[i]) / (H[i + 1] - H[i])
    f2 = f[j - 1] + (half - H[j - 1]) * (f[j] - f[j - 1]) / (H[j] - H[j - 1])
    return (f2 - f1) / (2 * f[k])


def lscf_zeta(t, h):
    H = np.fft.rfft(h) / FS                           # FRF of a unit impulse (receptance-like)
    f = np.fft.rfftfreq(t.size, 1 / FS)
    acc = -(2 * np.pi * f) ** 2 * H                   # accelerance, pyEMA's default form
    m = pyEMA.Model(frf=acc[None, :], freq=f, lower=400, upper=2500, pol_order_high=40)
    m.get_poles(show_progress=False)
    m.select_closest_poles(list(F0))
    return np.array(m.nat_freq), np.array(m.nat_xi)


rows = []
for label, zeta in [("steel (eta 3e-4)", 1.5e-4), ("Mn-Cu (eta 3e-2)", 1.5e-2)]:
    for T in [0.25, 1.0, 4.0, 16.0]:
        t, h = impulse_response(zeta, T)
        try:
            fn, xi = lscf_zeta(t, h)
        except Exception as e:                        # report, don't hide
            fn, xi = [np.nan] * 3, [np.nan] * 3
            print("pyEMA failed:", label, T, repr(e)[:200])
        for k, f0 in enumerate(F0):
            zr = ringdown_zeta(t, h, f0)
            zh = halfpower_zeta(t, h, f0)
            rows.append({"case": label, "record_s": T, "mode_Hz": f0, "zeta_true": zeta,
                         "freq_hz_resolution": 1 / T, "half_power_bw_Hz": 2 * zeta * f0,
                         "lscf_f_Hz": float(fn[k]), "lscf_zeta": float(xi[k]),
                         "lscf_zeta_err_pct": 100 * (float(xi[k]) / zeta - 1),
                         "ringdown_zeta": float(zr), "ringdown_zeta_err_pct": 100 * (zr / zeta - 1),
                         "halfpower_zeta": float(zh), "halfpower_zeta_err_pct": 100 * (zh / zeta - 1)})
df = pd.DataFrame(rows)
df.to_csv(HERE / "ema_results.csv", index=False)
(HERE / "ema_results.json").write_text(json.dumps({"pyEMA_version": getattr(pyEMA, "__version__", "?"), "fs_Hz": FS,
                                                   "modes_Hz": F0.tolist(), "rows": rows}, indent=2) + "\n")
with pd.option_context("display.width", 200, "display.max_columns", 20):
    print(df[["case", "record_s", "mode_Hz", "half_power_bw_Hz", "freq_hz_resolution", "lscf_zeta_err_pct", "ringdown_zeta_err_pct", "halfpower_zeta_err_pct"]].round(2).to_string())
