"""Shared model builder and helpers for the ROSS flywheel field test (issue 323).

Baseline rotor (materials.json -> baseline_rotor): solid disk R = 0.80 m, t = 0.15 m at
mid-span of a 0.20 m shaft, bearing span 1.0 m, one bearing at each end. The disk is a
rigid ROSS DiskElement (m, Ip = mR^2/2, Id = m(3R^2 + t^2)/12); the shaft is a row of
Timoshenko ShaftElements of the same alloy. Units are SI throughout (rad/s, m, N, kg).
"""
import json
import os
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "2")
warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402
import ross as rs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = json.load(open(os.path.join(HERE, "..", "materials.json")))
GEOM = INPUTS["baseline_rotor"]
R = GEOM["disk_outer_radius_m"]
T = GEOM["disk_thickness_m"]
D = GEOM["shaft_diameter_m"]
L = GEOM["bearing_span_m"]
FRAC = GEOM["allowable_stress_fraction_of_yield"]
BAND = GEOM["operating_speed_range_fraction_of_max"]
BEARINGS = {
    "AMB": {"k": GEOM["bearings"]["AMB (magnetic)"]["k_N_per_m"],
            "c": GEOM["bearings"]["AMB (magnetic)"]["c_Ns_per_m"]},
    "stiff": {"k": GEOM["bearings"]["rolling element (stiff)"]["k_N_per_m"],
              "c": GEOM["bearings"]["rolling element (stiff)"]["c_Ns_per_m"]},
}
MATERIALS = INPUTS["materials"]
ALLOYS = [n for n in MATERIALS if not n.startswith("CFRP")]
NE = 5  # shaft elements per side of the disk (10 in total, 0.1 m each)
DOF = 6  # ROSS 3.0 uses 6 DOF per node: x, y, z, alpha (about x), beta (about y), theta


def rpm(w):
    return np.asarray(w) * 60.0 / (2.0 * np.pi)


def omega_max(mat):
    """Max speed from sigma_allow = FRAC*sigma_y at the centre of a solid disk."""
    s = FRAC * mat["sigma_y"] * 1e6
    return float(np.sqrt(8.0 * s / ((3.0 + mat["nu"]) * mat["rho"] * R**2)))


def disk_props(rho):
    m = rho * np.pi * R**2 * T
    return m, m * R**2 / 2.0, m * (3.0 * R**2 + T**2) / 12.0  # m, Ip, Id


def rotor_totals(rho):
    """Rigid-body mass and inertias of disk + uniform shaft (about the mid-span CG)."""
    m, Ip, Id = disk_props(rho)
    ms = rho * np.pi * D**2 / 4.0 * L
    r = D / 2.0
    return {"m": m + ms, "Ip": Ip + ms * r**2 / 2.0, "Id": Id + ms * (3 * r**2 + L**2) / 12.0,
            "m_disk": m, "m_shaft": ms}


def build_rotor(mat, k, c, ne=NE, E_scale=1.0, shaft_rho=None, timoshenko=True,
                beta=0.0, extra_bearings=(), name=None):
    """Return a ROSS Rotor. mat is a materials.json entry (E in GPa)."""
    rho = mat["rho"]
    shaft_mat = rs.Material(name=name or "alloy", rho=shaft_rho if shaft_rho is not None else rho,
                            E=mat["E"] * 1e9 * E_scale, Poisson=mat["nu"])
    le = L / (2 * ne)
    shaft = [rs.ShaftElement(L=le, idl=0.0, odl=D, material=shaft_mat,
                             shear_effects=timoshenko, rotary_inertia=timoshenko,
                             gyroscopic=True, beta=beta) for _ in range(2 * ne)]
    m, Ip, Id = disk_props(rho)
    disk = [rs.DiskElement(n=ne, m=m, Id=Id, Ip=Ip, tag="disk")]
    brg = [rs.BearingElement(n=0, kxx=k, cxx=c, tag="brg_A"),
           rs.BearingElement(n=2 * ne, kxx=k, cxx=c, tag="brg_B")] + list(extra_bearings)
    return rs.Rotor(shaft, disk, brg)


