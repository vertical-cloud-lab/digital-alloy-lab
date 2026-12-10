"""Figures and line statistics for the doser-line DEM (issue #347).

    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/dem/line_figures.py calib A1_rig_cg11 A2_rig_tip1_cg11 M1_micro2s_cg11
    /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/dem/line_figures.py line L1_rig_line L2_micro_line

`line` also writes out/dem/<case>_line.json: the line's mass per mm in 1 mm bins over the steady stretch, its CV at
1, 2, 5 and 10 mm bins with the coarse-graining's counting noise taken out (each CG 11 parcel is ~1,300 real
particles, so a 1 mm bin of a 12 mg/mm line holds ~150 parcels against ~200,000 real particles), the spectrum along the
line with the auger's pulse wavelengths, and the start-up and run-out lengths.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doser_dem as dd  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "out", "dem"))
FIG = os.path.normpath(os.path.join(HERE, "..", "out"))
MEASURED = {"rig AlSi10Mg, 22.5 deg": 231.0}
COL = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2"]


def calib(names):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for k, n in enumerate(names):
        wd = os.path.join(dd.WORK, n)
        meta = json.load(open(os.path.join(wd, "case.json")))
        r = json.load(open(os.path.join(OUT, f"{n}.json")))
        O = dd.load_outflow(wd)
        t, m = O[:, 0] - meta["cfg"]["settle_s"], O[:, 1] * 1e6
        rev = t / meta["period_s"]
        pr = r.get("per_rev_mg") or []
        lab = (f"{n}: {np.mean(pr[-2:]):.0f} mg/rev in its last two turns" if len(pr) >= 4
               else f"{n}: {r['after_first_quarter_mg_per_rev']:.0f} mg/rev over the run")
        ax[0].plot(rev, m, color=COL[k], label=lab)
        sel = (rev > 0) & (rev < meta["run_s"] / meta["period_s"])
        rate = np.gradient(m[sel], t[sel]) * meta["period_s"]
        ax[1].plot(rev[sel], rate, color=COL[k], lw=0.8, alpha=0.9)
    ax[0].axhline(0, color="0.8")
    ax[0].set_xlabel("auger revolutions")
    ax[0].set_ylabel("mass out of the exit (mg)")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=0.3)
    ax[0].set_title("Calibration, AlSi10Mg parcels x11 (rig measured 231 mg/rev at 22.5 deg)", fontsize=9)
    ax[1].set_xlabel("auger revolutions")
    ax[1].set_ylabel("exit rate (mg per revolution's time)")
    ax[1].grid(alpha=0.3)
    ax[1].set_title("Exit rate in 5 ms windows: pulses", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "dem_calibration.png"), dpi=140)


def cv_corrected(mg_bins, parcel_mg):
    m = np.asarray(mg_bins)
    cv_obs = np.std(m) / np.mean(m)
    n_mean = np.mean(m) / parcel_mg
    cv_poisson2 = 1.0 / n_mean
    return float(cv_obs), float(math.sqrt(max(cv_obs ** 2 - cv_poisson2, 0.0))), float(math.sqrt(cv_poisson2))


def line_stats(n):
    wd = os.path.join(dd.WORK, n)
    meta = json.load(open(os.path.join(wd, "case.json")))
    cfg = meta["cfg"]
    z = np.load(os.path.join(wd, "line_profile.npz"))
    e, mg = z["edges"], z["mg"]
    yc = 0.5 * (e[:-1] + e[1:])
    v = cfg["v_mm_s"]
    run_s = meta["run_s"]
    # the deck moves +y at v from the moment the auger starts; powder leaving the exit at time s after the start lands
    # at y ~ 0 and is carried to y = v (T - s) by the end (T = run_s + after_s). So the line's start is at large y.
    T = run_s + cfg["after_s"]
    y_start, y_stop = v * T, v * cfg["after_s"]              # where the line's first and last powder end up
    # parcel mass (mass-weighted mean over the bins)
    pm = np.array(meta["parcel_mass_mg"])
    fr = np.array(meta["mass_frac"])
    parcel_mg = 1.0 / np.sum(fr / pm)
    # steady stretch: start-up and run-out found from where the 2 mm-smoothed profile crosses 80 % of the median
    k = np.ones(3) / 3
    sm = np.convolve(mg, k, mode="same")
    inside = (yc > y_stop) & (yc < y_start)
    med = np.median(mg[inside])
    above = inside & (sm > 0.8 * med)
    ys = yc[above]
    y_steady = (ys.min() + 4.0, ys.max() - 4.0)
    st = (yc >= y_steady[0]) & (yc <= y_steady[1])
    res = dict(case=n, v_mm_s=v, rpm=cfg["rpm"], starts=cfg["geometry"].get("starts", 1), mean_mg_per_mm=float(mg[st].mean()),
               steady_mm=[float(y_steady[0]), float(y_steady[1])], parcel_mg=float(parcel_mg),
               line_total_mg=float(mg.sum()))
    for bw in (1, 2, 5, 10):
        nb = int((y_steady[1] - y_steady[0]) // bw)
        if nb < 3:
            continue
        edges = y_steady[0] + bw * np.arange(nb + 1)
        h, _ = np.histogram(z["yw"], bins=edges, weights=dd.RHO * 4 / 3 * np.pi * (z["r"] * 1e-3) ** 3 * 1e6)
        h = h / bw
        o, c, p = cv_corrected(h * bw, parcel_mg)
        res[f"cv_{bw}mm"] = dict(observed=o, corrected=c, poisson=p, min_over_mean=float(h.min() / h.mean()),
                                 n_bins=int(nb))
    # spectrum along the line (1 mm bins over the steady stretch)
    s = mg[st] - mg[st].mean()
    sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2
    f = np.fft.rfftfreq(len(s), d=1.0)
    lam_rev = v * 60.0 / cfg["rpm"]
    res["pulse_wavelength_mm"] = dict(per_rev=lam_rev, per_start=lam_rev / res["starts"])
    j = 1 + int(np.argmax(sp[1:]))
    res["spectrum_peak_mm"] = float(1.0 / f[j]) if f[j] > 0 else None
    # start-up: distance from the line's first powder to 80 % of the steady mean; run-out: last 80 % to the end
    first = yc[(mg > 0.05 * med) & inside]
    res["startup_mm"] = float(first.max() - ys.max()) if len(first) else None
    res["runout_mm"] = float(ys.min() - yc[(mg > 0.05 * med)].min())
    # cross-section of the ridge over the steady stretch (world X across the line, Z up)
    sel = (z["yw"] > y_steady[0]) & (z["yw"] < y_steady[1])
    xw, zw = z["xw"][sel], z["zw"][sel] + cfg["deck_h_mm"]
    res["ridge_width_mm_p05_p95"] = [float(np.percentile(xw, 5)), float(np.percentile(xw, 95))]
    res["ridge_height_mm_p99"] = float(np.percentile(zw, 99))
    tp = landing_scatter(n, meta, cfg)
    if tp:
        res["landing"] = tp
    json.dump(res, open(os.path.join(OUT, f"{n}_line.json"), "w"), indent=1)
    np.savez(os.path.join(OUT, f"{n}_profile.npz"), y_mm=yc, mg_per_mm=mg, steady=np.array(y_steady),
             y_start=y_start, y_stop=y_stop)
    return res, (yc, mg, y_steady, f, sp, xw, zw, y_start, y_stop)


def landing_scatter(n, meta, cfg):
    """Where each parcel lands against when it left the exit (E2: how sharp a switch from one powder to another is in
    the line itself). exitlog.txt lists the parcels in the order they crossed the counting disk; matching its running
    mass to outflow.txt's (time, mass) gives each crossing's time to the log's 5 ms. On the moving deck a parcel that
    left at t_e ends up near y = v (t_end - t_e); the spread of y about that is the line's own blur of a switch."""
    wd = os.path.join(dd.WORK, n)
    # one file on one core; under MPI one per process (exitlog.txt.0, .1, ...). The counting disk sits inside one
    # process's subdomain, so in practice one file holds every crossing, in order; if several do, the order between
    # them is lost and the times below are only approximate
    import glob
    fs = sorted(glob.glob(os.path.join(wd, "exitlog.txt*")))
    parts = [np.loadtxt(f, comments="#", ndmin=2) for f in fs]
    parts = [p_ for p_ in parts if p_.size]
    if not parts:
        return None
    multi = len(parts) > 1
    E = np.concatenate(parts) if multi else parts[0]
    if len(E) < 50:
        return None
    ids, d = E[:, 0].astype(int), E[:, 1]
    m = dd.RHO * np.pi / 6 * d ** 3                     # kg
    O = dd.load_outflow(wd)
    cum = np.cumsum(m)
    t_e = np.interp(cum, O[:, 1], O[:, 0])
    D = dd.read_dump(os.path.join(wd, "final.txt"))
    pos = {int(i): k for k, i in enumerate(D["id"])}
    v = cfg["v_mm_s"]
    t_end = meta.get("t_main0", cfg["settle_s"]) + meta["run_s"] + cfg["after_s"]
    t_main0 = meta.get("t_main0", cfg["settle_s"])
    keep = [(k, pos[i]) for k, i in enumerate(ids) if i in pos and t_e[k] >= t_main0]
    if len(keep) < 50:
        return None
    ke, kd = np.array(keep).T
    if cfg.get("deck_dir", "y") == "x":
        Pt = np.stack([D["x"], D["y"], D["z"]], -1)[kd] * 1e3
        y = -dd.to_world(Pt, math.radians(cfg["incline_deg"]))[:, 0]     # along the line: down the tilt
    else:
        y = D["y"][kd] * 1e3
    off = y - v * (t_end - t_e[ke])
    w = m[ke]
    mu = float(np.average(off, weights=w))
    sd = float(np.sqrt(np.average((off - mu) ** 2, weights=w)))
    p05, p95 = np.percentile(off - mu, [5, 95])
    # a switch from powder A to B at the middle of the line: B's share within +-1 and +-2 mm of where it should start
    t_sw = t_main0 + 0.5 * meta["run_s"]
    y_sw = v * (t_end - t_sw) + mu
    isB = t_e[ke] >= t_sw
    out = dict(n_matched=int(len(ke)), offset_mean_mm=mu, offset_sd_mm=sd, offset_p05_p95_mm=[float(p05), float(p95)],
               fall_mm_at_v=float(-mu), order_approximate=bool(multi))
    # B's local share of the line at each distance from the switch (0.5 mm bins), and the width over which it goes
    # from 10 % to 90 %: how sharp a switch from one powder to another stays in the line itself
    e = np.arange(-12.0, 12.0 + 1e-9, 0.5)
    rel = y - y_sw                                      # > 0: A's side (laid earlier)
    hm, _ = np.histogram(rel, bins=e, weights=w)
    hb, _ = np.histogram(rel[isB], bins=e, weights=w[isB])
    share = hb / np.maximum(hm, 1e-30)
    ec = 0.5 * (e[1:] + e[:-1])
    out["switch_share_B"] = dict(rel_mm=ec.tolist(), share=share.tolist())
    for dd_ in (1.0, 2.0, 4.0):
        out[f"B_share_at_{dd_:g}mm_into_A"] = float(np.interp(dd_, ec, share))
        out[f"A_share_at_{dd_:g}mm_into_B"] = float(1.0 - np.interp(-dd_, ec, share))
    sm = np.convolve(share, np.ones(3) / 3, mode="same")          # B's share falls from ~1 (B side) to ~0 (A side)
    try:
        y90 = float(ec[np.where(sm >= 0.9)[0].max()])
        y10 = float(ec[np.where(sm <= 0.1)[0].min()])
        out["switch_10_90_mm"] = abs(y10 - y90)
    except ValueError:
        out["switch_10_90_mm"] = None
    return out


