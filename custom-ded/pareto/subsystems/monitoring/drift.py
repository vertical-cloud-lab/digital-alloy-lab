"""Standoff drift over a DED wall, and what each height-control law holds (issue 522, monitoring study).

    python3 drift.py            # < 10 s; writes out/drift.csv and out/drift.json

Model (all parameters below are estimates unless a source is given):
- Powder capture of a 2 mm pool against standoff error e (mm; e < 0: the wall top is above the powder focus, closer
  to the nozzle) is interpolated from the stream-gas study's 4-jet head at 4.5 L/min carrier,
  ../../../sim/stream-gas/out/stream_results.json ("catch" at e = -2..+2 mm). Beyond +-2 mm it follows the Gaussian
  estimate from the same file's D86 profile, scaled to match at +-2 mm.
- Layer k deposits h_k = h_f,k * c(e_k) / c(0) * (1 + noise), where h_f,k is the height the layer would have with the
  wall top at the powder focus. h_f drifts linearly over the build by a factor d (heat build-up: the wall study,
  ../../../sim/wall/README.md, has the top of a NAB/CuNi wall reach 480-690 C by layer 80 with no steady state).
- The nozzle rises by the commanded step dz each layer, so e_{k+1} = e_k + dz - h_k. If the wall grows slower than
  dz while the top is at or below the focus (e >= 0), capture falls and the error runs away; with the top above the
  focus (e < 0) and dz below the deposited height, the error settles where c(e)/c(0) = dz/h_f (self-stabilizing).
- A control law measures e every M layers with noise sigma_m, moves Z to bring e back to its target, and corrects dz
  by the mean mismatch since the last measurement. Power or dwell control (pyrometer, coaxial camera, Clamir, a
  thermal camera) is modeled as removing the heat build-up drift d, not the dz error.
- A wall fails when |e| passes 2 mm: the stream-gas study's capture is down to 34-40 % there and "falls fast".
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]  # custom-ded/
STREAM = REPO / "sim" / "stream-gas" / "out" / "stream_results.json"
OUT = HERE / "out"

# ---- parameters (estimates, labeled in the README) ----
H_F = 0.5          # mm, at-focus layer height of the first layers (the wall study's 0.5 mm layers)
SIG_CAL = 0.07     # 1-sigma error of dz set from a calibration wall (estimate)
DRIFT = 0.20       # h_f drifts by U(-DRIFT, +DRIFT) over the build (heat build-up; estimate)
SIG_H = 0.03       # layer-to-layer noise in deposited height (powder feed; estimate)
SIG_SET = 0.2      # mm, error setting the first standoff with a gauge (estimate)
E_FAIL = 2.0       # mm, failure threshold (stream-gas study)
N_DRAWS = 4000
SEED = 522


def capture_curve():
    d = json.loads(STREAM.read_text())["main"]["4jet_4.5"]
    tab_e = np.array([-2, -1, 0, 1, 2], float)
    tab_c = np.array([d["catch"][f"e{k:+d}_D2"] for k in (-2, -1, 0, 1, 2)])
    z = np.array(d["profile_z_mm"]); D86 = np.array(d["profile_D86_mm"])
    zf = z[np.argmin(D86)]
    w = D86 / 2.0
    g = 1.0 - np.exp(-2.0 * 1.0 ** 2 / w ** 2)  # Gaussian estimate, 2 mm pool (radius 1 mm)
    ge = z - zf
    e_grid = np.linspace(-6, 6, 241)
    c = np.interp(e_grid, tab_e, tab_c)
    for side in (-1, 1):
        m = side * e_grid > 2
        g_at2 = np.interp(2.0 * side, ge, g)
        c_at2 = tab_c[0] if side < 0 else tab_c[-1]
        c[m] = np.interp(e_grid[m], ge, g) * c_at2 / g_at2
    return e_grid, c, float(np.interp(0.0, tab_e, tab_c)), zf


E_GRID, C_GRID, C0, Z_FOCUS = capture_curve()


def cap(e):
    return np.interp(e, E_GRID, C_GRID, left=C_GRID[0], right=C_GRID[-1])


# control laws: (label, bias b, e_target, every M layers or 0, sigma_m mm, removes drift)
LAWS = {
    "open": dict(b=0.0, e_t=0.0, M=0, sig_m=0.0, nodrift=False,
                 what="open loop, fixed dz from a calibration wall, standoff set at the powder focus"),
    "open_ss": dict(b=0.10, e_t=-0.5, M=0, sig_m=0.0, nodrift=False,
                    what="open loop, dz 10 % below the calibration height, wall top 0.5 mm above the powder focus"),
    "manual10": dict(b=0.05, e_t=-0.25, M=10, sig_m=0.20, nodrift=False,
                     what="dz 5 % below the calibration height, target 0.25 mm above the focus; an operator reads the "
                          "standoff off the camera image every 10 layers and corrects Z and dz"),
    "camera1": dict(b=0.05, e_t=-0.25, M=1, sig_m=0.10, nodrift=False,
                    what="side camera on the Z carriage, standoff from the image every layer, Z and dz corrected"),
    "mv_rt": dict(b=0.05, e_t=-0.25, M=1, sig_m=0.05, nodrift=False,
                  what="machine-vision side camera, within-layer correction (modeled as every layer, 0.05 mm)"),
    "scan1": dict(b=0.05, e_t=-0.25, M=1, sig_m=0.02, nodrift=False,
                  what="laser-line profile scan between layers (commercial), Z and dz corrected every layer"),
    "diyline1": dict(b=0.05, e_t=-0.25, M=1, sig_m=0.05, nodrift=False,
                     what="DIY line laser and camera between layers, every layer"),
    "touch5": dict(b=0.05, e_t=-0.25, M=5, sig_m=0.07, nodrift=False,
                   what="touch probe at the wall end every 5 layers"),
    "power": dict(b=0.0, e_t=0.0, M=0, sig_m=0.0, nodrift=True,
                  what="laser power held on pool width or temperature (no height measurement), open-loop dz"),
    "power_ss": dict(b=0.10, e_t=-0.5, M=0, sig_m=0.0, nodrift=True,
                     what="power or dwell control with the self-stabilizing dz bias"),
}


def simulate(law, n_layers, rng):
    p = LAWS[law]
    n = N_DRAWS
    eps = rng.normal(0, SIG_CAL, n)                       # calibration error of the at-focus height
    d = np.zeros(n) if p["nodrift"] else rng.uniform(-DRIFT, DRIFT, n)
    dz = H_F * (1 + eps) * (1 - p["b"])                   # commanded step
    e = p["e_t"] + rng.normal(0, SIG_SET, n)
    emax = np.abs(e).copy()
    dmax = np.abs(e - p["e_t"]).copy()
    caps = np.zeros(n)
    failed = np.zeros(n, bool)
    since = 0
    for k in range(n_layers):
        frac = k / max(n_layers - 1, 1)
        hf = H_F * (1 + d * frac)
        c = cap(e)
        caps += c / C0
        h = hf * c / C0 * (1 + rng.normal(0, SIG_H, n))
        e = e + dz - h
        since += 1
        failed |= np.abs(e) > E_FAIL
        emax = np.maximum(emax, np.abs(e))
        dmax = np.maximum(dmax, np.abs(e - p["e_t"]))
        if p["M"] and (k + 1) % p["M"] == 0:
            meas = e + rng.normal(0, p["sig_m"], n)
            # the controller believes e was at its target after the last check, so the mean mismatch per layer
            # since then is (meas - e_t) / since; it trims dz by that and moves Z back to the target
            dz = dz - (meas - p["e_t"]) / since
            e = e - (meas - p["e_t"])
            since = 0
    return dict(p_fail=float(failed.mean()), e95=float(np.percentile(emax, 95)),
                dev95=float(np.percentile(dmax, 95)),
                e50=float(np.percentile(emax, 50)), capture_rel=float((caps / n_layers).mean()))


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for law in LAWS:
        for n_layers in (5, 40, 80):
            rng = np.random.default_rng(SEED)
            r = simulate(law, n_layers, rng)
            rows.append(dict(law=law, layers=n_layers, **{k: round(v, 3) for k, v in r.items()},
                             what=LAWS[law]["what"]))
    import csv
    with open(OUT / "drift.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    meta = dict(capture_at_focus=C0, powder_focus_mm_below_exit=Z_FOCUS,
                capture_e=dict(zip([-2, -1, 0, 1, 2], [round(float(cap(x)), 3) for x in (-2, -1, 0, 1, 2)])),
                params=dict(H_F=H_F, SIG_CAL=SIG_CAL, DRIFT=DRIFT, SIG_H=SIG_H, SIG_SET=SIG_SET, E_FAIL=E_FAIL,
                            N_DRAWS=N_DRAWS, SEED=SEED), rows=rows)
    (OUT / "drift.json").write_text(json.dumps(meta, indent=1))
    for r in rows:
        print(f"{r['law']:9s} N={r['layers']:2d}  p_fail={r['p_fail']:.3f}  e95={r['e95']:.2f} mm  "
              f"dev95={r['dev95']:.2f}  e50={r['e50']:.2f}  capture={r['capture_rel']:.3f}")


if __name__ == "__main__":
    main()
