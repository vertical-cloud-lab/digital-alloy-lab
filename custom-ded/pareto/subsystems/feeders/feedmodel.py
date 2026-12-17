"""Small models for the CuDED-1 feeder study (issue 522): box coverage against the feeders' rate floors.

Coverage: the share of the Cu-Ni-Al-Fe-Mn design box (Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4 wt%, balance Cu;
custom-ded/lab-fit/alloy-discovery.md section 4) that five masters (Cu, Monel 400, Al-50Cu, Fe, Cu-30Mn) can hit
within +/-0.5 wt% on every solute, when each feeder can run only at zero or between its rate floor and its maximum.
The total feed is the campaign twin's 6 g/min (custom-ded/compare/twin.py, ded_feed_g_min, estimate). Monel 400 is
taken as Ni 66.5, Cu 31.3, Fe 1.2, Mn 1.0 wt% (mid-range of the grade, alloy-discovery.md section 3). A channel
whose rate would fall under its floor is set to zero, which is allowed only if the solute it carries is within the
tolerance; the small renormalization that follows is ignored (model). Deterministic: seed 522, 20,000 points.
"""
import numpy as np

MASTERS = ["Cu", "Monel 400", "Al-50Cu", "Fe", "Cu-30Mn"]
MONEL = dict(Ni=66.5, Fe=1.2, Mn=1.0)
F_TOTAL = 6.0     # g/min, total feed (twin; range 2-15, estimate)
TOL = 0.5         # wt%


def _box(n=20000, seed=522):
    rng = np.random.default_rng(seed)
    ni, al = rng.uniform(0, 30, n), rng.uniform(0, 9.5, n)
    fe, mn = rng.uniform(0, 4.5, n), rng.uniform(0, 4.0, n)
    x_mo = ni / MONEL["Ni"]
    x_al = al / 50.0
    x_fe = np.clip((fe - MONEL["Fe"] * x_mo) / 100.0, 0, None)
    x_mn = np.clip((mn - MONEL["Mn"] * x_mo) / 30.0, 0, None)
    x_cu = 1 - x_mo - x_al - x_fe - x_mn
    return dict(ni=ni, al=al, fe=fe, mn=mn, x=[x_cu, x_mo, x_al, x_fe, x_mn])


BOX = _box()


def rates_needed(f_total=F_TOTAL):
    """Min and max rate (g/min) each master needs over the box."""
    return {m: (float(f_total * x.min()), float(f_total * x.max())) for m, x in zip(MASTERS, BOX["x"])}


def coverage(floors, maxes, f_total=F_TOTAL, tol=TOL):
    """Share of the box reachable with per-master rate floors and maxima (g/min), in MASTERS order."""
    b, x = BOX, BOX["x"]
    r = [f_total * xi for xi in x]
    carried = [np.zeros_like(b["ni"]), b["ni"], b["al"], b["fe"] - MONEL["Fe"] * x[1], b["mn"] - MONEL["Mn"] * x[1]]
    ok = x[0] >= 0
    for i in range(5):
        below = r[i] < floors[i]
        if i == 0:
            ok &= ~below | (x[0] <= 0.005)
        else:
            ok &= ~below | (carried[i] <= tol)
        ok &= r[i] <= maxes[i]
    return float(ok.mean())


if __name__ == "__main__":
    for m, (lo, hi) in rates_needed().items():
        print(f"{m:10s} {lo:6.3f} - {hi:6.3f} g/min")
    for name, fl in [("all 1.0", [1.0] * 5), ("all 0.1", [0.1] * 5), ("all 0.03", [0.03] * 5),
                     ("Cu and Monel 1.0, rest 0.03", [1, 1, .03, .03, .03]), ("Cu 1.0, rest 0.03", [1, .03, .03, .03, .03])]:
        print(f"{name:30s} {coverage(fl, [300] * 5):.3f}")
