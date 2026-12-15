"""Induction heating of aluminum with the lab's CEIA Power Cube 90/50 (6 kW, 30-60 kHz): an axisymmetric model.

Questions it settles (issue 450)
  1. Skin depths in aluminum, graphite and copper at 30-60 kHz.
  2. A flat (pancake) coil under a small aluminum plate: how much of the generator's power reaches the plate, how
     evenly it is spread across the plate, and what coil current, inductance and reactive power that takes.
  3. The furnace's existing solenoid (about 6.5 turns, 2.5 in ID, 3 in tall) around (a) a graphite crucible holding
     an aluminum charge, solid and molten, and (b) a bare aluminum disc: where the power goes and how efficient it is.

Model
  Time-harmonic eddy currents, axisymmetric, mu = mu0 everywhere (no steel). Unknown psi = r A_phi on a
  non-uniform tensor grid, finite-volume form of
      r d/dr( (1/r) dpsi/dr ) + d2psi/dz2 - j omega mu0 sigma psi = - mu0 r J_s,
  psi = 0 on the axis and on the outer boundary (placed at 4-5 coil radii). Each coil turn is a round tube cross-section
  carrying a uniform current density (its own eddy currents are left out). Power in a conductor is
  (1/2) omega^2 sigma |psi|^2 / r^2 integrated over its cells, with peak phasors. The coil's own loss is estimated
  separately: current crowds into a skin depth on the face of each turn that looks at the load, over a width of one
  tube diameter, so R_turn = rho_Cu 2 pi r_turn / (delta_Cu d_tube). That is the usual hand estimate for a single-layer
  coil and tends to overstate the loss of a closely coupled coil, so the efficiencies here are on the low side.
  Checks: the eddy current in a thick plate decays as exp(-z/delta) (fitted delta within a few percent of the formula),
  the impedance from the flux linkage gives the same load power as the volume integral, and halving the cell size
  changes the plate power by under 2 % (all printed at the end of a run).

Run: OMP_NUM_THREADS=2 /tmp/venv/bin/python desktop-lpbf/200w-induction/models/induction_em.py
Writes desktop-lpbf/200w-induction/out/induction_em.json and induction_em_profiles.npz
"""
from __future__ import annotations

import json
import math
import pathlib
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
MU0 = 4e-7 * math.pi

# Resistivities (ohm m). Handbook-level values; the aluminum ones rise roughly linearly with temperature.
RHO = {
    "Cu (coil, 30 C)": 1.8e-8,
    "6061 at 25 C": 4.0e-8,          # 6061-T6, about 40 nOhm m (43 % IACS)
    "6061 at 200 C": 6.4e-8,         # estimate: +0.12 nOhm m per K
    "6061 at 400 C": 8.8e-8,         # estimate
    "6061 at 500 C": 1.0e-7,         # estimate
    "Al solid near 640 C": 1.1e-7,   # estimate
    "Al liquid 700 C": 2.5e-7,       # liquid aluminum about 24-25 uOhm cm (handbook)
    "graphite (isostatic)": 1.0e-5,  # about 10 uOhm m; grades range 8-15
}
FREQS = (30e3, 45e3, 60e3)            # CEIA Power Cube 90/50: 30-60 kHz (CEIA product page)
P_GEN_MAX = 6000.0                    # W, maximum absorbed power (CEIA)
Q_MAX = 90e3                          # var, average output power at the inductor (CEIA)


def skin_depth(rho, f, mur=1.0):
    return math.sqrt(rho / (math.pi * f * MU0 * mur))


# ----------------------------------------------------------------------------------------------------------------
# Grid helpers
# ----------------------------------------------------------------------------------------------------------------
def graded(segments):
    """Concatenate (start, stop, h_start, h_stop) segments into one sorted array of node coordinates."""
    pts = []
    for a, b, h0, h1 in segments:
        x = a
        seg = [a]
        while x < b - 1e-12:
            frac = (x - a) / (b - a) if b > a else 1.0
            h = h0 + (h1 - h0) * frac
            x = min(b, x + h)
            seg.append(x)
        pts.extend(seg)
    return np.unique(np.round(np.array(pts), 9))


