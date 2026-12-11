"""How even the line is against the surge spacing (issue #347, extension E6): measured on the twin's lines and modeled.

The tube's flow pulses at the surge frequency f_s = starts x rpm / 60. Laid at v, a flow q(t) = q_mean [1 + a cos(2 pi
f_s t)] gives a line m(y) = (q_mean / v) [1 + a cos(2 pi y / lam)] with lam = v / f_s. Two things blur it before the
layer sees it:
  * where each parcel lands scatters about v (t_end - t_exit) with a standard deviation sigma (the landing scatter in
    line_figures.py); a Gaussian blur of sigma multiplies the amplitude at lam by exp(-2 pi^2 sigma^2 / lam^2);
  * the cord's heap mixes sideways as a diffusion with D_y (mm^2 per mm of travel, heap_push.py), which multiplies it
    by exp(-4 pi^2 D_y s / lam^2) after s mm of travel.
So the CV at the surge spacing is a / sqrt(2) x both factors. This script measures a at the exit (outflow.txt), sigma
(the landing scatter), and the line's own amplitude at lam (the line profile), checks the first two against the third,
and draws the design curve: the CV the cord sees against lam for the measured a, sigma and D_y.

    /tmp/venv/bin/python cv_lambda.py L1_rig_line L2_micro_line L3_micro_primed [--heap H0_sine H3_primed]
Writes out/dem/cv_lambda.json and out/dem_cv_lambda.png.
"""
import argparse
import json
import math
import os

import numpy as np

import doser_dem as dd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "out", "dem"))
FIG = os.path.normpath(os.path.join(HERE, "..", "out"))


def fit_harmonic(t, y, f):
    """Least-squares amplitude of cos and sin at frequency f (and the mean); returns (mean, amplitude / mean)."""
    A = np.stack([np.ones_like(t), np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)], 1)
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return float(c[0]), float(math.hypot(c[1], c[2]) / c[0])


