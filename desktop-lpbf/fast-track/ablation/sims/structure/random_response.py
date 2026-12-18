"""Head-to-bed spot error from floor vibration (issue 558, structure stream).

Input: each case's struct-fixture.json (abl_fixture.py: modes with f, mass-normalized participation gamma_xyz and the
spot's relative displacement per unit modal coordinate). Method: base excitation by modal superposition in the frequency
domain, R(f) = sum_i rel_i * gamma_i * H_i(f), H_i = 1/(w_i^2 - w^2 + 2j zeta w_i w) per unit base acceleration, response
PSD |R|^2 S_a(f) for each of x, y, z floor motion (uncorrelated, equal), spot error = in-plane (x, y) head-minus-bed
displacement at the build plate's center. Rigid translation cancels in head minus bed, so base motion enters only
through the modes. Mode truncation: the modes the run returned (to ~100 Hz or more); no residual-mode correction.

Floor spectrum: the repo has none (grep of fixturing.md, README, coupled/ for VC-, floor, um/s, PSD found nothing), so the
generic VC criteria are used: 1/3-octave band RMS velocity flat from 8 to 80 Hz (VC-A 50 um/s, ISO office 400 um/s, VC-E
3 um/s for reference); below 8 Hz constant acceleration at the 8 Hz value (ISO base-curve shape), flat velocity continued
to 100 Hz and cut off there. S_v(f) = v_b^2 / (0.2316 f), S_a = (2 pi f)^2 S_v.
"""
import json, sys, math, csv, pathlib
import numpy as np

ZETA = 0.02
F = np.arange(1.0, 200.0, 0.02)
DF = F[1] - F[0]


def floor_psd(v_b):
    """Acceleration PSD (mm/s^2)^2/Hz for a 1/3-octave band velocity v_b (mm/s RMS)."""
    f = F
    a8 = (2 * math.pi * 8.0) ** 2 * (v_b ** 2 / (0.2316 * 8.0))          # S_a at 8 Hz
    S = np.where(f >= 8.0, (2 * math.pi * f) ** 2 * v_b ** 2 / (0.2316 * f), a8)
    return np.where(f <= 100.0, S, 0.0)


def response(modes, v_b, zeta=ZETA, fmax=200.0):
    """Returns dict of RMS (um) of spot x, y, in-plane, from x, y, z floor motion."""
    Sa = floor_psd(v_b)
    w = 2 * math.pi * F
    Rx = {d: np.zeros(len(F), complex) for d in range(3)}
    Ry = {d: np.zeros(len(F), complex) for d in range(3)}
    for md in modes:
        f_i = md["f_hz"]
        if f_i is None or f_i > fmax:
            continue
        wi = 2 * math.pi * f_i
        H = 1.0 / (wi ** 2 - w ** 2 + 2j * zeta * wi * w)
        g, r = md["modal"]["gamma"], md["modal"]["rel"]
        for d in range(3):
            Rx[d] += r[0] * g[d] * H
            Ry[d] += r[1] * g[d] * H
    sx2 = sum(float(np.sum(np.abs(Rx[d]) ** 2 * Sa) * DF) for d in range(3))   # mm^2
    sy2 = sum(float(np.sum(np.abs(Ry[d]) ** 2 * Sa) * DF) for d in range(3))
    by_dir = [float(np.sqrt(np.sum((np.abs(Rx[d]) ** 2 + np.abs(Ry[d]) ** 2) * Sa) * DF)) * 1e3 for d in range(3)]
    # contribution of each mode (diagonal terms only) to the in-plane variance
    contrib = []
    for md in modes:
        f_i = md["f_hz"]
        if f_i is None or f_i > fmax:
            continue
        wi = 2 * math.pi * f_i
        H = 1.0 / (wi ** 2 - w ** 2 + 2j * zeta * wi * w)
        g, r = md["modal"]["gamma"], md["modal"]["rel"]
        v = sum(float(np.sum(np.abs(H) ** 2 * Sa) * DF) * g[d] ** 2 * (r[0] ** 2 + r[1] ** 2) for d in range(3))
        contrib.append((f_i, v))
    return dict(rms_x_um=math.sqrt(sx2) * 1e3, rms_y_um=math.sqrt(sy2) * 1e3, rms_um=math.sqrt(sx2 + sy2) * 1e3,
                by_dir_um=by_dir, contrib=contrib)


def first_head_bed_mode(modes, half=0.5, part=0.2):
    for md in modes:
        sh = md["share"]
        if (md.get("spot_rel_share") or 0) >= half and max(sh["base"], sh["gantry"]) >= part:
            return md["f_hz"], md["spot_rel_share"]
    return None, None


def load(path):
    R = json.loads(pathlib.Path(path).read_text())["runs"]
    (k, r), = R.items()
    return r


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = load(p)
        for nm, v in (("VC-A", 0.050), ("office", 0.400)):
            q = response(r["modes"], v)
            print(p, nm, f"rms {q['rms_um']:.3f} um", "by dir", [round(x, 3) for x in q["by_dir_um"]])


def harmonic_band_peak(modes, lo, hi, a0=9.81, zeta=ZETA):
    """Largest in-plane head-to-bed amplitude (um) over lo..hi Hz for a harmonic floor acceleration a0 (mm/s^2; 9.81 = 1 mg)
    applied along one axis at a time (the worst axis is returned)."""
    w = 2 * math.pi * F
    best = 0.0
    sel = (F >= lo) & (F <= hi)
    for d in range(3):
        Rx = np.zeros(len(F), complex)
        Ry = np.zeros(len(F), complex)
        for md in modes:
            if md["f_hz"] is None or md["f_hz"] > 200:
                continue
            wi = 2 * math.pi * md["f_hz"]
            H = 1.0 / (wi ** 2 - w ** 2 + 2j * zeta * wi * w)
            Rx += md["modal"]["rel"][0] * md["modal"]["gamma"][d] * H
            Ry += md["modal"]["rel"][1] * md["modal"]["gamma"][d] * H
        amp = np.sqrt(np.abs(Rx) ** 2 + np.abs(Ry) ** 2) * a0 * 1e3
        best = max(best, float(amp[sel].max()))
    return best
