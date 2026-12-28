"""Does the melt-through model in burnthrough.py land near published tests?

Second check for the FT-1 safety audit of Dec 26 (issue 664). The published tests are S. Braunreuther's (TU Munich
dissertation, iwb Forschungsberichte 283, 2014, Table 11): a stationary 1070 nm fiber laser on bare unalloyed steel
1.0332 sheet at room temperature, in air, sheets upright, 1 to 8 kW, at 380, 590 and 800 mm from the focus, with the
burn-through seen by a photodiode behind the sheet. The source gives the distance from the focus; the beam diameter
there is worked out from its focus data (d0 596 um, Rayleigh length 13.5 mm): 16.8, 26.1 and 35.3 mm.

This script swaps the model's 304 properties for low-carbon steel's and runs the twelve steel settings, each as a
Gaussian (1/e2 diameter = the worked-out diameter) and as a top-hat of the same diameter, at three absorptances.
An upright sheet loses its melt as soon as it is liquid through, so the time to compare is "back starts to melt".
The published tests are at 150 to 3,600 W/cm2 on 17 to 35 mm beams; FT-1's parked beam is 400 W on 1 to 5 mm. So this
checks the model's heat flow and absorptance range, not its behavior at FT-1's irradiance.
"""
import json
import multiprocessing as mp
from pathlib import Path

import numpy as np

import burnthrough as bt

# low-carbon steel (handbook values, piecewise linear; the specific-heat peak at the Curie point is kept)
_K_T = np.array([300.0, 600.0, 1000.0, 1100.0, 1750.0])
_K_V = np.array([52.0, 44.0, 30.0, 27.0, 34.0])
_C_T = np.array([300.0, 700.0, 1000.0, 1040.0, 1100.0, 1750.0])
_C_V = np.array([450.0, 600.0, 950.0, 1150.0, 650.0, 720.0])


def _patch():
    bt.T_SOL, bt.T_LIQ, bt.T_BOIL = 1750.0, 1800.0, 3134.0
    bt.RHO = 7850.0
    bt.cp = lambda T: np.where(T < bt.T_SOL, np.interp(T, _C_T, _C_V), 820.0)
    bt.k = lambda T: np.where(T < bt.T_SOL, np.interp(T, _K_T, _K_V), 35.0)
    bt._T = np.linspace(bt.T0, bt.T_BOIL, 6000)
    cpe = bt.cp(bt._T) + np.where((bt._T >= bt.T_SOL) & (bt._T <= bt.T_LIQ), bt.L_F / (bt.T_LIQ - bt.T_SOL), 0.0)
    bt._H = np.concatenate([[0.0], np.cumsum(0.5 * (cpe[1:] + cpe[:-1]) * np.diff(bt._T))])
    bt.H_BOIL = float(bt._H[-1])
    bt.H_LIQ = float(np.interp(bt.T_LIQ, bt._T, bt._H))
    bt.H_SOL = float(np.interp(bt.T_SOL, bt._T, bt._H))
    bt.ALPHA_MAX = 52.0 / (7850.0 * 450.0)
    bt.EPS = 0.8                      # oxidizing in air


D_AT = {380: 16.8, 590: 26.1, 800: 35.3}       # mm, from the source's focus data
PUBLISHED = [  # thickness mm, power kW, distance mm, mean s, sigma s
    (1, 1.0, 380, 13.15, 0.77), (1, 4.5, 590, 2.94, 0.55), (1, 4.5, 800, 3.64, 0.15),
    (2, 1.0, 590, 37.19, 2.86), (2, 4.5, 380, 3.45, 0.14), (2, 4.5, 590, 3.67, 0.24), (2, 8.0, 590, 2.37, 0.12),
    (3, 1.0, 380, 71.98, 3.33), (3, 4.5, 590, 5.05, 0.21), (3, 4.5, 800, 7.02, 0.19), (3, 8.0, 590, 2.72, 0.21),
    (3, 8.0, 800, 3.49, 0.13),
]
ABS = [0.35, 0.60, 0.80]


def _one(job):
    _patch()
    th, p_kw, z, mean, sig, prof, a = job
    r = bt.run(p_kw * 1e3, D_AT[z] / 2, th, a, t_max=150.0, nz=6, profile=prof, dr0_mm=0.6)
    return dict(thick_mm=th, power_kw=p_kw, z_mm=z, d_mm=D_AT[z], published_mean_s=mean, published_sigma_s=sig,
                profile=prof, absorb=a, t_back_melt_s=r["t_back_solidus_s"], t_through_s=r["t_through_s"],
                t_front_melt_s=r["t_front_melt_s"])


def main():
    jobs = [(*row, prof, a) for row in PUBLISHED for prof in ("gauss", "tophat") for a in ABS]
    with mp.Pool(4) as pool:
        res = pool.map(_one, jobs)
    out = Path(__file__).parent / "out"
    json.dump(res, open(out / "validate_burnthrough.json", "w"), indent=1)
    fmt = lambda v: "none in 150 s" if v is None else f"{v:.3g}"
    lines = ["| Sheet | Power | Beam Ø, mm | Published mean, s | Model, Gaussian, absorptance 0.35 / 0.60 / 0.80, s | "
             "Model, top-hat, 0.35 / 0.60 / 0.80, s | Absorptance that would match (Gaussian) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for row in PUBLISHED:
        th, p_kw, z, mean, sig = row
        g = [r for r in res if (r["thick_mm"], r["power_kw"], r["z_mm"], r["profile"]) == (th, p_kw, z, "gauss")]
        h = [r for r in res if (r["thick_mm"], r["power_kw"], r["z_mm"], r["profile"]) == (th, p_kw, z, "tophat")]
        ts = [r["t_back_melt_s"] for r in g]
        match = "outside 0.35-0.80"
        if all(v is not None for v in ts):
            # time falls as absorptance rises: interpolate in log-log
            la, lt = np.log(ABS), np.log(ts)
            if min(ts) <= mean <= max(ts):
                match = f"{float(np.exp(np.interp(np.log(mean), lt[::-1], la[::-1]))):.2f}"
            elif mean < min(ts):
                match = "above 0.80"
            else:
                match = "below 0.35"
        lines.append(f"| {th} mm | {p_kw:g} kW | {D_AT[z]} | {mean} | " + " / ".join(fmt(r["t_back_melt_s"]) for r in g)
                     + " | " + " / ".join(fmt(r["t_back_melt_s"]) for r in h) + f" | {match} |")
    (out / "validate_burnthrough.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