class Model:
    def __init__(self, r, z):
        self.r, self.z = r, z
        self.nr, self.nz = len(r), len(z)
        self.sigma = np.zeros((self.nr, self.nz))
        self.region = np.full((self.nr, self.nz), "", dtype=object)
        self.Js = np.zeros((self.nr, self.nz))
        self.turns = []        # (rc, zc, a) per turn: center radius, center height, tube outer radius
        # control-volume sizes
        self.dr = np.gradient(r) if len(r) > 1 else np.ones(1)
        self.dz = np.gradient(z)
        rr = r.copy()
        rr[0] = max(r[1] * 0.25, 1e-9)
        self.rc = rr
        self.cv = np.outer(self._cvw(r), self._cvw(z))

    @staticmethod
    def _cvw(x):
        w = np.zeros_like(x)
        w[1:-1] = 0.5 * (x[2:] - x[:-2])
        w[0] = 0.5 * (x[1] - x[0])
        w[-1] = 0.5 * (x[-1] - x[-2])
        return w

    def add_conductor(self, name, r0, r1, z0, z1, rho):
        R, Z = np.meshgrid(self.r, self.z, indexing="ij")
        m = (R >= r0 - 1e-12) & (R <= r1 + 1e-12) & (Z >= z0 - 1e-12) & (Z <= z1 + 1e-12)
        self.sigma[m] = 1.0 / rho
        self.region[m] = name
        return m

    def add_turn(self, rc, zc, a, current=1.0):
        """A round copper tube of outer radius a, carrying `current` (A peak) spread uniformly over its section."""
        R, Z = np.meshgrid(self.r, self.z, indexing="ij")
        m = (R - rc) ** 2 + (Z - zc) ** 2 <= a ** 2
        area = float((self.cv * m).sum())
        if area <= 0:
            raise ValueError("turn not resolved by the grid")
        self.Js[m] += current / area
        self.turns.append((rc, zc, a, m))

    def solve(self, f):
        r, z, nr, nz = self.r, self.z, self.nr, self.nz
        w = 2 * math.pi * f
        N = nr * nz
        idx = np.arange(N).reshape(nr, nz)
        rows, cols, vals = [], [], []
        b = np.zeros(N, dtype=complex)
        for i in range(nr):
            for j in range(nz):
                k = idx[i, j]
                if i == 0 or i == nr - 1 or j == 0 or j == nz - 1:
                    rows.append(k); cols.append(k); vals.append(1.0)
                    continue
                hm, hp = r[i] - r[i - 1], r[i + 1] - r[i]
                Dr = 0.5 * (hm + hp)
                rmh, rph = 0.5 * (r[i] + r[i - 1]), 0.5 * (r[i] + r[i + 1])
                cE = r[i] / (Dr * rph * hp)
                cW = r[i] / (Dr * rmh * hm)
                zm, zp = z[j] - z[j - 1], z[j + 1] - z[j]
                Dz = 0.5 * (zm + zp)
                cN = 1.0 / (Dz * zp)
                cS = 1.0 / (Dz * zm)
                diag = -(cE + cW + cN + cS) - 1j * w * MU0 * self.sigma[i, j]
                rows += [k, k, k, k, k]
                cols += [k, idx[i + 1, j], idx[i - 1, j], idx[i, j + 1], idx[i, j - 1]]
                vals += [diag, cE, cW, cN, cS]
                b[k] = -MU0 * r[i] * self.Js[i, j]
        Amat = sp.csr_matrix((vals, (rows, cols)), shape=(N, N), dtype=complex)
        psi = spla.spsolve(Amat.tocsc(), b).reshape(nr, nz)
        self.psi, self.f = psi, f
        return psi

    def power_density(self):
        w = 2 * math.pi * self.f
        A = self.psi / self.rc[:, None]
        return 0.5 * w ** 2 * self.sigma * np.abs(A) ** 2          # W/m3 for 1 A peak per turn

    def power_in(self, name):
        p = self.power_density()
        m = self.region == name
        return float((p * m * self.cv * 2 * math.pi * self.r[:, None]).sum())

    def flux_linkage(self):
        """Sum over turns of 2 pi r A_phi averaged over the turn's section (per 1 A peak)."""
        A = self.psi / self.rc[:, None]
        lam = 0j
        for rc, zc, a, m in self.turns:
            wts = self.cv * m * self.r[:, None]
            lam += 2 * math.pi * (A * wts).sum() / wts.sum() * rc
        return lam

    def coil_loss_per_A2(self, f):
        """Estimated coil resistance (ohm) from the proximity-effect strip: delta_Cu deep, one tube diameter wide."""
        d_cu = skin_depth(RHO["Cu (coil, 30 C)"], f)
        R = 0.0
        for rc, zc, a, m in self.turns:
            R += RHO["Cu (coil, 30 C)"] * 2 * math.pi * rc / (d_cu * 2 * a)
        return R


