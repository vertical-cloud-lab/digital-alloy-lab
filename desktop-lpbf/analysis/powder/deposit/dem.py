"""Shared DEM set-up for the hopper-deposit study (issue #346): LAMMPS GRANULAR, Hertz-type JKR + Mindlin + SDS rolling.

Every study script in this folder imports this module. It holds the powder (AlSi10Mg, 20-63 um cut, the spec-limit
lot's PSD), the coarse-graining rules, the contact-model lines, a random-sequential packer, the LAMMPS runner and the
dump reader. Units are SI throughout.

Contact model (LAMMPS 2025-12 `pair_style granular`):
    jkr E e_visc nu gamma  damping viscoelastic  tangential mindlin NULL 1.0 mu  rolling sds k_r g_r mu_r  twisting marshall
LAMMPS's JKR pull-off is 3*pi*gamma*R* (checked: 43.7 nN against 43.6 for gamma 0.5 mJ/m2, D 37 um), so its gamma is the
surface energy and the work of adhesion is Gamma = 2*gamma. This study quotes Gamma (pull-off 1.5*pi*Gamma*R*), as
dem_spread.py and the EDEM-type calibrations (Ye 2026's 0.8 mJ/m2) do. LAMMPS allows only velocity-type damping with
JKR, so the viscoelastic coefficient is scaled to give e = 0.6 for a D50 pair at 0.05 m/s without adhesion (see eta0()).

Coarse graining by a factor l: diameters x l, same density, E, nu, friction, rolling friction and restitution, and
Gamma x l. That keeps the bulk cohesive stress (pull-off / d^2) and so the unconfined yield strength, which is what
arching in a slot and the angle of a heap depend on; the Bond number of one particle falls as 1/l. Every conclusion
drawn from a coarse-grained run is checked against a finer one (fidelity.py).
"""
import json
import math
import os
import shutil
import subprocess
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "out", "powder", "deposit"))
WORK = os.environ.get("DEPOSIT_WORK", "/tmp/deposit")

# ------------------------------------------------------------------ material ---------------------------------------
RHO = 2680.0            # kg/m3 AlSi10Mg (Girnth 2024 2670; Ye 2026 2680)
E_REAL = 75e9           # Pa
NU = 0.30
REST = 0.60             # restitution (Girnth 0.54 measured; Ye 0.64)
MU_PP = 0.50            # sliding friction particle-particle (Girnth 0.20 smooth .. 0.45 rough; Ye 0.67)
MU_PW = 0.40            # particle-304 2B sheet
MU_R = 0.10             # rolling friction (Girnth 0.02-0.12; Ye 0.09) -- calibrated in calib.py
GAMMA_W = 1.0e-3        # J/m2 work of adhesion -- calibrated in calib.py (Ye 0.8, Girnth 0.5-3.5, Pekok AA2024 1.4)
E_SIM = 5.0e6           # Pa: softened modulus, checked in fidelity.py
G = 9.81

# ------------------------------------------------------------------ PSD ---------------------------------------------
# The 20-63 um cut as our spec words it (powder-spec.md on PR 338/344: <= 5 vol % below 20 um, <= 5 wt % above 63 um,
# Hoganas's limits). A volume log-normal with D50 37 um and sigma_ln 0.32 sits at those limits: 2.7 vol % below 20,
# 4.8 wt % above 63, D10/D50/D90 24.6/37.0/55.8 um. The DEM keeps 20-75 um (the oversize tail a 63 um sieve passes).
D50_V, SIG = 37.0e-6, 0.32
D_LO, D_HI = 20.0e-6, 75.0e-6


def vol_cdf(d):
    from math import erf, log, sqrt
    return 0.5 * (1 + erf(log(d / D50_V) / (SIG * sqrt(2))))