def line(names):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(names), 3, figsize=(13, 3.3 * len(names)), squeeze=False,
                           gridspec_kw=dict(width_ratios=[2.4, 1, 1]))
    for k, n in enumerate(names):
        r, (yc, mg, ys, f, sp, xw, zw, y0, y1) = line_stats(n)
        # plot as distance along the line from its start (the line starts at large deck y)
        s = y0 - yc
        a = ax[k, 0]
        a.step(s, mg, where="mid", color=COL[k], lw=0.9)
        a.axhline(r["mean_mg_per_mm"], color="0.4", lw=0.8, ls="--")
        a.axvspan(y0 - ys[1], y0 - ys[0], color="0.93", zorder=0)
        a.set_xlabel("distance along the line from where it starts (mm)")
        a.set_ylabel("mg per mm")
        c1, c5 = r["cv_1mm"], r.get("cv_5mm", {})
        a.set_title(f"{n}: {r['mean_mg_per_mm']:.1f} mg/mm at {r['v_mm_s']:g} mm/s, {r['rpm']:g} rpm; CV at 1 mm "
                    f"{100 * c1['corrected']:.0f} % (counting noise out), at 5 mm {100 * c5.get('corrected', float('nan')):.0f} %",
                    fontsize=9)
        a.grid(alpha=0.3)
        b = ax[k, 1]
        b.semilogy(1.0 / np.maximum(f[1:], 1e-9), sp[1:], color=COL[k])
        pw = r["pulse_wavelength_mm"]
        marks = [(pw["per_rev"], "one turn")] + ([(pw["per_start"], "one start")] if pw["per_start"] != pw["per_rev"] else [])
        for lam, lab in marks:
            b.axvline(lam, color="0.5", ls=":", lw=0.9)
            b.text(lam * 1.05, sp[1:].max(), lab, fontsize=7, rotation=90, va="top")
        b.set_xscale("log")
        from matplotlib.ticker import FixedLocator, NullLocator, ScalarFormatter
        b.xaxis.set_major_locator(FixedLocator([2, 5, 10, 20, 50]))
        b.xaxis.set_minor_locator(NullLocator())
        b.xaxis.set_major_formatter(ScalarFormatter())
        b.set_xlabel("wavelength along the line (mm)")
        b.set_title("spectrum of the steady stretch", fontsize=9)
        b.grid(alpha=0.3)
        c = ax[k, 2]
        # the ridge's top: the 95th percentile of the parcels' tops in 0.5 mm bins across the line
        xb = np.arange(np.floor(xw.min()), np.ceil(xw.max()) + 0.5, 0.5)
        top = np.array([np.percentile(zw[(xw >= u) & (xw < u + 0.5)], 95) if ((xw >= u) & (xw < u + 0.5)).sum() > 20 else 0.0
                        for u in xb[:-1]])
        c.fill_between(xb[:-1] + 0.25, 0, top, color=COL[k], alpha=0.6, step="mid")
        c.set_ylim(0, max(3.0, 1.2 * top.max()))
        c.set_xlabel("across the line (mm)")
        c.set_ylabel("height (mm, ×3 stretched)" if False else "height (mm)")
        c.set_title("the ridge across the line (its top, p95)", fontsize=9)
        c.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "dem_line_" + "_".join(names) + ".png"), dpi=140)
    for n in names:
        print(json.dumps(json.load(open(os.path.join(OUT, f"{n}_line.json"))), indent=None)[:1500])


if __name__ == "__main__":
    mode, names = sys.argv[1], sys.argv[2:]
    {"calib": calib, "line": line}[mode](names)