# ----------------------------------------------------------------------------------------------------------------
# Cases
# ----------------------------------------------------------------------------------------------------------------
def pancake_case(f, rho_plate, plate_R=25e-3, plate_t=6e-3, gap=3e-3, tube_d=6.35e-3, turn_r=(9e-3, 16e-3, 23e-3, 30e-3),
                 fine=None, check=False, layers=1):
    """A 4-turn flat coil of 1/4 in copper tube under a plate (plate bottom at z = 0, coil below). With layers=2, a
    second layer of 4 turns at the same radii sits 1 mm below the first (8 turns in series)."""
    a = tube_d / 2
    zc = -(gap + a)
    pitch_z = tube_d + 1e-3
    z_low = zc - (layers - 1) * pitch_z
    d = skin_depth(rho_plate, f)
    h_in = fine or min(d / 4, 0.25e-3)
    rmax = 0.16
    r = graded([(0, 0.040, h_in * 1.5, h_in * 1.5), (0.040, rmax, h_in * 1.5, 6e-3)])
    z = graded([(-0.12, z_low - a - 1e-3, 6e-3, 0.5e-3), (z_low - a - 1e-3, -1e-4, 0.4e-3, 0.4e-3),
                (-1e-4, plate_t, h_in, h_in), (plate_t, 0.12, h_in, 6e-3)])
    m = Model(r, z)
    m.add_conductor("plate", 0.0, plate_R, 0.0, plate_t, rho_plate)
    for k in range(layers):
        for rc in turn_r:
            m.add_turn(rc, zc - k * pitch_z, a)
    m.solve(f)
    return m


def solenoid_case(f, load, rho_al, rho_gr=RHO["graphite (isostatic)"], fine=None):
    """The furnace's coil: 6.5 turns over 76 mm, 63.5 mm ID (we use 7 turns of 6.35 mm tube on a 11 mm pitch; the
    real head's tube size is not recorded). Loads, centered in the coil. Both cups are new: the furnace's own graphite
    cup has a 14.55 mm x 4.5 mm cavity (its SI), which holds about 2 g of Al.
      'crucible'      BN-washed graphite cup OD 30, ID 22, height 32 mm (4 mm base) with an Al charge of 20 mm
                      diameter x 20 mm (17 g) in the bore
      'crucible_alumina'  graphite cup OD 31, ID 26, height 32 mm (4 mm base) holding an alumina crucible (MTI
                      EQ-CA-D25H25: OD 25, ID 20, 25 mm tall; 2 mm base taken), with a 20 mm x 18 mm charge (15 g)
                      in it. Alumina doesn't conduct, so it is left out of the field solution
      'disc'          a bare aluminum disc 25 mm diameter x 6 mm (the laser-through-the-window case)"""
    a = 3.175e-3
    R_coil = 63.5e-3 / 2 + a
    pitch = 11e-3
    zs = [(k - 3) * pitch for k in range(7)]
    h = fine or 0.25e-3
    r = graded([(0, 0.018, h, h), (0.018, 0.045, 0.5e-3, 0.5e-3), (0.045, 0.20, 0.5e-3, 6e-3)])
    z = graded([(-0.25, -0.05, 8e-3, 0.6e-3), (-0.05, 0.05, 0.4e-3, 0.4e-3), (0.05, 0.25, 0.6e-3, 8e-3)])
    m = Model(r, z)
    if load == "crucible":
        m.add_conductor("graphite", 11e-3, 15e-3, -16e-3, 16e-3, rho_gr)
        m.add_conductor("graphite", 0.0, 15e-3, -16e-3, -12e-3, rho_gr)
        m.add_conductor("aluminum", 0.0, 10e-3, -12e-3, 8e-3, rho_al)
    elif load == "crucible_alumina":
        m.add_conductor("graphite", 13e-3, 15.5e-3, -16e-3, 16e-3, rho_gr)
        m.add_conductor("graphite", 0.0, 15.5e-3, -16e-3, -12e-3, rho_gr)
        m.add_conductor("aluminum", 0.0, 10e-3, -10e-3, 8e-3, rho_al)
    elif load == "disc":
        m.add_conductor("aluminum", 0.0, 12.5e-3, -3e-3, 3e-3, rho_al)
    for zc in zs:
        m.add_turn(R_coil, zc, a)
    m.solve(f)
    return m


