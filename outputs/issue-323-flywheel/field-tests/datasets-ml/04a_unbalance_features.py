"""Stream the Fraunhofer EAS unbalance data set (Mey et al. 2020) out of its zip
and cut it into 1-s windows (4096 samples), as in the paper: the first 50,000
samples of each file are dropped, the rest is split into non-overlapping
4096-sample windows.

Per window it stores
  * mean / std of Measured_RPM and V_in,
  * for each of the 3 vibration channels: std, kurtosis, and the amplitude of
    the 1x, 2x, 3x rotation orders (Hann window, 4x zero padding, peak within
    +-1 Hz of k*f_rot, corrected for the Hann coherent gain),
  * the Hann-windowed rfft magnitude (1 Hz bins, 0..2048 Hz) of all 3 channels,
  * the raw Vibration_1 window (for an optional 1-D CNN).

Usage (reads untrusted data, so run isolated):
  python -I 04a_unbalance_features.py <zip> <out_dir> [IDs ...]
"""
import sys
import os
import zipfile
import numpy as np
import pandas as pd

FS = 4096
WIN = 4096
SKIP = 50_000
NPAD = 4 * WIN
CHUNK_WINDOWS = 128


def process_block(block):
    """block: (n_win, WIN, 5) float32 -> dict of per-window features."""
    vin = block[:, :, 0]
    rpm = block[:, :, 1]
    vib = block[:, :, 2:5]  # (n, WIN, 3)
    out = {
        "vin_mean": vin.mean(1),
        "rpm_mean": rpm.mean(1),
        "rpm_std": rpm.std(1),
    }
    x = vib - vib.mean(1, keepdims=True)
    out["std"] = x.std(1)  # (n, 3)
    m2 = (x ** 2).mean(1)
    m4 = (x ** 4).mean(1)
    out["kurt"] = m4 / np.maximum(m2 ** 2, 1e-30) - 3.0
    w = np.hanning(WIN).astype(np.float32)
    cg = w.sum()  # coherent gain * N
    xw = x * w[None, :, None]
    spec = np.abs(np.fft.rfft(xw, n=WIN, axis=1)) * 2.0 / cg  # amplitude spectrum, 1 Hz bins
    out["spec"] = spec.transpose(0, 2, 1).astype(np.float32)  # (n, 3, 2049)
    specp = np.abs(np.fft.rfft(xw, n=NPAD, axis=1)) * 2.0 / cg  # 0.25 Hz bins
    freqs = np.fft.rfftfreq(NPAD, 1.0 / FS)
    frot = out["rpm_mean"] / 60.0
    orders = np.zeros((block.shape[0], 3, 3), np.float32)  # (n, channel, order)
    for i in range(block.shape[0]):
        for k in (1, 2, 3):
            sel = np.abs(freqs - k * frot[i]) <= 1.0
            orders[i, :, k - 1] = specp[i, sel, :].max(0)
    out["orders"] = orders
    out["raw1"] = vib[:, :, 0].astype(np.float32)
    return out


def run(zpath, outdir, fid):
    os.makedirs(outdir, exist_ok=True)
    acc = {}
    buf = np.empty((0, 5), np.float32)
    skipped = 0
    with zipfile.ZipFile(zpath) as z, z.open(f"{fid}.csv") as fh:
        reader = pd.read_csv(fh, dtype=np.float32, chunksize=CHUNK_WINDOWS * WIN)
        for chunk in reader:
            arr = chunk.to_numpy(np.float32)
            if skipped < SKIP:
                take = min(SKIP - skipped, len(arr))
                arr = arr[take:]
                skipped += take
            buf = np.concatenate([buf, arr]) if len(buf) else arr
            nwin = len(buf) // WIN
            if nwin == 0:
                continue
            block = buf[: nwin * WIN].reshape(nwin, WIN, 5)
            buf = buf[nwin * WIN:]
            feats = process_block(block)
            for k, v in feats.items():
                acc.setdefault(k, []).append(v)
    res = {k: np.concatenate(v) for k, v in acc.items()}
    np.save(os.path.join(outdir, f"{fid}_spec.npy"), res.pop("spec"))
    np.save(os.path.join(outdir, f"{fid}_raw1.npy"), res.pop("raw1"))
    np.savez(os.path.join(outdir, f"{fid}_feat.npz"), **res)
    print(fid, "windows:", len(res["rpm_mean"]), "dropped tail samples:", len(buf), flush=True)


if __name__ == "__main__":
    zpath, outdir = sys.argv[1], sys.argv[2]
    ids = sys.argv[3:] or [f"{u}{s}" for s in "DE" for u in range(5)]
    for fid in ids:
        run(zpath, outdir, fid)