def sample_diameters(n, l=1.0, seed=1):
    """n diameters (m) drawn by number from the truncated PSD, times the coarse-graining factor l."""
    rng = np.random.default_rng(seed)
    mu_n = math.log(D50_V) - 3 * SIG ** 2           # number-weighted log-normal from the volume one
    out = np.empty(0)
    while out.size < n:
        d = np.exp(rng.normal(mu_n, SIG, 2 * n))
        d = d[(d >= D_LO) & (d <= D_HI)]
        out = np.concatenate([out, d])
    return out[:n] * l


def mean_volume(l=1.0, n=200000):
    d = sample_diameters(n, l, seed=99)
    return float(np.mean(np.pi / 6 * d ** 3))


def dx_vol(d, q=(0.1, 0.5, 0.9)):
    o = np.sort(d)
    c = np.cumsum(o ** 3) / np.sum(o ** 3)
    return [float(np.interp(qq, c, o)) for qq in q]


# ------------------------------------------------------------------ contact model ---------------------------------
def eta0(E, l=1.0):
    """viscoelastic damping coefficient for e ~ 0.6 (D50 pair, 0.05 m/s, no adhesion). Calibrated at E 1 MPa, l 1:
    eta0 = 5e10 gives e 0.57 at 0.05 m/s and 0.45 at 0.3 m/s. The damping ratio goes as eta0 * R^2 / sqrt(E), so eta0
    scales as sqrt(E) / l^2."""
    return 5.0e10 * math.sqrt(E / 1.0e6) / l ** 2


def model(E=E_SIM, gamma_w=GAMMA_W, mu=MU_PP, mu_r=MU_R, l=1.0, cohesive=True):
    """The granular model string (for pair_coeff and wall/gran ... granular). gamma_w is the work of adhesion of the
    real powder; with coarse graining the run uses l*gamma_w."""
    g = (gamma_w * l / 2.0) if cohesive else 0.0            # LAMMPS gamma = Gamma / 2
    d50 = D50_V * l
    kr = 0.5 * E * d50                                     # SDS rolling stiffness ~ normal contact stiffness of a D50 pair
    m50 = RHO * math.pi / 6 * d50 ** 3
    gr = 0.2 * 2 * math.sqrt(kr * m50)                     # rolling damping at 20 % of critical
    return (f"jkr {E:.6g} {eta0(E, l):.6g} {NU} {g:.6g} damping viscoelastic "
            f"tangential mindlin NULL 1.0 {mu} rolling sds {kr:.6g} {gr:.6g} {mu_r} twisting marshall")


def rayleigh(r, E):
    gmod = E / (2 * (1 + NU))
    return math.pi * r * math.sqrt(RHO / gmod) / (0.1631 * NU + 0.8766)


def timestep(E, l=1.0, frac=0.15):
    return frac * rayleigh(0.5 * D_LO * l, E)