def summarize(m, f, names):
    P = {n: m.power_in(n) for n in names}                  # W per (1 A peak)^2
    lam = m.flux_linkage()
    w = 2 * math.pi * f
    L = lam.real                                            # H
    R_refl = -w * lam.imag                                  # ohm
    R_coil = m.coil_loss_per_A2(f)
    P_load = sum(P.values())
    P_coil = 0.5 * R_coil
    eff = P_load / (P_load + P_coil)
    # coil current limits: 6 kW absorbed (taken as load + coil loss) and 90 kvar at the inductor
    I_by_P = math.sqrt(P_GEN_MAX / (P_load + P_coil))
    I_by_Q = math.sqrt(2 * Q_MAX / (w * L))
    I_max = min(I_by_P, I_by_Q)
    return dict(f_kHz=f / 1e3, P_per_A2={k: v for k, v in P.items()}, P_load_per_A2=P_load,
                R_reflected_ohm=R_refl, R_load_from_volume_ohm=2 * P_load, R_coil_est_ohm=R_coil,
                L_uH=L * 1e6, efficiency=eff, I_peak_limit_A=I_max,
                I_limit_by="6 kW" if I_by_P < I_by_Q else "90 kvar",
                P_load_max_W=P_load * I_max ** 2, P_coil_at_max_W=P_coil * I_max ** 2,
                V_coil_peak_at_max=w * L * I_max)


def radial_profile(m, name="plate"):
    """Power per unit plate area against radius (W/m2 per A^2), integrating the volume density through the thickness."""
    p = m.power_density()
    mask = m.region == name
    q = (p * mask * m.dz[None, :] * np.where(mask, 1, 0)).sum(axis=1)
    cv_z = m._cvw(m.z)
    q = (p * mask * cv_z[None, :]).sum(axis=1)
    return m.r, q


def depth_decay_check(f, rho):
    """Thick plate (20 mm) under the coil: fit |J| decay at r = 16 mm to exp(-z/delta)."""
    m = pancake_case(f, rho, plate_t=20e-3)
    i = int(np.argmin(np.abs(m.r - 16e-3)))
    A = np.abs(m.psi[i, :] / m.rc[i])
    zz = m.z
    sel = (zz > 0.2e-3) & (zz < 3 * skin_depth(rho, f)) & (m.region[i, :] == "plate")
    slope = np.polyfit(zz[sel], np.log(A[sel]), 1)[0]
    return dict(delta_formula_mm=skin_depth(rho, f) * 1e3, delta_fitted_mm=-1e3 / slope)


