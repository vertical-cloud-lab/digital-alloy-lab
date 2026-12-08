"""Fraunhofer EAS unbalance data (Mey et al. 2020): physics check + classifiers.

Reads the per-window features written by 04a_unbalance_features.py.
  1. 1x (rotation-order) amplitude vs speed per unbalance level; linearity in
     U = m*r at fixed speed; speed exponent; collapse of A/(U*omega^2).
  2. Train on the development files (D), test on the evaluation files (E):
     RandomForest on order features, on FFT bins, on the paper's 'minimal'
     features, and a small fully connected net on the 2048 FFT coefficients
     (the paper's best approach). Binary (unbalance yes/no, as in the paper)
     and 5-class (level 0-4).
  3. ISO 21940-11 framing (G = e*omega, e = U/M); the rotor mass is not given.

Usage: python -I 04b_unbalance_analysis.py <feature_dir> <out_dir>
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier  # noqa: E402
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix  # noqa: E402

FEAT, OUT = sys.argv[1], sys.argv[2]
U = {0: 0.0, 1: 45.9, 2: 60.7, 3: 75.5, 4: 152.1}  # g*mm, Table I of Mey et al. 2020
t0 = time.time()


def load(s):
    feats, specs, y = [], [], []
    for lvl in range(5):
        f = np.load(os.path.join(FEAT, f"{lvl}{s}_feat.npz"))
        d = {k: f[k] for k in f.files}
        d["level"] = np.full(len(d["rpm_mean"]), lvl)
        feats.append(d)
        specs.append(np.load(os.path.join(FEAT, f"{lvl}{s}_spec.npy"), mmap_mode="r")[:, 0, 1:2049])
    cat = {k: np.concatenate([d[k] for d in feats]) for k in feats[0]}
    return cat, np.concatenate(specs).astype(np.float32)


D, specD = load("D")
E, specE = load("E")
print("loaded", specD.shape, specE.shape, f"{time.time() - t0:.0f}s", flush=True)

# ---------------------------------------------------------------- 1. physics
bins = np.arange(600, 2401, 50)
rows = []
for sname, S in (("D", D), ("E", E)):
    steady = S["rpm_std"] < np.percentile(S["rpm_std"], 90)
    for ch in range(3):
        for lvl in range(5):
            m = (S["level"] == lvl) & steady
            idx = np.digitize(S["rpm_mean"][m], bins)
            a = S["orders"][m, ch, 0]
            for b in np.unique(idx):
                sel = idx == b
                if sel.sum() >= 10 and 0 < b < len(bins):
                    rows.append({"set": sname, "sensor": ch + 1, "unbalance_level": lvl, "U_gmm": U[lvl],
                                 "speed_rpm": float(bins[b - 1] + 25), "amp_1x": float(np.median(a[sel])),
                                 "amp_2x": float(np.median(S["orders"][m, ch, 1][sel])),
                                 "n_windows": int(sel.sum())})
amp = pd.DataFrame(rows)
amp.to_csv(os.path.join(OUT, "unbalance_1x_amplitude_all.csv"), index=False, float_format="%.5g")
amp[(amp.set == "D") & (amp.sensor == 1)][["unbalance_level", "speed_rpm", "amp_1x"]].to_csv(
    os.path.join(OUT, "unbalance_1x_amplitude.csv"), index=False, float_format="%.5g")

phys = {}
for ch in (1, 2, 3):
    a = amp[(amp.set == "D") & (amp.sensor == ch)].pivot(index="speed_rpm", columns="unbalance_level", values="amp_1x").dropna()
    Uv = np.array([U[k] for k in a.columns])
    r2, slope, icpt = [], [], []
    for sp, row in a.iterrows():
        p = np.polyfit(Uv, row.values, 1)
        pred = np.polyval(p, Uv)
        r2.append(1 - ((row.values - pred) ** 2).sum() / ((row.values - row.values.mean()) ** 2).sum())
        slope.append(p[0])
        icpt.append(p[1])
    om = 2 * np.pi * a.index.values / 60
    # speed exponent n in A ~ omega^n, per level, full range and two sub-ranges
    expo = {}
    for lvl in a.columns:
        e = {}
        for nm, (lo, hi) in {"630-2330": (600, 2400), "630-1000": (600, 1000), "1700-2330": (1700, 2400)}.items():
            mm = (a.index.values >= lo) & (a.index.values <= hi)
            e[nm] = round(float(np.polyfit(np.log(om[mm]), np.log(a[lvl].values[mm]), 1)[0]), 2)
        expo[int(lvl)] = e
    # collapse of the force-normalised response: CV across levels 1-4 of A/(U w^2), and of (A - A0)/(U w^2)
    norm = a[[1, 2, 3, 4]].values / (np.array([U[k] for k in (1, 2, 3, 4)])[None, :] * om[:, None] ** 2)
    exc = (a[[1, 2, 3, 4]].values - a[[0]].values) / (np.array([U[k] for k in (1, 2, 3, 4)])[None, :] * om[:, None] ** 2)
    cv = norm.std(1) / norm.mean(1)
    cv_exc = exc.std(1) / np.abs(exc.mean(1))
    ratio43 = (a[4] / a[3]).values
    phys[f"sensor{ch}"] = {
        "linear_in_U_R2_median": float(np.median(r2)), "linear_in_U_R2_p10": float(np.percentile(r2, 10)),
        "frac_speed_bins_R2_gt_0.9": float(np.mean(np.array(r2) > 0.9)),
        "A4_over_A3_median": float(np.median(ratio43)), "A4_over_A3_p10_p90": [float(np.percentile(ratio43, 10)), float(np.percentile(ratio43, 90))],
        "U4_over_U3": round(U[4] / U[3], 3),
        "speed_exponent": expo,
        "CV_across_levels_of_A_over_Uw2_median": float(np.median(cv)),
        "CV_across_levels_of_excess_over_Uw2_median": float(np.median(cv_exc)),
        "speed_bins": int(len(a)),
    }
print(json.dumps(phys, indent=1), flush=True)

# ---------------------------------------------------------------- 2. classifiers
def order_feats(S):
    o = S["orders"].reshape(len(S["rpm_mean"]), -1)
    return np.column_stack([S["rpm_mean"], o, S["std"], S["kurt"]])


def minimal(S, n):
    if n == 3:
        return np.column_stack([S["rpm_mean"], S["std"][:, 0], S["kurt"][:, 0]])
    return np.column_stack([S["rpm_mean"], S["std"], S["kurt"]])


def fft_feats(S, spec):
    return np.column_stack([S["rpm_mean"], np.log10(spec[:, :400] + 1e-9)])


yD5, yE5 = D["level"], E["level"]
yD2, yE2 = (yD5 > 0).astype(int), (yE5 > 0).astype(int)
sets = {
    "RF minimal-3 (paper's baseline: rpm, std, kurtosis of sensor 1)": (minimal(D, 3), minimal(E, 3)),
    "RF minimal-7 (paper's baseline, 3 sensors)": (minimal(D, 7), minimal(E, 7)),
    "RF order features (rpm + 1x/2x/3x amplitudes, std, kurtosis; 3 sensors)": (order_feats(D), order_feats(E)),
    "RF FFT 1-400 Hz, sensor 1 (+rpm)": (fft_feats(D, specD), fft_feats(E, specE)),
}
res, preds = {}, {}
for name, (XD, XE) in sets.items():
    for task, (yd, ye) in {"binary": (yD2, yE2), "5class": (yD5, yE5)}.items():
        clf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, n_jobs=2, random_state=0,
                                     max_features="sqrt")
        clf.fit(XD, yd)
        p = clf.predict(XE)
        res[f"{name} | {task}"] = {"acc": float(accuracy_score(ye, p)), "bal_acc": float(balanced_accuracy_score(ye, p)),
                                   "recall_per_level": [float((p[yE5 == k] == ye[yE5 == k]).mean()) for k in range(5)]}
        preds[(name, task)] = p
        print(name, task, {k: round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v]
                           for k, v in res[f"{name} | {task}"].items()}, f"{time.time() - t0:.0f}s", flush=True)

# small fully connected net on the 2048 FFT coefficients (paper's approach 2)
import torch  # noqa: E402
torch.set_num_threads(2)
torch.manual_seed(0)
rng = np.random.default_rng(0)
med = np.median(specD, 0)
iqr = np.percentile(specD, 95, 0) - np.percentile(specD, 5, 0)
iqr[iqr == 0] = 1.0
XtD = torch.tensor((specD - med) / iqr, dtype=torch.float32)
XtE = torch.tensor((specE - med) / iqr, dtype=torch.float32)


def train_fcn(y, n_out, hidden=(128, 64), epochs=40, seed=0):
    torch.manual_seed(seed)
    layers, d = [], XtD.shape[1]
    for h in hidden:
        layers += [torch.nn.Linear(d, h), torch.nn.LeakyReLU(), torch.nn.Dropout(0.2)]
        d = h
    layers += [torch.nn.Linear(d, n_out)]
    net = torch.nn.Sequential(*layers)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3, weight_decay=1e-4)
    perm = rng.permutation(len(y))
    nval = len(y) // 10  # 90/10 split of the development data, as in the paper
    va, tr = perm[:nval], perm[nval:]
    yt = torch.tensor(y, dtype=torch.long)
    best, best_state = 1e9, None
    lossf = torch.nn.CrossEntropyLoss()
    for ep in range(epochs):
        net.train()
        for b in np.array_split(rng.permutation(tr), max(1, len(tr) // 256)):
            opt.zero_grad()
            loss = lossf(net(XtD[b]), yt[b])
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            vl = float(lossf(net(XtD[va]), yt[va]))
        if vl < best:
            best, best_state = vl, {k: v.clone() for k, v in net.state_dict().items()}
    net.load_state_dict(best_state)
    net.eval()
    with torch.no_grad():
        return net(XtE).argmax(1).numpy()


for task, (yd, ye, nout) in {"binary": (yD2, yE2, 2), "5class": (yD5, yE5, 5)}.items():
    accs, ps = [], []
    for seed in range(3):
        p = train_fcn(yd, nout, seed=seed)
        accs.append(accuracy_score(ye, p))
        ps.append(p)
    p = ps[int(np.argsort(accs)[1])]  # median-accuracy seed for the per-class numbers
    name = "FCN on 2048 FFT coefficients, sensor 1 (2 hidden layers; paper's approach 2)"
    res[f"{name} | {task}"] = {"acc": float(np.mean(accs)), "acc_seeds": [float(a) for a in accs],
                               "bal_acc": float(balanced_accuracy_score(ye, p)),
                               "recall_per_level": [float((p[yE5 == k] == ye[yE5 == k]).mean()) for k in range(5)]}
    preds[(name, task)] = p
    print(name, task, res[f"{name} | {task}"], f"{time.time() - t0:.0f}s", flush=True)

# accuracy vs speed for the best binary and best 5-class models
best_bin = max((k for k in res if k.endswith("binary")), key=lambda k: res[k]["acc"])
best_5 = max((k for k in res if k.endswith("5class")), key=lambda k: res[k]["acc"])
sb = np.arange(1000, 2001, 100)
idx = np.digitize(E["rpm_mean"], sb)
acc_speed = []
for b in range(1, len(sb)):
    m = idx == b
    if m.sum() > 20:
        acc_speed.append({"speed_rpm": float(sb[b - 1] + 50), "n": int(m.sum()),
                          "acc_binary_best": float((preds[tuple(best_bin.split(" | "))][m] == yE2[m]).mean()),
                          "acc_5class_best": float((preds[tuple(best_5.split(" | "))][m] == yE5[m]).mean())})
pd.DataFrame(acc_speed).to_csv(os.path.join(OUT, "unbalance_accuracy_vs_speed.csv"), index=False, float_format="%.4f")
cm = confusion_matrix(yE5, preds[tuple(best_5.split(" | "))], labels=range(5))

# ---------------------------------------------------------------- 3. ISO 21940-11 framing
iso = {"note": "G = e*omega with e = U/M (mm/s). Mey et al. give U = m*r and speeds but not the rotating mass M, so G cannot be computed; "
               "listed: U*omega (kg*mm/s) = G*M, and the mass M at which each U would just meet G6.3 / G2.5 / G1.",
       "rows": []}
for lvl in (1, 2, 3, 4):
    for rpm in (1060, 1600, 2330):
        w = 2 * np.pi * rpm / 60
        uw = U[lvl] * w / 1000.0  # g*mm*rad/s -> kg*mm/s
        iso["rows"].append({"level": lvl, "U_gmm": U[lvl], "rpm": rpm, "U_omega_kg_mm_s": round(uw, 2),
                            "M_kg_for_G6.3": round(uw / 6.3, 2), "M_kg_for_G2.5": round(uw / 2.5, 2),
                            "M_kg_for_G1": round(uw / 1.0, 2)})

out = {"windows": {"D": int(len(yD5)), "E": int(len(yE5))}, "physics": phys, "classifiers": res,
       "best_binary": best_bin, "best_5class": best_5, "confusion_5class_best": cm.tolist(),
       "accuracy_vs_speed": acc_speed, "iso21940": iso,
       "paper_reported_binary_eval_acc": {"CNN raw, 2 conv blocks": 0.940, "CNN raw, 4 conv blocks": 0.936,
                                          "FCN on FFT, 0 hidden": 0.916, "FCN on FFT, 2 hidden": 0.986,
                                          "RF tsfresh 748 features": 0.932}}
with open(os.path.join(OUT, "unbalance_results.json"), "w") as f:
    json.dump(out, f, indent=1)

# Figures are drawn from the files above by 04c_unbalance_figures.py.
print("best:", best_bin, res[best_bin]["acc"], "|", best_5, res[best_5]["acc"])
print("done", f"{time.time() - t0:.0f}s")