def modes(rotor, speed, fmax=None, num_modes=24):
    """Run ROSS modal analysis and classify the lateral modes.

    Whirl is recomputed from the eigenvector (amplitude-weighted orbit sense over all
    nodes) because ROSS's whirl_direction() labels conical modes 'Mixed' when the disk
    node sits on the mode's nodal point. Classification:
      shaft_frac = shaft strain energy / (shaft + bearing strain energy);
                   < 0.2 rigid-body, 0.2-0.5 bearing + shaft, >= 0.5 shaft bending
      sym        = +1 translational (symmetric about mid-span), -1 tilt (antisymmetric)
    """
    # num_modes: run_modal sorts by damped frequency, so overdamped modes (wd = 0, e.g. high
    # FE modes under large stiffness-proportional damping) fill the list first; raise it then.
    mr = rotor.run_modal(speed=speed, num_modes=num_modes, sparse=False)
    ndof = rotor.ndof
    K0 = rotor.K0
    Kb = rotor.K(speed, speed) - K0
    nn = ndof // DOF
    out = []
    for i in range(len(mr.wd)):
        if (fmax is not None and mr.wd[i] > fmax) or mr.wd[i] <= 1e-6:  # skip overdamped
            continue
        phi = mr.evectors[:ndof, i]
        x, y, z = phi[0::DOF], phi[1::DOF], phi[2::DOF]
        a, b, th = phi[3::DOF], phi[4::DOF], phi[5::DOF]
        lat = np.sum(abs(x) ** 2 + abs(y) ** 2) + 0.25 * np.sum(abs(a) ** 2 + abs(b) ** 2)
        oth = np.sum(abs(z) ** 2) + R**2 * np.sum(abs(th) ** 2)
        if lat < oth:  # axial / torsional
            continue
        wsense = np.sum(np.imag(np.conj(x) * y))
        es = float(np.real(np.conj(phi) @ K0 @ phi))
        eb = float(np.real(np.conj(phi) @ Kb @ phi))
        frac = es / (es + eb) if (es + eb) > 0 else np.nan
        rev = np.arange(nn)[::-1]
        sym = float(np.real(np.sum(x * np.conj(x[rev]) + y * np.conj(y[rev])))
                    / np.sum(abs(x) ** 2 + abs(y) ** 2))
        shape = "translational" if sym > 0 else "tilt"
        if frac < 0.2:  # bearings store >80 % of the strain energy
            kind = "cylindrical (rigid-body)" if sym > 0 else "conical (rigid-body)"
        elif frac < 0.5:
            kind = f"{shape}, bearing + shaft"
        else:  # shaft stores most of the strain energy
            kind = f"shaft bending ({shape})"
        out.append({"wd": float(mr.wd[i]), "wn": float(mr.wn[i]), "log_dec": float(mr.log_dec[i]),
                    "zeta": float(mr.damping_ratio[i]), "wsense": float(wsense),
                    "ross_whirl": str(mr.whirl_direction()[i]), "shaft_frac": frac, "sym": sym,
                    "kind": kind})
    return sorted(out, key=lambda q: q["wd"])


# Sign of the orbit sense that ROSS calls forward; calibrated in calibrate_whirl().
FORWARD_SIGN = None


def calibrate_whirl():
    """Find which sign of sum(Im(conj(x) y)) ROSS labels 'Forward' (clear, isolated modes)."""
    global FORWARD_SIGN
    rot = build_rotor(MATERIALS["AISI 4340 Q&T"], BEARINGS["AMB"]["k"], BEARINGS["AMB"]["c"])
    votes = []
    for ml in modes(rot, 300.0):
        if ml["ross_whirl"] in ("Forward", "Backward"):
            s = np.sign(ml["wsense"]) * (1 if ml["ross_whirl"] == "Forward" else -1)
            votes.append(s)
    FORWARD_SIGN = float(np.sign(np.sum(votes)))
    return FORWARD_SIGN, len(votes), int(np.sum(np.array(votes) == FORWARD_SIGN))


def whirl(ml):
    if FORWARD_SIGN is None:
        calibrate_whirl()
    return "fwd" if np.sign(ml["wsense"]) == FORWARD_SIGN else "bwd"


def _count_below(rotor, w, direction, fmax):
    return sum(1 for ml in modes(rotor, w, fmax=fmax) if whirl(ml) == direction and ml["wd"] < w)


def critical_speeds(rotor, w_hi, n_grid=60, direction="fwd", tol=1e-4):
    """Speeds where a lateral mode of the given whirl crosses the 1x line, 1 <= w <= w_hi.

    Counts modes of that whirl below the 1x line on a grid and bisects each jump. Each
    critical is returned with the classification of the crossing mode.
    """
    grid = np.linspace(1.0, w_hi, n_grid)
    counts = [_count_below(rotor, w, direction, 2 * w_hi) for w in grid]
    crit = []
    for j in range(len(grid) - 1):
        if counts[j + 1] == counts[j]:
            continue
        lo, hi, c_lo = grid[j], grid[j + 1], counts[j]
        while (hi - lo) / hi > tol:
            mid = 0.5 * (lo + hi)
            if _count_below(rotor, mid, direction, 2 * w_hi) > c_lo:
                hi = mid
            else:
                lo = mid
        wc = 0.5 * (lo + hi)
        cand = [ml for ml in modes(rotor, wc, fmax=2 * w_hi) if whirl(ml) == direction]
        ml = min(cand, key=lambda q: abs(q["wd"] - wc))
        crit.append({"speed": float(wc), "rpm": float(rpm(wc)), "kind": ml["kind"],
                     "shaft_frac": ml["shaft_frac"], "log_dec": ml["log_dec"],
                     "jumps": int(counts[j + 1] - counts[j])})
    return crit


def campbell(rotor, speeds, fmax):
    """Lateral modes (wd < fmax) at each speed with own whirl labels."""
    rows = []
    for w in speeds:
        for ml in modes(rotor, max(w, 1e-3), fmax=fmax):
            if ml["wd"] <= fmax:
                rows.append({"speed": float(w), **ml, "whirl": whirl(ml)})
    return rows