def one(n):
    wd = os.path.join(dd.WORK, n)
    meta = json.load(open(os.path.join(wd, "case.json")))
    cfg = meta["cfg"]
    starts = cfg["geometry"].get("starts", 1)
    rpm, v = cfg["rpm"], cfg["v_mm_s"]
    f_s = starts * rpm / 60.0
    lam = v / f_s
    L = json.load(open(os.path.join(OUT, f"{n}_line.json")))
    y0, y1 = L["steady_mm"]
    t_main0 = meta.get("t_main0", cfg["settle_s"])
    t_end = t_main0 + meta["run_s"] + cfg["after_s"]
    # the exit's flow over the same steady stretch (deck y -> exit time t = t_end - y / v)
    O = dd.load_outflow(wd)
    t, mkg = O[:, 0], O[:, 1]
    q = np.diff(mkg) / np.diff(t) * 1e6               # mg/s
    tc = 0.5 * (t[1:] + t[:-1])
    ta, tb = t_end - y1 / v, t_end - y0 / v
    sel = (tc >= ta) & (tc <= tb)
    q_mean, a_exit = fit_harmonic(tc[sel], q[sel], f_s)
    _, a_exit2 = fit_harmonic(tc[sel], q[sel], 2 * f_s)
    # the line's amplitude at lam over the steady stretch, from the parcels themselves (1 mm bins)
    z = np.load(os.path.join(wd, "line_profile.npz"))
    m = dd.RHO * 4 / 3 * np.pi * (z["r"] * 1e-3) ** 3 * 1e6
    e = np.arange(y0, y1 + 1e-9, 1.0)
    h, _ = np.histogram(z["yw"], bins=e, weights=m)
    yc = 0.5 * (e[1:] + e[:-1])
    m_mean, a_line = fit_harmonic(yc, h, 1.0 / lam)
    a_line2 = fit_harmonic(yc, h, 2.0 / lam)[1] if lam / 2 >= 2.5 else None     # 1 mm bins: no finer than ~2.5 mm
    # the CV of the exit's flow in windows of bw / v against the line's at bw mm (both before counting noise is taken
    # out of the line; the exit's 5 ms windows hold ~10-20 parcels, so its CV at 1 mm is mostly that noise too)
    win = {}
    for bw in (1, 2, 5, 10):
        nb = int((tb - ta) * v // bw)
        if nb < 3:
            continue
        te = ta + bw / v * np.arange(nb + 1)
        mq = np.interp(te, t, mkg) * 1e6
        dm = np.diff(mq)
        lc = L.get(f"cv_{bw}mm", {})
        win[f"{bw}mm"] = dict(exit_cv=float(dm.std() / dm.mean()), line_cv=lc.get("observed"),
                              line_cv_corrected=lc.get("corrected"), poisson=lc.get("poisson"))
    # the counting noise's floor for a one-frequency fit over these bins (CG parcels, not the real powder)
    n_bin = m_mean / L["parcel_mg"]
    a_noise = math.sqrt(2.0 / len(h)) / math.sqrt(max(n_bin, 1e-9))
    sig = L.get("landing", {}).get("offset_sd_mm")
    pred = a_exit * math.exp(-2 * math.pi ** 2 * sig ** 2 / lam ** 2) if sig else None
    # the blur the line itself shows: the sigma that takes a_exit down to a_line (a lower bound when a_line is at the
    # counting-noise floor)
    if a_line < a_exit:
        a_eff = max(a_line, a_noise)
        sig_eff = lam / (math.pi * math.sqrt(2)) * math.sqrt(math.log(a_exit / a_eff))
    else:
        sig_eff = 0.0
    return dict(case=n, rpm=rpm, v_mm_s=v, starts=starts, deck_dir=cfg.get("deck_dir", "y"), f_surge_hz=f_s,
                lam_mm=lam, q_mean_mg_s=q_mean, mg_per_rev=q_mean * 60 / rpm, a_exit=a_exit, a_exit_2nd=a_exit2,
                landing_sd_mm=sig, sigma_eff_mm=sig_eff, sigma_eff_is_bound=bool(a_line <= a_noise),
                a_line=a_line, a_line_2nd=a_line2, a_line_pred=pred, a_noise_floor=a_noise,
                cv_at_lam_line=a_line / math.sqrt(2), steady_mm=[y0, y1], n_bins=len(h), windows=win)


def heap_decay(name):
    """D_y and the decay of the synthetic line's sine through the push (H0_sine), from heap_push.py's post json."""
    p = os.path.join(OUT, f"{name}.json")
    if not os.path.exists(p):
        return None
    H = json.load(open(p))
    out = dict(name=name, D_y=H.get("D_y_mm2_per_mm"), D_y_whole=H.get("D_y_whole_stroke"))
    syn = H["meta"].get("synthetic")
    e = np.array(H["edges"])
    yc = 0.5 * (e[1:] + e[:-1])
    lam = float(syn[2]) if syn else None
    if not syn and H["meta"].get("line"):
        # a line the twin laid: follow its surges (one per start), if they are long enough to stand out of the noise
        lp = os.path.join(OUT, f"{H['meta']['line']}_line.json")
        if os.path.exists(lp):
            lw = json.load(open(lp))["pulse_wavelength_mm"]["per_start"]
            lam = float(lw) if lw >= 8.0 else None
    if lam:
        rows = []
        for r in H["rows"]:
            prof = np.array(r["profile"])
            mid = np.abs(yc) < 20.0
            mm, a = fit_harmonic(yc[mid], prof[mid], 1.0 / lam)
            rows.append(dict(travel_mm=r["travel_mm"], amp=a))
        out["sine"] = dict(lam_mm=lam, rows=rows)
        # the heap levels a lump by slumping, much faster than its parcels diffuse: fit the sine's decay while it is
        # clear of the floor it settles to (the median amplitude over the stroke's second half)
        tr = np.array([x["travel_mm"] for x in rows])
        am = np.array([x["amp"] for x in rows])
        floor = float(np.median(am[tr > 0.5 * tr.max()]))
        # from the start until it first comes within 1.5x of the floor (or, if that leaves under 3 points, reaches it)
        n_fit = len(am)
        for lim in (1.5 * floor, floor):
            below = np.where(am < lim)[0]
            n_fit = int(below[0]) if len(below) else len(am)
            if n_fit >= 3:
                break
        fit = (np.arange(len(am)) < n_fit) & (tr > 0)
        if fit.sum() >= 3:
            sl = np.polyfit(tr[fit], np.log(am[fit]), 1)[0]
            out["D_level"] = float(-sl / (2 * np.pi / lam) ** 2)
            out["D_level_fit_mm"] = [float(tr[fit].min()), float(tr[fit].max())]
        out["amp_floor"] = floor
    out["D_y_local"] = H.get("D_y_local_mm2_per_mm")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--heap", nargs="*", default=[])
    a = ap.parse_args()
    rows = [one(n) for n in a.cases]
    heaps = [h for h in (heap_decay(n) for n in a.heap) if h]
    # the line's lumps even out by the heap's leveling (the sine's decay), not by the parcels' own sideways diffusion
    Dy = [h["D_level"] for h in heaps if h.get("D_level")]
    D_y = float(np.median(Dy)) if Dy else None
    res = dict(cases=rows, heaps=heaps, D_level_used=D_y)
    # design curve: the CV at the surge spacing the cord sees at the start and after 60 / 120 mm of travel, for the
    # line tube's measured exit modulation and landing scatter
    # the line tube as it lays on the bridge (deck along the tilt) if that run is there, else any line-tube run
    lt = [r for r in rows if r["starts"] == 2 and r["deck_dir"] == "x"] or [r for r in rows if r["starts"] == 2]
    if lt:
        a_ex = float(np.mean([r["a_exit"] for r in lt]))
        sig = float(np.mean([r["landing_sd_mm"] or r["sigma_eff_mm"] for r in lt]))
        lams = np.linspace(1.0, 30.0, 300)
        curve = {}
        for s in (0.0, 60.0, 120.0):
            k = (2 * np.pi / lams) ** 2
            g = np.exp(-0.5 * k * sig ** 2) * (np.exp(-k * D_y * s) if D_y else 1.0)
            curve[f"s{s:g}"] = (a_ex / math.sqrt(2) * g).tolist()
        res["design"] = dict(a_exit=a_ex, landing_sd_mm=sig, lam_mm=lams.tolist(), **curve)
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "cv_lambda.json"), "w"), indent=1)
    for r in rows:
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}))
    for h in heaps:
        print(json.dumps(h)[:600])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.0))
    COL = ["#4C78A8", "#F58518", "#54A24B", "#B279A2", "#E45756"]
    b = ax[0]
    for k, r in enumerate(rows):
        b.scatter([r["lam_mm"]], [100 * r["a_exit"] / math.sqrt(2)], marker="o", facecolors="none",
                  edgecolors=COL[k % 5], s=50, label=f"{r['case']}: at the exit")
        b.scatter([r["lam_mm"]], [100 * r["cv_at_lam_line"]], marker="s", color=COL[k % 5], s=40, label="  in the line")
        if r["a_line_pred"] is not None:
            b.scatter([r["lam_mm"]], [100 * r["a_line_pred"] / math.sqrt(2)], marker="x", color=COL[k % 5], s=50,
                      label="  predicted from σ")
        b.axhline(100 * r["a_noise_floor"] / math.sqrt(2), color=COL[k % 5], lw=0.6, ls=":")
    if "design" in res:
        d = res["design"]
        for s, ls in (("s0", "-"), ("s60", "--"), ("s120", ":")):
            b.plot(d["lam_mm"], 100 * np.array(d[s]), ls, color="0.3", lw=1,
                   label=f"line tube model, {s[1:]} mm of push" if D_y else "line tube model")
    b.set_xlabel("surge spacing λ along the line (mm)")
    b.set_ylabel("CV at the surge spacing (%)")
    b.set_title("The line's pulsing: exit, line, model", fontsize=10)
    b.legend(fontsize=6.5, ncol=1)
    b.grid(alpha=0.3)
    c = ax[1]
    for k, h in enumerate(heaps):
        if "sine" in h:
            tr = [x["travel_mm"] for x in h["sine"]["rows"]]
            am = [x["amp"] for x in h["sine"]["rows"]]
            c.plot(tr, am, "o-", color=COL[k % 5], ms=3, label=f"{h['name']}: λ {h['sine']['lam_mm']:.3g} mm")
            if h.get("D_level"):
                tt = np.linspace(0, max(tr), 100)
                lam = h["sine"]["lam_mm"]
                c.plot(tt, am[0] * np.exp(-(2 * np.pi / lam) ** 2 * h["D_level"] * (tt - tr[0])), "--",
                       color=COL[k % 5], lw=0.8, label=f"exp(−k² D s), leveling D {h['D_level']:.2f} mm²/mm")
                c.axhline(h["amp_floor"], color=COL[k % 5], lw=0.6, ls=":")
                if h.get("D_y_local"):
                    c.plot(tt, am[0] * np.exp(-(2 * np.pi / lam) ** 2 * h["D_y_local"] * (tt - tr[0])), ":",
                           color="0.4", lw=0.8, label=f"parcels' own diffusion, D {h['D_y_local']:.3f} mm²/mm")
    c.set_xlabel("cord travel (mm)")
    c.set_ylabel("amplitude of the sine / mean")
    c.set_title("Lumps on the line (a sine, or the rig tube's surges), pushed by the cord", fontsize=10)
    c.legend(fontsize=7)
    c.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "dem_cv_lambda.png"), dpi=140)


if __name__ == "__main__":
    main()