if __name__ == "__main__":
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(source="desktop-lpbf/200w-induction/models/induction_em.py", generator=dict(
        model="CEIA Power Cube 90/50 (PW3-90/50) with a PWH-13-12-30/50 heating head", f_range_kHz=[30, 60], P_max_W=P_GEN_MAX,
        Q_max_var=Q_MAX, source="https://induction.ceia.net/en/product/power-cube-series-50-generators"))
    res["skin_depth_mm"] = {name: {f"{f/1e3:.0f} kHz": skin_depth(rho, f) * 1e3 for f in FREQS}
                            for name, rho in RHO.items()}
    print("skin depths done", flush=True)

    # 1. flat coil under a 50 mm x 6 mm plate
    pan = {}
    profiles = {}
    for label, rho in (("6061 at 25 C", RHO["6061 at 25 C"]), ("6061 at 400 C", RHO["6061 at 400 C"]),
                       ("6061 at 500 C", RHO["6061 at 500 C"])):
        for f in FREQS:
            m = pancake_case(f, rho)
            s = summarize(m, f, ["plate"])
            pan[f"{label}, {f/1e3:.0f} kHz"] = s
            rr, q = radial_profile(m)
            profiles[f"pancake {label} {f/1e3:.0f}kHz r"] = rr
            profiles[f"pancake {label} {f/1e3:.0f}kHz q"] = q
            print(f"pancake {label} {f/1e3:.0f} kHz: eff {s['efficiency']:.2f}, L {s['L_uH']:.2f} uH, "
                  f"P_max {s['P_load_max_W']:.0f} W ({s['I_limit_by']}), {time.time()-t0:.0f} s", flush=True)
    res["pancake_50mm_plate"] = pan
    # a 25 mm cast button (25 mm diameter, 8 mm thick) on the same coil, 400 C
    m = pancake_case(45e3, RHO["6061 at 400 C"], plate_R=12.5e-3, plate_t=8e-3)
    res["pancake_25mm_button_400C_45kHz"] = summarize(m, 45e3, ["plate"])
    rr, q = radial_profile(m)
    profiles["pancake button r"], profiles["pancake button q"] = rr, q

    # 2. solenoid with crucible and charge, and with a bare disc
    sol = {}
    for label, load, rho in (("graphite crucible + solid Al charge (25 C)", "crucible", RHO["6061 at 25 C"]),
                             ("graphite crucible + solid Al charge near 640 C", "crucible", RHO["Al solid near 640 C"]),
                             ("graphite crucible + molten Al (700 C)", "crucible", RHO["Al liquid 700 C"]),
                             ("alumina crucible in graphite + solid Al charge (25 C)", "crucible_alumina",
                              RHO["6061 at 25 C"]),
                             ("alumina crucible in graphite + solid Al charge near 640 C", "crucible_alumina",
                              RHO["Al solid near 640 C"]),
                             ("alumina crucible in graphite + molten Al (700 C)", "crucible_alumina",
                              RHO["Al liquid 700 C"]),
                             ("bare Al disc 25 x 6 mm at 400 C", "disc", RHO["6061 at 400 C"])):
        for f in FREQS:
            m = solenoid_case(f, load, rho)
            names = ["graphite", "aluminum"] if load.startswith("crucible") else ["aluminum"]
            s = summarize(m, f, names)
            if load.startswith("crucible"):
                tot = s["P_load_per_A2"]
                s["share_graphite"] = s["P_per_A2"]["graphite"] / tot
                s["share_aluminum"] = s["P_per_A2"]["aluminum"] / tot
            sol[f"{label}, {f/1e3:.0f} kHz"] = s
            print(f"solenoid {label} {f/1e3:.0f} kHz: eff {s['efficiency']:.2f}, L {s['L_uH']:.2f} uH, "
                  f"P_max {s['P_load_max_W']:.0f} W, {time.time()-t0:.0f} s", flush=True)
    res["solenoid_existing_coil"] = sol

    # 3. tuning on the same heating head. Its capacitors set the resonance, f = 1 / (2 pi sqrt(L C)), and the
    # generator follows it within 30-60 kHz. With the capacitors unchanged, a coil of inductance L2 runs at
    # f1 * sqrt(L1 / L2), where L1 and f1 are the furnace coil's. Lead inductance is left out (it adds to both).
    m2l = pancake_case(45e3, RHO["6061 at 400 C"], layers=2)
    s2l = summarize(m2l, 45e3, ["plate"])
    L1 = sol["graphite crucible + molten Al (700 C), 30 kHz"]["L_uH"]
    L2 = pan["6061 at 400 C, 45 kHz"]["L_uH"]
    tune = dict(note="same capacitors; f scales as 1/sqrt(L); the furnace coil's actual frequency is not recorded",
                L_furnace_coil_uH=L1, L_pancake_4turn_uH=L2, L_pancake_2layer_8turn_uH=s2l["L_uH"],
                pancake_2layer_8turn_400C_45kHz=s2l, cases={})
    for f1 in FREQS:
        tune["cases"][f"furnace coil at {f1/1e3:.0f} kHz"] = dict(
            tank_C_uF=1e6 / ((2 * math.pi * f1) ** 2 * L1 * 1e-6),
            f_pancake_4turn_kHz=f1 / 1e3 * math.sqrt(L1 / L2),
            f_pancake_2layer_8turn_kHz=f1 / 1e3 * math.sqrt(L1 / s2l["L_uH"]),
            L_min_uH_to_stay_at_or_under_60kHz=L1 * (f1 / 60e3) ** 2)
    res["tuning"] = tune
    print("tuning:", json.dumps({k: v for k, v in tune.items() if k != "pancake_2layer_8turn_400C_45kHz"}), flush=True)

    # 4. checks
    chk = {}
    chk["decay_6061_25C_45kHz"] = depth_decay_check(45e3, RHO["6061 at 25 C"])
    m1 = pancake_case(45e3, RHO["6061 at 400 C"])
    m2 = pancake_case(45e3, RHO["6061 at 400 C"], fine=skin_depth(RHO["6061 at 400 C"], 45e3) / 8)
    p1, p2 = m1.power_in("plate"), m2.power_in("plate")
    chk["mesh_halving_plate_power_change"] = abs(p2 - p1) / p2
    s1 = summarize(m1, 45e3, ["plate"])
    chk["impedance_vs_volume_R"] = dict(R_reflected=s1["R_reflected_ohm"], R_volume=s1["R_load_from_volume_ohm"])
    res["checks"] = chk
    print("checks:", json.dumps(chk), flush=True)
    res["runtime_s"] = time.time() - t0

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (float, np.floating)):
            return None if not math.isfinite(float(o)) else round(float(o), 6)
        if isinstance(o, complex):
            return [round(o.real, 9), round(o.imag, 9)]
        return o

    (OUT / "induction_em.json").write_text(json.dumps(clean(res), indent=1))
    np.savez_compressed(OUT / "induction_em_profiles.npz", **profiles)
    print("done", time.time() - t0)