# ------------------------------------------------------------------ packing ----------------------------------------
def rsa_pack(inside, bounds, d, seed=3, tries=60, periodic_y=None):
    """Random sequential addition of spheres with diameters d (largest first) inside a region.
    inside(x, y, z, r) -> bool array (center at least r from every wall); bounds = (x0, x1, y0, y1, z0, z1).
    periodic_y = (y0, y1) wraps overlaps across y. Returns positions and the diameters placed."""
    rng = np.random.default_rng(seed)
    d = np.sort(d)[::-1]
    cell = float(d[0]) * 1.0001
    x0, x1, y0, y1, z0, z1 = bounds
    ny = max(1, int((y1 - y0) / cell)) if periodic_y else None
    grid = {}
    P, D = [], []
    for di in d:
        r = di / 2
        for _ in range(tries):
            p = np.array([rng.uniform(x0 + r, x1 - r), rng.uniform(y0, y1) if periodic_y else rng.uniform(y0 + r, y1 - r),
                          rng.uniform(z0 + r, z1 - r)])
            if not inside(p[0], p[1], p[2], r):
                continue
            ix, iy, iz = int((p[0] - x0) // cell), int((p[1] - y0) // cell), int((p[2] - z0) // cell)
            ok = True
            for jx in (ix - 1, ix, ix + 1):
                for jy in (iy - 1, iy, iy + 1):
                    ky = jy % ny if periodic_y else jy
                    for jz in (iz - 1, iz, iz + 1):
                        for k in grid.get((jx, ky, jz), ()):
                            q = P[k]
                            dy = p[1] - q[1]
                            if periodic_y:
                                L = periodic_y[1] - periodic_y[0]
                                dy -= L * round(dy / L)
                            if (p[0] - q[0]) ** 2 + dy ** 2 + (p[2] - q[2]) ** 2 < (r + D[k] / 2) ** 2:
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if ok:
                ky = iy % ny if periodic_y else iy
                grid.setdefault((ix, ky, iz), []).append(len(P))
                P.append(p)
                D.append(di)
                break
    return np.array(P), np.array(D)


def write_data(path, pos, diam, box, types=None, extra=None):
    """LAMMPS data file, atom_style sphere: id type diameter density x y z."""
    n = len(pos) + (0 if extra is None else len(extra[0]))
    ntypes = 3
    with open(path, "w") as f:
        f.write("hopper-deposit DEM (issue #346)\n\n%d atoms\n%d atom types\n\n" % (n, ntypes))
        f.write("%.9e %.9e xlo xhi\n%.9e %.9e ylo yhi\n%.9e %.9e zlo zhi\n\nAtoms # sphere\n\n" % tuple(box))
        i = 0
        for k, (p, d) in enumerate(zip(pos, diam)):
            i += 1
            t = 1 if types is None else types[k]
            f.write("%d %d %.6e %.1f %.9e %.9e %.9e\n" % (i, t, d, RHO, p[0], p[1], p[2]))
        if extra is not None:
            for p, d, t in zip(*extra):
                i += 1
                f.write("%d %d %.6e %.1f %.9e %.9e %.9e\n" % (i, t, d, RHO, p[0], p[1], p[2]))


# ------------------------------------------------------------------ running ----------------------------------------
def run_lammps(cdir, infile="in.lmp", np_=1, log="log.lammps", env_extra=None, timeout=None):
    env = dict(os.environ, OMP_NUM_THREADS="1")
    if env_extra:
        env.update(env_extra)
    cmd = ["lmp", "-in", infile, "-log", log, "-screen", "none"]
    if np_ > 1:
        cmd = ["mpirun", "--oversubscribe", "-np", str(np_)] + cmd
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cdir, env=env, timeout=timeout)
    wall = time.time() - t0
    with open(os.path.join(cdir, "wall.json"), "w") as f:
        json.dump(dict(wall_s=wall, returncode=p.returncode, np=np_), f)
    return p.returncode, wall


def read_dump(path):
    """LAMMPS custom dump (one frame) -> dict of arrays."""
    with open(path) as f:
        lines = f.readlines()
    n = int(lines[3])
    hdr = lines[8].split()[2:]
    arr = np.loadtxt(lines[9:9 + n], ndmin=2)
    return {k: arr[:, i] for i, k in enumerate(hdr)}


def read_dumps(pattern_dir, prefix="d."):
    fs = [f for f in os.listdir(pattern_dir) if f.startswith(prefix)]
    fs.sort(key=lambda s: int(s.split(".")[1]))
    return [(int(f.split(".")[1]), read_dump(os.path.join(pattern_dir, f))) for f in fs]


def fresh(cdir):
    if os.path.isdir(cdir):
        shutil.rmtree(cdir)
    os.makedirs(cdir)
    return cdir


def save_json(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1, default=float)


def header_lines(box, periodic="p p f", ntypes=3):
    return ["units si", "atom_style sphere", "atom_modify map array", f"boundary {periodic}", "newton off",
            "comm_modify vel yes"]
