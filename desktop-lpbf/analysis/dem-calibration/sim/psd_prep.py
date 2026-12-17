#!/usr/bin/env python3
"""Size classes for the real-size DEM, one file per powder.

Sources
- The seven atomized Al lots: the measured per-particle SEM sizes in
  feedstock-mechanisms/data/al-lots-psd/<lot>/particles.csv (equivalent circle diameter,
  `ecd_um`, with the edge-correction `weight`; only rows with included == True). [measured]
- AlSi10Mg 20-63 um reference: a volume log-normal through the vendor datasheet values
  collected in desktop-lpbf/powder-spec.md (D10 26-32, D50 40-46, D90 53-65 um), i.e. D50v = 42 um,
  sigma = 0.30, cut at 15-75 um. [vendor spec -> model]

Each powder is written as N log-spaced classes (default 40) between d_lo and d_hi, with the
number fraction of each class: the DEM samples particles from these number fractions, so a
lot's measured distribution is kept, not three bins. Variants:
- `<lot>`: as atomized (all sizes, 10 um SEM floor to the largest particle);
- `<lot>_m63`: the -63 um sieve fraction, which is what a 30 um layer can use.
"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PSD_DIR = os.path.join(REPO, "feedstock-mechanisms", "data", "al-lots-psd")
OUT = os.path.join(HERE, "..", "psd")
ALLOY = {"4yghtr": "6063", "c3k0n5": "4047"}  # others: alloy not recorded in the lot data


def load_lot(lot):
    d, w = [], []
    with open(os.path.join(PSD_DIR, lot, "particles.csv")) as f:
        for r in csv.DictReader(f):
            if r.get("included") not in ("True", "true", "1"):
                continue
            d.append(float(r["ecd_um"]))
            w.append(float(r["weight"]) if r.get("weight") else 1.0)
    return np.array(d), np.array(w)


def wq(x, w, q):
    o = np.argsort(x)
    c = np.cumsum(w[o]) / w.sum()
    return float(np.interp(q, c, x[o]))


def classes_from_samples(d, w, d_lo, d_hi, n=40):
    m = (d >= d_lo) & (d <= d_hi)
    d, w = d[m], w[m]
    edges = np.geomspace(d_lo, d_hi * 1.0001, n + 1)
    idx = np.clip(np.searchsorted(edges, d, side="right") - 1, 0, n - 1)
    nf = np.bincount(idx, weights=w, minlength=n)
    # class diameter: the number-weighted mean diameter of the particles inside the class
    # (cube-root of the mean d^3, so each class carries its own volume exactly)
    d3 = np.bincount(idx, weights=w * d**3, minlength=n)
    dc = np.where(nf > 0, np.cbrt(d3 / np.maximum(nf, 1e-300)), np.sqrt(edges[:-1] * edges[1:]))
    keep = nf > 0
    return dc[keep], nf[keep] / nf[keep].sum(), d, w


def stats(d, w):
    v = w * d**3
    return {
        "count_D10_um": wq(d, w, 0.1), "count_D50_um": wq(d, w, 0.5), "count_D90_um": wq(d, w, 0.9),
        "vol_D10_um": wq(d, v, 0.1), "vol_D50_um": wq(d, v, 0.5), "vol_D90_um": wq(d, v, 0.9),
        "count_frac_below_20um": float(w[d < 20].sum() / w.sum()),
    }


def write(name, dc, nf, meta):
    os.makedirs(OUT, exist_ok=True)
    rec = {"name": name, "d_um": [round(float(x), 4) for x in dc], "nfrac": [float(x) for x in nf], **meta}
    vf = nf * dc**3
    vf = vf / vf.sum()
    rec["vfrac"] = [float(x) for x in vf]
    rec["class_count"] = int(len(dc))
    with open(os.path.join(OUT, f"{name}.json"), "w") as f:
        json.dump(rec, f, indent=1)
    return rec


def main():
    rows = []
    for lot in sorted(os.listdir(PSD_DIR)):
        if not os.path.exists(os.path.join(PSD_DIR, lot, "particles.csv")):
            continue
        d, w = load_lot(lot)
        v_all = (w * d**3).sum()
        for tag, lo, hi in (("", 10.0, float(d.max())), ("_m63", 10.0, 63.0)):
            dc, nf, ds, ws = classes_from_samples(d, w, lo, hi)
            s = stats(ds, ws)
            meta = {
                "source": f"feedstock-mechanisms/data/al-lots-psd/{lot}/particles.csv (SEM, ecd_um, weight)",
                "label": "measured",
                "alloy": ALLOY.get(lot, "not recorded"),
                "lot": lot,
                "cut_um": [lo, hi],
                "particles_in_cut": int(len(ds)),
                "vol_frac_of_lot_in_cut": float((ws * ds**3).sum() / v_all),
                **s,
            }
            rec = write(lot + tag, dc, nf, meta)
            rows.append(rec)
    # AlSi10Mg 20-63 um commercial reference: volume log-normal (vendor spec values)
    d50v, sig, lo, hi = 42.0, 0.30, 15.0, 75.0
    edges = np.geomspace(lo, hi, 41)
    dm = np.sqrt(edges[:-1] * edges[1:])
    from math import erf
    cdf = lambda x: 0.5 * (1 + erf((math.log(x) - math.log(d50v)) / (sig * math.sqrt(2))))
    vfr = np.array([cdf(b) - cdf(a) for a, b in zip(edges[:-1], edges[1:])])
    nf = vfr / dm**3
    nf = nf / nf.sum()
    # stats on a fine sample of the truncated distribution
    rng = np.random.default_rng(1)
    samp = rng.choice(dm, size=200000, p=nf) * np.exp(rng.uniform(-0.5, 0.5, 200000) * np.log(edges[1] / edges[0]))
    s = stats(samp, np.ones_like(samp))
    rec = write("alsi10mg_ref", dm, nf, {
        "source": "volume log-normal through vendor datasheet D10/D50/D90 (desktop-lpbf/powder-spec.md, ECKART, "
                  "Granges, Hoganas, Valimet 20-63 um AlSi10Mg): D50v 42 um, sigma 0.30, cut 15-75 um",
        "label": "vendor spec -> model", "alloy": "AlSi10Mg", "lot": "commercial reference", "cut_um": [lo, hi],
        **s})
    rows.append(rec)
    print(f"{'name':16s} {'n_cls':>5s} {'cntD50':>7s} {'volD10':>7s} {'volD50':>7s} {'volD90':>7s} {'<20um#':>7s} {'vol%lot':>8s}")
    for r in rows:
        print(f"{r['name']:16s} {r['class_count']:5d} {r['count_D50_um']:7.1f} {r['vol_D10_um']:7.1f} {r['vol_D50_um']:7.1f} "
              f"{r['vol_D90_um']:7.1f} {r['count_frac_below_20um']:7.2f} {100*r.get('vol_frac_of_lot_in_cut', 1):8.1f}")


if __name__ == "__main__":
    sys.exit(main())
